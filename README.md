# updates.jao.life

What changed on jao.life and its sites, newest first, at [updates.jao.life](https://updates.jao.life).

## What this is

The site is plain static files: `index.html` (the updates page), `feed.xml` (the RSS 2.0 feed), `sw.js`, `manifest.webmanifest` and `404.html`. Its styles come from the shared stylesheet at [css.jao.life](https://css.jao.life), with the updates page rules (`.updates-page`) in `kernel.css`. There is no build step, no framework and no `package.json`.

The page lists every day and time block from the root `CHANGELOG.md` of the `jao.life` repo, newest first, with an anchor such as `#2026-12-22-0112`. The RSS feed lists the newest 75 blocks, newest first, and each item links to its block anchor. When the root changelog changes, update this page and the feed in the same change. Old links at `jao.life/updates/` and `jao.life/updates/feed.xml` redirect here from the jao.life repo.

## Privacy and offline use

The page sets no cookies, has no analytics and runs no trackers. The only saved value is the theme choice in this browser's local storage, under `jao-theme`. The footer has an About this site note, the updated date, links to `jao.life`, the RSS feed and the privacy policy, and the Auto, Light and Dark theme switch from the shared helper script at `css.jao.life/site.js`. A service worker keeps the page, the RSS feed, the shared stylesheet and the shared helper script for offline use in the cache `updates-page-v2`. Change the cache name when a change must not stay in an old copy.

The tab icon, app icons and share card are in the `media` repo, served at `media.jao.life`, at `jao/favicon.svg`, `jao/favicon.ico`, `jao/icon-192.png`, `jao/icon-512.png`, `jao/apple-touch-icon.png` and `jao/og.png`. The SVG tab icon follows the light or dark setting of the device; the app icons stay black on white.

## Screen sizes

The page is one centred column. Text stays at 12 px or larger, links are at least 44 px tall, and the page has no sideways scroll on phones.

## Files

- `index.html` — the updates page. Add new day and time blocks here from the root changelog.
- `feed.xml` — the RSS feed. Keep the newest 75 blocks, newest first.
- `sw.js` — keeps the page, the feed and the shared files for offline use. The cache is named `updates-page-v2`; change that name when a change must not stay in an old copy.
- `manifest.webmanifest` — the name, colours and app icons used when the site is added to a phone home screen.
- `404.html` — the shared not-found page.
- `CNAME` — the subdomain name for GitHub Pages.
