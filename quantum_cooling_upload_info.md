# 「量子コンピュータを冷やす技術」アップロード情報

動画: `pipeline/video/output_cryo/quantum_cooling.mp4`(11:31、1920×1080、ずんだもん×四国めたん)/ 字幕: `quantum_cooling.srt`(焼き込みなし)
台本: Claude Doc「量子コンピュータを冷やす技術:動画台本」(https://claude.ai/artifact/E4q9CXB4Dtr5smxbsUUPDf)。スライド31枚。ナレーションは台本の掛け合いを読み上げ用に整えたもの(出典の[S番号]は画面下と本欄へ移した)
サムネイル: `pipeline/thumbnail/out/thumb_c_a.png`(「宇宙より冷たい」・推奨)/ `thumb_c_b.png`(「金色のシャンデリア」)

## タイトル案
- A(推奨): 量子コンピュータはなぜ10ミリケルビンまで冷やすのか｜希釈冷凍機のしくみ
- B: 宇宙より冷たい量子コンピュータ:ヘリウム3で冷やす仕組み
- C: 4K冷凍機と希釈冷凍機:量子コンピュータを冷やす技術の基礎

## 概要欄(コピー用)

量子コンピュータのチップは、宇宙の背景放射(約2.7 K)よりも冷たい約10ミリケルビンで動いています。
この動画では、なぜそこまで冷やすのか(熱の揺さぶりと量子ビットのエネルギー)、
4K冷凍機(パルス管)と希釈冷凍機(ヘリウム3とヘリウム4の相分離)の原理、
配線の熱やヘリウム3の供給といった課題を、ずんだもんと四国めたんが解説します。
前回のシリコンスピン量子ビットの回とあわせてご覧ください。

チャプター
(下の「チャプター」を貼る)

数字の出典(2026年12月12日に台本作成時に確認):
・宇宙マイクロ波背景放射 約2.725 K: NASA WMAP https://science.nasa.gov/mission/wmap/wmap-overview/
・量子ビット周波数 約5 GHz、ボルツマン因子: Krantz et al. 2019 https://arxiv.org/abs/1904.06560v2
・パルス管冷凍機: Radebaugh (NIST) 2003 https://trc.nist.gov/cryogenics/Papers/Review/2003-Pulse_Tube_Cryocoolers.pdf
・希釈冷凍機の用語解説: JST https://www.jst.go.jp/pr/info/info523/yougo.html
・希釈冷凍機のしくみ(0.87 K、6.6%、混合室など): Bluefors https://bluefors.com/stories/how-does-a-dilution-refrigerator-work/
・段ごとの温度と冷却能力、配線: Krinner et al. 2019 https://arxiv.org/abs/1806.07862
・IBM Quantum ブログ(モジュール式の極低温システム、2026年8月19日) https://www.ibm.com/quantum/blog/modular-cryogenics/md
・ヘリウム3の需給: 米エネルギー省 https://www.isotopes.gov/Supply-and-Demand-of-Helium-3
・ヘリウム: USGS Mineral Commodity Summaries 2026 https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-helium.pdf
・月面ヘリウム3の購入契約(2025年9月16日): Bluefors発表 https://bluefors.com/news/bluefors-to-source-helium-3-from-the-moon-with-interlune-to-power-next-phase-of-quantum-industry-growth/
・カタール施設の停止(報道): EE Times Japan 2026-04-09 https://eetimes.itmedia.co.jp/ee/articles/2604/09/news030.html
・日本の液体ヘリウムの用途(報道): 共同通信 2026-04-04 https://www.oanda.jp/lab-education/market_news/kn_2026040401000867/
・1.5 Kで動作するシリコン量子ビット: Yang et al., Nature 2020 https://www.nature.com/articles/s41586-020-2171-6.pdf
・連続断熱消磁: CORDIS kiutra (C)ADR https://cordis.europa.eu/project/id/960217
・国産希釈冷凍機: アルバック発表(2025年4月) https://www.nasdaq.com/press-release/ulvac-develops-dilution-refrigerator-quantum-computers-2025-04-23
・国産超伝導量子コンピュータの稼働: 理化学研究所(2025年7月28日) https://www.riken.jp/pr/news/2025/20250728_2/index.html

計算した値(出典の式・物理定数から制作者が計算): 5 GHzの段差=約0.24 K、勝手に1になる割合 exp(−hf/kT)、20 mK→300 Kへ1 µWで最低約15 mW、4 K段と混合室の約8万倍、スチルと混合室の約2000倍、2.725 K÷0.01 K=約270倍。
冷却能力の数字(30 W/1.5 W/40 mW/200 µW/19 µW)は大型機1台の例で、機種で異なります。
ヘリウム供給の数字(カタール、MRI向け約7割)は報道に基づくもので、公的統計ではありません。

画像: すべて制作者による自作のイラスト・グラフです(写真は使っていません)。
学習用の解説です。企業や製品を勧めるものではありません。

VOICEVOX:ずんだもん VOICEVOX:四国めたん

## チャプター(実測)
00:00 前回からのつながり、今日の問い
00:40 温度のものさし
01:36 なぜ冷やすのか
02:47 ガスで冷やす 4K冷凍機
04:12 希釈冷凍機の原理
06:39 冷やす力と配線の壁
08:13 ヘリウム3とヘリウム4
09:40 冷やし方の新しい道
10:52 まとめ

## 設定
- 公開範囲: 限定公開で確認してから
- 合成音声・自作図の開示: 「改変または合成されたコンテンツ」=はい(合成音声)
- 公開前チェック: 勤務先・競合の社名とヘリウム価格の見通しは動画・概要欄に含めていません(台本の方針どおり)。Blueqatの名前・出典も使っていません。

## 確認できていない点(制作メモ)
- 出典17件のうち、Claude Docの台本が「2026年12月12日に各ページを開いて確認した」とする内容は、このセッションでは再確認していません(多くのホストがこの環境から開けないため)。計算で再現できる数値(0.24 K、各割合、15 mW、8万倍、2000倍、270倍)は計算し直して一致を確認しました。
- 三重水素がヘリウム3に変わる速さ(半減期)は台本どおり「時間とともに」と表現し、数値は出していません。
- 前回の動画で希釈冷凍機や1 K付近の研究に触れたかは未確認です(台本の制作メモのとおり)。
- 概要欄のBluefors発表・解説ページはメーカー自身の資料です。
