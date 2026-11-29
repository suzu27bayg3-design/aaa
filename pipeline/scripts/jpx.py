"""JPX「上場会社情報サービス」から、会社ごとの開示一覧を取る(標準ライブラリのみ)。

経路(2026-11-29 に curl と本モジュールで確認):
  1. GET  https://www2.jpx.co.jp/tseHpFront/JJK010010Action.do?Show=Show   (セッション Cookie)
  2. POST /tseHpFront/JJK010010Action.do   ListShow=ListShow&eqMgrCd=<4桁>   (検索結果。5桁コード・社名・市場・業種・決算期)
  3. POST /tseHpFront/JJK010030Action.do   BaseJh=BaseJh&mgrCd=<5桁>&...      (基本情報ページ)
基本情報ページの HTML に、適時開示情報(決算情報 1101 / 決定事実・発生事実 1102 / 上場維持基準 1103 / その他 1104)、
縦覧書類(1105〜1108)、法定開示(hotei。リンクは EDINET への遷移で、この環境では取れない)が全件入っている。
"""
import html
import re
import time

from common import code5, fetch, make_opener

BASE = "https://www2.jpx.co.jp"
CATEGORY = {
    "1101": "決算情報", "1102": "決定事実/発生事実", "1103": "上場維持基準への適合に向けた計画",
    "1104": "その他(適時開示)", "1105": "株主総会招集通知/株主総会資料", "1106": "独立役員届出書",
    "1107": "定款", "1108": "その他(縦覧書類)", "hotei": "法定開示(有価証券報告書等)",
}
ROW = re.compile(r'<tr id="(\w+)_(\d+)">\s*<td[^>]*>\s*([\d/]+)\s*</td>(.*?)</tr>', re.S)
LINK = re.compile(r'<a href="([^"]+)"[^>]*>\s*(.*?)\s*</a>', re.S)


def _text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def company_page(code, sleep=1.0):
    """(会社情報 dict, 基本情報ページの HTML) を返す。"""
    op = make_opener(cookies=True)
    fetch(BASE + "/tseHpFront/JJK010010Action.do?Show=Show", opener=op)
    time.sleep(sleep)
    lst = fetch(BASE + "/tseHpFront/JJK010010Action.do", opener=op, data={
        "ListShow": "ListShow", "sniMtGmnId": "", "dspSsuPd": "10", "mgrMiTxtBx": "", "eqMgrCd": str(code)})
    lst = lst.decode("utf-8", "replace")
    info = {}
    for k in ("eqMgrCd", "eqMgrNm", "szkbuNm", "gyshDspNm", "dspYuKssnKi"):
        m = re.search(r'name="ccJjCrpSelKekkLst_st\[0\]\.%s" value="([^"]*)"' % k, lst)
        info[k] = html.unescape(m.group(1)) if m else None
    if not info["eqMgrCd"]:
        raise RuntimeError(f"JPX の検索で {code} が見つからない")
    time.sleep(sleep)
    page = fetch(BASE + "/tseHpFront/JJK010030Action.do", opener=op, data={
        "BaseJh": "BaseJh", "mgrCd": info["eqMgrCd"], "jjHisiFlg": "1", "sniMtGmnId": "JJK010010",
        "lstDspPg": "1", "dspGs": "10", "souKnsu": "1", "dspJnKbn": "0", "dspJnKmkNo": "0"})
    return {"code5": info["eqMgrCd"], "name": info["eqMgrNm"], "market": info["szkbuNm"],
            "industry": info["gyshDspNm"], "fiscal_month": info["dspYuKssnKi"]}, page.decode("utf-8", "replace")


def disclosures(page):
    """基本情報ページ → 開示の一覧 [{category, date, title, pdf, ixbrl_summary}]。"""
    out = []
    for cat, _i, date, body in ROW.findall(page):
        links = LINK.findall(body)
        if not links:
            continue
        href, title = links[0]
        pdf = BASE + href if href.startswith("/disc/") else None
        ix = next((BASE + h for h, _t in links[1:] if h.endswith("-ixbrl.htm")), None)
        out.append({"category": cat, "category_name": CATEGORY.get(cat, cat), "date": date.replace("/", "-"),
                    "title": _text(title), "pdf": pdf, "ixbrl_summary": ix})
    return out


def classify_tanshin(title):
    """決算短信の表題 → 'annual' / 'semiannual' / 'quarterly' / None。"""
    t = title.replace("　", " ")
    if "決算短信" not in t or "訂正" in t[:6]:
        return None
    if "四半期" in t and "第２四半期" not in t and "第2四半期" not in t:
        return "quarterly"
    if "中間" in t or "第２四半期" in t or "第2四半期" in t:
        return "semiannual"
    if re.search(r"第[１-４1-4]四半期", t):
        return "quarterly"
    return "annual"


def tanshin_list(code, sleep=1.0):
    info, page = company_page(code, sleep)
    seen, rows = set(), []
    for d in disclosures(page):
        kind = classify_tanshin(d["title"])
        if not kind or not d["pdf"] or d["pdf"] in seen:
            continue
        seen.add(d["pdf"])
        d["kind"] = kind
        m = re.search(r"(\d{4})年\s*([0-9０-９]+)月期", d["title"].translate(str.maketrans("０１２３４５６７８９", "0123456789")))
        d["fiscal_period"] = f"{m.group(1)}年{m.group(2)}月期" if m else None
        rows.append(d)
    rows.sort(key=lambda r: r["date"], reverse=True)
    return info, rows, page


__all__ = ["company_page", "disclosures", "tanshin_list", "classify_tanshin", "code5", "CATEGORY"]
