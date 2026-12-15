# High-NA EUV露光の回:アップロード情報

- 動画: `pipeline/video/output_euv/high_na_euv.mp4`(長さ 15:19・40枚・ナレーション5142字。台本の29枚に、ASML公式ページなど公開資料にもとづく説明を足し、自前の計算のスライドは外した)。字幕 `high_na_euv.srt`、チャプター `chapters.txt`
- 台本: 「High-NA EUV露光:動画台本」 https://claude.ai/artifact/3WVjg3ExYKkALzFFFkQ6RP
- サムネイル: `pipeline/thumbnail/out/thumb_e_a.png`(「High-NA EUVとは」・推奨) / `thumb_e_b.png`(「NAを0.33→0.55」)
- 作り方: 動き・クロスフェード・ごく弱いズーム・loudnorm(-14.0 LUFS)・ステレオAAC192k。話者交代の間0.10秒。読みは `slides_euv/readings_euv.json` で音声だけ直し、字幕・画面は原文のまま。

## タイトル案(台本のとおり。Aを推奨)
- A: 1台3.8億ドルの露光装置「High-NA EUV」は何を変えるのか【ずんだもん解説】
- B: 波長13.5 nmの光と鏡で回路を描く:High-NA EUVの仕組み【ずんだもん解説】
- C: NAを0.33から0.55へ:最先端チップの露光装置を式1本で解説【ずんだもん解説】

## 概要欄(コピー用)
```
スマホやAIのチップは、光で回路を焼き付けて作ります。その最先端の装置「High-NA EUV露光装置」は1台約3億8000万ドル。
この動画では、解像度＝k1×波長÷NAという式を手がかりに、EUVの光の作り方、NAを0.33から0.55に上げると何が変わるのか、新しく出てくる課題、各社の動きを解説します。

※数字は2026年12月時点で公開されている資料にもとづきます。
※特定の銘柄の売買をすすめるものではありません。投資の判断はご自身でお願いします。
※図はすべて自作のイラストです。

■チャプター
00:00 導入
00:49 光で回路を描く
04:55 EUVの光の作り方
06:59 High-NAで何が変わるか
11:21 各社の動き
13:28 支える会社
14:36 まとめ

■出典(2026年12月14日に台本の書き手が開いたもの)
S1 ASML「The hottest thing about ASML machines」 https://www.asml.com/en/discover/hot-machines
S2 ASML「Lenses and mirrors」 https://www.asml.com/technology/lithography-principles/lenses-and-mirrors
S3 ASML「Light and lasers」 https://www.asml.com/en/technology/lithography-principles/light-and-lasers
S4 imec「High-NA EUVL: a leap in resolution」 https://imec-int.com/en/articles/high-na-euvl-next-major-step-lithography
S5 Tom's Hardware「ASML's roadmap for chipmaking lithography tools examined」(2026年5月1日) https://www.tomshardware.com/tech-industry/semiconductors/asml-lithograpy-roadmap-examined-from-duv-to-hyper-na
S6 ASML「TWINSCAN EXE:5200B」製品ページ https://www.asml.com/en/products/euv-lithography-systems/twinscan-exe-5200b
S6b ASML「TWINSCAN EXE:5000」 https://www.asml.com/en/products/euv-lithography-systems/twinscan-exe-5000
S6c ASML「TWINSCAN NXE:3800E」 https://www.asml.com/en/products/euv-lithography-systems/twinscan-nxe-3800e
S7 電波新聞デジタル「レーザーテック、最新EUVマスク欠陥検査装置を披露」(2025年12月15日) https://dempa-digital.com/?p=703063
S8 EE Times Japan「『世界最大級』フォトレジスト製造棟が完成 東京応化工業」(2026年10月13日) https://eetimes.itmedia.co.jp/ee/articles/2610/13/news027.html
S9 Business Insider Japan「AGCの半導体事業」(2025年12月22日) https://www.businessinsider.jp/article/2512-agc-semiconductor-business/?page=2

「自前の計算」と書いた数字(約570億円=1ドル150円の目安、193÷13.5≒14.3、13×0.33÷0.55≒7.8 nm、0.55÷0.33≒1.7、1.7×1.7≒2.9)は出典の数字から計算したもので、出典そのものには書かれていません。解像度＝k1×波長÷NAは光学の一般的な式として扱っています。
マスクブランクスのシェアは調査会社の推計を記事が紹介したものです。

VOICEVOX:ずんだもん VOICEVOX:四国めたん
```

## 設定
- 公開範囲: 限定公開で確認後に公開 / 合成音声の開示: はい
- 守った点: 公開しない / 図はすべて自作でメーカーの写真なし / 勤務先の名前・Blueqatの名前なし / 光源まわりの気体の話なし / 「確認できなかった点・制作メモ」どおり(多層膜の材料名、縮小率を向きで変える理由、4倍・8倍の理由、Samsungの1台目の時期は言わない) / 売買をすすめない(スライド25〜29に注記)
S10 ASML「Mechanics & mechatronics」 https://www.asml.com/en/technology/lithography-principles/mechanics-and-mechatronics
S11 ASML「Pushing k1 further」 https://www.asml.com/en/technology/lithography-principles/pushing-k1-further
S12 ASML「Measuring accuracy」 https://www.asml.com/en/technology/lithography-principles/measuring-accuracy
S13 ASML「EUV lithography systems」 https://www.asml.com/en/products/euv-lithography-systems
(ほか S6b EXE:5000 https://www.asml.com/en/products/euv-lithography-systems/twinscan-exe-5000 、S6c NXE:3800E https://www.asml.com/en/products/euv-lithography-systems/twinscan-nxe-3800e)

## 台本から変えた点
- スライド28: 台本の「①②③」は音声で読めないため、ナレーションを「1つ目、2つ目、3つ目、」にしました(字幕もこの表記)。
- 「図や公開資料をもう少し使って説明してほしい」との要望で、台本にない7枚を足しました(k1の逆算=スライド8、焦点深度の比較=21、光の通り道=15、Hyper-NAの試算=28、価格の比較=29、年表=30、使った公開資料の一覧=34)。数字は台本・出典のものと「自前の計算・試算」だけで、新しい事実は足していません。Hyper-NAの試算(約5.9 nm・約5.2 nm)は式に入れただけで、出典の数字ではありません。
- 尺は台本の想定(約10分)より長い15:19(内容を厚くしたため)になりました。

- 「内容が薄い・余白が多い・自前の計算は不要」との指摘で、①自前の計算のスライド(k1の逆算・Hyper-NAの試算・価格の円換算・倍率)を外し、②ASML公式ページ(S2・S3・S10〜S13)の事実にもとづくスライド6枚(波長の歴史、NAとDUV液浸、k1を下げる工夫、EUVとDUVの役割分担、鏡の熱補正、機械の精度、計測)を足し、③図と文字を大きくして余白を減らしました。
- 2026年12月15日、ASML公式ページ(S6・S6b・S6c)をこのセッションで開いて数字を確認し、仕様の比較スライド(33枚目)を自作の図で足しました。確認した値: NXE:3800E=NA0.33・13 nm・毎時220枚以上(30 mJ/cm²)、EXE:5000=NA0.55・8 nm・毎時110枚以上(50 mJ/cm²)、EXE:5200B=NA0.55・8 nm・毎時175枚以上(50 mJ/cm²)、1.7倍・2.9倍・コントラスト40%増。ASMLの写真は使っていません(報道目的のみ・©ASML、利用規約で無断転載禁止のため、使うかは主さんの判断待ち)。

## 確認できなかった点(台本から引き継ぎ)
- 出典の本文は、このセッションでは再確認していません(台本の記載をそのまま使っています)。
- 約570億円は1ドル150円で計算した目安です。公開時の為替に合わせて直すか、円の言い方を外してもかまいません。
- 東京応化工業の新製造棟は「2026年11月から稼働予定」という2026年10月時点の発表で、実際に動き始めたかは確認していません。
- マスクブランクスのシェアは調査会社の推計の紹介です。
- 次の機種の処理枚数、Intelの2027年、TSMCのA10・2029〜2030年、Hyper-NAの価格や時期は、いずれも目標・見方・推定です。
