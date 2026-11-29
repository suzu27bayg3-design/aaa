#!/usr/bin/env python3
"""make_description.py — YouTube の概要欄テキスト(description.md)を作る。

使い方:
  python make_description.py --config configs/hamamatsu_6965.json --chapters output/chapters.txt
                             --out output/description.md [--synthetic-note]

config(JSON)の項目: title, intro, disclaimer[], basis{results, price}, sources[{label,url}], notes[],
valuation{price, eps, eps_forecast, bps, dividend_forecast, *_label}, no_advice, synthetic_note
株価指標(PER・PBR・配当利回り)は config の値からこのスクリプトで計算する(表示は四捨五入)。
保有の有無の欄は設けない(制作者の判断)。
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def yen(v: float) -> str:
    s = f"{v:,.2f}".rstrip("0").rstrip(".") if v != int(v) else f"{int(v):,}"
    return s + "円"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--chapters", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--synthetic-note", action="store_true", help="「このナレーションは合成音声です」を入れる")
    ap.add_argument("--voice-credit", default="", help="音声のクレジット表記(例: VOICEVOX:ずんだもん)。概要欄に入れる")
    a = ap.parse_args(argv)

    c = json.loads(Path(a.config).read_text(encoding="utf-8"))
    chapters = Path(a.chapters).read_text(encoding="utf-8").strip()
    v = c["valuation"]
    per = v["price"] / v["eps"]
    fper = v["price"] / v["eps_forecast"]
    pbr = v["price"] / v["bps"]
    yld = v["dividend_forecast"] / v["price"] * 100

    L = []
    L.append(c["title"])
    L.append("")
    if c.get("intro"):
        L += [c["intro"], ""]
    L.append("■ ご注意")
    L += [f"・{x}" for x in c["disclaimer"]]
    if a.voice_credit:  # VOICEVOX 等: 設定のOpen JTalk表記ではなく、使った音声のクレジットを入れる
        L.append("・このナレーションは合成音声です")
    elif a.synthetic_note and c.get("synthetic_note"):
        L.append(f"・{c['synthetic_note']}")
    L.append("")
    L.append("■ データの基準日")
    L.append(f"・{c['basis']['results']}")
    L.append(f"・{c['basis']['price']}")
    L.append("")
    L.append("■ 数字の出典(すべての数字)")
    L += [f"・{s['label']}: {s['url']}" for s in c["sources"]]
    L.append("")
    if a.voice_credit:
        L.append("■ クレジット")
        L.append(f"・音声: {a.voice_credit}")
        L.append("")
    L.append("■ 計算の注記")
    L += [f"・{x}" for x in c["notes"]]
    L.append("")
    L.append("■ 株価指標の計算式と使った値")
    L.append(f"・株価: {yen(v['price'])}(基準日の終値)")
    L.append(f"・{v['eps_label']}: {yen(v['eps'])}")
    L.append(f"・{v['eps_forecast_label']}: {yen(v['eps_forecast'])}")
    L.append(f"・{v['bps_label']}: {v['bps']:,.2f}円")
    L.append(f"・{v['dividend_label']}: {yen(v['dividend_forecast'])}")
    L.append(f"・実績PER = 株価 ÷ 1株当たり利益 = {v['price']:,} ÷ {v['eps']} = {per:.2f}倍(約{per:.1f}倍)")
    L.append(f"・予想PER = 株価 ÷ 予想1株当たり利益 = {v['price']:,} ÷ {v['eps_forecast']} = {fper:.2f}倍(約{fper:.1f}倍)")
    L.append(f"・PBR = 株価 ÷ 1株当たり純資産 = {v['price']:,} ÷ {v['bps']:,.2f} = {pbr:.2f}倍")
    L.append(f"・予想配当利回り = 年間配当予想 ÷ 株価 = {v['dividend_forecast']} ÷ {v['price']:,} = {yld:.2f}%(約{yld:.1f}%)")
    L.append("・予想PERは、会社予想が実現すると仮定した値です。株価は日々動くため、基準日の値です。")
    L.append("")
    L.append("■ チャプター")
    L.append(chapters)
    L.append("")
    L.append(f"※{c['no_advice']}")
    text = "\n".join(L) + "\n"
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(text, encoding="utf-8")
    print(f"[desc] wrote {a.out} ({len(text)} chars)")


if __name__ == "__main__":
    main()
