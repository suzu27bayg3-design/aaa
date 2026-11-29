#!/usr/bin/env bash
# setup_voicevox_linux.sh — Linux(CPU)に VOICEVOX ENGINE を入れて起動する(クラウド環境・サーバー用)。
# 前提: github.com / release-assets.githubusercontent.com へ接続できること、p7zip(7z)、約6GBの空き(ダウンロード1.9GB+展開4GB)。
# 使い方: ./setup_voicevox_linux.sh [インストール先(既定 ~/vv)]   → http://127.0.0.1:50021 で起動
# 確認済み(2026-11-29): 0.26.2 の linux-cpu-x64 を取得・展開・起動し、tts.py --engine voicevox で全32枚を合成できた。
# 注意: エンジンは数GBのメモリを使う。音声合成が終わったら停止してから、動画の組み立て(ffmpeg)を行うこと
#       (同時だとメモリ不足で ffmpeg が強制終了された)。停止: kill $(cat /tmp/vv_engine.pid)
set -euo pipefail
DEST="${1:-$HOME/vv}"; mkdir -p "$DEST"; cd "$DEST"
TAG="$(git ls-remote --tags https://github.com/VOICEVOX/voicevox_engine 2>/dev/null | awk '{print $2}' | sed 's#refs/tags/##' | grep -E '^[0-9]+\.[0-9]+\.[0-9]+$' | sort -V | tail -1)"
echo "VOICEVOX ENGINE $TAG"
F="voicevox_engine-linux-cpu-x64-$TAG.7z.001"
[[ -f "$F" ]] || curl -sS -L -o "$F" "https://github.com/VOICEVOX/voicevox_engine/releases/download/$TAG/$F"
[[ -x linux-cpu-x64/run ]] || { 7z x -y -bso0 -bsp0 "$F"; chmod +x linux-cpu-x64/run; }
cd linux-cpu-x64
nohup ./run --host 127.0.0.1 --port 50021 --cpu_num_threads "${VV_THREADS:-4}" >/tmp/vv_engine.log 2>&1 &
echo $! > /tmp/vv_engine.pid
for i in $(seq 1 40); do sleep 3; curl -s -m 3 http://127.0.0.1:50021/version >/dev/null 2>&1 && { echo "up: $(curl -s http://127.0.0.1:50021/version)"; exit 0; }; done
echo "起動を確認できませんでした: /tmp/vv_engine.log を見てください" >&2; exit 1
