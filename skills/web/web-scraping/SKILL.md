---
name: web-scraping
description: End-to-end playbook for web scraping, crawling, data extraction and browser-automation bots, using a fixed tool stack (Scrapling, Playwright, Patchright, Lightpanda, browser-use) cheapest-first, with anti-bot fallbacks (nodriver, Camoufox). Use this skill whenever the user wants to scrape or crawl a website, collect lists, leads, prices, jobs or listings, extract structured data from URLs, monitor a page, automate a login or form in a browser, get past Cloudflare or other blocks, or turn a URL into a business profile, even if they never say "scraping". Also probes candidate tools itself (including TinyFish and Firecrawl when keys exist) and picks the fastest reliable one per site. Covers the ToS pre-flight, polite fetching, LLM-assisted extraction, validation and delivery. Works with any AI assistant.
---

# Web Scraping & Browser Automation

A repeatable way to get data off websites that is cheap, stable and respectful. The stack is deliberately small: learn a few tools well and escalate only when one fails.

## Core principles

1. **Cheapest tool that works.** Start with plain HTTP, then a light browser, then a stealth browser, then an AI agent. Heavy tools cost memory and time; AI agents cost money per step and are non-deterministic. The simplest tool is also the most stable.
2. **Verify before you code.** These tools change monthly (APIs, anti-bot arms race). Before writing code, read the tool's current README/docs or search for the latest, pin the version you install, and never present old information as fact. If something here conflicts with current docs, trust the docs and tell the user.
3. **Public data, polite behavior.** Slow requests, honor robots.txt, no personal-data harvesting, no hammering. This protects the user from bans and legal trouble, and keeps the scraper alive longer.
4. **Structured, validated output.** A scraper is only done when the rows are checked and saved in a format the user can open.
5. **Measure, don't guess.** Which tool works best differs per site and changes over time. Test on a small sample and decide from results (step 4b) instead of assuming the same tool fits every page.

## Workflow

### 1. Clarify (ask only what is missing)
Target site(s) or source type, the exact fields needed, rough volume (10 rows or 100,000), one-off or recurring, whether login is involved, desired output (CSV, Google Sheet, JSON, database). If the user is a beginner, explain choices with a real-world analogy instead of jargon.

### 2. Pre-flight check
- Prefer an **official API, export or dataset** if one exists. It is more stable and fully allowed.
- Read the site's Terms of Service and `robots.txt`. If scraping is disallowed, say so plainly and offer alternatives (official API, paid data provider, manual sampling) instead of working around it.
- **Public business information only.** Do not bulk-collect private individuals' emails, phone numbers or profiles. Do not scrape behind a login on platforms that forbid it (for example Facebook, LinkedIn). Do not bypass paywalls.
- Outreach lists: tell the user that mass-messaging gets accounts banned and may break anti-spam law. Suggest small batches.

### 3. Recon the target (5 minutes that save hours)
Open the page and check where the data really lives, in this order of preference:
1. An official or clearly public JSON feed or API.
2. Embedded JSON inside the HTML (`<script type="application/ld+json">`, `__NEXT_DATA__`, similar). Stable and easy to parse.
3. A JSON/XHR endpoint the page calls (visible in the browser network tab). Faster and steadier than HTML, but still subject to the site's terms.
4. Rendered HTML with CSS selectors.
5. Messy or highly variable pages: use LLM-assisted extraction (step 6).

Also note: is content rendered by JavaScript, is there pagination or infinite scroll, is there a login, is there an anti-bot challenge.

### 4. Choose the tool (the ladder)
Move down only when the step above fails. Details, caveats and install notes are in `references/tool-ladder.md`.

| Situation | Tool |
|---|---|
| Static or simple pages | **Scrapling** Fetcher (HTTP) |
| JS-rendered pages, no protection, many pages | **Lightpanda** (very light, fast; beta, test first) |
| Protected or JS-heavy sites | **Scrapling** StealthyFetcher (browser-based) |
| Login, clicks, forms, multi-step flows | **Playwright** |
| Playwright gets detected | **Patchright** (drop-in, same API) |
| Cloudflare-hard targets | **nodriver** |
| Strict fingerprint-checking sites, Patchright failed | **Camoufox** (rare) |
| Unknown or odd site, one-off task | **browser-use** (AI browser agent) |
| Hard anti-bot sites, or the probe shows the local tools fail | **TinyFetch** (TinyFish, free, remote full-browser rendering) |
| TinyFetch fails or is rate-limited | **Firecrawl** (credit-based, automatic proxy handling) |
| Rare pages only an agent can get (multi-step, login) | **TinyAgent** (paid per step; keep for exceptions) |

Patchright vs Camoufox: default to **Patchright**. It keeps the Playwright API, so there is nothing new to learn, and it performed on par with Camoufox on live Cloudflare targets in the benchmark we checked. Reach for Camoufox only when a site does strict fingerprint checks and Patchright fails; it is heavier and slower.

Do not default to Selenium, Puppeteer, Crawlee or BeautifulSoup; the stack above already covers their jobs. Scrapy is only worth it for crawls in the hundreds of thousands of pages.

### 4b. Probe and decide (the AI makes the call, with evidence)
Do this automatically for every new target site, unless the user already named a tool or the page is trivially static. Do not ask the user which tool to use; test, decide, and report in three lines.
1. Take 5 to 10 representative URLs of the target (different page types if the site has several) and write them to a file. List the fields a complete page must contain as `--expect` words.
2. Run `python scripts/probe_tools.py urls.txt --expect "word1,word2" --out probe`. It tests every tool that is installed or has a key (Scrapling HTTP and stealth, Playwright, Patchright, TinyFetch, Firecrawl), measuring success (gets through, not a challenge page, content complete), speed, and cost, and writes `probe.md`, `probe.json` and `scrape_decisions.json`.
3. Read the result. The default rule is the cheapest tool that reaches the success threshold, then the fastest; use `--prefer speed` when the user cares more about time than cost. The remaining eligible tools become the fallback order.
4. Tell the user the winner and why in a few lines: success rate, speed, cost, and what was skipped (for example "Firecrawl skipped, no key"). Mention paid or remote tools plainly if one won.
5. Build the scraper with the winner and wire the fallback order in: if a fetch is blocked or incomplete, retry with the next tool automatically, and log which tool produced each row.
6. Save and reuse: `scrape_decisions.json` remembers the winner per domain. Reuse it for later runs on the same site, and re-probe when failures rise or the decision is older than about two weeks, because anti-bot systems change.
Rules for probing:
- Pre-flight first. The script skips URLs that robots.txt disallows; do not override that with `--ignore-robots` unless the user has read the site's terms and accepts the risk. Remote services (TinyFish, Firecrawl) do not change a site's Terms of Service.
- Keep paid usage small: the script caps paid tools at a few URLs per site (`--paid-max`). Never loop a paid tool over the full job without telling the user the expected cost.
- Keys are read from `TINYFISH_API_KEY` and `FIRECRAWL_API_KEY`. If missing, the tool is skipped, not an error. Tell the user where to get a free key if a remote tool would clearly help. Never write keys into code or files.
- A single run is a snapshot. For flaky sites use `--repeat 2`, and judge by the success rate, not one lucky result.
Details, thresholds and how to read the report are in `references/probe-and-decide.md`.

### 5. Build
Start from `scripts/scraper_template.py`. It already has the habits that keep scrapers alive: robots.txt check, delay with jitter, retries with backoff, block detection, incremental saving, resume, and de-duplication. Adapt `parse()` and the URL list; keep the rest.

Habits to keep in any scraper:
- Set a timeout on every request and a descriptive User-Agent unless a stealth tool manages it.
- Save results as you go (JSON Lines), so a crash at row 900 does not lose 899 rows.
- Log skipped and failed URLs; never silently drop them.
- Keep low concurrency (start at 1 to 3). Raise only if the site tolerates it.
- Keep credentials in environment variables, never in code or in a public repo.
- Pin tool versions in `requirements.txt`.

### 6. Extract
- **Selectors first** when the structure is regular. Scrapling's adaptive parsing can re-find elements after a redesign; check its docs for the current switch.
- **LLM-assisted extraction** when pages are messy or inconsistent (business profiles, free-text listings). Use whichever LLM the user has (any provider). Shrink the page first (convert to Markdown, strip nav/footer, send only the relevant section) to save tokens, ask for a fixed JSON schema, use low temperature, validate the result against the schema, and keep the raw text so mistakes can be traced. Never trust an extracted value the model could have guessed (emails, prices); cross-check against the page text.

### 7. Validate and deliver
- Check row count against expectation, share of empty fields per column, duplicates, and spot-check 5 random rows against the live page.
- Deliver in the requested format (CSV in UTF-8; use `utf-8-sig` if it will be opened in Excel). Explain how to run it again and what might break.
- Say honestly what is not guaranteed (anti-bot systems change; scrapers need maintenance).

## When you get blocked
Read `references/anti-bot-playbook.md`. Short version: check you are really blocked (many challenge pages return HTTP 200), slow down, try the next rung of the ladder, fix the IP and session story, and stop and report instead of hammering. Prevention beats solving: a browser that looks and behaves like a real user rarely meets a captcha.

## Future improvements (not part of the current stack)
Do not add these unless the user asks or the situation clearly needs them. When relevant, mention them in one line as an upgrade path. Details in `references/future-improvements.md`.
- **Scheduling:** GitHub Actions cron or cron-job.com
- **Residential proxies** for IP blocks
- **Paid captcha solvers** (2Captcha, CapSolver) when a captcha cannot be avoided

## Reference files
- `references/tool-ladder.md`: what each tool is, when to use it, caveats, benchmark notes. Read before choosing or installing a tool.
- `references/anti-bot-playbook.md`: block detection, escalation order, login and session handling, captcha stance. Read when a request fails or the user mentions Cloudflare, captcha or login.
- `references/use-cases.md`: ready pipelines for investor lead lists, website-less business finder, hiring-signal leads, data-as-a-service datasets, and URL to business profile. Read when the request matches one of these.
- `references/future-improvements.md`: scheduling, proxies and captcha solvers, with cautions.
- `references/probe-and-decide.md`: how the probe scores tools, thresholds, reading the report, the decision cache, re-probing rules.
- `scripts/probe_tools.py`: tests the available tools on sample URLs and recommends the best one per site (success, speed, cost).
- `scripts/scraper_template.py`: polite scraper skeleton to copy and adapt.
