---
name: pdf-design
description: Exact reusable visual design system (colors, fonts, cards, chips, icons, cover page, charts, timeline, tables) for building polished multi-page Bangla/English PDF reports as HTML+Chromium. Use this for ANY PDF deliverable that should look like a professional branded report — audit reports, ebooks, guidelines, proposals, whitepapers, playbooks, case studies, one-pagers — whenever the person wants a "professional", "eye-catching but consistent", "branded", or "report-style" PDF, or asks to reuse/match a previous PDF's look. Always check this skill before writing any CSS for a PDF from scratch; it documents exact hex colors, gradients, border/shadow values, the SolaimanLipi Bangla font fix, and ready-to-copy HTML component snippets so the output matches pixel-for-pixel instead of being redesigned from memory each time.
---

# PDF Design System — "Orange Report"

A complete, battle-tested design language for turning a long Bangla/English
report into a polished, professional multi-page PDF. It was built and
refined (through several real feedback rounds) for a website-audit report
and is meant to be reused as-is for other long-form PDFs: ebooks, audit
reports, guidelines, proposals, whitepapers, etc.

**Golden rule: reuse these exact values. Don't redesign from scratch, and
don't "improve" the palette/spacing/fonts unless the person explicitly asks
for a visual change.** If the content is different (a different report,
different sections), adapt the *content* and *page count* freely — but keep
the colors, fonts, card styles, borders, shadows, icons and spacing exactly
as specified here.

## When to use this

Use this skill for any multi-page PDF that should look like a designed
report rather than a plain document: audit reports, ebooks, guidelines,
proposals, whitepapers, playbooks, case studies, course handouts, one-pagers.
Also use it whenever the person says things like "professional", "eye-catching
but consistent", "same design as before", "branded report", or uploads/refers
to a previous PDF built with this system.

If the task is a simple Word/plain document instead, use the `docx` skill —
this skill is specifically for the HTML→Chromium→PDF "designed report" path.

## How the PDF actually gets built (pipeline)

1. Write **one** self-contained HTML file: a `<style>` block (copy
   `references/design-system.css` verbatim as your starting point, then only
   add new component classes as needed — never edit the existing values) plus
   a `<body>` made of `<div class="page">...</div>` blocks, one per page.
2. Render it to PDF with Playwright/Chromium (headless), NOT weasyprint/wkhtmltopdf
   (they don't render the Bangla font + CSS gradients reliably):
   ```python
   from playwright.sync_api import sync_playwright
   with sync_playwright() as p:
       b = p.chromium.launch()
       pg = b.new_page()
       pg.goto('file:///.../report.html')
       pg.pdf(path='out.pdf', width='210mm', height='297mm',
              print_background=True, prefer_css_page_size=True)
       b.close()
   ```
3. **Always QA before showing the person a page count / final file:**
   - Run a measurement pass with `page.evaluate(...)` comparing each
     `.page`'s last content element's bottom offset against `.foot`'s top
     offset. If content bottom > footer top, it overflows — tighten
     spacing (padding/margin/gap), never shrink body text below ~11px.
   - Render every page to PNG (`pdftoppm -r 90 -png out.pdf v`) and actually
     look at each page image before presenting the PDF.
4. Iterate on content/layout, re-render, re-check overflow, repeat.

## Fonts — read this before touching any font-family

- **Latin / numerals / display:** `Inter` (body/UI) and `Inter Display`
  (big bold numbers, headline display text).
- **Bangla script:** `SolaimanLipi` (bundled in `assets/fonts/`), loaded via
  `@font-face` as family name `Solaiman`, regular (400) + bold (700), with
  `size-adjust:106%` so its x-height visually matches Inter.
- **The one rule that matters:** every single `font-family` declaration
  must end in `,'Solaiman'` — even ones that look Latin-only. Report content
  constantly mixes scripts in one string ("5 মিনিট", "ও Conversion রিভিউ",
  "অর্ধেক দিন"). Browsers fall back **per-glyph**, so:
  - `font-family:'Inter Display','Inter'` → the Bangla *word* in that string
    silently renders in whatever random system font is installed, visibly
    clashing with the rest of the document. This exact bug happened on the
    cover title and on every big "time to fix" stat number — confirmed by
    zooming into the rendered PDF — and was fixed by adding the fallback.
  - `font-family:'Inter Display','Inter','Solaiman'` → correct: Latin/digits
    stay in Inter Display, Bangla glyphs automatically fall back to
    SolaimanLipi, everything matches.
  - Body default is already `'Inter','Solaiman',sans-serif` — fine as-is.
- Never use a generic installed Bangla font (FreeSans, Noto, etc.) if
  SolaimanLipi is available — FreeSans renders Bangla noticeably thinner/
  less polished than SolaimanLipi at the same size.

## Color tokens (CSS variables — copy exactly)

```css
--orange:#FF5A28;        /* primary brand/accent color — headers, pills, CTAs */
--orange-tint:#FFE9E1;   /* ghost page-number watermark only */
--ink:#14213D;            /* default text color */
--muted:#4A5365;          /* secondary/caption text */
--pnavy:#2D2B6B;          /* text+icon color inside lavender chips */
--chip:#EEE9FF;           /* lavender chip fill */
--peach: linear-gradient(#ffede6 0%, #fff 62%);  /* primary emphasis card bg */
--lav:   linear-gradient(#eee9ff 0%, #fff 62%);  /* secondary/support card bg */
--bd: 1px solid rgba(20,33,61,.08);   /* every card/box border */
--sh: 0 1px 2px rgba(20,33,61,.06);   /* every card/box shadow (xs) */
--crit:#B3261E;  --med:#B98500;  --low:#2F8F6B;  /* severity accent colors (High/solid orange itself = --orange) */
--radius:16px;    /* card corner radius (12px for small nested boxes) */
--pad-x:56px;      /* page left/right margin */
```

**Hard rules:**
- **Never** use a solid black/near-black background for any box (this was
  explicitly rejected). Dark backgrounds only ever appear as the solid
  `--orange` fill (e.g. the "why" callout, the table header row, the quick-
  wins banner) — never navy/black.
- **Never** add a colored left-border "accent strip" to cards or to the page
  edge (also explicitly rejected in favor of the clean card+shadow look).
- Every card/box gets `border:var(--bd)` + `box-shadow:var(--sh)` — this
  "xs shadow + 1px low-opacity border" combo *is* the signature look. Don't
  substitute heavier shadows or stronger borders.
- Two card fills only: `--peach` for the primary/emphasis cards on a page,
  `--lav` for secondary/supporting cards. Pick whichever makes sense for
  the new content's role (primary finding vs. supporting detail) — don't
  invent a third gradient.

## Theming — using a different brand color while keeping the format

The default theme is orange (`#FF5A28`) + purple-navy (`#2D2B6B`). **Don't
switch theme colors unless the person asks for a different brand color** —
default to orange+purple-navy. When they do ask (e.g. "use blue for this
ebook", "match our brand green"), keep every structural rule above (card
borders/shadow, radius, chip border fix, icon style, numbering, font,
spacing, severity colors, page anatomy) exactly the same and only swap these
two tokens:

- `--orange` → the new **primary accent** (pills, solid banners, buttons,
  icon-fill circles, cover background, table header, severity-High color).
- `--pnavy` → the new **secondary accent** (chip text/icon color). Pick a
  deeper, slightly desaturated color that reads well as small bold text —
  doesn't have to be literally derived from the primary, it just needs to
  feel like it belongs to the same family (e.g. a deep teal next to a
  primary teal/blue, or a deep plum next to a primary pink).

Then regenerate the two pastel card gradients from those two tokens using a
~10–12% mix with white (this is how `--peach` and `--lav` were produced from
orange and purple-navy):

```python
def tint(hex_color, accent_fraction=0.11):
    """Light pastel gradient tint for a card background, in this system's style."""
    r = int(hex_color[0:2], 16); g = int(hex_color[2:4], 16); b = int(hex_color[4:6], 16)
    mix = lambda c: round(c * accent_fraction + 255 * (1 - accent_fraction))
    top = f'#{mix(r):02x}{mix(g):02x}{mix(b):02x}'
    return f'linear-gradient({top} 0%, #fff 62%)'

# --peach  = tint('FF5A28')  -> '#ffede6 0%, #fff 62%' (primary-family card bg)
# --lav    = tint('2D2B6B')  -> close to '#eee9ff 0%, #fff 62%' (secondary-family card bg)
```
The ratio is a starting point, not a strict formula — a 10–12% mix usually
lands in the right pastel range, but it's fine to nudge it a point or two if
the resulting tint looks too strong/weak against white. Keep everything else
(`--ink`, `--muted`, `--crit`, `--med`, `--low`, `--chip` base `#EEE9FF` can
also shift toward the new secondary family the same way, `--bd`, `--sh`,
`--radius`) unchanged — they're neutral/semantic, not brand-specific.

Do **not** re-derive `--crit`/`--med`/`--low` (severity red/amber/green) from
the new brand color — those carry meaning (critical/medium/low) and should
stay recognizable regardless of theme.

## Chips/pills — the one real gotcha

- `.pill` = solid color fill (severity color or orange), white bold text,
  fully rounded. Fine as-is, always has enough contrast.
- `.chip` = light lavender fill (`var(--chip)`), navy text — **must** have
  `border:1px solid rgba(45,43,107,.16)`. Without that border, a `.chip`
  placed on top of a `--lav` gradient card is *the same color as its own
  background* and becomes invisible (confirmed bug, fixed by adding the
  border). Always keep the border.
- `.chip.solid` = orange fill version of the same chip (task counts etc.);
  give it `border-color:transparent` so the border doesn't show against the
  solid orange.

## Icons

Inline stroke-only SVGs (`viewBox="0 0 24 24"`, `stroke-width 2–2.2`,
`fill="none"`, rounded caps/joins), never emoji. Two treatments:
- Small circle, solid orange fill, white icon — used for standalone "risk"/
  feature icons.
- Plain icon (navy `#2D2B6B`) inline inside a `.chip` next to its label text.

Keep a small shared set and reuse it: shield (security), money/taka
(revenue/finance), bolt (performance/speed), search (SEO), target
(marketing), mail, chat/WhatsApp, alert-triangle, check, user, arrow-right.
See `references/components.md` for the exact path data used.

## Numbering

Every numbered item (issue #, step #, chart row #) is a **filled circle**,
solid orange, white bold text, `font-family:'Inter Display','Inter','Solaiman'`
— never a rounded square or a plain number. Keep this consistent across
every numbered list in the document.

## Typography scale actually used

Page title 31px / page subtitle 12px (muted) / section header 15px bold with
an 8×8px orange square bullet before it (`h3.sec::before`) / card title
14–18px / body 12–13px / captions & labels 11–11.5px / cover display title
97px / cover subtitle 45px / ghost page-number watermark 135px in
`--orange-tint`. Numbers/stats get a bump: small stat 20–21px bold, medium
stat 31–32px bold, both `Inter Display` + Solaiman fallback.

## Spacing

Default to an 8px scale: 8, 16, 24, 32, 40, 48, 56. Page side margin is 56px
(`--pad-x`), content starts 56px from the top, footer sits 32px from the
bottom with a 1px top divider (`rgba(20,33,61,.1)`). Card internal padding
16px (24px for wider banner-style cards). Gaps between stacked sections:
16px.

## Page anatomy

- A4, `794×1122px` per page at the CSS pixel scale used here
  (`@page{size:210mm 297mm;margin:0}`), `.page{width:794px;height:1122px;
  position:relative;overflow:hidden;page-break-after:always}`.
- Every content page (not the cover): big ghost page-number top-right,
  title+subtitle+4px orange underline bar top-left, footer with brand/report
  name (left) and "confidential | page N" (right).
- Cover page: solid `--orange` full-bleed background, a very subtle dot-grid
  texture overlay, a pill "tag" top-left + year top-right, large bold white
  display title, a small white CTA pill ("N issues, N priority fixes"-style
  summary) with an orange circular arrow icon, a light off-white winding
  "road" illustration with a small walking silhouette in the lower portion,
  and a bottom-right "prepared for / prepared by / date" meta block. See
  `references/components.md` for the literal road SVG path and layout.

## Reusable components

Full ready-to-copy HTML+CSS snippets (stat tile, severity donut+legend,
quick-win banner, numbered issue card with the big right-aligned stat box,
2×2 icon-list "more details" grid, horizontal time/progress bar chart,
3-step horizontal timeline/roadmap with connecting gradient line, plan
table, contact card, cover page) are in `references/components.md`. Copy the
markup, swap only the text/data, keep every class and inline style as-is.

The full, exact stylesheet this was built from is in
`references/design-system.css` — load that file's contents into your
`<style>` block as the base, then append any new component classes a new
report needs (following the same variable names, border/shadow/radius
pattern) rather than starting over.

## Fonts folder

`assets/fonts/SolaimanLipi.ttf` (regular) and
`assets/fonts/SolaimanLipi-Bold.ttf` (bold) — copy these next to your HTML
file and `@font-face` them exactly as shown at the top of
`references/design-system.css`.
