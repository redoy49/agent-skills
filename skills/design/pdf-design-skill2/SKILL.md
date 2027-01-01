---
name: pdf-design-skill2
description: Upgraded reusable visual design system ("Orange Report v2") for building polished multi-page Bangla/English PDF proposals, ebooks, audit reports, and playbooks as HTML+Chromium. Preserves every core token, gradient, border, shadow, SolaimanLipi font rule, and component from `pdf-design` while adding the Solid Bento Cover (geometric square grid, round company logo, 7-module bento showcase, creator portfolio/GitHub attribution card), AnimateIcons `Idea01Icon` bullet & highlight badges, static `MessageCircleIcon` and `AccountSmallIcon` SVGs, visual 4-step horizontal flow diagrams (`.vflow`), side-by-side comparison cards (`.sms-cmp`), alternating `--peach`/`--lav` issue cards, and zero-gap page balance QA.
---

# PDF Design System v2 — "Orange Report + Bento Cover"

An upgraded, non-destructive evolution of the **Orange Report** design system (`pdf-design`) for turning Bangla/English proposals, ebooks, guidelines, and audit reports into polished, publication-grade multi-page PDFs.

**Golden rule:** Preserve all core tokens from `references/design-system.css` (`--orange: #FF5A28`, `--pnavy: #2D2B6B`, `--peach`, `--lav`, `--bd`, `--sh`, `--radius: 16px`, `--pad-x: 56px`, and `SolaimanLipi` font fallback) without inventing dark/black boxes or left-border accent strips.

## What's New in `pdf-design-skill2` (Additive Upgrades)

1. **Solid Bento Cover (`.cover.geo-cover`):**
   - Geometric square-grid + dot texture (`geo-grid`, `geo-sq-accent`) on `--orange` (`#FF5A28`) — no crop marks or horizontal lines cutting across Bangla glyphs.
   - Top header with full-round circular company logo (`sd-logo-round`, `border-radius: 50%`, `object-fit: cover`) + year pill.
   - Solid white elevated summary banner (`cv-sub-card`) + circular arrow button.
   - 7-module Bento Showcase (`cv-bento` + `.bgrid` alternating `--peach` `.bitem` and `--lav` `.bitem.lav` + `.bitem.wide`).
   - Bottom Creator Attribution Card (`cv-author`) with `AccountSmallIcon` and clickable portfolio/GitHub pills.
2. **Icon Set (`Lucide` / `Feather` + `ICONS_V2` in `references/components.md`):**
   - Use **Lucide** (`lucide.dev`, ISC) and **Feather** (`feathericons.com`, MIT) `24x24` stroke-only icons (`stroke-width: 2`, `fill="none"`) across cards, diagrams, and technical UIs alongside `Idea01Icon`, `MessageCircleIcon`, and `AccountSmallIcon`.
   - Keep the MIT / Lucide / Feather / Hugeicons attribution comment in generated HTML.
3. **MacBook Window Frame (`.mac-win` & `.mac-win.mac-cmd` — Terminal / Code / Prompts ONLY):**
   - Use `.mac-win` (3 round macOS dots `#FF5F56`, `#FFBD2E`, `#27C93F` + linear-gradient `.mac-head`) **strictly** for CLI terminal output, code blocks, config snippets, and AI prompt cards — never for charts.
   - Use `.mac-win.mac-cmd` for compact 3-dot command blocks nested inside content cards.
4. **Card Systems — PDF Specular Glass Default, Borderless Shadow-XS, Solid Frosted Glass (Web) & Table Borders:**
   - **PDF Default (Specular Glass):** Use `.card-peach`, `.card-lav`, `.card-amber`, `.card-mint`, `.card-white` (3-stop opaque linear gradients + white specular rim + soft colored elevation) and `#FFFFFF` `.mac-body`. Never use undefined `.glass-*`, `.page-ambient`, `backdrop-filter`, or Bento Double-Bezel shells in Chromium PDF prints.
   - **Companion Defaults:** Use `.card-shadow-xs` (`Borderless Shadow-XS`, with `.peach`/`.lav`/`.amber`/`.mint`) for clean minimal layouts, and `.card-frosted` (`Solid Frosted Glass`) **strictly for Web/HTML UIs** (never inside PDF print).
   - Apply table header gradients to `tr.thead-row` (not per `<th>`), include vertical column borders (`.tw th + th` and `.tw td + td`), use full `border-radius: 999px` on `.pill`/`.chip`, and keep `.pbody` `justify-content: flex-start; gap: 12px` + `.tl { gap: 10px }` for tight, consistent spacing.
5. **Vector Charts (`Apache ECharts 6` + `AntV G2 5`):**
   - Place **Apache ECharts 6** (`renderer: 'svg'`, `animation: false` — Rounded Doughnut, Radar, Gauge, Chord) and **AntV G2 5** (`type: 'liquid'` water-wave with `#FFFFFF` label text on orange fill) inside `.card-peach`, `.card-lav`, or `.card-white` chart cards. Keep visuals higher than prose.
   - Keep chart headers clean — do **not** add chart-type badge chips (`Doughnut`, `Radar`, `Gauge`, `Chord`, `G2 Wave`). On Doughnut charts, use `radius: ['36%', '58%']`, `overflow: 'none'`, `fontWeight: 500`, and `textBorderWidth: 0` so multi-digit labels stay crisp and untruncated.
6. **Visual Flow, Zero-Gap Balance & Fonts (`SolaimanLipi` Default + Google Fonts Opt):**
   - Use `.vflow`, `.sms-cmp`, alternating `.issue` / `.issue.lav-card`, `.pgnum-v2` (`76px`), and `.phead` + `.pbody` (`justify-content: flex-start`) so pages stay balanced without inventing filler text.
   - Keep `SolaimanLipi` (`assets/fonts/SolaimanLipi.ttf` + `SolaimanLipi-Bold.ttf`, `'Inter','Solaiman',sans-serif`) as the primary default font rule. Optionally pair Google Fonts (`Tiro Bangla` + `Hind Siliguri` + `Plus Jakarta Sans` + `JetBrains Mono`) when requested. Run a `/humanizer` pass on all prose.

## Pipeline & QA

1. Copy `assets/fonts/SolaimanLipi.ttf` and `assets/fonts/SolaimanLipi-Bold.ttf` into `fonts/` next to the HTML file.
2. Read `references/design-system.css` with `.lstrip("\ufeff")` (UTF-8 BOM guard so `:root` tokens never break) into `<style>`, plus the `IDEA_BULLET_URI` rule from `references/components.md`.
3. For the default `SolaimanLipi` font stack, every `font-family` declaration must end in `,'Solaiman'` (when using the optional Google Fonts pairing, verify loaded families via `document.fonts`).
4. Render with Playwright/Chromium (using `width='210mm'`, `height='297mm'`, `print_background=True`, `prefer_css_page_size=True`).
5. Run the bounding-rect overflow check (`contentBottom <= footTop`) on every `.page` and visually inspect every rendered page PNG before presenting the final PDF.
