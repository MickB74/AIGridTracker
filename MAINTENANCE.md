# GridWatch AI — Weekly Data Freshness Digest

_Generated 2026-11-30 (UTC) by the automated maintenance steward. Read-only report — nothing in `src/` or `web/` was changed. Promotion/dismissal of queue items and registry edits are human steps._

**Headline: 54 moratoriums already past their term, 85 more expiring within 60 days, 2 registries flagged stale, 0 upcoming project hearings scheduled, ~2,884 unreviewed moratorium leads (340 cheap to promote).**

## Upcoming hearings (next 30 days)

`PROJECTS_DF` / `project_status()`: **0 projects** have a `hearing_date` in the future within the next 30 (or even 45, the code's own `hearing_soon` window) days. In fact there are currently **zero** rows in the "Hearing scheduled" phase at all.

- **20 projects are stuck in "Awaiting decision"** — hearing already happened, no `decided_date` recorded yet. These have gone quiet and are worth a check-in call to the clerk; oldest on record: Plaza 500 (Lincolnia), Lincolnia (Fairfax County) VA — heard 2026-09-24, still no decision >2 months later. Others pending since August: Dickerson Data Center Campus (MD, heard 09-10), Prime Data Centers – Starpointe (PA, 08-31), La Osa (AZ, 08-26), Site Layer 4 (WY, 08-26), Aligned – Pataskala (OH, 08-25), BCG Cedar Creek (TX, 08-24), Project Flex (MI, 08-24), Kearney Data Center (NE, 08-21), Burkhalter Road (GA, 08-18), + 10 more.
- Action: either these projects have real upcoming hearing dates that haven't been entered into `PROJECTS_DF` yet, or the decisions are genuinely stalled — worth a human spot-check on the newest few before next week's digest.

## Stale registries

`registry_provenance()` over `REGISTRY_PROVENANCE` (15 tracked registries): **2 flagged stale**, both for having no `as_of` at all (treated as stale by definition, regardless of churn).

| Registry | as_of | churn | months_old |
|---|---|---|---|
| `DC_SITES_DF` | — (none recorded) | medium (18mo shelf life) | — |
| `STATE_PUCS_DF` | — (none recorded) | low (36mo shelf life) | — |

The other 13 tracked registries are within their churn-based shelf life.

## Moratorium audit (`verify_moratoriums.py --offline`)

899 rows in `MORATORIUMS_DF`. No link-checking this run (offline mode) — `missing-source` and `stale-as-of` both came back **0** either way.

- **Expired: 54** — term ran out, `effective_status` on the page will already read "Expired," but each needs a human read of the source to confirm lapsed vs. extended vs. made permanent. Full list (locality, state, term end date):
  - Bloomington IL (2026-11-26), Meridian Township MI (2026-11-19), Washington Township (Macomb Co.) MI (2026-11-23), Marshalltown IA (2026-11-23), Minneapolis MN (2026-11-21), Putnam County IN (2026-11-17), Riley County KS (2026-11-12), Dickinson County IA (2026-11-12), Forest Park GA (2026-11-29), Brunswick ME (2026-11-29) — **these 10 lapsed in just the last ~2 weeks**, highest priority.
  - Older lapses (2026-06 through 2026-10, 41 rows): Brevard NC, Augusta GA, Vienna Township (Trumbull Co.) OH, Hogansville GA, Massillon OH, Birmingham AL, Wixom MI, Lodi Township MI, York Township MI, Lenox Township MI, White County IN, Cleveland OH, Jerome Township OH, Mount Orab OH, Waterville OH, Indio CA, Lowndes County GA, Covington GA, Floyd County GA, Kingsland GA, Roswell GA, Saugatuck Township MI, Griffin GA, Leavenworth County KS, Caledonia Township MI, Lyon Charter Township MI, Waterford Township MI, Calaveras County CA, Escondido CA, Eureka CA, Morgan Hill CA, Upper Burrell Township PA, Rockdale County GA, Butler Township PA, Smithfield Township PA, West Whiteland Township PA, Plainfield IL, Wichita KS, Aurora IL (2026-03), Mason MI (2026-02), Montour County PA (2026-04), Montebello CA (2026-03).
  - Two long-stale outliers predating 2026 entirely: **Groton CT (ran to 2023-06-21)** and **Madison County NC (ran to 2024-06-13)** — these should be checked first; a 2-3 year-old "Enacted" moratorium with no resolution recorded is the kind of row a resident could cite and get publicly corrected.

- **Expiring soon (≤60 days): 85** — not broken, just need the extension-or-lapse watched. Most urgent (≤14 days out): Nashville TN (12/01, 1d), Braceville Township OH (12/02, 2d), Johnson City TN (12/03, 3d), Hazle Township PA (12/05, 5d), Little Britain Township PA (12/06, 6d), Lake County FL (12/07, 7d), Box Elder County UT (12/07, 7d), Center Township PA (12/07, 7d), Green Charter Township MI (12/09, 9d), Pittsburg CA (12/10, 10d), Howland Township OH (12/10, 10d), Milford UT (12/13, 13d), Brookville PA (12/14, 14d). Remaining 72 land between 15 and 60 days out.

- **No end date recorded, no `term` declared (`unclassified-term`): 78 rows** — can't tell permanent ban from unresearched pause. Includes a block of 7 Nebraska counties all sourced to one Nebraska Public Media roundup (Custer, Dundy, Furnas, Hayes, Harlan, Johnson, Kearney), plus Palmyra MO, Shutesbury MA, Morristown VT, Clarendon County SC, Easthampton MA, and 66 more.
- **Declared term but no recorded end date (`undated-term`): 84 rows** — term kind is set (e.g. `until_event`/`fixed_undated`) but the actual date is still missing.
- **missing-source: 0** · **stale-as-of (>180d): 0** — clean on both, for this offline pass.

## Review-queue backlog

**Moratorium candidates** (`data/moratorium_candidates.json`): 3,251 total — **2,884 `new`** (awaiting review), 316 promoted, 51 dismissed.
Ranked by `triage_moratorium_candidates.py` (drops already-published localities, 2,093 still open): **Tier A (cited, cheap) = 340**, Tier B (structured, no source yet) = 1, Tier C (thin) = 91, Tier D (unlocated headline) = 1,661.

Top 10 Tier-A candidates to promote this week (publisher link + locality already in hand):
1. Eugene, OR? — "Residents urge Eugene City Council to consider data center moratorium amid AI growth" (6 outlets)
2. Hudson, NY? — "Scenic Hudson president praises Gov. Hochul's moratorium on data centers" (3 outlets)
3. Pitt County, NC? — "Pitt County to hold public hearing on data center moratorium" (3 outlets)
4. St. Cloud, MN? — "St. Cloud City Council starts process toward data center moratorium" (3 outlets)
5. Butler Twp. — "Butler Twp. supervisors to consider data center ordinance on Oct. 13" (2 outlets)
6. Cameron County, TX — "Cameron County rejects tax abatement for SpaceX's $24B data center" (2 outlets)
7. Cameron County, TX (dup coverage) — "Cameron County Rejects SpaceX Data Center Tax Break" (2 outlets)
8. (unresolved "City") — "City council to vote on data center moratorium" (2 outlets) — needs locality identified by hand
9. (unresolved "City") — "City council passes restrictions on data center growth after public hearing" (2 outlets)
10. Dalton, GA? — "UPDATE: Dalton City Council won't place moratorium on data center development" (2 outlets) — note: this one reads as a **non-enactment**, confirm before promoting since it may not belong in the registry at all.

**Project candidates** (`data/project_candidates.json`): 370 total — **258 `new`**, 65 promoted, 47 dismissed. No ranking script exists for this queue yet (only the moratorium queue has `triage_moratorium_candidates.py`); newest 10 unreviewed by `first_seen` (all 2026-11-24):
1. Dauphin County, PA? — "Dauphin County Planning Commission weighs in on zoning request that would allow data [centers]"
2. (locality unresolved) — "Proposed data center scrutinized at public hearing"
3. (locality unresolved) — "East Providence Leader Urges Data Center Zoning Hearing" (likely East Providence, RI)
4. (locality unresolved) — "Norfolk considers requiring council approval for large data centers" (likely Norfolk, VA)
5. (locality unresolved) — "Fayette sets public hearing for data center zoning ordinance"
6. (locality unresolved) — "Zoning hearing involving data center opened in West Conshohocken" (PA)
7. (locality unresolved) — "MONDAY PUBLIC HEARING TO ALLOW COMMENT ON PROPOSED DATA CENTER ORDINANCE"
8. (locality unresolved) — "Planning Commission Recommends Rules for Data Centers"
9. (locality unresolved) — "Appeals court upholds Shreveport data center permit" (LA)
10. McIntosh County, GA? — "McIntosh County mandates special use permits for potential data centers"

---
_No registry rows, review-queue statuses, or site output were modified by this run. All numbers above come from `scripts/verify_moratoriums.py --offline`, `scripts/triage_moratorium_candidates.py`, `src/constants.py` (`REGISTRY_PROVENANCE`, `PROJECTS_DF`), and the two `data/*_candidates.json` queues._
