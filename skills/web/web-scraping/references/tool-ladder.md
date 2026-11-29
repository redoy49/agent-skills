# Tool ladder: what each tool is and when to use it

Last checked: November 2026. Tools change quickly, so re-read each project's README before installing and pin the version. Benchmark numbers below come from vendors or single-author tests; treat them as hints and test on the real target.

## Contents
1. Scrapling
2. Lightpanda
3. Playwright
4. Patchright
5. nodriver
6. Camoufox
7. browser-use
8. TinyFish and Firecrawl
9. Patchright vs Camoufox
10. Quick escalation order

---

## 1. Scrapling (main tool)
**What:** Python library that bundles an HTTP fetcher (with browser TLS impersonation), stealth and dynamic browser fetchers, an HTML parser, a Scrapy-style Spider API (concurrent crawl, pause/resume, proxy rotation), Markdown conversion and an MCP server.
**Use for:** almost all data collection: static pages, protected pages, crawls.
**Standout features (per its README):** adaptive parsing that relocates elements after a site redesign; a built-in Cloudflare Turnstile solver in the stealth fetcher.
**Watch out:**
- Relatively young project with a smaller community than Scrapy or Playwright.
- "Bypasses Cloudflare" is the project's own claim. Test on the target; results vary by site and IP.
- Check the current README for fetcher names, install extras and the adaptive-parsing flag before writing code. In Scrapling 0.5.1 the exports are `Fetcher` (HTTP), `StealthyFetcher` (browser-based; has a `solve_cloudflare` option) and their async/session variants; older docs mention `DynamicFetcher`, which that version does not export. See what your installed version offers with `python -c "import scrapling.fetchers as f; print(dir(f))"` (this prints the names the module exports).

## 2. Lightpanda (light browser for scale)
**What:** An open-source headless browser written from scratch in Zig (not a Chromium fork), controlled over CDP, so Playwright and Puppeteer can connect to it.
**Use for:** many JS-rendered pages on sites with no bot protection, when memory and speed matter (for example a free CI runner). It can also dump a page as Markdown, useful before LLM extraction.
**Reported numbers (vendor benchmark):** about 123 MB peak memory vs about 2 GB for headless Chrome, and about 5 s vs 46 s for 100 pages. Verify on your own workload.
**Watch out:**
- Web API coverage is partial and still growing; some sites will not render correctly.
- Playwright compatibility is work in progress: a script that works today may break on a newer build.
- Distributed as nightly builds; treat as beta.
- Not built for stealth. Assume protected sites will detect it; test before relying on it.
**Run as a CDP server (Docker):** `docker run -d --name lightpanda -p 9222:9222 lightpanda/browser:nightly` starts the browser in the background and exposes its CDP endpoint on port 9222; point Playwright's `connect_over_cdp("http://127.0.0.1:9222")` at it. Use its robots option when available to stay polite.

## 3. Playwright (actions)
**What:** Modern browser automation with auto-waiting, multi-browser support, Python and JS.
**Use for:** login, clicks, forms, scrolling, multi-step flows, screenshots, and any bot that must act like a user.
**Session handling:** log in once manually, save the browser storage state to a file, and reuse it in later runs instead of logging in every time. Store it outside git.
**Watch out:** default Playwright is detectable on strongly protected sites; the next rung is Patchright.

## 4. Patchright (stealth upgrade for Playwright)
**What:** A Playwright fork that patches CDP-leak signals (the Runtime.enable and Target.setAutoAttach call sequences) that anti-bot systems look for. Same API as Playwright, so existing code usually works by changing the import.
**Use for:** when Playwright is detected. Prefer launching the installed Chrome (`channel="chrome"`) rather than the bundled Chromium.
**Benchmark note:** in one May 2026 test over 31 Cloudflare targets it scored 25 OK, 3 gated, 3 blocked (vanilla Playwright: 24 / 2 / 5).

## 5. nodriver (Cloudflare-hard targets)
**What:** Python library that drives a real system Chrome directly over CDP with no WebDriver or Playwright layer.
**Use for:** hard Cloudflare targets where Scrapling and Patchright fail. In the same May 2026 benchmark it scored 28 OK, 3 gated, 0 blocked, the best result.
**Watch out:**
- Async-only API and thinner documentation.
- AGPL-3.0 license: check the terms before using it inside a product or service you distribute or host for others (keeping it in a separate service is a common approach).
- Its last commits looked old (around May 2026). Check the repository's recent activity before building on it.
- The benchmark ran from one home residential IP; datacenter IPs do worse.

## 6. Camoufox (rare, strict fingerprinting)
**What:** A custom, patched Firefox for anti-fingerprinting.
**Use for:** sites that run strict browser-fingerprint checks where Patchright fails. It was among the few libraries to pass a strict lab fingerprint test.
**Watch out:** heavier and slower than Chromium-based tools; Firefox behaves differently on some sites; extra setup. Live Cloudflare result in the benchmark matched Patchright (25 / 3 / 3).

## 7. browser-use (AI browser agent)
**What:** An open-source agent: describe the task in plain language, an LLM drives a real browser to do it. Python library (MIT).
**Use for:** unknown or oddly built sites, one-off tasks, flows that are painful to script. Also a fallback to find where data lives before writing a normal scraper.
**Watch out:**
- Slow and costs LLM calls per step; results can vary between runs; it can make mistakes, so supervise anything involving money or accounts.
- Not for bulk scraping thousands of pages.
- Pin the exact version (`browser-use==x.y.z`); releases move fast and can break APIs.
- Restrict where it can go with its allowed-domains option.
- Attaching to your own logged-in Chrome opens a local debugging port without authentication; do not do that on a shared machine.
- Python library is free, but model usage and hosted cloud browsers are paid. A local model is possible.

## 8. TinyFish and Firecrawl (remote fetch services, use when the probe says so)
Both fetch pages from the vendor's own servers and browsers, so the vendor's proxies and anti-bot handling come with the call and you need no proxy of your own. They are rungs the probe (`scripts/probe_tools.py`, see `references/probe-and-decide.md`) can pick, not defaults. Keys go in environment variables (`TINYFISH_API_KEY`, `FIRECRAWL_API_KEY`), never in code.

### TinyFish
- **TinyFetch** (free): `POST https://api.fetch.tinyfish.ai` with header `X-API-Key` and JSON `{"urls": [...], "format": "markdown"}`. Up to 10 URLs per request; `format` is `markdown`, `html` or `json`. Response has `results[]` (each with `url`, `final_url`, `text`) and `errors[]` for per-URL failures. It renders JavaScript pages in a real browser, and failed URLs are not billed.
- **TinySearch** (free): `GET https://api.search.tinyfish.ai?query=...` with the same header. Use it to find URLs.
- **TinyAgent** (paid per step, about $0.016 per step with the LLM included): give a URL plus a plain-language goal; it navigates, fills forms, logs in and returns JSON. Reserve it for the rare pages Fetch cannot get. A real Zillow job (3 to 4 thousand properties) needed the agent for only 5 or 6 pages; Fetch did the rest.
- Reported limits (from a competitor's article, so check TinyFish's docs): about 30 search requests per minute and 150 fetch URLs per minute per key. Free tier terms can change.
- Its comparison pages are marketing with the vendor's own benchmarks; test on your target.

### Firecrawl
- Python SDK: `pip install firecrawl-py`, then `Firecrawl(api_key=...).scrape(url, formats=["markdown"])`; the result has `.markdown` and `.metadata` (including `status_code`).
- Proxy handling is automatic: all requests go through Firecrawl's proxies, and in `auto` mode it retries with its stronger "enhanced" proxy when the basic one fails. Documentation versions disagree on the extra credit cost of enhanced retries (some say 5 credits, a newer one says 1), so check the live docs.
- Free tier at the time of checking: 1,000 credits a month. Its core is open source under AGPL-3.0 (self-hosting needs real hardware and the license has conditions).

### Cautions for both
- Using a remote service does not change the target site's Terms of Service. The pre-flight check in SKILL.md still applies (Zillow, for example, forbids automated access in its terms).
- Target URLs and page content pass through a third party; do not send anything confidential.
- Free limits and prices change; re-check before relying on them for client work.

## 9. Patchright vs Camoufox
| | Patchright | Camoufox |
|---|---|---|
| Learning curve | None if you know Playwright | New setup |
| Engine | Chrome/Chromium | Patched Firefox |
| Live Cloudflare benchmark | 25 / 3 / 3 | 25 / 3 / 3 |
| Strict fingerprint lab tests | Weaker | Stronger |
| Speed and weight | Lighter | Heavier, slower |
**Rule:** Patchright by default; Camoufox only if Patchright fails on a fingerprint-checking site.

## 10. Quick escalation order
Scrapling Fetcher -> Lightpanda (if JS, no protection) -> Scrapling Stealthy/Dynamic -> Playwright (if actions needed) -> Patchright -> nodriver -> Camoufox -> browser-use (unknown site) -> TinyFetch -> Firecrawl -> TinyAgent. The probe measures which rungs actually work for a given site so the order can be adjusted by evidence.
