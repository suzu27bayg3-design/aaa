#!/usr/bin/env python3
"""YouTube Data API v3 で、動画を **非公開(private)** でアップロードし、字幕とサムネイルを設定する。

状態: **未検証**。実際のアップロードは一度も実行していない(認証情報が無い)。
  - 確認できたこと(2026-11-29): www.googleapis.com と oauth2.googleapis.com に到達でき、Google から JSON のエラー応答が返る。
    --dry-run の出力。ダミーの認証情報でトークン更新を試すと、oauth2.googleapis.com から invalid_client が返り、
    このスクリプトがそれを受け取って止まること(examples/hamamatsu_6965/upload_dryrun.txt)。
  - 仕様の根拠: 公式リファレンス https://developers.google.com/youtube/v3/docs/videos/insert 、
    https://developers.google.com/youtube/v3/docs/captions/insert 、https://developers.google.com/youtube/v3/docs/thumbnails/set
    (この環境からは developers.google.com を開けず、記述は既知の仕様と検索結果の抜粋による。**原文は未確認**)。
  - 未審査の API プロジェクト(2020年7月28日以降に作成)からのアップロードは、公開設定にかかわらず private に制限される
    (videos.insert の文書の記述として検索結果で確認。原文未確認)。このスクリプトは最初から private 固定。

安全策:
  - privacyStatus は private 固定(引数でも変えられない)。公開は人が YouTube Studio で行う。
  - --i-approved に承認用チェックリスト(make_checklist.py の出力)を渡し、「承認者」「承認日時」が埋まっていないと実行しない。
  - 認証情報はファイルか環境変数で渡し、リポジトリに置かない(pipeline/.gitignore)。表示もしない。

認証情報(どちらか):
  環境変数 YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN
  または --token-file(JSON: {"client_id", "client_secret", "refresh_token"})。リフレッシュトークンの取得は README §8 を参照(未検証)。
スコープ: https://www.googleapis.com/auth/youtube.upload(動画・サムネ)、https://www.googleapis.com/auth/youtube.force-ssl(字幕)
依存: pip install google-api-python-client google-auth google-auth-httplib2(--dry-run では不要)

例:
  python3 upload_youtube.py --config work/6965/config.json --i-approved work/6965/publish_checklist.md --dry-run
  python3 upload_youtube.py --config work/6965/config.json --i-approved work/6965/publish_checklist.md
"""
import argparse
import json
import os
import re
import sys

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]
TOKEN_URI = "https://oauth2.googleapis.com/token"


def approved(path):
    t = open(path, encoding="utf-8").read()
    who = re.search(r"^- 承認者:[ \t]*(\S.*)$", t, re.M)
    when = re.search(r"^- 承認日時:[ \t]*(\S.*)$", t, re.M)
    ok = re.search(r"☑\s*公開してよい", t)
    return bool(who and when and ok), (who.group(1) if who else None)


def parse_chapters(path):
    """1行に「0:00 見出し」。YouTube のチャプターの条件(先頭 0:00、3つ以上、各10秒以上)を確認する(条件は未確認の既知仕様)。"""
    rows = []
    for l in open(path, encoding="utf-8"):
        m = re.match(r"\s*((?:\d+:)?\d{1,2}:\d{2})\s+(.+)", l)
        if m:
            parts = [int(x) for x in m.group(1).split(":")]
            sec = parts[-1] + parts[-2] * 60 + (parts[-3] * 3600 if len(parts) == 3 else 0)
            rows.append((sec, m.group(1), m.group(2).strip()))
    warn = []
    if not rows or rows[0][0] != 0:
        warn.append("先頭のチャプターが 0:00 ではない")
    if len(rows) < 3:
        warn.append("チャプターが3つ未満")
    for a, b in zip(rows, rows[1:]):
        if b[0] - a[0] < 10:
            warn.append(f"{a[1]}〜{b[1]} が10秒未満")
    return "\n".join(f"{t} {s}" for _, t, s in rows), warn


def build_request(cfg, a):
    up = cfg.get("upload", {})
    paths = cfg.get("paths", {})
    desc = open(a.description or paths["description"], encoding="utf-8").read()
    warns = []
    if a.chapters:
        ch, w = parse_chapters(a.chapters)
        warns += w
        desc = desc.replace("{{CHAPTERS}}", ch) if "{{CHAPTERS}}" in desc else desc + "\n\nチャプター\n" + ch
    title = a.title or cfg["title"]
    if len(title) > 100:
        warns.append(f"タイトルが100字を超える({len(title)}字。上限は既知の仕様で未確認)")
    if len(desc.encode("utf-8")) > 5000:
        warns.append(f"概要欄が5000バイトを超える({len(desc.encode('utf-8'))}バイト。上限は既知の仕様で未確認)")
    if "<" in desc or ">" in desc:
        warns.append("概要欄に < > がある(使えない文字とされる。未確認)")
    status = {"privacyStatus": "private", "selfDeclaredMadeForKids": bool(up.get("self_declared_made_for_kids", False))}
    if a.synthetic_field and up.get("contains_synthetic_media"):
        status["containsSyntheticMedia"] = True  # フィールドの存在は公式リファレンスで未確認。既定では送らない
    body = {"snippet": {"title": title, "description": desc, "tags": up.get("tags", []),
                        "categoryId": str(up.get("category_id", "27")),
                        "defaultLanguage": up.get("default_language", "ja"),
                        "defaultAudioLanguage": up.get("default_audio_language", "ja")},
            "status": status}
    files = {"video": a.video or paths.get("video"), "captions": a.captions or paths.get("captions"),
             "thumbnail": a.thumbnail or paths.get("thumbnail")}
    return body, files, warns


def credentials(a):
    if a.token_file:
        d = json.load(open(os.path.expanduser(a.token_file), encoding="utf-8"))
        cid, sec, rt = d.get("client_id"), d.get("client_secret"), d.get("refresh_token")
    else:
        cid, sec, rt = os.environ.get("YT_CLIENT_ID"), os.environ.get("YT_CLIENT_SECRET"), os.environ.get("YT_REFRESH_TOKEN")
    if not (cid and sec and rt):
        sys.exit("認証情報が無い(YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN か --token-file)")
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    c = Credentials(token=None, refresh_token=rt, token_uri=TOKEN_URI, client_id=cid, client_secret=sec, scopes=SCOPES)
    try:
        c.refresh(Request())
    except Exception as e:  # noqa: BLE001
        sys.exit(f"トークンの更新に失敗: {e.__class__.__name__}: {str(e)[:200]}")
    return c


def upload(body, files, creds):
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    media = MediaFileUpload(files["video"], chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        st, resp = req.next_chunk()
        if st:
            print(f"  アップロード {int(st.progress() * 100)}%")
    vid = resp["id"]
    print(f"動画: https://www.youtube.com/watch?v={vid}(privacyStatus={resp.get('status', {}).get('privacyStatus')})")
    if resp.get("status", {}).get("privacyStatus") != "private":
        print("警告: private になっていない。すぐ Studio で確認する")
    if files.get("captions") and os.path.exists(files["captions"]):
        cap = yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": body["snippet"]["defaultLanguage"],
                                                                        "name": "日本語", "isDraft": False}},
                                   media_body=MediaFileUpload(files["captions"], mimetype="application/octet-stream")).execute()
        print(f"字幕: {cap.get('id')}")
    if files.get("thumbnail") and os.path.exists(files["thumbnail"]):
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(files["thumbnail"])).execute()
        print("サムネイル: 設定した(カスタムサムネイルはアカウントの確認が必要とされる。未確認)")
    return vid


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--i-approved", required=True, metavar="CHECKLIST", help="承認者・承認日時・☑公開してよい が入ったチェックリスト")
    ap.add_argument("--video"); ap.add_argument("--captions"); ap.add_argument("--thumbnail")
    ap.add_argument("--description", help="概要欄のテキスト({{CHAPTERS}} を置くとそこにチャプターを入れる)")
    ap.add_argument("--chapters", help="チャプターのファイル(1行「0:00 見出し」)")
    ap.add_argument("--title")
    ap.add_argument("--token-file")
    ap.add_argument("--synthetic-field", action="store_true", help="status.containsSyntheticMedia を送る(フィールドの存在は未確認)")
    ap.add_argument("--dry-run", action="store_true", help="API を呼ばずに送信内容を表示する")
    ap.add_argument("--check-token", action="store_true", help="トークンの更新だけ試す(アップロードしない)")
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    ok, who = approved(a.i_approved)
    body, files, warns = build_request(cfg, a)
    print(json.dumps({"approved": ok, "approver": who, "endpoint": "POST https://www.googleapis.com/upload/youtube/v3/videos?part=snippet,status (resumable)",
                      "body": body, "files": {k: (v, os.path.exists(v) if v else False) for k, v in files.items()},
                      "then": ["captions.insert(part=snippet)" if files.get("captions") else None,
                               "thumbnails.set" if files.get("thumbnail") else None],
                      "warnings": warns}, ensure_ascii=False, indent=2))
    if a.dry_run:
        print("dry-run: API は呼んでいない")
        return
    if a.check_token:
        credentials(a)
        print("トークンの更新: 成功")
        return
    if not ok:
        sys.exit("承認されていない(チェックリストの承認者・承認日時・☑公開してよい を確認)")
    if not files["video"] or not os.path.exists(files["video"]):
        sys.exit(f"動画ファイルが無い: {files['video']}")
    upload(body, files, credentials(a))
    print("次: YouTube Studio で private のまま確認し、人が公開に切り替える")


if __name__ == "__main__":
    main()
