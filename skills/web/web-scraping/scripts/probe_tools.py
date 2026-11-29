#!/usr/bin/env python3
"""Probe which scraping tool works best for a target, then record the decision.

Run this on a SMALL sample (5-10 URLs per site) before building a scraper, so the
choice is based on measurement: does it get through, is the content complete,
how fast is it, and what does it cost.

Usage:
  python probe_tools.py urls.txt --expect "price,bedrooms,address" --out probe
  python probe_tools.py urls.txt --tools scrapling_http,tinyfetch --prefer speed

Tools (a tool that is not installed or has no key is reported as skipped):
  scrapling_http     Scrapling HTTP fetcher             free, local
  scrapling_stealth  Scrapling StealthyFetcher browser  free, local (needs: scrapling install)
  playwright         Playwright Chromium                free, local
  patchright         Patchright (stealth Playwright)    free, local
  tinyfetch          TinyFish Fetch API                 free, remote (env TINYFISH_API_KEY)
  firecrawl          Firecrawl scrape                   credits, remote (env FIRECRAWL_API_KEY)

Output: <out>.json (full results), <out>.md (readable table) and an updated
scrape_decisions.json (best tool and fallback order per domain, with test date).

Safety: robots.txt is checked first and disallowed URLs are skipped unless
--ignore-robots is given. Terms of Service still apply to every tool, including
remote services. Paid tools are limited to --paid-max URLs per domain.
"""
import argparse
import json
import os
import re
import statistics
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib import robotparser
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

USER_AGENT = "Mozilla/5.0 (compatible; ProbeBot/1.0)"
CHALLENGE_MARKERS = (
    "just a moment", "verifying you are human", "attention required",
    "access denied", "challenge-platform", "cf-chl", "captcha",
    "press & hold", "unusual traffic",
)
# cost_rank: 0 = free and local, 1 = free but remote (third party), 2 = paid credits
TOOLS = {
    "scrapling_http":    {"cost_rank": 0, "paid": False},
    "scrapling_stealth": {"cost_rank": 0, "paid": False},
    "playwright":        {"cost_rank": 0, "paid": False},
    "patchright":        {"cost_rank": 0, "paid": False},
    "tinyfetch":         {"cost_rank": 1, "paid": False},
    "firecrawl":         {"cost_rank": 2, "paid": True},
}
DEFAULT_TOOLS = list(TOOLS)


class Unavailable(Exception):
    """Raised when a tool cannot run here (missing package, missing key)."""


# ---------------------------------------------------------------- helpers
def visible_text(text):
    text = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", text or "")
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def one_line(msg, limit=140):
    first = next((ln.strip() for ln in (msg or "").splitlines() if ln.strip()), "")
    return first[:limit]


def is_blocked(status, text):
    if status in (403, 429, 503):
        return True
    low = (text or "")[:30000].lower()
    small = len(visible_text(text)) < 3000
    return small and any(m in low for m in CHALLENGE_MARKERS)


def expect_score(text, expect):
    if not expect:
        return 1.0
    low = (text or "").lower()
    return sum(1 for t in expect if t in low) / len(expect)


_robots = {}


def robots_ok(url):
    p = urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = robotparser.RobotFileParser()
        rp.set_url(base + "/robots.txt")
        try:
            rp.read()
        except Exception:
            rp = None
        _robots[base] = rp
    rp = _robots[base]
    return True if rp is None else rp.can_fetch(USER_AGENT, url)


# ---------------------------------------------------------------- adapters
# Each adapter returns (status_code, text). Raise Unavailable if it cannot run.
def run_scrapling_http(url, timeout):
    try:
        from scrapling.fetchers import Fetcher
    except ImportError:
        raise Unavailable("scrapling not installed (pip install 'scrapling[fetchers]')")
    page = Fetcher.get(url, timeout=timeout)
    return int(page.status), str(page.html_content)


def run_scrapling_stealth(url, timeout):
    try:
        from scrapling.fetchers import StealthyFetcher
    except ImportError:
        raise Unavailable("scrapling not installed (pip install 'scrapling[fetchers]')")
    kwargs = {"headless": True, "network_idle": True}
    try:  # option name verified on Scrapling 0.5.1; skip silently if a version lacks it
        import inspect
        from scrapling.engines._browsers._types import StealthSession
        if "solve_cloudflare" in getattr(StealthSession, "__annotations__", {}):
            kwargs["solve_cloudflare"] = True
    except Exception:
        pass
    page = StealthyFetcher.fetch(url, **kwargs)
    return int(page.status), str(page.html_content)


def _run_pw(url, timeout, module):
    import importlib
    try:
        mod = importlib.import_module(module)
    except ImportError:
        pkg = module.split(".")[0]
        raise Unavailable(f"{pkg} not installed")
    with mod.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            resp = page.goto(url, timeout=timeout * 1000, wait_until="domcontentloaded")
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            return (resp.status if resp else 0), page.content()
        finally:
            browser.close()


def run_playwright(url, timeout):
    return _run_pw(url, timeout, "playwright.sync_api")


def run_patchright(url, timeout):
    return _run_pw(url, timeout, "patchright.sync_api")


def run_tinyfetch(url, timeout):
    key = os.environ.get("TINYFISH_API_KEY")
    if not key:
        raise Unavailable("TINYFISH_API_KEY not set")
    endpoint = os.environ.get("TINYFISH_FETCH_URL", "https://api.fetch.tinyfish.ai")  # override only for tests
    body = json.dumps({"urls": [url], "format": "markdown"}).encode()
    req = Request(endpoint, data=body, method="POST", headers={
        "X-API-Key": key, "Content-Type": "application/json", "User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except HTTPError as e:
        return e.code, ""
    results = data.get("results") or []
    if results:
        text = results[0].get("text")
        if isinstance(text, (dict, list)):
            text = json.dumps(text, ensure_ascii=False)
        return 200, text or ""
    errs = data.get("errors") or []
    raise RuntimeError(f"tinyfetch error: {errs[0] if errs else 'no results'}")


def run_firecrawl(url, timeout):
    key = os.environ.get("FIRECRAWL_API_KEY")
    if not key:
        raise Unavailable("FIRECRAWL_API_KEY not set")
    try:
        from firecrawl import Firecrawl
    except ImportError:
        raise Unavailable("firecrawl-py not installed (pip install firecrawl-py)")
    doc = Firecrawl(api_key=key).scrape(url, formats=["markdown"])
    md = getattr(doc, "markdown", None) or ""
    meta = getattr(doc, "metadata", None)
    status = getattr(meta, "status_code", None) or (200 if md else 0)
    return int(status), md


ADAPTERS = {
    "scrapling_http": run_scrapling_http,
    "scrapling_stealth": run_scrapling_stealth,
    "playwright": run_playwright,
    "patchright": run_patchright,
    "tinyfetch": run_tinyfetch,
    "firecrawl": run_firecrawl,
}


# ---------------------------------------------------------------- probing
def probe_one(tool, url, args, expect):
    t0 = time.time()
    try:
        status, text = ADAPTERS[tool](url, args.timeout)
        err = None
    except Unavailable:
        raise
    except Exception as exc:
        status, text, err = 0, "", f"{type(exc).__name__}: {str(exc)[:160]}"
    elapsed = time.time() - t0
    vis = len(visible_text(text))
    blocked = is_blocked(status, text) if err is None else False
    score = expect_score(text, expect)
    ok = err is None and 200 <= status < 400 and not blocked and vis >= args.min_chars \
        and score >= args.min_expect
    return {"tool": tool, "url": url, "ok": ok, "status": status, "blocked": blocked,
            "seconds": round(elapsed, 2), "visible_chars": vis,
            "expect_score": round(score, 2), "error": err}


def probe_domain(domain, urls, tools, args, expect):
    rows, skipped = [], {}
    for tool in tools:
        paid_left = args.paid_max if TOOLS[tool]["paid"] else None
        fails_in_row = 0
        for url in urls:
            if paid_left is not None:
                if paid_left <= 0:
                    break
                paid_left -= 1
            try:
                for _ in range(args.repeat):
                    r = probe_one(tool, url, args, expect)
                    rows.append(r)
                    fails_in_row = fails_in_row + 1 if r["error"] else 0
                    time.sleep(args.delay)
            except Unavailable as why:
                skipped[tool] = one_line(str(why))
                break
            if fails_in_row >= 3:  # setup problem, not a site problem; stop wasting time
                skipped.setdefault(tool, "stopped after 3 errors in a row: " + one_line(rows[-1]["error"] or ""))
                break
    return rows, skipped


def summarize(rows, tools):
    summary = {}
    for tool in tools:
        mine = [r for r in rows if r["tool"] == tool]
        if not mine:
            continue
        oks = [r for r in mine if r["ok"]]
        summary[tool] = {
            "tried": len(mine),
            "success_rate": round(len(oks) / len(mine), 2),
            "median_seconds": round(statistics.median(r["seconds"] for r in (oks or mine)), 2),
            "avg_expect_score": round(statistics.mean(r["expect_score"] for r in mine), 2),
            "blocked": sum(1 for r in mine if r["blocked"]),
            "errors": sum(1 for r in mine if r["error"]),
            "cost_rank": TOOLS[tool]["cost_rank"],
        }
    return summary


def decide(summary, args):
    eligible = [t for t, s in summary.items() if s["success_rate"] >= args.min_success]
    if args.prefer == "speed":
        key = lambda t: (summary[t]["median_seconds"], summary[t]["cost_rank"])
    else:  # cheapest that works, then fastest
        key = lambda t: (summary[t]["cost_rank"], summary[t]["median_seconds"])
    eligible.sort(key=key)
    if not eligible:
        return None, [], "No tool reached the success threshold. Slow down, try a heavier tool, add a proxy, or reconsider the source."
    return eligible[0], eligible[1:], "ok"


def report_md(domain, summary, skipped, choice, fallback, note):
    lines = [f"### {domain}", "",
             "| tool | success | median s | content match | blocked | errors | cost |",
             "|---|---|---|---|---|---|---|"]
    cost = {0: "free, local", 1: "free, remote", 2: "credits"}
    for t, s in summary.items():
        lines.append(f"| {t} | {int(s['success_rate']*100)}% ({s['tried']} tries) | {s['median_seconds']} | "
                     f"{int(s['avg_expect_score']*100)}% | {s['blocked']} | {s['errors']} | {cost[s['cost_rank']]} |")
    for t, why in skipped.items():
        if t not in summary:
            lines.append(f"| {t} | skipped | - | - | - | - | {why} |")
    stopped = [f"{t}: {why}" for t, why in skipped.items() if t in summary]
    if stopped:
        lines += ["", "Stopped early: " + "; ".join(stopped)]
    lines += ["", f"**Decision:** {choice or 'none'}" + (f"; fallback order: {', '.join(fallback)}" if fallback else "")]
    if note != "ok":
        lines.append(f"**Note:** {note}")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls_file")
    ap.add_argument("--tools", default="all", help="comma list or 'all'")
    ap.add_argument("--expect", default="", help="comma-separated words that a COMPLETE page must contain")
    ap.add_argument("--out", default="probe")
    ap.add_argument("--max-urls", type=int, default=8, help="sample size per domain")
    ap.add_argument("--paid-max", type=int, default=3, help="max URLs sent to paid tools per domain")
    ap.add_argument("--repeat", type=int, default=1, help="runs per URL (use 2 for flaky sites)")
    ap.add_argument("--delay", type=float, default=1.5, help="seconds between requests")
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--min-chars", type=int, default=200, help="minimum visible text for a page to count as real")
    ap.add_argument("--min-expect", type=float, default=0.8, help="share of --expect words that must appear")
    ap.add_argument("--min-success", type=float, default=0.8, help="success rate for a tool to be eligible")
    ap.add_argument("--prefer", choices=["cost", "speed"], default="cost")
    ap.add_argument("--ignore-robots", action="store_true",
                    help="probe URLs even if robots.txt disallows them (Terms of Service still apply)")
    ap.add_argument("--decisions", default="scrape_decisions.json")
    args = ap.parse_args()

    tools = DEFAULT_TOOLS if args.tools == "all" else [t.strip() for t in args.tools.split(",")]
    bad = [t for t in tools if t not in TOOLS]
    if bad:
        sys.exit(f"unknown tool(s): {bad}; choose from {DEFAULT_TOOLS}")
    expect = [e.strip().lower() for e in args.expect.split(",") if e.strip()]

    urls = [u.strip() for u in Path(args.urls_file).read_text().splitlines() if u.strip()]
    by_domain = defaultdict(list)
    for u in urls:
        by_domain[urlparse(u).netloc].append(u)

    decisions_path = Path(args.decisions)
    decisions = json.loads(decisions_path.read_text()) if decisions_path.exists() else {}
    full, md = {}, []
    for domain, dom_urls in by_domain.items():
        sample = dom_urls[: args.max_urls]
        allowed = [u for u in sample if args.ignore_robots or robots_ok(u)]
        refused = [u for u in sample if u not in allowed]
        if refused:
            print(f"[{domain}] skipped {len(refused)} URL(s) disallowed by robots.txt "
                  f"(re-run with --ignore-robots only if you accept the terms-of-service risk)", file=sys.stderr)
        if not allowed:
            md.append(f"### {domain}\n\nAll sampled URLs are disallowed by robots.txt; nothing probed.\n")
            continue
        print(f"[{domain}] probing {len(allowed)} URL(s) with {', '.join(tools)} ...", file=sys.stderr)
        rows, skipped = probe_domain(domain, allowed, tools, args, expect)
        summary = summarize(rows, tools)
        choice, fallback, note = decide(summary, args)
        full[domain] = {"summary": summary, "skipped": skipped, "choice": choice,
                        "fallback": fallback, "note": note, "rows": rows}
        md.append(report_md(domain, summary, skipped, choice, fallback, note))
        if choice:
            decisions[domain] = {
                "tool": choice, "fallback": fallback,
                "success_rate": summary[choice]["success_rate"],
                "median_seconds": summary[choice]["median_seconds"],
                "tested_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "sample_size": len(allowed), "expect": expect,
            }

    Path(args.out + ".json").write_text(json.dumps(full, indent=2, ensure_ascii=False))
    Path(args.out + ".md").write_text("\n".join(md))
    decisions_path.write_text(json.dumps(decisions, indent=2, ensure_ascii=False))
    print("\n".join(md))
    print(f"saved: {args.out}.json, {args.out}.md, {args.decisions}", file=sys.stderr)


if __name__ == "__main__":
    main()
