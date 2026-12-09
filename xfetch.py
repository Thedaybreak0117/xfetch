#!/usr/bin/env python3
"""Fetch X (Twitter) posts via the FxTwitter public API.

Usage: xfetch.py [--chain] <url-or-id> [more urls/ids...]
Prints a compact summary per post: author, date (JST), engagement, text,
quote and reply-parent when present. No login. X Articles attached to a post
(or to a post it quotes) are printed in FULL from the API payload
(article.content.blocks). This tool does not reconstruct downward
self-reply threads -- use a browser or a dedicated thread tool for those.
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))
API = "https://api.fxtwitter.com/status/{}"


def post_id(arg: str) -> str | None:
    m = re.search(r"/status/(\d+)", arg)
    if m:
        return m.group(1)
    return arg if arg.isdigit() else None


def fetch(pid: str) -> dict | None:
    req = urllib.request.Request(API.format(pid), headers={"User-Agent": "xfetch/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
    except Exception as e:  # noqa: BLE001
        print(f"[{pid}] FETCH FAILED: {e}")
        return None
    t = d.get("tweet")
    if not t:
        print(f"[{pid}] NO TWEET IN RESPONSE: {str(d)[:200]}")
        return None
    return t


def print_article(art, prefix: str = "") -> None:
    if not isinstance(art, dict):
        return
    blocks = ((art.get("content") or {}).get("blocks")) or []
    body = "\n".join((b.get("text") or "") for b in blocks).strip()
    if body:
        print(f"[{prefix}article: {art.get('title') or '(no title)'}]")
        print(body)


def show(t: dict) -> None:
    a = t.get("author") or {}
    ts = t.get("created_timestamp")
    when = (
        datetime.fromtimestamp(ts, JST).strftime("%Y-%m-%d %H:%M JST")
        if ts
        else t.get("created_at", "?")
    )
    print(
        f"@{a.get('screen_name')} ({a.get('name')}) · {when} · "
        f"views={t.get('views')} likes={t.get('likes')} bookmarks={t.get('bookmarks')} "
        f"replies={t.get('replies')} reposts={t.get('retweets')}"
    )
    print((t.get("text") or "").strip())
    print_article(t.get("article"))
    q = t.get("quote")
    if q:
        qa = q.get("author") or {}
        print(f"[quote @{qa.get('screen_name')}] {(q.get('text') or '')[:400]}")
        print_article(q.get("article"), prefix="quoted ")
    media = t.get("media") or {}
    photos = media.get("photos") or []
    videos = media.get("videos") or []
    if photos:
        print(f"[media: {len(photos)} photo(s)]")
    if videos:
        print(f"[media: {len(videos)} video(s)]")


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--chain"]
    chain = "--chain" in sys.argv
    if not args:
        print(__doc__)
        return 2
    for arg in args:
        pid = post_id(arg)
        if not pid:
            print(f"[{arg}] NOT A POST URL/ID")
            continue
        t = fetch(pid)
        if t is None:
            continue
        show(t)
        if chain:
            seen = {pid}
            cur = t
            for _ in range(10):
                parent_url = cur.get("replying_to_status")
                if not parent_url:
                    break
                ppid = post_id(parent_url)
                if not ppid or ppid in seen:
                    break
                seen.add(ppid)
                pt = fetch(ppid)
                if pt is None:
                    break
                print("  ↑ parent:")
                show(pt)
                cur = pt
        print("---")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
