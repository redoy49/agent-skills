# Anti-bot playbook

Goal: stay unnoticed first, escalate second, stop third. Anti-bot systems update often, so a method that worked last month can fail today. Always test on the real target.

## Contents
1. Confirm you are actually blocked
2. Prevention: look and behave like a real user
3. Escalation order
4. Login and sessions
5. Captchas
6. Know when to stop

---

## 1. Confirm you are actually blocked
Challenge pages often return HTTP 200 with a large HTML body, so a status check alone will miss them and you will save junk. Detect challenges by content, for example text such as "Just a moment", "Verifying you are human", "Attention Required", "Access denied", or markers like `challenge-platform` / `cf-chl` in the HTML, plus a check that the fields you expect are present. Treat 403, 429 and 503 as signals too. For 429, honor the `Retry-After` header.

Also check that the data is not simply loaded by JavaScript after the page loads (an empty-looking page is not always a block).

## 2. Prevention: look and behave like a real user
- Use a real browser build (installed Chrome) rather than a bare HTTP client when the site needs it; keep browser and driver versions current.
- Keep the request rate human-like: random delays, low concurrency, no sudden bursts. Most bans come from rate, not from tooling.
- Reuse sessions and cookies instead of starting fresh every request.
- Do not hit the same endpoint thousands of times in a row; spread requests across sections and time.
- Headed mode (visible browser) sometimes passes where headless does not. Test both.
- IP reputation matters as much as the tool: datacenter and CI IPs get blocked far more than home or mobile connections. If results differ between your laptop and a server, the IP is the likely cause.
- Cache what you already fetched so you never request a page twice.

## 3. Escalation order
1. Slow down and add jitter; re-test.
2. Scrapling StealthyFetcher.
3. nodriver (best live Cloudflare result in the benchmark we checked).
4. Patchright (if the flow is Playwright-based).
5. Camoufox (only for strict fingerprint checks).
6. browser-use for an unknown flow.
7. Improve the IP situation (see future improvements: residential proxies).
8. A paid API or solver (see future improvements), only with the user's agreement.
After each step, re-run on a small sample (5 to 10 URLs) before scaling.

## 4. Login and sessions
- Automate login only on accounts the user owns, and only on sites whose terms allow automation. Do not scrape behind a login on platforms that forbid it.
- Prefer logging in once by hand, saving the session (Playwright storage state or cookies) to a file, and reusing it. Repeated scripted logins look suspicious and can lock accounts.
- Never hardcode passwords. Use environment variables or a secrets manager. Never commit session files or secrets to a repository, especially a public one.
- Use one account per scraper process and low request rates; accounts get flagged faster than anonymous visitors.
- If a captcha or two-factor prompt appears during login, pause and let the user complete it manually, then continue with the saved session.

## 5. Captchas
- **Avoid first.** Most captchas appear only when the visitor looks automated (see section 2). Fixing behavior and IP removes many of them.
- Some stealth tools include a Turnstile solver (for example Scrapling's stealth fetcher). Using one that is already part of the stack is fine.
- Paid captcha-solving services are a future improvement, not part of the default build. If one is truly needed, tell the user it may violate the site's terms, get their agreement, and keep usage minimal.
- Do not build bulk captcha-farming, account-creation or credential-stuffing tools. Do not use these techniques against sites for fraud, spam or to evade bans after being told no.

## 6. Know when to stop
Stop and report to the user instead of escalating further when:
- The site's terms or robots.txt disallow the activity.
- You keep getting blocked after the ladder and a slower rate.
- The data requires bypassing authentication you do not have permission to use.
- The data is personal information of private individuals.
Offer alternatives: official API, a data vendor, manual collection of a small sample, or a different source with the same information.
