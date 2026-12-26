#!/usr/bin/env python3
"""Build the updates page, RSS feed and cache name from the repo changelogs.

The source changelogs use one format:

    ## 2026-12-24

    ### 05:52 ET

    - One change.

The page keeps its existing blocks. When several source repos have a block with
the same time id, their entries are merged into one block and an entry that is
already in the block is not added twice. Each entry in a shared block carries
the name of its source repo. A new block from a changelog is added when its
time id is not on the page and not in legacy-blocks.json. A source repo with
no CHANGELOG.md is skipped with a warning, so the sync still runs for the
other repos.
"""

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request

OWNER = "john0ogletree"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Source order sets the order of the entries inside a shared time block.
SOURCES = [
    "Link-in-bio",
    "storyline",
    "css",
    "review",
    "calc",
    "check",
    "midnight",
    "privacy",
    "resume",
    "banner",
    "video",
]

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

BLOCK_RE = re.compile(
    r'<div class="updates-block" id="([^"]+)">\s*'
    r'<h3>([^<]+)</h3>\s*<ul>\s*(.*?)\s*</ul>\s*</div>',
    re.S,
)


def fetch_changelog(repo, token):
    """Read CHANGELOG.md through the GitHub API so the copy is never stale.

    A repo with no CHANGELOG.md gets None, so the sync skips that repo with a
    warning instead of stopping the run for every repo.
    """
    url = f"https://api.github.com/repos/{OWNER}/{repo}/contents/CHANGELOG.md?ref=main"
    headers = {
        "User-Agent": "updates-sync",
        "Accept": "application/vnd.github.raw+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def read_changelog(repo, local_root, token):
    if local_root:
        if repo == "Link-in-bio":
            path = os.path.join(local_root, "CHANGELOG.md")
        else:
            path = os.path.join(local_root, "repos", repo, "CHANGELOG.md")
        if not os.path.exists(path):
            return None
        with open(path, encoding="utf-8") as f:
            return f.read()
    return fetch_changelog(repo, token)


def parse_changelog(text):
    """Return {id: {'id', 'date', 'time', 'items'}} for exact time blocks."""
    blocks = {}
    cur = None
    date = None
    for line in text.splitlines():
        m = re.match(r"^## (\d{4}-\d{2}-\d{2})\s*$", line)
        if m:
            if cur is not None:
                blocks[cur["id"]] = cur
            cur = None
            date = m.group(1)
            continue
        m = re.match(r"^### (\d{2}:\d{2}) ET\s*$", line)
        if m:
            if cur is not None:
                blocks[cur["id"]] = cur
            time = m.group(1)
            cur = {
                "id": f"{date}-{time.replace(':', '')}",
                "date": date,
                "time": time,
                "items": [],
            }
            continue
        if line.startswith("##"):
            # A heading the sync cannot read ends the block, so its bullets do
            # not fall into the block above.
            if cur is not None:
                blocks[cur["id"]] = cur
            cur = None
            continue
        if cur is not None and line.startswith("- "):
            cur["items"].append(line[2:].strip())
    if cur is not None:
        blocks[cur["id"]] = cur
    return blocks


def markdown_to_html(text):
    """Turn inline code and HTML-special characters into page HTML."""
    out = []
    pos = 0
    for m in re.finditer(r"`([^`]+)`", text):
        out.append(html.escape(text[pos:m.start()], quote=False))
        out.append("<code>" + html.escape(m.group(1), quote=False) + "</code>")
        pos = m.end()
    out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def plain_to_feed(text):
    """Turn markdown text from a changelog bullet into feed description text."""
    return text.replace("`", "")


def html_to_markdown(item_html):
    """Turn a page list item back into markdown text for the feed."""
    text = re.sub(r"<code>(.*?)</code>", r"`\1`", item_html)
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def block_has_shared_repos(block):
    repos = {item.get("repo") for item in block["items"] if item.get("repo")}
    return len(repos) > 1


def read_page_blocks(page):
    blocks = {}
    for m in BLOCK_RE.finditer(page):
        block_id, time, ul = m.group(1), m.group(2).replace(" ET", ""), m.group(3)
        items = re.findall(r"<li>(.*?)</li>", ul, re.S)
        date = block_id[:10]
        blocks[block_id] = {
            "id": block_id,
            "date": date,
            "time": time,
            "html_items": items,
        }
    return blocks


def block_date(block):
    y, m, d = (int(x) for x in block["date"].split("-"))
    return dt.date(y, m, d)


def long_date(date_str):
    y, m, d = (int(x) for x in date_str.split("-"))
    return f"{MONTHS[m - 1]} {d}, {y}"


def esc_xml(text):
    """Escape the characters that XML needs."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def feed_item_fields(block, page_block=None):
    y, m, d = (int(x) for x in block["date"].split("-"))
    hour, minute = (int(x) for x in block["time"].replace(" ET", "").split(":"))
    day = dt.date(y, m, d)
    tz = dt.timezone.utc
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo("America/New_York")
    except Exception:
        pass
    local = dt.datetime(y, m, d, hour, minute, tzinfo=tz)
    offset = local.utcoffset() or dt.timedelta(0)
    total_min = int(offset.total_seconds() // 60)
    sign = "+" if total_min >= 0 else "-"
    total_min = abs(total_min)
    pub = local.strftime("%a, %d %b %Y %H:%M:00 ") + f"{sign}{total_min // 60:02d}{total_min % 60:02d}"
    title = f"{MONTHS[m - 1]} {d}, {y}, {block['time'].replace(' ET', '')} ET"
    return title, pub


def render_page_entries(blocks):
    by_date = {}
    for block in blocks:
        by_date.setdefault(block["date"], []).append(block)
    sections = []
    for date in sorted(by_date, reverse=True):
        day_blocks = sorted(by_date[date], key=lambda b: b["time"], reverse=True)
        lines = [
            f'  <section class="updates-entry" aria-labelledby="d-{date}">',
            f'    <h2 id="d-{date}">{long_date(date)}</h2>',
        ]
        for block in day_blocks:
            shared = block_has_shared_repos(block)
            lines.append(f'    <div class="updates-block" id="{block["id"]}">')
            lines.append(f'      <h3>{block["time"]} ET</h3>')
            lines.append("      <ul>")
            for item in block["items"]:
                label = ""
                if shared and item.get("repo"):
                    label = f'<strong class="updates-source">{html.escape(item["repo"], quote=False)}</strong>: '
                lines.append(f"      <li>{label}{item['html']}</li>")
            lines.append("      </ul>")
            lines.append("    </div>")
        lines.append("  </section>")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def render_feed(blocks):
    latest = blocks[:75]
    if not latest:
        raise SystemExit("No blocks to put in the feed")
    newest_title, newest_pub = feed_item_fields(latest[0])
    del newest_title
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">',
        "  <channel>",
        "    <title>jao.life updates</title>",
        "    <link>https://updates.jao.life/</link>",
        "    <description>What changed on jao.life and its sites, newest first.</description>",
        "    <language>en</language>",
        f"    <lastBuildDate>{esc_xml(newest_pub)}</lastBuildDate>",
    ]
    for block in latest:
        title, pub = feed_item_fields(block)
        shared = block_has_shared_repos(block)
        parts = []
        for item in block["items"]:
            text = plain_to_feed(item["text"])
            if shared and item.get("repo"):
                text = f"[{item['repo']}] {text}"
            parts.append("• " + text)
        desc = "\n".join(parts)
        link = f"https://updates.jao.life/#{block['id']}"
        lines.extend([
            "    <item>",
            f"      <title>{esc_xml(title)}</title>",
            f"      <link>{esc_xml(link)}</link>",
            f'      <guid isPermaLink="true">{esc_xml(link)}</guid>',
            f"      <pubDate>{esc_xml(pub)}</pubDate>",
            f"      <description>{esc_xml(desc)}</description>",
            "    </item>",
        ])
    lines.extend(["  </channel>", "</rss>"])
    return "\n".join(lines) + "\n"


def bump_cache(sw_text, readme_text):
    m = re.search(r"updates-page-v(\d+)", sw_text)
    if not m:
        raise SystemExit("No updates-page-vN cache name in sw.js")
    old = m.group(0)
    new = f"updates-page-v{int(m.group(1)) + 1}"
    sw_text = sw_text.replace(old, new)
    readme_text = readme_text.replace(old, new)
    return sw_text, readme_text, new


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--local-root", help="Read changelogs from a local checkout tree")
    ap.add_argument("--online", action="store_true", help="Read changelogs from GitHub")
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    args = ap.parse_args()
    if not args.local_root and not args.online:
        args.online = True
    if args.local_root and args.online:
        raise SystemExit("Use --local-root or --online, not both")

    index_path = os.path.join(ROOT, "index.html")
    feed_path = os.path.join(ROOT, "feed.xml")
    sw_path = os.path.join(ROOT, "sw.js")
    readme_path = os.path.join(ROOT, "README.md")
    legacy_path = os.path.join(ROOT, "scripts", "legacy-blocks.json")

    with open(index_path, encoding="utf-8") as f:
        page = f.read()
    with open(feed_path, encoding="utf-8") as f:
        feed_before = f.read()
    with open(sw_path, encoding="utf-8") as f:
        sw_before = f.read()
    with open(readme_path, encoding="utf-8") as f:
        readme_before = f.read()

    page_blocks = read_page_blocks(page)
    if not page_blocks:
        raise SystemExit("No existing updates blocks found in index.html")

    legacy = set()
    if os.path.exists(legacy_path):
        with open(legacy_path, encoding="utf-8") as f:
            legacy = set(json.load(f))

    # Keep existing page blocks. Read any saved repo label back too.
    blocks = {}
    for block_id, block in page_blocks.items():
        items = []
        for item_html in block["html_items"]:
            repo = None
            m = re.match(r'\s*<strong class="updates-source">(.*?)</strong>:\s*', item_html, re.S)
            if m:
                repo = html.unescape(m.group(1))
                item_html = item_html[m.end():]
            items.append({
                "html": item_html,
                "text": html_to_markdown(item_html),
                "repo": repo,
            })
        blocks[block_id] = {
            "id": block["id"],
            "date": block["date"],
            "time": block["time"],
            "items": items,
        }

    added = []
    first_repo = {}
    for repo in SOURCES:
        text = read_changelog(repo, args.local_root, args.token)
        if text is None:
            print(f"::warning::skip {repo}: no CHANGELOG.md")
            continue
        parsed = parse_changelog(text)
        for block_id in sorted(parsed):
            if block_id in legacy:
                continue
            source = parsed[block_id]
            first_repo.setdefault(block_id, repo)
            if block_id not in blocks:
                blocks[block_id] = {
                    "id": source["id"],
                    "date": source["date"],
                    "time": source["time"],
                    "items": [],
                }
            block = blocks[block_id]
            seen = {}
            for item in block["items"]:
                seen.setdefault(plain_to_feed(item["text"]).strip(), item)
            for item in source["items"]:
                key = plain_to_feed(item).strip()
                if key in seen:
                    if seen[key]["repo"] is None:
                        seen[key]["repo"] = repo
                    continue
                entry = {
                    "html": markdown_to_html(item),
                    "text": item,
                    "repo": repo,
                }
                block["items"].append(entry)
                seen[key] = entry
                added.append((block_id, repo))

    # Old page entries that no longer match a changelog line came from the
    # first repo that had the block when it was first added.
    for block in blocks.values():
        repo = first_repo.get(block["id"])
        if not repo:
            continue
        for item in block["items"]:
            if item["repo"] is None:
                item["repo"] = repo

    all_blocks = sorted(blocks.values(), key=lambda b: b["id"], reverse=True)
    entries = render_page_entries(all_blocks)
    feed_text = render_feed(all_blocks)

    start_marker = '  <section class="updates-entry"'
    footer_marker = '\n\n    <footer class="site-foot">'
    start = page.find(start_marker)
    end = page.find(footer_marker, start)
    if start == -1 or end == -1:
        raise SystemExit("Could not find the entries or footer in index.html")
    page_before = page
    page = page[:start] + entries + page[end:]

    newest_date = all_blocks[0]["date"]
    page = re.sub(
        r"Updated [A-Z][a-z]+ \d{1,2}, \d{4}\.",
        f"Updated {long_date(newest_date)}.",
        page,
        count=1,
    )

    changed = page != page_before or feed_text != feed_before
    if not changed:
        print("No new changelog blocks.")
        for block_id, repo in added:
            print(f"Added {block_id} from {repo}")
        return

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(page)
    with open(feed_path, "w", encoding="utf-8") as f:
        f.write(feed_text)
    sw_text, readme_text, cache = bump_cache(sw_before, readme_before)
    with open(sw_path, "w", encoding="utf-8") as f:
        f.write(sw_text)
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_text)
    for block_id, repo in added:
        print(f"Added {block_id} from {repo}")
    print(f"Cache is now {cache}")


if __name__ == "__main__":
    main()
