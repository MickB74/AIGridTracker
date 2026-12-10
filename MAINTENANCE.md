# Weekly data-freshness digest — 2026-12-07

**314 moratorium-tracker rows need a human look this week: 0 project hearings scheduled in the next 30 days (20 awaiting a decision with no date), 59 expired + 93 expiring-soon + 84 undated-term + 78 unclassified-term moratorium rows, 2 stale registries, and a review-queue backlog of 3,054 new moratorium candidates / 274 new project candidates.**

## Upcoming hearings (next 30 days)

`PROJECTS_DF` / `project_status()`: **no project has a scheduled hearing in the next 30 days.**

20 projects are instead in **"Awaiting decision"** — hearing already held, no decision recorded yet, so a ruling could land with no further public notice. Most recent first:

| Project | Locality | Hearing held |
|---|---|---|
| Dickerson Data Center Campus (Atmosphere) | Dickerson (Montgomery County), MD | 2026-09-10 |
| Lincolnia / Plaza 500 | Lincolnia (Fairfax County), VA | 2026-09-24 |
| Prime Data Centers — Starpointe Business Park | Hanover Township (Washington County), PA | 2026-08-31 |
| BCG Cedar Creek Campus | Cedar Creek (Bastrop County), TX | 2026-08-24 |
| Project Flex | Lyon Township (Oakland County), MI | 2026-08-24 |
| La Osa | Pinal County (near Eloy), AZ | 2026-08-26 |
| Site Layer 4 Data Center Campus | Wheatland (Platte County), WY | 2026-08-26 |
| Aligned Data Centers — Pataskala industrial park | Pataskala (Licking County), OH | 2026-08-25 |
| Kearney Data Center | Kearney, NE | 2026-08-21 |
| Manse Technology Campus (fka Project Blackjack) | Pahrump (Nye County), NV | 2026-08-18 |

(10 more awaiting decision, oldest hearing 2025-08-11 — Wolcott Data Center, White County, IN — now 16 months with no recorded vote.)

## Stale registries

`registry_provenance()` over `REGISTRY_PROVENANCE`: **2 of 15** registries flagged (no `as_of` recorded — treated as stale regardless of churn tier):

| Registry | as_of | churn | Note |
|---|---|---|---|
| `DC_SITES_DF` | None | medium | No verification date recorded — shelf life 18mo once dated |
| `STATE_PUCS_DF` | None | low | No verification date recorded — shelf life 36mo once dated |

Action: set a real `as_of` on each (or confirm they were never populated) rather than leaving them silently uncaptioned.

## Moratorium audit (`verify_moratoriums.py --offline`)

899/899 tracker rows carry a `source`; 44/44 quotable claims (case studies, benchmarks, concessions) carry a citation + `as_of`. **Missing-source: 0. Stale `as_of` (>180d): 0.** Link-checking was skipped (`--offline`), so nothing below has been confirmed to still resolve.

| Check | Count |
|---|---|
| expired | 59 |
| expiring (≤60d) | 93 |
| undated-term (`fixed_undated`, no end date) | 84 |
| unclassified-term (`term_kind=unknown`) | 78 |

### Expired — term end date has passed, `effective_status` needs confirming (59)

Oldest lapse first (longest-overdue, most likely to have gone stale without anyone noticing):

| Locality | State | Term ended |
|---|---|---|
| Groton | CT | 2023-06-21 |
| Madison County | NC | 2024-06-13 |
| Mason | MI | 2026-02-03 |
| Aurora | IL | 2026-03-24 |
| Montebello | CA | 2026-03-28 |
| Montour County | PA | 2026-04-30 |
| Jerome Township | OH | 2026-06-01 |
| Lenox Township | MI | 2026-06-02 |
| Waterville | OH | 2026-06-08 |
| Brevard | NC | 2026-07-02 |
| Griffin | GA | 2026-07-12 |
| Lodi Township | MI | 2026-08-02 |
| Kingsland | GA | 2026-08-09 |
| Saugatuck Township | MI | 2026-08-11 |
| Leavenworth County | KS | 2026-08-11 |

(44 more, running through the most recent lapses: Washington Township (Macomb Co.) MI and Marshalltown IA both 2026-11-23, Bloomington IL 2026-11-26, Forest Park GA and Brunswick ME both 2026-11-29, Nashville TN 2026-12-01, Braceville Township OH 2026-12-02, Johnson City TN 2026-12-03, Hazle Township PA 2026-12-05, Little Britain Township PA 2026-12-06 — i.e. several lapsed in just the last two weeks. Full list on request.)

Each needs its source re-read to set `effective_status` (lapsed / extended / rescinded / became permanent zoning) — the audit doesn't guess.

### Expiring soon — within 60 days (93)

Nearest-first, the 23 inside two weeks:

| Locality | State | Ends |
|---|---|---|
| Lake County | FL | 2026-12-07 |
| Box Elder County | UT | 2026-12-07 |
| Center Township | PA | 2026-12-07 |
| Green Charter Township | MI | 2026-12-09 |
| Pittsburg | CA | 2026-12-10 |
| Howland Township | OH | 2026-12-10 |
| Milford | UT | 2026-12-13 |
| Brookville | PA | 2026-12-14 |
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

(70 more between late December and early February 2027 — heavy Ohio/Michigan/Georgia/Pennsylvania/Oklahoma/Kentucky concentration of 6-month "Enacted" terms all clustering around year-end. Full list on request.)

Three rows — **Box Elder County UT** and **Center Township PA** end *today* (2026-12-07) — need the fastest turnaround: by next week's run they'll either show as newly expired or need their `expires`/status updated for an extension.

### Undated term (84) and unclassified term (78)

Not immediately time-critical but a growing data-quality backlog: 84 rows have a stated fixed duration with no recorded end date (the page can't expire them), and 78 more have no `term` declared at all — could be permanent bans or unresearched pauses, and the page can't tell the reader which. Combined, that's 162 of 899 tracker rows (18%) where term status is unresolved.

## Review-queue backlog

**Not promoted or dismissed — read-only counts, no triage performed here.**

| Queue | New (awaiting review) | Total |
|---|---|---|
| `data/moratorium_candidates.json` | 3,054 | 3,421 (316 promoted, 51 dismissed) |
| `data/project_candidates.json` | 274 | 386 (65 promoted, 47 dismissed) |

Of the 3,054 new moratorium candidates, 745 have a non-generic `guess_locality` resolved. `triage_moratorium_candidates.py --tier A` separately finds 367 "cited" candidates (link or named document already in hand) — the fastest to promote — out of 2,221 distinct untracked candidates (511 already-published dropped).

### Newest moratorium candidates with a resolved locality (of 745)

| First seen | Locality | Title |
|---|---|---|
| 2026-12-06 | Groveland | Groveland Township PC OKs data center ordinance |
| 2026-12-05 | St. Cloud | St. Cloud City Council to Propose Moratorium on Data Centers, Public Hearing to Follow |
| 2026-12-05 | Dickson | Dickson County moves to regulate data centers ahead of moratorium expiration |
| 2026-12-05 | Greenville | Previously undisclosed data center seeks key Greenville County approval week after moratorium |
| 2026-12-04 | East Hempfield | East Hempfield Township adopts ordinance regulating potential data center development |
| 2026-12-04 | Dublin | Dublin City Council approves 45-day data center moratorium |
| 2026-12-04 | Hazelwood | Hazelwood City Council delays data center moratorium, advances permit requests |
| 2026-12-04 | Dickson | Dickson County considers strict new data center zoning rules as moratorium nears expiration |
| 2026-12-04 | Middlesex | Middlesex Borough's Data Center Ban Proposal: What We Know So Far |
| 2026-12-04 | East Orange | East Orange City Council Bans Data Centers |

*Locality/state guesses above are the scanner's own inference, not confirmed — verify against the locality's own .gov source before promoting, per CLAUDE.md.*

### Newest project candidates with a resolved locality (of 100)

| First seen | Locality | Title |
|---|---|---|
| 2026-12-01 | Opelika | Opelika Planning Commission approves controversial rezoning that could allow data center |
| 2026-12-01 | Talbot | Talbot County planning board makes recommendation on data center ordinance |
| 2026-12-01 | Woodbury | Woodbury County Zoning Commission hears data center concerns in Salix |
| 2026-11-24 | Dauphin County | Dauphin County Planning Commission weighs in on zoning request that would allow data center |
| 2026-11-24 | McIntosh | McIntosh County mandates special use permits for potential data centers |
| 2026-11-24 | Spotsylvania | Spotsylvania County board approves 550-acre data center site despite fierce opposition |
| 2026-11-24 | Loudoun | Loudoun County pauses new data center applications for a year |
| 2026-11-24 | Sangamon | Sangamon County Board approves a controversial data center project |
| 2026-11-24 | Effingham | Effingham County commissioners approve site plans for data center |
| 2026-11-24 | Effingham | Effingham County approves OpenAI data center site plan, delays vote on future applications |

Promotion still requires reading each locality's own .gov source for `source` + `as_of` — nothing above has been promoted or dismissed by this run.
