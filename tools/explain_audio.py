"""解説ショート用の音楽と効果音を、その場で合成する（著作権の心配がない自作の音）。

  music(seconds, sr)          : ふしぎ系のローファイBGM（Am-F-C-G のエレピ風コード＋プラック＋やわらかいキック・ハイハット）
  sfx(kind, sr)               : 効果音1つ分の波形
     whoosh  場面の切りかえ（シュッ）
     tick    字幕の言葉が出るとき（ポッ、小さく）
     pop     絵が出てくるとき（ポン）
     ding    数字・答えが出るとき（キラーン）
     boom    × や地震など強い場面（ドン）
     rumble  ゴゴゴ（地鳴り）
     rise    だんだん上がる（ためる）

しくみ: 正弦波・のこぎり波・ノイズに、音量の山（エンベロープ）をかけて作る。
"""
import numpy as np


def _env(n, sr, a=0.005, d=0.3):
    t = np.arange(n) / sr
    return np.minimum(1, t / a) * np.exp(-t / d)


def _lp(x, k):
    """かんたんな低域通過（移動平均）"""
    if k <= 1:
        return x
    return np.convolve(x, np.ones(k) / k, "same")


def music(seconds, sr=48000, bpm=92, seed=1):
    rng = np.random.default_rng(seed)
    n = int(seconds * sr)
    out = np.zeros(n)
    beat = 60 / bpm
    a3 = 220.0
    prog = [(0, [0, 3, 7, 10]), (-4, [0, 4, 7, 11]), (3, [0, 4, 7, 11]), (-2, [0, 4, 7, 10])]  # Am7 Fmaj7 Cmaj7 G7(sus気味)
    bar = beat * 4
    # コード（エレピ風：正弦波＋少しの倍音、ゆっくり減衰）
    for b in range(int(seconds / bar) + 1):
        root, iv = prog[b % 4]
        s = int(b * bar * sr)
        L = min(int(bar * sr * 1.2), n - s)
        if L <= 0:
            break
        t = np.arange(L) / sr
        e = np.minimum(1, t / 0.02) * np.exp(-t / 1.6)
        for k in iv:
            f = a3 * 2 ** ((root + k) / 12)
            out[s:s + L] += 0.045 * e * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3))
        # ベース
        fb = a3 / 4 * 2 ** (root / 12)
        for q in (0, 2.5):
            s2 = int((b * bar + q * beat) * sr)
            L2 = min(int(beat * 1.4 * sr), n - s2)
            if L2 > 0:
                t2 = np.arange(L2) / sr
                out[s2:s2 + L2] += 0.11 * np.sin(2 * np.pi * fb * t2) * np.minimum(1, t2 / 0.01) * np.exp(-t2 / 0.5)
    # プラック（ふしぎな雰囲気の高い音、8分で間引き）
    scale = [0, 3, 5, 7, 10, 12, 15]
    for i in range(int(seconds / (beat / 2))):
        if rng.random() < 0.45:
            continue
        root, _ = prog[int(i * beat / 2 / bar) % 4]
        f = a3 * 2 * 2 ** ((root + scale[rng.integers(len(scale))]) / 12)
        s = int(i * beat / 2 * sr)
        L = min(int(0.5 * sr), n - s)
        if L <= 0:
            break
        t = np.arange(L) / sr
        out[s:s + L] += 0.035 * np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.003) * np.exp(-t / 0.12)
    # ドラム（やわらかいキック＋ハイハット）
    for i in range(int(seconds / beat)):
        s = int(i * beat * sr)
        if i % 2 == 0:  # キック
            L = min(int(0.25 * sr), n - s)
            t = np.arange(L) / sr
            f = 55 + 70 * np.exp(-t * 40)
            out[s:s + L] += 0.22 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.09)
        for h in (0.5,):  # 裏拍のハイハット
            s2 = int((i + h) * beat * sr)
            L = min(int(0.05 * sr), n - s2)
            if L > 0:
                nz = rng.standard_normal(L)
                nz = nz - _lp(nz, 6)
                out[s2:s2 + L] += 0.03 * nz * np.exp(-np.arange(L) / sr / 0.015)
    t = np.arange(n) / sr
    fade = np.minimum(1, np.minimum(t / 0.3, (seconds - t) / 1.2))
    out *= np.clip(fade, 0, 1)
    return out / max(1e-6, np.abs(out).max()) * 0.5


def sfx(kind, sr=48000, seed=0):
    rng = np.random.default_rng(seed)
    if kind == "whoosh":
        n = int(0.35 * sr)
        t = np.arange(n) / sr
        nz = rng.standard_normal(n)
        sweep = np.concatenate([_lp(nz[i:i + 2000], max(1, int(18 - 14 * i / n))) for i in range(0, n, 2000)])[:n]
        e = np.sin(np.pi * np.clip(t / 0.35, 0, 1)) ** 2
        return 0.35 * sweep * e
    if kind == "tick":
        n = int(0.06 * sr)
        t = np.arange(n) / sr
        return 0.18 * np.sin(2 * np.pi * 1400 * t) * np.exp(-t / 0.012)
    if kind == "pop":
        n = int(0.15 * sr)
        t = np.arange(n) / sr
        f = 420 + 500 * np.exp(-t * 35)
        return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, t / 0.002) * np.exp(-t / 0.05)
    if kind == "ding":
        n = int(0.9 * sr)
        t = np.arange(n) / sr
        x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1568, 1), (2093, 0.6), (3136, 0.3)))
        return 0.22 * x * np.minimum(1, t / 0.003) * np.exp(-t / 0.35)
    if kind == "boom":
        n = int(0.8 * sr)
        t = np.arange(n) / sr
        f = 40 + 90 * np.exp(-t * 18)
        body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.25)
        nz = _lp(rng.standard_normal(n), 30) * np.exp(-t / 0.1)
        return 0.9 * body + 0.5 * nz
    if kind == "rumble":
        n = int(1.6 * sr)
        t = np.arange(n) / sr
        nz = _lp(rng.standard_normal(n), 120)
        nz /= np.abs(nz).max()
        wob = 1 + 0.5 * np.sin(2 * np.pi * 7 * t)
        return 0.7 * nz * wob * np.sin(np.pi * t / 1.6) + 0.3 * np.sin(2 * np.pi * 38 * t) * np.sin(np.pi * t / 1.6)
    if kind == "rise":
        n = int(1.2 * sr)
        t = np.arange(n) / sr
        f = 200 * 2 ** (t * 2)
        return 0.12 * np.sin(2 * np.pi * np.cumsum(f) / sr) * (t / 1.2) ** 2
    raise ValueError(kind)
