#!/usr/bin/env bash
# run_all.sh — スライドデッキから MP4・字幕・チャプター・概要欄までを一度に作る。
#
# 使い方:
#   ./run_all.sh <デッキ(project/deck.json か project ディレクトリ)> <slug> [出力ディレクトリ] [オプション]
# オプション:
#   --config <概要欄の設定JSON>   (既定: configs/<slug>.json。無ければ概要欄を作らない)
#   --work <作業ディレクトリ>     (既定: build/<slug>。frames/ audio/ durations.json を置く)
#   --synthetic-note              概要欄に「このナレーションは合成音声です」を入れる
#   --speed <x> --half-tone <x>   話速・ピッチ(tts.py へ)
#   --engine voicevox [--speaker-name ずんだもん --style ノーマル | --speaker ID] [--voicevox-url URL]
#                                 VOICEVOX ENGINE(要:起動)で合成。--voice-credit "VOICEVOX:ずんだもん" で概要欄にクレジットを入れる
#   --crf <n>                     映像の画質(build_video.py へ。既定 24)
#   --skip-render / --skip-tts    その段を飛ばす(作り直しの時間短縮)
# 環境変数: PYTHON(既定: /tmp/ttsenv/bin/python があればそれ、無ければ python3)、NODE(既定: node)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ $# -lt 2 ]]; then sed -n '2,16p' "$0"; exit 2; fi
DECK="$1"; SLUG="$2"; shift 2
OUT="$HERE/output"
if [[ $# -gt 0 && "$1" != --* ]]; then OUT="$1"; shift; fi
CONFIG="$HERE/configs/$SLUG.json"; WORK="$HERE/build/$SLUG"
SYN=""; CREDIT=""; TTS_ARGS=(); BUILD_ARGS=(); SKIP_RENDER=0; SKIP_TTS=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --config) CONFIG="$2"; shift 2;;
    --work) WORK="$2"; shift 2;;
    --synthetic-note) SYN="--synthetic-note"; shift;;
    --speed|--half-tone|--sentence-gap|--engine|--speaker|--speaker-name|--style|--voicevox-url|--intonation|--volume|--speaker-name-m|--style-m) TTS_ARGS+=("$1" "$2"); shift 2;;
    --voice-credit) CREDIT="$2"; shift 2;;
    --crf|--fps|--lead|--tail) BUILD_ARGS+=("$1" "$2"); shift 2;;
    --dialogue) TTS_ARGS+=("--dialogue"); shift;;
    --skip-render) SKIP_RENDER=1; shift;;
    --skip-tts) SKIP_TTS=1; shift;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
if [[ -z "${PYTHON:-}" ]]; then
  if [[ -x /tmp/ttsenv/bin/python ]]; then PYTHON=/tmp/ttsenv/bin/python; else PYTHON=python3; fi
fi
NODE="${NODE:-node}"
mkdir -p "$WORK" "$OUT"
log() { printf '\n=== [%s] %s\n' "$(date +%H:%M:%S)" "$*"; }

if [[ $SKIP_RENDER -eq 0 ]]; then
  log "1/4 スライドを描画 → $WORK/frames"
  "$NODE" "$HERE/render_slides.js" --deck "$DECK" --out "$WORK/frames"
fi
if [[ $SKIP_TTS -eq 0 ]]; then
  log "2/4 ナレーションを音声に → $WORK/audio"
  "$PYTHON" "$HERE/tts.py" --deck "$DECK" --out "$WORK" ${TTS_ARGS[@]+"${TTS_ARGS[@]}"}
fi
log "3/4 動画・字幕・チャプター → $OUT"
"$PYTHON" "$HERE/build_video.py" --deck "$DECK" --work "$WORK" --out "$OUT" --slug "$SLUG" --config "$CONFIG" ${BUILD_ARGS[@]+"${BUILD_ARGS[@]}"}
if [[ -f "$CONFIG" ]]; then
  log "4/4 概要欄 → $OUT/description.md"
  "$PYTHON" "$HERE/make_description.py" --config "$CONFIG" --chapters "$OUT/chapters.txt" --out "$OUT/description.md" $SYN ${CREDIT:+--voice-credit "$CREDIT"}
else
  log "4/4 概要欄: 設定 $CONFIG が無いので省略"
fi
log "検査"
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,duration,width,height,pix_fmt,r_frame_rate,sample_rate \
  -of compact "$OUT/$SLUG.mp4"
ls -l "$OUT"
