# 「光電融合(CPO):AIの配線を光に変える技術」アップロード情報

動画: `pipeline/video/output_cpo/cpo_photonics.mp4`(13:06、1920×1080、ずんだもん×四国めたん)/ 字幕: `cpo_photonics.srt`(焼き込みなし)
台本: Claude Doc「光電融合(CPO)の回 台本」(https://claude.ai/artifact/QbrN4ast68RJzTkTuRLFQQ)。スライド31枚。ナレーションは台本の掛け合いを読み上げ用に整えたもの(出典の[S番号]は画面下と本欄へ移した)
サムネイル: `pipeline/thumbnail/out/thumb_p_a.png`(「AIの配線を光に変える」・推奨)/ `thumb_p_b.png`(「光は1 km進んでも約4%しか弱まらない」)
長さ: 台本の想定は約10分30秒でしたが、VOICEVOX 1.1倍速で約350字/分(台本の想定は300字/分)、ナレーション4436字のため約12分37秒+スライド間の間で、完成動画は13分06秒です。

## タイトル案
- A(推奨): 光電融合(CPO)とは何か｜AIデータセンターの配線を光に変える理由
- B: なぜ銅線ではもう苦しいのか:表皮効果からCPOまで
- C: シリコンフォトニクスとCPOの基礎:NTT IOWNと関連企業の持ち場

## 概要欄(コピー用)

AIデータセンターでは、GPUどうしをつなぐ「配線」の電力と速度が壁になっています。
この動画では、銅線の信号が弱まる理由(表皮効果・誘電損失)、光ファイバーの強さ、
シリコンフォトニクス(変調器・受光器・ゲルマニウム・光源の課題)、
プラガブルからCPO(コ・パッケージド・オプティクス)への流れ、NTTのIOWNと国の支援、
市場予測の読み方、関連企業の持ち場を、ずんだもんと四国めたんが解説します。
投資の推奨ではありません。

チャプター
(下の「チャプター」を貼る)

出典(台本の出典一覧S1〜S18):
・S1 種村拓夫(東京大学)電気磁気学I 補足資料(2019年) https://www.ee.t.u-tokyo.ac.jp/~tanemura/lecture/EM/hosoku/EM2019-5_hosoku.pdf
・S2 アナログ・デバイセズ「ケーブル損失の影響」(2009年) https://www.analog.com/jp/resources/technical-articles/impact-of-cable-losses.html
・S3 Tan et al., Co-packaged optics (CPO): status, challenges, and solutions(Front. Optoelectron. 2023) https://pmc.ncbi.nlm.nih.gov/articles/PMC10027985/
・S4 Razdan et al.(Cisco)Co-Packaged Optics Integration for Hyperscale Data Centers https://eps.ieee.org/images/files/Photonics_TC_Co-Packaged_Optics_Final.pdf
・S5 Corning SMF-28 Ultra 製品情報 https://csmedia.corning.com/media/worldwide/coc/documents/Fiber/product-information-sheets/PI-1424-AEN.pdf
・S6 Reed et al., Recent breakthroughs in carrier depletion based silicon optical modulators https://eprints.soton.ac.uk/367536/1/Modulator_20review_20-_20submitted.pdf
・S7 木村忠正・一色秀夫「シリコン発光デバイス―現状と展望」(光学37巻1号、2008年) https://annex.jsap.or.jp/photonics/kogaku/public/37-01-kaisetsu3.pdf
・S8 大津元一・川添忠「ドレスト光子によるバルク結晶シリコン発光素子」(光学43巻8号、2014年) https://annex.jsap.or.jp/photonics/kogaku/public/43-08-kaisetsu1.pdf
・S9 Broadcom発表:Tomahawk 6 – Davisson(2025年10月8日) https://investors.broadcom.com/news-releases/news-release-details/broadcom-announces-tomahawkr-6-davisson-industrys-first-1024
・S10 NVIDIA発表:Spectrum-X/Quantum-X Photonics(2025年3月18日) https://nvidianews.nvidia.com/news/nvidia-spectrum-x-co-packaged-optics-networking-switches-ai-factories
・S11 EE Times Japan(2026年11月18日)NTT R&D FORUM 2026 https://eetimes.itmedia.co.jp/ee/articles/2611/18/news059.html
・S12 INTERNET Watch(2025年10月9日)NTT「IOWN 2.0」 https://internet.watch.impress.co.jp/docs/news/2053692.html
・S13 経済産業省 ポスト5G「光チップレット実装技術の研究開発」 https://www.meti.go.jp/policy/mono_info_service/joho/post5g/pdf/240130_theme_02.pdf
・S14 EE Times Japan(2025年12月23日)古河電工のDFBレーザー投資 https://eetimes.itmedia.co.jp/ee/articles/2512/23/news032.html
・S15 古河電工発表(AFPBB掲載、2026年10月30日) https://www.afpbb.com/articles/-/3660144
・S16 電波新聞(2026年5月21日)フジクラ2026年3月期決算 https://dempa-digital.com/article/716020
・S17 Lightwave(2026年3月10日)LightCounting予測 https://www.lightwaveonline.com/home/article/55362899/ai-scale-up-raises-the-stakes-for-transceivers-and-cpo-adoption
・S18 TechInsights(2026年8月21日) https://www.techinsights.com/blog/co-packaged-optics-cpo-market-supply-chain-ecosystem

計算した値(出典の式・値から制作者が計算): 光ファイバー1 kmの損失0.18 dB → 約4%(10^-0.018)、1 pJ/bit × 102.4 Tbps ≒ 約100 W。
消費電力の数字(約70%減、3.5倍、約50%など)は各社の発表で、比べる条件は会社ごとに異なります。
市場予測(LightCountingとTechInsights)は数える範囲が違い、数字を直接比べられません(スライド25で説明)。

画像: すべて制作者による自作のイラスト・グラフです(写真は使っていません)。
学習用の解説です。企業や製品を勧めるものではなく、株価には触れていません。

VOICEVOX:ずんだもん VOICEVOX:四国めたん

## チャプター(実測)
00:00 導入
00:55 電気の配線はなぜ苦しいか
02:38 光で運ぶ
03:44 シリコンフォトニクス
05:47 プラガブルからCPOへ
07:50 NTTのIOWNと国の支援
09:22 市場の数字
10:17 関連企業
12:23 まとめ

## 設定
- 公開範囲: 限定公開で確認してから
- 合成音声・自作図の開示: 「改変または合成されたコンテンツ」=はい(合成音声)
- 公開前チェック: Blueqatの名前・出典、勤務先の名前は動画・概要欄に含めていません。

## 確認できていない点(制作メモ・台本の書き方のまま)
- NTTの商用化時期: 2025年10月の報道では「2026年第4四半期に商用サンプル」(S12)、2026年11月の報道では「2026年度末に商用化」(S11)。動画は新しい方に従い、確定とは言っていません。
- Broadcomの出荷状況は発表文から確認できていません。NVIDIAのEthernet CPOの出荷も未確認で、2025年3月の発表のみを使っています。
- フジクラのCPO向け売上は見つかっていません(S16は電波新聞の記事で、決算短信は開いていません)。
- 新光電気工業の証券コードは表示していません(上場状況未確認)。
- 出典18件のうち、台本が確認したとする内容は、このセッションでは再確認していません(多くのホストがこの環境から開けないため)。計算できる数値は計算し直して一致を確認しました。
