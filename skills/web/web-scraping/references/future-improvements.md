# Future improvements (not in the current stack)

These are upgrade paths. Keep them out of a build unless the user asks for them or the situation clearly needs them (for example, "run this every morning" means scheduling is needed). When one becomes relevant, mention it in a single line and let the user decide.

## 1. Scheduling: GitHub Actions cron or cron-job.com

**GitHub Actions cron**
- Runs a workflow on a schedule using a `schedule:` trigger with a cron expression.
- Cron times are in UTC. Example: `0 3 * * *` is 03:00 UTC every day, which is 09:00 in Bangladesh (UTC+6). Always convert to the user's time zone.
- Free for standard runners on public repositories; private repositories get a monthly minutes allowance on the free plan (2,000 minutes at the time of checking). GitHub changed Actions pricing during 2026, so check the live billing page before promising anything.
- Public repo means public code. Put keys in repository Secrets, never in files.
- Known behaviors to warn about (general knowledge, verify): scheduled runs can start a few minutes late, scheduled workflows can be disabled after a long period without repository activity, and runner IPs are datacenter IPs that some sites block harder.
- Minimal workflow shape: checkout code, install dependencies, run the script, upload or commit the results, send an alert.

**cron-job.com**
- A hosted scheduler that calls a URL (webhook) on a schedule. Useful when the scraper already runs as a small web service or when a workflow should be triggered from outside GitHub.
- Check its current free-tier limits and how it authenticates requests before relying on it.

**Alerts:** pair a schedule with a notification (Telegram bot, email) so failures do not go unnoticed. A scheduled scraper that fails silently is worse than none.

## 2. Residential proxies (for IP blocks)
- Needed when the same scraper works on a home connection but is blocked from a server, or when a site rate-limits per IP.
- Residential or mobile IPs are far less likely to be blocked than datacenter IPs, but they cost money (usually billed per GB).
- Use rotation sparingly: constantly changing IPs inside one logged-in session looks suspicious. Keep one IP per session where login is involved.
- Only use reputable providers that source IPs ethically; check the provider's rules about allowed targets.
- Budget the cost per page before recommending it for a low-margin job.

## 3. Paid captcha solvers (2Captcha, CapSolver)
- Last resort when a captcha cannot be avoided by better behavior, a better IP or the stealth tools already in the stack.
- May violate the target site's terms; get the user's informed agreement first.
- Costs money per solve; add a hard cap in code so a loop cannot burn the budget.
- Re-check the providers' current pricing and supported captcha types before use.
