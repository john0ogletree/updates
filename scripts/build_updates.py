#!/usr/bin/env python3
"""Build the updates page, RSS feed and cache name from the commit history of all repos.

Each commit on the default branch of every repo of the owner becomes one
entry: the repo name and the commit subject. Bot commits (the sync's own
commit too) and merge commits are hidden, so the page does not feed on itself
and carries no merge noise. Entries group by date and then by minute in
Eastern Time, newest first, with an anchor such as
`#2026-12-25-2103-storyline-ca72749`.

The script rebuilds the entries in index.html in full, writes feed.xml with
the newest 75 entries, sets the footer Updated date to the newest entry's day
and, when the page or feed changes, bumps the cache name in sw.js and
README.md.
"""

import argparse
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

OWNER = "john0ogletree"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.github.com"
PER_PAGE = 100
FEED_LIMIT = 75

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def esc(text):
    return html.escape(text, quote=False)


def esc_xml(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def long_date(date_str):
    y, m, d = (int(x) for x in date_str.split("-"))
    return f"{MONTHS[m - 1]} {d}, {y}"


def to_et(stamp):
    """Turn an ISO date into an Eastern Time datetime."""
    value = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    try:
        from zoneinfo import ZoneInfo
        zone = ZoneInfo("America/New_York")
    except Exception:
        zone = dt.timezone(dt.timedelta(hours=-5))
    return value.astimezone(zone)


def rss_date(when):
    return when.strftime("%a, %d %b %Y %H:%M:00 %z")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def is_bot(names):
    """True for a bot identity such as github-actions[bot] or dependabot."""
    for value in names:
        text = (value or "").strip().lower()
        if not text:
            continue
        if "[bot]" in text:
            return True
        if text.startswith("github-actions") or text.startswith("dependabot"):
            return True
    return False


def api_get(url, token):
    headers = {
        "User-Agent": "updates-sync",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def list_repos_online(token):
    """All repos of the owner except forks, sorted by name."""
    repos = []
    page = 1
    while True:
        batch = api_get(f"{API}/users/{OWNER}/repos?per_page={PER_PAGE}&page={page}", token)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < PER_PAGE:
            break
        page += 1
    found = []
    for item in repos:
        if item.get("fork") or item.get("archived"):
            continue
        found.append((item["name"], item.get("default_branch") or "main"))
    return sorted(found, key=lambda pair: pair[0].lower())


def commits_online(name, branch, token):
    """Every commit on the default branch of one repo, newest first."""
    commits = []
    page = 1
    query_branch = urllib.parse.quote(branch, safe="")
    while True:
        url = (
            f"{API}/repos/{OWNER}/{urllib.parse.quote(name)}/commits"
            f"?per_page={PER_PAGE}&sha={query_branch}&page={page}"
        )
        try:
            batch = api_get(url, token)
        except urllib.error.HTTPError as error:
            if error.code == 409:
                return []
            raise
        if not batch:
            break
        for item in batch:
            info = item.get("commit") or {}
            message = (info.get("message") or "").strip()
            author = info.get("author") or {}
            committer = info.get("committer") or {}
            commits.append({
                "repo": name,
                "sha": item.get("sha") or "",
                "subject": message.splitlines()[0].strip() if message else "(no commit message)",
                "when": committer.get("date") or author.get("date") or "",
                "names": [
                    (item.get("author") or {}).get("login"),
                    (item.get("committer") or {}).get("login"),
                    author.get("name"), author.get("email"),
                    committer.get("name"), committer.get("email"),
                ],
                "merge": len(item.get("parents") or []) > 1,
            })
        if len(batch) < PER_PAGE:
            break
        page += 1
    return commits


def git_output(path, args):
    command = ["git", "-c", "safe.directory=*", "-C", path] + args
    result = subprocess.run(command, capture_output=True, text=True)
    return result.returncode, result.stdout


def git_repo_name(path, fallback):
    code, out = git_output(path, ["remote", "get-url", "origin"])
    if code == 0 and out.strip():
        url = out.strip()
        name = url.rstrip("/").split("/")[-1]
        if name.endswith(".git"):
            name = name[:-4]
        if name:
            return name
    return fallback


def local_ref(path):
    for ref in ("main", "origin/main", "upstream/main", "HEAD"):
        code, _ = git_output(path, ["rev-parse", "--verify", "--quiet", ref + "^{commit}"])
        if code == 0:
            return ref
    return None


def repos_local(root):
    """Local checkouts: Link-in-bio at the tree root, the other repos under repos/."""
    root = os.path.abspath(root)
    found = {}
    if os.path.isdir(os.path.join(root, ".git")):
        found.setdefault(git_repo_name(root, "Link-in-bio"), root)
    shared = os.path.join(root, "repos")
    if os.path.isdir(shared):
        for entry in sorted(os.listdir(shared)):
            path = os.path.join(shared, entry)
            if not os.path.isdir(path) or not os.path.exists(os.path.join(path, ".git")):
                continue
            found.setdefault(git_repo_name(path, entry), path)
    result = []
    for name in sorted(found, key=str.lower):
        ref = local_ref(found[name])
        if ref:
            result.append((name, found[name], ref))
    return result


def commits_local(name, path, ref):
    """Every commit on one local branch, newest first."""
    code, out = git_output(
        path,
        ["log", ref, "--format=%H%x1f%s%x1f%cI%x1f%an%x1f%ae%x1f%cn%x1f%ce%x1f%P%x1e"],
    )
    if code != 0:
        return []
    commits = []
    for record in out.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        parts = record.split("\x1f")
        if len(parts) < 8:
            continue
        sha, subject, when, an, ae, cn, ce, parents = parts[:8]
        commits.append({
            "repo": name,
            "sha": sha,
            "subject": subject.strip() or "(no commit message)",
            "when": when,
            "names": [an, ae, cn, ce],
            "merge": len(parents.split()) > 1,
        })
    return commits


def build_entries(commits):
    """Keep real commits, hide bots and merges, add ET fields and anchors."""
    kept = []
    hidden_bot = 0
    hidden_merge = 0
    for item in commits:
        if is_bot(item["names"]):
            hidden_bot += 1
            continue
        if item["merge"]:
            hidden_merge += 1
            continue
        try:
            when = to_et(item["when"])
        except ValueError:
            continue
        entry = dict(item)
        entry["et"] = when
        entry["day"] = when.strftime("%Y-%m-%d")
        entry["time"] = when.strftime("%H:%M")
        entry["id"] = f"{entry['day']}-{when.strftime('%H%M')}-{slug(entry['repo'])}-{entry['sha'][:7]}"
        kept.append(entry)
    kept.sort(key=lambda entry: (-entry["et"].timestamp(), entry["repo"].lower(), entry["sha"]))
    return kept, hidden_bot, hidden_merge


def commit_url(entry):
    return f"https://github.com/{OWNER}/{entry['repo']}/commit/{entry['sha']}"


def render_entries(entries):
    """Page HTML: a section per day, a block per minute, one list item per commit."""
    by_day = {}
    for entry in entries:
        by_day.setdefault(entry["day"], {}).setdefault(entry["time"], []).append(entry)
    sections = []
    for day in sorted(by_day, reverse=True):
        lines = [
            f'  <section class="mt-26px mx-0 mb-0 pt-14px px-0 pb-0 border-t-1px-solid-var-line" aria-labelledby="d-{day}">',
            f'    <h2 class="mt-0 mx-0 mb-8px text-clamp-18px-3-4vw-22px leading-1-2" id="d-{day}">{long_date(day)}</h2>',
        ]
        for minute in sorted(by_day[day], reverse=True):
            block_id = f"{day}-{minute.replace(':', '')}"
            lines.append(f'    <div class="mt-14px mx-0 mb-0" id="{block_id}">')
            lines.append(f'      <h3 class="mt-0 mx-0 mb-4px text-text-secondary text-max-12px-calc-11-4px-0-14vw weight-700 tracking-0-06em uppercase">{minute} ET</h3>')
            lines.append('      <ul class="m-0 pl-1-2em">')
            for entry in by_day[day][minute]:
                lines.append(
                    f'      <li class="m-0 mb-6px" id="{entry["id"]}"><strong>{esc(entry["repo"])}</strong>: {esc(entry["subject"])}</li>'
                )
            lines.append("      </ul>")
            lines.append("    </div>")
        lines.append("  </section>")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def render_feed(entries):
    latest = entries[:FEED_LIMIT]
    if not latest:
        raise SystemExit("No commits to put in the feed")
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">',
        "  <channel>",
        "    <title>jao.life updates</title>",
        "    <link>https://updates.jao.life/</link>",
        "    <description>What changed on jao.life and its sites, newest first.</description>",
        "    <language>en</language>",
        f"    <lastBuildDate>{esc_xml(rss_date(latest[0]['et']))}</lastBuildDate>",
    ]
    for entry in latest:
        anchor = f"https://updates.jao.life/#{entry['id']}"
        lines.extend([
            "    <item>",
            f"      <title>{esc_xml(entry['repo'] + ': ' + entry['subject'])}</title>",
            f"      <link>{esc_xml(anchor)}</link>",
            f'      <guid isPermaLink="true">{esc_xml(anchor)}</guid>',
            f"      <pubDate>{esc_xml(rss_date(entry['et']))}</pubDate>",
            f"      <description>{esc_xml('• [' + entry['repo'] + '] ' + entry['subject'] + ' — ' + commit_url(entry))}</description>",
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
    ap.add_argument("--local-root", help="Read git history from a local checkout tree")
    ap.add_argument("--online", action="store_true", help="Read git history from GitHub")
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

    with open(index_path, encoding="utf-8") as f:
        page = f.read()
    with open(feed_path, encoding="utf-8") as f:
        feed_before = f.read()
    with open(sw_path, encoding="utf-8") as f:
        sw_before = f.read()
    with open(readme_path, encoding="utf-8") as f:
        readme_before = f.read()

    all_commits = []
    if args.online:
        for name, branch in list_repos_online(args.token):
            commits = commits_online(name, branch, args.token)
            all_commits.extend(commits)
            print(f"{name}: {len(commits)} commits")
    else:
        for name, path, ref in repos_local(args.local_root):
            commits = commits_local(name, path, ref)
            all_commits.extend(commits)
            print(f"{name}: {len(commits)} commits")

    entries, hidden_bot, hidden_merge = build_entries(all_commits)
    if not entries:
        raise SystemExit("No commits to show")
    print(f"{len(entries)} entries, {hidden_bot} bot commits hidden, {hidden_merge} merge commits hidden")

    entries_html = render_entries(entries)
    start_marker = '  <section class="mt-26px mx-0 mb-0 pt-14px px-0 pb-0 border-t-1px-solid-var-line"'
    footer_marker = '\n\n    <footer class="w-full max-w-100pct mt-calc-14px-0-5vw mx-auto pt-10px px-0 pb-14px border-t-hairline text-secondary-soft text-max-12px-calc-11-4px-0-14vw leading-1-5 text-center print:display-none"'
    start = page.find(start_marker)
    end = page.find(footer_marker, start)
    if start == -1 or end == -1:
        raise SystemExit("Could not find the entries or footer in index.html")
    page_before = page
    page = page[:start] + entries_html + page[end:]
    page = re.sub(
        r"Updated [A-Z][a-z]+ \d{1,2}, \d{4}\.",
        f"Updated {long_date(entries[0]['day'])}.",
        page,
        count=1,
    )

    feed_text = render_feed(entries)
    changed = page != page_before or feed_text != feed_before
    if not changed:
        print("No new commits to show.")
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
    print(f"Cache is now {cache}")


if __name__ == "__main__":
    main()
