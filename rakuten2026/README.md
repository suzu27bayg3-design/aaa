# 楽天イーグルス 2026 セイバーメトリクス分析

- `raw/` … NPB公式記録(https://npb.jp/bis/2026/stats/ )の個人打撃・投手成績 HTML(パ・リーグ6球団、2025楽天)
- `analyze.py` … 解析・指標計算(wOBA, wRC+, ISO, BABIP, K%, BB%, FIP, K-BB%, LOB% など)
- `export.py` … ダッシュボード用 JSON を `data/` に出力
- `dashboard/index.html` … ダッシュボードのページ

再現: `python3 analyze.py raw out.json && python3 export.py out.json data`
