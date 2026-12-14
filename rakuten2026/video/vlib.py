"""動画生成の共通部品(描画ヘルパー・BGM合成・書き出し)"""
import math, struct, subprocess, wave, os
from PIL import Image, ImageDraw, ImageFont
import vphoto
CREDIT_POS = None   # None=左下。ショートは make_shorts 側で上部に設定
W, H, FPS = 1920, 1080, 30
FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf'
_fc = {}
def F(size):
    if size not in _fc: _fc[size] = ImageFont.truetype(FONT, size)
    return _fc[size]

BG = (14, 17, 24); FG = (238, 240, 244); MUTED = (140, 146, 158); GRID = (48, 54, 66)
RED = (191, 30, 46); GOLD = (214, 178, 94); BLUE = (88, 150, 220); GREEN = (96, 190, 130)

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def fade(t, a, b): return ease((t - a) / b) if b else (1.0 if t >= a else 0.0)
def mix(c, a): return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))

def text(d, xy, s, size, col=FG, a=1.0, anchor='la'):
    d.text(xy, s, font=F(size), fill=mix(col, a), anchor=anchor)

def tw(s, size): return F(size).getlength(s)

def header(d, t, title, sub=None):
    a = fade(t, 0, 0.5)
    d.rectangle([80, 70, 92, 140], fill=mix(RED, a))
    text(d, (116, 64), title, 60, FG, a)
    if sub: text(d, (118, 140), sub, 30, MUTED, a)

def caption(d, t, s, dur):
    a = min(fade(t, 0.6, 0.5), 1 - fade(t, dur - 0.5, 0.4))
    if a <= 0: return
    lines = s.split('\n'); size = 36; lh = 52
    h = len(lines) * lh + 36; y0 = H - 70 - h
    d.rounded_rectangle([160, y0, W - 160, y0 + h], 14, fill=mix((30, 35, 46), a))
    for i, ln in enumerate(lines):
        text(d, (W / 2, y0 + 18 + i * lh + lh / 2), ln, size, FG, a, 'mm')

def footer(d):
    text(d, (W - 60, H - 30), '出典: NPB公式記録 npb.jp/bis/2026  ・ 指標は公式記録から算出', 22, MUTED, 1, 'rs')

def hbars(d, t, items, x0, y0, w, bh, gap, vmax, fmtv, start=0.3, stagger=0.12, ref=None, reflabel=None, size=34):
    lw = max(tw(n, size) for n, _, _ in items) + 24
    if ref is not None:
        rx = x0 + lw + w * ref / vmax
        a = fade(t, start, 0.5)
        for yy in range(int(y0 - 10), int(y0 + len(items) * (bh + gap)), 18):
            d.line([rx, yy, rx, yy + 9], fill=mix(MUTED, a), width=2)
        if reflabel: text(d, (rx, y0 - 16), reflabel, 26, MUTED, a, 'ms')
    for i, (name, v, col) in enumerate(items):
        p = ease((t - start - i * stagger) / 0.9)
        y = y0 + i * (bh + gap)
        a = fade(t, start + i * stagger - 0.2, 0.4)
        text(d, (x0 + lw - 16, y + bh / 2), name, size, FG, a, 'rm')
        bw = max(2, w * (v / vmax) * p)
        d.rounded_rectangle([x0 + lw, y, x0 + lw + bw, y + bh], 6, fill=mix(col, a))
        if p > 0.05: text(d, (x0 + lw + bw + 14, y + bh / 2), fmtv(v * p if p < 1 else v), size, FG, a, 'lm')

f3 = lambda v: f'{v:.3f}'.replace('0.', '.', 1) if v < 1 else f'{v:.3f}'

def make_bgm(path, secs, sr=44100):
    chords = [(220.0, 277.18, 329.63), (196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)]
    seg = 4.0; n = int(secs * sr); frames = bytearray()
    for i in range(n):
        tt = i / sr; ci = int(tt / seg) % 4; nxt = (ci + 1) % 4; ph = (tt % seg) / seg
        xf = max(0.0, (ph - 0.85) / 0.15)
        v = 0.0
        for k, (a, b) in enumerate(zip(chords[ci], chords[nxt])):
            v += (1 - xf) * math.sin(2 * math.pi * a * tt) + xf * math.sin(2 * math.pi * b * tt)
            v += 0.3 * ((1 - xf) * math.sin(2 * math.pi * a * 2 * tt + k) + xf * math.sin(2 * math.pi * b * 2 * tt + k))
        env = min(1.0, tt / 2.0, (secs - tt) / 2.5) * (0.85 + 0.15 * math.sin(2 * math.pi * 0.25 * tt))
        s = int(max(-1, min(1, v / 5 * env * 0.35)) * 32767)
        frames += struct.pack('<hh', s, s)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(frames))


def render(scenes, out, plain=()):
    total = sum(d for _, d in scenes)
    wav = out + '.bgm.wav'; make_bgm(wav, total)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
           '-shortest', '-movflags', '+faststart', out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for si, (fn, dur) in enumerate(scenes):
        for k in range(int(dur * FPS)):
            t = k / FPS
            img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
            vphoto.CUR[0] = img; vphoto.USED.clear()
            fn(d, t, dur)
            cl = vphoto.credit_line()
            if cl:
                if CREDIT_POS: text(d, CREDIT_POS, cl, 24, MUTED, 1, 'mm')
                else: text(d, (60, H - 30), cl, 22, MUTED, 1, 'ls')
            if fn not in plain: footer(d)
            a = min(1.0, t / 0.35, (dur - t) / 0.35)
            if a < 1: img = Image.blend(Image.new('RGB', (W, H), BG), img, max(0.0, a))
            proc.stdin.write(img.tobytes())
        print(f'scene {si + 1}/{len(scenes)} done', flush=True)
    proc.stdin.close(); proc.wait(); os.remove(wav)
    return total
