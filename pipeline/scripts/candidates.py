#!/usr/bin/env python3
"""注目銘柄の候補リスト(スコアと根拠の事実、不祥事フラグ)。

到達できるデータで作れる範囲(2026-11-29 に確認):
  (a) 母集団: JPX の上場銘柄一覧 data_j.xlsx(www.jpx.co.jp。旧URLの data_j.xls は 404、現在は .xlsx)
      → --universe jpx。市場区分で絞れる(--market プライム)。または --codes で手入力の CSV。
  (b) 値動き・出来高: Yahoo chart API の日足(直近の出来高 ÷ それ以前20日の平均、1日・5日の変動率)
  (c) 適時開示: JPX 上場会社情報サービスの会社別の開示一覧(表題・日付・PDF)。キーワードで分類。
      **市場全体の当日の一覧(TDnet)は到達不可**なので、(b)で上位に絞った銘柄だけ会社別に取る。
できないこと: 市場全体の開示の横断検索、報道・SNS(使わない方針でもある)、開示本文の解析(表題だけで分類)。

不祥事の扱いルール:
  - 根拠は会社の適時開示の表題(と PDF の URL)だけ。原因や責任を推測しない。疑惑・噂・SNS は使わない。
  - 不祥事キーワードに当たった銘柄は scandal_flag=要人間レビュー。自動では除外も採用もしない(人が G0 で判断)。

例:
  python3 candidates.py --codes codes.csv --out out/            # codes.csv は1列目が銘柄コード(見出し行は任意)
  python3 candidates.py --universe jpx --market プライム --max 300 --top 20 --out out/
スコア(説明可能な単純和。値は根拠列にすべて出す):
  出来高倍率 ≥2 で +2、≥3 で +3 / |5日変動率| ≥10% で +2 / 直近の開示: 決算 +2、業績予想の修正 +3、
  M&A・TOB +2、自己株式 +1、配当の修正 +1(不祥事キーワードはスコアに足さず、フラグだけ立てる)
"""
import argparse
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fetch  # noqa: E402
from jpx import company_page, disclosures  # noqa: E402

JST = dt.timezone(dt.timedelta(hours=9))
JPX_LIST = "https://www.jpx.co.jp/markets/statistics-equities/misc/tvdivq0000001vg2-att/data_j.xlsx"
CHART = "https://query1.finance.yahoo.com/v8/finance/chart/{c}.T?range=3mo&interval=1d"

EVENTS = [  # (ラベル, 正規表現, スコア)。上から順に最初に一致したものを採る
    ("開示の訂正", r"^[（(]訂正|訂正.*について|一部訂正", 0),
    ("決算", r"決算短信", 2),
    ("業績予想の修正", r"業績予想.*修正|業績予想の修正|通期業績予想", 3),
    ("配当の修正", r"配当予想.*修正|配当.*修正", 1),
    ("M&A・TOB", r"公開買付け|株式の取得.*子会社化|合併|株式交換|事業譲渡", 2),
    ("自己株式", r"自己株式", 1),
    ("特別損失・減損", r"特別損失|減損", 0),
]
# 「開示の訂正」(数値データの訂正など)は不祥事ではないので、ここに入れない(イベントとして表示するだけ)
SCANDAL = r"不適切|第三者委員会|調査委員会|特別調査|不正|過年度.*(訂正|修正)|監理銘柄|特別注意銘柄|上場廃止|改善報告書|改善状況報告書|行政処分|課徴金|開示すべき重要な不備|社内調査|逮捕|起訴|告発"


def load_universe(market=None):
    raw = fetch(JPX_LIST, timeout=60)
    z = zipfile.ZipFile(io.BytesIO(raw))
    ss = [re.sub(r"<[^>]+>", "", m) for m in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    rows = []
    for r in re.findall(r"<row [^>]*>(.*?)</row>", sheet, re.S):
        cells = {}
        for ref, attrs, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>(?:<v>([^<]*)</v>)?', r):
            cells[ref] = ss[int(v)] if 't="s"' in attrs and v else v
        rows.append(cells)
    head = rows[0]
    cols = {head[k]: k for k in head}
    out = []
    for r in rows[1:]:
        code = (r.get(cols.get("コード")) or "").strip()
        mk = r.get(cols.get("市場・商品区分"), "")
        if not code or (market and market not in mk):
            continue
        if "ETF" in mk or "REIT" in mk or "出資証券" in mk:
            continue
        out.append({"code": code, "name": r.get(cols.get("銘柄名")), "market": mk, "industry": r.get(cols.get("33業種区分"))})
    return out, (rows[1].get(cols.get("日付")) if len(rows) > 1 else None)


def load_codes(path):
    out = []
    for row in csv.reader(open(path, encoding="utf-8-sig")):
        if row and re.fullmatch(r"[0-9A-Z]{4}", row[0].strip()):
            out.append({"code": row[0].strip(), "name": row[1].strip() if len(row) > 1 else None})
    return out


def price_stats(code):
    d = json.loads(fetch(CHART.format(c=code)))
    r = d["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    rows = [(dt.datetime.fromtimestamp(t, JST).date().isoformat(), c, v)
            for t, c, v in zip(r.get("timestamp") or [], q["close"], q["volume"]) if c is not None and v is not None]
    if len(rows) < 22:
        return None
    last = rows[-1]
    avg20 = sum(v for _, _, v in rows[-21:-1]) / 20
    return {"base_date": last[0], "close": last[1], "volume": last[2],
            "vol_ratio": round(last[2] / avg20, 2) if avg20 else None,
            "chg_1d_pct": round((last[1] / rows[-2][1] - 1) * 100, 2),
            "chg_5d_pct": round((last[1] / rows[-6][1] - 1) * 100, 2),
            "name": r["meta"].get("longName")}


def disclosure_events(code, days):
    info, page = company_page(code, sleep=0.8)
    since = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    ev, scandal, seen = [], [], set()
    for d in disclosures(page):
        if d["date"] < since or d["category"] == "hotei" or (d["pdf"] and d["pdf"] in seen):
            continue
        seen.add(d["pdf"])
        for lab, pat, _ in EVENTS:
            if re.search(pat, d["title"]):
                ev.append((lab, d))
                break
        if re.search(SCANDAL, d["title"]):
            scandal.append(d)
    return info, ev, scandal


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--codes", help="銘柄コードの CSV(1列目)")
    g.add_argument("--universe", choices=["jpx"], help="JPX の上場銘柄一覧を母集団にする")
    ap.add_argument("--market", help="市場区分で絞る(例: プライム)")
    ap.add_argument("--max", type=int, default=200, help="値動きを取る銘柄の上限(母集団の先頭から。Yahoo への負荷を抑える)")
    ap.add_argument("--top", type=int, default=20, help="開示を取る上位の数")
    ap.add_argument("--days", type=int, default=30, help="開示を見る日数")
    ap.add_argument("--sleep", type=float, default=0.6)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    if a.codes:
        uni, asof = load_codes(a.codes), None
    else:
        uni, asof = load_universe(a.market)
        print(f"母集団: data_j.xlsx {len(uni)} 銘柄(一覧の日付 {asof})", file=sys.stderr)
        uni = uni[: a.max]
    stats = []
    for u in uni:
        try:
            s = price_stats(u["code"])
        except Exception as e:  # noqa: BLE001
            s = None
            print(f"{u['code']}: 株価取得失敗 {e}", file=sys.stderr)
        if s:
            stats.append(dict(u, **{k: v for k, v in s.items() if k != "name"}, name=u.get("name") or s["name"]))
        time.sleep(a.sleep)
    for s in stats:
        sc = 0
        sc += 3 if (s["vol_ratio"] or 0) >= 3 else 2 if (s["vol_ratio"] or 0) >= 2 else 0
        sc += 2 if abs(s["chg_5d_pct"]) >= 10 else 0
        s["score_price"] = sc
    stats.sort(key=lambda s: (s["score_price"], s["vol_ratio"] or 0), reverse=True)
    rows = []
    for s in stats[: a.top]:
        try:
            info, ev, scandal = disclosure_events(s["code"], a.days)
        except Exception as e:  # noqa: BLE001
            info, ev, scandal = {}, [], []
            s["disclosure_error"] = str(e)
        sc_ev = sum(next(p for l, _, p in EVENTS if l == lab) for lab in {lab for lab, _ in ev})
        s["name"] = s.get("name") or info.get("name")
        s["score"] = s["score_price"] + sc_ev
        s["events"] = "; ".join(f"{d['date']} [{lab}] {d['title']}" for lab, d in ev)
        s["event_urls"] = " ".join(d["pdf"] for _, d in ev if d["pdf"])
        s["scandal_flag"] = "要人間レビュー" if scandal else ""
        s["scandal_basis"] = "; ".join(f"{d['date']} {d['title']} {d['pdf']}" for d in scandal)
        s["basis"] = (f"基準日 {s['base_date']} 終値 {s['close']:,}、出来高 {s['volume']:,}(前20日平均の {s['vol_ratio']} 倍)、"
                      f"1日 {s['chg_1d_pct']:+.2f}%、5日 {s['chg_5d_pct']:+.2f}%(Yahoo Finance)")
        rows.append(s)
        time.sleep(a.sleep)
    rows.sort(key=lambda s: s["score"], reverse=True)
    os.makedirs(a.out, exist_ok=True)
    fields = ["code", "name", "market", "score", "score_price", "base_date", "close", "volume", "vol_ratio", "chg_1d_pct",
              "chg_5d_pct", "events", "event_urls", "scandal_flag", "scandal_basis", "basis", "disclosure_error"]
    with open(os.path.join(a.out, "candidates.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    now = dt.datetime.now(JST).isoformat(timespec="minutes")
    md = [f"# 候補リスト({now} 作成)", "",
          f"- 母集団: {'手入力CSV ' + a.codes if a.codes else 'JPX data_j.xlsx(' + str(asof) + ')' + (' ' + a.market if a.market else '') + f' 先頭 {a.max} 銘柄'}。"
          f"値動きを取れた {len(stats)} 銘柄のうち上位 {len(rows)} 銘柄の開示(直近 {a.days} 日)を確認。",
          "- 根拠は事実だけ(株価は Yahoo Finance の日足、開示は JPX 上場会社情報サービスの表題)。値動きは動画の主張にしない(prompts/00)。",
          "- **不祥事フラグは表題のキーワード一致だけ**で、原因・責任の判断ではない。フラグのある銘柄は人間のレビューが必須。", "",
          "| 順位 | コード | 社名 | スコア | 根拠(値動き) | 直近の開示 | 不祥事フラグ |", "|---|---|---|---|---|---|---|"]
    for i, s in enumerate(rows, 1):
        ev = s["events"].replace("; ", "<br>") or "—"
        fl = f"**{s['scandal_flag']}**<br>{s['scandal_basis']}" if s["scandal_flag"] else ""
        md.append(f"| {i} | {s['code']} | {s['name']} | {s['score']} | {s['basis']} | {ev} | {fl} |")
    open(os.path.join(a.out, "candidates.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"出力: {a.out}/candidates.csv, candidates.md({len(rows)} 銘柄)")


if __name__ == "__main__":
    main()
