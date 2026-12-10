#!/usr/bin/env python3
"""Polite scraper skeleton: copy, then adapt parse() and the URL source.

What it already does (so you do not have to remember to):
  - checks robots.txt before every fetch
  - waits a random delay between requests
  - retries with exponential backoff, honors Retry-After on 429
  - detects challenge/block pages even when the status is 200
  - stops early after several blocks in a row (circuit breaker)
  - saves each row immediately (JSON Lines) and resumes after a crash
  - de-duplicates by a key and exports a CSV at the end

Usage:
  python scraper_template.py urls.txt --out results --delay 2.5
  (urls.txt = one URL per line)

Fetching uses Scrapling's HTTP fetcher when installed (pip install scrapling),
otherwise falls back to the standard library. For JS-heavy or protected pages,
swap fetch() for a browser-based fetcher from references/tool-ladder.md.
VERIFY Scrapling's current import path and API in its README before relying on it.
"""
import argparse
import csv
import json
import logging
import random
import re
import time
from pathlib import Path
from urllib import robotparser
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

log = logging.getLogger("scraper")

USER_AGENT = "Mozilla/5.0 (compatible; MyScraper/1.0; +contact-email-or-site)"  # set your own contact
CHALLENGE_MARKERS = (
    "just a moment", "verifying you are human", "attention required",
    "access denied", "challenge-platform", "cf-chl", "captcha",
)
_robots_cache = {}


def allowed_by_robots(url):
    """True if robots.txt allows this URL (or robots.txt is unreachable)."""
    parts = urlparse(url)
    base = f"{parts.scheme}://{parts.netloc}"
    if base not in _robots_cache:
        rp = robotparser.RobotFileParser()
        rp.set_url(base + "/robots.txt")
        try:
            rp.read()
        except Exception:
            rp = None  # unreachable robots.txt: proceed, but stay polite
        _robots_cache[base] = rp
    rp = _robots_cache[base]
    return True if rp is None else rp.can_fetch(USER_AGENT, url)


def fetch(url, timeout=30):
    """Return (status_code, text, retry_after_seconds_or_None)."""
    try:
        from scrapling.fetchers import Fetcher  # VERIFY against current Scrapling docs
        page = Fetcher.get(url, timeout=timeout)
        return int(page.status), str(page.html_content), None
    except ImportError:
        pass
    req = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), None
    except HTTPError as e:
        ra = e.headers.get("Retry-After")
        return e.code, "", int(ra) if ra and ra.isdigit() else None
    except URLError as e:
        raise RuntimeError(f"network error: {e.reason}")


def looks_blocked(status, text):
    """Challenge pages are small and often return HTTP 200. A big real page that merely
    mentions 'captcha' (for example a login form) must not be treated as blocked."""
    if status in (403, 429, 503):
        return True
    visible = re.sub(r"(?s)<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", text))
    low = text[:30000].lower()
    return len(visible.strip()) < 3000 and any(m in low for m in CHALLENGE_MARKERS)


def parse(html, url):
    """ADAPT THIS. Return a list of dict rows. Demo: page title only."""
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    return [{"url": url, "title": (m.group(1).strip() if m else "")}]


def row_key(row):
    """ADAPT THIS. Unique key used for de-duplication."""
    return row.get("url")


def fetch_with_retries(url, retries=3, base_delay=2.0):
    for attempt in range(1, retries + 1):
        try:
            status, text, retry_after = fetch(url)
        except Exception as exc:
            log.warning("attempt %d failed for %s: %s", attempt, url, exc)
            status, text, retry_after = 0, "", None
        if status == 200 and not looks_blocked(status, text):
            return text
        if attempt == retries:
            log.warning("status=%s blocked=%s url=%s; giving up", status,
                        looks_blocked(status, text), url)
            break
        wait = retry_after or base_delay * (2 ** (attempt - 1)) + random.random()
        log.warning("status=%s blocked=%s url=%s; waiting %.1fs", status,
                    looks_blocked(status, text), url, wait)
        time.sleep(wait)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls_file")
    ap.add_argument("--out", default="results")
    ap.add_argument("--delay", type=float, default=2.5, help="base seconds between requests")
    ap.add_argument("--max-blocks", type=int, default=5, help="stop after N URLs blocked in a row")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    urls = [u.strip() for u in Path(args.urls_file).read_text().splitlines() if u.strip()]
    jsonl = Path(args.out + ".jsonl")
    failed = Path(args.out + ".failed.txt")

    seen = set()
    if jsonl.exists():  # resume
        for line in jsonl.read_text(encoding="utf-8").splitlines():
            try:
                seen.add(row_key(json.loads(line)))
            except json.JSONDecodeError:
                pass
        log.info("resuming with %d rows already saved", len(seen))

    blocks_in_row = 0
    with jsonl.open("a", encoding="utf-8") as out, failed.open("a", encoding="utf-8") as bad:
        for i, url in enumerate(urls, 1):
            if not allowed_by_robots(url):
                log.info("skipped by robots.txt: %s", url)
                bad.write(f"{url}\trobots\n")
                continue
            html = fetch_with_retries(url)
            if html is None:
                bad.write(f"{url}\tblocked_or_failed\n")
                blocks_in_row += 1
                if blocks_in_row >= args.max_blocks:
                    log.error("too many blocks in a row; stopping. Slow down or escalate the tool.")
                    break
                continue
            blocks_in_row = 0
            for row in parse(html, url):
                key = row_key(row)
                if key in seen:
                    continue
                seen.add(key)
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                out.flush()
            log.info("[%d/%d] done %s", i, len(urls), url)
            time.sleep(args.delay + random.random() * args.delay)  # jitter

    rows = [json.loads(l) for l in jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]
    if rows:
        cols = sorted({k for r in rows for k in r})
        with open(args.out + ".csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        log.info("wrote %d rows to %s.csv", len(rows), args.out)


if __name__ == "__main__":
    main()
