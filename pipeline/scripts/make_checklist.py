#!/usr/bin/env python3
"""人間の承認用チェックリストを自動で埋める(prompts/50、checklists/publish_checklist.md の形)。

自動で埋める項目:
  1. 残った印([公開日取得] [未確認] ○ [保有しています/保有していません])の件数と行
  2. 読み上げ文の数字の一覧(億円は verified_data の百万円の値から四捨五入で再現できるか)
  3. 未確認になりやすい語・評価語・TTS の注意(lint_script.py と同じ規則)
  4. 免責(読み上げの冒頭・末尾、スライドの表紙・最後)、保有開示が config の方針どおりか
  5. スライド: deck.json の order 順に連結した <aside> が台本の読み上げ文と一致するか(スライドごと)、24px 未満のフォント
  6. 尺の概算(文字数 ÷ 300字/分)
  7. 不祥事フラグ(config の scandal_flag か candidates.csv)が立っていれば追加チェック
人が埋める項目(論旨・帰属・物差し・最終判断・承認者)は空欄の □ で出す。

例:
  python3 make_checklist.py --config work/6965/config.json --data work/6965/extracted/verified_data.json \
      --narration work/6965/narration_final.md --slides work/6965/slides/project --out work/6965/publish_checklist.md

動作確認: 2026-11-29、浜松ホトニクスの最終台本・スライド32枚で実行(examples/hamamatsu_6965/publish_checklist.md)。
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lint_script as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def norm(s):
    return re.sub(r"\s", "", s.replace("「", "").replace("」", ""))


def aside_check(project, read_text):
    order = json.load(open(os.path.join(project, "deck.json"), encoding="utf-8"))["order"]
    full = norm(read_text)
    pos, rows = 0, []
    for sid in order:
        p = os.path.join(project, "slides", sid + ".html")
        if not os.path.exists(p):
            rows.append((sid, "ファイルなし"))
            continue
        h = open(p, encoding="utf-8").read()
        a = re.findall(r"<aside>(.*?)</aside>", h, re.S)
        if not a:
            rows.append((sid, "aside なし"))
            continue
        t = norm(a[0])
        k = full.find(t, pos)
        if k == pos:
            rows.append((sid, "一致"))
            pos += len(t)
        elif k > pos:
            rows.append((sid, f"不一致(台本の {pos}〜{k} 字目の {k - pos} 字が、どのスライドにも無い)"))
            pos = k + len(t)
        else:
            rows.append((sid, "不一致(台本に同じ文が見つからない)"))
    rest = len(full) - pos
    return rows, rest, len(full)


def numbers(read):
    out = []
    pat = re.compile(r"(約)?([0-9][0-9,]*(?:\.[0-9]+)?)(億円|億|百万円|円|%|％|倍|割)")
    for i, l in read:
        for m in pat.finditer(l):
            out.append((i, m.group(0), m.group(2), m.group(3)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--data", help="verified_data.json")
    ap.add_argument("--narration", required=True)
    ap.add_argument("--slides", help="スライドの project フォルダ(deck.json と slides/)")
    ap.add_argument("--candidates", help="candidates.csv(不祥事フラグの確認)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    text = open(a.narration, encoding="utf-8").read()
    read, meta = L.narration_parts(text)
    rtext = "\n".join(l for _, l in read)
    vals = L.data_values(a.data) if a.data else set()
    fvals = set()
    if a.data:
        for kv in json.load(open(a.data, encoding="utf-8"))["periods"].values():
            for rec in kv.values():
                if isinstance(rec.get("v"), (int, float)):
                    fvals.add(round(abs(rec["v"]), 2))
            # よく使う比率(算出)も照合の対象にする: 粗利率・販管費率・セグメント利益率・売上構成比
            g = lambda k: (kv.get(k) or {}).get("v")  # noqa: E731
            ns = g("net_sales")
            if ns:
                for k in ("gross_profit", "sga_total"):
                    if g(k):
                        fvals.add(round(abs(g(k)) / ns * 100, 1))
                for k in kv:
                    if k.startswith("seg:") and k.endswith(":external") and g(k):
                        fvals.add(round(g(k) / ns * 100, 1)); fvals.add(round(g(k) / ns * 100))
                        pr = g(k.replace(":external", ":profit"))
                        if pr is not None:
                            fvals.add(round(abs(pr) / g(k) * 100, 1))

    out = []
    w = out.append
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat(timespec="minutes")
    w(f"# 公開前チェックリスト: {cfg.get('title')}")
    w("")
    w(f"- 銘柄: {cfg.get('company')}({cfg.get('code')}) / 決算: {cfg.get('fiscal_period')}(短信 {cfg.get('tanshin_published')} 公表) / 株価の基準日: {cfg.get('price_base_date')} / 公開予定: {cfg.get('publish_date')}")
    w(f"- 保有開示の方針: {cfg.get('holding_disclosure')} / ナレーション: {cfg.get('narration_mode')} / 不祥事フラグ: {'あり' if cfg.get('scandal_flag') else 'なし(config)'}")
    w(f"- 自動記入: scripts/make_checklist.py({now})。台本: `{a.narration}`、データ: `{a.data}`、スライド: `{a.slides}`")
    w("- 記入のしかた: 自動の結果を見て、各行の □ を ☑ にするか「対応: …」を書く。**自動で OK でも、人が見て判断する**(機械は見落としやすいものを並べるだけ)。")
    w("")
    w("## 承認")
    w("- 承認者: ")
    w("- 承認日時: ")
    w("- 判断: □ 公開してよい(private でアップロード → Studio で確認 → 人が公開) □ 差し戻し(理由: )")
    w("")

    # 1 印
    w("## A. 自動: 残った印")
    hits = [(i, x) for i, l in read + meta for x, _ in L.find(L.MARKERS, l)]
    if hits:
        w("| 行 | 印 | 読み上げ文か |\n|---|---|---|")
        rset = {i for i, _ in read}
        for i, x in hits:
            w(f"| l.{i} | {x} | {'**読み上げ(要対応)**' if i in rset else 'メタ(注記・凡例なら可)'} |")
    else:
        w("- 残った印なし")
    w("- □ 読み上げ文に印が残っていない")
    w("")

    # 2 数字
    w("## B. 自動: 読み上げ文の数字の一覧")
    w("億円は verified_data の百万円の値(各期の値と期間差)から四捨五入で再現できるかを見る。% ・円・倍は、データに同じ値があるか(無ければ算出値。式を確認)。")
    w("")
    w("| 行 | 表記 | 自動判定 | 人の確認 |\n|---|---|---|---|")
    for i, s, v, u in numbers(read):
        x = float(v.replace(",", ""))
        if u in ("億円", "億") and vals:
            xi = int(x) if x.is_integer() else None
            if xi is not None and any(round(t / 100) == xi for t in vals):
                j = "四捨五入で再現できる"
            elif xi is not None and any(t // 100 == xi for t in vals):
                j = "**切り捨ての疑い**(データに無い項目なら誤検出。原本で確認)"
            else:
                j = "データに無い(算出値か、抽出対象外の項目。要確認)"
        elif u in ("%", "％", "倍", "円") and fvals:
            j = "データに同じ値あり" if round(x, 2) in fvals else "算出値か抽出対象外(式・原本を確認)"
        else:
            j = "—"
        w(f"| l.{i} | {s} | {j} | □ |")
    w("")

    # 3 語
    w("## C. 自動: 未確認になりやすい語・評価語")
    rows = []
    for i, l in read:
        for x, _ in L.find(L.UNCONF, l):
            rows.append((f"l.{i}", "未確認になりやすい語", x, l.strip()[:60]))
        for x, _ in L.find(L.EVAL, l):
            rows.append((f"l.{i}", "**評価語**", x, l.strip()[:60]))
    if rows:
        w("| 行 | 種類 | 語 | 文(先頭60字) | 根拠の確認 |\n|---|---|---|---|---|")
        for r in rows:
            w(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | □ |")
    else:
        w("- 該当なし")
    w("- □ 未確認の事項(過去最高・シェア・本社所在国・報道だけの要因など)を、根拠なしに使っていない")
    w("- □ 評価語(割安・割高・買い・お勧め・目標株価・必ず・確実など)を、タイトル・サムネ・テロップ・読み上げで使っていない")
    w("")

    # 4 免責・保有
    w("## D. 自動: 免責と保有開示")
    first = " ".join(l for _, l in read[:12])
    last = " ".join(l for _, l in read[-12:])
    ok1 = bool(re.search(L.DISC, first) and re.search(L.DISC2, first))
    ok2 = bool(re.search(L.DISC, last) and re.search(L.DISC2, last))
    base_ok = cfg.get("price_base_date") and (cfg["price_base_date"].replace("-", "年", 1).replace("-", "月") in last.replace("年0", "年").replace("月0", "月") or re.search(r"\d{4}年\d{1,2}月\d{1,2}日の終値", last))
    w(f"- 冒頭の読み上げの免責: {'あり' if ok1 else '**なし**'} □")
    w(f"- 末尾の読み上げの免責: {'あり' if ok2 else '**なし**'} □")
    w(f"- 末尾の基準日(株価): {'あり' if base_ok else '**見つからない**'} □")
    w(f"- 末尾の「予想は将来を保証しない」: {'あり' if re.search('保証するものではありません|約束されたものではありません', last) else '**なし**'} □")
    hold = re.search(r"保有しています|保有していません", rtext)
    pol = cfg.get("holding_disclosure", "")
    if pol == "非開示":
        w(f"- 保有開示: 方針は非開示。読み上げに保有の記述: {'**あり(方針と違う)**' if hold else 'なし(方針どおり)'} □")
    else:
        w(f"- 保有開示: 方針は「{pol}」。読み上げに保有の記述: {'あり' if hold else '**なし(方針と違う)**'} □")
    w("- □ 概要欄: 全数字の出典URL、計算の注記、基準日、株価の出典、「個別の売買に関するご質問にはお答えできません」(templates/description_disclaimer.md)")
    if cfg.get("narration_mode") == "合成":
        w("- □ 概要欄に「ナレーションは合成音声です」。YouTube Studio の「改変または合成されたコンテンツ」の申告を人が判断した(README §7。公式ページは未確認)")
    w("")

    # 5 スライド
    if a.slides:
        w("## E. 自動: スライド")
        rows, rest, total = aside_check(a.slides, rtext)
        ok = sum(1 for _, r in rows if r == "一致")
        w(f"- 話者メモ(<aside>)の連結と台本の読み上げ文: {ok}/{len(rows)} 枚が一致。台本 {total} 字のうち、スライドに無い残り {rest} 字。")
        bad = [(s, r) for s, r in rows if r != "一致"]
        if bad:
            w("| スライド | 結果 |\n|---|---|")
            for s, r in bad:
                w(f"| {s} | {r} |")
        small = []
        for name, vis, aside, h in L.slide_texts(os.path.join(a.slides, "slides")):
            for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", h):
                if float(m.group(1)) < 24:
                    small.append((name, m.group(1)))
            for x, _ in L.find(L.EVAL, vis):
                small.append((name, f"評価語 {x}"))
        css = os.path.join(a.slides, "deck.css")
        if os.path.exists(css):
            for m in re.finditer(r"([^{}]+)\{[^}]*?font-size\s*:\s*(\d+(?:\.\d+)?)px", open(css, encoding="utf-8").read()):
                if float(m.group(2)) < 24:
                    small.append(("deck.css " + m.group(1).strip()[:40], m.group(2)))
        w(f"- 24px 未満のフォント・画面の評価語: {len(small)} 件" + ("" if not small else ": " + "、".join(f"{a_}({b})" for a_, b in small)))
        allv = {n: v for n, v, _, _ in L.slide_texts(os.path.join(a.slides, "slides"))}
        for k in ("cover.html", "closing.html"):
            if k in allv:
                w(f"- {k} の免責: {'あり' if re.search('売買推奨ではありません|情報提供', allv[k]) else '**なし**'} □")
        w("- □ 描画の検証(prompts/43。はみ出し・重なり・y 920 以内・本番フォント)を確認した")
        w("")

    # 6 尺
    n = len(norm(rtext))
    nnum = len(re.findall(r"[0-9][0-9,\.]*", rtext))
    w("## F. 自動: 尺の概算")
    w(f"- 読み上げ文 {n:,} 字、数字の表記 {nnum} か所。300字/分で約 {n / 300:.1f} 分、350字/分で約 {n / 350:.1f} 分(数字の読み上げで延びる)。")
    w("- □ 収録(または TTS 生成)後の実測で、台本の時刻の表と概要欄のチャプターを直した")
    w("")

    # 7 人の確認(機械で判定できない)
    w("## G. 人(と Opus の補記)が判断する項目")
    for item in open(os.path.join(HERE, "..", "checklists", "publish_checklist.md"), encoding="utf-8").read().split("<!-- MANUAL -->")[1].strip().splitlines():
        w(item)
    w("")

    # 8 不祥事
    flag = bool(cfg.get("scandal_flag"))
    if a.candidates and os.path.exists(a.candidates):
        for r in csv.DictReader(open(a.candidates, encoding="utf-8-sig")):
            if r.get("code") == str(cfg.get("code")) and r.get("scandal_flag"):
                flag = True
                w(f"> candidates.csv の不祥事フラグ: {r.get('scandal_basis')}")
    if flag:
        w("## H. 不祥事銘柄の追加チェック(必須)")
        w(open(os.path.join(HERE, "..", "checklists", "publish_checklist_scandal_addon.md"), encoding="utf-8").read().split("<!-- ITEMS -->")[1].strip())
    open(a.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"出力: {a.out}")


if __name__ == "__main__":
    main()
