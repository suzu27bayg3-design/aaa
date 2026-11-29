# video/ — スライド+ナレーションから動画を作るライン

スライドデッキ(`project/deck.json` + `project/slides/<id>.html` + `project/deck.css`)の各スライドを静止画にし、
各スライドの最後の `<aside>`(ナレーション)を音声にして、字幕・チャプター・概要欄つきの MP4 を作る。

```
./run_all.sh <デッキ> <slug> [出力ディレクトリ] [オプション]
# 例(浜松ホトニクス)
./run_all.sh /home/user/aaa/slides_hamamatsu/project hamamatsu_6965 --synthetic-note
```

出力(既定 `output/`): `<slug>.mp4`、`<slug>.srt`、`chapters.txt`、`description.md`、`timeline.json`。
作業ファイル(既定 `build/<slug>/`): `frames/<id>.png`、`audio/<id>.wav`、`durations.json`、`readings_check.txt`。
`output/` と `build/` は大きなバイナリなので `.gitignore` に入れてある。

## 依存

| 種類 | もの | 入れ方の例 |
|---|---|---|
| Python 3.10+ | pyopenjtalk, numpy, scipy | `pip install pyopenjtalk numpy scipy`(pyopenjtalk は初回に辞書をダウンロードする) |
| Node 18+ | playwright(chromium) | `npm i playwright && npx playwright install chromium` |
| apt | fonts-noto-cjk(日本語)、fonts-inter(数字。無ければ代替フォント)、ffmpeg | `apt-get install -y fonts-noto-cjk fonts-inter ffmpeg` |

Python は環境変数 `PYTHON` で指定する(既定: `/tmp/ttsenv/bin/python` があればそれ、無ければ `python3`)。

## 各段の入出力

| 段 | スクリプト | 入力 | 出力 |
|---|---|---|---|
| 1 描画 | `render_slides.js` | deck.json, deck.css, slides/*.html | `frames/<id>.png`(1920×1080, deviceScaleFactor 1)、`frames/render_report.json`(はみ出しの簡易検査) |
| 2 音声 | `tts.py` + `readings.json` | 各スライドの `<aside>`、`audio_override/` | `audio/<id>.wav`(48kHz モノラル)、`durations.json`、`readings_check.txt` |
| 3 動画 | `build_video.py` | frames, audio, durations.json, deck.json の sections | `<slug>.mp4`、`<slug>.srt`、`chapters.txt`、`timeline.json` |
| 4 概要欄 | `make_description.py` + `configs/<slug>.json` | 設定JSON、chapters.txt | `description.md` |

共通の読み込み処理は `deck.py`(order・sections・aside の抽出、文の分割)。

### 1. 描画(render_slides.js)
- Google Fonts に接続できない前提で、`'Noto Sans JP'` をローカルの `Noto Sans CJK JP` の別名として `@font-face` で定義する
  (100–599 → Regular、600–900 → Bold。Medium が入っていない環境では weight 500 は Regular で描かれる)。`'Inter'` もローカルの Inter に割り当てる。
- 独自要素の簡易スタンドイン: `x-shape`(ellipse/diamond/arrow-*/line を clip-path 等で)、`x-connector`(座標つきはホスト上の SVG の線と矢じり、座標なしは箱の角から角)、`x-icon`(主要なものは簡易 SVG、他は丸印)。
- ページ番号は `section{counter-increment:page}` を、hidden を除いた順番から `counter-reset` で再現する。アニメーションは止めて完成形を撮る。
- `--letter-spacing <px>` で全体の字間を変えて試せる(はみ出しを描画側で逃がしたいとき)。`--ids a,b` で一部だけ描き直す。

### 2. 音声(tts.py)
- 文(。!?)ごとに OpenJTalk で合成し、文の間に無音(`--sentence-gap`、既定 0.40 秒)を入れる。文ごとの時刻を `durations.json` に残し、字幕に使う。
- 既定の話速は `--speed 1.08`(この台本で約335字/分)。ピッチは `--half-tone`(半音単位)。音量はスライド間でそろえる(RMS 正規化、ピーク −1 dBFS)。
- **読み上げ用の正規化**(`readings.json` で管理):
  - 全角/半角の統一(NFKC)、数字のカンマ外し、符号(−5.6 → マイナス、+219 → プラス)
  - 小数は「整数部+テン+1桁ずつ」(67.94 → ロクジューナナテンキューヨン、1.7 → イッテンナナ、2.0 → ニーテンゼロ)
  - 記号(% → パーセント、→ → から、× → かける、÷ → わる、= → イコール)
  - 略語(`acronyms`: PER=ピーイーアール、PBR、EPS、ROE、CF、CT、NKT、AI、EV、DOE …。未登録の英大文字列は1文字ずつ)
  - 表記の置換(`replace`: 目途→めど、割った値→あたい、新しい棟→とう、年前と比べ→ねんまえ …)
  - OpenJTalk のユーザー辞書(`user_dict`: 光電子増倍管、光電効果、販管費、粗利率、のれん …)。実行時に `build/<slug>/user.dic` にコンパイルして読み込む。
- 誤読の確認: `python tts.py --deck … --out build/<slug> --dump-kana` で合成せずに `readings_check.txt`(元の文/正規化後/カナ読み)を出す。誤読があれば `readings.json` に足して再実行する。
- 合成結果はテキストと設定のハッシュでキャッシュする(`--force` で作り直し)。

### 3. 動画(build_video.py)
- 各スライドの表示時間 = 先頭の間(既定 0.3 秒、表紙 1.0 秒)+ 音声 + 末尾の間(既定 0.5 秒、表紙 1.2 秒、最後 3.0 秒)を 1 フレーム単位に切り上げ、音声も同じ長さに無音で埋めて連結する。映像と音声の長さはサンプル単位で一致する。
- 映像: ffmpeg の concat demuxer(静止画+duration)→ H.264(libx264, `-tune stillimage`, CRF 24, yuv420p, 24fps, GOP 10 秒)。音声: AAC 128kbps モノラル。チャプターを MP4 のメタデータにも入れる。
- 字幕 SRT(焼き込まない): 文ごとに1枚。長い文は読点で 44 字程度に分け、24 字程度で2行に折る。時刻は合成時の文の時刻(`--srt-timing auto`)、録音に差し替えたスライドは文字数比で割り当てる(`--srt-timing ratio` で常に文字数比)。
- チャプター: deck.json の `sections` の開始スライドの時刻。章名は `configs/<slug>.json` の `chapter_titles`(無ければ description の「:」より前)。先頭は 00:00、10 秒未満の章は隣とまとめる。

### 4. 概要欄(make_description.py)
- `configs/<slug>.json` が正本(台本の「概要欄に入れるもの」から転記)。タイトル、免責、データの基準日、出典URL、計算の注記、株価指標の計算式と値(スクリプトで計算)、「個別の売買に関するご質問にはお答えできません」、チャプター。
- `--synthetic-note` で「このナレーションは合成音声です」を入れる。保有の有無の欄は作らない(制作者の判断)。

## 音声をご自身の録音に差し替える

1. `build/<slug>/durations.json` か deck.json の `order` でスライド id を確認する(例: `cover`, `hook-sales`)。
2. 各スライドの `<aside>` の文を読んで録音し、`audio_override/<id>.wav` に置く(.mp3/.m4a/.flac も可。前後の無音は短めに。サンプルレートは自動で 48kHz モノラルに変換)。
3. 一部のスライドだけでもよい(置いたスライドだけ録音、他は合成音声)。全部を録音にすると自然。
4. `./run_all.sh <デッキ> <slug> --skip-render` で作り直す(録音のスライドの字幕は文字数比で時刻を割り当てる)。全部を録音にしたら `--synthetic-note` を外す。

1本で録った場合は、スライドごとに切り分けてから置く(例: `ffmpeg -i all.wav -ss 12.3 -to 25.0 audio_override/hook-sales.wav`)。

## トラブルシュート

- **日本語が豆腐/別フォントになる**: `fc-list | grep "Noto Sans CJK JP"` を確認。無ければ `apt-get install fonts-noto-cjk`。`render_report.json` の `fonts` に読み込まれた書体が出る。
- **文字がはみ出す・折り返しが変わる**: Noto Sans JP の代替描画なので本物と幅が少し違う。まず `--letter-spacing -0.5` などで試し、だめならスライド側(正本)で直す。
- **`require('playwright')` が失敗**: `npm i playwright` したディレクトリから実行するか、`NODE_PATH` を通す。ブラウザが無ければ `npx playwright install chromium`。
- **pyopenjtalk の辞書が落とせない**: 初回はネットワークが必要。オフラインなら `OPEN_JTALK_DICT_DIR` に辞書を置く。
- **読みがおかしい**: `--dump-kana` で `readings_check.txt` を見て、`readings.json` の `replace` か `user_dict` に足す。`user_dict` のアクセントは「型/モーラ数」。
- **映像と音声の長さが違う**: `timeline.json` の `total` と `ffprobe` の値を比べる。音声 wav が 48kHz でないとエラーにしている(差し替え音声は tts.py が変換する)。
- **チャプターが YouTube で認識されない**: 先頭が 00:00、3 つ以上、各 10 秒以上が条件。`chapters.txt` を確認。
