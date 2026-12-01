---
name: hada-bookmarks
description: Manage GeekNews bookmarks and monitor new posts.
version: 0.1.0
author: owjxyz (original), Hermes Agent (adaptation)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [GeekNews, Hada, bookmarks]
    related_skills: [rss-feeds]
---
# GeekNews Bookmarks

Save and browse GeekNews (Hada.io) articles collected by the RSS monitor. Bookmark data is local to this Hermes profile. This skill replaces the Telegram UI with Hermes messaging commands and plain-text Discord replies; it does not use an OpenClaw plugin or Telegram buttons.

## When to Use

Use for requests to save, list, show, inspect, or delete a GeekNews bookmark, including Korean requests such as “긱뉴스 북마크 저장”, “북마크 목록”, “북마크 1”, or a title/link.

## Data and Helper

- The helper is `scripts/hada_bookmark.py` in this skill directory.
- State and bookmark JSON files live under `$HERMES_HOME/data/hada-bookmarks/` (defaults to `~/.hermes/data/hada-bookmarks/`).
- Run the helper with `terminal` and pass the user's query as one shell-quoted argument. Do not interpolate an unquoted title or URL into a shell command.

## Commands

- No argument or list request: run `python3 <skill-dir>/scripts/hada_bookmark.py list --json`, then show a compact numbered title list sorted newest saved first. Say when the list is empty.
- Show request: run `python3 <skill-dir>/scripts/hada_bookmark.py show <quoted-query> --json`; return GeekNews link, external source link when different, saved date, and a concise summary if available.
- Save request: run `python3 <skill-dir>/scripts/hada_bookmark.py save <quoted-query> --saved-by <quoted-user>`. The query may be a number from the latest monitor delivery, topic ID, title, or URL. On `AMBIGUOUS`, show candidate titles and links and ask which one. On success, return the title and canonical GeekNews topic link.
- Delete request: resolve with `show` first, identify the exact target, then ask for confirmation before running `delete <quoted-query> --json`. Report the exact removed item.

The installed skill is callable in Hermes messaging surfaces as `/hada-bookmarks`; it is a Hermes dynamic skill command, not a separately registered native Discord application command. Natural-language requests also work. Use numbered plain text rather than pretending Telegram-style buttons exist.

## New-Post Monitor

The cron monitor wrapper is `scripts/hada_bookmarks_monitor.py`; copy it to `$HERMES_HOME/scripts/hada_bookmarks_monitor.py` before creating the Hermes cron job. It reads the public GeekNews Atom feed `https://feeds.feedburner.com/geeknews-feed`. It seeds an initial baseline without sending a backlog, then reports only newly seen entries to the configured Discord destination. Each entry includes its title, canonical `https://news.hada.io/topic?id=…` link, feed summary, and a number that can be used to save it. Update the monitor state only after the feed fetch succeeds.

## Pitfalls

- GeekNews `/new` may reject automated requests; use the public Atom feed instead.
- The feed may be temporarily unavailable. Do not alter state or report old entries as new after a failed fetch.
- Summaries are limited to the feed content; open the article link when full text is needed.

## Verification

Use `list`, `show`, `save`, and `delete` against a temporary `HADA_BOOKMARKS_DATA_DIR` before relying on the live data. Run the monitor with a fixture feed to verify first-run baseline and new-entry detection without sending Discord messages.
