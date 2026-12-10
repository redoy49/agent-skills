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
2. **Custom SVG Icon Set (`ICONS_V2` in `references/components.md`):**
   - **`Idea01Icon`** (AnimateIcons / Hugeicons, MIT License): used both as custom list bullets (`ul.bl li::before` via UTF-8 SVG data URI) and inside `.why-row` / `.why-ic` takeaway banners.
   - **`MessageCircleIcon`** (`chat`) & **`AccountSmallIcon`** (`user`, static print-safe paths without `<animate>` / `stroke-dashoffset`).
   - Additional stroke-only icons: `globe`, `server`, `code`, plus all original `ICONS` (`money`, `shield`, `target`, `bolt`, `search`, `mail`, `alert`, `tick`, `arrow`).
   - Keep the MIT / Lucide / Feather / Hugeicons attribution comment in generated HTML.
3. **Visual Flow & Comparison Components:**
   - **4-Step Visual Flow Diagram (`.vflow`):** Connected `.vstep` cards with circular `.vic` icon badges and `.varr` arrow connectors.
   - **Side-by-Side Comparison Cards (`.sms-cmp`):** Plain (`.sms-box`) vs Branded (`.sms-box.good`) cards.
   - **Alternating Issue Cards:** Alternate `.issue` (`--peach`) and `.issue.lav-card` (`--lav`) so consecutive modules never look monotonous.
   - **2-Column Lists & Sub-Boxes:** `.bl2` for compact 2-column bullet lists and `.split2` + `.subbox` for paired sub-lists.
4. **Full-Page Balance & `/humanizer` Prose Pass:**
   - Eliminate awkward bottom whitespace by pairing each page with a `.why-row` takeaway, `.vflow` diagram, or 3-step `.tl` onboarding roadmap on the final page.
   - Keep Bangla prose natural and human (strip excessive em-dashes and promotional puffery).

## Pipeline & QA

1. Copy `assets/fonts/SolaimanLipi.ttf` and `assets/fonts/SolaimanLipi-Bold.ttf` into `fonts/` next to the HTML file.
2. Load `references/design-system.css` verbatim into `<style>`, plus the `IDEA_BULLET_URI` rule from `references/components.md`.
3. Every `font-family` declaration must end in `,'Solaiman'`.
4. Render with Playwright/Chromium (using `width='210mm'`, `height='297mm'`, `print_background=True`, `prefer_css_page_size=True`).
5. Run the bounding-rect overflow check (`contentBottom <= footTop`) on every `.page` and visually inspect every rendered page PNG before presenting the final PDF.
