---
id: "001"
type: implementation-plan
title: "Release 1, Phase 1 — Foundation & Data Layer"
status: ✅ Ready for Implementation
created: "2026-06-11"
updated: "2026-06-11"
owner: pch-planner
version: v2.1
vision_source: /docs/vision/001-team-dashboard.md
research_source: /docs/research/001-team-dashboard-mvp.md
---

## Version History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| v1.0 | 2026-06-11 | pch-planner | Initial plan creation |
| v1.1 | 2026-06-11 | pch-planner | Salary band bucketing: equal-width ranges, Band 1-5 |
| v1.2 | 2026-06-11 | pch-planner | Filter mechanism: client-side with full dataset in JS |
| v1.3 | 2026-06-11 | pch-planner | Stat cards: 5 cards (headcount, depts, locations, avg tenure, active/leave) |
| v2.0 | 2026-06-11 | pch-planner | Holistic review complete; execution plan finalized |
| v2.1 | 2026-06-11 | pch-plan-reviewer | Review: Probation status handling clarified; minor fixes |

## Review Session Log

**Questions Pending:** 0  
**Questions Resolved:** 1  
**Last Updated:** 2026-06-11

| # | Issue | Category | Decision | Plan Update |
|---|-------|----------|----------|-------------|
| 1 | Handling "Probation" status in Stat Card #5 | Correctness | Option A: Group Probation with Active | Stat Cards Specification updated |

## Introduction

Implementation plan for Phase 1 (Foundation & Data Layer) of the Team Data Dashboard MVP. This phase establishes the Flask app skeleton, Excel data loading, data transformations, HTML/CSS dark grid layout, Chart.js integration, and global filter state management — providing the complete infrastructure for Phase 2 (Charts & Filtering) to build upon.

## Planning Session Log

| # | Decision Point | Answer | Rationale |
|---|----------------|--------|-----------|
| 1 | Salary band bucketing strategy | Equal-width ranges: Band 1 ≤86K, Band 2 87-96K, Band 3 97-106K, Band 4 107-116K, Band 5 117K+ | Actual data is numeric (77-126K). Equal-width provides stable, predictable categories. UI shows only "Band 1"–"Band 5" labels, never dollar thresholds. |
| 2 | Filter update mechanism | Client-side filtering (full dataset in JS) | 40 rows is ~8KB serialized — trivial to embed. Instant sub-100ms response with no network calls. Eliminates failure modes during live meetings. |
| 3 | Stat cards | 5 cards: Headcount, Departments, Locations, Avg Tenure, Active/On Leave | Richer at-a-glance summary; all update on filter; fits 1920px width without crowding. |

## Holistic Review

### Decision Interactions

All three decisions reinforce each other well:

1. **Client-side filtering + Stat cards** — The 5 stat cards serve as both information display AND Phase 1 filter validation. Because all data is in JS memory, stat card updates are instant on filter change, proving the mechanism works before charts exist in Phase 2.

2. **Salary band bucketing + Client-side filtering** — The band mapping happens server-side (Python) before serialization, so the frontend only ever sees "Band 1"–"Band 5" strings. The raw numeric values never reach the browser's JS context, satisfying NFR-5 even if someone inspects page source.

3. **Excel schema divergence from vision** — The actual 19-column schema differs from the vision's assumed 10 columns. This plan accounts for all differences (split name, numeric salary needing bucketing, Status vs Employment Type, Reports To vs Manager). No downstream surprises for Phase 2/3.

### Architectural Considerations

- **Data loading at module level vs per-request:** For 40 rows loaded once at startup, module-level is fine. If the Excel file changes while the server runs, a restart is needed — acceptable per the vision ("reads Excel on load").
- **No input sanitization needed:** The dashboard is read-only from a local file, served on localhost. No user-submitted data enters the system. XSS risk is negligible but Jinja2's `tojson` filter handles it safely regardless.
- **Single point of failure:** If `team-data.xlsx` is missing or corrupt, the app should fail fast with a clear error message at startup, not silently serve an empty dashboard.

### Trade-offs Accepted

- Module-level data loading means restarting the server to pick up Excel changes (acceptable — data updates before each Monday meeting)
- No caching layer needed for 40 rows
- No API versioning needed for a localhost-only tool

### Risks Acknowledged

| Risk | Mitigation |
|------|------------|
| Excel column names change | Use explicit column references; fail fast with a clear error if expected columns are missing |
| All 40 employees in same salary band | Equal-width ranges might cluster — acceptable for v1; if problematic, adjust boundaries post-launch |
| Presenter accidentally shows page source with raw JSON | JSON contains only safe fields — no dollar amounts, no sensitive scores, no email addresses |

## Overview

### Feature Summary

Build the foundational layer for a localhost team dashboard that:
1. Runs a Flask server with a single route serving a Jinja2 template
2. Reads `team-data.xlsx` (19 columns, 40 rows) into a pandas DataFrame on startup
3. Transforms raw data into chart-ready structures (tenure buckets, skills list, department/location groupings, manager hierarchy)
4. Renders a polished dark-themed HTML page with stat cards, filter bar, and 2×3 chart grid placeholders
5. Integrates Chart.js via CDN with dark theme defaults and presentation-ready font sizes
6. Implements global filter dropdowns (department, location) with JS update mechanism

### Objectives

- Deliver all 6 foundational components defined in the vision's Phase 1
- Ensure `python dashboard.py` starts the server and auto-opens the browser
- Produce a page shell that is visually complete (dark theme, stat cards, grid) even before charts are added in Phase 2
- Handle data edge cases (missing values, future hire dates, null Reports To)

### Data Source Reality Check

The actual Excel file has **19 columns** (not 10 as approximated in the vision):

| Column | Type | Dashboard Usage |
|--------|------|-----------------|
| Employee ID | string | Internal key |
| First Name | string | Display name (combine with Last Name) |
| Last Name | string | Display name |
| Email | string | Not displayed |
| Department | string | Primary grouping, filter |
| Role | string | Directory table, role distribution |
| Location | string | City-level grouping, filter |
| Country | string | Country-level grouping |
| Timezone | string | Not used in Phase 1 |
| Hire Date | datetime | Tenure calculation |
| Tenure (Years) | float | Pre-calculated tenure (verify vs Hire Date) |
| Status | string | Active/On Leave/Probation — Probation grouped with Active for stat card display |
| Skills | string | Comma-separated, split into list |
| Current Project(s) | string | Not used in Phase 1 |
| Performance Rating | float | Not displayed (sensitive) |
| Salary Band (K) | int | Numeric salary in K — map to band categories |
| Satisfaction Score | float | Not displayed |
| Reports To | string | Manager hierarchy (name reference) |
| Notes | string | Not displayed (contains sensitive info) |

**Key differences from vision assumptions:**
- Name is split into First/Last (not single "Name" column)
- "Employment Type" doesn't exist — "Status" (Active/On Leave) replaces it
- "Salary Band" is numeric (K dollars) not categorical Band 1-5 — requires bucketing logic
- "Reports To" replaces "Manager" — same purpose, different column name
- Tenure is pre-calculated but should verify against Hire Date

## Requirements

### Functional Requirements (Phase 1 Scope)

| ID | Requirement | Source |
|----|-------------|--------|
| FR-7 | Load data from Excel — read team-data.xlsx on startup and display current state | Vision FR-7 |

### Non-Functional Requirements

| ID | Requirement | Type |
|----|-------------|------|
| NFR-1 | All interactions respond with no perceptible delay (sub-100ms with ~40 rows) | Performance |
| NFR-2 | Professional dark theme suitable for projected presentation | Usability |
| NFR-3 | One command to start, no fragile dependencies | Reliability |
| NFR-4 | Adding rows to Excel requires no code changes | Maintainability |
| NFR-5 | No salary dollar amounts ever displayed; salary bands shown as categories only | Security |

### Out of Scope

- Chart rendering (Phase 2)
- Directory table (Phase 3)
- Org tree visualization (Phase 3)
- Authentication / deployment
- Data editing

## Technical Design

### Architecture

```
team-data.xlsx ──→ [pandas/openpyxl] ──→ DataFrame ──→ [transformations] ──→ chart-ready dicts
                                                                                      │
Flask app.run() ──→ route('/') ──→ render_template() ←─────────────────────────────────┘
                                          │
                                          ▼
                              templates/dashboard.html (Jinja2)
                                    │           │
                              static/css    static/js
                              style.css     theme.js + filters.js
                                          + Chart.js CDN
```

### Project Structure

```
dashboard.py              # Flask app entry point + data loading + transformations
team-data.xlsx            # Data source (existing)
requirements.txt          # flask, pandas, openpyxl (pinned versions)
templates/
    dashboard.html        # Single-page Jinja2 template
static/
    css/
        style.css         # Dark theme, grid layout, stat cards, filter bar
    js/
        theme.js          # Chart.js global defaults (dark theme + font sizes)
        filters.js        # Global filter dropdown logic
```

### Codebase Patterns

```yaml
codebase_patterns:
  - pattern: Single-file Flask app
    location: "dashboard.py"
    usage: All routes, data loading, and transformations in one file (appropriate for ~40 rows, single route)
  - pattern: Jinja2 tojson filter
    location: "templates/dashboard.html"
    usage: Safe serialization of Python data into JS variables
  - pattern: Chart.js global defaults
    location: "static/js/theme.js"
    usage: Dark theme + presentation font sizes applied once before chart creation
  - pattern: CSS Grid layout
    location: "static/css/style.css"
    usage: 2×3 chart grid + stat cards row + filter bar
```

### Data Transformations

All transformations happen in `dashboard.py` at startup. The DataFrame is read once, transformed, and the resulting structures are passed to the template.

#### 1. Name Combination

```python
df['name'] = df['First Name'] + ' ' + df['Last Name']
```

#### 2. Tenure Calculation & Bucketing

The Excel has a pre-calculated `Tenure (Years)` column (float). Verify against `Hire Date` and clamp negatives:

```python
from datetime import date

def calculate_tenure(hire_date):
    """Calculate tenure in years from hire date. Clamp future dates to 0."""
    if hire_date is None:
        return 0.0
    delta = date.today() - hire_date.date() if hasattr(hire_date, 'date') else date.today() - hire_date
    return max(0.0, round(delta.days / 365.25, 1))

# Use pre-calculated column but validate
df['tenure_years'] = df['Hire Date'].apply(calculate_tenure)
```

Tenure buckets for Phase 2 chart:

```python
def tenure_bucket(years):
    if years < 1:
        return '<1 year'
    elif years < 2:
        return '1-2 years'
    elif years < 4:
        return '2-4 years'
    else:
        return '4+ years'

df['tenure_bucket'] = df['tenure_years'].apply(tenure_bucket)
```

#### 3. Skills Column Split

```python
def parse_skills(skills_str):
    """Split comma-separated skills, strip whitespace, normalize casing."""
    if not skills_str or str(skills_str).strip() == '':
        return []
    return [s.strip() for s in str(skills_str).split(',') if s.strip()]

df['skills_list'] = df['Skills'].apply(parse_skills)
```

#### 4. Salary Band Mapping

```python
def salary_to_band(value):
    """Map numeric salary (K) to categorical band. Never expose boundaries to frontend."""
    if value is None:
        return 'Unknown'
    if value <= 86:
        return 'Band 1'
    elif value <= 96:
        return 'Band 2'
    elif value <= 106:
        return 'Band 3'
    elif value <= 116:
        return 'Band 4'
    else:
        return 'Band 5'

df['salary_band'] = df['Salary Band (K)'].apply(salary_to_band)
```

#### 5. Manager Hierarchy Resolution

```python
def build_org_tree(df):
    """Build nested dict from flat 'Reports To' column for Phase 3 org chart."""
    employees = df[['name', 'Role', 'Department', 'Reports To']].to_dict('records')
    by_name = {e['name']: {**e, 'children': []} for e in employees}
    roots = []
    for e in employees:
        node = by_name[e['name']]
        manager = e.get('Reports To')
        if manager and manager in by_name:
            by_name[manager]['children'].append(node)
        else:
            roots.append(node)
    return roots
```

#### 6. Frontend Data Serialization

Only safe fields are passed to the template — sensitive columns excluded:

```python
def prepare_frontend_data(df):
    """Serialize dashboard-safe fields for JS embedding."""
    safe_fields = [
        'name', 'Department', 'Role', 'Location', 'Country',
        'tenure_years', 'tenure_bucket', 'Status', 'skills_list',
        'salary_band', 'Reports To'
    ]
    return df[safe_fields].rename(columns={
        'Department': 'department',
        'Role': 'role',
        'Location': 'location',
        'Country': 'country',
        'Status': 'status',
        'Reports To': 'reports_to'
    }).to_dict(orient='records')
```

**Excluded from frontend:** Employee ID, Email, Performance Rating, raw Salary Band (K), Satisfaction Score, Notes, Current Project(s).

### Stat Cards Specification

Five stat cards displayed in a horizontal row above the chart grid:

| Card | Label | Value | Calculation | Filter-Responsive |
|------|-------|-------|-------------|-------------------|
| 1 | Total Headcount | Integer | `len(filtered_data)` | Yes |
| 2 | Departments | Integer | `unique(filtered.department).length` | Yes |
| 3 | Locations | Integer | `unique(filtered.location).length` | Yes |
| 4 | Avg Tenure | Float (1 decimal) + "yrs" | `mean(filtered.tenure_years)` | Yes |
| 5 | Active / On Leave | "N Active / M On Leave" | Count by `status` field; Probation grouped with Active (they are working) | Yes |

**Visual Design:**
- Card background: `#1a2634` (slightly lighter than page `#0f1923`)
- Border-radius: 8px
- Large number: 32px bold white
- Label below: 14px `#a0aab4`
- Cards in a CSS flexbox row with equal spacing

### Salary Band Bucketing

The Excel column `Salary Band (K)` contains numeric integers (range: 77–126) representing salary in thousands. The dashboard must **never display dollar amounts** — only categorical band labels.

**Bucketing Logic (hidden in Python):**

| Band Label | Range (K) | Condition |
|------------|-----------|----------|
| Band 1 | ≤ 86 | `value <= 86` |
| Band 2 | 87–96 | `87 <= value <= 96` |
| Band 3 | 97–106 | `97 <= value <= 106` |
| Band 4 | 107–116 | `107 <= value <= 116` |
| Band 5 | 117+ | `value >= 117` |

**Implementation:**

```python
def salary_to_band(value):
    """Map numeric salary (K) to categorical band. Never expose boundaries to frontend."""
    if value is None:
        return 'Unknown'
    if value <= 86:
        return 'Band 1'
    elif value <= 96:
        return 'Band 2'
    elif value <= 106:
        return 'Band 3'
    elif value <= 116:
        return 'Band 4'
    else:
        return 'Band 5'
```

**Security:** The Jinja2 template receives only band labels and counts (e.g., `{"Band 1": 5, "Band 2": 8, ...}`). The numeric boundaries and raw salary values are never serialized to the frontend.

### Filter State Management

**Approach:** Client-side filtering with full dataset embedded in the page.

**Data Flow:**
1. Flask serializes the full transformed dataset (~40 records) into a JS variable via `{{ team_data | tojson }}`
2. Two `<select>` dropdowns (Department, Location) populated from unique values in the dataset
3. On `change` event, a global `applyFilters()` function:
   - Reads selected department and location values
   - Filters the in-memory `teamData` array
   - Calls each chart's rebuild function with filtered data
   - Updates stat cards with filtered counts
4. "All" option in each dropdown restores unfiltered view

**JS Architecture (static/js/filters.js):**

```javascript
// Global state
let teamData = [];  // Set from {{ team_data | tojson }} in template

function getFilteredData() {
    const dept = document.getElementById('filter-department').value;
    const loc = document.getElementById('filter-location').value;
    return teamData.filter(row => {
        if (dept && dept !== 'all' && row.department !== dept) return false;
        if (loc && loc !== 'all' && row.location !== loc) return false;
        return true;
    });
}

function applyFilters() {
    const filtered = getFilteredData();
    updateStatCards(filtered);
    // Phase 2 will add: rebuildAllCharts(filtered);
}

function populateFilterDropdowns(data) {
    const depts = [...new Set(data.map(r => r.department))].sort();
    const locs = [...new Set(data.map(r => r.location))].sort();
    populateSelect('filter-department', depts);
    populateSelect('filter-location', locs);
}
```

**Phase 1 validation:** Selecting a filter updates a visible debug element (or stat cards) proving the mechanism works. Chart rebuilds are wired in Phase 2.

**Security:** The serialized dataset excludes sensitive fields (Email, Performance Rating, Satisfaction Score, Notes, raw Salary Band K values). Only dashboard-safe fields are passed to the frontend.

## Dependencies

### Python Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | >=3.0 | Web framework, Jinja2 templating |
| pandas | >=2.2 | DataFrame operations, Excel reading |
| openpyxl | >=3.1 | Excel file engine for pandas |

### Frontend Dependencies (CDN)

| Library | Version | CDN URL |
|---------|---------|---------|
| Chart.js | 4.5.1 | `https://cdn.jsdelivr.net/npm/chart.js@4.5.1/dist/chart.umd.min.js` |

### Prerequisites

- Python 3.12 installed
- `team-data.xlsx` in project root
- No other infrastructure required

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Salary Band (K) values don't map cleanly to 5 categories | Medium | Low | Define clear bucket boundaries; handle outliers |
| Missing "Reports To" values for some employees | Confirmed (19/40) | Low | Treat null as top-level; handled in `build_org_tree()` |
| Skills column formatting inconsistent (spaces, casing) | Low | Low | Normalize on load (strip, title-case) |
| Future Hire Dates producing negative tenure | Low | Low | Clamp tenure to 0 minimum |

## Execution Plan

### Phase 1A: Flask App + Data Layer

**Status:** ⏳ Not Started  
**Size:** Medium  
**Files to Create:** 2 (`dashboard.py`, `requirements.txt`)  
**Prerequisites:** Python 3.12 installed, `team-data.xlsx` in project root  
**Entry Point:** Create `dashboard.py` from scratch  
**Verification:** `pip install -r requirements.txt && python dashboard.py` starts server, prints URL, opens browser

| Step | Task | Files | Acceptance Criteria |
|------|------|-------|---------------------|
| 1A.1 | Create `requirements.txt` with pinned dependencies | `requirements.txt` | Contains: `flask>=3.0,<4.0`, `pandas>=2.2,<3.0`, `openpyxl>=3.1,<4.0` |
| 1A.2 | Create Flask app skeleton with single `/` route | `dashboard.py` | `app = Flask(__name__)` with `@app.route('/')` returning placeholder; `if __name__ == '__main__'` block runs server on port 5000 |
| 1A.3 | Add auto-open browser on startup | `dashboard.py` | `threading.Timer(1.25, webbrowser.open, args=['http://127.0.0.1:5000']).start()` before `app.run(debug=False)` |
| 1A.4 | Add Excel data loading | `dashboard.py` | `pd.read_excel('team-data.xlsx', engine='openpyxl')` at module level; handles FileNotFoundError with clear error message |
| 1A.5 | Implement name combination transform | `dashboard.py` | `df['name'] = df['First Name'] + ' ' + df['Last Name']` |
| 1A.6 | Implement tenure calculation | `dashboard.py` | `calculate_tenure()` function; applies to `Hire Date` column; clamps negative values to 0; creates `tenure_years` column |
| 1A.7 | Implement tenure bucketing | `dashboard.py` | `tenure_bucket()` function; creates `tenure_bucket` column with values: `<1 year`, `1-2 years`, `2-4 years`, `4+ years` |
| 1A.8 | Implement skills column parsing | `dashboard.py` | `parse_skills()` function; splits comma-separated `Skills` column into list; strips whitespace; handles empty/null values; creates `skills_list` column |
| 1A.9 | Implement salary band mapping | `dashboard.py` | `salary_to_band()` function; maps numeric `Salary Band (K)` to `Band 1`–`Band 5`; creates `salary_band` column; boundaries never exposed to frontend |
| 1A.10 | Implement frontend data serialization | `dashboard.py` | `prepare_frontend_data()` function; returns list of dicts with only safe fields (name, department, role, location, country, tenure_years, tenure_bucket, status, skills_list, salary_band, reports_to); excludes Email, Performance Rating, Satisfaction Score, Notes, raw salary |
| 1A.11 | Wire data into route and template rendering | `dashboard.py` | `render_template('dashboard.html', team_data=prepare_frontend_data(df), departments=..., locations=...)` passes all needed data to template |

### Phase 1B: Frontend Shell + Filter Mechanism

**Status:** ⏳ Not Started  
**Size:** Medium  
**Files to Create:** 4 (`templates/dashboard.html`, `static/css/style.css`, `static/js/theme.js`, `static/js/filters.js`)  
**Prerequisites:** Phase 1A complete; `dashboard.py` passes data to template  
**Entry Point:** Create `templates/dashboard.html`  
**Verification:** Page loads at `http://127.0.0.1:5000` with dark theme, 5 stat cards showing correct values, filter dropdowns populated, selecting a filter updates stat cards

| Step | Task | Files | Acceptance Criteria |
|------|------|-------|---------------------|
| 1B.1 | Create HTML page structure with Jinja2 | `templates/dashboard.html` | HTML5 doctype; links to `style.css`, `theme.js`, `filters.js`; Chart.js CDN script; `<header>` with title + filter bar; stat cards row; 2×3 chart grid with placeholder containers; `{{ team_data \| tojson }}` embedded in `<script>` |
| 1B.2 | Create dark theme CSS | `static/css/style.css` | Body: `#0f1923` background, `#e0e0e0` text; `.chart-card`: `#1a2634` background, 8px radius, padding; `.stat-card`: same bg, large number (32px bold white), label (14px `#a0aab4`); `.filter-bar` styling; grid layout: `grid-template-columns: repeat(3, 1fr)`, 2 rows, fills viewport; stat cards row: flexbox, 5 equal cards |
| 1B.3 | Create Chart.js theme defaults | `static/js/theme.js` | Sets `Chart.defaults.color = '#e0e0e0'`; `Chart.defaults.borderColor = 'rgba(255,255,255,0.1)'`; font size 14px; title font 18px bold white; tooltip dark styling; `Chart.defaults.font.family = "'Segoe UI', ..."` |
| 1B.4 | Create filter dropdowns HTML | `templates/dashboard.html` | Two `<select>` elements: `id="filter-department"` and `id="filter-location"`; each has "All Departments" / "All Locations" default option |
| 1B.5 | Implement filter JS — populate dropdowns | `static/js/filters.js` | `populateFilterDropdowns()` reads unique values from `teamData` array; adds `<option>` elements sorted alphabetically; called on `DOMContentLoaded` |
| 1B.6 | Implement filter JS — apply filters | `static/js/filters.js` | `getFilteredData()` filters `teamData` by selected dept/location; `applyFilters()` calls `updateStatCards(filtered)`; both dropdowns have `change` event listeners calling `applyFilters()` |
| 1B.7 | Implement stat cards update logic | `static/js/filters.js` | `updateStatCards(data)` calculates: total count, unique departments, unique locations, average tenure (1 decimal), active vs on-leave counts (Probation grouped with Active); updates DOM elements by ID |
| 1B.8 | Add chart grid placeholders | `templates/dashboard.html` | Six `.chart-card` divs in the grid, each containing a `<canvas>` element with appropriate ID (`dept-chart`, `location-chart`, `tenure-chart`, `skills-chart`, `salary-chart`, `placeholder-chart`) and a title label. Background card visible with "Chart renders in Phase 2" placeholder text |
| 1B.9 | Verify end-to-end flow | All files | `python dashboard.py` → browser opens → dark page with 5 stat cards (correct numbers) → filter dropdowns populated → selecting "Engineering" updates all stat cards to Engineering-only values → selecting "All" restores full counts |

## Standards

No organizational standards applicable to this plan (localhost presentation tool with no compliance requirements).

## Implementation Complexity

| Factor | Score (1-5) | Notes |
|--------|-------------|-------|
| Files to modify | 2 | 6 files across 1 service (all new) |
| New patterns introduced | 1 | Standard Flask + Chart.js — no novel patterns |
| External dependencies | 1 | Flask, pandas, openpyxl, Chart.js CDN |
| Migration complexity | 1 | Greenfield — no existing code to migrate |
| Test coverage required | 2 | Manual verification; no automated test suite specified |
| **Overall Complexity** | **7/25** | **Low** |

## Review Summary

**Review Date:** 2026-06-11  
**Reviewer:** pch-plan-reviewer  
**Original Plan Version:** v2.0  
**Reviewed Plan Version:** v2.1  

### Review Metrics
- Issues Found: 3 (Critical: 0, Major: 1, Minor: 2)
- Clarifying Questions Asked: 1
- Sections Updated: Stat Cards Specification, Data Source Reality Check, Salary Band Bucketing, Risks table, Version History

### Key Improvements Made
1. Clarified handling of three-value Status field (Active/On Leave/Probation) — Probation grouped with Active for stat card display
2. Fixed inconsistent `salary_to_band()` duplicate missing None-handling
3. Updated "Reports To" risk from speculative to confirmed (19/40 nulls)

### Remaining Considerations
- Implementer should ensure `updateStatCards()` counts `status !== 'On Leave'` as the Active bucket (captures both Active and Probation)
- The `status` field raw values are preserved in the frontend JSON for potential future use (e.g., a Probation badge in Phase 3 directory table)

### Sign-off
This plan has been reviewed and is **Ready for Implementation**.

## Handoff

| Field | Value |
|-------|-------|
| Created By | pch-planner |
| Created Date | 2026-06-11 |
| Reviewed By | pch-plan-reviewer |
| Review Date | 2026-06-11 |
| Status | ✅ Ready for Implementation |
| Next Agent | pch-coder |
| Plan Location | /docs/plans/001-foundation-and-data-layer.md |
