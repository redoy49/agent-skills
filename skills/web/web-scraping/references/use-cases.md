# Ready pipelines for common scraping services

Each pipeline: collect -> clean -> enrich with an LLM -> deliver. Use the tool ladder for the collection step and the pre-flight check in SKILL.md before starting. All of them should collect public business information only.

## Contents
1. Investor lead database
2. Website-less business finder
3. Hiring-signal lead generator
4. Data-as-a-service dataset
5. URL to business profile

---

## 1. Investor lead database
**Goal:** a ranked list of investors that match a specific startup.
**Sources:** investors' own sites (team and portfolio pages), public investor directories, public regulatory filings. Large commercial databases usually forbid scraping; use their official paid API instead.
**Fields:** firm or investor name, focus sectors, stage, ticket size, geography, website, public contact page, notable portfolio.
**Pipeline:**
1. Scrape the sources into JSON Lines.
2. Normalize names and de-duplicate (same firm listed on several directories).
3. LLM classification into stage / sector / geography with a fixed schema.
4. LLM match score (1 to 10) against the client's startup brief, with a one-line reason per row.
5. Deliver a sheet sorted by score; keep source URLs for each row so every claim can be checked.
**Cautions:** use public firm contact pages rather than guessing or harvesting personal emails; flag rows where the data is old.

## 2. Website-less business finder
**Goal:** local businesses that have no real website, as leads for web design or development.
**Sources:** local business directories and listing sites that permit access, official map/places APIs (paid but allowed). Scraping map or social platforms directly usually breaks their terms.
**Pipeline:**
1. Choose a city and a business category.
2. Collect name, category, address, phone shown on the listing, website field.
3. Keep rows where the website is empty or only a social page link; verify by a quick check of the listed domain.
4. LLM drafts a short, specific first message per business type (for example menu and online orders for a restaurant, admission form and results page for a coaching centre).
5. Deliver the list and the drafts; the user sends manually in small batches.
**Cautions:** mass-sending triggers account bans and may breach anti-spam rules. Personalize and keep volume low.

## 3. Hiring-signal lead generator
**Goal:** companies that are hiring for web or development work right now, who are therefore warm leads.
**Sources:** open job boards that allow access. Large job sites (LinkedIn, Indeed) are heavily protected and restrictive; avoid them at first.
**Pipeline:**
1. Scrape new postings on a schedule (see future improvements for scheduling).
2. Filter by keywords (React, Next.js, website, Shopify, WordPress) and exclude agencies and spam.
3. LLM scores fit by company size, role type and budget hints.
4. Alert the user quickly; speed to respond is the advantage.
**Cautions:** respect each board's terms; do not repost their listings.

## 4. Data-as-a-service dataset
**Goal:** a clean, regularly refreshed niche dataset sold to others.
**What creates value:** cleaning, de-duplication, consistent fields and freshness, not raw volume.
**Niche ideas:** public tender notices, startup grants and funding opportunities, directories of small online shops in one country, store lists by niche.
**Pipeline:** scrape -> clean and normalize -> version the dataset -> publish a sample and a changelog -> refresh monthly.
**Cautions:** collect public facts only; check the source's terms and any database rights before reselling; never include private personal data.

## 5. URL to business profile
**Goal:** give a URL, get a one-page profile.
**Pipeline:**
1. Fetch the home, about, services and contact pages (Scrapling; a light browser only if the pages are rendered by JavaScript).
2. Convert to Markdown and trim navigation and footers.
3. LLM extracts a fixed JSON schema: company name, what it sells, target customers, locations, public social links, public contact details, visible technology hints, signs of growth.
4. Validate that every extracted value appears in the page text; leave a field empty rather than guess.
5. Render a one-page profile (sheet row or PDF). For bulk orders, run a queue with a delay and a failure report.
**Cautions:** profile only what the site publishes; label the source URL and the fetch date.
