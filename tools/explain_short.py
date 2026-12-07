#!/usr/bin/env python3
"""「ふしぎな科学」解説ショート（1080x1920）を、1つの台本ファイルから作る。参考：ゆっくり数学系の解説ショートの構成。

使い方:
  bash tools/voicevox_engine.sh
  python3 tools/explain_short.py explain_shorts/raindrop/episode.py
  → 同じフォルダに short.mp4 / cover.png / thumb.png（サムネ・台本に THUMB があるとき）/ metadata.md

台本（episode.py）:
  SCENES = [dict(chunks=["どうして", "雨つぶは", ...], read=None, draw="名前"), ...]
     chunks をつなげた文が、読み上げの文と画面上部の大きな字幕になる。字幕は読み上げに合わせて chunk ごとに足されていく
     （1つの場面＝1つの文。場面が変わると字幕は消えて、新しい文が始まる）
  DRAW = {名前: f(t, lt, dur) -> 1080x1920 の RGBA}    t は全体の秒、lt は場面の中の秒、dur は場面の長さ
  BG = 背景を作る関数（なければ紺色のグラデーション）, PHOTOS = [クレジット], META = 投稿用

しくみ:
  ・読み上げは VOICEVOX。字幕を足すタイミングは、各 chunk の音の数（モーラ数）の割合で、その文の長さを分けて決める
  ・図はコードで描く平らなイラスト（tools/explain_draw.py）を、毎コマ描き直して動かす
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import longform as L  # noqa: E402
import travel_short as TS  # noqa: E402
import explain_audio as EA  # noqa: E402

SW, SH = 1080, 1920
FPS = 15
GAP = 0.15
YEL, EDGE = (255, 214, 60), (70, 20, 10)


def caption(chunks, y=300, size=100, maxw=980, shown=None):
    """画面上部の大きな字幕（黄色＋こげ茶のふち）。chunk の切れ目で折り返す（長すぎる chunk だけ文字で折る）
    shown を渡すと、文全体で行の位置を先に決めてから、はじめの shown 個の chunk だけを描く
    （言葉が増えても、すでに出ている文字の位置が動かない）"""
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    f = L.jp(size)
    if isinstance(chunks, str):
        chunks = [chunks]
    lines, cur = [], ""
    for c in chunks:
        if d.textlength(cur + c, font=f) <= maxw:
            cur += c
            continue
        if cur:
            lines.append(cur)
        cur = ""
        for ch in c:
            if d.textlength(cur + ch, font=f) > maxw and cur:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
    if cur:
        lines.append(cur)
    for i in range(len(lines) - 1, 0, -1):  # 行頭に句読点が来ないように（ぶら下げ）
        while lines[i] and lines[i][0] in "。、！？!?）」":
            lines[i - 1] += lines[i][0]
            lines[i] = lines[i][1:]
    lines = [x for x in lines if x]
    lh = size * 1.22
    if shown is None:
        n_chars = sum(len(x) for x in lines)
    else:
        n_chars = len("".join(chunks[:shown]))
    for i, s in enumerate(lines):
        if n_chars <= 0:
            break
        part = s[:n_chars]
        n_chars -= len(s)
        x0 = SW / 2 - d.textlength(s, font=f) / 2  # 行の左はしは、行が全部出たときの位置で固定
        d.text((x0, y + i * lh), part, font=f, fill=YEL, anchor="lm", stroke_width=14, stroke_fill=EDGE)
    return lay


def mora_count(text, sid):
    q = TS._query(TS.fix_read(text), sid)
    return max(1, sum(len(a["moras"]) + (1 if a.get("pause_mora") else 0) for a in q["accent_phrases"]))


def default_bg():
    a = np.linspace(0, 1, SH)[:, None, None]
    top, bot = np.array([18, 40, 52.]), np.array([8, 18, 26.])
    return Image.fromarray((top * (1 - a) + bot * a).repeat(SW, 1).astype(np.uint8)).convert("RGBA")


def write_metadata(cfg, here, total):
    m = cfg.META
    src = "\n".join(f"{lab}\n{url}" for lab, url in m["sources"])
    photos = "\n".join(f"・{c['artist']}（{c['license']}）{c['page']}" for c in getattr(cfg, "PHOTOS", []))
    desc = (m["lead"] + "\n\n" + "\n".join("・" + p for p in m["points"]) + "\n\n【しくみ】" + m["principle"]
            + "\n\n出典:\n" + src + ("\n\n写真（Wikimedia Commons）:\n" + photos if photos else "")
            + "\n\n音声: VOICEVOX:四国めたん\n\n" + " ".join(m["hashtags"]))
    code = lambda s: "```\n" + s + "\n```\n"  # noqa: E731
    md = [f"# {m['title'].split(' #')[0]}（{total:.0f}秒）\n",
          "- 動画: `short.mp4`（1080×1920 縦長）/ 表紙候補: `cover.png`\n",
          f"- 作り直し: `python3 tools/explain_short.py {os.path.relpath(here, L.ROOT)}/episode.py`\n",
          "\n**タイトル**\n", code(m["title"])]
    for t in m.get("alt_titles", []):
        md.append(code(t))
    md += ["**説明欄**\n", code(desc), "**タグ**（タグ欄に貼る）\n", code(", ".join(m["tags"])),
           "**固定コメント**\n", code(m["pinned"])]
    if m.get("notes"):
        md += ["\n**事実確認のメモ**\n"] + [f"- {n}\n" for n in m["notes"]]
    open(os.path.join(here, "metadata.md"), "w", encoding="utf-8").write("".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--no-tts", action="store_true")
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("episode", a.episode)
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    here = os.path.dirname(os.path.abspath(a.episode))
    sc = cfg.SCENES
    spk = getattr(cfg, "SPEAKER", "M")
    sid = L.SPK[spk][2]
    vdir = os.path.join(here, "voicevox")
    os.makedirs(vdir, exist_ok=True)
    for n, s in enumerate(sc):
        s["say"] = "".join(s["chunks"])
        if not a.no_tts:
            kana = TS.tts_smooth(s["say"], s.get("read"), spk, os.path.join(vdir, f"{n:02d}.wav"), pause=0.5)
            print(f"{n:02d}: {kana}")
    voices = [L.base.load_audio(os.path.join(vdir, f"{n:02d}.wav"), L.base.VOICE_FX) for n in range(len(sc))]
    durs = [len(v) / L.SR + GAP for v in voices]
    durs[-1] += 0.8
    starts = np.cumsum([0.1] + durs[:-1])
    total = float(starts[-1] + durs[-1])
    # 字幕の chunk ごとの出るタイミング（音の数の割合で文の長さを分ける）
    marks = []
    for s, v in zip(sc, voices):
        w = [mora_count(c, sid) for c in s["chunks"]]
        speech = len(v) / L.SR - 0.15
        acc = np.cumsum([0] + w[:-1]) / sum(w)
        marks.append([0.05 + speech * x for x in acc])

    music = (EA.music if getattr(cfg, "MUSIC", "calm") == "lofi" else EA.calm)(total, L.SR) * 0.6
    vo = np.zeros_like(music)
    for v, st in zip(voices, starts):
        s0 = int(st * L.SR)
        vo[s0:s0 + len(v)] += v[: max(0, len(vo) - s0)]
    env = np.convolve(np.abs(vo), np.ones(int(0.05 * L.SR)) / int(0.05 * L.SR), "same")
    act = np.convolve((env > 0.01).astype(float), np.ones(int(0.25 * L.SR)) / int(0.25 * L.SR), "same")
    music *= 1 - 0.6 * np.clip(act * 1.5, 0, 1)
    # 効果音：場面の頭に whoosh、字幕の言葉が出るたびに tick。台本の sfx=[(chunk番号, 種類), ...] で足せる
    fx = np.zeros_like(music)

    def put(kind, at, gain=1.0):
        w = EA.sfx(kind, L.SR, seed=int(at * 100)) * gain
        s0 = int(at * L.SR)
        if 0 <= s0 < len(fx):
            fx[s0:s0 + len(w)] += w[: len(fx) - s0]
    for n, (s, st) in enumerate(zip(sc, starts)):
        if n > 0:
            put("whoosh", st - 0.12, 0.8)
        for i, m in enumerate(marks[n][1:], 1):
            put("tick", st + m, 0.6)
        for i, kind in s.get("sfx", []):
            put(kind, st + (marks[n][i] if isinstance(i, int) else float(i[1:])))
    mix = vo * 0.95 + music + fx * 0.8
    mix = np.clip(mix / max(1.0, np.abs(mix).max() / 0.95), -1, 1)
    wav = os.path.join(tempfile.mkdtemp(), "mix.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(L.SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

    bg = cfg.BG() if hasattr(cfg, "BG") else default_bg()
    out = os.path.join(here, "short.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-", "-i", wav,
                             "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                             "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000",
                             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                            stdin=subprocess.PIPE)
    cache, cover = {}, None
    for k in range(int(total * FPS)):
        t = k / FPS
        n = max(0, int(np.searchsorted(starts, t, side="right")) - 1)
        s, lt = sc[n], t - starts[n]
        frame = bg.copy()
        frame.alpha_composite(cfg.DRAW[s["draw"]](t, lt, durs[n]))
        shown = sum(1 for m in marks[n] if lt >= m)
        key = (n, shown)
        if key not in cache:
            cache.clear()
            cache[key] = caption(s["chunks"], y=s.get("cap_y", 300), shown=max(1, shown))
        frame.alpha_composite(cache[key])
        ImageDraw.Draw(frame).rectangle((0, SH - 12, SW * t / total, SH), fill=YEL)
        if cover is None and n == 0 and shown == len(s["chunks"]):
            cover = frame.copy()
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    (cover or frame).convert("RGB").save(os.path.join(here, "cover.png"))
    write_metadata(cfg, here, total)
    if hasattr(cfg, "THUMB"):
        import make_thumb
        print("wrote", make_thumb.make(cfg.THUMB, here))
    print("wrote", out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
