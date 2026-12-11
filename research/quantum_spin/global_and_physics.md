# 半導体量子ビット(シリコンスピン量子ビット): 海外の動向と、物理的な数値 — 原文確認版

- 調査日: 2026-12-11(担当: 海外動向・基礎物理の数値。日本の研究・政策・企業は調査員Aが担当)
- 方法: arXiv の原文PDFを取得し、`pdftotext -layout` でテキスト化して、該当箇所を読んで確認した。arXiv版は、掲載誌版と細部(数値の桁、追加データ)が異なる場合がある。**掲載誌名・巻号は、arXiv本文の記述や他論文の引用から取ったもので、掲載誌のサイトでは確認していない**(nature.com 等に接続できないため)。
- 確度: ◎ = 原文(arXiv PDF本文)を読んで確認 / ○ = 検索の抜粋または報道のみ / △ = 未確認
- 引用は1箇所25語以内の短い抜粋にとどめた。

## 0. 接続状況と、取得した資料

**接続できたホスト**: arxiv.org(abs / pdf / search)
**接続できなかったホスト**: newsroom.intel.com のページは corpredirect.intel.com へ転送され、プロキシで拒否された(403)。nature.com、doi.org などは、方針により試していない。
**WebSearch(抜粋のみ)**: Intel Tunnel Falls の報道発表、Quantum Motion、Quobly の動向に使用。

取得・精読した arXiv 論文(すべて https://arxiv.org/abs/ID):

| 略称 | arXiv ID | 題名(原題) | 掲載(本文・引用から) |
|---|---|---|---|
| Loss–DiVincenzo | cond-mat/9701055 | Quantum Computation with Quantum Dots | Phys. Rev. A 1998(Mills 2022が「1998」と記載) |
| Veldhorst 2014 | 1407.1950 | An addressable quantum dot qubit with fault-tolerant control fidelity | Nat. Nanotechnol. 2014 |
| Veldhorst 2015 | 1411.5760 | A Two Qubit Logic Gate in Silicon | Nature 2015 |
| Muhonen 2014 | 1402.7140 | Storing quantum information for 30 seconds in a nanoelectronic device | Nat. Nanotechnol. 2014 |
| Tyryshkin 2012 | 1105.3772 | Electron spin coherence exceeding seconds in high purity silicon | Nat. Mater. 11, 143 (2012)(Muhonen論文の引用より) |
| Yoneda 2018 | 1708.01454 | A >99.9%-fidelity quantum-dot spin qubit with coherence limited by charge noise | Nat. Nanotechnol. 13, 102 (2018)(引用より) |
| Yang 2020 | 1902.09126 | Silicon quantum processor unit cell operation above one Kelvin | Nature 2020 |
| Petit 2020 | 1910.05289 | Universal quantum logic in hot silicon qubits | Nature 2020 |
| Xue 2021 | 2009.14185 | CMOS-based cryogenic control of silicon quantum circuits | Nature 2021 |
| Xue 2022 | 2107.00628 | Computing with spin qubits at the surface code error threshold(掲載題: Quantum logic with spin qubits crossing the surface code threshold) | Nature 601, 343 (2022)(Tunnel Falls論文の引用より) |
| Noiri 2022 | 2108.02626 | Fast universal quantum control above the fault-tolerance threshold in silicon | Nature 2022 |
| Mądzik 2022 | 2106.03082 | Precision tomography of a three-qubit donor quantum processor in silicon | Nature 2022 |
| Mills 2022 | 2111.11937 | Two-qubit silicon quantum processor with operation fidelity exceeding 99% | Sci. Adv. 8 (2022)(引用より) |
| Philips 2022 | 2202.09252 | Universal control of a six-qubit quantum processor in silicon | Nature 2022 |
| Weinstein 2023 (HRL) | 2202.03605 | Universal logic with encoded spin qubits in silicon | Nature 2023 |
| Burkard 2023(レビュー) | 2112.08863 | Semiconductor Spin Qubits | Rev. Mod. Phys. 2023 |
| Vandersypen 2017 | 1612.05936 | Interfacing spin qubits in quantum dots and donors — hot, dense and coherent | npj Quantum Inf. 2017 |
| Tanttu 2024 (UNSW/Diraq) | 2303.04090 | Assessment of error variation in high-fidelity two-qubit gates in silicon | Nature Physics 2024 |
| Huang 2024 (UNSW/Diraq) | 2308.02111 | High-fidelity operation and algorithmic initialisation of spin qubits above one kelvin | Nature 2024 |
| Steinacker 2024/25 (Diraq/imec) | 2410.15590 | A 300 mm foundry silicon spin qubit unit cell exceeding 99% fidelity in all operations | 掲載版はNature 2025(○ 抜粋) |
| Neyens 2024 (Intel) | 2307.04812 | Probing single electrons across 300 mm spin qubit wafers | Nature 2024 |
| George 2024 (Intel, Tunnel Falls) | 2410.16583 | 12-spin-qubit arrays fabricated on a 300 mm semiconductor manufacturing line | arXiv(2024-12 v2) |
| Bartee 2025 | 2407.15151 | Spin Qubits with Scalable milli-kelvin CMOS Control | (掲載誌未確認) |
| Borsoi 2024 | 2209.06609 | Shared control of a 16 semiconductor quantum dot crossbar array | (掲載誌未確認) |
| John 2024 | 2412.16044 | A two-dimensional 10-qubit array in germanium … | (掲載誌未確認) |
| Gidney–Ekerå 2019 | 1905.09749 | How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits | Quantum 2021 |
| Gidney 2025 | 2505.15917 | How to factor 2048 bit RSA integers with less than a million noisy qubits | arXiv |
| Fowler 2012 | 1208.0928 | Surface codes: Towards practical large-scale quantum computation | Phys. Rev. A 2012 |
| Google 2024 (Willow) | 2408.13687 | Quantum error correction below the surface code threshold | Nature 2025 |
| Krinner 2019 | 1806.07862 | Engineering cryogenic setups for 100-qubit scale superconducting circuit systems | EPJ Quantum Technol. 2019 |
| Evered 2023 | 2304.05420 | High-fidelity parallel entangling gates on a neutral atom quantum computer | Nature 2023 |
| Löschnauer 2024 (Oxford Ionics) | 2407.07694 | Scalable, high-fidelity all-electronic control of trapped-ion qubits | arXiv |
| PsiQuantum 2024 | 2404.17570 | A manufacturable platform for photonic quantum computing | Nature 2025 |
| Maurand 2016 (CEA) | 1605.07599 | A CMOS silicon spin qubit(abstractのみ) | Nat. Commun. 2016 |

---

## 1. 基本原理の数値

### 1-1. スピン量子ビットの種類

| 主張 | 数値・条件 | 公表年 | 出典URL | 出典のどこ | 確度 |
|---|---|---|---|---|---|
| Loss–DiVincenzoは、量子ドット中の**電子1個のスピン**を量子ビットとし、トンネル障壁のゲート電圧で2量子ビットゲートを行う方式を提案した | 原文: "spin states of coupled single-electron quantum dots" | 1997投稿/1998掲載 | https://arxiv.org/abs/cond-mat/9701055 | Abstract | ◎ |
| 半導体スピン量子ビットの主要4方式は、Loss–DiVincenzo(単一スピン)、ドナー(Kane 1998)、singlet-triplet(Levy 2002、実験 Petta 2005)、exchange-only(DiVincenzo 2000) | レビューの図1の分類 | 2021投稿 | https://arxiv.org/abs/2112.08863 | Fig. 1 とキャプション | ◎ |
| ドナー方式: Si中のリン(³¹P)は、電子と原子核の両方がスピン1/2を持ち、どちらも量子ビットになる | 原文: "Both the bound electron (e−) and the nucleus (31P) possess a spin 1/2" | 2014 | https://arxiv.org/abs/1402.7140 | 本文1ページ右段 | ◎ |
| exchange-only(HRL): 3個のスピン(3ドット)で1つの量子ビットを符号化し、交換相互作用のパルスだけで操作。6ドットで2量子ビット | CNOT 96.3 ± 0.7%、SWAP 99.3 ± 0.5%、2量子ビットClifford平均 97.1 ± 0.2%、単一量子ビット 99.89%(図)。²⁸Si 残留800 ppm | 2022投稿/2023掲載 | https://arxiv.org/abs/2202.03605 | Abstract、本文(six quantum dots)、Fig.4 | ◎ |
| Petta 2005(singlet-triplet の実験)の原論文 | 未取得(arXivでIDを特定できず) | — | — | — | △ |

**基礎原理(動画用)**: スピンは「上・下」の2状態を自然に持つので、そのまま量子ビットになる。電子を1個ずつ閉じ込める箱(量子ドット)を電極電圧で作り、隣の箱との間の「壁(障壁)」を下げると、2つの電子の波が重なって交換相互作用が生じ、2量子ビットゲートになる。

### 1-2. 動作温度

| 主張 | 数値・条件 | 公表年 | 出典URL | 出典のどこ | 確度 |
|---|---|---|---|---|---|
| 理研 Noiri: 希釈冷凍機の到達温度 約20 mK、電子温度 約60 mK | Si/SiGe(²⁸Si)、2量子ビット | 2021投稿/2022掲載 | https://arxiv.org/abs/2108.02626 | Methods "Measurement setup" | ◎ |
| UNSW Mądzik(ドナー): 到達温度 14 mK、実効電子温度 約150 mK | ³¹P、²⁸Si | 2021/2022 | https://arxiv.org/abs/2106.03082 | Methods | ◎ |
| Veldhorst 2014: 到達温度 約50 mK | Si-MOS、²⁸Si | 2014 | https://arxiv.org/abs/1407.1950 | Fig.1 キャプション | ◎ |
| Yoneda 2018(理研): 電子温度 約100 mK | ²⁸Si/SiGe | 2017/2018 | https://arxiv.org/abs/1708.01454 | Methods | ◎ |
| Diraq/imec Steinacker: 到達温度 10 mK | 300mm Si-MOS、²⁸Si 400 ppm | 2024 | https://arxiv.org/abs/2410.15590 | 本文 | ◎ |
| Intel Tunnel Falls: 最終検証は到達温度 20 mK の希釈冷凍機 | 12量子ドット | 2024 | https://arxiv.org/abs/2410.16583 | 本文4ページ | ◎ |
| 一般的な構成: 量子ビットは約20 mKの希釈冷凍機内で動作し、制御機器は室温に置く | — | 2020 | https://arxiv.org/abs/2009.14185 | 本文1ページ右段 | ◎ |
| **ホットキュービット(1 K以上)**: QuTech/Intel Petit が **1.1 K** で2量子ビット論理(CROT)を実証。単一量子ビット忠実度 最大99.3% | Si-MOS、²⁸Si 残留800 ppm、T2* = 2.1 / 2.7 µs | 2019/2020 | https://arxiv.org/abs/1910.05289 | Abstract、本文、Fig.2 | ◎ |
| UNSW Yang: **約1.5 K** で2量子ビットのユニットセル動作。単一量子ビット忠実度 98.6%、T2* = 2 µs | Si-MOS、²⁸Si | 2019/2020 | https://arxiv.org/abs/1902.09126 | Abstract | ◎ |
| UNSW/Diraq Huang: **1 K** で 単一量子ビットClifford 99.85 ± 0.01%、2量子ビット(DCZ)98.92 ± 0.67%、読み出し・初期化 最大99.34% | Si-MOS、²⁸Si 残留50 ppm。0.1 Kでは DCZ 99.15 ± 0.13% | 2023/2024 | https://arxiv.org/abs/2308.02111 | Abstract、Table(本文末尾付近) | ◎ |
| 温度を上げると寿命は縮む: Huang の表で T1 は 331 ms(0.14 K)→ 9.3 ms(1 K)、T2Hahn は 77 µs → 33 µs | B0 = 0.79 T | 同上 | https://arxiv.org/abs/2308.02111 | 補足の表(Relaxation time / Dephasing time) | ◎ |

**基礎原理(動画用)**: スピンのエネルギー差(数十GHz=約1 K相当)より熱のゆらぎが十分小さくないと、状態が勝手に乱れるため、ふつうは0.1 K未満で動かす。1 Kで動けば冷凍機の冷却能力が約1000倍大きく(§5)、制御回路を近くに置きやすい。ただし1 Kでは寿命と忠実度が少し下がる(上の表)。

### 1-3. ²⁸Si 同位体精製

| 主張 | 数値・条件 | 公表年 | 出典URL | 出典のどこ | 確度 |
|---|---|---|---|---|---|
| 天然Siのうち、核スピンを持つ²⁹Si(I=1/2)は **4.7%**(Geでは⁷³Geが7.8%)。GaAsはすべての核が核スピンを持ち、T2* ~10 ns | — | 2021 | https://arxiv.org/abs/2112.08863 | 本文(nuclear spin の節) | ◎ |
| 量子ドット実験で使われる精製²⁸Siの残留²⁹Siは、**800 ppm**(Noiri、Yoneda、Veldhorst、Petit、Mills、HRL)、**730 ppm**(Mądzik)、**400 ppm**(Diraq/imec 300mm)、**50 ppm**(Huang、Tanttu の一部) | 論文ごとに記載 | 2014–2024 | 各論文(§0) | 各 Methods / 本文 | ◎ |
| バルクの超高純度²⁸Si(Avogadro計画由来): 残留²⁹Si **50 ppm未満**、ドナー電子のT2を外挿で **10秒**(1.8 K) | ドナー密度 10¹⁴〜10¹⁵ cm⁻³ のアンサンブル | 2011/2012 | https://arxiv.org/abs/1105.3772 | Abstract | ◎ |
| 800 ppm の場合、ドナー電子の波動関数(ボーア半径2.5 nm)内の²⁹Siは「3個未満」 | — | 2014 | https://arxiv.org/abs/1402.7140 | Supplementary(線幅の節) | ◎ |
| 天然Si/SiGeの量子ドットでは T2* ~ 2 µs(5%の²⁹Siが原因)、²⁸Si(800 ppm)では T2* = 20 µs | Si/SiGe | 2017/2018 | https://arxiv.org/abs/1708.01454 | 本文 Fig.3 付近 | ◎(注: PDFの文字化けで単位記号が欠落。文脈と図から µs と判断) |
| Intel 300mm: 天然Si で T2* = 0.6 µs・T2Echo = 98 µs、²⁸Si で T2* = 5 µs・T2Echo = 205 µs(多数デバイスの平均) | Si/SiGe、300mm | 2023/2024 | https://arxiv.org/abs/2307.04812 | 本文(Extended Data Fig.1 への言及) | ◎ |
| Diraq/imec: 支配的な誤りは**残留核スピン**(400 ppm)によるもので、さらに精製(50 ppm以下)すれば解決できると著者は述べる | 300mm Si-MOS | 2024 | https://arxiv.org/abs/2410.15590 | Abstract、本文末 | ◎ |

**基礎原理(動画用)**: 原子核の小さな磁石(核スピン)が、電子スピンにとってランダムな磁場ノイズになる。²⁹Siを減らすほど、ノイズ源が減り、位相が揃っている時間(T2*)が延びる。天然4.7%→800 ppm(0.08%)で、T2*は約10倍(2 µs→20 µs)。

### 1-4. コヒーレンス時間(T1、T2*、T2)

| 系 | T1 | T2*(Ramsey) | T2(Hahnエコー) | T2(動的デカップリング CPMG) | 条件 | 出典 | 確度 |
|---|---|---|---|---|---|---|---|
| Si-MOS 量子ドット電子(UNSW、Veldhorst 2014) | — | 120 µs | 1.2 ms | 28 ms | ²⁸Si 800 ppm、約50 mK | https://arxiv.org/abs/1407.1950 Abstract・Fig.3 | ◎ |
| Si/SiGe 量子ドット電子(理研 Noiri 2022) | (100 µsの操作時間内では無視できる) | 数 µs | 最大 約30 µs | — | ²⁸Si 800 ppm、20 mK | https://arxiv.org/abs/2108.02626 本文 | ◎ |
| Si/SiGe 6量子ビット(QuTech Philips 2022) | — | 2.5〜5.9 µs | 14〜45 µs | — | ²⁸Si、6量子ビット | https://arxiv.org/abs/2202.09252 Extended Data 図 | ◎ |
| 300mm Si-MOS(Diraq/imec 2024) | **6.3 s** | 最大 30.4 µs | 最大 803 µs | — | ²⁸Si 400 ppm、10 mK | https://arxiv.org/abs/2410.15590 Abstract | ◎ |
| Intel Tunnel Falls 12QD | — | 1.3 ± 0.5 µs | 112 ± 13 µs | — | **天然Si**、20 mK | https://arxiv.org/abs/2410.16583 本文6ページ | ◎ |
| ドナー電子(³¹P、UNSW Muhonen 2014) | — | (表S1参照) | 約1 ms | 0.56 s | ²⁸Si 800 ppm、電子温度 約100 mK | https://arxiv.org/abs/1402.7140 本文 | ◎ |
| ドナー核(イオン化³¹P⁺) | — | 0.6 s | 1.75 s | **35.6 s**(固体単一量子ビットの記録と著者記載) | 同上 | 同上 | ◎ |
| バルク ドナー電子アンサンブル | (P: 1.2 K で T1 約1時間に近づくと記述) | — | 外挿 10 s | — | 1.8 K、²⁸Si <50 ppm | https://arxiv.org/abs/1105.3772 | ◎ |
| (比較)超伝導 Google 105量子ビット | 平均 68 µs | — | T2,CPMG 89 µs | — | — | https://arxiv.org/abs/2408.13687 本文 | ◎ |

**基礎原理(動画用)**: T1 =「上向きが下向きに落ちるまでの時間(エネルギーの寿命)」、T2* =「何もしないで位相がそろっている時間」、T2 =「途中でスピンを反転させて(エコー)、ゆっくりしたノイズを打ち消した場合の位相の寿命」。ゆっくりした雑音はエコーで消せるため T2 > T2* になる。シリコンのスピンは「T1が秒の単位」と非常に長く、主な制約は T2*(電荷雑音・残留核スピン)。

---

## 2. ゲート忠実度の代表例(シリコン系)

| グループ・論文 | 1量子ビット | 2量子ビット | 量子ビット数 | 材料 | 温度 | 評価法 | 公表 | 出典(arXiv) | 確度 |
|---|---|---|---|---|---|---|---|---|---|
| UNSW Veldhorst 2014 | 99.59%(平均) | — | 1 | Si-MOS、²⁸Si 800 ppm | 約50 mK | RB | 2014 | 1407.1950 本文 | ◎ |
| UNSW Veldhorst 2015 | — | CZ を実証(2量子ビット忠実度の直接測定値は本文に見当たらず) | 2 | Si-MOS、²⁸Si | 未確認 | — | 2014/2015 | 1411.5760 | ◎(数値は△) |
| 理研 Yoneda 2018 | **99.93%**(平均、PDF表記 99.926 ± 0.002% と読める) | — | 1 | ²⁸Si/SiGe 800 ppm | 電子 約100 mK | RB | 2017/2018 | 1708.01454 本文 | ◎ |
| UNSW Muhonen 2014(ドナー) | >99.99%(核スピン ³¹P⁺) | — | 1 | ²⁸Si 800 ppm | 浴温度 20 mK | RB | 2014 | 1402.7140 Abstract・本文 | ◎ |
| QuTech **Xue 2022** | 99.72%(単一量子ビット部分空間の平均)、各ゲート 99.61〜99.87% | CZ(cphase) **99.65 ± 0.15%** | 2 | ²⁸Si/SiGe | arXiv版本文に記載なし(△) | GST | 2021/2022 | 2107.00628 Abstract・本文 | ◎ |
| 理研 **Noiri 2022** | 99.84 ± 0.004%(primitive) | CNOT **99.51 ± 0.02%**(ゲート時間 103 ns) | 2(3連ドット) | ²⁸Si/SiGe(残留²⁹Si 800 ppm) | 到達 約20 mK、電子 約60 mK | RB(インターリーブ) | 2021/2022 | 2108.02626 Abstract・本文・Methods | ◎ |
| Princeton **Mills 2022** | >99%(同時駆動)、単独では >99.9% | CZ **99.81 ± 0.17%** | 2 | Si/SiGe(²⁸Si 800 ppm) | 未確認 | GST・RB | 2021/2022 | 2111.11937 本文 | ◎ |
| UNSW **Mądzik 2022**(ドナー) | 最大 99.95(2)% | CZ **99.37(11)%**(核スピン2個) | 3(核2+電子1) | ²⁸Si 730 ppm、³¹P | 到達 14 mK | GST | 2021/2022 | 2106.03082 Abstract・表 | ◎ |
| QuTech **Philips 2022** | 99.77〜99.96%(6量子ビット) | Bell状態忠実度 89〜95%(SPAM補正後)。ゲート忠実度としての数値は未記載 | **6** | ²⁸Si/SiGe | 10 mK段で読み出し配線(到達温度の数値は未確認) | RB、状態トモグラフィー | 2022 | 2202.09252 本文・図 | ◎ |
| HRL Weinstein 2023 | 99.89%(符号化量子ビット) | CNOT 96.3 ± 0.7% | 2(6ドット) | ²⁸Si 800 ppm、Si/SiGe | 未確認 | RB | 2022/2023 | 2202.03605 | ◎ |
| UNSW/Diraq Tanttu 2024 | — | 96.8〜99.8%(3デバイス、3手法) | 2(複数デバイス) | Si-MOS、²⁸Si 800/50 ppm | 未確認 | RB・GST・FBT | 2023/2024 | 2303.04090 Abstract | ◎ |
| UNSW/Diraq Huang 2024 | 99.85%(1 K) | DCZ 98.92%(1 K)、99.15%(0.1 K) | 2 | Si-MOS、²⁸Si 50 ppm | **1 K** / 0.1 K | RB・GST | 2023/2024 | 2308.02111 | ◎ |
| **Diraq/imec 300mm** Steinacker | 99.45〜99.96%、X: 99.97 / 99.81% | CZ **99.37(5)%**、SPAM 99.95(8)% | 2 | **300mm ファウンドリ**、Si-MOS、²⁸Si 400 ppm | 到達 10 mK | GST | 2024(掲載版 Nature 2025 ○) | 2410.15590 本文 | ◎ |
| Intel Neyens 2024 | 99.90 ± 0.01% / 99.88 ± 0.02%(Clifford) | — | 2(測定した量子ビット) | 300mm Si/SiGe、²⁸Si | 未確認 | RB | 2023/2024 | 2307.04812 Methods | ◎ |
| QuTech/Intel Xue 2021(Horse Ridge制御) | 99.69 ± 0.02%(極低温制御)/ 99.71 ± 0.03%(室温機器) | CNOT等を実行(数値は未記載) | 2 | Si/SiGe | 量子ビット ~20 mK、制御チップ 3 K | RB | 2020/2021 | 2009.14185 本文 | ◎ |
| CEA Maurand 2016 | 数値なし(abstract) | — | 1(正孔スピン) | 産業用CMOS(SOI)、2ゲートのp型トランジスタ | 未確認 | — | 2016 | 1605.07599 Abstract | ◎(abstractのみ) |
| Quantum Motion(UCL共同) | — | 2量子ビット 98%(報道) | 未確認 | 天然Si、300mm(報道) | 未確認 | 未確認 | ○ | WebSearch 抜粋(thequantuminsider ほか) | ○ |
| Quobly(CEA-Leti発) | 数値なし | 数値なし | — | FD-SOI 300mm、STMicroと工業化(報道) | — | — | 2024–2026 | WebSearch 抜粋 | ○ |

注意点(動画で誤解を避けるため):
- **忠実度の定義が論文ごとに違う**(RB、インターリーブRB、GST、Bell状態忠実度)。同じ%でも直接比べられない。
- 「2量子ビットで99%超」の多くは**2量子ビットだけの素子**での値。6量子ビット(Philips)では、2量子ビットゲート単体の忠実度は示されず、Bell状態で89〜95%。

**基礎原理(動画用)**: 誤り訂正(表面符号)が働くには、1回の操作の誤り率が約1%(しきい値)を下回る必要がある。だから「99%」が節目として語られる(Xue 2022 Abstract: "a common target is the ∼ 1% error threshold")。

---

## 3. Intel Tunnel Falls(arXiv:2410.16583 ほか)

| 主張 | 数値・条件 | 公表年 | 出典URL | 出典のどこ | 確度 |
|---|---|---|---|---|---|
| 12量子ドットの線形アレイ(ゲート25本)+ 電荷センサー(SET)4個 | Si/SiGe(量子井戸 3〜10 nm)、ゲートピッチ 45〜100 nm | 2024 | https://arxiv.org/abs/2410.16583 | 本文 | ◎ |
| 300mm 量産ラインで、液浸露光と**EUV**(量子ビットゲートは1回のEUV露光)で製造 | — | 2024 | 同上 | Abstract・本文2ページ | ◎ |
| ウエハ1枚あたり 24,000以上の試験可能な量子ドット素子 | — | 2024 | 同上 | 本文1ページ | ◎ |
| **歩留まり(論文)**: 量子ドット 99.8%(3712中3703)、ゲート・オーミック 100%、12QDアレイ全体 96%(232中223) | 代表的な300mmウエハ1枚、クライオプローバ **1.6 K** | 2023/2024 | https://arxiv.org/abs/2307.04812 | Table 1 | ◎ |
| 電圧ばらつき: しきい値電圧のペア差 σ(ΔVT)/√2 = 59 mV、1電子電圧のばらつき 61〜63 mV | 同上 | 同上 | 同上 | Fig.3・本文 | ◎ |
| 報道発表: 「ウエハ全体で95%の歩留まり」「CMOSロジック並みの電圧均一性」 | 2023年6月の発表 | 2023 | https://newsroom.intel.com/new-technologies/quantum-computing-chip-to-advance-research(接続不可) | WebSearch 抜粋 | ○ |
| 量子ビット動作: **12個すべてで個別にラビ振動を観測**(共有ゲートCSからEDSR)。ラビ周波数 平均600 kHz ± 約100 kHz | 外部磁場 400 mT、最小周波数間隔 14.8 MHz | 2024 | https://arxiv.org/abs/2410.16583 | 本文5〜6ページ、Fig.5 | ◎ |
| 測定温度: 到達温度 **20 mK** の希釈冷凍機 | — | 2024 | 同上 | 本文4ページ | ◎ |
| T2* = 1.3 ± 0.5 µs、T2Hahn = 112 ± 13 µs(**天然Si**のため核スピンで制限) | ²⁸Si(800 ppm)版は長くなると記載 | 2024 | 同上 | 本文6ページ | ◎ |
| 交換相互作用の調整: 1桁変えるのに平均 35 ± 7.2 mV | — | 2024 | 同上 | Fig.5h | ◎ |
| **ゲート忠実度は、この論文には記載なし**(1Q・2Qの改善は今後の課題と記述) | — | 2024 | 同上 | 本文・結論 | ◎ |
| 同じIntelの300mm素子(²⁸Si)で、単一量子ビット Clifford 99.90% / 99.88% | 2量子ビット分 | 2023/2024 | https://arxiv.org/abs/2307.04812 | Methods(Randomized benchmarking) | ◎ |

**基礎原理(動画用)**: 量産ラインで作ると、何千個もの素子を同じ条件で作って統計がとれる。「12量子ビットチップ」は、12個の量子ドットを並べ、それぞれでスピンの回転(ラビ振動)が確認できた段階であり、「12量子ビットで高忠実度の計算ができた」段階ではない。

---

## 4. スケーリング(必要な量子ビット数と、表面符号)

| 主張 | 数値・条件 | 公表年 | 出典URL | 出典のどこ | 確度 |
|---|---|---|---|---|---|
| RSA-2048 の素因数分解: **2000万**ノイズあり量子ビット、**8時間** | 仮定: 物理ゲート誤り率 10⁻³、表面符号サイクル 1 µs、反応時間 10 µs、最近接結合の2次元格子 | 2019 | https://arxiv.org/abs/1905.09749 | 題名・Abstract | ◎ |
| 同: **100万未満**の量子ビット、**1週間未満** | 仮定は2019と同じ(誤り率0.1%、サイクル1 µs、反応時間10 µs) | 2025 | https://arxiv.org/abs/2505.15917 | 題名・Abstract | ◎ |
| 表面符号のしきい値は「約1%」 | 原文: "per-operation error rate as high as about 1%" | 2012 | https://arxiv.org/abs/1208.0928 | 本文1〜2ページ | ◎ |
| 特定の誤りモデルでのしきい値 0.57%(per-step) | — | 2012 | 同上 | 本文(しきい値の節) | ◎ |
| 1論理量子ビットに最低13物理量子ビット、実用的には **10³〜10⁴** 物理量子ビット。誤り率がしきい値の1/10なら約14,500 | — | 2012 | 同上 | 本文2ページ | ◎ |
| Xue 2022 は、しきい値を「0.6%〜1%(仮定による)」と記述 | — | 2021 | https://arxiv.org/abs/2107.00628 | 本文1ページ | ◎ |
| 超伝導でしきい値以下を実証: 距離7の表面符号(101量子ビット)で論理誤り 0.143%/サイクル、Λ = 2.14(距離を2増やすと誤りが約1/2)、サイクル 1.1 µs | 105量子ビットプロセッサ | 2024 | https://arxiv.org/abs/2408.13687 | Abstract | ◎ |

**基礎原理(動画用)**: 量子状態はコピーできないので、多数の物理量子ビットに情報を「広げて」持ち、誤りの兆候(シンドローム)だけを繰り返し測って直す。誤り率がしきい値より十分低いと、符号を大きくするほど論理誤りが指数関数的に下がる(Google: εd ∝ (p/pth)^((d+1)/2))。逆に、しきい値ぎりぎりだと膨大な数が要るので、「忠実度」と「量子ビット数」は掛け算で効く。
**注意**: Gidneyの見積もりは**サイクル1 µs**を仮定している。スピン量子ビットの2量子ビットゲートは約100〜200 ns(Noiri 103 ns、Steinacker CZ 212 ns)だが、読み出しを含む表面符号サイクルの実測値は、今回確認できなかった(△)。

---

## 5. 配線・極低温制御(cryo-CMOS)

| 主張 | 数値・条件 | 公表年 | 出典URL | 出典のどこ | 確度 |
|---|---|---|---|---|---|
| Horse Ridge: Intel **22nm FinFET** の極低温制御チップを **3 K** で動作させ、シリコン2量子ビットを制御 | — | 2020/2021 | https://arxiv.org/abs/2009.14185 | Abstract・本文 | ◎ |
| 消費電力 **384 mW**(デジタル 330 mW + アナログ/RF 54 mW)、面積 4 mm² | NCOすべてを1 GHzで動作 | 同上 | 同上 | 本文・結論 | ◎ |
| 極低温制御でも、室温機器と同じ忠実度: 99.69 ± 0.02% vs 99.71 ± 0.03% | 単一量子ビットRB | 同上 | 同上 | 本文 | ◎ |
| 20 mK での冷却能力は、典型的に **10 µW** | — | 同上 | 同上 | 本文1ページ | ◎ |
| Google 53量子ビット機は、室温から200本超の同軸線が必要(配線ボトルネックの例) | — | 同上 | 同上 | 本文1ページ | ◎ |
| 希釈冷凍機の段ごとの冷却能力(Bluefors XLD400): 50K段 30 W(45 K)/ 4K段 1.5 W(4.2 K)/ Still 40 mW(1.2 K)/ コールドプレート 200 µW(140 mK)/ 混合室 **19 µW(20 mK)** | 1台の実測・仕様 | 2018/2019 | https://arxiv.org/abs/1806.07862 | Table 1 | ◎ |
| 1〜4 K では、100 mK未満に比べ**約1000倍**の冷却能力 | — | 2016/2017 | https://arxiv.org/abs/1612.05936 | 本文(Hot qubits の節) | ◎ |
| ミリケルビン(冷凍機の最低温段)に置いたcryo-CMOS(約10万トランジスタ)で、Si-MOSスピン量子ビットの1・2量子ビットゲートを駆動し、性能への影響は小さい | 忠実度の具体値は図中のみで、本文抽出では未確認 | 2024/2025 | https://arxiv.org/abs/2407.15151 | Abstract | ◎(数値は△) |
| 共有制御: ゲルマニウムの 4×4 = 16量子ドット・クロスバーを、量子ドットより少ない制御端子で操作 | 正孔スピン(Ge) | 2022/2024 | https://arxiv.org/abs/2209.06609 | Abstract | ◎ |
| (参考)光量子方式も、検出器は約2 Kの冷凍機(冷却能力10〜20 W) | PsiQuantum | 2024 | https://arxiv.org/abs/2404.17570 | 本文 Fig.1 キャプション | ◎ |

**基礎原理(動画用)**: 冷凍機は温度が低い段ほど「熱を汲み出す力」が小さい(4 Kで約1 W、20 mKで約0.00002 W)。Horse Ridge 1個(0.384 W)は、20 mK段には置けないが、4 K段なら置ける。だから「制御回路は3〜4 K、量子ビットはmK」という分担になり、さらに量子ビットが1 K以上で動けば一体化しやすい。

---

## 6. 他方式との比較(公平な位置づけ)

| 方式 | 代表的な2量子ビット忠実度 | 1量子ビット | ゲート時間の目安 | 実証された規模(例) | 動作環境 | 出典 | 確度 |
|---|---|---|---|---|---|---|---|
| 半導体スピン(Si) | 99.37〜99.81%(2量子ビット素子) | 99.9%超 | 2Qゲート 約100〜200 ns | 6量子ビット(高忠実度の制御)、12ドット(ラビ振動)。Geでは10量子ビット2次元 | 希釈冷凍機 10〜100 mK(1 K動作も報告) | §2の各論文、2412.16044 | ◎ |
| 超伝導(Google) | CZのパウリ誤り 2.8×10⁻³(約99.7%相当、72量子ビット機) | 単一量子ビット誤り 6.2×10⁻⁴ | 表面符号サイクル 1.1 µs | 105量子ビット、距離7の表面符号 | 希釈冷凍機 | https://arxiv.org/abs/2408.13687 Table S4・Abstract | ◎ |
| 中性原子(Harvard/QuEra) | CZ **99.5%**(最大60原子で並列) | 未抽出 | CZ 約275 ns(図中の時間最適ゲートの表記) | 「数百量子ビットのコヒーレント制御」と記述 | 原子のレーザー冷却(本文に "atom cooling" の改善を記述)。真空・冷凍機の有無は本論文で未確認(△) | https://arxiv.org/abs/2304.05420 Abstract・図 | ◎ |
| イオントラップ(Oxford Ionics) | 最大エンタングル状態の忠実度 **99.97(1)%** | **99.99916(7)%** | 1量子ビットゲート例 8 µs。2量子ビットゲート時間は未確認 | 最大10量子ビットを制御できるトラップ | 真空(冷却条件は未確認) | https://arxiv.org/abs/2407.07694 Abstract・本文 | ◎ |
| 光(PsiQuantum) | 2量子ビット融合(fusion) 99.22 ± 0.12%(損失を除く) | 状態準備 99.98% | — | 量産プラットフォーム | 検出器は約2 K | https://arxiv.org/abs/2404.17570 Abstract・本文 | ◎ |

**公平な位置づけ(動画用の整理)**:
- 長所: 1量子ビットの大きさが約100 nm(Neyens 2024: "qubit size (∼100 nm)")と非常に小さい/CMOS量産ラインで作れる(Intel、imec)/T1が秒の単位/1 K動作の可能性(冷却能力が約1000倍)/2量子ビットゲートが約100 ns級で速い。
- 短所: 高忠実度で同時に動かせた数は**まだ数個〜十数個**(超伝導・中性原子・イオンは数十〜数百)/量子ビットごとのばらつき(Tanttu 2024: 96.8〜99.8%)/電荷雑音・残留核スピン/配線密度(小さすぎて配線が詰まる)/読み出しが他の操作より遅く、誤り訂正のサイクルの実証はこれから(△)。
- 指標の注意: 各方式の「忠実度」は測り方が違う(ゲート忠実度、状態忠実度、fusion忠実度)。横並びの比較表は、**目安**であることを明記する。

---

## 7. 第1版ノートの修正点・注意点

1. **§1-2「約10nmの小さな領域に電子を閉じ込める」**: 根拠が弱い。原文では、量子ドット量子ビットの大きさを「約100 nm」と表現している(Neyens 2024、Mills 2022 "∼100 nm scale")。ドナーの電子は「ボーア半径 2.5 nm」(Muhonen 2014)。量子井戸の厚さは3〜10 nm(Tunnel Falls)。**「約10 nm」は、何の寸法かを特定しない限り使わない**。
2. **§1-3「磁場とマイクロ波で操作」**: 正しいが不完全。高忠実度の実験の多く(Noiri、Xue、Philips、Tunnel Falls)は、**マイクロ磁石の磁場勾配+電場(EDSR)**で駆動する。Si-MOSでは、ESRアンテナ(磁場)で駆動する例が多い(Veldhorst、Steinacker)。
3. **§1-6「動作温度は未確認」→確認済み**: 希釈冷凍機の到達温度 10〜50 mK、電子温度 60〜150 mK。1 K以上の動作(1.1 K、約1.5 K、1 K)の報告あり(§1-2)。
4. **§2「Intel: 12量子ビットのチップ」「ウエハ全体の歩留まり95%」**: 95%は**報道発表の数値**(○)。論文(Neyens 2024)では、量子ドットの歩留まり99.8%、12QDアレイの歩留まり96%(1.6 K、1枚のウエハ)。Tunnel Falls論文は、**12個の量子ビットそれぞれのラビ振動**を示したが、**ゲート忠実度は報告していない**。また、その試料は天然Si。
5. **§2「ゲート忠実度99%は出典未確認」→確認済み**: 2量子ビットで99%超は、理研 Noiri(99.51%)、QuTech Xue(99.65%)、Princeton Mills(99.81%)、UNSW Mądzik(99.37%、ドナー核)、Diraq/imec 300mm(99.37%)ほか。**ただし、ほぼすべて2量子ビット素子での値**。
6. **§6「光量子: 常温・常圧で構築できる」**: 不正確。PsiQuantumの系では、単一光子検出器(SNSPD)を**約2 K**で動作させる(2404.17570)。「量子ビット(光子)自体は常温でも伝わるが、検出器などに極低温が必要な方式が多い」と表現すべき。
7. **§6「中性原子: 常温で動く」(△の注記)**: 注記どおり、「低温冷凍機は不要だが、真空とレーザー冷却が必要」と言い換えるのが妥当(真空の具体的な数値は今回未確認)。
8. **§3「誤り訂正は多数の物理量子ビットが必要」**: 数値の根拠が得られた。1論理量子ビット 10³〜10⁴物理量子ビット(Fowler 2012)、RSA-2048で2000万→100万未満(Gidney)。ただしGidneyの見積もりは**超伝導を想定した仮定**(サイクル1 µs)。
9. **用語**: Xue 2022 の arXiv題名は "Computing with spin qubits at the surface code error threshold"、Nature掲載題は "Quantum logic with spin qubits crossing the surface code threshold"(Tunnel Falls論文の引用で確認)。動画では掲載題を使う。

## 8. 確認できなかった項目

- Xue 2022、Mills 2022、Tanttu 2024 の測定温度(arXiv版本文に見当たらず。掲載誌のMethodsにある可能性)。
- Petta 2005(singlet-triplet 実験)、Kane 1998(ドナー提案)の原文(arXivで特定できず。Burkardレビューの記述でのみ確認)。
- イオントラップの2量子ビットゲート時間、中性原子の1量子ビット忠実度、真空度。
- Quantum Motion(量子ビット数・忠実度)、Quobly(忠実度)、Equal1、SQC(Silicon Quantum Computing)の一次資料。
- スピン量子ビットでの表面符号(誤り訂正)サイクルの実測値。
- Bartee 2025(mK cryo-CMOS)の忠実度の具体値と消費電力(本文中に 7.3 µW などの図中表記はあるが、条件を確定できず)。
- Intel 報道発表(95%歩留まり)の原文。
- 掲載誌の巻・ページ(多くは未確認。arXiv版で確認)。

## 9. 許可してほしいホスト(任意)

- **newsroom.intel.com の転送先 corpredirect.intel.com**(または www.intel.com): Tunnel Falls 報道発表の原文(95%歩留まり、電圧均一性の記述)の確認用。
- **www.nature.com**: 掲載版の Methods(測定温度)と、2025年掲載版(Diraq/imec)の確認用。
- 企業サイト(quantummotion.tech、quobly.io、diraq.com、sqc.com.au、equal1.com): 海外企業の一次発表の確認用。
