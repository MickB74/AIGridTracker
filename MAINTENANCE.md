# GridWatch AI — Weekly Data-Freshness Digest

_Generated 2026-12-21 (UTC) — read-only audit, no registry edits, no candidates promoted/dismissed._

**Headline: 81 moratoriums expired, 93 expiring within ~60 days, 0 upcoming hearings scheduled on the project tracker (20 projects stuck "awaiting decision"), 2 stale registries, 3,704 un-triaged candidates.**

## Upcoming hearings (next 30 days)

**None.** `PROJECTS_DF` has zero rows with a future `hearing_date` — nothing is in the `hearing` phase at all right now.

That's itself a data-quality flag: **20 projects sit in "Awaiting decision"** (a hearing happened, no decision date was ever recorded), several well past stale. Oldest first:

- **Wolcott Data Center** (Mid-America Commerce Park), IN — heard 2025-08-11, no decision in 16+ months
- **TeraWulf Cayuga data center** (former Cayuga Power Plant), NY — heard 2026-04-27
- **Cave City data center** (Kentucky Industrial Alliance), KY — heard 2026-07-20
- **Project Iron Spur**, NC — heard 2026-07-30
- **Posey County data center** (Boberg/Hoenert Roads), IN — heard 2026-08-04
- **Project Double Reed** (Stream US Data Centers at STAMP), NY — heard 2026-08-03
- **Stonebridge Associates** (Powder Mill Works), PA — heard 2026-08-05
- plus 13 more heard between 2026-08-12 and 2026-09-24 (Smithfield Gateway PA, 900 Conshohocken Rd PA, Burkhalter Rd GA, Manse Technology Campus/Project Blackjack NV, Site Layer 4 WY, La Osa AZ, Kearney NE, Aligned–Pataskala OH, Project Flex MI, BCG Cedar Creek TX, Prime Data Centers–Starpointe PA, Dickerson Campus/Atmosphere MD, Plaza 500/Lincolnia VA)

Action: someone should check whether these have decisions on the record that just never got entered, before the site keeps saying "decision pending" on something that was actually approved/denied months ago.

## Stale registries

`REGISTRY_PROVENANCE` flags 2 of 16 bulk registries past shelf life or with no `as_of`:

| Registry | as_of | churn | Issue |
|---|---|---|---|
| `DC_SITES_DF` | None | medium | No verification date recorded at all. Per-row attribution varies (first-party vs. compiled trade-press) — check the attribution column before citing. |
| `STATE_PUCS_DF` | None | low | No verification date recorded. Commission names/links are stable, but a moved URL wouldn't be caught. |

## Moratorium audit (offline, `verify_moratoriums.py --offline`)

908/908 tracker rows sourced, 337 total findings:

| Check | Count |
|---|---|
| expired | 81 |
| expiring (soon) | 93 |
| undated-term | 86 |
| unclassified-term | 77 |
| missing-source | 0 |
| stale-as-of (>180d) | 0 |

**Expiring soonest** (watch for extension/lapse — top 20 of 93):

| Locality | State | Ends | Days left |
|---|---|---|---|
| Clinton | TN | 2026-12-22 | 1 |
| Coweta County | GA | 2026-12-23 | 2 |
| Sedgwick County | KS | 2026-12-24 | 3 |
| Logan | UT | 2026-12-27 | 6 |
| Loudon County | TN | 2026-12-30 | 9 |
| Hays County | TX | 2026-12-31 | 10 |
| Saginaw | MI | 2026-12-31 | 10 |
| Wendell | NC | 2026-12-31 | 10 |
| Fluvanna County | VA | 2026-12-31 | 10 |
| Luther | OK | 2026-12-31 | 10 |
| Bulloch County | GA | 2026-12-31 | 10 |
| Clayton County | GA | 2026-12-31 | 10 |
| Marietta | GA | 2026-12-31 | 10 |
| Mitchell County | IA | 2026-12-31 | 10 |
| Phillips County | CO | 2026-12-31 | 10 |
| Versailles | KY | 2026-12-31 | 10 |
| Georgetown | KY | 2026-12-31 | 10 |
| Shelby County | KY | 2026-12-31 | 10 |
| Pawhuska | OK | 2026-12-31 | 10 |
| Baltimore County | MD | 2027-01-01 | 11 |

(73 more expiring by ~2027-02-18 — full list in the script's `--out` worklist, not reproduced here.)

**Expired, needs a status check** (lapsed / extended / permanent? — 81 total, most urgent first by how long ago):

| Locality | State | Term ran to |
|---|---|---|
| Groton | CT | 2023-06-21 |
| Madison County | NC | 2024-06-13 |
| Mason | MI | 2026-02-03 |
| Jerome Township | OH | 2026-06-01 |
| Lenox Township | MI | 2026-06-02 |
| Waterville | OH | 2026-06-08 |
| Montour County | PA | 2026-04-30 |
| Aurora | IL | 2026-03-24 |
| Montebello | CA | 2026-03-28 |
| Griffin | GA | 2026-07-12 |
| Brevard | NC | 2026-07-02 |

(70 more expired between 2026-08-02 and 2026-12-20 — see full worklist. Groton, CT and Madison County, NC are the two oldest lapses on record — 3+ years and 2+ years respectively — worth a priority look since they're the most likely to actually be resolved one way or another by now.)

## Review-queue backlog

| Queue | Total | `new` (awaiting triage) | `promoted` | `dismissed` |
|---|---|---|---|---|
| `data/moratorium_candidates.json` | 3,770 | 3,381 | 338 | 51 |
| `data/project_candidates.json` | 435 | 323 | 65 | 47 |

**Top 10 newest moratorium candidates to triage this week:**

- [2026-12-20] Liberty County (?) — "Liberty County planners propose data center ordinance"
- [2026-12-20] St. Joe (?) — "Residents press St. Joe County Council to pause data centers near Potato Creek"
- [2026-12-20] Bethel Township (?) — "Bethel Township Planning Commission receives draft data center ordinance"
- [2026-12-19] Yukon (?) — "Yukon leaders to consider temporary pause on data center applications"
- [2026-12-19] Union (?) — "*BREAKING* Data center on hold after Union moratorium passes"
- [2026-12-19] Fresno, CA — "Fresno data center ban delayed after trade reps strongly oppose"
- [2026-12-19] (unresolved) — "City Council bans large data centers, eyeing citywide cap on facilities"
- [2026-12-19] Fair Lawn, NJ — "Fair Lawn Approves Data Center Ban At Former Nabisco Site"
- [2026-12-19] Yukon (?) — "Yukon approves data center moratorium amid threat of legal action" (likely same action as above, two headlines)
- [2026-12-19] Plattsburgh (?) — "Town of Plattsburgh considers moratorium on data centers"

**Top 10 newest project candidates to triage this week:**

- [2026-12-15] Manning (?) — "Manning City Council to Hold Public Hearings on Proposed Data Center Tuesday"
- [2026-12-15] Salem (?) — "Salem city councilors consider advancing stopgap data center zoning changes"
- [2026-12-15] Dickinson County (?) — "Dickinson County Supervisors to hold public hearings on zoning amendments for data centers"
- [2026-12-15] Massillon (?) — "Massillon delays vote on data center rezoning; public hearing slated"
- [2026-12-15] Columbia (?) — "Landowner clarifies intent for land proposed for rezoning"
- [2026-12-15] Glen Carbon (?) — "Glen Carbon to hold public hearing on data center permit pause"
- [2026-12-15] Candler County (?) — "Candler County tables data center rezoning request"
- [2026-12-15] (unresolved), WY — "Bedrock's 2-GW Wyoming Data Center Plan Heads to Zoning Review"
- [2026-12-15] Selma (?) — "Selma Data Center Public Hearing Postponed At Developer's Request"
- [2026-12-15] Spotsylvania (?) — "Spotsylvania Board of Supervisors exploring major increase to data center tax rate"

Yukon and Fresno items look time-critical if a vote already happened — worth researching the locality's own .gov page first, per the CLAUDE.md promotion rule.
