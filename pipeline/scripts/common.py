"""パイプラインのスクリプトで共通に使う小さな関数(標準ライブラリのみ)。"""
import http.cookiejar
import json
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) stock-video-pipeline/0.1"


def make_opener(cookies=False):
    handlers = []
    if cookies:
        handlers.append(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    op = urllib.request.build_opener(*handlers)
    op.addheaders = [("User-Agent", UA), ("Accept-Language", "ja,en;q=0.8")]
    return op


def fetch(url, data=None, opener=None, timeout=30, retries=3, wait=2.0):
    """GET(data=None)または POST(data=dict)。bytes を返す。429/5xx は待って再試行。"""
    op = opener or make_opener()
    body = urllib.parse.urlencode(data).encode() if isinstance(data, dict) else data
    last = None
    for i in range(retries):
        try:
            with op.open(url, data=body, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(wait * (i + 1))
                continue
            raise
        except urllib.error.URLError as e:
            last = e
            time.sleep(wait * (i + 1))
    raise last


def code5(code):
    """4桁(または英字を含む新コード)→ JPX の5桁(末尾0)。既に5桁ならそのまま。"""
    c = str(code).strip().upper()
    return c if len(c) == 5 else c + "0"


def dump_json(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
