# Reusable components (copy-ready)

Load `design-system.css` into a `<style>` block first. Everything below
assumes those classes/variables already exist. Swap only the text/data in
these snippets — keep every class name, tag, and inline style untouched.

Shared icon helper (Python, used to generate the inline SVGs below):

```python
def svg(path, color="#fff", s=18, sw=2):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-linejoin="round">{path}</svg>')

ICONS = {
 'money':  '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.6"/><path d="M6 12h.01M18 12h.01"/>',
 'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
 'bolt':   '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
 'search': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
 'mail':   '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 'chat':   '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
 'alert':  '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h.01"/>',
 'tick':   '<path d="M5 12l5 5 9-10"/>',
 'user':   '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
 'arrow':  '<path d="M5 12h14M13 6l6 6-6 6"/>',
}
```
Add new icons in the same style (24×24 viewBox, stroke only, no fill) rather
than switching to a different icon set.

## Page shell (every content page)

```python
def foot(n):
    return (f'<div class="foot"><span>{{BRAND}} | {{REPORT_TITLE}}</span>'
            f'<span>গোপনীয় | পৃষ্ঠা {n}</span></div>')

def head(n, title, subtitle):
    return (f'<div class="pgnum">{n:02d}</div><div class="inner">'
            f'<div class="title">{title}</div><div class="sub">{subtitle}</div>'
            f'<div class="bar"></div>')
```
```html
<div class="page">{{head(N, "Page Title", "One-line subtitle")}}
  ... page content here ...
</div>{{foot(N)}}</div>
```
`.inner` is absolutely positioned (56px top, 80px bottom) so content simply
flows inside it; `.foot` is pinned to the bottom independently.

## Stat tile row (4-up headline numbers)

```html
<div class="stats">
  <div class="stat"><b>21</b><span>Label under the number</span></div>
  <div class="stat"><b>10.7 MB</b><span>Another metric</span></div>
  <div class="stat"><b>139</b><span>Another metric</span></div>
  <div class="stat"><b>105 / 110</b><span>Another metric</span></div>
</div>
```

## Severity donut + legend panel

```python
import math
C = 2*math.pi*56
data = [("Critical", 2, "#B3261E"), ("High", 5, "#FF5A28"),
        ("Medium", 8, "#B98500"), ("Low", 6, "#2F8F6B")]
segs = ""; off = 0
for name, v, c in data:
    L = v/total*C
    segs += (f'<circle cx="80" cy="80" r="56" fill="none" stroke="{c}" '
             f'stroke-width="24" stroke-dasharray="{L-2.5:.2f} {C-L+2.5:.2f}" '
             f'stroke-dashoffset="{-off:.2f}" transform="rotate(-90 80 80)"/>')
    off += L
donut = (f'<svg width="160" height="160" viewBox="0 0 160 160">{segs}'
          f'<text x="80" y="84" text-anchor="middle" font-family="Inter Display,Inter,Solaiman" '
          f'font-weight="800" font-size="35" fill="#14213D">{total}</text>'
          f'<text x="80" y="104" text-anchor="middle" font-family="Solaiman,Inter" '
          f'font-size="12" fill="#4A5365">items label</text></svg>')
legend = "".join(f'<div class="lg"><i style="background:{c}"></i><span>{n}</span><em>{v}</em></div>'
                  for n, v, c in data)
```
```html
<div class="sev">{{donut}}<div class="legend"><h4>Panel heading</h4>{{legend}}
  <p>One-line takeaway sentence.</p>
</div></div>
```

## Quick-win solid-orange banner (3 columns)

```html
<div class="win"><h4>Banner heading</h4><div class="g">
  <div><b>5 min</b><span>caption</span></div>
  <div><b>30 min</b><span>caption</span></div>
  <div><b>1 hr</b><span>caption</span></div>
</div></div>
```

## 3-up icon risk/feature cards

```html
<div class="risks">
  <div class="card risk"><div class="ic">{{svg(ICONS['money'])}}</div>
    <h5>Card title</h5><p>Short description.</p></div>
  <div class="card risk"><div class="ic">{{svg(ICONS['shield'])}}</div>
    <h5>Card title</h5><p>Short description.</p></div>
  <div class="card risk"><div class="ic">{{svg(ICONS['target'])}}</div>
    <h5>Card title</h5><p>Short description.</p></div>
</div>
```

## Current-vs-target progress bar

```html
<div class="size"><h3 class="sec">Section heading</h3>
  <div class="row"><span class="lb">Current</span>
    <div class="tr"><div style="width:100%;background:#FF5A28"></div></div>
    <span class="val">10.7 MB</span></div>
  <div class="row"><span class="lb">Target</span>
    <div class="tr"><div style="width:18.7%;background:#2F8F6B"></div></div>
    <span class="val">2 MB or less</span></div>
  <p>One-line note on how to get there.</p>
</div>
```

## Numbered finding/issue card (the core content block)

```python
CAT_ICON = {'Security':'shield','Revenue':'money','Performance':'bolt',
            'SEO':'search','Marketing':'target'}  # extend per report's own categories

def issue(n, title, severity, severity_color, category, stat_value, stat_caption,
          time_label, impact_text, fix_text):
    # time_label is only shown inline in the meta row when the big stat box
    # (stat_value/stat_caption) is showing something OTHER than the fix time
    # itself — e.g. a real business number like "BDT 24,000". If the stat box
    # IS the fix time (no other number available for that finding), leave the
    # inline time_label out and just show the time inside the stat box.
    time_html = f'<span>Est. time: {time_label}</span>' if time_label else ''
    return f'''<div class="issue"><div class="ihead"><div class="num">{n:02d}</div>
<div class="mid"><div class="ih">{title}</div>
<div class="meta"><span class="pill" style="background:{severity_color}">{severity}</span>
<span class="chip">{svg(ICONS[CAT_ICON[category]],'#2D2B6B',14,2.2)}{category}</span>{time_html}</div></div>
<div class="stat2"><b>{stat_value}</b><span>{stat_caption}</span></div></div>
<div class="kv imp" style="margin-top:8px"><b>Impact</b><span>{impact_text}</span></div>
<div class="fix"><div class="kv"><b>Fix</b><span>{fix_text}</span></div></div></div>'''
```
Severity colors: Critical `#B3261E`, High/default `#FF5A28`, Medium `#B98500`,
Low `#2F8F6B`. The `.stat2` box is the single most important number for that
finding — a real stat if the content has one (a dollar figure, a size, a
count), otherwise the time-to-fix.

## 2×2 "more details" icon-list grid

```python
def icon_list_card(icon, title, items):
    lis = "".join(f"<li>{x}</li>" for x in items)
    return (f'<div class="card"><h4>{svg(ICONS[icon], "#2D2B6B", 16, 2.2)}{title}</h4>'
            f'<ul class="bl">{lis}</ul></div>')
```
```html
<div class="more2">
  {{icon_list_card('alert', 'Category title', ['point one', 'point two', 'point three'])}}
  {{icon_list_card('search', 'Category title', ['point one', 'point two'])}}
</div>
```
(`.more2` is a 2-column grid — use 2 or 4 cards, not an odd number.)

## Plain bulleted "what's already good" card

```html
<div class="card good"><ul class="bl">
  <li>Good point one</li><li>Good point two</li>
  <li>Good point three</li><li>Good point four</li>
</ul></div>
```

## Horizontal time/magnitude bar chart

```python
rows_html = "".join(
    f'<div class="r"><span class="n">{num}</span><span class="l">{label}</span>'
    f'<div class="tr"><div style="width:{max(minutes/max_minutes*100,3):.1f}%;'
    f'background:{color}"></div></div><span class="v">{display_value}</span></div>'
    for num, label, minutes, display_value, color in rows
)
```
```html
<div class="card tchart">
  <div class="tot"><h4>Chart heading</h4>
    <span class="chip">{{svg(ICONS['bolt'],'#2D2B6B',14,2.2)}}Total: ~N hours</span></div>
  {{rows_html}}
</div>
```

## 3-step horizontal timeline / roadmap

```python
def step(n, title, count_chip, time_chip, tasks, result_text):
    tasks_html = "".join(f"<li>{t}</li>" for t in tasks)
    return f'''<div class="step"><div class="nn">{n:02d}</div><div class="card">
<h4>{title}</h4><div class="chips"><span class="chip solid">{count_chip}</span>
<span class="chip">{time_chip}</span></div>
<ul class="bl">{tasks_html}</ul><div style="height:8px"></div>
<div class="res"><b>Outcome</b>{result_text}</div></div></div>'''
```
```html
<div class="tl">
  {{step(1,"Today","7 tasks","1-2 hrs",[...],"Outcome sentence.")}}
  {{step(2,"This week","6 tasks","7 days",[...],"Outcome sentence.")}}
  {{step(3,"This month","5 tasks","30 days",[...],"Outcome sentence.")}}
</div>
```
`.tl` is always a 3-column grid with a connecting gradient line through the
number circles (`.tl::before`). If a roadmap needs a different number of
steps, adjust `grid-template-columns` and the `.tl::before` `right:` calc
accordingly — everything else stays the same.

## Plan/action table

```html
<div class="tw"><table>
  <tr><th>When</th><th>Work</th><th>Outcome</th></tr>
  <tr><td class="when">Today<small>1-2 hrs</small></td>
      <td>Task list, one paragraph.</td>
      <td class="res">Outcome, short.</td></tr>
  <!-- more rows -->
</table></div>
```
(`th` = solid orange header row; `td` = lavender card-colored rows with a
hairline divider — this is the one place the lavender gradient is used as a
flat fill rather than its usual top-to-white gradient look, which is fine.)

## Orange callout / "why" box

```html
<div class="why"><p>One short, bold paragraph — the single most important
takeaway on the page.</p></div>
```

## Contact card

```html
<div class="card contact" style="margin-top:16px">
  <div class="nm">Full Name<small>Optional role/tagline</small></div>
  <div class="its">
    <div class="it"><div class="ic2">{{svg(ICONS['mail'],'#2D2B6B',16,2.2)}}</div>
      <div><span class="k">Email</span><a href="mailto:...">address@example.com</a></div></div>
    <div class="it"><div class="ic2">{{svg(ICONS['chat'],'#2D2B6B',16,2.2)}}</div>
      <div><span class="k">WhatsApp</span><a href="https://wa.me/...">number</a></div></div>
  </div>
</div>
```

## Cover page

```python
road_svg = '''<svg class="road" width="794" height="560" viewBox="0 563 794 560" xmlns="http://www.w3.org/2000/svg">
<path fill="#F5F5F3" d="M0,935 C190,890 410,835 572,796 C616,785 600,771 556,769 C640,760 720,744 794,732 C742,748 682,760 624,771 C690,779 746,796 726,832 C690,892 566,990 452,1123 L0,1123 Z"/>
<g transform="translate(140 1086) scale(1.5) translate(-108 -1076)">
<ellipse cx="112" cy="1076" rx="46" ry="6" fill="#14213D" opacity=".14"/>
<g fill="#14213D"><circle cx="116" cy="1006" r="8"/><rect x="108" y="1015" width="16" height="30" rx="5"/>
<path d="M110 1042 L106 1076 L113 1076 L118 1050 L124 1076 L131 1076 L126 1042Z"/></g></g>
</svg>'''
```
```html
<div class="page cover"><div class="dots"></div>
  <div class="tag">Report type label</div>
  <div class="year">20<b>26</b></div>
  <div class="ttl">
    <div class="b">First display</div>
    <div class="b">line, bold</div>
    <div class="m"><span>Accent-weight</span> closing words</div>
  </div>
  <div class="url">source-or-subject.example</div>
  <div class="cta">One-line summary stat<i>{{svg(ICONS['arrow'],'#fff',16,2.4)}}</i></div>
  {{road_svg}}
  <div class="who">
    <span>Prepared for</span><b>Client / Company</b>
    <span>Prepared by</span><b>Author Name</b>
    <span>Date</span><b>DD Month YYYY</b>
  </div>
</div>
```
The road illustration's walking-figure `<g transform="translate(140 1086)
scale(1.5) ...">` scale factor can be nudged (1.3–1.8 works) to balance the
figure's size against how much title text is on the page — everything else
in the SVG stays as-is.

## Final HTML assembly + render

```python
html = f'<!doctype html><html lang="bn"><head><meta charset="utf-8">' \
       f'<style>{CSS}</style></head><body>{cover}{p2}{p3}...{pN}</body></html>'
```
Then render with Playwright as described in `SKILL.md`'s pipeline section,
check overflow with the bounding-rect measurement pass, export PNGs per page
with `pdftoppm`, and visually review every page before calling it done.


---

# pdf-design-skill2 Additions (All New Icons & Components)

## Extended Icon Set (with Custom User SVGs & AnimateIcons/Hugeicons)

> Third-party notices: `Idea01Icon` is from AnimateIcons / Hugeicons (https://animateicons.in) by Avijit Dey (@avijit07x), MIT License, based on Lucide (ISC), Feather (MIT), and Hugeicons (`@hugeicons/core-free-icons`, MIT). Keep attribution in generated HTML comments.

```python
ICONS_V2 = {
    **ICONS,
    # Updated static MessageCircleIcon & AccountSmallIcon
    'chat':   '<path d="m3 20l1.3-3.9C1.976 12.663 2.874 8.228 6.4 5.726c3.526-2.501 8.59-2.296 11.845.48c3.255 2.777 3.695 7.266 1.029 10.501S11.659 20.922 7.7 19z"/>',
    'user':   '<path d="M6 19v-1c0 -2.21 1.79 -4 4 -4h4c2.21 0 4 1.79 4 4v1"/><path d="M12 11c-1.66 0 -3 -1.34 -3 -3c0 -1.66 1.34 -3 3 -3c1.66 0 3 1.34 3 3c0 1.66 -1.34 3 -3 3Z"/>',
    # Idea01Icon (static print-safe SVG paths)
    'idea':   '<path d="M8 16.4998C6.7725 15.4011 6 13.7768 6 11.9998C6 8.68605 8.68629 5.99976 12 5.99976C15.3137 5.99976 18 8.68605 18 11.9998C18 13.7768 17.2275 15.4011 16 16.4998"/><path d="M12 11.9998V16.4998"/><path d="M9.5 18.9998H14.5"/><path d="M10.5 21.4998H13.5"/><path d="M3.5 11.9998H2.5M5.98438 5.97632L5.23438 5.23022M18.0195 5.97632L18.7695 5.23022M21.5 11.9998H20.5M12 2.49976V3.49976"/>',
    'globe':  '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    'server': '<rect x="3" y="4" width="18" height="6" rx="2"/><rect x="3" y="14" width="18" height="6" rx="2"/><path d="M7 7h.01M7 17h.01"/>',
    'code':   '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
}
```

## Idea01Icon Custom List Bullets

Inject this CSS rule after `design-system.css` to replace plain orange dots (`ul.bl li::before`) with the `Idea01Icon` lightbulb SVG:

```python
from urllib.parse import quote

IDEA_BULLET_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" '
    'stroke="#FF5A28" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M8 16.4998C6.7725 15.4011 6 13.7768 6 11.9998C6 8.68605 8.68629 5.99976 12 5.99976C15.3137 5.99976 18 8.68605 18 11.9998C18 13.7768 17.2275 15.4011 16 16.4998"/>'
    '<path d="M12 11.9998V16.4998"/><path d="M9.5 18.9998H14.5"/><path d="M10.5 21.4998H13.5"/>'
    '<path d="M3.5 11.9998H2.5M5.98438 5.97632L5.23438 5.23022M18.0195 5.97632L18.7695 5.23022M21.5 11.9998H20.5M12 2.49976V3.49976"/>'
    '</svg>'
)
IDEA_BULLET_URI = "data:image/svg+xml;utf8," + quote(IDEA_BULLET_SVG)
# ul.bl li{padding-left:19px}
# ul.bl li::before{width:12px;height:12px;top:3px;left:0;border-radius:0;background:url("...") no-repeat center/contain;}
```

## Highlight `.why` Banner with `Idea01Icon` Badge

```python
def why_box(text, mt=14):
    return (
        f'<div class="why" style="margin-top:{mt}px"><div class="why-row">'
        f'<div class="why-ic">{svg(ICONS_V2["idea"], "#fff", 18, 2.1)}</div>'
        f'<p>{text}</p></div></div>'
    )
```

## Visual 4-Step Horizontal Flow Diagram (`.vflow`)

```python
def vflow(nodes):
    parts = []
    for idx, (ic, title, sub) in enumerate(nodes):
        parts.append(
            f'<div class="vstep"><div class="vic">{svg(ICONS_V2[ic], "#2D2B6B", 13, 2.2)}</div>'
            f'<b>{title}</b><span>{sub}</span></div>'
        )
        if idx < len(nodes) - 1:
            parts.append(f'<div class="varr">{svg(ICONS_V2["arrow"], "#FF5A28", 14, 2.4)}</div>')
    return f'<div class="vflow">{"".join(parts)}</div>'
```

## Side-by-Side Comparison Cards (`.sms-cmp`)

```html
<div class="sms-cmp">
  <div class="sms-box">
    <div class="sms-head">
      <span class="sms-sender">Plain Sender</span>
      <span class="sms-tag plain">Before / Standard</span>
    </div>
    <div class="sms-msg">Standard message text.</div>
  </div>
  <div class="sms-box good">
    <div class="sms-head">
      <span class="sms-sender">BRANDED SENDER</span>
      <span class="sms-tag brand">After / Branded</span>
    </div>
    <div class="sms-msg">Branded message text.</div>
  </div>
</div>
```

## Alternating Issue Card (`.issue.lav-card`) & 2-Column Sub-Boxes (`.split2`)

Add `lav-card` alongside `issue` (`<div class="issue lav-card">`) on alternating modules to prevent visual monotony. Use `.bl2` for 2-column bullet lists and `.split2` + `.subbox` for paired sub-lists inside a card.

## Solid Bento Cover with Geometric Square Grid, Round Logo & Creator Attribution (`.cover.geo-cover`)

```html
<div class="page cover geo-cover">
  <div class="geo-grid"></div>
  <div class="geo-sq-accent"></div>

  <div class="cv-top">
    <div class="sd-badge">
      <img class="sd-logo-round" src="assets/logo_round.png" alt="Logo">
      <div class="sd-text">
        <b>Company Name</b>
        <span>Registration / Tagline</span>
      </div>
    </div>
    <div class="cv-year-pill">Proposal • 2026</div>
  </div>

  <div class="cv-hero">
    <div class="cv-kicker">Category Kicker</div>
    <div class="cv-title">Main Headline<br>Second Line</div>
    <div class="cv-sub-card">
      <p><span>Summary:</span> One-line overview of modules</p>
      <div class="cv-sub-arrow">{{svg(ICONS_V2['arrow'], '#fff', 18, 2.4)}}</div>
    </div>
  </div>

  <div class="cv-bento">
    <div class="cv-bento-head">
      <b>Ecosystem Overview</b>
      <span>Badge Count</span>
    </div>
    <div class="bgrid">
      <!-- 6 standard .bitem (alternate .bitem and .bitem.lav) + 1 .bitem.lav.wide -->
    </div>
  </div>

  <div class="cv-author">
    <div class="cv-author-left">
      <div class="cv-author-ic">{{svg(ICONS_V2['user'], '#FF5A28', 19, 2.2)}}</div>
      <div>
        <span>PDF Designed &amp; Crafted By</span>
        <b>Author Name</b>
        <small>Role / Title</small>
      </div>
    </div>
    <div class="cv-author-links">
      <a class="cv-link-pill primary" href="https://example.com">{{svg(ICONS_V2['globe'], '#fff', 13, 2.2)}}Portfolio</a>
      <a class="cv-link-pill" href="https://github.com/user">{{svg(ICONS_V2['code'], '#2D2B6B', 13, 2.2)}}GitHub</a>
    </div>
  </div>

  <div class="cv-foot">
    <div>Address line</div>
    <div><b>website.com</b> • Phone</div>
  </div>
</div>
```

---

# v2.1–v2.3 Additions: MacBook Windows, PDF-Safe Cards, Lucide/Feather & ECharts / AntV G2

## MacBook-Style Window Card (`.mac-win` & `.mac-win.mac-cmd` — Terminal / Code / Prompts ONLY)

Use `.mac-win` **exclusively** for CLI terminal output previews, code snippets, config previews, and AI prompt examples. Do **not** wrap charts or data graphs inside `.mac-win` — charts belong inside clean `.card-peach` / `.card-lav` / `.card-white` containers:

```html
<!-- Standard Preview Card -->
<div class="mac-win">
  <div class="mac-head">
    <div class="mac-dots">
      <i style="background:#FF5F56"></i>
      <i style="background:#FFBD2E"></i>
      <i style="background:#27C93F"></i>
    </div>
    <span class="mac-title">command or config.yaml</span>
    <span class="chip solid" style="font-size:9.5px;line-height:1.5">Preview</span>
  </div>
  <div class="mac-body">
    <!-- Terminal lines, code, or prompts ONLY -->
  </div>
</div>

<!-- Compact Mini Command Snippet (inside step/setup cards) -->
<div class="mac-win mac-cmd">
  <div class="mac-head">
    <div class="mac-dots">
      <i style="background:#FF5F56"></i>
      <i style="background:#FFBD2E"></i>
      <i style="background:#27C93F"></i>
    </div>
    <span class="mac-title">powershell • snippet</span>
  </div>
  <div class="mac-body"><code>winget install ...</code></div>
</div>
```

## Card Systems (Specular Glass PDF Default, Shadow-XS & Frosted Web)

- **PDF Default (`.card-peach`, `.card-lav`, `.card-amber`, `.card-mint`, `.card-white`):** 3-stop opaque pastel linear gradient + `1px` white specular rim + colored depth shadow (0% Chromium PDF pink/alpha bug).
- **Minimal Default (`.card-shadow-xs` + `.peach`/`.lav`/`.amber`/`.mint`):** Zero-border subtle elevation over off-white surfaces.
- **Web/HTML Default (`.card-frosted`):** Solid Frosted Glass (`backdrop-filter: blur(14px)`) over mesh backgrounds — **never** use in PDF exports.

## Lucide / Feather Icon Guidance (`24x24` stroke-only)

Prefer **Lucide** (`lucide.dev`, ISC) and **Feather** (`feathericons.com`, MIT) stroke-only SVGs (`stroke-width="2"`, `fill="none"`) for UI, CLI, git, security, and infrastructure cards (`shield`, `zap`, `cpu`, `terminal`, `git-branch`, `git-commit`, `layers`, `database`, `lock`, `credit-card`, `users`, `alert-triangle`, `check-circle`). Never use flat dark solid rectangles, `.glass-*`, `.page-ambient`, or `backdrop-filter` in PDFs — use the default Specular Glass card classes above.

## Seamless Tables with Vertical Column Borders (`.tw`)

Use `tr.thead-row` and `tr.tbody-row` / `tr.tbody-row.alt` so multi-column table headers share one smooth orange gradient while `.tw th + th` and `.tw td + td` draw crisp column dividers.

## Chart Libraries (Apache ECharts 6 SVG + AntV G2 Liquid)

Load `echarts@6` (for `chord`, `radar`, `gauge`, and `borderRadius` rounded doughnut) and `@antv/g2@5` (for `type: 'liquid'` water-wave diagrams) inside `.card-peach` / `.card-lav` / `.card-white` cards. Keep chart headers clean (never add `Doughnut` / `Radar` / `Gauge` badge chips). Always set `renderer: 'svg'` and `animation: false` in ECharts, keep Gauge `radius: '74%'`–`'78%'`, and use `#FFFFFF` centered text inside filled orange Liquid Water-Wave circles:

```javascript
// Rounded-corner Doughnut (ECharts — crisp medium-weight labels, untruncated)
const chart = echarts.init(el, null, { renderer: 'svg' });
chart.setOption({
  animation: false,
  series: [{
    type: 'pie',
    radius: ['36%', '58%'],
    itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
    label: { show: true, formatter: '{c}', overflow: 'none', fontSize: 10.5, fontWeight: 500, color: '#14213D', textBorderWidth: 0 },
    labelLine: { length: 6, length2: 5 },
    data: [...]
  }]
});

// Radar / Gauge / Chord (ECharts 6)
// Use `type: 'radar'`, `type: 'gauge'` (radius: '74%'), or `type: 'chord'` with `animation: false`.

// Liquid Water Wave (AntV G2 5)
const g2 = new G2.Chart({ container: el, autoFit: true, renderer: new G2.Renderer() });
g2.options({ type: 'liquid', data: 0.87, animate: false, style: { outlineBorder: 4, outlineDistance: 6 } });
g2.render();
```

## CSS BOM Guard & Optional Google Fonts Pairing

Strip UTF-8 BOM before injecting CSS so `:root` tokens never break on Windows (`css = Path('design-system.css').read_text(encoding='utf-8').lstrip('\ufeff')`). Keep `SolaimanLipi` as the default primary Bangla font; when a project explicitly requests web fonts, add:

```html
<link href="https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Tiro+Bangla&display=swap" rel="stylesheet">
```
