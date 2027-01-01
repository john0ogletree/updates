#!/usr/bin/env python3
"""Check that every single-image repo still serves its picture.

Each picture lives in its own single-file repo at
`https://john0ogletree.github.io/<repo>/<file>`. If a repo is renamed,
deleted, or made private, the share cards, install screenshots, and the
Pictures gallery break without any other sign.

This script asks each picture address for its headers and checks that the
answer is 200 with an image content type and a non-empty body. It tries a
second time when the first try fails, so one network blip does not fail the
run. It exits with 1 when any picture does not answer, so the sync workflow
turns red.
"""

import sys
import time
import urllib.error
import urllib.request

OWNER = "john0ogletree"
BASE = f"https://{OWNER}.github.io/"
TRIES = 2
PAUSE_SECONDS = 2

# One (repo, file) pair per picture. Keep this in step with the README list.
PICTURES = [
    ("2048-og", "og.png"),
    ("2048-screenshot-phone", "screenshot-phone.png"),
    ("2048-screenshot-wide", "screenshot-wide.png"),
    ("calc-og", "og.png"),
    ("calc-screenshot-phone", "screenshot-phone.png"),
    ("calc-screenshot-wide", "screenshot-wide.png"),
    ("check-og", "og.png"),
    ("check-screenshot-phone", "screenshot-phone.png"),
    ("check-screenshot-wide", "screenshot-wide.png"),
    ("jao-og", "og.png"),
    ("jao-phones", "phones.png"),
    ("jao-phones-android", "phones-android.png"),
    ("jao-screenshot-phone", "screenshot-phone.png"),
    ("jao-screenshot-wide", "screenshot-wide.png"),
    ("markdown-og", "og.png"),
    ("markdown-screenshot-phone", "screenshot-phone.png"),
    ("markdown-screenshot-wide", "screenshot-wide.png"),
    ("midnight-og", "og.png"),
    ("midnight-screenshot-phone", "screenshot-phone.png"),
    ("midnight-screenshot-wide", "screenshot-wide.png"),
    ("minesweeper-og", "og.png"),
    ("minesweeper-screenshot-phone", "screenshot-phone.png"),
    ("minesweeper-screenshot-wide", "screenshot-wide.png"),
    ("snake-og", "og.png"),
    ("snake-screenshot-phone", "screenshot-phone.png"),
    ("snake-screenshot-wide", "screenshot-wide.png"),
    ("og", "og.png"),
    ("privacy-og", "og.png"),
    ("privacy-screenshot-phone", "screenshot-phone.png"),
    ("privacy-screenshot-wide", "screenshot-wide.png"),
    ("resume-og", "og.png"),
    ("resume-phones", "phones.png"),
    ("resume-phones-android", "phones-android.png"),
    ("resume-print-a4", "print-a4.png"),
    ("resume-print-head", "print-head.png"),
    ("resume-screenshot-phone", "screenshot-phone.png"),
    ("resume-screenshot-wide", "screenshot-wide.png"),
    ("review-avengers-doomsday", "avengers-doomsday.jpg"),
    ("review-frasier", "frasier.jpg"),
    ("review-og", "og.png"),
    ("screenshot-phone", "screenshot-phone.png"),
    ("screenshot-wide", "screenshot-wide.png"),
    ("storyline-og", "og.png"),
    ("storyline-screenshot-phone", "screenshot-phone.png"),
    ("storyline-screenshot-wide", "screenshot-wide.png"),
    ("tip-og", "og-v2.png"),
    ("video-og", "og.png"),
]


def check(url):
    """Return (ok, note) for one picture address."""
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "picture-check"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status = response.status
            kind = (response.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            length = int(response.headers.get("Content-Length") or 0)
    except urllib.error.HTTPError as error:
        return False, f"HTTP {error.code}"
    except Exception as error:
        return False, str(error)
    if status != 200:
        return False, f"HTTP {status}"
    if not kind.startswith("image/"):
        return False, f"not an image ({kind or 'no type'})"
    if length <= 0:
        return False, "empty file"
    return True, f"{kind}, {length} bytes"


def main():
    failures = []
    for repo, name in PICTURES:
        url = f"{BASE}{repo}/{name}"
        ok, note = check(url)
        tries = 1
        while not ok and tries < TRIES:
            time.sleep(PAUSE_SECONDS)
            tries += 1
            ok, note = check(url)
        if ok:
            print(f"OK   {repo}/{name} ({note})")
        else:
            print(f"FAIL {repo}/{name} ({note})")
            failures.append(url)

    print(f"{len(PICTURES) - len(failures)} of {len(PICTURES)} pictures answer.")
    if failures:
        print("Broken picture links:")
        for url in failures:
            print(f"  {url}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
