# 銘柄紹介動画パイプライン(雛形)

銘柄コードを渡すと、**原本データ表 → 論旨 → 台本 → スライド → 動画の下書き**まで進み、**公開前に人間が承認する**ための仕組み。
浜松ホトニクス(6965)の動画『【浜松ホトニクス】売上は伸びたのに、営業利益は3年前の半分。なぜ?』を作った作業(調査→台本6稿→スライド32枚→検証2回)を一般化した。

- 入力: 銘柄コード(4桁)と `config.example.json` の設定(決算期、基準日、保有開示、ナレーション方式など)
- 出力: `work/<コード>/` に、原本照合済みデータ表、論旨メモ、台本、スライド、(video/ による)MP4の下書き、**承認用チェックリスト**
- 公開(YouTube の公開設定の変更)は**人間が手で行う**。スクリプトは非公開(private)でのアップロードまでしかしない。

> この動画は情報提供目的で、売買推奨ではない。パイプラインも「売買を勧めない動画」を作る前提で設計している(評価語の検査、免責の検査、保有開示の確認)。

---

## 1. 段階とモデル分担

基礎原理: **「作る」は Sonnet、「決める・疑う」は Opus**。抽出・整形・下書きは指示が明確で量が多く、誤りは後段で検出できる(速度とコストを優先)。論旨の選択、因果の判断、数字照合、法令表現は、誤りがそのまま動画の信頼性と法的リスクになり、後で検出する仕組みが無い(推論の深さを優先)。最終の検証は必ず Opus と人間が行う。

| 段 | 内容 | 担当 | プロンプト | 機械処理(scripts/) | 出力 |
|---|---|---|---|---|---|
| 00 | 候補の選別 | Opus(判断)+スクリプト | `prompts/00_candidate_select.md` | `candidates.py` | `candidates.csv/.md` |
| 10 | 原本取得・データ表 | Sonnet | `prompts/10_fetch_and_extract.md` | `fetch_tanshin.py` → `extract_tanshin.py`、`fetch_price.py` | `verified_data.md`(+JSON) |
| 20 | 論旨2案の比較・推奨 | Opus | `prompts/20_storyline.md` | — | `storyline.md` |
| 21 | 強み・リスクの因果 | Opus | `prompts/21_strengths_risks.md` | — | `strengths_risks.md` |
| 30 | 台本初稿 | Sonnet | `prompts/30_narration.md` | `lint_script.py`(自己検査) | `narration_vN.md` |
| 31 | 数字・論理・法令レビュー(稿ごとに反復) | Opus | `prompts/31_review_numbers_logic_legal.md` | `lint_script.py` | `review_vN.md` |
| 40 | スライドのデザイン(仕様書) | Opus | `prompts/40_slide_design.md` | — | `slides/spec.md`、`deck.css`、見本 |
| 41 | スライド制作 | Opus | `prompts/41_slide_build.md` | — | `slides/project/slides/*.html` |
| 42 | イラスト | Opus | `prompts/42_slide_illust.md` | — | `slides/illust/*.svg`、README |
| 43 | 描画込みの検証 | Opus | `prompts/43_slide_verify.md` | `lint_script.py --slides`、(video/ の描画) | `slides_review.md` |
| 50 | 音声・MP4 の下書き | (別ライン) | — | `pipeline/video/`(本雛形の対象外) | `draft.mp4` |
| 60 | 承認用チェックリスト | 機械+人間 | `prompts/50_publish_checklist.md` | `make_checklist.py` | `publish_checklist.md` |
| 70 | 非公開アップロード | 人間の承認後に実行 | — | `upload_youtube.py`(未検証) | YouTube 上の private 動画 |

流れ: 00 → 10 → 20・21 → 30 → 31(誤りがなくなるまで 30↔31 を反復。浜松の例では6稿) → 40 → 41・42 → 43 → 50 → 60 → **人間の承認** → 70 → **人間が公開に切り替え**。

### 浜松の例で各段がどれだけ誤りを拾ったか(段の必要性の根拠)
- 31 の各稿レビューで見つかった誤り: 投資CFの合計を設備投資と取り違え、売上増の大半が買収事業であることの欠落、タイトル(2年前)と本文(3年前)の基準年のずれ、故障解析装置の増加要因の取り違え、セグメント利益率と全社利益率の比較、丸めの混在、「堅調」→「増加」の強め、など。詳細は `checklists/error_patterns.md`。
- 43 の描画検証で見つかったもの: 文字の4pxはみ出し、数字と単位の間の折り返し、誤読されうる値の配置、改修で消えた必須の注記、SVG の id の衝突、短信の語と違うラベル(「医療」→「医用」)。

---

## 2. ディレクトリ構成

```
pipeline/
├── README.md                 この文書
├── config.example.json       設定の例(コピーして work/<コード>/config.json に)
├── .gitignore                認証情報・作業フォルダを除外
├── prompts/                  各段をエージェントに渡すプロンプト(差し替え変数 {{CODE}} など)
├── scripts/                  Python 3 標準ライブラリ中心の補助スクリプト(下の表)
├── checklists/               公開前チェックリスト(通常/不祥事の追加)、誤りの典型パターン集
├── templates/                台本の構成、タイトルの型、免責・概要欄
├── examples/                 実際に動かした出力(hamamatsu_6965/、candidates_prime_sample/、other_6861_…)
└── video/                    スライド→音声→MP4(別担当。本雛形では触らない)
```

プロンプトの差し替え変数: `{{CODE}}`(4桁)、`{{CODE5}}`(5桁、末尾0)、`{{COMPANY}}`、`{{FY}}`(例: 2026年9月期)、`{{BASE_DATE}}`(株価の基準日)、`{{WORK}}`(作業フォルダ)、`{{HOLDING}}`(保有開示の方針)。

---

## 3. スクリプトと動作確認の状況(2026-11-29 時点)

| スクリプト | 状態 | 内容と確認した結果 |
|---|---|---|
| `fetch_price.py` | **確認済み**(6965) | Yahoo chart API の日足終値。基準日=直近の取引日(`--date` で指定日以前の直近)。6965 の 2026-11-27 終値 2,007.5円(台本の値と一致)。User-Agent が無いと 429 になるので付けている |
| `fetch_tanshin.py`(+`jpx.py`) | **確認済み**(6965、6861) | JPX 上場会社情報サービスを POST で検索し、決算短信 PDF と iXBRL サマリーの URL を自動で発見(§5)。6965 の FY2026/2025/2024 は手作業で見つけた URL と一致。ダウンロードと `pdftotext -layout` も実行し、手作業のテキストと同一の出力 |
| `extract_tanshin.py` | **確認済み**(浜松の短信で手作業データと照合) | 指定の3テキスト(FY2026/25/24)で、`hamamatsu_verified_data.md` から書き写した125項目と **125/125 一致**。4短信(FY2023 を追加)でも 125/125、サマリー項目は JPX の iXBRL と **120/120 一致**。別の会社(6861 キーエンス、3月期)ではサマリー60項目が iXBRL と 60/60 一致し、販管費明細・セグメント(単一セグメント)・のれん償却は「要確認」になった(推測で埋めない設計どおり) |
| `candidates.py` | **確認済み**(手入力8銘柄、プライム先頭15銘柄) | 母集団(data_j.xlsx)、値動き・出来高(Yahoo)、会社別の適時開示(JPX)の表題のキーワードで候補表と不祥事フラグ。プライム先頭15銘柄の試行で、1銘柄に表題「特別調査委員会設置に関するお知らせ」(2026-11-26)によるフラグが立った(表題の一致だけで、内容の判断はしていない) |
| `lint_script.py` | **確認済み**(浜松の初稿・第3稿・最終台本、スライド32枚) | 最終台本+スライドで E 0 件。初稿で「冒頭の免責なし」(E)と評価語・未確認語(W)、第3稿で切り捨ての「2,433億円」(W)を検出。第3稿の「161億円」「180億円」は、同じ丸めの値に一致する別の数字があるため**見逃した**(限界) |
| `make_checklist.py` | **確認済み**(浜松の例) | 話者メモ 32/32 枚が台本と一致、免責・保有開示(非開示の方針どおり)・残った印・数字の一覧・尺を自動記入。不祥事フラグありの設定で追加項目 H が出ることも確認 |
| `upload_youtube.py` | **未検証**(実アップロードは未実行) | 確認できたのは: dry-run の送信内容、承認の無いチェックリストで止まること、ダミーの認証情報で oauth2.googleapis.com から `invalid_client` が返り止まること、google-api-python-client 2.202.0 で videos.insert / captions.insert / thumbnails.set の要求を組み立てられること(送信はしていない) |

各スクリプトは `-h` で使い方を表示する。

### examples/(実際に動かした出力)
| ファイル | 生成コマンド |
|---|---|
| `hamamatsu_6965/price.json` | `fetch_price.py 6965 --days 10 --json …` |
| `hamamatsu_6965/tanshin_list.json` | `fetch_tanshin.py 6965 --years 4 --download <scratch> --json …` |
| `hamamatsu_6965/extracted/` | `extract_tanshin.py <4短信>.txt --list tanshin_list.json --compare expected_from_verified_data.json`(`compare_result.json` が照合結果) |
| `hamamatsu_6965/extracted_3files/` | 依頼で指定された3つのテキスト(tanshin26_pdf.txt, t25.txt, t24.txt)での同じ照合 |
| `hamamatsu_6965/expected_from_verified_data.json` | `hamamatsu_verified_data.md` の数字を手で書き写した期待値(符号は短信の△に合わせた。対象外の項目は `_out_of_scope`) |
| `hamamatsu_6965/candidates/` | `candidates.py --codes candidates_codes.csv --days 30 --top 8` |
| `candidates_prime_sample/` | `candidates.py --universe jpx --market プライム --max 15 --top 5 --days 30` |
| `hamamatsu_6965/lint_final.txt` ほか | `lint_script.py` を最終台本+スライド、初稿、第3稿に |
| `hamamatsu_6965/publish_checklist.md` | `make_checklist.py --config config.json …`(承認者欄は空のまま) |
| `hamamatsu_6965/upload_dryrun.txt`、`upload_tests.txt` | `upload_youtube.py --dry-run`、承認なしの拒否とダミー認証の拒否 |
| `other_6861_keyence_extract_draft.md` | 別の会社での抽出の試行(要確認が出る様子) |

### 依存
- Python 3.10 以上(3.13 で確認)。fetch/extract/candidates/lint/make_checklist は標準ライブラリのみ。
- `pdftotext`(poppler-utils)。`pdftotext -layout` で PDF をテキスト化する。
- upload_youtube.py のみ: `google-api-python-client`、`google-auth`、`google-auth-httplib2`(`pip install` が必要)。

---

## 4. ネットワークの前提(この環境で実際に試した結果)

到達性は 2026-11-29 に curl で試した結果。環境のネットワーク許可は変わりうるので、新しい環境では `curl -s -o /dev/null -w "%{http_code}" <URL>` で確かめ直す。

| ホスト | 結果 | 用途 |
|---|---|---|
| www2.jpx.co.jp | **到達可**(200) | 決算短信 PDF、サマリーの iXBRL、上場会社情報サービス(適時開示の一覧) |
| www.jpx.co.jp | **到達可**(200) | 上場銘柄一覧 `data_j.xlsx` |
| query1.finance.yahoo.com | **到達可**(User-Agent 必須。無いと 429) | 日足の株価 |
| www.youtube.com | 到達可(前回セッションで確認) | 検索結果からの再生数の調査 |
| www.googleapis.com / youtube.googleapis.com / oauth2.googleapis.com | **到達可**(認証なしの要求に Google から JSON のエラー応答。ダミーの認証情報には `invalid_client`。依頼時の想定「接続不可」と異なる) | YouTube Data API(クライアントライブラリの既定の送信先は youtube.googleapis.com)、OAuth トークン。**実アップロードは未実行** |
| finnhub.io | 到達可。ただし手元のキーでは日本株(6965.T)に `You don't have access to this resource.` | 使わない |
| www.release.tdnet.info(TDnet 適時開示閲覧) | **到達不可**(プロキシで拒否) | 市場全体の当日の開示一覧は取れない |
| disclosure2.edinet-fsa.go.jp(EDINET) | 到達不可 | 有価証券報告書。「過去最高」「シェア」などはここが要る |
| www.hamamatsu.com(企業サイト) | 到達不可 | 企業の公表値(シェア等) |
| support.google.com、developers.google.com | 到達不可(curl、WebFetch とも) | YouTube の規約・API 文書の原文は読めない(§7 の URL は検索結果での存在確認のみ) |
| kabutan.jp、webapi.yanoshin.jp、yutura.net | 到達不可 | — |

---

## 5. 調べた結果: 決算短信の URL と適時開示の自動取得

### 決算短信 PDF の URL(fetch_tanshin.py)
- 経路: JPX「上場会社情報サービス」 `https://www2.jpx.co.jp/tseHpFront/JJK010010Action.do?Show=Show`
  1. GET でセッション Cookie(JSESSIONID)を受け取る。
  2. `POST /tseHpFront/JJK010010Action.do` に `ListShow=ListShow&eqMgrCd=<4桁>&dspSsuPd=10&mgrMiTxtBx=&sniMtGmnId=` → 検索結果(5桁コード `69650` が hidden の値に出る)。
  3. `POST /tseHpFront/JJK010030Action.do` に `BaseJh=BaseJh&mgrCd=<5桁>&jjHisiFlg=1&sniMtGmnId=JJK010010&lstDspPg=1&dspGs=10&souKnsu=1&dspJnKbn=0&dspJnKmkNo=0` → 「基本情報」ページ(約260KB)。ここに**適時開示情報の全件**(決算情報、決定事実/発生事実、その他、縦覧書類)が、`<tr id="1101_0">` の形で、開示日・表題・PDF リンク付きで入っている(JavaScript の「さらに表示」は表示の切り替えだけで、HTML には全件ある)。
- 6965 で、FY2026 `140120261109569508.pdf`、FY2025 `140120251106589869.pdf`、FY2024 `140120241108515877.pdf` を自動で見つけた(手作業で探した3件と一致)。2016年以降の通期・中間の短信がすべて出る。
- ID の意味(観察からの推定。公式の仕様は**未確認**): `1401` + 提出日の前後の日付 `YYYYMMDD` + 連番。提出日と開示日が1日ずれることがある(FY2026 は ID が 20261109、開示は 2026/11/10)。**ID を作って推測するのではなく、一覧から拾う**設計にした。
- 同じ一覧に、サマリーの iXBRL(`081220...-ixbrl.htm`)の URL もある。ファイル名の `acedjpsm`(通期)/`qcedjpsm`(四半期)/`scedjpsy`(中間)で種類が分かる。iXBRL のサマリーはタグ付きの値(`tse-ed-t:NetSales` など)なので、extract_tanshin.py は**サマリー項目を iXBRL と照合**できる(`--list` に fetch_tanshin.py の JSON を渡す)。
- 法定開示(有価証券報告書)は一覧に表題は出るが、リンクは `javascript:void(0)`(EDINET への遷移)で、この環境では取れない。
- 副産物: 開示一覧の表題で確かめられる事実がある。例: 浜松の台本で「未確認」としていた NKT フォトニクスの所在国は、表題「当社連結子会社によるデンマーク NKT Photonics A/S の株式の取得(子会社化)…」(2022-06-24、2024-05-31 ほか)で確認できる(会社自身の開示)。
- 抽出の注意(浜松で実際に起きた): 過去の期の値は短信ごとに違うことがある。FY2023 の EPS は FY2023 短信で 276.56円、FY2024 短信の前期欄で 138.28円(2024年10月の株式分割の遡及)。FY2023 のセグメント値も組替えで違う。extract_tanshin.py は新しい短信の値を使い、両方を「短信の間で値が違う項目」に出す。

### 適時開示のイベント(candidates.py)
- **会社別なら取れる**: 上の「基本情報」ページの「決定事実/発生事実」「決算情報」「その他」の表題を、キーワード(業績予想の修正、特別損失、減損、第三者委員会、不適切、調査委員会、訂正、上場廃止、監理銘柄、特別注意銘柄、公開買付け 等)で検索する。
- **市場全体の当日の一覧は取れない**: TDnet(www.release.tdnet.info)は到達不可。上場会社情報サービスの検索フォームは会社名・コード・市場区分での検索で、開示日・表題での横断検索の入力欄は見つからなかった(フォームの input を全部確認)。
- したがって candidates.py は、**母集団**(`data_j.xlsx` の全上場銘柄、または手入力 CSV)から**値動き・出来高で一次選別**し、上位だけ会社別に開示一覧を取る2段構えにした。JPX への負荷を避けるため、会社ごとに待ち時間を入れる。

---

## 6. 完全無人公開をしない理由と承認ゲート

**理由(基礎原理)**
1. **誤りの検出は確率的で、ゼロにならない。** 浜松の例では、Opus のレビューを4回重ねても、毎回新しい誤り(取り違え・強め・欠落)が見つかった。スライドの検証では、改修で必須の注記が消えたことを3回目に見つけた。最後に人が読む工程を省くと、残った誤りがそのまま公開される。
2. **責任の所在。** 誤った数字や断定で相場に影響する発信は、金融商品取引法の不公正取引(風説の流布など)の問題になりうる(条文原本は未閲覧。`prompts/31` の法令の項)。判断した人がいない状態で公開しない。
3. **YouTube の収益化方針。** 「大量生産・反復的なコンテンツ」は収益化の対象外になりうる(§7)。銘柄コードを差し替えるだけで量産すると、まさにその形になる。人が論旨と独自の見方を確かめる工程が、品質と方針の両方を担う。
4. **不祥事の銘柄。** 事実と推測の線引きと名誉の問題があり、機械判断に任せない。

**承認ゲート(すべて人間が行う)**
| ゲート | タイミング | 確認すること | 道具 |
|---|---|---|---|
| G0 | 候補の決定 | 取り上げてよい銘柄か(不祥事フラグ、保有、利益相反) | `candidates.md` |
| G1 | 台本の確定 | 論旨、未確認事項の不使用、法令表現 | `review_vN.md`、`lint_script.py` |
| G2 | 公開前 | 承認用チェックリスト全項目(要確認の数字、未確認、法令、尺、AI 開示) | `make_checklist.py` → `publish_checklist.md` |
| G3 | アップロード後 | private のまま YouTube Studio で再生・字幕・概要欄・「改変または合成されたコンテンツ」の申告を確認して、人が公開に切り替える | YouTube Studio |

`upload_youtube.py` は `privacyStatus` を `private` に固定し、`--i-approved <チェックリストのパス>` で、チェックリストの「承認者」「承認日時」が埋まり「☑ 公開してよい」になっていないと実行しない(機械的な鍵で、なりすましを防ぐものではない。運用で守る)。

---

## 7. YouTube の規約への注意

**この環境から support.google.com / developers.google.com の本文を読めなかった。** 以下の URL は Web 検索の結果で存在を確認したもので、記述は検索結果の抜粋と報道に基づく。**原文は未閲覧(未確認)** なので、公開前に人がページを開いて確認する。

| 項目 | 内容(未確認の要約) | URL |
|---|---|---|
| 収益化ポリシー(「不自然なコンテンツ」=旧「繰り返しの多いコンテンツ」) | 大量生産・テンプレートで変化が少ない・大量に複製しやすいコンテンツは収益化の対象外。2025年7月に名称変更。2026年7月に「汎用的・反復的」「不快・満足度が低い」「センシティブな話題(金融・法律・医療など)を扱う AI ペルソナ」の3類型に整理されたと報じられている(報道: [Tubefilter 2026-07-13](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)、[TechCrunch 2026-07-20](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)) | https://support.google.com/youtube/answer/1311392 |
| 改変または合成されたコンテンツの開示 | 本物と見間違えうる改変・合成コンテンツは、アップロード時に申告する。明らかに非現実的なもの、軽微な編集は不要とされる | https://support.google.com/youtube/answer/14328491 |
| 「How this content was made」の表示 | 申告に基づく表示の説明 | https://support.google.com/youtube/answer/15447836 |
| API の videos.insert | **記述が食い違っている。** (1) 人向けのリファレンスについて、Web 検索の抜粋では「2020年7月28日以降に作られた未審査の API プロジェクトからアップロードした動画は private に制限され、解除には監査が必要」とある(原文未閲覧)。(2) 一方、google-api-python-client 2.202.0 に同梱された Google 公式の discovery 文書(youtube v3、revision 20261104)の `VideoStatus.privacyStatus` の説明は「videos.insert で値を指定しないと public が既定。…**Videos uploaded from unverified API projects are not restricted to private viewing mode.**」(本環境で読んだ)。**どちらが現行の運用かは未確認。** いずれにしても upload_youtube.py は private を明示して送るので、公開されることはない(値を省くと public になる点に注意) | https://developers.google.com/youtube/v3/docs/videos/insert |
| 合成コンテンツの API の項目 | 同じ discovery 文書に `VideoStatus.containsSyntheticMedia`(「Indicates if the video contains altered or synthetic media.」)がある。合成音声だけの動画で true にすべきかは未確認なので、upload_youtube.py は `--synthetic-field` を付けたときだけ送る | 同上(discovery 文書) |

**このパイプラインでの扱い**
- **合成音声**: ナレーション方式が「合成」の場合、音声だけでも「実在の人物の声に似せた」ものでなければ申告の対象かは**未確認**。安全側として、概要欄に「ナレーションは合成音声です」と書き、Studio の申告項目は人が判断する(`templates/description_disclaimer.md`)。実在の人物の声・顔を模した合成は使わない。
- **金融分野**: 2026年7月の整理では、金融を扱う AI ペルソナが収益化対象外の類型として報じられている(原文未確認)。AI のアバターや架空の解説者を「人物」として立てない。台本・論旨に人の独自の見方(何を比べ、何を未確認としたか)を入れる。
- **大量生産**: 銘柄コードを差し替えて同じ型の動画を連続で出さない。1本ごとに論旨(20段)を Opus と人が決め、論旨の型も変える(`templates/narration_structure.md` の「型を変える軸」)。公開頻度は人が決める。

---

## 8. 使い方(最短)

```bash
cd /home/user/aaa/pipeline
mkdir -p work/6965 && cp config.example.json work/6965/config.json      # 値を書き換える
python3 scripts/candidates.py --codes my_codes.csv --out work/_candidates  # (任意)候補の選別 → prompts/00
python3 scripts/fetch_tanshin.py 6965 --years 4 --download work/6965/src --json work/6965/src/tanshin_list.json
python3 scripts/extract_tanshin.py work/6965/src/*.txt --out work/6965/extracted --list work/6965/src/tanshin_list.json
python3 scripts/fetch_price.py 6965 --days 10 --json work/6965/price.json
# → prompts/10〜43 をエージェントに順に渡す(各プロンプトの「入力」「出力」に従う)。30↔31 は誤りが無くなるまで反復
python3 scripts/lint_script.py work/6965/narration_vN.md --data work/6965/extracted/verified_data.json \
    --slides work/6965/slides/project/slides --css work/6965/slides/project/deck.css
# → pipeline/video/ でスライド→音声→MP4(別担当)
python3 scripts/make_checklist.py --config work/6965/config.json --data work/6965/extracted/verified_data.json \
    --narration work/6965/narration_final.md --slides work/6965/slides/project --out work/6965/publish_checklist.md
# 人がチェックリストを埋め、承認者・承認日時・☑公開してよい を書く(G2)
python3 scripts/upload_youtube.py --config work/6965/config.json --i-approved work/6965/publish_checklist.md --chapters work/6965/chapters.txt --dry-run
python3 scripts/upload_youtube.py --config work/6965/config.json --i-approved work/6965/publish_checklist.md --chapters work/6965/chapters.txt   # 未検証
# → YouTube Studio で private のまま確認し、人が公開に切り替える(G3)
```

### YouTube の認証情報の用意(未検証の手順)
1. Google Cloud のプロジェクトで YouTube Data API v3 を有効にし、OAuth クライアント(デスクトップアプリ)を作る。
2. 手元の PC で `google-auth-oauthlib` の `InstalledAppFlow.from_client_secrets_file(<client_secret.json>, scopes=[".../youtube.upload", ".../youtube.force-ssl"]).run_local_server()` を実行し、得た `refresh_token` を、リポジトリの外のファイル(`~/.config/stock-video-pipeline/token.json`。`client_id`・`client_secret`・`refresh_token`)か環境変数 `YT_CLIENT_ID` / `YT_CLIENT_SECRET` / `YT_REFRESH_TOKEN` に置く。
3. `upload_youtube.py --check-token` でトークンの更新だけ試す。
4. クォータ(videos.insert の消費単位)と、カスタムサムネイルにチャンネルの確認が要る点は、公式ページで確認する(本環境から未確認)。

---

## 9. 残る課題
- EDINET(有価証券報告書)・企業サイトが到達不可のため、「過去最高」「シェア」「粗利率の低下理由」などは自動では確認できない。到達できる環境では 10段に有報の取得を足す。
- extract_tanshin.py の書式対応は、日本基準の連結短信2社(浜松、キーエンス)でしか確かめていない。IFRS・米国基準の短信、単体のみの短信、販管費明細が注記にある書式、セグメント表の列見出しが本文の［事業名］と合わない書式では「要確認」が増える(推測で埋めないので、誤った値は出にくいが、人の補完が要る)。貸借対照表(のれん残高など)、地域別売上、企業結合の注記は対象外。
- 抽出したサマリーは iXBRL と自動照合できるが、損益計算書・セグメント・CF の本表は iXBRL(XBRL の zip)を使っていない。zip は基本情報ページの `doDownload` で取れる可能性がある(未調査)。
- lint の丸め検査は、同じ丸めの値に一致する別の数字があると見逃す。最終的には 31段の数字照合表(原本の行つき)が正。
- upload_youtube.py は実アップロード未実行(認証情報なし)。未審査プロジェクトの private 制限は、文書の記述が食い違っていて未確認(§7)。
- 市場全体の適時開示の当日一覧(TDnet)は取れない。candidates.py は会社別の一覧で代用するので、母集団が大きいと時間がかかる(1銘柄あたり Yahoo 約0.6秒+JPX 約2秒)。
- YouTube の規約原文(support.google.com)は未閲覧。
- pipeline/video/(別担当)との受け渡し(スライドのパス、captions.srt、chapters.txt、draft.mp4 の置き場所)は、config の `paths` で合わせる前提で、実際の接続は未確認。
