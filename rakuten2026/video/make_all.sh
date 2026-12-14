#!/bin/bash
# photos/ に選手写真を置いたあと、4本の動画を再生成する(video/ で実行)
cd "$(dirname "$0")"
python3 -I make_video.py ../out.json rakuten2026_analysis.mp4
python3 -I make_prospect_video.py ../farm_out.json ../out.json rakuten2026_prospects.mp4
python3 -I make_shorts.py ../out.json ../farm_out.json rakuten2026_analysis_short.mp4 rakuten2026_prospects_short.mp4
