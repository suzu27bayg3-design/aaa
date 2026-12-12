#!/usr/bin/env bash
# make_motion_video.sh — 音声(tts.py 実行済みの作業ディレクトリ)から、動きとクロスフェード付きの MP4 を作る。
# 使い方: make_motion_video.sh <slides_dir> <work_dir> <out_dir> <slug>
#   slides_dir: project/ と png/ がある(例 slides_gas)。work_dir: audio/ と durations.json がある。
# 段: build_video --no-video(時刻) → render_motion.js(4並列で撮影) → mix_frames.py(クロスフェード) → build_video(エンコード、loudnorm)
set -euo pipefail
S="$1"; W="$2"; O="$3"; SLUG="$4"
H="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$H/../.." && pwd)"
PY=/tmp/ttsenv/bin/python
BUILD=("$PY" "$H/build_video.py" --deck "$R/$S/project/deck.json" --work "$W" --out "$O" --slug "$SLUG" --gap-turn 0.25 --gap-same 0.45)
mkdir -p "$W/frames"; cp "$R/$S"/png/*.png "$W/frames/"
"${BUILD[@]}" --no-video
rm -rf "$W/cap"
for i in 0 1 2 3; do node "$H/render_motion.js" --deck "$R/$S/project/deck.json" --timeline "$O/timeline.json" --durations "$W/durations.json" --out "$W/cap" --slice $i/4 > "$W/motion_$i.log" 2>&1 & done
wait
python3 "$H/mix_frames.py" --timeline "$O/timeline.json" --cap "$W/cap" --out "$W/seq"
"${BUILD[@]}" --frame-seq "$W/seq" --tune none --crf 20 --loudnorm --ln-trim 0.7 --channels 2 --audio-bitrate 192k > "$W/encode.log" 2>&1
rm -rf "$W/cap" "$W/seq"
echo "[done] $O/$SLUG.mp4"
