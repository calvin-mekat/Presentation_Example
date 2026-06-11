---
id: "001"
type: research
title: "Team Data Dashboard — Release 1: Monday-Ready Interactive Team Dashboard"
status: ✅ Complete
created: "2026-06-11"
current_phase: "✅ Complete"
vision_source: /docs/vision/001-team-dashboard.md
target_release: 1
---

## Introduction

This research investigates the technical approaches needed to build a Flask + Chart.js team dashboard that reads from Excel and displays polished, dark-themed charts at projector resolution. The vision defines a straightforward stack (Python/Flask/Chart.js/pandas), so research focuses on the specific unknowns: dark theme styling for Chart.js, readable font sizing at 1080p projection distance, and org-tree visualization options for the stretch goal.

## Objectives

- Determine Chart.js best practices for dark navy backgrounds (font colors, grid lines, tooltip styling)
- Identify how to ensure chart labels remain readable when projected at 1920x1080
- Evaluate options for rendering an org/reporting-structure tree without native Chart.js tree support
- Confirm Python `webbrowser.open()` reliability on Windows for auto-launching the dashboard

## Research Phases

| Phase | Name | Status | Scope | Session |
|-------|------|--------|-------|---------|
| 1 | Foundation: Dark Theme & Auto-Open | ✅ Complete | Chart.js dark theme config; Python webbrowser.open() on Windows; Flask+Jinja2+Chart.js integration patterns | 2026-06-11 |
| 2 | Charts: Responsive Font Sizing at 1080p | ✅ Complete | Chart.js responsive font sizing; label readability at projector distance; best font sizes for 1920x1080 | 2026-06-11 |
| 3 | Stretch: Org Tree Visualization | ✅ Complete | Tree/hierarchy rendering options (CSS-based, D3.js, dedicated library); integration with existing Flask+Jinja2 setup | 2026-06-11 |

## Phase 1: Foundation: Dark Theme & Auto-Open

**Status:** ✅ Complete  
**Session:** 2026-06-11

### 1. Chart.js Dark Theme Configuration

Chart.js (v4.5.1) does **not** have a built-in "dark mode" toggle. Instead, you configure global defaults to achieve a dark theme. The key global properties are:

#### Global Color Defaults

```javascript
// Set these BEFORE creating any charts
Chart.defaults.color = '#e0e0e0';           // All text (labels, ticks, legend)
Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';  // Grid lines, borders
Chart.defaults.backgroundColor = 'rgba(255, 255, 255, 0.05)'; // Default dataset fill
```

**Key insight:** `Chart.defaults.color` (default: `#666`) controls ALL font colors globally — tick labels, legend labels, title text. Changing this single property makes all text readable on dark backgrounds.

`Chart.defaults.borderColor` (default: `rgba(0, 0, 0, 0.1)`) controls grid lines globally. Setting it to a subtle white/light value gives appropriate grid lines for dark backgrounds.

#### Grid Lines & Axes Configuration

```javascript
options: {
    scales: {
        x: {
            grid: {
                color: 'rgba(255, 255, 255, 0.08)',  // Grid lines
                tickColor: 'rgba(255, 255, 255, 0.15)' // Tick marks
            },
            border: {
                color: 'rgba(255, 255, 255, 0.2)'  // Axis border line
            },
            ticks: {
                color: '#e0e0e0'  // Inherits from Chart.defaults.color if not set
            }
        },
        y: {
            grid: {
                color: 'rgba(255, 255, 255, 0.08)'
            },
            border: {
                color: 'rgba(255, 255, 255, 0.2)'
            }
        }
    }
}
```

#### Tooltip Styling for Dark Theme

Default tooltip colors already work well on dark (black background, white text). For navy-themed coordination:

```javascript
Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15, 25, 35, 0.95)';
Chart.defaults.plugins.tooltip.titleColor = '#ffffff';
Chart.defaults.plugins.tooltip.bodyColor = '#e0e0e0';
Chart.defaults.plugins.tooltip.borderColor = 'rgba(255, 255, 255, 0.15)';
Chart.defaults.plugins.tooltip.borderWidth = 1;
Chart.defaults.plugins.tooltip.cornerRadius = 6;
Chart.defaults.plugins.tooltip.padding = 10;
```

#### Complete Dark Theme Initialization Pattern

```javascript
// dashboard-theme.js — run before any chart creation
(function() {
    Chart.defaults.color = '#e0e0e0';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';
    Chart.defaults.font.family = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif";
    Chart.defaults.font.size = 13;
    Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15, 25, 35, 0.95)';
    Chart.defaults.plugins.tooltip.borderColor = 'rgba(255, 255, 255, 0.15)';
    Chart.defaults.plugins.tooltip.borderWidth = 1;
    Chart.defaults.plugins.legend.labels.padding = 15;
})();
```

### 2. Canvas/Page Background — CSS vs Chart.js Plugin

**Answer: Use CSS, not Chart.js.** Chart.js renders on a transparent canvas — the dark background shows through from the parent container. The canvas background plugin is only needed when exporting charts as images.

```css
body {
    background-color: #0f1923;
    color: #e0e0e0;
}

.chart-container {
    background-color: #1a2634; /* slightly lighter card */
    border-radius: 8px;
    padding: 16px;
}

canvas {
    /* Canvas is transparent by default — inherits container background */
}
```

### 3. Python `webbrowser.open()` on Windows

#### Behavior Confirmed

| Aspect | Detail |
|--------|--------|
| Class used | `WindowsDefault` (type name: `'windows-default'`) |
| Browser selection | System default browser (Windows Settings > Default Apps) |
| Blocking? | **No** — returns immediately on Windows |
| Return value | `True` if browser launched |
| new=2 parameter | Opens in new tab if browser already running |

#### Flask Integration Pattern (Recommended)

Since `app.run()` blocks, schedule browser open before calling it:

```python
import webbrowser
import threading
from flask import Flask

app = Flask(__name__)

def open_browser():
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    threading.Timer(1.25, open_browser).start()
    app.run(host='127.0.0.1', port=5000, debug=False)
```

**Why `threading.Timer`?** `app.run()` blocks the main thread. The timer fires after Flask is ready to serve. 1-1.5 second delay is sufficient.

**Why `debug=False`?** With `debug=True`, Flask's reloader restarts the process, triggering `webbrowser.open()` twice. Alternative guard:

```python
if os.environ.get('WERKZEUG_RUN_MAIN') != 'true':
    threading.Timer(1.25, open_browser).start()
app.run(debug=True)
```

#### Reliability Assessment

- Highly reliable on Windows — uses native Windows API (`os.startfile()` under the hood)
- Works regardless of default browser (Edge, Chrome, Firefox)
- No known issues for localhost URLs on modern Windows
- `http://` scheme is required (not just `localhost:5000`)

### 4. Flask + Jinja2 + Chart.js Integration Pattern

#### Passing Python Data to JavaScript Charts

```python
# dashboard.py
@app.route('/')
def dashboard():
    df = pd.read_excel('team-data.xlsx')
    dept_counts = df['Department'].value_counts().to_dict()
    locations = df['Location'].value_counts().to_dict()
    
    return render_template('dashboard.html',
        departments=list(dept_counts.keys()),
        dept_counts=list(dept_counts.values()),
        locations=list(locations.keys()),
        location_counts=list(locations.values()),
        team_data=df.to_dict(orient='records')
    )
```

```html
<!-- templates/dashboard.html -->
<script>
    // Safe serialization via Jinja2's tojson filter
    const departments = {{ departments | tojson }};
    const deptCounts = {{ dept_counts | tojson }};
    const teamData = {{ team_data | tojson }};
    
    Chart.defaults.color = '#e0e0e0';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';
    
    new Chart(document.getElementById('deptChart'), {
        type: 'bar',
        data: {
            labels: departments,
            datasets: [{
                label: 'Headcount',
                data: deptCounts,
                backgroundColor: ['#36A2EB', '#FF6384', '#FFCE56', '#4BC0C0']
            }]
        }
    });
</script>
```

#### Key Points for Data Passing

| Technique | Usage | Security |
|-----------|-------|----------|
| `{{ var \| tojson }}` | Serializes Python object to JSON-safe JS literal | Auto-escapes HTML entities; safe against XSS |
| Inside `<script>` tags | Modern Flask/Jinja2 3.x handles safely | No additional `\| safe` filter needed |

#### CDN Script Tag (No Node.js Required)

```html
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.5.1/dist/chart.umd.min.js"></script>
```

UMD build auto-registers all chart types. `Chart` is available as a global — no import statements needed.

#### Recommended Project Structure

```
dashboard.py          # Flask app + entry point
team-data.xlsx        # Data source
requirements.txt      # flask, pandas, openpyxl
templates/
    dashboard.html    # Single page with all charts
static/
    css/style.css     # Dark theme styles
    js/theme.js       # Chart.js global defaults
    js/charts.js      # Chart creation functions
```

**Key Discoveries:**
- Chart.js has no built-in dark mode — use `Chart.defaults.color` (all text) and `Chart.defaults.borderColor` (all grids) for a 2-line dark theme foundation
- Canvas background should be CSS-only (transparent canvas inherits container background); Chart.js canvas background plugin only needed for image export
- `webbrowser.open()` uses `WindowsDefault` class on Windows, is non-blocking, and reliably opens system default browser via native Windows API
- Flask + webbrowser integration requires `threading.Timer(1.25, open_browser).start()` before `app.run()` since app.run() blocks; use `debug=False` or guard against werkzeug reloader to prevent double-open
- `{{ var | tojson }}` in Jinja2 is the safe, XSS-proof way to pass Python data into JavaScript chart configurations
- Chart.js UMD CDN build provides global `Chart` object with all chart types pre-registered — no Node.js or build tools needed
- Default tooltip styling already works well on dark themes; only minor adjustments needed for navy-themed coordination

| File | Relevance |
|------|-----------|
| `team-data.xlsx` | Existing Excel data source the dashboard will read |

**External Sources:**
- [Chart.js Global Colors](https://www.chartjs.org/docs/latest/general/colors.html)
- [Chart.js Configuration](https://www.chartjs.org/docs/latest/configuration/)
- [Chart.js Tooltip Styling](https://www.chartjs.org/docs/latest/configuration/tooltip.html)
- [Chart.js Font Config](https://www.chartjs.org/docs/latest/general/fonts.html)
- [Chart.js Axes Styling](https://www.chartjs.org/docs/latest/axes/styling.html)
- [Chart.js Canvas Background](https://www.chartjs.org/docs/latest/configuration/canvas-background.html)
- [Python webbrowser docs](https://docs.python.org/3.12/library/webbrowser.html)

**Gaps:** None  
**Assumptions:** Flask/pandas will be pip-installed before development; system default browser supports Chart.js 4.x; Chart.js 4.5.1 used via CDN

## Phase 2: Charts: Responsive Font Sizing at 1080p

**Status:** ✅ Complete  
**Session:** 2026-06-11

### Chart.js Font Configuration Architecture

Chart.js (v4.5.1) uses a hierarchical font system with three levels of control:

#### 1. Global Defaults (lowest priority)

```javascript
Chart.defaults.font.family = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif";
Chart.defaults.font.size = 14;        // default is 12 — too small for projection
Chart.defaults.font.weight = 'normal';
Chart.defaults.font.lineHeight = 1.2;
```

#### 2. Per-Element Overrides (mid priority)

| Element | Config Path | Notes |
|---------|-------------|-------|
| Chart title | `options.plugins.title.font` | Defaults `{weight: 'bold'}`, inherits size from global |
| Legend labels | `options.plugins.legend.labels.font` | Inherits from `Chart.defaults.font` |
| Tooltip title | `options.plugins.tooltip.titleFont` | **Requires getter function syntax** |
| Tooltip body | `options.plugins.tooltip.bodyFont` | **Requires getter function syntax** |
| Axis tick labels | `options.scales[id].ticks.font` | Scriptable — can vary per tick |

**Important:** Tooltip font overrides require a function:

```javascript
Chart.defaults.plugins.tooltip.titleFont = () => ({ size: 16, weight: 'bold', lineHeight: 1.2 });
Chart.defaults.plugins.tooltip.bodyFont = () => ({ size: 14, lineHeight: 1.3 });
```

#### 3. Scriptable Font Options (highest priority/dynamic)

```javascript
options: {
  scales: {
    x: {
      ticks: {
        font: function(context) {
          if (context.tick && context.tick.major) {
            return { weight: 'bold', size: 15 };
          }
          return { size: 14 };
        }
      }
    }
  }
}
```

### Font Size Recommendations for 1080p Projector at 3-5m

#### Calculation Basis

For a typical meeting room projector (80"–120" diagonal, 16:9):

| Screen Size | Pixel Pitch | Min at 3m | Min at 5m |
|-------------|-------------|-----------|-----------|
| 80" | 0.92 mm/px | ~22px | ~36px |
| 100" | 1.15 mm/px | ~18px | ~29px |
| 120" | 1.38 mm/px | ~15px | ~24px |

#### Grid Layout Constraint

With 6 charts in a 2×3 grid on 1920×1080:
- Each chart cell: ~640×540px (minus margins/padding)
- Actual chart canvas: ~580×460px after padding
- Limited pixel budget — font sizes must balance readability vs. chart data area

#### Final Recommended Font Sizes

| Element | Size | Weight | Rationale |
|---------|------|--------|-----------|
| Global default | 14px | normal | Safe minimum for all secondary text |
| Chart title | 18px | bold | Must be instantly identifiable from 5m |
| Axis tick labels | 14px | normal | Frequently referenced; grid lines provide context |
| Legend labels | 14px | normal | Color coding aids recognition |
| Tooltip title | 15px | bold | Hover-triggered, presenter is closer |
| Tooltip body | 14px | normal | Body text in transient overlay |
| Datalabels (if used) | 13px | bold | Directly on chart element — spatial context aids reading |

**Note:** Phase 1's recommendation of 13px base font is borderline insufficient — 14px is the safe minimum.

### Chart.js Responsive Behavior at Fixed 1920×1080

#### Critical Configuration

```javascript
options: {
  responsive: true,            // Default: true — resizes with container
  maintainAspectRatio: false,  // CRITICAL for grid cells — without it charts won't fill properly
  devicePixelRatio: 1,         // Optional: optimize for projector (skip HiDPI super-sampling)
}
```

#### Container Requirements

- Container must be `position: relative`
- Container must be dedicated to the chart (no sibling elements)
- Canvas size is controlled via container CSS, not canvas attributes

#### Recommended Grid Setup

```html
<style>
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-rows: repeat(2, 1fr);
  height: 100vh;
  width: 100vw;
  gap: 8px;
  padding: 8px;
}
.chart-cell {
  position: relative;
}
</style>
```

#### `devicePixelRatio` Consideration

When projecting from a HiDPI laptop, consider `devicePixelRatio: 1` to prevent unnecessary super-sampling. However, leave at default if the presenter views on laptop during preparation.

### Presentation-Mode Scaling Patterns

#### Pattern 1: Global Defaults (Recommended for this project)

```javascript
Chart.defaults.font.size = 14;
Chart.defaults.plugins.title.font = { size: 18, weight: 'bold' };
Chart.defaults.plugins.title.color = '#ffffff';
Chart.defaults.plugins.legend.labels.font = { size: 14 };
Chart.defaults.plugins.tooltip.titleFont = () => ({ size: 15, weight: 'bold' });
Chart.defaults.plugins.tooltip.bodyFont = () => ({ size: 14 });
```

Best for this project because: purpose-built for 1080p projector, no multi-device needs, simplest implementation.

#### Pattern 2: onResize Callback (Dynamic — not needed here)

```javascript
options: {
  onResize: function(chart, size) {
    const baseFontSize = Math.max(12, Math.round(size.width / 45));
    chart.options.plugins.title.font.size = baseFontSize + 4;
    chart.options.scales.x.ticks.font = { size: baseFontSize };
  }
}
```

#### Pattern 3: Breakpoint-Based (For dual laptop/projector)

```javascript
function getPresentationFontSizes() {
  const width = window.innerWidth;
  if (width >= 1920) return { base: 14, title: 18, tick: 14 };
  else if (width >= 1280) return { base: 12, title: 16, tick: 12 };
  else return { base: 11, title: 14, tick: 11 };
}
```

### chartjs-plugin-datalabels (Optional Enhancement)

For showing values directly on chart elements:

```html
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2"></script>
```

```javascript
Chart.register(ChartDataLabels);
options: {
  plugins: {
    datalabels: {
      color: '#e0e0e0',
      font: { size: 13, weight: 'bold' },
      formatter: (value) => value > 0 ? value : ''
    }
  }
}
```

### Complete Recommended Configuration

```javascript
// === PRESENTATION FONT CONFIGURATION ===
Chart.defaults.font.size = 14;
Chart.defaults.font.family = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif";
Chart.defaults.font.weight = 'normal';
Chart.defaults.color = '#e0e0e0';
Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';

Chart.defaults.plugins.title.display = true;
Chart.defaults.plugins.title.font = { size: 18, weight: 'bold' };
Chart.defaults.plugins.title.color = '#ffffff';
Chart.defaults.plugins.title.padding = { top: 8, bottom: 12 };

Chart.defaults.plugins.legend.labels.font = { size: 14 };
Chart.defaults.plugins.legend.labels.padding = 12;

Chart.defaults.plugins.tooltip.titleFont = () => ({ size: 15, weight: 'bold' });
Chart.defaults.plugins.tooltip.bodyFont = () => ({ size: 14 });
Chart.defaults.plugins.tooltip.padding = 10;
Chart.defaults.plugins.tooltip.cornerRadius = 4;

// Per-chart base options for grid layout
const chartBaseOptions = {
  responsive: true,
  maintainAspectRatio: false,
  layout: { padding: { top: 4, right: 8, bottom: 4, left: 8 } },
  scales: {
    x: { ticks: { font: { size: 14 }, maxRotation: 45, minRotation: 0 } },
    y: { ticks: { font: { size: 14 } } }
  }
};
```

**Key Discoveries:**
- Chart.js default font size is 12px — too small for projection; must override to at minimum 14px
- At 3-5m on a 100" screen, comfortable reading requires 14-18px body text and 18-22px titles
- `maintainAspectRatio: false` is critical for 2×3 grid layout — without it charts won't fill cells properly
- Tooltip font overrides require getter function syntax: `() => ({size: 14})` — direct object assignment doesn't work
- Chart.js has NO built-in "presentation mode" — Pattern 1 (global defaults at page load) is simplest and sufficient for fixed-resolution target
- `devicePixelRatio: 1` can optimize for projector output, preventing unnecessary HiDPI super-sampling
- chartjs-plugin-datalabels (CDN-available) enables showing values directly on chart elements

| File | Relevance |
|------|-----------|
| `docs/vision/001-team-dashboard.md` | Vision defining 1920×1080 projector target, 2×3 grid, viewing distance |

**External Sources:**
- [Chart.js Fonts](https://www.chartjs.org/docs/latest/general/fonts.html)
- [Chart.js Responsive](https://www.chartjs.org/docs/latest/configuration/responsive.html)
- [Chart.js Scriptable Options](https://www.chartjs.org/docs/latest/general/options.html)
- [Chart.js Device Pixel Ratio](https://www.chartjs.org/docs/latest/configuration/device-pixel-ratio.html)
- [chartjs-plugin-datalabels](https://chartjs-plugin-datalabels.netlify.app/guide/options.html)

**Gaps:** None  
**Assumptions:** Typical meeting room projector 80-120" diagonal; CSS pixels map 1:1 to device pixels on external 1080p display; dashboard is single-target (projector) not dual-display

## Phase 3: Stretch: Org Tree Visualization

**Status:** ✅ Complete  
**Session:** 2026-06-11

### 1. Chart.js Confirmation — No Native Tree/Org Chart

Chart.js 4.x supports ONLY: Area, Bar, Bubble, Doughnut/Pie, Line, Mixed, Polar Area, Radar, Scatter. **There is no tree, hierarchy, or org chart type.** No official plugin exists for this either.

### 2. Options Evaluated

#### Option A: Pure CSS Tree (Recommended for Stretch Goal)

**Approach:** Render nested `<ul>/<li>` structure via Jinja2 recursive macro, style with CSS flexbox and `::before`/`::after` connector lines.

- **CDN:** None needed — pure CSS+HTML
- **Dark Theme:** Perfect — direct color control
- **JS Complexity:** ZERO
- **Flask Integration:** Ideal — Jinja2 recursive macro renders server-side

```html
{% macro render_tree(node) %}
<li>
  <div class="org-node">
    <strong>{{ node.name }}</strong>
    <span>{{ node.title }}</span>
  </div>
  {% if node.children %}
  <ul>
    {% for child in node.children %}
      {{ render_tree(child) }}
    {% endfor %}
  </ul>
  {% endif %}
</li>
{% endmacro %}

<div class="org-tree">
  <ul>{{ render_tree(root) }}</ul>
</div>
```

```css
.org-tree ul {
  display: flex;
  justify-content: center;
  padding-top: 20px;
  position: relative;
}
.org-tree li {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  padding: 20px 5px 0;
}
.org-tree li::before, .org-tree li::after {
  content: '';
  position: absolute;
  top: 0;
  border-top: 2px solid #4a90d9;
  width: 50%;
}
.org-tree li::before { right: 50%; }
.org-tree li::after { left: 50%; }
.org-tree li:first-child::before,
.org-tree li:last-child::after { border: none; }
.org-tree ul::before {
  content: '';
  position: absolute;
  top: 0;
  left: 50%;
  border-left: 2px solid #4a90d9;
  height: 20px;
}
.org-node {
  background: #1a2a3a;
  border: 1px solid #4a90d9;
  border-radius: 8px;
  padding: 8px 12px;
  color: #e0e0e0;
  text-align: center;
  min-width: 120px;
}
```

**Pros:** Zero dependencies, instant dark theme, Jinja2-native, no JS at all  
**Cons:** No pan/zoom, no collapse/expand, may overflow horizontally (solvable with `overflow-x: auto`)  
**Effort:** ~30 minutes

#### Option B: d3-org-chart (Best Full-Featured)

```html
<script src="https://d3js.org/d3.v7.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/d3-org-chart@3"></script>
<script src="https://cdn.jsdelivr.net/npm/d3-flextree@2.1.2/build/d3-flextree.js"></script>
```

```javascript
const data = {{ employees | tojson }};
const chart = new d3.OrgChart()
  .container("#org-chart")
  .data(data)  // expects [{id, parentId, name, title}, ...]
  .nodeWidth(() => 180)
  .nodeHeight(() => 80)
  .nodeContent((d) => `
    <div style="background:#1a2a3a; border:1px solid #4a90d9; 
                border-radius:8px; padding:10px; color:#e0e0e0; height:100%;">
      <strong>${d.data.name}</strong><br>
      <small>${d.data.title}</small>
    </div>
  `)
  .render();
```

**Data format:** Flat array with `id` and `parentId` — maps directly to Excel Manager column without nested transform.

**Pros:** Pan/zoom built-in, collapse/expand, handles 40+ nodes gracefully, professional appearance  
**Cons:** Adds ~250KB (d3.v7 + org-chart + flextree), 3 CDN files  
**Effort:** ~45-60 minutes

#### Option C: Treant.js

**Not recommended** — unmaintained (stuck at v1.0), requires Raphael.js dependency.

#### Option D: OrgChart (dabeng)

Requires jQuery (~90KB) — unnecessary if not already loaded.

#### Option E: Raw D3.js

50-80 lines of manual SVG code — inappropriate for a non-frontend developer under time pressure. **Not recommended.**

### 3. Recommendation Ranking

| Rank | Option | Effort | Dependencies | Best For |
|------|--------|--------|--------------|----------|
| 1 | **CSS-only tree** | ~30 min | None | Quick stretch, simple hierarchy |
| 2 | **d3-org-chart** | ~45-60 min | d3.v7 + 2 plugins | Professional result with pan/zoom |
| 3 | Treant.js | ~45 min | Raphael.js | Not recommended (unmaintained) |
| 4 | OrgChart (dabeng) | ~45-60 min | jQuery | Only if jQuery already loaded |
| 5 | Raw D3 | 90+ min | d3.v7 | Never for a stretch goal |

### 4. Feasibility Assessment

**As a stretch goal: FEASIBLE with CSS-only approach (~30 minutes)**

Flask data transform (flat Manager column → nested dict) is ~15 lines of Python:

```python
def build_tree(employees):
    """Convert flat list with 'Manager' field to nested dict."""
    by_name = {e['Name']: {**e, 'children': []} for e in employees}
    root = None
    for e in employees:
        node = by_name[e['Name']]
        if e.get('Manager') and e['Manager'] in by_name:
            by_name[e['Manager']]['children'].append(node)
        else:
            root = node
    return root
```

**Strategy:** Start with CSS-only tree. If too cramped with 40 nodes, upgrade to d3-org-chart (uses flat data — even simpler server-side).

**Key Discoveries:**
- Chart.js has NO tree/hierarchy chart type — confirmed; no official plugin exists
- Pure CSS tree with Jinja2 recursive macro is simplest (~30 min, zero JS, zero dependencies)
- d3-org-chart is the best full-featured option (3 CDN scripts, ~15 lines JS, pan/zoom built-in)
- d3-org-chart accepts flat `id`/`parentId` data — maps directly to Excel Manager column
- Treant.js is unmaintained (v1.0) — avoid for new projects
- For 40 nodes, CSS-only is viable with `overflow-x: auto`; d3-org-chart handles better with pan/zoom

| File | Relevance |
|------|-----------|
| (no codebase files — research is library evaluation) | — |

**External Sources:**
- [Chart.js Chart Types](https://www.chartjs.org/docs/latest/charts/bar.html)
- [d3-org-chart npm](https://www.npmjs.com/package/d3-org-chart)
- [dabeng OrgChart](https://www.npmjs.com/package/orgchart)
- [Treant.js](https://fperucic.github.io/treant-js/)
- [D3 Hierarchy](https://d3js.org/d3-hierarchy)

**Gaps:** None  
**Assumptions:** jQuery is NOT already loaded; Excel Manager column is name-based (convertible to id/parentId); ~40 employees means 3-5 hierarchy levels

## Overview

This research confirmed that the Flask + Chart.js + Jinja2 stack is well-suited for building a dark-themed, projector-ready team dashboard with minimal frontend complexity. All three research areas yielded clear, actionable guidance.

### Key Findings Summary

1. **Dark theme requires just 2 global settings** — `Chart.defaults.color = '#e0e0e0'` and `Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)'` handle 90% of dark theme work. Canvas is transparent; background comes from CSS.
2. **14px is the minimum safe font size for projection** — default 12px is too small. Titles need 18px bold. Tooltip fonts require getter function syntax.
3. **`maintainAspectRatio: false` is critical for the 2×3 grid** — without it, charts won't fill their cells properly.
4. **Flask→Chart.js data flow is straightforward** — `{{ var | tojson }}` safely serializes Python data into JS variables.
5. **Browser auto-open works reliably** — `threading.Timer(1.25, open_browser).start()` before `app.run()` handles the Flask blocking issue.
6. **Org tree is feasible as a stretch goal** — Pure CSS tree takes ~30 minutes (zero dependencies); d3-org-chart is the upgrade path if pan/zoom needed.

### Cross-Cutting Patterns

- **Global defaults pattern** — Both dark theme and font sizing are solved by setting Chart.js global defaults at page load. This keeps individual chart configs clean.
- **CDN-only approach works** — Chart.js UMD build, optional datalabels plugin, and d3-org-chart are all available via CDN with no build tools.
- **Minimal JS required** — The heaviest JS work is the Chart.js configuration object. Template rendering (Jinja2) and data transformation (Python/pandas) handle most complexity.

### Actionable Conclusions

- Use the complete recommended configuration block from Phase 2 as the single `theme.js` file — it combines dark theme + font sizing in one place
- Set `debug=False` in Flask (or use the werkzeug guard) to prevent double browser open
- Start org tree with CSS-only approach; switch to d3-org-chart only if 40 nodes feel cramped
- The `chartjs-plugin-datalabels` CDN plugin is an easy enhancement for showing values directly on bars

### Open Questions

None — all research objectives fully answered.

## Standards Applied

| Standard | Relevance | Guidance |
|----------|-----------|----------|
| (none applicable) | Localhost presentation tool with no compliance requirements | No organizational standards apply |

## Handoff

| Field | Value |
|-------|-------|
| Created By | pch-researcher |
| Created Date | 2026-06-11 |
| Status | ✅ Complete |
| Current Phase | ✅ Complete |
| Path | /docs/research/001-team-dashboard-mvp.md |
