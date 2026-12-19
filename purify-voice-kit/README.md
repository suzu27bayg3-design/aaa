# ガス精製の原理 動画（全8回）音声差し替えキット

各回の映像を、好きな音声（VOICEVOX のずんだもん等）で読み直したナレーションに合わせて mp4 に書き出すための一式です。
映像の描画は Web ページ版（pages/ep0N.html）のシーンをそのまま使います。尺は音声の長さに合わせて自動で決まります。

## 中身
- `lines.json` / `lines.tsv` … 全313行の台本。1行＝字幕1つ＝音声ファイル1つ。
  - `file` … 置き場所（例 `ep1/s01_l00.wav` ＝ 第1回・シーン1・0行目）
  - `text` … 字幕の文（画面に出る文）
  - `yomi` … 読み上げ用の文。単位・記号・化学式・アルファベットをカナに直したもの（例 ppb→ピーピービー、CO₂→シーオーツー）。音声合成にはこちらを渡す
- `pages/` … 8回分の Web ページ（描画コード入り）
- `tools/build_audio.py` … 1行ずつの wav をつないで `work/epN/narr.wav` と `timing.json` を作る
- `tools/render.js` … 1コマずつ描いて ffmpeg で `work/epN/epN.mp4` に書き出す

## 手順
1. `npm install`（node-canvas）。ffmpeg と Python 3 が必要。
2. `lines.json` の各行の `yomi` を音声合成し、`voice/<file>` に 16bit wav で保存する（全行同じサンプルレート）。
3. `python tools/build_audio.py N`（N＝1〜8）
4. `CREDIT="VOICEVOX:ずんだもん" node tools/render.js N video` → `work/epN/epN.mp4`
   - 画面確認だけなら `node tools/render.js N png 30 120`（秒を並べると静止画を出す）
   - 日本語フォントは自動で探す。見つからない時は環境変数 `FONT` にフォントファイルのパスを指定

## メモ
- 行の間 0.35 秒、シーンの切れ目でさらに 0.6 秒の間を入れている（build_audio.py の GAP / SGAP）
- VOICEVOX の音声を使う場合、各キャラクターの利用規約に従ってクレジット表記を入れる（CREDIT で右下に表示）
- 1920×1080、24fps、H.264 + AAC
