---
name: paperforge
description: Upgraded reusable visual design system ("Orange Report v2") for building polished multi-page Bangla/English PDF proposals, ebooks, audit reports, and playbooks as HTML+Chromium. Preserves every core token, gradient, border, shadow, SolaimanLipi mixed-script rule, brand theming helper, and component from `pdf-design` while adding the Solid Bento Cover (with Classic Road Cover fallback), #5 Specular Glass PDF cards, #2 Shadow-XS, #3 Frosted Glass (Web-only), MacBook `.mac-win`/`.mac-cmd` frames, Lucide/Feather icons, ECharts 6 / AntV G2 SVG charts, seamless table column borders, and zero-gap page balance QA.
---

# PaperForge — PDF Design System v2 ("Orange Report")

An upgraded, non-destructive evolution of the **Orange Report** design system for turning Bangla/English proposals, ebooks, guidelines, and audit reports into polished, publication-grade multi-page PDFs.

**Golden rule:** Preserve all core tokens from `references/design-system.css` (`--orange: #FF5A28`, `--pnavy: #2D2B6B`, `--peach`, `--lav`, `--bd`, `--sh`, `--radius: 16px`, `--pad-x: 56px`, and `SolaimanLipi` font fallback) without inventing dark/black boxes or left-border accent strips.

## Cover Options (Primary + Fallback)

1. **Primary Default — Solid Bento Cover (`.cover.geo-cover`):**
   - Geometric square-grid + dot texture (`geo-grid`, `geo-sq-accent`) on `--orange` (`#FF5A28`) — no crop marks or horizontal lines cutting across Bangla glyphs.
   - Top header with full-round circular company logo (`sd-logo-round`, `border-radius: 50%`, `object-fit: cover`) + year pill, elevated white summary banner (`cv-sub-card`) + circular arrow button, 7-module Bento Showcase (`cv-bento` + `.bgrid` alternating `.bitem` / `.bitem.lav` / `.bitem.wide`), and bottom Creator Attribution Card (`cv-author` with `AccountSmallIcon`).
2. **Fallback — Classic Road Cover (`.cover`, in `references/components.md` `## Cover page`):**
   - Use when a simpler editorial/audit cover is preferred: solid `--orange` bleed with subtle dot texture, pill tag top-left + year top-right, large bold white display title + white CTA pill with orange circular arrow, light off-white winding road SVG illustration at the bottom, and bottom-right metadata block.

## Core Design Systems & Upgrades

1. **Card Systems — PDF Specular Glass Default, Shadow-XS & Solid Frosted Glass (Web):**
   - **PDF Default (`#5` Specular Glass):** Use `.card-peach`, `.card-lav`, `.card-amber`, `.card-mint`, `.card-white` (3-stop opaque linear gradients + white specular rim + soft colored elevation) and `#FFFFFF` `.mac-body`. Never use undefined `.glass-*`, `.page-ambient`, `backdrop-filter`, or Bento Double-Bezel shells in Chromium PDF prints.
   - **Companion Defaults:** Use `.card-shadow-xs` (`Borderless Shadow-XS`, with `.peach`/`.lav`/`.amber`/`.mint`) for clean minimal layouts, and `.card-frosted` (`Solid Frosted Glass`) **strictly for Web/HTML UIs** (never inside PDF print).
2. **Chips Gotcha, Numbering & Tables:**
   - **`.chip` visibility fix:** A `.chip` (`var(--chip)` lavender fill) placed on top of a `.card-lav` / `--lav` card blends invisibly unless it keeps `border:1px solid rgba(45,43,107,.16)`. Set `.chip.solid` to `border-color:transparent`.
   - **Numbering:** Every numbered item (issue #, step #, chart row #) is always a **filled solid `--orange` circle** (`border-radius: 50%`, white bold text, `'Inter Display','Inter','Solaiman'`) — never a rounded square or plain text.
   - **Tables & Pills:** Apply table header gradients to `tr.thead-row` (not per `<th>`), keep vertical column borders (`.tw th + th` and `.tw td + td`), use full `border-radius: 999px` on `.pill`/`.chip`, and keep `.pbody` `justify-content: flex-start; gap: 12px` + `.tl { gap: 10px }`.
3. **MacBook Window Frame (`.mac-win` & `.mac-win.mac-cmd` — Terminal / Code / Prompts ONLY):**
   - Use `.mac-win` (3 round macOS dots `#FF5F56`, `#FFBD2E`, `#27C93F` + linear-gradient `.mac-head`) **strictly** for CLI terminal output, code blocks, config snippets, and AI prompt cards — never for charts. Use `.mac-win.mac-cmd` for compact command blocks inside cards.
4. **Icon Set & Vector Charts (`Apache ECharts 6` + `AntV G2 5`):**
   - Use **Lucide** (`lucide.dev`, ISC) and **Feather** (`feathericons.com`, MIT) `24x24` stroke-only icons (`stroke-width: 2`, `fill="none"`) alongside `ICONS_V2` (`Idea01Icon`, `MessageCircleIcon`, `AccountSmallIcon`). Never use emoji. Keep MIT/Lucide/Feather/Hugeicons attribution in generated HTML.
   - Place **Apache ECharts 6** (`renderer: 'svg'`, `animation: false`) and **AntV G2 5** (`type: 'liquid'` with `#FFFFFF` label text on orange fill) inside `.card-peach`, `.card-lav`, or `.card-white`. Keep visuals higher than prose and chart headers free of badge chips (`Doughnut`, `Radar`, `Gauge`, `Chord`, `G2 Wave`). On Doughnuts, use `radius: ['36%', '58%']`, `overflow: 'none'`, `fontWeight: 500`, `textBorderWidth: 0`.

## Theming (Switching Brand Colors)

Default to orange (`#FF5A28`) + purple-navy (`#2D2B6B`) unless a different brand color is requested. When switching:
- Swap only `--orange` (primary accent: headers, pills, buttons, circle badges, cover) and `--pnavy` (secondary accent: chip text/icons, a deeper desaturated tone in the same or paired family).
- Keep `--ink`, `--muted`, `--radius`, spacing, and semantic severity colors (`--crit`, `--med`, `--low`) unchanged.
- Regenerate 3-stop Specular Glass card surfaces with `tint_specular()` so new colors match `#5` Specular Glass without alpha/magenta print bugs:

```python
def tint_specular(hex_color, border_alpha=0.15, shadow_alpha=0.16):
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    mix = lambda f: f"#{round(r*f + 255*(1-f)):02x}{round(g*f + 255*(1-f)):02x}{round(b*f + 255*(1-f)):02x}"
    return (
        f"background:linear-gradient(155deg,#FFFFFF 0%,{mix(0.08)} 52%,{mix(0.15)} 100%);"
        f"border:1px solid rgba(255,255,255,.95);"
        f"box-shadow:0 0 0 1px rgba({r},{g},{b},{border_alpha}),0 1px 2px rgba(20,33,61,.04),"
        f"0 8px 20px -6px rgba({r},{g},{b},{shadow_alpha}),inset 0 1.5px 0 #FFFFFF;"
    )
```

## Fonts, Scale & Mixed-Script Rule

- **Default stack:** `Inter` / `Inter Display` + bundled `SolaimanLipi` (`assets/fonts/SolaimanLipi.ttf` 400 + `SolaimanLipi-Bold.ttf` 700, `size-adjust:106%`). Optional Google Fonts (`Tiro Bangla` + `Hind Siliguri` + `Plus Jakarta Sans` + `JetBrains Mono`) only when requested.
- **Per-glyph fallback rule:** Mixed strings like `"5 মিনিট"` or `"Conversion রিভিউ"` resolve per character. Every `font-family` declaration must end in `,'Solaiman'` so Bangla words do not silently fall back to mismatched/thin system fonts (`FreeSans`, `Noto`).
- **A4 Geometry & 8px Scale:** Page `794×1122px` (`@page{size:210mm 297mm;margin:0}`), `--pad-x: 56px`, footer `32px` from bottom (`1px solid rgba(20,33,61,.1)`), spacing multiples of `8px` (`8, 12, 16, 24, 32, 48, 56`), page title `31px`, subtitle `12px`, `h3.sec` `15px` + `8×8px` orange square, card title `14–18px`, body `12–13px` (never `<11px`), captions `11–11.5px`, `.pgnum-v2` watermark `76px` (`135px` `.pgnum` legacy fallback). Run `/humanizer` on prose.

## Pipeline & QA

1. Copy `assets/fonts/SolaimanLipi.ttf` and `SolaimanLipi-Bold.ttf` into `fonts/` next to the HTML file.
2. Read `references/design-system.css` with `.lstrip("\ufeff")` (UTF-8 BOM guard so `:root` tokens never break) into `<style>`, plus `IDEA_BULLET_URI` from `references/components.md`.
3. Render **strictly** with Playwright/Chromium — **never** `weasyprint` or `wkhtmltopdf` (they break `SolaimanLipi` + linear gradients):
   ```python
   from playwright.sync_api import sync_playwright
   with sync_playwright() as p:
       b = p.chromium.launch()
       pg = b.new_page()
       pg.goto("file:///.../report.html")
       pg.pdf(path="out.pdf", width="210mm", height="297mm",
              print_background=True, prefer_css_page_size=True)
       b.close()
   ```
4. Verify `document.fonts` when pairing Google Fonts, run a bounding-rect overflow check (`contentBottom <= footTop`) on every `.page`, and visually inspect every rendered page PNG before presenting the final PDF.

## Master Prompt (Copy-Ready)

```text
Use the PaperForge skill (`skills/design/paperforge`) and `/humanizer` to design and render a polished, visual-first A4 PDF (`794×1122px`) for [TOPIC / AUDIENCE / LANGUAGE: Bangla+English].

1. Cover & Flow: Use the Solid Bento Cover (`.cover.geo-cover` with circular logo, summary banner, 7-module Bento showcase, and creator footer) by default — or Classic Road Cover (`.cover`) if a minimal editorial cover fits better — plus `.pgnum-v2` (`76px`) on inner pages.
2. Card & Component Rules: Use `#5` Specular Glass (`.card-peach`, `.card-lav`, `.card-amber`, `.card-mint`, `.card-white`) as the PDF card default and `#2` `.card-shadow-xs` for clean inner tiles; keep `.chip` `1px` borders on `.card-lav`, solid `--orange` circle numbers, `.tw` gradient headers with vertical column borders, and `.mac-win` / `.mac-win.mac-cmd` strictly for terminal/code/prompt blocks (never charts).
3. Visuals & Typography: Favor charts/diagrams over walls of text using `Apache ECharts 6` (`renderer: 'svg'`, rounded Doughnut `radius: ['36%', '58%']`, `overflow: 'none'`, no badge chips in chart headers) or `AntV G2 5` Liquid Wave, `Lucide`/`Feather` `24x24` stroke icons (zero emoji), bundled `SolaimanLipi` (`'Inter','Solaiman',sans-serif`) across all mixed-script text, and `tint_specular()` if a custom brand hex is requested.
4. Build & Verify: Strip UTF-8 BOM from CSS (`.lstrip("\ufeff")`), render strictly via Playwright/Chromium (never `weasyprint`/`wkhtmltopdf`), verify `overflow: False` (`contentBottom <= footTop`) on every page, and visually inspect every rendered page PNG before delivering the final PDF.
```
