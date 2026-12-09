# xfetch — read X (Twitter) posts via the FxTwitter public API

A tiny, dependency-free command-line tool (plus a Claude Code skill) for
reading X posts without logging in. It asks the public FxTwitter API for a
post and prints a compact summary: author, date, engagement counts, the full
text, any quote, and media counts. X Articles attached to a post are printed
in full.

## Requirements

- Python 3.10+ (standard library only — nothing to install)
- Network access to `api.fxtwitter.com`

## Usage

```sh
# By URL
python3 xfetch.py https://x.com/<user>/status/<post-id>

# By bare post ID, several at once
python3 xfetch.py 1234567890123456789 1234567890123456790

# Also fetch the reply parents above a post (up to 10)
python3 xfetch.py --chain https://x.com/<user>/status/<post-id>
```

Example output shape:

```text
@someone (Some One) · 2026-01-01 12:34 JST · views=... likes=... bookmarks=... replies=... reposts=...
<full post text>
[media: 1 photo(s)]
---
```

Timestamps are printed in JST (UTC+9).

## Reading X Articles

If a post carries an X Article, the article body is printed in full from the
API payload (`article.content.blocks`). An Article that is not attached to a
post you have can usually still be read through a post that *quotes* it: fetch
the quoting post and read the article content from its payload.

## As a Claude Code skill

Copy `SKILL.md` and `xfetch.py` into a skill directory named `x-post-read`
(for example `~/.claude/skills/x-post-read/`). The skill routes an agent to
the API first and explains the fallbacks below.

## Limitations

- **Threads**: this tool does not reconstruct downward self-reply chains.
  `--chain` only walks *upward* through
  reply parents. For threads, use a browser or a dedicated thread tool (the
  skill mentions one third-party option, which is not bundled here).
- **Image contents**: text inside attached images (screenshots, photos of
  text) is not returned — only photo/video counts. Read those in a browser.
- **Upstream dependency**: FxTwitter is a third-party public API and X can
  change what it returns at any time. A sudden failure usually means an
  upstream change, not a local problem.
- Deleted, protected, or otherwise unavailable posts return no tweet; the
  tool reports that instead of guessing.

## Credits

- The FxTwitter API (https://api.fxtwitter.com) is a third-party public
  service operated by the FxTwitter project; this package is not affiliated
  with FxTwitter or with X Corp. Post content fetched with this tool belongs
  to its respective authors — this package claims no rights over FxTwitter,
  the API responses, or any X content.
- The API route follows the technique described in @pink_hogehoge's
  "twittergo" post.
- Use of this tool is subject to the terms of X and of the FxTwitter API;
  fetching content grants no licence to reuse it. Keep volumes modest —
  this is a reading tool, not a bulk scraper.

## License

MIT — see `LICENSE`. The MIT license covers this package's own code and
skill text only.

---

## 日本語の概要

X（Twitter）の投稿を、ログインなしで読むための小さな道具です。公開APIの
FxTwitter に投稿IDを渡し、著者・日時・反応数・本文・引用・メディア数を
まとめて表示します。投稿に付いた X Article は全文が出ます。Python 3.10
以上だけで動き、追加パッケージは要りません。

制限も明記しておきます。下向きのスレッド（自己リプライの連なり）は
この道具では辿らないので対象外です（`--chain` は上向きの返信元だけ）。画像の中の
文字も返りません。FxTwitter は第三者の公開APIで、本パッケージは
FxTwitter や X とは無関係です。ライセンスは MIT（本パッケージ自身の
コードとスキル文だけが対象）です。
