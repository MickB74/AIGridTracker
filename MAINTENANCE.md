# Weekly data-freshness digest — 2026-12-14

**66 moratoriums expired without a recorded outcome, 99 expiring within their declared term, 2 registries past their freshness shelf life, 3,220 moratorium candidates and 303 project candidates awaiting human triage. No project has a hearing or decision date in the next 30 days — but 20 are stuck "Awaiting decision" with no vote recorded, the oldest since 2025-08-11.**

## Upcoming hearings (next 30 days)

**None.** `PROJECTS_DF` has no row with a future `hearing_date` or `decided_date` within 30 days of today — every dated hearing in the registry is in the past.

The flip side: 20 projects are stuck in stage `Awaiting decision` with a hearing already held and no recorded vote. Oldest to most recent:

| Project | Locality | State | Heard | Days since |
|---|---|---|---|---|
| Wolcott Data Center (Mid-America Commerce Park) | White County | IN | 2025-08-11 | 490 |
| TeraWulf Cayuga data center | Lansing (Tompkins County) | NY | 2026-04-27 | 231 |
| Cave City data center | Cave City (Barren County) | KY | 2026-07-20 | 147 |
| Project Iron Spur | Rural Hall (Forsyth County) | NC | 2026-07-30 | 137 |
| Project Double Reed | Alabama (Genesee County) | NY | 2026-08-03 | 133 |
| Posey County data center | Posey County | IN | 2026-08-04 | 132 |
| Stonebridge Assoc. — Powder Mill Works | North Beaver & Mahoning twps | PA | 2026-08-05 | 131 |
| Smithfield Gateway Data Center | Smithfield Township | PA | 2026-08-12 | 124 |
| 900 Conshohocken Road | Plymouth Township | PA | 2026-08-17 | 119 |
| Burkhalter Road (4AM Development) | Statesboro | GA | 2026-08-18 | 118 |
| ...and 10 more (Aug 18 – Sep 24 hearings), see `PROJECTS_DF[stage=="Awaiting decision"]` |

Worth a human check on whether any of these quietly got a vote the registry hasn't caught — each one sits on a page telling a resident "decision pending" for 3–16 months.

## Stale registries

`REGISTRY_PROVENANCE` flags 2 of 15 registries as past shelf life (both have **no `as_of` on record**, which always counts as stale regardless of churn tier):

| Registry | as_of | churn |
|---|---|---|
| `DC_SITES_DF` | — none recorded — | medium (36mo shelf life) |
| `STATE_PUCS_DF` | — none recorded — | low (36mo shelf life) |

All 13 other registries are within their churn-based shelf life.

## Moratorium audit (expiring / expired / missing-source)

`scripts/verify_moratoriums.py --offline` over 904 sourced tracker rows:

| Check | Count |
|---|---|
| expired (no recorded outcome) | 66 |
| expiring (within declared term) | 99 |
| undated-term (no end date, no `term` declared) | 84 |
| unclassified-term | 77 |
| missing-source | 0 |
| stale-as-of (>180 days) | 0 |

904/904 rows carry a source; none are flagged stale-as-of this run. (Link-liveness wasn't checked — this was `--offline`.)

**Expiring within 14 days (21 rows) — time-critical, pages will read "Enacted" past the true end date if nobody acts:**

| Locality | State | Ends |
|---|---|---|
| Brookville | PA | 2026-12-14 (today) |
| Cumberland County | NC | 2026-12-15 |
| Starke County | IN | 2026-12-15 |
| Lycoming County | PA | 2026-12-15 |
| Spokane County | WA | 2026-12-15 |
| Fort Payne | AL | 2026-12-16 |
| Butler County | OH | 2026-12-16 |
| Archuleta County | CO | 2026-12-16 |
| Newton County | GA | 2026-12-16 |
| Webster County | MO | 2026-12-16 |
| Gates County | NC | 2026-12-17 |
| Waterville Township | OH | 2026-12-17 |
| Orion Township | MI | 2026-12-17 |
| Jackson County | MO | 2026-12-19 |
| Cache County | UT | 2026-12-20 |
| Peosta | IA | 2026-12-20 |
| Clinton | TN | 2026-12-22 |
| Coweta County | GA | 2026-12-23 |
| Snohomish County | WA | 2026-12-24 |
| Sedgwick County | KS | 2026-12-24 |
| Logan | UT | 2026-12-27 |

(52 total expire within 30 days — full list in `verify_moratoriums.py --offline` output.)

**Most recently expired (top 15 of 66) — term lapsed, no recorded extension/outcome:**

| Locality | State | Term ran to |
|---|---|---|
| Milford | UT | 2026-12-13 |
| Pittsburg | CA | 2026-12-10 |
| Howland Township | OH | 2026-12-10 |
| Green Charter Township | MI | 2026-12-09 |
| Lake County | FL | 2026-12-07 |
| Box Elder County | UT | 2026-12-07 |
| Center Township | PA | 2026-12-07 |
| Little Britain Township | PA | 2026-12-06 |
| Hazle Township | PA | 2026-12-05 |
| Johnson City | TN | 2026-12-03 |
| Braceville Township | OH | 2026-12-02 |
| Nashville | TN | 2026-12-01 |
| Forest Park | GA | 2026-11-29 |
| Brunswick | ME | 2026-11-29 |
| Bloomington | IL | 2026-11-26 |

## Review-queue backlog (counts + top items to promote this week)

**Moratorium candidates** (`data/moratorium_candidates.json`): 3,609 total — **3,220 new**, 338 promoted, 51 dismissed.

Top 10 newest `new` items with a guessed locality (785 of the 3,220 have one — read each against the locality's own .gov source before promoting, per CLAUDE.md):

| First seen | Locality | State | Title |
|---|---|---|---|
| 2026-12-14 | Chelan | — | Chelan County Weighs Six-month Pause On New Data Center Applications |
| 2026-12-13 | Mills | — | Mills County has no data centers yet, but leaders weigh an ordinance |
| 2026-12-12 | San Diego | — | San Diego City Council extends data center moratorium to protect resources |
| 2026-12-12 | San Diego | — | San Diego City Council extends data center moratorium |
| 2026-12-12 | City | — | City council approves first reading of data center moratorium in Elizabethton |
| 2026-12-12 | Randolph | — | Randolph County residents call for a moratorium on data centers |
| 2026-12-12 | Randolph | — | Randolph County Commission rejects proposed 12-month data center moratorium |
| 2026-12-12 | Elizabethton | — | Elizabethton City Council votes to approve 1-year moratorium on data center development |
| 2026-12-12 | Utah | UT | Utah County Commission adopts ordinance to allow data centers with restrictions |
| 2026-12-11 | Halifax County | — | Halifax County commissioners pass a 1-year moratorium on data centers |

The other 2,435 `new` items have no guessed locality at all (title-only headlines) and need a human to localize before triage.

**Project candidates** (`data/project_candidates.json`): 415 total — **303 new**, 65 promoted, 47 dismissed.

Top 10 newest `new` items:

| First seen | Locality | State | Title |
|---|---|---|---|
| 2026-12-08 | Talbot | — | Talbot County adds data centers to zoning ordinance. What did residents want? |
| 2026-12-08 | — | — | Alton Decides Against Stantec For Data Center Impact Study; Rezoning Hearing Canceled |
| 2026-12-08 | Talbot | — | Talbot County commissioners to hold public hearing on proposed zoning rules |
| 2026-12-08 | — | — | More from Massena's public hearing on data centers |
| 2026-12-08 | — | MI | Judge again delays rezoning meeting in Michigan township beset by data center worries |
| 2026-12-08 | — | — | New Orleans looks to keep massive data centers out with new zoning rules |
| 2026-12-08 | — | — | Archbald to consider new zoning map reining in data centers |
| 2026-12-08 | — | — | Mich. Zoning Act Violation Delays Data Center Public Hearing |
| 2026-12-08 | — | — | Hearing tonight on proposed Niles data center zoning |
| 2026-12-08 | — | GA | Georgia city manager used ChatGPT to draft a data center ordinance with a zoning district |

No candidates were promoted or dismissed by this run — promotion requires a human reading each locality's own .gov source (CLAUDE.md).
