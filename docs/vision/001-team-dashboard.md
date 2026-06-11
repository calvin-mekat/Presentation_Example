---
id: "001"
type: vision
title: "Team Data Dashboard"
status: ✅ Complete
created: "2026-06-11"
owner: pch-visionary
---

## Introduction

A browser-based dashboard that visualizes team composition, tenure, skills coverage, and reporting structure from an Excel data source. Replaces the current manual Excel-scrolling approach used in Monday leadership meetings, enabling instant answers to headcount, skills, and org-structure questions.

## Problem Space

**Context:** Leadership meets every Monday to review team health and plan headcount. The only data source is an Excel file (`team-data.xlsx`) that the presenter manually scrolls and filters during live meetings.

**Current State:** No single visual view exists. The presenter manually counts rows and filters columns on the spot when questions arise (e.g., "how many people in Singapore?", "which teams lack Python skills?"). This is slow, error-prone, and awkward in a live setting. Slide decks prepared the night before are already stale by meeting time.

**Desired State:** A browser-based dashboard the presenter can pull up before Monday meetings that shows team composition, tenure breakdowns, skills coverage, and reporting hierarchy at a glance — enabling leadership to spot imbalances and make headcount decisions quickly and confidently.

**Success Metrics:**

| Metric | Target | Method |
|--------|--------|--------|
| Time to answer ad-hoc questions | < 10 seconds (vs. minutes today) | Observation in meetings |
| Data freshness at meeting time | Same-day accuracy | Dashboard reads latest Excel file |
| Leadership confidence in data | High (no more "eyeballing") | Qualitative feedback |

## Stakeholders

| Role | Goals | Pain Points | Proficiency |
|------|-------|-------------|-------------|
| Presenter (you) | Pull up polished dashboard on shared screen; filter quickly when asked ad-hoc questions | Fumbling through Excel tabs live; slow manual counting | technical |
| Department Leadership (6-8 people) | See headcount, distribution, skills coverage gaps at a glance; spot imbalances for headcount planning | No single visual view; stale slide decks; waiting while presenter filters | non-technical |

## Goals

**Primary Goals:**
- **G-1:** Enable presenter to show team composition visually (by department, location, reporting structure) so leadership can spot imbalances in 5 seconds — Priority: must-have — Success: Leadership identifies imbalances without manual counting
- **G-2:** Enable presenter to filter and drill down instantly (e.g., "remote in Europe", "Data Science team") so meetings flow with zero awkward pauses — Priority: must-have — Success: Any ad-hoc question answered in < 10 seconds
- **G-3:** Enable leadership to see skills coverage gaps across the org so they can decide where to hire next quarter (e.g., only 2 Kubernetes people in same location = risk) — Priority: must-have — Success: Skills concentration risks visible at a glance
- **G-4:** Enable presenter to show tenure distribution so leadership can see experience levels per team and spot retention concerns — Priority: must-have — Success: "How experienced is this team?" answered instantly with a visual

**Non-Goals:**
- Self-service access for others — no login, no deployment, no sharing; localhost only for v1
- Real-time data sync — dashboard reads Excel on load; no database or live HR system connection
- Editing data through the dashboard — read-only viewer; Excel maintained separately
- Mobile-friendly layout — optimized for meeting room screen / projector, not phones/tablets
- Historical trend tracking — current snapshot only, no time-series comparisons
- Salary or compensation details — show salary band categories (Band 1-5) only, never dollar amounts on screen

## Requirements

**Functional Requirements:**

| ID | Requirement | Priority | Phase |
|----|-------------|----------|-------|
| FR-1 | Team composition view — headcount by department (bar chart), location (doughnut/map), role distribution | must-have | 1 |
| FR-2 | Tenure breakdown view — histogram with buckets (<1yr, 1-2yr, 2-4yr, 4+yr), filterable by team | must-have | 1 |
| FR-3 | Skills coverage view — horizontal bar chart of skills sorted by frequency, highlighting rare/concentrated skills | must-have | 1 |
| FR-4 | Interactive filtering — filter all views by department and location at minimum; instant updates, no page reloads | must-have | 1 |
| FR-5 | Team directory table — searchable list of all ~40 people with key info (name, role, location, department, skills, manager) | must-have | 1 |
| FR-6 | Salary band distribution — bar chart of Band 1-5 categories showing count per band; no dollar amounts ever displayed | must-have | 1 |
| FR-7 | Load data from Excel — read team-data.xlsx on startup and display current state | must-have | 1 |
| FR-8 | Org/reporting structure view — visual tree or chart showing who reports to whom | should-have | 1 |
| FR-9 | Employment type split — small pie chart showing full-time vs contract vs part-time | should-have | 1 |

**Non-Functional Requirements:**

| ID | Requirement | Priority | Type |
|----|-------------|----------|------|
| NFR-1 | All charts render instantly on load; filter interactions respond with no perceptible delay (sub-100ms with ~40 rows) | must-have | performance |
| NFR-2 | Professional, polished appearance suitable for projected presentation — clean spacing, dark theme, readable at distance, intuitive click targets | must-have | usability |
| NFR-3 | Works reliably every Monday morning — one command to start, no fragile dependencies, no debugging at 8:55 AM | must-have | reliability |
| NFR-4 | Adding rows to Excel requires no code changes; dashboard adapts to new data automatically | should-have | maintainability |
| NFR-5 | No salary dollar amounts ever displayed; salary bands shown as categories only | must-have | security |

**Constraints:**

| Type | Description | Impact |
|------|-------------|--------|
| technical | Python 3.12 + VS Code on Windows; no Node.js; comfortable with Python, not a frontend developer | Solution must be Python-based with minimal custom JS |
| technical | No deep frontend knowledge — needs charting library that handles the hard parts | Can't hand-write JavaScript; needs high-level charting abstraction |
| technical | Windows work machine; no Docker, no cloud, no IT approval needed | Local Python script only; single command to run |
| technical | Projector resolution 1920x1080 | Dashboard must look good at exactly this resolution |
| timeline | Must be ready by Monday June 16; 2-3 hours total available for setup | Solution must be quick to build with minimal debugging/fiddling |
| resource | Solo developer, no designer or frontend help | Must work without understanding every line of generated JS |
| data | Excel file: 10 columns (Employee ID, Name, Department, Role, Location, Start Date, Manager, Skills, Employment Type, Salary Band), ~40 rows, stable structure | Data parsing is straightforward; no schema migrations needed |

## Architecture Vision

**Style:** web-app  
**Rationale:** Browser-based dashboard served locally via Flask; presenter opens localhost URL before meetings

**Technology Decisions:**

| Area | Choice | Rationale |
|------|--------|-----------|
| Platform | Local Python (localhost) | No deployment, no IT approval, runs on Windows work machine |
| Language | Python 3.12 | Already installed; user is comfortable with it |
| Framework | Flask | User has seen it before; lightweight; serves single-page dashboard |
| Charting | Chart.js (via HTML/Jinja template) | More layout flexibility; polished appearance; handles charts without writing complex JS |
| Data | openpyxl or pandas for Excel reading | Reads team-data.xlsx on startup |
| Templating | Jinja2 (Flask built-in) | Flask passes data to HTML template with Chart.js |
| Layout | Grid/dashboard (2x3 or similar) | All key charts visible at once on 1920x1080; no scrolling for main views |
| Storage | None (reads Excel file directly) | No database needed for ~40 rows |

**Integrations:**

| System | Type | Direction | Criticality |
|--------|------|-----------|-------------|
| team-data.xlsx | file | read | mvp |

**Security:**

| Concern | Approach |
|---------|----------|
| Salary data | Display band categories (1-5) only; never render dollar amounts |
| Access control | Localhost only; no auth needed for v1 |

## Product Phasing

### Foundational Components

| Component | Type | What It Provides | Release |
|-----------|------|-------------------|---------|
| Flask app skeleton | framework | HTTP server, single route, Jinja2 templating, auto-opens browser on startup | Release 1 (MVP) |
| Excel data loader | data-foundation | Reads team-data.xlsx into raw pandas DataFrame | Release 1 (MVP) |
| Data transformation layer | data-foundation | Splits Skills column, calculates tenure from Start Date, resolves Manager hierarchy, groups by department/location — produces chart-ready data structures | Release 1 (MVP) |
| HTML/CSS dark grid layout | shared-infrastructure | Deep navy background, white text, colored accents per department, stat cards, responsive grid at 1920x1080, modern analytics aesthetic (Stripe/Datadog style) | Release 1 (MVP) |
| Chart.js integration | framework | Chart.js loaded in template, reusable chart rendering patterns, department color palette | Release 1 (MVP) |
| Filter state management | shared-infrastructure | Global filter dropdowns (department, location) that update all charts simultaneously via single JS pattern | Release 1 (MVP) |

### Release Overview

| Release | Theme | Phases | Features | Status | Research |
|---------|-------|--------|----------|--------|----------|
| Release 1 (MVP) | Monday-ready interactive team dashboard | 3 | FR-1 through FR-7 (7 must-haves) + FR-8, FR-9 stretch | ✅ Research Complete | [001-team-dashboard-mvp.md](/docs/research/001-team-dashboard-mvp.md) |

---

### Release 1: MVP — Monday-Ready Team Dashboard

**Goal:** Deliver a polished, interactive browser dashboard the presenter can run on localhost before the Monday leadership meeting. After Phase 2, the dashboard is already presentable.

| Phase | Name | Category | Status | Depends On |
|-------|------|----------|--------|------------|
| 1 | Foundation & Data Layer | infrastructure + data-layer | ⏳ Not Started | — |
| 2 | Charts & Filtering | interface + business-logic | ⏳ Not Started | Phase 1 |
| 3 | Directory Table & Stretch | interface + refinement | ⏳ Not Started | Phase 2 |

#### Phase 1: Foundation & Data Layer

**Release:** 1 (MVP)
**Status:** ⏳ Not Started
**Category:** infrastructure + data-layer
**Requirements:** FR-7

**Scope:**
- Flask app skeleton: single `dashboard.py` entrypoint, one route serving the dashboard page
- Auto-open browser on startup (or print clear localhost URL)
- Excel data loader: pandas reads `team-data.xlsx` into DataFrame
- Data transformations: tenure calculation from Start Date, Skills column split into individual values, Manager hierarchy resolution, groupings by department/location
- HTML/CSS page shell: deep navy background, white text, department color palette, stat cards row, 2x3 chart grid with placeholders, filter bar at top
- Chart.js loaded via CDN, chart rendering helper pattern established
- Global filter JS: department + location dropdowns populated from data, update mechanism wired to all chart containers
- `requirements.txt` with pinned dependencies (Flask, pandas, openpyxl)

**Foundational Components Delivered:**
- Flask app skeleton — HTTP server + routing + Jinja2
- Excel data loader — raw file → DataFrame
- Data transformation layer — DataFrame → chart-ready structures
- HTML/CSS dark grid layout — page shell + deep navy theme + stat cards
- Chart.js integration — library loaded, rendering pattern, color palette
- Filter state management — global dropdown → chart update JS pattern

**Research Topics:**
- Chart.js dark theme best practices (low)
  - How to style Chart.js for dark backgrounds (font colors, grid lines, tooltips)
- Auto-open browser cross-platform (low)
  - Python `webbrowser.open()` behavior on Windows

**Done Criteria:**
- `python dashboard.py` starts Flask server and opens browser (or prints URL)
- Page loads with deep navy theme, stat cards showing total headcount + department count + location count
- Filter dropdowns populated with department and location values from Excel
- Selecting a filter updates a placeholder/debug element proving the JS update mechanism works
- Skills column correctly split into individual items (comma-separated → list), not left as one string
- Tenure calculation works correctly (Start Date → today, grouped into buckets); no negative values for future start dates
- All 6 foundational components are in place and ready for chart panels

#### Phase 2: Charts & Filtering

**Release:** 1 (MVP)
**Status:** ⏳ Not Started
**Category:** interface + business-logic
**Requirements:** FR-1, FR-2, FR-3, FR-4, FR-6
**Depends On:** Phase 1

**Scope:**
- FR-1: Department bar chart (headcount per department) + location doughnut chart
- FR-2: Tenure histogram with buckets (<1yr, 1-2yr, 2-4yr, 4+yr)
- FR-3: Skills horizontal bar chart sorted by frequency, highlighting rare skills
- FR-6: Salary band distribution bar chart (Band 1-5 categories only, no dollar amounts)
- FR-4: All charts respond to global department/location filter dropdowns — selecting a filter redraws all charts with filtered data

**Research Topics:** None

**Done Criteria:**
- `python dashboard.py` shows a fully working dashboard with 5 chart panels in the grid
- Department bar chart shows correct headcount per department
- Location doughnut shows distribution across all locations
- Tenure histogram correctly buckets employees by calculated tenure
- Skills bar chart shows all unique skills sorted by frequency
- Salary band chart shows Band 1-5 distribution with no dollar amounts visible
- Selecting "Engineering" in department filter updates ALL charts to show only Engineering data
- Selecting "Singapore" in location filter updates ALL charts to show only Singapore data
- Clearing filters restores full-team view
- Stat cards update when filters are applied (e.g., filtered to Engineering → headcount shows 12, not 40)
- Chart labels are readable at projector distance (appropriate font size for 1080p)
- Chart colors are distinct per category — no two departments share the same shade
- Dashboard is presentable: looks polished on 1920x1080, no broken layouts or overlapping elements
- **CHECKPOINT: After Phase 2, dashboard is meeting-ready. Do NOT start Phase 3 until Phase 2 is fully complete and bug-free. Phase 2 = minimum viable meeting.**

#### Phase 3: Directory Table & Stretch

**Release:** 1 (MVP)
**Status:** ⏳ Not Started
**Category:** interface + refinement
**Requirements:** FR-5, FR-9, FR-8
**Depends On:** Phase 2

**Scope:**
- FR-5 (must-have): Searchable team directory table below the chart grid — shows Name, Department, Role, Location, Manager, Skills, Employment Type, Salary Band. Text search filters rows instantly. Also responds to global department/location filters.
- FR-9 (stretch): Employment type pie chart — small chart showing Full-time/Contract/Part-time split. Only if FR-5 is complete and working.
- FR-8 (stretch): Org/reporting structure tree — visual hierarchy of who reports to whom. Only if FR-5 and FR-9 are done and all prior phases have zero bugs.

**Research Topics:**
- Org tree visualization in Chart.js or pure HTML/CSS (medium)
  - Chart.js doesn't natively support tree/org charts — may need a different library or CSS-based approach

**Done Criteria:**
- FR-5: Directory table renders all ~40 employees with columns: Name, Department, Role, Location, Tenure, Skills (not all 10 Excel columns — keep scannable; hide Employee ID and Manager)
- FR-5: Search box filters rows by any text match across visible columns
- FR-5: Global department/location filters also apply to table
- FR-5: Column headers are clickable to sort (e.g., click Tenure to answer "who's been here longest?")
- FR-9 (stretch): Employment type pie chart renders with correct proportions
- FR-8 (stretch): Manager hierarchy displays as a readable tree structure

---

### Deferred Items

| Item | Reason | Target Release |
|------|--------|----------------|
| Self-service access / auth | Not needed for v1 localhost presenter tool | future |
| Historical trend tracking | Current snapshot only; time-series is a different product | future |
| Mobile-responsive layout | Optimized for 1920x1080 projector only | future |
| Data editing through dashboard | Read-only viewer; Excel maintained separately | future |

## Data Contracts Created

No persistent data entities identified yet.

## Research Topics

| Topic | Priority | Questions | Applies To |
|-------|----------|-----------|------------|
| Chart.js dark theme styling | low | Best practices for font colors, grid lines, tooltips on dark navy backgrounds | Phase 1 |
| Chart.js responsive font sizing | medium | How to ensure labels are readable at 1080p projector distance | Phase 2 |
| Org tree visualization approach | medium | Chart.js doesn't support trees natively — CSS-based, D3.js, or another library? | Phase 3 (stretch only) |

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Chart readability at projector distance | medium | high | Test with actual font sizes at 1080p early in Phase 2; increase if needed |
| Filter JS complexity | low | medium | Keep filter pattern simple (rebuild charts on change); don't over-engineer reactivity |
| Monday deadline too tight | low | high | Phase 2 checkpoint ensures meeting-ready state even if Phase 3 is incomplete |
| Excel data edge cases (missing values, future dates) | low | medium | Validate data on load; handle nulls gracefully; clamp negative tenure to 0 |

## Standards Applied

| Standard | Source | Relevance | Guidance |
|----------|--------|-----------|----------|
| (none applicable) | pch-standards-space | Standards service unavailable | No organizational standards queried; localhost presentation tool with no compliance requirements |

## Decisions Log

| Session | Date | Stage | Topic | Question | Answer | Impact |
|---------|------|-------|-------|----------|--------|--------|
| 1 | 2026-06-11 | 1 | Problem Space | Describe the problem: current workflow, frustrations, decisions made with data | Manual Excel scrolling in live meetings; slow/awkward to answer ad-hoc questions; leadership needs to spot team imbalances for headcount planning | Defines core value prop: instant visual answers to team composition questions during leadership meetings |
| 1 | 2026-06-11 | 2 | Stakeholders | Who uses the dashboard and how? | Presenter-only tool for Monday meetings; 6-8 leadership viewers watch shared screen; no self-service access needed for v1; runs on localhost | Simplifies deployment (no hosting/auth needed); UX optimized for presenter-driven filtering on big screen |
| 1 | 2026-06-11 | 3 | Goals | Top goals for the dashboard | 4 goals confirmed: (1) visual team composition, (2) instant filtering, (3) skills coverage gaps, (4) tenure distribution. All must-have. | All four goals shape the dashboard's core views/panels |
| 1 | 2026-06-11 | 3 | Non-Goals | What's out of scope? | 6 non-goals confirmed: no self-service, no real-time sync, no editing, no mobile, no historical trends, no salary/compensation details (bands as categories only) | Keeps scope tight; informs security constraint on salary data |
| 1 | 2026-06-11 | 4 | Requirements | Core functional capabilities | 7 must-haves (composition, tenure, skills, filtering, directory table, salary bands, Excel loading) + 2 should-haves (org chart, employment type split) | Defines the dashboard's panels and interactions |
| 1 | 2026-06-11 | 4 | NFRs | Quality attributes — top 3 | Performance (instant), Usability (polished dark theme, projector-ready), Reliability (one command, works every time). Maintainability and security are secondary. | Dashboard must look "like something we paid for"; zero tolerance for loading spinners or startup errors |
| 1 | 2026-06-11 | 4 | Constraints | Technical, timeline, data, resource constraints | Python 3.12/Windows/VS Code; no frontend skills; 2-3hrs before Monday June 16; Excel is 10 cols x 40 rows, stable; solo dev; no cloud/Docker/IT approval; 1920x1080 projector | Strongly constrains tech choice: must be Python-centric with minimal JS; must be fast to build |
| 1 | 2026-06-11 | 5 | Architecture | Solution style — Flask+Dash vs Flask+Chart.js vs Streamlit vs Panel | User chose B: Flask + Chart.js — prefers more layout flexibility and control over appearance vs Dash's opinionated layout | Architecture: Flask backend reads Excel, serves single HTML page with Chart.js charts via Jinja2 templates |
| 1 | 2026-06-11 | 5 | Architecture | Page layout — single scroll vs tabs vs grid | User chose C: Grid/dashboard layout — all key charts visible at once on 1920x1080, directory table via scroll/tab | Layout: grid of charts (no scrolling for primary view), filters in top bar, directory table below fold |
| 1 | 2026-06-11 | 6 | Phasing | Foundational components identification | 6 foundations confirmed: Flask skeleton, Excel loader, data transformation layer (skills split, tenure calc, manager hierarchy, grouping), dark grid layout (deep navy, Stripe/Datadog aesthetic), Chart.js integration, filter state management (global JS pattern) | All 6 must be built before any chart panel; startup = `python dashboard.py` with auto-open browser |
| 1 | 2026-06-11 | 6 | Phasing | MVP definition — which features for Monday | All 7 must-haves essential (FR-1 through FR-7); should-haves FR-8/FR-9 are stretch. User's critical priority: filtering (FR-4) is last thing to cut. User's preferred build order: data→composition→filtering→skills→tenure→bands→directory. Planner has authority on final technical ordering. | Single release; no multi-release roadmap needed given timeline |
| 1 | 2026-06-11 | 6 | Phasing | Phase breakdown — 3 phases for Release 1 | User approved 3-phase structure: (1) Foundation & Data, (2) Charts & Filtering, (3) Directory & Stretch. Key user notes: Phase 1 is most critical (get foundation solid); Phase 2 is repetitive (fast once pattern works); Phase 3 priority is FR-5 first, then FR-9, then FR-8 only if zero bugs. After Phase 2 dashboard is already presentable. | Phase structure locked; acceptance criteria to follow |
| 1 | 2026-06-11 | 6 | Phasing | Acceptance criteria refinements | User added: Skills split must work correctly in Phase 1; tenure calc handles edge cases; Phase 2 needs readable font sizes at projector distance, distinct colors per dept, stat cards update on filter; Phase 2 is explicit checkpoint (meeting-ready, don't start Phase 3 until bug-free); Phase 3 table shows 6 columns (not all 10), sortable headers | Criteria strengthen quality gates; Phase 2 checkpoint is hard rule for Coder |
| 1 | 2026-06-11 | 6 | Phasing | Release strategy validation | User approved complete vision — all phases, criteria, and priorities confirmed | Vision finalized and ready for handoff |

## Handoff

| Field | Value |
|-------|-------|
| Created By | pch-visionary |
| Created Date | 2026-06-11 |
| Status | ✅ Complete |
| Next Agent | pch-planner |
| Path | /docs/vision/001-team-dashboard.md |
