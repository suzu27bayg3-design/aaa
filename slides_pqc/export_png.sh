#!/usr/bin/env bash
# deck.json の order の各スライドを 1920x1080 の PNG にする。
#   出力: png/<id>.png(pipeline/video/build_video.py の frames/<id>.png と同じ名前)と
#         png_numbered/NN_<id>.png(並び順が分かる名前のコピー)
# 使い方: bash export_png.sh            (全スライド)
#         bash export_png.sh fid-gate   (一部だけ。カンマ区切りで複数)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RENDER="$HERE/../pipeline/video/render_slides.js"
OUT="$HERE/png"
IDS=()
if [ $# -gt 0 ]; then IDS=(--ids "$1"); fi
node "$RENDER" --deck "$HERE/project" --out "$OUT" --report "$HERE/check/render_report.json" "${IDS[@]}"
mkdir -p "$HERE/png_numbered"
python3 - "$HERE" <<'PY'
import json, shutil, sys, os
here = sys.argv[1]
order = json.load(open(os.path.join(here, 'project/deck.json')))['order']
for i, sid in enumerate(order, 1):
    src = os.path.join(here, 'png', sid + '.png')
    if os.path.exists(src):
        shutil.copyfile(src, os.path.join(here, 'png_numbered', f'{i:02d}_{sid}.png'))
print(f'[export] {len(order)} slides in order -> png/ and png_numbered/')
PY
