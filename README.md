# updates.jao.life

What changed on jao.life and its sites, newest first, at [updates.jao.life](https://updates.jao.life).

## What this is

The site is plain static files: `index.html` (the updates page), `feed.xml` (the RSS 2.0 feed), `sw.js`, `manifest.webmanifest` and `404.html`. Its styles come from the shared stylesheet at [css.jao.life](https://css.jao.life), with the updates page rules (`.updates-page`) in `kernel.css`. There is no framework and no `package.json`.

The page lists every day and time block from the source repo `CHANGELOG.md` files, newest first, with an anchor such as `#2026-12-22-0112`. The RSS feed lists the newest 75 blocks, newest first, and each item links to its block anchor.

## Automatic sync

`scripts/build_updates.py` builds the page blocks, the feed, the footer Updated date and the cache name from the source changelogs. It keeps the blocks that are already on the page, merges the entries from every source repo that shares a time id into one block, adds only new time blocks, and leaves alone the old source blocks listed in `scripts/legacy-blocks.json`. An entry that matches one already in the block is not added twice. A block that has entries from more than one repo labels each entry with its repo name: in bold on the page and in square brackets in the feed. A source repo with no `CHANGELOG.md` is skipped with a warning, so the sync still adds the other repos' blocks. A heading it cannot read (not `### HH:MM ET`) ends the block, so the bullets under that heading do not fall into the block above. The source list also sets the order of the entries:

`Link-in-bio`, `storyline`, `css`, `review`, `calc`, `check`, `midnight`, `privacy`, `resume`, `banner`, `video`.

The `updates` repo changelog is not a source for the page. Each source changelog must use the format `## YYYY-MM-DD`, then `### HH:MM ET`, then `- ` bullets. `media` and `Tip` have no changelog, so they are not sources.

The workflow `.github/workflows/sync-updates.yml` runs the script and commits the built files when they change. It runs on a repository dispatch event named `changelog-updated`, on a push to `CHANGELOG.md`, the script or the workflow, every 15 minutes, and by hand. Each source repo has `.github/workflows/signal-updates.yml`. It runs on every push to `main`. When `CHANGELOG.md` changes, it sends the dispatch. For the instant signal, add a secret named `UPDATES_DISPATCH_TOKEN` to each source repo: a GitHub token with write access to `john0ogletree/updates`. If the secret is missing, the signal workflow prints a warning and the 15-minute schedule still runs the sync.

The same workflow checks each push to `main`. If the push changes a site file, the check fails unless `CHANGELOG.md` also gets a new time block (`### HH:MM ET`). Site files are every changed file except `.github/`, `README.md` and `CHANGELOG.md`. If the workflow cannot find the previous commit (first push or force push), it prints a warning and skips the check. A failed check stops the dispatch, so add the changelog entry and push again.

Read a changelog locally with `python3 scripts/build_updates.py --local-root /path/to/checkout`. Use `--online` to read the changelogs from GitHub, as the workflow does.

## Privacy and offline use

The page sets no cookies, has no analytics and runs no trackers. The only saved value is the theme choice in this browser's local storage, under `jao-theme`. The footer has an About this site note, the updated date, links to `jao.life`, the RSS feed and the privacy policy, and the Auto, Light and Dark theme switch from the shared helper script at `js.jao.life/site.js?v=1`. A service worker keeps the page, the RSS feed, the shared stylesheet and the shared helper script for offline use in the cache `updates-page-v40`. The sync script bumps that name when the page or feed changes.

The tab icon, app icons and share card are in the `media` repo, served at `media.jao.life`, at `jao/favicon.svg`, `jao/favicon.ico`, `jao/icon-192.png`, `jao/icon-512.png`, `jao/apple-touch-icon.png` and `jao/og.png`. The SVG tab icon follows the light or dark setting of the device; the app icons stay black on white.

## Screen sizes

The page is one centred column. Text stays at 12 px or larger, links are at least 44 px tall, and the page has no sideways scroll on phones.

## Files

- `index.html` — the updates page, built by the sync script.
- `feed.xml` — the RSS feed, built by the sync script. It keeps the newest 75 blocks, newest first.
- `sw.js` — keeps the page, the feed and the shared files for offline use. The cache is named `updates-page-v40`; the sync script bumps that name when the content changes.
- `scripts/build_updates.py` — builds the page blocks, feed, footer date and cache name from the source changelogs.
- `scripts/legacy-blocks.json` — old source blocks that stay off the page.
- `.github/workflows/sync-updates.yml` — runs the sync on a dispatch, a push, a schedule and by hand, then commits the built files.
- `templates/signal-updates.yml` — a copy of the source repo workflow that each source repo carries as `.github/workflows/signal-updates.yml`. The workflow sends the dispatch when `CHANGELOG.md` changes and fails a push that changes site files without a new changelog entry.
- `manifest.webmanifest` — the name, colours and app icons used when the site is added to a phone home screen.
- `404.html` — the shared not-found page.
- `CNAME` — the subdomain name for GitHub Pages.
