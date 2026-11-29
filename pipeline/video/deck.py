"""デッキ(deck.json + slides/<id>.html)の読み込みを共通化するモジュール。

- load_deck(path): deck.json(または project ディレクトリ)を読み、order・sections・title を返す
- narration(project_dir, id): スライドの最後の <aside>(ナレーション=読み上げ文)をプレーンテキストで返す
- split_sentences(text): 句点(。!?)で文に分ける。字幕と文ごとの音声合成で使う
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path


def resolve_deck_json(path: str | Path) -> Path:
    p = Path(path)
    if p.is_dir():
        p = p / "deck.json"
    if not p.exists():
        raise FileNotFoundError(f"deck.json not found: {p}")
    return p


def load_deck(path: str | Path) -> dict:
    deck_json = resolve_deck_json(path)
    deck = json.loads(deck_json.read_text(encoding="utf-8"))
    project_dir = deck_json.parent
    order = list(deck["order"])
    # hidden のスライドは動画に入れない
    visible = []
    for sid in order:
        src = (project_dir / "slides" / f"{sid}.html").read_text(encoding="utf-8")
        m = re.search(r"<section\b[^>]*>", src)
        if m and re.search(r"\shidden(\s|>|=|$)", m.group(0)):
            continue
        visible.append(sid)
    sections = deck.get("sections", {})
    return {
        "title": deck.get("title", ""),
        "order": visible,
        "sections": sections,
        "project_dir": project_dir,
        "deck_json": deck_json,
    }


def slide_html(project_dir: Path, sid: str) -> str:
    return (Path(project_dir) / "slides" / f"{sid}.html").read_text(encoding="utf-8")


def narration(project_dir: Path, sid: str) -> str:
    src = slide_html(project_dir, sid)
    asides = re.findall(r"<aside\b[^>]*>(.*?)</aside>", src, flags=re.S)
    if not asides:
        return ""
    t = asides[-1]
    t = re.sub(r"<br\s*/?>", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = re.sub(r"\s+", "", t)  # 日本語の読み上げ文なので空白は詰める
    return t


def slide_title(project_dir: Path, sid: str) -> str:
    src = slide_html(project_dir, sid)
    for pat in (r'<h[12][^>]*class="[^"]*(?:title|display)[^"]*"[^>]*>(.*?)</h[12]>', r"<h[12][^>]*>(.*?)</h[12]>"):
        m = re.search(pat, src, flags=re.S)
        if m:
            t = re.sub(r"<br\s*/?>", " ", m.group(1))
            t = re.sub(r"<[^>]+>", "", t)
            return html.unescape(re.sub(r"\s+", " ", t)).strip()
    return sid


_SENT_END = re.compile(r"(.+?(?:[。!?！？]+[」』)]*|$))", re.S)


def split_sentences(text: str) -> list[str]:
    """句点で分割。閉じかっこは前の文に付ける。空要素は捨てる。"""
    out = []
    for m in _SENT_END.finditer(text):
        s = m.group(1).strip()
        if s:
            out.append(s)
    return out
