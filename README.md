# updates.jao.life

What changed on jao.life and its sites, newest first, at [updates.jao.life](https://updates.jao.life).

## What this is

The site is plain static files: `index.html` (the updates page), `feed.xml` (the RSS 2.0 feed), `sw.js`, `manifest.webmanifest` and `404.html`. Its styles come from the shared stylesheet at [css.jao.life](https://css.jao.life), with the updates page rules (`.updates-page`) in `kernel.css`. There is no framework and no `package.json`.

The page lists one entry per commit from every repo of the owner, newest first, grouped by date and minute (Eastern Time). Each entry shows the repo name in bold and the commit subject, with an anchor such as `#2026-12-25-2103-storyline-ca72749`. The RSS feed lists the newest 75 commits, newest first; each item has the repo name and subject as its title and links to its entry anchor.

## Automatic sync

`scripts/build_updates.py` reads the commit history of every repo of the owner through the GitHub API: `Link-in-bio`, `Tip`, `banner`, `calc`, `check`, `css`, `js`, `media`, `midnight`, `privacy`, `resume`, `review`, `storyline`, `updates` and `video`. Forks and archived repos are left out. Every commit on the default branch is one entry: the repo name and the first line of the commit message. The commit time in Eastern Time sets the day and the minute block.

Bot commits and merge commits are hidden. A bot is an author or committer whose login, name or email holds `[bot]`, or starts with `github-actions` or `dependabot`. So the workflow's own sync commit does not show on the page. A merge commit has more than one parent.

The script rebuilds the entries in `index.html` in full each run, writes `feed.xml` with the newest 75 entries, sets the footer Updated date to the day of the newest entry and, when the page or feed changes, bumps the cache name in `sw.js` and this README. It does not read `CHANGELOG.md` files any more.

The workflow `.github/workflows/sync-updates.yml` runs the script and commits the built files when they change. It runs every 15 minutes, on a repository dispatch event named `changelog-updated`, on a push to `scripts/**`, `CHANGELOG.md` or the workflow, and by hand. Child repos still carry `.github/workflows/signal-updates.yml`, which sends the dispatch when their `CHANGELOG.md` changes; a new commit shows on the next 15-minute run without it.

Read local git checkouts with `python3 scripts/build_updates.py --local-root /path/to/checkout`. The tree root is the `Link-in-bio` checkout, and the other repos live under `repos/`. Use `--online` to read the commits from GitHub, as the workflow does.

## Privacy and offline use

The page sets no cookies, has no analytics and runs no trackers. The only saved value is the theme choice in this browser's local storage, under `jao-theme`. The footer has an About this site note, the updated date, links to `jao.life`, the RSS feed and the privacy policy, and the Auto, Light and Dark theme switch from the shared helper script at `js.jao.life/site.js?v=1`. A service worker keeps the page, the RSS feed, the shared stylesheet and the shared helper script for offline use in the cache `updates-page-v42`. The sync script bumps that name when the page or feed changes.

The tab icon, app icons and share card are in the `media` repo, served at `media.jao.life`, at `jao/favicon.svg`, `jao/favicon.ico`, `jao/icon-192.png`, `jao/icon-512.png`, `jao/apple-touch-icon.png` and `jao/og.png`. The SVG tab icon follows the light or dark setting of the device; the app icons stay black on white.

## Screen sizes

The page is one centred column. Text stays at 12 px or larger, links are at least 44 px tall, and the page has no sideways scroll on phones.

## Files

- `index.html` — the updates page, built by the sync script.
- `feed.xml` — the RSS feed, built by the sync script. It keeps the newest 75 commits, newest first.
- `sw.js` — keeps the page, the feed and the shared files for offline use. The cache is named `updates-page-v42`; the sync script bumps that name when the content changes.
- `scripts/build_updates.py` — builds the page entries, feed, footer date and cache name from the commit history of the repos.
- `.github/workflows/sync-updates.yml` — runs the sync on a dispatch, a push, a schedule and by hand, then commits the built files.
- `templates/signal-updates.yml` — a copy of the child repo workflow that each child repo carries as `.github/workflows/signal-updates.yml`. The sync does not need it; its dispatch still starts a run.
- `manifest.webmanifest` — the name, colours and app icons used when the site is added to a phone home screen.
- `404.html` — the shared not-found page.
- `CNAME` — the subdomain name for GitHub Pages.
