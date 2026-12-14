# HBM(積層メモリ)の回:アップロード情報

- 動画: `pipeline/video/output_hbm/hbm_memory.mp4`(長さ 11:24・29枚・ナレーション4077字。台本の想定は約10分)。字幕 `hbm_memory.srt`
- 台本: 「HBM(積層メモリ)の回 台本」 https://claude.ai/artifact/97J5qzYSo33VfYj67hUrLn
- サムネイル: `pipeline/thumbnail/out/thumb_h_a.png`(「HBMとは何か」・推奨) / `thumb_h_b.png`(「帯域＝本数×速さ」)
- 作り方: 動き(文の開始に合わせたアニメ)・約0.33秒のクロスフェード・ごく弱いズーム・loudnorm(-14.2 LUFS)・ステレオAAC192kの新方式。話者交代の間0.10秒、スライド境目は話者交代0.25秒/同じ話者0.45秒。

## タイトル案(Aを推奨。台本のとおり)
- A: HBMとは何か｜AIチップの横に積まれたメモリが速い理由
- B: 帯域＝本数×速さ:HBMがDRAMを縦に積む理由
- C: メモリの壁とHBMの基礎:TSV・CoWoS・熱と関連企業の持ち場

## 概要欄(コピー用)
```
AIの性能は、計算の速さだけでなく、メモリからデータを運ぶ速さで決まります。今回は、DRAMを縦に積んでGPUのすぐ横に置くHBM(広帯域メモリ)を、帯域＝本数×速さの原理から解説します。TSV、インターポーザ(CoWoS)、熱の問題、世代の進化、関わる企業の持ち場まで扱います。企業の紹介は投資をすすめるものではありません。出典は以下にまとめています。

■チャプター
00:00 導入
00:37 なぜAIはメモリで詰まるか
02:30 帯域＝本数×速さ
04:02 縦に積む(TSV)
05:53 横に並べる(インターポーザ)
07:17 熱
08:05 世代の進化
09:20 関連企業
10:42 まとめ

■出典(2026年12月12日に台本の書き手が各ページを開いて確認したもの)
S1 JEDEC発表:JESD270-4 HBM4規格(Business Wire、2025年4月16日) https://businesswire.com/news/home/20250416843598/en/JEDEC-and-Industry-Leaders-Collaborate-to-Release-JESD270-4-HBM4-Standard-Advancing-Bandwidth-Efficiency-and-Capacity-for-AI-and-HPC
S2 JEDEC発表:HBM3規格(Business Wire、2022年1月27日) https://www.businesswire.com/news/home/20220127005320/en/JEDEC-Publishes-HBM3-Update-to-High-Bandwidth-Memory-HBM-Standard
S3 JEDEC発表:GDDR7規格(Business Wire、2024年3月5日) https://www.businesswire.com/news/home/20240305637931/en/JEDEC-Publishes-GDDR7-Graphics-Memory-Standard
S4 Gholami et al., AI and Memory Wall(arXiv 2403.14123、IEEE Micro 2024) https://arxiv.org/html/2403.14123v1
S5 Pedram et al.(Horowitz研究室), Dark Memory and Accelerator-Rich System Optimization in the Dark Silicon Era(arXiv 1602.04183) https://arxiv.org/pdf/1602.04183
S6 O'Connor et al.(NVIDIA), Fine-Grained DRAM(MICRO 2017) https://research.nvidia.com/sites/default/files/pubs/2017-10_Fine-Grained-DRAM%3A-Energy-Efficient/oconnor_and_chatterjee.micro2017.pdf
S7 Liu et al., RAIDR: Retention-Aware Intelligent DRAM Refresh(ISCA 2012、CMU) https://www.pdl.cmu.edu/ftp/NVM/raidr-isca12.pdf
S8 NVIDIA H100 製品ページ https://www.nvidia.com/en-us/data-center/h100/
S9 NVIDIA Vera Rubin NVL72 製品ページ https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72
S10 Wccftech(2026年10月29日)NVIDIAのRubin仕様変更に関する声明 https://wccftech.com/nvidia-official-statement-on-vera-rubin-spec-change/
S11 AMD発表:Radeon R9/R7 300シリーズとHBM(2015年6月16日) https://ir.amd.com/news-events/press-releases/detail/619/amd-ushers-in-a-new-era-of-pc-gaming-with-radeontm-r9-and-r7-300-series-graphics-line-up-including-worlds-first-graphics-family-with-revolutionary-hbm-technology
S12 SK hynix発表:HBM4開発完了(2025年9月12日) https://news.skhynix.com/sk-hynix-completes-worlds-first-hbm4-development/
S13 SK hynix Newsroom:MR-MUFの解説(2024年7月30日) https://news.skhynix.com/rulebreaker-revolutions-mr-muf-unlocks-hbm-heat-control/
S14 Samsung発表:HBM4の量産出荷(2026年2月12日) https://news.samsungsemiconductor.com/global/samsung-ships-industry-first-commercial-hbm4/
S15 Micron発表:HBM4の量産(2026年3月16日) https://micron.gcs-web.com/node/50236
S16 TSMC 3DFabric:CoWoS https://3dfabric.tsmc.com/english/dedicatedFoundry/technology/cowos.htm
S17 TechPowerUp(2024年3月13日)HBM4の厚さ上限の緩和(ZDNet Koreaの報道を紹介) https://techpowerup.com/320314/jedec-agrees-to-relax-hbm4-package-thickness
S18 TrendForce(2026年4月1日)JEDECがHBMの高さ上限の緩和を検討との報道 https://www.trendforce.com/news/2026/04/01/news-jedec-reportedly-plans-to-relax-hbm-height
S19 TechNews(2026年11月9日)TOWAの業績予想上方修正 https://finance.technews.tw/2026/11/09/towa-raises-financial-forecast/
S20 EE Times Japan(2026年4月23日)ディスコ2025年度決算 https://eetimes.itmedia.co.jp/ee/articles/2604/23/news056.html

高さの上限(720・775・900 µm)は報道による数字です。
スライド7・8の計算、スライド11の「約10倍」、スライド16の「1枚あたり平均約46 µm以下」、スライド22の「1024本」、スライド24の倍率は、出典の数値から計算したものです。
画像:すべて自作の図です。
学習用の解説です。特定の銘柄の売買をすすめるものではありません。

VOICEVOX:ずんだもん VOICEVOX:四国めたん
```

## 台本から変えた点(要確認)
- スライド16: 台本は「1枚あたり平均45マイクロメートル未満」ですが、775÷17=45.6 なので「未満」は正しくありません。動画では「平均約46マイクロメートル以下」(画面は「約46 µm以下・775÷17≒45.6」)にしました。台本側の訂正もお願いします。概要欄の計算注記も同じ表現にしています。
- スライド19: 画面の内訳(1.21+2.24+0.3=3.75)は合計約3.9に届かないため、画面に「合計 約3.9 pJ/bit(ほかの分を含む)」と添えました(ナレーションは台本どおり)。
- チャプター名: 区切りの「:」で切れないよう、「縦に積む(TSV)」「横に並べる(インターポーザ)」と表記しました。

## 設定
- 公開範囲: 限定公開で確認後に公開 / 合成音声の開示: はい
- 守った点: 高さ上限は画面にも「報道」と書き、ナレーションも「報道によると」/ 図はすべて自作・企業の写真なし / Blueqatの名前・写真なし / 株価・投資判断なし(スライド25に「投資の推奨ではありません」)

## 確認できなかった点(台本から引き継ぎ)
- 出典ページの本文は、このセッションでは再確認していません(多くのホストがこの環境から開けないため)。台本の記載をそのまま使っています。
- 高さの上限(720・775・900 µm)は韓国の報道によるもので、JEDECのHBM4発表文には書かれていません。
- スライド8の「約990兆回」はNVIDIAの疎性ありの1,979 TFLOPSを半分にした自前の換算、「約300回」はそれを3.35 TB/sで割った値です。スライド7・8は1件ずつトークンを作る場合を単純化した見積もりです。
- RubinにHBMが何個載っているか、GDDR7の本数と1本あたりの速さは確かめていません。
- 「2.5次元実装」の呼び方、ハイブリッド接合の説明、TSVの構造、線の充電エネルギー(容量×電圧²)は一般的な説明で、出典の文言では確かめていません。
- TOWAとディスコの装置がHBMのどの工程で使われるかは確かめていません。TOWAの数字はTechNewsの記事で、会社の開示資料そのものは開いていません。
- 省電力や放熱の数字(40%、36%、30%、3倍など)はいずれも各社の発表値で、比較条件はそろっていません。
- 尺は台本の想定(約10分)より長く11:24になりました。短くするなら、台本のメモのとおりスライド2・12・27が削る候補です。
