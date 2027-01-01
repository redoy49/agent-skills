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
3. **MacBook Window Frame (`.mac-win`) & Soft Linear Gradients:**
   - Wrap terminal previews and data visualizations in `.mac-win` (3 round macOS dots `#FF5F56`, `#FFBD2E`, `#27C93F` + linear-gradient `.mac-head` + `.mac-body`).
   - **Never** put harsh flat solid boxes inside flow diagrams; always use soft linear gradients (`.grad-mint`, `.grad-peach-soft`, `.grad-lav-soft`, `.grad-mint-solid`).
4. **Vector Charts (`Apache ECharts 6` + `AntV G2 5`):**
   - For rich benchmark/analytics visuals inside `.mac-win` cards, use **Apache ECharts 6** (`renderer: 'svg'`, `animation: false`) for **Rounded-Corner Doughnut**, **Customized Radar**, **Metric Gauge**, and **Chord** diagrams, or **AntV G2 5** for **Liquid Water-Wave** metrics (`animate: false`).
5. **Visual Flow, Zero-Gap Flex Balance & Fonts:**
   - Use `.vflow`, `.sms-cmp`, alternating `.issue` / `.issue.lav-card`, `.pgnum-v2` (`76px`), and `.phead` + `.pbody` (`justify-content: space-between`) so pages never leave large blank bottom gaps **without** inventing filler text.
   - Default to `SolaimanLipi` (`'Inter','Solaiman',sans-serif`), or use Google Fonts (`Tiro Bangla` + `Hind Siliguri` + `Plus Jakarta Sans` + `JetBrains Mono`) when requested. Run a `/humanizer` pass on all prose.

## Pipeline & QA

1. Copy `assets/fonts/SolaimanLipi.ttf` and `assets/fonts/SolaimanLipi-Bold.ttf` into `fonts/` next to the HTML file.
2. Load `references/design-system.css` verbatim into `<style>`, plus the `IDEA_BULLET_URI` rule from `references/components.md`.
3. Every `font-family` declaration must end in `,'Solaiman'`.
4. Render with Playwright/Chromium (using `width='210mm'`, `height='297mm'`, `print_background=True`, `prefer_css_page_size=True`).
5. Run the bounding-rect overflow check (`contentBottom <= footTop`) on every `.page` and visually inspect every rendered page PNG before presenting the final PDF.
