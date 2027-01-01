# john0ogletree.github.io/updates

What changed on john0ogletree.github.io and its sites, newest first, at [john0ogletree.github.io/updates](https://john0ogletree.github.io/updates).

## In plain words

This page shows a list of changes to my sites.
Each saved change (called a commit) is one entry. Newest changes come first.
There is also an RSS feed.

## Words used here

- **Commit:** one saved change in a project folder.
- **Repository (repo):** a project folder on GitHub.
- **Default branch:** the main line of saved changes in a repo.
- **RSS feed:** a simple file that news readers can follow to get new entries.
- **GitHub API:** a way for programs to ask GitHub for data.
- **Workflow:** an automated job that runs on GitHub.
- **Bot:** a computer account that does jobs on its own. **Merge commit:** a saved change that joins two lines of work.
- **Web manifest:** a small setup file. It gives a site a name, colours, and icons, and lets a visitor add the site to a phone home screen.
- **Service worker:** a small helper that saves copies of a page and its files in the browser for offline use.
- **Tab icon:** the small picture in a browser tab. **Home-screen icons:** the pictures on a phone's main screen. **Share card:** the picture shown when a link is shared.
- **Local storage (`localStorage`):** a small storage box inside the browser. It keeps data on this device only, not on a server.
- **Cookie:** a small file a website can ask your browser to store so it can remember you later. **Analytics:** tools that count visitors. **Tracking:** tools that follow what you do across sites.
- **Pixel (px):** a tiny dot on a screen.
- **Framework:** a large ready-made code library. **`package.json`:** a file that lists code tools.

## What the page shows

The page lists one entry per commit from every repo of the owner, newest first, grouped by date and minute in Eastern Time.
Each entry shows the repo name in bold and the commit subject. It also has a link that points straight to that entry, such as `#2026-12-25-2103-storyline-ca72749`.
The RSS feed lists the newest 75 commits, newest first. Each item has the repo name and subject as its title and links to its entry anchor.

## How the page updates itself

`scripts/build_updates.py` reads the commit history of every repo of the owner through GitHub's data service (the GitHub API).
The repos are: `Link-in-bio`, `2048`, `Tip`, `banner`, `calc`, `check`, `css`, `js`, `markdown`, `media`, `midnight`, `minesweeper`, `privacy`, `resume`, `review`, `search`, `snake`, `storyline`, `updates`, `video`, and `icon`.
The single-image repos are: `2048-og`, `2048-screenshot-phone`, `2048-screenshot-wide`, `calc-og`, `calc-screenshot-phone`, `calc-screenshot-wide`, `check-og`, `check-screenshot-phone`, `check-screenshot-wide`, `jao-og`, `jao-phones`, `jao-phones-android`, `jao-screenshot-phone`, `jao-screenshot-wide`, `markdown-og`, `markdown-screenshot-phone`, `markdown-screenshot-wide`, `midnight-og`, `midnight-screenshot-phone`, `midnight-screenshot-wide`, `minesweeper-og`, `minesweeper-screenshot-phone`, `minesweeper-screenshot-wide`, `snake-og`, `snake-screenshot-phone`, `snake-screenshot-wide`, `og`, `privacy-og`, `privacy-screenshot-phone`, `privacy-screenshot-wide`, `resume-og`, `resume-phones`, `resume-phones-android`, `resume-print-a4`, `resume-print-head`, `resume-screenshot-phone`, `resume-screenshot-wide`, `review-avengers-doomsday`, `review-frasier`, `review-og`, `screenshot-phone`, `screenshot-wide`, `storyline-og`, `storyline-screenshot-phone`, `storyline-screenshot-wide`, `tip-og`, `video-og`.
Copies of a project (forks) and read-only projects (archived repos) are left out.
Every commit on the default branch is one entry: the repo name and the first line of the commit message. The commit time in Eastern Time sets the day and the minute block.

Bot commits and merge commits are hidden.
A bot is a computer account. The page hides a commit if its author or committer is a bot: the login, name, or email holds `[bot]`, or starts with `github-actions` or `dependabot`. So the workflow's own update commit does not show on the page.
A merge commit joins two lines of work. It has more than one earlier commit (called a parent).

The script rebuilds the entries in `index.html` in full each run. It writes `feed.xml` with the newest 75 entries, sets the footer Updated date to the day of the newest entry, and, when the page or feed changes, gives the saved copy in `sw.js` a new name and updates this README.
It does not read the `CHANGELOG.md` files (the hand-written lists of changes) any more.

The workflow `.github/workflows/sync-updates.yml` runs the script and commits the built files when they change. Then it runs `scripts/check_pictures.py`, which asks each of the 47 single-image repos for its picture and fails the run if any picture does not answer with 200 and an image type. The check tries twice before it fails.
It runs every 15 minutes, when GitHub receives a special request called `changelog-updated`, when changes are pushed (uploaded) to `scripts/**`, `CHANGELOG.md`, or the workflow, and by hand.
No child repo has a workflow or a private password (secret) for the update. A new commit shows on the next 15-minute run.

To read saved changes from folders on your computer, run `python3 scripts/build_updates.py --local-root /path/to/checkout`. The top folder is the `Link-in-bio` folder, and the other repos live under `repos/`.
Use `--online` to read the commits from GitHub, as the update job does.

## Privacy and offline use

The page sets no cookies, has no analytics, and runs no trackers.
The only saved choice is the theme, kept in this browser only, in local storage under `jao-theme`.

The page shows a work-in-progress notice under the links and above the entries. It also shows a line in the footer.
The footer has an About this site note, the updated date, links to `john0ogletree.github.io/Link-in-bio`, the RSS feed, and the privacy policy, and the **Auto / Light / Dark** theme switch from `john0ogletree.github.io/js/site.js?v=1`.
The page also loads the shared search box script `search.embed.js` from `john0ogletree.github.io/search`; the search box filters the change entries as you type.
A service worker keeps the page, the RSS feed, the shared style sheets, and the shared helper script for offline use in the saved copy `updates-page-v80`. The update script changes that name when the page or feed changes.

The tab icon and home-screen icons are in the `icon` repo at `john0ogletree.github.io/icon/jao/`. The share card is in the `jao-og` repo at `john0ogletree.github.io/jao-og/og.png`.
The tab icon follows the light or dark setting of the device. The home-screen icons stay black on white.

## Screen sizes

The page fills the screen at every width and has no column cap. Text stays at 12 px or larger, links are at least 44 px tall, and the page has no sideways scroll on phones.

## Files

- `index.html` — the updates page, built by the sync script.
- `feed.xml` — the RSS feed, built by the sync script. It keeps the newest 75 commits, newest first.
- `sw.js` — keeps the page, the feed, and the shared files for offline use. The saved copy is named `updates-page-v80`. The update script changes that name when the content changes.
- `scripts/build_updates.py` — builds the page entries, feed, footer date, and saved copy name from the commit history of the repos.
- `scripts/check_pictures.py` — checks that each of the 47 single-image picture addresses answers with 200 and an image type.
- `.github/workflows/sync-updates.yml` — runs the sync on a dispatch, a push, a schedule, and by hand. Then it commits the built files.
- `manifest.webmanifest` — the web manifest. It gives the site its name, colours, and icons for the home screen.
- `404.html` — the shared not-found page.

The site has no framework and no `package.json`.
