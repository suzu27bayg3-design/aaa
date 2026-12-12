# 半導体量子ビット(シリコンスピン量子ビット)調査ノート v2

動画台本の根拠用。確度: ◎=原文(論文・公的機関の原文)を読んで確認 / ○=報道・検索抜粋のみ / △=未確認(動画では使わない)。
詳細は `research/quantum_spin/global_and_physics.md`(海外・物理)、`research/quantum_spin/japan.md`(国内)。v1(`quantum_semiconductor_research_notes.md`)の誤りは本書で訂正済み。

## 0. v1からの訂正
- 量子ドットの大きさ「約10nm」→ 原典は「数十nm」(国内資料)、量子ビット間隔はおよそ100nm級。動画では「数十ナノメートル」とする。
- 操作は「磁場+マイクロ波」だけではない。高忠実度の実験の多くは、マイクロマグネット(磁石)で磁場に傾きを作り、電場(ゲート電圧)で電子を揺らす方式(EDSR)。
- Intelの「歩留まり95%」は報道資料の数字。論文では12量子ドットの配列で、ゲート忠実度は報告されていない。
- 光方式を「常温・常圧」とは言わない(検出器は約2 K)。中性原子は真空とレーザー冷却が必要。
- 日経の「2030年度に100万量子ビット」は、報道ベースの目標(1000量子ビット級、○)と食い違うため使わない。1000量子ビットはNEDO原文には無い。
- 「量子半導体」という語に統一された定義は見つからなかった。動画では「半導体の製造技術で作る量子ビット」と説明する。

## 1. 原理(◎)
| 項目 | 内容 | 出典 |
|---|---|---|
| 提案 | 量子ドット中の電子1個のスピンを量子ビットにする(Loss–DiVincenzo, 1997/98) | [arXiv:cond-mat/9701055](https://arxiv.org/abs/cond-mat/9701055) |
| 方式分類 | 単一スピン、ドナー(リン)、一重項-三重項、exchange-only の4系統 | [arXiv:2112.08863](https://arxiv.org/abs/2112.08863) |
| ドナー | Si中の³¹Pは電子も原子核もスピン1/2 | [arXiv:1402.7140](https://arxiv.org/abs/1402.7140) |
| 同位体 | 天然Siの²⁹Siは約4.7%。精製後の残留は 800/730/400/50 ppm の例 | 下記各論文 |
| コヒーレンス | 理研 Yoneda: ²⁸Si(800 ppm)で T2* 約20 µs。比較の約2 µsは過去の別論文の値で、同一実験の対比ではない | [arXiv:1708.01454](https://arxiv.org/abs/1708.01454) |
| 長い例 | Veldhorst 2014: T2* 120 µs、CPMGで T2 28 ms(残留²⁹Siは800 ppmで理研と同純度。差は素子・測定条件による) | [arXiv:1407.1950](https://arxiv.org/abs/1407.1950) |
| 動作温度 | 希釈冷凍機の到達 10〜50 mK、電子温度 約60〜150 mK(理研 Noiri: 到達約20 mK・電子約60 mK) | [arXiv:2108.02626](https://arxiv.org/abs/2108.02626) |
| ホット | 1.1 K で2量子ビット論理(Petit)、約1.5 K(Yang)、1 K で1q 99.85%/2q 98.92%(Huang, Diraq) | [1910.05289](https://arxiv.org/abs/1910.05289) / [1902.09126](https://arxiv.org/abs/1902.09126) / [2308.02111](https://arxiv.org/abs/2308.02111) |

## 2. 忠実度(◎、ほぼすべて2量子ビット素子)
| 研究 | 2量子ビットゲート | 出典 |
|---|---|---|
| 理研 Noiri 2022 | CNOT 99.51%(103 ns)、1q 99.8% | [arXiv:2108.02626](https://arxiv.org/abs/2108.02626) |
| QuTech Xue 2022 | CZ 99.65% | [arXiv:2107.00628](https://arxiv.org/abs/2107.00628) |
| Princeton Mills 2022 | CZ 99.81% | 要出典確認(global_and_physics.md) |
| UNSW Mądzik 2022(ドナー) | CZ 99.37% | [arXiv:2106.03082](https://arxiv.org/abs/2106.03082) |
| Diraq/imec 300 mm | CZ 99.37%、SPAM 99.95% | [arXiv:2410.15590](https://arxiv.org/abs/2410.15590) |
| QuTech 6量子ビット | 1q 99.77〜99.96%、ベル状態 89〜95% | [arXiv:2202.09252](https://arxiv.org/abs/2202.09252) |
| HRL exchange-only | CNOT 96.3% | [arXiv:2202.03605](https://arxiv.org/abs/2202.03605) |

## 3. 量産・スケール
- Intel Tunnel Falls: 300 mmウェハ、12量子ドット。天然Siで T2* 1.3 µs、T2(Hahn) 112 µs。[arXiv:2410.16583](https://arxiv.org/abs/2410.16583)、ドット歩留まり 99.8%/12ドット配列96%(1.6 K)は [arXiv:2307.04812](https://arxiv.org/abs/2307.04812)
- Diraq/imec 300 mm: T1 6.3 s、T2* 30.4 µs。
- 誤り訂正のしきい値は約1%(表面符号)。論理量子ビット1個に物理量子ビット10³〜10⁴個の見積もり(Fowler 2012)。
- RSA-2048 の素因数分解: Gidney–Ekerå 2019 約2000万量子ビット/8時間 → Gidney 2025 100万未満/1週間未満(超伝導・誤り率0.1%等の仮定)。[arXiv:2505.15917](https://arxiv.org/abs/2505.15917)
- 極低温CMOS: 冷凍機の冷却能力は 4 Kで約1.5 W、mixing chamber(20 mK)で約19 µW(出典: Krinner 2019, [arXiv:1806.07862](https://arxiv.org/abs/1806.07862))。Horse Ridge(22 nm、3 K、384 mW)の1q忠実度 99.69% vs 室温制御 99.71%。[arXiv:2009.14185](https://arxiv.org/abs/2009.14185)

## 4. 他方式との比較(◎、数値は代表例)
Google 超伝導105量子ビット CZ誤り 2.8×10⁻³([arXiv:2408.13687](https://arxiv.org/abs/2408.13687))/中性原子 CZ 99.5%([arXiv:2304.05420](https://arxiv.org/abs/2304.05420))/Oxford Ionics イオン 1q 99.99916%・2q 99.97%([arXiv:2407.07694](https://arxiv.org/abs/2407.07694))/PsiQuantum 融合 99.22%([arXiv:2404.17570](https://arxiv.org/abs/2404.17570))。

## 5. 国内動向
- ◎ 理研・東工大 2017: 1q >99.9%、T2* 20 µs、²⁸Si/SiGe。[JST発表](https://www.jst.go.jp/pr/announce/20171219/index.html)
- ◎ 理研ほか 2022-01-20: CNOT 99.5%(103 ns)。[理研プレス](https://www.riken.jp/press/2022/20220120_1/)
- ◎ 理研 2026-10-15: 1本の制御線で5量子ビットを同時操作(各 >99.99%、全体約99.9%、約120 mK)。[理研プレス](https://www.riken.jp/press/2026/20261015_2/index.html)、[arXiv:2507.11918](https://arxiv.org/abs/2507.11918)
- ◎ ムーンショット目標6 水野PJ(日立): imec 300 mmで4×4の2次元配列、100 mKで2量子ビット動作 推定忠実度96%、QCMOS 128ドットを4 Kで、正孔スピンは約1 Kでコヒーレント。[終了報告書](https://www.jst.go.jp/moonshot/program/goal6/files/65_mizuno_f_report.pdf)
- ◎ NEDO採択(2026-07-22更新): g12-1「産業化を見据えた大規模・高信頼シリコン量子コンピュータ技術開発」の実施予定先=日立製作所・インテル。事業期間 2026〜2028年度、目標は「2030年頃の量子コンピュータの産業化」。[NEDO公募ページ](https://www.nedo.go.jp/koubo/CD3_100424.html)、[別添4 実施予定先一覧(PDF)](https://www.nedo.go.jp/content/800058668.pdf)
- ◎(日立の原文 https://www.hitachi.com/ja-jp/press/articles/2026/07/0722a/ で確認、2026-12-12)日立・インテル・産総研(2026-07-22発表): Intel 18A、2027年度クラウド提供、2028年度100量子ビット、2030年度1000量子ビット級。[EE Times Japan](https://eetimes.itmedia.co.jp/ee/spv/2607/24/news035.html) → 動画では「報道によると」。
- ◎ 同じNEDO g12-2 に浜松ホトニクス「量子コンピュータの大規模化に向けた小型レーザー光源技術」(光源は冷却原子・イオン方式側で、シリコンスピンとは別系統)。

## 6. 動画で使わないもの
Nikkei「100万量子ビット」、「常温動作」、Intelの歩留まり95%を性能として語る表現、東芝関連の未確認事項、保有・売買の推奨。

## 7. 追加の◎(スライド・台本で使用)
- 読み出し: 理研 Noiri 2020、約0.8 µsで99%以上(信号雑音比から推定)、1.8 µsで99.99%超。[理研プレス 2020-02-14](https://www.riken.jp/press/2020/20200214_1/)
- GaAs量子ドットのT2*は約10 ns。[arXiv:2112.08863](https://arxiv.org/abs/2112.08863)
