# agent-skills

My personal agent skills — one folder per skill, written for **Antigravity IDE** first
(Gemini-CLI lineage) and portable to **Hermes Agent**.

Each skill is plain markdown. No build step, no package manager: a skill is a folder
with a `SKILL.md`; the agent reads its `description` to decide when to load it.

## Layout

```
skills/<category>/<skill-name>/
├── SKILL.md              # required: YAML frontmatter (name + description) + body
├── assets/               # optional: fonts, images, and static binary assets
├── templates/            # optional: files copied into a project (rules, docs)
├── references/           # optional: bulky docs, CSS, and component snippets
└── scripts/              # optional: helpers the skill tells the agent to run
```

`<category>` is loose (`web`, `media`, `automation`, ...) — it exists so 20 skills stay
readable, not so anything discovers them. Antigravity discovers a skill by
`<skills-root>/<skill-name>/SKILL.md`, so install flattens the category.

## Index

| Skill | Category | Trigger (when the agent loads it) | Ships |
|---|---|---|---|
| [`nextjs-production-stack`](skills/web/nextjs-production-stack/SKILL.md) | web | any Next.js App Router work: new project, feature, page/route, form, auth, DB schema, tests, Vercel deploy | `templates/AGENTS.md` project rule |
| [`web-scraping`](skills/web/web-scraping/SKILL.md) | web | scraping, crawling, data extraction, browser-automation bots, bypassing blocks, or turning a URL into structured data | `references/` + `scripts/` |
| [`pdf-design`](skills/design/pdf-design/SKILL.md) | design | building polished multi-page Bangla/English PDF reports as HTML+Chromium (audit reports, ebooks, proposals, playbooks) | `assets/fonts/` + `references/` |
| [`paperforge`](skills/design/paperforge/SKILL.md) | design | publication-grade Orange Report v2 PDFs: Bento cover (Road cover fallback), Specular Glass (`.card-*`) PDF default, Shadow-XS, Frosted Web-only, `.mac-win`/`.mac-cmd`, Lucide/Feather icons, ECharts 6 / AntV G2 charts, `tint_specular()` theming, `SolaimanLipi` mixed-script guard | `assets/fonts/` + `references/` |
| [`codewarden`](skills/dev/codewarden/SKILL.md) | dev | setting up or auditing `Biome`, `ESLint`, `Ruff`, `tsc`, `husky`+`lint-staged`, CI, `ocr`, `CodeRabbit`, optional `Kodus AI`, `agy-fast`, `rtk`, and `trace-mcp` | `templates/` + `scripts/doctor.mjs` |

<!-- add a row per new skill; keep the Trigger column short and concrete -->

## Install

```bash
# Antigravity (global, all projects)
./install.sh skills/web/nextjs-production-stack
./install.sh skills/design/paperforge

# Antigravity (project only, shared with the team via VCS)
./install.sh skills/web/nextjs-production-stack .agents/skills
./install.sh skills/design/paperforge .agents/skills

# Hermes Agent
cp -r skills/web/nextjs-production-stack ~/AppData/Local/hermes/skills/
cp -r skills/design/paperforge ~/AppData/Local/hermes/skills/
```

After a **global** install, restart Antigravity once — new skill directories are
discovered at app start. Content edits to an existing skill need no restart.

`templates/` files are **not** installed by the agent: copy `templates/AGENTS.md`
to `<project>/AGENTS.md` and fill in the placeholders.

## Master Prompts

### PaperForge — PDF Generation Master Prompt

```text
Use the PaperForge skill (`skills/design/paperforge`) and `/humanizer` to design and render a polished, visual-first A4 PDF (`794×1122px`) for [TOPIC / AUDIENCE / LANGUAGE: Bangla+English].

1. Cover & Flow: Use the Solid Bento Cover (`.cover.geo-cover` with circular logo, summary banner, 7-module Bento showcase, and creator footer) by default — or Classic Road Cover (`.cover`) if a minimal editorial cover fits better — plus `.pgnum-v2` (`76px`) on inner pages.
2. Card & Component Rules: Use `#5` Specular Glass (`.card-peach`, `.card-lav`, `.card-amber`, `.card-mint`, `.card-white`) as the PDF card default and `#2` `.card-shadow-xs` for clean inner tiles; keep `.chip` `1px` borders on `.card-lav`, solid `--orange` circle numbers, `.tw` gradient headers with vertical column borders, and `.mac-win` / `.mac-win.mac-cmd` strictly for terminal/code/prompt blocks (never charts).
3. Visuals & Typography: Favor charts/diagrams over walls of text using `Apache ECharts 6` (`renderer: 'svg'`, rounded Doughnut `radius: ['36%', '58%']`, `overflow: 'none'`, no badge chips in chart headers) or `AntV G2 5` Liquid Wave, `Lucide`/`Feather` `24x24` stroke icons (zero emoji), bundled `SolaimanLipi` (`'Inter','Solaiman',sans-serif`) across all mixed-script text, and `tint_specular()` if a custom brand hex is requested.
4. Build & Verify: Strip UTF-8 BOM from CSS (`.lstrip("\ufeff")`), render strictly via Playwright/Chromium (never `weasyprint`/`wkhtmltopdf`), verify `overflow: False` (`contentBottom <= footTop`) on every page, and visually inspect every rendered page PNG before delivering the final PDF.
```

## Writing the next skill

1. `mkdir -p skills/<category>/<skill-name>` and add `SKILL.md`.
2. Frontmatter, exactly two required fields:
   ```yaml
   ---
   name: motion-video           # lowercase, hyphens, matches the folder name
   description: Use when ...    # the TRIGGER — this is what the agent reads every turn
   ---
   ```
   `description` is the whole game: state what the skill does **and** the concrete
   situations that should load it ("Figma export", "After Effects", "scroll-driven
   hero"). A vague description is a skill that never fires.
3. Body = procedure the agent cannot already do well. Keep **under ~200 lines**;
   push depth into `references/`, helpers into `scripts/`. Delete any line that does
   not change behavior ("be careful", "use best practices", "run this mentally").
4. If the skill needs a file next to the user's code (a rule, a config, a doc),
   ship it in `templates/` and tell the agent to copy it — never write outside the
   skill at install time.
5. Register it: one new row in the **Index** table above.
6. `./install.sh skills/<category>/<skill-name>` and test it in a fresh chat by
   prompting the trigger sentence, not the skill name.

### Skill vs rule

- **Skill** (`SKILL.md`) — loaded on demand, chosen by `description`. Global install
  is fine: it costs only its description line until it fires.
- **Rule** (`AGENTS.md` / `GEMINI.md`) — always on, scoped to a directory. Because
  it is always on, keep it small, put it at the **project root**, and never install
  one globally unless it applies to every project you own.
