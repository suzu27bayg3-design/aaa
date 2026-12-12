# 「耐量子暗号とQ-Day」アップロード情報

動画: `pipeline/video/output_pqc/pqc_qday.mp4`(8:47、1920×1080、ずんだもん×四国めたん)/ 字幕: `pqc_qday.srt`(焼き込みなし)
台本: Claude Doc「耐量子暗号とQ-Day:動画台本」(https://claude.ai/artifact/CnMneWNbWM6aNoCdP7k7y8)。スライド25枚。ナレーションは台本の掛け合いを読み上げ用に整えたもの(出典の[S番号]は画面下と本欄へ移した)
サムネイル: `pipeline/thumbnail/out/thumb_k_a.png`(「量子コンピュータで暗号は破られる?」・推奨)/ `thumb_k_b.png`(「暗号を今のうちに切り替える理由」)
長さ: 台本の想定は約10分ですが、ナレーション2955字を約350字/分で読むため、完成動画は約8分47秒です。

## タイトル案
- A(推奨): 量子コンピュータで暗号は破られるのか｜耐量子暗号（PQC）のしくみ
- B: Q-Dayと耐量子暗号：ショアのアルゴリズムから2035年の移行期限まで
- C: RSAが破られる理由と新しい暗号：格子問題をやさしく解説

## 概要欄(コピー用)

量子コンピュータが完成すると、RSAや楕円曲線暗号など今の公開鍵暗号は破られるとされています。
この動画では、公開鍵暗号のしくみ、ショアのアルゴリズムが素因数分解を周期探しに変える仕組み（15を例に）、
必要な量子ビット数の見積もり、今盗んで後で解く攻撃、格子問題にもとづく耐量子暗号（ML-KEMなど）と
米国・日本の移行期限を、ずんだもんと四国めたんが解説します。
特定の銘柄の売買をすすめるものではありません。

チャプター
(下の「チャプター」を貼る)

数字の出典(2026年12月12日時点の台本の調査にもとづく):
・S1 NIST：最初の3つの耐量子暗号標準を確定（2024年8月） https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards
・S2 NIST：HQCを5番目のアルゴリズムに選定（2025年3月） https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption
・S3 NIST IR 8547 https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf 、Help Net Security（2026年10月28日） https://www.helpnetsecurity.com/2026/10/28/nist-post-quantum-cryptography-migration-roadmap/
・S4 @IT（2025年12月8日） https://atmarkit.itmedia.co.jp/ait/articles/2512/08/news045.html
・S5 Google Research：Gidney（2025年5月） https://research.google/pubs/how-to-factor-2048-bit-rsa-integers-with-less-than-a-million-noisy-qubits/
・S6 NEC 発表（2026年11月17日） https://jpn.nec.com/press/202611/20261117_01.html
・S7 SEALSQ 2025年度決算 https://www.sealsq.com/investors/news-releases/sealsq-announces-fy-2025-audited-financial-results-reaffirms-q1-2026-expectations-fy-2026-guidance-updates-on-partnerships-and-qs7001-cer-1774986684216
・S8 Google：Willow（2025年10月） https://blog.google/technology/research/quantum-hardware-verifiable-advantage/
・S9 Harvard Gazette（2025年9月） https://news.harvard.edu/gazette/story/2025/09/clearing-significant-hurdle-to-quantum-computing

計算した値: 15の例(7を掛けて15で割った余りは 7,4,13,1 の周期4、7²=49、最大公約数 3 と 5)、共通鍵の鍵長の換算(探索の手間が平方根なので128ビット→約64ビット相当)、2019年約2000万→100万弱は20分の1以下。
2048ビットのRSA鍵が約617桁であること、ショアのアルゴリズムの年(1994年)、楕円曲線暗号の説明は教科書的な内容で、個別の出典は付けていません。

画像: すべて制作者による自作のイラスト・グラフです(写真は使っていません)。
学習用の解説です。企業や製品を勧めるものではなく、株価には触れていません。

VOICEVOX:ずんだもん VOICEVOX:四国めたん

## チャプター(実測)
00:00 今日の問い
00:29 公開鍵暗号のしくみ
01:45 量子コンピュータは何を破るか
03:30 Q-Dayはいつか
04:26 今盗んで後で解く
05:05 新しい暗号(耐量子暗号)
06:26 移行の期限
06:57 量子鍵配送と関連企業
08:00 まとめ

## 設定
- 公開範囲: 限定公開で確認してから
- 合成音声・自作図の開示: 「改変または合成されたコンテンツ」=はい(合成音声)
- 公開前チェック: Blueqatの名前・出典、勤務先の名前は動画・概要欄に含めていません。

## 確認できていない点(制作メモ・台本のとおり)
- Q-Dayの時期は断定していません(スライド13は「見積もりは大きく割れている」とだけ言っています)。
- 格子問題が量子で解けないことは証明されていないため、「速く解く方法が知られていない」と表現しています。
- 日本株で耐量子暗号の売上を分けて開示している会社は見つかっていません(台本・動画でもそう言っています)。株価には触れていません。
- 出典9件の本文は、このセッションでは再確認していません(多くのホストがこの環境から開けないため)。15の例と鍵長の換算は計算し直して一致を確認しました。
