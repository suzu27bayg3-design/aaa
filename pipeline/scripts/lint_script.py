#!/usr/bin/env python3
"""台本・スライドの機械的な検査(標準ライブラリのみ)。

検査項目:
  E 評価語(割安/割高/買い時/お勧め/目標株価/必ず/確実/爆上げ/狙い目/今がチャンス など)
  E 残った印([未確認] [公開日取得] ○ [保有しています/保有していません])
  W 未確認になりやすい語(過去最高/世界シェア/業界1位/本社/円安の寄与/核融合/独占/唯一 など)。使うなら根拠が要る
  E 免責の有無(読み上げの冒頭・末尾。スライドは表紙・最後)
  W 億円の丸め: --data(extract_tanshin の verified_data.json)を渡すと、台本の「N億円」を百万円の値と照合し、
    四捨五入では合わず切り捨てなら合う数字を「切り捨ての疑い」とする(四捨五入と切り捨ての混在の検出)
  E スライドの 24px 未満のフォント(HTML の style と deck.css の font-size を走査)
  I TTS で読み違えやすい記号(→ △ 〜 ( ) /)、長すぎる文(80字超)
台本の形式: 読み上げ文は行頭の「 から 」まで(prompts/30)。それ以外の行(注記・テロップ指示)は「メタ」として扱い、
評価語がメタにあるだけなら I(情報)にとどめる(例: 「評価語(割安・割高など)は付けない」という注記)。

例:
  python3 lint_script.py narration.md
  python3 lint_script.py narration.md --data extracted/verified_data.json --slides slides/project/slides --css slides/project/deck.css
  python3 lint_script.py narration.md --json lint.json
終了コード: E が1件以上あれば 1。

動作確認: 2026-11-29、浜松ホトニクスの最終台本とスライド32枚で実行(examples/hamamatsu_6965/lint_*.txt)。
"""
import argparse
import glob
import html
import json
import os
import re
import sys

EVAL = [r"割安", r"割高", r"買い時", r"買い場", r"買いです", r"買い推奨", r"売り時", r"お勧め", r"おすすめ", r"オススメ",
        r"推奨銘柄", r"目標株価", r"必ず", r"確実", r"爆上げ", r"爆上がり", r"狙い目", r"今がチャンス", r"儲か", r"有望",
        r"上がるでしょう", r"上昇するでしょう", r"株価は上が", r"注目銘柄", r"仕込み"]
MARKERS = [r"\[未確認\]", r"\[公開日取得\]", r"\[保有しています/保有していません\]", r"○年", r"○月", r"○日", r"○○"]
UNCONF = [r"過去最高", r"世界シェア", r"シェア", r"業界1位", r"業界トップ", r"世界一", r"本社(を置|所在|のある)", r"円安の寄与", r"円安が利益",
          r"核融合", r"独占", r"唯一", r"初めて", r"No\.?1"]
DISC = r"情報提供を目的|情報提供目的"
DISC2 = r"売買を勧めるものではありません|売買推奨ではありません"
TTS = [("→", "矢印は読まれない/誤読"), ("△", "△は「マイナス」と書く"), ("〜", "範囲は「から」と書く"), ("（", "括弧書きは読み上げに入れない"),
       ("(", "括弧書きは読み上げに入れない"), ("／", "スラッシュは読まれない"), ("/", "スラッシュは読まれない")]


def narration_parts(text):
    lines = text.splitlines()
    read, meta, inq = [], [], False
    for i, l in enumerate(lines, 1):
        s = l.strip()
        if s.startswith("「"):
            inq = True
        (read if inq else meta).append((i, l))
        if inq and s.endswith("」"):
            inq = False
    return read, meta


def slide_texts(d):
    out = []
    for p in sorted(glob.glob(os.path.join(d, "*.html"))):
        h = open(p, encoding="utf-8").read()
        aside = " ".join(re.findall(r"<aside>(.*?)</aside>", h, re.S))
        body = re.sub(r"<aside>.*?</aside>", " ", h, flags=re.S)
        body = re.sub(r"<svg.*?</svg>", " ", body, flags=re.S)
        vis = html.unescape(re.sub(r"<[^>]+>", " ", body))
        out.append((os.path.basename(p), vis, aside, h))
    return out


def find(pats, text):
    return [(m.group(0), m.start()) for p in pats for m in re.finditer(p, text)]


def data_values(path):
    """verified_data.json → 百万円の値の集合(各期の値と、同じ項目の期間差)。"""
    d = json.load(open(path, encoding="utf-8"))
    per = d.get("periods", d)
    vals = set()
    bykey = {}
    for fy, kv in per.items():
        for k, rec in kv.items():
            v = rec["v"] if isinstance(rec, dict) else rec
            if isinstance(v, int) and abs(v) >= 100:
                vals.add(abs(v))
                bykey.setdefault(k, []).append(v)
    for k, vs in bykey.items():
        for a in vs:
            for b in vs:
                if a != b:
                    vals.add(abs(a - b))
    return vals


def rounding_check(read_text, vals):
    res = []
    for m in re.finditer(r"([0-9][0-9,]*)億", read_text):
        x = int(m.group(1).replace(",", ""))
        r_ok = any(round(v / 100) == x for v in vals)
        f_ok = any(v // 100 == x for v in vals)
        if r_ok:
            continue
        res.append((m.group(0), "切り捨ての疑い(四捨五入で一致する値がデータに無く、切り捨てなら一致する値がある。偶然の一致もありうるので手で確認)" if f_ok else "データと照合できない(手で確認)"))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("narration", nargs="?")
    ap.add_argument("--slides", help="スライド HTML のフォルダ")
    ap.add_argument("--css", help="deck.css(font-size の走査)")
    ap.add_argument("--data", help="verified_data.json(丸めの照合)")
    ap.add_argument("--json")
    a = ap.parse_args()
    F = []  # (level, where, msg)

    if a.narration:
        text = open(a.narration, encoding="utf-8").read()
        read, meta = narration_parts(text)
        rtext = "\n".join(l for _, l in read)
        for i, l in read:
            neg = re.search(r"(判断できません|付けません|使いません|ではありません|しません)", l)
            for w, _ in find(EVAL, l):
                F.append(("W" if neg else "E", f"台本 l.{i}",
                          f"評価語「{w}」(読み上げ文{'。否定の文脈に見えるが、評価語自体を避けられないか確認' if neg else ''})"))
            for w, _ in find(UNCONF, l):
                F.append(("W", f"台本 l.{i}", f"未確認になりやすい語「{w}」(根拠を確認)"))
            for w, why in TTS:
                if w in l:
                    F.append(("I", f"台本 l.{i}", f"TTS: 「{w}」 {why}"))
            for sent in re.split(r"[。」]", l):
                if len(sent.strip("「 ")) > 80:
                    F.append(("I", f"台本 l.{i}", f"長い文({len(sent.strip('「 '))}字)"))
        for i, l in meta:
            for w, _ in find(EVAL, l):
                F.append(("I", f"台本 l.{i}", f"評価語「{w}」がメタ行にある(注記なら可。テロップ・タイトル・サムネなら E)"))
            negated = re.search(r"(付けない|使わない|書かない|入れない|避ける)", l)
            if re.search(r"\*\*(タイトル|テロップ)\*\*|^#|サムネ", l) and not negated:
                for w, _ in find(EVAL, l):
                    F.append(("E", f"台本 l.{i}", f"評価語「{w}」がタイトル/テロップ/サムネにある"))
        for i, l in read + meta:
            for w, _ in find(MARKERS, l):
                F.append(("E" if (i, l) in read else "W", f"台本 l.{i}", f"残った印「{w}」"))
        if read:
            first = " ".join(l for _, l in read[:12])
            last = " ".join(l for _, l in read[-12:])
            for nm, seg in (("冒頭", first), ("末尾", last)):
                if not (re.search(DISC, seg) and re.search(DISC2, seg)):
                    F.append(("E", "台本", f"{nm}の読み上げに免責(情報提供目的・売買を勧めない)が無い"))
        if a.data:
            for w, msg in rounding_check(rtext, data_values(a.data)):
                F.append(("W" if "切り捨て" in msg else "I", "台本", f"丸め: 「{w}」 {msg}"))

    if a.slides:
        sl = slide_texts(a.slides)
        for name, vis, aside, h in sl:
            for w, _ in find(EVAL, vis):
                F.append(("E", name, f"評価語「{w}」(画面)"))
            for w, _ in find(UNCONF, vis):
                F.append(("W", name, f"未確認になりやすい語「{w}」(画面)"))
            for w, _ in find(MARKERS, vis + aside):
                F.append(("E", name, f"残った印「{w}」"))
            for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", h):
                if float(m.group(1)) < 24:
                    F.append(("E", name, f"font-size {m.group(1)}px(最小24px)"))
            if "<aside>" not in h:
                F.append(("W", name, "話者メモ <aside> が無い"))
        allvis = {n: v for n, v, _, _ in sl}
        for key in ("cover.html", "closing.html"):
            if key in allvis and not (re.search(DISC, allvis[key]) or re.search(r"売買推奨ではありません", allvis[key])):
                F.append(("E", key, "免責(情報提供目的/売買推奨ではありません)が画面に無い"))
    if a.css:
        css = open(a.css, encoding="utf-8").read()
        for m in re.finditer(r"([^{}]+)\{[^}]*?font-size\s*:\s*(\d+(?:\.\d+)?)px", css):
            if float(m.group(2)) < 24:
                F.append(("E", "deck.css", f"{m.group(1).strip()[:60]}: font-size {m.group(2)}px(最小24px)"))

    order = {"E": 0, "W": 1, "I": 2}
    F.sort(key=lambda x: order[x[0]])
    n = {k: sum(1 for f in F if f[0] == k) for k in "EWI"}
    print(f"# lint 結果: E {n['E']} / W {n['W']} / I {n['I']}")
    for lv, where, msg in F:
        print(f"{lv}  {where}: {msg}")
    if a.json:
        json.dump([{"level": lv, "where": w, "msg": m} for lv, w, m in F], open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if n["E"] else 0)


if __name__ == "__main__":
    main()
