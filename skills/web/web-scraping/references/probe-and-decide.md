# Probe and decide: choosing the tool by measurement

The best tool differs per site and changes over time (anti-bot systems update, free tiers change, sites redesign). Instead of guessing, test a small sample, compare, and record the result.

## Contents
1. What the probe measures
2. How the decision is made
3. Running it
4. Reading the report
5. The decision cache (`scrape_decisions.json`)
6. When to re-probe
7. Pitfalls
8. Example decisions

---

## 1. What the probe measures
For each tool and each sample URL:
- **Success:** the request returned a normal status, the page is not a challenge or block page, it has at least a minimum amount of visible text (`--min-chars`, default 200), and it contains the words you said a complete page must have (`--expect`, share required `--min-expect`, default 80%).
- **Speed:** wall-clock seconds per URL. Browser tools include browser start-up time, which is real cost for a one-off job but less relevant for a long crawl that reuses one browser. Account for that when comparing.
- **Cost class:** free and local (0), free but remote through a third party (1), credits (2).
- **Errors and blocks:** counted separately, because "blocked" means the site fought back while "error" often means a setup problem (missing browser, bad key).

Why `--expect` matters: a tool can return 200 and a page that looks fine but lacks the data (content loaded by JavaScript that never ran, or a stripped-down version for bots). Checking for the actual fields (for example `price,bedrooms,address`) catches that. Use words that appear in the visible page, not in hidden code.

## 2. How the decision is made
1. A tool is **eligible** if its success rate reaches `--min-success` (default 80%).
2. Among eligible tools, the default order is **cheapest first, then fastest**. This honors the principle "cheapest tool that works".
3. With `--prefer speed` the order is fastest first, then cheapest. Use it when time matters more than money.
4. The first eligible tool is the **choice**; the rest, in order, are the **fallback chain**.
5. If nothing is eligible, the report says so. Next moves: slow down, retry with `--repeat 2` to see if it is flaky, try a heavier tool (stealth, nodriver, Patchright), improve the IP (see `future-improvements.md`), or reconsider the source or use an official API.

## 3. Running it
`python scripts/probe_tools.py urls.txt --expect "price,bedrooms,address" --out probe`
- `urls.txt`: one URL per line; the script groups by domain and samples up to `--max-urls` (default 8) per domain.
- `--tools scrapling_http,tinyfetch`: restrict to some tools. Default is all; anything not installed or without a key is skipped with the reason shown.
- `--repeat 2`: run each URL twice for flaky sites.
- `--paid-max 3`: limit how many URLs go to paid tools per domain.
- `--delay 1.5`: pause between requests; raise it for sensitive sites.
- Install what you want to test: `pip install "scrapling[fetchers]"` (Scrapling), `pip install firecrawl-py` (Firecrawl SDK), `pip install playwright` then `playwright install chromium` (Playwright and its browser). Set `TINYFISH_API_KEY` and `FIRECRAWL_API_KEY` in the environment for the remote tools.
- Scrapling's stealth fetcher needs its browsers installed first (`scrapling install`); without them it will error and be stopped after three failures.

## 4. Reading the report
`probe.md` has one table per domain: success %, median seconds, content match %, blocked count, error count, cost. Below it: the decision and fallback order, plus any tool stopped early (with the reason).
- High success but low content match: the pages load but the data is missing. Try a rendering tool or adjust `--expect`.
- Many errors, no blocks: probably setup (browser not installed, key invalid), not the site.
- Many blocks: the site is fighting back; move up the ladder or to a remote service.
- Fast but flaky: do not trust it alone; keep it first only if the fallback chain handles its failures.
`probe.json` has every individual result for debugging.

## 5. The decision cache
`scrape_decisions.json` maps each domain to: chosen tool, fallback list, success rate, median seconds, test date, sample size and the expected fields. Use it so later tasks on the same site start from evidence. It is a plain file; keep it next to the project, not in a public repository if domains are sensitive.

## 6. When to re-probe
- The scraper's failure rate rises or blocks start appearing.
- The saved decision is older than about two weeks (anti-bot systems and free-tier limits change).
- The site redesigns, or the user changes where the job runs (a laptop and a datacenter server get different treatment).
- A tool's price, limits or terms change.

## 7. Pitfalls
- **Unrepresentative sample.** Include different page types (a list page and a detail page) and not only the easiest URL.
- **Small sample noise.** Five URLs give a rough picture, not a guarantee; say so to the user.
- **Timing is environment-dependent.** Results from a laptop do not transfer to a server.
- **Probing is itself traffic.** Keep samples small and delays polite; do not probe disallowed URLs.
- **Remote tools and terms.** A remote fetch service succeeding does not make the scrape permitted. Apply the pre-flight check in SKILL.md.
- **Free means limited.** Remote free tiers have rate limits; the probe does not test throughput at scale.

## 8. Example decisions
- *Simple blog or directory:* `scrapling_http` 100%, 0.3 s, free, local. Choice: Scrapling HTTP. Fallback: stealth, then TinyFetch.
- *JavaScript-heavy listing site without protection:* HTTP gets pages without the data (low content match); Playwright and TinyFetch pass. Choice: Playwright if the job is small, TinyFetch if there are thousands of pages and the rate limit allows.
- *Heavily protected site:* local tools blocked; TinyFetch passes at 90%; Firecrawl passes at 90% but costs credits. Choice: TinyFetch, fallback Firecrawl, leftovers to TinyAgent or manual handling.
- *Nothing passes:* report plainly, suggest an official API, licensed data, or a smaller scope, and do not escalate into evasion that the site's terms forbid.
