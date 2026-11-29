#!/usr/bin/env python3
"""銘柄コード → 決算短信 PDF の URL を自動で見つけ、必要ならダウンロードして pdftotext -layout でテキスト化する。

経路: JPX 上場会社情報サービス(www2.jpx.co.jp/tseHpFront)。詳細は jpx.py と README §5。
PDF の ID(例: 140120261109569508)は推測で作らず、一覧から拾う。

例:
  python3 fetch_tanshin.py 6965                       # 通期の決算短信を新しい順に3件
  python3 fetch_tanshin.py 6965 --years 4 --kind all  # 中間・四半期も含めて表示
  python3 fetch_tanshin.py 6965 --download work/6965/src --json work/6965/src/tanshin_list.json
  python3 fetch_tanshin.py --url https://www2.jpx.co.jp/disc/69650/140120261109569508.pdf --download DIR   # 手動で URL を渡す

動作確認: 2026-11-29、6965 で実行。FY2026/FY2025/FY2024 の3件が手作業で見つけた URL と一致(examples/hamamatsu_6965/tanshin_list.json)。
"""
import argparse
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dump_json, fetch  # noqa: E402
from jpx import tanshin_list  # noqa: E402


def download(url, outdir, name=None):
    os.makedirs(outdir, exist_ok=True)
    name = name or url.rsplit("/", 1)[-1]
    path = os.path.join(outdir, name)
    data = fetch(url, timeout=60)
    if not data.startswith(b"%PDF"):
        raise RuntimeError(f"PDF ではない応答: {url}")
    with open(path, "wb") as f:
        f.write(data)
    txt = path[:-4] + ".txt"
    if shutil.which("pdftotext"):
        subprocess.run(["pdftotext", "-layout", path, txt], check=True)
    else:
        print("警告: pdftotext が無い(poppler-utils を入れる)", file=sys.stderr)
        txt = None
    return path, txt, len(data)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("code", nargs="?")
    ap.add_argument("--years", type=int, default=3, help="通期の短信を何期分(既定3=最新・前年・前々年)")
    ap.add_argument("--kind", default="annual", choices=["annual", "semiannual", "quarterly", "all"])
    ap.add_argument("--download", metavar="DIR", help="PDF を保存して pdftotext -layout で .txt を作る")
    ap.add_argument("--json", help="一覧を JSON で保存")
    ap.add_argument("--url", action="append", help="自動発見を使わず、PDF の URL を手で渡す(複数可)")
    a = ap.parse_args()

    if a.url:
        rows = [{"pdf": u, "title": "(手動指定)", "date": None, "kind": "manual"} for u in a.url]
        info = {"code5": None, "name": None}
    else:
        if not a.code:
            ap.error("code か --url が必要")
        info, allrows, _ = tanshin_list(a.code)
        rows = [r for r in allrows if a.kind == "all" or r["kind"] == a.kind]
        if a.kind == "annual":
            rows = rows[: a.years]
    print(f"# {info.get('name')}({info.get('code5')}) {info.get('market', '')} {info.get('industry', '')} 決算期 {info.get('fiscal_month', '')}")
    print("| 開示日 | 種類 | 決算期 | 表題 | PDF | サマリー iXBRL |\n|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r.get('date')} | {r.get('kind')} | {r.get('fiscal_period')} | {r['title']} | {r['pdf']} | {r.get('ixbrl_summary') or ''} |")
    if a.download:
        for r in rows:
            p, t, n = download(r["pdf"], a.download)
            r["local_pdf"], r["local_txt"], r["bytes"] = p, t, n
            print(f"保存: {p}({n:,} bytes)→ {t}")
    if a.json:
        dump_json({"company": info, "tanshin": rows}, a.json)


if __name__ == "__main__":
    main()
