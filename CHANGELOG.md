# Changelog

Notable changes to updates.jao.life. Dates and times are Eastern Time (Augusta, Georgia), newest first.

## 2026-12-22

### 01:30 ET

- Add redirect stubs at `jao.life/updates/` and `jao.life/updates/feed.xml` in the jao.life repo, so old bookmarks and RSS readers reach updates.jao.life: the page uses an instant meta refresh, and the old feed path serves an RSS XML redirect to `https://updates.jao.life/feed.xml`.
- Add block `#2026-12-22-0130` for the redirects, bump the cache to `updates-page-v2`, and note the redirects in the README.

### 01:12 ET

- Move the Updates page and RSS feed from the jao.life repo (`updates/`) to this new `updates` repo at updates.jao.life. The page is at the root of the site and the feed is at `https://updates.jao.life/feed.xml`.
- Point the canonical link, the RSS link, the feed links and the footer at `https://updates.jao.life/`, and add block `#2026-12-22-0112` for the move.
- Add the web manifest (`manifest.webmanifest`), offline worker (`updates-page-v1`), 404 page and this README.
