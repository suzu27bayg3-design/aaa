"""選手写真の共通処理(全動画スクリプトで共有)。

写真の置き方:
  rakuten2026/photos/<選手名(スペースなし)>.jpg   例: 宗山塁.jpg / マッカスカー.png / YG安田.jpg
  対応拡張子: .jpg .jpeg .png .webp
  置かれた選手だけ、登場するシーンに顔写真が入る。なければ従来の表示のまま。

任意設定 photos/credits.json(選手名をキーに):
  { "宗山 塁": { "author": "撮影者名", "license": "CC BY-SA 4.0", "focus": [0.5, 0.18] } }
  - author があれば、画面に「写真: 撮影者(ライセンス)」を自動表示
  - zoom = 円形写真の拡大率(既定1.0。引きの写真は2〜3)。focus = 切り抜きの中心(横0〜1, 縦0〜1)。顔が切れるときに調整。既定は (0.5, 0.18)
  自分で撮影・権利をもつ写真は author 不要(表示なし)。
"""
import os, json
from PIL import Image, ImageDraw

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'photos')
EXTS = ('.jpg', '.jpeg', '.png', '.webp')
CUR = [None]            # 描画中のフレーム画像(render が毎フレーム設定)
USED = []               # このフレームで使った選手(クレジット表示用)
_cache = {}

def _credits():
    p = os.path.join(DIR, 'credits.json')
    if 'cr' not in _cache:
        _cache['cr'] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return _cache['cr']

def key(name): return name.replace(' ', '').replace('　', '')

def find(name):
    """写真ファイルのパス(なければ None)。ファイル名は選手名(スペースなし)、または credits.json の file。"""
    for ext in EXTS:
        p = os.path.join(DIR, key(name) + ext)
        if os.path.exists(p): return p
    f = _credits().get(name, {}).get('file') if isinstance(_credits().get(name), dict) else None
    if f and os.path.exists(os.path.join(DIR, f)): return os.path.join(DIR, f)
    return None

def has(name): return find(name) is not None

def _load(name):
    p = find(name)
    if p is None: return None
    if p not in _cache: _cache[p] = Image.open(p).convert('RGB')
    return _cache[p]

def _cover(ph, w, h, focus, zoom=1.0):
    sc = max(w / ph.width, h / ph.height) * zoom
    ph = ph.resize((max(w, round(ph.width * sc)), max(h, round(ph.height * sc))), Image.LANCZOS)
    fx, fy = focus
    ox = int(min(max(fx * ph.width - w / 2, 0), ph.width - w)); oy = int(min(max(fy * ph.height - h / 2, 0), ph.height - h))
    return ph.crop((ox, oy, ox + w, oy + h))

def _head(name):
    c = _credits().get(name)
    h = c.get('head') if isinstance(c, dict) else None
    return tuple(h) if h else None

def _crop_head(ph, w, h, head, ratio, ypos):
    """頭(ヘルメット含む)の中心(cx,cy)と高さ(hs)=画像比 から、頭が出力の高さの ratio 倍、縦位置 ypos になるよう切り抜く。"""
    cx, cy, hs = head
    W, H = ph.size
    rh = hs * H / ratio; rw = rh * w / h
    k = min(1.0, W / rw, H / rh); rh *= k; rw *= k
    ox = min(max(cx * W - rw / 2, 0), W - rw)
    oy = min(max(cy * H - ypos * rh, 0), H - rh)
    return ph.crop((round(ox), round(oy), round(ox + rw), round(oy + rh))).resize((w, h), Image.LANCZOS)

def _zoom(name):
    c = _credits().get(name)
    return float(c.get('zoom', 1.0)) if isinstance(c, dict) else 1.0

def _focus(name):
    c = _credits().get(name)
    return tuple(c.get('focus', (0.5, 0.18))) if isinstance(c, dict) else (0.5, 0.18)

def _paste(ph, mask, x, y, a, bg):
    if a < 1: ph = Image.blend(Image.new('RGB', ph.size, bg), ph, max(0.0, a))
    CUR[0].paste(ph, (int(x), int(y)), mask)

def circle(name, cx, cy, r, a=1.0, bg=(14, 17, 24), ring=None):
    """円形の顔写真。描画できたら True。"""
    ph = _load(name)
    if ph is None: return False
    s = 2 * r
    hd = _head(name)
    img = _crop_head(ph, s, s, hd, .50, .46) if hd else _cover(ph, s, s, _focus(name), _zoom(name))
    m = Image.new('L', (s * 4, s * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, s * 4 - 1, s * 4 - 1], fill=255)
    _paste(img, m.resize((s, s), Image.LANCZOS), cx - r, cy - r, a, bg)
    if ring: ImageDraw.Draw(CUR[0]).ellipse([cx - r, cy - r, cx + r, cy + r], outline=ring, width=4)
    if name not in USED: USED.append(name)
    return True

def panel(name, x, y, w, h, a=1.0, bg=(14, 17, 24), radius=24):
    """角丸の縦長パネル。描画できたら True。"""
    ph = _load(name)
    if ph is None: return False
    hd = _head(name)
    img = _crop_head(ph, w, h, hd, .30, .30) if hd else _cover(ph, w, h, _focus(name))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    _paste(img, m, x, y, a, bg)
    if name not in USED: USED.append(name)
    return True

def credit_line():
    """このフレームで使った写真のうち、author が設定されたもののクレジット文字列(なければ空)。"""
    cr = _credits(); parts = {}
    for n in USED:
        c = cr.get(n)
        if isinstance(c, dict) and c.get('author'):
            parts.setdefault((c['author'], c.get('license', ''), c.get('via', '')), []).append(n)
    out = []
    for (au, li, via), ns in parts.items():
        s = f'{"・".join(n.replace(" ", "") for n in ns)}: {au}'
        if li: s += f' / {li}'
        if via: s += f'({via})'
        out.append(s)
    return ('写真  ' + '  ・  '.join(out)) if out else ''
