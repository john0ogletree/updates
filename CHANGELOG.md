# Changelog

Notable changes to updates.jao.life. Dates and times are Eastern Time (Augusta, Georgia), newest first.

## 2027-01-01

### 17:30 ET

- Add the shared search box from `search.embed.js`; it filters the change entries. Bump the saved copy to `updates-page-v78`.

### 16:05 ET

- Add the new `markdown` repo and the `markdown-og`, `markdown-screenshot-phone` and `markdown-screenshot-wide` picture repos to the README and the picture check, now 47 pictures.

## 2026-12-31

### 22:20 ET

- Add the new `2048` repo and the `2048-og`, `2048-screenshot-phone` and `2048-screenshot-wide` picture repos to the README and the picture check, now 44 pictures.

### 18:25 ET

- Add the new `snake` repo and the `snake-og`, `snake-screenshot-phone` and `snake-screenshot-wide` picture repos to the README and the picture check, now 41 pictures.

### 15:50 ET

- Add the `minesweeper-screenshot-phone` and `minesweeper-screenshot-wide` picture repos to the README and the picture check, now 38 pictures.

### 15:46 ET

- Add the new `minesweeper` repo and the `minesweeper-og` picture repo to the README, and add the Minesweeper share card to `scripts/check_pictures.py`, now 36 pictures.

### 15:17 ET

- Make the Updates page fill the screen width by dropping the 720 px width cap in `updates.css`, update the README, and bump the cache to `updates-page-v67`.

### 14:17 ET

- Add `scripts/check_pictures.py` and a workflow step that checks the 35 single-image picture addresses on each sync run. The run fails if any picture does not answer with 200 and an image type. Update the README.

## 2026-12-30

### 16:31 ET

- Point the page share card at the `jao-og` repo, list the single-image repos in README, and bump the page cache to `updates-page-v65`.

### 16:05 ET

- Remove map from the README repo list.

### 14:38 ET

- Update the remaining jao.life titles, labels, and description text to use the GitHub Pages addresses, and bump the saved copy to `updates-page-v63`.

### 13:51 ET

- Move the updates page and feed to `https://john0ogletree.github.io/updates/`, update the generator addresses, remove the custom domain and CNAME file, and bump the saved copy to `updates-page-v62`.

### 12:47 ET

- Load icons from `icon.jao.life`, allow `icon.jao.life` in the content security policy image list, and bump the saved copy to `updates-page-v59`.
### 12:18 ET

- Bump the saved copy to `updates-page-v57` so the page picks up the semantic style sheets.

### 10:01 ET

- Load the page style sheet `updates.css` from `css.jao.life` after `kernel.css`, keep it in the service worker, and bump the saved copy to `updates-page-v56`.

### 09:03 ET

- Restore the regular updates page, builder script and cache name used with the regular style sheet, so the next sync builds the utility-free markup.

## 2026-12-29

### 18:06 ET

- Convert the page from defined component classes to utility classes. The page shell, headings, lead, links, entries, blocks and lists now use utilities; the work-in-progress notice and footer use the shared utility lists. Move the entry and footer templates in `scripts/build_updates.py` to the same utility classes. Bump the cache to `updates-page-v53`, load `site.js?v=2` and update the README.

## 2026-12-27

### 09:12 ET

- Add a work in progress notice under the header links and a line in the footer. The notice uses the `.site-wip` rule in `kernel.css`. Bump the cache to `updates-page-v47` and update the README.

## 2026-12-25

### 21:32 ET

- Build updates.jao.life from the commit history of all repos. Each commit on the default branch of every repo of the owner becomes one entry with the repo name and the first line of the commit message, grouped by date and minute in Eastern Time, newest first, with an anchor such as `#2026-12-25-2103-storyline-ca72749`. Bot commits and merge commits are hidden, so the sync's own commit does not show. The page is rebuilt in full on each run, the feed lists the newest 75 commits, the footer date follows the newest commit and the cache bumps when the page or feed changes.
- Rewrite `scripts/build_updates.py` to read commits through the GitHub API (`--online`) or local git checkouts (`--local-root`). Remove `scripts/legacy-blocks.json`. Update the sync workflow name, step name and commit message, the README, and bump the cache to `updates-page-v41`.

### 21:21 ET

- Make an unreadable heading end the block in `parse_changelog`, so bullets under a heading the sync cannot read (such as the old `### 04:44–05:05 ET` ranges) do not fall into the block above. Remove the three bullets that this placed under the `2026-12-10-2231` block on the page. Bump the cache to `updates-page-v40` and update the README.

### 21:09 ET

- Skip a source repo with no `CHANGELOG.md`: `fetch_changelog` returns `None` on a 404, and the sync prints a warning and continues with the other repos, so one missing changelog cannot stop the updates sync. Other HTTP errors still fail the run. Update the script docstring and the README.

## 2026-12-24

### 21:10 ET

- Label each entry in a shared time block with its source repo. The page shows the repo name in bold before the entry, and `feed.xml` shows it in square brackets. Entries that match an existing block from the source changelogs get their repo label too. Update the README.

### 21:00 ET

- Merge the entries from every source repo that shares a time id into one block on the updates page and in `feed.xml`, instead of keeping only the first repo's entry. An entry that matches one already in the block is not added twice. Update the script docstring, source list comment and README.

### 18:20 ET

- Load the shared helper script from `js.jao.life` as `https://js.jao.life/site.js?v=1`, allow `https://js.jao.life` in the content security policy, bump the cache name and update the README.

### 09:05 ET

- Rename the `frame` source repo to `storyline` in `scripts/build_updates.py` and the README. The sync reads the Storyline changelog in the same place in the source order.

### 08:56 ET

- Change the source repo workflow `.github/workflows/signal-updates.yml` in `templates/signal-updates.yml`: it now runs on every push to `main`. If a push changes a site file (any file except `.github/`, `README.md` and `CHANGELOG.md`), it fails unless `CHANGELOG.md` gets a new `### HH:MM ET` block. It sends the dispatch only when `CHANGELOG.md` changed. On a first push or a force push it prints a warning and skips the check.
- Update the same workflow in this repo and in the ten child repos with a changelog, and update the README.

### 06:46 ET

- Add `scripts/build_updates.py`: it builds the page blocks, `feed.xml`, the footer Updated date and the cache name from the source repo changelogs. It keeps existing page blocks, adds only new time blocks, and skips the old source blocks listed in `scripts/legacy-blocks.json`. `Link-in-bio` wins when two repos share a time id, and the `updates` repo changelog is not a source.
- Add `.github/workflows/sync-updates.yml`: it runs on a repository dispatch named `changelog-updated`, on a push to `CHANGELOG.md`, the script or the workflow, every 15 minutes, and by hand. It commits and pushes the built files when they change.
- Add `.github/workflows/signal-template.yml`, a copy of the signal workflow that the source repos carry. Each source repo sends a repository dispatch when its `CHANGELOG.md` changes on `main`, using the `UPDATES_DISPATCH_TOKEN` secret.
- Update the README and bump the page cache to `updates-page-v21`.

### 06:03 ET

- Add blocks `#2026-12-24-0552` and `#2026-12-24-0547` for the 500-character limit and the adaptive picture sizing on `frame.jao.life`.
- Add the two matching feed items, set `lastBuildDate` to 05:52 ET and drop the two oldest items to keep 75 items. Bump the page cache to `updates-page-v20`, and update the README.

### 05:43 ET

- Add block `#2026-12-24-0542` for the removal of every submodule link from `jao.life`.
- Add the matching feed item, set `lastBuildDate` to 05:42 ET and drop the oldest item to keep 75 items. Bump the page cache to `updates-page-v19`, and update the README.

### 05:38 ET

- Add blocks `#2026-12-24-0506`, `#2026-12-24-0458`, `#2026-12-24-0410`, `#2026-12-24-0355` and `#2026-12-24-0350` for the Link-in-bio submodule and pointer workflow entries from 03:50 through 05:06 ET, which were missing from the page and the feed.
- Add the five matching feed items and drop the five oldest items to keep 75 items. The newest item and `lastBuildDate` stay at 05:32 ET. Bump the page cache to `updates-page-v18`, and update the README.

### 05:32 ET

- Add block `#2026-12-24-0532` for the Picture control on frame.jao.life, with the frame cache at `frame-v27` and the Updated date at December 24, 2026.
- Set the feed's `lastBuildDate` to this block, add the new item and drop the oldest item to keep 75 items. Bump the page cache to `updates-page-v17`, and update the README.

### 00:48 ET

- Add block `#2026-12-24-0048` for the removal of the optional date field on review.jao.life, with the review cache at `review-page-v18`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v16`.

### 00:42 ET

- Add block `#2026-12-24-0042` for the one-slash review link fix on review.jao.life, with the review cache at `review-page-v17`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v15`.

### 00:29 ET

- Add block `#2026-12-24-0029` for the review link preview pages, the sitemap and robots.txt, the feed dates and the score format on review.jao.life, with the review cache at `review-page-v16`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v14`.

## 2026-12-23

### 22:25 ET

- Add block `#2026-12-23-2225` for the part scores on the Frasier and Avengers: Doomsday reviews on review.jao.life, with the review cache at `review-page-v15`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v13`.

### 21:45 ET

- Add block `#2026-12-23-2145` for the Best of heading fix on review.jao.life, with the review cache at `review-page-v14`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v12`.

### 21:40 ET

- Add block `#2026-12-23-2140` for the new review.jao.life features, with the review cache at `review-page-v13` and the new styles in `css.jao.life/kernel.css`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v11`.

### 21:25 ET

- Add block `#2026-12-23-2125` for the Listen to review button on review.jao.life, with the review cache at `review-page-v12`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v10`.

### 21:20 ET

- Add block `#2026-12-23-2120` for the review title row with the Share this review button on review.jao.life, with the review cache at `review-page-v11`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v9`.

### 21:15 ET

- Add block `#2026-12-23-2115` for the Share this review button moved to the top of each review article on review.jao.life, with the review cache at `review-page-v10`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v8`.

### 20:40 ET

- Add block `#2026-12-23-2040` for the Share this review button on review.jao.life, with the review cache at `review-page-v9`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v7`.

### 20:00 ET

- Add block `#2026-12-23-2000` for the Frasier review cover on media.jao.life and review.jao.life, with the review cache at `review-page-v8`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v6`.

### 19:55 ET

- Add block `#2026-12-23-1955` for the new Frasier review on review.jao.life, with the review cache at `review-page-v7`.
- Set the feed's `lastBuildDate` to this block and keep the newest 75 items. Bump the page cache to `updates-page-v5`.

## 2026-12-22

### 01:12 ET

- Move the Updates page and RSS feed from the jao.life repo (`updates/`) to this new `updates` repo at updates.jao.life. The page is at the root of the site and the feed is at `https://updates.jao.life/feed.xml`.
- Point the canonical link, the RSS link, the feed links and the footer at `https://updates.jao.life/`, and add block `#2026-12-22-0112` for the move.
- Add the web manifest (`manifest.webmanifest`), offline worker (`updates-page-v1`), 404 page and this README.
