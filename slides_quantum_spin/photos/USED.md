# スライドに組み込んだ素材(USED)

作業日: 2026-12-12。素材の説明・ライセンスの根拠は `CREDITS.md`。

## 組み込み方
- 各スライドの html から相対パス(`../../photos/...`)で `<img>` を参照する。`pipeline/video/render_slides.js`(`export_png.sh` が呼ぶ)と `render_check.js` は、描画するときに画像を data: URI として埋め込む。
- 写真カードは `deck.css` の `.photo`(白地、灰色の太枠、キャプション `.photo-cap` と出所 `.photo-src`、どちらも 24px)。本文の図解とは見た目で分けた。
- A区分でパネルを切り出したものは `photos/crops/` に置いた(PNG をそのまま切り抜いただけで、色・文字は変えていない)。画面の出典に「一部切り出し」と書いた。
- Q区分(引用)は切り抜かず、元のファイルを縦横比を変えずに縮小して載せた。画面に占める面積は、どのスライドでも1/8程度まで(最大は op-readout と news-nedo で約12%)。どれも枠とキャプションで本文と分け、出所を画面に出した。
- 既存の図解は残し、縮小・再配置して写真カードと並べた。`<aside>` は一字も変えていない(全29枚を元のファイルと照合済み)。

## スライドと素材の対応

| # | スライド | 素材ID | 使った範囲 | ファイル | 画面の出所表記 |
|---|---|---|---|---|---|
| 6 | qd-section | A01 | Fig. 1a(素子のSEM像)を切り出し | crops/A01_a.png | 出典: S. G. J. Philips et al., arXiv:2202.09252, Fig. 1a(一部切り出し、CC BY 4.0) |
| 7 | qd-size | A03 | Fig. 1a(2×2量子ドット、200 nmスケールバー)を切り出し | crops/A03_a.png | 出典: F. K. Unseld et al., arXiv:2305.19681, Fig. 1a(一部切り出し、CC BY 4.0) |
| 8 | qd-exchange | A08 | Fig. 1b(P1・J・P2の断面図)を切り出し | crops/A08_b.png | 出典: J. Y. Huang et al., arXiv:2308.02111, Fig. 1b(一部切り出し、CC BY 4.0) |
| 9 | op-rabi | A02 | Fig. 2a のうち Q1・Q2 のラビ振動を切り出し | crops/A02_a.png | 出典: S. G. J. Philips et al., arXiv:2202.09252, Fig. 2a(一部切り出し、CC BY 4.0) |
| 10 | op-drive | Q02 | 全体(改変なし) | Q02.jpg | 出所: 理化学研究所 プレスリリース(2022年1月20日)図1 |
| 11 | op-readout | Q05 | 全体(改変なし) | Q05.jpg | 出所: 理化学研究所 プレスリリース(2024年2月13日)図1 |
| 13 | si-isotope | A06 | Fig. 1b(断面像、「Si 800/50 ppm ²⁹Si」の表示あり)を切り出し | crops/A06_b.png | 出典: T. Tanttu et al., arXiv:2303.04090, Fig. 1b(一部切り出し、CC BY 4.0) |
| 16 | fid-gate | Q03 | 全体(改変なし) | Q03.jpg | 出所: 理化学研究所 プレスリリース(2022年1月20日)図3 |
| 17 | fid-qec | Q08 | 全体(改変なし) | Q08.jpg | 出所: 理化学研究所 プレスリリース(2022年8月25日)図1 |
| 19 | fid-scale | A02 | Fig. 2e(6量子ビットの測定値の表)を切り出し | crops/A02_e.png | 出典: S. G. J. Philips et al., arXiv:2202.09252, Fig. 2e(一部切り出し、CC BY 4.0) |
| 20 | cold-stages | A08 | Fig. 1a(T = 1 K の冷却の模式図とSEM像)を切り出し | crops/A08_a.png | 出典: J. Y. Huang et al., arXiv:2308.02111, Fig. 1a(一部切り出し、CC BY 4.0) |
| 21 | cold-cmos | A04 | 全体(改変なし) | A04.png | 出典: S. K. Bartee et al., arXiv:2407.15151, Fig. 1(CC BY 4.0) |
| 22 | news-timeline | Q06 | 全体(改変なし) | Q06.png | 出所: 理化学研究所 2026年10月15日 プレスリリース 図1 |
| 23 | news-nedo | Q12 | 全体(PDFの1ページ目をPNGに変換したもの。変換のほかは改変なし) | Q12.png | 出所: NEDO 量子コンピュータ次世代機開発・実証の加速 別添4 実施予定先一覧 |
| 24 | cmp-methods | A09 | Fig. 1a(表面符号の配置図)を切り出し | crops/A09_a.png | 出典: Google Quantum AI and Collaborators, arXiv:2408.13687, Fig. 1a(一部切り出し、CC BY 4.0) |

### 割り当て案から変えたところ(理由)
- qd-exchange: 割り当て案では「A01の電極部」だったが、A01は qd-section と同じ図になる。そこで、間の電極Jで相互作用を調整する様子を示す A08 の断面図にした。
- si-isotope / si-t2star: 割り当て案は「A03」だったが、A03 は qd-size で使っている。si-isotope には、残ったシリコン29の量(800/50 ppm)が図に書かれている A06 Fig. 1b を使った。si-t2star には、T2* を直接示す素材がないので入れていない。
- fid-gate: 割り当て案は「A06(予備 Q01・Q03)」。99.5% を報告した理研の評価(ランダム化ベンチマーク)そのものの図である Q03 にした。A06 は si-isotope で使っている。
- cold-stages: W01〜W03 がまだ無いので、CREDITS の「cold-stages(1 K付近のホットキュービット)」に当たる A08 Fig. 1a にした。
- news-timeline: 場所の都合で Q06 だけにした(Q07 は使っていない)。
- 使っていないもの: si-fab(W06〜W08 が未取得)、spin-history(W10 は未取得で、研究者の顔写真なので使わない方針)。A05・A07・Q01・Q04・Q07・Q09〜Q11 は今回使っていない。

## 概要欄に載せる出所の一覧(文章)

画像の出典
・S. G. J. Philips et al., "Universal control of a six-qubit quantum processor in silicon", arXiv:2202.09252 (2022), Fig. 1a, Fig. 2a, Fig. 2e(一部を切り出して使用). https://arxiv.org/abs/2202.09252 — CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
・F. K. Unseld et al., "A 2D quantum dot array in planar 28Si/SiGe", arXiv:2305.19681 (2023), Fig. 1a(一部を切り出して使用). https://arxiv.org/abs/2305.19681 — CC BY 4.0
・T. Tanttu et al., "Assessment of error variation in high-fidelity two-qubit gates in silicon", arXiv:2303.04090 (2023), Fig. 1b(一部を切り出して使用). https://arxiv.org/abs/2303.04090 — CC BY 4.0
・J. Y. Huang et al., "High-fidelity operation and algorithmic initialisation of spin qubits above one kelvin", arXiv:2308.02111 (2023), Fig. 1a, Fig. 1b(一部を切り出して使用). https://arxiv.org/abs/2308.02111 — CC BY 4.0
・S. K. Bartee et al., "Spin Qubits with Scalable milli-kelvin CMOS Control", arXiv:2407.15151 (2024), Fig. 1. https://arxiv.org/abs/2407.15151 — CC BY 4.0
・Google Quantum AI and Collaborators, "Quantum error correction below the surface code threshold", arXiv:2408.13687 (2024), Fig. 1a(一部を切り出して使用). https://arxiv.org/abs/2408.13687 — CC BY 4.0
(arXiv の図は PDF から PNG に変換し、白い余白を取り除いています。)

引用した図(著作権法32条による引用)
・理化学研究所「シリコン量子ビットで高精度なユニバーサル操作を実現」2022年1月20日 図1、図3 https://www.riken.jp/press/2022/20220120_1/
・理化学研究所「シリコン量子ビットで量子誤り訂正を実現」2022年8月25日 図1 https://www.riken.jp/press/2022/20220825_1/index.html
・理化学研究所「シリコン量子ビットの高精度読み出しを実現」2024年2月13日 図1 https://www.riken.jp/press/2024/20240213_2/index.html
・理化学研究所「シリコン量子ビットの同時高精度操作を実現」2026年10月15日 図1 https://www.riken.jp/press/2026/20261015_2/index.html
・国立研究開発法人新エネルギー・産業技術総合開発機構(NEDO)「ポスト5G情報通信システム基盤強化研究開発事業(社会課題解決に向けた量子コンピュータ次世代機開発・実証の加速)」実施体制の決定について 別添4 実施予定先一覧 https://www.nedo.go.jp/content/800058668.pdf (閲覧日 2026-12-12)


---

## 追加の組み込み(2026-12-12 追加作業)

方式は上と同じ(相対パスの `<img>`、`.photo` カード、描画時に data: URI で埋め込み)。`<aside>` は一字も変えていない(全29枚を作業前の写しと照合)。`node render_check.js` のはみ出しは既存の cover / quiz-1 の2件だけ。

| # | スライド | 素材ID | 使った範囲 | ファイル | 画面の出所表記 | 変えたところ |
|---|---|---|---|---|---|---|
| 15 | si-fab | W07 | 全体(縮小のみ) | W07.jpg | 写真: Peellden / Wikimedia Commons(CC BY-SA 3.0) | 右の列に横長の写真カード(画像136×136)を追加。カード2枚の上下の余白を詰めた。注記「図は模式図」→「左の図は模式図」 |
| 20 | cold-stages | W01 | 全体(縮小のみ) | W01.jpg | 写真: UCL Mathematical & Physical Sciences / Wikimedia Commons(CC BY 2.0) | 右の A08 カードを縮め(画像128×168)、その上に W01 のカード(画像126×168)を重ねずに縦に並べた |
| 22 | news-timeline | Q13(引用) | 全体(縮小のみ、改変なし) | Q13.png | カード: 出所: 日立製作所 2026年8月31日 発表 図1/フッター2行目: 図の出所: 日立製作所「…シリコン量子コンピュータ基盤技術を開発」2026年8月31日 hitachi.com/ja-jp/press/articles/2026/08/0831/ | 年表の左下の空き(x346〜708)にカード(画像300×141)。「海外」チップと注記を左下へ移した。カードの面積は画面の約5% |
| 24 | cmp-methods | W11、W12 | 全体(縮小のみ) | W11.jpg、W12.jpg | フッター2行目: 写真: IBM Quantum System One(OJB Quantum、CC BY 4.0)、イオントラップ(NIST、パブリックドメイン)/ Wikimedia Commons | 「超伝導」「イオン」の見出しの右に小さな枠つき写真(84×112、160×101)。3枚のカードの見出し行の高さをそろえ、上下の余白を詰めた。場所がないので、写真の表記はカード内ではなくフッターに置いた |

### 入れなかったところ(理由)
- cold-cmos: Horse Ridge の写真が取れなかった(newsroom.intel.com が CDN で拒否)。
- news-nedo: 日立 2026-07-22 の発表に体制図・ロードマップの図がない(PDF もリリースページも文字のみ)。
- spin-history: 人物写真しかないので入れない方針どおり。
- W02・W06・W08 は取得したが未使用(W01・W07 を優先。W06 は虹色の拡大写真でウェハ全体がわかりにくい)。Q14(日立 図2、シャトリング)は台本に対応する説明がないので未使用。

### 日立の原文で確認できた事実(news-nedo の「報道によると」の裏取り)
- 2026-07-22 ニュースリリース(PDF 3ページ「今後の展望」): 「2027 年度までにクラウド公開」「2028 年度に 100 量子ビット、2030 年度に 1,000 量子ビット規模の、量子誤り訂正符号を実装したシリコン量子コンピュータ試作機の実現に取り組みます」。→ 「2030年度に1000量子ビット級の試作機を目指す」は日立の原文で確認できた(○→◎)。
- 同 PDF: NEDO「ポスト5G情報通信システム基盤強化研究開発事業」テーマ「社会課題解決に向けた量子コンピュータ次世代機開発・実証の加速」に実施予定先として採択。インテル株式会社との協力で共同提案、産総研との共同研究で推進。実施期間は 2029 年 3 月まで(=スライドの「2026〜2028年度」と整合)。開発項目: ①産業品質100量子ビット向け量子ビットチップ設計・パッケージング(インテル 18A プロセス技術に基づく製造プロセス)②同 PDK(インテルが開発)③1,000量子ビット向け 3D 実装技術 ④クラウド展開(産総研 G-QuAT を通じた公開)。
- 2026-08-31 ニュースリリース: 「2027 年度のクラウド公開、2028 年度の 100 量子ビット級システム、2030 年度の 1,000 量子ビット級システムの開発をめざしています」。共有ゲート型アーキテクチャを考案し、imec の協力で 300mm ウェハプロセスで 4×4 の 16 量子ビット配列構造を試作、「すべての量子ドットの形成と一部の量子ビット操作を実証」。
- スライド news-nedo の文字と `<aside>` は変えていない(「NEDOの資料には書かれていない」「正式な数字は発表資料で」の言い方は今も正しい。画面の注記に「日立の発表資料(2026年7月22日)に記載あり」を足すかは制作者の判断)。

## 概要欄に載せる出所の追加文

画像の出典(追加)
・"Dilution Refrigerator" by UCL Mathematical & Physical Sciences, via Wikimedia Commons, CC BY 2.0. https://commons.wikimedia.org/wiki/File:Dilution_Refrigerator_(39016294284).jpg
・"12-inch silicon wafer" by Peellden, via Wikimedia Commons, CC BY-SA 3.0. https://commons.wikimedia.org/wiki/File:12-inch_silicon_wafer.jpg
・"IBM Quantum System One" by OJB Quantum, via Wikimedia Commons, CC BY 4.0. https://commons.wikimedia.org/wiki/File:IBM_Quantum_System_One.jpg
・"Ion Trap" by National Institute of Standards and Technology, via Wikimedia Commons, public domain (US Government work). https://commons.wikimedia.org/wiki/File:Ion_Trap_(6099414213).jpg
(Wikimedia Commons の写真は縮小のみで、ほかの改変はしていません。)

引用した図(著作権法32条による引用)(追加)
・株式会社日立製作所 ニュースリリース「日立、学術実証から産業応用への展開を加速するシリコン量子コンピュータ基盤技術を開発」2026年8月31日 図1 https://www.hitachi.com/ja-jp/press/articles/2026/08/0831/

参考にした発表資料(追加)
・株式会社日立製作所 ニュースリリース「日立、学術実証から産業応用への展開の加速に向け、インテル株式会社および産業技術総合研究所との協力によりシリコン量子コンピュータの研究開発を開始」2026年7月22日 https://www.hitachi.com/ja-jp/press/articles/2026/07/0722a/
