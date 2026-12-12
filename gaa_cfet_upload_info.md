# 「GAAからCFETへ」アップロード情報

動画: `pipeline/video/output_cfet/gaa_cfet.mp4`(7:52、1920×1080、ずんだもん×四国めたん)/ 字幕: `gaa_cfet.srt`(焼き込みなし)
台本: Claude Doc「GAAからCFETへ:動画台本」(https://claude.ai/artifact/K3Ds66iNXmPawkbnEaFYYv)。スライド24枚。ナレーションは台本の掛け合いを読み上げ用に整えたもの(出典の[S番号]は画面下と本欄へ移した)
サムネイル: `pipeline/thumbnail/out/thumb_g_a.png`(「なぜ立体になるのか」・推奨)/ `thumb_g_b.png`(「囲む面を1→3→4面に」)
長さ: 台本の想定は約10分ですが、ナレーション2693字を約360字/分で読むため、完成動画は約7分52秒です。

## タイトル案
- A(推奨): トランジスタはなぜ立体になるのか｜FinFET・GAA・CFETをやさしく解説
- B: GAAからCFETへ：2nm世代のトランジスタと作り方
- C: 半導体の形の進化：平面からナノシート、そして縦積みへ

## 概要欄(コピー用)

トランジスタは、小さくすると電気が漏れるという問題を、ゲートで「囲む」ことで乗り越えてきました。
この動画では、平面型からFinFET、GAA（ゲート・オール・アラウンド）、nMOSとpMOSを縦に積むCFETまでの進化と、
GAAの作り方（Si/SiGe積層と選択除去）、原子層堆積（ALD）、裏面電源、各社の現状と関連企業を、
ずんだもんと四国めたんが解説します。
特定の銘柄の売買をすすめるものではありません。

チャプター
(下の「チャプター」を貼る)

数字の出典(2026年12月12日時点の台本の調査にもとづく):
・S1 TechSpot：TSMCの2nm（N2）が量産入り https://www.techspot.com/news/110755-tsmc-2nm-n2-process-officially-enters-volume-production.html
・S2 Intel 18A テクノロジー・ブリーフ（PDF） https://www.intel.com/content/dam/www/central-libraries/us/en/documents/2026-06/foundry-18a-technology-brief.pdf
・S3 Tom's Hardware：Intel 18Aの歩留まり https://www.tomshardware.com/pc-components/cpus/intels-pivotal-18a-process-is-making-steady-progress-but-still-lags-behind-yields-only-set-to-reach-industry-standard-levels-in-2027
・S4 Tom's Hardware：imecの2026年ロードマップ https://www.tomshardware.com/tech-industry/semiconductors/imecs-2026-roadmap-details-0-3nm-nodes-by-2038-cfet-transistors-become-viable-at-0-7nm-company-redefines-moores-law-as-cell-sizes-gain-importance-for-density
・S5 EE Times Japan（2026年10月20日） https://eetimes.itmedia.co.jp/ee/spv/2610/20/news052_2.html
・S6 MONOist：Applied MaterialsのGAA向け装置 https://monoist.itmedia.co.jp/mn/articles/2603/19/news045_3.html
・S7 KOKUSAI ELECTRIC 決算資料（PDF） https://www2.jpx.co.jp/disc/65250/140120260513527733.pdf
・S8 OANDA（共同通信）：東京エレクトロン決算 https://www.oanda.jp/lab-education/market_news/kn_2026043001002446/
・S9 トリケミカル研究所 決算短信 https://www2.jpx.co.jp/disc/43690/081220260312580576_tse-acedjpsm-43690-20260313343690-ixbrl.htm
・S10 ASM International 2025年通期決算(ALD大手としての紹介のみ。数字は使っていません) https://www.globenewswire.com/news-release/2026/03/03/3248697/0/en/asm-reports-q4-and-full-year-2025-results.html

GAAの密度・電力効率の数字(約20%・約30%)と接点抵抗の低減(10〜15%)は装置メーカー(Applied Materials)自身の説明です。PowerViaの電圧降下の数字、Intel 18Aの性能・密度の数字もIntel自身の説明です。
「2nm」「A7」などの世代名の数字は、実際の寸法ではありません。
短チャネル効果、ゲートで囲む面の数、Si/SiGe積層と選択除去、ALDの4ステップ、CFETの構造は教科書的な内容で、個別の出典は付けていません。

画像: すべて制作者による自作のイラスト・グラフです(写真は使っていません)。
学習用の解説です。企業や製品を勧めるものではなく、株価には触れていません。

VOICEVOX:ずんだもん VOICEVOX:四国めたん

## チャプター(実測)
00:00 今日の問い
00:23 トランジスタは電気の蛇口
01:13 平面からFinFETへ
01:45 GAA
02:50 原子1層ずつ積むALD
03:50 裏面電源
04:27 各社の現状
05:22 CFET
06:10 関連企業
07:15 まとめ

## 設定
- 公開範囲: 限定公開で確認してから
- 合成音声・自作図の開示: 「改変または合成されたコンテンツ」=はい(合成音声)
- 公開前チェック: Blueqatの名前・出典、勤務先の名前は動画・概要欄に含めていません。

## 確認できていない点(制作メモ・台本のとおり)
- TSMC N2の量産時期は報道記事によるもので、TSMCの発表資料そのものは確認していません。
- imecのロードマップの年は研究機関の見通しで、各社の実際の量産時期とは一致しない可能性があります。
- Intel 18Aの歩留まり(2027年に業界水準)は報道です。
- GAAの密度・電力効率の数字は装置メーカー自身の説明で、画面・ナレーションでもそう断っています。
- 出典10件の本文は、このセッションでは再確認していません(多くのホストがこの環境から開けないため)。
