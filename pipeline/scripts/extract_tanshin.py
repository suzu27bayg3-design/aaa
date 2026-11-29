#!/usr/bin/env python3
"""決算短信(pdftotext -layout のテキスト)→ verified_data 形式の Markdown と JSON。

抽出する項目:
  サマリー(売上高・営業利益・経常利益・純利益・各前期比・EPS・ROE・自己資本比率・総資産・純資産・BPS・CF・配当・次期予想)
  損益計算書(売上原価・売上総利益・販管費とその明細(研究開発費など))
  CF計算書(有形固定資産の取得による支出・のれん償却額・自己株式の取得・配当金の支払額)
  セグメント(外部売上高・セグメント利益・調整額・全社費用・のれん償却額)、想定為替レート、経営成績の要因文
設計:
  - 1つの短信から「当期」と「前期」の2期を取る。複数の短信を渡すと期ごとに統合し、
    新しい短信の前期欄と古い短信の当期欄が違う項目は「組替えの可能性・要確認」として両方を残す。
  - 取れなかった項目は null にし、Markdown では空欄+「要確認」と出す。推測で埋めない。
  - 抽出は書式に依存する(浜松ホトニクスの3短信で確認)。別の会社では「要確認」が増える想定。
  - --list に fetch_tanshin.py の JSON を渡すと、サマリー項目を JPX の iXBRL(タグ付きの値)と照合する。
  - --compare に期待値 JSON を渡すと、一致率と不一致項目を出す(手作業データとの照合用)。

例:
  python3 extract_tanshin.py src/*.txt --out extracted --list src/tanshin_list.json
  python3 extract_tanshin.py src/*.txt --out extracted --compare expected.json

動作確認: 2026-11-29、浜松ホトニクスの FY2026/FY2025/FY2024 短信で実行(examples/hamamatsu_6965/)。
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

Z2H = str.maketrans("０１２３４５６７８９．，", "0123456789.,")
NUM = re.compile(r"△?\d[\d,]*(?:\.\d+)?|－|―|—")


def num(tok):
    if tok in ("－", "―", "—", "-"):
        return None
    neg = tok.startswith("△")
    v = float(tok.lstrip("△").replace(",", ""))
    v = -v if neg else v
    return int(v) if v.is_integer() and "." not in tok else v


def nums(line):
    """行の数値トークン(年度表記を除く)。"""
    line = line.translate(Z2H)
    line = re.sub(r"\d{4}年\s*\d{1,2}月期(（予想）)?", " ", line)
    line = re.sub(r"(\d+)円(\d+)銭", r"\1.\2", line)
    return [num(t) for t in NUM.findall(line)]


def fy_label(s):
    m = re.search(r"(\d{4})年\s*(\d{1,2})月期", s.translate(Z2H))
    return f"{m.group(1)}年{int(m.group(2))}月期" if m else None


def section(lines, start_pat, end_pat, start=0):
    """start_pat に一致する行から end_pat の手前まで(行番号付き)。"""
    T = [l.translate(Z2H) for l in lines]  # 全角数字を半角にしてから探す(会社により（1）と（１）が混在)
    s = next((i for i in range(start, len(T)) if re.search(start_pat, T[i]) and "…" not in T[i]), None)
    if s is None:
        return []
    e = next((i for i in range(s + 1, len(T)) if re.search(end_pat, T[i])), len(T))
    return [(i, lines[i]) for i in range(s, e)]


class Extractor:
    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        self.lines = open(path, encoding="utf-8").read().splitlines()
        self.cur = fy_label(" ".join(self.lines[:3]))
        self.prev = None
        self.data = {}   # fy -> {key: {"v":..., "src": "file l.N"}}
        self.issues = []
        self.text = {}

    def put(self, fy, key, v, ln):
        if fy is None or v is None:
            return
        self.data.setdefault(fy, {})[key] = {"v": v, "src": f"{self.name} l.{ln + 1}"}

    # ---------- サマリー ----------
    def summary(self):
        L = self.lines
        blk = section(L, r"（1）連結経営成績", r"（2）連結財政状態")
        rows = [(i, l) for i, l in blk if re.match(r"\s*\d{4}年\s*\d{1,2}月期", l.translate(Z2H))]
        pl = [(i, l) for i, l in rows if len(nums(l)) >= 8]
        per = [(i, l) for i, l in rows if 3 <= len(nums(l)) < 8]
        if len(pl) >= 2:
            self.prev = fy_label(pl[1][1])
        keys = ["net_sales", "net_sales_yoy", "operating_income", "operating_income_yoy",
                "ordinary_income", "ordinary_income_yoy", "net_income_parent", "net_income_parent_yoy"]
        for i, l in pl[:2]:
            for k, v in zip(keys, nums(l)[:8]):
                self.put(fy_label(l), k, v, i)
        for i, l in per[:2]:
            n = nums(l)
            for k, v in zip(["eps", "eps_diluted", "roe", "ordinary_income_to_assets", "operating_margin"], n):
                self.put(fy_label(l), k, v, i)
        blk = section(L, r"（2）連結財政状態", r"（3）連結キャッシュ")
        for i, l in blk:
            if re.match(r"\s*\d{4}年", l.translate(Z2H)) and len(nums(l)) == 4:
                for k, v in zip(["total_assets", "net_assets", "equity_ratio", "bps"], nums(l)):
                    self.put(fy_label(l), k, v, i)
        blk = section(L, r"（3）連結キャッシュ", r"2[．.]配当の状況")
        for i, l in blk:
            if re.match(r"\s*\d{4}年", l.translate(Z2H)) and len(nums(l)) == 4:
                for k, v in zip(["cf_operating", "cf_investing", "cf_financing", "cash_end"], nums(l)):
                    self.put(fy_label(l), k, v, i)
        blk = section(L, r"2[．.]配当の状況", r"3[．.].*業績予想|※\s*注記事項|個別業績の概要")
        for i, l in blk:
            t = l.translate(Z2H)
            if not re.match(r"\s*\d{4}年", t):
                continue
            n = nums(l)  # [Q1, Q2, Q3, 期末, 合計, 総額, 性向, DOE] (－ は None)
            fy = fy_label(l)
            if "予想" in t:
                fy = "forecast"
                for k, v in zip(["fc_dividend_q2", "fc_dividend_year_end", "fc_dividend_annual"], [n[1], n[3], n[4]] if len(n) >= 5 else []):
                    self.put("forecast", k, v, i)
                if len(n) >= 6:
                    self.put("forecast", "fc_payout_ratio", n[-1], i)
                continue
            if len(n) >= 7:
                parts = [x for x in n[:4] if isinstance(x, (int, float))]
                if n[4] is None or abs(sum(parts) - n[4]) > 0.01:
                    self.issues.append(f"{fy} 配当: 四半期ごとの和と年間合計が合わない(l.{i + 1})。列の対応は要確認")
                    continue
                for k, v in zip(["dividend_q2", "dividend_year_end", "dividend_annual", "dividend_total", "payout_ratio", "doe"],
                                [n[1], n[3], n[4], n[5], n[6], n[7] if len(n) > 7 else None]):
                    self.put(fy, k, v, i)
        blk = section(L, r"3[．.].*業績予想", r"※\s*注記事項|個別業績の概要")
        for i, l in blk:
            if re.match(r"\s*通期", l):
                n = nums(l)
                for k, v in zip(["fc_net_sales", "fc_net_sales_yoy", "fc_operating_income", "fc_operating_income_yoy",
                                 "fc_ordinary_income", "fc_ordinary_income_yoy", "fc_net_income_parent",
                                 "fc_net_income_parent_yoy", "fc_eps"], n):
                    self.put("forecast", k, v, i)
        for i, l in enumerate(L):
            t = re.sub(r"\s", "", (l + (L[i + 1] if i + 1 < len(L) else "")).translate(Z2H))
            m = re.search(r"1米ドル(\d+(?:\.\d+)?)円", t)
            if m and "米ドル" in l:
                self.put("forecast", "fx_usd", float(m.group(1)), i)
                m2 = re.search(r"1ユーロ(\d+(?:\.\d+)?)円", t)
                if m2:
                    self.put("forecast", "fx_eur", float(m2.group(1)), i)
                break

    # ---------- 損益計算書 ----------
    def income_statement(self):
        L = self.lines
        s = next((i for i, l in enumerate(L) if "（連結損益計算書）" in l and "…" not in l), None)
        if s is None:
            self.issues.append("連結損益計算書が見つからない")
            return
        in_sga = False
        sga = {}
        for i in range(s, min(s + 80, len(L))):
            l = L[i]
            label = l.strip().split("  ")[0].strip()
            n = nums(l)
            if label.startswith("販売費及び一般管理費") and not n:
                in_sga = True
                continue
            if in_sga and label.startswith("販売費及び一般管理費合計"):
                self.put(self.prev, "sga_total", n[0], i); self.put(self.cur, "sga_total", n[1] if len(n) > 1 else None, i)
                in_sga = False
                continue
            if label.startswith("販売費及び一般管理費") and len(n) == 2:  # 明細なしで合計だけの書式
                self.put(self.prev, "sga_total", n[0], i); self.put(self.cur, "sga_total", n[1], i)
                continue
            if in_sga and len(n) == 2 and label:
                sga[label] = (n, i)
                continue
            for lab, key in (("売上原価", "cost_of_sales"), ("売上総利益", "gross_profit"), ("営業利益", "operating_income_pl")):
                if label == lab and len(n) == 2:
                    self.put(self.prev, key, n[0], i); self.put(self.cur, key, n[1], i)
            if label.startswith("営業利益") or label.startswith("営業損失"):
                break
        for lab, (n, i) in sga.items():
            self.put(self.prev, "sga:" + lab, n[0], i); self.put(self.cur, "sga:" + lab, n[1], i)
        if not sga:
            self.issues.append("販管費の明細が損益計算書に無い(注記にある可能性。要確認)")

    # ---------- CF計算書 ----------
    def cash_flow(self):
        L = self.lines
        s = next((i for i, l in enumerate(L) if re.search(r"（４）連結キャッシュ・フロー計算書|連結キャッシュ・フロー計算書", l) and "…" not in l and i > 200), None)
        if s is None:
            self.issues.append("CF計算書が見つからない")
            return
        want = {"有形固定資産の取得による支出": "capex_tangible", "無形固定資産の取得による支出": "capex_intangible",
                "のれん償却額": "goodwill_amortization", "減価償却費": "depreciation_cf",
                "自己株式の取得による支出": "treasury_purchase", "配当金の支払額": "dividends_paid"}
        got = set()
        for i in range(s, min(s + 120, len(L))):
            label = L[i].strip().split("  ")[0].strip()
            n = nums(L[i])
            if label in want and label not in got and len(n) == 2:
                got.add(label)
                self.put(self.prev, want[label], n[0], i); self.put(self.cur, want[label], n[1], i)

    # ---------- セグメント ----------
    def segment_names(self):
        blk = section(self.lines, r"（1）当期の経営成績の概況", r"（2）当期の財政状態の概況")
        names = [m.group(1) for _, l in blk for m in [re.match(r"\s*［(.+?)］", l)] if m]
        return names

    def segments(self):
        L = self.lines
        names = self.segment_names()
        rep = [n for n in names if not n.startswith("その他")]
        has_other = any(n.startswith("その他") for n in names)
        self.text["segment_names"] = names
        starts = [i for i, l in enumerate(L) if re.search(r"（セグメント情報等(の注記)?）|【セグメント情報】", l) and "…" not in l]
        if not starts or not rep:
            self.issues.append("セグメント情報が見つからない(または事業名を本文から取れない)")
            return
        s0 = starts[-1]
        marks = [(i, "prev" if "前連結会計年度" in L[i] else "cur") for i in range(s0, min(s0 + 250, len(L)))
                 if re.search(r"(前|当)連結会計年度（自", L[i])]
        exp = len(rep) + 1 + (1 if has_other else 0) + 1 + 1 + 1  # 報告セグメント, 計, その他, 合計, 調整額, 連結
        if not has_other:
            exp = len(rep) + 1 + 1 + 1
        for k, (mi, which) in enumerate(marks[:2]):
            fy = self.prev if which == "prev" else self.cur
            end = marks[k + 1][0] if k + 1 < len(marks) else min(mi + 80, len(L))
            rows = {}
            for lab, key in (("外部顧客への売", "external"), ("セグメント利益", "profit"), ("のれん償却額", "goodwill")):
                for i in range(mi, end):
                    if L[i].strip().startswith(lab):
                        n = nums(L[i])
                        j = i
                        while len(n) < exp - 1 and j < i + 2:
                            j += 1
                            n = nums(L[j])
                        rows[key] = (n, j)
                        break
            for key, (n, j) in rows.items():
                # 「－」は None として数えている。列数が期待と違えば要確認
                if len(n) != exp:
                    self.issues.append(f"{fy} セグメント {key}: 列数 {len(n)}(期待 {exp})。列の対応は要確認(l.{j + 1})")
                    continue
                for nm, v in zip(rep, n[: len(rep)]):
                    self.put(fy, f"seg:{nm}:{key}", v, j)
                if has_other:
                    self.put(fy, f"seg:その他:{key}", n[len(rep) + 1], j)
                self.put(fy, f"seg:調整額:{key}", n[-2], j)
                self.put(fy, f"seg:連結:{key}", n[-1], j)
            for i in range(end, min(end + 40, len(L)) if k + 1 >= len(marks) else marks[k + 1][0]):
                pass
            # 全社費用(注記)
            for i in range(mi, min((marks[k + 1][0] if k + 1 < len(marks) else mi + 90), len(L))):
                t = (L[i] + L[i + 1] if i + 1 < len(L) else L[i]).replace(" ", "")
                m = re.search(r"全社費用(△?[\d,]+)百万円", t)
                if m:
                    self.put(fy, "corporate_expenses", num(m.group(1)), i)
                    break

    # ---------- 要因文 ----------
    def factors(self):
        blk = section(self.lines, r"（1）当期の経営成績の概況", r"（2）当期の財政状態の概況")
        cur, out = "全体", {}
        for i, l in blk[1:]:
            m = re.match(r"\s*［(.+?)］", l)
            if m:
                cur = m.group(1)
                continue
            s = l.strip()
            if not s or re.match(r"^-\s*\d+\s*-$", s) or "決算短信" in s:
                continue
            out.setdefault(cur, []).append((i, s))
        self.text["factors"] = {k: {"text": "".join(s for _, s in v), "src": f"{self.name} l.{v[0][0] + 1}-{v[-1][0] + 1}"}
                                for k, v in out.items()}

    def run(self):
        self.summary()
        if not self.cur or not self.prev:
            self.issues.append("サマリーの年度が取れない(要確認)")
        self.income_statement()
        self.cash_flow()
        self.segments()
        self.factors()
        return self


# ---------------------------------------------------------------
LABELS = [
    ("net_sales", "売上高"), ("net_sales_yoy", "売上高 前期比(%)"), ("cost_of_sales", "売上原価"),
    ("gross_profit", "売上総利益"), ("sga_total", "販売費及び一般管理費"), ("sga:研究開発費", "うち研究開発費"),
    ("sga:給料", "うち給料"), ("sga:賞与引当金繰入額", "うち賞与引当金繰入額"), ("sga:減価償却費", "うち減価償却費"),
    ("operating_income", "営業利益"), ("operating_income_yoy", "営業利益 前期比(%)"), ("operating_margin", "営業利益率(%)"),
    ("ordinary_income", "経常利益"), ("net_income_parent", "親会社株主に帰属する当期純利益"),
    ("eps", "1株当たり当期純利益(円)"), ("roe", "ROE(%)"), ("equity_ratio", "自己資本比率(%)"),
    ("total_assets", "総資産"), ("net_assets", "純資産"), ("bps", "1株当たり純資産(円)"),
    ("cf_operating", "営業CF"), ("cf_investing", "投資CF(合計。設備投資ではない)"), ("cf_financing", "財務CF"),
    ("cash_end", "現金及び現金同等物 期末"), ("capex_tangible", "有形固定資産の取得による支出(設備投資)"),
    ("goodwill_amortization", "のれん償却額(CF計算書)"), ("treasury_purchase", "自己株式の取得による支出"),
    ("dividends_paid", "配当金の支払額"), ("dividend_annual", "年間配当(円)"), ("dividend_q2", "中間配当(円)"),
    ("dividend_year_end", "期末配当(円)"), ("payout_ratio", "配当性向(%)"), ("corporate_expenses", "全社費用(セグメント注記)"),
]
REQUIRED = [k for k, _ in LABELS if not k.startswith("sga:")]


def merge(exs):
    """期ごとに統合。同じ期の値が複数の短信にあれば、新しい短信の値を使う(株式分割の遡及修正やセグメントの組替えを反映するため)。
    違いは conflicts に両方の値と出典を残し、人が判断する。"""
    merged, conflicts = {}, []
    for ex in sorted(exs, key=lambda e: e.cur or ""):
        for fy, kv in ex.data.items():
            for k, rec in kv.items():
                own = (fy == ex.cur) or fy == "forecast"
                tgt = merged.setdefault(fy if fy != "forecast" else f"forecast({ex.cur}発表)", {})
                if k not in tgt:
                    tgt[k] = dict(rec, own=own)
                else:
                    # 新しい短信(前期欄は株式分割・組替えの反映後)の値を優先し、違いは conflicts に残す
                    old = tgt[k]
                    if old["v"] != rec["v"]:
                        conflicts.append({"fy": fy, "key": k, "values": [(old["v"], old["src"]), (rec["v"], rec["src"])],
                                          "used": rec["src"]})
                    tgt[k] = dict(rec, own=own, also=old)
    return merged, conflicts


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:,.2f}" if abs(v - round(v, 1)) > 1e-9 else f"{v:,.1f}"
    return f"{v:,}"


def to_markdown(merged, conflicts, exs, ixcheck):
    fys = sorted(k for k in merged if not k.startswith("forecast"))
    out = ["# 決算短信 自動抽出(verified_data の下書き)", "",
           "- 生成: scripts/extract_tanshin.py。単位は百万円(特記以外)。**空欄は抽出できなかった項目(要確認)。推測で埋めていない。**",
           "- 各値の出典は JSON の `src`(ファイル名と行番号)。公開に使う前に、原本の行を目で確かめる(prompts/10)。", "",
           "## 1. 期ごとの主要項目", "", "| 項目 | " + " | ".join(fys) + " |", "|---|" + "---|" * len(fys)]
    for k, lab in LABELS:
        row = []
        for fy in fys:
            rec = merged[fy].get(k)
            row.append(fmt(rec["v"]) if rec else "要確認")
        if all(r == "要確認" for r in row) and k.startswith("sga:"):
            continue
        out.append(f"| {lab} | " + " | ".join(row) + " |")
    out += ["", "## 2. 検算(自動)", ""]
    for fy in fys:
        d = merged[fy]
        g, s, o = (d.get(x, {}).get("v") for x in ("gross_profit", "sga_total", "operating_income"))
        if None not in (g, s, o):
            out.append(f"- {fy}: 売上総利益 − 販管費 = {g - s:,} / 営業利益 {o:,} → {'一致' if g - s == o else '**不一致(要確認)**'}")
        segs = {k: v["v"] for k, v in d.items() if k.startswith("seg:") and k.endswith(":profit")}
        if segs and "seg:連結:profit" in segs:
            parts = sum(v for k, v in segs.items() if k != "seg:連結:profit" and v is not None)
            out.append(f"- {fy}: セグメント利益の合計+その他+調整額 = {parts:,} / 連結 {segs['seg:連結:profit']:,} → {'一致' if parts == segs['seg:連結:profit'] else '**不一致(要確認)**'}")
    out += ["", "## 3. セグメント別(外部売上高 / セグメント利益。利益率は算出。**全社費用を配る前**)", ""]
    for fy in fys:
        d = merged[fy]
        names = []
        for k in d:
            if k.startswith("seg:") and k.endswith(":external"):
                names.append(k.split(":")[1])
        if not names:
            out.append(f"- {fy}: 要確認(セグメント表を抽出できなかった)")
            continue
        out += [f"### {fy}", "| セグメント | 外部売上高 | セグメント利益 | 利益率(算出) | のれん償却額 |", "|---|---|---|---|---|"]
        for nm in names:
            e = d.get(f"seg:{nm}:external", {}).get("v")
            p = d.get(f"seg:{nm}:profit", {}).get("v")
            gw = d.get(f"seg:{nm}:goodwill", {}).get("v")
            r = f"{p / e * 100:.1f}%" if e and p is not None and nm not in ("調整額",) else ""
            out.append(f"| {nm} | {fmt(e)} | {fmt(p)} | {r} | {fmt(gw)} |")
        ce = d.get("corporate_expenses", {}).get("v")
        out.append(f"\n全社費用: {fmt(ce) if ce is not None else '要確認'}")
    out += ["", "## 4. 次期 会社予想", ""]
    for k in sorted(x for x in merged if x.startswith("forecast")):
        d = merged[k]
        out.append(f"- {k}: " + "、".join(f"{kk.replace('fc_', '')}={fmt(v['v'])}" for kk, v in d.items()))
    out += ["", "## 5. 経営成績の要因文(原文。語を変えずに使う)", ""]
    for ex in sorted(exs, key=lambda e: e.cur or "", reverse=True):
        out.append(f"### {ex.cur}({ex.name})")
        for seg, t in ex.text.get("factors", {}).items():
            out.append(f"- **{seg}**({t['src']}): {t['text']}")
        out.append("")
    out += ["## 6. 要確認の一覧", ""]
    for fy in fys:
        miss = [lab for k, lab in LABELS if k in REQUIRED and k not in merged[fy]]
        if miss:
            out.append(f"- {fy}: 抽出できなかった項目 — " + "、".join(miss))
    for ex in exs:
        for s in ex.issues:
            out.append(f"- {ex.name}: {s}")
    if conflicts:
        out += ["", "### 短信の間で値が違う項目(組替え・訂正の可能性。どちらを使うか人が決める)", "",
                "| 期 | 項目 | 値と出典 | 表で使った値 |", "|---|---|---|---|"]
        for c in conflicts:
            out.append(f"| {c['fy']} | {c['key']} | " + " / ".join(f"{fmt(v)}({s})" for v, s in c["values"]) + f" | {c['used']} |")
    if ixcheck:
        out += ["", "## 7. iXBRL(JPX のタグ付きサマリー)との照合", "", "| 期 | 項目 | テキスト抽出 | iXBRL | 判定 |", "|---|---|---|---|---|"]
        for r in ixcheck:
            out.append(f"| {r['fy']} | {r['key']} | {fmt(r['text'])} | {fmt(r['ixbrl'])} | {r['result']} |")
    return "\n".join(out) + "\n"


# ---------- iXBRL ----------
IXMAP = {"NetSales": "net_sales", "OperatingIncome": "operating_income", "OrdinaryIncome": "ordinary_income",
         "ProfitAttributableToOwnersOfParent": "net_income_parent", "NetIncomePerShare": "eps",
         "NetIncomeToShareholdersEquityRatio": "roe", "OperatingIncomeToNetSalesRatio": "operating_margin",
         "TotalAssets": "total_assets", "NetAssets": "net_assets", "CapitalAdequacyRatio": "equity_ratio",
         "NetAssetsPerShare": "bps", "CashFlowsFromOperatingActivities": "cf_operating",
         "CashFlowsFromInvestingActivities": "cf_investing", "CashFlowsFromFinancingActivities": "cf_financing",
         "CashAndEquivalentsEndOfPeriod": "cash_end"}


def ixbrl_values(url):
    from common import fetch
    t = fetch(url).decode("utf-8", "replace")
    out = {}
    for attrs, val in re.findall(r"<ix:nonFraction([^>]*)>([^<]*)</ix:nonFraction>", t):
        name = re.search(r'name="[^:]+:([^"]+)"', attrs).group(1)
        ctx = re.search(r'contextRef="([^"]+)"', attrs).group(1)
        if name not in IXMAP or not re.search(r"(?<!Non)ConsolidatedMember_ResultMember", ctx) or "Forecast" in ctx:
            continue
        if not (ctx.startswith("CurrentYear") or ctx.startswith("PriorYear")):
            continue
        v = float(val.replace(",", "")) if val.strip() not in ("", "－") else None
        if v is None:
            continue
        if 'sign="-"' in attrs:
            v = -v
        v = int(v) if v.is_integer() and "." not in val else v
        out[("cur" if ctx.startswith("CurrentYear") else "prev", IXMAP[name])] = v
    return out


def ix_check(exs, listfile):
    lst = json.load(open(listfile, encoding="utf-8"))
    rows = []
    for ex in exs:
        rec = next((r for r in lst.get("tanshin", []) if r.get("local_txt") and os.path.basename(r["local_txt"]) == ex.name), None)
        if not rec or not rec.get("ixbrl_summary"):
            continue
        ix = ixbrl_values(rec["ixbrl_summary"])
        for (which, key), v in sorted(ix.items()):
            fy = ex.cur if which == "cur" else ex.prev
            t = ex.data.get(fy, {}).get(key, {}).get("v")
            rows.append({"fy": fy, "key": key, "text": t, "ixbrl": v,
                         "result": "一致" if t == v else ("テキスト側が空" if t is None else "**不一致**")})
    return rows


def compare(merged, expfile):
    exp = json.load(open(expfile, encoding="utf-8"))
    res = []
    for fy, kv in exp.items():
        if fy.startswith("_"):
            continue
        for k, v in kv.items():
            got = merged.get(fy, {}).get(k, {}).get("v")
            res.append({"fy": fy, "key": k, "expected": v, "got": got, "ok": got == v})
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("txt", nargs="+")
    ap.add_argument("--out", required=True, help="出力フォルダ(verified_data_draft.md と verified_data.json)")
    ap.add_argument("--list", help="fetch_tanshin.py --json の出力。サマリーを iXBRL と照合する")
    ap.add_argument("--compare", help="期待値 JSON({期: {key: 値}})。一致率を出す")
    a = ap.parse_args()
    exs = [Extractor(p).run() for p in a.txt]
    merged, conflicts = merge(exs)
    ixr = ix_check(exs, a.list) if a.list else []
    os.makedirs(a.out, exist_ok=True)
    md = to_markdown(merged, conflicts, exs, ixr)
    open(os.path.join(a.out, "verified_data_draft.md"), "w", encoding="utf-8").write(md)
    js = {"periods": merged, "conflicts": conflicts, "issues": {e.name: e.issues for e in exs},
          "factors": {e.cur: e.text.get("factors") for e in exs}, "ixbrl_check": ixr}
    json.dump(js, open(os.path.join(a.out, "verified_data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"出力: {a.out}/verified_data_draft.md, verified_data.json(期: {', '.join(sorted(merged))})")
    if ixr:
        ok = sum(r["result"] == "一致" for r in ixr)
        print(f"iXBRL 照合: {ok}/{len(ixr)} 一致")
        for r in ixr:
            if r["result"] != "一致":
                print("  ", r)
    if a.compare:
        res = compare(merged, a.compare)
        ok = sum(r["ok"] for r in res)
        print(f"期待値との照合: {ok}/{len(res)} 一致({ok / len(res) * 100:.1f}%)")
        for r in res:
            if not r["ok"]:
                print(f"   不一致 {r['fy']} {r['key']}: 期待 {r['expected']} / 抽出 {r['got']}")
        json.dump(res, open(os.path.join(a.out, "compare_result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
