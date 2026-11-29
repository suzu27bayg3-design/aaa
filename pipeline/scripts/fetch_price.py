#!/usr/bin/env python3
"""銘柄コード → 直近の日足終値(Yahoo Finance chart API)。

基準日 = 取得できた日足のうち、終値がある最後の取引日。
東証公式の終値との照合はしていない(出力に注記する)。

例:
  python3 fetch_price.py 6965
  python3 fetch_price.py 6965 --days 20 --json out.json
  python3 fetch_price.py 6965 --date 2026-11-27     # 指定日(以前で直近)の終値

動作確認: 2026-11-29、6965 で実行(examples/hamamatsu_6965/price.json)。
"""
import argparse
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dump_json, fetch  # noqa: E402

JST = dt.timezone(dt.timedelta(hours=9))
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d"


def get_daily(code, days=10):
    sym = f"{code}.T" if "." not in str(code) else code
    rng = "1mo" if days <= 20 else ("3mo" if days <= 60 else "1y")
    raw = fetch(URL.format(sym=sym, rng=rng))
    d = json.loads(raw)
    res = (d.get("chart") or {}).get("result")
    if not res:
        raise RuntimeError(f"データなし: {d.get('chart', {}).get('error')}")
    r = res[0]
    q = r["indicators"]["quote"][0]
    rows = []
    for i, ts in enumerate(r.get("timestamp") or []):
        c = q["close"][i]
        if c is None:
            continue
        day = dt.datetime.fromtimestamp(ts, JST).date().isoformat()
        rows.append({"date": day, "open": q["open"][i], "high": q["high"][i],
                     "low": q["low"][i], "close": c, "volume": q["volume"][i]})
    return r["meta"], rows[-days:] if days else rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("code")
    ap.add_argument("--days", type=int, default=10)
    ap.add_argument("--date", help="この日以前で直近の取引日を基準日にする(YYYY-MM-DD)")
    ap.add_argument("--json", help="JSON の出力先")
    a = ap.parse_args()
    meta, rows = get_daily(a.code, max(a.days, 25) if a.date else a.days)
    if not rows:
        sys.exit("日足が取れなかった")
    cand = [r for r in rows if not a.date or r["date"] <= a.date]
    base = cand[-1]
    out = {
        "symbol": meta.get("symbol"), "name": meta.get("longName") or meta.get("shortName"),
        "currency": meta.get("currency"), "base_date": base["date"], "close": base["close"],
        "source": "Yahoo Finance chart API (query1.finance.yahoo.com/v8/finance/chart)",
        "fetched_at": dt.datetime.now(JST).isoformat(timespec="seconds"),
        "note": "東証公式の終値とは照合していない。公開前に確認できれば照合する。",
        "daily": rows if not a.date else [r for r in rows if r["date"] <= a.date][-a.days:],
    }
    print(f"{out['symbol']} {out['name']}  基準日 {out['base_date']}  終値 {out['close']:,} {out['currency']}")
    print("| 日付 | 始値 | 高値 | 安値 | 終値 | 出来高 |\n|---|---|---|---|---|---|")
    for r in out["daily"]:
        print(f"| {r['date']} | {r['open']:,} | {r['high']:,} | {r['low']:,} | {r['close']:,} | {r['volume']:,} |")
    print(f"出典: {out['source']}。{out['note']}")
    if a.json:
        dump_json(out, a.json)


if __name__ == "__main__":
    main()
