# Weekly data-freshness digest — 2026-12-28

**4,215 items need a human look this week: 0 hearings scheduled in the next 30 days, 85 expired + 97 expiring-soon + 86 undated-term + 77 unclassified-term moratorium rows (345 total), 2 stale registries, and a review-queue backlog of 3,522 new moratorium candidates / 346 new project candidates.**

## Upcoming hearings (next 30 days)

None. `PROJECTS_DF`/`project_status` show zero rows with `days_to_hearing` between 0 and 30 (`hearing_soon` is `False` for all 296 projects). Only 20 of 296 projects carry a `hearing_date` at all, and every one of those is in the past (range: -504d to -95d) with `stage == "Awaiting decision"` — i.e. the tracker has no record of a decision ever landing. Oldest open one: **Wolcott Data Center (Mid-America Commerce Park), White County, IN**, hearing 2025-08-11 (504 days ago), still "Awaiting decision." Worth a research pass to see if any of these 20 actually resolved and the row just never got updated — not done here, since that's a per-row primary-source read, not a summary job.

## Stale registries

`REGISTRY_PROVENANCE` flags 2 of 16 registries as past-shelf-life (both for having no `as_of` at all, not for churn):

| Registry | as_of | churn | Why flagged |
|---|---|---|---|
| `DC_SITES_DF` | *(none recorded)* | medium | No verification date recorded — campus registry (operator/tenant/filing LLC attribution) |
| `STATE_PUCS_DF` | *(none recorded)* | low | No verification date recorded — PUC directory (low churn, but still undated) |

The other 14 registries (`STATE_RATE_TREND`, `STATE_DC_DF`, `STATE_GRID_PROFILES`, `HOUSE_RACES_2026`, `SENATORS`, `SENATE_WINNERS_2026`, `MORATORIUMS_DF`, `MEGA_PROJECTS_DF`, `PROJECTS_DF`, `EXECUTIVES_DF`, `STATE_STUDIES`, `STATE_PERMIT_PORTALS`, `DC_STATE_LAWS`, `DC_CLEAN_ENERGY_LAWS_DF`) are all within their churn-based shelf life.

## Moratorium audit (offline — no link checks this run)

`scripts/verify_moratoriums.py --offline`: 345 findings across 908 sourced tracker rows. Zero `missing-source` and zero `stale-as-of` findings — every row has a source and no `as_of` has drifted past its churn window.

| Check | Count |
|---|---|
| expired | 85 |
| expiring (≤60d) | 97 |
| undated-term | 86 |
| unclassified-term | 77 |

**Expiring within 14 days (24 rows) — watch for an extension or lapse:**
- Loudon County, TN — ends 2026-12-30 (2d)
- Hays County, TX — ends 2026-12-31 (3d)
- Saginaw, MI — ends 2026-12-31 (3d)
- Wendell, NC — ends 2026-12-31 (3d)
- Fluvanna County, VA — ends 2026-12-31 (3d)
- Luther, OK — ends 2026-12-31 (3d)
- Bulloch County, GA — ends 2026-12-31 (3d)
- Clayton County, GA — ends 2026-12-31 (3d)
- Marietta, GA — ends 2026-12-31 (3d)
- Mitchell County, IA — ends 2026-12-31 (3d)
- Phillips County, CO — ends 2026-12-31 (3d)
- Versailles, KY — ends 2026-12-31 (3d)
- Georgetown, KY — ends 2026-12-31 (3d)
- Shelby County, KY — ends 2026-12-31 (3d)
- Pawhuska, OK — ends 2026-12-31 (3d)
- Baltimore County, MD — ends 2027-01-01 (4d)
- Paulding County, GA — ends 2027-01-01 (4d)
- Ashville, OH — ends 2027-01-02 (5d)
- Independence, MO — ends 2027-01-02 (5d)
- Grand County, UT — ends 2027-01-03 (6d)
- Northville, MI — ends 2027-01-06 (9d)
- Colleton County, SC — ends 2027-01-07 (10d)
- Bay County, FL — ends 2027-01-08 (11d)
- Boyd County, KY — ends 2027-01-09 (12d)

(73 more expire between day 13 and day 60 — full list in `scripts/verify_moratoriums.py --offline` output.)

**Expired — most recently lapsed (top 10 of 85), highest risk of still being cited as current:**
- Logan, UT — ran to 2026-12-27
- Sedgwick County, KS — ran to 2026-12-24
- Coweta County, GA — ran to 2026-12-23
- Clinton, TN — ran to 2026-12-22
- Cache County, UT — ran to 2026-12-20
- Peosta, IA — ran to 2026-12-20
- Jackson County, MO — ran to 2026-12-19
- Gates County, NC — ran to 2026-12-17
- Waterville Township, OH — ran to 2026-12-17
- Orion Township, MI — ran to 2026-12-17

**Expired — longest-stale (top 10 of 85):**
- Groton, CT — ran to 2023-06-21 (2.5 years)
- Madison County, NC — ran to 2024-06-13
- Mason, MI — ran to 2026-02-03
- Aurora, IL — ran to 2026-03-24
- Montebello, CA — ran to 2026-03-28
- Montour County, PA — ran to 2026-04-30
- Jerome Township, OH — ran to 2026-06-01
- Lenox Township, MI — ran to 2026-06-02
- Waterville, OH — ran to 2026-06-08
- Brevard, NC — ran to 2026-07-02

86 undated-term and 77 unclassified-term rows are not individually listed here — each needs a `term` read off the ordinance, not a batch guess (CLAUDE.md: never infer `term` from the `note` text).

## Review-queue backlog

| Queue | New (awaiting review) | Promoted | Dismissed | Total |
|---|---|---|---|---|
| `data/moratorium_candidates.json` | 3,522 | 338 | 51 | 3,911 |
| `data/project_candidates.json` | 346 | 65 | 47 | 458 |

**The moratorium candidate backlog has roughly doubled since the last digest (was 1,765) and the project backlog has quadrupled (was 83)** — the weekly scanners are outpacing triage. Worth deciding whether `triage_moratorium_candidates.py`'s tiering needs a larger slice of human time per week, or whether the scan queries are too broad.

**Top 10 newest moratorium leads to triage:**
- [2026-12-27] Japan residents sue GLP to halt data center project, first suit against developer
- [2026-12-27] Windsor Council Seeks Data Center Pause, Tax Relief
- [2026-12-27] Newark hits pause on new data centers as local bans spread across the state
- [2026-12-27] Tokyo Residents Sue to Halt Data Center Construction
- [2026-12-27] Nscale Data Centre for Anthropic Partly Collapsed Before Work Halt
- [2026-12-27] Public Meetings: Data Center Ordinance Discussion Expected At Both City, County Meetings
- [2026-12-27] Gov. Hochul signs law extending state's moratorium on data centers through 2027 — likely a `MORATORIUMS_DF` state-level row update, not just a new locality
- [2026-12-26] Sherman, ?? — Sherman council tables data center zoning change, approves park and senior convention center projects
- [2026-12-26] ?? (OH) — SoftBank's $500B Ohio data center bet tested by unit IPO pause: Bloomberg
- [2026-12-26] Eatonton, ?? — Eatonton City Council delays decision on proposed data center after hours of public opposition

**Top 10 newest project leads to triage:**
- [2026-12-21] Walls, MS — mayor calls special meeting to vote on rezoning application amid data center concerns
- [2026-12-21] Massillon, ?? (guessed WA, likely OH) — City Council to vote on proposed data center zoning change near Washington High School
- [2026-12-21] Solon Township, ?? — residents demand transparency on data center ordinance during rescheduled public hearing
- [2026-12-21] ?? — Data center zoning updates head to Planning Commission for review, public hearing
- [2026-12-21] Rowlett, ?? — staff recommends delaying data center zoning decision
- [2026-12-21] Recovery Township, ?? — public hearing scheduled on data center zoning
- [2026-12-21] Massillon, ?? — property rezoning for new data center draws crowd to hearing
- [2026-12-21] Trainer / Delco, ?? — data center proposal can move forward after zoning board rejects church's challenge
- [2026-12-21] Peoria, ?? — City Council approves new data center zoning rules
- [2026-12-21] North Myrtle Beach, ?? — council starts work on data center zoning rules

`guess_state` is the scanner's own guess, not registry fact (CLAUDE.md: never print it as fact) — several of the above resolved to `None` or a wrong state and need a human read of the actual article before promotion.
