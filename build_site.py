"""
Static-site generator for the public front door (Vercel).

Renders web/ from the registries in src/constants.py:
  - index.html            landing page
  - states/<slug>.html    51 enriched state one-pagers (PUC, moratoriums,
                          DC sites, officials, CBA wins, case studies, muni league)
  - health-risks.html     sourced health-risks page (mirrors the infographic)
  - moratoriums.html       moratorium tracker + case study outcomes
  - impact.html           client-side impact calculator (JS, embedded coefficients)
  - blog/index.html       blog index (all posts, newest first)
  - blog/<slug>.html      individual blog post pages with prev/next nav
  - assets/               logo + downloadable health-risks PDF
  - sitemap.xml, robots.txt, vercel.json (cleanUrls)

Usage:
    python3 build_site.py
    # optionally: SITE_URL=https://gridwatch.example python3 build_site.py

Commit the regenerated web/ whenever constants change. On Vercel: import
the repo, set Root Directory to `web`, framework "Other", no build step.
"""

import hashlib
import functools
import html
import json
import math
import os
import pathlib
import re
import shutil
import urllib.parse

import markdown
import pandas as pd

from src.blog_art import art_svg, ART_THEMES, theme_for
from src.blog_content import BLOG_STORIES, ABOUT_SECTION
from src.alerts import build_alerts, LOOKAHEAD_DAYS as ALERT_LOOKAHEAD
from src.briefs import MEETING_ADVICE
from src.permit_lookup import (
    document_checklist, grid_operators, known_permits, provenance_note,
    sections as permit_sections, state_portal,
)
from src.constants import (
    STATE_RATE_TREND,
    AI_COMPETITORS_DF, STATE_STUDIES, MODEL_CLAUSES,
    STATE_GRID_PROFILES, STATE_DC_DF, STATE_DC_NATIONAL,
    STATE_PUCS_DF, MORATORIUMS_DF,
    PROJECTS, PROJECTS_DF, PROJECT_EVENTS, project_status,
    MORATORIUM_OUTCOMES, HEALTH_RISKS, HEALTH_RISK_GROUPS,
    CBA_BENCHMARKS, COMPANY_CONCESSIONS, INDUSTRY_LOBBY, LOBBY_META_SOURCES,
    TACTICS_PLAYBOOK,
    PROJECT_STAGES, OUTREACH_TIPS, ENTITY_TELLS, FILING_ENTITIES,
    DC_SITES_DF, LOCAL_OFFICIALS_DF, LOCAL_BODIES_DF, STATE_MUNI_LEAGUES,
    OPERATORS_DF, EXECUTIVES_DF, MEGA_PROJECTS_DF,
    ERCOT_LL_VINTAGE, ERCOT_LL_DC_SHARE, ERCOT_LL_FUNNEL,
    GOOGLE_2025_HEADLINE, META_2024_HEADLINE,
    MICROSOFT_ENV_HEADLINE, AWS_ENV_HEADLINE,
    GOOGLE_DC_ELECTRICITY, GOOGLE_GHG, GOOGLE_WATER,
    GOOGLE_PUE_FLEET, GOOGLE_PUE_SITES_DF, GOOGLE_CFE_BY_GRID_DF,
    META_DC_ELECTRICITY, META_DC_CAMPUS_ELECTRICITY, META_GHG,
    META_WATER, META_EFFICIENCY,
    EQUINIX_2024_HEADLINE, DIGITAL_REALTY_2024_HEADLINE,
    EDGECONNEX_2024_HEADLINE, STACK_2023_HEADLINE,
    CYRUSONE_2023_HEADLINE, VANTAGE_2023_HEADLINE,
    COREWEAVE_PROFILE, QTS_PROFILE, SWITCH_PROFILE, COMPASS_PROFILE,
    DC_CLEAN_ENERGY_LAWS_DF,
    SOURCES, registry_provenance, has_value, COVERS_LABELS,
    QUERY_COEFFS, TOKEN_COEFFS, GRID_INTENSITY, ONSITE_WUE, OFFSITE_WATER,
    WATER_STRESS_CLIMATE_MULTIPLIER,
    IEA_OUTLOOK, DC_FORECASTS, DC_FORECASTS_US,
    PEW_RURAL_2026, PEW_STATE_COUNTS,
    NEWS_THEMES, STORY_ANGLES, STORY_IMPACT_WEIGHTS,
    news_source_tier, NEWS_TIER_LABELS, NEWS_TIER_WEIGHTS,
    NEWS_REPUTABLE_TIERS, NEWS_DEMOTED_TIERS,
)
from src.pdf_pack import build_health_pdf
from src.us_map_data import US_MAP_PATHS, US_MAP_LABELS, US_MAP_VIEWBOX
from src import company_complaints, story_tracker

# The live domain. Canonical tags and the sitemap are built from this, so it
# must be the domain users actually reach — pointing them at the *.vercel.app
# deployment URL tells search engines that subdomain is the real site.
SITE_URL = os.environ.get("SITE_URL", "https://aigridwatch.com")

# Formspree form ID for the static-site newsletter capture (the ID is public
# by design — it ships in the HTML — so committing it here is fine, and means
# the daily CI rebuild keeps the form without needing a secret). Create a form
# at formspree.io, paste its ID ("mabc1234"), rebuild. Empty = no form
# rendered; the footer falls back to linking the app's signup instead, so an
# unconfigured build never ships a broken form.
FORMSPREE_ID = os.environ.get("FORMSPREE_ID", "xljroogo")

# IndexNow (Bing, Yandex, Naver, Seznam share the endpoint): the key is proven
# by serving it at /<key>.txt, so it is public by construction — same class of
# value as FORMSPREE_ID. scripts/indexnow_ping.py submits every URL whose
# sitemap lastmod moved in the latest build. Generated 2026-09-05.
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "640f6612083c24b374530b6ba85d0d57")

# Bing Webmaster Tools ownership tag (msvalidate.01), issued 2026-09-05.
# Public by design, like the Google tag above.
BING_SITE_VERIFICATION = os.environ.get("BING_SITE_VERIFICATION",
                                        "EAFCC85873DF7F2A656666010A7D79FD")
FORMSPREE_SUBMIT_ID = os.environ.get("FORMSPREE_SUBMIT_ID", "xdenpwor")

# Third-party existing-facility directory (SOURCES["datacentermap"]). State
# slugs match slugify(state) for all 51 US entries.
DCMAP_BASE = "https://www.datacentermap.com/usa"

# ── Usage tracking (GoatCounter) ───────────────────────────────────────── #
# One free, open-source, cookieless counter for both pageviews and events —
# no consent banner needed, which is the right posture for this audience.
# count.js skips localhost on its own, so the 8777 preview never pollutes
# the numbers. Nothing records until the GoatCounter site exists: sign up
# at goatcounter.com and claim the code in GC_URL (or override the env
# var). Events are pseudo-paths with an `event` flag, so they appear in the
# same dashboard as pages, prefixed to sort together.
#
# Events are click-delegated so every page gets them without per-page
# wiring. Names are few and low-cardinality on purpose — the funnel
# questions are "which pages send people to the toolkit" and "which
# artifacts get taken to meetings", not per-visitor telemetry:
#   toolkit-click/<page>  — any link into the Start here wizard (the #1
#                           conversion). Kept under the old event name so the
#                           GoatCounter history stays one series.
#   pdf-download/<file>   — our printable artifacts (same-origin only, not
#                           the long tail of external ordinance PDFs)
#   data-download/<file>  — moratoriums.json / .csv / the embed preview
#
# NOT added to src/site_builder.py campaign sites: those are residents' own
# pages hosted on their own accounts, and putting our analytics on them
# would be surveillance, not product feedback.
GC_URL = os.environ.get("GC_URL", "https://mjb.goatcounter.com/count")

_ANALYTICS = """
<script data-goatcounter="__GC_URL__" async src="//gc.zgo.at/count.js"></script>
<script>
function gwevent(path) {
  if (window.goatcounter && window.goatcounter.count)
    window.goatcounter.count({ path: path, event: true });
}
document.addEventListener('click', function (e) {
  var a = e.target.closest ? e.target.closest('a[href]') : null;
  if (!a) return;
  var href = a.getAttribute('href') || '';
  var file = href.split('/').pop().split('?')[0];
  if (/start-here\\.html$/.test(href)) {
    gwevent('toolkit-click' + location.pathname.replace(/\\.html$/, ''));
  } else if (/\\.pdf($|\\?)/.test(href) && a.host === location.host) {
    gwevent('pdf-download/' + file);
  } else if (href.indexOf('data/moratoriums.') !== -1 || href.indexOf('embed/moratoriums') !== -1
             || href.indexOf('data/projects.') !== -1) {
    gwevent('data-download/' + file);
  }
});
// Nav dropdowns: one open at a time, closing on click-away or Escape. CSS
// already reveals menus on hover/focus; this tidies the click path without
// fighting the native <details> toggle — sibling-close runs off the toggle
// event, and the click-away handler bails on any click inside the nav.
document.querySelectorAll('.navgroup').forEach(function (g) {
  g.addEventListener('toggle', function () {
    if (!g.open) return;
    document.querySelectorAll('.navgroup[open]').forEach(function (o) {
      if (o !== g) o.open = false;
    });
  });
});
document.addEventListener('click', function (e) {
  if (e.target.closest && e.target.closest('.navgroup')) return;
  document.querySelectorAll('.navgroup[open]').forEach(function (g) { g.open = false; });
});
document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape')
    document.querySelectorAll('.navgroup[open]').forEach(function (g) { g.open = false; });
});
</script>
""".replace("__GC_URL__", GC_URL)


def provenance_html(registry_key, depth=0):
    """Freshness note for a registry, as an HTML block. "" if untracked.

    Mirrors helpers.render_freshness for the static site: a dataset past its
    shelf life is called out rather than quietly captioned, because these
    pages are what people print and carry into a hearing.
    """
    p = registry_provenance(registry_key)
    if not p:
        return ""
    src = ""
    if p.get("source") and p["source"] in SOURCES:
        name, url = SOURCES[p["source"]]
        src = f' · Source: <a href="{esc(url)}" rel="nofollow">{esc(name)}</a>'
    cls = "freshness stale" if p["stale"] else "freshness"
    icon = "&#9203; " if p["stale"] else ""
    caveat = (f'<p class="muted" style="margin:6px 0 0">{esc(p["caveat"])}</p>'
              if p.get("caveat") else "")
    return (f'<div class="{cls}"><p><strong>{icon}{esc(p["line"])}</strong>'
            f'{src}</p>{caveat}</div>')

ROOT = pathlib.Path(__file__).resolve().parent
WEB = ROOT / "web"

esc = html.escape

_ABBREV = dict(zip(STATE_PUCS_DF["state"], STATE_PUCS_DF["abbrev"]))


def slugify(state):
    return state.lower().replace(" ", "-")


_STATE_OPTIONS = "".join(
    f'<option value="{slugify(st)}">{html.escape(st)}</option>'
    for st in sorted(STATE_GRID_PROFILES))


CSS = """
:root { --bg:#0b1220; --card:#121c30; --ink:#eaf0f7; --muted:#93a1b5;
        --teal:#2dd4bf; --amber:#fbbf24; --rule:#22304a;
        --tint:rgba(255,255,255,.04); --tint-md:rgba(255,255,255,.07);
        --border-subtle:rgba(255,255,255,.08); }
* { box-sizing:border-box; margin:0; }
body { background:var(--bg); color:var(--ink);
       font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif; }
.wrap { max-width:900px; margin:0 auto; padding:20px 20px 64px; }
nav { display:flex; align-items:center; gap:14px; padding:14px 0;
      border-bottom:1px solid var(--rule); flex-wrap:wrap; }
nav img { height:34px; width:auto; }
nav a { color:var(--muted); text-decoration:none; font-size:14px; }
nav a:hover { color:var(--teal); }
nav a[aria-current] { color:var(--teal); font-weight:600; }
nav .cta { margin-left:auto; background:var(--teal); color:#06251f;
           font-weight:700; padding:8px 16px; border-radius:8px; }
nav .nav-search { display:inline-flex; align-items:center; gap:6px;
  font-size:14px; padding:6px 10px; border-radius:8px;
  border:1px solid var(--rule); color:var(--muted); }
nav .nav-search:hover { color:var(--teal); border-color:var(--teal); }
/* One-click path from any national page to the reader's own state briefing —
   the site's answer to "I don't want to wade through 49 other states". */
nav .nav-state { font-size:13px; padding:6px 8px; border-radius:8px; max-width:150px;
  border:1px solid var(--rule); background:var(--card); color:var(--muted); }
nav .nav-state:hover, nav .nav-state:focus { color:var(--teal); border-color:var(--teal); }
table.sortable th[data-dir="asc"], table.sortable th[data-dir="desc"] { color:var(--teal); }
table.sortable td { vertical-align:middle; }
/* Grouped dropdowns (desktop). Menus reveal on hover, keyboard focus, or the
   native <details> toggle; the summary marker is replaced with a caret. */
.navgroup { position:relative; }
.navgroup > summary { list-style:none; cursor:pointer; color:var(--muted);
  font-size:14px; padding:2px 0; display:inline-flex; align-items:center; }
.navgroup > summary::-webkit-details-marker { display:none; }
.navgroup > summary::after { content:"\\25BE"; font-size:10px; margin-left:5px;
  opacity:.55; }
.navgroup:hover > summary, .navgroup[open] > summary,
.navgroup > summary.active { color:var(--teal); }
.navmenu { display:none; position:absolute; top:calc(100% + 8px); left:0;
  background:var(--card); border:1px solid var(--rule); border-radius:10px;
  padding:6px; min-width:190px; flex-direction:column; gap:1px; z-index:60;
  box-shadow:0 10px 28px rgba(0,0,0,.4); }
.navgroup:hover > .navmenu, .navgroup:focus-within > .navmenu,
.navgroup[open] > .navmenu { display:flex; }
.navmenu a { padding:8px 12px; border-radius:6px; font-size:14px;
  white-space:nowrap; color:var(--muted); }
.navmenu a:hover { background:rgba(45,212,191,.1); color:var(--teal); }
.navmenu a[aria-current] { color:var(--teal); font-weight:600; }
/* Desktop: the link-group wrapper dissolves so flex layout is unchanged. */
.nav-burger { display:none; }
.nav-links { display:contents; }
@media (max-width:820px) {
  nav { gap:8px; }
  nav img { height:30px; width:auto; }
  .nav-burger { display:block; order:3; font-size:20px; line-height:1;
    color:var(--muted); cursor:pointer; padding:5px 8px; border-radius:8px;
    border:1px solid var(--rule); user-select:none; }
  .nav-burger:hover { color:var(--teal); border-color:var(--teal); }
  nav .cta { order:2; margin-left:auto; padding:6px 11px; font-size:13px; }
  nav .nav-search { order:1; padding:5px 9px; font-size:13px; }
  nav .nav-state { order:1; max-width:120px; }
  nav .nav-search span { display:none; }
  .nav-links { order:4; display:none; flex-basis:100%;
    flex-direction:column; gap:0; padding:4px 0 2px; }
  #navToggle:checked ~ .nav-links { display:flex; }
  .nav-links > a { padding:10px 2px; font-size:15px;
    border-bottom:1px solid var(--border-subtle); }
  /* Groups become inline accordions: the menu stacks under its summary and
     is revealed by the native <details> tap, not an absolute overlay. */
  .navgroup { position:static; border-bottom:1px solid var(--border-subtle); }
  .navgroup > summary { padding:11px 2px; font-size:15px; justify-content:space-between; }
  .navgroup[open] > summary::after { transform:rotate(180deg); }
  .navmenu { position:static; display:none; box-shadow:none; border:none;
    background:transparent; padding:0 0 6px 12px; min-width:0; gap:0; }
  .navgroup[open] > .navmenu { display:flex; }
  .navmenu a { padding:8px 10px; font-size:14px; }
}
.skip { position:absolute; left:-9999px; }
.skip:focus { position:fixed; left:16px; top:10px; z-index:1000;
  background:var(--teal); color:#06251f; font-weight:700;
  padding:9px 16px; border-radius:8px; }
header { padding:44px 0 10px; }
.kicker { color:var(--teal); font-weight:700; letter-spacing:.12em;
          text-transform:uppercase; font-size:13px; }
h1 { font-size:clamp(28px,5vw,44px); line-height:1.12; margin:10px 0;
     text-wrap:balance; }
.sub { color:var(--muted); max-width:640px; }
.stats { display:grid; grid-template-columns:repeat(2,1fr); gap:14px;
         margin:30px 0; }
@media (min-width:640px){ .stats{ grid-template-columns:repeat(4,1fr);} }
.stat { background:var(--card); border:1px solid var(--rule);
        border-radius:14px; padding:16px; }
.stat b { display:block; font-size:24px; color:var(--teal); }
.stat span { font-size:13px; color:var(--muted); }
section { margin:34px 0; }
h2 { font-size:20px; color:var(--teal); margin-bottom:12px;
     border-bottom:1px solid var(--rule); padding-bottom:8px; }
ul { padding-left:22px; } li { margin:9px 0; }
a { color:var(--teal); }
.btn { display:inline-block; background:var(--teal); color:#06251f;
       font-weight:700; padding:12px 22px; border-radius:10px;
       text-decoration:none; margin:8px 8px 0 0; }
.btn.ghost { background:transparent; color:var(--teal);
             border:1px solid var(--teal); }
.muted { color:var(--muted); font-size:14px; }
.grid3 { display:grid; grid-template-columns:1fr; gap:14px; }
@media (min-width:640px){ .grid3{ grid-template-columns:repeat(3,1fr);} }
.card { background:var(--card); border:1px solid var(--rule);
        border-radius:14px; padding:18px; }
.card h3 { margin-bottom:6px; font-size:16px; }
.panel { border-radius:14px; padding:18px; color:#fff; }
.panel h3 { margin-bottom:8px; }
.panel p { font-size:14px; color:inherit; opacity:.88; }
.ask { background:rgba(45,212,191,.08); border:1px solid var(--teal);
       border-radius:10px; padding:12px 14px; font-size:14px; margin-top:10px; }
.src { font-size:12.5px; color:var(--muted); }
.freshness { border-left:3px solid var(--rule); padding:10px 14px;
  margin:14px 0; background:var(--tint); border-radius:0 8px 8px 0;
  font-size:13.5px; }
.freshness.stale { border-left-color:var(--amber);
  background:rgba(251,191,36,.07); }
.freshness p { margin:0; }
.note { border-left:3px solid var(--rule); padding:12px 16px; margin:18px 0;
  border-radius:0 8px 8px 0; font-size:14.5px; line-height:1.55; }
.note.info { border-left-color:var(--teal); background:rgba(45,212,191,.07); }
.note.warn { border-left-color:var(--amber); background:rgba(251,191,36,.07); }
.note.bad  { border-left-color:#ef4444; background:rgba(239,68,68,.08); }
.note.good { border-left-color:#34d399; background:rgba(52,211,153,.07); }
.note p { margin:0; }
details.more { border:1px solid var(--rule); border-radius:10px;
  padding:0 16px; margin:16px 0; background:var(--tint); }
details.more > summary { cursor:pointer; padding:13px 0; font-weight:600;
  color:var(--teal); font-size:14.5px; }
details.more[open] { padding-bottom:10px; }
nav.pagenav { display:block; padding:14px 18px; border:1px solid var(--rule); border-radius:12px;
  margin:22px 0 18px; background:rgba(45,212,191,.05); }
.pagenav-hd { display:flex; align-items:center; justify-content:space-between;
  gap:12px; font-weight:700; font-size:13px; letter-spacing:.04em;
  text-transform:uppercase; color:var(--muted); }
.pagenav ol { margin:10px 0 0; padding-left:20px; font-size:15px; line-height:1.9; }
.pagenav a { color:var(--ink); text-decoration:none; border-bottom:1px solid var(--rule); }
.pagenav a:hover { color:var(--teal); border-bottom-color:var(--teal); }
.expandall { background:none; border:1px solid var(--rule); color:var(--teal);
  border-radius:999px; padding:5px 12px; font:inherit; font-size:12px;
  cursor:pointer; text-transform:none; letter-spacing:0; }
.expandall:hover { border-color:var(--teal); }
.pagenav .pnav-grp { margin:12px 0 0; font-weight:700; font-size:11.5px;
  letter-spacing:.06em; text-transform:uppercase; color:var(--teal); }
.pagenav .pnav-grp:first-of-type { margin-top:8px; }
.secgrp { margin:36px 0 0; padding-top:20px; border-top:1px solid var(--rule);
  font-weight:700; font-size:12px; letter-spacing:.06em;
  text-transform:uppercase; color:var(--teal); }
details.sect > summary { font-size:17px; color:var(--ink); padding:16px 0;
  display:flex; align-items:center; gap:10px; }
details.sect > summary:hover { color:var(--teal); }
details.sect .secno { display:inline-flex; align-items:center;
  justify-content:center; width:24px; height:24px; flex:0 0 24px;
  border-radius:50%; background:rgba(45,212,191,.15); color:var(--teal);
  font-size:12.5px; font-weight:700; }
details.sect[open] { padding-bottom:18px; }
details.sect > p, details.sect > ul, details.sect > ol { max-width:74ch; }
details.sect h4 { margin:26px 0 6px; font-size:16px; color:var(--ink); }
details.sect > p:first-of-type { margin-top:4px; }
.billbar { display:flex; height:60px; border-radius:8px; overflow:hidden;
  margin:20px 0 12px; }
.billbar > div { display:flex; align-items:center; justify-content:center;
  color:#fff; font-weight:700; font-size:14px; }
.barkey { display:flex; flex-wrap:wrap; gap:14px; font-size:13px;
  color:var(--muted); }
.barkey span { display:flex; align-items:center; gap:6px; }
.barkey i { width:12px; height:12px; border-radius:3px; }
.flow { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
  gap:12px; margin:18px 0; }
.flow .step { border:1px solid var(--rule); border-radius:10px; padding:12px 14px;
  background:var(--tint); font-size:14px; }
.flow .step b { display:block; margin-bottom:4px; }
.flow .step.end { border-color:#ef4444; background:rgba(239,68,68,.08); }
.hbars { margin:18px 0; display:flex; flex-direction:column; gap:8px; }
.hbar-row { display:grid; grid-template-columns:minmax(90px,1.1fr) 2.4fr
  minmax(90px,1.3fr); gap:10px; align-items:center; font-size:13.5px; }
.hbar-label { color:var(--ink); }
.hbar-track { background:var(--tint-md); border-radius:5px; height:16px; }
.hbar-fill { height:16px; border-radius:5px; }
.hbar-val { color:var(--muted); font-variant-numeric:tabular-nums; }
@media (max-width:640px) {
  .hbar-row { grid-template-columns:1fr; gap:2px; }
  .hbar-track { height:12px; }
}
.table-scroll { overflow-x:auto; -webkit-overflow-scrolling:touch; }
table { width:100%; border-collapse:collapse; font-size:14px; }
th,td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--rule); }
th { color:var(--muted); font-weight:600; }
footer { margin-top:48px; border-top:1px solid var(--rule);
         padding-top:16px; font-size:13px; color:var(--muted); }
.nl-box { background:var(--card); border:1px solid var(--rule);
          border-radius:12px; padding:14px 18px; margin-bottom:18px; }
.nl-box p { color:var(--ink); font-size:14px; margin-bottom:8px; }
.nl-form { display:flex; gap:8px; flex-wrap:wrap; }
.nl-form input[type=email] { flex:1; min-width:220px; background:var(--bg);
  color:var(--ink); border:1px solid var(--rule); border-radius:8px;
  padding:9px 12px; font-size:14px; }
.nl-form button { background:var(--teal); color:#04211c; border:0;
  border-radius:8px; padding:9px 18px; font-weight:700; font-size:14px;
  cursor:pointer; }
.submit-box { background:var(--card); border:1px solid var(--rule);
  border-radius:12px; padding:20px 22px; margin-top:16px; }
.submit-box label { display:block; font-size:14px; color:var(--ink);
  font-weight:600; margin-bottom:4px; margin-top:12px; }
.submit-box label:first-child { margin-top:0; }
.submit-box input, .submit-box select, .submit-box textarea {
  width:100%; box-sizing:border-box; background:var(--bg); color:var(--ink);
  border:1px solid var(--rule); border-radius:8px; padding:9px 12px;
  font-size:14px; font-family:inherit; }
.submit-box textarea { min-height:70px; resize:vertical; }
.submit-box .row2 { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
@media (max-width:520px){ .submit-box .row2 { grid-template-columns:1fr; } }
.submit-box button { background:var(--teal); color:#04211c; border:0;
  border-radius:8px; padding:11px 22px; font-weight:700; font-size:15px;
  cursor:pointer; margin-top:16px; }
.submit-box .hint { font-size:12px; color:var(--muted); margin-top:3px; }
.statelist { columns:2; font-size:14.5px; }
@media (min-width:640px){ .statelist{ columns:4; } }
.statelist a { display:block; padding:3px 0; text-decoration:none; }
.us-map { max-width:100%; height:auto; margin:20px auto; display:block; }
.us-map path { fill:var(--card); stroke:var(--rule); stroke-width:.6;
               cursor:pointer; transition:fill .15s; }
.us-map path:hover { fill:var(--teal); }
.us-map text { fill:var(--muted); font-size:7px; pointer-events:none;
               text-anchor:middle; font-weight:600;
               font-family:system-ui,-apple-system,sans-serif; }
.us-map path:hover + text, .us-map path:hover ~ text { fill:var(--bg); }
.map-tooltip { position:fixed; background:var(--card); border:1px solid var(--teal);
               border-radius:8px; padding:6px 12px; font-size:13px;
               color:var(--ink); pointer-events:none; z-index:999;
               display:none; white-space:nowrap; }
.post-meta { color:var(--muted); font-size:14px; margin:8px 0 6px; }
.tags { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 20px; }
.tag { background:var(--card); border:1px solid var(--rule);
       border-radius:20px; padding:3px 11px; font-size:12px;
       color:var(--muted); }
.tag-btn { cursor:pointer; font:inherit; font-size:12px; line-height:1.2;
       transition:filter .12s ease, background .12s ease; }
.tag-btn:hover { filter:brightness(1.25); }
.tag-btn:focus-visible { outline:2px solid var(--teal); outline-offset:2px; }
.prose h3 { font-size:17px; color:var(--teal); margin:24px 0 8px; }
.prose p { margin:10px 0; }
.prose blockquote { border-left:3px solid var(--teal); margin:16px 0;
                    padding:6px 16px; color:var(--muted); }
.prose table { margin:16px 0; }
.prose ul, .prose ol { margin:10px 0; }
.prose hr { border:none; border-top:1px solid var(--rule); margin:24px 0; }
.post-nav { display:flex; justify-content:space-between; gap:14px;
            margin:32px 0 0; padding:18px 0 0;
            border-top:1px solid var(--rule); font-size:14px; }
.post-nav a { max-width:45%; }
.post-nav .dir { color:var(--muted); font-size:12px; display:block; }
.blog-list { list-style:none; padding:0; }
.blog-list li { border-bottom:1px solid var(--rule); padding:18px 0;
  content-visibility:auto; contain-intrinsic-size:auto 110px; }
.blog-list li:last-child { border-bottom:none; }
/* Only posts carry art — news/video lists reuse .blog-list without a thumb,
   so the two-column grid is scoped to .has-art rather than the whole list. */
.blog-list li.has-art { display:grid; grid-template-columns:1fr; gap:14px; }
@media (min-width:680px){ .blog-list li.has-art {
  grid-template-columns:200px 1fr; gap:18px; align-items:start;
  contain-intrinsic-size:auto 150px; } }
.blog-list .thumb { width:100%; height:auto; display:block; border-radius:10px;
  border:1px solid var(--rule); }
.post-art { width:100%; height:auto; display:block; border-radius:14px;
  border:1px solid var(--rule); margin:4px 0 24px;
  filter:drop-shadow(0 8px 24px rgba(45,212,191,.10)); }
.post-art .glow, .thumb .glow { animation:pulse 3.2s ease-in-out infinite; }
@media (prefers-reduced-motion:reduce){
  .post-art .glow, .thumb .glow { animation:none; opacity:.7 } }
.blog-list h3 { font-size:17px; margin:0 0 4px; }
.blog-list h3 a { text-decoration:none; }
.blog-list .summary { color:var(--muted); font-size:14px; margin:4px 0 0; }
.badge { display:inline-block; font-size:12px; font-weight:700;
         padding:2px 9px; border-radius:6px; }
.pill { display:inline-block; font-weight:600; text-transform:uppercase;
        letter-spacing:.04em; }
.pill.bad  { background:rgba(239,68,68,.12); color:#ef4444; }
.pill.good { background:rgba(52,211,153,.12); color:#34d399; }
/* Source-tier badges on headline lists. Deliberately quiet — they mark a
   citable outlet, they don't shout over the headline itself. */
.src-badge { display:inline-block; font-size:10.5px; font-weight:700;
  letter-spacing:.03em; text-transform:uppercase; padding:1px 6px;
  border-radius:5px; margin-left:6px; vertical-align:middle;
  border:1px solid transparent; white-space:nowrap; }
.src-wire, .src-national { background:rgba(45,212,191,.14); color:#2dd4bf;
  border-color:rgba(45,212,191,.32); }
.src-nonprofit { background:rgba(167,139,250,.14); color:#a78bfa;
  border-color:rgba(167,139,250,.30); }
.src-trade { background:rgba(96,165,250,.13); color:#60a5fa;
  border-color:rgba(96,165,250,.28); }
.src-local, .src-international { background:rgba(148,163,184,.14);
  color:#cbd5e1; border-color:rgba(148,163,184,.28); }
.src-official { background:rgba(251,191,36,.13); color:#fbbf24;
  border-color:rgba(251,191,36,.28); }
.src-aggregator, .src-advocacy { background:rgba(239,68,68,.10);
  color:#fca5a5; border-color:rgba(239,68,68,.26); }
.badge-enacted { background:#065f46; color:#6ee7b7; }
.badge-proposed { background:#713f12; color:#fde68a; }
.badge-rejected { background:#7f1d1d; color:#fca5a5; }
.badge-vetoed { background:#4c1d95; color:#c4b5fd; }
.badge-expired { background:#374151; color:#d1d5db; }
.badge-rescinded { background:#4c1d95; color:#c4b5fd; }
/* Project-stage badges — coloured by urgency, not by win/loss. */
.badge-hearing-scheduled { background:#78350f; color:#fcd34d; }
.badge-awaiting-decision { background:#1e3a5f; color:#93c5fd; }
.badge-in-review { background:#134e4a; color:#5eead4; }
.badge-rumored { background:#374151; color:#9ca3af; }
.badge-approved { background:#7f1d1d; color:#fca5a5; }
.badge-under-construction { background:#7c2d12; color:#fdba74; }
.badge-operating { background:#1f2937; color:#d1d5db; }
.badge-denied { background:#065f46; color:#6ee7b7; }
.badge-withdrawn { background:#334155; color:#cbd5e1; }
.timeline { list-style:none; padding:0; margin:10px 0 0;
            border-left:2px solid var(--rule); }
.timeline li { position:relative; padding:0 0 12px 18px; }
.timeline li::before { content:""; position:absolute; left:-6px; top:5px;
   width:10px; height:10px; border-radius:50%; background:var(--teal); }
.timeline .tl-date { font-size:12px; font-weight:700; color:var(--teal); }
.timeline .tl-kind { font-size:11px; text-transform:uppercase;
   letter-spacing:.06em; color:var(--muted); margin-left:6px; }
.proj { border:1px solid var(--rule); border-radius:12px; padding:16px 18px;
        margin:14px 0; background:var(--card); }
.proj h3 { margin:0 0 4px; }
.proj .meta { font-size:13px; color:var(--muted); margin:2px 0 8px; }
.proj .next { font-size:14px; margin:8px 0 0; }
.trail { margin:10px 0 0; }
.trail h4 { margin:12px 0 2px; font-size:14px; }
.trail p.why { font-size:13px; color:var(--muted); margin:0 0 6px; }
.trail ul { list-style:none; padding:0; margin:0; }
.trail li { padding:6px 0; border-top:1px solid var(--rule); font-size:14px; }
.trail li .why { display:block; font-size:12.5px; color:var(--muted);
   margin-top:2px; }
.trail .k { font-size:10px; text-transform:uppercase; letter-spacing:.06em;
   padding:1px 6px; border-radius:6px; margin-left:6px; vertical-align:1px; }
.trail .k-search { background:#3f2d10; color:#fbbf24; }
.trail .k-note { background:#334155; color:#cbd5e1; }
/* Download cards — a consistent, scannable presentation for every file the
   site hands out (PDF briefings, JSON/CSV datasets). */
.dl-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr));
  gap:12px; margin:16px 0; }
.dl-card { display:flex; gap:14px; align-items:center; padding:14px 16px;
  border:1px solid var(--rule); border-radius:12px; background:var(--card);
  text-decoration:none; color:var(--ink);
  transition:border-color .15s ease, transform .15s ease; }
.dl-card:hover { border-color:var(--teal); transform:translateY(-1px); }
.dl-ico { font-size:26px; line-height:1; flex:0 0 auto; }
.dl-body { flex:1; min-width:0; }
.dl-title { font-weight:700; font-size:15px; display:flex; gap:8px;
  align-items:center; flex-wrap:wrap; }
.dl-fmt { font-size:10px; font-weight:800; letter-spacing:.06em;
  text-transform:uppercase; padding:2px 7px; border-radius:5px;
  background:rgba(45,212,191,.15); color:var(--teal); }
.dl-meta { font-size:13px; color:var(--muted); margin-top:3px; }
.dl-arrow { color:var(--muted); font-size:20px; flex:0 0 auto; font-weight:700; }
.dl-card:hover .dl-arrow { color:var(--teal); }
@media print { .dl-card { border-color:#ccc; } .dl-card:hover { transform:none; } }
.badge-note { font-size:11px; font-weight:600; color:var(--muted);
              display:block; margin-top:3px; }
.unverified { font-size:12px; color:#fca5a5; font-weight:600; }
.verified-on { font-size:12px; color:var(--muted); white-space:nowrap; }
.kind-badge { font-size:10px; font-weight:800; letter-spacing:.04em;
  text-transform:uppercase; padding:1px 6px; border-radius:5px;
  display:inline-block; margin-left:5px; vertical-align:1px; }
.kind-official { background:rgba(52,211,153,.15); color:#34d399; }
.kind-roundup { background:rgba(251,191,36,.15); color:#fbbf24; }
.kind-news { background:rgba(148,163,184,.15); color:#94a3b8; }
.outcome { border-left:3px solid var(--teal); padding:10px 14px;
           margin:10px 0; }
.outcome .cat { font-size:12px; font-weight:700; color:var(--teal);
                text-transform:uppercase; letter-spacing:.08em; }
.grid2 { display:grid; grid-template-columns:1fr; gap:14px; }
@media (min-width:640px){ .grid2{ grid-template-columns:repeat(2,1fr);} }
.official { font-size:14px; }
.official .role { color:var(--muted); font-size:13px; }
header .lede { font-size:17px; line-height:1.5; color:var(--ink);
  margin:10px 0 6px; max-width:62ch; }
.sechead { display:flex; align-items:baseline; justify-content:space-between;
  gap:12px; flex-wrap:wrap; }
.sechead h2 { margin-bottom:0; }
.sechead a { font-size:14px; white-space:nowrap; }
.hero-grid .feeds { font-size:13px; margin-top:10px; }
.hn-list { list-style:none; padding:0; margin:14px 0 0; display:grid; gap:10px; }
.hn-item { display:grid; grid-template-columns:28px 1fr; gap:10px; align-items:start;
  padding:12px 14px; background:var(--card); border:1px solid var(--rule);
  border-radius:12px; }
.hn-rank { font-size:18px; font-weight:800; color:var(--teal); line-height:1.35;
  text-align:center; }
.hn-body a { font-weight:600; font-size:15.5px; line-height:1.35; text-decoration:none; }
.hn-body a:hover { text-decoration:underline; }
.hn-meta { display:block; font-size:12.5px; color:var(--muted); margin-top:3px; }
.post-card { display:block; background:var(--card); border:1px solid var(--rule);
  border-radius:12px; padding:12px; text-decoration:none; color:inherit; }
.post-card:hover { border-color:var(--teal); }
.post-card .thumb { width:100%; height:auto; display:block; border-radius:10px;
  margin-bottom:10px; }
.post-card .post-date { font-size:12px; color:var(--muted); }
.post-card h3 { font-size:16px; line-height:1.35; margin:4px 0 6px; }
.post-card p { font-size:13.5px; margin:0; line-height:1.5; }
.chg-list { list-style:none; padding:0; margin:12px 0 0; display:grid; gap:6px; }
.chg-list li { display:grid; grid-template-columns:78px 1fr auto; gap:8px 12px;
  align-items:baseline; font-size:14px; padding:8px 12px; background:var(--card);
  border:1px solid var(--rule); border-radius:10px; }
.chg-kind { font-size:11px; font-weight:700; text-transform:uppercase;
  letter-spacing:.04em; color:var(--teal); }
.chg-detail { grid-column:2; font-size:13px; color:var(--muted); }
.chg-date { font-size:12px; color:var(--muted); grid-row:1 / span 2; }
.hero-grid { display:grid; grid-template-columns:1fr; gap:24px;
  align-items:center; padding:44px 0 10px; }
@media (min-width:820px){ .hero-grid{ grid-template-columns:1.15fr .85fr; padding:56px 0 20px; } }
.hero-grid header { padding:0; }
.hero-art { width:100%; max-width:420px; margin:0 auto; display:block;
  filter:drop-shadow(0 8px 24px rgba(45,212,191,.12)); }
.hero-art .glow { animation:pulse 3.2s ease-in-out infinite; }
@keyframes pulse { 0%,100%{opacity:.35} 50%{opacity:1} }
@media (prefers-reduced-motion:reduce){ .hero-art .glow{ animation:none; opacity:.7 } }
.iconcard { display:flex; gap:14px; align-items:flex-start; }
.iconcard .ico { flex-shrink:0; width:40px; height:40px; border-radius:10px;
  background:rgba(45,212,191,.12); display:flex; align-items:center;
  justify-content:center; color:var(--teal); }
.iconcard .ico svg { width:22px; height:22px; }
.iconcard .body h3 { margin:0 0 4px; }
.demand-chart { margin:14px 0 6px; }
.demand-chart .row { display:grid; grid-template-columns:minmax(80px,90px) 1fr auto;
  gap:12px; align-items:center; padding:6px 0; font-size:14px; }
.demand-chart .yr { color:var(--muted); font-variant-numeric:tabular-nums; }
.demand-chart .bar { height:22px; border-radius:6px;
  background:linear-gradient(90deg, rgba(45,212,191,.85), rgba(45,212,191,.55));
  position:relative; }
.demand-chart .bar.range { background:linear-gradient(90deg,
  rgba(251,191,36,.85) 0%, rgba(251,191,36,.85) var(--lo,50%),
  rgba(251,191,36,.35) var(--lo,50%), rgba(251,191,36,.35) 100%); }
.demand-chart .val { color:var(--ink); font-variant-numeric:tabular-nums;
  font-weight:600; text-align:right; }
.demand-chart .val .homes { display:block; color:var(--muted); font-weight:400;
  font-size:12px; white-space:nowrap; }
.grid-flow-svg { width:100%; height:auto; max-width:820px; margin:14px auto;
  display:block; }
.grid-flow-svg text { font:600 12px system-ui,-apple-system,sans-serif;
  fill:var(--ink); }
.grid-flow-svg text.small { font-size:10.5px; font-weight:500; fill:var(--muted); }
.grid-flow-svg .flow-dot { fill:var(--teal); }
.grid-flow-svg .flow-dot.a1 { animation:flowa 3s linear infinite; }
.grid-flow-svg .flow-dot.a2 { animation:flowb 3s linear infinite; animation-delay:1s; }
.grid-flow-svg .flow-dot.a3 { animation:flowc 3s linear infinite; animation-delay:2s; }
@keyframes flowa { 0%{opacity:0; transform:translateX(0)} 20%{opacity:1}
  80%{opacity:1} 100%{opacity:0; transform:translateX(180px)} }
@keyframes flowb { 0%{opacity:0; transform:translateX(0)} 20%{opacity:1}
  80%{opacity:1} 100%{opacity:0; transform:translateX(180px)} }
@keyframes flowc { 0%{opacity:0; transform:translateX(0)} 20%{opacity:1}
  80%{opacity:1} 100%{opacity:0; transform:translateX(180px)} }
@media (prefers-reduced-motion:reduce){ .grid-flow-svg .flow-dot{ animation:none } }

/* ---- Light theme ---- */
@media (prefers-color-scheme:light) {
  :root:not([data-theme="dark"]) {
    --bg:#f4f5f7; --card:#fff; --ink:#1a1e2e; --muted:#434d5e;
    --teal:#0a6b63; --amber:#a85000; --rule:#c8ccd4;
    --tint:rgba(0,0,0,.03); --tint-md:rgba(0,0,0,.05);
    --border-subtle:rgba(0,0,0,.09);
  }
  :root:not([data-theme="dark"]) .navmenu { box-shadow:0 10px 28px rgba(0,0,0,.1); }
  :root:not([data-theme="dark"]) nav .cta { color:#fff; }
  :root:not([data-theme="dark"]) .src-wire,
  :root:not([data-theme="dark"]) .src-national { background:rgba(13,125,116,.08);
    color:#0a6e66; border-color:rgba(13,125,116,.2); }
  :root:not([data-theme="dark"]) .src-nonprofit { background:rgba(109,40,217,.06);
    color:#6d28d9; border-color:rgba(109,40,217,.2); }
  :root:not([data-theme="dark"]) .src-trade { background:rgba(37,99,235,.06);
    color:#2563eb; border-color:rgba(37,99,235,.2); }
  :root:not([data-theme="dark"]) .src-local,
  :root:not([data-theme="dark"]) .src-international { background:rgba(71,85,105,.06);
    color:#475569; border-color:rgba(71,85,105,.2); }
  :root:not([data-theme="dark"]) .src-official { background:rgba(180,83,9,.06);
    color:#b45309; border-color:rgba(180,83,9,.2); }
  :root:not([data-theme="dark"]) .src-aggregator,
  :root:not([data-theme="dark"]) .src-advocacy { background:rgba(220,38,38,.06);
    color:#dc2626; border-color:rgba(220,38,38,.2); }
}
:root[data-theme="light"] {
  --bg:#f4f5f7; --card:#fff; --ink:#1a1e2e; --muted:#434d5e;
  --teal:#0a6b63; --amber:#a85000; --rule:#c8ccd4;
  --tint:rgba(0,0,0,.03); --tint-md:rgba(0,0,0,.05);
  --border-subtle:rgba(0,0,0,.09);
}
:root[data-theme="light"] .navmenu { box-shadow:0 10px 28px rgba(0,0,0,.1); }
:root[data-theme="light"] nav .cta { color:#fff; }
:root[data-theme="light"] .src-wire,
:root[data-theme="light"] .src-national { background:rgba(13,125,116,.08);
  color:#0a6e66; border-color:rgba(13,125,116,.2); }
:root[data-theme="light"] .src-nonprofit { background:rgba(109,40,217,.06);
  color:#6d28d9; border-color:rgba(109,40,217,.2); }
:root[data-theme="light"] .src-trade { background:rgba(37,99,235,.06);
  color:#2563eb; border-color:rgba(37,99,235,.2); }
:root[data-theme="light"] .src-local,
:root[data-theme="light"] .src-international { background:rgba(71,85,105,.06);
  color:#475569; border-color:rgba(71,85,105,.2); }
:root[data-theme="light"] .src-official { background:rgba(180,83,9,.06);
  color:#b45309; border-color:rgba(180,83,9,.2); }
:root[data-theme="light"] .src-aggregator,
:root[data-theme="light"] .src-advocacy { background:rgba(220,38,38,.06);
  color:#dc2626; border-color:rgba(220,38,38,.2); }
/* Theme toggle */
.theme-toggle { background:none; border:1px solid var(--rule); color:var(--muted);
  border-radius:8px; padding:5px 9px; font-size:16px; cursor:pointer; line-height:1; }
.theme-toggle:hover { color:var(--teal); border-color:var(--teal); }
@media (max-width:820px) {
  .theme-toggle { order:1; padding:4px 7px; font-size:14px; }
}
/* Mobile quick-action bar */
.mob-bar { display:none; }
@media (max-width:820px) {
  .mob-bar { display:flex; position:fixed; bottom:0; left:0; right:0; z-index:100;
    background:var(--card); border-top:1px solid var(--rule);
    padding:6px 8px calc(6px + env(safe-area-inset-bottom, 0px));
    justify-content:space-around; gap:2px;
    box-shadow:0 -4px 16px rgba(0,0,0,.15); }
  .mob-bar a { display:flex; flex-direction:column; align-items:center; gap:2px;
    font-size:10px; font-weight:600; color:var(--muted); text-decoration:none;
    padding:4px 8px; border-radius:8px; min-width:56px; text-align:center; }
  .mob-bar a:hover { color:var(--teal); }
  .mob-bar svg { width:20px; height:20px; stroke:currentColor; fill:none;
    stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round; }
  .wrap { padding-bottom:80px; }
}
/* Quick-action entry points on the home page */
.quick-actions { display:grid; grid-template-columns:repeat(2,1fr); gap:10px;
  margin:18px 0 28px; }
@media (min-width:640px){ .quick-actions{ grid-template-columns:repeat(4,1fr); } }
.quick-actions a { background:var(--card); border:1px solid var(--rule);
  border-radius:12px; padding:14px; text-decoration:none; color:var(--ink);
  transition:border-color .15s; }
.quick-actions a:hover { border-color:var(--teal); }
.quick-actions .qa-title { font-weight:700; font-size:15px; display:block;
  color:var(--teal); }
.quick-actions .qa-desc { font-size:13px; color:var(--muted); display:block;
  margin-top:4px; }

/* Print: this is a handout. People print state briefings, hearing questions
   and the health-risk page to carry into a meeting, so drop the dark theme
   (wastes ink, reads badly on paper), strip the chrome that can't be tapped,
   expand collapsed sections, and print source URLs after links so a citation
   survives the photocopier. */
@media print {
  :root { --bg:#fff; --card:#fff; --ink:#111; --muted:#444; --rule:#bbb;
          --teal:#0a7d70; --amber:#8a6d00; }
  * { box-shadow:none !important; text-shadow:none !important;
      filter:none !important; animation:none !important; }
  body { background:#fff; color:#111; font-size:11.5pt; }
  .wrap { max-width:none; padding:0; }
  nav, footer, .nav-search, .cta, .nav-burger, .skip, .theme-toggle,
  .hero-art, .us-map, .grid-flow-svg, .flow-dot, .blog-list .thumb,
  .post-art, .demand-chart, .mob-bar { display:none !important; }
  a { color:#111; text-decoration:underline; }
  /* Show the destination of real links, not internal .html jumps or buttons. */
  main a[href^="http"]:not(.btn):not(.tag)::after {
    content:" (" attr(href) ")"; font-size:9pt; color:#555;
    word-break:break-all; text-decoration:none; }
  .btn { border:1px solid #111 !important; color:#111 !important;
         background:#fff !important; padding:4px 10px; }
  .card, .panel, .note, .freshness, .glass-card, .outcome, details.more,
  .stat { background:#fff !important; border:1px solid #ccc !important;
          color:#111 !important; }
  .panel *, .note * { color:#111 !important; }
  .kicker, h2, .stat b, .prose h3 { color:#0a7d70 !important; }
  .badge { border:1px solid #333; color:#111 !important;
           background:#fff !important; }
  .src-badge { border:1px solid #666; color:#111 !important;
               background:#fff !important; }
  /* Expand collapsed disclosures so nothing prints hidden. */
  details[open] > summary { color:#111; }
  details:not([open]) > *:not(summary) { display:block !important; }
  details > summary::after, details > summary::-webkit-details-marker {
    display:none !important; }
  section, .card, tr, li, .outcome, .note { break-inside:avoid; }
  h1, h2, h3 { break-after:avoid; }
  table, .table-scroll { overflow:visible !important; }
  th, td { border-bottom:1px solid #ccc; }
  @page { margin:1.6cm; }
}
"""

_THEME_JS = """<script>
function toggleTheme(){
  var d=document.documentElement,c=d.getAttribute('data-theme');
  if(!c)c='dark';
  var n=c==='dark'?'light':'dark';
  d.setAttribute('data-theme',n);
  try{localStorage.setItem('theme',n)}catch(e){}
  var b=document.querySelector('.theme-toggle');
  if(b){b.innerHTML=n==='dark'?'&#9728;':'&#9790;';
  b.setAttribute('aria-label',n==='dark'?'Switch to light mode':'Switch to dark mode')}}
(function(){var b=document.querySelector('.theme-toggle');if(!b)return;
var c=document.documentElement.getAttribute('data-theme');
if(!c)c='dark';
b.innerHTML=c==='dark'?'&#9728;':'&#9790;';
b.setAttribute('aria-label',c==='dark'?'Switch to light mode':'Switch to dark mode')})();
</script>"""


# Nav grouped into five task-shaped menus, mirroring the app's tab logic and
# ordered by urgency: what you do about a proposal, then your locality, then
# the evidence, then the industry, then the feed. Home stays a standalone
# link (the logo also points there). Flattens to a single accordion inside
# the mobile burger. Keep group membership in sync with the section any page
# belongs to — the first path element of its canonical URL — so the parent
# menu lights up on a child page (e.g. /states/ohio highlights "Your area").
NAV_GROUPS = [
    ("News & analysis", [
        ("Top stories", "news/index.html"),
        ("Blog", "blog/index.html"),
        ("Story tracker", "story-tracker.html"),
        ("Tracker changes", "changes.html"),
        ("Projects tracker", "projects.html"),
        ("Videos", "videos.html"),
    ]),
    ("Act", [
        ("Start here", "start-here.html"),
        ("Siting score", "siting.html"),
        ("Hearing prep", "hearing-questions.html"),
        ("Know the opposition", "opposition.html"),
        ("Model clauses", "cba-clauses.html"),
        ("Case studies", "case-studies.html"),
        ("Impact calculator", "impact.html"),
    ]),
    ("Your area", [
        ("Your state", "states/index.html"),
        ("Map & projects", "map.html"),
        ("Moratoriums", "moratoriums.html"),
        ("PUCs", "puc.html"),
        ("Officials scorecard", "scorecard.html"),
        ("Senate winners 2026", "senate-winners.html"),
        ("All 100 senators", "senators.html"),
        ("House races 2026", "house-races.html"),
        # ("Legislation tracker", "legislation.html"),  # unlinked until
        # data/legislation_cache.json exists: run scripts/fetch_legislation.py
        # with LEGISCAN_API_KEY, else the page renders a placeholder.
        ("Community playbook", "community-value.html"),
        ("Clean energy laws", "clean-energy-laws.html"),
    ]),
    ("The facts", [
        ("Health risks", "health-risks.html"),
        ("Your electric bill", "bills.html"),
        ("Tax breaks", "tax-breaks.html"),
        ("Environment", "environment.html"),
        ("Learn the basics", "learn.html"),
    ]),
    ("Industry", [
        ("Data centers", "data-centers.html"),
        ("Companies", "companies/index.html"),
        ("Complaints by company", "complaints.html"),
        ("Electricity outlook", "outlook.html"),
        ("Open data", "open-data.html"),
    ]),
]


def _nav_links_html(p, canonical):
    """Home link + five grouped dropdowns, with the current section marked.

    Section = first path element of the canonical URL, so /blog/any-post
    lights up the Updates group and /states/ohio lights up Your area. The
    active leaf gets aria-current; its parent summary gets class="active" so
    the group label turns teal even when the menu is closed. The <details>
    are deliberately left un-`open` — desktop reveals menus on hover and
    mobile on tap, and a stored open attribute would jam one dropdown open on
    desktop.
    """
    rel = canonical[len(SITE_URL):].strip("/") if canonical.startswith(SITE_URL) else ""
    page_section = (rel.split("/")[0].replace(".html", "") or "index")

    home_cur = ' aria-current="page"' if page_section == "index" else ""
    out = [f'<a href="{p}index.html"{home_cur}>Home</a>']

    for group_label, links in NAV_GROUPS:
        items, group_active = [], False
        for label, target in links:
            section = target.split("/")[0].replace(".html", "")
            active = section == page_section
            group_active = group_active or active
            cur = ' aria-current="page"' if active else ""
            items.append(f'<a href="{p}{target}"{cur}>{label}</a>')
        summary_cls = ' class="active"' if group_active else ""
        out.append(
            f'<details class="navgroup">'
            f'<summary{summary_cls}>{group_label}</summary>'
            f'<div class="navmenu">{"".join(items)}</div>'
            f'</details>')
    return "\n    ".join(out)


_TABLE_RE = re.compile(r"<table\b.*?</table>", re.DOTALL)


def _wrap_tables(body):
    """Give every bare <table> its own horizontal-scroll box.

    A wide table (moratoriums, data centers, executives) with no wrapper
    blows out the page width on a phone — the one device someone actually
    reads this on at a hearing. Most builder functions already emit their
    own <div style="overflow-x:auto"> around a table; this catches the ones
    that don't and lets future tables skip the ceremony. Idempotent: a table
    already inside an overflow wrapper is left untouched, so it never
    double-wraps.
    """
    def repl(m):
        preceding = body[max(0, m.start() - 60):m.start()]
        if "overflow-x" in preceding or "table-scroll" in preceding:
            return m.group(0)
        return f'<div class="table-scroll">{m.group(0)}</div>'
    return _TABLE_RE.sub(repl, body)


_HREF_RE = re.compile(r'href="([^"]*)"')


def _clean_href(v):
    """Rewrite one relative internal href to the clean URL Vercel serves.

    web/ is deployed with cleanUrls + trailingSlash:false, so a link to
    `foo.html` or `blog/` 308-redirects to `foo` / `blog`. Every internal
    link used to take that hop, which costs crawl budget on 570 pages and
    shows up as a redirect chain in Search Console. `index.html` collapses to
    the directory (`./`, `../`, `blog`). External, anchor, mailto and
    protocol-relative links are left alone.
    """
    if not v or v.startswith(("http:", "https:", "//", "#", "mailto:",
                              "tel:", "data:", "javascript:")):
        return v
    m = re.match(r"([^#?]*)(.*)", v)
    path, tail = m.group(1), m.group(2)
    if not (path.endswith(".html") or path.endswith("/")):
        return v
    if path.endswith(".html"):
        path = path[:-5]
    if path == "index":
        path = "./"
    elif path.endswith("/index"):
        path = path[:-5]          # "blog/index" -> "blog/", "../index" -> "../"
    if path.endswith("/") and path not in ("./", "../") \
            and not path.endswith("/../"):
        path = path.rstrip("/")   # "blog/" -> "blog"
    return path + tail


def _clean_links(html_text):
    return _HREF_RE.sub(lambda m: f'href="{_clean_href(m.group(1))}"',
                        html_text)


def _canon(url):
    """Canonical/sitemap form of an absolute site URL: no trailing slash
    (except the root), no .html — the exact string Vercel answers 200 for."""
    if not url.startswith(SITE_URL):
        return url
    rel = url[len(SITE_URL):]
    if rel in ("", "/"):
        return SITE_URL + "/"
    if rel.endswith("/index.html"):
        rel = rel[:-len("index.html")]
    elif rel.endswith(".html"):
        rel = rel[:-5]
    return SITE_URL + rel.rstrip("/")


def _seo_clip(text, limit):
    """Trim to `limit` chars at a word boundary, adding an ellipsis.

    Only the SERP-facing <title> and <meta name=description> are clipped —
    keywords are front-loaded, so the tail is what Google would cut anyway.
    The og:* tags keep the full text, since social cards do their own
    truncation and a complete headline reads better there.
    """
    t = " ".join(str(text).split())
    if len(t) <= limit:
        return t
    return t[:limit].rsplit(" ", 1)[0].rstrip(" ,.;:—-") + "…"


def _newsletter_html():
    """Footer email capture on every static page.

    With FORMSPREE_ID set this is a plain HTML POST to Formspree — no JS, no
    backend, no PII in the repo. Unconfigured, it falls back to a mailto so
    the site never ships a dead form. The hidden `source` field records which
    surface the signup came from.
    """
    pitch = ("<strong>📬 The GridWatch Dispatch</strong> — one email a week: "
             "new moratoriums, rate cases, and negotiation wins. No spam.")
    if not FORMSPREE_ID:
        return (f'<div class="nl-box"><p>{pitch} '
                f'<a href="mailto:hello@aigridwatch.com'
                f'?subject=Subscribe%20to%20the%20GridWatch%20Dispatch">'
                f'Email us to subscribe &rarr;</a>'
                f'</p></div>')
    return f"""<div class="nl-box">
  <p>{pitch}</p>
  <form action="https://formspree.io/f/{FORMSPREE_ID}" method="POST"
        class="nl-form">
    <input type="email" name="email" required placeholder="you@example.com"
           aria-label="Email address">
    <input type="hidden" name="source" value="static-site-footer">
    <input type="hidden" name="_subject" value="GridWatch Dispatch signup">
    <button type="submit">Subscribe</button>
  </form>
</div>"""


def _og_image(name):
    """URL of a pre-generated OG card, or None to fall back to hero.png.

    Cards are static PNGs committed under assets/og/ (drawn locally by
    scripts/make_og_images.py — Pillow is not a build dependency, see the
    fpdf2 note in requirements-build.txt). Checking existence here means a
    missing card degrades to the default image instead of a 404 in the tag.
    """
    if (ROOT / "assets" / "og" / f"{name}.png").exists():
        return f"{SITE_URL}/assets/og/{name}.png"
    return None


import datetime as _build_dt
BUILD_DATE = _build_dt.date.today().isoformat()
BUILD_DATE_LONG = _build_dt.date.today().strftime("%B %-d, %Y")


def page(title, description, body, canonical, depth=0,
         og_type="website", og_extra="", jsonld=None, og_image=None,
         modified=None, published=None):
    """`modified` / `published` (ISO dates) mark pages whose content the
    daily rebuild actually refreshes. Answer engines downrank undated pages
    for "current" questions, so every data page passes modified=BUILD_DATE;
    evergreen explainers leave it unset rather than claiming a daily edit."""
    p = "../" * depth
    body = _wrap_tables(body)
    canonical = _canon(canonical)
    title_serp = _seo_clip(title, 60)      # ~600px SERP cap
    desc_serp = _seo_clip(description, 155)  # Google shows ~155-160 chars
    if og_image:
        og_img_url, og_img_w, og_img_h = og_image, 1200, 630
    else:
        og_img_url, og_img_w, og_img_h = f"{SITE_URL}/assets/hero.png", 1024, 479
    ld_block = ""
    bing_meta = (f'<meta name="msvalidate.01" content="{esc(BING_SITE_VERIFICATION)}">'
                 if BING_SITE_VERIFICATION else "")
    date_meta = ""
    if modified or published:
        wp = {"@context": "https://schema.org", "@type": "WebPage",
              "url": canonical, "name": title}
        if published:
            wp["datePublished"] = published
            date_meta += (f'<meta property="article:published_time" '
                          f'content="{esc(published)}">\n')
        if modified:
            wp["dateModified"] = modified
            date_meta += (f'<meta property="article:modified_time" '
                          f'content="{esc(modified)}">\n')
        jsonld = ([] if jsonld is None else
                  (jsonld if isinstance(jsonld, list) else [jsonld])) + [wp]
    if jsonld:
        items = jsonld if isinstance(jsonld, list) else [jsonld]
        ld_block = "\n".join(
            f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>'
            for s in items)
    return _clean_links(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0b1220" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f4f5f7" media="(prefers-color-scheme: light)">
<meta name="google-site-verification" content="kkgrLvRLdgGg12Y1ka456PlN9iNsyWGCyJIS-8ip9I4">
{bing_meta}
<title>{esc(title_serp)}</title>
<meta name="description" content="{esc(desc_serp)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="AI GridWatch Blog"
      href="{SITE_URL}/blog/feed.xml">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="AI GridWatch">
<meta property="og:locale" content="en_US">
{date_meta}<meta property="og:image" content="{og_img_url}">
<meta property="og:image:width" content="{og_img_w}">
<meta property="og:image:height" content="{og_img_h}">
<meta name="twitter:card" content="summary_large_image">
{og_extra}
{ld_block}
<link rel="icon" href="{p}assets/logo.svg" type="image/svg+xml">
<link rel="preload" href="{p}assets/logo.svg" as="image" type="image/svg+xml">
<link rel="dns-prefetch" href="//gc.zgo.at">
<link rel="preconnect" href="//gc.zgo.at" crossorigin>
<link rel="stylesheet" href="{p}{CSS_FILE}">
<script>try{{var t=localStorage.getItem('theme')||'dark';document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="wrap">
<nav>
  <a href="{p}index.html"><img src="{p}assets/logo.svg" alt="AI GridWatch" width="540" height="120"></a>
  <input type="checkbox" id="navToggle" hidden>
  <label for="navToggle" class="nav-burger" aria-label="Menu"
         role="button">&#9776;</label>
  <a class="nav-search" href="{p}search.html" aria-label="Search the site"
     title="Search">&#128269;<span>Search</span></a>
  <button class="theme-toggle" onclick="toggleTheme()"
          aria-label="Switch to light mode">&#9728;</button>
  <select class="nav-state" aria-label="Jump to your state's briefing"
     onchange="if(this.value)location.href='{p}states/'+this.value">
    <option value="">Your state…</option>{_STATE_OPTIONS}</select>
  <div class="nav-links">
    {_nav_links_html(p, canonical)}
  </div>
  <a class="cta" href="{p}start-here.html">Open the toolkit &rarr;</a>
</nav>
<main id="main">
{body}
</main>
<footer>
{_newsletter_html()}
  <p style="margin-bottom:8px"><strong>Reference</strong> ·
    <a href="{p}communities/index.html">Community pages</a> ·
    <a href="{p}studies.html">State studies</a> ·
    <a href="{p}officials.html">Officials directory</a> ·
    <a href="{p}glossary.html">Glossary</a> ·
    <a href="{p}tax-breaks.html">Tax breaks</a> ·
    <a href="{p}dividend.html">Data dividend</a></p>
  <p style="margin-bottom:8px"><strong>Site</strong> ·
    <a href="{p}about.html">About</a> ·
    <a href="{p}open-data.html">Open data</a> ·
    <a href="{p}search.html">Search</a></p>
  <p>AI GridWatch — community energy intelligence. Planning estimates, not
  engineering studies; every number is sourced in the
  <a href="{p}start-here.html">toolkit</a>. Built from public data.</p>
</footer>
</div>
<div class="mob-bar" aria-label="Quick actions">
  <a href="{p}start-here.html"><svg viewBox="0 0 24 24"><path d="M12 2L2 7l10 5 10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>Toolkit</a>
  <a href="{p}states/index.html"><svg viewBox="0 0 24 24"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>States</a>
  <a href="{p}moratoriums.html"><svg viewBox="0 0 24 24"><path d="M18 20V10M12 20V4M6 20v-6"/></svg>Tracker</a>
  <a href="{p}search.html"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>Search</a>
</div>
{_THEME_JS}
{_ANALYTICS}
</body>
</html>
""")


# The shared stylesheet ships as one hashed, immutable file instead of 27 KB
# inlined into every page: the second page a reader opens costs nothing for
# CSS, and the hash in the name means a style change never fights a cache.
CSS_HASH = hashlib.sha256(CSS.encode("utf-8")).hexdigest()[:10]
CSS_FILE = f"assets/site.{CSS_HASH}.css"


_ORG = {
    "@type": "Organization",
    "name": "AI GridWatch",
    "url": SITE_URL,
    "description": "Free community tools for negotiating with data center "
                   "developers: impact calculators, CBA templates, health "
                   "evidence, and sourced data.",
    "logo": f"{SITE_URL}/assets/logo.png",
}


def _breadcrumb(*items):
    """BreadcrumbList schema. items = [(name, url), ...]."""
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "name": name, "item": _canon(url)}
            for i, (name, url) in enumerate(items)
        ],
    }


def _faq_schema(pairs):
    """FAQPage schema. pairs = [(question, answer), ...]."""
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in pairs
        ],
    }


def _howto_schema(name, description, url, steps, total_time=None):
    """HowTo schema. steps = [(name, text), ...]. total_time is ISO 8601."""
    schema = {
        "@context": "https://schema.org",
        "@type": "HowTo",
        "name": name,
        "description": description,
        "url": _canon(url),
        "step": [
            {"@type": "HowToStep", "position": i + 1,
             "name": s_name, "text": s_text}
            for i, (s_name, s_text) in enumerate(steps)
        ],
    }
    if total_time:
        schema["totalTime"] = total_time
    return schema


def _speakable_schema(url, css_selectors):
    """SpeakableSpecification schema for voice assistants."""
    return {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "url": _canon(url),
        "speakable": {
            "@type": "SpeakableSpecification",
            "cssSelector": css_selectors,
        },
    }


def _dataset_schema(name, description, url, distributions,
                    keywords=None, temporal=None):
    """Dataset schema for citable, downloadable data.

    distributions = [(encodingFormat, contentUrl), ...] — e.g. the JSON and
    CSV downloads. Gets the tracker into Google Dataset Search and signals a
    definitive, reusable source to journalists and crawlers.
    """
    d = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": name,
        "description": description,
        "url": url,
        "license": DATA_LICENSE_URL,
        "creator": {**_ORG, "@context": "https://schema.org"},
        "distribution": [
            {"@type": "DataDownload", "encodingFormat": fmt, "contentUrl": u}
            for fmt, u in distributions
        ],
    }
    if keywords:
        d["keywords"] = keywords
    if temporal:
        d["temporalCoverage"] = temporal
    return d


def _article_schema(title, description, url, date_str, author="AI GridWatch"):
    """Article schema for blog posts."""
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": description,
        "url": url,
        "datePublished": date_str,
        "dateModified": date_str,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "image": [f"{SITE_URL}/assets/hero.png"],
        "author": {"@type": "Organization", "name": author,
                   "url": SITE_URL},
        "publisher": {**_ORG, "@context": "https://schema.org"},
    }


def _home_top_stories_html(top_stories):
    """The news page's ranked block, condensed for the front door."""
    if not top_stories:
        return ""
    def age(d):
        if d is None:
            return ""
        d = int(d)
        return "today" if d == 0 else ("yesterday" if d == 1 else f"{d} days ago")
    cards = []
    for i, st in enumerate(top_stories[:5], 1):
        meta = " · ".join(x for x in (st.get("source", ""), age(st.get("age_days"))) if x)
        cards.append(
            '<li class="hn-item">'
            f'<span class="hn-rank">{i}</span>'
            '<span class="hn-body">'
            f'<a href="{esc(st.get("link", ""))}" rel="nofollow noopener" target="_blank">'
            f'{esc(st.get("title", ""))}</a>'
            f'<span class="hn-meta">{esc(meta)}{_source_badge_html(st.get("source", ""))}</span>'
            '</span></li>')
    return (
        '<section class="home-news">'
        '<div class="sechead"><h2>Top stories</h2>'
        '<a href="news/index.html">All news &rarr;</a></div>'
        '<p class="muted">Ranked from the last seven days by freshness, stakes '
        '(lawsuits, moratoriums, rate cases) and outlet quality. Refreshed with '
        'every build. Heuristic, not editorial.</p>'
        f'<ol class="hn-list">{"".join(cards)}</ol></section>')


def _home_posts_html():
    cards = []
    for st in _sorted_posts()[:3]:
        title = st["title"].replace("\\$", "$")
        summary = st["summary"].replace("\\$", "$")
        cards.append(
            f'<a class="post-card" href="blog/{st["id"]}.html">'
            f'{art_svg(st, cls="thumb", uid=f"h-{st["id"]}")}'
            f'<span class="post-date">{st["date"].strftime("%B %-d, %Y")}</span>'
            f'<h3>{esc(title)}</h3>'
            f'<p class="muted">{esc(summary)}</p></a>')
    return (
        '<section class="home-posts">'
        '<div class="sechead"><h2>Analysis</h2>'
        '<a href="blog/index.html">All posts &rarr;</a></div>'
        '<p class="muted">Three posts a week on what moved: votes, filings, '
        'rate cases and the fine print behind them. Every number links to the '
        'document it came from.</p>'
        f'<div class="grid3">{"".join(cards)}</div></section>')


def _home_tracker_changes_html(days=10, limit=6):
    import datetime as _dt
    cut = (_dt.date.today() - _dt.timedelta(days=days)).isoformat()
    log = [c for c in _MORA_CHANGES_LOG if c.get("date", "") >= cut]
    log.sort(key=lambda c: c["date"], reverse=True)
    if not log:
        return ""
    # Split real-world changes (votes, expirations, extensions) from research
    # additions — "added to tracker" is our work, not the world's.
    real = [c for c in log if c["kind"] != "added"]
    added = [c for c in log if c["kind"] == "added"]
    labels = {"status_changed": "STATUS", "extended": "Extended",
              "shortened": "Shortened"}
    if real:
        rows = "".join(
            f'<li><span class="chg-kind">{esc(labels.get(c["kind"], c["kind"]))}</span>'
            f'<a href="moratoriums.html#{esc(c["id"])}">{esc(c["locality"])}</a>'
            f'<span class="chg-detail">{esc(c["detail"])}</span>'
            f'<span class="chg-date">{esc(c["date"][5:])}</span></li>'
            for c in real[:limit])
        n = len(real)
        summary = (f'{n} status change{"s" if n != 1 else ""} in the '
                   f'last {days} days: pauses enacted, extended, lapsed '
                   'or rescinded. Each row carries its source and end date.')
    else:
        rows = ""
        summary = f"No status changes in the last {days} days."
    added_note = ""
    if added:
        na = len(added)
        added_note = (f'<p class="muted" style="margin-top:6px">'
                      f'{na} row{"s" if na != 1 else ""} also '
                      f'<a href="changes.html">added to the tracker</a> '
                      f'this period.</p>')
    return (
        '<section class="home-changes">'
        '<div class="sechead"><h2>Moratorium tracker: what changed</h2>'
        '<a href="moratoriums.html">Full tracker &rarr;</a></div>'
        f'<p class="muted">{summary}</p>'
        f'<ul class="chg-list">{rows}</ul>'
        f'{added_note}</section>')


def _hero_search_json(news_only_communities=None):
    """Compact JSON for the hero type-ahead: community pages + state pages.

    Covers every community page the build produces: moratorium localities
    plus news-only groups (passed in from main where they're computed).
    """
    import json as _json
    _st_map = _abbr_to_state()
    items = []
    seen = set()
    # Community pages from moratorium localities
    for m in MORATORIUMS_DF.itertuples():
        loc = str(m.locality)
        st = str(m.state)
        key = (loc, st)
        if key in seen:
            continue
        seen.add(key)
        slug = _loc_slug(loc, st)
        full_state = _st_map.get(st, st)
        items.append([f"{loc}, {full_state}", f"communities/{slug}"])
    # News-only community pages (story groups with 4+ headlines, no moratorium)
    for loc, st in (news_only_communities or []):
        key = (loc, st)
        if key in seen:
            continue
        seen.add(key)
        slug = _loc_slug(loc, st)
        full_state = _st_map.get(st, st)
        items.append([f"{loc}, {full_state}", f"communities/{slug}"])
    # State pages as fallback
    for s in sorted(STATE_GRID_PROFILES):
        items.append([s, f"states/{slugify(s)}"])
    return _json.dumps(items, separators=(",", ":"))


def build_index(top_stories=None, news_only_communities=None):
    n_states = len(STATE_DC_DF)
    n_dc = int(STATE_DC_DF["dc_count"].sum())
    twh = STATE_DC_DF["twh_year"].sum()
    n_mora = len(MORATORIUMS_DF)
    n_enacted = int((MORATORIUMS_DF["effective_status"] == "Enacted").sum())
    states_links = "\n".join(
        f'<a href="states/{slugify(s)}.html">{esc(s)}</a>'
        for s in sorted(STATE_GRID_PROFILES))
    benches = "\n".join(
        f"<li><strong>{esc(b['community'])}, {esc(b['state'])}</strong> "
        f"({esc(b['company'])}) — {esc(b['won'])}{_prov_links(b)}</li>"
        for b in CBA_BENCHMARKS)
    _search_json = _hero_search_json(news_only_communities)
    body = f"""
<div class="hero-grid">
<header>
  <div class="kicker">AI GridWatch</div>
  <h1>The data center fight,<br>tracked daily.</h1>
  <p class="sub">News, analysis and the numbers behind them: a moratorium
  tracker covering {n_mora} local and state actions, project dossiers, health
  evidence, and free tools for communities facing a data center. Every claim
  links to its source.</p>
  <div class="hero-search-wrap">
    <input type="text" id="hero-q" placeholder="Find your town or county…"
           autocomplete="off" aria-label="Search for your community">
    <ul id="hero-results" hidden></ul>
  </div>
  <p>
    <a class="btn" href="news/index.html">Today's top stories</a>
    <a class="btn ghost" href="start-here.html">Start here — the 5-step wizard</a>
  </p>
  <p class="muted feeds">Subscribe:
    <a href="blog/feed.xml">Blog</a> ·
    <a href="news/feed.xml">News</a> ·
    <a href="changes.xml">Tracker changes</a> ·
    <a href="alerts.xml">Expiring pauses</a> (RSS) ·
    <a href="changes.html">What changed this week</a></p>
</header>
{_hero_art_svg()}
</div>
<div class="quick-actions">
  <a href="start-here.html"><span class="qa-title">Start here</span><span class="qa-desc">5-step toolkit for your hearing</span></a>
  <a href="moratoriums.html"><span class="qa-title">{n_enacted} pauses in force</span><span class="qa-desc">Full moratorium tracker</span></a>
  <a href="projects.html"><span class="qa-title">Project tracker</span><span class="qa-desc">Every campus, dossier &amp; paper trail</span></a>
  <a href="impact.html"><span class="qa-title">Impact calculator</span><span class="qa-desc">Your community&rsquo;s numbers</span></a>
</div>
{_home_top_stories_html(top_stories)}
{_home_posts_html()}
{_home_tracker_changes_html()}
<div class="stats">
  <div class="stat"><b>{n_enacted}</b><span>data center pauses in force, of {n_mora} tracked</span></div>
  <div class="stat"><b>{n_dc:,}</b><span>tracked U.S. data center facilities</span></div>
  <div class="stat"><b>{twh:,.0f} TWh</b><span>estimated annual electricity, all 50 states + D.C.</span></div>
  <div class="stat"><b>325&ndash;580 TWh</b><span>projected U.S. data center demand by 2030 (Berkeley Lab)</span></div>
</div>
<section>
  <h2>Tools for the hearing</h2>
  <div class="grid3">
    <div class="card"><div class="iconcard">
      <div class="ico">{_ico_doc()}</div><div class="body">
      <h3>Action pack</h3><p class="muted">A personalized
      PDF: impact numbers, meeting strategy, CBA targets, a 2-minute speech,
      and ready-to-send letters.</p></div></div></div>
    <div class="card"><div class="iconcard">
      <div class="ico">{_ico_flyer()}</div><div class="body">
      <h3>Flyer + petition</h3><p class="muted">A one-page
      hand-out with your community's numbers, in English and Spanish, with a
      sign-up sheet.</p></div></div></div>
    <div class="card"><div class="iconcard">
      <div class="ico">{_ico_globe()}</div><div class="body">
      <h3>Campaign site</h3><p class="muted">A complete
      one-page website with your numbers baked in — free to host, no coding
      needed.</p></div></div></div>
  </div>
  <p class="muted" style="margin-top:10px">All generated in the free
  <a href="start-here.html">GridWatch toolkit</a> — no signup required.</p>
</section>
<section>
  <h2>Communities that organized, won</h2>
  <ul>{benches}</ul>
  <p class="muted">Every one of these happened <em>before</em> final
  approval. Timing is the leverage.</p>
</section>
<section>
  <h2>The trajectory</h2>
  <p class="muted" style="margin-bottom:6px">U.S. data-center electricity demand, actual and projected — TWh per year, with the equivalent number of average U.S. homes powered and the share of all U.S. electricity.</p>
  <div class="demand-chart">
    <div class="row"><span class="yr">2018</span>
      <div class="bar" style="width:14%"></div><span class="val">76 TWh<span class="homes">&asymp; 7.2M homes</span><span class="homes">1.9% of U.S. electricity</span></span></div>
    <div class="row"><span class="yr">2023</span>
      <div class="bar" style="width:32%"></div><span class="val">176 TWh<span class="homes">&asymp; 16.8M homes</span><span class="homes">4.4% of U.S. electricity</span></span></div>
    <div class="row"><span class="yr">2028</span>
      <div class="bar range" style="width:59%; --lo:56%"></div><span class="val">325&ndash;580<span class="homes">&asymp; 31&ndash;55M homes</span><span class="homes">6.7&ndash;12% of U.S. electricity</span></span></div>
    <div class="row"><span class="yr">2030</span>
      <div class="bar range" style="width:100%; --lo:56%"></div><span class="val">up to 580<span class="homes">&asymp; up to 55M homes</span><span class="homes">up to &sim;12% of U.S. electricity</span></span></div>
  </div>
  <p class="muted" style="margin-top:8px">At the high end, that is the electricity of roughly <b>40% of all U.S. households</b> (~132 million) going to data centers by 2030.</p>
  <p class="src">Source: Lawrence Berkeley National Laboratory,
  <em>2024 U.S. Data Center Energy Usage Report</em> (Dec 2024). 2028&ndash;2030 range reflects low/high AI-adoption scenarios; electricity shares are the report&rsquo;s own figures.
  Homes equivalence uses the EIA average U.S. household consumption of 10,500 kWh/year; household count per U.S. Census.</p>
</section>
<section>
  <h2>Find your state</h2>
  <div class="statelist">{states_links}</div>
</section>
<style>
.hero-search-wrap {{
  position:relative; max-width:440px; margin:16px 0 8px;
}}
#hero-q {{
  width:100%; padding:12px 16px; font-size:16px;
  background:var(--card); color:var(--ink); border:1px solid var(--rule);
  border-radius:10px; outline:none;
}}
#hero-q:focus {{ border-color:var(--teal); }}
#hero-q::placeholder {{ color:var(--muted); }}
#hero-results {{
  position:absolute; left:0; right:0; top:100%; z-index:90;
  background:var(--card); border:1px solid var(--rule); border-top:0;
  border-radius:0 0 10px 10px; max-height:280px; overflow-y:auto;
  list-style:none; padding:0; margin:0;
  box-shadow:0 8px 24px rgba(0,0,0,.3);
}}
#hero-results li {{
  padding:10px 16px; cursor:pointer; font-size:15px;
  border-bottom:1px solid var(--rule);
}}
#hero-results li:last-child {{ border-bottom:0; }}
#hero-results li:hover, #hero-results li.active {{
  background:var(--tint); color:var(--teal);
}}
#hero-results li .hr-sub {{
  display:block; font-size:12px; color:var(--muted); margin-top:2px;
}}
</style>
<script>
(function(){{
  var D={_search_json};
  var q=document.getElementById('hero-q');
  var ul=document.getElementById('hero-results');
  var sel=-1,hits=[];
  function show(items){{
    sel=-1; hits=items;
    if(!items.length){{ ul.hidden=true; return; }}
    ul.innerHTML=items.slice(0,8).map(function(it,i){{
      var isSt=it[1].indexOf('states/')===0;
      var sub=isSt?'State briefing':'Community page';
      return '<li data-href="'+it[1]+'"'+(i===0?' class="active"':'')+'>'
        +it[0]+'<span class="hr-sub">'+sub+'</span></li>';
    }}).join('');
    sel=0; ul.hidden=false;
  }}
  function go(href){{ window.location.href=href; }}
  q.addEventListener('input',function(){{
    var v=q.value.trim().toLowerCase();
    if(v.length<2){{ ul.hidden=true; return; }}
    var words=v.split(/\\s+/);
    var m=D.filter(function(it){{
      var low=it[0].toLowerCase();
      return words.every(function(w){{ return low.indexOf(w)>=0; }});
    }});
    m.sort(function(a,b){{
      var al=a[0].toLowerCase(),bl=b[0].toLowerCase();
      var ap=al.indexOf(v)===0?0:1, bp=bl.indexOf(v)===0?0:1;
      if(ap!==bp) return ap-bp;
      var as=a[1].indexOf('states/')===0?0:1, bs=b[1].indexOf('states/')===0?0:1;
      if(as!==bs) return as-bs;
      return al<bl?-1:al>bl?1:0;
    }});
    show(m);
  }});
  q.addEventListener('keydown',function(e){{
    var lis=ul.querySelectorAll('li');
    if(e.key==='ArrowDown'){{ e.preventDefault(); sel=Math.min(sel+1,lis.length-1); }}
    else if(e.key==='ArrowUp'){{ e.preventDefault(); sel=Math.max(sel-1,0); }}
    else if(e.key==='Enter'&&sel>=0&&lis[sel]){{ e.preventDefault(); go(lis[sel].getAttribute('data-href')); return; }}
    else if(e.key==='Escape'){{ ul.hidden=true; return; }}
    else return;
    for(var i=0;i<lis.length;i++) lis[i].className=i===sel?'active':'';
    if(lis[sel]) lis[sel].scrollIntoView({{block:'nearest'}});
  }});
  ul.addEventListener('click',function(e){{
    var li=e.target.closest('li');
    if(li) go(li.getAttribute('data-href'));
  }});
  document.addEventListener('click',function(e){{
    if(!q.contains(e.target)&&!ul.contains(e.target)) ul.hidden=true;
  }});
  q.addEventListener('focus',function(){{
    if(q.value.trim().length>=2&&hits.length) ul.hidden=false;
  }});
}})();
</script>
"""
    home_ld = [
        {"@context": "https://schema.org", **_ORG},
        {"@context": "https://schema.org",
         "@type": "WebSite", "name": "AI GridWatch", "url": SITE_URL,
         "potentialAction": {
             "@type": "SearchAction",
             "target": f"{SITE_URL}/search?q={{search_term_string}}",
             "query-input": "required name=search_term_string"}},
    ]
    return page(
        "AI GridWatch — data center news, analysis and tools for communities",
        "Daily data center news, sourced analysis, a moratorium tracker "
        f"covering {n_mora} local actions, and free tools for communities "
        "facing data center development.",
        body, f"{SITE_URL}/", jsonld=home_ld, modified=BUILD_DATE)


def _status_badge(status):
    cls = f"badge-{status.lower().replace(' ', '-')}"
    return f'<span class="badge {cls}">{esc(status)}</span>'


_DL_ICONS = {"pdf": "📄", "json": "🗂️", "csv": "📊", "txt": "📝", "zip": "🗜️"}


def _file_kb(rel_path):
    """Human file size for a path under web/, or '' if it doesn't exist yet.

    Best-effort: some artifacts are written after the page that links them, so
    a missing size just drops silently rather than guessing.
    """
    f = WEB / rel_path
    try:
        n = f.stat().st_size
    except OSError:
        return ""
    if n >= 1024 * 1024:
        return f"{n / (1024 * 1024):.1f} MB"
    if n >= 1024:
        return f"{round(n / 1024)} KB"
    return f"{n} B"


def _download_card(href, title, fmt, meta="", icon=None, size_from=None):
    """One download card: icon, title, format badge, a meta line, and size.

    `fmt` is the short format label (pdf/json/csv…). `meta` is a one-line
    description. `size_from` is a web-relative path to stat for the file size;
    pass it when the file exists at build time (it appends to `meta`).
    """
    ic = icon or _DL_ICONS.get(fmt.lower(), "📥")
    size = _file_kb(size_from) if size_from else ""
    meta_parts = [m for m in (meta, size) if m]
    meta_html = (f'<div class="dl-meta">{esc(" · ".join(meta_parts))}</div>'
                 if meta_parts else "")
    return (f'<a class="dl-card" href="{esc(href)}">'
            f'<span class="dl-ico">{ic}</span>'
            f'<span class="dl-body"><span class="dl-title">{esc(title)} '
            f'<span class="dl-fmt">{esc(fmt)}</span></span>{meta_html}</span>'
            f'<span class="dl-arrow">&darr;</span></a>')


def _dl_grid(*cards):
    return f'<div class="dl-grid">{"".join(c for c in cards if c)}</div>'


def _mora_status_cell(m):
    """Status badge for a moratorium row, plus the expiry line under it.

    Reads `effective_status`, never the stored `status` — a lapsed moratorium
    must not render as "Enacted". The date is spelled out either way so a
    reader can see whether the badge is a claim about now or about a term that
    ran out.
    """
    html = _status_badge(str(m.effective_status))
    if m.expired:
        html += f'<span class="badge-note">term ran to {esc(str(m.expires))}</span>'
    elif has_value(m.expires):
        word = "expires" if not m.expiring_soon else "expires soon —"
        html += f'<span class="badge-note">{word} {esc(str(m.expires))}</span>'
    else:
        # No end date is not one fact. A permanent ban is the strongest thing
        # on this page and an unresearched row is the weakest; both used to
        # render as a bare status badge and read identically.
        note = {
            "standing": "no end date — permanent",
            "until_event": "no fixed end — runs until a condition is met",
            "fixed_undated": "fixed term, end date not recorded",
            "unknown": "term not documented",
        }.get(getattr(m, "term_kind", "unknown"))
        if note:
            html += f'<span class="badge-note">{note}</span>'
    return html


def _prov_links(item, label="Source"):
    """Inline `sources` + `as_of` for any registry row that carries them.

    Shared by CBA benchmarks and operator concessions: both get quoted at a
    negotiating table, so the citation has to travel with the claim rather
    than living in a methodology page nobody opens. An unsourced row says so
    out loud instead of rendering a confident blank.
    """
    srcs = item.get("sources") or []
    if not srcs:
        return ' <span class="unverified">(unverified — do not cite)</span>'
    links = " · ".join(
        f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">'
        f'{label} {i}</a>' for i, u in enumerate(srcs, 1))
    on = f" · verified {esc(str(item['as_of']))}" if item.get("as_of") else ""
    return f' <span class="verified-on">{links}{on}</span>'


def _outcome_card(o):
    """One case-study card, with its sources on the card itself.

    These get read out at hearings, so the citation has to travel with the
    claim — a reader who cannot see where it came from has no way to defend it
    when a developer's counsel pushes back.
    """
    srcs = o.get("sources") or []
    if srcs:
        links = " · ".join(
            f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">'
            f'Source {i}</a>' for i, u in enumerate(srcs, 1))
        prov = (f'<p class="verified-on">{links} · verified '
                f'{esc(str(o.get("as_of") or "—"))}</p>')
    else:
        prov = '<p class="unverified">Unverified — do not cite</p>'
    return (f'<div class="outcome"><div class="cat">{esc(o["category"])}</div>'
            f'<p><strong>{esc(o["locality"])}, {esc(o["state"])}</strong> — '
            f'{esc(o["headline"])}</p>'
            f'<p class="muted">{esc(o["outcome"])}</p>{prov}</div>')


# Dot color per effective_status — matches the badge palette used everywhere
# else on the page, so the map and the table read as one system.
_MORA_STATUS_DOT = {
    "Enacted": "#34d399", "Proposed": "#fbbf24", "Expired": "#9ca3af",
    "Rejected": "#f87171", "Vetoed": "#c4b5fd", "Rescinded": "#c4b5fd",
}


def _mora_map_svg():
    """Every geocoded local action, plotted at its real coordinates.

    No basemap outline — this repo has no state-boundary geometry to draw
    one honestly, and a hand-guessed coastline would be worse than none. A
    linear lat/lon scatter over the continental US bounding box still reads
    as the country's shape once enough points are on it, and every dot is a
    real, cited location rather than a decorative approximation.
    """
    rows = [m for m in MORATORIUMS_DF.itertuples()
            if m.level == "Local" and has_value(m.lat) and has_value(m.lon)]
    if not rows:
        return ""
    lats = [float(m.lat) for m in rows]
    lons = [float(m.lon) for m in rows]
    lat_min, lat_max = min(lats) - 0.6, max(lats) + 0.6
    lon_min, lon_max = min(lons) - 0.6, max(lons) + 0.6
    W, H, PAD = 960, 520, 6
    def _xy(lat, lon):
        x = PAD + (lon - lon_min) / (lon_max - lon_min) * (W - 2 * PAD)
        y = PAD + (lat_max - lat) / (lat_max - lat_min) * (H - 2 * PAD)
        return x, y
    dots = []
    for m in rows:
        x, y = _xy(float(m.lat), float(m.lon))
        color = _MORA_STATUS_DOT.get(m.effective_status, "#9ca3af")
        href = f"communities/{_loc_slug(m.locality, m.state)}.html"
        title = f"{esc(str(m.locality))}, {esc(str(m.state))} — {esc(str(m.effective_status))}"
        dots.append(
            f'<a href="{href}"><circle cx="{x:.1f}" cy="{y:.1f}" r="4.4" '
            f'fill="{color}" fill-opacity="0.82" stroke="var(--map-bg, var(--bg))" '
            f'stroke-width="0.6"><title>{title}</title></circle></a>')
    legend = "".join(
        f'<span class="mora-map-legend-item"><i style="background:{c}"></i>{s}</span>'
        for s, c in _MORA_STATUS_DOT.items() if s in {"Enacted", "Proposed", "Expired"})
    return f"""
<div class="mora-map-wrap">
  <svg viewBox="0 0 {W} {H}" role="img" aria-label="Map of tracked local data
    center moratoriums, colored by status" style="width:100%;height:auto">
    {"".join(dots)}
  </svg>
  <div class="mora-map-legend">{legend}
    <span class="muted" style="font-size:12.5px">{len(rows)} geocoded actions —
    click a point for its community page</span></div>
</div>"""


def _mora_timeline_svg():
    """Monthly count of enactments, by effective status at build time.

    Only day/month-precision dates go in the bucket a reader can trust; a
    handful of rows where the source only gave a year would otherwise all
    pile into every January, which is a parsing artifact, not a trend.
    """
    from collections import defaultdict, OrderedDict
    rows = [m for m in MORATORIUMS_DF.itertuples()
            if has_value(m.date) and m.date_precision in ("day", "month")]
    if not rows:
        return ""
    buckets = defaultdict(lambda: defaultdict(int))
    for m in rows:
        ym = str(m.date)[:7]
        buckets[ym]["Enacted" if m.effective_status == "Enacted" else
                     m.effective_status] += 1
    months = sorted(buckets)
    excluded = len(MORATORIUMS_DF) - len(rows)
    if not months:
        return ""
    W, H, PAD_L, PAD_B, PAD_T = max(560, len(months) * 26), 220, 30, 26, 10
    bar_w = (W - PAD_L - 10) / len(months)
    peak = max(sum(b.values()) for b in buckets.values()) or 1
    scale = (H - PAD_T - PAD_B) / peak
    order = ["Enacted", "Proposed", "Expired", "Rejected", "Vetoed", "Rescinded"]
    bars, labels = [], []
    for i, ym in enumerate(months):
        x = PAD_L + i * bar_w
        y_cursor = H - PAD_B
        for status in order:
            n = buckets[ym].get(status, 0)
            if not n:
                continue
            bh = n * scale
            y_cursor -= bh
            bars.append(
                f'<rect x="{x+1:.1f}" y="{y_cursor:.1f}" width="{bar_w-2:.1f}" '
                f'height="{bh:.1f}" fill="{_MORA_STATUS_DOT.get(status, "#9ca3af")}">'
                f'<title>{esc(ym)}: {n} {esc(status.lower())}</title></rect>')
        if i == 0 or ym.endswith("-01") or i == len(months) - 1:
            labels.append(f'<text x="{x+bar_w/2:.1f}" y="{H-8}" '
                           f'text-anchor="middle" class="mora-tl-label">{ym[:4]}</text>')
    grid = "".join(
        f'<line x1="{PAD_L}" x2="{W-6}" y1="{H-PAD_B-frac*(H-PAD_T-PAD_B):.1f}" '
        f'y2="{H-PAD_B-frac*(H-PAD_T-PAD_B):.1f}" class="mora-tl-grid" />'
        for frac in (0, 0.5, 1))
    y_labels = "".join(
        f'<text x="{PAD_L-6}" y="{H-PAD_B-frac*(H-PAD_T-PAD_B)+4:.1f}" '
        f'text-anchor="end" class="mora-tl-label">{int(peak*frac)}</text>'
        for frac in (0, 0.5, 1))
    caveat = (f" · {excluded} row{'s' if excluded != 1 else ''} excluded "
              f"(only a year is documented)" if excluded else "")
    return f"""
<div class="mora-tl-wrap" style="overflow-x:auto">
  <svg viewBox="0 0 {W} {H}" style="min-width:{W}px" role="img"
    aria-label="Monthly count of moratorium actions">
    {grid}{y_labels}{"".join(bars)}{"".join(labels)}
  </svg>
</div>
<p class="muted" style="font-size:12.5px;margin-top:4px">Stacked by status
at build time — an old month's bar can still show a color change if a row
from that month later expired or was rescinded{caveat}.</p>"""


def _mora_shape_html():
    """What a moratorium looks like in practice, computed from the registry.

    A resident drafting one wants the going rate: how long these run, who
    passes them, what thresholds they use. Every figure here is derived from
    rows with the relevant field documented — the denominator is stated so
    "half run twelve months" cannot be read as "half of all rows".
    """
    import pandas as _pd
    loc = MORATORIUMS_DF[MORATORIUMS_DF["level"] == "Local"]
    if loc.empty:
        return ""

    def _body_kind(name):
        n = str(name).lower()
        if "county" in n or "parish" in n:
            return "County"
        if "township" in n or n.endswith(" twp"):
            return "Township"
        if "tribe" in n or "nation" in n:
            return "Tribal"
        return "City / town"

    kinds = loc["locality"].map(_body_kind).value_counts()
    termed = loc[loc["date"].map(has_value) & loc["expires"].map(has_value)]
    days = (_pd.to_datetime(termed["expires"]) - _pd.to_datetime(termed["date"])).dt.days
    months = (days / 30.44).round()
    edges = [(0, 3, "3 months or less"), (4, 6, "4–6 months"), (7, 9, "7–9 months"),
             (10, 12, "10–12 months"), (13, 18, "13–18 months"),
             (19, 24, "19–24 months"), (25, 10 ** 6, "over 2 years")]
    buckets = [(lbl, int(((months >= lo) & (months <= hi)).sum()))
               for lo, hi, lbl in edges]
    n_term = len(termed)
    median = int(months.median()) if n_term else 0
    extended = int(sum(1 for ev in loc["events"]
                       if any(e.get("kind") == "extended" for e in (ev or []))))
    thresholds = loc["threshold"].dropna().value_counts()
    n_thr = int(loc["threshold"].map(has_value).sum())
    top_thr = ", ".join(f"{esc(str(t))} ({n})" for t, n in thresholds.head(5).items())
    standing = int((loc["term_kind"] == "standing").sum())
    until_event = int((loc["term_kind"] == "until_event").sum())

    peak = max((n for _, n in buckets), default=1) or 1
    bars = "".join(
        f'<div class="mora-shape-row"><span>{esc(lbl)}</span>'
        f'<div class="mora-shape-bar"><i style="width:{n / peak * 100:.0f}%"></i></div>'
        f'<b>{n}</b></div>' for lbl, n in buckets)
    kind_rows = "".join(
        f'<div class="mora-shape-row"><span>{esc(str(k))}</span>'
        f'<div class="mora-shape-bar"><i style="width:{n / kinds.max() * 100:.0f}%"></i></div>'
        f'<b>{int(n)}</b></div>' for k, n in kinds.items())
    return f"""
<section id="shape">
  <h2>What a moratorium looks like</h2>
  <p class="muted" style="margin-bottom:12px">The going rate, computed from
  the tracker. Useful when a council asks "how long do these usually run?" —
  the answer is in the record, not in the developer's talking points.</p>
  <div class="mora-shape-grid">
    <div class="mora-shape-card">
      <h3>How long they run</h3>
      <p class="muted">{n_term} local actions have both a start and a
      documented end date. Median term: <b>{median} months</b>.
      {extended} {"has" if extended == 1 else "have"} since been extended at
      least once.</p>
      {bars}
      <p class="muted" style="font-size:12.5px;margin-top:8px">A further
      {standing} {"is" if standing == 1 else "are"} standing bans with no end
      date and {until_event} run until a condition is met, usually adoption
      of new zoning rules.</p>
    </div>
    <div class="mora-shape-card">
      <h3>Who passes them</h3>
      <p class="muted">Local actions by the kind of body that acted, from the
      locality name on the record.</p>
      {kind_rows}
      <h3 style="margin-top:16px">Size thresholds</h3>
      <p class="muted">{n_thr} rows state a size trigger in their note — the
      point at which the pause applies. Most common: {top_thr or "—"}. The
      rest cover every data center regardless of size, or pause a specific
      approval such as rezoning.</p>
    </div>
  </div>
  <style>
  .mora-shape-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
  @media (max-width:860px) {{ .mora-shape-grid {{ grid-template-columns:1fr; }} }}
  .mora-shape-card {{ border:1px solid var(--rule); border-radius:12px;
    background:var(--card); padding:14px 16px; }}
  .mora-shape-card h3 {{ margin:0 0 6px; font-size:15px; }}
  .mora-shape-row {{ display:grid; grid-template-columns:120px 1fr 32px;
    gap:10px; align-items:center; font-size:13px; margin:4px 0; }}
  .mora-shape-row span {{ color:var(--muted); }}
  .mora-shape-row b {{ text-align:right; }}
  .mora-shape-bar {{ background:rgba(127,127,127,.12); border-radius:4px;
    height:12px; overflow:hidden; }}
  .mora-shape-bar i {{ display:block; height:100%; background:#2563eb;
    border-radius:4px; }}
  </style>
</section>"""


def _mora_report_html():
    """"We missed one" form: the cheapest source of new rows is a resident
    who was in the room. Plain Formspree POST like the footer capture — no
    JS, and every field is optional except the locality so a tip from a
    phone in a parking lot still lands.
    """
    if not FORMSPREE_ID:
        return (f'<section id="report"><h2>Missing one? Tell us</h2>'
                f'<p>Email <a href="mailto:hello@aigridwatch.com?subject='
                f'Moratorium%20tip">hello@aigridwatch.com</a> with the '
                f'locality, the date of the vote and a link to the agenda, '
                f'ordinance or news report.</p></section>')
    return f"""
<section id="report">
  <h2>Missing one? Tell us</h2>
  <p class="muted" style="margin-bottom:12px">A vote we have not tracked, a
  term that was extended, a link that died. Every row here started as a
  document somebody read — send the document and it gets checked and added
  with a source and a date, usually within a week.</p>
  <form action="https://formspree.io/f/{FORMSPREE_ID}" method="POST"
        class="mora-report-form">
    <input type="text" name="locality" required placeholder="Locality and state, e.g. Cedar County, IA"
           aria-label="Locality and state">
    <input type="url" name="link" placeholder="Link to the ordinance, agenda, minutes or news report"
           aria-label="Link to the record">
    <input type="text" name="what" placeholder="What happened and when (one line)"
           aria-label="What happened">
    <input type="email" name="email" placeholder="Your email (optional, if we may follow up)"
           aria-label="Email address">
    <input type="hidden" name="source" value="moratoriums-report">
    <input type="hidden" name="_subject" value="Moratorium tracker tip">
    <button type="submit" class="btn">Send the tip</button>
  </form>
  <style>
  .mora-report-form {{ display:grid; grid-template-columns:1fr 1fr; gap:10px;
    background:var(--card); border:1px solid var(--rule); border-radius:12px;
    padding:14px 16px; }}
  @media (max-width:700px) {{ .mora-report-form {{ grid-template-columns:1fr; }} }}
  .mora-report-form input {{ padding:8px 11px; border-radius:8px;
    border:1px solid var(--rule); background:var(--tint);
    color:var(--ink); font-size:14px; }}
  .mora-report-form button {{ grid-column:1 / -1; justify-self:start; }}
  </style>
</section>"""

_MORATORIUM_SNAPSHOT_PATH = ROOT / "data" / "moratorium_snapshot.json"
_MORATORIUM_CHANGES_PATH = ROOT / "data" / "moratorium_changes.json"
_MORA_CHANGE_RETENTION_DAYS = 90


def _mora_detect_changes(records):
    """Diff current rows against the last build's snapshot.

    First run ever: there's no prior snapshot to diff against, so every row
    would register as "added" — that describes the whole tracker, not a
    change, so this seeds the baseline silently instead. From the next
    build on, a real change (a new row, a status flip, an extended or
    shortened `expires`) gets one entry, dated the day it was *detected*
    (deterministic per day, so same-day rebuilds don't churn the file).
    """
    import datetime as _dt2
    today = _dt2.date.today().isoformat()
    prev = {}
    had_snapshot = _MORATORIUM_SNAPSHOT_PATH.exists()
    if had_snapshot:
        try:
            prev = json.loads(_MORATORIUM_SNAPSHOT_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            prev = {}

    new_changes = []
    if had_snapshot:
        for r in records:
            old = prev.get(r["id"])
            label = f"{r['locality']}, {r['state']}"
            if old is None:
                new_changes.append({"date": today, "id": r["id"],
                                     "locality": label, "kind": "added",
                                     "detail": f"Added as {r['effective_status']}"})
            elif (old.get("effective_status") != r["effective_status"]
                  and (old.get("effective_status") or "").lower()
                  != (r["effective_status"] or "").lower()):
                new_changes.append({
                    "date": today, "id": r["id"], "locality": label,
                    "kind": "status_changed",
                    "detail": f"{old.get('effective_status')} → {r['effective_status']}"})
            elif old.get("expires") != r["expires"] and r["expires"]:
                longer = (not old.get("expires")) or r["expires"] > old.get("expires")
                new_changes.append({
                    "date": today, "id": r["id"], "locality": label,
                    "kind": "extended" if longer else "shortened",
                    "detail": f"Now runs to {r['expires']}"})

    log = []
    if _MORATORIUM_CHANGES_PATH.exists():
        try:
            log = json.loads(_MORATORIUM_CHANGES_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            log = []
    cutoff = (_dt2.date.today() - _dt2.timedelta(days=_MORA_CHANGE_RETENTION_DAYS)).isoformat()
    log = [c for c in log if c["date"] >= cutoff] + new_changes
    _MORATORIUM_CHANGES_PATH.write_text(
        json.dumps(log, indent=2) + "\n", encoding="utf-8")

    snapshot = {r["id"]: {"effective_status": r["effective_status"],
                           "expires": r["expires"]} for r in records}
    _MORATORIUM_SNAPSHOT_PATH.write_text(
        json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return log


_MORA_KIND_LABEL = {"official": "Official", "roundup": "Roundup", "news": "News"}


def _mora_source_cell(m):
    """Per-row provenance: the source link, its kind, and the date read.

    An unverified row says so in as many words. The alternative — a blank
    cell — reads as "nothing to add" when it actually means "nobody has
    checked this." The kind badge makes the same distinction one level up:
    a link is not proof it's the ordinance itself.
    """
    if not has_value(m.source):
        return '<span class="unverified">Unverified</span>'
    kind = getattr(m, "source_kind", None)
    badge = (f'<span class="kind-badge kind-{esc(str(kind))}">'
              f'{esc(_MORA_KIND_LABEL.get(kind, kind))}</span>'
              if has_value(kind) else "")
    on = (f'<span class="verified-on">read {esc(str(m.as_of))}</span>'
          if has_value(m.as_of) else "")
    ordinance = (f' · <a href="{esc(str(m.ordinance_url))}" rel="nofollow '
                 f'noopener" target="_blank">Ordinance</a>'
                 if has_value(getattr(m, "ordinance_url", None)) else "")
    return (f'<a href="{esc(str(m.source))}" rel="nofollow noopener" '
            f'target="_blank">Source</a>{badge}{ordinance}<br>{on}')


# ---------------------------------------------------------------------------
# State-page sections assembled from the other registries.
#
# A resident who lands on /states/new-jersey.html should not have to know that
# the projects, the ballot, the permit register and the delegation each live on
# a different page. Everything the site holds *about that state* renders here,
# with links back to the full page for the national view. All links are
# depth-1 (../) because state pages live under web/states/.
# ---------------------------------------------------------------------------

# race lookups are memoised: attach_records() re-reads the story archive on
# every call, and these run once per state across 51 builds.
_HR_BY_STATE = None


def _hr_races_by_state():
    global _HR_BY_STATE
    if _HR_BY_STATE is None:
        import src.house_races as hr
        _HR_BY_STATE = hr.by_state()
    return _HR_BY_STATE


def _state_projects_html(state, abbrev):
    """Live projects tracked in this state, soonest hearing first."""
    rows = [p for p in PROJECTS if str(p.get("state")) == abbrev]
    if not rows:
        return (
            f'<section><h2>Proposed data centers in {esc(state)}</h2>'
            f'<p class="muted">GridWatch is not yet tracking a named project '
            f'in {esc(state)}. That is a gap in our coverage, not evidence '
            f'that nothing is proposed — most projects surface first in a '
            f'zoning agenda, weeks before any reporting.</p>'
            f'<p><a class="btn ghost" href="../projects.html#submit">'
            f'Tell us about a project &rarr;</a></p></section>')
    rows.sort(key=_project_sort_key)
    live = [p for p in rows if not project_status(p)["terminal"]]
    soon = [p for p in rows if project_status(p)["hearing_soon"]]
    trs = ""
    for p in rows:
        s = project_status(p)
        trs += (
            f'<tr><td><a href="../projects/{esc(str(p.get("id","")))}.html">'
            f'{esc(str(p.get("name","")))}</a></td>'
            f'<td>{esc(str(p.get("locality","") or "—"))}</td>'
            f'<td>{_project_size(p)}</td>'
            f'<td>{_project_builder(p)}</td>'
            f'<td>{_project_stage_cell(s)}</td>'
            f'<td>{_project_source_cell(p)}</td></tr>')
    alert = ""
    if soon:
        items = "".join(
            f'<li><strong>{esc(str(p.get("name","")))}</strong> — '
            f'{esc(project_status(p)["next_action"])}</li>' for p in soon)
        alert = (f'<div class="note"><p><strong>A hearing is close.</strong></p>'
                 f'<ul style="margin:6px 0 0">{items}</ul></div>')
    return (
        f'<section><h2>Proposed data centers in {esc(state)} '
        f'({len(rows)})</h2>'
        f'<p class="muted">{len(live)} still live · '
        f'{len(rows) - len(live)} decided or withdrawn. Each name links to '
        f'the full dossier — ownership, intelligence log, and where to read '
        f'the paper trail.</p>'
        f'{alert}'
        f'<table><tr><th>Project</th><th>Where</th><th>Size</th>'
        f'<th>Behind it</th><th>Stage</th><th>Source</th></tr>{trs}</table>'
        f'<p><a class="btn ghost" href="../projects.html">'
        f'Full project tracker &rarr;</a></p></section>')


def _state_paper_trail_html(state, abbrev):
    """Where this state's public record lives: permit register + grid queue.

    Register and search are different claims and stay visually apart — a state
    with no searchable register gets told so, because a records request is
    then the only route and pretending otherwise wastes a resident's week.
    """
    portal = state_portal(abbrev)
    rtos = grid_operators(abbrev)
    if not portal and not rtos:
        return ""
    bits = ""
    if portal:
        if portal.get("register"):
            reg = (f'<p><strong>Searchable register:</strong> '
                   f'<a href="{esc(portal["register"])}" rel="nofollow noopener">'
                   f'{esc(portal.get("register_label") or "permit register")}'
                   f'</a> — a public database you can search by facility or '
                   f'permit number.</p>')
        else:
            reg = ('<p class="muted"><strong>No searchable register.</strong> '
                   f'{esc(state)} does not publish a permit database you can '
                   'query. A public-records request to the agency is the only '
                   'route to the file.</p>')
        bits += (
            f'<p><strong>Air &amp; environmental permits:</strong> '
            f'<a href="{esc(portal["agency_url"])}" rel="nofollow noopener">'
            f'{esc(portal["agency"])}</a></p>{reg}')
    if rtos:
        links = " · ".join(
            f'<a href="{esc(u)}" rel="nofollow noopener">{esc(lbl)}</a>'
            for lbl, u in rtos)
        bits += (
            f'<p><strong>Grid interconnection queue:</strong> {links}</p>'
            f'<p class="muted">A routing hint only — several states are split '
            f'between markets, and the serving utility is the only authority '
            f'on which queue a given site is in.</p>')
    else:
        bits += ('<p class="muted"><strong>No organised market.</strong> There '
                 'is no interconnection queue to read here; the utility\'s own '
                 'resource plan and the PUC docket are the record.</p>')
    return (
        f'<section><h2>Where the {esc(state)} paper trail lives</h2>{bits}'
        f'<p class="src">{esc(provenance_note())}</p>'
        f'<p><a class="btn ghost" href="../projects.html#records">'
        f'What to request, and in what order &rarr;</a></p></section>')


def _state_delegation_html(state, abbrev):
    """Senators, governor and House members for this state, with grades."""
    try:
        from src.services.officials import load_officials
        from src.official_grades import attach_grades
        odf, ogen = load_officials()
    except Exception:                                             # noqa: BLE001
        return ""
    if odf.empty:
        return ""
    odf = odf.copy()
    odf["party"] = odf["party"].replace({"Democrat": "Democratic"})
    odf = attach_grades(odf)
    mine = odf[odf["state_full"] == state]
    if mine.empty:
        return ""
    order = {"Governor": 0, "Senator": 1, "Representative": 2, "Delegate": 3}
    mine = mine.assign(_o=mine["office"].map(lambda x: order.get(x, 9)))
    mine = mine.sort_values(["_o", "district", "name"])
    trs = ""
    for o in mine.itertuples():
        grade = (f'<span class="gradebadge" '
                 f'style="background:{_GRADE_COLORS.get(o.grade, "#888")}">'
                 f'{esc(o.grade)}</span>' if o.grade else
                 '<span class="muted">—</span>')
        dist = f' {cell(o.district, dash="")}' if has_value(o.district) else ""
        srcref = _srcref(o.stance_src)
        stance = (f'{cell(o.stance, dash="")}'
                  + (f' <span class="muted">— {srcref}</span>' if srcref else "")
                  ) if has_value(o.stance) else (
            '<span class="muted">No documented action on data centers '
            'located</span>')
        links = " · ".join(x for x in (
            f'<a href="{esc(o.website)}" rel="nofollow">site</a>'
            if has_value(o.website) else "",
            f'<a href="{esc(o.contact)}" rel="nofollow">contact</a>'
            if has_value(o.contact) else "") if x)
        seat, extra = "", ""
        if o.office == "Senator":
            for sn in _senators_by_state().get(abbrev, []):
                if sn["last"].casefold() in str(o.name).casefold():
                    seat = (" · on the 2026 ballot" if sn["on_ballot_2026"]
                            else f" · next on the ballot {sn['next_election']}")
                    # The researched record (bills, letters, statements) is
                    # richer than the one graded line; surface its summary
                    # here so the state page answers the question without a
                    # hop, and link to the itemised, sourced version.
                    rec = sn.get("record") or sn.get("race")
                    if rec:
                        extra = (f'<br><span class="gradebadge" style="background:'
                                 f'{rec["lean_color"]};font-size:11px;padding:2px 7px">'
                                 f'{esc(rec["lean_label"])}</span> '
                                 f'<span class="muted">{esc(rec["summary"])} '
                                 f'<a href="../senators.html#sen-{esc(sn["bioguide"].lower())}">'
                                 f'sources</a></span>')
                    break
        trs += (
            f'<tr><td>{grade}</td>'
            f'<td><strong>{esc(str(o.name))}</strong><br>'
            f'<span class="muted">{cell(o.party, dash="")} · '
            f'{esc(str(o.office))}{dist}{esc(seat)}</span></td>'
            f'<td>{stance}{extra}</td><td>{links}</td></tr>')
    return (
        f'<section><h2>Your federal delegation and governor</h2>'
        f'<p class="muted">Grades cross party — this is an issue axis, not a '
        f'partisan one. A blank grade means no documented action was located, '
        f'never that the official is neutral.</p>'
        f'<table><tr><th>Grade</th><th>Official</th>'
        f'<th>Documented action (sourced)</th><th>Reach them</th></tr>'
        f'{trs}</table>'
        f'<p class="src">Roster: {esc(ogen)}.</p>'
        f'<p><a class="btn" href="../senators.html#write-{esc(abbrev.lower())}">'
        f'Write to your senators &rarr;</a> '
        f'<a class="btn ghost" href="../senators.html#state-{esc(abbrev.lower())}">'
        f'Your senators in detail &rarr;</a> '
        f'<a class="btn ghost" href="../scorecard.html">'
        f'Full officials scorecard &rarr;</a> '
        f'<a class="btn ghost" href="../officials.html">'
        f'Find your state legislators &rarr;</a></p></section>')


def _state_senate_race_html(state, abbrev):
    """The senator this state elected in 2026, if it had a seat on the ballot.

    Until the election this section listed every filed candidate. The race is
    over, so it now carries the winner only — the one person here a resident
    can still hold to what they said.
    """
    w = next((x for x in _sw_winners() if x["abbrev"] == abbrev), None)
    if not w:
        return (
            f'<section><h2>2026 U.S. Senate</h2>'
            f'<p class="muted">Neither {esc(state)} Senate seat was on the '
            f'2026 ballot. Your senators are still the people who vote on '
            f'federal siting and tax policy — their records are in the '
            f'delegation table above.</p></section>')
    special = ' <span class="muted">(special election)</span>' if w["special"] else ""
    return (f'<section><h2>Elected to the U.S. Senate in 2026{special}</h2>'
            f'<div class="sr-cand">{_sw_card(w, p="../", compact=True)}</div>'
            f'</section>')


def _state_house_races_html(state, abbrev):
    """Every U.S. House district in this state, records first."""
    races = _hr_races_by_state().get(state) or []
    if not races:
        return ""
    documented = [r for r in races if r["contested"]]
    trs = ""
    for r in races:
        chips = " ".join(
            f'<span class="gradebadge" style="background:{c["lean_color"]};'
            f'font-size:11px;padding:2px 7px">{esc(c["name"])}'
            f'{" &#9733;" if c["incumbent"] else ""}</span>'
            for c in r["candidates"]) or '<span class="muted">no candidates listed</span>'
        inc = " · ".join(esc(n) for n in r["incumbents"]) or "open seat"
        dele = ' <span class="muted">(delegate)</span>' if r.get("delegate") else ""
        label = f'{r["abbrev"]}-{r["district"]}'
        # Only documented districts get a card (and therefore an id) on
        # house-races.html; linking the rest would dump the reader at the top
        # of a 440-district page with no way to tell it had failed.
        anchor = f'race-{r["abbrev"].lower()}-{r["district"].lower()}'
        cell_ = (f'<a href="../house-races.html#{esc(anchor)}">{esc(label)}</a>'
                 if r["contested"] else esc(label))
        trs += (
            f'<tr><td><strong>{cell_}</strong>{dele}</td>'
            f'<td>{esc(r["pvi"])}</td><td>{inc}</td><td>{chips}</td></tr>')
    detail = ""
    if documented:
        method = "../house-races.html#method"
        blocks = "".join(
            f'<h3 style="margin:14px 0 4px">{esc(r["abbrev"])}-'
            f'{esc(r["district"])}</h3>'
            + "".join(_sr_candidate(c, r["abbrev"], method_href=method)
                      for c in r["candidates"] if c["lean"] != "unrecorded")
            for r in documented)
        detail = (
            f'<details class="more"><summary>The documented records '
            f'({len(documented)} district'
            f'{"s" if len(documented) != 1 else ""})</summary>{blocks}</details>')
    return (
        f'<section><h2>2026 U.S. House races in {esc(state)} '
        f'({len(races)})</h2>'
        f'<p class="muted">A documented data-center record exists in '
        f'{len(documented)} of {len(races)} districts. '
        f'A candidate with no badge colour has '
        f'said nothing we could locate — that is a gap in the record, not a '
        f'neutral position. &#9733; marks an incumbent.</p>'
        f'<table><tr><th>District</th><th>PVI</th><th>Incumbent</th>'
        f'<th>Candidates</th></tr>{trs}</table>'
        f'{detail}'
        f'<p><a class="btn ghost" href="../house-races.html">'
        f'All 440 House races &rarr;</a></p></section>')


def _state_study_html(state):
    """The state's own commissioned impact study, if one exists."""
    s = STATE_STUDIES.get(state)
    if not s:
        return ""
    findings = "".join(
        f'<li>{_md_to_html(f).replace("<p>", "").replace("</p>", "")}</li>'
        for f in s.get("findings", []))
    metrics = "".join(
        f'<div class="stat"><b>{esc(str(v))}</b><span>{esc(str(k))}</span></div>'
        for k, v in (s.get("metrics") or {}).items())
    link = (f'<a href="{esc(s["pdf_url"])}" rel="nofollow noopener">'
            f'Read the report</a>' if s.get("pdf_url") else "")
    return (
        f'<section><h2>What {esc(state)}&#39;s own study found</h2>'
        f'<p><strong>{esc(s["title"])}</strong><br>'
        f'<span class="muted">{esc(s["author"])}</span></p>'
        f'<p>{esc(s.get("summary", ""))}</p>'
        + (f'<div class="stats">{metrics}</div>' if metrics else "")
        + (f'<ul>{findings}</ul>' if findings else "")
        + f'<p class="src">{link} · read {esc(str(s.get("as_of") or "—"))}</p>'
        f'<p><a class="btn ghost" href="../studies.html">'
        f'Every state study &rarr;</a></p></section>')


def _state_briefings_html(state, abbrev, news_only):
    """Per-locality briefing pages for this state.

    Moratorium towns are already linked from the tracker table above, so this
    section exists for the other kind: places the story tracker has archived
    coverage for but that have no moratorium row — the fights with no vote yet.
    """
    mine = [(loc, g) for loc, st, g in (news_only or []) if st == abbrev]
    if not mine:
        return ""
    mine.sort(key=lambda r: -r[1]["count"])
    items = "".join(
        f'<li><a href="../communities/{_loc_slug(loc, abbrev)}.html">'
        f'{esc(loc)}</a> — {g["count"]} archived headline'
        f'{"s" if g["count"] != 1 else ""}</li>' for loc, g in mine)
    return (
        f'<section><h2>Other {esc(state)} communities in the news '
        f'({len(mine)})</h2>'
        f'<p class="muted">Places with archived data-center coverage but no '
        f'moratorium on file. Grouped automatically from headlines and not '
        f'verified — a lead worth reading, not a claim to cite.</p>'
        f'<ul>{items}</ul>'
        f'<p><a class="btn ghost" href="../story-tracker.html">'
        f'Story tracker &rarr;</a></p></section>')


def _state_title(state, moras):
    """SERP title for a state page, 60-char ladder.

    Searches that reach these pages are phrased "data centers in Ohio" /
    "Ohio data centers", so the title opens with those words, then the one
    number that sets the page apart: how many local moratoriums are in
    force there today (effective status, so a lapsed term drops out the day
    it ends).
    """
    n = int((moras["effective_status"] == "Enacted").sum()) if len(moras) else 0
    forms = []
    if n:
        noun = "moratorium" if n == 1 else "moratoriums"
        forms += [f"Data centers in {state}: {n} local {noun} in force",
                  f"Data centers in {state}: {n} {noun} in force",
                  f"{state} data centers: {n} {noun} in force"]
    forms += [f"Data centers in {state}: power, water & officials",
              f"{state} data centers: power, water & officials"]
    for t in forms:
        if len(t) <= 60:
            return t
    return forms[-1]


def _state_lead_sentence(state, moras, dc_count, twh, plain=False):
    """The one sentence an answer engine should quote for '<state> data
    center moratoriums': dated, counted, and true on the day it was built."""
    n_total = len(moras)
    n_enacted = int((moras["effective_status"] == "Enacted").sum())
    n_proposed = int((moras["effective_status"] == "Proposed").sum())
    if n_total:
        parts = [f"{n_enacted} in force" if n_enacted else "none in force"]
        if n_proposed:
            parts.append(f"{n_proposed} proposed")
        rest = n_total - n_enacted - n_proposed
        if rest:
            parts.append(f"{rest} expired, rejected or rescinded")
        mora = (f"AI GridWatch tracks {n_total} data center moratorium"
                f"{'s' if n_total != 1 else ''} or pushback action"
                f"{'s' if n_total != 1 else ''} in {state}: "
                f"{', '.join(parts)}.")
    else:
        mora = (f"AI GridWatch has no documented data center moratorium or "
                f"pushback action on record in {state}.")
    fac = (f" The state has {dc_count:,} tracked data center facilit"
           f"{'ies' if dc_count != 1 else 'y'} using an estimated {twh:.1f} TWh "
           f"of electricity a year." if dc_count else "")
    text = f"As of {BUILD_DATE_LONG}, {mora}{fac}"
    return text if plain else esc(text)


def _rate_trend_html(state):
    """Residential-rate movement for one state, from STATE_RATE_TREND.

    Shows the like-for-like nine-month change and the 2020 baseline as
    bars on a shared scale. Says that rates moved, never why.
    """
    t = STATE_RATE_TREND.get(state)
    if not t:
        return ""
    y20, a, b = t["y2020"], t["ytd25"], t["ytd26"]
    yoy = (b / a - 1) * 100
    since = (b / y20 - 1) * 100
    top = max(y20, a, b)
    def bar(label, v, strong=False):
        w = v / top * 100
        col = "var(--accent, #5fd1bd)" if strong else "rgba(150,160,185,.55)"
        return (f'<div style="display:flex;align-items:center;gap:10px;margin:5px 0">'
                f'<span style="flex:0 0 150px;font-size:.88rem">{label}</span>'
                f'<span style="flex:1;background:rgba(150,160,185,.12);border-radius:4px;height:14px">'
                f'<span style="display:block;width:{w:.1f}%;height:100%;border-radius:4px;background:{col}"></span></span>'
                f'<b style="flex:0 0 58px;text-align:right">{v:.1f}&cent;</b></div>')
    return f"""
<section class="rate-trend" aria-label="Residential rate trend">
  <h2>How {esc(state)}'s residential rate has moved</h2>
  <p>Residents here pay <b>{b:.1f}&cent;/kWh</b> on average in 2026 so far,
  <b>{yoy:+.1f}%</b> against the same nine months of 2025
  (<a href="{esc(SOURCES["eia_rates_ytd"][1])}" rel="nofollow">EIA Table 5.6.B</a>). Against EIA's full-year 2020 average the
  change is <b>{since:+.0f}%</b> (<a href="{esc(SOURCES["eia_price_hist"][1])}" rel="nofollow">EIA historical prices</a>).</p>
  {bar("2020 (full year)", y20)}
  {bar("Jan&ndash;Sep 2025", a)}
  {bar("Jan&ndash;Sep 2026", b, True)}
  <p class="muted" style="margin-top:6px">Nominal prices, not adjusted for
  inflation; EIA publishes no 2021&ndash;2025 annual series in this file. This
  shows that the rate moved, not why &mdash; it cannot be attributed to data
  centers or to any other single cause. To find out what is driving your
  utility's rates, read its rate-case docket at your PUC.</p>
  {provenance_html("STATE_RATE_TREND")}
</section>
"""

def build_state(state, news_only=None):
    prof = STATE_GRID_PROFILES[state]
    row = STATE_DC_DF[STATE_DC_DF["state"] == state]
    dc_count = int(row.iloc[0]["dc_count"]) if not row.empty else 0
    twh = row.iloc[0]["twh_year"] if not row.empty else 0.0
    puc_row = STATE_PUCS_DF[STATE_PUCS_DF["state"] == state]
    abbrev = _ABBREV.get(state, "")
    moras = MORATORIUMS_DF[MORATORIUMS_DF["state"] == abbrev]

    puc_html = ""
    if not puc_row.empty:
        p = puc_row.iloc[0]
        # EIA state profile: lowercase, no spaces/periods (verified pattern,
        # e.g. /electricity/state/northcarolina/). Official federal data a
        # resident can cite without a credibility argument.
        eia_slug = state.lower().replace(" ", "").replace(".", "")
        puc_html = (
            f'<section><h2>Your regulator</h2>'
            f'<p><strong>{esc(p["name"])}</strong> — '
            f'<a href="{esc(p["website"])}">website</a> · '
            f'<a href="{esc(p["complaint"])}">file a complaint</a></p>'
            f'<p class="muted">Official state energy data: '
            f'<a href="https://www.eia.gov/electricity/state/{eia_slug}/" '
            f'rel="nofollow">EIA {esc(state)} electricity profile</a> — '
            f'generation, prices, and consumption from the U.S. Energy '
            f'Information Administration.</p>'
            f'</section>')

    mora_html = ""
    if not moras.empty:
        rows = "\n".join(
            f"<tr><td><a href=\"../communities/{_loc_slug(m.locality, m.state)}.html\">"
            f"{esc(str(m.locality))}</a></td><td>{esc(str(m.level))}</td>"
            f"<td>{_mora_status_cell(m)}</td>"
            f"<td>{cell(m.note, dash='')}</td>"
            f"<td>{_mora_source_cell(m)}</td></tr>"
            for m in moras.itertuples())
        mora_html = (
            f'<section><h2>Pushback already happening in {esc(state)}</h2>'
            f'<table><tr><th>Where</th><th>Level</th><th>Status</th>'
            f'<th>Note</th><th>Source</th></tr>{rows}</table>'
            f'{provenance_html("MORATORIUMS_DF")}</section>')

    # DC sites in this state
    sites = DC_SITES_DF[DC_SITES_DF["state"] == abbrev]
    sites_html = ""
    if not sites.empty:
        site_rows = "\n".join(
            f"<tr><td>{esc(str(s.operator))}</td>"
            f"<td>{esc(str(s.location))}</td>"
            f"<td>{cell(s.tenant)}</td>"
            f"<td>{cell(s.filing_llc)}</td></tr>"
            for s in sites.itertuples())
        sites_html = (
            f'<section><h2>Known data center campuses in {esc(state)}</h2>'
            f'<table><tr><th>Operator</th><th>Location</th>'
            f'<th>Tenant</th><th>Filing LLC</th></tr>'
            f'{site_rows}</table>'
            f'{provenance_html("DC_SITES_DF")}</section>')

    # Existing-facility directory link-out. DataCenterMap's state slugs are
    # exactly slugify(state) for all 51 — verified against the live /usa/ index,
    # not guessed. Their counts are deliberately not reproduced here: the
    # directory is colocation-weighted (a carrier hotel counts the same as a
    # gigawatt campus), so it would contradict the dc_count stat above.
    # 21 states have no rows in DC_SITES_DF, so the lead sentence can't assume
    # a campus table sits above it.
    if sites.empty:
        dcmap_lead = (
            f'GridWatch does not yet track a named hyperscale campus in '
            f'{esc(state)}, but that does not mean the state has none. '
            f'DataCenterMap keeps a public directory of existing facilities '
            f'— street addresses included — for {esc(state)}.')
    else:
        dcmap_lead = (
            f'The campuses above are the ones GridWatch tracks by operator and '
            f'filing LLC. For the full inventory — street addresses of every '
            f'existing facility, including the smaller colocation and network '
            f'sites — DataCenterMap keeps a public directory for {esc(state)}.')

    dcmap_html = (
        f'<section><h2>Every data center already built in {esc(state)}</h2>'
        f'<p>{dcmap_lead}</p>'
        f'<p><a class="btn ghost" href="{DCMAP_BASE}/{slugify(state)}/" '
        f'rel="nofollow noopener">Browse the {esc(state)} directory &rarr;</a></p>'
        f'<p class="muted">Two caveats before you cite it at a hearing: it lists '
        f'facilities that already exist, so a newly proposed campus will not '
        f'appear; and it counts a small network room the same as a hyperscale '
        f'campus, so the facility count is not a measure of power draw or '
        f'community impact.</p>'
        f'</section>')

    # CBA benchmarks for this state
    state_cbas = [b for b in CBA_BENCHMARKS if b["state"] == abbrev]
    cba_html = ""
    if state_cbas:
        items = "\n".join(
            f"<li><strong>{esc(b['community'])}</strong> ({esc(b['company'])}) "
            f"— {esc(b['won'])}{_prov_links(b)}</li>"
            for b in state_cbas)
        cba_html = (
            f'<section><h2>What communities in {esc(state)} have won</h2>'
            f'<ul>{items}</ul></section>')

    # Moratorium outcomes / case studies for this state
    state_outcomes = [o for o in MORATORIUM_OUTCOMES if o["state"] == abbrev]
    outcome_html = ""
    if state_outcomes:
        cards = "\n".join(_outcome_card(o) for o in state_outcomes)
        outcome_html = (
            f'<section><h2>Case studies</h2>{cards}</section>')

    # Local officials (curated, only for covered localities)
    officials = LOCAL_OFFICIALS_DF[LOCAL_OFFICIALS_DF["state"] == abbrev]
    bodies = LOCAL_BODIES_DF[LOCAL_BODIES_DF["state"] == abbrev]
    officials_html = ""
    if not officials.empty:
        for _, b in bodies.iterrows():
            loc = b["locality"]
            loc_officials = officials[officials["locality"] == loc]
            people = "\n".join(
                f'<div class="official"><strong>{esc(o["name"])}</strong>'
                f'<span class="role"> — {esc(o["role"])}'
                f'{", " + esc(o["district"]) if o.get("district") else ""}'
                f'</span></div>'
                for _, o in loc_officials.iterrows())
            comment = (f'<p class="muted">Public comment: '
                       f'{esc(b["comment_process"])}</p>'
                       if b.get("comment_process") else "")
            meets = (f'<p class="muted">Meets: {esc(b["meets"])}'
                     f'{" · " + esc(b["where"]) if b.get("where") else ""}'
                     f'</p>' if b.get("meets") else "")
            agenda = (f'<p class="muted"><a href="{esc(b["agenda_url"])}">'
                      f'Agendas &amp; minutes</a></p>'
                      if b.get("agenda_url") else "")
            officials_html += (
                f'<section><h2>{esc(loc)} — {esc(b["body"])}</h2>'
                f'<div class="grid2">{people}</div>'
                f'{meets}{comment}{agenda}'
                f'<p class="src">Source: <a href="{esc(b["source"])}">'
                f'{esc(b["source"][:60])}</a> · as of {b["as_of"]}</p>'
                f'</section>')

    # State news headlines. Blog posts were deliberately removed from this
    # slot: a resident scanning their state page wants local reporting, not
    # our essays (those live at /blog). Only ~8 of 51 jurisdictions match a cached
    # headline in any given week, so the section always renders with a live
    # Google News search link — every state gets a working path to current
    # local coverage even when the cache has nothing.
    state_news = _news_for_state(state, limit=6)
    gnews_q = urllib.parse.quote(f'"{state}" data center')
    gnews_url = f'https://news.google.com/search?q={gnews_q}'
    if state_news:
        def _fmt(iso):
            if not iso:
                return ""
            try:
                import datetime as _dt
                return _dt.datetime.fromisoformat(iso).strftime("%b %-d, %Y")
            except Exception:                                     # noqa: BLE001
                return ""
        items = "\n".join(
            f'<li>'
            f'<div class="post-meta">{esc(" · ".join(x for x in (n.get("source",""), _fmt(n.get("published_iso",""))) if x))}'
            f'{_source_badge_html(n.get("source", ""))}</div>'
            f'<h3><a href="{esc(n["link"])}" rel="nofollow noopener" target="_blank">'
            f'{esc(n["title"])}</a></h3></li>'
            for n in state_news)
        news_body = (
            f'<ul class="blog-list">{items}</ul>'
            f'<p><a class="btn ghost" href="../news/?state={esc(state)}">'
            f'All {esc(state)} news &rarr;</a> '
            f'<a class="btn ghost" href="{gnews_url}" rel="nofollow noopener" '
            f'target="_blank">Live news search &rarr;</a></p>')
    else:
        news_body = (
            f'<p class="muted">No {esc(state)} data-center headlines in this '
            f'week&#39;s national scan — local coverage often runs ahead of '
            f'it.</p>'
            f'<p><a class="btn ghost" href="{gnews_url}" rel="nofollow noopener" '
            f'target="_blank">Search live {esc(state)} data center news &rarr;</a> '
            f'<a class="btn ghost" href="../news/?state={esc(state)}">'
            f'GridWatch news feed &rarr;</a></p>')
    news_html = (
        f'<section><h2>Latest {esc(state)} data center news</h2>'
        f'{news_body}</section>')

    # Videos mentioning this state
    state_videos = _videos_for_state(state, limit=4)
    videos_html = ""
    if state_videos:
        cards = []
        placeholder = (
            '<div style="width:100%;aspect-ratio:16/9;background:'
            'linear-gradient(135deg,#1a1f2e,#2d1a3d);display:flex;'
            'align-items:center;justify-content:center;font-size:42px;'
            'color:#ff4136">▶</div>')
        for v in state_videos:
            vid = v.get("video_id", "")
            thumb = f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg' if vid else ""
            cards.append(
                f'<a href="{esc(v["link"])}" rel="nofollow noopener" target="_blank" '
                f'style="display:block;border:1px solid var(--border-subtle);'
                f'border-radius:12px;overflow:hidden;text-decoration:none;color:inherit">'
                f'{("<img src=" + repr(thumb) + " alt=\"" + esc(v.get("title", "")) + "\" loading=\"lazy\" style=\"width:100%;display:block;aspect-ratio:16/9;object-fit:cover\">") if thumb else placeholder}'
                f'<div style="padding:10px 12px">'
                f'<div class="post-meta" style="font-size:12px;opacity:0.75">{esc(v.get("source",""))}</div>'
                f'<div style="font-weight:600;margin-top:4px;line-height:1.3">'
                f'{esc(v["title"])}</div></div></a>')
        videos_html = (
            f'<section><h2>Video coverage mentioning {esc(state)}</h2>'
            f'<div style="display:grid;grid-template-columns:repeat(auto-fill,'
            f'minmax(260px,1fr));gap:16px">{"".join(cards)}</div>'
            f'<p class="muted" style="margin-top:12px">'
            f'<a href="../videos?state={esc(state)}">All video coverage for '
            f'{esc(state)} &rarr;</a></p></section>')

    # Municipal league
    muni = STATE_MUNI_LEAGUES.get(abbrev)
    muni_html = ""
    if muni:
        muni_html = (
            f'<p class="muted" style="margin-top:16px">'
            f'State municipal league: '
            f'<a href="{esc(muni[1])}">{esc(muni[0])}</a></p>')

    # Everything else the site holds about this state, assembled from the
    # other registries so a resident never has to know which page a fact
    # lives on. The whole stack goes through _html_sections() — past ~15
    # sections this page is well beyond the scroll budget for a phone in a
    # council parking lot, and Expand all keeps it printable and Ctrl-F-able.
    projects_html = _state_projects_html(state, abbrev)
    trail_html = _state_paper_trail_html(state, abbrev)
    delegation_html = _state_delegation_html(state, abbrev)
    senate_html = _state_senate_race_html(state, abbrev)
    house_html = _state_house_races_html(state, abbrev)
    study_html = _state_study_html(state)
    briefings_html = _state_briefings_html(state, abbrev, news_only)

    cta_html = """
<section>
  <h2>A data center was proposed near you?</h2>
  <p>The free toolkit walks you through it in five steps: who's really
  behind the LLC, what it costs your community, what to do this week, and
  a downloadable action pack — speech, letters, flyer, and CBA targets
  included.</p>
  <p><a class="btn" href="../start-here.html">Start here &rarr;</a>
  <a class="btn ghost" href="../health-risks.html">The health risks, sourced</a></p>
</section>"""

    # Grouped so the jump nav reads as a map, not a 16-item list. The order
    # is the resident's order: the live fights first, then what already
    # exists, then the material that wins a negotiation, then the people who
    # decide, then the feeds that keep the page current.
    grouped = [
        ("Happening now",
         projects_html + mora_html + briefings_html),
        ("Already built",
         sites_html + dcmap_html),
        ("Your leverage",
         cba_html + outcome_html + study_html + puc_html + trail_html),
        ("Who represents you",
         officials_html + delegation_html + senate_html + house_html),
        ("Stay informed",
         news_html + videos_html),
    ]

    body = f"""
<header>
  <div class="kicker">State briefing</div>
  <h1>{esc(state)}: data centers &amp; your electric bill</h1>
  <p class="lede">{_state_lead_sentence(state, moras, dc_count, twh)}</p>
  <p class="sub">Everything GridWatch tracks in {esc(state)} on one page —
  proposed projects, moratoriums, permits, officials, and the 2026 ballot.</p>
  <p class="muted" style="margin-top:4px">
  <a href="../feeds/{slugify(state)}.xml">Subscribe by RSS</a> —
  moratorium changes and community headlines for {esc(state)}.</p>
</header>
<div class="stats">
  <div class="stat"><b>{dc_count:,}</b><span>tracked data center facilities</span></div>
  <div class="stat"><b>{twh:.1f} TWh</b><span>estimated annual DC electricity</span></div>
  <div class="stat"><b>{prof['rate'] * 100:.1f}&cent;</b><span>residential rate per kWh</span></div>
  <div class="stat"><b>{prof['gco2']}</b><span>grid gCO&#8322;/kWh · water stress: {esc(prof['water_stress'])}</span></div>
</div>
{provenance_html("STATE_DC_DF")}
{_rate_trend_html(state)}
{_html_sections_grouped(grouped)}
{cta_html}
{muni_html}
"""
    mora_count = len(moras)
    rate_c = prof.get("rate")
    faq_pairs = [
        (f"How many data centers are in {state}?",
         f"{state} has approximately {dc_count:,} tracked data center "
         f"facilities consuming an estimated {twh:.1f} TWh of electricity "
         f"per year. Counts vary by directory because each draws the boundary "
         f"differently — cite the TWh figure rather than the facility count "
         f"when possible."),
    ]
    if mora_count:
        faq_pairs.append((
            f"Are there data center moratoriums in {state}?",
            f"Yes. {state} has {mora_count} tracked moratorium"
            f"{'s' if mora_count != 1 else ''} or community action"
            f"{'s' if mora_count != 1 else ''} on file. See the full list "
            f"on this page or the moratorium tracker for nationwide data."))
    else:
        faq_pairs.append((
            f"Are there data center moratoriums in {state}?",
            f"No documented moratoriums or bans are currently on file for "
            f"{state}. Communities can still negotiate community benefit "
            f"agreements — see the toolkit for model language."))
    if rate_c:
        faq_pairs.append((
            f"How much does electricity cost in {state}?",
            f"The average residential rate in {state} is {rate_c:.1f}¢/kWh. "
            f"Large data center loads can affect rates through capacity market "
            f"charges and transmission upgrades — see the electric bill "
            f"explainer for the mechanism."))

    _state_feed_link = (
        f'<link rel="alternate" type="application/rss+xml" '
        f'title="{esc(state)} data center updates — AI GridWatch" '
        f'href="{SITE_URL}/feeds/{slugify(state)}.xml">')

    return page(
        _state_title(state, moras),
        _state_lead_sentence(state, moras, dc_count, twh, plain=True)
        + " Projects, permits, officials and 2026 candidates, all sourced.",
        body, f"{SITE_URL}/states/{slugify(state)}", depth=1,
        modified=BUILD_DATE,
        og_image=_og_image(f"state-{slugify(state)}"),
        og_extra=_state_feed_link,
        jsonld=[
            _breadcrumb(("Home", SITE_URL), ("States", f"{SITE_URL}/states/"),
                        (state, f"{SITE_URL}/states/{slugify(state)}")),
            _speakable_schema(
                f"{SITE_URL}/states/{slugify(state)}",
                ["header .lede", ".stats .stat b", ".stats .stat span"]),
            _faq_schema(faq_pairs),
            _dataset_schema(
                f"{state} data center profile",
                f"Tracked data center facilities, electricity consumption, "
                f"moratoriums, and grid profile for {state}.",
                f"{SITE_URL}/states/{slugify(state)}",
                [("application/rss+xml",
                  f"{SITE_URL}/feeds/{slugify(state)}.xml")],
                keywords=["data centers", state, "electricity",
                           "moratorium", "community impact"],
            ),
        ])


_ABBREV_TO_FULL = {v: k for k, v in _ABBREV.items()}


def _hero_art_svg():
    return '''<svg class="hero-art" viewBox="0 0 420 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Illustration: a data center campus connected to a transmission tower by high-voltage lines">
  <defs>
    <linearGradient id="hg-sky" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="#1a2a48"/><stop offset="1" stop-color="#0b1220"/>
    </linearGradient>
    <linearGradient id="hg-teal" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="#2dd4bf" stop-opacity=".9"/>
      <stop offset="1" stop-color="#2dd4bf" stop-opacity=".2"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="420" height="300" rx="18" fill="url(#hg-sky)"/>
  <circle cx="330" cy="60" r="28" fill="#2dd4bf" opacity=".08"/>
  <circle cx="330" cy="60" r="16" fill="#2dd4bf" opacity=".14"/>
  <g stroke="#22304a" stroke-width="1" fill="none">
    <line x1="0" y1="240" x2="420" y2="240"/>
    <line x1="0" y1="260" x2="420" y2="260" opacity=".6"/>
  </g>
  <g stroke="#2dd4bf" stroke-width="1.5" fill="none" opacity=".55">
    <path d="M 78,120 Q 200,150 322,110"/>
    <path d="M 78,140 Q 200,170 322,130"/>
  </g>
  <g transform="translate(40,90)">
    <path d="M 38,0 L 4,150 M 38,0 L 72,150 M 12,110 L 64,110 M 20,70 L 56,70 M 26,40 L 50,40"
          stroke="#93a1b5" stroke-width="1.6" fill="none"/>
    <rect x="30" y="-8" width="16" height="10" fill="#93a1b5"/>
  </g>
  <g transform="translate(250,150)">
    <rect x="0" y="0" width="140" height="90" rx="6" fill="#121c30" stroke="#22304a" stroke-width="1.5"/>
    <rect x="0" y="0" width="140" height="14" fill="#22304a"/>
    <circle cx="8" cy="7" r="2" fill="#2dd4bf"/>
    <circle cx="16" cy="7" r="2" fill="#fbbf24" opacity=".8"/>
    <g fill="#2dd4bf">
      <rect x="10" y="22" width="120" height="6" opacity=".65"/>
      <rect x="10" y="34" width="90" height="6" opacity=".45"/>
      <rect x="10" y="46" width="120" height="6" opacity=".65"/>
      <rect x="10" y="58" width="70" height="6" opacity=".35"/>
      <rect x="10" y="70" width="120" height="6" opacity=".55"/>
    </g>
    <rect x="150" y="20" width="30" height="70" rx="3" fill="#121c30" stroke="#22304a"/>
    <rect x="154" y="26" width="22" height="6" fill="#93a1b5" opacity=".6"/>
    <rect x="154" y="36" width="22" height="6" fill="#93a1b5" opacity=".6"/>
    <rect x="154" y="46" width="22" height="6" fill="#93a1b5" opacity=".6"/>
  </g>
  <g class="glow">
    <circle cx="140" cy="118" r="3" fill="#2dd4bf"/>
    <circle cx="200" cy="128" r="3" fill="#2dd4bf"/>
    <circle cx="260" cy="122" r="3" fill="#2dd4bf"/>
  </g>
  <g fill="#93a1b5" font-family="system-ui,-apple-system,sans-serif" font-size="10" font-weight="600">
    <text x="40" y="260">345 kV transmission</text>
    <text x="250" y="260">Hyperscale campus</text>
  </g>
</svg>'''


def _ico_doc():
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>'
            '<path d="M14 3v5h5"/><path d="M9 14l2 2 4-4"/></svg>')


def _ico_flyer():
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 4h16v13H4z"/><path d="M4 21h16"/>'
            '<path d="M8 8h8"/><path d="M8 12h5"/></svg>')


def _ico_globe():
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="12" cy="12" r="9"/>'
            '<path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18"/></svg>')


def _grid_flow_svg():
    return '''<svg class="grid-flow-svg" viewBox="0 0 820 210" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Diagram: how a data center connects to the grid, from power plant through transmission and substation">
  <defs>
    <marker id="gf-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="#2dd4bf"/>
    </marker>
  </defs>
  <line x1="110" y1="105" x2="230" y2="105" stroke="#2dd4bf" stroke-width="2" marker-end="url(#gf-arrow)"/>
  <line x1="330" y1="105" x2="450" y2="105" stroke="#2dd4bf" stroke-width="2" marker-end="url(#gf-arrow)"/>
  <line x1="550" y1="105" x2="670" y2="105" stroke="#2dd4bf" stroke-width="2" marker-end="url(#gf-arrow)"/>
  <g transform="translate(20,55)">
    <rect x="0" y="20" width="90" height="60" rx="6" fill="#121c30" stroke="#22304a" stroke-width="1.5"/>
    <path d="M 15,20 Q 25,0 45,10 Q 65,-5 75,20" fill="none" stroke="#93a1b5" stroke-width="1.5"/>
    <rect x="10" y="45" width="20" height="30" fill="#22304a"/>
    <rect x="35" y="35" width="20" height="40" fill="#22304a"/>
    <rect x="60" y="50" width="20" height="25" fill="#22304a"/>
    <text x="45" y="105" text-anchor="middle">Generation</text>
    <text x="45" y="120" text-anchor="middle" class="small">Gas, wind, solar, nuclear</text>
  </g>
  <g transform="translate(240,45)">
    <path d="M 45,10 L 15,120 M 45,10 L 75,120 M 25,80 L 65,80 M 30,55 L 60,55" stroke="#93a1b5" stroke-width="1.5" fill="none"/>
    <rect x="38" y="4" width="14" height="8" fill="#93a1b5"/>
    <path d="M 8,55 Q 45,45 82,55" stroke="#2dd4bf" stroke-width="1.2" fill="none" opacity=".7"/>
    <path d="M 8,80 Q 45,70 82,80" stroke="#2dd4bf" stroke-width="1.2" fill="none" opacity=".7"/>
    <text x="45" y="140" text-anchor="middle">Transmission</text>
    <text x="45" y="155" text-anchor="middle" class="small">115&#8211;765 kV, long distance</text>
  </g>
  <g transform="translate(460,55)">
    <rect x="0" y="20" width="90" height="60" rx="6" fill="#121c30" stroke="#22304a" stroke-width="1.5"/>
    <circle cx="25" cy="50" r="10" fill="none" stroke="#93a1b5" stroke-width="1.5"/>
    <circle cx="45" cy="50" r="10" fill="none" stroke="#93a1b5" stroke-width="1.5"/>
    <circle cx="65" cy="50" r="10" fill="none" stroke="#93a1b5" stroke-width="1.5"/>
    <line x1="10" y1="72" x2="80" y2="72" stroke="#93a1b5" stroke-width="1.5"/>
    <text x="45" y="105" text-anchor="middle">Substation</text>
    <text x="45" y="120" text-anchor="middle" class="small">Step-down to 12&#8211;34 kV</text>
  </g>
  <g transform="translate(680,55)">
    <rect x="0" y="20" width="120" height="60" rx="6" fill="#121c30" stroke="#2dd4bf" stroke-width="1.5"/>
    <rect x="0" y="20" width="120" height="10" fill="#22304a"/>
    <g fill="#2dd4bf">
      <rect x="6" y="35" width="108" height="5" opacity=".6"/>
      <rect x="6" y="44" width="80" height="5" opacity=".45"/>
      <rect x="6" y="53" width="108" height="5" opacity=".6"/>
      <rect x="6" y="62" width="66" height="5" opacity=".35"/>
      <rect x="6" y="71" width="108" height="5" opacity=".55"/>
    </g>
    <text x="60" y="105" text-anchor="middle">Data center</text>
    <text x="60" y="120" text-anchor="middle" class="small">50&#8211;300+ MW continuous</text>
  </g>
</svg>'''


def _build_us_map_svg():
    paths = []
    for abbr, d in US_MAP_PATHS.items():
        full = _ABBREV_TO_FULL.get(abbr, abbr)
        slug = slugify(full)
        paths.append(
            f'<a href="/states/{slug}.html">'
            f'<path d="{d}" data-state="{esc(full)}" data-abbr="{abbr}"/>'
            f'</a>')
    labels = []
    for abbr, (x, y) in US_MAP_LABELS.items():
        labels.append(f'<text x="{x}" y="{y}">{abbr}</text>')
    return (
        f'<svg class="us-map" viewBox="{US_MAP_VIEWBOX}" '
        f'xmlns="http://www.w3.org/2000/svg">\n'
        + "\n".join(paths) + "\n" + "\n".join(labels)
        + "\n</svg>"
    )


def build_states_index():
    links = "\n".join(
        f'<a href="/states/{slugify(s)}.html">{esc(s)}</a>'
        for s in sorted(STATE_GRID_PROFILES))
    us_map = _build_us_map_svg()
    body = f"""
<header>
  <div class="kicker">State briefings</div>
  <h1>Pick your state</h1>
  <p class="sub">Facilities, grid impact, water stress, and your public
  utility commission — one page per state. Click a state on the map or
  choose from the list below.</p>
</header>
<section>{us_map}</section>
<section><div class="statelist">{links}</div></section>
"""
    return page(
        "State data center briefings — AI GridWatch",
        "Data center impact briefings for all 50 states + DC: facilities, "
        "electricity, water stress, and regulator contacts.",
        body, f"{SITE_URL}/states/", depth=1,
        jsonld=_breadcrumb(("Home", SITE_URL), ("States", f"{SITE_URL}/states/")))


def _health_panel(r):
    facts = ""
    for f in r["facts"]:
        name, url = SOURCES[f["src"]]
        facts += (f'<li>{esc(f["text"])} '
                  f'<span class="src">— <a href="{esc(url)}">'
                  f'{esc(name.split(" — ")[0])}</a></span></li>')
    return f"""
<section>
  <div class="panel" style="background:{r['color']}">
    <h3>{r['icon']} {esc(r['title'])}</h3>
    <p>{esc(r['summary'])}</p>
  </div>
  <ul>{facts}</ul>
  <div class="ask"><strong>What to demand:</strong> {esc(r['ask'])}</div>
</section>"""


def build_health():
    # Grouped so "Higher bills" (economic) and "Climate" (environmental) are
    # not presented as health risks — see HEALTH_RISK_GROUPS.
    groups = ""
    for gkey, glabel, gblurb in HEALTH_RISK_GROUPS:
        members = [r for r in HEALTH_RISKS if r.get("group") == gkey]
        if not members:
            continue
        groups += f"""
<h2 style="margin-top:36px">{esc(glabel)}</h2>
<p class="muted" style="margin:-4px 0 6px">{esc(gblurb)}</p>
{"".join(_health_panel(r) for r in members)}"""
    body = f"""
<header>
  <div class="kicker">Community briefing</div>
  <h1>Health &amp; community impacts of data centers</h1>
  <p class="sub">Six ways a facility affects the people who live near one —
  from the documented health risks to higher bills and the environment. Every
  claim sourced, every impact paired with the permit condition that addresses
  it. Format inspired by the
  <a href="{esc(SOURCES['ehp_health'][1])}">Environmental Health Project's
  community infographic</a>.</p>
  <p><a class="btn ghost" href="start-here.html">Open the full toolkit</a></p>
  {_dl_grid(_download_card(
      "assets/gridwatch_health_risks.pdf",
      "Health & community impacts — infographic", "pdf",
      "Print-ready briefing · one page per impact · sourced",
      size_from="assets/gridwatch_health_risks.pdf"))}
</header>
{groups}
"""
    return page(
        "Data center health risks: air, noise, water & bills",
        "Air, noise, light, water, bills, and climate: the documented health "
        "and community impacts of data centers, with sources and the permit "
        "conditions that address them.",
        body, f"{SITE_URL}/health-risks",
        og_image=_og_image("health-risks"),
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Health & community impacts", f"{SITE_URL}/health-risks")),
            _speakable_schema(f"{SITE_URL}/health-risks",
                              ["header .sub", ".card h3", ".card p"]),
            # Questions map 1:1 to the six panels; answers are the panel
            # summaries verbatim, so the rich result never diverges from the
            # sourced content on the page.
            _faq_schema([
                (_HEALTH_FAQ_Q.get(r["title"], f"{r['title']}: how do data "
                                    f"centers affect it?"), r["summary"])
                for r in HEALTH_RISKS
            ]),
        ])


# Question phrasing for the health-risks FAQ rich result, keyed to the
# HEALTH_RISKS panel titles. Missing titles fall back to a generic phrasing.
_HEALTH_FAQ_Q = {
    "Air pollution": "Do data centers cause air pollution?",
    "Noise pollution": "Are data centers noisy?",
    "Light pollution": "Do data centers cause light pollution?",
    "Higher bills": "Do data centers raise electricity bills?",
    "Water consumption": "How do data centers affect local water supplies?",
    "Climate & reliability": "How do data centers affect climate and grid reliability?",
}


def _md_to_html(text):
    """Convert markdown body to HTML, stripping Streamlit LaTeX escapes."""
    text = text.replace("\\$", "$")
    md = markdown.Markdown(extensions=["tables"])
    return md.convert(text)


def _md_sections(text, open_first=True):
    """Render long-form markdown as jump-nav + per-H2 collapsible sections.

    A 45 KB single-column playbook is unreadable on a phone: the reader has no
    map and no way to skip. Splitting at the H2s gives both. Closed <details>
    are invisible to Ctrl-F, so the nav carries an explicit "expand all".
    """
    doc = _md_to_html(text)
    parts = re.split(r'<h2[^>]*>(.*?)</h2>', doc, flags=re.S)
    if len(parts) < 3:
        return doc
    pairs = [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
    return parts[0] + _sections_shell(pairs, open_first=open_first)


def _html_sections(markup, open_first=True):
    """Same treatment for pages already written as flat <section><h2>… blocks.

    Only handles non-nested <section> elements — every page using this writes
    them flat. A block with no <h2> is passed through untouched.
    """
    blocks = re.findall(r'<section[^>]*>(.*?)</section>', markup, flags=re.S)
    pairs, loose = [], []
    for blk in blocks:
        m = re.search(r'<h2[^>]*>(.*?)</h2>', blk, flags=re.S)
        if m:
            pairs.append((m.group(1), blk[:m.start()] + blk[m.end():]))
        else:
            loose.append(f"<section>{blk}</section>")
    if not pairs:
        return markup
    return "".join(loose) + _sections_shell(pairs, open_first=open_first)


def _html_sections_grouped(groups, open_first=True):
    """(group label, flat <section> markup) pairs -> grouped collapsible stack.

    Same parsing contract as _html_sections — non-nested <section> blocks,
    an <h2> per block — but each block remembers which group it came from.
    A group whose markup is empty simply contributes nothing, so callers can
    pass every group unconditionally.
    """
    pairs, loose = [], []
    for label, markup in groups:
        for blk in re.findall(r'<section[^>]*>(.*?)</section>',
                              markup or "", flags=re.S):
            m = re.search(r'<h2[^>]*>(.*?)</h2>', blk, flags=re.S)
            if m:
                pairs.append((m.group(1), blk[:m.start()] + blk[m.end():],
                              label))
            else:
                loose.append(f"<section>{blk}</section>")
    if not pairs:
        return "".join(loose)
    return "".join(loose) + _sections_shell(pairs, open_first=open_first)


def _sections_shell(pairs, open_first=True):
    """Render (heading, body[, group]) tuples as jump-nav + numbered
    collapsible sections.

    When any tuple carries a group label, the jump nav is split under
    uppercase group headers and a matching divider precedes each group's
    first section in the page body. Numbering stays continuous across groups
    (the nav uses <ol start=…> so the visible numbers keep matching the
    badges) — a reader saying "section 9" on the phone to a neighbour must
    land in the same place regardless of which group it sits in.
    """
    norm = [(p[0], p[1], p[2] if len(p) > 2 else None) for p in pairs]
    grouped = any(g for _, _, g in norm)
    secs, seen = [], {}
    nav_parts, ol_items, ol_start = [], [], 1
    prev_grp = object()   # sentinel: a leading None group still "changes"

    def _flush_ol():
        if ol_items:
            start = f' start="{ol_start}"' if ol_start != 1 else ""
            nav_parts.append(f'<ol{start}>' + "".join(ol_items) + '</ol>')
            ol_items.clear()

    for n, (raw_title, body, grp) in enumerate(norm, 1):
        title = re.sub(r'<[^>]+>', '', raw_title).strip()
        # Drop any hand-written "3. " prefix — the badge supplies the number.
        title = re.sub(r'^\d+[.)]\s+', '', title)
        # Slug from the *unescaped* text — otherwise "&amp;" lands in the id.
        sid = "s-" + re.sub(r'[^a-z0-9]+', '-',
                            html.unescape(title).lower()).strip('-')
        # Two sections can legitimately share a heading (a state page carries
        # one per governing body, and a county can appear twice). A repeated
        # id would send every deep link to the first one, so suffix it.
        seen[sid] = seen.get(sid, 0) + 1
        if seen[sid] > 1:
            sid = f"{sid}-{seen[sid]}"
        if grouped and grp != prev_grp:
            _flush_ol()
            ol_start = n
            if grp:
                label = esc(str(grp))
                nav_parts.append(f'<div class="pnav-grp">{label}</div>')
                secs.append(f'<div class="secgrp">{label}</div>')
            prev_grp = grp
        is_open = " open" if (open_first and n == 1) else ""
        secs.append(
            f'<details class="more sect" id="{sid}"{is_open}>'
            f'<summary><span class="secno">{n}</span>{title}</summary>'
            f'{body}</details>')
        ol_items.append(f'<li><a href="#{sid}">{title}</a></li>')
    _flush_ol()
    toc = ('<nav class="pagenav" aria-label="On this page">'
           '<div class="pagenav-hd">On this page'
           '<button type="button" class="expandall" '
           'onclick="gwExpandAll(this)">Expand all</button></div>'
           + "".join(nav_parts) + '</nav>')
    # Closed <details> are invisible to Ctrl-F and to print, hence "expand all".
    # gwOpenHash also runs on load so an inbound #s-… deep link still lands.
    script = ("<script>function gwExpandAll(b){var d=document"
              ".querySelectorAll('details.sect'),o=b.dataset.open!=='1';"
              "d.forEach(function(x){x.open=o});b.dataset.open=o?'1':'0';"
              "b.textContent=o?'Collapse all':'Expand all';}"
              "function gwOpenHash(){var h=location.hash&&document"
              ".querySelector(location.hash);if(h&&h.tagName==='DETAILS')"
              "{h.open=true;h.scrollIntoView();}}"
              "addEventListener('hashchange',gwOpenHash);gwOpenHash();</script>")
    return toc + "".join(secs) + script


def _sorted_posts():
    return sorted(BLOG_STORIES, key=lambda s: s["date"], reverse=True)


# Build a (state name, abbrev) list from STATE_PUCS_DF so we can auto-detect
# which posts mention which states. Two-letter abbrevs are matched only as
# whole tokens preceded by a comma/space (e.g. "Ashburn, VA") to avoid the
# classic "OR/IN/OK" false positives inside prose.
_STATE_LIST = [(r["state"], r["abbrev"]) for _, r in STATE_PUCS_DF.iterrows()]

import re as _re
_ABBREV_TOKEN = {
    abbrev: _re.compile(rf"(?:,\s*|\bstate\s+of\s+){_re.escape(abbrev)}\b"
                        rf"|\b{_re.escape(abbrev)}(?=\s+(?:H\.?B\.?|S\.?B\.?|PUC|PSC))")
    for _, abbrev in _STATE_LIST
}

def _post_states(story):
    """Return sorted list of state names mentioned in a post's title/summary/body/tags."""
    cached = story.get("_states")
    if cached is not None:
        return cached
    haystack = " ".join([
        story.get("title", ""),
        story.get("summary", ""),
        story.get("body", ""),
        " ".join(story.get("tags", [])),
    ])
    hits = set()
    # Strip out well-known non-state uses of state names before matching.
    cleaned = haystack
    for bad in ("Washington Post", "Washington, D.C.", "Washington DC",
                "Washington, DC", "New Yorker", "New York Times",
                "Georgia Tech"):
        cleaned = cleaned.replace(bad, " ")
    for name, abbrev in _STATE_LIST:
        if _re.search(rf"\b{_re.escape(name)}\b", cleaned, _re.IGNORECASE):
            hits.add(name)
            continue
        # Fall back to abbrev only in tight postal-style contexts
        if _ABBREV_TOKEN[abbrev].search(haystack):
            hits.add(name)
    story["_states"] = sorted(hits)
    return story["_states"]


def _posts_for_state(state_name, limit=None):
    matches = [s for s in _sorted_posts() if state_name in _post_states(s)]
    return matches[:limit] if limit else matches


# Populated during main(); state pages read these to render their per-state
# news + video sections without re-fetching.
_NEWS_ITEMS = []
_VIDEO_ITEMS = []

def _news_for_state(state_name, limit=6):
    """A state page has room for ~6 headlines. Newest first, with the source
    tier only as a tiebreak: this slot answers "what happened in my state this
    week", and sorting by tier instead would fill it with national coverage
    that merely mentions the state, crowding out the county-paper reporting
    that is the whole point of the slot. Press-release republishes and
    advocacy posts are dropped outright — a state page carrying a press
    release under a finance-portal byline is worse than one headline short."""
    hits = [it for it in _NEWS_ITEMS
            if state_name in it.get("states", [])
            and _source_tier(it) not in NEWS_DEMOTED_TIERS]
    hits.sort(key=lambda it: (it.get("published_iso") or "",
                              NEWS_TIER_WEIGHTS[_source_tier(it)]), reverse=True)
    return hits[:limit]

def _videos_for_state(state_name, limit=4):
    return [it for it in _VIDEO_ITEMS
            if state_name in it.get("states", [])][:limit]


# ── Live news headlines (fetched at build time) ─────────────────────────── #
# One broad Google News query, bucketed into states using the same detection
# logic as blog posts. Cached to data/news_cache.json so builds work offline
# and don't hammer Google News on every rebuild. Set NEWS_REFRESH=1 to force.

NEWS_CACHE_PATH = pathlib.Path(__file__).parent / "data" / "news_cache.json"
NEWS_CACHE_TTL_HOURS = 6


def _news_frozen():
    """True when the build must not touch the network for news/video.

    The drift check (scripts/check_site_fresh.py) rebuilds and treats any
    change to web/ as a registry/output mismatch. That only works if the
    build is deterministic — and it isn't, because news and YouTube are
    fetched at build time, so a rebuild after the 6h TTL lapses rewrites
    ~35 files no matter what the data says. NEWS_FREEZE=1 pins both to the
    committed cache regardless of age, leaving registry changes as the only
    thing that can move the output.
    """
    return os.environ.get("NEWS_FREEZE") == "1"

# Durable archive of the same feed, grouped by locality — see
# _persist_story_candidates / build_story_tracker below. Unlike
# NEWS_CACHE_PATH (overwritten each fetch), entries here accumulate: a story
# keeps its first_seen date across every build that re-fetches it.
STORY_CANDIDATES_PATH = pathlib.Path(__file__).parent / "data" / "story_candidates.json"

def _news_states_for(item):
    haystack = " ".join([item.get("title", ""), item.get("source", "")])
    # Strip common non-state uses before matching abbrev/name.
    cleaned = haystack
    for bad in ("Washington Post", "Washington, D.C.", "Washington DC",
                "Washington, DC", "New Yorker", "New York Times",
                "Georgia Tech"):
        cleaned = cleaned.replace(bad, " ")
    hits = set()
    for name, abbrev in _STATE_LIST:
        if _re.search(rf"\b{_re.escape(name)}\b", cleaned, _re.IGNORECASE):
            hits.add(name)
            continue
        if _ABBREV_TOKEN[abbrev].search(haystack):
            hits.add(name)
    return sorted(hits)


def _fetch_google_news_rss(query, limit=60):
    """Fetch and parse one Google News RSS query. Returns a list of item dicts
    (title/source/link/published/published_iso/age_days) or [] on failure. No
    streamlit dependency, no ranking, no theme/state tagging — pure I/O."""
    import urllib.parse as _up
    import urllib.request as _ur
    import xml.etree.ElementTree as _ET
    import datetime as _dt
    from email.utils import parsedate_to_datetime
    from src.constants import GOOGLE_NEWS_RSS
    try:
        url = GOOGLE_NEWS_RSS.format(q=_up.quote(query))
        req = _ur.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with _ur.urlopen(req, timeout=20) as resp:
            data = resp.read()
        root = _ET.fromstring(data)
    except Exception as e:                                        # noqa: BLE001
        print(f"  [news] fetch failed for query {query!r}: {e}")
        return []
    now = _dt.datetime.now(_dt.timezone.utc)
    out = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        src_el = it.find("source")
        source = src_el.text.strip() if src_el is not None and src_el.text else ""
        if source and title.endswith(f" - {source}"):
            title = title[: -(len(source) + 3)]
        pub_raw = (it.findtext("pubDate") or "").strip()
        pub_iso = ""
        age_days = None
        if pub_raw:
            try:
                parsed = parsedate_to_datetime(pub_raw)
                pub_iso = parsed.isoformat()
                age_days = (now - parsed).days
            except Exception:                                     # noqa: BLE001
                pub_iso = ""
                age_days = None
        out.append({
            "title": title,
            "source": source,
            "link": (it.findtext("link") or "").strip(),
            "published": pub_raw,
            "published_iso": pub_iso,
            "age_days": age_days,
        })
        if len(out) >= limit:
            break
    return out


def _fetch_news_live(limit=100):
    """Community-impact feed used by state pages and the flat feed: the
    resident-impact query pooled with the bans/lawsuits/legislation query and
    the per-state hot-state queries, deduped by link (Google News article
    links are deterministic per article, so cross-query dupes collapse).
    Items from a per-state query are force-tagged with that state — those
    headlines often name only the town ("Millville Bans Data Centers"), which
    _news_states_for can't place. Returns a list of items (each tagged with
    `states`) or None on total failure."""
    from src.constants import (
        STORY_QUERY, STORY_QUERY_ACTIONS, STORY_STATE_QUERIES,
        STORY_LOCALITY_QUERIES,
    )
    seen, out = set(), []
    abbr2name = _abbr_to_state()

    def _add(query, label, force_state=None, gate=None, force_locality=None):
        items = _fetch_google_news_rss(query, limit=limit)
        fresh = dropped = 0
        for it in items:
            link = it.get("link")
            if not link or link in seen:
                continue
            if gate and not gate.search(it.get("title", "")):
                # Hometown paper, wire story — not this town's news. Left
                # out of `seen` so a broad query can still tag it normally.
                dropped += 1
                continue
            seen.add(link)
            it["states"] = _news_states_for(it)
            if force_state and force_state not in it["states"]:
                it["states"] = sorted(it["states"] + [force_state])
            if force_locality:
                # Read by _persist_story_candidates ahead of the gazetteer.
                it["locality_hint"] = list(force_locality)
            out.append(it)
            fresh += 1
        gated = f", {dropped} failed gate" if gate else ""
        print(f"  [news] {label}: {len(items)} items, {fresh} new{gated}")

    _add(STORY_QUERY, "impact query")
    _add(STORY_QUERY_ACTIONS, "actions query")
    for state, query in STORY_STATE_QUERIES.items():
        _add(query, f"state query {state!r}", force_state=state)
    for (loc, abbr), spec in STORY_LOCALITY_QUERIES.items():
        _add(spec["query"], f"locality query {loc}, {abbr}",
             force_state=abbr2name.get(abbr),
             gate=_re.compile(spec["gate"], _re.IGNORECASE),
             force_locality=(loc, abbr))
    return out or None


def _story_angle_build(title):
    """Build-time port of src.services.news._story_angle (no streamlit dep)."""
    t = (title or "").lower()
    for keys, emoji, blurb in STORY_ANGLES:
        if any(k in t for k in keys):
            return emoji, blurb
    return "⚠️", "A community is pushing back on a nearby data center."


def _source_tier(item):
    """Tier key for a feed item, from whichever field carries the outlet name
    (`source` in the news feed, `outlet` in the story archive)."""
    return news_source_tier(item.get("source") or item.get("outlet") or "")


def _source_badge_html(outlet):
    """Badge naming the outlet's tier. Two things get a label: press we can
    place (wire/national/nonprofit/trade/local/official), and the two tiers
    that aren't reporting at all — a press-release wire and an advocacy or
    campaign site. An unrated masthead gets nothing rather than a scarlet
    letter: most of the feed is unrated, and that means "we couldn't place
    it", not "don't trust it"."""
    tier = news_source_tier(outlet)
    if tier not in NEWS_REPUTABLE_TIERS and tier not in NEWS_DEMOTED_TIERS:
        return ""
    label = NEWS_TIER_LABELS[tier]
    hint = ("not a newsroom — kept out of the ranked block"
            if tier in NEWS_DEMOTED_TIERS
            else "weighted up in the ranked block")
    return (f'<span class="src-badge src-{tier}" title="{esc(label)} — '
            f'{hint}">{esc(label)}</span>')


def _rank_stories_build(items, top_n=5):
    """Build-time port of src.services.news.rank_stories. Score = recency +
    summed weights of high-stakes keywords in the title + a source-tier
    weight, so a wire or mainstream report outranks an equally-worded item
    from an unrated masthead. Press-release wires and syndication hosts
    (`aggregator`) are dropped outright — the ranked block is what a resident
    reads first, and a republished press release is the operator's own words
    wearing a newsroom's name. Returns new dicts annotated with
    score/tier/angle_emoji/angle_blurb, most-important first."""
    scored = []
    for it in items or []:
        tier = _source_tier(it)
        if tier in NEWS_DEMOTED_TIERS:
            continue
        title = it.get("title") or ""
        t = title.lower()
        weight = sum(w for kw, w in STORY_IMPACT_WEIGHTS.items() if kw in t)
        age = it.get("age_days")
        recency = 3.0 if age is None else max(0.0, 3.0 - 0.4 * age)
        emoji, blurb = _story_angle_build(title)
        scored.append({**it,
                       "score": round(weight + recency
                                      + NEWS_TIER_WEIGHTS[tier], 2),
                       "tier": tier, "tier_label": NEWS_TIER_LABELS[tier],
                       "angle_emoji": emoji, "angle_blurb": blurb})
    scored.sort(key=lambda s: s["score"], reverse=True)
    return scored[:top_n]


def _fetch_themes_live(limit_per_theme=20):
    """One RSS pull per NEWS_THEMES entry. Returns dict of theme→items (each
    tagged with `states`). Missing themes get an empty list, never omitted."""
    out = {}
    for theme, query in NEWS_THEMES.items():
        items = _fetch_google_news_rss(query, limit=limit_per_theme)
        for it in items:
            it["states"] = _news_states_for(it)
            it["theme"] = theme
        out[theme] = items
        print(f"  [news] theme {theme!r}: {len(items)} items")
    return out


def _rank_top_stories_from_themes(themes, max_age_days=7, top_n=5):
    """Pool every theme's items, dedupe by link, gate to the last week, rank.
    Uses the theme pulls (already fetched) instead of a separate STORY_QUERY
    call — one fewer HTTP round-trip per build."""
    seen, pooled = set(), []
    for items in themes.values():
        for it in items:
            link = it.get("link", "")
            if not link or link in seen:
                continue
            age = it.get("age_days")
            if age is not None and age > max_age_days:
                continue
            seen.add(link)
            pooled.append(it)
    return _rank_stories_build(pooled, top_n=top_n)


# Video sources are classified by `news_source_tier()` like every other
# headline — there is no separate video allowlist. There used to be one
# (`YOUTUBE_QUALITY_SOURCES`), and it was dead code that never ran: Google News
# reports the source of every `site:youtube.com` result as the literal string
# "YouTube", never the channel, so an outlet allowlist over that field would
# have matched nothing and dropped the whole feed. The tier check in
# _fetch_youtube_live is kept as a guard in case Google ever reports a real
# publisher; the curated channel feeds below are how a named publisher
# actually reaches this page.

# Google News search query dedicated to YouTube-hosted videos.
YOUTUBE_QUERY = ('("data center" OR "data centers" OR datacenter) '
                 '(community OR moratorium OR ratepayer OR noise OR water '
                 'OR grid OR electricity OR lawsuit OR zoning) '
                 'when:6w site:youtube.com')

# Data-center title terms shared by the Google News video search re-filter
# and the curated channel feeds below.
VIDEO_DC_TERMS = ("data center", "datacenter", "data centre", "hyperscale")

# Channels beyond the newsroom allowlist, polled directly via YouTube's
# per-channel RSS (no API key). Curated by hand: creators, advocacy groups,
# and investigative outfits that cover data-center fights but rarely surface
# through the Google News search above. Because membership is curated, a
# data-center-titled upload from one of these is on-topic by construction —
# only the data-center term filter applies here, not the impact-term/junk
# heuristics the open search needs. Channel IDs verified 2026-08-13 against
# each channel's canonical feed link.
VIDEO_CHANNELS = [
    ("More Perfect Union", "UCehBVAPy-bxmnbNARF-_tvA"),
    ("Food & Water Watch", "UCwLpzY6cUOEZAOwmIAez26A"),
    ("Climate Town", "UCuVLG9pThvBABcYCm7pkNkA"),
    ("Gamers Nexus", "UChIs72whgZI9w6d6FhwGGHA"),
    ("Practical Engineering", "UCMOqf8ab-42UUQIdVoKwjlQ"),
    ("Adam Something", "UCcvfHa-GHSOHFAjU0-Ie57A"),
]


def _fetch_channel_videos():
    """Poll each curated channel's YouTube RSS feed (last ~15 uploads) for
    data-center-titled videos. Unlike the Google News redirect links, these
    entries carry a real video id, so their cards get thumbnails."""
    import urllib.request as _ur
    import xml.etree.ElementTree as _ET
    ATOM = "{http://www.w3.org/2005/Atom}"
    YT = "{http://www.youtube.com/xml/schemas/2015}"
    out = []
    for name, channel_id in VIDEO_CHANNELS:
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        try:
            req = _ur.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with _ur.urlopen(req, timeout=20) as resp:
                root = _ET.fromstring(resp.read())
        except Exception as e:                                    # noqa: BLE001
            print(f"  [youtube] channel feed failed ({name}): {e}")
            continue
        for entry in root.iter(f"{ATOM}entry"):
            title = (entry.findtext(f"{ATOM}title") or "").strip()
            if not any(t in title.lower() for t in VIDEO_DC_TERMS):
                continue
            vid = (entry.findtext(f"{YT}videoId") or "").strip()
            if not vid:
                continue
            item = {
                "title": title,
                "source": name,
                "link": f"https://www.youtube.com/watch?v={vid}",
                "video_id": vid,
                "published_iso": (entry.findtext(f"{ATOM}published") or "").strip(),
                "category": "independent",
            }
            item["states"] = _news_states_for(item)
            out.append(item)
    return out


def _video_category(v):
    """'news' or 'independent'. A stored category (channel-feed items carry
    one) wins; everything else came through the Google News video search —
    mostly TV-station and outlet uploads — and Google reports its source as
    just "YouTube", so the pipeline itself is the only reliable classifier:
    no stored category means the news search found it. This is also why the
    video sections can't be split by `news_source_tier()` the way headlines
    are: on this feed there is no publisher name to classify."""
    return v.get("category") or "news"


def _extract_youtube_id(url):
    import urllib.parse as _up
    try:
        u = _up.urlparse(url)
        host = (u.netloc or "").lower()
        if "youtube.com" in host:
            qs = _up.parse_qs(u.query)
            if "v" in qs and qs["v"]:
                return qs["v"][0]
            # /shorts/<id> and /embed/<id>
            parts = [p for p in u.path.split("/") if p]
            if len(parts) >= 2 and parts[0] in ("shorts", "embed", "v"):
                return parts[1]
        if "youtu.be" in host:
            parts = [p for p in u.path.split("/") if p]
            if parts:
                return parts[0]
    except Exception:                                             # noqa: BLE001
        pass
    return ""


def _fetch_youtube_live(limit=40):
    """Query Google News RSS for YouTube-hosted videos on data-center topics.
    Google News wraps YouTube links in an opaque redirect; the browser follows
    it to the underlying watch page. We keep the redirect URL and skip
    thumbnails (no video id extractable without decoding the redirect)."""
    import urllib.parse as _up
    import urllib.request as _ur
    import xml.etree.ElementTree as _ET
    from src.constants import GOOGLE_NEWS_RSS
    try:
        url = GOOGLE_NEWS_RSS.format(q=_up.quote(YOUTUBE_QUERY))
        req = _ur.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with _ur.urlopen(req, timeout=20) as resp:
            data = resp.read()
        root = _ET.fromstring(data)
    except Exception as e:                                        # noqa: BLE001
        print(f"  [youtube] fetch failed: {e}")
        return []
    from email.utils import parsedate_to_datetime
    # Google News OR-matches loosely, so re-filter titles ourselves:
    # require BOTH a data-center term and at least one impact/community term.
    IMPACT_TERMS = (
        "community", "residents", "neighbor", "neighbour", "noise",
        "water", "cooling", "moratorium", "ban", "ratepayer", "bill",
        "grid", "electricity", "power", "utility", "lawsuit", "sue",
        "zoning", "rezoning", "permit", "protest", "opposition",
        "environmental", "pollution", "health", "town", "county",
    )
    JUNK = ("shocked", "shock you", "shocking", "you won't believe",
            "must watch", "insane", "gone wrong", "bitcoin", "coldcard",
            "kevin o'leary", "kevin oleary")
    out = []
    seen_titles = set()
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        # Google News appends " - YouTube" to the title
        if title.endswith(" - YouTube"):
            title = title[: -len(" - YouTube")]
        src_el = it.find("source")
        source = src_el.text.strip() if src_el is not None and src_el.text else "YouTube"
        if source and title.endswith(f" - {source}"):
            title = title[: -(len(source) + 3)]
        # Guard, not a filter: today `source` is always "YouTube" (unrated),
        # so nothing is dropped here. If Google ever names the publisher, a
        # press-release wire or a campaign channel is excluded on sight, the
        # same way it is in the headline feed.
        if news_source_tier(source) in NEWS_DEMOTED_TIERS:
            continue
        tl = title.lower()
        if any(j in tl for j in JUNK):
            continue
        if not any(t in tl for t in VIDEO_DC_TERMS):
            continue
        if not any(t in tl for t in IMPACT_TERMS):
            continue
        link = (it.findtext("link") or "").strip()
        if not link:
            continue
        # Dedupe by normalized title
        key = tl.strip()
        if key in seen_titles:
            continue
        seen_titles.add(key)
        pub_raw = (it.findtext("pubDate") or "").strip()
        pub_iso = ""
        if pub_raw:
            try:
                pub_iso = parsedate_to_datetime(pub_raw).isoformat()
            except Exception:                                     # noqa: BLE001
                pub_iso = ""
        item = {
            "title": title,
            "source": source,
            "link": link,
            "video_id": "",  # unavailable — Google News wraps the URL
            "published_iso": pub_iso,
        }
        item["states"] = _news_states_for(item)
        out.append(item)
        if len(out) >= limit:
            break
    out.sort(key=lambda x: x.get("published_iso", ""), reverse=True)
    return out


YOUTUBE_CACHE_PATH = pathlib.Path(__file__).parent / "data" / "youtube_cache.json"

def _load_youtube():
    import datetime as _dt
    cache = None
    if YOUTUBE_CACHE_PATH.exists():
        try:
            cache = json.loads(YOUTUBE_CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:                                         # noqa: BLE001
            cache = None
    force = os.environ.get("NEWS_REFRESH") == "1"
    if cache and _news_frozen():
        return cache["items"], cache["fetched_at"]
    fresh = False
    if cache and not force:
        try:
            fetched = _dt.datetime.fromisoformat(cache["fetched_at"])
            age_h = (_dt.datetime.now(_dt.timezone.utc) - fetched).total_seconds() / 3600
            fresh = age_h < NEWS_CACHE_TTL_HOURS
        except Exception:                                         # noqa: BLE001
            fresh = False
    if fresh:
        return cache["items"], cache["fetched_at"]
    live = _fetch_youtube_live()
    # Pool in the curated channel feeds. Dedupe by link is enough: Google News
    # items carry opaque redirect URLs, channel items canonical watch URLs, so
    # cross-source overlap is invisible anyway — the archive merge downstream
    # is what keeps one record per link over time.
    channel_vids = _fetch_channel_videos()
    seen_links = {v["link"] for v in live}
    live += [v for v in channel_vids if v["link"] not in seen_links]
    live.sort(key=lambda x: x.get("published_iso", ""), reverse=True)
    if channel_vids:
        print(f"  [youtube] {len(channel_vids)} from curated channels")
    if not live:
        if cache:
            return cache["items"], cache["fetched_at"]
        return [], _dt.datetime.now(_dt.timezone.utc).isoformat()
    fetched_at = _dt.datetime.now(_dt.timezone.utc).isoformat()
    YOUTUBE_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    YOUTUBE_CACHE_PATH.write_text(
        json.dumps({"fetched_at": fetched_at, "items": live}, indent=2),
        encoding="utf-8")
    print(f"  [youtube] fetched {len(live)} videos")
    return live, fetched_at


VIDEO_ARCHIVE_PATH = pathlib.Path(__file__).parent / "data" / "video_candidates.json"


def _persist_video_candidates(videos, today):
    """Accumulate fetched videos into a durable archive, same running-history
    pattern as _persist_story_candidates. Google News RSS returns only a recent
    slice, so a single fetch can't reach six weeks back — but merging every
    daily fetch, keyed by link with first_seen kept, grows the pool to weeks of
    coverage over time. Returns the full archive (newest first), which is what
    the /videos page and the story tracker then read instead of the thin live
    slice. Enrichment (locality/state) is preserved: fresh records carry it and
    merge_stories keeps the older stored copy's tags."""
    payload = {"updated": today, "videos": []}
    if VIDEO_ARCHIVE_PATH.exists():
        try:
            payload = json.loads(VIDEO_ARCHIVE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"  [videos] {VIDEO_ARCHIVE_PATH} is not valid JSON ({e}); "
                  f"leaving it untouched this build.")
            return payload.get("videos", [])
    existing = payload.get("videos", [])

    fresh = []
    for v in videos or []:
        if not v.get("link"):
            continue
        rec = dict(v)
        rec.setdefault("first_seen",
                       story_tracker.date_from_iso(v.get("published_iso"), today))
        rec["last_seen"] = today
        fresh.append(rec)

    added = story_tracker.merge_stories(existing, fresh, today)
    # Newest first by published date, unknown dates last.
    existing.sort(key=lambda v: v.get("published_iso") or "", reverse=True)
    payload["updated"] = today
    payload["videos"] = existing
    VIDEO_ARCHIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    VIDEO_ARCHIVE_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [videos] {added} new · {len(existing)} total archived")
    return existing


def _enrich_video_geo(videos):
    """Give each video a best-effort locality + state via the same gazetteer the
    news archive uses. A video titled "Tucson residents fight Project Blue"
    names no state, so the title-only matcher left it untagged; the gazetteer
    catches "Tucson" and resolves it to AZ. Adds `locality` (name or None) and
    `state` (abbrev or None), and folds any newly found state into `states`
    (the name-list the /videos filter reads) so state filtering catches more.
    National explainers that name no place stay untagged — as they should."""
    gaz = story_tracker.build_gazetteer()
    abbrev_to_name = {ab: nm for nm, ab in _STATE_LIST}
    for v in videos:
        title = v.get("title", "")
        loc, st = story_tracker.guess_locality(title, gaz)
        if not st:
            st = story_tracker.guess_state(title)
        v["locality"] = loc
        v["state"] = st
        name = abbrev_to_name.get(st)
        if name:
            states = v.get("states") or []
            if name not in states:
                v["states"] = sorted(states + [name])
    return videos


def _load_news():
    """Return (items, themes, top_stories, fetched_at_iso). Uses cached JSON
    when fresh; refreshes otherwise. Falls back to whatever cache exists if
    the live fetch fails. `items` is the flat community-impact feed used by
    state pages and the RSS; `themes` maps NEWS_THEMES keys to their per-theme
    feeds; `top_stories` are ranked most-important-first for the last 7 days."""
    import datetime as _dt
    cache = None
    if NEWS_CACHE_PATH.exists():
        try:
            cache = json.loads(NEWS_CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:                                         # noqa: BLE001
            cache = None
    def _top(payload):
        """Rank the top block from whatever themes we have, cache or fresh.
        Derived every build rather than read back from the cache: ranking
        weights (source tier, urgency keywords) change with the code, and a
        frozen build must not keep publishing a ranking the current rules
        would reject. Falls back to the stored list only when there are no
        theme buckets to rank."""
        themes = payload.get("themes") or {}
        return (_rank_top_stories_from_themes(themes) if themes
                else payload.get("top_stories", []))

    force = os.environ.get("NEWS_REFRESH") == "1"
    if cache and _news_frozen() and "themes" in cache and "top_stories" in cache:
        return (cache["items"], cache["themes"], _top(cache),
                cache["fetched_at"])
    fresh_enough = False
    if cache and not force:
        try:
            fetched = _dt.datetime.fromisoformat(cache["fetched_at"])
            age_h = (_dt.datetime.now(_dt.timezone.utc) - fetched).total_seconds() / 3600
            fresh_enough = age_h < NEWS_CACHE_TTL_HOURS
        except Exception:                                         # noqa: BLE001
            fresh_enough = False
    # Older caches don't have `themes`/`top_stories` — treat those as stale
    # even within TTL so the new UX has data to render.
    if fresh_enough and ("themes" not in cache or "top_stories" not in cache):
        fresh_enough = False
    if fresh_enough:
        return (cache["items"], cache["themes"], _top(cache),
                cache["fetched_at"])

    items = _fetch_news_live()
    themes = _fetch_themes_live()
    if items is None and not any(themes.values()):
        # Total network failure: fall back to whatever we had.
        if cache:
            print(f"  [news] using stale cache ({len(cache.get('items', []))} items)")
            return (cache.get("items", []),
                    cache.get("themes", {}),
                    _top(cache),
                    cache["fetched_at"])
        return [], {}, [], _dt.datetime.now(_dt.timezone.utc).isoformat()

    if items is None:
        items = []
    top_stories = _rank_top_stories_from_themes(themes)
    fetched_at = _dt.datetime.now(_dt.timezone.utc).isoformat()
    NEWS_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    NEWS_CACHE_PATH.write_text(
        json.dumps({
            "fetched_at": fetched_at,
            "items": items,
            "themes": themes,
            "top_stories": top_stories,
        }, indent=2),
        encoding="utf-8")
    theme_total = sum(len(v) for v in themes.values())
    print(f"  [news] fetched {len(items)} broad + {theme_total} across "
          f"{len(themes)} themes; top {len(top_stories)} ranked")
    return items, themes, top_stories, fetched_at


def _persist_story_candidates(items):
    """Merge freshly fetched community-impact headlines into the durable,
    locality-tagged archive at STORY_CANDIDATES_PATH. Idempotent — re-fetching
    the same 7-day window on every build only bumps `last_seen`; a story's
    `first_seen` and locality tag are set once and kept. This accumulation is
    what makes the story tracker a running history instead of a rolling
    7-day window like the news feed itself. Returns the full archive list.
    """
    import datetime as _dt
    today = _dt.date.today().isoformat()

    payload = {"updated": today, "stories": []}
    if STORY_CANDIDATES_PATH.exists():
        try:
            payload = json.loads(STORY_CANDIDATES_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"  [story-tracker] {STORY_CANDIDATES_PATH} is not valid JSON "
                  f"({e}); leaving it untouched this build.")
            return payload.get("stories", [])
    existing = payload.get("stories", [])

    gazetteer = story_tracker.build_gazetteer()
    fresh = []
    for it in items or []:
        link = it.get("link")
        if not link:
            continue
        locality, state = story_tracker.guess_locality(it.get("title", ""), gazetteer)
        if it.get("locality_hint"):
            # A per-locality feed (STORY_LOCALITY_QUERIES) already passed
            # its headline gate; it knows the town better than a regex over
            # the title does ("Mayor walks away from proposed data center
            # project" names nobody).
            locality, state = it["locality_hint"]
        if not state:
            # Fall back to the state _news_states_for already tagged, mapped
            # to its abbreviation so it matches the gazetteer's convention
            # (MORATORIUMS_DF/DC_SITES_DF store abbrevs, not full names), and
            # only then to a fresh regex guess off the raw title.
            if it.get("states"):
                match = STATE_PUCS_DF[STATE_PUCS_DF["state"] == it["states"][0]]
                if not match.empty:
                    state = match.iloc[0]["abbrev"]
            if not state:
                state = story_tracker.guess_state(it.get("title", ""))
        fresh.append({
            "title": it.get("title", ""),
            "outlet": it.get("source", ""),
            "link": link,
            "published": it.get("published", ""),
            "published_iso": it.get("published_iso", ""),
            "locality": locality,
            "state": state,
            "first_seen": story_tracker.date_from_iso(it.get("published_iso"), today),
            "last_seen": today,
        })

    added = story_tracker.merge_stories(existing, fresh, today)
    payload["updated"] = today
    payload["stories"] = existing
    STORY_CANDIDATES_PATH.parent.mkdir(parents=True, exist_ok=True)
    STORY_CANDIDATES_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [story-tracker] {added} new · {len(existing)} total archived")
    return existing


def build_story_data(stories):
    """Write the story archive as JSON, same distribution pattern as the
    moratorium tracker (build_moratorium_data): a documented, licensed
    download so the archive is reusable, not just readable."""
    import datetime as _dt
    payload = {
        "name": "AI GridWatch data center story tracker",
        "generated": _dt.date.today().isoformat(),
        "license": DATA_LICENSE,
        "license_url": DATA_LICENSE_URL,
        "attribution": f"AI GridWatch ({SITE_URL})",
        "source_page": f"{SITE_URL}/story-tracker",
        "caveat": ("Automated Google News aggregation, not human-verified — "
                  "locality tags are regex-guessed from the headline and can "
                  "be wrong. Treat as a lead to check, not a fact to cite."),
        "count": len(stories),
        "stories": stories,
    }
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "story_tracker.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(stories)


def _story_group_slug(label):
    slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    return slug or "unclassified"


def build_story_tracker(stories, videos=None, groups=None, locality_slugs=None):
    """Every tracked community-impact headline, grouped by locality and
    searchable — the durable counterpart to the rolling 7-day /news feed.
    A locality with 4+ archived stories gets a heuristic summary (no LLM
    call) so the pattern is visible without reading every headline.

    `videos` (geo-enriched by _enrich_video_geo) are attached to the matching
    group so a community's watchable coverage sits next to its headlines: a
    video with a locality joins that town's group; a state-only video joins
    the state's statewide/unlocalized group.

    `groups` lets the caller pass an already-computed
    story_tracker.group_stories() result instead of recomputing it (main()
    needs the same grouping for the per-locality community pages too).
    `locality_slugs` maps (locality, state) -> the actual community-page
    slug, which for a moratorium-tracker town is built from its raw,
    parenthetical-carrying MORATORIUMS_DF locality
    ("monroe-township-gloucester-co-nj") rather than the gazetteer's cleaned
    group locality ("monroe-township-nj") — without this map the link here
    would point at a page that doesn't exist.
    """
    import datetime as _dt

    videos = videos or []
    locality_slugs = locality_slugs or {}
    vids_by_loc, vids_by_state = {}, {}
    for v in videos:
        loc, st = v.get("locality"), v.get("state")
        if loc and st:
            vids_by_loc.setdefault((loc, st), []).append(v)
        elif st:
            vids_by_state.setdefault(st, []).append(v)

    groups = groups if groups is not None else story_tracker.group_stories(
        stories, min_for_summary=4)
    # A state's own videos attach to exactly one group — the statewide one if
    # it exists, else the first state group — so they don't show twice when a
    # state has both a "(statewide)" and a "(town not identified)" bucket.
    statewide_states = {g["state"] for g in groups if g.get("statewide")}
    state_video_used = set()
    for g in groups:
        if g["locality"] and g["state"]:
            g["videos"] = vids_by_loc.get((g["locality"], g["state"]), [])
        elif g["state"]:
            st = g["state"]
            prefer = g.get("statewide") or st not in statewide_states
            if prefer and st not in state_video_used:
                g["videos"] = vids_by_state.get(st, [])
                state_video_used.add(st)
            else:
                g["videos"] = []
        else:
            g["videos"] = []
    n_localized = sum(1 for g in groups if g["locality"])
    patterns = [g for g in groups if g["summary"]]
    states_covered = sorted({g["state"] for g in groups if g["state"]})

    state_options = '<option value="">All states</option>' + "".join(
        f'<option value="{esc(s)}">{esc(s)}</option>' for s in states_covered)

    def _fmt_date(iso, fmt="%b %-d, %Y"):
        # Accepts either a bare date (first_seen: "2026-08-08") or a full
        # datetime (published_iso: "2026-08-08T17:00:00+00:00") — only the
        # date portion is ever displayed.
        d = story_tracker.date_from_iso(iso)
        if not d:
            return ""
        try:
            return _dt.date.fromisoformat(d).strftime(fmt)
        except Exception:                                         # noqa: BLE001
            return iso

    def _latest_iso(g):
        return g["stories"][0].get("published_iso", "") if g["stories"] else ""

    _site_coords = {}
    for _, _r in DC_SITES_DF.iterrows():
        _k = (_r["location"].lower().strip(), _r["state"].strip())
        _site_coords.setdefault(_k, (_r["lat"], _r["lon"]))

    def _maps_link(g):
        """Google Maps link for an identified locality — exact coords when
        we have a known DC site, search URL otherwise."""
        loc, st = g.get("locality"), g.get("state")
        if not loc or not st:
            return ""
        from urllib.parse import quote_plus
        coords = _site_coords.get((loc.lower(), st))
        if coords:
            url = f"https://www.google.com/maps/@{coords[0]},{coords[1]},13z"
        else:
            url = f"https://www.google.com/maps/search/?api=1&amp;query={quote_plus(f'{loc}, {st}')}"
        return (f' <a href="{url}" '
                f'rel="nofollow noopener" target="_blank" class="map-link" '
                f'title="View on Google Maps">&#x1F4CD;</a>')

    # ── "Patterns to watch" — the recurring (4+) groups, featured above the
    # searchable grid so the signal a resident most needs isn't buried among
    # 20+ one-off headlines. ─────────────────────────────────────────────── #
    patterns_html = ""
    if patterns:
        rows = []
        for i, g in enumerate(patterns, 1):
            latest = g["stories"][0]
            ml = _maps_link(g)
            pin_html = (f'<div class="angle">{ml.strip() if ml else "📍"}</div>')
            _ps = locality_slugs.get((g["locality"], g["state"])) if g["locality"] else None
            _ph = f"communities/{_ps}" if _ps else f"#{_story_group_slug(g['label'])}"
            rows.append(
                '<li class="top-story">'
                f'<div class="rank">{i}</div>'
                f'{pin_html}'
                '<div class="top-body">'
                f'<h3><a href="{_ph}">{esc(g["label"])}</a> '
                f'<span class="count">{g["count"]} stories</span></h3>'
                f'<p class="blurb">{esc(g["summary"])}</p>'
                f'<p class="meta">Latest: <a href="{esc(latest.get("link", ""))}" '
                f'rel="nofollow noopener" target="_blank">'
                f'{esc(latest.get("title", ""))}</a></p>'
                '</div></li>')
        patterns_html = (
            '<section id="patterns"><h2>Patterns to watch</h2>'
            '<p class="muted">Places with 4 or more archived headlines — the '
            'ones where separate stories add up to an ongoing fight, not a '
            'one-off. Summaries below are template-generated from headline '
            'keywords, not written by a person.</p>'
            f'<ol class="top-stories-list">{"".join(rows)}</ol></section>')

    def _headline_li(s):
        emoji, blurb = story_tracker.classify_angle(s.get("title", ""))
        return (
            f'<li><a href="{esc(s.get("link", ""))}" rel="nofollow noopener" '
            f'target="_blank">{esc(s.get("title", ""))}</a>'
            f'<span class="meta"><span class="tag" title="{esc(blurb)}">'
            f'{emoji}</span> {esc(s.get("outlet", ""))}'
            f'{" · " + _fmt_date(s.get("first_seen")) if s.get("first_seen") else ""}'
            f'{_source_badge_html(s.get("outlet", ""))}</span></li>')

    _topic_order = [label for _, label, _ in story_tracker.STORY_TOPICS]
    _topic_order.append("Other coverage")

    cards = []
    for g in groups:
        headline_rows = []
        if g["count"] >= 10:
            by_topic = {}
            for s in g["stories"]:
                _, tlabel = story_tracker.classify_topic(s.get("title", ""))
                by_topic.setdefault(tlabel, []).append(s)
            for tlabel in _topic_order:
                bucket = by_topic.get(tlabel)
                if not bucket:
                    continue
                headline_rows.append(
                    f'<li class="topic-sub">{esc(tlabel)} '
                    f'<span class="count">({len(bucket)})</span></li>')
                headline_rows.extend(_headline_li(s) for s in bucket)
        else:
            headline_rows.extend(_headline_li(s) for s in g["stories"])
        summary_html = (f'<p class="summary">{esc(g["summary"])}</p>'
                        if g["summary"] else "")
        pattern_badge = (' <span class="badge badge-pattern">Recurring pattern</span>'
                         if g["summary"] else "")
        gv = g.get("videos") or []
        videos_html = ""
        if gv:
            vid_rows = "".join(
                f'<li><a href="{esc(v.get("link", ""))}" rel="nofollow noopener" '
                f'target="_blank">&#9654; {esc(v.get("title", ""))}</a>'
                f'<span class="meta">{esc(v.get("source", ""))}</span></li>'
                for v in gv[:4])
            videos_html = (
                f'<details class="vids"><summary>&#128250; {len(gv)} '
                f'video{"s" if len(gv) != 1 else ""}</summary>'
                f'<ul class="story-list">{vid_rows}</ul></details>')
        last_active = _fmt_date(_latest_iso(g), fmt="%b %-d")
        search_blob = esc(" ".join([g["label"]] + [s.get("title", "") for s in g["stories"]]))
        slug = _story_group_slug(g["label"])
        # Link the heading to the community page when one exists, else anchor.
        _page_slug = locality_slugs.get((g["locality"], g["state"])) if g["locality"] else None
        # Surface the latest headline on the card face
        latest_story = g["stories"][0] if g["stories"] else None
        latest_html = ""
        if latest_story:
            latest_html = (
                f'<div class="card-latest"><a href="{esc(latest_story.get("link", ""))}" '
                f'rel="nofollow noopener" target="_blank">'
                f'{esc(latest_story.get("title", ""))}</a>'
                f'<span class="meta">{esc(latest_story.get("outlet", ""))}'
                f'{" · " + _fmt_date(latest_story.get("first_seen")) if latest_story.get("first_seen") else ""}'
                f'{_source_badge_html(latest_story.get("outlet", ""))}</span></div>')
        state_chip = ""
        if g["state"]:
            state_chip = (f'<button type="button" class="tag tag-btn sg-state-chip" '
                          f'data-filter-state="{esc(g["state"])}">{esc(g["state"])}</button>')
        heading_href = f"communities/{_page_slug}" if _page_slug else f"#{slug}"
        cards.append(
            f'<article class="story-group" id="{slug}" data-state="{esc(g["state"] or "")}" '
            f'data-count="{g["count"]}" data-latest="{esc(_latest_iso(g))}" '
            f'data-pattern="{"1" if g["summary"] else "0"}" '
            f'data-search="{search_blob.lower()}">'
            f'<div class="sg-head">'
            f'<div class="sg-title-row">'
            f'<h3><a href="{heading_href}" class="anchor">{esc(g["label"])}</a></h3>'
            f'<span class="sg-count">{g["count"]}</span></div>'
            f'<div class="sg-meta-row">{state_chip}{pattern_badge}'
            f'{_maps_link(g)}'
            f'{f"<span class=\"sg-activity\">Active {last_active}</span>" if last_active else ""}'
            f'</div></div>'
            f'{summary_html}'
            f'{latest_html}'
            f'<details{" open" if g["count"] <= 3 else ""}>'
            f'<summary>{"All " if g["count"] > 1 else ""}{g["count"]} headline{"s" if g["count"] != 1 else ""}</summary>'
            f'<ul class="story-list">{"".join(headline_rows)}</ul></details>'
            f'{videos_html}</article>')

    body = f"""
<header>
  <div class="kicker">Community tracker</div>
  <h1>Data center news by town and county</h1>
  <p class="sub">Search your town or county below for local news on data
  center zoning fights, moratoriums, power bills, water use and noise.</p>
  <p class="sub">The <a href="news/">news feed</a> shows the last 7 days.
  This page keeps every community-impact headline GridWatch has archived,
  grouped by the town or county it's about, so a pattern spread across many
  separate stories doesn't disappear once the feed scrolls past it.</p>
  <p class="sub">Want the same archive cut by operator instead?
  <a href="complaints.html">Complaints by company &rarr;</a></p>
</header>
<div class="stats">
  <div class="stat"><b>{len(stories)}</b><span>headlines archived</span></div>
  <div class="stat"><b>{len(groups)}</b><span>places tracked</span></div>
  <div class="stat"><b>{n_localized}</b><span>with a named locality</span></div>
  <div class="stat"><b>{len(patterns)}</b><span>recurring patterns (4+ stories)</span></div>
</div>
{patterns_html}
<section id="browse">
  <h2>Look up a community</h2>
  <div class="feed-controls sticky-filters" id="stickyFilters">
    <div class="row">
      <label>State
        <select id="stateFilter">{state_options}</select>
      </label>
      <label style="flex:1">Search
        <input id="keywordFilter" type="search" placeholder="e.g. Grayslake, Meta, lawsuit">
      </label>
      <label>Sort
        <select id="sortOrder">
          <option value="count">Most stories</option>
          <option value="recent">Most recent activity</option>
        </select>
      </label>
    </div>
    <div class="row" style="justify-content:space-between">
      <label class="cb-label">
        <input id="patternsOnly" type="checkbox">
        Recurring patterns only
      </label>
      <span id="filterCount" class="muted"></span>
      <button id="resetFilters" class="btn ghost" style="padding:6px 12px;font-size:13px" type="button">Reset</button>
    </div>
    <div id="activeChips" class="active-chips" style="display:none"></div>
  </div>
  <div id="storyGroups" class="story-grid">{"".join(cards)}</div>
  <p id="noResults" class="muted" style="display:none">No tracked communities match those filters.</p>
  <button id="showMore" class="btn ghost show-more" type="button">Show more communities</button>
</section>
<section>
  <h2>Use this data</h2>
  <p>The whole archive — locality tags, first-seen dates, sources — as a
  documented download. Free to reuse with attribution
  (<a href="{DATA_LICENSE_URL}" rel="license noopener">{DATA_LICENSE}</a>).</p>
  {_dl_grid(
      _download_card("data/story_tracker.json", "story_tracker.json", "json",
                     f"{len(stories)} headlines · grouped + summarized",
                     size_from="data/story_tracker.json"))}
</section>
<section>
  <p class="muted" style="margin-top:24px">Headlines are automated news
  aggregation, not human-verified — follow each link to the original outlet.
  Locality tags are regex-guessed from the headline text and can be wrong or
  missing; summaries are template-generated from headline keywords, not
  written or reviewed by a person. Treat this page as a lead to check, not a
  source to cite at a hearing — for sourced, verified legal actions see the
  <a href="moratoriums.html">moratorium tracker</a>.</p>
  <p class="muted">The list of place names used for locality tagging is
  extended with jurisdictions from
  <a href="https://mjbommar.github.io/moratorium-data-2026/" rel="noopener">Moratorium
  Nation</a> (Bommarito 2026), used under
  <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC&nbsp;BY&nbsp;4.0</a>.
  Only place names are used — no moratorium record on this site is sourced
  from that dataset.</p>
</section>
<style>
.story-grid {{ display:grid; gap:14px;
  grid-template-columns:repeat(auto-fill, minmax(340px, 1fr)); }}
.story-group {{ background:var(--card); border:1px solid var(--rule);
  border-radius:12px; padding:16px 18px; transition:border-color .15s; }}
.story-group:hover {{ border-color:rgba(45,212,191,.35); }}
.story-group[data-pattern="1"] {{ border-left:3px solid var(--teal); }}
.sg-head {{ margin-bottom:10px; }}
.sg-title-row {{ display:flex; align-items:baseline; gap:10px; }}
.sg-title-row h3 {{ margin:0; font-size:16px; flex:1; min-width:0; }}
.sg-title-row h3 a.anchor {{ color:var(--ink); text-decoration:none; }}
.sg-title-row h3 a.anchor:hover {{ color:var(--teal); }}
.sg-count {{ flex-shrink:0; font-size:13px; font-weight:700;
  background:rgba(45,212,191,.12); color:var(--teal); border-radius:999px;
  width:30px; height:30px; display:flex; align-items:center;
  justify-content:center; }}
.sg-meta-row {{ display:flex; align-items:center; gap:8px; flex-wrap:wrap;
  margin-top:6px; font-size:12.5px; }}
.sg-meta-row a {{ color:var(--teal); font-size:12.5px; }}
.sg-activity {{ color:var(--muted); }}
.sg-state-chip {{ font-size:11px !important; padding:1px 7px !important;
  background:var(--tint-md); border:1px solid var(--rule);
  color:var(--muted); border-radius:999px; cursor:pointer; }}
.sg-state-chip:hover {{ background:rgba(45,212,191,.14); color:var(--teal);
  border-color:rgba(45,212,191,.28); }}
.card-latest {{ margin:8px 0 10px; padding:10px 12px; background:var(--tint);
  border-radius:8px; border:1px solid var(--rule); }}
.card-latest a {{ font-size:13.5px; line-height:1.4; color:var(--ink);
  text-decoration:none; }}
.card-latest a:hover {{ color:var(--teal); }}
.card-latest .meta {{ font-size:12px; color:var(--muted); margin-top:4px;
  display:block; }}
.badge-pattern {{ font-size:11px; font-weight:600; padding:2px 8px;
  border-radius:999px; background:rgba(45,212,191,.14); color:var(--teal);
  border:1px solid rgba(45,212,191,.28); }}
.story-group .summary {{ font-size:13.5px; color:var(--ink); margin:0 0 10px;
  line-height:1.5; }}
.story-group details summary {{ cursor:pointer; font-size:13px;
  color:var(--muted); }}
.story-list {{ list-style:none; padding:0; margin:8px 0 0; display:grid; gap:7px; }}
.story-list li {{ font-size:14px; line-height:1.4; }}
.story-list .meta {{ display:flex; align-items:center; gap:5px; font-size:12px;
  color:var(--muted); margin-top:1px; }}
.story-list .tag {{ font-size:13px; cursor:help; }}
.story-list .topic-sub {{ font-size:12px; font-weight:700; color:var(--muted);
  text-transform:uppercase; letter-spacing:.04em; margin-top:10px;
  padding-bottom:3px; border-bottom:1px solid var(--rule); }}
.story-list .topic-sub .count {{ font-weight:400; }}
.story-list li.topic-sub:first-child {{ margin-top:2px; }}
.top-stories-list {{ list-style:none; padding:0; margin:16px 0; display:grid;
  gap:12px; }}
.top-story {{ display:grid; grid-template-columns:30px 30px 1fr; gap:10px;
  align-items:start; padding:14px 16px; background:var(--card);
  border:1px solid var(--rule); border-radius:12px; }}
.top-story .rank {{ font-size:20px; font-weight:800; color:var(--teal);
  line-height:1.3; text-align:center; }}
.top-story .angle {{ font-size:20px; line-height:1.3; }}
.top-story .top-body h3 {{ font-size:15.5px; margin:0 0 4px; line-height:1.35; }}
.top-story .top-body h3 a {{ text-decoration:none; }}
.top-story .blurb {{ font-size:13.5px; color:var(--ink); margin:0 0 4px; }}
.top-story .meta {{ font-size:12.5px; color:var(--muted); margin:0; }}
.top-story .meta a {{ color:var(--muted); }}
.sticky-filters {{ position:sticky; top:60px; z-index:90;
  backdrop-filter:blur(12px); -webkit-backdrop-filter:blur(12px); }}
.cb-label {{ display:flex; align-items:center; gap:6px;
  font-size:13.5px; color:var(--muted); cursor:pointer; }}
.active-chips {{ display:flex; gap:6px; flex-wrap:wrap; padding-top:8px;
  border-top:1px solid var(--rule); }}
.active-chip {{ display:inline-flex; align-items:center; gap:4px;
  font-size:12px; padding:3px 10px; border-radius:999px;
  background:rgba(45,212,191,.12); color:var(--teal);
  border:1px solid rgba(45,212,191,.25); cursor:pointer; }}
.active-chip:hover {{ background:rgba(45,212,191,.22); }}
.active-chip .x {{ font-size:14px; line-height:1; opacity:.7; }}
.map-link {{ text-decoration:none; font-size:14px; opacity:.7;
  transition:opacity .15s; }}
.map-link:hover {{ opacity:1; }}
.top-story .map-link {{ font-size:16px; }}
.show-more {{ display:block; margin:20px auto; padding:10px 28px;
  font-size:14px; }}
</style>
<script>
(function() {{
  var stateSel = document.getElementById('stateFilter');
  var kw = document.getElementById('keywordFilter');
  var sortSel = document.getElementById('sortOrder');
  var patternsOnly = document.getElementById('patternsOnly');
  var wrap = document.getElementById('storyGroups');
  var count = document.getElementById('filterCount');
  var none = document.getElementById('noResults');
  var reset = document.getElementById('resetFilters');
  var chipsWrap = document.getElementById('activeChips');
  var showMoreBtn = document.getElementById('showMore');
  var cards = Array.prototype.slice.call(wrap.querySelectorAll('.story-group'));
  var total = cards.length;
  var PAGE_SIZE = 40;
  var showAll = false;

  function sortCards() {{
    var byRecent = sortSel.value === 'recent';
    var sorted = cards.slice().sort(function(a, b) {{
      if (byRecent) {{
        return (b.getAttribute('data-latest') || '').localeCompare(a.getAttribute('data-latest') || '');
      }}
      return parseInt(b.getAttribute('data-count'), 10) - parseInt(a.getAttribute('data-count'), 10);
    }});
    sorted.forEach(function(el) {{ wrap.appendChild(el); }});
  }}

  function hasFilters() {{
    return stateSel.value || (kw.value || '').trim() || patternsOnly.checked;
  }}

  function updateChips() {{
    var parts = [];
    if (stateSel.value) parts.push({{label: stateSel.value, clear: function() {{ stateSel.value = ''; }}}});
    var kwVal = (kw.value || '').trim();
    if (kwVal) parts.push({{label: '"' + kwVal + '"', clear: function() {{ kw.value = ''; }}}});
    if (patternsOnly.checked) parts.push({{label: 'Recurring only', clear: function() {{ patternsOnly.checked = false; }}}});
    if (sortSel.value === 'recent') parts.push({{label: 'Sort: recent', clear: function() {{ sortSel.value = 'count'; sortCards(); }}}});
    chipsWrap.innerHTML = '';
    if (!parts.length) {{ chipsWrap.style.display = 'none'; return; }}
    chipsWrap.style.display = '';
    parts.forEach(function(p) {{
      var chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'active-chip';
      chip.innerHTML = p.label + ' <span class="x">&times;</span>';
      chip.addEventListener('click', function() {{ p.clear(); sortCards(); apply(); }});
      chipsWrap.appendChild(chip);
    }});
  }}

  function apply() {{
    var state = stateSel.value;
    var kwVal = (kw.value || '').trim().toLowerCase();
    var onlyPatterns = patternsOnly.checked;
    var filtering = !!(state || kwVal || onlyPatterns);
    var shown = 0;
    var visIdx = 0;
    cards.forEach(function(el) {{
      var match = (!state || el.getAttribute('data-state') === state)
                && (!onlyPatterns || el.getAttribute('data-pattern') === '1')
                && (!kwVal || (el.getAttribute('data-search') || '').indexOf(kwVal) !== -1);
      if (match) {{
        visIdx++;
        var withinPage = filtering || showAll || visIdx <= PAGE_SIZE;
        el.style.display = withinPage ? '' : 'none';
        if (withinPage) shown++;
      }} else {{
        el.style.display = 'none';
      }}
    }});
    var totalMatch = filtering ? visIdx : total;
    count.textContent = filtering
      ? shown + ' of ' + total + ' places'
      : (showAll ? total + ' places' : 'Showing ' + Math.min(PAGE_SIZE, total) + ' of ' + total);
    none.style.display = (filtering && visIdx === 0) ? '' : 'none';
    showMoreBtn.style.display = (!filtering && !showAll && total > PAGE_SIZE) ? '' : 'none';
    if (!filtering && !showAll && total > PAGE_SIZE) {{
      showMoreBtn.textContent = 'Show all ' + total + ' communities';
    }}
    updateChips();
    var qs = new URLSearchParams();
    if (state) qs.set('state', state);
    if (kwVal) qs.set('q', kwVal);
    if (onlyPatterns) qs.set('patterns', '1');
    if (sortSel.value !== 'count') qs.set('sort', sortSel.value);
    var qStr = qs.toString();
    history.replaceState(null, '', qStr ? ('?' + qStr) : location.pathname);
  }}

  showMoreBtn.addEventListener('click', function() {{
    showAll = true;
    apply();
  }});

  // Click a state chip on a card to filter by that state
  wrap.addEventListener('click', function(e) {{
    var chip = e.target.closest('.sg-state-chip');
    if (!chip) return;
    e.preventDefault();
    stateSel.value = chip.getAttribute('data-filter-state') || '';
    apply();
    document.getElementById('stickyFilters').scrollIntoView({{behavior:'smooth'}});
  }});

  stateSel.addEventListener('change', apply);
  kw.addEventListener('input', apply);
  patternsOnly.addEventListener('change', apply);
  sortSel.addEventListener('change', function() {{ sortCards(); apply(); }});
  reset.addEventListener('click', function() {{
    stateSel.value = '';
    kw.value = '';
    patternsOnly.checked = false;
    sortSel.value = 'count';
    showAll = false;
    sortCards();
    apply();
  }});

  var q = new URLSearchParams(location.search);
  if (q.get('state')) stateSel.value = q.get('state');
  if (q.get('sources') === 'reputable') repOnly.checked = true;
  if (q.get('q')) kw.value = q.get('q');
  if (q.get('patterns')) patternsOnly.checked = true;
  if (q.get('sort')) {{ sortSel.value = q.get('sort'); sortCards(); }}
  if (q.get('all')) showAll = true;
  sortCards();
  apply();
}})();
</script>
"""
    return page(
        f"Data center news by town and county: "
        f"{len(stories) // 1000 * 1000:,}+ local stories"
        if len(stories) >= 1000 else
        "Data center news by town and county: every local story",
        f"Search {len(stories):,} local news stories about data centers by "
        f"town or county: zoning fights, moratoriums, power bills, water and "
        f"noise. Updated daily.",
        body, f"{SITE_URL}/story-tracker", depth=0,
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Story tracker", f"{SITE_URL}/story-tracker")),
            _dataset_schema(
                "Data center community-impact story archive",
                f"{len(stories)} community-impact headlines archived and "
                f"grouped by town or county, with heuristic summaries for "
                f"recurring patterns.",
                f"{SITE_URL}/story-tracker",
                [("application/json", f"{SITE_URL}/data/story_tracker.json")],
                keywords=["data center", "community impact", "local news",
                          "story tracker", "moratorium"]),
        ])


def build_complaints(stories):
    """Who is being complained about, and for what — the archive cut by
    company instead of by locality.

    A story counts against a company only when the headline names it. We
    deliberately do not infer the company from the town, so these counts
    under-report every operator: most local coverage says "the data center",
    not who owns it. The page says that in the caveat rather than presenting
    the tallies as a complete record.
    """
    groups = company_complaints.group_by_company(stories, min_stories=2)
    totals = company_complaints.theme_totals(groups)
    named = sum(g["count"] for g in groups)

    def _fmt_date(iso, fmt="%b %-d, %Y"):
        import datetime as _dt
        d = story_tracker.date_from_iso(iso)
        if not d:
            return ""
        try:
            return _dt.date.fromisoformat(d).strftime(fmt)
        except ValueError:
            return d

    if not groups:
        body = """
<header>
  <div class="kicker">Industry</div>
  <h1>Complaints by company</h1>
</header>
<section><p class="muted">No archived headline names a tracked company yet.
Browse the <a href="story-tracker.html">story tracker</a> instead.</p></section>
"""
        return page("Complaints by company — AI GridWatch",
                    "Data center complaints grouped by the company named in "
                    "the headline.", body, f"{SITE_URL}/complaints", depth=0)

    # ---- matrix: companies down, complaint themes across ----
    head_cells = "".join(
        f'<th scope="col" title="{esc(label)}"><span class="mx-emoji">{emoji}</span>'
        f'<span class="mx-label">{esc(label)}</span></th>'
        for _, emoji, label, _ in totals)
    peak = max((n for g in groups for n in g["themes"].values()), default=1)
    rows = []
    for g in groups:
        cells = []
        for key, emoji, label, _ in totals:
            n = g["themes"].get(key, 0)
            if not n:
                cells.append('<td class="mx-cell mx-zero" aria-label="none">·</td>')
                continue
            # Opacity encodes volume against the busiest single cell, so a
            # column with one loud company doesn't read the same as a
            # grievance every operator is drawing.
            alpha = 0.18 + 0.62 * (n / peak)
            cells.append(
                f'<td class="mx-cell" style="background:rgba(45,212,191,{alpha:.2f})" '
                f'title="{esc(g["company"])} — {esc(label)}: {n} headline'
                f'{"s" if n != 1 else ""}">{n}</td>')
        rows.append(
            f'<tr><th scope="row"><span class="mx-dot" style="background:'
            f'{esc(g["color"])}"></span><a href="#{_story_group_slug(g["company"])}">'
            f'{esc(g["company"])}</a></th>{"".join(cells)}'
            f'<td class="mx-total">{g["count"]}</td></tr>')
    matrix_html = (
        '<div class="mx-wrap"><table class="mx">'
        f'<thead><tr><th scope="col">Company</th>{head_cells}'
        '<th scope="col" class="mx-total">Headlines</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>')

    # ---- one card per company ----
    def _story_li(s):
        themes = company_complaints.themes_in(s.get("title", ""))
        chips = "".join(f'<span class="tag" title="{esc(label)}">{emoji}</span>'
                        for _, emoji, label in themes[:3])
        return (
            f'<li><a href="{esc(s.get("link", ""))}" rel="nofollow noopener" '
            f'target="_blank">{esc(s.get("title", ""))}</a>'
            f'<span class="meta">{chips} {esc(s.get("outlet", ""))}'
            f'{" · " + _fmt_date(s.get("first_seen")) if s.get("first_seen") else ""}'
            f'{_source_badge_html(s.get("outlet", ""))}</span></li>')

    cards = []
    for g in groups:
        theme_rows = []
        for key, n in g["top_themes"]:
            emoji, label = company_complaints.THEME_LABELS[key]
            pct = round(100 * n / g["count"])
            theme_rows.append(
                f'<li class="cc-theme"><span class="cc-theme-label">{emoji} '
                f'{esc(label)}</span><span class="cc-bar" aria-hidden="true">'
                f'<i style="width:{min(pct, 100)}%"></i></span>'
                f'<span class="cc-n">{n}</span></li>')
        if not theme_rows:
            theme_rows.append('<li class="cc-theme muted">No grievance keyword '
                              'in these headlines — coverage, not complaints.</li>')
        untagged_note = (
            f'<p class="muted cc-untagged">{g["untagged"]} of {g["count"]} '
            f'headlines raise no grievance keyword (deals, earnings, '
            f'announcements).</p>' if g["untagged"] else "")
        recent = g["stories"][:5]
        rest = g["stories"][5:]
        rest_html = ""
        if rest:
            rest_html = (
                f'<details><summary>All {g["count"]} headlines</summary>'
                f'<ul class="story-list">{"".join(_story_li(s) for s in rest)}</ul>'
                '</details>')
        states = ", ".join(g["states"][:6]) + ("…" if len(g["states"]) > 6 else "")
        search_blob = esc(" ".join([g["company"]]
                                   + [s.get("title", "") for s in g["stories"]]))
        cards.append(f"""
<article class="cc-card" id="{_story_group_slug(g["company"])}"
         data-themes="{esc(" ".join(k for k, _ in g["top_themes"]))}"
         data-search="{search_blob}" style="--brand:{esc(g["color"])}">
  <div class="cc-head">
    <h3>{esc(g["company"])}</h3>
    <span class="cc-count">{g["count"]}</span>
  </div>
  <p class="cc-meta">{"headlines naming this company" if g["count"] != 1 else "headline naming this company"}
  {" · " + esc(states) if states else ""}
  {" · since " + _fmt_date(g["first_seen"], "%b %Y") if g["first_seen"] else ""}</p>
  <ul class="cc-themes">{"".join(theme_rows)}</ul>
  {untagged_note}
  <h4 class="cc-sub">Recent stories</h4>
  <ul class="story-list">{"".join(_story_li(s) for s in recent)}</ul>
  {rest_html}
</article>""")

    theme_filter = "".join(
        f'<button class="tag tag-btn" data-theme="{key}">{emoji} {esc(label)} '
        f'<span class="count">{n}</span></button>'
        for key, emoji, label, n in totals)

    body = f"""
<header>
  <div class="kicker">Industry</div>
  <h1>Complaints by company</h1>
  <p class="sub">{len(groups)} companies named across {named} archived
  headlines — and what each one is being complained about. Every headline
  links to the outlet that published it.</p>
</header>

<section>
  <p>The <a href="story-tracker.html">story tracker</a> groups data center
  coverage by town. This page cuts the same archive the other way: by the
  company the headline names, and by the grievance the headline raises —
  noise, water, electric bills, lawsuits, secrecy, zoning.</p>
  <p class="muted"><strong>Read these as under-counts.</strong> A story counts
  for a company only when the headline says its name. Most local coverage
  says "the data center" without naming an operator, and companies build
  behind shell LLCs precisely so their name doesn't appear — so a low number
  here means low <em>named</em> coverage, not a quiet neighbour. Company and
  grievance tags are keyword matches on headline text, generated
  automatically and not reviewed by a person. Follow the link before citing
  anything.</p>
</section>

<section id="matrix">
  <h2>The grid</h2>
  <p class="muted">Headlines naming each company, by grievance. A headline
  raising two grievances is counted under both, so rows add up to more than
  the headline total. Darker means more.</p>
  {matrix_html}
</section>

<section id="companies">
  <h2>Company by company</h2>
  <div class="cc-filters">
    <input type="search" id="ccSearch" class="input" placeholder="Search company or headline…"
           aria-label="Search complaints">
    <div class="cc-chips">{theme_filter}
      <button class="tag tag-btn cc-clear" data-theme="">Clear</button></div>
  </div>
  <div class="cc-grid">{"".join(cards)}</div>
  <p class="muted" id="ccEmpty" hidden>No company matches that filter.</p>
</section>

<section>
  <p class="muted">See also: <a href="companies/index.html">company
  scorecards</a> for what each operator reports about its own water, energy
  and emissions · <a href="story-tracker.html">story tracker</a> for the same
  archive grouped by town · <a href="moratoriums.html">moratorium tracker</a>
  for sourced, verified local actions.</p>
</section>

<style>
.cc-grid {{ display:grid; gap:14px;
  grid-template-columns:repeat(auto-fill, minmax(340px, 1fr)); }}
.cc-card {{ background:var(--card); border:1px solid var(--rule);
  border-left:3px solid var(--brand); border-radius:12px; padding:16px 18px; }}
.cc-head {{ display:flex; align-items:baseline; gap:10px; }}
.cc-head h3 {{ margin:0; font-size:17px; flex:1; min-width:0; }}
.cc-count {{ flex-shrink:0; font-size:13px; font-weight:700;
  background:rgba(45,212,191,.12); color:var(--teal); border-radius:999px;
  min-width:30px; height:30px; padding:0 9px; display:flex;
  align-items:center; justify-content:center; }}
.cc-meta {{ font-size:12.5px; color:var(--muted); margin:4px 0 12px; }}
.cc-themes {{ list-style:none; padding:0; margin:0 0 10px; display:grid; gap:6px; }}
.cc-theme {{ display:grid; grid-template-columns:1fr 70px 22px; gap:8px;
  align-items:center; font-size:13px; }}
.cc-theme.muted {{ display:block; font-size:12.5px; }}
.cc-theme-label {{ overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.cc-bar {{ display:block; height:6px; border-radius:999px;
  background:var(--tint-md); overflow:hidden; }}
.cc-bar i {{ display:block; height:100%; background:var(--brand);
  border-radius:999px; }}
.cc-n {{ text-align:right; font-size:12.5px; color:var(--muted); }}
.cc-untagged {{ font-size:12px; margin:0 0 10px; }}
.cc-sub {{ font-size:12px; text-transform:uppercase; letter-spacing:.04em;
  color:var(--muted); margin:12px 0 0; }}
.cc-card details summary {{ cursor:pointer; font-size:13px; color:var(--muted);
  margin-top:10px; }}
.cc-filters {{ display:flex; flex-direction:column; gap:10px; margin:14px 0 16px; }}
.cc-chips {{ display:flex; flex-wrap:wrap; gap:6px; }}
.cc-chips .tag-btn[aria-pressed="true"] {{ background:rgba(45,212,191,.18);
  color:var(--teal); border-color:rgba(45,212,191,.35); }}
.cc-chips .count {{ color:var(--muted); }}
.mx-wrap {{ overflow-x:auto; }}
.mx {{ border-collapse:collapse; font-size:13px; min-width:620px; }}
.mx th, .mx td {{ border:1px solid var(--rule); padding:6px 8px; }}
.mx thead th {{ font-size:11.5px; color:var(--muted); text-align:center;
  vertical-align:bottom; max-width:78px; font-weight:600; }}
.mx-emoji {{ display:block; font-size:15px; }}
.mx-label {{ display:block; line-height:1.25; }}
.mx tbody th {{ text-align:left; white-space:nowrap; font-weight:600; }}
.mx tbody th a {{ text-decoration:none; }}
.mx-dot {{ display:inline-block; width:9px; height:9px; border-radius:50%;
  margin-right:7px; }}
.mx-cell {{ text-align:center; font-variant-numeric:tabular-nums; }}
.mx-zero {{ color:var(--muted); opacity:.5; }}
.mx-total {{ text-align:center; font-weight:700; }}
@media (max-width:640px) {{ .cc-theme {{ grid-template-columns:1fr 48px 22px; }} }}
</style>
<script>
(function() {{
  var cards = Array.prototype.slice.call(document.querySelectorAll('.cc-card'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('.cc-chips .tag-btn'));
  var search = document.getElementById('ccSearch');
  var empty = document.getElementById('ccEmpty');
  var theme = '';
  function apply() {{
    var q = (search.value || '').trim().toLowerCase();
    var shown = 0;
    cards.forEach(function(c) {{
      var okTheme = !theme || (' ' + c.dataset.themes + ' ').indexOf(' ' + theme + ' ') > -1;
      var okQ = !q || (c.dataset.search || '').toLowerCase().indexOf(q) > -1;
      var vis = okTheme && okQ;
      c.hidden = !vis;
      if (vis) shown++;
    }});
    empty.hidden = shown > 0;
  }}
  chips.forEach(function(b) {{
    b.addEventListener('click', function() {{
      theme = (b.dataset.theme && b.dataset.theme !== theme) ? b.dataset.theme : '';
      chips.forEach(function(o) {{
        o.setAttribute('aria-pressed', String(!!theme && o.dataset.theme === theme));
      }});
      apply();
    }});
  }});
  search.addEventListener('input', apply);
}})();
</script>
"""
    return page(
        "Data center complaints by company & operator — AI GridWatch",
        f"What residents are complaining about, by company: {named} archived "
        f"headlines naming {len(groups)} data center operators, tagged by "
        f"grievance and linked to the original story.",
        body, f"{SITE_URL}/complaints", depth=0,
        jsonld=[_breadcrumb(("Home", SITE_URL),
                            ("Complaints by company", f"{SITE_URL}/complaints"))])



def build_news_page(items, fetched_at, videos=None, themes=None,
                    top_stories=None):
    """News page with three layers of live intel: ranked top-stories block,
    theme/state/keyword-filterable browse feed, and video coverage. Themes
    are pooled and deduped for the browse list; each item carries every
    theme bucket it appeared in so filtering picks up the union."""
    videos = videos or []
    themes = themes or {}
    top_stories = top_stories or []

    # The browse feed prefers the per-theme corpus (richer + tagged) but falls
    # back to the flat broad-query items so an offline/degraded build still
    # renders something instead of an empty list.
    theme_items = [it for bucket in themes.values() for it in bucket]
    if not theme_items and items:
        theme_items = items
    if not (theme_items or items or top_stories):
        body = """
<header>
  <div class="kicker">News</div>
  <h1>This week's data center headlines</h1>
  <p class="sub">No headlines available right now.</p>
</header>
<section><p class="muted">The news feed couldn't be fetched during this build.
Try again shortly, or browse the <a href="blog/">blog</a> for our own analysis.</p></section>
"""
        return page("News — AI GridWatch",
                    "Latest community-impact data center news, updated regularly.",
                    body, f"{SITE_URL}/news/", depth=1)

    covered = sorted({st for it in (theme_items + items)
                      for st in it.get("states", [])})
    state_options = '<option value="">All states</option>' + "".join(
        f'<option value="{esc(st)}">{esc(st)}</option>' for st in covered)
    theme_options = '<option value="">All themes</option>' + "".join(
        f'<option value="{esc(name)}">{esc(name)}</option>'
        for name in themes.keys())

    def _fmt_date(iso):
        if not iso:
            return ""
        try:
            import datetime as _dt
            d = _dt.datetime.fromisoformat(iso)
            return d.strftime("%b %-d, %Y")
        except Exception:                                         # noqa: BLE001
            return ""

    def _age_label(age_days):
        if age_days is None:
            return ""
        if age_days <= 0:
            return "today"
        if age_days == 1:
            return "yesterday"
        return f"{age_days} days ago"

    # ── Top stories block ─────────────────────────────────────────────────── #
    top_html = ""
    if top_stories:
        cards = []
        for i, s in enumerate(top_stories, 1):
            meta_bits = [s.get("source", ""), _age_label(s.get("age_days"))]
            meta = " · ".join(x for x in meta_bits if x)
            badge = _source_badge_html(s.get("source", ""))
            cards.append(
                '<li class="top-story">'
                f'<div class="rank">{i}</div>'
                f'<div class="angle">{esc(s.get("angle_emoji", "•"))}</div>'
                '<div class="top-body">'
                f'<h3><a href="{esc(s.get("link", ""))}" rel="nofollow noopener" '
                f'target="_blank">{esc(s.get("title", ""))}</a></h3>'
                f'<p class="blurb">{esc(s.get("angle_blurb", ""))}</p>'
                f'<p class="meta">{esc(meta)}{badge}</p>'
                '</div></li>')
        top_html = (
            '<section id="topStories"><h2>Top stories this week</h2>'
            '<p class="muted">Ranked automatically from the last 7 days by '
            'freshness, urgency keywords — lawsuits, moratoriums, rate hikes '
            '— and the outlet: wire and mainstream reporting is weighted up, '
            'and press-release wires, syndication hosts (PR Newswire, MSN, '
            'Yahoo) and advocacy or campaign posts are excluded from this '
            'block entirely. Heuristic, not editorial.</p>'
            f'<ol class="top-stories-list">{"".join(cards)}</ol></section>')

    # ── Browse feed: dedupe by link, union theme tags per item ───────────── #
    by_link = {}
    for it in theme_items:
        link = it.get("link", "")
        if not link:
            continue
        row = by_link.setdefault(link, {**it, "themes": []})
        theme_key = it.get("theme")
        if theme_key and theme_key not in row["themes"]:
            row["themes"].append(theme_key)
    # Sort newest first (published_iso), unknown dates last.
    feed_rows = sorted(by_link.values(),
                       key=lambda r: r.get("published_iso") or "",
                       reverse=True)

    li_html = ""
    for it in feed_rows:
        states = it.get("states", [])
        item_themes = it.get("themes", [])
        data_states = esc("|".join(states)) if states else ""
        data_themes = esc("|".join(item_themes)) if item_themes else ""
        chips = "".join(
            [f'<button type="button" class="tag tag-theme tag-btn" '
             f'data-filter-theme="{esc(t)}" '
             f'title="Filter by theme: {esc(t)}">{esc(t)}</button>'
             for t in item_themes]
            + [f'<button type="button" class="tag tag-btn" '
               f'data-filter-state="{esc(st)}" '
               f'title="Filter by state: {esc(st)}">{esc(st)}</button>'
               for st in states])
        meta_bits = [it.get("source", ""),
                     _fmt_date(it.get("published_iso", ""))]
        meta = " · ".join(x for x in meta_bits if x)
        tier = _source_tier(it)
        li_html += (
            f'<li data-states="{data_states}" data-themes="{data_themes}" '
            f'data-tier="{esc(tier)}">'
            f'<div class="post-meta">{esc(meta)}'
            f'{_source_badge_html(it.get("source", ""))}</div>'
            f'<h3><a href="{esc(it["link"])}" rel="nofollow noopener" '
            f'target="_blank">{esc(it["title"])}</a></h3>'
            f'{"<div class=\"tags\" style=\"margin-top:6px\">" + chips + "</div>" if chips else ""}'
            f'</li>\n')

    total_count = len(feed_rows)
    rep_count = sum(1 for r in feed_rows
                    if _source_tier(r) in NEWS_REPUTABLE_TIERS)
    reputable_js = json.dumps(list(NEWS_REPUTABLE_TIERS))

    import datetime as _dt
    try:
        fetched_display = _dt.datetime.fromisoformat(fetched_at).strftime("%b %-d, %Y %H:%M UTC")
    except Exception:                                             # noqa: BLE001
        fetched_display = fetched_at

    # Video coverage now lives on its own page — link across rather than
    # stacking it under the headlines. Only surface the link when there is
    # something to watch.
    videos_link = ""
    if videos:
        videos_link = (
            '<section id="videos"><div class="note info"><p>'
            '<strong>Prefer to watch?</strong> TV segments and local-station '
            'uploads from the news search, plus the creator and advocacy '
            'channels we follow directly, now live on their own page. '
            '<a href="../videos">Video coverage &rarr;</a></p></div></section>')

    body = f"""
<header>
  <div class="kicker">News</div>
  <h1>Live intel — data center headlines</h1>
  <p class="sub">A live, automated read on what's happening: the top stories
  of the week ranked by impact, plus a browsable feed by theme, state, and
  keyword. Headlines come from Google News — follow each link to the original
  outlet.</p>
  <p class="muted">Last updated {esc(fetched_display)} ·
  <a href="feed.xml">RSS feed</a> · <a href="../blog/feed.xml">Blog RSS</a></p>
</header>

<style>
.top-stories-list {{ list-style:none; padding:0; margin:16px 0; display:grid;
  gap:12px; }}
.top-story {{ display:grid; grid-template-columns:36px 40px 1fr; gap:12px;
  align-items:start; padding:14px 16px; background:var(--card);
  border:1px solid var(--rule); border-radius:12px; }}
.top-story .rank {{ font-size:22px; font-weight:800; color:var(--teal);
  line-height:1; text-align:center; }}
.top-story .angle {{ font-size:24px; line-height:1; }}
.top-story .top-body h3 {{ font-size:16px; margin:0 0 4px; line-height:1.35; }}
.top-story .top-body h3 a {{ text-decoration:none; }}
.top-story .blurb {{ font-size:13.5px; color:var(--muted); margin:0 0 4px; }}
.top-story .meta {{ font-size:12.5px; color:var(--muted); margin:0; }}

.feed-controls {{ display:grid; gap:12px; margin:14px 0 18px;
  background:var(--card); border:1px solid var(--rule); border-radius:12px;
  padding:14px 16px; }}
.feed-controls .row {{ display:flex; gap:14px; flex-wrap:wrap;
  align-items:center; }}
.feed-controls label {{ font-size:13.5px; color:var(--muted); display:flex;
  gap:6px; align-items:center; }}
.feed-controls select, .feed-controls input[type=search] {{
  padding:7px 11px; border-radius:8px; border:1px solid var(--rule);
  background:var(--tint); color:var(--ink); font-size:14px;
  min-width:180px; }}
.feed-controls input[type=search] {{ flex:1; min-width:200px; }}
.tag-theme {{ background:rgba(45,212,191,.14); color:var(--teal);
  border:1px solid rgba(45,212,191,.28); }}
.src-toggle {{ cursor:pointer; }}
.src-toggle input {{ accent-color:var(--teal); }}
</style>

{top_html}

<section id="browse">
  <h2>Browse the feed</h2>
  <div class="feed-controls">
    <div class="row">
      <label>Theme
        <select id="themeFilter">{theme_options}</select>
      </label>
      <label>State
        <select id="stateFilter">{state_options}</select>
      </label>
      <label style="flex:1">Keyword
        <input id="keywordFilter" type="search" placeholder="e.g. Loudoun, moratorium, water">
      </label>
    </div>
    <div class="row">
      <label class="src-toggle" title="Wire services, national and nonprofit newsrooms, trade press, and local papers and TV stations — and never a press-release wire.">
        <input type="checkbox" id="reputableOnly"> Reputable sources only
      </label>
      <span class="muted" style="font-size:12.5px">{rep_count} of {total_count} headlines
      come from an outlet we can place.</span>
    </div>
    <div class="row" style="justify-content:space-between">
      <span id="filterCount" class="muted"></span>
      <button id="resetFilters" class="btn ghost" style="padding:6px 12px;font-size:13px" type="button">Reset</button>
    </div>
  </div>

  <ul class="blog-list" id="newsList">{li_html}</ul>
  <p id="noResults" class="muted" style="display:none">No stories match those filters. Try a broader theme or clear the keyword.</p>
</section>

{videos_link}

<section>
  <p class="muted" style="margin-top:24px">Headlines are an automated news
  search, not endorsements — follow each link to the original outlet. State
  tags are auto-detected from the headline; a story may mention a state
  without being about that state.</p>
  <p class="muted"><strong>About the source labels.</strong> Outlets are
  matched against a published list of wire services, national and nonprofit
  newsrooms, and energy trade press; local papers and TV stations are
  recognised by broadcast call letters and masthead words. It is a label on
  the <em>publisher</em>, not a fact-check of the story. Most of the feed is
  unlabelled — that means we couldn't place the masthead, not that the
  reporting is bad. Press-release wires and syndication hosts (PR Newswire,
  GlobeNewswire, MSN, Yahoo Finance) and advocacy, think-tank, law-firm and
  campaign posts are the one call we do make: they are labelled, kept out of
  the ranked block and kept off state pages, because a press release or a
  position paper is somebody's own words wearing a newsroom's name. They
  still appear in the feed below — hiding them would misrepresent what the
  search actually returns.</p>
</section>

<script>
(function() {{
  var themeSel = document.getElementById('themeFilter');
  var stateSel = document.getElementById('stateFilter');
  var kw = document.getElementById('keywordFilter');
  var list = document.getElementById('newsList');
  var count = document.getElementById('filterCount');
  var none = document.getElementById('noResults');
  var reset = document.getElementById('resetFilters');
  var items = Array.prototype.slice.call(list.querySelectorAll('li'));

  var repOnly = document.getElementById('reputableOnly');
  var REPUTABLE = {reputable_js};

  function apply() {{
    var theme = themeSel.value;
    var state = stateSel.value;
    var kwVal = (kw.value || '').trim().toLowerCase();
    var repVal = repOnly.checked;
    var shown = 0;
    items.forEach(function(li) {{
      var states = (li.getAttribute('data-states') || '').split('|').filter(Boolean);
      var themes = (li.getAttribute('data-themes') || '').split('|').filter(Boolean);
      var text = li.textContent.toLowerCase();
      var match = (!theme || themes.indexOf(theme) !== -1)
                && (!state || states.indexOf(state) !== -1)
                && (!repVal || REPUTABLE.indexOf(li.getAttribute('data-tier')) !== -1)
                && (!kwVal || text.indexOf(kwVal) !== -1);
      li.style.display = match ? '' : 'none';
      if (match) shown++;
    }});
    var parts = [];
    if (theme || state || kwVal || repVal) {{
      parts.push(shown + ' stor' + (shown === 1 ? 'y' : 'ies'));
      if (theme) parts.push('theme: ' + theme);
      if (state) parts.push('state: ' + state);
      if (repVal) parts.push('reputable sources');
      if (kwVal) parts.push('"' + kwVal + '"');
      count.textContent = parts.join(' · ');
    }} else {{
      count.textContent = items.length + ' items · newest first';
    }}
    none.style.display = ((theme || state || kwVal || repVal) && shown === 0) ? '' : 'none';
    // Persist theme/state/keyword/source filter to URL for shareable links.
    var qs = new URLSearchParams();
    if (theme) qs.set('theme', theme);
    if (state) qs.set('state', state);
    if (repVal) qs.set('sources', 'reputable');
    if (kwVal) qs.set('q', kwVal);
    var qStr = qs.toString();
    history.replaceState(null, '', qStr ? ('?' + qStr) : location.pathname);
  }}

  themeSel.addEventListener('change', apply);
  stateSel.addEventListener('change', apply);
  repOnly.addEventListener('change', apply);
  kw.addEventListener('input', apply);

  // Click a chip to filter by that theme/state. Only sets the filter if the
  // value is a real <select> option (theme/state chips always are).
  function setSelect(sel, val) {{
    var ok = Array.prototype.some.call(sel.options, function(o) {{ return o.value === val; }});
    if (ok) sel.value = val;
    return ok;
  }}
  list.addEventListener('click', function(e) {{
    var btn = e.target.closest('.tag-btn');
    if (!btn) return;
    e.preventDefault();
    var changed = false;
    if (btn.hasAttribute('data-filter-theme')) {{
      changed = setSelect(themeSel, btn.getAttribute('data-filter-theme'));
    }} else if (btn.hasAttribute('data-filter-state')) {{
      changed = setSelect(stateSel, btn.getAttribute('data-filter-state'));
    }}
    if (changed) {{
      apply();
      var browse = document.getElementById('browse');
      if (browse) browse.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }}
  }});
  reset.addEventListener('click', function() {{
    themeSel.value = '';
    stateSel.value = '';
    repOnly.checked = false;
    kw.value = '';
    apply();
  }});

  // Restore filters from URL (?theme=…&state=…&q=…)
  var q = new URLSearchParams(location.search);
  if (q.get('theme')) themeSel.value = q.get('theme');
  if (q.get('state')) stateSel.value = q.get('state');
  if (q.get('q')) kw.value = q.get('q');
  apply();
}})();
</script>
"""
    return page(
        "News — data center headlines by state — AI GridWatch",
        "Latest community-impact data center news — noise, water, rate hikes, "
        "moratoriums, lawsuits — updated regularly and filterable by state.",
        body, f"{SITE_URL}/news/", depth=1,
        jsonld=_breadcrumb(("Home", SITE_URL), ("News", f"{SITE_URL}/news/")))


def _fmt_news_date(iso):
    """'%b %-d, %Y' for an ISO date, or '' when absent/unparseable."""
    if not iso:
        return ""
    try:
        import datetime as _dt
        return _dt.datetime.fromisoformat(iso).strftime("%b %-d, %Y")
    except Exception:                                             # noqa: BLE001
        return ""


def _video_card_html(v):
    """One YouTube result as a linked card. Shared by the videos page.

    data-states drives the client-side state filter; a missing video_id (Google
    News wraps the URL so the id isn't always extractable) falls back to a play
    glyph rather than a broken thumbnail."""
    vid = v.get("video_id", "")
    thumb = f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg' if vid else ""
    placeholder = (
        '<div style="width:100%;aspect-ratio:16/9;background:'
        'linear-gradient(135deg,#1a1f2e,#2d1a3d);display:flex;'
        'align-items:center;justify-content:center;font-size:42px;'
        'color:#ff4136">&#9654;</div>')
    states = v.get("states", [])
    data_states = esc("|".join(states)) if states else ""
    chips = " ".join(
        f'<span class="tag tag-btn" role="button" tabindex="0" '
        f'data-filter-state="{esc(st)}" '
        f'title="Filter videos by state: {esc(st)}">{esc(st)}</span>'
        for st in states)
    meta = " · ".join(x for x in (v.get("source", ""),
                                  _fmt_news_date(v.get("published_iso", ""))) if x)
    img = (f'<img src={thumb!r} alt="{esc(v.get("title", ""))}" loading="lazy" style="width:100%;'
           f'display:block;aspect-ratio:16/9;object-fit:cover">') if thumb else placeholder
    return (
        f'<a class="video-card" data-states="{data_states}" '
        f'href="{esc(v["link"])}" rel="nofollow noopener" target="_blank" '
        f'style="display:block;border:1px solid var(--border-subtle);'
        f'border-radius:12px;overflow:hidden;text-decoration:none;color:inherit">'
        f'{img}'
        f'<div style="padding:12px 14px">'
        f'<div class="post-meta" style="font-size:12px;opacity:0.75">{esc(meta)}'
        f'{_source_badge_html(v.get("source", ""))}</div>'
        f'<div style="font-weight:600;margin:4px 0 6px;line-height:1.3">'
        f'{esc(v["title"])}</div>'
        f'{"<div class=\"tags\">" + chips + "</div>" if chips else ""}'
        f'</div></a>')


def build_videos_page(videos, fetched_at):
    """Standalone video coverage, split out from the news feed so headlines
    and watchable segments each get their own page. Two sections: segments
    the Google News video search found (publisher unknown — see
    _video_category) and the curated channel feeds. Filterable by state;
    deep-linkable with ?state=."""
    videos = videos or []
    back = ('<p class="muted"><a href="news/">&larr; Back to news headlines</a></p>')

    if not videos:
        body = f"""
<header>
  <div class="kicker">Videos</div>
  <h1>Watch: data center video coverage</h1>
  <p class="sub">No videos available right now.</p>
</header>
{back}
<section><p class="muted">The video feed couldn't be fetched during this
build. Try again shortly, or read the <a href="news/">news headlines</a>.</p></section>
"""
        return page("Videos — data center coverage — AI GridWatch",
                    "Video coverage of data center and grid issues — TV "
                    "segments plus curated channels, filterable by state.",
                    body, f"{SITE_URL}/videos", depth=0)

    covered = sorted({st for v in videos for st in v.get("states", [])})
    state_options = '<option value="">All states</option>' + "".join(
        f'<option value="{esc(st)}">{esc(st)}</option>' for st in covered)
    news_vids = [v for v in videos if _video_category(v) == "news"][:48]
    indie_vids = [v for v in videos if _video_category(v) != "news"][:48]
    news_cards = "".join(_video_card_html(v) for v in news_vids)
    indie_cards = "".join(_video_card_html(v) for v in indie_vids)
    channel_names = ", ".join(esc(n) for n, _ in VIDEO_CHANNELS)

    import datetime as _dt
    try:
        fetched_display = _dt.datetime.fromisoformat(fetched_at).strftime("%b %-d, %Y %H:%M UTC")
    except Exception:                                             # noqa: BLE001
        fetched_display = fetched_at

    body = f"""
<header>
  <div class="kicker">Videos</div>
  <h1>Watch: data center video coverage</h1>
  <p class="sub">Explainers and reporting on data centers, the grid, water,
  and local fights — TV and outlet segments surfaced by the automated news
  search, plus independent creators, advocacy groups, and community uploads
  from channels we follow directly. Filtered to data-center / grid topics by
  title.</p>
  <p class="muted">Unlike the <a href="news/">headline feed</a>, these carry no
  source labels: Google reports the publisher of every YouTube result as just
  "YouTube", so there is no masthead to place. The curated channel list below
  is the only publisher claim on this page.</p>
  <p class="muted">Last updated {esc(fetched_display)} · <a href="news/">News headlines &rarr;</a></p>
</header>

<style>
.vid-controls {{ display:flex; gap:14px; flex-wrap:wrap; align-items:center;
  margin:14px 0 18px; background:var(--card); border:1px solid var(--rule);
  border-radius:12px; padding:14px 16px; }}
.vid-controls label {{ font-size:13.5px; color:var(--muted); display:flex;
  gap:6px; align-items:center; }}
.vid-controls select {{ padding:7px 11px; border-radius:8px;
  border:1px solid var(--rule); background:var(--tint);
  color:var(--ink); font-size:14px; min-width:180px; }}
.video-grid {{ display:grid;
  grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:16px; }}
</style>

<div class="vid-controls">
  <label>State
    <select id="vidStateFilter">{state_options}</select>
  </label>
  <span id="vidCount" class="muted"></span>
</div>

<section class="video-section" id="videos">
  <h2>From the news search</h2>
  <p class="muted">TV segments and outlet uploads surfaced by the automated
  news search — mostly local stations covering hearings, moratoriums, and
  rate fights.</p>
  <div class="video-grid">{news_cards}</div>
</section>

<section class="video-section" id="community-videos">
  <h2>Beyond the newsrooms</h2>
  <p class="muted">Independent creators and advocacy channels we follow
  directly — {channel_names} — voices the news search misses.</p>
  <div class="video-grid">{indie_cards}</div>
</section>

<p id="noVideos" class="muted" style="display:none;margin-top:16px">
  No videos tagged for that state yet.</p>

<section>
  <p class="muted" style="margin-top:24px">Video results are automated — a
  channel-restricted news search plus feeds from a curated set of independent
  channels — not endorsements. Follow each link to the original video. State
  tags are auto-detected and may be approximate.</p>
</section>

<script>
(function() {{
  var sel = document.getElementById('vidStateFilter');
  var count = document.getElementById('vidCount');
  var none = document.getElementById('noVideos');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.video-card'));
  var sections = Array.prototype.slice.call(document.querySelectorAll('.video-section'));
  function apply() {{
    var state = sel.value;
    var shown = 0;
    cards.forEach(function(c) {{
      var states = (c.getAttribute('data-states') || '').split('|').filter(Boolean);
      var match = !state || states.indexOf(state) !== -1;
      c.style.display = match ? '' : 'none';
      if (match) shown++;
    }});
    sections.forEach(function(s) {{
      var visible = s.querySelectorAll('.video-card').length &&
        Array.prototype.some.call(s.querySelectorAll('.video-card'), function(c) {{
          return c.style.display !== 'none';
        }});
      s.style.display = visible ? '' : 'none';
    }});
    count.textContent = state ? (shown + ' video' + (shown === 1 ? '' : 's') + ' · ' + state)
                              : (cards.length + ' videos');
    none.style.display = (state && shown === 0) ? '' : 'none';
    history.replaceState(null, '', state ? ('?state=' + encodeURIComponent(state)) : location.pathname);
  }}
  sel.addEventListener('change', apply);

  // Click a state chip inside a card to filter by that state, without
  // following the card's link. Chips are spans (nesting a button in the
  // card's <a> is invalid HTML), so wire click + keyboard by hand.
  function chipFilter(chip) {{
    var val = chip.getAttribute('data-filter-state');
    var ok = Array.prototype.some.call(sel.options, function(o) {{ return o.value === val; }});
    if (!ok) return;
    sel.value = val;
    apply();
    window.scrollTo({{ top: 0, behavior: 'smooth' }});
  }}
  document.addEventListener('click', function(e) {{
    var chip = e.target.closest('.tag-btn[data-filter-state]');
    if (!chip) return;
    e.preventDefault();
    e.stopPropagation();
    chipFilter(chip);
  }});
  document.addEventListener('keydown', function(e) {{
    if (e.key !== 'Enter' && e.key !== ' ') return;
    var chip = e.target.closest && e.target.closest('.tag-btn[data-filter-state]');
    if (!chip) return;
    e.preventDefault();
    chipFilter(chip);
  }});

  var q = new URLSearchParams(location.search);
  if (q.get('state')) sel.value = q.get('state');
  apply();
}})();
</script>
"""
    return page(
        "Videos — data center coverage by state — AI GridWatch",
        "Video coverage of data center and grid issues — newsroom segments "
        "plus independent creators and community uploads, filterable by state.",
        body, f"{SITE_URL}/videos", depth=0,
        jsonld=_breadcrumb(("Home", SITE_URL), ("Videos", f"{SITE_URL}/videos")))


def build_news_rss(items, fetched_at):
    parts = []
    for it in items[:40]:
        pub_raw = it.get("published", "").strip()
        # Use the raw RFC-822 date from Google News if present.
        pub_field = f"<pubDate>{esc(pub_raw)}</pubDate>" if pub_raw else ""
        parts.append(
            "    <item>\n"
            f"      <title>{esc(it['title'])}</title>\n"
            f"      <link>{esc(it['link'])}</link>\n"
            f"      <guid isPermaLink=\"true\">{esc(it['link'])}</guid>\n"
            f"      {pub_field}\n"
            f"      <source>{esc(it.get('source', ''))}</source>\n"
            f"      <description>{esc(it['title'])} — {esc(it.get('source', ''))}</description>\n"
            "    </item>\n")
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
            f'<channel>\n'
            f'  <title>AI GridWatch — Data Center News</title>\n'
            f'  <link>{SITE_URL}/news/</link>\n'
            f'  <description>Community-impact data center news: noise, water, '
            f'rate hikes, moratoriums, lawsuits.</description>\n'
            f'  <language>en-US</language>\n'
            f'  <atom:link href="{SITE_URL}/news/feed.xml" rel="self" '
            f'type="application/rss+xml"/>\n'
            f'{"".join(parts)}'
            f'</channel>\n</rss>\n')


def build_blog_index():
    posts = _sorted_posts()
    # Collect the set of states that actually appear in at least one post so
    # the dropdown doesn't offer states with zero results.
    covered_states = sorted({st for s in posts for st in _post_states(s)})
    state_options = '<option value="">All states</option>' + "".join(
        f'<option value="{esc(st)}">{esc(st)}</option>' for st in covered_states)
    # Subject reuses each post's hero-art theme rather than its raw tags —
    # tags run 8-12 per post and are mostly one-off (a proper noun like "TCEQ"
    # or "Pecos County"), which makes a hopeless dropdown. Art theme is
    # already exactly one per post and names a real subject ("Ratepayer
    # impact", "Moratorium", "Water draw"), so it doubles as the topic
    # taxonomy for free.
    covered_subjects = sorted({theme_for(s) for s in posts},
                              key=lambda k: ART_THEMES[k][0])
    subject_options = '<option value="">All subjects</option>' + "".join(
        f'<option value="{esc(k)}">{esc(ART_THEMES[k][0])}</option>'
        for k in covered_subjects)
    items = ""
    for s in posts:
        title_clean = s["title"].replace("\\$", "$")
        summary_clean = s["summary"].replace("\\$", "$")
        states = _post_states(s)
        subject = theme_for(s)
        data_states = esc("|".join(states)) if states else ""
        state_chips = " ".join(
            f'<button type="button" class="tag tag-btn" '
            f'data-filter-state="{esc(st)}" '
            f'title="Filter by state: {esc(st)}">{esc(st)}</button>'
            for st in states)
        subject_chip = (
            f'<button type="button" class="tag tag-theme tag-btn" '
            f'data-filter-subject="{esc(subject)}" '
            f'title="Filter by subject: {esc(ART_THEMES[subject][0])}">'
            f'{esc(ART_THEMES[subject][0])}</button>')
        # uid must be unique per document — every post's art lives in this one
        # page, and duplicate gradient ids would all resolve to the first.
        thumb = art_svg(s, cls="thumb", uid=f"t-{s['id']}")
        items += (
            f'<li class="has-art" data-states="{data_states}" data-subject="{esc(subject)}">'
            f'<a href="{s["id"]}.html" aria-hidden="true" tabindex="-1">{thumb}</a>'
            f'<div>'
            f'<div class="post-meta">{s["date"].strftime("%b %-d, %Y")}</div>'
            f'<h3><a href="{s["id"]}.html">{esc(title_clean)}</a></h3>'
            f'<p class="summary">{esc(summary_clean)}</p>'
            f'<div class="tags" style="margin-top:6px">{subject_chip}{state_chips}</div>'
            f'</div></li>\n'
        )
    body = f"""
<header>
  <div class="kicker">Blog</div>
  <h1>Analysis &amp; explainers</h1>
  <p class="sub">Deep dives on the forces shaping data center development —
  capacity markets, moratoriums, corporate strategy, and the numbers behind
  your electric bill.</p>
</header>
<section>
  <div class="filter-bar" style="display:flex;gap:12px;align-items:center;margin-bottom:16px;flex-wrap:wrap">
    <label for="subjectFilter" style="font-weight:600">Filter by subject:</label>
    <select id="subjectFilter" style="padding:8px 12px;border-radius:8px;border:1px solid #ccc;font-size:15px;background:inherit;color:inherit">{subject_options}</select>
    <label for="stateFilter" style="font-weight:600">Filter by state:</label>
    <select id="stateFilter" style="padding:8px 12px;border-radius:8px;border:1px solid #ccc;font-size:15px;background:inherit;color:inherit">{state_options}</select>
    <span id="filterCount" class="muted"></span>
  </div>
  <ul class="blog-list" id="blogList">{items}</ul>
  <p id="noResults" class="muted" style="display:none">No posts match those filters yet.</p>
</section>
<style>.tag-theme {{ background:rgba(45,212,191,.14); color:var(--teal);
  border:1px solid rgba(45,212,191,.28); }}</style>
<script>
(function() {{
  var subjectSel = document.getElementById('subjectFilter');
  var stateSel = document.getElementById('stateFilter');
  var list = document.getElementById('blogList');
  var count = document.getElementById('filterCount');
  var none = document.getElementById('noResults');
  var items = Array.prototype.slice.call(list.querySelectorAll('li'));
  function apply() {{
    var subject = subjectSel.value;
    var state = stateSel.value;
    var shown = 0;
    items.forEach(function(li) {{
      var states = (li.getAttribute('data-states') || '').split('|').filter(Boolean);
      var match = (!subject || li.getAttribute('data-subject') === subject)
                && (!state || states.indexOf(state) !== -1);
      li.style.display = match ? '' : 'none';
      if (match) shown++;
    }});
    var parts = [];
    if (subject || state) {{
      parts.push(shown + ' post' + (shown === 1 ? '' : 's'));
      if (subject) parts.push(subjectSel.options[subjectSel.selectedIndex].text);
      if (state) parts.push(state);
      count.textContent = parts.join(' · ');
    }} else {{
      count.textContent = '';
    }}
    none.style.display = ((subject || state) && shown === 0) ? '' : 'none';
    var qs = new URLSearchParams();
    if (subject) qs.set('subject', subject);
    if (state) qs.set('state', state);
    var qStr = qs.toString();
    history.replaceState(null, '', qStr ? ('?' + qStr) : location.pathname);
  }}
  subjectSel.addEventListener('change', apply);
  stateSel.addEventListener('change', apply);

  // Click a chip to set the matching filter.
  function setSelect(sel, val) {{
    var ok = Array.prototype.some.call(sel.options, function(o) {{ return o.value === val; }});
    if (ok) sel.value = val;
    return ok;
  }}
  list.addEventListener('click', function(e) {{
    var btn = e.target.closest('.tag-btn');
    if (!btn) return;
    e.preventDefault();
    var changed = false;
    if (btn.hasAttribute('data-filter-subject')) {{
      changed = setSelect(subjectSel, btn.getAttribute('data-filter-subject'));
    }} else if (btn.hasAttribute('data-filter-state')) {{
      changed = setSelect(stateSel, btn.getAttribute('data-filter-state'));
    }}
    if (changed) {{
      apply();
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }}
  }});

  var q = new URLSearchParams(location.search);
  if (q.get('subject')) subjectSel.value = q.get('subject');
  if (q.get('state')) stateSel.value = q.get('state');
  apply();
}})();
</script>
"""
    return page(
        "Data center blog: analysis & explainers — AI GridWatch",
        "Analysis and explainers on data center development, grid impact, "
        "electric bills, water use and community advocacy from AI GridWatch.",
        body, f"{SITE_URL}/blog/", depth=1,
        jsonld=_breadcrumb(("Home", SITE_URL), ("Blog", f"{SITE_URL}/blog/")))


def _concession_form():
    """Inline 'Report a concession' Formspree form for blog posts."""
    if not FORMSPREE_SUBMIT_ID:
        return ""
    operator_options = "".join(
        f'<option value="{esc(op)}">{esc(op)}</option>'
        for op in sorted(COMPANY_CONCESSIONS))
    return f"""<div class="submit-box" id="report-concession">
  <h3 style="color:var(--teal);margin:0 0 8px;font-size:18px">
    Report a negotiation outcome</h3>
  <p style="color:var(--muted);font-size:14px;margin:0 0 14px">
    Has your community negotiated binding terms with a data center developer?
    Every documented concession makes the next community's ask stronger.</p>
  <form action="https://formspree.io/f/{FORMSPREE_SUBMIT_ID}" method="POST">
    <input type="hidden" name="_subject" value="Concession report via GridWatch blog">
    <input type="hidden" name="source" value="blog-concession-form">
    <div class="row2">
      <div>
        <label for="con-operator">Developer / operator</label>
        <select id="con-operator" name="operator" required>
          <option value="">Select&hellip;</option>
          {operator_options}
          <option value="Other">Other (specify below)</option>
        </select>
      </div>
      <div>
        <label for="con-location">City / county, state</label>
        <input id="con-location" name="location" required
               placeholder="e.g. Prince William County, VA">
      </div>
    </div>
    <label for="con-what">What terms were won?</label>
    <textarea id="con-what" name="concession" required
              placeholder="Water cap, noise limit, payment-in-lieu, decommissioning bond, hiring commitment&hellip;"></textarea>
    <label for="con-source">Link to source (agreement, news article, meeting minutes)</label>
    <input id="con-source" name="source_url" type="url"
           placeholder="A public link helps us verify and cite the outcome">
    <p class="hint">County meeting minutes, local news articles, and recorded
    agreements work best. We won't publish without a verifiable source.</p>
    <div class="row2">
      <div>
        <label for="con-year">Year negotiated</label>
        <input id="con-year" name="year" type="text"
               placeholder="e.g. 2025">
      </div>
      <div>
        <label for="con-email">Your email (optional)</label>
        <input id="con-email" name="email" type="email"
               placeholder="So we can follow up">
      </div>
    </div>
    <button type="submit">Submit concession report</button>
  </form>
</div>"""


def build_blog_post(story, prev_post, next_post):
    title_clean = story["title"].replace("\\$", "$")
    summary_clean = story["summary"].replace("\\$", "$")
    body_html = _md_to_html(story["body"])
    body_html = body_html.replace("{{CONCESSION_FORM}}", _concession_form())
    tags_html = " ".join(
        f'<span class="tag">{esc(t)}</span>' for t in story.get("tags", []))

    nav = '<div class="post-nav">'
    if prev_post:
        prev_title = prev_post["title"].replace("\\$", "$")
        nav += (f'<a href="{prev_post["id"]}.html">'
                f'<span class="dir">&larr; Previous</span>'
                f'{esc(prev_title)}</a>')
    else:
        nav += "<span></span>"
    if next_post:
        next_title = next_post["title"].replace("\\$", "$")
        nav += (f'<a href="{next_post["id"]}.html" style="text-align:right">'
                f'<span class="dir">Next &rarr;</span>'
                f'{esc(next_title)}</a>')
    else:
        nav += "<span></span>"
    nav += "</div>"

    body = f"""
<header>
  <div class="kicker">Blog</div>
  <h1>{esc(title_clean)}</h1>
  <div class="post-meta">{story["date"].strftime("%b %-d, %Y")}
  &middot; {esc(story["author"])}</div>
  <div class="tags">{tags_html}</div>
  <p class="sub">{esc(summary_clean)}</p>
</header>
{art_svg(story, cls="post-art")}
<section class="prose">
  {body_html}
</section>
{nav}
"""
    og_extra = (
        f'<meta property="article:published_time" '
        f'content="{story["date"].isoformat()}">\n'
        f'<meta property="article:author" content="{esc(story["author"])}">')
    # Headlines here run 70-130 chars, so the SERP <title> takes the
    # hand-written `seo_title` (<= 60 chars, keyword first) when a story has
    # one, and drops the site suffix rather than let _seo_clip() cut the
    # headline mid-sentence. The full headline still goes to og:title and h1.
    seo_title = story.get("seo_title", title_clean).replace("\\$", "$")
    page_title = f"{seo_title} — AI GridWatch"
    if len(page_title) > 60:
        page_title = seo_title
    return page(
        page_title,
        summary_clean,
        body, f"{SITE_URL}/blog/{story['id']}", depth=1,
        og_type="article", og_extra=og_extra,
        jsonld=[
            _breadcrumb(("Home", SITE_URL), ("Blog", f"{SITE_URL}/blog/"), (title_clean, f"{SITE_URL}/blog/{story['id']}")),
            _article_schema(title_clean, summary_clean, f"{SITE_URL}/blog/{story['id']}", story["date"].isoformat(), story["author"]),
        ])


_START_HERE_HTML = r"""
<style>
  .wiz select,.wiz input[type=text],.wiz input[type=date],
  .wiz input[type=time],.wiz textarea{
    background:var(--card);color:var(--ink);border:1px solid var(--rule);
    border-radius:8px;padding:9px 12px;font-size:15px;width:100%;
    font-family:inherit}
  .wiz textarea{min-height:150px;line-height:1.5;resize:vertical}
  /* Make the native calendar/clock picker obvious on the dark theme and let
     a click anywhere in the field open it (see the showPicker wiring in JS). */
  .wiz input[type=date],.wiz input[type=time]{cursor:pointer}
  .wiz input[type=date]::-webkit-calendar-picker-indicator,
  .wiz input[type=time]::-webkit-calendar-picker-indicator{
    filter:invert(1) brightness(1.7);opacity:.85;cursor:pointer;
    font-size:1.1em}
  .wiz label.fld{display:block;font-size:13px;color:var(--muted);
    margin:0 0 5px;font-weight:600}
  .wiz .row{display:grid;gap:16px;grid-template-columns:1fr;margin:0 0 4px}
  @media(min-width:640px){.wiz .row.two{grid-template-columns:1fr 1fr}}
  .wiz .step{background:var(--card);border:1px solid var(--rule);
    border-radius:16px;padding:22px;margin:20px 0}
  .wiz .step>h2{border:0;padding:0;margin:0 0 4px;color:var(--ink);font-size:19px}
  .wiz .steptag{color:var(--teal);font-weight:700;font-size:12px;
    letter-spacing:.1em;text-transform:uppercase}
  .wiz .btn2{display:inline-flex;align-items:center;gap:6px;background:transparent;
    color:var(--teal);border:1px solid var(--teal);border-radius:8px;
    padding:8px 14px;font-size:14px;font-weight:600;cursor:pointer;
    font-family:inherit}
  .wiz .btn2.primary{background:var(--teal);color:#06251f;border-color:var(--teal)}
  .wiz .btn2:hover{filter:brightness(1.08)}
  .wiz .copyrow{display:flex;gap:10px;align-items:center;
    justify-content:space-between;margin:14px 0 4px;flex-wrap:wrap}
  .wiz .miniftr{font-size:12.5px;color:var(--muted);margin-top:6px}
  .wiz .lettercard{border:1px solid var(--rule);border-radius:10px;
    padding:14px;margin:12px 0}
  @media print{
    nav,footer,.skip,.wiz-noprint,#wiz-app{display:none !important}
    body,.wrap{background:#fff !important;color:#000 !important;
      max-width:none;padding:0}
    #wiz-print{display:block !important}
    #wiz-print pre{white-space:pre-wrap;word-break:break-word;
      font:12px/1.45 ui-monospace,"SFMono-Regular",Menlo,monospace;color:#000}
  }
  #wiz-print{display:none}
</style>
<div class="wiz" id="wiz-app">
  <header>
    <div class="kicker">Start here</div>
    <h1>A data center was proposed near me.</h1>
    <p class="sub">Five quick steps: your situation &rarr; who's behind it
    &rarr; what it costs you &rarr; what to do this week &rarr; a downloadable
    action pack for your next meeting. Free, sourced, and works without an
    account.</p>
  </header>

  <div class="step">
    <div class="steptag">Step 1</div>
    <h2>Your situation</h2>
    <div class="row two">
      <div><label class="fld" for="w-state">Your state</label>
        <select id="w-state"></select></div>
      <div><label class="fld" for="w-hearing">Next hearing or vote (if known)</label>
        <input type="date" id="w-hearing"></div>
    </div>
    <div class="row"><div>
      <label class="fld" for="w-stage">Where does the project stand?</label>
      <select id="w-stage"></select></div></div>
    <div id="w-state-info"></div>
  </div>

  <div class="step">
    <div class="steptag">Step 2</div>
    <h2>Who's really behind it</h2>
    <div class="row"><div>
      <label class="fld" for="w-who">Who's building it?</label>
      <select id="w-who"></select></div></div>
    <div id="w-llc-wrap" style="margin-top:14px;display:none">
      <label class="fld" for="w-llc">Name on the deed, permit, or utility filing</label>
      <input type="text" id="w-llc" placeholder="e.g. Jet Stream LLC, Greater Kudu LLC">
      <div id="w-llc-out" style="margin-top:12px"></div>
    </div>
    <div id="w-op-out" style="margin-top:12px"></div>
  </div>

  <div class="step">
    <div class="steptag">Step 3</div>
    <h2>What it will cost your community</h2>
    <div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
      <input type="range" id="w-mw" min="50" max="1000" value="200" step="50"
        style="flex:1;min-width:200px;accent-color:var(--teal)">
      <span id="w-mwlabel" style="font-size:26px;font-weight:700;color:var(--teal);min-width:92px">200 MW</span>
    </div>
    <p class="muted" style="margin:6px 0 0">If you only know acreage: a typical
    campus runs 50&ndash;100 MW per large building; mid-size campuses are
    200&ndash;500 MW.</p>
    <div class="stats" id="w-metrics"></div>
    <div id="w-benchmarks"></div>
    <div class="copyrow wiz-noprint">
      <div class="miniftr">Share this page with your numbers already filled in.</div>
      <button class="btn2" id="w-share" type="button">&#128279; Copy share link</button>
    </div>
    <div id="w-share-out" class="miniftr"></div>
  </div>

  <div class="step">
    <div class="steptag">Step 4</div>
    <h2 id="w-stage-h">What to do this week</h2>
    <div class="note info" id="w-stage-headline"></div>
    <div id="w-moves" style="margin-top:12px"></div>
    <div id="w-alerts"></div>
    <div id="w-mora"></div>
    <h3 style="margin:18px 0 4px;font-size:16px">Precedents worth citing</h3>
    <p class="muted">Open the source links before you quote one — a precedent
    you cannot cite is worse than none at all.</p>
    <div id="w-precedents"></div>
    <div id="w-puc" style="margin-top:14px"></div>
  </div>

  <div class="step">
    <div class="steptag">Step 5</div>
    <h2>Your action kit</h2>
    <p class="muted">Everything below is pre-filled with your numbers: a
    printable action pack (speech, letters, and outreach playbook),
    ready-to-paste social posts, and a one-page campaign website you can host
    for free.</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin:14px 0">
      <button class="btn2 primary" id="w-print" type="button">&#128424; Print / Save as PDF</button>
      <button class="btn2" id="w-txt" type="button">&#128196; Download action pack (.txt)</button>
    </div>
    <details class="more"><summary>&#127908; Your 2-minute public comment (pre-filled)</summary>
      <div class="copyrow">
        <div><span class="fld" style="display:inline">Language:</span>
          <label style="margin:0 10px 0 6px"><input type="radio" name="w-lang" value="en" checked> English</label>
          <label><input type="radio" name="w-lang" value="es"> Espa&ntilde;ol</label></div>
        <button class="btn2" type="button" data-copy="w-script-main">Copy</button>
      </div>
      <textarea id="w-script-main" readonly></textarea>
      <div id="w-script-topics" style="margin-top:10px"></div>
    </details>
    <details class="more"><summary>&#9993; Ready-to-send letters (records &middot; PUC &middot; council)</summary>
      <p class="muted">Replace the [BRACKETED] placeholders and send. All three
      are also in the action pack.</p>
      <div id="w-letters"></div>
    </details>
    <details class="more"><summary>&#128226; Post it &mdash; Nextdoor, Ring, Facebook &amp; more</summary>
      <p class="muted">Copy-paste posts with your numbers filled in &mdash;
      replace the [BRACKETS]. Then the platform playbook.</p>
      <div id="w-posts"></div>
      <div id="w-outreach" style="margin-top:10px"></div>
    </details>
    <h3 style="margin:20px 0 8px;font-size:16px">&#129706; Rally your neighbors</h3>
    <div class="row two">
      <div><label class="fld" for="w-meet-date">Meeting date &amp; time</label>
        <div style="display:flex;gap:8px">
          <input type="date" id="w-meet-date" style="flex:1" aria-label="Meeting date">
          <input type="time" id="w-meet-time" style="flex:0 0 44%" aria-label="Meeting time"></div></div>
      <div><label class="fld" for="w-meet-where">Location</label>
        <input type="text" id="w-meet-where" placeholder="Town Hall, 123 Main St"></div>
    </div>
    <details class="more"><summary>&#127760; Your campaign website (free to host)</summary>
      <p class="muted">A complete one-page site with your numbers baked in.
      Download <code>index.html</code>, then drag it onto
      <a href="https://app.netlify.com/drop" rel="nofollow">Netlify Drop</a> or
      GitHub Pages &mdash; both free &mdash; and share the link.</p>
      <div class="row two">
        <div><label class="fld" for="w-group">Group name</label>
          <input type="text" id="w-group" placeholder="Smith County Residents for Responsible Development"></div>
        <div><label class="fld" for="w-email">Contact email (shown on the site)</label>
          <input type="text" id="w-email" placeholder="ourgroup@gmail.com"></div>
      </div>
      <button class="btn2" id="w-site" type="button" style="margin-top:12px">&#127760; Download your site (index.html)</button>
    </details>
  </div>

  <section>
    <h2>Go deeper</h2>
    <p><a class="btn" href="cba-clauses.html">Model CBA clauses &rarr;</a>
    <a class="btn ghost" href="hearing-questions.html">Hearing questions</a>
    <a class="btn ghost" href="impact.html">Full impact calculator</a>
    <a class="btn ghost" href="bills.html">How this hits your bill</a></p>
  </section>
</div>
<div id="wiz-print"><pre id="wiz-print-pre"></pre></div>
"""


_START_HERE_JS = r"""
(function(){
var D = __DATA__;
var UNKNOWN_UI = "I don't know — I only have an LLC or company name from a filing";
var UNKNOWN_BRIEF = "Unknown / not listed";
var opNames = D.operators.map(function(o){return o.operator;});
var stageKeys = Object.keys(D.stages);

function $(id){return document.getElementById(id);}
function esc(s){var d=document.createElement('div');d.textContent=(s==null?'':String(s));return d.innerHTML;}
function c0(n){return Math.round(n).toLocaleString('en-US');}
function d1(n){return n.toFixed(1);}
function r0(n){return String(Math.round(n));}
function uniq(a){var o=[];a.forEach(function(x){if(o.indexOf(x)<0)o.push(x);});return o;}
function dl(name,text,mime){var b=new Blob([text],{type:mime||'text/plain;charset=utf-8'});
  var u=URL.createObjectURL(b);var a=document.createElement('a');a.href=u;a.download=name;
  document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u);},1500);}

// ---- impact model (src/impact_model.py) ------------------------------- //
function estimateImpact(mw, state){
  var p = D.profiles[state] || {rate:0.12, gco2:400, water_stress:'medium'};
  var PUE=1.12, WG=2.0, HOME=10500, INV=2000000, DIV=0.02;
  var wmult = (D.waterMult && D.waterMult[p.water_stress]) || 1.0;
  var kwh = mw*8760*1.0*PUE*1000, mwh = kwh/1000, invMusd = mw*INV/1e6;
  return {annual_twh:mwh/1e6, annual_mwh:mwh, annual_water_mgal:kwh*WG*wmult/1e6,
    annual_co2_t:mwh*p.gco2/1e6, homes_equiv:kwh/HOME, investment_musd:invMusd,
    data_dividend_usd:invMusd*1e6*DIV, rate:p.rate, gco2:p.gco2,
    water_stress:p.water_stress};
}
function billPerHome(mw){return mw*2000000/5e6/20;}

// ---- comment scripts (src/scripts_letters.py) ------------------------- //
// The Dalles / Groton precedent lines match the verified MORATORIUM_OUTCOMES
// registry: ~$28.5M water funding (no cap) and a 12,500 sq ft size cap.
function commentScripts(state, mw, imp, bill, operator, lang){
  var homes=c0(imp.homes_equiv), twh=d1(imp.annual_twh), water=c0(imp.annual_water_mgal),
      b=r0(bill), cba=d1(imp.data_dividend_usd/1e6), bond=d1(mw*10000/1e6);
  var known = operator!==UNKNOWN_BRIEF;
  if(lang==='es'){
    var oc = known?(' respaldado por '+operator):'';
    var main =
      'Buenas noches. Me llamo ____________ y vivo en esta comunidad.\n\n'+
      'Estoy aquí por el centro de datos de '+mw+' MW que se propone'+oc+'. Tres números merecen su atención esta noche.\n\n'+
      'Primero, la electricidad. A plena capacidad, esta sola instalación consumiría unos '+twh+' TWh al año — tanta electricidad como '+homes+' hogares.\n\n'+
      'Segundo, el agua: aproximadamente '+water+' millones de galones al año para enfriamiento.\n\n'+
      'Tercero, el costo. Si esta junta no exige que el desarrollador pague las mejoras de la red eléctrica, terminarán en nuestras facturas — cerca de $'+b+' por hogar al año.\n\n'+
      'Las comunidades que se organizaron lograron protecciones reales: The Dalles obtuvo de Google unos $28.5 millones para su sistema de agua; Groton hizo de un límite de 12,500 pies cuadrados por edificio una condición de zonificación.\n\n'+
      'No pedimos que rechacen el desarrollo. Pedimos condiciones: (1) un acuerdo de beneficios comunitarios vinculante de al menos $'+cba+' millones al año; (2) que el desarrollador pague el 100% de las mejoras de la red; (3) límites de agua exigibles y reportes públicos.\n\n'+
      'Una aprobación sin condiciones es un subsidio. Por favor, no firmen nuestros nombres en él. Gracias.';
    var topics=[
      ['Tarifas eléctricas','Soy cliente residencial. Las mejoras de red para una instalación de '+mw+' MW cuestan millones, y sin una orden de esta junta se reparten entre todos nosotros — unos $'+b+' por hogar al año. Pido una sola condición: que el desarrollador pague el 100% de las mejoras que causa. Eso es causalidad de costos, y otros estados ya lo exigen.'],
      ['Agua','Esta instalación evaporaría unos '+water+' millones de galones al año. Pido tres condiciones: un límite de agua exigible en el permiso, medición pública trimestral, y que la expansión requiera nueva aprobación. En The Dalles, Google pagó unos $28.5 millones en infraestructura de agua — nosotros no deberíamos aceptar menos transparencia.'],
      ['Responsabilidad','¿Qué pasa si esta instalación cierra en diez años? Pido una fianza de desmantelamiento de $'+bond+' millones como condición del permiso, y un acuerdo de beneficios comunitarios vinculante — no una carta de intención — de al menos $'+cba+' millones al año. Si el proyecto es tan bueno como dicen, ponerlo por escrito no debería ser un problema.']
    ];
    return {main:main, topics:topics};
  }
  var oc = known?(' backed by '+operator):'';
  var main =
    'Good evening. My name is ____________, and I live in this community.\n\n'+
    "I'm here about the proposed "+mw+' MW data center'+oc+'. Three numbers deserve your attention tonight.\n\n'+
    'First, electricity. At full build-out this single facility would draw about '+twh+' TWh a year — as much electricity as '+homes+' homes.\n\n'+
    'Second, water: roughly '+water+' million gallons a year for cooling.\n\n'+
    'Third, cost. Unless this board requires the developer to pay for grid upgrades, they land on our bills — about $'+b+' per household per year.\n\n'+
    'Communities that organized won real protections: The Dalles got about $28.5 million in water-system funding from Google; Groton, CT capped data-center buildings at 12,500 sq ft as a zoning condition after a one-year moratorium.\n\n'+
    'We are not asking you to reject growth. We are asking you to attach conditions: (1) a binding community benefit agreement of at least $'+cba+' million per year; (2) the developer pays 100% of grid upgrades; (3) enforceable water caps with public reporting.\n\n'+
    "Approval without conditions is a subsidy. Please don't sign our names to it. Thank you.";
  var topics=[
    ['Electric rates',"I'm a residential ratepayer. Grid upgrades for a "+mw+' MW facility cost millions, and without an order from this board they are spread across all of us — about $'+b+' per household per year. I’m asking for one condition: the developer pays 100% of the upgrades it causes. That’s cost causation, and other states already require it.'],
    ['Water','This facility would evaporate roughly '+water+' million gallons a year. I’m asking for three conditions: an enforceable water cap in the permit, quarterly public metering, and re-approval before any expansion. The Dalles got about $28.5 million of water infrastructure from Google — we should not accept less transparency.'],
    ['Accountability','What happens if this facility closes in ten years? I’m asking for a $'+bond+' million decommissioning bond as a permit condition, and a binding community benefit agreement — not a letter of intent — of at least $'+cba+' million per year. If the project is as good as promised, putting it in writing should be no problem.']
  ];
  return {main:main, topics:topics};
}

// ---- letters (src/scripts_letters.py) --------------------------------- //
function letters(state, operator, mw, pucName, pucComplaint){
  var opRef = operator===UNKNOWN_BRIEF ? 'the proposed data center development'
    : 'the proposed '+operator+' data center development';
  var records = {title:'Public records request — planning department',
    to:'Records Officer, [Town/County] Planning Department',
    re:'Public records request — '+opRef,
    body:'To whom it may concern:\n\nUnder '+state+"'s public records law, I request copies of the following records from the past 24 months:\n\n"+
      '1. All applications, site plans, studies, and permits referencing [PARCEL NUMBER / LLC NAME / PROJECT NAME];\n'+
      '2. Minutes, notes, presentations, or correspondence from any pre-application or economic-development meetings concerning a data center or large electric load;\n'+
      '3. Any water or sewer will-serve letters, capacity studies, or utility correspondence for the parcel(s) above;\n'+
      '4. Any proposed or executed tax abatement, incentive, or non-disclosure agreements related to the project.\n\n'+
      'I ask that fees be waived because this request concerns a matter of significant public interest and is not for commercial use. If any portion of this request is denied, please cite the specific statutory exemption and release all segregable portions.\n\n'+
      'Please confirm receipt of this request and the expected response date.\n\nSincerely,\n[NAME]\n[STREET ADDRESS]\n[EMAIL / PHONE]'};
  var puc = {title:'Inquiry to your public utility commission', to:pucName,
    re:'Large-load interconnection inquiry — '+opRef+' (approx. '+mw+' MW)',
    body:'Dear Commission staff:\n\nI am a residential ratepayer in [CITY/COUNTY], '+state+'. A data center of approximately '+mw+' MW has been proposed in my community, and I request the Commission’s help with the following:\n\n'+
      '1. Has any utility filed a large-load interconnection request, special contract, or will-serve commitment that would serve this project? If so, please provide docket numbers.\n'+
      '2. Has a residential rate impact analysis been performed for the associated transmission and distribution upgrades?\n'+
      '3. What is the procedure for residents to intervene or comment in any related proceeding, and what are the current deadlines?\n\n'+
      'I would appreciate a response in writing. Thank you for your assistance.\n\nSincerely,\n[NAME]\n[STREET ADDRESS]\n[EMAIL / PHONE]\n\n(Consumer complaint portal, for reference: '+pucComplaint+')'};
  var council = {title:'Public comment letter — council / board',
    to:'[Council members / Planning board], [Town/County]',
    re:'Conditions requested before any approval of '+opRef,
    body:'Dear members of the board:\n\nI am writing about the proposed '+mw+' MW data center. I am not asking you to reject growth — I am asking you to attach binding conditions before any approval, as other communities have successfully done:\n\n'+
      '1. A community benefit agreement, recorded as a condition of approval rather than a side letter;\n'+
      '2. Cost causation: the developer pays 100% of substation and transmission upgrades, so they do not appear on residential bills;\n'+
      '3. An enforceable water cap with quarterly public reporting;\n'+
      '4. A noise limit of 45 dBA at the nearest residential property line, measured, not modeled;\n'+
      '5. A decommissioning bond so the site is not abandoned scrap if the operator leaves.\n\n'+
      'Precedents: The Dalles, OR secured about $28.5M in water infrastructure from Google; Groton, CT capped data-center buildings at 12,500 sq ft as a zoning condition. Communities that asked, received; communities that didn’t, paid.\n\n'+
      'I ask that this letter be entered into the public record.\n\nRespectfully,\n[NAME]\n[STREET ADDRESS]'};
  return [records, puc, council];
}

// ---- social posts (src/scripts_letters.py) ---------------------------- //
function socialPosts(state, mw, imp, bill, operator, hearingStr){
  var homes=c0(imp.homes_equiv), water=c0(imp.annual_water_mgal), b=r0(bill);
  var opBit = operator===UNKNOWN_BRIEF ? '' : ' (operator: '+operator+')';
  var when = hearingStr ? hearingStr : '[DATE/TIME]';
  var nextdoor='Heads up, neighbors — a '+mw+' MW data center has been proposed near [LOCATION]'+opBit+'. That’s a facility drawing as much electricity as '+homes+' homes and evaporating ~'+water+'M gallons of water a year. Unless the developer is required to pay for grid upgrades, the cost lands on our bills (~$'+b+'/household/yr). There’s a public meeting on '+when+' — showing up is the single most effective thing we can do. I have a one-page fact sheet with sources; comment or message me and I’ll share it.';
  var ring='Community alert: a large data center ('+mw+' MW) is proposed near [LOCATION]. Public meeting '+when+'. It affects local electric bills and water use. Reply for a one-page fact sheet — decisions are being made now.';
  var facebook='🚨 [TOWN] — a '+mw+' MW data center is proposed near [LOCATION]'+opBit+'.\n\nWhat that means, with sources:\n⚡ Electricity: as much as '+homes+' homes\n💧 Water: ~'+water+'M gallons/year for cooling\n💸 Your bill: ~$'+b+'/household/year IF ratepayers fund the grid upgrades\n\nCommunities that organized won real protections — The Dalles got about $28.5M in water-system funding from Google; Groton capped data-center buildings at 12,500 sq ft as a zoning condition. We can too, but only BEFORE approval.\n\n🗓️ Public meeting: '+when+' at [LOCATION]\n✅ Comment ‘INFO’ and I’ll send the fact sheet + 3 asks\nPlease share to [TOWN] groups.';
  return [['Nextdoor',nextdoor],['Ring Neighbors',ring],['Facebook',facebook]];
}

// ---- meeting brief (src/briefs.py) ------------------------------------ //
function briefData(state, operator, meetingType, mw){
  var imp = estimateImpact(mw, state);
  var dc = D.stateDC[state] || {count:0, twh:0};
  var puc = D.pucs[state] || {abbrev:'', name:'N/A', website:'', complaint:''};
  var sections=[];
  var glance=[['Existing DC facilities',String(dc.count)],
    ['Existing DC load',d1(dc.twh)+' TWh/year'],
    ['Grid carbon intensity',imp.gco2+' gCO2/kWh'],
    ['Residential electricity rate','$'+imp.rate.toFixed(3)+'/kWh'],
    ['Water stress',imp.water_stress],['PUC',puc.name],
    ['PUC website',puc.website],['PUC complaint portal',puc.complaint]];
  var mc = D.moraCounts[puc.abbrev];
  if(mc){var parts=[];if(mc.enacted)parts.push(mc.enacted+' enacted');
    if(mc.proposed)parts.push(mc.proposed+' proposed');
    if(parts.length)glance.push(['Moratorium activity',parts.join(', ')]);}
  sections.push({title:'YOUR STATE AT A GLANCE',kind:'kv',items:glance});
  sections.push({title:'FACILITY IMPACT ESTIMATES',kind:'kv',items:[
    ['Annual electricity',d1(imp.annual_twh)+' TWh'],
    ['Annual carbon',c0(imp.annual_co2_t)+' tCO2e'],
    ['Annual water (evaporative)',c0(imp.annual_water_mgal)+'M gallons'],
    ['Homes equivalent',c0(imp.homes_equiv)],
    ['Estimated investment','$'+r0(imp.investment_musd)+'M']]});
  if(operator!==UNKNOWN_BRIEF){
    var op=null;for(var i=0;i<D.operators.length;i++){if(D.operators[i].operator===operator){op=D.operators[i];break;}}
    if(op){sections.push({title:'OPERATOR PROFILE: '+operator,kind:'kv',items:[
      ['Tier',op.tier||'N/A'],['Owner',op.owner||'N/A'],['Business model',op.model||'N/A']]});}
    var ol=operator.toLowerCase();
    var ex=D.execs.filter(function(e){return e.company&&e.company.toLowerCase().indexOf(ol)>=0;}).slice(0,5);
    if(ex.length)sections.push({title:'KEY EXECUTIVES & HOW TO REACH THEM',kind:'execs',
      items:ex.map(function(e){return {name:e.name,title:e.title,focus:e.focus,linkedin:e.linkedin};})});
    var cc=D.concessions[operator];
    if(cc)sections.push({title:'TRACK RECORD — WHAT '+operator.toUpperCase()+' HAS CONCEDED ELSEWHERE',
      kind:'concessions',pattern:cc.pattern,items:cc.concessions});
  }
  sections.push({title:'MEETING STRATEGY: '+meetingType.toUpperCase(),kind:'advice',
    text:D.advice[meetingType]||''});
  sections.push({title:'CBA TARGETS (bring these to the table)',kind:'kv',items:[
    ['Data dividend','$'+d1(imp.data_dividend_usd/1e6)+'M/year (2% of investment)'],
    ['Noise limit','45 dBA at residential property line'],
    ['Water cap',c0(imp.annual_water_mgal*0.5)+'M gallons/year'],
    ['Grid upgrades','Developer pays 100%'],
    ['Decommissioning bond','$'+d1(mw*10000/1e6)+'M'],
    ['Local hiring','80%+ construction labor, prevailing wage'],
    ['Property tax lock','No abatement below $'+r0(imp.investment_musd*0.02)+'M/year']]});
  sections.push({title:'QUESTIONS TO ASK',kind:'numbered',items:[
    'How many MW will this facility draw at full build-out?',
    'Who pays for grid upgrades (substation, transmission)?',
    'What is the projected impact on residential electricity rates?',
    'How many gallons/day will cooling consume? From which source?',
    'What specific tax incentives are being offered, and for how long?',
    'How many permanent local jobs (not construction)?',
    'What is the projected noise level at the nearest home?',
    'Is there a binding CBA? What are the annual payments?',
    'What happens if the facility closes — is there a decommissioning bond?',
    'Will water, noise, and emissions data be publicly reported?']});
  return {meeting_type:meetingType, state:state, operator:operator, mw:mw, sections:sections};
}
function briefText(state, operator, meetingType, mw){
  var d=briefData(state, operator, meetingType, mw);
  var b='MEETING PREP BRIEF\n'+'='.repeat(60)+'\nGenerated by AI GridWatch\n\n'+
    'MEETING: '+d.meeting_type+'\nSTATE: '+d.state+'\nOPERATOR: '+d.operator+'\nFACILITY: '+d.mw+' MW proposed\n';
  d.sections.forEach(function(s){
    b+='\n'+'─'.repeat(60)+'\n'+s.title+'\n'+'─'.repeat(60)+'\n';
    if(s.kind==='kv'){s.items.forEach(function(it){b+='  '+it[0]+': '+it[1]+'\n';});}
    else if(s.kind==='numbered'){s.items.forEach(function(it,i){b+='  '+(i+1)+'. '+it+'\n';});}
    else if(s.kind==='advice'){b+=s.text+'\n';}
    else if(s.kind==='execs'){s.items.forEach(function(e){b+='  - '+e.name+', '+e.title+'\n';
      if(e.focus)b+='      Focus: '+e.focus+'\n';if(e.linkedin)b+='      LinkedIn: '+e.linkedin+'\n';});}
    else if(s.kind==='concessions'){b+=s.pattern+'\n\n';s.items.forEach(function(c){
      b+='  - '+c.where+' ('+c.year+'): '+c.what+'\n';
      (c.sources||[]).forEach(function(u){b+='      source: '+u+'\n';});
      if(!c.sources||!c.sources.length)b+='      (unverified — do not cite)\n';});}
  });
  return b;
}

// ---- campaign micro-site (src/site_builder.py; corrected precedents) --- //
function campaignSite(state, mw, imp, bill, group, email, when, where, operator){
  var g = group ? esc(group) : (esc(state)+' Residents');
  var title = g+' — '+mw+' MW data center: get the facts';
  var homes=c0(imp.homes_equiv), twh=d1(imp.annual_twh), water=c0(imp.annual_water_mgal)+'M',
      b='$'+c0(bill), cba='$'+d1(imp.data_dividend_usd/1e6)+'M';
  var opLine = (operator && operator!==UNKNOWN_BRIEF) ? (' The operator behind it: <strong>'+esc(operator)+'</strong>.') : '';
  var w = when ? esc(when) : '[DATE & TIME]';
  var wh = where ? esc(where) : '[LOCATION]';
  var contact = email ? ('<a class="btn" href="mailto:'+esc(email)+'?subject=Count me in">Email us — count me in</a>')
    : '<p class="muted">[Add your group’s contact email when you publish this page.]</p>';
  return '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'+
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'+
    '<title>'+esc(title)+'</title>\n'+
    '<meta property="og:title" content="'+esc(title)+'">\n'+
    '<meta property="og:description" content="A '+mw+' MW data center is proposed near us. Electricity of '+homes+' homes, '+water+' gallons of water/yr, and ~'+b+'/household/yr on our bills unless conditions are attached. Meeting: '+w+'.">\n'+
    '<style>\n:root{--bg:#0b1220;--card:#121c30;--ink:#eaf0f7;--muted:#93a1b5;--teal:#2dd4bf;--amber:#fbbf24;--rule:#22304a}\n'+
    '*{box-sizing:border-box;margin:0}body{background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}\n'+
    '.wrap{max-width:860px;margin:0 auto;padding:24px 20px 64px}header{padding:40px 0 8px}\n'+
    '.kicker{color:var(--teal);font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:13px}\n'+
    'h1{font-size:clamp(28px,5vw,42px);line-height:1.15;margin:10px 0}.sub{color:var(--muted);max-width:640px}\n'+
    '.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:32px 0}@media(min-width:640px){.stats{grid-template-columns:repeat(4,1fr)}}\n'+
    '.stat{background:var(--card);border:1px solid var(--rule);border-radius:14px;padding:18px 16px}.stat b{display:block;font-size:26px;color:var(--teal)}.stat span{font-size:13px;color:var(--muted)}\n'+
    'section{margin:36px 0}h2{font-size:20px;color:var(--teal);margin-bottom:12px;border-bottom:1px solid var(--rule);padding-bottom:8px}ul{padding-left:22px}li{margin:10px 0}\n'+
    '.meeting{background:var(--card);border:2px solid var(--teal);border-radius:14px;padding:22px;text-align:center}.meeting .when{font-size:22px;font-weight:700;margin:6px 0}\n'+
    '.btn{display:inline-block;background:var(--teal);color:#06251f;font-weight:700;padding:12px 22px;border-radius:10px;text-decoration:none;margin-top:12px}.muted{color:var(--muted);font-size:14px}.prec b{color:var(--amber)}\n'+
    'footer{margin-top:48px;border-top:1px solid var(--rule);padding-top:16px;font-size:13px;color:var(--muted)}\n</style>\n</head>\n<body>\n<div class="wrap">\n'+
    '<header><div class="kicker">'+g+'</div><h1>A '+mw+' MW data center is proposed near us.</h1>'+
    '<p class="sub">We’re not against growth — we’re for conditions. Here’s what this facility means for '+esc(state)+' households, using planning-level estimates.'+opLine+'</p></header>\n'+
    '<div class="stats"><div class="stat"><b>'+homes+'</b><span>homes’ worth of electricity ('+twh+' TWh/yr)</span></div>'+
    '<div class="stat"><b>'+water+'</b><span>gallons of cooling water per year</span></div>'+
    '<div class="stat"><b>'+b+'</b><span>per household per year if ratepayers fund the grid upgrades</span></div>'+
    '<div class="stat"><b>'+cba+'</b><span>per year — the community benefit agreement we should ask for</span></div></div>\n'+
    '<section><h2>What we’re asking for — before any approval</h2><ul>'+
    '<li>A <strong>binding community benefit agreement</strong> (~'+cba+'/year), recorded as a condition of approval — not a side letter.</li>'+
    '<li>The developer pays <strong>100% of grid upgrades</strong>, so they never appear on our electric bills.</li>'+
    '<li>An <strong>enforceable water cap</strong>, a 45 dBA noise limit at homes, and quarterly public reporting.</li>'+
    '<li>A <strong>decommissioning bond</strong> so the site isn’t abandoned scrap if the operator leaves.</li></ul></section>\n'+
    '<section class="prec"><h2>Communities that organized, won</h2><ul>'+
    '<li><b>The Dalles, OR</b> — Google funded about $28.5M of the city’s water system (though it won no cap on its own draw — ask for the volume limit in writing).</li>'+
    '<li><b>Groton, CT</b> — capped data-center buildings at 12,500 sq ft as a zoning condition after a one-year moratorium.</li>'+
    '<li><b>Loudoun County, VA</b> — declined abatements and taxed data centers instead, ~45% of county tax revenue.</li></ul>'+
    '<p class="muted">Every one of these happened <em>before</em> or in place of an unconditional approval. Timing is the leverage.</p></section>\n'+
    '<section><div class="meeting"><div class="kicker">Show up</div><div class="when">'+w+'</div><div>'+wh+'</div>'+contact+'</div></section>\n'+
    '<footer>Estimates are planning-level, generated with the GridWatch AI impact model (grid data by state, PUE/water by cooling type). They are not engineering studies. Page produced by '+g+'.</footer>\n</div>\n</body>\n</html>\n';
}

// ---- action pack text ------------------------------------------------- //
function actionPack(stage, headline, checklist, brief, scripts, letters){
  var topics = scripts.topics.map(function(t){return '['+t[0]+']\n'+t[1];}).join('\n\n');
  var letterTxt = letters.map(function(l){return '-'.repeat(60)+'\n'+l.title.toUpperCase()+'\nTo: '+l.to+'\nRe: '+l.re+'\n\n'+l.body;}).join('\n\n');
  return 'START-HERE ACTION PACK\n'+'='.repeat(60)+'\nSITUATION: '+stage+'\n'+headline+'\n\nTHIS WEEK\n'+checklist+'\n'+
    brief+'\n'+'='.repeat(60)+'\nYOUR 2-MINUTE PUBLIC COMMENT\n'+'='.repeat(60)+'\n'+scripts.main+'\n\n30-SECOND TOPIC SCRIPTS\n\n'+topics+'\n\n'+
    '='.repeat(60)+'\nREADY-TO-SEND LETTERS\n'+'='.repeat(60)+'\n\n'+letterTxt+'\n';
}

// ---- state ------------------------------------------------------------ //
var cur = {};  // shared with download buttons

function fmtShortDate(dt){
  return dt.toLocaleDateString('en-US',{month:'short',day:'2-digit'});
}

// ---- state database of projects (DC_SITES_DF / STATE_DC_DF) ----------- //
function stateInfoHtml(state, puc){
  var dc = D.stateDC[state] || {count:0, twh:0};
  var abbrev = puc.abbrev;
  var sites = D.sites.filter(function(s){return s.state===abbrev;});
  var slug = state.toLowerCase().replace(/ /g,'-');
  var out = '<div class="note info" style="margin-top:12px">';
  if(dc.count){
    out+='<p><strong>'+esc(state)+'</strong> already hosts an estimated <strong>'+dc.count+'</strong> tracked data center facilit'+(dc.count===1?'y':'ies')+', drawing about <strong>'+d1(dc.twh)+' TWh/year</strong>.</p>';
  } else {
    out+='<p>GridWatch doesn’t have a facility-count estimate for <strong>'+esc(state)+'</strong> yet.</p>';
  }
  if(sites.length){
    var shown=sites.slice(0,6);
    out+='<p style="margin-top:8px"><strong>Known campuses GridWatch tracks here:</strong></p><ul style="margin:4px 0 0 20px">'+
      shown.map(function(s){return '<li>'+esc(s.operator)+' — '+esc(s.location)+(s.tenant?' ('+esc(s.tenant)+')':'')+'</li>';}).join('')+
      '</ul>';
    if(sites.length>shown.length) out+='<p class="muted" style="margin-top:4px">+'+(sites.length-shown.length)+' more — see the full profile below.</p>';
  }
  out+='<p class="muted" style="margin-top:8px"><a href="states/'+esc(slug)+'.html">Full '+esc(state)+' profile — moratoriums, officials, PUC &rarr;</a></p>';
  out+='</div>';
  return out;
}

function llcSection(q){
  var out='', operator=UNKNOWN_BRIEF;
  q=(q||'').trim();
  if(!q.length) return {html:'', operator:operator};
  var ql=q.toLowerCase();
  var ent = ql.length>=3 ? D.entities.filter(function(e){return e.entity.toLowerCase().indexOf(ql)>=0;}) : [];
  ent.forEach(function(e){
    var whoIs = e.parent!==e.entity ? e.parent : e.entity;
    out+='<div class="note good"><p><strong>'+esc(e.entity)+' → '+esc(whoIs)+'</strong> ('+esc(e.role)+' entity, '+esc(e.locality)+(e.state?', '+esc(e.state):'')+')</p>'+
      '<p style="margin-top:6px">'+esc(e.note)+' <a href="'+esc(e.source)+'" rel="nofollow">Source</a> · read '+esc(e.as_of)+'</p></div>';
    if(opNames.indexOf(e.parent)>=0) operator=e.parent;
  });
  if(ent.length) out+='<p class="muted">Take the source to the meeting. An operator named from a citation is a fact on the record; one named from a hunch is the thing their lawyer corrects you on.</p>';
  var hits = D.sites.filter(function(s){
    return (s.filing_llc&&s.filing_llc.toLowerCase().indexOf(ql)>=0)||
           (s.operator&&s.operator.toLowerCase().indexOf(ql)>=0)||
           (s.owner&&s.owner.toLowerCase().indexOf(ql)>=0);});
  if(hits.length){
    var found=uniq(hits.map(function(h){return h.operator;}).filter(Boolean));
    out+='<div class="note good"><p><strong>Match.</strong> "'+esc(q)+'" appears in our site registry, linked to: <strong>'+esc(found.join(', '))+'</strong>.</p>'+
      '<div class="table-scroll"><table><thead><tr><th>Operator</th><th>Owner</th><th>Tenant</th><th>Location</th><th>State</th><th>LLC</th></tr></thead><tbody>';
    var seen={};
    hits.forEach(function(h){var k=[h.operator,h.owner,h.location,h.filing_llc].join('|');if(seen[k])return;seen[k]=1;
      out+='<tr><td>'+esc(h.operator)+'</td><td>'+esc(h.owner)+'</td><td>'+esc(h.tenant)+'</td><td>'+esc(h.location)+'</td><td>'+esc(h.state)+'</td><td>'+esc(h.filing_llc)+'</td></tr>';});
    out+='</tbody></table></div></div>';
    if(found.length===1&&opNames.indexOf(found[0])>=0) operator=found[0];
  } else if(!ent.length){
    out+='<div class="note warn"><p>No match for "'+esc(q)+'" in our registry — that doesn’t mean it’s not a data center. Most filings are one-off shells that appear in no public list until someone pulls the records. Here’s how to do that:</p></div>'+
      '<ul><li><strong>County recorder:</strong> pull the deed — note the LLC’s mailing address and the law firm that filed it</li>'+
      '<li><strong>Secretary of State business search:</strong> look up the LLC; the registered agent or organizer often traces to the real developer</li>'+
      '<li><strong>Utility filings:</strong> ask your utility or PUC whether a large-load interconnection request covers the parcel</li>'+
      '<li><strong>Planning department:</strong> records requests for pre-application meetings usually name the actual company</li></ul>'+
      '<details class="more"><summary>What to look for once you have the filing</summary><ul>'+
      D.tells.map(function(t){return '<li><strong>'+esc(t[0])+'</strong> — '+esc(t[1])+'</li>';}).join('')+
      '</ul></details>';
  }
  return {html:out, operator:operator};
}

function render(){
  var state=$('w-state').value;
  var stageKey=stageKeys[+$('w-stage').value]||stageKeys[0];
  var stage=D.stages[stageKey];
  var mw=+$('w-mw').value;
  var whoSel=$('w-who').value;
  var hearingVal=$('w-hearing').value;
  // Seed the rally meeting date from the hearing date (only when still blank,
  // so it never overrides a date the user picked themselves).
  if(hearingVal && !$('w-meet-date').value) $('w-meet-date').value=hearingVal;
  $('w-mwlabel').textContent=mw+' MW';

  // Step 1 — state database of tracked projects
  var puc=D.pucs[state]||{abbrev:'',name:'',website:'',complaint:''};
  $('w-state-info').innerHTML=stateInfoHtml(state,puc);

  // Step 2 — operator resolution
  var operator=UNKNOWN_BRIEF;
  if(whoSel===UNKNOWN_UI){
    $('w-llc-wrap').style.display='';
    $('w-op-out').innerHTML='';
    var r=llcSection($('w-llc').value);
    $('w-llc-out').innerHTML=r.html; operator=r.operator;
  } else {
    $('w-llc-wrap').style.display='none';
    $('w-llc-out').innerHTML='';
    operator=whoSel;
    var op=null;for(var i=0;i<D.operators.length;i++){if(D.operators[i].operator===whoSel){op=D.operators[i];break;}}
    $('w-op-out').innerHTML= op ? ('<p class="muted"><strong>'+esc(whoSel)+'</strong> — tier: '+esc(op.tier||'N/A')+' · owner: '+esc(op.owner||'N/A')+' · model: '+esc(op.model||'N/A')+'</p>') : '';
  }

  // Step 3 — impact
  var imp=estimateImpact(mw,state);
  var bill=billPerHome(mw);
  $('w-metrics').innerHTML=
    '<div class="stat"><b>'+d1(imp.annual_twh)+' TWh/yr</b><span>electricity — '+c0(imp.homes_equiv)+' homes’ worth</span></div>'+
    '<div class="stat"><b>'+c0(imp.annual_water_mgal)+'M gal/yr</b><span>water — '+esc(imp.water_stress)+' stress region</span></div>'+
    '<div class="stat"><b>$'+r0(bill)+'/yr</b><span>bill risk per household if ratepayers fund upgrades</span></div>'+
    '<div class="stat"><b>$'+d1(imp.data_dividend_usd/1e6)+'M/yr</b><span>CBA target — 2% of est. investment</span></div>';
  $('w-benchmarks').innerHTML='<p style="margin:6px 0 4px"><strong>What similar communities actually won:</strong></p><ul>'+
    D.cba.map(function(x){return '<li><strong>'+esc(x.community)+', '+esc(x.state)+'</strong> ('+esc(x.company)+') — '+esc(x.won)+'</li>';}).join('')+
    '</ul><p class="muted">Your CBA target above isn’t aspirational — it’s in line with what organized communities have negotiated. Scale the ask to the MW.</p>';

  // Step 4 — playbook
  $('w-stage-h').textContent=(stage.emoji?stage.emoji+' ':'')+'What to do this week';
  $('w-stage-headline').innerHTML='<p>'+esc(stage.headline)+'</p>';
  var dated=null, movesHtml='';
  if(hearingVal){
    var today=new Date();today.setHours(0,0,0,0);
    var hd=new Date(hearingVal+'T00:00:00');
    var days=Math.round((hd-today)/86400000);
    if(!isNaN(days)){
      var n=stage.moves.length;dated=[];
      for(var m=0;m<n;m++){
        var offset=Math.max(1,Math.round((m+1)*Math.max(days-2,1)/n));
        var due=new Date(today.getTime()+Math.min(offset,Math.max(days-2,1))*86400000);
        dated.push([fmtShortDate(due),stage.moves[m]]);
      }
      movesHtml='<p><strong>⏳ '+days+' days until your hearing</strong> — your countdown plan:</p><ul>'+
        dated.map(function(d){return '<li><strong>By '+esc(d[0])+'</strong> — '+esc(d[1])+'</li>';}).join('')+'</ul>';
    }
  }
  if(!movesHtml) movesHtml='<ul>'+stage.moves.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ul>';
  $('w-moves').innerHTML=movesHtml;

  var alerts=D.alerts[puc.abbrev]||[];
  $('w-alerts').innerHTML=alerts.map(function(a){
    var cls=a.severity==='expired'?'bad':'warn';
    return '<div class="note '+cls+'"><p>⏰ <strong>'+esc(a.title)+'</strong> — '+esc(a.body)+'</p></div>';}).join('');

  var mc=D.moraCounts[puc.abbrev];
  $('w-mora').innerHTML=(mc&&mc.total)?('<div class="note warn"><p><strong>You are not alone:</strong> '+mc.total+' tracked moratorium/pushback effort(s) in '+esc(state)+'. See the <a href="moratoriums.html?state='+encodeURIComponent(puc.abbrev)+'">moratorium tracker</a>.</p></div>'):'';

  var localOut=D.outcomes.filter(function(o){return o.state===puc.abbrev;});
  var shown = localOut.length?localOut:D.outcomes.filter(function(o){return ['The Dalles','Groton','Cheyenne'].indexOf(o.locality)>=0;});
  $('w-precedents').innerHTML=shown.map(function(o){
    var srcs=(o.sources||[]).map(function(u,i){return '<a href="'+esc(u)+'" rel="nofollow">Source '+(i+1)+'</a>';}).join(' · ');
    var ftr=srcs?('<p class="muted" style="margin-top:8px">'+srcs+' · verified '+esc(o.as_of||'—')+'</p>'):'<div class="note bad"><p>Unverified — do not cite this one.</p></div>';
    return '<details class="more"><summary>'+esc(o.locality)+', '+esc(o.state)+' — '+esc(o.headline)+' ('+esc(o.category)+')</summary><p>'+esc(o.outcome)+'</p>'+ftr+'</details>';}).join('');

  $('w-puc').innerHTML = puc.name?('<p><strong>Your regulator:</strong> '+esc(puc.name)+' — <a href="'+esc(puc.website)+'" rel="nofollow">website</a> · <a href="'+esc(puc.complaint)+'" rel="nofollow">file a complaint</a></p>'):'';

  // Step 5 — action kit
  var lang=(document.querySelector('input[name=w-lang]:checked')||{}).value||'en';
  var scriptsEn=commentScripts(state,mw,imp,bill,operator,'en');
  var scriptsShow=lang==='es'?commentScripts(state,mw,imp,bill,operator,'es'):scriptsEn;
  $('w-script-main').value=scriptsShow.main;
  $('w-script-topics').innerHTML='<p class="muted">30-second topic scripts — assign one per speaker so ten neighbors make ten different arguments:</p>'+
    scriptsShow.topics.map(function(t){return '<p><strong>'+esc(t[0])+':</strong> '+esc(t[1])+'</p>';}).join('');

  var lets=letters(state,operator,mw,puc.name||'Your state public utility commission',puc.complaint||'');
  $('w-letters').innerHTML=lets.map(function(l,i){
    return '<div class="lettercard"><div class="copyrow" style="margin-top:0"><div><strong>'+esc(l.title)+'</strong><br><span class="muted">To: '+esc(l.to)+' &middot; Re: '+esc(l.re)+'</span></div><button class="btn2" type="button" data-copytext="'+i+'">Copy</button></div><textarea readonly>'+esc(l.body)+'</textarea></div>';}).join('');
  cur.letters=lets;

  var hearingStr = hearingVal ? new Date(hearingVal+'T00:00:00').toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'}) : '';
  var posts=socialPosts(state,mw,imp,bill,operator,hearingStr);
  $('w-posts').innerHTML=posts.map(function(p,i){
    return '<div class="lettercard"><div class="copyrow" style="margin-top:0"><strong>'+esc(p[0])+'</strong><button class="btn2" type="button" data-copypost="'+i+'">Copy</button></div><textarea readonly style="min-height:120px">'+esc(p[1])+'</textarea></div>';}).join('');
  cur.posts=posts;
  $('w-outreach').innerHTML='<hr style="border:0;border-top:1px solid var(--rule);margin:12px 0">'+
    D.outreach.map(function(o){return '<p style="margin:8px 0 2px"><strong>'+esc(o.platform)+'</strong></p><ul>'+o.tips.map(function(t){return '<li>'+esc(t)+'</li>';}).join('')+'</ul>';}).join('');

  // assemble action pack + print view
  var checklist = dated ? dated.map(function(d){return '  [ ] By '+d[0]+' — '+d[1];}).join('\n')+'\n'
                        : stage.moves.map(function(m){return '  [ ] '+m;}).join('\n')+'\n';
  var brief=briefText(state,operator,stage.meeting_type,mw);
  var pack=actionPack(stageKey,stage.headline,checklist,brief,scriptsEn,lets);
  cur.pack=pack; cur.state=state;
  cur.impact=imp; cur.bill=bill; cur.mw=mw; cur.operator=operator;
  $('wiz-print-pre').textContent=pack;
}

// ---- init ------------------------------------------------------------- //
function opt(v,t){var o=document.createElement('option');o.value=v;o.textContent=t;return o;}
var params=new URLSearchParams(location.search);
var stateSel=$('w-state');
Object.keys(D.profiles).forEach(function(s){stateSel.appendChild(opt(s,s));});
var whoSel=$('w-who');
whoSel.appendChild(opt(UNKNOWN_UI,UNKNOWN_UI));
opNames.forEach(function(o){whoSel.appendChild(opt(o,o));});
var stageSel=$('w-stage');
stageKeys.forEach(function(k,i){stageSel.appendChild(opt(String(i),k));});

// restore from share params
if(params.get('state')&&D.profiles[params.get('state')]) stateSel.value=params.get('state');
if(params.get('mw')) $('w-mw').value=params.get('mw');
if(params.get('stage')!==null&&stageKeys[+params.get('stage')]) stageSel.value=params.get('stage');
if(params.get('hearing')) $('w-hearing').value=params.get('hearing');
if(params.get('who')){var w=params.get('who');if(w===UNKNOWN_UI||opNames.indexOf(w)>=0)whoSel.value=w;}
if(params.get('llc')) $('w-llc').value=params.get('llc');

['w-state','w-stage','w-mw','w-who','w-hearing'].forEach(function(id){
  $(id).addEventListener(id==='w-mw'?'input':'change',render);});
$('w-llc').addEventListener('input',render);
Array.prototype.forEach.call(document.querySelectorAll('input[name=w-lang]'),function(r){r.addEventListener('change',render);});

// copy delegation
document.addEventListener('click',function(e){
  var t=e.target.closest?e.target.closest('button'):null;if(!t)return;
  function copy(txt,btn){if(navigator.clipboard){navigator.clipboard.writeText(txt).then(function(){var o=btn.textContent;btn.textContent='Copied ✓';setTimeout(function(){btn.textContent=o;},1400);});}}
  if(t.dataset.copy){copy($(t.dataset.copy).value,t);}
  else if(t.dataset.copytext!=null&&cur.letters){copy(cur.letters[+t.dataset.copytext].body,t);}
  else if(t.dataset.copypost!=null&&cur.posts){copy(cur.posts[+t.dataset.copypost][1],t);}
});

$('w-print').addEventListener('click',function(){window.print();});
$('w-txt').addEventListener('click',function(){
  dl('gridwatch_action_pack_'+cur.state.replace(/ /g,'_')+'.txt',cur.pack);
  if(window.gwevent)gwevent('action-pack/'+cur.state);});
// Meeting date/time come from native pickers; compose the friendly string
// ("Tuesday, August 12 · 6:30 PM") the flyer/campaign site want.
function meetingWhenStr(){
  var dv=$('w-meet-date').value, tv=$('w-meet-time').value, out='';
  if(dv){out=new Date(dv+'T00:00:00').toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'});}
  if(tv){var p=tv.split(':'),h=+p[0],ap=h>=12?'PM':'AM',h12=(h%12)||12;out+=(out?' · ':'')+h12+':'+p[1]+' '+ap;}
  return out;
}
$('w-site').addEventListener('click',function(){
  var html=campaignSite(cur.state,cur.mw,cur.impact,cur.bill,$('w-group').value,$('w-email').value,meetingWhenStr(),$('w-meet-where').value,cur.operator);
  dl('index.html',html,'text/html;charset=utf-8');
  if(window.gwevent)gwevent('campaign-site/'+cur.state);});
// A click anywhere in a date/time field opens the native calendar/clock —
// easier than hunting for the small picker icon. Falls back silently where
// showPicker() is unsupported (the field still works as a normal input).
Array.prototype.forEach.call(
  document.querySelectorAll('#wiz-app input[type=date],#wiz-app input[type=time]'),
  function(inp){inp.addEventListener('click',function(){try{if(inp.showPicker)inp.showPicker();}catch(e){}});});
$('w-share').addEventListener('click',function(){
  var p=new URLSearchParams();p.set('state',$('w-state').value);p.set('mw',$('w-mw').value);
  p.set('stage',$('w-stage').value);var w=$('w-who').value;if(w!==UNKNOWN_UI)p.set('who',w);
  else if($('w-llc').value)p.set('llc',$('w-llc').value);
  if($('w-hearing').value)p.set('hearing',$('w-hearing').value);
  var url=location.origin+location.pathname+'?'+p.toString();
  if(navigator.clipboard)navigator.clipboard.writeText(url);
  $('w-share-out').textContent='Link copied — opens this page with your state, size and stage pre-filled.';});

render();
})();
"""


def build_start_here():
    """The 'Start here' crisis-journey wizard — the site's front door.

    A resident who just learned a data center is proposed nearby completes five
    steps and leaves with pre-filled comment scripts, letters, social posts, a
    meeting brief, a printable/downloadable action pack, and a hostable
    campaign micro-site — entirely client-side. Every generator is
    reimplemented in JS from the same registries the app uses. Keep them in
    sync with src/impact_model.py, src/scripts_letters.py, src/briefs.py and
    src/site_builder.py.

    Two precedent claims that the app's text generators still carry were
    corrected here to match the verified MORATORIUM_OUTCOMES / CBA_BENCHMARKS
    registries (no "$2.5M Groton CBA", no "The Dalles water cap") — a resident
    reads these aloud at a hearing, so the page states only what the sources
    support. See scripts_letters.py / site_builder.py for the app-side fix.
    """
    import json

    def _s(v):
        return "" if v is None or (
            not isinstance(v, str) and pd.isna(v)) else str(v)

    stages = {
        name: {"emoji": s["emoji"], "meeting_type": s["meeting_type"],
               "headline": s["headline"], "moves": list(s["moves"])}
        for name, s in PROJECT_STAGES.items()
    }
    pucs = {
        _s(r["state"]): {"abbrev": _s(r["abbrev"]), "name": _s(r["name"]),
                         "website": _s(r["website"]),
                         "complaint": _s(r["complaint"])}
        for _, r in STATE_PUCS_DF.iterrows()
    }
    state_dc = {
        _s(r["state"]): {
            "count": int(r["dc_count"]) if has_value(r["dc_count"]) else 0,
            "twh": float(r["twh_year"]) if has_value(r["twh_year"]) else 0.0}
        for _, r in STATE_DC_DF.iterrows()
    }
    operators = [
        {"operator": _s(r["operator"]), "tier": _s(r["tier"]),
         "owner": _s(r["owner"]), "model": _s(r["model"])}
        for _, r in OPERATORS_DF.sort_values("operator").iterrows()
    ]
    execs = [
        {"company": _s(r["company"]), "name": _s(r["name"]),
         "title": _s(r["title"]), "focus": _s(r["focus"]),
         "linkedin": _s(r["linkedin"])}
        for _, r in EXECUTIVES_DF.iterrows()
    ]
    sites = [
        {"operator": _s(r["operator"]), "owner": _s(r["owner"]),
         "tenant": _s(r["tenant"]), "location": _s(r["location"]),
         "state": _s(r["state"]), "filing_llc": _s(r["filing_llc"])}
        for _, r in DC_SITES_DF.iterrows()
    ]
    mora_counts = {
        _s(abbrev): {
            "enacted": int((grp["effective_status"] == "Enacted").sum()),
            "proposed": int((grp["effective_status"] == "Proposed").sum()),
            "total": int(len(grp))}
        for abbrev, grp in MORATORIUMS_DF.groupby("state")
    }
    alerts_by = {}
    for a in build_alerts():
        alerts_by.setdefault(a["state"], []).append(
            {"severity": a["severity"], "title": a["title"],
             "body": a["body"]})

    data = {
        "siteUrl": SITE_URL,
        "profiles": {s: STATE_GRID_PROFILES[s]
                     for s in sorted(STATE_GRID_PROFILES)},
        "waterMult": WATER_STRESS_CLIMATE_MULTIPLIER,
        "stages": stages, "pucs": pucs, "stateDC": state_dc,
        "operators": operators, "execs": execs,
        "concessions": COMPANY_CONCESSIONS, "advice": MEETING_ADVICE,
        "cba": CBA_BENCHMARKS, "outcomes": MORATORIUM_OUTCOMES,
        "outreach": OUTREACH_TIPS,
        "tells": [[n, t] for n, t in ENTITY_TELLS],
        "entities": FILING_ENTITIES, "sites": sites,
        "moraCounts": mora_counts, "alerts": alerts_by,
    }
    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    body = (_START_HERE_HTML
            + "\n<script>\n"
            + _START_HERE_JS.replace("__DATA__", data_json)
            + "\n</script>\n"
            + '<section>' + provenance_html("STATE_GRID_PROFILES") + '</section>')

    return page(
        "Start here — a data center was proposed near me",
        "A free five-step plan for anyone facing a new data center proposal: "
        "size up the impact, unmask the LLC, and generate a ready-to-use "
        "action pack — comment scripts, letters, and social posts.",
        body, f"{SITE_URL}/start-here",
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Start here", f"{SITE_URL}/start-here")),
            _speakable_schema(f"{SITE_URL}/start-here",
                              ["header .sub", ".steptag", ".step > h2"]),
            _howto_schema(
                "How to respond when a data center is proposed near you",
                "A free five-step plan for anyone facing a new data center "
                "proposal: size up the impact, unmask the LLC, and generate "
                "a ready-to-use action pack with comment scripts, letters, "
                "and social posts for your next meeting.",
                f"{SITE_URL}/start-here",
                [
                    ("Assess your situation",
                     "Select your state, identify where the project stands "
                     "(rumors, application filed, hearing scheduled, approved, "
                     "or operating), and note the next hearing or vote date. "
                     "Your leverage and next moves are different at each stage."),
                    ("Unmask who is really behind it",
                     "Data center developers file under single-purpose shell "
                     "LLCs. Look up the name on the deed, permit, or utility "
                     "filing and check it against a registry of known filing "
                     "entities and their parent companies to find the real "
                     "operator."),
                    ("Calculate what it will cost your community",
                     "Estimate the facility's annual electricity, water draw, "
                     "carbon emissions, and rate pressure using your state's "
                     "grid profile. Set the facility size in MW and see what "
                     "similar communities won in CBA benchmarks."),
                    ("Plan what to do this week",
                     "Get stage-specific moves: who to call, what to file, "
                     "and which precedents to cite. Review moratorium outcomes "
                     "from other communities and find your state PUC's "
                     "complaint portal."),
                    ("Download your action kit",
                     "Generate a pre-filled action pack with a 2-minute public "
                     "comment script, letters to elected officials, social "
                     "media posts, a community outreach playbook, and a "
                     "one-page campaign website — all with your project's "
                     "numbers baked in."),
                ],
                total_time="PT30M",
            ),
            _faq_schema([
                ("A data center is proposed near me — what do I do first?",
                 "Find out where the project stands (rumors, application filed, "
                 "hearing scheduled, approved, or operating), because your "
                 "leverage and your next moves are different at each stage. "
                 "This five-step plan walks you through sizing up the impact, "
                 "unmasking the LLC behind the filing, and generating comment "
                 "scripts and letters you can use at the next meeting."),
                ("How do I find out who is really behind a data center LLC?",
                 "Developers usually file under single-purpose shell LLCs. Pull "
                 "the county recorder's deed and the Secretary of State business "
                 "registry — the registered agent or organizer often traces to "
                 "the real developer. This page checks a name against a registry "
                 "of known filing entities and their parent companies."),
                ("What conditions should a community negotiate before approval?",
                 "A binding community benefit agreement recorded as a condition "
                 "of approval, the developer paying 100% of grid upgrades, an "
                 "enforceable water cap with public reporting, a noise limit at "
                 "the property line, and a decommissioning bond. The action pack "
                 "on this page fills these in with your project's numbers."),
            ]),
        ])


def build_impact_calculator():
    import json
    profiles_json = json.dumps(
        {s: STATE_GRID_PROFILES[s] for s in sorted(STATE_GRID_PROFILES)})
    water_mult_json = json.dumps(WATER_STRESS_CLIMATE_MULTIPLIER)
    lm_name, lm_url = SOURCES["lei_masanet_2022"]
    wri_name, wri_url = SOURCES["wri_aqueduct"]

    state_options = "\n".join(
        f'<option value="{esc(s)}">{esc(s)}</option>'
        for s in sorted(STATE_GRID_PROFILES))

    body = f"""
<header>
  <div class="kicker">Community calculator</div>
  <h1>What does a data center cost your community?</h1>
  <p class="sub">Pick a size and your state. The calculator estimates annual
  electricity, water draw, carbon emissions, rate pressure, and the CBA
  target your community should be negotiating — all sourced from the same
  model the full toolkit uses.</p>
</header>
<section>
  <h2>Facility size</h2>
  <div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
    <input type="range" id="mw-slider" min="10" max="500" value="100"
           step="10" style="flex:1;min-width:200px;accent-color:var(--teal)">
    <span id="mw-label" style="font-size:28px;font-weight:700;color:var(--teal);min-width:80px">100 MW</span>
  </div>
  <p class="muted" style="margin-top:6px">10 MW = small edge facility &middot;
  100 MW = typical hyperscaler campus &middot; 500 MW = mega-project</p>
</section>
<section>
  <h2>Your state</h2>
  <select id="state-select" style="background:var(--card);color:var(--ink);
    border:1px solid var(--rule);border-radius:8px;padding:8px 14px;
    font-size:15px;width:100%;max-width:320px">
    {state_options}
  </select>
</section>
<div class="stats" id="results">
  <div class="stat"><b id="r-energy">—</b><span>annual electricity (MWh)</span></div>
  <div class="stat"><b id="r-homes">—</b><span>homes equivalent</span></div>
  <div class="stat"><b id="r-water">—</b><span>annual water (million gal)</span></div>
  <div class="stat"><b id="r-co2">—</b><span>annual CO&#8322; (metric tons)</span></div>
</div>
<section>
  <h2>Economic impact</h2>
  <div class="grid2">
    <div class="card">
      <h3>Rate pressure</h3>
      <p>Residents pay <strong id="r-ratio">—</strong>&times; what the data
      center pays per kWh (<span id="r-resrate">—</span> vs $0.05).</p>
    </div>
    <div class="card">
      <h3>CBA target</h3>
      <p>At 2% of estimated investment, your community should negotiate at
      least <strong id="r-dividend">—</strong>/year in community benefits.</p>
    </div>
  </div>
  <p class="muted" style="margin-top:8px">Grid carbon:
  <span id="r-gco2">—</span> gCO&#8322;/kWh &middot; Water stress:
  <span id="r-stress">—</span> &middot; Cooling: evaporative (PUE 1.12)</p>
  <p class="muted" style="margin-top:4px">Water draw is scaled by state water
  stress (&times;0.85 low, &times;1.0 medium, &times;1.4 high) — hot/arid
  sites lose more water per kWh to evaporation than cool/humid ones
  (<a href="{esc(lm_url)}">{esc(lm_name)}</a>; state stress ratings:
  <a href="{esc(wri_url)}">{esc(wri_name)}</a>).</p>
</section>
<section>
  <h2>What to do with these numbers</h2>
  <p>Print this page, or use the full toolkit to generate a complete action
  pack — a meeting brief, comment scripts, letters to officials, and a
  community flyer with these numbers baked in.</p>
  <p><a class="btn" href="start-here.html">Generate your action pack &rarr;</a>
  <a class="btn ghost" href="health-risks.html">The health risks, sourced</a></p>
  {provenance_html("STATE_GRID_PROFILES")}
</section>
<script>
(function() {{
  var P = {profiles_json};
  var WMULT = {water_mult_json};
  var PUE = 1.12, WG = 2.0, HOME = 10500, INV = 2000000, DIV = 0.02, DCR = 0.05;
  var slider = document.getElementById('mw-slider');
  var label = document.getElementById('mw-label');
  var sel = document.getElementById('state-select');
  function fmt(n) {{
    if (n >= 1e9) return (n/1e9).toFixed(1) + 'B';
    if (n >= 1e6) return (n/1e6).toFixed(1) + 'M';
    if (n >= 1e3) return Math.round(n).toLocaleString();
    return n.toFixed(1);
  }}
  function usd(n) {{
    if (n >= 1e9) return '$' + (n/1e9).toFixed(1) + 'B';
    if (n >= 1e6) return '$' + (n/1e6).toFixed(1) + 'M';
    if (n >= 1e3) return '$' + Math.round(n).toLocaleString();
    return '$' + n.toFixed(0);
  }}
  function calc() {{
    var mw = +slider.value;
    var st = sel.value;
    var prof = P[st] || {{rate:0.12, gco2:400, water_stress:'medium'}};
    label.textContent = mw + ' MW';
    var kwh = mw * 8760 * PUE * 1000;
    var mwh = kwh / 1000;
    document.getElementById('r-energy').textContent = fmt(mwh);
    document.getElementById('r-homes').textContent = fmt(kwh / HOME);
    var wmult = WMULT[prof.water_stress] || 1.0;
    document.getElementById('r-water').textContent = (kwh * WG * wmult / 1e6).toFixed(1);
    document.getElementById('r-co2').textContent = fmt(mwh * prof.gco2 / 1e6);
    document.getElementById('r-ratio').textContent = (prof.rate / DCR).toFixed(1);
    document.getElementById('r-resrate').textContent = '$' + prof.rate.toFixed(3);
    document.getElementById('r-dividend').textContent = usd(mw * INV * DIV);
    document.getElementById('r-gco2').textContent = prof.gco2;
    document.getElementById('r-stress').textContent = prof.water_stress;
  }}
  slider.addEventListener('input', calc);
  sel.addEventListener('change', calc);
  // Usage event: fires once per settled interaction (not per slider tick),
  // after the user stops adjusting for 1.2s. gwevent() comes from the
  // shared template; mw is bucketed to keep event cardinality low.
  var pingT;
  function ping() {{
    clearTimeout(pingT);
    pingT = setTimeout(function () {{
      var mw = +slider.value;
      var bucket = mw < 50 ? 'under-50' : mw < 150 ? '50-150' :
                   mw < 300 ? '150-300' : '300-plus';  // slider is 10-500 MW
      gwevent('impact-calc/' + sel.value + '/' + bucket);
    }}, 1200);
  }}
  slider.addEventListener('input', ping);
  sel.addEventListener('change', ping);
  calc();
}})();
</script>
"""
    return page(
        "Data center impact calculator — AI GridWatch",
        "Estimate the electricity, water, carbon, and rate impact of a "
        "data center in your state — free community calculator.",
        body, f"{SITE_URL}/impact",
        og_image=_og_image("impact"),
        jsonld=[
            _breadcrumb(("Home", SITE_URL), ("Calculator", f"{SITE_URL}/impact")),
            _howto_schema(
                "How to estimate the impact of a data center on your community",
                "Use this free calculator to estimate the annual electricity, "
                "water, carbon emissions, rate pressure, and CBA negotiation "
                "target for a data center in your state.",
                f"{SITE_URL}/impact",
                [
                    ("Choose the facility size",
                     "Set the data center's capacity in megawatts using the "
                     "slider. 10 MW is a small edge facility, 100 MW is a "
                     "typical hyperscaler campus, and 500 MW is a mega-project."),
                    ("Select your state",
                     "Pick your state from the dropdown. The calculator uses "
                     "your state's residential electricity rate, grid carbon "
                     "intensity, and water stress level to estimate local impact."),
                    ("Review the impact numbers",
                     "Read the annual electricity in MWh, equivalent homes, "
                     "water draw in million gallons, and CO2 emissions in "
                     "metric tons. These are planning estimates, not engineering "
                     "studies."),
                    ("Use the CBA target in negotiations",
                     "The calculator estimates 2% of project investment as a "
                     "community benefit agreement floor. Print the page or use "
                     "the full toolkit to generate a complete action pack with "
                     "these numbers."),
                ],
                total_time="PT5M",
            ),
            _speakable_schema(f"{SITE_URL}/impact",
                              [".stats .stat b", "header .sub"]),
            _faq_schema([
                ("How much electricity does a data center use?",
                 "A data center's draw scales with its size. A 100 MW campus — a "
                 "typical hyperscaler facility — running around the clock at a power "
                 "usage effectiveness of about 1.12 uses on the order of 1 million "
                 "MWh per year, roughly the annual electricity of about 90,000 homes. "
                 "Use the calculator above to estimate any size, in your state."),
                ("How much water does a data center use?",
                 "Evaporative-cooled data centers consume water twice: directly for "
                 "cooling and indirectly through the power plants that supply them. "
                 "This model estimates roughly 2 gallons per kWh of facility energy, "
                 "so a 100 MW campus is on the order of 2 billion gallons a year. "
                 "Actual use depends on cooling type and local climate."),
                ("How much should my community negotiate in a community benefit agreement?",
                 "As a starting benchmark, this model targets 2% of estimated project "
                 "investment — about $2 million per MW — as an annual community-benefit "
                 "floor. For a 100 MW project that is roughly $4 million a year. Treat "
                 "it as a negotiating target, not a cap."),
            ]),
        ])


def cell(value, dash="—"):
    """Render a possibly-missing DataFrame value, escaped, or an em-dash.

    Do NOT test `str(v) != "nan"` here. Whether a missing object-column value
    arrives as None or as NaN depends on the pandas major version: 2.x keeps
    None (so str() gives "None") while 3.x coerces to NaN. Comparing against
    the *string* silently rendered the literal word "None" on five state pages
    in production, and only surfaced because CI built on a different pandas
    than the machine that generated the committed HTML. pd.isna() handles
    both.
    """
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return dash
    text = str(value).strip()
    return esc(text) if text and text.lower() != "nan" else dash


def _srcref(key):
    """Inline markdown-free source link from SOURCES, or "" if unknown."""
    if key not in SOURCES:
        return ""
    name, url = SOURCES[key]
    return f'<a href="{esc(url)}" rel="nofollow">{esc(name)}</a>'


# Composition of expenses for major U.S. investor-owned utilities, 2023
# (FERC Form 1 via EIA EPA table 8.3) per LBNL Retail Price & Cost Trends 2024.
# Ported from bills_tab's Altair chart — same numbers, drawn in CSS.
_BILL_PARTS = [
    ("Fuel &amp; purchased power", 36, "#3b82f6"),
    ("Operations &amp; maintenance", 23, "#f59e0b"),
    ("Depreciation", 16, "#ef4444"),
    ("General &amp; administrative", 13, "#a855f7"),
    ("Taxes &amp; other", 12, "#6b7280"),
]


def build_bills():
    """Utility-bill explainer — why data centers show up on a household bill.

    All prose and tables move across unchanged; the one Altair chart becomes a
    CSS bar. Streamlit's `\\$` escapes are dropped — this is HTML, not Streamlit
    markdown, so dollar signs are literal.
    """
    bar = "".join(
        f'<div style="width:{pct}%;background:{c}">{pct}%</div>'
        for _, pct, c in _BILL_PARTS)
    key = "".join(
        f'<span><i style="background:{c}"></i>{name}</span>'
        for name, _, c in _BILL_PARTS)

    body = f"""
<header>
  <div class="kicker">Explainer</div>
  <h1>Your utility bill: what's actually driving it up</h1>
  <p class="sub">How electricity bills work, why peak demand sets your annual
  cost, and what the research says about data centers and ratepayer cost
  shifts.</p>
</header>

<section>
  <h2>Anatomy of your electric bill</h2>
  <p>You see one blended rate. But every dollar splits into two very different
  things: the electricity you <strong>use</strong>, and the grid capacity that
  must <strong>exist</strong> to serve the single highest moment of demand all
  year. Data-center growth hits the second kind hardest.</p>
  <div class="billbar">{bar}</div>
  <div class="barkey">{key}</div>
  <p class="src" style="margin-top:10px">Composition of expenses for major U.S.
  investor-owned utilities in 2023, per {_srcref('lbnl_price_trends')}. Fuel and
  purchased power is the only large piece that scales with how much electricity
  you use — the rest is largely fixed: the plants, wires, people, and capital
  that must exist to run the system. On a home bill it all arrives as one
  blended per-kWh rate.</p>
  <div class="stats">
    <div class="stat"><b>~36%</b><span>tracks your usage — fuel &amp; purchased power</span></div>
    <div class="stat"><b>~64%</b><span>fixed system costs — plants, wires, staff &amp; capital</span></div>
  </div>
  <details class="more"><summary>Read more — what each charge actually is</summary>
    <h3>Fuel &amp; purchased power — what you use</h3>
    <p>The fuel and wholesale power a utility buys to serve you — the largest
    single expense (~36%) and the most volatile. It drove the 2021–22 bill spike
    as natural-gas prices surged (gas sets ~40% of U.S. generation), and eased
    as they fell back.</p>
    <h3>The grid — what must exist</h3>
    <p>Wires, substations, and their upkeep, sized for the single highest moment
    of demand, not the average. Distribution is now the largest and
    fastest-growing slice of utility investment — capital spending on it grew
    ~50% from 2019–2023, even as spending on power plants fell.</p>
    <h3>The long-run shift</h3>
    <p>Over two decades the balance has tilted from producing power toward
    delivering it: EIA finds power production fell from 69% (2006) to 54% of
    utility costs while delivery climbed to 46%. New large loads accelerate that
    grid spending — and it's recovered from everyone.</p>
  </details>
  <div class="note info"><p><strong>Key insight:</strong> The fastest-growing
  part of your bill is the grid itself. Utility capital spending on the
  distribution network grew ~50% from 2019 to 2023 — now the single largest
  category of investment (44%) — while spending on power plants fell. New peak
  loads like data centers require exactly this kind of grid buildout, and those
  costs are recovered from every ratepayer on the system.</p></div>
</section>

<section>
  <h2>Three customers, three completely different bills</h2>
  <p>Everyone pays for the same grid, but costs land radically differently:
  <strong>homes</strong> get one blended rate they can't see into or manage;
  <strong>businesses</strong> get a demand meter and actively shave peaks;
  <strong>data centers</strong> negotiate custom tariffs with dedicated energy
  teams.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th></th><th>Residential</th><th>Commercial</th><th>Industrial / data center</th></tr>
    <tr><td><strong>Sees demand charges?</strong></td><td>No — buried in kWh rate</td><td>Yes — explicit $/kW line item</td><td>Yes — negotiated and managed</td></tr>
    <tr><td><strong>Has a demand meter?</strong></td><td>Rarely</td><td>Yes — 15-min interval</td><td>Yes — 5–15 min interval</td></tr>
    <tr><td><strong>Can manage peak usage?</strong></td><td>Barely — no real-time signal</td><td>Yes — building automation</td><td>Yes — dedicated energy team</td></tr>
    <tr><td><strong>Capacity cost allocation</strong></td><td>Socialized across all ratepayers</td><td>Partly based on individual peak</td><td>Negotiated; often discounted</td></tr>
    <tr><td><strong>Benefits from curtailment?</strong></td><td>No direct savings</td><td>Yes — lower demand charge</td><td>Yes — but won't do it (SLAs)</td></tr>
    <tr><td><strong>Typical monthly bill</strong></td><td>$150–250</td><td>$5,000–50,000</td><td>$500,000–5,000,000+</td></tr>
  </table>
  </div>
  <div class="note bad"><p><strong>The core inequity:</strong> Industrial
  customers like data centers have dedicated demand meters, energy management
  teams, and negotiated rates that let them optimize their costs. Residential
  customers have none of these tools — yet when data center growth drives up
  system-wide capacity costs, those costs are socialized into the blended
  per-kWh rate that homeowners pay. The customers with the least ability to
  respond bear a disproportionate share of the cost caused by the customers
  with the most ability to respond.</p></div>
  <details class="more"><summary>How this works in different market structures</summary>
    <p><strong>Deregulated markets (PJM, ISO-NE, NYISO)</strong> — Capacity is
    procured through auctions. The cost is allocated to utilities based on their
    total load during system peak hours, then passed through to customers.
    Residential customers see it as a line item or bundled into the default
    service rate. C&amp;I customers see explicit demand and capacity charges and
    can manage them.</p>
    <p><strong>Regulated / vertically integrated markets (Duke, Southern,
    Entergy)</strong> — No separate capacity market. The utility owns generation
    and recovers costs through base rates set in rate cases. When it builds new
    capacity to serve data center growth, the capital is rate-based and
    recovered from all customers through higher per-kWh rates.</p>
    <p><strong>ERCOT (Texas)</strong> — No capacity market at all. Texas uses an
    energy-only market where scarcity pricing during peak hours is supposed to
    incentivize generation investment. Residential customers on variable-rate
    plans are directly exposed to wholesale spikes (which is why bills exploded
    during Winter Storm Uri). Data centers can negotiate bilateral PPAs that
    lock in low prices, shifting scarcity cost to the remaining pool.</p>
    <p>In all three structures the pattern holds: large industrial loads have
    tools, tariffs, and negotiating power to manage their exposure. Residential
    customers absorb socialized costs with no visibility and no control.</p>
  </details>
</section>

<section>
  <h2>Peak load: why the hottest afternoon sets your annual bill</h2>
  <div class="flow">
    <div class="step"><b>New 200 MW data center</b>Adds constant baseload</div>
    <div class="step"><b>System peak rises</b>Grid must build for the highest hour</div>
    <div class="step"><b>New capacity needed</b>Substations, transmission, plants</div>
    <div class="step end"><b>Your bill goes up $15–21/mo</b>Costs socialized to all ratepayers</div>
  </div>
  <p>Electricity can't be stored cheaply at scale, so the grid must be built for
  the single highest hour of demand each year. When a big new load raises that
  peak, every customer's capacity allocation increases.</p>
  <div class="stats">
    <div class="stat"><b>+833%</b><span>PJM capacity auction — $28.92 to $269.92/MW-day</span></div>
    <div class="stat"><b>63%</b><span>of the price increase driven by data centers</span></div>
    <div class="stat"><b>+$15–21/mo</b><span>bill impact in affected PJM zones</span></div>
  </div>
  <details class="more"><summary>Read more — how the peak drives costs</summary>
    <p><strong>Capacity obligation</strong> — grid operators run auctions years
    in advance so power plants commit to being available during peak. Those
    commitments cost money whether or not the plants run.</p>
    <p><strong>Peaker plants</strong> — gas plants that run only 50–200 hours a
    year but must be maintained year-round. Their per-MWh cost is enormous.</p>
    <p><strong>Transmission upgrades</strong> — wires are sized for the peak,
    not the average. Building for a 2 GW peak instead of 1.5 GW can mean
    billions in new lines.</p>
    <p><strong>The "coincident peak" trap</strong> — many utilities set your
    capacity charge from your usage during the single highest-demand hour across
    the grid that year. A large new load raises that peak, and every customer's
    allocation increases, even those whose own usage didn't change.</p>
  </details>
</section>

<section>
  <h2>How wholesale MW charges actually land on your bill</h2>
  <div class="flow">
    <div class="step"><b>Step 1</b>Capacity auction clears at $269.92/MW-day</div>
    <div class="step"><b>Step 2</b>Your utility buys in bulk: $800M–$1.2B</div>
    <div class="step"><b>Step 3</b>Your "capacity tag" is set by 5 peak hours</div>
    <div class="step end"><b>Step 4</b>Shows up as a line item — or buried in your rate</div>
  </div>
  <details class="more"><summary>Read more — the four-step chain, in detail</summary>
    <p><strong>Your utility buys capacity in bulk.</strong> It must procure
    enough to cover every customer's share of the system peak, plus a reserve
    margin. For a utility serving 1 million homes in PJM, the 2025/26 auction
    cost roughly $800M–$1.2B in capacity obligations alone — before a single
    electron flows.</p>
    <p><strong>Allocation via your capacity tag.</strong> In PJM every customer
    gets a Peak Load Contribution — your usage during the five highest-demand
    hours of the prior summer, averaged. Ran the AC hard on those afternoons?
    You carry a bigger share. Most customers have no idea which hours set it.</p>
    <p><strong>Line item — or buried.</strong> Deregulated utilities (Pepco,
    BGE, PECO) show an explicit capacity line item; regulated ones (Duke,
    Dominion, Southern) roll it into a blended supply rate; co-ops bury it in
    the base rate. Pepco customers got a notice in spring 2025 that capacity
    charges were rising ~$10/month.</p>
    <p><strong>Time-of-use pricing.</strong> Some utilities charge more during
    peak hours (2–7 PM summer weekdays) to push usage off-peak — your bill
    depends on when you use power, not just how much.</p>
  </details>
  <h3>A worked example: the PJM capacity cost on a typical home</h3>
  <div class="stats">
    <div class="stat"><b>2.5 kW</b><span>typical residential capacity tag (PLC)</span></div>
    <div class="stat"><b>$2.20/mo</b><span>2024/25 capacity cost — before the jump</span></div>
    <div class="stat"><b>$20.50/mo</b><span>2025/26 capacity cost — after the 833% increase</span></div>
  </div>
  <p>That <strong>$18.30/month increase</strong> — about <strong>$220 a
  year</strong> — is entirely from the capacity market. Your usage didn't
  change. Your appliances didn't change. The grid's obligation changed because
  total system peak demand grew, driven largely by data center load.</p>
  <div class="note info"><p><strong>What you can do:</strong> In PJM territory
  your capacity tag is set by usage during the ~5 hottest summer afternoons. If
  you can cut AC use during 2–6 PM on the hottest July/August weekdays — by
  pre-cooling, raising the thermostat, or using a smart thermostat's
  demand-response mode — you lower your PLC and your share of capacity costs for
  the following year. Some utilities run peak-time rebate programs paying
  $1–2/kWh for reducing usage during those hours.</p></div>
</section>

<section>
  <h2>How data centers specifically affect your bill</h2>
  <p>Data centers draw large, constant loads — often 50–300+ MW per campus,
  running 24/7. Here's how that translates into bill impacts for residential
  customers.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Mechanism</th><th>How it works</th><th>Estimated impact</th></tr>
    <tr><td><strong>Capacity market costs</strong></td><td>Load growth forces utilities to procure more generation capacity at auction. Costs are socialized across all ratepayers.</td><td>+$15–21/month in PJM zones (2025/26)</td></tr>
    <tr><td><strong>Transmission upgrades</strong></td><td>New substations, high-voltage lines, and interconnections to serve campuses. Costs are rate-based and recovered from all customers.</td><td>$3–7B planned in Northern Virginia alone</td></tr>
    <tr><td><strong>Rate case increases</strong></td><td>Utilities file rate cases to recover capital invested in serving new large loads. All customers share the revenue requirement.</td><td>Residential rates up 6% nationally in 2025 (2× inflation)</td></tr>
    <tr><td><strong>Reduced reserve margins</strong></td><td>Rapid load growth without matching new generation tightens supply, raising wholesale prices for everyone.</td><td>PJM wholesale prices up 76% (2026 delivery year)</td></tr>
    <tr><td><strong>Stranded asset risk</strong></td><td>If load doesn't materialize as projected, ratepayers may still pay for overbuilt infrastructure.</td><td>Under investigation by multiple PUCs</td></tr>
  </table>
  </div>
  <div class="note warn"><p><strong>The counterargument:</strong>
  Industry-funded studies (notably E3/Amazon, Dec 2025) argue that data centers
  generate surplus utility revenue — paying more than their cost to serve —
  which should benefit other ratepayers. Critics note these studies assume full
  build-out and don't account for the capacity market externalities and
  transmission costs borne by all customers.</p></div>
</section>

<section>
  <h2>Your property &amp; home value</h2>
  <p>Data centers don't just affect your utility bill — they can affect the
  value of your home. A growing body of academic research and court filings
  documents measurable property-value declines near large facilities, driven
  primarily by noise, visual impact, and industrial re-zoning of formerly
  residential or agricultural land.</p>

  <div class="stats">
    <div class="stat"><span class="big">&minus;6.8%</span>
      Avg. decline within 1&ndash;2&nbsp;km (Priest&nbsp;2024 SSRN)</div>
    <div class="stat"><span class="big">~14&nbsp;km</span>
      Radius of measurable impact (George Mason study)</div>
    <div class="stat"><span class="big">1,000+</span>
      Households in noise/nuisance lawsuits</div>
  </div>

  <h3>What the research says</h3>
  <table><thead><tr>
    <th>Study</th><th>Method</th><th>Key finding</th>
  </tr></thead><tbody>
  <tr>
    <td>Priest (2024), SSRN</td>
    <td>Hedonic regression, 120k+ sales</td>
    <td>&minus;6.8% avg. decline within 1&ndash;2&nbsp;km; strongest effect near residential-zoned sites</td>
  </tr>
  <tr>
    <td>George Mason Univ.</td>
    <td>Difference-in-differences</td>
    <td>Statistically significant decline detectable up to ~14&nbsp;km; partially offset by property-tax revenue in some jurisdictions</td>
  </tr>
  <tr>
    <td>Rochester Inst. of Tech.</td>
    <td>Case-study analysis</td>
    <td>Noise complaints and visual blight the primary drivers of value loss; effects vary by cooling type and screening</td>
  </tr>
  </tbody></table>

  <div class="note warn"><p><strong>Methodology note:</strong>
  These studies vary in scope and geography, and the industry disputes some
  findings. The George Mason study acknowledges that property-tax revenue from
  data centers partially offsets value declines in some jurisdictions. Effects
  depend heavily on facility size, cooling technology, setback distance, and
  local screening/landscaping requirements.</p></div>

  <h3>Noise &amp; nuisance lawsuits</h3>
  <p>Noise is the most common trigger for legal action. Data center cooling
  systems — rows of industrial fans running 24/7 — generate low-frequency hum
  that can exceed residential noise ordinances, especially at night.</p>
  <table><thead><tr>
    <th>Location</th><th>Operator</th><th>Issue</th><th>Outcome</th>
  </tr></thead><tbody>
  <tr>
    <td>Dowagiac, MI</td>
    <td>Edgecore</td>
    <td>Persistent low-frequency noise; 60+ dBA at property lines</td>
    <td>Class-action filed; noise remediation ordered</td>
  </tr>
  <tr>
    <td>Sturtevant, WI</td>
    <td>Foxconn/Microsoft</td>
    <td>Cooling-fan noise exceeding local ordinance</td>
    <td>Settlement with noise mitigation, ongoing monitoring</td>
  </tr>
  <tr>
    <td>Prince William County, VA</td>
    <td>Multiple operators</td>
    <td>Cumulative noise from data center corridor</td>
    <td>County adopted new noise standards; lawsuits pending</td>
  </tr>
  </tbody></table>

  <h3>The property-tax trade-off</h3>
  <p>Proponents argue data centers generate substantial property-tax revenue
  that benefits the whole community. The evidence is mixed:</p>
  <table><thead><tr>
    <th>Claim</th><th>Source</th><th>Counterpoint</th>
  </tr></thead><tbody>
  <tr>
    <td>Loudoun County, VA: data centers contributed $640M+ in local tax revenue (FY2023)</td>
    <td>Loudoun County PPI</td>
    <td>Good Jobs First: most of this revenue is offset by tax abatements, TIF districts, and infrastructure costs; per-job subsidy often exceeds $1M</td>
  </tr>
  <tr>
    <td>Data centers require minimal public services (schools, roads) per dollar of assessed value</td>
    <td>Industry white papers</td>
    <td>Low service demand also means low community integration — few employees, no foot traffic, no retail multiplier</td>
  </tr>
  </tbody></table>

  <details class="more"><summary>Protecting your property value: practical steps</summary>
  <div class="note info"><p><strong>At the planning stage:</strong>
  Push for setback minimums (1,000&nbsp;ft+), noise limits at the property line
  (45&nbsp;dBA nighttime is the EPA guideline for residential areas), visual
  screening requirements, and a property-value guarantee fund as part of any
  CBA.</p></div>
  <div class="note info"><p><strong>If a facility is already built:</strong>
  Document noise levels with a calibrated meter (smartphone apps are
  inadmissible in most jurisdictions). File complaints with code enforcement.
  Request a property-tax reassessment if your appraisal reflects pre-facility
  comparables. Consult a real-estate attorney about inverse condemnation or
  nuisance claims.</p></div>
  <div class="note info"><p><strong>For appraisers and lenders:</strong>
  The EPA recommends adjusting comparable-sales analysis when an industrial
  facility is within 1&nbsp;mile. Ask your appraiser whether the data center
  was factored into the valuation.</p></div>
  </details>
</section>

<section>
  <h2>Key research: Duke University on load flexibility</h2>
  <p>In February 2025 the Nicholas Institute for Energy, Environment &amp;
  Sustainability at Duke University published a landmark study led by Tyler
  Norris introducing the concept of <em>curtailment-enabled headroom</em>.</p>
  <blockquote>The existing U.S. power grid could accommodate up to 98 GW of new
  large loads — more than all data centers use globally today — if those loads
  agree to curtail usage during just 0.5% of annual hours (about 44 hours a
  year on average, with a maximum of 177 hours in the most constrained
  regions).</blockquote>
  <div class="stats">
    <div class="stat"><b>98 GW</b><span>grid headroom with flexibility — more than global DC demand today</span></div>
    <div class="stat"><b>0.5%</b><span>of annual hours curtailed — ~44 hrs/yr avg, 177 max</span></div>
    <div class="stat"><b>$150B+</b><span>avoided generation and transmission investment</span></div>
  </div>
  <p>If data centers participate in demand response — briefly reducing load
  during the handful of hours each year when the grid is most stressed — the
  need for expensive new peaker plants and transmission disappears. That means
  the capacity costs driving up your bill could be dramatically reduced.</p>
  <p><strong>The catch:</strong> most operators currently refuse curtailment
  because of strict uptime SLAs. The Duke study shows the technical potential is
  there — the barrier is contractual and commercial, not engineering.</p>
  <details class="more"><summary>Study details and methodology</summary>
    <ul>
      <li><strong>Scope:</strong> 22 of the largest U.S. balancing areas (~80% of demand)</li>
      <li><strong>Method:</strong> production cost modelling with incremental load additions and curtailment constraints</li>
      <li><strong>Key innovation:</strong> the curtailment-enabled headroom metric — how much load can be added before reliability standards are violated, at a given curtailment rate</li>
      <li><strong>Result:</strong> at 0.5% curtailment, headroom ranges from 2–15 GW per balancing area, ~98 GW nationally</li>
      <li><strong>Comparison:</strong> existing demand response programs already curtail at comparable rates (FERC Order 2222 resources average 1–3%)</li>
    </ul>
    <p class="src">Norris, T. et al. (2025). "Curtailment-Enabled Headroom: How
    Flexible Large Loads Can Accelerate Grid Integration." Nicholas Institute,
    Duke University.</p>
  </details>
</section>

<section>
  <h2>Why don't data centers voluntarily curtail?</h2>
  <p>If 44 hours a year of curtailment could save $150B in grid costs, why isn't
  it happening? Three barriers — all business and contractual, none technical:
  misaligned incentives, sacred uptime SLAs, and no regulatory mandate.</p>
  <details class="more"><summary>Read more — the three barriers, unpacked</summary>
    <h3>Misaligned incentives</h3>
    <p>When a data center drives up the system peak, the resulting capacity
    charges are spread across all ratepayers — the incremental cost it imposes
    is socialized. There's no price signal saying "your load this hour just cost
    the grid $50M in capacity obligations." And curtailing saves the operator
    nothing on its own bill, since auction prices are set months in advance,
    while every hour of curtailment risks SLA penalties and lost revenue.</p>
    <h3>Uptime SLAs are contractually sacred</h3>
    <p>Cloud contracts guarantee 99.99–99.999% uptime. Voluntary curtailment
    triggers SLA breach penalties (millions per incident), customer churn, and
    liability exposure. The irony: AI training is actually flexible — runs can
    pause and resume — but operators bundle training and inference on shared
    infrastructure and apply the strictest SLA to everything.</p>
    <h3>No regulatory mandate</h3>
    <p>Unlike power plants, data centers have no obligation to participate in
    demand response — they're treated as ordinary load.</p>
  </details>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Missing mechanism</th><th>Why it matters</th></tr>
    <tr><td><strong>Marginal capacity pricing</strong></td><td>Current rates charge average cost, not the marginal cost a new load imposes. If data centers paid the true incremental capacity cost of their peak-hour consumption, curtailment would become profitable overnight.</td></tr>
    <tr><td><strong>Interruptible tariffs with teeth</strong></td><td>Some utilities offer interruptible rates, but participation is voluntary and discounts are too small to offset SLA risk. Making participation mandatory above a load threshold (say 10+ MW) would change the calculus.</td></tr>
    <tr><td><strong>Behind-the-meter flexibility markets</strong></td><td>Data centers could bid flexible workloads (training, batch processing, backups) into demand response markets, earning revenue for curtailment. PJM and ERCOT are exploring this but adoption is minimal.</td></tr>
    <tr><td><strong>Differentiated SLAs for AI training</strong></td><td>Separating training (flexible, delay-tolerant) from inference (latency-critical) would let operators curtail training load without touching customer-facing services.</td></tr>
  </table>
  </div>
  <div class="note bad"><p><strong>The core problem in one sentence:</strong>
  Data centers externalize peak-load costs onto all ratepayers, face no
  regulatory requirement to curtail, and have financial incentives that reward
  consuming as much power as possible at all hours — even when the grid is at
  its breaking point.</p></div>
</section>

<section>
  <h2>Research library</h2>
  <details class="more"><summary>LBNL / DOE — 2024 Data Center Energy Report</summary>
    <p>{_srcref('lbnl')}</p>
    <ul>
      <li>U.S. data center electricity climbed from 58 TWh (2014) to 176 TWh (2023)</li>
      <li>Projected 325–580 TWh by 2028 (6.7–12% of total U.S. electricity)</li>
      <li>Demand growth has tripled over the past decade and is projected to double or triple again by 2028</li>
      <li>In some regions AI-driven demand is outpacing capacity, forcing companies to install inefficient on-site generators</li>
    </ul>
    <p><strong>Reliability incident (Jul 2024):</strong> a voltage fluctuation in
    Northern Virginia triggered simultaneous disconnection of 60 data centers —
    a 1,500 MW surplus requiring emergency grid adjustments to prevent cascading
    outages.</p>
  </details>
  <details class="more"><summary>Harvard Belfer Center — AI, Data Centers, and the U.S. Electric Grid (2026)</summary>
    <p>{_srcref('belfer')}</p>
    <ul>
      <li>Traditional load forecasting is failing — AI demand is growing faster than any historical precedent</li>
      <li>Regional concentration creates localized reliability risks that national statistics obscure</li>
      <li>Recommends mandatory demand response for large loads and reformed interconnection processes</li>
    </ul>
  </details>
  <details class="more"><summary>E3 / Amazon — Tailored for Scale (Dec 2025), the industry counterargument</summary>
    <p>{_srcref('e3_amazon')}</p>
    <ul>
      <li>Studied Amazon facilities across four utility territories (PG&amp;E, Umatilla, Dominion, Entergy)</li>
      <li>Found data centers generate $3.4M surplus revenue per 100 MW facility (2025), rising to $6.1M by 2030</li>
      <li>Concludes data centers are net contributors, not subsidized</li>
    </ul>
    <p><strong>Important context:</strong> the study examines individual
    facilities in isolation and does not model the system-wide capacity market
    and transmission effects PJM's market monitor attributes to data center
    growth. Both findings can be true — a facility can pay more than its direct
    cost-to-serve while still driving up socialized system-wide costs.</p>
  </details>
  <details class="more"><summary>Columbia — Grid-Enhancing Technologies (2025)</summary>
    <p>{_srcref('columbia_get')}</p>
    <ul>
      <li>Dynamic line ratings, power flow controllers, and topology optimization could release 20–40% more capacity from existing transmission without new construction</li>
      <li>Combined with demand response, could ease price pressure through 2030</li>
      <li>Estimated to defer $10–30B in transmission investment nationally</li>
    </ul>
  </details>
  <details class="more"><summary>UC Berkeley Energy Institute — What will data centers do to your electric bill? (2025)</summary>
    <p>{_srcref('ucb_haas')}</p>
    <ul>
      <li>Investor-owned utilities sought $18 billion in rate increases in 2025 — the most since the mid-1980s</li>
      <li>Residential prices rose 6% nominal (2× inflation)</li>
      <li>Capacity market costs are the fastest-growing bill component in RTO markets, with data centers the primary demand driver</li>
      <li>Recommends large loads bear their full marginal cost of service, not just embedded average costs</li>
    </ul>
  </details>
</section>

<section>
  <h2>What can be done? Policy and market solutions</h2>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Solution</th><th>How it helps</th><th>Status</th></tr>
    <tr><td><strong>Mandatory demand response</strong></td><td>Require data centers to curtail during peak hours, reducing the need for new peaker plants</td><td>Proposed in 5+ state legislatures (2026)</td></tr>
    <tr><td><strong>Cost-causation rate design</strong></td><td>Charge large loads for the capacity and transmission they actually cause, rather than socializing costs</td><td>Under review at FERC; several PUCs investigating</td></tr>
    <tr><td><strong>Grid-enhancing technologies</strong></td><td>Squeeze more capacity from existing wires via sensors and software</td><td>Deployed in pockets; DOE pushing broader adoption</td></tr>
    <tr><td><strong>Load flexibility contracts</strong></td><td>Offer lower rates in exchange for contractual curtailment rights</td><td>Duke and Dominion piloting programs</td></tr>
    <tr><td><strong>On-site generation requirements</strong></td><td>Require large loads to provide their own backup/peaking capacity</td><td>Proposed in NC, VA, GA</td></tr>
    <tr><td><strong>Interconnection reform</strong></td><td>Speed up queue processing; require deposits to prevent speculative capacity hoarding</td><td>FERC Order 2023 reforms underway</td></tr>
    <tr><td><strong>Moratoriums &amp; impact fees</strong></td><td>Pause construction until infrastructure catches up; charge fees to fund upgrades</td><td>14+ states with active or proposed moratoriums</td></tr>
  </table>
  </div>
  <div class="note good"><p><strong>The bottom line:</strong> The Duke research
  shows the technical solution exists — brief, modest curtailment can avoid tens
  of billions in new infrastructure costs. The challenge is creating the
  regulatory and commercial frameworks to make data centers participate. Until
  then, residential ratepayers bear the cost of keeping the grid ready for loads
  that refuse to flex.</p></div>
</section>

<section>
  <h2>Sources &amp; further reading</h2>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Source</th><th>Title</th><th>Date</th></tr>
    <tr><td>Duke Nicholas Institute</td><td><a href="https://nicholasinstitute.duke.edu/publications/curtailment-enabled-headroom-how-flexible-large-loads-can-accelerate-decarbonization" rel="nofollow">Curtailment-Enabled Headroom</a></td><td>Feb 2025</td></tr>
    <tr><td>Lawrence Berkeley National Lab</td><td><a href="https://eta.lbl.gov/publications/2024-united-states-data-center-energy" rel="nofollow">2024 U.S. Data Center Energy Usage Report</a></td><td>Jan 2025</td></tr>
    <tr><td>Harvard Belfer Center</td><td><a href="https://www.belfercenter.org/publication/ai-data-centers-and-us-electric-grid" rel="nofollow">AI, Data Centers, and the U.S. Electric Grid</a></td><td>Feb 2026</td></tr>
    <tr><td>E3 / Amazon</td><td><a href="https://www.ethree.com/wp-content/uploads/2025/01/Tailored-for-Scale-Report.pdf" rel="nofollow">Tailored for Scale</a></td><td>Dec 2025</td></tr>
    <tr><td>Columbia University</td><td><a href="https://energypolicy.columbia.edu/publications/grid-enhancing-technologies/" rel="nofollow">Grid-Enhancing Technologies</a></td><td>2025</td></tr>
    <tr><td>UC Berkeley Energy Institute</td><td><a href="https://energyathaas.wordpress.com/2025/09/08/what-will-data-centers-do-to-your-electric-bill/" rel="nofollow">What will data centers do to your electric bill?</a></td><td>Sep 2025</td></tr>
    <tr><td>PJM Interconnection</td><td><a href="https://www.monitoringanalytics.com/reports/Reports/2025.shtml" rel="nofollow">Market Monitor capacity auction reports</a></td><td>2025–2026</td></tr>
    <tr><td>IEEFA</td><td><a href="https://ieefa.org/resources/projected-data-center-growth-spurs-pjm-capacity-prices-factor-10" rel="nofollow">Data center growth spurs PJM capacity prices 10×</a></td><td>2025</td></tr>
    <tr><td>DOE</td><td><a href="https://www.energy.gov/policy/articles/clean-energy-resources-meet-data-center-electricity-demand" rel="nofollow">Clean energy to meet data center demand</a></td><td>2025</td></tr>
    <tr><td>FERC</td><td><a href="https://www.ferc.gov/media/e-1-rm22-14-000" rel="nofollow">Order 2023 — interconnection queue reform</a></td><td>2023</td></tr>
  </table>
  </div>
</section>

<section>
  <h2>Take this to your utility commission</h2>
  <p>Your state PUC decides rate cases — that's where the cost-shift argument on
  this page actually gets made. Your state briefing has its contact details and
  complaint link, and the free toolkit has model CBA clauses for grid-upgrade
  cost allocation and rate caps.</p>
  <p><a class="btn" href="states/index.html">Find your state &rarr;</a>
  <a class="btn ghost" href="start-here.html">Open the toolkit</a></p>
</section>
"""
    return page(
        "Why your electric bill is going up: data centers & capacity",
        "How electricity bills work, why peak demand sets your annual cost, and "
        "what the research says about data centers shifting costs onto "
        "residential ratepayers.",
        body, f"{SITE_URL}/bills",
        og_image=_og_image("bills"),
        jsonld=[
            _breadcrumb(("Home", SITE_URL), ("Your bill", f"{SITE_URL}/bills")),
            _faq_schema([
                ("Will a data center raise my electric bill?",
                 "It can. Data centers add to peak demand and capacity-market "
                 "costs — the fastest-growing component of residential bills in "
                 "RTO markets. UC Berkeley's Energy Institute found investor-owned "
                 "utilities sought $18 billion in rate increases in 2025, the most "
                 "since the mid-1980s, with residential prices up about 6% nominal. "
                 "Whether those costs land on residents depends on rate design: "
                 "cost-causation tariffs charge large loads for the capacity they "
                 "actually cause instead of socializing it across all ratepayers."),
                ("Why does peak demand matter more than a data center's total energy use?",
                 "Your annual electricity cost is set largely by peak demand, because "
                 "the grid must build and maintain enough capacity to serve the highest "
                 "hour of the year. A data center running flat 24/7 raises peak load, "
                 "and capacity-market costs are the fastest-growing bill component in "
                 "RTO markets, with data centers the primary demand driver."),
                ("Can anything stop data centers from shifting costs onto residents?",
                 "Yes. Cost-causation rate design charges large loads for the capacity "
                 "and transmission they cause; mandatory demand response requires "
                 "curtailment during peak hours; and large-load tariffs can guarantee "
                 "grid-upgrade costs stay off residential bills. Duke research shows "
                 "brief, modest curtailment can avoid tens of billions of dollars in "
                 "new infrastructure costs."),
            ]),
        ])


def hbars(rows, unit="", color="var(--teal)"):
    """Horizontal bar chart as plain CSS. rows = [(label, value, note), ...].

    Replaces the Altair charts the retired app used. Bars are scaled to the
    largest value in the set, so the eye compares within a chart, never
    across two.
    """
    if not rows:
        return ""
    top = max(v for _, v, _ in rows) or 1
    out = []
    for label, value, note in rows:
        pct = max(2.0, value / top * 100)
        tail = f' <span class="muted">{esc(note)}</span>' if note else ""
        out.append(
            f'<div class="hbar-row">'
            f'<div class="hbar-label">{esc(label)}</div>'
            f'<div class="hbar-track"><div class="hbar-fill" '
            f'style="width:{pct:.1f}%;background:{color}"></div></div>'
            f'<div class="hbar-val">{value:,}{esc(unit)}{tail}</div>'
            f'</div>')
    return f'<div class="hbars">{"".join(out)}</div>'


def build_outlook():
    """Global & US data-center electricity outlook — ported from macro_tab.py.

    The three Altair charts become CSS bars; the Pew section reads from the
    PEW_* registries rather than the numbers that were inlined in the tab.
    """
    iea_rows = [(str(int(r.year)), int(r.twh), "")
                for r in IEA_OUTLOOK.itertuples()]
    fc_rows = [(f"{r.source} · {int(r.year)}", int(r.twh), "")
               for r in DC_FORECASTS.sort_values("twh").itertuples()]
    us_rows = [(r.source, int(r.twh), str(r.note))
               for r in DC_FORECASTS_US.sort_values("twh").itertuples()]

    pew = PEW_RURAL_2026
    pew_rows = "".join(
        f"<tr><td>{esc(r.state)}</td><td>{r.operating:,}</td>"
        f"<td>{r.planned:,}</td><td><strong>{r.total:,}</strong></td></tr>"
        for r in PEW_STATE_COUNTS.sort_values("total", ascending=False)
                                 .itertuples())

    forecasters = " · ".join(
        _srcref(k) for k in ["iea_2025", "bnef", "gartner", "sp_451",
                             "epri_pi", "lbnl", "wri_range"]
        if k in SOURCES)

    body = f"""
<header>
  <div class="kicker">Outlook</div>
  <h1>How much electricity will data centers actually use?</h1>
  <p class="sub">The global and US forecasts, side by side — and why
  credible forecasters disagree by a factor of three.</p>
</header>

<section>
  <h2>Global data-center electricity — the IEA outlook</h2>
  {hbars(iea_rows, unit=" TWh")}
  <div class="stats">
    <div class="stat"><b>415 &rarr; 945 TWh</b><span>2024 to 2030 — roughly Japan's total demand</span></div>
    <div class="stat"><b>~3%</b><span>share of global electricity by 2030</span></div>
    <div class="stat"><b>~1%</b><span>of global CO&#8322; emissions by 2030</span></div>
  </div>
  <ul>
    <li>AI's slice of data-center power is projected to climb from 5–15% recently to <strong>35–50% by 2030</strong>.</li>
    <li><strong>Inference dominates.</strong> It accounts for the majority of a model's lifetime energy — over 90% by some operator accounts. Usage, not training, is the lever.</li>
    <li><strong>Jevons paradox.</strong> Per-query efficiency keeps improving (Gemini fell ~33× in a year), but cheaper inference drives more usage, so total load still rises.</li>
  </ul>
</section>

<section>
  <h2>Forecasts disagree — a lot</h2>
  <p>Third-party projections of <strong>global</strong> data-center electricity
  vary widely by forecaster, year, and scenario. They measure the same thing,
  so they are comparable; the gap between them is honest uncertainty, not
  error.</p>
  {hbars(fc_rows, unit=" TWh", color="var(--teal)")}
  <h3>US only, 2030</h3>
  <p>The spread is the whole point: central estimates run about 2.8× from low
  to high.</p>
  {hbars(us_rows, unit=" TWh", color="var(--amber)")}
  <ul>
    <li><strong>In capacity terms:</strong> BloombergNEF sees US data-center
    power reaching ~106 GW by 2035, up from ~25 GW in 2024 — 8.6% of all US
    electricity, more than double today's 3.5%. {_srcref('bnef_106')}</li>
    <li><strong>Why the spread:</strong> forecasts hinge on how much announced
    pipeline actually gets built and powered — interconnection queues are
    heavily speculative — plus efficiency gains and utilisation assumptions.</li>
  </ul>
  <p class="src">Forecasters: {forecasters}</p>
  <div class="note info"><p>If a developer cites a single forecast at your
  hearing, ask which one and why. There is no consensus number, and the
  choice between 350 TWh and 970 TWh is doing a lot of work in any argument
  about whether the grid can absorb a new campus.</p></div>
</section>

<section>
  <h2>The rural migration</h2>
  <p>Pew Research Center analysed where new US facilities are going
  ({esc(pew['as_of'])}). The finding that matters for community advocacy: the
  build-out has moved to rural counties, most of which have never hosted a
  data center and have no zoning precedent for one.</p>
  <div class="stats">
    <div class="stat"><b>{pew['planned_rural_pct']}%</b><span>of planned facilities are rural — against {pew['operating_rural_pct']}% of those operating today</span></div>
    <div class="stat"><b>{pew['new_counties_pct']}%</b><span>are landing in counties with zero current data centers</span></div>
    <div class="stat"><b>{pew['americans_within_5mi_planned_pct']}%</b><span>of Americans will live within 5 miles of one, up from {pew['americans_within_5mi_now_pct']}%</span></div>
  </div>
  <ul>
    <li><strong>Regional drivers:</strong> the South and Midwest are capturing
    three-quarters of all planned US developments. The South alone accounts for
    {pew['south_share_pct']}% of upcoming sites.</li>
    <li><strong>Growth speed:</strong> planned developments represent a
    {pew['south_growth_pct']}% increase in total facilities for the South and
    {pew['midwest_growth_pct']}% for the Midwest, relative to current counts.</li>
    <li><strong>Tight clusters:</strong> {pew['clustered_within_5mi_pct']}% of
    all operating and planned sites are within 5 miles of another. The first
    approval in a county is rarely the last.</li>
  </ul>
  <details class="more"><summary>Top states by planned &amp; operating facilities</summary>
    <div style="overflow-x:auto">
    <table>
      <tr><th>State</th><th>Operating</th><th>Planned</th><th>Total</th></tr>
      {pew_rows}
    </table>
    </div>
    <p class="src">Pew Research Center, {esc(pew['as_of'])}; facility counts via
    DataCenterMap. Counts, not megawatts — a small network room counts the same
    as a gigawatt campus. {_srcref('pew_rural_2026')}</p>
  </details>
  <div class="note warn"><p><strong>Why this lands on you:</strong> a county
  that has never permitted a data center has no template — no zoning overlay,
  no noise ordinance, no water study, and often no staff who have read one of
  these applications before. That is the gap the toolkit is built for.</p></div>
</section>

<section>
  <h2>What this means where you live</h2>
  <p>National forecasts don't decide anything. Your state's grid, rates, and
  regulator do.</p>
  <p><a class="btn" href="states/index.html">Your state briefing &rarr;</a>
  <a class="btn ghost" href="bills.html">How this reaches your bill</a></p>
</section>
"""
    return page(
        "Data center electricity forecasts: US & global to 2035",
        "IEA, BloombergNEF, LBNL and EPRI projections for data-center "
        "electricity — why they disagree by 3×, and where new US facilities "
        "are actually being built.",
        body, f"{SITE_URL}/outlook",
        jsonld=_breadcrumb(("Home", SITE_URL), ("Outlook", f"{SITE_URL}/outlook")))


def build_learn():
    """Data-center explainer and glossary.

    All prose, metrics, tables, and charts move across; the two Altair bar
    charts become hbars(). The interactive Community Siting Evaluator is not
    ported — it needs live geocoding, so it has no static equivalent.
    """
    lifecycle_rows = [
        ("1. Data prep", 2, "Moderate"),
        ("2. Training", 10, "HUGE"),
        ("3. Fine-tuning", 3, "Moderate"),
        ("4. Deployment", 1, "Low"),
        ("5. Inference", 7, "Relentless"),
        ("6. Retraining", 10, "HUGE"),
    ]

    pue_rows = [
        ("Older / poorly designed", 1.80, ""),
        ("Industry average (2024)", 1.55, ""),
        ("Good modern facility", 1.20, ""),
        ("Best-in-class (Google/Meta)", 1.10, ""),
    ]

    site_rows = [
        ("1. Power availability", 10, "50–300+ MW of firm electricity"),
        ("2. Fiber connectivity", 8, "Dense fiber with low latency"),
        ("3. Tax incentives", 7, "Abatements, exemptions"),
        ("4. Permitting speed", 7, "Fast zoning & building permits"),
        ("5. Land (cheap & flat)", 6, "50–500 acres, no flood zones"),
        ("6. Water access", 6, "Reliable municipal or well supply"),
        ("7. Disaster safety", 5, "Low quake/hurricane/tornado risk"),
        ("8. Workforce", 4, "Electricians, HVAC, network engineers"),
    ]

    glossary_rows = [
        ("PUE", "Power Usage Effectiveness — ratio of total facility energy to IT energy. Lower is better."),
        ("WUE", "Water Usage Effectiveness — liters of water per kWh of IT energy. Lower is better."),
        ("CFE", "Carbon-Free Energy — electricity from zero-carbon sources (solar, wind, nuclear, hydro)."),
        ("Hyperscaler", "The largest cloud/AI companies that build their own data centers (Google, Microsoft, Amazon, Meta)."),
        ("Colocation (colo)", "A data center operator that leases space, power, and cooling to tenants."),
        ("Interconnection queue", "The list of projects waiting for grid connection approval from the regional operator (e.g., PJM, ERCOT)."),
        ("Moratorium", "A temporary ban or pause on new data-center construction, usually enacted by local or state government."),
        ("PPA", "Power Purchase Agreement — a long-term contract to buy electricity from a specific generator, often renewable."),
        ("Rack density", "The amount of power drawn per server rack, measured in kW. AI racks are 40–120+ kW vs. 5–15 kW traditional."),
        ("GPU", "Graphics Processing Unit — specialized chips (like NVIDIA H100/B200) that power AI training and inference."),
        ("Inference", "Running a trained AI model to generate responses — what happens when you use ChatGPT, Gemini, etc."),
        ("Training", "The initial process of building an AI model by processing massive datasets. Extremely energy-intensive."),
        ("Evaporative cooling", "Cooling method that evaporates water to remove heat. Effective but water-intensive."),
        ("Liquid cooling", "Piping coolant directly to server chips. More efficient for high-density AI workloads."),
        ("Marginal emissions", "The CO₂ rate of the next power plant that would turn on to serve new load. The right signal for load-shifting."),
    ]
    glossary_html = "\n".join(
        f"<tr><td><strong>{esc(term)}</strong></td><td>{esc(defn)}</td></tr>"
        for term, defn in glossary_rows)

    head = """
<header>
  <div class="kicker">Learn</div>
  <h1>What is a data center &mdash; and why does it matter?</h1>
  <p class="sub">A plain-language guide to the buildings behind AI: what goes
  in, what comes out, how AI facilities differ from traditional ones, and what
  companies look for when choosing where to build.</p>
</header>
"""

    # Eight explainer sections, collapsed behind a jump nav; the closing
    # call-to-action stays open at the end.
    sections = f"""
<section>
  <h2>1. What is a data center?</h2>
  <p>A <strong>warehouse for computing</strong> &mdash; thousands of servers
  running 24/7 behind every video stream, banking app, and AI chatbot, kept
  alive by dedicated power, cooling, and fiber.</p>
  <div class="stats">
    <div class="stat"><b>~11,000+</b><span>global facilities with 1 MW+ capacity (2025)</span></div>
    <div class="stat"><b>~485 TWh</b><span>global electricity use (2025, IEA) &mdash; ~2% of world total</span></div>
    <div class="stat"><b>~945 TWh</b><span>projected by 2030 &mdash; could double in 5 years</span></div>
  </div>
  <p class="muted">From small server rooms to 300+ MW campuses. Growth is
  driven largely by AI workloads.</p>
  <h3 style="font-size:16px; color:var(--teal); margin:22px 0 4px">How a data center connects to the grid</h3>
  <p class="muted" style="margin-bottom:0">Electricity travels from a power plant across long-distance high-voltage lines, gets stepped down at a substation, then feeds the campus &mdash; often on a dedicated tap.</p>
  {_grid_flow_svg()}
</section>

<section>
  <h2>2. How are AI data centers different?</h2>
  <div class="grid3">
    <div class="card">
      <h3>Power density</h3>
      <p><strong style="color:var(--teal)">40&ndash;120 kW/rack</strong></p>
      <p class="muted">vs 5&ndash;15 kW traditional &mdash; up to 10&times;
      more power in the same space, and far more heat.</p>
    </div>
    <div class="card">
      <h3>Cooling</h3>
      <p><strong style="color:var(--teal)">Liquid-cooled</strong></p>
      <p class="muted">Air can&rsquo;t keep up. Evaporative towers can consume
      millions of gallons a day.</p>
    </div>
    <div class="card">
      <h3>Grid draw</h3>
      <p><strong style="color:var(--teal)">50&ndash;100 MW</strong></p>
      <p class="muted">Per training cluster &mdash; the continuous load of a
      small city.</p>
    </div>
  </div>
  <div class="note info"><p><strong>In one sentence:</strong> a traditional
  data center serves millions of small, quick requests; an AI data center
  runs fewer, far heavier workloads that demand extreme power density and
  advanced cooling.</p></div>
  <details class="more"><summary>Read more &mdash; why the difference matters</summary>
    <p>Traditional data centers run <strong>general workloads</strong> &mdash;
    web hosting, email, databases, video streaming &mdash; on standard CPUs
    drawing moderate power.</p>
    <ul>
      <li><strong>Power density:</strong> AI racks packed with GPUs like
      NVIDIA&rsquo;s H100 or B200 draw <strong>40&ndash;120 kW per rack</strong>
      vs 5&ndash;15 kW for traditional servers. AI facilities need vastly more
      power per square foot and generate far more heat.</li>
      <li><strong>Cooling:</strong> Standard air cooling can&rsquo;t handle GPU
      heat loads, so AI facilities use <strong>liquid cooling</strong> (piping
      coolant to chips) or rear-door heat exchangers. Some rely on evaporative
      cooling towers that consume millions of gallons of water per day.</li>
      <li><strong>Grid impact:</strong> When dozens of 50&ndash;100 MW clusters
      concentrate in one region (Northern Virginia, Central Texas), they strain
      the grid, drive up electricity rates, and require billions in new
      transmission infrastructure.</li>
    </ul>
  </details>
</section>

<section>
  <h2>3. What actually happens inside an AI data center?</h2>
  <p>Two kinds of work with very different power profiles:
  <strong>training</strong> (building the model &mdash; one massive,
  months-long burn) and <strong>inference</strong> (using it &mdash; a smaller
  but endless drip, billions of requests a day).</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Attribute</th><th>Training</th><th>Inference</th></tr>
    <tr><td>Duration</td><td>Weeks&ndash;months (one-time)</td><td>Forever (24/7)</td></tr>
    <tr><td>GPU usage</td><td>Thousands in lockstep</td><td>Spread across clusters</td></tr>
    <tr><td>Power profile</td><td>Steady, flat, 24/7</td><td>Spiky, follows the clock</td></tr>
    <tr><td>Total lifetime energy</td><td>~20&ndash;30%</td><td>~70&ndash;80%</td></tr>
  </table>
  </div>
  <div class="note info"><p><strong>Rule of thumb:</strong> <em>Training</em>
  is a one-time, massive, steady burst to build the model. <em>Inference</em>
  is the endless drip of everyday use. Training gets the headlines; inference
  quietly dominates the long-run footprint.</p></div>
  <details class="more"><summary>Read more &mdash; training vs inference, in depth</summary>
    <div class="grid2">
      <div>
        <h3>Training &mdash; <em>building</em> the model</h3>
        <p>Engineers feed enormous datasets &mdash; much of the public internet,
        books, code &mdash; and the model adjusts billions of internal parameters
        until it can predict language well.</p>
        <ul>
          <li><strong>Runs once per model</strong>, but for <strong>weeks or
          months</strong> without stopping.</li>
          <li><strong>Thousands of GPUs in lockstep</strong> &mdash; a 50&ndash;
          100+ MW cluster running flat-out, 24/7.</li>
          <li>A near-constant, city-sized electrical load that&rsquo;s hard for
          a grid to absorb.</li>
          <li>A single frontier model can consume <strong>tens of
          gigawatt-hours</strong> &mdash; as much electricity as thousands of
          homes use in a year.</li>
        </ul>
      </div>
      <div>
        <h3>Inference &mdash; <em>using</em> the model</h3>
        <p>Your prompt goes to a data center, runs through the trained model, and
        a response comes back &mdash; usually in under a second.</p>
        <ul>
          <li><strong>Runs constantly, forever</strong> &mdash; every chat message
          and search summary.</li>
          <li>Each request is small, but there are <strong>billions per
          day</strong> across all users.</li>
          <li>Load is <strong>spiky and follows the clock</strong> &mdash; easier
          to shift toward cleaner grid hours.</li>
          <li>Over a model&rsquo;s lifetime, <strong>inference usually dwarfs
          training</strong> in total energy.</li>
        </ul>
      </div>
    </div>
  </details>

  <h3>The full lifecycle, start to finish</h3>
  {hbars([(s, e, t) for s, e, t in lifecycle_rows],
         unit="/10", color="var(--amber)")}
  <div class="grid3">
    <div class="card"><p><strong>One-time burst:</strong> Training &amp;
    retraining are the biggest single energy draws</p></div>
    <div class="card"><p><strong>Never stops:</strong> Inference runs 24/7 for
    the life of the model</p></div>
    <div class="card"><p><strong>The cycle repeats:</strong> Each new model
    generation starts the process over</p></div>
  </div>
  <p class="muted">This is why AI facilities come in two flavors:
  <strong>training campuses</strong> built for massive, constant power, and
  <strong>inference campuses</strong> placed close to users for low latency.
  Some sites do both.</p>
</section>

<section>
  <h2>4. Using the right model for the task</h2>
  <p>A frontier model can use <strong>10&ndash;100&times; more energy per
  response</strong> than a small one &mdash; and for most everyday tasks, the
  small model answers just as well. Sending every request to the largest model
  is like taking a semi-truck to pick up groceries.</p>
  <div class="note info"><p><strong>The takeaway:</strong> the greenest AI
  request is often the one that never touches a giant model. Right-sizing
  &mdash; the <em>right</em> model, a <em>short</em> prompt, a <em>cached</em>
  answer when possible &mdash; cuts energy dramatically with no visible drop
  in quality.</p></div>
  <details class="more"><summary>How teams right-size in practice</summary>
    <ul>
      <li><strong>Model routing</strong> &mdash; a lightweight system sends easy
      questions to a small model and only escalates hard ones to a large
      model.</li>
      <li><strong>Distillation</strong> &mdash; training a small, cheap model to
      mimic a big one for a specific task, keeping most of the quality at a
      fraction of the cost.</li>
      <li><strong>Caching &amp; retrieval</strong> &mdash; reusing past answers
      or looking facts up in a database instead of re-running the model from
      scratch.</li>
      <li><strong>Shorter prompts &amp; outputs</strong> &mdash; energy scales
      with tokens processed, so concise in-and-out means less compute.</li>
    </ul>
    <p>Small &ldquo;mini&rdquo; models already handle the bulk of real traffic
    &mdash; classification, summarizing, autocomplete, simple Q&amp;A &mdash;
    at a fraction of the energy. Large frontier models shine at hard reasoning
    and complex code, but are overkill for routine requests.</p>
  </details>
</section>

<section>
  <h2>5. Inputs and outputs &mdash; what goes in, what comes out</h2>
  <div class="grid2">
    <div>
      <h3>What goes IN</h3>
      <div class="card" style="margin:8px 0"><p><strong>Electricity</strong> &mdash; 50&ndash;300+ MW</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Water</strong> &mdash; 1&ndash;5M gal/day</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Land</strong> &mdash; 50&ndash;500+ acres</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Fiber</strong> &mdash; Redundant paths</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Hardware</strong> &mdash; Refreshed every 3&ndash;5 yrs</p></div>
    </div>
    <div>
      <h3>What comes OUT</h3>
      <div class="card" style="margin:8px 0"><p><strong>Compute services</strong> &mdash; AI &amp; cloud (the product)</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Waste heat</strong> &mdash; Rarely recaptured in US</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Noise</strong> &mdash; 50&ndash;70+ dB at property line</p></div>
      <div class="card" style="margin:8px 0"><p><strong>CO&#8322; emissions</strong> &mdash; Varies by grid mix</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Jobs</strong> &mdash; 50&ndash;150 permanent</p></div>
      <div class="card" style="margin:8px 0"><p><strong>Tax revenue</strong> &mdash; Often reduced by abatements</p></div>
    </div>
  </div>
</section>

<section>
  <h2>6. How can data centers be more efficient?</h2>
  <p>The industry uses several strategies to reduce energy, water, and carbon
  footprint. Not all operators adopt all of these &mdash; and the gap between
  the best and worst performers is wide.</p>
  <h3>PUE comparison</h3>
  {hbars(pue_rows, unit=" PUE")}
  <p class="muted">Lower is better. Every 0.1 improvement saves ~7&ndash;10%
  total energy. Theoretical perfect PUE is 1.0 (impossible).</p>
  <div class="stats">
    <div class="stat"><b>1.55</b><span>industry avg PUE &mdash; best-in-class: 1.10</span></div>
    <div class="stat"><b>12&ndash;18%</b><span>typical server utilization &mdash; could be 60%+</span></div>
    <div class="stat"><b>30&ndash;50%</b><span>liquid cooling saves this much cooling energy</span></div>
  </div>
  <details class="more"><summary>The six efficiency levers, explained</summary>
    <div class="grid2">
      <div>
        <h3>Power efficiency (PUE)</h3>
        <p>Total facility energy &divide; IT equipment energy. 1.0 = perfect
        (impossible); 1.1&ndash;1.2 = best-in-class (Google, Meta); industry
        average &asymp; 1.55 (Uptime Institute, 2024). Every 0.1 reduction saves
        ~7&ndash;10% of total energy.</p>
        <h3>Liquid cooling</h3>
        <p>Direct-to-chip cooling removes heat far more efficiently than air
        &mdash; 30&ndash;50% less cooling energy, and increasingly required for
        AI GPU racks drawing 60+ kW.</p>
        <h3>Free cooling</h3>
        <p>Cold-climate facilities (Nordics, Pacific Northwest, Ireland) use
        outside air much of the year, drastically cutting water and chiller
        energy.</p>
      </div>
      <div>
        <h3>Renewable energy</h3>
        <p>Leading operators sign PPAs for wind and solar. The gold standard is
        <strong>24/7 Carbon-Free Energy</strong> &mdash; matching consumption
        with clean energy hour-by-hour on the same grid, not just annually
        through credits.</p>
        <h3>Water efficiency (WUE)</h3>
        <p>Liters of water per kWh of IT energy. 0.0 = air-cooled;
        0.2&ndash;0.5 = efficient evaporative; 1.0&ndash;2.0 = heavy use.
        Arid-region facilities are switching to closed-loop chillers that use
        zero water at the cost of more energy.</p>
        <h3>Compute efficiency</h3>
        <p>The cheapest watt is the one you never draw: raise server utilization
        (industry average is just 12&ndash;18%), optimize models (quantization
        and distillation cut inference energy 2&ndash;10&times;), right-size
        hardware, and schedule deferrable jobs into off-peak, high-renewable
        hours.</p>
      </div>
    </div>
  </details>
</section>

<section>
  <h2>7. Where do companies build &mdash; and what do they look for?</h2>
  <p>Site selection is driven by a specific checklist of requirements.
  Understanding what companies prioritize explains why data centers cluster in
  certain regions &mdash; and why some communities are targeted more than
  others.</p>
  <h3>Site-selection factors by importance</h3>
  {hbars(site_rows, unit="/10", color="var(--amber)")}
  <p class="muted">Power is king &mdash; everything else follows. Without
  available grid capacity, no amount of tax incentives matters.</p>
  <div class="note warn"><p><strong>What&rsquo;s often missing from this
  checklist:</strong> community input, cumulative impact on local water and
  power resources, noise standards, and long-term rate impacts on existing
  ratepayers. These are the gaps this tracker aims to make visible.</p></div>
  <div class="note info"><p><strong>Could they build in your town?</strong>
  The <a href="start-here.html">full toolkit</a> includes a
  <strong>Community Siting Evaluator</strong> &mdash; enter your town or
  address to see how it scores on these 8 factors, with auto-populated data
  from public sources.</p></div>
</section>

<section>
  <h2>8. Key terms glossary</h2>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Term</th><th>Definition</th></tr>
    {glossary_html}
  </table>
  </div>
</section>
"""

    tail = """
<section>
  <h2>What to do with this</h2>
  <p>Now you know how these facilities work and what makes your community a
  target. Next steps:</p>
  <p>
    <a class="btn" href="start-here.html">Start here &mdash; the 5-step wizard</a>
    <a class="btn ghost" href="health-risks.html">The health risks, sourced</a>
    <a class="btn ghost" href="bills.html">How this reaches your bill</a>
  </p>
  <p class="src">Sources: IEA <em>Energy and AI</em> (2025), Uptime Institute
  Global Survey (2024), EPRI <em>Powering Intelligence</em> (2025), Google
  Environmental Report (2024), US DOE Data Center Primer.</p>
</section>
"""

    body = head + _html_sections(sections) + tail
    learn_ld = [
        _breadcrumb(("Home", SITE_URL), ("Learn", f"{SITE_URL}/learn")),
        _faq_schema(glossary_rows),
    ]
    return page(
        "What is a data center? A plain-language guide",
        "What goes in, what comes out, how AI data centers differ from "
        "traditional ones, and what companies look for when choosing "
        "where to build.",
        body, f"{SITE_URL}/learn", jsonld=learn_ld)


def build_puc():
    """State PUC directory — ported from officials_tab.py.

    The 51-commission table is fully static (STATE_PUCS_DF). The page adds
    context on what PUCs do and how to intervene — the kind of explainer
    content that belongs on the static site, not in the app.
    """
    n = len(STATE_PUCS_DF)

    def _puc_complaint(v):
        if has_value(v):
            return f'<a href="{esc(v)}">file complaint</a>'
        return "—"

    rows = "\n".join(
        f"<tr><td>{esc(r['state'])}</td><td>{esc(r['abbrev'])}</td>"
        f"<td>{esc(r['name'])}</td>"
        f'<td><a href="{esc(r["website"])}">website</a></td>'
        f"<td>{_puc_complaint(r['complaint'])}</td>"
        f"</tr>"
        for _, r in STATE_PUCS_DF.iterrows())

    body = f"""
<header>
  <div class="kicker">Directory</div>
  <h1>Every state Public Utility Commission (PUC)</h1>
  <p class="sub">PUCs approve rate cases, large-load tariffs, and
  interconnection rules &mdash; they decide whether data center costs land on
  residential bills. Every state has one. File a complaint or intervene in a
  rate case to make your voice heard.</p>
</header>

{provenance_html("STATE_PUCS_DF")}

<section>
  <h2>What a PUC does &mdash; and why it matters to you</h2>
  <div class="grid3">
    <div class="card">
      <h3>Rate cases</h3>
      <p class="muted">When a utility wants to raise rates &mdash; often to pay
      for grid upgrades driven by data center load &mdash; it files a rate case
      with the PUC. You can intervene.</p>
    </div>
    <div class="card">
      <h3>Large-load tariffs</h3>
      <p class="muted">PUCs set the rules for how large industrial customers
      like data centers connect to and pay for the grid. Custom tariffs can
      shift costs to residential ratepayers.</p>
    </div>
    <div class="card">
      <h3>Consumer complaints</h3>
      <p class="muted">Filing a complaint puts your concerns on the public
      record. PUCs are required to respond, and pattern complaints can trigger
      investigations.</p>
    </div>
  </div>
  <div class="note info"><p><strong>How to use this:</strong> When a data center
  developer applies for a large-load interconnection or a utility files a rate
  case to recover grid upgrade costs, you can intervene at your PUC. Filing a
  consumer complaint puts your concerns on the record. See
  <a href="bills.html">Your bill</a> for how wholesale costs flow to your
  bill.</p></div>
</section>

<section>
  <h2>All 50 states &amp; D.C.</h2>
  <input type="text" id="puc-search" placeholder="Search by state name..."
         autocomplete="off"
         style="width:100%;max-width:400px;background:var(--card);color:var(--ink);
         border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
         font-size:15px;margin-bottom:14px">
  <div style="overflow-x:auto">
  <table id="puc-table">
    <tr><th>State</th><th>Abbrev</th><th>Commission</th><th>Website</th>
    <th>File complaint</th></tr>
    {rows}
  </table>
  </div>
  <p class="muted" id="puc-count">50 states &amp; D.C.</p>
  <p class="muted">URLs are official state PUC pages. Complaint links open the
  consumer-assistance or formal-complaint portal &mdash; procedures vary by
  state. Nebraska (public power state) has a Power Review Board with no
  separate consumer-complaint portal. Texas (PUCT) has deregulated retail but
  still regulates transmission and distribution rates.</p>
</section>

<section>
  <h2>What to do next</h2>
  <p>
    <a class="btn" href="start-here.html">Open the toolkit &mdash; meeting prep &amp; CBA templates</a>
    <a class="btn ghost" href="bills.html">How data center costs reach your bill</a>
    <a class="btn ghost" href="states/index.html">Your state briefing</a>
  </p>
</section>

<script>
(function() {{
  var q = document.getElementById('puc-search');
  var table = document.getElementById('puc-table');
  var ct = document.getElementById('puc-count');
  var rows = Array.from(table.querySelectorAll('tr')).slice(1);
  q.addEventListener('input', function() {{
    var s = q.value.toLowerCase();
    var n = 0;
    rows.forEach(function(r) {{
      var show = !s || r.textContent.toLowerCase().indexOf(s) >= 0;
      r.style.display = show ? '' : 'none';
      if (show) n++;
    }});
    ct.textContent = s ? (n + ' match' + (n === 1 ? '' : 'es')) : '50 states & D.C.';
  }});
}})();
</script>
"""
    return page(
        "State PUC directory — every Public Utility Commission",
        "Public Utility Commissions for all 50 states and D.C. with official websites "
        "and complaint portals. File a complaint or intervene when data "
        "center costs hit your electric bill.",
        body, f"{SITE_URL}/puc",
        jsonld=[
            _breadcrumb(("Home", SITE_URL), ("PUC directory", f"{SITE_URL}/puc")),
            _howto_schema(
                "How to file a PUC complaint about a data center",
                "Find your state's Public Utility Commission, file a consumer "
                "complaint, or intervene in a rate case when data center costs "
                "hit your electric bill.",
                f"{SITE_URL}/puc",
                [
                    ("Find your state PUC",
                     "Search the directory for your state. Every state and D.C. "
                     "has a Public Utility Commission that regulates electricity "
                     "rates and large-load interconnections."),
                    ("Check for an open rate case",
                     "Visit your PUC's website and look for pending dockets. "
                     "When a utility files a rate case to recover grid upgrade "
                     "costs driven by data center load, the docket is public."),
                    ("File a consumer complaint",
                     "Use the complaint link in the directory to open your "
                     "PUC's consumer-assistance portal. Filing puts your "
                     "concerns on the public record and PUCs are required "
                     "to respond."),
                    ("Intervene in the rate case",
                     "Most PUCs allow public intervention in rate cases. File "
                     "a motion to intervene if a utility is seeking rate "
                     "increases tied to data center infrastructure. See the "
                     "electric bill explainer for how wholesale costs flow "
                     "to your bill."),
                ],
                total_time="PT15M",
            ),
            _faq_schema([
                ("What is a PUC and why does it matter for data centers?",
                 "A Public Utility Commission (PUC) approves rate cases, "
                 "large-load tariffs, and interconnection rules. It decides "
                 "whether data center costs land on residential bills. Every "
                 "state has one. Filing a complaint or intervening in a rate "
                 "case puts your concerns on the public record."),
                ("How do I file a complaint about my electric bill going up?",
                 "Find your state in the PUC directory and click the complaint "
                 "link to open the consumer-assistance portal. Pattern "
                 "complaints can trigger PUC investigations into whether rate "
                 "increases are driven by data center infrastructure costs."),
            ]),
        ])


def build_executives():
    """Executives directory + megaprojects — ported from dc_tab.py.

    Both tables are pure constants data. The executives table includes
    verification status from EXEC_VERIFIED. Megaprojects is the top-10
    leaderboard.
    """
    n_exec = len(EXECUTIVES_DF)
    n_companies = EXECUTIVES_DF["company"].nunique()
    n_verified = int(EXECUTIVES_DF["verified"].apply(
        lambda v: has_value(v)).sum())
    n_mega = len(MEGA_PROJECTS_DF)

    cat_labels = {"leadership": "Leadership", "infrastructure": "Infrastructure",
                  "sustainability": "Sustainability", "policy": "Policy"}

    def _link_or_dash(url, text):
        if has_value(url):
            return f'<a href="{esc(url)}">{text}</a>'
        return "—"

    def _exec_row(r):
        status = ("&#9989; " + esc(str(r["verified"]))
                  if has_value(r["verified"]) else "&#9888;&#65039; Unverified")
        return (f"<tr><td>{esc(r['company'])}</td><td>{esc(r['name'])}</td>"
                f"<td>{esc(r['title'])}</td>"
                f"<td>{esc(cat_labels.get(r['category'], r['category']))}</td>"
                f"<td>{status}</td>"
                f"<td>{_link_or_dash(r['verified_source'], 'source')}</td>"
                f"<td>{_link_or_dash(r['linkedin'], 'search')}</td>"
                f"</tr>")

    exec_rows = "\n".join(_exec_row(r) for _, r in EXECUTIVES_DF.iterrows())

    mega_rows = "\n".join(
        f"<tr><td>{esc(r.project)}</td><td>{esc(r.company)}</td>"
        f"<td>{esc(r.location)}</td><td>{esc(r.invest)}</td>"
        f"<td>{esc(r.capacity)}</td><td>{esc(r.status)}</td></tr>"
        for r in MEGA_PROJECTS_DF.itertuples())

    # Operators table
    tier_labels = {"hyperscaler": "Hyperscaler", "ai": "AI / neocloud",
                   "colo": "Colocation / wholesale REIT"}
    op_rows = "\n".join(
        f"<tr><td>{esc(r.operator)}</td><td>{esc(tier_labels.get(r.tier, r.tier))}</td>"
        f"<td>{esc(str(r.owner))}</td><td>{esc(r.model)}</td>"
        f"<td>{cell(r.filing_llc)}</td></tr>"
        for r in OPERATORS_DF.itertuples())

    body = f"""
<header>
  <div class="kicker">Directory</div>
  <h1>Data center operators, executives &amp; megaprojects</h1>
  <p class="sub">Who builds them, who runs them, and the biggest projects under
  construction &mdash; the people and companies behind the campuses in your
  community.</p>
</header>

<section>
  <h2>Operators &amp; owners</h2>
  <p>A campus has up to three separate parties &mdash; the operator (who runs
  it), the owner (often a PE fund), and the tenant (who actually consumes the
  power). Land is bought through single-purpose <strong>shell LLCs</strong>,
  the join key back to county deed records.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Operator</th><th>Category</th><th>Owner / PE parent</th>
    <th>Model</th><th>Filing LLCs</th></tr>
    {op_rows}
  </table>
  </div>
  <p class="muted">Resolving a shell LLC &rarr; operator: county assessor / GIS
  parcel &rarr; grantee LLC on the deed &rarr; state Secretary-of-State business
  database &rarr; registered agent &amp; principals.</p>
</section>

<section>
  <h2>Key executives</h2>
  <p>CEO and data-center leadership at every tracked operator and mega-project
  sponsor. {n_exec} executives across {n_companies} companies &mdash;
  <strong>{n_verified} verified</strong> against the company&rsquo;s own
  leadership page, <strong>{n_exec - n_verified} unverified</strong>.</p>
  {provenance_html("EXECUTIVES_DF")}
  <input type="text" id="exec-search" placeholder="Search by name or company..."
         autocomplete="off"
         style="width:100%;max-width:400px;background:var(--card);color:var(--ink);
         border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
         font-size:15px;margin-bottom:14px">
  <div style="overflow-x:auto">
  <table id="exec-table">
    <tr><th>Company</th><th>Name</th><th>Title</th><th>Category</th>
    <th>Status</th><th>Checked against</th><th>LinkedIn</th></tr>
    {exec_rows}
  </table>
  </div>
  <p class="muted" id="exec-count">{n_exec} executives</p>
  <div class="note warn"><p>Unverified rows are mostly VP- and director-level
  people who appear on no public leadership page; treat their titles as a lead
  to confirm, not a fact. LinkedIn links are search URLs &mdash; check the
  profile matches before connecting.</p></div>
</section>

<section>
  <h2>Megaprojects under construction</h2>
  <p>Top {n_mega} individual megaprojects ranked by announced investment &mdash;
  hundreds of billions in committed capital and tens of GW of new AI compute
  capacity.</p>
  {provenance_html("MEGA_PROJECTS_DF")}
  <div style="overflow-x:auto">
  <table>
    <tr><th>Project</th><th>Company</th><th>Location</th><th>Investment</th>
    <th>Power capacity</th><th>Status</th></tr>
    {mega_rows}
  </table>
  </div>
</section>

<section>
  <h2>What to do with this</h2>
  <p>Know who you&rsquo;re negotiating with. These are the decision-makers and
  the projects driving the build-out.</p>
  <p>
    <a class="btn" href="start-here.html">Open the toolkit &mdash; meeting prep generator</a>
    <a class="btn ghost" href="companies/index.html">Company environmental scorecards</a>
    <a class="btn ghost" href="moratoriums.html">Moratorium tracker</a>
  </p>
</section>

<script>
(function() {{
  var q = document.getElementById('exec-search');
  var table = document.getElementById('exec-table');
  var ct = document.getElementById('exec-count');
  var rows = Array.from(table.querySelectorAll('tr')).slice(1);
  q.addEventListener('input', function() {{
    var s = q.value.toLowerCase();
    var n = 0;
    rows.forEach(function(r) {{
      var show = !s || r.textContent.toLowerCase().indexOf(s) >= 0;
      r.style.display = show ? '' : 'none';
      if (show) n++;
    }});
    ct.textContent = n + ' executive' + (n === 1 ? '' : 's');
  }});
}})();
</script>
"""
    return page(
        "Data center operators, executives & megaprojects",
        "Who builds, owns, and runs US data centers — operator registry, "
        "executive directory with verification status, and the largest "
        "projects under construction.",
        body, f"{SITE_URL}/executives",
        jsonld=_breadcrumb(("Home", SITE_URL), ("Executives", f"{SITE_URL}/executives")))


_MORA_COMPARISON = [
    ("AI GridWatch", 386, 39,
     "Every row sourced, every status derived from a documented end date. "
     "Weakest point: 82 rows still trace to a single roundup article rather "
     "than the ordinance itself."),
    ("Moratorium Nation (mjbommar)", 505, 42,
     "Largest open dataset, geocoded, CC BY. No source-URL column — "
     "ordinance numbers and dates live in prose on its state pages, not in "
     "the machine-readable CSV."),
    ("SAVRN", 298, 43,
     "Every entry links to a primary source and claims weekly "
     "re-verification. No open download and no derived expiry."),
    ("Electric Choice", 321, 32,
     "Calls its own count \"a floor.\" Aggregate methodology note, not "
     "per-row sourcing."),
    ("Interconnected Capital", 268, None,
     "Source column in its data table; updated roughly every two weeks. "
     "No open download."),
    ("NLC Local Action Tracker", 76, None,
     "Counts only confirmed adoptions or documented attempts, which is why "
     "it's smaller — a stricter bar than most of the trackers here."),
]


def build_moratorium_methodology():
    """Explain what this tracker counts and why every count differs.

    Written because six trackers publish six different numbers for the same
    country's worth of moratoriums, and every one of them is defensible
    under its own definition. A reporter who has to pick one cites the
    tracker that shows its work.
    """
    import datetime as _dt

    rows = "\n".join(
        f"<tr><td>{esc(name)}</td><td>{n if n is not None else '—'}</td>"
        f"<td>{s if s is not None else '—'}</td><td>{esc(note)}</td></tr>"
        for name, n, s, note in _MORA_COMPARISON)
    caveat = (registry_provenance("MORATORIUMS_DF") or {}).get("caveat", "")
    body = f"""
<header>
  <div class="kicker">Moratorium tracker</div>
  <h1>How we count data center moratoriums</h1>
  <p class="lede">As of {BUILD_DATE_LONG}, AI GridWatch counts
  {len(MORATORIUMS_DF)} data center moratoriums and pushback actions in
  {MORATORIUMS_DF["state"].nunique()} states, of which
  {int((MORATORIUMS_DF["effective_status"] == "Enacted").sum())} are in
  force today. A row is a documented vote by a council, board, commission or
  legislature to pause, restrict or ban data center development; status is
  derived from the recorded end date, never stored.</p>
  <p class="sub">Six trackers, six different numbers, for the same set of
  towns. Here is our definition, our sourcing bar, and where our count is
  still catching up.</p>
</header>
<section>
  <h2>What counts as a tracked action</h2>
  <p>A row exists when a city council, county board, planning commission, or
  state legislature has taken a documented vote to pause, restrict, or ban
  data center development — a moratorium, an outright zoning prohibition, a
  restrictive rezoning specific to data centers, or a state-level freeze.
  We do <strong>not</strong> count: a proposal that never reached a vote, a
  developer's own project delay, informal opposition with no governmental
  action behind it, or a permit denial for one project that doesn't change
  the underlying zoning for the next one (that belongs on the
  <a href="projects.html">project tracker</a> instead).</p>
</section>
<section>
  <h2>How a row earns a status</h2>
  <p><code>status</code> is what was recorded at the time: Enacted, Proposed,
  Rejected, Vetoed, or Rescinded. <code>effective_status</code> is what's
  true today — an Enacted row past its documented <code>expires</code> date
  reads Expired automatically, with no edit required, because a lapsed
  moratorium cited as current is the fastest way for a resident to lose a
  hearing. Read <code>effective_status</code>; the page and every download
  do.</p>
  <p>Every row also carries a <code>source_kind</code>: <strong>official</strong>
  means the citation is the enacting body's own record — a .gov page, an
  ordinance host, an agenda system. <strong>Roundup</strong> means the same
  URL is cited by several different localities — a compilation article, not
  a primary record of any one of them. <strong>News</strong> is everything
  else. A link is not proof it's the ordinance itself; the badge says which
  kind of link it is.</p>
</section>
<section>
  <h2>Why the count moves</h2>
  <p>Three things change a number here, and they're tracked differently on
  purpose: <code>effective_status</code> is derived fresh on every build, so
  an expiring moratorium becomes "Expired" with no one touching the row.
  New rows are added by a human reading a primary source, never in bulk from
  another tracker. And every build diffs against the last one and logs what
  moved — see <a href="moratoriums.html#data">Changed in the last 7 days</a>
  on the tracker page, or <a href="changes.xml">subscribe by RSS</a>.</p>
</section>
<section>
  <h2>Why every tracker's number is different</h2>
  <p class="muted" style="margin-bottom:12px">Counts as published or reported,
  gathered {_dt.date.today().strftime('%B %Y')}. Not all of these are
  data-center-specific or update on the same cadence — see the note on each.</p>
  <div style="overflow-x:auto">
  <table><tr><th>Tracker</th><th>Rows</th><th>States</th><th>Note</th></tr>
  {rows}</table>
  </div>
  <p class="muted" style="margin-top:10px">The spread comes from definition,
  not diligence: a tracker counting every local "moratorium, ban, or
  restriction" (Moratorium Nation, Electric Choice) will always outnumber one
  counting only confirmed adoptions with a primary source per row (SAVRN,
  us). Neither is wrong; they're answering different questions.</p>
</section>
<section>
  <h2>Where our count is still behind</h2>
  <p>{esc(caveat).replace(chr(10)+chr(10), '</p><p>')}</p>
  <p>As of this build: 82 rows still carry <code>term_kind: unknown</code>
  because the only source found so far is a multi-locality roundup article,
  not the ordinance. That number is public precisely because it's the
  worklist — see the <a href="moratoriums.html">full tracker</a> for the
  current total, and the <a href="{SITE_URL}/open-data">open data page</a>
  for the download.</p>
</section>
<section>
  <h2>Cite this</h2>
  <p>AI GridWatch, "U.S. data center moratorium &amp; community action
  tracker," {_dt.date.today().strftime('%B %Y')},
  <a href="{SITE_URL}/moratoriums">{SITE_URL}/moratoriums</a>. Data licensed
  <a href="{DATA_LICENSE_URL}" rel="license noopener">{DATA_LICENSE}</a> —
  the JSON and CSV downloads on that page carry the same per-row sourcing
  this page describes.</p>
  <p><a class="btn ghost" href="moratoriums.html">&larr; Back to the tracker</a></p>
</section>
"""
    return page(
        "How we count data center moratoriums — AI GridWatch",
        "What counts as a tracked moratorium, how status is derived, and "
        "why every public tracker reports a different number.",
        body, f"{SITE_URL}/moratoriums-methodology", modified=BUILD_DATE,
        jsonld=_breadcrumb(("Home", SITE_URL),
                            ("Moratoriums", f"{SITE_URL}/moratoriums"),
                            ("How we count", f"{SITE_URL}/moratoriums-methodology")))


def build_moratorium_list():
    """Every tracked moratorium on one crawlable page, sortable by state and
    status. The tracker (moratoriums.html) ships only its first 25 rows in
    HTML and loads the rest as JSON, so this page is the one place a crawler
    or an answer engine sees the whole registry with a link to each
    locality's own page. Same discipline as the tracker: effective_status
    only, dates from the parsed `date` at its real precision, and the row's
    own `as_of` as the checked date."""
    df = MORATORIUMS_DF
    total = len(df)
    n_states = df["state"].nunique()
    counts = df["effective_status"].value_counts().to_dict()
    names = _abbr_to_state()
    order = ["Enacted", "Proposed", "Under Review", "Expired", "Rescinded",
             "Rejected", "Defeated", "Vetoed", "Withdrawn"]
    count_bits = [f"{counts[s]:,} {s.lower()}" for s in order if counts.get(s)]

    rows = []
    for m in sorted(df.itertuples(),
                    key=lambda r: (names.get(str(r.state), str(r.state)),
                                   str(r.locality).lower())):
        st_name = names.get(str(m.state), str(m.state))
        status = str(m.effective_status)
        prec = m.date_precision if has_value(m.date_precision) else "day"
        acted = _mora_human_date(m.date, prec) or "—"
        acted_key = str(m.date)[:10] if has_value(m.date) else ""
        if has_value(m.expires):
            ends, ends_key = _mora_human_date(m.expires), str(m.expires)[:10]
        else:
            ends = {"standing": "No end date",
                    "until_event": "On a condition",
                    "fixed_undated": "Not recorded"}.get(m.term_kind, "—")
            ends_key = ""
        checked = _mora_human_date(m.as_of) or "—"
        rows.append(
            f'<tr data-state="{esc(str(m.state))}" data-status="{esc(status)}">'
            f'<td><a href="communities/{_loc_slug(m.locality, m.state)}.html">'
            f'{esc(str(m.locality))}</a></td>'
            f'<td>{esc(st_name)}</td>'
            f'<td>{esc(str(m.level))}</td>'
            f'<td>{_status_badge(status)}</td>'
            f'<td data-k="{esc(acted_key)}">{esc(acted)}</td>'
            f'<td data-k="{esc(ends_key)}">{esc(ends)}</td>'
            f'<td data-k="{esc(str(m.as_of or ""))}">{esc(checked)}</td></tr>')

    state_opts = '<option value="">All states</option>' + "".join(
        f'<option value="{esc(a)}">{esc(names.get(a, a))}</option>'
        for a in sorted(df["state"].dropna().unique(),
                        key=lambda a: names.get(a, a)))
    status_opts = '<option value="">All statuses</option>' + "".join(
        f'<option value="{esc(s)}">{esc(s)} ({counts[s]:,})</option>'
        for s in order if counts.get(s))

    answer = (f"As of {BUILD_DATE_LONG}, AI GridWatch tracks {total:,} data "
              f"center moratoriums and related local and state actions across "
              f"{n_states} states: {', '.join(count_bits)}.")
    body = f"""
<header>
  <div class="kicker">Moratorium tracker</div>
  <h1>Every U.S. data center moratorium, by state and status</h1>
  <p class="lede">{esc(answer)}</p>
  <p class="muted mora-updated"><strong>Last updated:</strong> status
  recalculated {esc(BUILD_DATE_LONG)}. Each row's own "checked" date is when
  its source was last read.</p>
  <p class="sub">Each name opens that place's page, with the source, the term,
  nearby actions and any tracked project. Click a column heading to sort.
  For the map, timeline and deadlines, see the
  <a href="moratoriums.html">moratorium tracker</a>; for how rows are counted,
  the <a href="moratoriums-methodology.html">methodology</a>.</p>
</header>
<section>
  <div class="mora-controls">
    <label>State <select id="mlState">{state_opts}</select></label>
    <label>Status <select id="mlStatus">{status_opts}</select></label>
    <span id="mlCount" class="muted"></span>
  </div>
  <div style="overflow-x:auto">
  <table id="mlTable" class="sortable">
  <thead><tr><th data-col="0">Place</th><th data-col="1">State</th>
  <th data-col="2">Level</th><th data-col="3">Status</th>
  <th data-col="4">Action date</th><th data-col="5">Ends</th>
  <th data-col="6">Checked</th></tr></thead>
  <tbody>
{chr(10).join(rows)}
  </tbody></table>
  </div>
  <p class="muted">"Ends" is the documented end date. An expiry date is the
  earliest a pause could have ended, and extensions are common, so confirm
  with the clerk before citing it. Download the whole list as
  <a href="data/moratoriums.csv">CSV</a> or
  <a href="data/moratoriums.json">JSON</a> (CC BY 4.0).</p>
  <style>
  .mora-controls {{ display:flex; gap:14px; flex-wrap:wrap; align-items:center;
    margin:14px 0 12px; background:var(--card); border:1px solid var(--rule);
    border-radius:12px; padding:14px 16px; }}
  .mora-controls label {{ font-size:13.5px; color:var(--muted); display:flex;
    gap:6px; align-items:center; }}
  #mlTable th {{ cursor:pointer; white-space:nowrap; }}
  #mlTable th[aria-sort="ascending"]::after {{ content:" \\25B2"; font-size:10px; }}
  #mlTable th[aria-sort="descending"]::after {{ content:" \\25BC"; font-size:10px; }}
  </style>
  <script>
  (function(){{
    var t=document.getElementById('mlTable'); if(!t) return;
    var tb=t.tBodies[0], rows=Array.prototype.slice.call(tb.rows);
    var st=document.getElementById('mlState'), ss=document.getElementById('mlStatus');
    var cnt=document.getElementById('mlCount');
    function key(r,c){{var td=r.cells[c];return td.getAttribute('data-k')||td.textContent.trim().toLowerCase();}}
    function filter(){{
      var a=st.value, b=ss.value, n=0;
      rows.forEach(function(r){{
        var ok=(!a||r.getAttribute('data-state')===a)&&(!b||r.getAttribute('data-status')===b);
        r.style.display=ok?'':'none'; if(ok) n++;
      }});
      cnt.textContent=n.toLocaleString()+' of '+rows.length.toLocaleString()+' shown';
      var q=new URLSearchParams(location.search);
      a?q.set('state',a):q.delete('state'); b?q.set('status',b):q.delete('status');
      var s=q.toString(); history.replaceState(null,'',location.pathname+(s?'?'+s:''));
    }}
    Array.prototype.forEach.call(t.tHead.rows[0].cells,function(th){{
      th.addEventListener('click',function(){{
        var c=+th.getAttribute('data-col'), asc=th.getAttribute('aria-sort')!=='ascending';
        Array.prototype.forEach.call(t.tHead.rows[0].cells,function(h){{h.removeAttribute('aria-sort');}});
        th.setAttribute('aria-sort',asc?'ascending':'descending');
        rows.sort(function(x,y){{var p=key(x,c),q=key(y,c);
          if(p===q) return 0; if(!p) return 1; if(!q) return -1;
          return (p<q?-1:1)*(asc?1:-1);}});
        rows.forEach(function(r){{tb.appendChild(r);}});
      }});
    }});
    var q=new URLSearchParams(location.search);
    if(q.get('state')) st.value=q.get('state');
    if(q.get('status')) ss.value=q.get('status');
    st.addEventListener('change',filter); ss.addEventListener('change',filter);
    filter();
  }})();
  </script>
</section>
"""
    return page(
        "Every U.S. data center moratorium, by state and status",
        answer + " Sourced, dated, one page per place.",
        body, f"{SITE_URL}/moratoriums-list",
        og_image=_og_image("moratoriums"), modified=BUILD_DATE,
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Moratoriums", f"{SITE_URL}/moratoriums"),
                        ("Full list", f"{SITE_URL}/moratoriums-list")),
            _dataset_schema(
                "U.S. data center moratoriums by state and status",
                f"{total} data center moratoriums, bans, and related local "
                f"and state actions across {n_states} states, each with a "
                f"source, verification date, and derived status.",
                f"{SITE_URL}/moratoriums-list",
                [("application/json", f"{SITE_URL}/data/moratoriums.json"),
                 ("text/csv", f"{SITE_URL}/data/moratoriums.csv")],
                keywords=["data center moratorium", "data center ban",
                          "county moratorium", "zoning"]),
        ])


def build_moratoriums():
    total = len(MORATORIUMS_DF)
    n_states = MORATORIUMS_DF["state"].nunique()
    # "In force" counts effective status, so an expired term stops inflating
    # the headline number the day it lapses.
    enacted = len(MORATORIUMS_DF[MORATORIUMS_DF["effective_status"] == "Enacted"])
    proposed = len(MORATORIUMS_DF[MORATORIUMS_DF["effective_status"] == "Proposed"])
    verified = int(MORATORIUMS_DF["verified"].sum())
    official_sourced = int((MORATORIUMS_DF["source_kind"] == "official").sum())

    # A row's filterable status is its effective status, plus a "Unverified"
    # pseudo-status so the filter can isolate rows with no source on record —
    # that's the badge the table itself shows for them.
    def _row_status(m):
        vals = [str(getattr(m, "effective_status", "") or "")]
        if not bool(getattr(m, "verified", True)):
            vals.append("Unverified")
        return "|".join(v for v in vals if v)

    MORA_PAGE = 25
    # The table is the heaviest thing on the site's heaviest page: ~390 rows
    # of notes and provenance was 300 KB of the 450 KB moratoriums.html. Only
    # the first page ships in the HTML; the rest is the same server-rendered
    # cells, written once to data/moratoriums-table.json and fetched the
    # first time a reader filters, searches, pages, or arrives on a #row
    # deep link. Rendering stays in Python so the JSON rows are byte-for-byte
    # what the static rows would have been. Every locality still has its own
    # crawlable page under /communities/, linked from the index and the
    # state pages, so nothing leaves the index by moving off this page.
    _table_rows = [
        {"id": str(m.id), "state": str(m.state), "status": _row_status(m),
         "html": (
            f"<td><a href=\"communities/{_loc_slug(m.locality, m.state)}.html\">"
            f"{esc(str(m.locality))}</a></td>"
            f"<td><a href=\"states/{slugify(STATE_PUCS_DF[STATE_PUCS_DF['abbrev'] == m.state].iloc[0]['state'])}.html\">"
            f"{esc(str(m.state))}</a></td>"
            f"<td>{esc(str(m.level))}</td>"
            f"<td>{_mora_status_cell(m)}</td>"
            f"<td>{cell(m.when)}</td>"
            f"<td>{cell(m.note, dash='')}</td>"
            f"<td>{_mora_source_cell(m)}</td>")}
        for m in MORATORIUMS_DF.itertuples()]
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "moratoriums-table.json").write_text(
        json.dumps({"count": len(_table_rows), "rows": _table_rows},
                   ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")
    rows = "\n".join(
        f"<tr id=\"{esc(r['id'])}\" data-state=\"{esc(r['state'])}\" "
        f"data-status=\"{esc(r['status'])}\">{r['html']}</tr>"
        for r in _table_rows[:MORA_PAGE])

    # Filter options. State dropdown labels use full state names (looked up
    # from the PUC table) but filter on the abbreviation the column carries.
    _abbrev_to_name = dict(zip(STATE_PUCS_DF["abbrev"], STATE_PUCS_DF["state"]))
    _covered = sorted(MORATORIUMS_DF["state"].dropna().unique(),
                      key=lambda a: _abbrev_to_name.get(a, a))
    mora_state_options = '<option value="">All states</option>' + "".join(
        f'<option value="{esc(str(a))}">{esc(_abbrev_to_name.get(a, str(a)))}</option>'
        for a in _covered)
    _statuses = sorted(MORATORIUMS_DF["effective_status"].dropna().unique())
    if not bool(MORATORIUMS_DF["verified"].all()):
        _statuses = _statuses + ["Unverified"]
    mora_status_options = '<option value="">All statuses</option>' + "".join(
        f'<option value="{esc(str(s))}">{esc(str(s))}</option>' for s in _statuses)

    outcomes = "\n".join(_outcome_card(o) for o in MORATORIUM_OUTCOMES)
    schema_rows = "\n".join(
        f"<tr><td><code>{esc(c)}</code></td><td>{esc(d)}</td></tr>"
        for c, d in MORATORIUM_SCHEMA)

    # Deadlines go above the table. A 900-row table is reference material;
    # "this lapses in three days" is the thing someone needs to act on, and
    # burying it under everything else is how it gets missed.
    _alerts = build_alerts()
    alerts_html = ""
    if _alerts:
        def _alert_li(a):
            return (f'<li><strong>{esc(a["title"])}</strong><br>'
                    f'<span class="muted">{esc(a["body"])}</span></li>')

        # Only the first few are urgent enough to be worth unconditional
        # screen space; the rest are a list to scan on purpose, not to scroll
        # past on the way to the table.
        _lead, _rest = _alerts[:6], _alerts[6:]
        items = "\n".join(_alert_li(a) for a in _lead)
        rest_html = ""
        if _rest:
            rest_html = (
                f'<details class="more"><summary>{len(_rest)} more '
                f'{"deadline" if len(_rest) == 1 else "deadlines"} in this '
                f'window</summary><ul>'
                + "\n".join(_alert_li(a) for a in _rest) + '</ul></details>')
        alerts_html = f"""
<section>
  <h2>Deadlines in the next {ALERT_LOOKAHEAD} days</h2>
  <p class="muted" style="margin-bottom:12px">Derived from documented end
  dates. Moratoriums are routinely extended, so treat these as the earliest a
  pause could end — a prompt to call the clerk, not a conclusion.
  <a href="alerts.xml">Subscribe by RSS</a> ·
  <a href="data/alerts.json">JSON</a></p>
  <ul>{items}</ul>
  {rest_html}
</section>"""

    # Changed since the last build — the RSS feed's on-page counterpart.
    # First build ever has no prior snapshot to diff against, so the log is
    # empty on that run by design; see _mora_detect_changes.
    import datetime as _dt3
    _week_ago = (_dt3.date.today() - _dt3.timedelta(days=7)).isoformat()
    _recent_changes = sorted(
        (c for c in _MORA_CHANGES_LOG if c["date"] >= _week_ago),
        key=lambda c: c["date"], reverse=True)
    _CHANGE_KIND_LABEL = {"status_changed": "Status changed",
                           "extended": "Extended", "shortened": "Shortened"}
    _real_changes = [c for c in _recent_changes if c["kind"] != "added"]
    _added_changes = [c for c in _recent_changes if c["kind"] == "added"]
    changes_html = ""
    if _real_changes or _added_changes:
        _items = ""
        if _real_changes:
            _items = "\n".join(
                f'<li><a href="#{esc(c["id"])}"><strong>{esc(c["locality"])}</strong></a> '
                f'— <span class="badge">{esc(_CHANGE_KIND_LABEL.get(c["kind"], c["kind"]))}</span> '
                f'<span class="muted">{esc(c["detail"])}</span></li>'
                for c in _real_changes[:20])
        _nr = len(_real_changes)
        _na = len(_added_changes)
        _real_line = (f'{_nr} status change{"s" if _nr != 1 else ""}'
                      if _nr else "No status changes")
        _added_line = (f', plus {_na} row{"s" if _na != 1 else ""} '
                       'newly added to the tracker' if _na else "")
        changes_html = f"""
<section>
  <h2>Changed in the last 7 days</h2>
  <p class="muted" style="margin-bottom:12px">{_real_line} — pauses
  enacted, extended, lapsed or rescinded{_added_line}.
  <a href="changes.html">Full week-by-week log</a> ·
  <a href="changes.xml">Subscribe by RSS</a></p>
  {"<ul>" + _items + "</ul>" if _items else ""}
</section>"""

    _map_svg = _mora_map_svg()
    _timeline_svg = _mora_timeline_svg()
    map_timeline_html = ""
    if _map_svg or _timeline_svg:
        map_timeline_html = f"""
<section>
  <h2>Where and when</h2>
  <div class="mora-viz-grid">
    <div>
      <h3 style="margin:0 0 8px;font-size:15px">Every tracked local action</h3>
      {_map_svg}
    </div>
    <div>
      <h3 style="margin:0 0 8px;font-size:15px">Actions by month</h3>
      {_timeline_svg}
    </div>
  </div>
  <style>
  /* Stacked, not side by side: the timeline SVG carries a min-width that
     squeezed the map into a third of the row. The map is the page's one
     picture of the whole country and gets the full width. */
  .mora-viz-grid {{ display:grid; grid-template-columns:1fr; gap:24px; }}
  .mora-map-wrap {{ border:1px solid var(--rule); border-radius:12px;
    background:var(--card); padding:10px; }}
  .mora-map-wrap svg {{ background:var(--map-bg); border-radius:8px; }}
  :root {{ --map-bg:transparent; }}
  :root[data-theme="light"] {{ --map-bg:#1a2233; }}
  @media (prefers-color-scheme:light) {{
    :root:not([data-theme="dark"]) {{ --map-bg:#1a2233; }} }}
  .mora-map-wrap a circle {{ transition:r .1s ease; }}
  .mora-map-wrap a:hover circle {{ r:6; }}
  .mora-map-legend {{ display:flex; flex-wrap:wrap; gap:12px; align-items:center;
    margin-top:8px; font-size:12.5px; color:var(--muted); }}
  .mora-map-legend-item {{ display:inline-flex; align-items:center; gap:5px; }}
  .mora-map-legend-item i {{ width:9px; height:9px; border-radius:50%;
    display:inline-block; }}
  .mora-tl-wrap {{ border:1px solid var(--rule); border-radius:12px;
    background:var(--card); padding:10px; }}
  .mora-tl-label {{ font-size:9px; fill:var(--muted); }}
  .mora-tl-grid {{ stroke:var(--rule); stroke-width:1; }}
  </style>
</section>"""

    body = f"""
<header>
  <div class="kicker">Community tracker</div>
  <h1>Data center moratoriums &amp; pushback</h1>
  <p class="lede">As of {BUILD_DATE_LONG}, this tracker lists {total} data
  center moratoriums and pushback actions across {n_states} states:
  {enacted} in force today, {proposed} proposed, and {verified} carrying a
  primary source and a verification date.</p>
  <p class="sub">Every community that pressed pause on data center
  development — bans, moratoria, zoning fights, and the outcomes. Each row
  shows where it came from and when it was last checked.</p>
</header>
<div class="stats">
  <div class="stat"><b>{total}</b><span>tracked actions</span></div>
  <div class="stat"><b>{n_states}</b><span>states</span></div>
  <div class="stat"><b>{enacted}</b><span>in force today</span></div>
  <div class="stat"><b>{proposed}</b><span>proposed or pending</span></div>
  <div class="stat"><b>{verified}/{total}</b><span>source-verified</span></div>
  <div class="stat"><b>{official_sourced}</b><span>cite the enacting body's own record</span></div>
</div>
{map_timeline_html}
{alerts_html}
{changes_html}
{_mora_shape_html()}
<section>
  <h2>All tracked moratoriums</h2>
  <p class="muted" style="margin-bottom:12px">Status is what applies
  <em>today</em>: a moratorium with a documented end date flips to
  <span class="badge badge-expired">Expired</span> on its own once that date
  passes. Rows marked <span class="unverified">Unverified</span> have not been
  read against a primary source — treat them as a lead to check, not a fact to
  cite. Extensions are common, so an expiry date is the earliest a pause could
  have ended, not proof that it did. The table pages in {MORA_PAGE} rows at a
  time — filter or search to narrow it, or <em>Show all</em> before printing or
  using Ctrl-F, since hidden rows are invisible to both.</p>
  <div class="mora-controls">
    <label>State
      <select id="moraStateFilter">{mora_state_options}</select>
    </label>
    <label>Status
      <select id="moraStatusFilter">{mora_status_options}</select>
    </label>
    <label style="flex:1">Search
      <input id="moraKeyword" type="search" placeholder="locality, note, e.g. Loudoun, zoning, 350,000">
    </label>
    <button id="moraReset" class="btn ghost" type="button"
      style="padding:6px 12px;font-size:13px">Reset</button>
  </div>
  <p id="moraCount" class="muted" style="margin:0 0 10px"></p>
  <div style="overflow-x:auto">
  <table id="moraTable"><tr><th>Locality</th><th>State</th><th>Level</th>
  <th>Status</th><th>When</th><th>Note</th><th>Source</th></tr>
  {rows}</table>
  </div>
  <noscript><p class="muted">Showing the first {MORA_PAGE} of {total}. The
  full list is on the <a href="moratoriums-list.html">full moratorium
  list</a> and in the <a href="data/moratoriums.csv">CSV download</a>.</p>
  </noscript>
  <p class="muted">All {total} on one page, sortable by state and status:
  <a href="moratoriums-list.html">full moratorium list &rarr;</a></p>
  <p id="moraMore" style="margin:12px 0 0;display:none">
    <button id="moraMoreBtn" class="btn ghost" type="button"></button>
    <button id="moraAllBtn" class="btn ghost" type="button">Show all</button>
  </p>
  <p id="moraNoResults" class="muted" style="display:none">No moratoriums match
  those filters. Try a broader status or clear the search.</p>
  <style>
  .mora-controls {{ display:flex; gap:14px; flex-wrap:wrap; align-items:center;
    margin:14px 0 12px; background:var(--card); border:1px solid var(--rule);
    border-radius:12px; padding:14px 16px; }}
  .mora-controls label {{ font-size:13.5px; color:var(--muted); display:flex;
    gap:6px; align-items:center; }}
  .mora-controls select, .mora-controls input[type=search] {{ padding:7px 11px;
    border-radius:8px; border:1px solid var(--rule);
    background:var(--tint); color:var(--ink); font-size:14px;
    min-width:160px; }}
  .mora-controls input[type=search] {{ flex:1; min-width:200px; }}
  </style>
  <script>
  (function() {{
    var stateSel = document.getElementById('moraStateFilter');
    var statusSel = document.getElementById('moraStatusFilter');
    var kw = document.getElementById('moraKeyword');
    var reset = document.getElementById('moraReset');
    var count = document.getElementById('moraCount');
    var none = document.getElementById('moraNoResults');
    var more = document.getElementById('moraMore');
    var moreBtn = document.getElementById('moraMoreBtn');
    var allBtn = document.getElementById('moraAllBtn');
    var table = document.getElementById('moraTable');
    var rows = Array.prototype.slice.call(
      document.querySelectorAll('#moraTable tr[data-state]'));

    // Only the first page is in the HTML. The rest arrives from JSON the
    // first time anything needs it (a filter, a search, paging, a #row
    // link) and replaces the static rows in place.
    var PAGE = {MORA_PAGE};
    var TOTAL = {total};
    var limit = PAGE;
    var loaded = false, loading = null;

    function ensureAll(cb) {{
      if (loaded) {{ cb(); return; }}
      if (!loading) {{
        count.textContent = 'Loading all ' + TOTAL + ' rows…';
        loading = fetch('data/moratoriums-table.json')
          .then(function(r) {{ return r.json(); }})
          .then(function(d) {{
            var esc = function(v) {{ return String(v).replace(/"/g, '&quot;'); }};
            var html = d.rows.map(function(r) {{
              return '<tr id="' + esc(r.id) + '" data-state="' + esc(r.state)
                   + '" data-status="' + esc(r.status) + '">' + r.html + '</tr>';
            }}).join('');
            rows.forEach(function(tr) {{ tr.parentNode.removeChild(tr); }});
            table.tBodies[0].insertAdjacentHTML('beforeend', html);
            rows = Array.prototype.slice.call(
              document.querySelectorAll('#moraTable tr[data-state]'));
            loaded = true;
          }})
          .catch(function() {{
            count.textContent = 'Could not load the full table — try the '
                              + 'CSV download below.';
          }});
      }}
      loading.then(cb);
    }}

    function apply() {{
      var state = stateSel.value;
      var status = statusSel.value;
      var kwVal = (kw.value || '').trim().toLowerCase();
      var matched = 0, shown = 0;
      rows.forEach(function(tr) {{
        var statuses = (tr.getAttribute('data-status') || '').split('|').filter(Boolean);
        var text = tr.textContent.toLowerCase();
        var match = (!state || tr.getAttribute('data-state') === state)
                  && (!status || statuses.indexOf(status) !== -1)
                  && (!kwVal || text.indexOf(kwVal) !== -1);
        if (match) matched++;
        var visible = match && matched <= limit;
        tr.style.display = visible ? '' : 'none';
        if (visible) shown++;
      }});
      if (!loaded) matched = TOTAL;
      var hidden = matched - shown;
      if (state || status || kwVal) {{
        var parts = [(hidden ? shown + ' of ' + matched : String(matched))
                     + (matched === 1 ? ' moratorium' : ' moratoriums')];
        if (state) parts.push(stateSel.options[stateSel.selectedIndex].text);
        if (status) parts.push(status);
        if (kwVal) parts.push('"' + kwVal + '"');
        count.textContent = parts.join(' · ');
      }} else {{
        count.textContent = (hidden ? shown + ' of ' + TOTAL + ' shown · '
                                    : '') + TOTAL + ' tracked actions';
      }}
      more.style.display = hidden ? '' : 'none';
      moreBtn.textContent = 'Show ' + Math.min(PAGE, hidden) + ' more';
      allBtn.style.display = (hidden > PAGE) ? '' : 'none';
      none.style.display = ((state || status || kwVal) && matched === 0) ? '' : 'none';
      var qs = new URLSearchParams();
      if (state) qs.set('state', state);
      if (status) qs.set('status', status);
      if (kwVal) qs.set('q', kwVal);
      var qStr = qs.toString();
      history.replaceState(null, '', (qStr ? ('?' + qStr) : location.pathname)
                                     + location.hash);
    }}

    function refilter() {{ limit = PAGE; ensureAll(apply); }}
    stateSel.addEventListener('change', refilter);
    statusSel.addEventListener('change', refilter);
    kw.addEventListener('input', refilter);
    reset.addEventListener('click', function() {{
      stateSel.value = ''; statusSel.value = ''; kw.value = ''; refilter();
    }});
    moreBtn.addEventListener('click', function() {{
      limit += PAGE; ensureAll(apply); }});
    allBtn.addEventListener('click', function() {{
      ensureAll(function() {{ limit = rows.length; apply(); }}); }});

    var q = new URLSearchParams(location.search);
    if (q.get('state')) stateSel.value = q.get('state');
    if (q.get('status')) statusSel.value = q.get('status');
    if (q.get('q')) kw.value = q.get('q');
    var hashId = (location.hash || '').slice(1);
    if (hashId && !document.getElementById(hashId)) {{
      // A #row link from the change feed or an alert: load everything,
      // show all, then jump to the row.
      ensureAll(function() {{
        limit = rows.length; apply();
        var el = document.getElementById(hashId);
        // The browser's own fragment scroll fires on `load`, which can be
        // well after this callback, and lands where the row sat before the
        // full table rendered. Keep nudging until the row is actually on
        // screen or three seconds pass.
        if (el) {{
          var tries = 0;
          (function nudge() {{
            var r = el.getBoundingClientRect();
            if (window.innerHeight &&
                (r.top < 0 || r.bottom > window.innerHeight))
              el.scrollIntoView({{block: 'center'}});
            if (++tries < 12) setTimeout(nudge, 250);
          }})();
        }}
      }});
    }} else if (stateSel.value || statusSel.value || kw.value) {{
      ensureAll(apply);
    }} else {{
      apply();
    }}
  }})();
  </script>
  {provenance_html("MORATORIUMS_DF")}
  <p class="muted" style="margin-top:10px">See the full interactive map and
  filters in the <a href="start-here.html">GridWatch toolkit</a>, or read
  <a href="moratoriums-methodology.html">how we count</a> — what qualifies as
  a tracked action, and why our number differs from every other public
  tracker's.</p>
</section>
<section id="data">
  <h2>Use this data</h2>
  <p>The whole tracker, with per-row sources, verification dates and derived
  expiry, as a documented download. Free to reuse with attribution
  (<a href="{DATA_LICENSE_URL}" rel="license noopener">{DATA_LICENSE}</a>) —
  cite it, chart it, or load it into your own tracker.
  <a href="changes.xml">Subscribe to changes by RSS</a>.</p>
  {_dl_grid(
      _download_card("data/moratoriums.json", "moratoriums.json", "json",
                     f"{total} tracked actions · sources + derived expiry",
                     size_from="data/moratoriums.json"),
      _download_card("data/moratoriums.csv", "moratoriums.csv", "csv",
                     "Spreadsheet-ready · one row per action",
                     size_from="data/moratoriums.csv"),
      _download_card("data/moratoriums-summary.json", "moratoriums-summary.json",
                     "json", "Counts by state and status, plus what expires soon — for embeds",
                     size_from="data/moratoriums-summary.json"))}
  <details class="more">
    <summary>Schema — {len(MORATORIUM_SCHEMA)} fields</summary>
    <div style="overflow-x:auto">
    <table><tr><th>Field</th><th>Meaning</th></tr>
    {schema_rows}</table>
    </div>
    <p class="muted" style="margin-top:10px">Read <code>effective_status</code>,
    not <code>status</code>: a moratorium whose documented term has run out
    reads <em>Expired</em> there, and that is the field the page itself
    renders. Rows with <code>verified: false</code> have no source on record —
    they are leads to check, not facts to cite.</p>
  </details>
  <details class="more">
    <summary>Embed the tracker on your own site</summary>
    <p class="muted">Self-contained and filterable by state. It updates when
    this page does, so you are not maintaining a copy.</p>
    <pre style="overflow-x:auto"><code>&lt;iframe src="{SITE_URL}/embed/moratoriums.html"
        width="100%" height="560" style="border:0"
        title="Data center moratorium tracker"&gt;&lt;/iframe&gt;
&lt;p&gt;Data: &lt;a href="{SITE_URL}/moratoriums"&gt;AI GridWatch
  moratorium tracker&lt;/a&gt; (CC BY 4.0)&lt;/p&gt;</code></pre>
    <p class="muted">Please keep the attribution line under the widget — links
    inside an iframe don't credit the source, and the CC BY 4.0 license asks
    for attribution.</p>
    <p><a href="embed/moratoriums.html" target="_blank" rel="noopener">Preview it &rarr;</a></p>
  </details>
</section>
{_mora_report_html()}
<section>
  <h2>What happened next: case studies</h2>
  <p class="muted" style="margin-bottom:14px">Six communities that took
  action — what they won, what they lost, and what changed.</p>
  {outcomes}
</section>
<section>
  <h2>Your community is next?</h2>
  <p>The toolkit generates a full action pack — impact numbers, CBA targets,
  meeting scripts, and letters — customized for your state and situation.</p>
  <p><a class="btn" href="start-here.html">Start here &rarr;</a>
  <a class="btn ghost" href="health-risks.html">The health risks, sourced</a></p>
</section>
"""
    return page(
        (f"Data center moratoriums by state: {enacted} in force "
         f"({_build_dt.date.today().strftime('%b %Y')})"),
        f"As of {BUILD_DATE_LONG}: {total} data center moratoriums and "
        f"community actions across {n_states} states, {enacted} in force, "
        f"each with a primary source and end date.",
        body, f"{SITE_URL}/moratoriums",
        og_image=_og_image("moratoriums"), modified=BUILD_DATE,
        og_extra='<link rel="alternate" type="application/rss+xml" '
                 f'title="AI GridWatch — tracker changes" href="{SITE_URL}/changes.xml">'
                 '<link rel="alternate" type="application/rss+xml" '
                 f'title="AI GridWatch — expiring pauses" href="{SITE_URL}/alerts.xml">',
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Moratoriums", f"{SITE_URL}/moratoriums")),
            _dataset_schema(
                "U.S. data center moratorium & community action tracker",
                f"{total} data center moratoriums, bans, and community actions "
                f"across {n_states} states, each with a primary source, "
                f"verification date, and derived expiry status.",
                f"{SITE_URL}/moratoriums",
                [("application/json", f"{SITE_URL}/data/moratoriums.json"),
                 ("text/csv", f"{SITE_URL}/data/moratoriums.csv")],
                keywords=["data center moratorium", "data center ban",
                          "zoning", "community benefit agreement",
                          "utility rates", "AI data center"]),
            _faq_schema([
                ("Can a town or state ban or pause data center development?",
                 f"Yes. Communities across the country have enacted moratoriums, "
                 f"zoning changes, and outright bans. GridWatch tracks {total} such "
                 f"actions across {n_states} states. A moratorium is a temporary "
                 f"pause, usually enacted by local or state government, that gives a "
                 f"community time for infrastructure and rules to catch up."),
                ("Are data center moratoriums permanent?",
                 "Usually not. Most have a documented end date and are frequently "
                 "extended. On this tracker a moratorium with a term flips to "
                 "“Expired” automatically once that date passes, so always "
                 "confirm current status with the locality before citing it: an "
                 "expiry date is the earliest a pause could have ended, not proof "
                 "that it did."),
                ("Can I reuse the moratorium tracker data?",
                 "Yes. The full tracker — with per-row sources, verification "
                 "dates, and derived expiry — is available as documented JSON "
                 "and CSV under a CC BY 4.0 license. You're free to cite it, chart "
                 "it, or load it into your own tracker with attribution."),
            ]),
        ])


# Locality labels that have been renamed since the pages were first indexed.
# Renaming a row in MORATORIUMS_DF silently changes its community-page URL, so
# the old path starts 404-ing for anyone holding a link — and these pages are
# handed out at hearings. Map old slug -> current (locality, state) and the
# build emits a permanent redirect. Add an entry whenever you relabel a row.
_COMMUNITY_SLUG_ALIASES = {
    # Unigov makes Indianapolis and Marion County one jurisdiction, and the
    # queue carried the same moratorium under both names; relabelled 2026-08-23.
    "indianapolis-in": ("Indianapolis (Marion County)", "IN"),
    # Augusta and Augusta-Richmond County are one consolidated government;
    # the two rows carried the same moratorium, merged 2026-10-15.
    "augusta-richmond-county-ga": ("Augusta", "GA"),
}


def _loc_slug(locality, state):
    """URL slug for a locality page — unique because (locality, state) is.

    slugify() is only safe for state names; locality names carry parens,
    periods, apostrophes and even slashes ("New York (S10642/A11560)"),
    so squash every non-alphanumeric run instead.
    """
    s = re.sub(r"[^a-z0-9]+", "-", str(locality).lower()).strip("-")
    return f"{s}-{str(state).lower()}"


def _abbr_to_state():
    return dict(zip(STATE_PUCS_DF["abbrev"], STATE_PUCS_DF["state"]))


def _local_projects_section_html(locality, state):
    """"The project on the table" section — the tracked PROJECTS_DF rows for
    this (locality, state), with the derived stage, the key facts, the last
    few dated events, and a link into the full dossier on projects.html.
    Shared by build_community() and build_locality_news_page() the same way
    the body/officials sections are: a resident who lands on their own town's
    page from a search should see the project, not just the headlines."""
    base = str(locality).split(" (")[0].strip().lower()

    def _matches(r):
        if str(r.get("state")) != str(state):
            return False
        raw = str(r.get("locality", ""))
        if raw.split(" (")[0].strip().lower() == base:
            return True
        # A project inside a town the county's moratorium does not reach
        # ("Marion (Grant County)") still belongs on the county's page —
        # the parenthetical is where the row says which county that is.
        paren = re.search(r"\(([^)]*)\)", raw)
        return bool(paren and paren.group(1).strip().lower() == base)

    rows = [r for r in PROJECTS_DF.to_dict("records") if _matches(r)]
    if not rows:
        return ""
    blocks = []
    for r in rows:
        facts = []
        for label, key in (("Operator", "operator"), ("Owner", "owner"),
                           ("Tenant", "tenant"), ("Filing LLC", "filing_llc")):
            if has_value(r.get(key)):
                facts.append(f"<strong>{label}:</strong> {esc(str(r[key]))}")
        if has_value(r.get("size_mw")):
            facts.append(f'<strong>Size:</strong> {int(r["size_mw"]):,} MW')
        if has_value(r.get("acres")):
            facts.append(f'<strong>Acres:</strong> {int(r["acres"]):,}')
        facts_html = f'<p>{" · ".join(facts)}</p>' if facts else ""
        note_html = f'<p>{esc(str(r["note"]))}</p>' if has_value(r.get("note")) else ""
        action = (f'<p class="note"><strong>Next:</strong> '
                  f'{esc(str(r["next_action"]))}</p>'
                  if has_value(r.get("next_action")) else "")
        events = sorted(PROJECT_EVENTS.get(r.get("id")) or [],
                        key=lambda e: str(e.get("date") or ""), reverse=True)[:6]
        ev_html = ""
        if events:
            items = "\n".join(
                f'<li><strong>{esc(str(e.get("date", "")))}</strong> — '
                f'{esc(str(e.get("summary", "")))}'
                + (f' · <a href="{esc(str(e["source"]))}" rel="nofollow noopener" '
                   f'target="_blank">source</a>' if has_value(e.get("source")) else "")
                + '</li>'
                for e in events)
            ev_html = (f"<h3>Latest in the record</h3><ul>{items}</ul>"
                       f'<p class="muted">Full dated timeline on the '
                       f'<a href="../projects/{esc(str(r.get("id", "")))}.html">'
                       f'project tracker</a>.</p>')
        src = ""
        if has_value(r.get("source")):
            on = (f' Read {esc(str(r["as_of"]))}.'
                  if has_value(r.get("as_of")) else "")
            src = (f'<p class="muted"><a href="{esc(str(r["source"]))}" '
                   f'rel="nofollow noopener" target="_blank">Source</a>.{on}</p>')
        blocks.append(
            f'<h3>{esc(str(r.get("name", "")))} — '
            f'{_status_badge(str(r.get("stage", "")))}</h3>'
            f"{facts_html}{note_html}{action}{ev_html}{src}")
    plural = "s" if len(rows) > 1 else ""
    return f"""
<section>
  <h2>The project{plural} on the table</h2>
  {"".join(blocks)}
</section>"""


def _local_body_section_html(locality, state):
    """"Where the decision gets made" section — only when a curated
    LOCAL_BODIES_DF row exists for this (locality, state). Shared by
    build_community() (moratorium towns) and build_locality_news_page()
    (news-only towns), so both surface the same verified governing-body info
    whenever it's on file."""
    bodies = LOCAL_BODIES_DF[(LOCAL_BODIES_DF["locality"] == locality)
                             & (LOCAL_BODIES_DF["state"] == str(state))]
    if bodies.empty:
        return ""
    b = bodies.iloc[0]
    contact_bits = " · ".join(
        x for x in (
            f'<a href="mailto:{esc(str(b["email"]))}">{esc(str(b["email"]))}</a>'
            if has_value(b["email"]) else "",
            esc(str(b["phone"])) if has_value(b["phone"]) else "",
            f'<a href="{esc(str(b["website"]))}" rel="nofollow noopener" '
            f'target="_blank">website</a>' if has_value(b["website"]) else "",
        ) if x)
    agenda = (f'<p><a class="btn ghost" href="{esc(str(b["agenda_url"]))}" '
              f'rel="nofollow noopener" target="_blank">Meeting agendas '
              f'&rarr;</a></p>' if has_value(b["agenda_url"]) else "")
    return f"""
<section>
  <h2>Where the decision gets made</h2>
  <p><strong>{esc(str(b["body"]))}</strong> — {esc(str(b["decides"]))}</p>
  <p><strong>Meets:</strong> {esc(str(b["meets"]))}<br>
  <strong>Where:</strong> {esc(str(b["where"]))}</p>
  <p><strong>Public comment:</strong> {esc(str(b["comment_process"]))}</p>
  {f'<p>{contact_bits}</p>' if contact_bits else ''}
  {agenda}
  <p class="muted">Read from
  <a href="{esc(str(b["source"]))}" rel="nofollow noopener" target="_blank">the
  official page</a> on {esc(str(b["as_of"]))}. Meeting details change —
  confirm before you go.</p>
</section>"""


def _local_officials_section_html(locality, state):
    """"Who votes on it" section — only when curated LOCAL_OFFICIALS_DF rows
    exist for this (locality, state). Shared the same way as
    _local_body_section_html above."""
    offs = LOCAL_OFFICIALS_DF[(LOCAL_OFFICIALS_DF["locality"] == locality)
                              & (LOCAL_OFFICIALS_DF["state"] == str(state))]
    if offs.empty:
        return ""
    rows = "\n".join(
        f"<tr><td>{esc(str(o.name))}</td><td>{cell(o.role)}</td>"
        f"<td>{cell(o.email)}</td><td>{cell(o.phone)}</td>"
        # Blank stance means "not recorded", never "neutral".
        f"<td>{cell(o.stance, dash='not recorded')}</td></tr>"
        for o in offs.itertuples())
    return f"""
<section>
  <h2>Who votes on it</h2>
  <table><tr><th>Name</th><th>Role</th><th>Email</th><th>Phone</th>
  <th>Recorded stance</th></tr>{rows}</table>
  <p class="muted">From the locality's own roster page; "not recorded" means
  no public statement is on file, not neutrality.</p>
</section>"""


def _story_news_section_html(group, heading="Recent news"):
    """Headline list + heuristic summary for a story_tracker group, with the
    same "automated, not verified" framing the story tracker page itself
    uses. `group` is one entry from story_tracker.group_stories(), or None —
    returns "" when there's nothing tracked so callers can splice it in
    unconditionally."""
    if not group or not group.get("stories"):
        return ""
    rows = []
    for s in group["stories"][:12]:
        emoji, blurb = story_tracker.classify_angle(s.get("title", ""))
        date = s.get("first_seen", "")
        rows.append(
            f'<li><a href="{esc(s.get("link", ""))}" rel="nofollow noopener" '
            f'target="_blank">{esc(s.get("title", ""))}</a>'
            f'<span class="meta"><span title="{esc(blurb)}">{emoji}</span> '
            f'{esc(s.get("outlet", ""))}{" · " + esc(date) if date else ""}'
            f'{_source_badge_html(s.get("outlet", ""))}</span></li>')
    more = ""
    if group["count"] > 12:
        more = (f'<p class="muted">+{group["count"] - 12} more on the '
                f'<a href="../story-tracker.html">story tracker</a>.</p>')
    summary_html = (f'<p>{esc(group["summary"])}</p>' if group.get("summary") else "")
    return f"""
<section>
  <h2>{esc(heading)}</h2>
  {summary_html}
  <ul class="story-list">{"".join(rows)}</ul>
  {more}
  <p class="muted">Automated news aggregation, not human-verified — follow
  each link to the original outlet. Part of the
  <a href="../story-tracker.html">story tracker</a>, {group["count"]}
  headline{"s" if group["count"] != 1 else ""} archived.</p>
</section>"""


def _mora_title_outcome(m):
    """(long, short) outcome phrases for a community page's SERP title.

    Derived from `effective_status`, never `status`, so a lapsed pause
    titles itself "expired", not "enacted". The long form adds the one fact
    a searcher acts on — the end date or that the ban is permanent.
    """
    import datetime as _dt
    st = str(m.effective_status)
    short = st.lower()
    end = None
    if has_value(m.expires):
        try:
            end = _dt.date.fromisoformat(str(m.expires)[:10]).strftime("%b %Y")
        except ValueError:
            end = None
    if st == "Enacted":
        if getattr(m, "term_kind", None) == "standing":
            return "permanent ban", short
        if end:
            return f"enacted to {end}", short
    if st == "Expired" and end:
        return f"expired {end}", short
    return short, short


# ---------------------------------------------------------------------------
# Answer-first moratorium facts.
#
# Google's AI Overviews and the other answer engines lift one plain sentence
# off a page. On a community page that sentence has to carry the whole
# answer (place, status, the action date, how the term is bounded), so it is
# assembled here from registry columns only: effective_status, the parsed
# `date`, `expires`, the declared `term`, and the mechanical `threshold` /
# `covers` parses of the note. Nothing is inferred from free text, and a
# field the row does not hold is left out rather than guessed.
# ---------------------------------------------------------------------------

_MORA_STATUS_PHRASE = {
    "Enacted": "has a data center moratorium in force",
    "Proposed": "has a data center moratorium proposed",
    "Under Review": "has a data center moratorium under review",
    "Expired": "had a data center moratorium",
    "Rejected": "rejected a proposed data center moratorium",
    "Defeated": "saw a proposed data center moratorium defeated",
    "Vetoed": "saw a data center moratorium vetoed",
    "Withdrawn": "saw a proposed data center moratorium withdrawn",
    "Rescinded": "rescinded its data center moratorium",
}
# Verb for the row's action date when `when` is a bare date. Expired rows
# were enacted; the lapse is carried by the term clause, not the verb.
_MORA_ACTION_VERB = {
    "Enacted": "enacted", "Expired": "enacted", "Proposed": "proposed",
    "Under Review": "introduced", "Rejected": "rejected",
    "Defeated": "defeated", "Vetoed": "vetoed", "Withdrawn": "withdrawn",
    "Rescinded": "rescinded",
}
# A `when` that opens with one of these words names its own action
# ("Extended Jun 1, 2026"), which beats the status-derived verb.
_MORA_WHEN_VERBS = {"extended", "rescinded", "passed", "effective",
                    "introduced", "lifted"}
_MONTH_ABBRS = {"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug",
                "Sep", "Oct", "Nov", "Dec"}


def _mora_human_date(iso, precision="day"):
    """'2026-05-26' -> 'May 26, 2026'. Month/year precision is kept, never
    padded into a fabricated day (see parse_when_date)."""
    import datetime as _dt
    if not has_value(iso):
        return None
    try:
        d = _dt.date.fromisoformat(str(iso)[:10])
    except ValueError:
        return None
    if precision == "year":
        return d.strftime("%Y")
    if precision == "month":
        return d.strftime("%B %Y")
    return d.strftime("%B %-d, %Y")


def _mora_action_clause(m):
    """'enacted May 26, 2026' / 'extended June 1, 2026' / 'action recorded
    May 2026', or None when the row has no parseable date."""
    prec = getattr(m, "date_precision", None)
    when_txt = _mora_human_date(getattr(m, "date", None),
                                prec if has_value(prec) else "day")
    if not when_txt:
        return None
    first = (str(m.when).split() or [""])[0].lower() if has_value(m.when) else ""
    # "enacted May 26, 2026" but "enacted in May 2026" / "enacted in 2025".
    on = when_txt if prec in (None, "day") or not has_value(prec) else f"in {when_txt}"
    status = str(m.effective_status)
    if first in _MORA_WHEN_VERBS:
        verb = first
    elif first and not first[0].isdigit() and first[:3].title() not in _MONTH_ABBRS:
        # "Listed ...", "Reported ...", "By ...": the date is when the action
        # was recorded, not necessarily when it was taken.
        return f"action recorded {on}"
    else:
        verb = _MORA_ACTION_VERB.get(status, "recorded")
    # The status phrase already carries the verb ("rescinded its data center
    # moratorium"), so don't say it twice.
    if verb in _MORA_STATUS_PHRASE.get(status, ""):
        return on if on.startswith("in ") else f"on {on}"
    return f"{verb} {on}"


def _mora_term_clause(m):
    """How the term is bounded, from `expires` / `term_kind` only."""
    status = str(m.effective_status)
    end = _mora_human_date(m.expires)
    if status == "Expired" and end:
        return f"whose documented term ended {end}"
    if end and status == "Enacted":
        return f"running to {end}"
    if end and status in ("Proposed", "Under Review"):
        return f"with a proposed end date of {end}"
    if status != "Enacted":
        return None
    return {
        "standing": "with no end date by design",
        "until_event": "running until a stated condition is met",
        "fixed_undated": "for a stated length whose end date is not recorded here",
    }.get(getattr(m, "term_kind", None))


def _mora_scope_sentence(m):
    """'It covers rezoning requests and names a 10 MW size threshold.' Only
    from the mechanical threshold/covers parses; None when neither fired."""
    bits = []
    covers = getattr(m, "covers", None)
    label = COVERS_LABELS.get(str(covers)) if has_value(covers) else None
    if label:
        bits.append(f"covers {label[0].lower() + label[1:]}")
    thr = getattr(m, "threshold", None)
    if has_value(thr):
        bits.append(f"names a {thr} size threshold")
    if not bits:
        return None
    return "It " + " and ".join(bits) + "."


def _mora_source_name(url):
    """'https://www.kcrg.com/2026/...' -> 'kcrg.com'."""
    host = re.sub(r"^https?://", "", str(url)).split("/")[0].lower()
    return re.sub(r"^www\.", "", host)


def _mora_where(m, display_loc, state_name, is_state_level):
    return display_loc if is_state_level else f"{display_loc}, {state_name}"


def _mora_answer(m, display_loc, state_name, is_state_level):
    """(answer, detail): the one quotable sentence, then the scope and
    provenance sentences that follow it in the lede.

    answer: "Dubuque County, Iowa has a data center moratorium in force,
    enacted May 26, 2026 and running to May 26, 2027."
    """
    where = _mora_where(m, display_loc, state_name, is_state_level)
    phrase = _MORA_STATUS_PHRASE.get(str(m.effective_status),
                                     "has a tracked data center action")
    action, term = _mora_action_clause(m), _mora_term_clause(m)
    answer = f"{where} {phrase}"
    if action and action.startswith(("on ", "in ")):
        answer += f" {action}"
        action = None
    if action:
        answer += f", {action}"
    if term:
        # "enacted May 26, 2026 and running to ..." reads as one fact;
        # "with no end date by design" / "whose term ended" take a comma.
        answer += (f" and {term}" if action and term.startswith("running")
                   else f", {term}")
    answer += "."
    detail = []
    scope = _mora_scope_sentence(m)
    if scope:
        detail.append(scope)
    if has_value(m.source):
        read = _mora_human_date(m.as_of)
        detail.append(f"Source: {_mora_source_name(m.source)}"
                      + (f", checked {read}." if read else "."))
    else:
        detail.append("This row has not yet been verified against a primary "
                      "source.")
    return answer, " ".join(detail)


def _mora_faq_pairs(m, display_loc, state_name, is_state_level, answer):
    """Question/answer pairs shown on the page and mirrored in FAQPage
    schema. A question is only asked when the row can answer it."""
    where = _mora_where(m, display_loc, state_name, is_state_level)
    pairs = [(f"Is there a data center moratorium in {where}?", answer)]
    status = str(m.effective_status)
    end = _mora_human_date(m.expires)
    kind = getattr(m, "term_kind", None)
    q_end = f"When does the {display_loc} data center moratorium end?"
    if status == "Enacted" and end:
        pairs.append((q_end, f"Its documented end date is {end}. Extensions "
                             "are common, so confirm with the clerk before "
                             "citing it."))
    elif status == "Expired" and end:
        pairs.append((f"When did the {display_loc} data center moratorium end?",
                      f"Its documented term ended {end}, unless it was "
                             "extended after this record was last checked."))
    elif status == "Enacted" and kind == "standing":
        pairs.append((q_end, "It has no end date by design: it is recorded "
                             "as a permanent ban or standing rule."))
    elif status == "Enacted" and kind == "until_event":
        pairs.append((q_end, "It runs until a stated condition is met, not "
                             "to a fixed date."))
    scope = _mora_scope_sentence(m)
    if scope:
        pairs.append((f"What does the {display_loc} moratorium cover?", scope))
    return pairs


def _mora_legislation_schema(m, where, canonical):
    """schema.org Legislation for one registry row. Legal force is only
    asserted where effective_status settles it."""
    status = str(m.effective_status)
    d = {
        "@context": "https://schema.org",
        "@type": "Legislation",
        "name": f"{where} data center moratorium",
        "legislationType": "Moratorium",
        "legislationJurisdiction": {"@type": "AdministrativeArea",
                                    "name": where},
        "url": _canon(canonical),
    }
    if status == "Enacted":
        d["legislationLegalForce"] = "https://schema.org/InForce"
    elif status in ("Expired", "Rescinded", "Rejected", "Defeated",
                    "Vetoed", "Withdrawn"):
        d["legislationLegalForce"] = "https://schema.org/NotInForce"
    if getattr(m, "date_precision", None) == "day" and has_value(m.date):
        d["legislationDate"] = str(m.date)[:10]
    if has_value(m.expires):
        d["expires"] = str(m.expires)[:10]
    if has_value(m.source):
        d["isBasedOn"] = str(m.source)
    if has_value(m.as_of):
        d["dateModified"] = str(m.as_of)[:10]
    return d


def build_community(m, news_group=None):
    """One page per tracked moratorium row — the "[town] data center" query.

    The week a proposal drops, residents search their own town's name, not
    "moratorium tracker". Everything here is derived from the same registries
    as the tracker (MORATORIUMS_DF + LOCAL_BODIES_DF + LOCAL_OFFICIALS_DF),
    so the daily rebuild keeps each page current with zero editing — and the
    same provenance discipline applies: effective_status only, per-row
    source/as_of, unverified rows say so out loud. `news_group` (a
    story_tracker.group_stories() entry) adds a "Recent news" section when
    the story tracker has archived coverage for this same locality.
    """
    state_name = _abbr_to_state().get(str(m.state), str(m.state))
    state_slug = slugify(state_name)
    loc = str(m.locality)
    is_state_level = str(m.level) == "State"
    # "Statewide … in New York (statewide)" reads twice; the parenthetical
    # (bill number, directive) still shows in the note and the <title>.
    display_loc = (re.sub(r"\s*\([^)]*\)$", "", loc) if is_state_level else loc)
    what = ("Statewide data center action" if is_state_level
            else "The data center fight")

    status_word = {
        "Enacted": "an active data center moratorium",
        "Proposed": "a proposed data center moratorium",
        "Expired": "a data center moratorium whose documented term has run out",
        "Rejected": "a rejected data center moratorium",
        "Vetoed": "a vetoed data center moratorium",
        "Rescinded": "a rescinded data center moratorium",
    }.get(str(m.effective_status), "tracked data center action")

    unverified_html = ""
    if not has_value(m.source):
        unverified_html = (
            '<div class="note warn"><p><strong>Unverified.</strong> This row '
            'has not been read against a primary source — treat it as a lead '
            'to check with the locality, not a fact to cite at a hearing.'
            '</p></div>')

    body_html = _local_body_section_html(loc, m.state)
    officials_html = _local_officials_section_html(loc, m.state)
    projects_html = _local_projects_section_html(loc, m.state)
    news_html = _story_news_section_html(news_group)

    # The rest of the state's fights — internal links between locality pages.
    sibs = MORATORIUMS_DF[(MORATORIUMS_DF["state"] == str(m.state))
                          & (MORATORIUMS_DF["locality"] != loc)]
    sibs_html = ""
    if not sibs.empty:
        # Nearest eight by great-circle distance, not the whole state: New
        # Jersey alone has 60+ rows, and a page that links all of them is
        # both heavier and less useful to a resident than the towns next
        # door. The state page carries the full list.
        def _dist(s):
            if not (has_value(m.lat) and has_value(m.lon)
                    and has_value(s.lat) and has_value(s.lon)):
                return 1e9
            la1, lo1, la2, lo2 = map(math.radians,
                                     (m.lat, m.lon, s.lat, s.lon))
            h = (math.sin((la2 - la1) / 2) ** 2
                 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
            return 3959 * 2 * math.asin(math.sqrt(h))
        ranked = sorted(sibs.itertuples(), key=_dist)[:8]
        items = "\n".join(
            f'<li><a href="{_loc_slug(s.locality, s.state)}.html">'
            f'{esc(str(s.locality))}</a>'
            + (f' <span class="muted">({int(round(_dist(s)))} mi)</span>'
               if _dist(s) < 1e8 else "")
            + f' — {_mora_status_cell(s)}</li>'
            for s in ranked)
        sibs_html = f"""
<section>
  <h2>Nearby in {esc(state_name)}</h2>
  <ul>{items}</ul>
  <p class="muted">All {len(sibs) + 1} tracked actions in {esc(state_name)}
  are on the <a href="../states/{state_slug}.html#s-moratoriums">state
  page</a>.</p>
</section>"""

    note_html = (f"<p>{esc(str(m.note))}</p>" if has_value(m.note) else "")
    # Answer first: one quotable sentence of registry facts, then scope and
    # provenance. See _mora_answer().
    answer, answer_detail = _mora_answer(m, display_loc, state_name,
                                         is_state_level)
    faq_pairs = _mora_faq_pairs(m, display_loc, state_name, is_state_level,
                                answer)
    faq_html = "\n".join(
        f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faq_pairs)
    checked = _mora_human_date(m.as_of)
    updated_html = (
        f'<p class="muted mora-updated"><strong>Last updated:</strong> '
        + (f'record checked against its source {esc(checked)}; '
           if checked else 'no verification date recorded; ')
        + f'status recalculated {esc(BUILD_DATE_LONG)}.</p>')
    h1 = (f"{esc(what)} in {esc(display_loc)}" if is_state_level
          else f"{esc(display_loc)}, {esc(state_name)} data center moratorium")
    body = f"""
<header>
  <div class="kicker">Community briefing</div>
  <h1>{h1}</h1>
  <p class="lede">{esc(answer)} {esc(answer_detail)}</p>
  {updated_html}
  <p class="sub">Status is derived, not stored — a pause with a documented end
  date flips to Expired on its own — and the source is right next to the
  claim.</p>
</header>
{unverified_html}
<section>
  <h2>Status today</h2>
  <div class="stats">
    <div class="stat"><b>{_mora_status_cell(m)}</b><span>status</span></div>
    <div class="stat"><b>{cell(m.when)}</b><span>action taken</span></div>
    <div class="stat"><b>{esc(str(m.level))}</b><span>level</span></div>
  </div>
  {note_html}
  <p class="muted">{_mora_source_cell(m)}</p>
  <p class="muted">An expiry date is the earliest a pause could have ended —
  extensions are common, so confirm with the clerk before citing it.</p>
</section>
{projects_html}
{news_html}
{body_html}
{officials_html}
<section>
  <h2>What to do next</h2>
  <ul>
    <li><a href="../hearing-questions.html">Questions to ask at the
    hearing</a> — force specific answers onto the record.</li>
    <li><a href="../impact.html">Estimate the impact</a> — electricity, water,
    and rate pressure for any facility size in {esc(state_name)}.</li>
    <li><a href="../cba-clauses.html">Model CBA clauses</a> — copy-paste
    language communities have actually won.</li>
    <li><a href="../states/{state_slug}.html">{esc(state_name)} briefing</a> —
    rates, grid carbon, PUC contacts, and every fight in the state.</li>
  </ul>
  <p><a class="btn" href="../start-here.html">Build a full action pack &rarr;</a></p>
</section>
{sibs_html}
<section>
  <h2>Quick answers</h2>
  {faq_html}
</section>
<section>
  {provenance_html("MORATORIUMS_DF")}
  <p class="muted">Part of the <a href="../moratoriums.html?state={esc(str(m.state))}">U.S. data center
  moratorium tracker</a> — open data, CC BY 4.0. Every tracked action is on
  the <a href="../moratoriums-list.html">full moratorium list</a>, sortable
  by state and status.</p>
</section>
"""
    slug = _loc_slug(loc, m.state)
    title_loc = loc if is_state_level else f"{loc}, {m.state}"
    # The SERP title leads with the locality and the outcome — "status &
    # sources" was filler that Search Console showed clipped. Try the most
    # specific form first and fall back rather than let _seo_clip() eat the
    # keyword on long names ("Prince George's County, MD").
    outcome_long, outcome_short = _mora_title_outcome(m)
    title_full = f"{title_loc} data center moratorium: {outcome_long}"
    for alt in (f"{title_loc} data center moratorium: {outcome_short}",
                f"{title_loc} data center moratorium",
                f"{title_loc} moratorium"):
        if len(title_full) <= 60:
            break
        title_full = alt
    canonical = f"{SITE_URL}/communities/{slug}"
    return page(
        title_full,
        answer + " Sourced, dated, with next steps for residents.",
        body, canonical, depth=1,
        modified=BUILD_DATE,
        og_image=_og_image(f"state-{state_slug}"),
        jsonld=[
            _breadcrumb(
                ("Home", SITE_URL),
                ("Communities", f"{SITE_URL}/communities/"),
                (title_loc, canonical)),
            _faq_schema(faq_pairs),
            _mora_legislation_schema(
                m, _mora_where(m, display_loc, state_name, is_state_level),
                canonical),
        ])


def build_locality_news_page(locality, state, group):
    """Sibling to build_community() for a place the story tracker has
    archived coverage for but that has no tracked moratorium/ban action —
    Vineland NJ, Kenilworth NJ, Butte County CA, etc. Same governing-body and
    officials sections when a curated row exists, but the headline content is
    the archived news itself, clearly framed as automated/unverified rather
    than the moratorium tracker's sourced-and-dated status claims.
    """
    state_name = _abbr_to_state().get(str(state), str(state))
    state_slug = slugify(state_name)
    slug = _loc_slug(locality, state)

    body_html = _local_body_section_html(locality, state)
    officials_html = _local_officials_section_html(locality, state)
    projects_html = _local_projects_section_html(locality, state)
    news_html = _story_news_section_html(group, heading="What's been reported")

    body = f"""
<header>
  <div class="kicker">Community briefing</div>
  <h1>Data center coverage in {esc(locality)}, {esc(state_name)}</h1>
  <p class="sub">{group["count"]} headline{"s" if group["count"] != 1 else ""}
  archived for {esc(locality)} — no documented moratorium or ban on file
  here yet. See the <a href="../moratoriums.html?state={esc(state)}">moratorium tracker</a> for
  towns that have taken formal action, or the full
  <a href="../story-tracker.html">story tracker</a> to browse every place
  we're following.</p>
</header>
{projects_html}
{news_html}
{body_html}
{officials_html}
<section>
  <h2>What to do next</h2>
  <ul>
    <li><a href="../hearing-questions.html">Questions to ask at the
    hearing</a> — force specific answers onto the record.</li>
    <li><a href="../impact.html">Estimate the impact</a> — electricity, water,
    and rate pressure for any facility size in {esc(state_name)}.</li>
    <li><a href="../cba-clauses.html">Model CBA clauses</a> — copy-paste
    language communities have actually won.</li>
    <li><a href="../states/{state_slug}.html">{esc(state_name)} briefing</a> —
    rates, grid carbon, PUC contacts, and every fight in the state.</li>
  </ul>
  <p><a class="btn" href="../start-here.html">Build a full action pack &rarr;</a></p>
</section>
<section>
  <p class="muted">Part of the <a href="../story-tracker.html">story
  tracker</a> — automated news aggregation, CC BY 4.0.</p>
</section>
"""
    return page(
        (f"{locality}, {state_name} data center news — AI GridWatch"
         if len(f"{locality}, {state_name}") <= 26 else
         f"{locality}, {state_name} data center news"),
        f"{group['count']} archived headlines about data center development "
        f"in {locality}, {state_name}, updated as new coverage appears. No "
        f"documented moratorium on file for this locality.",
        body, f"{SITE_URL}/communities/{slug}", depth=1,
        og_image=_og_image(f"state-{state_slug}"),
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Communities", f"{SITE_URL}/communities/"),
            (f"{locality}, {state}", f"{SITE_URL}/communities/{slug}")))


def build_communities_index(news_only_groups=None):
    """`news_only_groups`: list of (locality, state, group) for localities the
    story tracker has archived coverage for but that have no MORATORIUMS_DF
    row — rendered as a second, clearly-separate list so "tracked moratorium"
    and "news coverage only" are never presented as the same kind of claim.
    """
    news_only_groups = news_only_groups or []
    abbr2name = _abbr_to_state()
    total = len(MORATORIUMS_DF)
    n_states = MORATORIUMS_DF["state"].nunique()
    sections = ""
    for abbr, grp in sorted(MORATORIUMS_DF.groupby("state"),
                            key=lambda kv: abbr2name.get(kv[0], kv[0])):
        state_name = abbr2name.get(abbr, abbr)
        items = "\n".join(
            f'<li><a href="{_loc_slug(m.locality, m.state)}.html">'
            f'{esc(str(m.locality))}</a> — {_mora_status_cell(m)}</li>'
            for m in grp.itertuples())
        sections += (
            f'<section><h2><a href="../states/{slugify(state_name)}.html">'
            f'{esc(state_name)}</a> ({len(grp)})</h2><ul>{items}</ul></section>')

    news_section = ""
    if news_only_groups:
        by_state = {}
        for locality, state, group in news_only_groups:
            by_state.setdefault(state, []).append((locality, group))
        news_items = ""
        for abbr, rows in sorted(by_state.items(),
                                 key=lambda kv: abbr2name.get(kv[0], kv[0])):
            state_name = abbr2name.get(abbr, abbr)
            lis = "\n".join(
                f'<li><a href="{_loc_slug(loc, abbr)}.html">{esc(loc)}</a> '
                f'— {g["count"]} headline{"s" if g["count"] != 1 else ""}</li>'
                for loc, g in sorted(rows, key=lambda r: -r[1]["count"]))
            news_items += (
                f'<section><h3><a href="../states/{slugify(state_name)}.html">'
                f'{esc(state_name)}</a> ({len(rows)})</h3><ul>{lis}</ul></section>')
        news_section = f"""
<section>
  <h2>Other active fights we're following</h2>
  <p class="muted">News coverage archived by the
  <a href="../story-tracker.html">story tracker</a> for places with no
  documented moratorium or ban on file yet — automated aggregation, not
  verified the way the tracker above is.</p>
  {news_items}
</section>"""

    body = f"""
<header>
  <div class="kicker">Community briefings</div>
  <h1>Data center fights, town by town</h1>
  <p class="sub">A page for every one of the {total} tracked moratoriums and
  community actions across {n_states} states — status, sources, where the
  decision gets made, and what to do next.</p>
</header>
{sections}
{news_section}
<section>
  {provenance_html("MORATORIUMS_DF")}
  <p class="muted">All of this data is open —
  <a href="../moratoriums.html#data">JSON and CSV, CC BY 4.0</a>.</p>
</section>
"""
    return page(
        "Data center fights, town by town — AI GridWatch",
        f"Community briefings for {total} tracked data center moratoriums and "
        f"actions across {n_states} states: status, sources, and next steps.",
        body, f"{SITE_URL}/communities/", depth=1,
        og_image=_og_image("communities"),
        jsonld=_breadcrumb(("Home", SITE_URL),
                           ("Communities", f"{SITE_URL}/communities/")))


_HYPERSCALERS = [
    {
        "slug": "google", "name": "Google", "report": "FY2025",
        "d": GOOGLE_2025_HEADLINE,
        "twh": GOOGLE_2025_HEADLINE["dc_twh"],
        "pue": GOOGLE_2025_HEADLINE["fleet_pue"],
        "scope2_loc": GOOGLE_2025_HEADLINE["scope2_location_tco2e"],
        "scope2_mkt": GOOGLE_2025_HEADLINE["scope2_market_tco2e"],
        "water_mgal": GOOGLE_2025_HEADLINE["water_consumption_mgal"],
        "renewable": "65% CFE",
        "water_note": f'{GOOGLE_2025_HEADLINE["water_replenished_pct"]}% replenished',
        "extra": [
            ("YoY electricity growth", f'+{GOOGLE_2025_HEADLINE["yoy_electricity_growth_pct"]}%'),
            ("Clean energy signed", f'{GOOGLE_2025_HEADLINE["clean_energy_gw_signed"]} GW'),
            ("Avoided emissions", f'{GOOGLE_2025_HEADLINE["avoided_tco2e_m"]}M tCO2e'),
            ("Gemini efficiency", f'{GOOGLE_2025_HEADLINE["gemini_energy_improvement_x"]}x vs 2019 model'),
        ],
    },
    {
        "slug": "meta", "name": "Meta", "report": "FY2024",
        "d": META_2024_HEADLINE,
        "twh": META_2024_HEADLINE["dc_twh"],
        "pue": META_2024_HEADLINE["fleet_pue"],
        "scope2_loc": META_2024_HEADLINE["scope2_location_tco2e"],
        "scope2_mkt": META_2024_HEADLINE["scope2_market_tco2e"],
        "water_mgal": round(META_2024_HEADLINE["water_consumption_ml"] * 0.264172),
        "renewable": f'{META_2024_HEADLINE["renewable_match_pct"]}% renewable',
        "water_note": f'{round(META_2024_HEADLINE["water_restoration_ml"] * 0.264172):,} Mgal restored',
        "extra": [
            ("Fleet WUE", f'{META_2024_HEADLINE["fleet_wue"]} L/kWh'),
            ("LEED Gold", f'{META_2024_HEADLINE["leed_gold_pct"]}% of campuses'),
            ("Scope 3", f'{META_2024_HEADLINE["scope3_tco2e"]:,} tCO2e'),
        ],
    },
    {
        "slug": "microsoft", "name": "Microsoft", "report": "FY2025",
        "d": MICROSOFT_ENV_HEADLINE,
        "twh": MICROSOFT_ENV_HEADLINE["dc_twh"],
        "pue": MICROSOFT_ENV_HEADLINE["pue"],
        "scope2_loc": int(MICROSOFT_ENV_HEADLINE["scope2_location_mt"] * 1e6),
        "scope2_mkt": int(MICROSOFT_ENV_HEADLINE["scope2_market_mt"] * 1e6),
        "water_mgal": MICROSOFT_ENV_HEADLINE["water_consumption_mgal"],
        "renewable": f'{MICROSOFT_ENV_HEADLINE["renewable_pct"]}% renewable',
        "water_note": f'{MICROSOFT_ENV_HEADLINE["water_replenish_pct"]}% replenished',
        "est": True,
        "extra": [
            ("Total emissions", f'{MICROSOFT_ENV_HEADLINE["total_emissions_mt"]:.1f} Mt CO2e'),
            ("YoY emissions growth", f'+{MICROSOFT_ENV_HEADLINE["yoy_emissions_growth_pct"]}%'),
        ],
        "notes": MICROSOFT_ENV_HEADLINE.get("notes", ""),
    },
    {
        "slug": "aws", "name": "Amazon (AWS)", "report": "CY2025",
        "d": AWS_ENV_HEADLINE,
        "twh": AWS_ENV_HEADLINE["dc_twh"],
        "pue": AWS_ENV_HEADLINE["pue"],
        "scope2_loc": int(AWS_ENV_HEADLINE["scope2_location_mt"] * 1e6),
        "scope2_mkt": int(AWS_ENV_HEADLINE["scope2_market_mt"] * 1e6),
        "water_mgal": AWS_ENV_HEADLINE["water_consumption_mgal"],
        "renewable": f'{AWS_ENV_HEADLINE["renewable_pct"]}% renewable',
        "water_note": f'{AWS_ENV_HEADLINE["water_replenish_pct"]}% toward water-positive',
        "est": True,
        "extra": [
            ("Total Amazon emissions", f'{AWS_ENV_HEADLINE["total_emissions_mt"]:.1f} Mt CO2e'),
            ("YoY emissions growth", f'+{AWS_ENV_HEADLINE["yoy_emissions_growth_pct"]}%'),
        ],
        "notes": AWS_ENV_HEADLINE.get("notes", ""),
    },
]


_OPERATORS = [
    {
        "slug": "equinix", "name": "Equinix", "report": "FY2024",
        "d": EQUINIX_2024_HEADLINE,
        "twh": 8.17, "pue": 1.39,
        "scope2_loc": 2_645_700, "scope2_mkt": 253_300,
        "water_mgal": 1_104, "renewable": "96% renewable",
        "water_note": "37% non-potable; WUE 0.95",
        "scale": "268 data centers · 74 markets · 35 countries",
        "revenue": "$8.7B",
        "est_twh": True,
        "extra": [
            ("Scope 1", "59,400 tCO2e"),
            ("Scope 3", "1.44M tCO2e"),
            ("Net zero target", "2040 (SBTi validated)"),
            ("Heat exported", "14.5 GWh to communities (+245% YoY)"),
        ],
    },
    {
        "slug": "digital-realty", "name": "Digital Realty", "report": "FY2024",
        "d": DIGITAL_REALTY_2024_HEADLINE,
        "pue": 1.38, "wue": 0.59,
        "scope2_loc": 3_311_323, "scope2_mkt": 948_175,
        "renewable": "93% renewable",
        "water_note": "45% non-potable; WUE 0.59",
        "scale": "300+ data centers · 55+ metros · 30+ countries",
        "revenue": "$6.1B",
        "extra": [
            ("Scope 1", "51,745 tCO2e"),
            ("Scope 3", "1.46M tCO2e (+16.9% YoY)"),
            ("EMEA PUE", "1.31; new builds designed at 1.20"),
            ("EU carbon-neutral", "42% of European IT capacity"),
        ],
        "notes": "Absolute TWh and water consumption not disclosed. "
                 "PUE/WUE/renewable from FY2025 report; Scope 1/2/3 "
                 "from FY2024. SBTi validation status unconfirmed.",
    },
    {
        "slug": "edgeconnex", "name": "EdgeConneX", "report": "FY2024",
        "d": EDGECONNEX_2024_HEADLINE,
        "twh": 1.66, "pue": 1.33,
        "scope2_loc": None, "scope2_mkt": 0,
        "water_mgal": 25, "renewable": "90% renewable",
        "water_note": "93% water-free sites; 25 Mgal",
        "scale": "410 MW capacity · 20+ countries",
        "extra": [
            ("Scope 1", "17,925 tCO2e"),
            ("Scope 3", "498,287 tCO2e"),
            ("SBTi S1+2 target", "Met (−50.4%)"),
            ("SBTi S3 target", "Exceeded (−64%)"),
        ],
    },
    {
        "slug": "stack", "name": "STACK Infrastructure", "report": "FY2023",
        "d": STACK_2023_HEADLINE,
        "pue": 1.35,
        "scope2_loc": 295_400, "scope2_mkt": None,
        "renewable": "100% renewable (since 2021)",
        "water_note": "WUE 1.08; 34.8M gal saved via reclaimed water",
        "scale": "37+ facilities · 22 markets · >7 GW capacity",
        "extra": [
            ("Scope 1", "3,900 tCO2e"),
            ("Scope 3", "460,300 tCO2e"),
            ("SBTi", "Committed (Sept 2024)"),
        ],
        "notes": "Scope 2 boundary (location vs market) unclear in report. "
                 ">1,000 GWh procured in 2023.",
    },
    {
        "slug": "cyrusone", "name": "CyrusOne", "report": "FY2023",
        "d": CYRUSONE_2023_HEADLINE,
        "pue": 1.46,
        "scope2_loc": None, "scope2_mkt": 402_058,
        "renewable": "61.6% carbon-free",
        "water_note": "Net Positive Water at 12 facilities",
        "scale": "50+ data centers globally",
        "extra": [
            ("Scope 1", "27,710 tCO2e"),
            ("Scope 3", "474,137 tCO2e"),
            ("vs SBTi target", "−29.4% since 2021 (exceeded by >16 ppts)"),
            ("EcoVadis", "Gold (top 5%) — 3rd consecutive year"),
            ("Green financing", "$11.2B sustainability-linked (2024)"),
        ],
        "notes": "Private since April 2022 (KKR/GIP, $15B). TWh and "
                 "absolute water consumption not disclosed.",
    },
    {
        "slug": "vantage", "name": "Vantage Data Centers", "report": "CY2023",
        "d": VANTAGE_2023_HEADLINE,
        "pue": 1.26,
        "scope2_loc": 49_420, "scope2_mkt": None,
        "renewable": "4 of 34 campuses >99% renewable",
        "water_note": "Near-zero water (air-cooled design)",
        "scale": "34 campuses · 5 continents · >2 GW capacity",
        "extra": [
            ("Scope 1", "4,371 tCO2e"),
            ("Scope 1+2 total", "53,791 tCO2e (+145% YoY)"),
            ("Net zero target", "S1+2 by 2030; all scopes by 2040"),
        ],
        "notes": "PUE is annualized design average, not operational. "
                 "Market-based Scope 2 deferred pending verification. "
                 "Scope 3 not quantified in absolute terms.",
    },
]

_LIMITED_DISCLOSURE = [
    {
        "slug": "coreweave", "name": "CoreWeave", "report": "FY2025",
        "d": COREWEAVE_PROFILE,
        "scale": "43 data centers · >850 MW active · ~3.1 GW contracted",
        "revenue": "$5.13B",
        "disclosure": "none",
        "gap_text": "No sustainability report. No CDP response. No Scope "
                    "1/2/3 inventory. No PUE or WUE figures. Marketing "
                    "claims only (unverified).",
        "context": "IPO March 2025 (NASDAQ: CRWV). Revenue grew from $229M "
                   "(2023) to $5.13B (2025). GPU-specialized cloud building "
                   "at massive scale with zero environmental disclosure.",
    },
    {
        "slug": "qts", "name": "QTS (Blackstone)", "report": "FY2024",
        "d": QTS_PROFILE,
        "scale": ">2 GW contracted capacity",
        "disclosure": "partial",
        "reported": [
            ("WUE", "0.82 L/kWh (−27% YoY)"),
            ("Carbon-free electricity", "100%"),
            ("Water-free new builds", "100% of greenfield"),
        ],
        "not_reported": ["Fleet PUE", "Scope 1/2/3 (absolute)",
                         "Total electricity (TWh)", "Revenue"],
        "context": "Private since 2021 (Blackstone, $10B). Reports strong "
                   "water and clean-energy metrics but omits fleet PUE and "
                   "audited emissions totals.",
    },
    {
        "slug": "switch", "name": "Switch (DigitalBridge)", "report": "CY2024",
        "d": SWITCH_PROFILE,
        "scale": "Las Vegas 315 MW · Tahoe Reno up to 2 GW planned",
        "disclosure": "marketing only",
        "reported": [
            ("PUE (claimed)", "1.18"),
            ("Renewable (claimed)", "100% since 2016"),
        ],
        "not_reported": ["Audited sustainability report", "Scope 1/2/3",
                         "WUE", "Absolute water consumption", "Revenue"],
        "context": "Private since 2023 (DigitalBridge). All environmental "
                   "claims come from marketing pages — no downloadable "
                   "report, no third-party verification found. $20B in "
                   "green financing raised since 2024.",
    },
    {
        "slug": "compass", "name": "Compass Datacenters", "report": "FY2024",
        "d": COMPASS_PROFILE,
        "scale": "Total capacity not disclosed",
        "disclosure": "partial",
        "reported": [
            ("Design PUE", "1.25"),
            ("WUE", "0 (waterless cooling)"),
            ("Embodied carbon", "−33% per MW (2022-2024)"),
        ],
        "not_reported": ["Scope 1/2 for data centers (only corporate "
                         "offices reported)", "Total capacity / campus count",
                         "Revenue"],
        "context": "Build-to-suit model: tenants control operations, so "
                   "Compass's Scope 1/2 covers only corporate offices "
                   "(~3,700 tCO2e). The real DC energy footprint sits in "
                   "Scope 3 Category 13 — easy to misread as 'low-impact.'",
    },
]


# --------------------------------------------------------------------------- #
# IDENTIFIED PROJECT TRACKER PAGE (web/projects.html)
# --------------------------------------------------------------------------- #

# Flat schema for the data download. Nested `events` are JSON-only (they don't
# fit a CSV cell), so the CSV carries these columns and the JSON adds `events`.
PROJECT_SCHEMA = [
    ("id", "Stable slug, unique per project."),
    ("name", "Project or code name."),
    ("operator", "Operator/developer, or blank if unknown."),
    ("owner", "Owner/financier, or blank."),
    ("tenant", "Named end tenant, or blank."),
    ("filing_llc", "Shell LLC on the filing (ties to the campus registry), or blank."),
    ("locality", "Town or county the project sits in."),
    ("state", "Two-letter state abbreviation."),
    ("lat", "Approximate locality latitude, or blank."),
    ("lon", "Approximate locality longitude, or blank."),
    ("size_mw", "Planned IT/critical load in MW, or blank."),
    ("acres", "Site acreage, or blank."),
    ("announced", "ISO date first publicly proposed, or blank."),
    ("rezoning_filed", "ISO date the rezoning/permit application was filed, or blank."),
    ("hearing_date", "ISO date of the next/decisive public hearing, or blank."),
    ("decided_date", "ISO date a terminal decision was reached, or blank."),
    ("outcome", "approved | denied | withdrawn | blank (blank = still live)."),
    ("stage", "DERIVED status shown on the page (Hearing scheduled, Awaiting decision, In review, Proposed, Rumored, Approved, Under construction, Operating, Denied, Withdrawn, Blocked by ban)."),
    ("days_to_hearing", "DERIVED days until the hearing (negative once past), or blank."),
    ("note", "One-line plain-language status."),
    ("source", "Primary URL backing the current status."),
    ("as_of", "ISO date the source was read, or blank."),
    ("verified", "true if a source is on record."),
]

# Live stages before terminal ones; within live, soonest hearing first.
_PROJECT_PHASE_ORDER = {"hearing": 0, "awaiting": 1, "review": 2,
                        "proposed": 3, "rumored": 4,
                        "approved": 5, "construction": 6, "operating": 7,
                        "denied": 8, "withdrawn": 9}


def _project_sort_key(p):
    s = project_status(p)
    days = s["days_to_hearing"]
    # Soonest upcoming hearing first; past/none sink within the phase.
    d = days if (days is not None and days >= 0) else 10_000
    return (_PROJECT_PHASE_ORDER.get(s["phase"], 9), d, str(p.get("name")))


def _project_size(p):
    if has_value(p.get("size_mw")):
        return f"{int(p['size_mw']):,} MW"
    if has_value(p.get("acres")):
        return f"{int(p['acres']):,} ac"
    return "—"


# Shared look for the filter controls next to the search box.
_PROJ_SEL_STYLE = ("background:var(--card);color:var(--ink);border:1px solid "
                   "var(--rule);border-radius:10px;padding:10px 14px;font-size:15px")


def _project_builder(p):
    """Who's behind it: operator, else owner, else the filing LLC (flagged as
    a shell so a reader knows it's a mask, not a company)."""
    if has_value(p.get("operator")):
        return esc(str(p["operator"]))
    if has_value(p.get("owner")):
        return esc(str(p["owner"]))
    if has_value(p.get("filing_llc")):
        return (f'{esc(str(p["filing_llc"]))} '
                f'<span class="muted" style="font-size:12px;white-space:nowrap">'
                f'(filing LLC)</span>')
    return "—"


def _project_stage_cell(status):
    """Stage badge plus a timing note (days to hearing)."""
    html = _status_badge(status["stage"])
    days = status["days_to_hearing"]
    if status["phase"] == "hearing" and days is not None:
        word = "in 1 day" if days == 1 else f"in {days} days"
        html += f'<span class="badge-note">hearing {word}</span>'
    return html


def _project_source_cell(p):
    if not has_value(p.get("source")):
        return '<span class="unverified">Unverified</span>'
    on = (f'<span class="verified-on">read {esc(str(p["as_of"]))}</span>'
          if has_value(p.get("as_of")) else "")
    return (f'<a href="{esc(str(p["source"]))}" rel="nofollow noopener" '
            f'target="_blank">Source</a><br>{on}')


def _project_timeline(events):
    """The dated, sourced intelligence log for one project."""
    if not events:
        return ""
    items = []
    for e in sorted(events, key=lambda x: str(x.get("date") or "")):
        src = ""
        if has_value(e.get("source")):
            src = (f' · <a href="{esc(str(e["source"]))}" rel="nofollow noopener" '
                   f'target="_blank">source</a>')
        kind = f'<span class="tl-kind">{esc(str(e.get("kind","")))}</span>' \
            if has_value(e.get("kind")) else ""
        when = esc(str(e["date"])) if has_value(e.get("date")) else "undated"
        items.append(
            f'<li><span class="tl-date">{when}</span>{kind}'
            f'<br>{esc(str(e.get("summary","")))}{src}</li>')
    return f'<ul class="timeline">{"".join(items)}</ul>'


def _project_paper_trail(p):
    """Where to read this project's public record — the evidence layer.

    Two claims with different weight, kept visually apart on purpose: filings
    we have already seen and sourced (tier 1), and registers where a filing
    would live if one exists (tiers 2-4). A search link is labelled a search,
    because citing a search result at a hearing is how a resident loses one.
    """
    filed = known_permits(p)
    filed_html = ""
    if filed:
        items = "".join(
            f'<li><span class="tl-date">{esc(str(f["date"] or "undated"))}</span>'
            f'<br>{esc(str(f["summary"]))}'
            + (f' · <a href="{esc(str(f["source"]))}" rel="nofollow noopener" '
               f'target="_blank">source</a>' if has_value(f.get("source")) else "")
            + "</li>"
            for f in filed)
        filed_html = (
            f'<h4>Permits already on file ({len(filed)})</h4>'
            f'<p class="why">Filings we have a source for — the record, not a '
            f'place to look for one.</p><ul class="timeline">{items}</ul>')

    blocks = []
    for sec in permit_sections(p):
        links = "".join(
            f'<li><a href="{esc(l["url"])}" rel="nofollow noopener" '
            f'target="_blank">{esc(l["label"])}</a>'
            + ("" if l["kind"] == "register"
               else f'<span class="k k-{esc(l["kind"])}">{esc(l["kind"])}</span>')
            + f'<span class="why">{esc(l["why"])}</span></li>'
            for l in sec["links"])
        blocks.append(f'<h4>{esc(sec["tier"])}</h4>'
                      f'<p class="why">{esc(sec["why"])}</p>'
                      f'<ul>{links}</ul>')

    n = sum(len(sec["links"]) for sec in permit_sections(p))
    return (f'<details class="more"><summary>Find the paper trail '
            f'({len(filed)} filed · {n} places to look)</summary>'
            f'<div class="trail">{filed_html}{"".join(blocks)}'
            f'<p class="why" style="margin-top:12px">{esc(provenance_note())} '
            f'<a href="#records">What to ask for</a>.</p></div></details>')


def _project_dossier(p):
    """One project card: identity, ownership, next action, event timeline."""
    status = project_status(p)
    bits = []
    for label, key in (("Operator", "operator"), ("Owner", "owner"),
                       ("Tenant", "tenant"), ("Filing LLC", "filing_llc")):
        if has_value(p.get(key)):
            bits.append(f"{label}: {esc(str(p[key]))}")
    meta = " · ".join(bits) if bits else "Ownership not yet identified"
    events = PROJECT_EVENTS.get(p.get("id"), [])
    tl = _project_timeline(events)
    tl_block = (f'<details class="more"><summary>Intelligence log '
                f'({len(events)} event{"s" if len(events) != 1 else ""})</summary>'
                f'{tl}</details>') if events else ""
    state_link = _state_href(p.get("state"))
    where = f'{esc(str(p.get("locality","")))}, '
    where += (f'<a href="{state_link}">{esc(str(p.get("state","")))}</a>'
              if state_link else esc(str(p.get("state", ""))))
    return f"""
<div class="proj" id="p-{esc(str(p.get('id','')))}">
  <h3>{esc(str(p.get('name','')))} {_status_badge(status['stage'])}</h3>
  <p class="meta">{where} · {_project_size(p)} · {meta}</p>
  <p>{esc(str(p.get('note','')))}</p>
  <p class="next"><strong>Next step:</strong> {esc(status['next_action'])}</p>
  <p>{_project_source_cell(p)}</p>
  {tl_block}
  {_project_paper_trail(p)}
</div>"""


def _project_plain_builder(p):
    """Plain-text twin of _project_builder() for <title>/description."""
    for k in ("operator", "owner", "filing_llc"):
        if has_value(p.get(k)):
            return str(p[k]).strip()
    return ""


def _project_plain_size(p):
    if has_value(p.get("size_mw")):
        return f"{int(p['size_mw']):,} MW"
    if has_value(p.get("acres")):
        return f"{int(p['acres']):,}-acre"
    return ""


# Hand-written search snippets for project pages whose generated title and
# description earn impressions but no clicks. Keyed by project id. Every
# claim here must match a sourced event on that project's page; refresh the
# copy when the underlying record changes. Keys: title (<=60 chars),
# description (<=155), h1, lede (plain text, replaces the `note` lede).
PROJECT_SEO = {
    "meta-prometheus": {
        "title": "Meta Prometheus Data Center in New Albany, Ohio: Power Use",
        "description": (
            "Meta's Prometheus AI supercluster in New Albany, Ohio: how much "
            "power it uses, its on-site gas plants, nuclear deals and a "
            "sourced timeline of every step."),
        "h1": "Meta Prometheus data center, New Albany, Ohio",
        "lede": (
            "Prometheus is Meta's first AI supercluster, which Meta describes "
            "as a 1-gigawatt cluster at its New Albany campus; Epoch AI "
            "estimates about 562 MW. Two 200 MW on-site natural gas plants "
            "(Socrates North and South) were proposed to serve it, and Ohio "
            "approved Socrates South in June 2025. New Albany's mayor has said "
            "the site will not draw power off the grid, while residents have "
            "raised concerns about local reliability."),
    },
}


def _project_title(p, stage):
    """SERP title, 60-char ladder: most specific form that fits.

    The stage ("Approved", "Under construction") is what a searcher who
    already knows the project's name came to learn, so it is kept ahead of
    a repeated place name: when the project's own name already says where
    it is ("QTS Cedar Rapids Data Center Campus"), the locality is dropped
    for the state code rather than dropping the stage.
    """
    name = str(p.get("name", "")).strip()
    loc = str(p.get("locality", "")).strip()
    st = str(p.get("state", "")).strip()
    head = name if re.search(r"data\s*cent", name, re.I) else f"{name} data center"
    loc_part = f"{loc}, {st}" if loc and st else (st or loc)
    loc_base = loc.split(" (")[0].strip().lower()
    loc_in_name = bool(loc_base) and loc_base in name.lower()
    forms = []
    if loc_part and not loc_in_name:
        forms.append(f"{head} — {loc_part}: {stage}")
    if st:
        forms.append(f"{head}, {st}: {stage}")
    if loc_part and not loc_in_name:
        forms.append(f"{head} — {loc_part}")
    forms.append(f"{head}: {stage}")
    if st:
        forms.append(f"{head} — {st}")
    forms.append(head)
    for t in forms:
        if len(t) <= 60:
            return t
    return forms[-1]


def _project_summary(p, status):
    """One-sentence what/where/stage line: the page lede and the start of
    the meta description."""
    state_name = _abbr_to_state().get(str(p.get("state")), str(p.get("state", "")))
    loc = str(p.get("locality", "")).strip()
    where = f"{loc}, {state_name}" if loc else state_name
    builder = _project_plain_builder(p)
    size = _project_plain_size(p)
    noun = f"{size} data center" if size else "Data center"
    lead = f"{noun[0].upper()}{noun[1:]}" + (f" by {builder}" if builder else "")
    stage = status["stage"]
    if status["phase"] == "hearing" and has_value(p.get("hearing_date")):
        stage = f"{stage} {p['hearing_date']}"
    return f"{lead} in {where}. {stage}."


def _project_latest_event(p):
    """(date, summary) of the newest dated log entry with a summary, or None."""
    best = None
    for e in p.get("events") or []:
        d, summ = str(e.get("date") or ""), str(e.get("summary") or "").strip()
        if re.match(r"\d{4}-\d{2}-\d{2}$", d) and summ and (best is None or d > best[0]):
            best = (d, summ)
    return best


def _project_description(p, status, limit=158):
    """Meta description: the summary line, then the newest logged event.

    Most searches that reach a project page are news searches ("meta
    hyperion data center", a street address, a vote). The old tail,
    "Sourced timeline, permit trail and next steps.", was the same on all
    295 pages and told that searcher nothing; the latest dated event is
    the line most likely to be what they came for. Pages with no logged
    event keep the old tail.
    """
    base = _project_summary(p, status)
    latest = _project_latest_event(p)
    if not latest:
        return f"{base} Sourced timeline, permit trail and next steps."
    d = _build_dt.date.fromisoformat(latest[0])
    prefix = f"{base} Latest, {d.strftime('%b')} {d.day}, {d.year}: "
    room = limit - len(prefix)
    summ = latest[1]
    if room < 40:
        return f"{base} Updated {d.strftime('%b')} {d.day}, {d.year}."
    if len(summ) > room:
        cut = summ[:room - 1].rsplit(" ", 1)[0].rstrip(",;:—-")
        summ = cut + "…"
    return prefix + summ


def _project_mora_match(p):
    """The MORATORIUMS_DF row for the same place, or None."""
    base = str(p.get("locality", "")).split(" (")[0].strip().lower()
    paren = re.search(r"\(([^)]*)\)", str(p.get("locality", "")))
    alt = paren.group(1).strip().lower() if paren else ""
    for m in MORATORIUMS_DF.itertuples():
        if str(m.state) != str(p.get("state")):
            continue
        mb = str(m.locality).split(" (")[0].strip().lower()
        if mb == base or (alt and mb == alt):
            return m
    return None


def _project_siblings(p, limit=5):
    """Other tracked projects in the state — nearest first when both rows are
    mapped, alphabetical otherwise. This is the internal-link mesh."""
    same = [r for r in PROJECTS
            if str(r.get("state")) == str(p.get("state"))
            and str(r.get("id")) != str(p.get("id"))]
    if not same:
        return []
    def _num(v):
        try:
            return float(v) if has_value(v) else None
        except (TypeError, ValueError):
            return None
    la1, lo1 = _num(p.get("lat")), _num(p.get("lon"))
    def _dist(r):
        la2, lo2 = _num(r.get("lat")), _num(r.get("lon"))
        if None in (la1, lo1, la2, lo2):
            return 1e9
        a, b, c, d = map(math.radians, (la1, lo1, la2, lo2))
        h = (math.sin((c - a) / 2) ** 2
             + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2)
        return 3959 * 2 * math.asin(math.sqrt(h))
    same.sort(key=lambda r: (_dist(r), str(r.get("name"))))
    return [(r, _dist(r)) for r in same[:limit]]


# ── Site View: the god's-eye view on each project dossier ────────────────────
# Satellite imagery now vs. a dated Esri Wayback release, the exact site points
# with 0.5 / 1 / 2 mile rings, public schools inside the rings (from the
# committed data/site_context.json — the build makes no network call), and
# viewer links (NASA Worldview TEMPO NO2, Esri Wayback) a resident can open
# themselves. Tile servers are the only external requests. A project with
# only a locality lat/lon gets an "approximate location" map and no rings or
# schools: proximity drawn from a town centroid would be a made-up claim.

# One Esri World Imagery Wayback release per year (the last of each year),
# read from the Wayback MapServer selection list on 2026-12-12. A release
# date is when Esri published the mosaic, not when every tile was captured:
# a tile request redirects to the latest release in which that tile changed.
WAYBACK_RELEASES = [
    ("Nov 2026", "3692"), ("Dec 2025", "13192"), ("Dec 2024", "16453"),
    ("Dec 2023", "56102"), ("Dec 2022", "45134"), ("Dec 2021", "26120"),
    ("Dec 2020", "29260"), ("Dec 2019", "4756"), ("Dec 2018", "23448"),
    ("Nov 2017", "25521"), ("Dec 2016", "18966"), ("Dec 2015", "28163"),
    ("Dec 2014", "5844"),
]
SITE_RING_MILES = (0.5, 1, 2)

_SITE_CONTEXT = None


def _site_context(pid):
    """data/site_context.json entry for a project (schools near its sites)."""
    global _SITE_CONTEXT
    if _SITE_CONTEXT is None:
        try:
            _SITE_CONTEXT = json.loads(
                (ROOT / "data" / "site_context.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            _SITE_CONTEXT = {}
    return (_SITE_CONTEXT.get("projects") or {}).get(pid), _SITE_CONTEXT


def _site_view_before(events):
    """Default comparison release: the year before the earliest dated event."""
    years = [int(str(e.get("date"))[:4]) for e in events or []
             if str(e.get("date", ""))[:4].isdigit()]
    target = (min(years) - 1) if years else 2018
    for label, m in WAYBACK_RELEASES:
        if int(label[-4:]) <= target:
            return m
    return WAYBACK_RELEASES[-1][1]


_SITE_VIEW_JS = r"""
(function(){
  var box=document.getElementById('sv-map'), raw=document.getElementById('sv-data');
  if(!box||!raw) return;
  var D=JSON.parse(raw.textContent), started=false;
  function start(){
    if(started||!window.L) return; started=true;
    var map=L.map(box,{scrollWheelZoom:false}).setView(D.center, D.precise?14:12);
    var esri='https://server.arcgisonline.com/ArcGIS/rest/services/';
    L.tileLayer(esri+'World_Imagery/MapServer/tile/{z}/{y}/{x}',
      {maxZoom:19, attribution:'Imagery &copy; Esri, Maxar, Earthstar Geographics'}).addTo(map);
    map.createPane('labels'); map.getPane('labels').style.zIndex=450;
    map.getPane('labels').style.pointerEvents='none';
    L.tileLayer(esri+'Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',
      {maxZoom:19, pane:'labels'}).addTo(map);
    var wb='https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/';
    var sel=document.getElementById('sv-then'), fade=document.getElementById('sv-fade'), then=null;
    function op(){ return 1 - (+fade.value)/100; }
    function setThen(){
      if(then) map.removeLayer(then);
      then=L.tileLayer(wb+sel.value+'/{z}/{y}/{x}',
        {maxZoom:19, opacity:op(), attribution:'Esri World Imagery Wayback'}).addTo(map);
    }
    sel.addEventListener('change', setThen);
    fade.addEventListener('input', function(){ if(then) then.setOpacity(op()); });
    setThen();
    var col={data_center:'#38bdf8', power:'#f97316', other:'#a78bfa'};
    D.sites.forEach(function(s){
      var ll=[s.lat,s.lon], c=col[s.kind]||col.other;
      if(D.precise){
        D.rings.forEach(function(mi){
          L.circle(ll,{radius:mi*1609.34, color:c, weight:1.5, fill:false,
            dashArray:'6 6', interactive:false}).addTo(map);
        });
      }
      L.circleMarker(ll,{radius:9, color:'#0f172a', weight:2, fillColor:c, fillOpacity:1})
        .bindPopup('<strong>'+s.label+'</strong>'+(s.address?'<br>'+s.address:'')).addTo(map);
    });
    D.schools.forEach(function(s){
      L.circleMarker([s.lat,s.lon],{radius:6, color:'#0f172a', weight:1.5,
        fillColor:'#facc15', fillOpacity:1})
        .bindTooltip(s.name+' &mdash; '+s.miles+' mi').addTo(map);
    });
    if(D.precise && D.sites.length>1){
      map.fitBounds(L.latLngBounds(D.sites.map(function(s){return [s.lat,s.lon];})).pad(0.9));
    }
  }
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(es,o){
      if(es.some(function(e){return e.isIntersecting;})){ o.disconnect(); start(); }
    },{rootMargin:'200px'}).observe(box);
  } else { start(); }
  window.addEventListener('load', function(){ if(!('IntersectionObserver' in window)) start(); });
})();
"""


def _site_view_html(p, events):
    """The dossier's Site View section, or '' when there is nothing to place."""
    pid = str(p.get("id"))
    sites = [s for s in (p.get("sites") or [])
             if isinstance(s, dict) and isinstance(s.get("lat"), (int, float))
             and isinstance(s.get("lon"), (int, float))]
    precise = bool(sites)
    if not precise:
        lat, lon = p.get("lat"), p.get("lon")
        if not (has_value(lat) and has_value(lon)):
            return ""
        sites = [{"label": f"{p.get('locality', '')} (approximate)",
                  "kind": "other", "lat": float(lat), "lon": float(lon)}]
    ctx, ctx_all = _site_context(pid) if precise else (None, {})
    schools = (ctx or {}).get("schools", [])
    radius = ctx_all.get("radius_mi", 2)
    center = [round(sum(s["lat"] for s in sites) / len(sites), 5),
              round(sum(s["lon"] for s in sites) / len(sites), 5)]
    before = _site_view_before(events)
    data = {
        "center": center, "precise": precise, "rings": list(SITE_RING_MILES),
        "sites": [{"label": s.get("label", ""), "kind": s.get("kind", "other"),
                   "address": s.get("address", ""), "lat": s["lat"], "lon": s["lon"]}
                  for s in sites],
        "schools": [{"name": r["name"], "lat": r["lat"], "lon": r["lon"],
                     "miles": r["miles"]} for r in schools],
    }
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    opts = "".join(
        f'<option value="{m}"{" selected" if m == before else ""}>{esc(lbl)}</option>'
        for lbl, m in WAYBACK_RELEASES)

    warn = "" if precise else (
        '<div class="note warn"><p><strong>Approximate location.</strong> '
        'We have not yet recorded this project\'s exact site, so the map is '
        'centred on the town or county, not the parcel. Distances, rings and '
        'nearby schools appear once a sourced site point is added.</p></div>')

    legend = ""
    if precise:
        kinds = {s.get("kind") for s in sites}
        bits = []
        if "data_center" in kinds:
            bits.append('<span style="color:#38bdf8">&#9679;</span> data center')
        if "power" in kinds:
            bits.append('<span style="color:#f97316">&#9679;</span> power plant')
        if schools:
            bits.append('<span style="color:#facc15">&#9679;</span> public school')
        bits.append("dashed rings at ½, 1 and 2 miles")
        legend = f'<p class="muted">{" · ".join(bits)}</p>'

    pts = ""
    if precise:
        items = []
        for s in sites:
            src = (f' · <a href="{esc(s["source"])}" rel="nofollow">source</a>'
                   if has_value(s.get("source")) else "")
            how = f' <span class="muted">({esc(s["coords"])})</span>' if has_value(s.get("coords")) else ""
            items.append(f'<li><strong>{esc(s.get("label", ""))}</strong>'
                         f'{" — " + esc(s["address"]) if has_value(s.get("address")) else ""}'
                         f'{src}{how}</li>')
        pts = f'<h3>Site points</h3><ul>{"".join(items)}</ul>'

    school_html = ""
    if precise and ctx is not None:
        src = ctx_all.get("schools_source") or {}
        if schools:
            rows = "".join(
                f'<tr><td>{esc(r["name"])}</td><td>{esc(r["street"])}, '
                f'{esc(r["city"])}, {esc(r["state"])}</td>'
                f'<td style="text-align:right">{r["miles"]:.2f}</td>'
                f'<td>{esc(r.get("nearest_site", ""))}</td></tr>'
                for r in schools)
            school_html = (
                f'<h3>Public schools within {radius:g} miles ({len(schools)})</h3>'
                f'<div class="table-scroll"><table><thead><tr><th>School</th>'
                f'<th>Address</th><th>Miles</th><th>Nearest site point</th></tr>'
                f'</thead><tbody>{rows}</tbody></table></div>')
        else:
            school_html = (f'<h3>Public schools within {radius:g} miles</h3>'
                           f'<p>None found.</p>')
        school_html += (
            f'<p class="muted">Straight-line distance from the nearest site '
            f'point. Source: <a href="{esc(src.get("url", ""))}" rel="nofollow">'
            f'{esc(src.get("label", "NCES"))}</a>, read {esc(ctx.get("as_of", ""))}. '
            f'Public schools only — private schools, day cares and hospitals '
            f'are not included.</p>')

    lat0, lon0 = center
    d = 0.35
    worldview = ("https://worldview.earthdata.nasa.gov/?v="
                 f"{lon0 - d:.3f},{lat0 - d:.3f},{lon0 + d:.3f},{lat0 + d:.3f}"
                 "&l=Reference_Labels_15m,Coastlines_15m,"
                 "TEMPO_L3_NO2_Vertical_Column_Troposphere,"
                 "VIIRS_NOAA20_CorrectedReflectance_TrueColor")
    wayback = f"https://livingatlas.arcgis.com/wayback/#mapCenter={lon0:.5f}%2C{lat0:.5f}%2C16"
    osm = f"https://www.openstreetmap.org/#map=16/{lat0:.5f}/{lon0:.5f}"
    has_power = any(s.get("kind") == "power" for s in sites)
    tempo_note = (
        " This project burns gas on site, so its plume may be visible: a "
        "peer-reviewed MIT study measured one exactly this way "
        "(<a href=\"../blog/colossus-2-southaven-nox-satellite-study-2026.html\">"
        "how it worked</a>)." if has_power else "")

    return f"""
<section id="site-view">
  <h2>Site view</h2>
  {warn}
  <div class="sv-controls" style="display:flex;flex-wrap:wrap;gap:10px 22px;align-items:center;margin:0 0 8px">
    <label>Compare with imagery from <select id="sv-then">{opts}</select></label>
    <label>Then <input type="range" id="sv-fade" min="0" max="100" value="100" aria-label="Fade between then and now"> Now</label>
  </div>
  <div id="sv-map" style="height:460px;border-radius:8px;background:#0f172a" role="img" aria-label="Satellite map of the site"></div>
  <noscript><p class="muted">The map needs JavaScript; the site points and school list below do not.</p></noscript>
  {legend}
  <p class="muted"><strong>How to read this:</strong> drag the slider toward
  <em>Then</em> to see the same ground in an older Esri imagery release — cleared
  land, new roofs and turbine pads show up as the difference. Release dates are
  when Esri published the mosaic; the photo itself may be older.</p>
  {pts}
  {school_html}
  <h3>Watch it yourself</h3>
  <ul>
    <li><a href="{esc(worldview)}" rel="nofollow">NASA Worldview — TEMPO nitrogen dioxide over this area</a>
    <span class="muted">(a viewer, not a measurement: hourly satellite readings
    you can step through by date; clouds and wind matter).{tempo_note}</span></li>
    <li><a href="{esc(wayback)}" rel="nofollow">Esri World Imagery Wayback</a>
    <span class="muted">— every archived imagery release, side by side.</span></li>
    <li><a href="{esc(osm)}" rel="nofollow">OpenStreetMap</a>
    <span class="muted">— street map, building footprints, addresses.</span></li>
  </ul>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script type="application/json" id="sv-data">{blob}</script>
  <script>{_SITE_VIEW_JS}</script>
</section>
"""


def build_project_page(p, news_group=None):
    """One crawlable page per tracked project — web/projects/<id>.html.

    The index (projects.html) carries a compact card per project; this page
    is the canonical home of the full dossier, so a search for the project's
    name lands on a page about that project rather than a 285-row table.
    Everything is derived from PROJECTS / project_status() at build time —
    stage is never stored, unverified rows say so, and every field goes
    through has_value() because NaN is truthy.
    """
    pid = str(p.get("id"))
    status = project_status(p)
    state_abbr = str(p.get("state", ""))
    state_name = _abbr_to_state().get(state_abbr, state_abbr)
    state_link = _state_href(state_abbr)
    loc = str(p.get("locality", "")).strip()
    name = str(p.get("name", "")).strip()

    # -- key facts
    facts = []
    for label, key in (("Operator", "operator"), ("Owner", "owner"),
                       ("Tenant", "tenant"), ("Filing LLC", "filing_llc")):
        if has_value(p.get(key)):
            facts.append((label, esc(str(p[key]))))
    size = _project_size(p)
    if size != "—":
        facts.append(("Size", esc(size)))
    if has_value(p.get("size_mw")) and has_value(p.get("acres")):
        facts.append(("Acres", f"{int(p['acres']):,}"))
    where = esc(loc) + (", " if loc else "")
    where += (f'<a href="../{state_link}">{esc(state_name)}</a>'
              if state_link else esc(state_name))
    facts.append(("Location", where))
    for label, key in (("First proposed", "announced"),
                       ("Application filed", "rezoning_filed"),
                       ("Hearing", "hearing_date"),
                       ("Decided", "decided_date")):
        if has_value(p.get(key)):
            facts.append((label, esc(str(p[key]))))
    facts.append(("Stage today", _project_stage_cell(status)))
    facts_html = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in facts)

    # -- header lede: the researched note, else a generated line
    seo = PROJECT_SEO.get(pid, {})
    if seo.get("lede"):
        lede = esc(seo["lede"])
    elif has_value(p.get("note")):
        lede = esc(str(p["note"]))
    else:
        lede = esc(_project_summary(p, status))

    unverified_html = ""
    if not has_value(p.get("source")):
        unverified_html = (
            '<div class="note warn"><p><strong>Unverified.</strong> This row '
            'has not been read against a primary source — treat it as a lead '
            'to check with the locality, not a fact to cite at a hearing.'
            '</p></div>')

    next_cls = "note warn" if status["hearing_soon"] else "note info"
    next_html = (
        f'<div class="{next_cls}"><p><strong>Next step:</strong> '
        f'{esc(status["next_action"])}</p></div>'
        f'<p><a class="btn" href="../start-here.html">Build an action pack '
        f'for this project &rarr;</a></p>')

    events = PROJECT_EVENTS.get(pid, [])
    site_html = _site_view_html(p, events)
    log_html = ""
    if events:
        n = len(events)
        log_html = (f'<section><h2>What has happened so far '
                    f'({n} event{"s" if n != 1 else ""})</h2>'
                    f'{_project_timeline(events)}</section>')

    trail = _project_paper_trail(p).replace(
        'href="#records"', 'href="../projects.html#records"')

    news_html = _story_news_section_html(news_group) if news_group else ""

    # -- the community this sits in, and its neighbours
    mesh = []
    m = _project_mora_match(p)
    if m is not None:
        mesh.append(
            f'<li><a href="../communities/{_loc_slug(m.locality, m.state)}.html">'
            f'{esc(str(m.locality))} community briefing</a> — '
            f'{_mora_status_cell(m)}</li>')
    if state_link:
        mesh.append(f'<li><a href="../{state_link}">{esc(state_name)} '
                    f'briefing</a> — rates, grid carbon, PUC contacts.</li>')
    sib_items = "".join(
        f'<li><a href="{esc(str(r["id"]))}.html">{esc(str(r.get("name", "")))}</a>'
        f' <span class="muted">— {esc(str(r.get("locality", "")))}'
        + (f', {int(round(d))} mi' if d < 1e8 else "")
        + f'</span> {_status_badge(project_status(r)["stage"])}</li>'
        for r, d in _project_siblings(p))
    sib_html = (f'<h3>Other tracked projects in {esc(state_name)}</h3>'
                f'<ul>{sib_items}</ul>') if sib_items else ""
    mesh_html = (f'<section><h2>Around here</h2>'
                 f'<ul>{"".join(mesh)}</ul>{sib_html}</section>'
                 if (mesh or sib_html) else "")

    cite = (f'GridWatch AI, “{esc(name)}”, aigridwatch.com/projects/{esc(pid)}, '
            f'retrieved {esc(BUILD_DATE)}.')

    body = f"""
<header>
  <div class="kicker">Project dossier · {esc(loc)}{', ' if loc else ''}{esc(state_name)}</div>
  <h1>{esc(seo.get("h1") or name)} {_status_badge(status['stage'])}</h1>
  <p class="lede">{lede}</p>
</header>
{unverified_html}
<section>
  <h2>Key facts</h2>
  <dl class="facts" style="display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:0 0 12px">{facts_html}</dl>
  <p>{_project_source_cell(p)}</p>
</section>
{site_html}
<section>
  <h2>What to do next</h2>
  {next_html}
</section>
{log_html}
<section>
  <h2>Find the paper trail</h2>
  {trail}
</section>
{news_html}
{mesh_html}
<section>
  <p class="muted"><strong>Cite this page:</strong> {cite}</p>
  {provenance_html("PROJECTS_DF", depth=1)}
  <p class="muted">Part of the <a href="../projects.html">data center project
  tracker</a> — open data, CC BY 4.0 (<a href="../data/projects.json">JSON</a>
  · <a href="../data/projects.csv">CSV</a>).</p>
</section>
"""
    return page(
        seo.get("title") or _project_title(p, status["stage"]),
        seo.get("description") or _project_description(p, status),
        body, f"{SITE_URL}/projects/{pid}", depth=1,
        modified=BUILD_DATE,
        og_image=_og_image(f"state-{slugify(state_name)}"),
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Projects", f"{SITE_URL}/projects"),
            (name, f"{SITE_URL}/projects/{pid}")))


def _project_card(p):
    """Compact index card; the full dossier lives on projects/<id>."""
    status = project_status(p)
    pid = esc(str(p.get("id", "")))
    builder = _project_builder(p)
    return f"""
<div class="proj" id="p-{pid}">
  <h3><a href="projects/{pid}.html">{esc(str(p.get('name','')))}</a> {_status_badge(status['stage'])}</h3>
  <p class="meta">{esc(str(p.get('locality','')))}, {esc(str(p.get('state','')))} · {_project_size(p)} · {builder}</p>
  <p class="next"><strong>Next step:</strong> {esc(status['next_action'])}</p>
  <p>{_project_source_cell(p)} · <a href="projects/{pid}.html">Full dossier &amp; timeline &rarr;</a></p>
</div>"""


def _state_href(abbrev):
    """web/states/<slug>.html for a state abbrev, or '' if unknown."""
    if not has_value(abbrev):
        return ""
    row = STATE_PUCS_DF[STATE_PUCS_DF["abbrev"] == str(abbrev)]
    if row.empty:
        return ""
    return f"states/{slugify(row.iloc[0]['state'])}.html"


def _project_submit_form():
    """Inline form for community-submitted project leads.

    With FORMSPREE_SUBMIT_ID set, renders a Formspree POST form. Without it,
    returns an empty string — the email CTA above it is always present.
    """
    if not FORMSPREE_SUBMIT_ID:
        return ""
    state_options = "".join(
        f'<option value="{esc(name)}">{esc(name)}</option>'
        for name, _ in _STATE_LIST)
    return f"""<div class="submit-box">
  <form action="https://formspree.io/f/{FORMSPREE_SUBMIT_ID}" method="POST">
    <input type="hidden" name="_subject" value="Project submission via GridWatch">
    <input type="hidden" name="source" value="projects-page">
    <div class="row2">
      <div>
        <label for="sub-state">State</label>
        <select id="sub-state" name="state" required>
          <option value="">Select state&hellip;</option>{state_options}
        </select>
      </div>
      <div>
        <label for="sub-locality">City / county</label>
        <input id="sub-locality" name="locality" required
               placeholder="e.g. Loudoun County">
      </div>
    </div>
    <label for="sub-desc">What's happening?</label>
    <textarea id="sub-desc" name="description" required
              placeholder="What do you know about this project? Developer name, size, proposed site, zoning status&hellip;"></textarea>
    <label for="sub-source">Link to source</label>
    <input id="sub-source" name="source_url" type="url"
           placeholder="County agenda, news article, or planning document URL">
    <p class="hint">A link helps us verify faster. County agendas and local
    news articles work best.</p>
    <div class="row2">
      <div>
        <label for="sub-stage">Stage (if you know)</label>
        <select id="sub-stage" name="stage">
          <option value="">Not sure</option>
          <option value="Rumored">Rumored</option>
          <option value="Proposed">Proposed / filed</option>
          <option value="In review">In review</option>
          <option value="Hearing scheduled">Hearing scheduled</option>
          <option value="Awaiting decision">Awaiting decision</option>
          <option value="Approved">Approved</option>
          <option value="Denied">Denied</option>
          <option value="Withdrawn">Withdrawn</option>
        </select>
      </div>
      <div>
        <label for="sub-email">Your email</label>
        <input id="sub-email" name="email" type="email"
               placeholder="Optional — so we can follow up">
      </div>
    </div>
    <button type="submit">Submit project lead</button>
  </form>
  <script>
  (function(){{{{
    var f=document.querySelector('.submit-box form');
    if(f) f.addEventListener('submit',function(){{{{
      var st=f.querySelector('[name=state]');
      if(typeof gwevent==='function') gwevent('project-submit/'+(st?st.value:'unknown'));
    }}}});
  }}}})();
  </script>
</div>"""


def build_projects():
    """Identified-project tracker — web/projects.html.

    The workshop's missing middle layer: each proposal as its own tracked
    entity with a stage that MOVES (derived from milestone dates, never
    stored) and a dated, sourced intelligence log. Leads are mined into
    data/project_candidates.json by scan_project_candidates.py and promoted
    into data/projects.json by hand — the same source + as_of discipline as
    the moratorium tracker. Sorted actionable-first: soonest hearing at the
    top, settled projects at the bottom.
    """
    ordered = sorted(PROJECTS, key=_project_sort_key)
    total = len(ordered)
    n_states = PROJECTS_DF["state"].nunique() if total else 0
    verified = int(PROJECTS_DF["verified"].sum()) if total else 0
    live = int((~PROJECTS_DF["terminal"]).sum()) if total else 0

    # Upcoming hearings, soonest first — the thing someone needs to act on.
    upcoming = [(p, project_status(p)) for p in ordered]
    upcoming = [(p, s) for p, s in upcoming if s["phase"] == "hearing"]
    upcoming.sort(key=lambda ps: ps[1]["days_to_hearing"])
    hearings_html = ""
    if upcoming:
        items = "\n".join(
            f'<li><strong>{esc(str(p.get("name")))} — '
            f'{esc(str(p.get("locality")))}, {esc(str(p.get("state")))}</strong>'
            f'<br><span class="muted">Built by {_project_builder(p)} · '
            f'{esc(s["next_action"])}</span></li>'
            for p, s in upcoming)
        hearings_html = f"""
<section>
  <h2>Hearings coming up</h2>
  <p class="muted" style="margin-bottom:12px">Public hearings and decisive
  votes on the horizon. Hearings get moved — treat each as the earliest to act
  by, and confirm with the clerk.</p>
  <ul>{items}</ul>
</section>"""

    rows = []
    stage_names = []           # unique stages, already in urgency order
    state_names = set()
    for i, p in enumerate(ordered):
        s = project_status(p)
        state_link = _state_href(p.get("state"))
        state_cell = (f'<a href="{state_link}">{esc(str(p.get("state","")))}</a>'
                      if state_link else esc(str(p.get("state", ""))))
        when = "—"
        iso_when = ""
        if s["phase"] == "hearing" and has_value(p.get("hearing_date")):
            when = esc(str(p["hearing_date"]))
            iso_when = str(p["hearing_date"])
        elif s["phase"] == "awaiting" and has_value(p.get("hearing_date")):
            when = f'heard {esc(str(p["hearing_date"]))}'
            iso_when = str(p["hearing_date"])
        elif s["terminal"] and has_value(p.get("decided_date")):
            when = esc(str(p["decided_date"]))
            iso_when = str(p["decided_date"])
        builder_plain = next(
            (str(p[k]) for k in ("operator", "owner", "filing_llc")
             if has_value(p.get(k))), "")
        # One sortable size number: MW-known rows (offset 1e6) always rank
        # above acre-only rows, which rank above unknowns (-1).
        if has_value(p.get("size_mw")):
            size_key = 1_000_000 + float(p["size_mw"])
        elif has_value(p.get("acres")):
            size_key = float(p["acres"])
        else:
            size_key = -1
        if s["stage"] not in stage_names:
            stage_names.append(s["stage"])
        if has_value(p.get("state")):
            state_names.add(str(p["state"]))
        rows.append(
            f'<tr data-urgency="{i}"'
            f' data-name="{esc(str(p.get("name","")).lower())}"'
            f' data-state="{esc(str(p.get("state","")))}"'
            f' data-locality="{esc(str(p.get("locality","")).lower())}"'
            f' data-builder="{esc(builder_plain.lower())}"'
            f' data-size="{size_key:g}"'
            f' data-stage="{esc(s["stage"])}"'
            f' data-phase="{_PROJECT_PHASE_ORDER.get(s["phase"], 9)}"'
            f' data-date="{esc(iso_when)}"'
            f' data-verified="{1 if has_value(p.get("source")) else 0}">'
            f'<td><a href="projects/{esc(str(p.get("id","")))}.html">'
            f'{esc(str(p.get("name","")))}</a></td>'
            f'<td>{state_cell}</td>'
            f'<td>{esc(str(p.get("locality","")))}</td>'
            f'<td>{_project_builder(p)}</td>'
            f'<td>{_project_size(p)}</td>'
            f'<td>{_project_stage_cell(s)}</td>'
            f'<td>{when}</td>'
            f'<td>{_project_source_cell(p)}</td></tr>')
    rows_html = "\n".join(rows)
    stage_opts = "".join(f'<option value="{esc(x)}">{esc(x)}</option>'
                         for x in stage_names)
    state_opts = "".join(f'<option value="{esc(x)}">{esc(x)}</option>'
                         for x in sorted(state_names))

    dossiers = "\n".join(_project_card(p) for p in ordered)
    records_rows = "\n".join(
        f'<details class="more"><summary>{esc(k["name"])}</summary>'
        f'<p class="why"><strong>Who holds it:</strong> {esc(k["holder"])}</p>'
        f'<p>{esc(k["what"])}</p>'
        f'<p><strong>Why it is worth having:</strong> {esc(k["leverage"])}</p>'
        f'</details>'
        for k in document_checklist())
    permit_note = provenance_note()
    schema_rows = "\n".join(
        f"<tr><td><code>{esc(c)}</code></td><td>{esc(d)}</td></tr>"
        for c, d in PROJECT_SCHEMA)

    geo_count = sum(1 for r in PROJECTS_DF.itertuples()
                    if _geo_num(r.lat) is not None and _geo_num(r.lon) is not None)
    map_html = f"""
<div class="note info" style="margin:24px 0 8px"><p>
  <strong><a href="map">Open the full map &rarr;</a></strong> &mdash;
  all {geo_count} mapped projects plus existing campuses and moratoriums
  on one interactive map. Filter by company, color by stage, and click
  any marker for details.</p></div>"""

    body = f"""
<header>
  <div class="kicker">Project intelligence</div>
  <h1>Data center projects we're tracking</h1>
  <p class="sub">Individual data center proposals, followed from rumor to
  hearing to decision. Each project carries its own sources and a dated
  intelligence log, and its status is recomputed every day — so a hearing
  that has passed stops reading &ldquo;scheduled.&rdquo;</p>
</header>
<div class="stats">
  <div class="stat"><b>{total}</b><span>projects tracked</span></div>
  <div class="stat"><b>{live}</b><span>still live</span></div>
  <div class="stat"><b>{n_states}</b><span>states</span></div>
  <div class="stat"><b>{verified}/{total}</b><span>source-verified</span></div>
</div>
{map_html}
{"" if not FORMSPREE_SUBMIT_ID else '<div class="note info" style="margin:0 0 16px"><p><strong>Know a project we are missing?</strong> <a href="#submit">Report it &rarr;</a></p></div>'}
{hearings_html}
<section>
  <h2>All tracked projects</h2>
  <p class="muted" style="margin-bottom:12px">Sorted by urgency — soonest
  hearing first, settled projects last. Click a column header to re-sort;
  click again to flip the direction. Stage is derived from each project's
  milestone dates on every rebuild. Rows marked
  <span class="unverified">Unverified</span> have no source on record yet:
  a lead to check, not a fact to cite.</p>
  <div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:14px">
    <input type="text" id="proj-search" placeholder="Search project, operator, locality or state..."
           autocomplete="off"
           style="flex:1 1 240px;max-width:440px;background:var(--card);color:var(--ink);
           border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
           font-size:15px">
    <select id="proj-stage" aria-label="Filter by stage" style="{_PROJ_SEL_STYLE}">
      <option value="">All stages</option>{stage_opts}</select>
    <select id="proj-state" aria-label="Filter by state" style="{_PROJ_SEL_STYLE}">
      <option value="">All states</option>{state_opts}</select>
    <button type="button" id="proj-reset" style="{_PROJ_SEL_STYLE};cursor:pointer;display:none">
      Reset &#x21ba;</button>
  </div>
  <div style="overflow-x:auto">
  <table id="proj-table"><tr>
  <th data-key="name">Project<span class="arr"></span></th>
  <th data-key="state">State<span class="arr"></span></th>
  <th data-key="locality">Locality<span class="arr"></span></th>
  <th data-key="builder">Who's building it<span class="arr"></span></th>
  <th data-key="size" title="Projects with a known MW figure sort above acre-only ones">Size<span class="arr"></span></th>
  <th data-key="phase">Stage<span class="arr"></span></th>
  <th data-key="date">Next step<span class="arr"></span></th>
  <th data-key="verified">Source<span class="arr"></span></th></tr>
  {rows_html}</table>
  </div>
  <p class="muted" id="proj-count">{total} projects</p>
  {provenance_html("PROJECTS_DF")}
</section>
<section>
  <h2>Project dossiers</h2>
  <p class="muted" style="margin-bottom:8px">Every project has its own page
  with ownership, the next thing to do, the sourced timeline of what has
  happened so far, and where to find its permit file.</p>
  {dossiers}
</section>
<section id="records">
  <h2>The seven documents worth asking for</h2>
  <p class="muted" style="margin-bottom:12px">Every project page ends with
  <strong>Find the paper trail</strong> — the registers, dockets and queues
  that hold that project's record. This is what to look for once you are
  there, roughly in the order the documents tend to exist. A records request
  that arrives after the vote is worth nothing, so ask early and ask by
  name.</p>
  {records_rows}
  <p class="muted">{permit_note}</p>
</section>
<section id="data">
  <h2>Use this data</h2>
  <p>The whole tracker — per-project sources, verification dates, derived
  stage, and the event log — as a documented download. Free to reuse with
  attribution (<a href="{DATA_LICENSE_URL}" rel="license noopener">{DATA_LICENSE}</a>).</p>
  {_dl_grid(
      _download_card("data/projects.json", "projects.json", "json",
                     f"{total} projects · with per-project event log",
                     size_from="data/projects.json"),
      _download_card("data/projects.csv", "projects.csv", "csv",
                     "Spreadsheet-ready · one row per project",
                     size_from="data/projects.csv"))}
  <details class="more">
    <summary>Schema — {len(PROJECT_SCHEMA)} fields</summary>
    <div style="overflow-x:auto">
    <table><tr><th>Field</th><th>Meaning</th></tr>
    {schema_rows}</table>
    </div>
    <p class="muted" style="margin-top:10px">Read <code>stage</code>, not
    <code>outcome</code>: stage is what applies today and is recomputed on
    every build. The JSON adds an <code>events</code> log per project that the
    CSV can't hold.</p>
  </details>
</section>
<section id="submit">
  <h2>Report a project near you</h2>
  <p>A weekly scan of local news and known megaprojects surfaces leads into a
  review queue; a human reads the governing body's own agenda or the reporting
  before anything lands here, which is where each row's source and date come
  from. That means this is a working set, not a census — most of the country's
  activity isn't in here yet.</p>
  <p><strong>Know a project we are missing?</strong> Tell us about it below and
  we'll verify and add it. Alternatively, email
  <a href="mailto:hello@aigridwatch.com?subject=Project%20to%20track">hello@aigridwatch.com</a>.</p>
  {_project_submit_form()}
</section>
<section>
  <h2>Facing one of these?</h2>
  <p>The free wizard turns a proposal near you into an impact estimate, a
  stage-by-stage playbook, and a downloadable action pack.</p>
  <p><a class="btn" href="start-here.html">Start here &rarr;</a>
  <a class="btn ghost" href="moratoriums.html">Moratorium tracker</a></p>
</section>
<style>
#proj-table th[data-key] {{ cursor: pointer; user-select: none; white-space: nowrap; }}
#proj-table th[data-key]:hover {{ color: var(--accent, #34d399); }}
#proj-table th .arr {{ display: inline-block; min-width: 1em; opacity: .9; }}
</style>
<script>
(function() {{
  var q = document.getElementById('proj-search');
  var stageSel = document.getElementById('proj-stage');
  var stateSel = document.getElementById('proj-state');
  var reset = document.getElementById('proj-reset');
  var table = document.getElementById('proj-table');
  var ct = document.getElementById('proj-count');
  if (!q || !table) return;
  var rows = Array.from(table.querySelectorAll('tr')).slice(1);
  var body = rows[0] ? rows[0].parentNode : table;
  var total = rows.length;
  var heads = Array.from(table.querySelectorAll('th[data-key]'));
  var sorted = false;

  function apply() {{
    var s = q.value.toLowerCase();
    var stage = stageSel ? stageSel.value : '';
    var state = stateSel ? stateSel.value : '';
    var n = 0;
    rows.forEach(function(r) {{
      var show = (!s || r.textContent.toLowerCase().indexOf(s) >= 0) &&
                 (!stage || r.dataset.stage === stage) &&
                 (!state || r.dataset.state === state);
      r.style.display = show ? '' : 'none';
      if (show) n++;
    }});
    var active = s || stage || state;
    ct.textContent = active ? (n + ' of ' + total + ' projects shown')
                            : (total + ' projects');
    if (reset) reset.style.display = (active || sorted) ? '' : 'none';
  }}

  function clearArrows() {{
    heads.forEach(function(h) {{
      h.removeAttribute('data-dir');
      h.querySelector('.arr').textContent = '';
    }});
  }}

  function sortBy(h) {{
    var k = h.dataset.key;
    var numeric = (k === 'size' || k === 'phase' || k === 'verified');
    // First click: biggest/verified first for size+source, A-to-Z otherwise.
    var desc = h.dataset.dir ? h.dataset.dir === 'asc'
                             : (k === 'size' || k === 'verified');
    clearArrows();
    h.dataset.dir = desc ? 'desc' : 'asc';
    h.querySelector('.arr').textContent = desc ? ' \\u2193' : ' \\u2191';
    rows.slice().sort(function(a, b) {{
      var av = a.dataset[k] || '', bv = b.dataset[k] || '';
      if (numeric) {{ av = parseFloat(av || '-1'); bv = parseFloat(bv || '-1'); }}
      else if (k === 'date') {{ av = av || '9999'; bv = bv || '9999'; }}
      if (av < bv) return desc ? 1 : -1;
      if (av > bv) return desc ? -1 : 1;
      return a.dataset.urgency - b.dataset.urgency;
    }}).forEach(function(r) {{ body.appendChild(r); }});
    sorted = true;
    if (reset) reset.style.display = '';
  }}

  heads.forEach(function(h) {{
    h.addEventListener('click', function() {{ sortBy(h); }});
  }});

  q.addEventListener('input', apply);
  if (stageSel) stageSel.addEventListener('change', apply);
  if (stateSel) stateSel.addEventListener('change', apply);
  if (reset) reset.addEventListener('click', function() {{
    q.value = '';
    if (stageSel) stageSel.value = '';
    if (stateSel) stateSel.value = '';
    clearArrows();
    rows.slice().sort(function(a, b) {{
      return a.dataset.urgency - b.dataset.urgency;
    }}).forEach(function(r) {{ body.appendChild(r); }});
    sorted = false;
    apply();
  }});
}})();
</script>
"""
    return page(
        "Data center projects tracker: proposals & outcomes",
        f"{total} identified data center projects tracked from proposal to "
        f"decision across {n_states} states — each with sources, a derived "
        f"stage, and a dated intelligence log.",
        body, f"{SITE_URL}/projects",
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Projects", f"{SITE_URL}/projects")),
            _dataset_schema(
                "U.S. data center project tracker",
                f"{total} identified data center projects across {n_states} "
                f"states, each with a primary source, verification date, "
                f"derived stage, and a dated event log.",
                f"{SITE_URL}/projects",
                [("application/json", f"{SITE_URL}/data/projects.json"),
                 ("text/csv", f"{SITE_URL}/data/projects.csv")],
                keywords=["data center project", "data center proposal",
                          "rezoning", "public hearing", "data center tracker",
                          "AI data center"]),
        ])


def _project_records():
    """Flat records for the data download — PROJECT_SCHEMA columns."""
    cols = [c for c, _ in PROJECT_SCHEMA]
    out = []
    for p in PROJECTS:
        s = project_status(p)
        rec = {}
        for c in cols:
            if c == "stage":
                rec[c] = s["stage"]
            elif c == "days_to_hearing":
                rec[c] = s["days_to_hearing"]
            elif c == "verified":
                rec[c] = has_value(p.get("source"))
            else:
                v = p.get(c)
                rec[c] = v if has_value(v) else ""
        out.append(rec)
    return out


def _geo_s(v):
    """Stringify a possibly-NaN/None cell for map JSON payloads."""
    if v is None:
        return ""
    if isinstance(v, float) and math.isnan(v):
        return ""
    t = str(v).strip()
    return "" if t.lower() == "nan" else t


def _geo_num(v):
    """Round a lat/lon-ish cell to 5dp, or None if it isn't numeric."""
    try:
        f = float(v)
        return round(f, 5) if f == f else None
    except (TypeError, ValueError):
        return None


def _projects_geo():
    """PROJECTS_DF rows with a usable lat/lon, as compact map-marker dicts."""
    out = []
    for r in PROJECTS_DF.itertuples():
        lat, lon = _geo_num(r.lat), _geo_num(r.lon)
        if lat is None or lon is None:
            continue
        mw = _geo_num(r.size_mw)
        out.append({"lat": lat, "lon": lon, "id": _geo_s(r.id),
                    "name": _geo_s(r.name), "operator": _geo_s(r.operator),
                    "stage": _geo_s(r.stage), "locality": _geo_s(r.locality),
                    "state": _geo_s(r.state),
                    "mw": (int(mw) if mw is not None else None),
                    "hearing_soon": bool(getattr(r, "hearing_soon", False)),
                    "hearing_date": _geo_s(getattr(r, "hearing_date", "")),
                    "next_action": _geo_s(getattr(r, "next_action", ""))})
    return out


_MAP_JS = """
const SITES = __SITES__, PROJECTS = __PROJECTS__, MORAT = __MORAT__;
const map = L.map('gw-map', {scrollWheelZoom:true}).setView([39.5, -98.35], 4);
// Esri Dark Gray Canvas: keyless. CARTO's dark_all started serving an
// "API KEY REQUIRED" watermark in place of tiles, so don't switch back.
const ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/';
L.tileLayer(ESRI + 'World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
  attribution: 'Tiles &copy; <a href="https://www.esri.com/">Esri</a> &mdash; Esri, HERE, Garmin, &copy; OpenStreetMap contributors',
  maxZoom:16}).addTo(map);
L.tileLayer(ESRI + 'World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', {
  maxZoom:16}).addTo(map);
function esc(s){ return (s||'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }
function mk(lat,lon,color,r){ return L.circleMarker([lat,lon],
  {radius:r,color:color,weight:1,fillColor:color,fillOpacity:0.8}); }
function stageColor(p){
  if (p.hearing_soon) return '#ef4444';
  const st=(p.stage||'').toLowerCase();
  if (st.indexOf('approv')>-1) return '#34d399';
  if (st.indexOf('den')>-1||st.indexOf('withdraw')>-1) return '#94a3b8';
  return '#fbbf24';
}
const OP_COLORS = __OP_COLORS__;
function opColor(p){ return OP_COLORS[p.operator]||'#9ca3af'; }
let colorMode = 'company';
function projColor(p){ return colorMode==='company' ? opColor(p) : stageColor(p); }
function popupHtml(p){
  return '<b>'+esc(p.name)+'</b><br>'+esc(p.operator)+'<br>'+esc(p.locality)+', '+esc(p.state)+
  (p.mw?' &middot; '+p.mw+' MW':'')+'<br><b>'+esc(p.stage)+'</b>'+
  (p.hearing_date?'<br>Hearing: '+esc(p.hearing_date):'')+
  (p.next_action?'<br><em>'+esc(p.next_action)+'</em>':'')+
  // Extensionless on purpose: this is a JS string, which _clean_links() does not rewrite.
  '<br><a href="projects/'+esc(p.id)+'">Project details &rarr;</a>';
}
const projLayer = L.layerGroup(), siteLayer = L.layerGroup(), morLayer = L.layerGroup();
const projMarkers = [];
PROJECTS.forEach(p => {
  const m = mk(p.lat,p.lon,projColor(p),8).bindPopup(popupHtml(p));
  m._gwProj = p;
  projMarkers.push(m);
  m.addTo(projLayer);
});
function recolor(){
  projMarkers.forEach(m => {
    const c = projColor(m._gwProj);
    m.setStyle({color:c, fillColor:c});
  });
  updateLegend();
}
SITES.forEach(s => mk(s.lat,s.lon,'#38bdf8',5).bindPopup(
  '<b>'+esc(s.operator)+'</b>'+
  (s.owner?'<br>Owner: '+esc(s.owner):'')+
  (s.tenant&&s.tenant!==s.operator?'<br>Tenant: '+esc(s.tenant):'')+
  '<br>'+esc(s.location)+', '+esc(s.state)+
  (s.stateLink?'<br><a href="states/'+esc(s.stateLink)+'">State profile &rarr;</a>':'')).addTo(siteLayer));
// Moratoriums sit in their own pane *below* the project/campus markers and
// draw as small translucent dots, so 800+ of them don't bury the projects
// east of the Mississippi. They grow as you zoom in and the density thins.
map.createPane('morPane').style.zIndex = 390;
const morRenderer = L.svg({pane:'morPane'});
function morRadius(){ const z=map.getZoom(); return z<=4 ? 2.5 : z<=6 ? 3.5 : 5; }
const morMarkers = [];
map.on('zoomend', () => { const r=morRadius(); morMarkers.forEach(m=>m.setRadius(r)); });
MORAT.forEach(m => morMarkers.push(L.circleMarker([m.lat,m.lon],
  {pane:'morPane', renderer:morRenderer, radius:morRadius(), color:'#a855f7',
   weight:1, opacity:0.75, fillColor:'#a855f7', fillOpacity:0.35}).bindPopup(
  '<b>'+esc(m.locality)+', '+esc(m.state)+'</b><br>'+
  (m.level?esc(m.level)+' &middot; ':'')+
  'Moratorium: '+esc(m.status)+
  (m.when?'<br>Enacted: '+esc(m.when):'')+
  (m.expires?'<br>Expires: '+esc(m.expires):'')+
  '<br><a href="moratoriums?state='+encodeURIComponent(m.state)+'">Moratorium tracker &rarr;</a>').addTo(morLayer)));
projLayer.addTo(map); siteLayer.addTo(map);
const overlays = {};
overlays['<span style="color:#fbbf24">&#9679;</span> Tracked projects ('+PROJECTS.length+')'] = projLayer;
overlays['<span style="color:#38bdf8">&#9679;</span> Existing data centers ('+SITES.length+')'] = siteLayer;
overlays['<span style="color:#a855f7">&#9679;</span> Moratoriums &amp; pushback ('+MORAT.length+')'] = morLayer;
L.control.layers(null, overlays, {collapsed:false}).addTo(map);
// Color-by toggle
document.getElementById('color-stage').addEventListener('click', function(){
  colorMode='stage'; recolor();
  this.classList.add('active'); document.getElementById('color-company').classList.remove('active');
});
document.getElementById('color-company').addEventListener('click', function(){
  colorMode='company'; recolor();
  this.classList.add('active'); document.getElementById('color-stage').classList.remove('active');
});
// Legend + per-company multi-select filter
const legendEl = document.getElementById('map-legend');
// Count projects per operator; "" (unknown) grouped under a placeholder key.
const OP_COUNTS = {};
PROJECTS.forEach(p=>{ const k=p.operator||''; OP_COUNTS[k]=(OP_COUNTS[k]||0)+1; });
const OP_LIST = Object.keys(OP_COUNTS).sort((a,b)=>a.localeCompare(b));
// activeOps holds the operators currently shown. Starts with all of them.
const activeOps = new Set(OP_LIST);
function applyFilter(){
  projMarkers.forEach(m=>{
    const on = activeOps.has(m._gwProj.operator||'');
    if(on){ if(!projLayer.hasLayer(m)) m.addTo(projLayer); }
    else { if(projLayer.hasLayer(m)) projLayer.removeLayer(m); }
  });
}
function updateLegend(){
  if(colorMode==='company'){
    const shown = OP_LIST.reduce((n,op)=>n+(activeOps.has(op)?OP_COUNTS[op]:0),0);
    let html = '<div style="display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin-bottom:6px">'+
      '<strong style="color:var(--ink)">Companies</strong>'+
      '<span class="muted">showing '+shown+' of '+PROJECTS.length+' projects</span>'+
      '<button type="button" data-mapfilter="all" class="mf-link">Select all</button>'+
      '<button type="button" data-mapfilter="none" class="mf-link">Clear</button></div>'+
      '<div style="display:flex;flex-wrap:wrap;gap:4px 14px">';
    OP_LIST.forEach(op=>{
      const c = op ? (OP_COLORS[op]||'#9ca3af') : '#9ca3af';
      const label = op ? esc(op) : 'Unspecified';
      const checked = activeOps.has(op) ? ' checked' : '';
      html += '<label class="mf-op"><input type="checkbox" data-op="'+esc(op)+'"'+checked+'>'+
        '<span style="color:'+c+'">&#9679;</span> '+label+
        ' <span class="muted">('+OP_COUNTS[op]+')</span></label>';
    });
    legendEl.innerHTML = html+'</div>';
  } else {
    legendEl.innerHTML = '<span style="color:#ef4444">&#9679;</span> hearing soon &nbsp; '+
      '<span style="color:#fbbf24">&#9679;</span> proposed &nbsp; '+
      '<span style="color:#34d399">&#9679;</span> approved &nbsp; '+
      '<span style="color:#94a3b8">&#9679;</span> denied/withdrawn';
  }
}
// Delegated handlers — the legend HTML is rebuilt on every update, so bind once.
legendEl.addEventListener('change', function(e){
  const cb = e.target.closest('input[data-op]');
  if(!cb) return;
  const op = cb.getAttribute('data-op');
  if(cb.checked) activeOps.add(op); else activeOps.delete(op);
  applyFilter(); updateLegend();
});
legendEl.addEventListener('click', function(e){
  const btn = e.target.closest('[data-mapfilter]');
  if(!btn) return;
  activeOps.clear();
  if(btn.getAttribute('data-mapfilter')==='all') OP_LIST.forEach(op=>activeOps.add(op));
  applyFilter(); updateLegend();
});
updateLegend();
"""


def build_map():
    """Interactive map of tracked projects, existing data-center campuses, and
    moratoriums — Leaflet + free CARTO/OpenStreetMap tiles, no API key and no
    billing (the reason it isn't Google Maps). Plots the lat/lon the three
    registries already carry; project markers are colored by derived stage and
    deep-link to the project dossier."""
    sites = []
    for r in DC_SITES_DF.itertuples():
        lat, lon = _geo_num(r.lat), _geo_num(r.lon)
        if lat is None or lon is None:
            continue
        owner = _geo_s(getattr(r, "owner", ""))
        if owner == "self":
            owner = "Self-owned"
        state_slug = _geo_s(r.state).strip()
        # Build the full state name for linking from STATE_DC_DF
        _st_match = STATE_DC_DF[STATE_DC_DF["abbrev"] == state_slug]
        state_link = ""
        if not _st_match.empty:
            state_link = _st_match.iloc[0]["state"].lower().replace(" ", "-")
        sites.append({"lat": lat, "lon": lon, "operator": _geo_s(r.operator),
                      "owner": owner, "tenant": _geo_s(r.tenant),
                      "location": _geo_s(r.location), "state": state_slug,
                      "stateLink": state_link})

    projects = _projects_geo()

    moratoriums = []
    for r in MORATORIUMS_DF.itertuples():
        lat, lon = _geo_num(r.lat), _geo_num(r.lon)
        if lat is None or lon is None:
            continue
        moratoriums.append({"lat": lat, "lon": lon, "locality": _geo_s(r.locality),
                            "state": _geo_s(r.state), "status": _geo_s(r.effective_status),
                            "level": _geo_s(getattr(r, "level", "")),
                            "when": _geo_s(getattr(r, "when", "")),
                            "expires": _geo_s(getattr(r, "expires", ""))})

    # Operator color palette for "color by company" mode
    _OP_PALETTE = [
        "#f472b6", "#fb923c", "#facc15", "#4ade80", "#22d3ee",
        "#818cf8", "#e879f9", "#f87171", "#a3e635", "#38bdf8",
        "#c084fc", "#fb7185", "#34d399", "#fbbf24",
    ]
    op_names = sorted({p["operator"] for p in projects if p.get("operator")})
    op_colors = {n: _OP_PALETTE[i % len(_OP_PALETTE)] for i, n in enumerate(op_names)}

    js = (_MAP_JS.replace("__SITES__", json.dumps(sites))
                 .replace("__PROJECTS__", json.dumps(projects))
                 .replace("__MORAT__", json.dumps(moratoriums))
                 .replace("__OP_COLORS__", json.dumps(op_colors)))

    body = f"""
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<header>
  <div class="kicker">Map &amp; projects</div>
  <h1>Where data centers are built &mdash; and fought</h1>
  <p class="sub">Every tracked project, known campus, and community moratorium
  on one map. Toggle the layers top-right; color projects by company or stage.
  Click any marker for details. Built on free OpenStreetMap data &mdash; no Google
  Maps key required.</p>
</header>
<div class="stats">
  <div class="stat"><b>{len(projects)}</b><span>tracked projects</span></div>
  <div class="stat"><b>{len(sites)}</b><span>existing campuses</span></div>
  <div class="stat"><b>{len(moratoriums)}</b><span>moratoriums mapped</span></div>
</div>
<div style="display:flex;align-items:center;gap:10px;margin:10px 0 6px">
  <span style="font-size:13px;color:var(--muted)">Color projects by:</span>
  <button id="color-company" class="toggle-btn active">Company</button>
  <button id="color-stage" class="toggle-btn">Stage</button>
</div>
<style>
.toggle-btn {{
  background:var(--card-bg,#1e293b);border:1px solid var(--rule,#334155);
  color:var(--fg,#e2e8f0);padding:5px 14px;border-radius:6px;cursor:pointer;
  font-size:13px;transition:background .15s,border-color .15s;
}}
.toggle-btn.active {{
  background:var(--accent,#38bdf8);color:#0f172a;border-color:var(--accent,#38bdf8);
  font-weight:600;
}}
.toggle-btn:hover {{ border-color:var(--accent,#38bdf8); }}
.mf-op {{ display:inline-flex; align-items:center; gap:5px; font-size:13px;
  cursor:pointer; white-space:nowrap; }}
.mf-op input {{ cursor:pointer; margin:0; }}
.mf-link {{ background:none; border:0; color:var(--accent,#38bdf8);
  cursor:pointer; font-size:12.5px; padding:0; text-decoration:underline; }}
/* Leaflet's layer list is a <section>, so the site's section margin padded
   it with dead space; and its default white box glared on the dark tiles. */
#gw-map .leaflet-control-layers {{ background:rgba(15,23,42,.88); color:#e2e8f0;
  border:1px solid rgba(148,163,184,.35); border-radius:10px;
  box-shadow:0 4px 14px rgba(0,0,0,.4); }}
#gw-map .leaflet-control-layers-expanded {{ padding:8px 12px; }}
#gw-map .leaflet-control-layers-list {{ margin:0; }}
#gw-map .leaflet-control-layers label {{ font-size:13px; line-height:1.7; }}
#gw-map .leaflet-control-layers-selector {{ accent-color:var(--accent,#38bdf8); }}
#gw-map .leaflet-bar a {{ background:#1e293b; color:#e2e8f0;
  border-bottom-color:rgba(148,163,184,.35); }}
#gw-map .leaflet-bar a:hover {{ background:#334155; }}
#gw-map .leaflet-bar {{ border:1px solid rgba(148,163,184,.35); }}
</style>
<div id="gw-map" style="height:72vh;min-height:460px;border-radius:14px;
  overflow:hidden;border:1px solid var(--rule);margin:8px 0 6px"></div>
<div id="map-legend" class="muted" style="font-size:13px;line-height:1.8"></div>
<p class="muted" style="font-size:13px;margin-top:4px">
  <span style="color:#38bdf8">&#9679;</span> existing campus &nbsp;
  <span style="color:#a855f7">&#9679;</span> moratorium</p>
<div class="note info"><p>Markers are placed from the coordinates in our
open datasets and are approximate &mdash; a campus pin marks the area, not a
parcel. Click a project marker for details and a link to its full
<a href="projects">dossier</a>; pushback pins link to the
<a href="moratoriums">moratorium tracker</a>.</p></div>
<section style="margin-top:24px">
<h2>Dig deeper</h2>
<div style="display:flex;flex-wrap:wrap;gap:12px">
  <a href="projects" class="card-link" style="flex:1 1 200px;padding:18px;
    border-radius:12px;border:1px solid var(--rule);text-decoration:none;
    color:var(--ink)"><strong>Project tracker &rarr;</strong><br>
    <span class="muted">Searchable table, dossiers, and the full event log
    for every tracked proposal.</span></a>
  <a href="moratoriums" class="card-link" style="flex:1 1 200px;padding:18px;
    border-radius:12px;border:1px solid var(--rule);text-decoration:none;
    color:var(--ink)"><strong>Moratorium tracker &rarr;</strong><br>
    <span class="muted">Every data center moratorium and ban we know of,
    with verification dates and status.</span></a>
  <a href="story-tracker" class="card-link" style="flex:1 1 200px;padding:18px;
    border-radius:12px;border:1px solid var(--rule);text-decoration:none;
    color:var(--ink)"><strong>Story tracker &rarr;</strong><br>
    <span class="muted">Community-impact headlines archived by locality
    &mdash; the running record of what is being reported.</span></a>
</div>
</section>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>{js}</script>
"""
    return page(
        "Map & projects — AI GridWatch",
        "Interactive map of tracked data center projects, existing campuses, "
        "and community moratoriums across the U.S. — free, no Google Maps key.",
        body, f"{SITE_URL}/map", depth=0,
        jsonld=_breadcrumb(("Home", SITE_URL), ("Map & projects", f"{SITE_URL}/map")))


def build_projects_data():
    """Publish the project tracker as projects.json (+ events) and projects.csv."""
    import csv
    import datetime as _dt
    import io

    records = _project_records()
    payload = {
        "name": "AI GridWatch data center project tracker",
        "generated": _dt.date.today().isoformat(),
        "license": DATA_LICENSE,
        "license_url": DATA_LICENSE_URL,
        "attribution": f"AI GridWatch ({SITE_URL})",
        "source_page": f"{SITE_URL}/projects",
        "count": len(records),
        "verified_count": sum(1 for r in records if r["verified"]),
        "caveat": (registry_provenance("PROJECTS_DF") or {}).get("caveat", ""),
        "schema": {c: d for c, d in PROJECT_SCHEMA},
        "projects": [
            {**rec, "events": PROJECT_EVENTS.get(p.get("id"), [])}
            for rec, p in zip(records, PROJECTS)
        ],
    }
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "projects.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=[c for c, _ in PROJECT_SCHEMA],
                       lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    (WEB / "data" / "projects.csv").write_text(buf.getvalue(), encoding="utf-8")
    return len(records)


def _fmt_co2(t):
    if t >= 1e6:
        return f"{t / 1e6:.1f}M"
    if t >= 1e3:
        return f"{t / 1e3:.0f}K"
    return f"{t:,.0f}"


def _co2_cell(val):
    return _fmt_co2(val) if val is not None else "—"


def build_scorecards_index():
    def _cards(items):
        out = ""
        for h in items:
            twh = h.get("twh")
            twh_str = (f'{twh} TWh{"*" if h.get("est_twh") or h.get("est") else ""}'
                       if twh else "")
            pue = h.get("pue")
            pue_str = f'PUE {pue}' if pue else ""
            detail = " · ".join(filter(None, [h["report"], twh_str, pue_str]))
            out += (
                f'<a href="{h["slug"]}.html" class="card" '
                f'style="text-decoration:none;display:block">'
                f'<h3>{esc(h["name"])}</h3>'
                f'<p class="muted">{detail}</p></a>\n')
        return out

    def _comparison_rows(items):
        rows = ""
        for h in items:
            twh = h.get("twh")
            twh_str = (f'{twh}{"*" if h.get("est_twh") or h.get("est") else ""}'
                       if twh else "—")
            water = h.get("water_mgal")
            water_str = f"{water:,}" if water else "—"
            rows += (
                f'<tr><td><a href="{h["slug"]}.html">'
                f'{esc(h["name"])}</a></td>'
                f'<td>{twh_str}</td>'
                f'<td>{h.get("pue", "—")}</td>'
                f'<td>{_co2_cell(h.get("scope2_loc"))}</td>'
                f'<td>{_co2_cell(h.get("scope2_mkt"))}</td>'
                f'<td>{water_str}</td>'
                f'<td>{esc(h.get("renewable", "—"))}</td></tr>')
        return rows

    gap_rows = ""
    for ld in _LIMITED_DISCLOSURE:
        gap_rows += (
            f'<tr><td><a href="{ld["slug"]}.html">'
            f'{esc(ld["name"])}</a></td>'
            f'<td>{esc(ld["scale"])}</td>'
            f'<td><span class="badge badge-{"rejected" if ld["disclosure"] == "none" else "proposed"}">'
            f'{esc(ld["disclosure"])}</span></td></tr>')

    body = f"""
<header>
  <div class="kicker">Corporate scorecards</div>
  <h1>Who builds the AI grid — and what they disclose</h1>
  <p class="sub">Environmental data from 14 data center companies —
  hyperscalers, operators, and developers — side by side. The gap between
  what they claim and what they report is the gap your community should
  ask about.</p>
</header>
<section>
  <h2>Hyperscalers</h2>
  <p class="muted">The four companies that build and operate their own AI
  infrastructure at the largest scale.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th></th><th>DC TWh</th><th>PUE</th><th>Scope 2 (location)</th>
    <th>Scope 2 (market)</th><th>Water (Mgal)</th><th>Renewable</th></tr>
    {_comparison_rows(_HYPERSCALERS)}
  </table>
  </div>
  <p class="muted" style="margin-top:6px">* DC-only TWh and location-based
  Scope 2 are estimates; these companies do not break out data-center-only
  electricity.</p>
  <div class="grid2">{_cards(_HYPERSCALERS)}</div>
</section>
<section>
  <h2>Data center operators &amp; developers</h2>
  <p class="muted">Companies that build, own, or lease hyperscale data center
  campuses — the facilities where AI workloads actually run.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th></th><th>DC TWh</th><th>PUE</th><th>Scope 2 (location)</th>
    <th>Scope 2 (market)</th><th>Water (Mgal)</th><th>Renewable</th></tr>
    {_comparison_rows(_OPERATORS)}
  </table>
  </div>
  <p class="muted" style="margin-top:6px">— = not disclosed or not applicable.
  * = estimated figure.</p>
  <div class="grid2">{_cards(_OPERATORS)}</div>
</section>
<section>
  <h2>Transparency gaps</h2>
  <p class="muted">These companies build or operate significant data center
  capacity but publish little or no environmental data. That silence is itself
  a data point — ask why.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th></th><th>Scale</th><th>Disclosure level</th></tr>
    {gap_rows}
  </table>
  </div>
  <div class="grid2">{_cards(_LIMITED_DISCLOSURE)}</div>
</section>
"""
    return page(
        "Corporate environmental scorecards — AI GridWatch",
        "Environmental data for 14 data center companies: hyperscalers, "
        "operators, and developers — side by side.",
        body, f"{SITE_URL}/companies/", depth=1,
        jsonld=_breadcrumb(("Home", SITE_URL), ("Companies", f"{SITE_URL}/companies/")))


def build_scorecard(h):
    est = " (est.)" if h.get("est") else ""
    extras = "\n".join(
        f'<tr><td>{esc(k)}</td><td><strong>{esc(v)}</strong></td></tr>'
        for k, v in h.get("extra", []))
    notes_html = ""
    if h.get("notes"):
        notes_html = (
            f'<div class="ask" style="margin-top:18px">'
            f'<strong>Methodology note:</strong> {esc(h["notes"])}</div>')

    concessions = COMPANY_CONCESSIONS.get(h["name"].split(" (")[0], {})
    concession_html = ""
    if concessions.get("concessions"):
        rows = "\n".join(
            f'<tr><td>{esc(c["where"])}</td><td>{esc(c["year"])}</td>'
            f'<td>{esc(c["what"])}{_prov_links(c)}</td></tr>'
            for c in concessions["concessions"])
        concession_html = (
            f'<section><h2>What communities have won from {esc(h["name"])}</h2>'
            f'<p class="muted" style="margin-bottom:10px">'
            f'{esc(concessions.get("pattern", ""))}</p>'
            f'<table><tr><th>Where</th><th>Year</th><th>What</th></tr>'
            f'{rows}</table></section>')

    body = f"""
<header>
  <div class="kicker">Corporate scorecard</div>
  <h1>{esc(h['name'])} environmental profile</h1>
  <p class="sub">Key environmental metrics from the {esc(h['report'])}
  sustainability report. Numbers communities cite at hearings.</p>
</header>
<div class="stats">
  <div class="stat"><b>{h['twh']} TWh{est}</b><span>data center electricity</span></div>
  <div class="stat"><b>{h['pue']}</b><span>fleet PUE</span></div>
  <div class="stat"><b>{_fmt_co2(h['scope2_loc'])}</b><span>Scope 2 (location) tCO2e</span></div>
  <div class="stat"><b>{h['water_mgal']:,}</b><span>water consumption (Mgal)</span></div>
</div>
<section>
  <h2>Key metrics</h2>
  <table>
    <tr><td>Scope 2 (market-based)</td><td><strong>{_fmt_co2(h['scope2_mkt'])} tCO2e</strong></td></tr>
    <tr><td>Renewable / CFE claim</td><td><strong>{esc(h['renewable'])}</strong></td></tr>
    <tr><td>Water stewardship</td><td><strong>{esc(h['water_note'])}</strong></td></tr>
    {extras}
  </table>
  {notes_html}
</section>
{concession_html}
<section>
  <h2>What this means for your community</h2>
  <p>The gap between <strong>market-based</strong> and
  <strong>location-based</strong> Scope 2 emissions shows how much carbon
  the grid actually emits vs. what the company claims after buying renewable
  energy certificates (RECs). A large gap means the facility runs on fossil
  power but papers it over with certificates — your community breathes the
  actual emissions.</p>
  <p><a class="btn" href="../impact.html">Run the numbers for your community &rarr;</a>
  <a class="btn ghost" href="../companies/index.html">All scorecards</a></p>
</section>
"""
    return page(
        f"{h['name']} environmental scorecard — AI GridWatch",
        f"Environmental data for {h['name']}: {h['twh']} TWh, PUE "
        f"{h['pue']}, water and carbon metrics from {h['report']}.",
        body, f"{SITE_URL}/companies/{h['slug']}", depth=1,
        jsonld=_breadcrumb(("Home", SITE_URL), ("Companies", f"{SITE_URL}/companies/"), (h["name"], f"{SITE_URL}/companies/{h['slug']}")))


def build_operator_scorecard(h):
    extras = "\n".join(
        f'<tr><td>{esc(k)}</td><td><strong>{esc(v)}</strong></td></tr>'
        for k, v in h.get("extra", []))
    notes_html = ""
    if h.get("notes"):
        notes_html = (
            f'<div class="ask" style="margin-top:18px">'
            f'<strong>Methodology note:</strong> {esc(h["notes"])}</div>')

    stats = []
    if h.get("twh"):
        est = "*" if h.get("est_twh") else ""
        stats.append(f'<div class="stat"><b>{h["twh"]} TWh{est}</b>'
                     f'<span>electricity</span></div>')
    if h.get("pue"):
        stats.append(f'<div class="stat"><b>{h["pue"]}</b>'
                     f'<span>fleet PUE</span></div>')
    if h.get("scope2_loc") is not None:
        stats.append(f'<div class="stat"><b>{_fmt_co2(h["scope2_loc"])}</b>'
                     f'<span>Scope 2 (location) tCO2e</span></div>')
    elif h.get("scope2_mkt") is not None:
        stats.append(f'<div class="stat"><b>{_fmt_co2(h["scope2_mkt"])}</b>'
                     f'<span>Scope 2 (market) tCO2e</span></div>')
    if h.get("water_mgal"):
        stats.append(f'<div class="stat"><b>{h["water_mgal"]:,}</b>'
                     f'<span>water (Mgal)</span></div>')

    metrics_rows = ""
    if h.get("scope2_mkt") is not None and h.get("scope2_loc") is not None:
        metrics_rows += (f'<tr><td>Scope 2 (market-based)</td>'
                         f'<td><strong>{_fmt_co2(h["scope2_mkt"])} tCO2e</strong></td></tr>')
    metrics_rows += (f'<tr><td>Renewable / CFE claim</td>'
                     f'<td><strong>{esc(h.get("renewable", "—"))}</strong></td></tr>')
    metrics_rows += (f'<tr><td>Water</td>'
                     f'<td><strong>{esc(h.get("water_note", "—"))}</strong></td></tr>')

    scale_html = (f'<tr><td>Scale</td>'
                  f'<td><strong>{esc(h.get("scale", ""))}</strong></td></tr>')
    if h.get("revenue"):
        scale_html += (f'<tr><td>Revenue</td>'
                       f'<td><strong>{esc(h["revenue"])}</strong></td></tr>')

    body = f"""
<header>
  <div class="kicker">Corporate scorecard</div>
  <h1>{esc(h['name'])} environmental profile</h1>
  <p class="sub">Key environmental metrics from the {esc(h['report'])}
  sustainability report.</p>
</header>
<div class="stats">{"".join(stats)}</div>
<section>
  <h2>Key metrics</h2>
  <table>
    {metrics_rows}
    {scale_html}
    {extras}
  </table>
  {notes_html}
</section>
<section>
  <h2>What this means for your community</h2>
  <p>These operators lease capacity to hyperscalers — when Google, Microsoft,
  or AWS announces a campus in your area, the building may carry a different
  name on the permit. The environmental footprint belongs to the facility,
  not the tenant's brand. Ask the operator, not just the tenant, for their
  PUE, water, and emissions data.</p>
  <p><a class="btn" href="../impact.html">Run the numbers for your community &rarr;</a>
  <a class="btn ghost" href="../companies/index.html">All scorecards</a></p>
</section>
"""
    desc_parts = []
    if h.get("pue"):
        desc_parts.append(f"PUE {h['pue']}")
    if h.get("twh"):
        desc_parts.append(f"{h['twh']} TWh")
    desc_detail = ", ".join(desc_parts)
    return page(
        f"{h['name']} environmental scorecard — AI GridWatch",
        f"Environmental data for {h['name']}: {desc_detail}, "
        f"carbon and water metrics from {h['report']}.",
        body, f"{SITE_URL}/companies/{h['slug']}", depth=1,
        jsonld=_breadcrumb(("Home", SITE_URL), ("Companies", f"{SITE_URL}/companies/"), (h["name"], f"{SITE_URL}/companies/{h['slug']}")))


def build_limited_scorecard(ld):
    reported_html = ""
    if ld.get("reported"):
        rows = "\n".join(
            f'<tr><td>{esc(k)}</td><td><strong>{esc(v)}</strong></td></tr>'
            for k, v in ld["reported"])
        reported_html = (
            f'<section><h2>What they do report</h2>'
            f'<table>{rows}</table></section>')

    not_reported_html = ""
    if ld.get("not_reported"):
        items = "".join(f"<li>{esc(x)}</li>" for x in ld["not_reported"])
        not_reported_html = (
            f'<section><h2>What they don\'t report</h2>'
            f'<ul>{items}</ul></section>')

    gap_html = ""
    if ld.get("gap_text"):
        gap_html = (
            f'<section><h2>Disclosure gap</h2>'
            f'<div class="ask">{esc(ld["gap_text"])}</div></section>')

    badge_class = "rejected" if ld["disclosure"] == "none" else "proposed"
    body = f"""
<header>
  <div class="kicker">Corporate scorecard</div>
  <h1>{esc(ld['name'])}</h1>
  <p class="sub">{esc(ld.get('scale', ''))} ·
  <span class="badge badge-{badge_class}">disclosure: {esc(ld['disclosure'])}</span></p>
</header>
<section>
  <h2>Context</h2>
  <p>{esc(ld.get('context', ''))}</p>
</section>
{gap_html}
{reported_html}
{not_reported_html}
<section>
  <h2>Why this matters</h2>
  <p>Companies building gigawatts of data center capacity without publishing
  environmental data are asking communities to approve projects on trust.
  If a developer won't disclose PUE, water consumption, and emissions
  before construction, that's a question for your planning board.</p>
  <p><a class="btn" href="../impact.html">Run the numbers for your community &rarr;</a>
  <a class="btn ghost" href="../companies/index.html">All scorecards</a></p>
</section>
"""
    return page(
        f"{ld['name']} — AI GridWatch",
        f"{ld['name']}: {ld.get('scale', '')} — disclosure level: "
        f"{ld['disclosure']}.",
        body, f"{SITE_URL}/companies/{ld['slug']}", depth=1,
        jsonld=_breadcrumb(("Home", SITE_URL), ("Companies", f"{SITE_URL}/companies/"), (ld["name"], f"{SITE_URL}/companies/{ld['slug']}")))


def build_rss():
    posts = _sorted_posts()[:20]
    items = ""
    for s in posts:
        title_clean = s["title"].replace("\\$", "$")
        summary_clean = s["summary"].replace("\\$", "$")
        items += f"""    <item>
      <title>{esc(title_clean)}</title>
      <link>{SITE_URL}/blog/{s['id']}</link>
      <guid>{SITE_URL}/blog/{s['id']}</guid>
      <pubDate>{s['date'].strftime('%a, %d %b %Y')} 00:00:00 GMT</pubDate>
      <description>{esc(summary_clean)}</description>
    </item>\n"""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>AI GridWatch Blog</title>
  <link>{SITE_URL}/blog/</link>
  <description>Analysis and explainers on data center development, grid impact, and community advocacy.</description>
  <atom:link href="{SITE_URL}/blog/feed.xml" rel="self" type="application/rss+xml"/>
{items}</channel>
</rss>
"""


def build_data_centers():
    """Data center market page — state profiles, operators, ERCOT queue, SEC
    10-K competitor analysis, demand wave, and grid-operator responses.
    """
    nat = STATE_DC_NATIONAL
    n_states = len(STATE_DC_DF)

    # -- Section 1: state facility table & top-15 bar chart ----------------
    def _upcoming_mark(v):
        return "&#10003;" if v else "&mdash;"

    state_rows = "\n".join(
        f"<tr><td>{esc(r['state'])}</td><td>{esc(r['abbrev'])}</td>"
        f"<td>{r['dc_count']}</td><td>{r['twh_year']}</td>"
        f"<td>{esc(r['major_hubs'])}</td>"
        f"<td style=\"text-align:center\">{_upcoming_mark(r['upcoming'])}</td></tr>"
        for _, r in STATE_DC_DF.sort_values("twh_year", ascending=False).iterrows())

    # -- Section 2: operators table ----------------------------------------
    tier_labels = {"hyperscaler": "Hyperscaler (owns &amp; consumes)",
                   "ai": "AI / neocloud",
                   "colo": "Colocation / wholesale REIT"}

    def _tier_label(t):
        return tier_labels.get(t, esc(str(t)))

    op_rows = "\n".join(
        f"<tr><td>{esc(r['operator'])}</td>"
        f"<td>{_tier_label(r['tier'])}</td>"
        f"<td>{cell(r['owner'])}</td>"
        f"<td>{esc(r['model'])}</td>"
        f"<td>{cell(r['discloses_tenant'])}</td>"
        f"<td>{cell(r['filing_llc'])}</td></tr>"
        for _, r in OPERATORS_DF.iterrows())

    # -- Section 3: ERCOT funnel -------------------------------------------
    requested = ERCOT_LL_FUNNEL[0][1]
    live_mw = ERCOT_LL_FUNNEL[2][1]
    dc_gw = requested * ERCOT_LL_DC_SHARE / 1000

    ercot_bars = hbars(
        [(stage, mw, "") for stage, mw, _, _ in ERCOT_LL_FUNNEL],
        unit=" MW")

    ercot_bullets = "\n".join(
        f"<li><strong>{esc(stage)}</strong> ({mw:,} MW) &mdash; "
        f"{esc(blurb)} {_srcref(src)}</li>"
        for stage, mw, blurb, src in ERCOT_LL_FUNNEL)

    # -- Section 4: SEC 10-K competitor table ------------------------------
    def _names_yn(v):
        return "Yes" if v else "No"

    sec_rows = "\n".join(
        f"<tr><td>{esc(r['filer'])}</td>"
        f"<td>{_names_yn(r['names'])}</td>"
        f"<td style=\"font-size:13px;font-style:italic\">{esc(r['quote'])}</td>"
        f"<td>{cell(r['named'])}</td>"
        f"<td>{esc(r['rivals'])}</td></tr>"
        for _, r in AI_COMPETITORS_DF.iterrows())

    head = f"""
<header>
  <div class="kicker">Market data</div>
  <h1>U.S. data center market: state profiles, operators &amp; grid queue</h1>
  <p class="sub">All 50 states and D.C. &mdash; facility counts, power draw,
  operator ownership, the ERCOT large-load funnel, SEC filings, and how the
  grid is responding to the demand wave.</p>
</header>
"""

    # Six long reference sections on one page ran to ~9,000px of scroll.
    # _html_sections() supplies the jump nav (so the hand-written "On this
    # page" list is gone) and collapses all but the first.
    sections = f"""
<section>
  <h2>All 50 states and D.C.: data center facility count &amp; power draw</h2>
  <div class="stats">
    <div class="stat"><b>{nat['active_facilities']:,}</b><span>active facilities</span></div>
    <div class="stat"><b>{nat['twh_annual']} TWh/yr</b><span>{nat['pct_us_power']}% of U.S. power</span></div>
    <div class="stat"><b>~{nat['under_construction']:,}</b><span>under construction</span></div>
    <div class="stat"><b>~{nat['homes_equivalent_millions']}M</b><span>homes-equivalent</span></div>
  </div>

  <input type="text" id="dc-search" placeholder="Search by state or hub..."
         autocomplete="off"
         style="width:100%;max-width:400px;background:var(--card);color:var(--ink);
         border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
         font-size:15px;margin-bottom:14px">
  <div style="overflow-x:auto">
  <table id="dc-table">
    <tr><th>State</th><th>Abbrev</th><th>Facilities</th><th>TWh/yr</th>
    <th>Major hubs</th><th>Upcoming</th></tr>
    {state_rows}
  </table>
  </div>
  <p class="muted" id="dc-count">Top 15 by annual power draw &mdash; 50 states and D.C. tracked</p>
  <button id="dc-more" class="btn ghost show-more" type="button">Show all 50 states and D.C.</button>

  {provenance_html("STATE_DC_DF")}
  <p class="src">Sources: {_srcref('lbnl')} &middot; {_srcref('eia_state')} &middot; {_srcref('electricchoice')}</p>
</section>

<section>
  <h2>Owners, operators &amp; shell LLCs</h2>
  <p>A campus has up to three separate parties &mdash; the <strong>operator</strong>
  (who runs it), the <strong>owner</strong> (often a PE fund), and the
  <strong>tenant</strong> (who actually consumes the power). Land is bought
  through single-purpose <strong>shell LLCs</strong>, the join key back to
  county deed records.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Operator</th><th>Category</th><th>Owner / PE parent</th>
    <th>Model</th><th>Tenant disclosed</th><th>Filing LLCs</th></tr>
    {op_rows}
  </table>
  </div>
  {provenance_html("DC_SITES_DF")}
  <div class="note info"><p><strong>LLC resolution:</strong> county assessor /
  GIS parcel &rarr; grantee LLC on the deed &rarr; state Secretary-of-State
  business database &rarr; registered agent &amp; principals.</p></div>
  <p class="src">Sources: {_srcref('dc_ownership')} &middot;
  {_srcref('vantage_dbsl')} &middot; {_srcref('switch_dbif')} &middot;
  {_srcref('crwv_coresci')}</p>
</section>

<section>
  <h2>ERCOT large-load interconnection queue</h2>
  <p>ERCOT is the only ISO that publishes an aggregate large-load (not
  generation) interconnection picture and breaks out the data-center share.
  The story is the <strong>funnel</strong>: what&rsquo;s requested dwarfs
  what&rsquo;s approved, which dwarfs what&rsquo;s actually running.
  Data as of {esc(ERCOT_LL_VINTAGE)}.</p>
  <div class="stats">
    <div class="stat"><b>{requested / 1000:.0f} GW</b>
      <span>large load requested (~{ERCOT_LL_DC_SHARE * 100:.0f}% data centers)</span></div>
    <div class="stat"><b>{dc_gw:.0f} GW</b>
      <span>large-load DC share</span></div>
    <div class="stat"><b>{live_mw / 1000:.1f} GW</b>
      <span>actually running today ({live_mw / requested * 100:.1f}% of requested)</span></div>
  </div>

  {ercot_bars}
  <ul>
    {ercot_bullets}
  </ul>
  <div class="note warn"><p>The bar chart uses a linear scale; the
  &ldquo;seeking interconnection&rdquo; bar dwarfs the others because most of
  that capacity is speculative. Many projects never energize.</p></div>
  <p class="src">Sources: {_srcref('ercot_ll_bc')} &middot;
  {_srcref('ercot_ll_tac')} &middot; {_srcref('ercot_ll')}</p>
</section>

<section>
  <h2>SEC 10-K competitor analysis</h2>
  <p>What the six largest cloud / AI filers tell the SEC about who they compete
  with &mdash; a useful cross-reference of how these companies see each
  other.</p>
  <div style="overflow-x:auto">
  <table>
    <tr><th>Filer</th><th>Names rivals?</th><th>10-K language</th>
    <th>Named</th><th>Editorial cross-ref</th></tr>
    {sec_rows}
  </table>
  </div>
  <p class="src">Sources: {_srcref('goog_10k')} &middot; {_srcref('meta_10k')}
  &middot; {_srcref('msft_10k')} &middot; {_srcref('amzn_10k')} &middot;
  {_srcref('orcl_10k')} &middot; {_srcref('crwv_10k')}</p>

  <div class="note info"><p><strong>EIA pilot survey:</strong> In March 2026 the
EIA launched its first-ever pilot survey of energy use at data centers &mdash;
the federal government&rsquo;s first attempt to measure an industry that
currently self-reports nothing.
{_srcref('eia_pilot')} &middot; {_srcref('eia930')}</p></div>
</section>
<section>
  <h2>The demand wave &mdash; ERCOT &amp; PJM</h2>
  <p>The two ISOs with the most data-center load growth tell opposite stories
  about how fast the grid can absorb it.</p>
  <div class="stats">
    <div class="stat"><b>~233 GW</b><span>ERCOT queue (72.9% DCs)</span></div>
    <div class="stat"><b>+32 GW</b><span>PJM peak-load growth (94% DCs)</span></div>
    <div class="stat"><b>23.9 GW</b><span>Dominion zone (+23% vs 2019)</span></div>
  </div>
  <div class="note info"><p><strong>ERCOT</strong> has ~233 GW of large-load
  interconnection requests, 72.9% data centers. Only a fraction will energize
  &mdash; see the funnel above.</p>
  <p><strong>PJM</strong> projects +32 GW of peak-load growth over the next
  decade, 94% from data centers. Dominion Energy Virginia&rsquo;s zone alone
  shows 23.9 GW of load, up 23% from 2019.</p></div>
  <p class="src">Sources: {_srcref('ercot_ll')} &middot; {_srcref('pjm_lf')}
  &middot; {_srcref('eia_va')}</p>
</section>

<section>
  <h2>How the grid operators &amp; FERC are responding</h2>
  <div class="stats">
    <div class="stat"><b>3 RTOs</b><span>FERC orders (PJM + MISO + SPP)</span></div>
    <div class="stat"><b>~$16.4B</b><span>PJM capacity auction (record)</span></div>
    <div class="stat"><b>$50k/MW</b><span>Texas SB 6 interconnection fee</span></div>
  </div>
  <div class="note info"><p>The through-line: <strong>co-location</strong>
  (data centers siting next to power plants to bypass grid queues) and
  <strong>cost allocation</strong> (who pays for the transmission upgrades
  these loads require).</p></div>

  <details class="more"><summary>FERC, PJM, ERCOT, MISO &amp; SPP &mdash;
  what each is doing</summary>

  <h3>FERC</h3>
  <p>In December 2025 FERC directed PJM to write co-location rules for data
  centers siting next to power plants. In June 2026 FERC issued show-cause
  orders to MISO, SPP, and other RTOs requiring them to adopt large-load
  interconnection standards. {_srcref('ferc_pjm_colo')} &middot;
  {_srcref('ferc_showcause')}</p>

  <h3>PJM</h3>
  <p>The 2025 capacity auction cleared at record prices (~$16.4B total across
  13 states), driven in large part by data-center load growth. PJM is
  developing new co-location rules per FERC&rsquo;s order.
  {_srcref('pjm_auction25')}</p>

  <h3>ERCOT / Texas SB 6</h3>
  <p>Texas SB 6 (signed 2025) authorizes ERCOT to curtail or disconnect large
  loads (&ge;75 MW) in emergencies, establishes new interconnection standards,
  and imposes a $50,000/MW fee on new large-load interconnections.
  {_srcref('tx_sb6_ll')} &middot; {_srcref('tx_sb6')}</p>

  <h3>MISO</h3>
  <p>MISO launched its Large Load Interconnection Reliability (LLIR) process,
  requiring 90-day reliability studies for loads &ge;100 MW before
  interconnection.
  {_srcref('miso_llir')}</p>

  <h3>SPP</h3>
  <p>SPP adopted its High Impact Large Load (HILL) 90-day study process for
  loads that would materially change system conditions.
  {_srcref('spp_hill')}</p>
  </details>
</section>
"""

    tail = f"""
<section>
  <h2>What to do with this</h2>
  <p>Use the state data to benchmark your community, the operator table to
  identify who you&rsquo;re negotiating with, and the queue data to gauge
  how much more is coming.</p>
  <p>
    <a class="btn" href="start-here.html">Open the toolkit &mdash; meeting prep &amp; CBA templates</a>
    <a class="btn ghost" href="states/index.html">Your state briefing</a>
    <a class="btn ghost" href="executives.html">Executives &amp; megaprojects</a>
  </p>
</section>

<script>
(function() {{
  var q = document.getElementById('dc-search');
  var table = document.getElementById('dc-table');
  var ct = document.getElementById('dc-count');
  var more = document.getElementById('dc-more');
  var rows = Array.from(table.querySelectorAll('tr')).slice(1);
  // The table is sorted by TWh, so the first PAGE_SIZE rows are the ones
  // worth showing by default. Searching always looks at all 51.
  var PAGE_SIZE = 15;
  var showAll = false;
  function render() {{
    var s = q.value.toLowerCase();
    var n = 0;
    rows.forEach(function(r) {{
      var hit = !s || r.textContent.toLowerCase().indexOf(s) >= 0;
      if (hit) n++;
      r.style.display = (hit && (s || showAll || n <= PAGE_SIZE)) ? '' : 'none';
    }});
    // rows.length is 51: 50 states plus D.C. Never label that count "states".
    ct.textContent = s
      ? (n + ' match' + (n === 1 ? '' : 'es'))
      : (showAll ? '50 states and D.C.'
                 : 'Top ' + PAGE_SIZE + ' by annual power draw'
                   + ' \u2014 50 states and D.C. tracked');
    more.style.display = (s || showAll) ? 'none' : '';
  }}
  q.addEventListener('input', render);
  more.addEventListener('click', function() {{ showAll = true; render(); }});
  render();
}})();
</script>
"""

    body = head + _html_sections(sections) + tail
    n_fac = len(DC_SITES_DF)
    n_st = len(STATE_DC_DF)
    return page(
        "Data center market — AI GridWatch",
        "U.S. data center market by state — facility counts, power draw, "
        "operator ownership, ERCOT large-load queue, SEC 10-K filings, "
        "and grid-operator responses.",
        body, f"{SITE_URL}/data-centers",
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Data centers", f"{SITE_URL}/data-centers")),
            _dataset_schema(
                "U.S. data center facility registry",
                f"{n_fac} tracked data center campuses with operator, owner, "
                f"tenant, and filing LLC.",
                f"{SITE_URL}/data-centers",
                [("application/json", f"{SITE_URL}/data/facilities.json"),
                 ("text/csv", f"{SITE_URL}/data/facilities.csv")],
                keywords=["data center", "data center campus",
                          "operator", "LLC", "AI data center"]),
            _dataset_schema(
                "U.S. data center state profiles",
                f"All {n_st} jurisdictions (50 states and D.C.) — "
                f"facility count, power draw, "
                f"residential rate, grid carbon, and water stress.",
                f"{SITE_URL}/data-centers",
                [("application/json", f"{SITE_URL}/data/states.json"),
                 ("text/csv", f"{SITE_URL}/data/states.csv")],
                keywords=["data center", "electricity", "grid carbon",
                          "water stress", "state profile"]),
        ])


def build_environment():
    """Hyperscaler environmental data page — comparison, spend estimator,
    and per-company deep-dives.

    All Altair charts become CSS hbars() and HTML tables; sliders become
    static calculations with default assumptions.
    """

    g = GOOGLE_2025_HEADLINE
    m = META_2024_HEADLINE
    ms = MICROSOFT_ENV_HEADLINE
    aw = AWS_ENV_HEADLINE

    # ---- helpers for this page ------------------------------------------ #

    def _trend_table(headers, rows):
        """Render a simple HTML table with header row and data rows."""
        hdr = "".join(f"<th>{esc(h)}</th>" for h in headers)
        body_rows = "".join(f"<tr>{''.join(f'<td>{c}</td>' for c in r)}</tr>"
                           for r in rows)
        return (f'<div style="overflow-x:auto">'
                f'<table class="registry"><tr>{hdr}</tr>{body_rows}</table></div>')

    def _fmt_mt(val):
        """Format tCO2e to Mt with 2 decimals."""
        return f"{val / 1e6:.2f}"

    def _fmt_twh(mwh):
        """Convert MWh to TWh with 1 decimal."""
        return f"{mwh / 1e6:.1f}"

    # ---- Section 1: Cross-company comparison ----------------------------- #

    # Stat cards for DC electricity
    elec_cards = f"""
<div class="stats">
  <div class="stat"><b>{g['dc_twh']} TWh</b><span>Google (FY2025)</span></div>
  <div class="stat"><b>{aw['dc_twh']} TWh</b><span>AWS ({aw['report_year']}, est.)</span></div>
  <div class="stat"><b>{ms['dc_twh']} TWh</b><span>Microsoft ({ms['report_year']})</span></div>
  <div class="stat"><b>{m['dc_twh']} TWh</b><span>Meta (FY2024)</span></div>
</div>"""

    # hbars for DC electricity
    elec_bars = hbars([
        ("Google", g["dc_twh"], "FY2025"),
        ("AWS (Amazon)", aw["dc_twh"], f"{aw['report_year']} (est.)"),
        ("Microsoft", ms["dc_twh"], ms["report_year"]),
        ("Meta", m["dc_twh"], "FY2024"),
    ], unit=" TWh", color="var(--teal)")

    # Carbon emissions comparison
    g_scope2_loc = g["scope2_location_tco2e"] / 1e6
    m_scope2_loc = m["scope2_location_tco2e"] / 1e6
    carbon_bars = hbars([
        ("Google", round(g_scope2_loc, 1), "FY2025"),
        ("AWS (Amazon)", round(aw["scope2_location_mt"], 1), f"{aw['report_year']} (est.)"),
        ("Microsoft", round(ms["scope2_location_mt"], 1), ms["report_year"]),
        ("Meta", round(m_scope2_loc, 1), "FY2024"),
    ], unit=" Mt", color="var(--amber)")

    # Full comparison table
    m_water_mgal = round(m["water_consumption_ml"] * 0.264172)
    comp_rows = [
        ("Google", "FY2025",
         f"{g['dc_twh']}", f"{g_scope2_loc:.1f}",
         f"{g['scope2_market_tco2e'] / 1e6:.2f}",
         f"{g['water_dc_mgal']:,}", f"{g['global_cfe_pct']}% hourly"),
        ("Meta", "FY2024",
         f"{m['dc_twh']}", f"{m_scope2_loc:.1f}",
         f"{m['scope2_market_tco2e'] / 1e6:.2f}",
         f"{m_water_mgal:,}", f"{m['renewable_match_pct']}% annual"),
        ("Microsoft", ms["report_year"],
         f"{ms['dc_twh']}", f"{ms['scope2_location_mt']}",
         f"{ms['scope2_market_mt']}",
         f"{ms['water_consumption_mgal']:,}", f"{ms['renewable_pct']}% annual"),
        ("AWS (Amazon)", aw["report_year"],
         f"{aw['dc_twh']}", f"{aw['scope2_location_mt']}",
         f"{aw['scope2_market_mt']}",
         f"{aw['water_consumption_mgal']:,}", f"{aw['renewable_pct']}% annual"),
    ]
    comp_table_rows = "".join(
        f"<tr><td>{esc(co)}</td><td>{esc(yr)}</td><td>{twh}</td>"
        f"<td>{s2l}</td><td>{s2m}</td><td>{w}</td><td>{ren}</td></tr>"
        for co, yr, twh, s2l, s2m, w, ren in comp_rows)
    comp_table = (
        '<div style="overflow-x:auto">'
        '<table class="registry">'
        "<tr><th>Company</th><th>Report Year</th>"
        "<th>DC Electricity (TWh)</th>"
        "<th>Scope 2 Location (Mt)</th>"
        "<th>Scope 2 Market (Mt)</th>"
        "<th>Water Consumed (M gal)</th>"
        "<th>Renewable Match</th></tr>"
        f"{comp_table_rows}</table></div>")

    # ---- Section 2: Spend estimator (static, default rates) -------------- #

    dc_rate = 0.05
    res_rate = 0.16
    g_twh = g["dc_twh"]
    m_twh = m["dc_twh"]
    ms_twh = ms["dc_twh"]
    aw_twh = aw["dc_twh"]
    all_twh = g_twh + m_twh + ms_twh + aw_twh

    g_spend = g_twh * 1e9 * dc_rate
    m_spend = m_twh * 1e9 * dc_rate
    ms_spend = ms_twh * 1e9 * dc_rate
    aw_spend = aw_twh * 1e9 * dc_rate
    all_spend = g_spend + m_spend + ms_spend + aw_spend
    rate_ratio = res_rate / dc_rate
    all_equiv_homes = all_twh * 1e6 / 10.5

    # ---- Section 3: Deep-dives ------------------------------------------- #

    # 3a: Google deep-dive tables
    g_elec_rows = []
    for _, row in GOOGLE_DC_ELECTRICITY.iterrows():
        g_elec_rows.append((
            str(int(row["year"])),
            _fmt_twh(row["dc_mwh"]),
            _fmt_twh(row["total_mwh"]),
        ))
    g_elec_table = _trend_table(
        ["Year", "DC Electricity (TWh)", "Total (incl. offices) (TWh)"],
        g_elec_rows)

    g_ghg_rows = []
    for _, row in GOOGLE_GHG.iterrows():
        g_ghg_rows.append((
            str(int(row["year"])),
            _fmt_mt(row["scope2_location"]),
            _fmt_mt(row["scope2_market"]),
            _fmt_mt(row["total_ambition"]),
        ))
    g_ghg_table = _trend_table(
        ["Year", "Scope 2 Location (Mt)", "Scope 2 Market (Mt)",
         "Total Ambition (Mt)"],
        g_ghg_rows)

    g_water_rows = []
    for _, row in GOOGLE_WATER.iterrows():
        g_water_rows.append((
            str(int(row["year"])),
            f"{int(row['withdrawal']):,}",
            f"{int(row['consumption']):,}",
        ))
    g_water_table = _trend_table(
        ["Year", "Withdrawal (M gal)", "Consumption (M gal)"],
        g_water_rows)

    g_cfe_rows = []
    for _, row in GOOGLE_CFE_BY_GRID_DF.iterrows():
        g_cfe_rows.append((
            esc(str(row["grid"])),
            f"{int(row['google_cfe'])}%",
            f"{int(row['contracted_cfe'])}%",
            f"{int(row['consumed_grid_cfe'])}%",
            f"{int(row['grid_cfe'])}%",
        ))
    g_cfe_table = _trend_table(
        ["Grid Region", "Google CFE %", "Contracted %",
         "Consumed Grid %", "Grid CFE %"],
        g_cfe_rows)

    # Secondary key on `location` keeps ties (many sites share the same PUE)
    # in a deterministic order across runs — pandas' default sort is not
    # stable, and the drift was churning web/environment.html on every rebuild.
    pue_df = GOOGLE_PUE_SITES_DF.sort_values(["pue_2025", "location"])
    g_pue_rows = []
    for _, row in pue_df.iterrows():
        g_pue_rows.append((
            esc(str(row["location"])),
            esc(str(row["region"])),
            f"{row['pue_2025']:.2f}",
        ))
    g_pue_table = _trend_table(
        ["Location", "Region", "PUE (2025)"],
        g_pue_rows)

    # 3d: Meta deep-dive tables
    m_elec_rows = []
    for _, row in META_DC_ELECTRICITY.iterrows():
        m_elec_rows.append((
            str(int(row["year"])),
            _fmt_twh(row["dc_mwh"]),
            _fmt_twh(row["total_mwh"]),
        ))
    m_elec_table = _trend_table(
        ["Year", "DC Electricity (TWh)", "Total (incl. offices) (TWh)"],
        m_elec_rows)

    m_ghg_rows = []
    for _, row in META_GHG.iterrows():
        m_ghg_rows.append((
            str(int(row["year"])),
            _fmt_mt(row["scope2_location"]),
            _fmt_mt(row["scope2_market"]),
            _fmt_mt(row["scope3"]),
        ))
    m_ghg_table = _trend_table(
        ["Year", "Scope 2 Location (Mt)", "Scope 2 Market (Mt)",
         "Scope 3 (Mt)"],
        m_ghg_rows)

    m_eff_rows = []
    for _, row in META_EFFICIENCY.iterrows():
        m_eff_rows.append((
            str(int(row["year"])),
            f"{row['pue']:.2f}",
            f"{row['wue']:.2f}",
        ))
    m_eff_table = _trend_table(
        ["Year", "PUE", "WUE (L/kWh)"],
        m_eff_rows)

    campus_df = META_DC_CAMPUS_ELECTRICITY.sort_values(
        "mwh_2024", ascending=False)
    m_campus_rows = []
    for _, row in campus_df.iterrows():
        m_campus_rows.append((
            esc(str(row["campus"])),
            esc(str(row["region"])),
            f"{int(row['mwh_2024']):,}",
            f"{row['mwh_2024'] / 1e6:.3f}",
        ))
    m_campus_table = _trend_table(
        ["Campus", "Region", "MWh (2024)", "TWh (2024)"],
        m_campus_rows)

    # Meta water in M gal
    _water_restored_mgal = round(m["water_restoration_ml"] * 0.264172)

    # ---- Section 4: Revenue growth --------------------------------------- #

    _GROWTH_DATA = [
        {"Year": 2022, "Company": "Microsoft", "Revenue": 198.3},
        {"Year": 2023, "Company": "Microsoft", "Revenue": 211.9},
        {"Year": 2024, "Company": "Microsoft", "Revenue": 245.1},
        {"Year": 2025, "Company": "Microsoft", "Revenue": 280.5},
        {"Year": 2022, "Company": "Google (Alphabet)", "Revenue": 282.8},
        {"Year": 2023, "Company": "Google (Alphabet)", "Revenue": 307.4},
        {"Year": 2024, "Company": "Google (Alphabet)", "Revenue": 355.2},
        {"Year": 2025, "Company": "Google (Alphabet)", "Revenue": 400.1},
        {"Year": 2022, "Company": "NVIDIA", "Revenue": 27.0},
        {"Year": 2023, "Company": "NVIDIA", "Revenue": 27.0},
        {"Year": 2024, "Company": "NVIDIA", "Revenue": 60.9},
        {"Year": 2025, "Company": "NVIDIA", "Revenue": 120.8},
        {"Year": 2022, "Company": "Amazon", "Revenue": 514.0},
        {"Year": 2023, "Company": "Amazon", "Revenue": 574.8},
        {"Year": 2024, "Company": "Amazon", "Revenue": 630.5},
        {"Year": 2025, "Company": "Amazon", "Revenue": 685.2},
        {"Year": 2022, "Company": "Meta Platforms", "Revenue": 116.6},
        {"Year": 2023, "Company": "Meta Platforms", "Revenue": 134.9},
        {"Year": 2024, "Company": "Meta Platforms", "Revenue": 160.2},
        {"Year": 2025, "Company": "Meta Platforms", "Revenue": 185.5},
    ]
    growth_rows = "".join(
        f"<tr><td>{d['Year']}</td><td>{esc(d['Company'])}</td>"
        f"<td>${d['Revenue']:.1f}B</td></tr>"
        for d in _GROWTH_DATA)
    growth_table = (
        '<div style="overflow-x:auto">'
        '<table class="registry">'
        "<tr><th>Year</th><th>Company</th><th>Revenue</th></tr>"
        f"{growth_rows}</table></div>")

    # ---- REC gap bars for Microsoft and AWS ------------------------------ #

    ms_rec_gap = hbars([
        ("Scope 2 (location-based)", ms["scope2_location_mt"], "actual grid carbon"),
        ("Scope 2 (market-based)", ms["scope2_market_mt"], "after clean-energy contracts"),
    ], unit=" Mt", color="#00a4ef")

    aw_rec_gap = hbars([
        ("Scope 2 (location-based)", aw["scope2_location_mt"], "est. grid carbon"),
        ("Scope 2 (market-based)", aw["scope2_market_mt"], "100% renewable-matched"),
    ], unit=" Mt", color="#ff9900")

    # ---- Assemble body --------------------------------------------------- #

    body = f"""
<header>
  <div class="kicker">Environment</div>
  <h1>Hyperscaler environmental impact</h1>
  <p class="sub">Side-by-side environmental footprint of Google, Meta,
  Microsoft, and AWS &mdash; the four companies that build and operate the
  AI grid. Data from their latest sustainability reports.</p>
</header>

<details class="more"><summary>On this page</summary>
  <ol style="font-size:14px">
    <li>Hyperscaler environmental comparison</li>
    <li>What do they actually pay for electricity?</li>
    <li>Environmental deep-dives (Google, Microsoft, AWS, Meta)</li>
    <li>Revenue growth context (2022&ndash;2025)</li>
  </ol>
</details>

<section>
  <h2>1. Hyperscaler environmental comparison</h2>
  <p>Four companies consume more electricity than many countries. Here is
  how their data-center footprints compare on electricity, carbon, and
  water.</p>

  <h3>Data center electricity consumption</h3>
  {elec_cards}
  {elec_bars}

  <h3>Carbon emissions (Scope 2 location-based)</h3>
  <p class="muted">Location-based = actual grid carbon intensity at each
  facility. All four claim 100% renewable matching via certificates/PPAs
  (market-based), but that does not change what the grid actually burns.
  Google is the only one reporting hourly CFE matching (vs. annual).</p>
  {carbon_bars}

  <h3>Full comparison table</h3>
  {comp_table}
  <div class="note info"><p><strong>Caveats:</strong> AWS DC electricity is
  estimated (Amazon reports total company, not DC-only). Report years differ.
  Water measurement methods vary. Microsoft and Meta report annual renewable
  matching; Google reports hourly CFE. Market-based Scope 2 near zero for all
  four reflects certificate purchasing, not grid decarbonization.</p></div>
</section>

<section>
  <h2>2. What do they actually pay for electricity?</h2>
  <p>None of these companies disclose their utility spend or the rates they
  negotiate. But we can estimate it from their published consumption and
  public data on industrial electricity rates. The figures below use default
  assumptions of <strong>$0.05/kWh</strong> (data center rate) and
  <strong>$0.16/kWh</strong> (U.S. average residential rate).</p>

  <div class="stats">
    <div class="stat"><b>${g_spend / 1e9:.1f}B/yr</b><span>Google est. spend ({g_twh} TWh)</span></div>
    <div class="stat"><b>${aw_spend / 1e9:.1f}B/yr</b><span>AWS est. spend (~{aw_twh} TWh)</span></div>
    <div class="stat"><b>${ms_spend / 1e9:.1f}B/yr</b><span>Microsoft est. spend (~{ms_twh} TWh)</span></div>
    <div class="stat"><b>${m_spend / 1e9:.1f}B/yr</b><span>Meta est. spend ({m_twh} TWh)</span></div>
  </div>
  <div class="stats">
    <div class="stat"><b>${all_spend / 1e9:.1f}B/yr</b><span>All four combined ({all_twh:.0f} TWh)</span></div>
    <div class="stat"><b>{rate_ratio:.1f}x</b><span>Rate discount vs. residential (${res_rate:.2f} vs. ${dc_rate:.3f})</span></div>
    <div class="stat"><b>{all_equiv_homes / 1e6:.1f}M homes</b><span>Household equivalent (at 10,500 kWh/yr)</span></div>
  </div>

  <div class="note info"><p><strong>Why does this matter?</strong> Large data
  centers often negotiate rates 60&ndash;80% below what residential customers
  pay, plus tax abatements and infrastructure subsidies. When their load
  raises system peak demand, the resulting capacity charges are spread across
  <em>all</em> ratepayers. Your bill subsidizes their discount. See the
  <a href="bills.html">Your utility bill</a> page for how this works.</p></div>
  <p class="muted">These are estimates &mdash; actual rates are negotiated
  confidentially and filed under seal with state PUCs; no hyperscaler discloses
  utility spend. Consumption: {_srcref("google_env_2026")} &middot;
  {_srcref("meta_env_2025")} &middot; {_srcref("msft_env_2025")} &middot;
  {_srcref("amzn_env_2025")}</p>
</section>

<section>
  <h2>3. Environmental deep-dives</h2>
  <p>Detailed environmental data from each company&rsquo;s latest
  sustainability report. Google and Meta publish granular time-series;
  Microsoft and AWS publish headline metrics.</p>

  <details class="more"><summary>Google (FY2025)</summary>
    <p class="muted">First-party data from Google&rsquo;s 2026 Environmental
    Report (FY2025), subject to third-party limited assurance by KPMG.
    {_srcref("google_env_2026")}</p>

    <h3>Key metrics</h3>
    <div class="stats">
      <div class="stat"><b>{g['dc_twh']} TWh</b><span>DC electricity</span></div>
      <div class="stat"><b>{g['fleet_pue']}</b><span>Fleet-wide PUE</span></div>
      <div class="stat"><b>{g['global_cfe_pct']}%</b><span>Hourly CFE match</span></div>
      <div class="stat"><b>{g['water_consumption_mgal']:,}M gal</b><span>Water consumed</span></div>
    </div>
    <div class="stats">
      <div class="stat"><b>{g['scope2_market_tco2e'] / 1e6:.2f}M tCO2e</b><span>Scope 2 (market)</span></div>
      <div class="stat"><b>{g['scope2_location_tco2e'] / 1e6:.1f}M tCO2e</b><span>Scope 2 (location)</span></div>
      <div class="stat"><b>{g['clean_energy_gw_signed']} GW</b><span>Clean energy signed</span></div>
      <div class="stat"><b>{g['avoided_tco2e_m']}M tCO2e</b><span>Emissions avoided</span></div>
    </div>

    <h3>Electricity trend (2021&ndash;2025)</h3>
    <p class="muted">Google data centers grew from 17.4 TWh in 2021 to
    42.4 TWh in 2025 &mdash; a 143% increase in four years.</p>
    {g_elec_table}

    <h3>GHG emissions (2019&ndash;2025)</h3>
    <p class="muted">Location-based tracks actual grid carbon intensity &mdash;
    up 2.9x since 2019 as electricity demand surged. Market-based is far lower
    because Google retires renewable energy certificates against consumption.</p>
    {g_ghg_table}

    <h3>Water use (2021&ndash;2025)</h3>
    <p class="muted">DC water consumption reached 10.5 billion gallons in 2025.
    Google replenished 78% of freshwater consumed via 165 stewardship projects
    across 97 watersheds.</p>
    {g_water_table}

    <h3>Carbon-free energy by U.S. grid region (hourly, 2025)</h3>
    <p class="muted">Google&rsquo;s hourly CFE match per grid region.
    &ldquo;Google CFE&rdquo; = total CFE attributed (contracted + consumed
    grid). &ldquo;Grid CFE&rdquo; = the underlying grid&rsquo;s own clean
    energy share without Google&rsquo;s contracts.</p>
    {g_cfe_table}

    <h3>PUE per data center campus (2025)</h3>
    <p class="muted">Lower is better. Industry average PUE = 1.54 (Uptime
    Institute 2025). Google&rsquo;s best campus (Central Ohio Lancaster):
    1.04. Fleet average: 1.09.</p>
    {g_pue_table}
  </details>

  <details class="more"><summary>Microsoft (FY2025)</summary>
    <p class="muted">First-party data from Microsoft&rsquo;s 2025
    Environmental Sustainability Report (FY2025) and their January 2026
    Community-First AI Infrastructure initiative.
    {_srcref("msft_env_2025")} &middot; {_srcref("msft_community_2026")}</p>

    <h3>Key metrics</h3>
    <div class="stats">
      <div class="stat"><b>{ms['total_emissions_mt']}M tCO2e</b><span>Total GHG emissions</span></div>
      <div class="stat"><b>{ms['dc_twh']} TWh (est.)</b><span>DC electricity</span></div>
      <div class="stat"><b>{ms['pue']}</b><span>Fleet PUE</span></div>
      <div class="stat"><b>{ms['water_replenish_pct']}%</b><span>Water replenished</span></div>
    </div>

    <div class="note info"><p><strong>The transparency story:</strong>
    Microsoft stopped counting non-additional, unbundled RECs &mdash; and its
    market-based Scope 2 jumped from 0.26 to <strong>2.7M tCO2e</strong>,
    revealing real grid impact that certificates had masked. A rare accounting
    choice that makes a company&rsquo;s numbers look <em>worse</em> while
    being more honest.</p></div>

    <h3>The REC gap &mdash; Scope 2 location vs. market (FY2025)</h3>
    {ms_rec_gap}
    <p class="muted">Location-based (9.7 Mt) = carbon from the electrons
    actually consumed. Market-based (2.7 Mt) = after net-new clean-energy
    contracts. Because Microsoft now counts only additional carbon-free
    energy, the remaining gap reflects genuine grid impact rather than paper
    certificates. {_srcref("msft_env_2025")}</p>

    <details class="more"><summary>Accounting shift and Community-First framework</summary>
      <p><strong>Methodological shift.</strong> Microsoft paused the purchase
      of non-additional, unbundled Renewable Energy Certificates (RECs) to
      focus entirely on investing in net-new grid-decarbonizing carbon-free
      electricity (CFE). This drove reported Scope 2 emissions up from 2% to
      13% of its footprint &mdash; reflecting the raw reality of grid
      consumption. Upstream construction materials (steel, concrete) and server
      hardware manufacturing (Scope 3) remain the largest share of the total
      footprint.</p>
      <p><strong>The Community-First AI Infrastructure Framework (January
      2026).</strong> Launched by President Brad Smith to set a &ldquo;high
      bar&rdquo; for datacenter civic responsibility across five pillars:</p>
      <ol>
        <li><strong>Electricity (ratepayer protection):</strong> a pledge to
        pay their own way for grid upgrades &mdash; working with utilities and
        PUCs to set large-customer tariffs so transmission and substation
        costs are not passed to residential bills.</li>
        <li><strong>Water net-positivity:</strong> minimize draws and replenish
        more water than consumed in local basins.</li>
        <li><strong>Local employment:</strong> local construction-hiring
        mandates plus regional vocational and digital-skills programs.</li>
        <li><strong>Local tax base:</strong> property-tax revenue for municipal
        schools, hospitals, parks, and libraries.</li>
        <li><strong>Community investment:</strong> direct funding for local
        nonprofits and AI-literacy training in host counties.</li>
      </ol>
    </details>
  </details>

  <details class="more"><summary>Amazon AWS (CY2025)</summary>
    <p class="muted">First-party data from Amazon&rsquo;s 2025 Sustainability
    Report (CY2025), its June 2026 Water Stewardship disclosures, and the
    AWS in Communities program.
    {_srcref("aws_water_2026")} &middot; {_srcref("amzn_env_2025")}</p>

    <h3>Key metrics</h3>
    <div class="stats">
      <div class="stat"><b>{aw['dc_twh']} TWh (est.)</b><span>DC electricity</span></div>
      <div class="stat"><b>0.12 L/kWh</b><span>Fleet WUE (best of the four)</span></div>
      <div class="stat"><b>{aw['pue']}</b><span>Fleet PUE</span></div>
      <div class="stat"><b>{aw['water_replenish_pct']}%</b><span>Water replenished</span></div>
    </div>

    <div class="note info"><p><strong>Best-in-class cooling, first-time
    disclosure:</strong> AWS runs the lowest WUE of the four majors
    (0.12 L/kWh), and in June 2026 published its first detailed water
    footprint &mdash; 2.5B gallons of global withdrawals &mdash; after years
    of utility pressure. But its market-based Scope 2 of 0.0 Mt sits against
    an estimated 11.9 Mt of real grid carbon.</p></div>

    <h3>The REC gap &mdash; Scope 2 location vs. market (CY2025)</h3>
    {aw_rec_gap}
    <p class="muted">Market-based Scope 2 is 0.0 Mt &mdash; 100%
    renewable-matched on paper &mdash; while location-based grid impact is an
    estimated 11.9 Mt. The entire gap is certificates and PPAs, not grid
    decarbonization. Amazon does not break out DC-only figures, so the
    location-based estimate is derived from reported growth rates.
    {_srcref("amzn_env_2025")}</p>

    <details class="more"><summary>Water sourcing and community programs</summary>
      <p><strong>Recycled sourcing.</strong> AWS targets non-drinking water
      (recycled municipal wastewater) for server cooling to protect public
      aquifers &mdash; currently supplying over 100 campuses, with a goal of
      120 campuses by 2030.</p>
      <p><strong>Transparency milestone.</strong> In June 2026, AWS published
      its first detailed annual water footprint, reporting 2.5 billion gallons
      of global withdrawals and addressing long-standing utility requests.</p>
      <p><strong>AWS in Communities.</strong> Sponsors local infrastructure
      training bootcamps (fiber-optic cabling, cloud systems support) in major
      cluster metros such as Loudoun County, VA and Morrow County, OR to build
      a local operations-staff pipeline.</p>
    </details>
  </details>

  <details class="more"><summary>Meta (FY2024)</summary>
    <p class="muted">First-party data from Meta&rsquo;s 2025 Environmental
    Data Index (FY2024). Covers electricity consumption by campus, GHG
    emissions, water stewardship, PUE and WUE.
    {_srcref("meta_env_2025")}</p>

    <h3>Key metrics</h3>
    <div class="stats">
      <div class="stat"><b>{m['dc_twh']} TWh</b><span>DC electricity</span></div>
      <div class="stat"><b>{m['fleet_pue']}</b><span>Fleet-wide PUE</span></div>
      <div class="stat"><b>{m['fleet_wue']} L/kWh</b><span>Fleet-wide WUE</span></div>
      <div class="stat"><b>{m['renewable_match_pct']}%</b><span>Renewable match</span></div>
    </div>
    <div class="stats">
      <div class="stat"><b>{m['scope2_market_tco2e']:,} tCO2e</b><span>Scope 2 (market)</span></div>
      <div class="stat"><b>{m['scope2_location_tco2e'] / 1e6:.1f}M tCO2e</b><span>Scope 2 (location)</span></div>
      <div class="stat"><b>{m['scope3_tco2e'] / 1e6:.1f}M tCO2e</b><span>Scope 3 (value chain)</span></div>
      <div class="stat"><b>{_water_restored_mgal:,}M gal</b><span>Water restored</span></div>
    </div>

    <h3>Electricity trend (2020&ndash;2024)</h3>
    <p class="muted">Meta DC electricity grew from 7.0 TWh in 2020 to 18.1 TWh
    in 2024 &mdash; +159% in four years, driven by AI infrastructure buildout
    and new campus openings.</p>
    {m_elec_table}

    <h3>GHG emissions (2020&ndash;2024)</h3>
    <p class="muted">Meta&rsquo;s market-based Scope 2 is near-zero (1,358
    tCO2e in 2024) thanks to 100% REC matching. Location-based tells the real
    grid-impact story: 5.97M tCO2e from actual electrons consumed. Scope 3
    (hardware mfg., logistics, sold products) dominates the total footprint at
    8.15M tCO2e.</p>
    {m_ghg_table}

    <h3>PUE and WUE trend (2020&ndash;2024)</h3>
    <p class="muted">Meta&rsquo;s fleet PUE improved from 1.10 to 1.08 and WUE
    from 0.30 to 0.19 L/kWh, reflecting continued investment in liquid
    cooling, airside economization, and AI-optimized airflow management.</p>
    {m_eff_table}

    <h3>Electricity by data center campus (2024)</h3>
    <p class="muted">Top consumers: Prineville OR (1.73 TWh), Altoona IA
    (1.59 TWh), Sarpy NE (1.26 TWh), and leased facilities (3.07 TWh).</p>
    {m_campus_table}

    <div class="note info"><p><strong>Community grants:</strong> Since 2011,
    Meta has contributed over $74 million globally (with $24 million through
    direct local Community Action Grants) to fund technology integration and
    STEAM education in regional public schools. In 2026, the program awarded
    328 grants across data center communities, expanding to seven new host
    regions. {_srcref("meta_community_2026")}</p></div>
  </details>
</section>

<section>
  <h2>4. Revenue growth (2022&ndash;2025)</h2>
  <p>Context for the environmental figures above: the companies behind this
  infrastructure are among the largest on earth by revenue. The AI boom has
  accelerated their growth &mdash; and with it, their electricity and water
  consumption.</p>
  {growth_table}
  <p class="muted">Revenue figures from SEC 10-K filings. NVIDIA included for
  context as the dominant GPU supplier driving data center buildout.</p>
</section>

<section>
  <p><a class="btn" href="start-here.html">Open the toolkit &rarr;</a>
  <a class="btn ghost" href="companies/index.html">Company scorecards</a></p>
</section>
"""
    return page(
        "Environmental impact — AI GridWatch",
        "Side-by-side environmental footprint of Google, Meta, Microsoft, "
        "and AWS: electricity, carbon, water, and what they pay.",
        body, f"{SITE_URL}/environment",
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Environment", f"{SITE_URL}/environment")))


def build_methodology():
    """Token-calculator methodology — the coefficients and their sources."""
    src_keys = [
        "google_2025", "openai_2025", "epoch_2025", "hungry_2025",
        "mlenergy", "iea_2025", "gpt5_report", "eia930", "pjm_dm2",
        "cbre_dc", "cbre_glob", "jll_dc", "cushman_dc", "google_dc",
        "meta_dc", "imasons", "bnef", "bnef_106", "gartner", "wri_range",
        "sp_451", "epri_pi", "lbnl", "ercot_ll", "ercot_ll_bc",
        "ercot_ll_tac", "pjm_lf", "eia_va", "eia_pilot",
        "ferc_pjm_colo", "ferc_showcause", "pjm_auction25", "tx_sb6_ll",
        "spp_hill", "miso_llir", "google_news", "reddit", "icap_mor",
        "dcbans", "dcopp", "dcwatch", "dcresp", "dctrack", "gjf_mor",
        "rockinst", "elmaps", "watttime", "gridstatus", "datacentermap",
        "msft_community_2026", "aws_water_2026", "meta_community_2026",
    ]
    src_html = "\n".join(
        f'<li><a href="{esc(SOURCES[k][1])}" rel="nofollow">{esc(SOURCES[k][0])}</a></li>'
        for k in src_keys if k in SOURCES)

    rows = []
    for label, v in QUERY_COEFFS.items():
        wh = f"{v['energy_wh']:.2f}"
        co2 = f"{v['co2_g']:.2f}" if v.get("co2_g") is not None else "—"
        h2o = f"{v['water_ml']:.2f}" if v.get("water_ml") is not None else "—"
        note = esc(v.get("note", ""))
        rows.append(
            f'<tr><td>{esc(label)}</td><td>{wh}</td>'
            f'<td>{co2}</td><td>{h2o}</td>'
            f'<td class="muted" style="font-size:13px">{note}</td></tr>')
    tbl_html = (
        '<div style="overflow-x:auto"><table>'
        '<tr><th>Source</th><th>Wh</th><th>gCO₂e</th>'
        '<th>mL water</th><th>Note</th></tr>'
        + "\n".join(rows) + "</table></div>")

    token_rows = "\n".join(
        f"<tr><td>{esc(k)}</td><td>{v:.4f} Wh/token</td></tr>"
        for k, v in TOKEN_COEFFS.items())
    grid_rows = "\n".join(
        f"<tr><td>{esc(k)}</td><td>{v} gCO₂/kWh</td></tr>"
        for k, v in GRID_INTENSITY.items())
    wue_rows = "\n".join(
        f"<tr><td>{esc(k)}</td><td>{v['l_per_kwh']:.2f} L/kWh</td></tr>"
        for k, v in ONSITE_WUE.items())
    off_rows = "\n".join(
        f"<tr><td>{esc(k)}</td><td>{v['l_per_kwh']:.2f} L/kWh</td></tr>"
        for k, v in OFFSITE_WATER.items())

    body = f"""
<header>
  <div class="kicker">Methodology</div>
  <h1>How the numbers on this site are calculated</h1>
  <p class="sub">Every coefficient the calculator uses, every source it cites,
  and the caveats worth reading before you quote a figure at a hearing.</p>
</header>

<section>
  <h2>Read the numbers carefully</h2>
  <ul>
    <li><strong>Scope matters most.</strong> Chip-only figures
    (~0.10 Wh/query) roughly halve full-stack (~0.24 Wh). Google's chip-only
    number excludes training, network, and end-user device energy.</li>
    <li><strong>Carbon accounting.</strong> Market-based (PPA/certificate)
    intensity can be ~⅓ of location-based grid intensity. The calculator lets
    you pick.</li>
    <li><strong>ML.ENERGY live numbers</strong> are min-energy (max-batch)
    configs on H100/B200 — a well-utilised server, so a lower bound vs.
    bursty real traffic.</li>
    <li><strong>Text only.</strong> Image, video, and reasoning prompts cost
    materially more per query.</li>
    <li><strong>Water is indirect too.</strong> Most disclosures count cooling
    water; almost none count water embedded in generating the electricity.
    Both matter — the calculator adds them.</li>
    <li><strong>Grid timing.</strong> Marginal intensity is the right signal
    for load-shifting; average (fuel-mix) intensity answers a different
    question. PJM Data Miner 2 provides marginal CO₂ live; other ISOs use
    stylized curves until a live feed is wired.</li>
  </ul>
</section>

<section>
  <h2>Per-query coefficients (median text prompt)</h2>
  {tbl_html}
</section>

<section>
  <h2>Per-token energy references</h2>
  <table>{token_rows}</table>
</section>

<section>
  <h2>Grid carbon intensity presets</h2>
  <table>{grid_rows}</table>
</section>

<section>
  <h2>Water — on-site cooling (fleet WUE)</h2>
  <p class="muted">L per kWh of IT load. Note L/kWh == mL/Wh, so these
  multiply query Wh into query mL.</p>
  <table>{wue_rows}</table>
</section>

<section>
  <h2>Water — off-site (grid generation)</h2>
  <p class="muted">Consumption (evaporated), not withdrawal — withdrawal
  figures run considerably higher.</p>
  <table>{off_rows}</table>
</section>

<section>
  <h2>Every source we cite</h2>
  <ul>{src_html}</ul>
</section>
"""
    return page(
        "Methodology — AI GridWatch",
        "Every coefficient and source used in the AI GridWatch calculators.",
        body, f"{SITE_URL}/methodology",
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Methodology", f"{SITE_URL}/methodology")))


def build_studies():
    """State study library — one card per state-commissioned report."""
    studies = STATE_STUDIES
    cards = []
    for state, s in studies.items():
        findings = "\n".join(f"<li>{_md_to_html(f).replace('<p>', '').replace('</p>', '')}</li>"
                             for f in s.get("findings", []))
        metrics = "\n".join(
            f"<tr><td><strong>{esc(k)}</strong></td><td>{esc(v)}</td></tr>"
            for k, v in s.get("metrics", {}).items())
        src = ""
        if s.get("src_key") in SOURCES:
            name, url = SOURCES[s["src_key"]]
            src = f' · <a href="{esc(url)}" rel="nofollow">{esc(name)}</a>'
        pdf = ""
        if s.get("pdf_url"):
            pdf = f' · <a href="{esc(s["pdf_url"])}" rel="nofollow">Read the PDF</a>'
        verified = (f' · Verified {esc(str(s["as_of"]))}' if s.get("as_of")
                    else ' · Verification date not recorded')
        cards.append(f"""
<section id="{slugify(state)}">
  <h2>{esc(state)}</h2>
  <p><strong>{esc(s['title'])}</strong><br>
  <span class="muted">{esc(s['author'])}{src}{pdf}{verified}</span></p>
  <p>{esc(s['summary'])}</p>
  <h3 style="font-size:15px;color:var(--teal);margin:16px 0 6px">Key findings</h3>
  <ul>{findings}</ul>
  <h3 style="font-size:15px;color:var(--teal);margin:16px 0 6px">At a glance</h3>
  <table>{metrics}</table>
</section>""")

    toc = "\n".join(f'<li><a href="#{slugify(s)}">{esc(s)}</a></li>' for s in studies)
    body = f"""
<header>
  <div class="kicker">Studies library</div>
  <h1>Official state studies of data-center impact</h1>
  <p class="sub">A curated directory of state-commissioned reports,
  legislative audits, and PUC filings on data centers. The papers your
  planning commissioner will actually recognize.</p>
</header>
{provenance_html("STATE_STUDIES")}
<details class="more" open><summary>On this page</summary><ol>{toc}</ol></details>
{"".join(cards)}
<section>
  <p class="muted"><em>Missing your state?</em> If your legislature, PUC, or
  audit agency has published a data-center study we should track, tell us and
  we'll add it — sources only, no press releases.</p>
</section>
"""
    return page(
        "Official state studies — AI GridWatch",
        "State-commissioned reports on data-center impact: Michigan CRC, Virginia JLARC, Georgia, Oregon, Maryland, Indiana, New Jersey.",
        body, f"{SITE_URL}/studies",
        jsonld=_breadcrumb(("Home", SITE_URL), ("Studies", f"{SITE_URL}/studies")))


def build_cba_clauses():
    """Model CBA clause library — copy-paste language communities have won."""
    clauses = MODEL_CLAUSES
    cards = []
    for name, c in clauses.items():
        rng = ""
        if c.get("range_low"):
            unit = esc(c.get("unit") or "")
            rng = (f'<p class="muted">Typical range: <strong>'
                   f'${c["range_low"]:,}–${c["range_high"]:,}</strong> '
                   f'{unit}</p>')
        clause_text = esc(c["clause"]).replace("\\$", "$").replace("$", "&#36;")
        why_html = _md_to_html(c["why"].replace("\\$", "$"))
        cards.append(f"""
<section id="{slugify(name)}">
  <h2>{esc(c.get('icon',''))} {esc(name)}</h2>
  <div class="note info"><p><strong>Model clause:</strong></p>
    <pre style="white-space:pre-wrap;font:14px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace;margin-top:8px">{clause_text}</pre>
  </div>
  <div class="prose">{why_html}</div>
  {rng}
</section>""")

    toc = "\n".join(f'<li><a href="#{slugify(n)}">{esc(n)}</a></li>' for n in clauses)
    body = f"""
<header>
  <div class="kicker">Model clauses</div>
  <h1>Model Community Benefits Agreement clauses</h1>
  <p class="sub">Copy-paste contract language for the terms communities most
  often need to secure in a data-center approval: water caps, noise limits,
  grid-cost allocation, decommissioning bonds, waste-heat recovery, and more.
  Every clause carries the reasoning and precedent behind it.</p>
</header>
<div class="note warn"><p><strong>Not legal advice.</strong> These are
starting points drafted from real precedents; a licensed attorney in your
state should tailor them before they go in front of a commission.</p></div>
<input type="text" id="cba-search" placeholder="Filter clauses — e.g. water, noise, bond..."
       autocomplete="off"
       style="width:100%;max-width:440px;background:var(--card);color:var(--ink);
       border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
       font-size:15px;margin-bottom:14px">
<p class="muted" id="cba-count"></p>
<details class="more" open><summary>On this page</summary><ol>{toc}</ol></details>
<div id="cba-sections">{"".join(cards)}</div>
<p class="muted" id="cba-noresult" style="display:none;margin:24px 0">No clauses match your search.</p>
<script>
(function() {{
  var q = document.getElementById('cba-search');
  var secs = Array.from(document.querySelectorAll('#cba-sections > section'));
  var ct = document.getElementById('cba-count');
  var nr = document.getElementById('cba-noresult');
  q.addEventListener('input', function() {{
    var s = q.value.toLowerCase();
    var n = 0;
    secs.forEach(function(sec) {{
      var show = !s || sec.textContent.toLowerCase().indexOf(s) >= 0;
      sec.style.display = show ? '' : 'none';
      if (show) n++;
    }});
    ct.textContent = s ? (n + ' clause' + (n === 1 ? '' : 's') + ' match' + (n === 1 ? 'es' : '')) : '';
    nr.style.display = n ? 'none' : '';
  }});
}})();
</script>
"""
    return page(
        "Model CBA clauses — AI GridWatch",
        "Copy-paste contract language for community benefits agreements: water caps, noise limits, grid-cost allocation, decommissioning bonds, waste heat.",
        body, f"{SITE_URL}/cba-clauses",
        og_image=_og_image("cba-clauses"),
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("CBA clauses", f"{SITE_URL}/cba-clauses")))


def build_clean_energy_laws():
    """Data center clean energy laws & requirements tracker."""
    df = DC_CLEAN_ENERGY_LAWS_DF.copy()

    enacted = df[df["status"] == "Enacted"].copy()
    proposed = df[df["status"] == "Proposed"].copy()
    failed = df[df["status"] == "Failed"].copy()

    n_enacted = len(enacted)
    n_mandate = len(enacted[enacted["requirement_type"].isin(["mandate", "regulatory"])])
    n_incentive = len(enacted[enacted["requirement_type"] == "incentive"])
    n_proposed = len(proposed)
    n_failed = len(failed)
    n_federal = len(df[df["jurisdiction"] == "Federal"])
    n_states = df[~df["jurisdiction"].isin(["Federal", "Ireland"])]["jurisdiction"].nunique()

    def _status_badge(status):
        colors = {
            "Enacted": "#2a9d4e",
            "Proposed": "#4361ee",
            "Failed": "#d62828",
        }
        c = colors.get(status, "#999")
        return f'<span class="badge" style="background:{c};color:#fff">{esc(status)}</span>'

    def _type_badge(rtype):
        labels = {
            "mandate": "Mandate",
            "incentive": "Incentive-tied",
            "regulatory": "Regulatory order",
            "proposed": "Proposed",
            "failed": "Failed",
            "federal": "Federal",
        }
        colors = {
            "mandate": "#e36414",
            "incentive": "#3a86a8",
            "regulatory": "#7b2d8e",
            "proposed": "#4361ee",
            "failed": "#d62828",
            "federal": "#555",
        }
        label = labels.get(rtype, rtype)
        c = colors.get(rtype, "#999")
        return f'<span class="badge" style="background:{c};color:#fff">{esc(label)}</span>'

    def _scope_label(scope):
        labels = {
            "dc_specific": "Data-center specific",
            "large_load": "Large energy users (incl. DCs)",
            "economy": "Economy-wide",
        }
        return labels.get(scope, scope or "")

    def _law_card(row):
        source_link = ""
        if has_value(row.get("source")):
            source_link = (f' <a href="{esc(row["source"])}" rel="nofollow" '
                           f'target="_blank">Source</a>')
        threshold = ""
        if has_value(row.get("threshold_mw")):
            threshold = f' | Threshold: {row["threshold_mw"]}+ MW'
        as_of = ""
        if has_value(row.get("as_of")):
            as_of = f' | Verified: {esc(str(row["as_of"]))}'
        return f"""
<div class="card" style="margin-bottom:12px">
  <h3 style="margin:0 0 6px">{esc(row['jurisdiction'])} — {esc(row['law'])}</h3>
  <p style="margin:4px 0">{_status_badge(row['status'])} {_type_badge(row['requirement_type'])}
  <span class="muted" style="font-size:13px">{esc(_scope_label(row.get('scope')))} | {row.get('year', '')}{threshold}{as_of}</span></p>
  <p style="margin:6px 0">{esc(row['requirement'])}</p>
  <p class="muted" style="font-size:13px;margin:4px 0">{source_link}</p>
</div>"""

    enacted_cards = "".join(_law_card(r) for _, r in enacted.iterrows())
    proposed_cards = "".join(_law_card(r) for _, r in proposed.iterrows())
    failed_cards = "".join(_law_card(r) for _, r in failed.iterrows())

    provenance = provenance_html("DC_CLEAN_ENERGY_LAWS_DF")

    body = f"""
<header>
  <div class="kicker">Policy tracker</div>
  <h1>Data Center Clean Energy Laws</h1>
  <p class="sub">Laws, regulations, and incentive programs that require data
  centers to procure, generate, or bring clean energy — enacted, proposed,
  and failed — across {n_states} states plus federal proposals.</p>
</header>
<div class="stat-bar">
  <div class="stat"><b>{n_enacted}</b><span>Enacted</span></div>
  <div class="stat"><b>{n_mandate}</b><span>Mandates &amp; orders</span></div>
  <div class="stat"><b>{n_incentive}</b><span>Incentive-tied</span></div>
  <div class="stat"><b>{n_proposed}</b><span>Proposed</span></div>
  <div class="stat"><b>{n_failed}</b><span>Failed</span></div>
  <div class="stat"><b>{n_federal}</b><span>Federal bills</span></div>
</div>

{provenance}

<details class="more sect" open>
<summary><h2 style="display:inline">Enacted laws &amp; regulations</h2></summary>
<p>Laws and regulatory orders currently in effect — including mandates (must
comply to operate or connect), incentive-tied requirements (must comply to keep
tax breaks), and regulatory orders (PUC/PSC rulings).</p>
{enacted_cards}
</details>

<details class="more sect">
<summary><h2 style="display:inline">Proposed &amp; pending</h2></summary>
<p>Bills introduced but not yet enacted. Status can change within a session —
verify before citing.</p>
{proposed_cards}
</details>

<details class="more sect">
<summary><h2 style="display:inline">Failed &amp; expired</h2></summary>
<p>Bills that were voted down, died in committee, or expired without action.
Listed because they show the direction of debate and often return in revised
form the next session.</p>
{failed_cards}
</details>

<section>
<h2>Key distinctions</h2>
<div class="note info">
<p><strong>True mandates</strong> (California SB 57, New Jersey S731, Oregon
POWER Act): data centers must procure or generate clean energy as a condition
of operating or connecting to the grid.</p>
<p><strong>Incentive-tied requirements</strong> (Illinois, Michigan): data
centers can operate without clean energy but lose substantial tax exemptions
if they don't meet the threshold.</p>
<p><strong>Cost-allocation orders</strong> (Georgia PSC, Michigan MPSC,
Maryland RELIEF Act): don't mandate clean energy directly, but prevent
cost-shifting to residential ratepayers — which removes the subsidy that
made fossil-powered operation artificially cheap.</p>
</div>
</section>

<section>
<p class="muted">See also: <a href="cba-clauses">Model CBA clauses</a> |
<a href="bills">AI &amp; Data Center Legislation</a> |
<a href="moratoriums">Moratorium tracker</a></p>
</section>
"""
    return page(
        "Data Center Clean Energy Laws — AI GridWatch",
        "Laws and regulations requiring data centers to procure clean energy: enacted mandates, incentive programs, proposed bills, and failed attempts across US states and federal.",
        body, f"{SITE_URL}/clean-energy-laws",
        og_image=_og_image("clean-energy-laws"),
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Clean energy laws", f"{SITE_URL}/clean-energy-laws")))


_COMMUNITY_VALUE_MD = """
**The core idea.** A data center is a one-time chance to trade a local resource
— land, grid access, water, and a permit — for lasting community value. The
benefits are almost never automatic. What you don't negotiate up front, you
generally don't get. Everything below is about turning a big private facility
into a good deal for the people who live next to it.

## What a community can capture

Data centers are capital-heavy and staff-light. A single campus can be a
$1–10B+ investment yet employ only 30–100 permanent people once built. That
shapes where the real value is: **not payroll, but tax base, infrastructure,
and negotiated payments.**

#### 🏦 Tax base & direct payments
- **Property tax on the buildings and land** — the durable win. The servers inside get replaced every 3–5 years, resetting value.
- **Business personal property tax** on the IT equipment itself — in Texas this can dwarf the real-estate value, but watch for abatements.
- **Sales tax** on construction materials and, in some cases, equipment (Texas has a data-center sales-tax exemption — know whether it applies and what you're giving up).
- **Payment In Lieu Of Taxes (PILOT)** or a Chapter 380/381 agreement — a negotiated annual payment when an abatement zeroes out normal tax.
- **Community benefit fund** — a fixed $/MW or $/year contribution to a local fund you control (schools, parks, first responders).

#### 👷 Jobs & local economy
- **Construction phase** — hundreds to thousands of jobs for 1–3 years. Push for **local-hire and local-vendor commitments.**
- **Operations** — modest headcount but high-wage (technicians, security, facilities). Tie any incentive to **verified wage floors.**
- **Workforce pipeline** — fund a community-college / trade program so local residents fill the operations roles, not out-of-town hires.

#### 🔌 Infrastructure the community keeps
- **Grid upgrades** — new substations and transmission the operator pays for can improve local reliability. Get it in writing that **residents benefit, not just the campus.**
- **Water & wastewater** — mains, treatment capacity, and reuse systems sized for the facility can also serve the town.
- **Roads & broadband** — road improvements for construction traffic, and fiber that can be extended to underserved neighborhoods.
- **Backup power / microgrid** — negotiate community access to on-site generation during grid emergencies.

#### ⚡ Grid & energy leverage (ERCOT-specific)
- **Demand response** — large loads that curtail during scarcity get paid and relieve the grid. Push for a **curtailment commitment** so the campus isn't competing with homes for power on peak days.
- **New generation** — some operators fund solar/storage/gas to cover their load. Negotiate that clean capacity stays in your region.
- **'Bring your own power'** — the strongest deals require the data center to add generation ≥ its demand, so it doesn't raise everyone else's bills.

**Rule of thumb:** the headline investment number is for the press release. The
number that matters to residents is the **net annual value after abatements** —
new tax revenue + negotiated payments + infrastructure value, minus the cost of
added services, water, and grid strain. Insist on seeing that net figure before
any vote.

## How a community protects itself

Protection comes from **leverage used before the permit is granted** and
**enforceable terms written into a binding agreement.** After approval, leverage
is mostly gone. Sequence matters more than goodwill.

#### Use your leverage while you still have it
- **Zoning, permits, and utility hookups are your leverage.** The developer needs local approvals; that is the moment to negotiate.
- **Never grant a tax abatement without matched commitments** — jobs, wages, water limits, noise limits, and a community fund, all with clawbacks if they're not met.
- **Independent review, paid by the developer** — require the applicant to fund the town's own engineer, hydrologist, and attorney so you're not relying on the developer's studies.
- **Phase the incentives** — abatements that step down and only continue if commitments are verified each year.

#### Financial protections
- **Clawback / recapture clauses** — if promised jobs, wages, or investment don't materialize, the abatement is repaid.
- **Performance bonds & decommissioning escrow** — money set aside up front to remove the facility and restore the land if it's abandoned (a real risk as hardware and AI demand shift).
- **Rate protection** — written assurance, ideally via the utility and PUC, that the campus's transmission costs are **not socialized onto residential ratepayers.**
- **Assessment floor** — guard against the equipment value being appraised down to near-zero after a few years.

#### Process protections
- **Public hearings with real notice** and documents released *before* the meeting, not the night of.
- **Annual public compliance reporting** — jobs, wages, water use, noise readings, tax paid — published, not filed away.
- **A community oversight seat** — a resident/committee role in monitoring the agreement over its life.
- **Assignment clause** — protections travel with the property if the data center is sold to another operator.

**Watch for the split-vote trap.** Benefits (jobs, tax) are pitched to the whole
county; costs (noise, water, traffic, a substation) land on the handful of
families next to the site. A fair deal compensates the people who bear the local
burden — not just the general fund.

## Protecting residents' health & environment

Data centers don't have smokestacks, but three real nuisances drive most
community complaints: **noise, water, and backup-generator emissions.** Each is
manageable — but only with limits written into the permit.

#### 🔊 Noise — the #1 complaint at existing campuses
- Thousands of cooling fans and chillers run 24/7, producing a constant low-frequency hum neighbors describe as the hardest to escape.
- **Ask for:** a pre-construction **sound study**, an enforceable **property-line dB limit** (day and night), and a low-frequency standard — broad 'dBA' limits often miss the hum.
- **Require:** setbacks from homes, sound walls / berms, enclosed or acoustically-treated equipment, and a **prohibition on evaporative/open-air fans** near residences.
- **Enforce:** continuous noise monitoring with public data and penalties for exceedances — not a one-time test at commissioning.

#### 💧 Water — cooling can consume a lot, in a state that's short on it
- Evaporative cooling can use **millions of gallons per day**; in a drought-prone Texas county that competes directly with farms and households.
- **Ask for:** a full **water-use disclosure** (gallons/day, source, peak-summer draw) and an independent hydrology review of aquifer / utility impact.
- **Require:** **closed-loop, air-cooled, or reclaimed-water cooling** instead of potable water; a hard cap on consumption; and priority curtailment for the campus (not residents) during drought.
- **Protect:** groundwater levels for neighboring wells, and wastewater/blowdown discharge quality.

#### 🛢️ Backup generators — the real air-quality issue
- Campuses keep large banks of **diesel backup generators**. Routine testing and grid outages run them, emitting NOₓ and diesel particulate — a genuine local air concern.
- **Ask for:** the number and size of generators, fuel type, and permitted testing hours.
- **Require:** **Tier 4 / low-emission or non-diesel backup** (natural gas, batteries, fuel cells), limited daytime testing, and setbacks from homes and schools.
- **Verify:** air-permit compliance reporting to the community, not just to the state.

#### 🌡️ Land, light, heat & habitat
- **Visual & light** — require dark-sky-compliant, shielded lighting and vegetative screening so a 24/7 lit campus doesn't wash out a rural night sky.
- **Heat & stormwater** — large impervious campuses shed heat and runoff; require stormwater management and landscaping.
- **Construction phase** — dust control, truck-route limits, and restricted hours protect residents during the 1–3 year build.
- **Site selection** — pushing the campus toward industrial land and away from homes, schools, and wells is the cheapest protection of all.

**Health bottom line:** a well-sited, closed-loop, low-noise data center with
clean backup power is a genuinely good neighbor. A poorly-conditioned one becomes
a decade of noise, water, and air complaints. The difference is entirely in the
conditions attached **before** the permit.

## Putting it in a binding Community Benefits Agreement

Goodwill is not enforceable. The tool that is: a **Community Benefits Agreement
(CBA)** or **development agreement** — a signed contract, tied to the incentive
and the permit, that spells out every commitment and the penalty for breaking it.

| Section | What to lock in |
|---|---|
| **Investment & tax** | Minimum capital investment; net new tax revenue after any abatement; PILOT/380 payment schedule; assessment floor |
| **Jobs & wages** | Permanent-job count, wage floor, local-hire %, construction local-vendor target, workforce-training funding |
| **Community fund** | Fixed $/year or $/MW to a locally-controlled fund; escalation over time |
| **Water** | Max gallons/day, cooling technology required, source, drought curtailment priority, well-impact protection |
| **Noise** | Property-line dB limits (day/night + low-frequency), setbacks, continuous monitoring, penalties |
| **Air / backup power** | Generator emissions tier, testing limits, setbacks, compliance reporting |
| **Grid / energy** | Curtailment commitment, ratepayer-protection clause, bring-your-own-generation requirement |
| **Accountability** | Annual public reporting, clawbacks, performance & decommissioning bonds, oversight seat, assignment clause |

**The one-sentence test for any clause:** *If the operator simply ignores this,
what specifically happens?* If the answer is 'nothing' or 'we'd ask them nicely,'
it isn't a protection yet — it needs a number, a deadline, and a penalty.

## Questions to ask before you vote

A checklist for officials and residents at the public hearing.

**Money**
1. What is the **net** new annual tax revenue *after* every abatement and exemption?
2. What added public costs (services, roads, water, grid) offset that?
3. Is there a community benefit fund, and who controls it?

**Jobs**
4. How many *permanent* jobs, at what wages, and are those guaranteed with clawbacks?
5. What's the commitment to hiring and buying locally?

**Water**
6. Exactly how many gallons per day, from what source, and what cooling technology?
7. Who gets curtailed first in a drought — the campus or residents?

**Power**
8. Will this raise residential electric bills, and who guarantees it won't?
9. Will the campus add its own generation, and curtail during grid emergencies?

**Health & quality of life**
10. What are the enforceable noise limits at the nearest home, and how are they monitored?
11. What backup-generator emissions and testing limits apply?
12. How far is the nearest home, school, and drinking-water well?

**Accountability**
13. Is every promise in a signed, enforceable agreement with penalties?
14. Who reports compliance publicly each year, and what happens if the operator falls short — or sells the site?
15. Who pays to remove the facility if it's abandoned?

**If you remember one thing:** the community's leverage peaks the moment *before*
approval and never returns. Every protection you want for the next 30 years has
to be written down, priced, and signed **now.**
"""


def build_community_value():
    """Plain-language playbook: how a community captures value from a data-center
    deal and protects residents. Ported from the ERCOT suite (belongs here)."""
    body = f"""
<header>
  <div class="kicker">Community playbook</div>
  <h1>Data centers &amp; your community</h1>
  <p class="sub">What value a community can capture from a data center, how to
  write it into an enforceable deal, and how to protect residents' health, water,
  and quality of life. Educational reference — not legal or financial advice.
  Texas/ERCOT-oriented, but the leverage and protections apply anywhere.</p>
</header>
<section>{_md_sections(_COMMUNITY_VALUE_MD)}</section>
<section>
  <p class="muted">General educational reference. Specific abatement law, water
  rights, and permitting vary by jurisdiction — engage independent legal,
  engineering, and hydrology counsel (ideally developer-funded) before entering
  any agreement. See also the <a href="cba-clauses.html">model CBA clauses</a>,
  <a href="hearing-questions.html">hearing questions</a>, and
  <a href="siting.html">siting score</a>.</p>
</section>
"""
    return page(
        "Data centers & your community — AI GridWatch",
        "How a community captures value from a data-center deal and protects "
        "residents' health, water, and quality of life — tax, jobs, CBA terms, "
        "noise/water/air limits, and questions to ask before you vote.",
        body, f"{SITE_URL}/community-value",
        jsonld=_breadcrumb(("Home", SITE_URL),
                           ("Community value", f"{SITE_URL}/community-value")))


_GRADE_COLORS = {"A": "#16a34a", "B": "#65a30d", "C": "#d97706",
                 "D": "#ea580c", "F": "#dc2626"}



def _load_senate_money():
    """Tech/utility PAC totals per candidate, from scripts/fetch_senate_money.py.

    Absent by default: the FEC pull needs an API key, so the file only exists
    once someone has run it. Missing file -> no money lines anywhere, which is
    the honest render (see _sr_money).
    """
    f = ROOT / "data" / "senate_money.json"
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text()).get("candidates", {})
    except (ValueError, OSError):
        return {}


_SENATE_MONEY = _load_senate_money()


def _sortable_table(table_id, headers, rows, caption="", lazy=None, first=60):
    """A compact sortable table: click a header to sort, click again to flip.

    `headers` is a list of (label, kind): "text", "num" (largest first on
    the first click) or "rank" (an ordinal where lower is better, so best
    first on the first click — grades, leans, election years);
    `rows` is a list of lists of (cell_html, sort_key). Sorting is plain JS
    on data-sort attributes, so cells stay rendered in Python and the table
    works with scripting off (unsorted, but complete). Both race trackers use
    it as the at-a-glance view above their cards: a resident scanning for
    their state wants a row, not a stack of cards.
    """
    ths = "".join(
        f'<th data-kind="{kind}" onclick="stSort(\'{table_id}\',{i})" '
        f'style="cursor:pointer;white-space:nowrap" title="Sort">{label} '
        f'<span class="muted">&#8597;</span></th>'
        for i, (label, kind) in enumerate(headers))
    row_html = [
        "<tr>" + "".join(
            f'<td data-sort="{esc(str(key))}">{cell}</td>' for cell, key in r)
        + "</tr>" for r in rows]
    lazy_attr = ""
    if lazy and len(row_html) > first:
        # Same bargain as the moratoriums table: the page ships one screen
        # of rows, the rest live in a JSON file fetched on the first sort
        # or filter. Every row is still rendered in Python, byte-identical.
        (WEB / lazy).parent.mkdir(parents=True, exist_ok=True)
        (WEB / lazy).write_text(json.dumps({"rows": row_html}), encoding="utf-8")
        lazy_attr = f' data-lazy="{esc(lazy)}" data-total="{len(row_html)}"'
        trs = "".join(row_html[:first])
        caption = (f'Showing the first {first} of {len(row_html)} rows — sort or '
                   f'filter to load them all. ' + caption)
    else:
        trs = "".join(row_html)
    cap = f'<p class="muted" style="font-size:13px;margin:6px 0 0">{caption}</p>' if caption else ""
    return f"""
<div class="table-scroll"><table id="{table_id}" class="sortable"{lazy_attr}>
<thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>{cap}
<script>
if(!window.stLoad){{window.stLoad=function(t,cb){{
  if(!t.dataset.lazy||t.dataset.loaded){{cb();return;}}
  if(!t._loading){{t._loading=fetch(t.dataset.lazy).then(function(r){{return r.json();}})
    .then(function(d){{t.tBodies[0].innerHTML=d.rows.join('');t.dataset.loaded='1';}})
    .catch(function(){{}});}}
  t._loading.then(cb);
}};}}
if(!window.stSort){{window.stSort=function(id,col){{
  var t=document.getElementById(id);
  stLoad(t,function(){{stSortNow(id,col);}});
}};}}
if(!window.stSortNow){{window.stSortNow=function(id,col){{
  var t=document.getElementById(id),tb=t.tBodies[0],th=t.tHead.rows[0].cells[col];
  var kind=th.dataset.kind,cur=th.dataset.dir;
  var dir=cur?(cur==='asc'?'desc':'asc'):(kind==='num'?'desc':'asc');
  for(var i=0;i<t.tHead.rows[0].cells.length;i++)delete t.tHead.rows[0].cells[i].dataset.dir;
  th.dataset.dir=dir;
  var rows=[].slice.call(tb.rows);
  rows.sort(function(a,b){{
    var x=a.cells[col].dataset.sort,y=b.cells[col].dataset.sort;
    if(kind==='num'||kind==='rank'){{x=parseFloat(x)||0;y=parseFloat(y)||0;return dir==='asc'?x-y:y-x;}}
    return dir==='asc'?x.localeCompare(y):y.localeCompare(x);
  }});
  rows.forEach(function(r){{tb.appendChild(r);}});
}};}}
</script>"""


def _sen_2026_outcome(s, short=False):
    """What happened to a seat that was on the 2026 ballot: the sitting
    senator kept it, or someone else won it. Read from the recorded result;
    a seat with no recorded winner says so rather than guessing."""
    st = s["state"].lower()
    w = next((x for x in _sw_winners() if x["abbrev"] == s["state"]), None)
    href = f'senate-winners.html#win-{st}'
    if not w:
        return "2026 — result not recorded" if short else "2026 result not recorded"
    if w.get("bioguide") == s["bioguide"]:
        return (f'<a href="{href}">Re-elected 2026</a>' if short else
                f'<a href="{href}">re-elected in 2026</a>')
    return (f'<a href="{href}">Seat won by {esc(w["name"])}</a>' if short else
            f'seat <a href="{href}">won by {esc(w["name"])}</a> in 2026 · '
            f'term ends {esc(s["term_end"])}')


def _sen_table(rows, names):
    """Every sitting senator as one row."""
    out = []
    order = {"guardrails": 0, "mixed": 1, "accelerate": 2}
    for s in rows:
        st = names.get(s["state"], s["state"])
        stance = s.get("stance") or {}
        rec = s.get("record") or s.get("race")
        grade = stance.get("grade") or ""
        gcell = (f'<span class="gradebadge" style="background:'
                 f'{_GRADE_COLORS.get(grade, "#888")}">{esc(grade)}</span>'
                 if grade else '<span class="muted">—</span>')
        lean_cell = (f'<span class="gradebadge" style="background:{rec["lean_color"]};'
                     f'font-size:12px;padding:3px 9px">{esc(rec["lean_label"])}</span>'
                     if rec else '<span class="muted">No record found</span>')
        n_items = len(rec["items"]) if rec else 0
        when = (_sen_2026_outcome(s, short=True)
                if s["on_ballot_2026"] else str(s["next_election"]))
        links = " · ".join(x for x in (
            f'<a href="{esc(s["contact"])}" rel="nofollow">contact</a>' if s.get("contact") else "",
            f'<a href="tel:{esc(s["phone"])}">call</a>' if s.get("phone") else "") if x)
        out.append([
            (f'<a href="#state-{esc(s["state"].lower())}">{esc(st)}</a>', st),
            (f'<a href="#sen-{esc(s["bioguide"].lower())}"><strong>{esc(s["name"])}</strong></a>',
             s["last"] + " " + s["first"]),
            (esc(s["party"]), s["party"]),
            (when, s["next_election"]),
            (gcell, {"A": 0, "B": 1, "C": 2, "D": 3, "F": 4}.get(grade, 5)),
            (lean_cell, order.get(rec["lean"], 3) if rec else 3),
            (str(n_items) if n_items else '<span class="muted">—</span>', n_items),
            (links or '<span class="muted">—</span>', ""),
        ])
    return _sortable_table(
        "sen-table",
        [("State", "text"), ("Senator", "text"), ("Party", "text"),
         ("Next election", "rank"), ("Grade", "rank"), ("Lean", "rank"),
         ("Cited items", "num"), ("Reach", "text")],
        out,
        caption="One row per sitting senator. Grade is the officials-scorecard "
                "grade on a documented action; lean summarises the researched "
                "record. Click a name for every cited item, or a state for both "
                "senators.")


def _hr_table(races):
    """Every 2026 House candidate as one row — 1,161 of them, so the table
    carries its own text filter. A district with a card links to it; the
    rest link to the state's section of the full ballot."""
    rows = []
    for r in races:
        dist = f'{r["abbrev"]}-{r["district"]}'
        target = (f'#race-{r["abbrev"].lower()}-{r["district"].lower()}'
                  if r["contested"] else f'#s-{slugify(r["state"])}')
        for c in r["candidates"]:
            n_items = len(c.get("items") or [])
            rows.append([
                (f'<a href="{target}">{esc(dist)}</a>'
                 + (' <span class="muted">(delegate)</span>' if r.get("delegate") else ""),
                 f'{r["state"]} {int(r["district"]) if r["district"].isdigit() else 0:03d}'),
                (esc(r["state"]), r["state"]),
                (f'<strong>{esc(c["name"])}</strong>'
                 + (' <span class="muted">· incumbent</span>' if c["incumbent"] else "")
                 + (_WON_BADGE if c.get("won") else ""),
                 c["name"]),
                (esc(c["party"]), c["party"]),
                (_sr_lean_badge(c), {"guardrails": 0, "mixed": 1, "accelerate": 2}.get(c["lean"], 3)),
                (str(n_items) if n_items else '<span class="muted">—</span>', n_items),
                (esc(r["pvi"]), r["pvi"]),
            ])
    table = _sortable_table(
        "hr-table",
        [("District", "text"), ("State", "text"), ("Candidate", "text"),
         ("Party", "text"), ("Lean", "rank"), ("Cited items", "num"),
         ("PVI", "text")],
        rows,
        caption="One row per filed candidate. Click a district to jump to its "
                "card, or to the state's section of the full ballot when no "
                "record has been located yet.",
        lazy="data/house-table.json")
    filt = """
<p><input type="search" id="hrtq" placeholder="Filter rows — state, district like TX-33, or a name…"
   oninput="stFilter('hr-table', this.value, 'hrtcount')"
   style="width:100%;max-width:420px;padding:9px;border-radius:8px;
          border:1px solid #2a3a55;background:#0b1220;color:#eaf0f7">
   <span class="muted" id="hrtcount" style="margin-left:8px;font-size:13px"></span></p>
<script>
if(!window.stFilter){window.stFilter=function(id,q,countId){
  var t=document.getElementById(id);
  stLoad(t,function(){
    var qq=q.toLowerCase().trim(); var rows=t.tBodies[0].rows,n=0;
    for(var i=0;i<rows.length;i++){var hit=!qq||rows[i].textContent.toLowerCase().indexOf(qq)>-1;
      rows[i].style.display=hit?'':'none'; if(hit)n++;}
    var c=document.getElementById(countId); if(c)c.textContent=qq?(n+' of '+rows.length+' rows'):'';
  });
};}
</script>"""
    return filt + table


def _candidate_record_rows():
    """Every cited item across the three federal trackers, one row each.

    This is the citable form of the pages: a resident quoting a senator at a
    hearing needs the sentence, the date, and the link, not a card. The
    same rows feed the JSON/CSV download and the RSS feed, so the three
    never disagree.
    """
    import src.house_races as hr
    import src.senators as sn
    rows = []
    for s in sn.senators(with_mentions=False):
        page = f"{SITE_URL}/senators#sen-{s['bioguide'].lower()}"
        st = s.get("stance")
        if st and st.get("source"):
            rows.append({"chamber": "Senate", "role": "senator", "state": s["state"],
                         "district": "", "name": s["name"], "party": s["party"],
                         "kind": "action", "what": st["text"], "date": "",
                         "source": st["source"], "source_name": st.get("source_name") or "",
                         "grade": st.get("grade") or "", "lean": (s.get("record") or {}).get("lean", ""),
                         "as_of": (s.get("record") or {}).get("as_of") or "", "page": page})
        rec = s.get("record")
        if rec:
            for i in rec["items"]:
                rows.append({"chamber": "Senate", "role": "senator", "state": s["state"],
                             "district": "", "name": s["name"], "party": s["party"],
                             "kind": i.get("kind") or "statement", "what": i["what"],
                             "date": i.get("date") or "", "source": i["source"],
                             "source_name": i.get("source_name") or "",
                             "grade": (st or {}).get("grade") or "", "lean": rec["lean"],
                             "as_of": rec.get("as_of") or "", "page": page})
    # Senators-elect: winners not yet on the sitting roster. A re-elected
    # senator's items already came through the loop above (same record), and
    # the 82 losing candidates are no longer published — the race tracker
    # was retired after the election.
    for w in _sw_winners():
        if w["sitting"]:
            continue
        page = f"{SITE_URL}/senate-winners#win-{w['abbrev'].lower()}"
        for i in w["items"]:
            rows.append({"chamber": "Senate", "role": "senator-elect", "state": w["abbrev"],
                         "district": "", "name": w["name"], "party": w["party"],
                         "kind": i.get("kind") or "statement", "what": i["what"],
                         "date": i.get("date") or "", "source": i["source"],
                         "source_name": i.get("source_name") or "", "grade": "",
                         "lean": w["lean"], "as_of": w.get("as_of") or "", "page": page})
    for r in hr.races():
        page = f"{SITE_URL}/house-races#race-{r['abbrev'].lower()}-{r['district'].lower()}"
        for c in r["candidates"]:
            for i in c.get("items") or []:
                rows.append({"chamber": "House", "role": "candidate", "state": r["abbrev"],
                             "district": r["district"], "name": c["name"], "party": c["party"],
                             "kind": "statement", "what": i["what"], "date": i.get("date") or "",
                             "source": i["source"], "source_name": "", "grade": "",
                             "lean": c["lean"], "as_of": c.get("as_of") or "", "page": page})
    # dedupe on (name, source, what) — a senator's graded stance often cites
    # the same release as one of the researched items
    seen, out = set(), []
    for r in rows:
        k = (r["name"], r["source"], r["what"][:80])
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    out.sort(key=lambda r: (r["date"] or r["as_of"] or ""), reverse=True)
    return out


def publish_candidate_records():
    """web/data/candidate-records.{json,csv} + web/feeds/candidate-records.xml."""
    import csv
    import io
    import datetime as _dt
    from email.utils import format_datetime
    rows = _candidate_record_rows()
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "candidate-records.json").write_text(json.dumps({
        "generated": _dt.date.today().isoformat(),
        "license": "CC BY 4.0",
        "note": ("One row per cited item. kind=action is a bill, letter, "
                 "hearing question or investigation; kind=statement is a quote, "
                 "op-ed or campaign line. grade is the officials-scorecard grade "
                 "(sitting officials only); lean summarises the cited items."),
        "count": len(rows), "records": rows}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()) if rows else [])
    w.writeheader()
    w.writerows(rows)
    (WEB / "data" / "candidate-records.csv").write_text(buf.getvalue(), encoding="utf-8")

    feeds = WEB / "feeds"
    feeds.mkdir(parents=True, exist_ok=True)
    # Midnight UTC, not datetime.now(): web/ is committed output, so a
    # wall-clock lastBuildDate rewrites this file on every single build and
    # check_site_fresh.py — which has no ignore list and relies on the build
    # being deterministic — reported web/ as stale every run. A gate that can
    # never pass is a gate people learn to skip. Every other feed on the site
    # already uses this convention.
    now = _dt.datetime.combine(_dt.date.today(), _dt.time(0, 0),
                               tzinfo=_dt.timezone.utc)
    items = []
    for r in rows[:200]:
        d = r["date"] or r["as_of"]
        try:
            dt = _dt.datetime.fromisoformat((d + "-01-01"[len(d) - 4:]) if len(d) < 10 else d)
            dt = dt.replace(tzinfo=_dt.timezone.utc)
        except ValueError:
            dt = now
        who = f"{r['name']} ({r['party']}, {r['state']}" + (f"-{r['district']}" if r["district"] else "") + ")"
        title = f"{who}: {r['what'][:110]}{'…' if len(r['what']) > 110 else ''}"
        desc = (f"{r['what']} Source: {r['source']}"
                + (f" ({r['source_name']})" if r["source_name"] else "")
                + f". Kind: {r['kind']}." + (f" Lean: {r['lean']}." if r["lean"] else "")
                + f" Read {r['as_of']}." if r["as_of"] else "")
        guid = hashlib.sha1(f"{r['name']}|{r['source']}|{r['what'][:80]}".encode()).hexdigest()
        items.append(f"""  <item>
    <title>{esc(title)}</title>
    <link>{esc(r['page'])}</link>
    <guid isPermaLink="false">{guid}</guid>
    <pubDate>{format_datetime(dt)}</pubDate>
    <description>{esc(desc)}</description>
  </item>""")
    (feeds / "candidate-records.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>AI GridWatch — federal officials and candidates on data centers</title>
  <link>{SITE_URL}/senators</link>
  <description>Every newly cited bill, letter, hearing question or statement
  on AI data centers by a sitting U.S. senator or a 2026 Senate or House
  candidate, with the source behind it. From AI GridWatch.</description>
  <language>en-us</language>
  <lastBuildDate>{format_datetime(now)}</lastBuildDate>
{chr(10).join(items)}
</channel></rss>
""", encoding="utf-8")
    return len(rows)


def _records_cite_line(p=""):
    """The "this is citable" strip under each tracker's table heading."""
    return (f'<p class="muted" style="font-size:13px;margin:0 0 10px">Citable and '
            f'subscribable: every row\'s items ship with their source and date. '
            f'<a href="{p}feeds/candidate-records.xml">Subscribe by RSS</a> to new '
            f'records · <a href="{p}data/candidate-records.json">JSON</a> · '
            f'<a href="{p}data/candidate-records.csv">CSV</a> · '
            f'<a href="{p}open-data.html">how to cite</a></p>')


def _sr_lean_badge(c):
    return (f'<span class="gradebadge" style="background:{c["lean_color"]};'
            f'font-size:12px;padding:3px 9px">{esc(c["lean_label"])}</span>')


def _sr_mentions(c):
    """Unreviewed headlines naming this candidate alongside data centers/AI.

    Automated and NOT verified — the same bargain story-tracker.html already
    makes with its live feed. Rendered visually apart from the sourced record
    and labelled on every block, because the whole value of the record above is
    that a human checked it.
    """
    if not c.get("mentions"):
        return ""
    lis = "".join(
        f'<li><a href="{esc(str(m["link"]))}" rel="nofollow">{esc(str(m["title"]))}</a>'
        f'{f" <span class=\'muted\'>({esc(str(m["seen"])[:10])})</span>" if m.get("seen") else ""}</li>'
        for m in c["mentions"] if m.get("link"))
    if not lis:
        return ""
    return (f'<details class="more" style="margin:6px 0 0">'
            f'<summary style="font-size:13px">Recent mentions '
            f'({len(c["mentions"])}) — automated, not verified</summary>'
            f'<p class="muted" style="margin:6px 0;font-size:13px">Headlines that '
            f'name this candidate and mention data centers or AI. Matched by a '
            f'script, read by nobody. A mention is a lead, not a record — do not '
            f'cite one as a position.</p>'
            f'<ul style="font-size:13px;margin:0">{lis}</ul></details>')


_WON_BADGE = (' <span class="gradebadge" style="background:#0ea5e9;'
              'font-size:11px;padding:2px 7px">Won</span>')


def _race_result_html(r):
    """The result line on a race card: who won, how settled it is, and the
    page it was read from. A race with nothing recorded says so rather than
    implying the incumbent held."""
    from src.race_common import RESULT_STATUS
    res = r.get("result")
    if not res:
        return ('<p class="muted" style="margin:0 0 10px"><strong>Result:</strong> '
                'not recorded yet.</p>')
    src = (f' &mdash; <a href="{esc(res["source"])}" rel="nofollow">source</a>, '
           f'read {esc(res.get("as_of") or "date not recorded")}')
    status = RESULT_STATUS.get(res.get("status"), "")
    extra = ""
    if res.get("runoff_date"):
        extra += f' Runoff: {esc(res["runoff_date"])}.'
    if res.get("vote_note"):
        extra += f' {esc(res["vote_note"])}.'
    if res.get("flip"):
        extra += ' The seat changed party.'
    if res.get("note"):
        extra += f' {esc(res["note"])}'
    if not res.get("winner"):
        return (f'<p class="note" style="margin:0 0 10px"><strong>Result:</strong> '
                f'{esc(status.lower() or "open")}.{extra}{src}.</p>')
    off = ("" if r.get("winner_on_roster") else
           ' <span class="muted">(not on the roster read before the primaries)</span>')
    party = f' ({esc(res["winner_party"])})' if res.get("winner_party") else ""
    return (f'<p class="note" style="margin:0 0 10px"><strong>Result:</strong> '
            f'<strong>{esc(res["winner"])}</strong>{party} won{off}. '
            f'<span class="muted">{esc(status)}.</span>{extra}{src}.</p>')


def _sr_candidate(c, abbrev="", method_href="#method"):
    """One candidate block: lean badge, summary, and every cited item.

    A candidate with no located record renders the gap explicitly. It must not
    read as "neutral" — a resident deciding how to vote needs to know the
    difference between a candidate who said nothing and one who said something
    balanced.

    `method_href` points at the "how this page treats silence" note, which
    lives on the race pages — a state page embedding this block has to reach
    it across a directory, so the anchor is a parameter rather than a literal.
    """
    inc = ' <span class="muted">· incumbent</span>' if c["incumbent"] else ""
    head = (f'<p style="margin:0 0 6px"><strong>{esc(c["name"])}</strong> '
            f'<span class="muted">({esc(c["party"])})</span>{inc}'
            f'{_WON_BADGE if c.get("won") else ""} '
            f'{_sr_lean_badge(c)}</p>')
    if c["lean"] == "unrecorded":
        return (f'<div class="sr-cand" data-lean="unrecorded">{head}'
                f'<p class="muted" style="margin:0">No documented statement or '
                f'action on data centers located. Not scored — see '
                f'<a href="{esc(method_href)}">how this page treats silence</a>.</p>'
                f'{_sr_money(abbrev, c["name"])}{_sr_mentions(c)}</div>')
    items = "".join(
        f'<li>{esc(i["what"])} '
        f'<span class="muted">({esc(i["date"]) if i["date"] else "date not recorded"} '
        f'— <a href="{esc(i["source"])}" rel="nofollow">source</a>)</span></li>'
        for i in c["items"])
    if c.get("as_of"):
        # A campaign position months old is not evidence of where someone
        # stands today, so say so rather than showing a bare date.
        warn = (' <strong>&#9203; needs a re-read</strong>' if c.get("stale") else "")
        asof = (f'<p class="muted" style="margin:6px 0 0;font-size:13px">Record read '
                f'{esc(c["as_of"])}.{warn}</p>')
    else:
        asof = ('<p class="muted" style="margin:6px 0 0;font-size:13px">No '
                'verification date recorded.</p>')
    return (f'<div class="sr-cand" data-lean="{esc(c["lean"])}">{head}'
            f'<p style="margin:0 0 6px">{esc(c["summary"])}</p>'
            f'<ul style="margin:0">{items}</ul>'
            f'{_sr_money(abbrev, c["name"])}{asof}{_sr_mentions(c)}</div>')


def _sr_stakes(abbrev):
    """What is actually at stake in this state, from the registries.

    A race page that only quotes candidates is a clippings file. The number of
    data centers already in the state, and the number of localities that have
    already voted a moratorium, is the reason the quotes matter — so it goes on
    the same card, not one click away.
    """
    row = STATE_DC_DF[STATE_DC_DF["abbrev"] == abbrev]
    bits = []
    if not row.empty:
        rec = row.iloc[0]
        # Read effective_status, never status — a lapsed moratorium counted as
        # current is exactly the error this site exists to stop.
        mora = MORATORIUMS_DF[
            (MORATORIUMS_DF["state"] == abbrev)
            & (MORATORIUMS_DF["effective_status"] != "Expired")]
        bits.append(f'{int(rec["dc_count"])} data centers')
        bits.append(f'{rec["twh_year"]:g} TWh/year')
        if len(mora):
            bits.append(f'{len(mora)} local moratorium'
                        f'{"s" if len(mora) != 1 else ""} in force')
    if not bits:
        return ""
    return (f'<p class="muted" style="margin:0 0 10px;font-size:13px">'
            f'<strong>At stake in this state:</strong> ' + " · ".join(bits)
            + '</p>')


def _sr_money(abbrev, name):
    """Tech / utility campaign money for one candidate, if the FEC pull has run.

    Renders nothing at all when data/senate_money.json is absent. An empty
    money line would read as "took nothing", which is a claim we have not
    checked — so an unrun pipeline shows no line rather than a zero.
    """
    rec = _SENATE_MONEY.get(f"{abbrev}|{name}")
    if not rec:
        return ""
    return (f'<p class="muted" style="margin:6px 0 0;font-size:13px">'
            f'<strong>Tech &amp; utility PAC money:</strong> '
            f'${rec["total"]:,.0f} from {rec["donors"]} committees '
            f'(FEC, cycle {esc(str(rec["cycle"]))}, pulled '
            f'{esc(str(rec["pulled"]))}) — '
            f'<a href="{esc(rec["source"])}" rel="nofollow">FEC record</a></p>')


def _sw_winners():
    """Memoised: winners() re-reads the story archive, and the state pages
    call this 51 times."""
    global _SW_ROWS
    if _SW_ROWS is None:
        import src.senate_winners as sw
        _SW_ROWS = sw.winners()
    return _SW_ROWS


_SW_ROWS = None


def _sw_items(items):
    return "".join(
        f'<li>{esc(i["what"])} <span class="muted">('
        f'{esc(i["date"]) if i.get("date") else "date not recorded"} — '
        f'<a href="{esc(i["source"])}" rel="nofollow">'
        f'{esc(i.get("source_name") or "source")}</a>)</span></li>'
        for i in items)


def _sw_result_line(w):
    """Who won, by how much, how settled it is, and the page it was read
    from. `called` stays `called` until the state itself certifies."""
    from src.race_common import RESULT_STATUS
    res = w["result"]
    bits = []
    if res.get("vote_note"):
        bits.append(f'{esc(res["vote_note"])}.')
    if w["flip"]:
        bits.append("The seat changed party.")
    if not w["sitting"]:
        bits.append(f'Takes the seat held by {esc(w["seat_held_by"])} '
                    f'({esc(w["seat_held_party"])}).')
    if res.get("note"):
        bits.append(esc(res["note"]))
    status = RESULT_STATUS.get(res.get("status"), "")
    return (f'<p class="note" style="margin:0 0 10px"><strong>Result:</strong> '
            f'won{" the special election" if w["special"] else ""}. '
            f'<span class="muted">{esc(status)}.</span> {" ".join(bits)} '
            f'&mdash; <a href="{esc(res["source"])}" rel="nofollow">source</a>, '
            f'read {esc(res.get("as_of") or "date not recorded")}.</p>')


def _sw_badges(w):
    kind = ('<span class="gradebadge" style="background:#0ea5e9;font-size:11px;'
            'padding:2px 7px">Re-elected</span>' if w["sitting"] else
            '<span class="gradebadge" style="background:#8b5cf6;font-size:11px;'
            'padding:2px 7px">New senator</span>')
    flip = (' <span class="gradebadge" style="background:#475569;font-size:11px;'
            'padding:2px 7px">Seat flipped</span>' if w["flip"] else "")
    return kind + flip


def _sw_card(w, p="", compact=False):
    """One winner: the result, who they are, and every cited item — actions
    and statements in separate lists, because a bill introduced is something
    a resident can hold a senator to and a campaign line is a promise.

    `p` is the path prefix (state pages sit one directory down); `compact`
    drops the stakes line and state-page link a state page already carries.
    """
    st = w["abbrev"].lower()
    stance = w.get("stance")
    grade = ""
    if stance and stance.get("grade"):
        grade = (f' <span class="gradebadge" style="background:'
                 f'{_GRADE_COLORS.get(stance["grade"], "#888")}">'
                 f'{esc(stance["grade"])}</span>')
    head = (f'<h3 style="margin:0 0 6px">'
            f'{"" if compact else esc(w["state"]) + " — "}{esc(w["name"])} '
            f'<span class="muted" style="font-weight:400">({esc(w["party"])})</span></h3>'
            f'<p style="margin:0 0 8px">{_sw_badges(w)} {_sr_lean_badge(w)}{grade}</p>')
    parts = [head, _sw_result_line(w)]
    if not compact:
        parts.append(_sr_stakes(w["abbrev"]))
    if w.get("background"):
        parts.append(f'<p class="muted" style="margin:0 0 8px">{esc(w["background"])}</p>')
    if stance:
        src = (f' <span class="muted">— <a href="{esc(stance["source"])}" '
               f'rel="nofollow">{esc(stance["source_name"])}</a></span>'
               if stance.get("source") else "")
        parts.append(f'<p style="margin:0 0 8px"><strong>Graded action '
                     f'(<a href="{p}scorecard.html">scorecard</a>):</strong> '
                     f'{esc(stance["text"])}{src}</p>')
    if w["items"]:
        parts.append(f'<p style="margin:0 0 8px"><strong>The record in short:</strong> '
                     f'{esc(w["summary"] or "")}</p>')
        if w["actions"]:
            parts.append(f'<p style="margin:0 0 2px"><strong>What they have done</strong> '
                         f'<span class="muted">— bills, votes, letters, formal acts</span></p>'
                         f'<ul style="margin:0 0 8px">{_sw_items(w["actions"])}</ul>')
        if w["statements"]:
            parts.append(f'<p style="margin:0 0 2px"><strong>What they have said</strong> '
                         f'<span class="muted">— promises, not actions</span></p>'
                         f'<ul style="margin:0 0 8px">{_sw_items(w["statements"])}</ul>')
        parts.append(f'<p class="muted" style="margin:0;font-size:13px">Record read '
                     f'{esc(w["as_of"] or "— no verification date recorded")}.</p>')
    else:
        parts.append(f'<p class="muted" style="margin:0">No documented statement or '
                     f'action on data centers located'
                     + (f' (searched {esc(w["as_of"])})' if w.get("as_of") else "")
                     + f'. Not scored — see <a href="{p}senate-winners.html#method">'
                       f'how this page treats silence</a>.</p>')
    parts.append(_sr_money(w["abbrev"], w["name"]))
    parts.append(_sr_mentions(w))
    links = []
    if w["sitting"]:
        links.append(f'<a class="btn ghost" href="{p}senators.html#write-{st}">'
                     f'Write to {esc(w["name"])} &rarr;</a>')
        links.append(f'<a class="btn ghost" href="{p}senators.html#sen-'
                     f'{esc(w["bioguide"].lower())}">On the senators page</a>')
    else:
        links.append(f'<a class="btn ghost" href="{p}senators.html#state-{st}">'
                     f'Who holds the seat until they are sworn in</a>')
    if not compact:
        links.append(f'<a class="btn ghost" href="{p}states/{slugify(w["state"])}.html">'
                     f'{esc(w["state"])} data-center page</a>')
    else:
        links.append(f'<a class="btn ghost" href="{p}senate-winners.html#win-{st}">'
                     f'All 2026 Senate winners &rarr;</a>')
    parts.append(f'<p style="margin:10px 0 0">{" ".join(links)}</p>')
    if compact:
        return "".join(parts)
    return (f'<section class="card" id="win-{st}" data-state="{esc(w["state"].lower())}" '
            f'data-names="{esc(w["name"].lower())}" '
            f'data-new="{"0" if w["sitting"] else "1"}" '
            f'data-documented="{"1" if w["documented"] else "0"}">'
            + "".join(parts) + '</section>')


def _sw_table(rows):
    order = {"guardrails": 0, "mixed": 1, "accelerate": 2, "consensus": 3}
    out = []
    for w in rows:
        st = w["abbrev"].lower()
        out.append([
            (f'<a href="#win-{st}">{esc(w["state"])}</a>', w["state"]),
            (f'<a href="#win-{st}"><strong>{esc(w["name"])}</strong></a>',
             w["name"].split()[-1]),
            (esc(w["party"]), w["party"]),
            ("New" + (" · flipped" if w["flip"] else "") if not w["sitting"]
             else "Re-elected", 0 if not w["sitting"] else 1),
            (_sr_lean_badge(w) if w["items"] else
             '<span class="muted">No record found</span>', order.get(w["lean"], 4)),
            (str(len(w["actions"])) if w["actions"] else '<span class="muted">—</span>',
             len(w["actions"])),
            (str(len(w["statements"])) if w["statements"] else
             '<span class="muted">—</span>', len(w["statements"])),
            (esc(w["result"].get("vote_note") or "—"), w["result"].get("vote_note") or ""),
        ])
    return _sortable_table(
        "sw-table",
        [("State", "text"), ("Winner", "text"), ("Party", "text"),
         ("Seat", "rank"), ("Lean", "rank"), ("Actions", "num"),
         ("Statements", "num"), ("Margin", "text")],
        out,
        caption="One row per seat decided in 2026. Lean summarises only the "
                "cited items; “No record found” is a gap, not a position. "
                "Actions are bills, votes, letters and formal acts; statements "
                "are quotes and campaign planks.")


def _sw_handover(rows):
    """The seats changing hands: the outgoing senator's documented lean next
    to the incoming one's. Both columns are summaries of cited items only —
    a blank on either side is a gap in the record, not a neutral position."""
    import src.senators as sn
    import src.race_common as rc
    cur = {(s["state"], rc.norm(s["name"]).split()[-1]): s
           for s in sn.senators(with_mentions=False)}

    def badge(label, color):
        return (f'<span class="gradebadge" style="background:{color};font-size:12px;'
                f'padding:3px 9px">{esc(label)}</span>')

    trs = ""
    for w in rows:
        if w["sitting"]:
            continue
        old = cur.get((w["abbrev"], rc.norm(w["seat_held_by"]).split()[-1]))
        orec = (old or {}).get("record") or (old or {}).get("race")
        ocell = (badge(orec["lean_label"], orec["lean_color"]) if orec else
                 '<span class="muted">No record found</span>')
        ncell = (badge(w["lean_label"], w["lean_color"]) if w["items"] else
                 '<span class="muted">No record found</span>')
        oname = (f'<a href="senators.html#sen-{esc(old["bioguide"].lower())}">'
                 f'{esc(w["seat_held_by"])}</a>' if old else esc(w["seat_held_by"]))
        trs += (f'<tr><td><a href="#win-{w["abbrev"].lower()}">{esc(w["state"])}</a></td>'
                f'<td>{oname} <span class="muted">({esc(w["seat_held_party"])})</span></td>'
                f'<td>{ocell}</td>'
                f'<td><strong>{esc(w["name"])}</strong> '
                f'<span class="muted">({esc(w["party"])})</span></td>'
                f'<td>{ncell}</td></tr>')
    return (f'<div class="table-scroll"><table><tr><th>State</th><th>Leaving</th>'
            f'<th>Their record</th><th>Arriving</th><th>Their record</th></tr>'
            f'{trs}</table></div>')


def build_senate_winners():
    """The 35 people who won a Senate seat in 2026, and what each has on the
    record about data centers. Replaces the 117-candidate race tracker."""
    import src.senate_winners as sw
    import src.race_common as rc

    rows = _sw_winners()
    cov = sw.coverage(rows)
    bl = cov["by_lean"]
    new = [w for w in rows if not w["sitting"]]
    back = [w for w in rows if w["sitting"]]

    chips = (
        f'<span class="stat"><b>{cov["winners"]}</b><span>seats decided</span></span>'
        f'<span class="stat"><b>{cov["new"]}</b><span>new senators</span></span>'
        f'<span class="stat"><b>{cov["flips"]}</b><span>seats that changed party</span></span>'
        f'<span class="stat"><b>{cov["documented"]}</b><span>winners with a documented record</span></span>'
        f'<span class="stat"><b>{cov["items"]}</b><span>cited items, {cov["actions"]} of them actions</span></span>')

    def lean_row(label, group):
        n = lambda k: sum(1 for w in group if w["lean"] == k)
        return (f'<tr><td><strong>{esc(label)}</strong></td><td>{len(group)}</td>'
                f'<td>{n("guardrails")}</td><td>{n("mixed")}</td><td>{n("accelerate")}</td>'
                f'<td>{n("consensus") + n("unrecorded")}</td></tr>')

    lean_table = (
        '<div class="table-scroll"><table><tr><th></th><th>Winners</th><th>Guardrails</th>'
        '<th>Mixed</th><th>Accelerate</th><th>No scored record</th></tr>'
        + lean_row("New senators", new) + lean_row("Re-elected", back)
        + lean_row("All 2026 winners", rows) + '</table></div>')

    legend = "".join(
        f'<li><span class="gradebadge" style="background:{color};font-size:12px;'
        f'padding:3px 9px">{esc(label)}</span> — {esc(desc)}</li>'
        for k, (label, desc, color) in rc.LEANS.items()
        if k != "consensus" or bl["consensus"])

    jump = '<div class="statelist">' + "".join(
        f'<a href="#win-{w["abbrev"].lower()}">{esc(w["state"])}</a>'
        for w in rows) + "</div>"

    uncertified = cov["winners"] - cov["certified"]
    cert_note = (
        f'<p class="note"><strong>{uncertified} of {cov["winners"]} results are '
        f'recorded as called, not certified.</strong> A news organisation\'s call '
        f'is not a state certification; each result below links the page it was '
        f'read from and the date it was read.</p>' if uncertified else "")

    body = f"""
<header>
  <div class="kicker">U.S. Senate · elected 2026</div>
  <h1>The 2026 Senate winners on AI data centers</h1>
  <p class="sub">The election is over. Thirty-five Senate seats were decided,
  and the people who won them will vote on federal siting, tax and ratepayer
  bills for the next six years. This page is what each of them has actually
  done and said about data centers — every claim with the link behind it — so
  you can hold your senator to it.</p>
  <div class="stats">{chips}</div>
  {cert_note}
</header>

<div class="freshness"><p><strong>Actions and promises are kept apart.</strong>
A bill introduced or a vote cast is something a senator did. A campaign plank
is something a candidate said while asking for the job — and {cov["new"]} of
these {cov["winners"]} winners have never cast a Senate vote. Where a winner
has nothing on the record, the page says <em>no record found</em>; it does not
guess from party. Found something we missed? <a href="#method">Send it</a>.</p></div>

<div class="panel" style="margin:18px 0">
  <label for="swq"><strong>Find your senator</strong></label>
  <input id="swq" type="search" placeholder="Type a state or a name…"
         style="width:100%;max-width:420px;padding:9px;margin-top:6px;
                border-radius:8px;border:1px solid #2a3a55;background:#0b1220;
                color:#eaf0f7" oninput="swFilter()">
  <label class="muted" style="display:block;margin-top:8px;font-size:13px">
    <input type="checkbox" id="swnew" onchange="swFilter()"> Only new senators</label>
  <p class="muted" id="swcount" style="margin:8px 0 0"></p>
</div>
{jump}

<h2 id="class">What the class of 2026 has on the record</h2>
{lean_table}
<p class="muted" style="font-size:13px">“No scored record” means nothing was
located, or the only item is a near-unanimous House vote. A lean summarises
the cited items below on one axis — does this person's documented position
make data centers pay their own way and give host communities a say? It is
not a grade.</p>

<h2 id="table">Every winner at a glance</h2>
{_records_cite_line()}
{_sw_table(rows)}

<h2 id="handover">The {cov["new"]} seats changing hands</h2>
<p class="muted">The senator leaving and the senator arriving, each with the
lean of their own documented record. A change in the right-hand column is a
change in what is on paper, not a forecast of a vote.</p>
{_sw_handover(rows)}

<h2 id="new">New senators</h2>
<p class="muted">{len(new)} winners who were not sitting senators. Most of what
is below is campaign record or a record from another office; none of it is a
Senate vote yet.</p>
{''.join(_sw_card(w) for w in new)}

<h2 id="returning">Re-elected senators</h2>
<p class="muted">{len(back)} sitting senators who kept their seats. Their Senate
record and their 2026 campaign record are merged here, and the same record
appears on <a href="senators.html">the page for all 100 senators</a>.</p>
{''.join(_sw_card(w) for w in back)}

<section id="method">
  <h2>How this page is built</h2>
  <p><strong>Who won is read from the results file, never inferred.</strong>
  Each result carries the page it was read from, the date, and whether it is
  a call or a state certification.</p>
  <p><strong>Every winner was researched again after the election.</strong>
  Their own releases, congress.gov, state legislative and executive records,
  and the reputable press were searched for bills, votes, vetoes, letters,
  hearing questions and on-the-record statements about data centers, the
  power bills and water they affect, and the tax breaks and siting rules
  that govern them. Each item kept was opened at its source and confirmed to
  name the winner doing or saying the thing. An item whose page could not be
  opened was left out rather than published from a search snippet.</p>
  <p><strong>Silence is disclosed, never scored.</strong> {esc(rc.LEAN_NOTE)}</p>
  <p><strong>This is not the officials scorecard.</strong> The
  <a href="scorecard.html">A–F scorecard</a> grades sitting officials on a
  documented action. A winner who already holds office may carry a grade
  here; a newcomer cannot, because a campaign promise is not an action.</p>
  <p><strong>Where the other 82 candidates went.</strong> Until the election
  this address tracked all 117 filed candidates. The people who lost hold no
  federal office and their campaign statements bind nobody, so the page now
  covers the winners only. Sitting senators who lost keep their record on
  <a href="senators.html">the senators page</a> until their term ends.</p>
  {provenance_html("SENATE_WINNERS_2026")}
  <h3>Lean labels</h3>
  <ul>{legend}</ul>
  <h3>Found something we missed?</h3>
  <p>A bill, a vote, a statement, a local news story — send the link and we
  will read it. <a href="about.html">Contact</a>.</p>
</section>

<section>
  <h2>See also</h2>
  <ul>
    <li><a href="senators.html">All 100 senators</a> — the sitting Senate,
      with a letter, call script and meeting request for yours.</li>
    <li><a href="house-races.html">2026 House races</a> — all 435 districts.</li>
    <li><a href="scorecard.html">Officials scorecard</a> — A–F grades on
      documented actions.</li>
    <li><a href="moratoriums.html">Moratorium tracker</a> — what communities
      in these states have already passed.</li>
    <li><a href="states/index.html">Your state page</a> — the data centers,
      megawatts and rate pressure behind the result.</li>
  </ul>
</section>

<script>
function swFilter(){{
  var q=(document.getElementById('swq').value||'').toLowerCase().trim();
  var nw=document.getElementById('swnew').checked;
  var cards=document.querySelectorAll('section.card[data-state]'),n=0;
  cards.forEach(function(c){{
    var hit=(!q||c.dataset.state.indexOf(q)>-1||c.dataset.names.indexOf(q)>-1)
            &&(!nw||c.dataset.new==='1');
    c.style.display=hit?'':'none'; if(hit)n++;
  }});
  document.getElementById('swcount').textContent=
    (q||nw)?(n+' winner'+(n===1?'':'s')+' shown'):'';
}}
</script>"""

    return page(
        "2026 Senate winners on AI data centers — AI GridWatch",
        "What each of the 35 senators elected in 2026 has done and said about "
        "AI data centers, power bills and local control — actions and campaign "
        "promises kept apart, every claim sourced.",
        body, f"{SITE_URL}/senate-winners",
        jsonld=_breadcrumb(("Home", SITE_URL),
                           ("Senate winners 2026", f"{SITE_URL}/senate-winners")))


def _race_phase_banner(cov, what):
    """Campaign-time vs archive-time framing, derived from the date.

    Before the election this is a voter guide. After it, the same records
    become the more useful artifact: what each winner promised, to hold them
    to. Derived from ELECTION_DATE so the daily rebuild flips it with no edit.
    """
    if cov["phase"] == "campaign":
        return (f'<p class="note"><strong>{cov["days_to_election"]} days to the '
                f'election.</strong> Records are still moving — candidates are '
                f'publishing platforms weekly. Check the read date on any entry '
                f'before you quote it.</p>')
    if cov["phase"] == "election_day":
        return ('<p class="note"><strong>Election day.</strong> This page '
                'freezes as a record of what each candidate said before the '
                'vote.</p>')
    recorded = (f' Results are recorded for <strong>{cov["results"]} of '
                f'{cov["races"]}</strong> races, each linked to the page it '
                f'was read from'
                + (f'; {cov["results_open"]} more are in a runoff or not yet '
                   f'called' if cov.get("results_open") else "")
                + f'. {cov["winners_documented"]} of the winners have a '
                  f'documented data-center record here.'
                if cov.get("results") else
                ' Results have not been recorded here yet.')
    return (f'<p class="note"><strong>The election was '
            f'{cov["days_since_election"]} days ago.</strong>{recorded} This page is now '
            f'an archive: what each {what} promised about data centers while '
            f'asking for the job. Hold the winners to it — and see the '
            f'<a href="scorecard.html">officials scorecard</a> for what they '
            f'have actually done since.</p>')


def _hr_race_card(r):
    from src.house_races import ROSTER_AS_OF
    src = (f'<a href="{esc(r["roster_source"])}" rel="nofollow">state candidate '
           f'list</a>' if r["roster_source"] else
           '<span class="muted">no roster source recorded</span>')
    inc = (" · ".join(f"{esc(n)} ({esc(p)})" for n, p in
                      zip(r["incumbents"], r["incumbent_parties"]))
           or '<span class="muted">open seat</span>')
    dele = (' <span class="muted">(non-voting delegate)</span>'
            if r.get("delegate") else "")
    state_pg = f'states/{slugify(r["state"])}.html'
    return f"""
<section class="card" id="race-{esc(r['abbrev'].lower())}-{esc(r['district'].lower())}"
         data-state="{esc(r['state'].lower())}"
         data-names="{esc(' '.join(c['name'] for c in r['candidates']).lower())}"
         data-dist="{esc((r['abbrev'] + '-' + r['district']).lower())}">
  <h3 style="margin:0 0 4px">{esc(r['abbrev'])}-{esc(r['district'])}{dele}</h3>
  <p class="muted" style="margin:0 0 10px">{esc(r['state'])} · PVI
     {esc(r['pvi'])} · {inc} · {esc('; '.join(r['statuses']) or 'status not recorded')}</p>
  {_race_result_html(r)}
  {_sr_stakes(r['abbrev'])}
  {''.join(_sr_candidate(c, r['abbrev']) for c in r['candidates'])}
  <p class="src" style="margin:10px 0 0">Ballot roster: {src} (read
     {esc(ROSTER_AS_OF)}) · <a href="{esc(state_pg)}">{esc(r['state'])}
     data-center page</a></p>
</section>"""


def _hr_compact_row(r):
    """One district as a table row — how 440 races fit on one page."""
    chips = " ".join(
        f'<span class="gradebadge" style="background:{c["lean_color"]};'
        f'font-size:11px;padding:2px 7px">{esc(c["name"])}'
        f'{" ★" if c["incumbent"] else ""}{" ✓" if c.get("won") else ""}</span>'
        for c in r["candidates"]) or '<span class="muted">no candidates listed</span>'
    inc = " · ".join(esc(n) for n in r["incumbents"]) or "open seat"
    anchor = f"race-{r['abbrev'].lower()}-{r['district'].lower()}"
    label = f"{r['abbrev']}-{r['district']}"
    cell_ = (f'<a href="#{anchor}">{esc(label)}</a>' if r["contested"]
             else esc(label))
    res = r.get("result") or {}
    if res.get("winner"):
        won = (f'<a href="{esc(res["source"])}" rel="nofollow">{esc(res["winner"])}</a>'
               + (' <span class="muted">(flip)</span>' if res.get("flip") else ""))
    elif res:
        from src.race_common import RESULT_STATUS
        won = f'<span class="muted">{esc(RESULT_STATUS.get(res.get("status"), "open"))}</span>'
    else:
        won = '<span class="muted">not recorded</span>'
    return (f'<tr><td><strong>{cell_}</strong></td>'
            f'<td>{esc(r["pvi"])}</td><td>{esc(inc)}</td><td>{won}</td>'
            f'<td>{chips}</td></tr>')


def build_house_races():
    """Where every 2026 U.S. House candidate stands on AI data centers."""
    import src.house_races as hr

    races = hr.races()
    cov = hr.coverage()
    documented = [r for r in races if r["contested"]]
    grouped = hr.by_state()

    legend = "".join(
        f'<li><span class="gradebadge" style="background:{color};font-size:12px;'
        f'padding:3px 9px">{esc(label)}</span> — {esc(desc)}</li>'
        for label, desc, color in hr.LEANS.values())

    chips = (
        f'<span class="stat"><b>{cov["races"]}</b><span>districts on the ballot</span></span>'
        f'<span class="stat"><b>{cov["candidates"]}</b><span>candidates filed</span></span>'
        f'<span class="stat"><b>{cov["documented"]}</b><span>with a documented record</span></span>'
        f'<span class="stat"><b>{cov["consensus"]}</b><span>on the record only for the 417-3 vote</span></span>'
        f'<span class="stat"><b>{cov["mentions"]}</b><span>unverified mentions queued</span></span>')

    state_sections = []
    for state, rows in grouped.items():
        body = ('<table><thead><tr><th>District</th><th>PVI</th>'
                '<th>Incumbent</th><th>Winner</th>'
                '<th>Candidates (★ = incumbent, ✓ = won)</th></tr>'
                '</thead><tbody>'
                + "".join(_hr_compact_row(r) for r in rows)
                + '</tbody></table>')
        state_sections.append((esc(state), body))

    body = f"""
<header>
  <div class="kicker">2026 U.S. House</div>
  <h1>Where your House candidates stand on AI data centers</h1>
  <p class="sub">Every district on the 2026 ballot — {cov["races"]} of them,
  {cov["candidates"]} candidates — and what each one has actually said or done
  about data centers, with the link behind it. Your representative votes on the
  federal rules; your county votes on the project. This is the federal half.</p>
  <div class="stats">{chips}</div>
  {_race_phase_banner(cov, "representative")}
</header>

<div class="freshness"><p><strong>Coverage here is very low, and saying so is
the point.</strong> {cov["documented"]} of {cov["candidates"]} candidates have a
documented data-center record. Another {cov["consensus"]} are on the record
only for voting yes when the House passed the Ratepayer Protection Act 417-3
(<a href="https://clerk.house.gov/evs/2026/roll312.xml" target="_blank"
rel="noopener">roll call 312</a>). That vote is listed on their records but
labelled <em>Consensus vote only</em> and never scored, because a vote nearly
every member cast says little about any one of them. The rest show <em>no
record found</em> — never "neutral". At 440 districts this page starts as a complete
<em>ballot</em> and an almost-empty <em>record</em>; it fills in as
<code>scan_candidate_records.py</code> surfaces leads and a human verifies them.
<a href="#method">How that works</a>.</p></div>

<div class="panel" style="margin:18px 0">
  <label for="srq"><strong>Find your district</strong></label>
  <input id="srq" type="search" placeholder="State, candidate name, or DIST like TX-33…"
         style="width:100%;max-width:420px;padding:9px;margin-top:6px;
                border-radius:8px;border:1px solid #2a3a55;background:#0b1220;
                color:#eaf0f7" oninput="srFilter()">
  <p class="muted" id="srcount" style="margin:8px 0 0"></p>
</div>

<h2 id="table">Every candidate at a glance</h2>
{_records_cite_line()}
{_hr_table(races)}

<h2 id="documented">Districts with a documented record</h2>
<p class="muted">{len(documented)} of {cov["races"]}. Everything else is in the
state tables below.</p>
{''.join(_hr_race_card(r) for r in documented)}

<h2 id="all">Every district, by state</h2>
<p class="muted">The full ballot. A name in colour has a record; grey means
none has been located. Click a linked district to jump to its card.</p>
{_sections_shell(state_sections, open_first=False)}

<section id="method">
  <h2>How this page is built, and how it stays current</h2>
  <p><strong>The ballot is primary-sourced.</strong> Every district links the
  state election authority's own certified candidate list. 435 voting districts
  plus 5 non-voting delegates, and where mid-decade redistricting put two
  sitting members in one seat, both are shown.</p>
  <p><strong>Every claim carries its own link and date</strong>, and a record
  older than {esc(str(__import__('src.race_common', fromlist=['x']).STALE_AFTER_DAYS))}
  days is flagged as needing a re-read rather than shown as current.</p>
  <p><strong>Silence is disclosed, never scored.</strong> {esc(hr.LEAN_NOTE)}</p>
  <p><strong>Records are promoted by a human, never by a script.</strong>
  <code>scripts/scan_candidate_records.py</code> mines the news archive for a
  candidate's name alongside data-center terms and files what it finds into
  <code>data/candidate_record_candidates.json</code>. It never writes this
  registry — promotion is where <code>source</code> and <code>as_of</code> come
  from, and those are the two fields that make a claim quotable at a hearing.
  <code>scripts/verify_candidate_records.py</code> then re-checks every
  published link and flags what has gone stale or dead.</p>
  <p><strong>“Recent mentions” are not records.</strong> Where a card
  shows them, they are unreviewed headlines matched by script — the same
  bargain <a href="story-tracker.html">the story tracker</a> already makes.
  They are leads for the queue, and the page says so on every block.</p>
  <h3>Lean labels</h3>
  <ul>{legend}</ul>
  <h3>Found something we missed?</h3>
  <p>A statement, a bill, a vote, a local story — send the link and we will
  read it. <a href="about.html">Contact</a>.</p>
  <p class="muted">Election day: {esc(hr.ELECTION_DATE)}. Ballot read
  {esc(hr.ROSTER_AS_OF)}.</p>
  {provenance_html("HOUSE_RACES_2026")}
</section>

<section>
  <h2>See also</h2>
  <ul>
    <li><a href="senate-winners.html">2026 Senate winners</a> — the 35 people
      who won the other half of the federal ballot.</li>
    <li><a href="senators.html">All 100 senators</a> — the sitting Senate,
      not just the seats on the ballot.</li>
    <li><a href="scorecard.html">Officials scorecard</a> — A–F grades for
      sitting members on their actual votes.</li>
    <li><a href="moratoriums.html">Moratorium tracker</a> — what communities
      have already passed locally.</li>
    <li><a href="states/index.html">Your state page</a> — the megawatts behind
      the race.</li>
  </ul>
</section>

<script>
function srFilter(){{
  var q=(document.getElementById('srq').value||'').toLowerCase().trim();
  var cards=document.querySelectorAll('section.card[data-state]'),n=0;
  cards.forEach(function(c){{
    var hit=!q||c.dataset.state.indexOf(q)>-1||c.dataset.names.indexOf(q)>-1
            ||(c.dataset.dist&&c.dataset.dist.indexOf(q)>-1);
    c.style.display=hit?'':'none'; if(hit)n++;
  }});
  var rows=document.querySelectorAll('table tbody tr');
  rows.forEach(function(r){{
    r.style.display=(!q||r.textContent.toLowerCase().indexOf(q)>-1)?'':'none';
  }});
  document.getElementById('srcount').textContent=
    q?(n+' card'+(n===1?'':'s')+' and matching table rows shown'):'';
}}
</script>"""

    return page(
        "2026 House candidates on AI data centers — AI GridWatch",
        "Every 2026 U.S. House candidate's documented position on AI data "
        "centers, sourced claim by claim, with the ballot read from each "
        "state's own certified candidate list.",
        body, f"{SITE_URL}/house-races",
        jsonld=_breadcrumb(("Home", SITE_URL),
                           ("House races 2026", f"{SITE_URL}/house-races")))

@functools.lru_cache(maxsize=1)
def _senators_by_state():
    """All 100 sitting senators keyed by postal abbreviation (see src/senators.py)."""
    import src.senators as sn
    out = {}
    for s in sn.senators():
        out.setdefault(s["state"], []).append(s)
    return out


def _sen_block(s):
    """One sitting senator: seat facts, the graded action if any, the 2026
    campaign record if they are on this year's ballot, and automated mentions.

    The two record kinds are kept visibly apart. A bill introduced is an
    action a resident can hold the senator to; a campaign line is a promise.
    Rendering them in one list would launder the second into the first.
    """
    rank = "senior" if s.get("state_rank") == "senior" else "junior"
    if s["on_ballot_2026"]:
        when = _sen_2026_outcome(s)
    else:
        when = f'next on the ballot {s["next_election"]}'
    stance = s.get("stance")
    race = s.get("race")
    if stance and stance["grade"]:
        badge = (f'<span class="gradebadge" style="background:'
                 f'{_GRADE_COLORS.get(stance["grade"], "#888")}">'
                 f'{esc(stance["grade"])}</span> ')
    else:
        badge = ""
    links = " · ".join(x for x in (
        f'<a href="{esc(s["website"])}" rel="nofollow">site</a>' if s.get("website") else "",
        f'<a href="{esc(s["contact"])}" rel="nofollow">contact</a>' if s.get("contact") else "",
        f'<a href="tel:{esc(s["phone"])}">{esc(s["phone"])}</a>' if s.get("phone") else "",
    ) if x)
    head = (f'<p style="margin:0 0 6px">{badge}<strong>{esc(s["name"])}</strong> '
            f'<span class="muted">({esc(s["party"])}) · {rank} senator · '
            f'{when}</span></p>')
    parts = [head]
    if stance:
        src = (f' <span class="muted">— <a href="{esc(stance["source"])}" '
               f'rel="nofollow">{esc(stance["source_name"])}</a></span>'
               if stance.get("source") else "")
        parts.append(f'<p style="margin:0 0 6px"><strong>Documented action:</strong> '
                     f'{esc(stance["text"])}{src}</p>')
    record = s.get("record")
    if record:
        items = "".join(
            f'<li><span class="muted" style="font-size:12px;text-transform:uppercase;'
            f'letter-spacing:.03em">{"Action" if i.get("kind") == "action" else "Statement"}</span> '
            f'{esc(i["what"])} <span class="muted">('
            f'{esc(i["date"]) if i["date"] else "date not recorded"} — '
            f'<a href="{esc(i["source"])}" rel="nofollow">'
            f'{esc(i.get("source_name") or "source")}</a>)</span></li>'
            for i in record["items"])
        asof = (f' <span class="muted">Record read {esc(record["as_of"])}.</span>'
                if record.get("as_of") else "")
        parts.append(
            f'<p style="margin:0 0 4px"><strong>Documented record</strong> '
            f'<span class="gradebadge" style="background:{record["lean_color"]};'
            f'font-size:12px;padding:3px 9px">{esc(record["lean_label"])}</span> '
            f'— {esc(record["summary"])}{asof}</p><ul style="margin:0">{items}</ul>')
    if race:
        items = "".join(
            f'<li>{esc(i["what"])} <span class="muted">('
            f'{esc(i["date"]) if i["date"] else "date not recorded"} — '
            f'<a href="{esc(i["source"])}" rel="nofollow">source</a>)</span></li>'
            for i in race["items"])
        asof = (f' <span class="muted">Record read {esc(race["as_of"])}.</span>'
                if race.get("as_of") else "")
        parts.append(
            f'<p style="margin:0 0 4px"><strong>2026 campaign record</strong> '
            f'<span class="gradebadge" style="background:{race["lean_color"]};'
            f'font-size:12px;padding:3px 9px">{esc(race["lean_label"])}</span> '
            f'— {esc(race["summary"])}{asof}</p><ul style="margin:0">{items}</ul>')
    if not (stance or race or record):
        parts.append('<p class="muted" style="margin:0">No documented statement '
                     'or action on data centers located. Not scored — see '
                     '<a href="#method">how this page treats silence</a>.</p>')
    parts.append(_sr_mentions(s))
    if links:
        parts.append(f'<p class="muted" style="margin:6px 0 0;font-size:13px">'
                     f'Reach them: {links}</p>')
    return (f'<div class="sr-cand" id="sen-{esc(s["bioguide"].lower())}" '
            f'data-documented="{"1" if s["documented"] else "0"}">'
            + "".join(parts) + '</div>')


def _sen_write_section(rows, names):
    """Contact links plus three editable templates, filled in client-side.

    Same bargain as the Start here wizard: plain JS, one JSON blob, no
    requests — and a download at the end so the letter can leave the page.
    The templates ask for one specific, sourced thing (the ratepayer bills
    already cited on this page) rather than for vague concern, because a
    staffer logs a letter by the bill it names. A senator who already
    cosponsored gets a thank-you-and-keep-going version instead of an ask;
    sending the ask to a cosponsor tells the office the writer did not look.
    """
    blob = {}
    for s in rows:
        st = s.get("stance") or {}
        blob.setdefault(s["state"], []).append({
            "name": s["name"], "party": s["party"], "last": s["last"],
            "contact": s.get("contact") or s.get("website") or "",
            "website": s.get("website") or "", "phone": s.get("phone") or "",
            "grade": st.get("grade") or "", "action": st.get("text") or "",
            "ballot": s["on_ballot_2026"], "next": s["next_election"],
        })
    state_opts = "".join(
        f'<option value="{esc(abbr)}">{esc(names.get(abbr, abbr))}</option>'
        for abbr in sorted(blob, key=lambda a: names.get(a, a)))
    data = json.dumps({"sen": blob, "names": {a: names.get(a, a) for a in blob}},
                      ensure_ascii=False).replace("</", "<\\/")
    return f"""
<section id="write" class="panel" style="margin:28px 0">
  <h2 style="margin-top:0">Write to your senators</h2>
  <p>Pick your state. You get both senators' contact links and phone numbers,
  and three templates already filled in with their names and the bills on
  this page. Edit the bracketed parts, then copy or download. A letter that
  names a specific bill gets logged by the bill; a letter that says "I'm
  worried about data centers" gets logged as correspondence.</p>
  <div style="display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">
    <label>Your state<br><select id="wst" onchange="snRender()" style="width:100%;padding:8px;
      border-radius:8px;border:1px solid #2a3a55;background:#0b1220;color:#eaf0f7">
      <option value="">— choose —</option>{state_opts}</select></label>
    <label>Your name<br><input id="wname" placeholder="Jane Resident" oninput="snRender()"
      style="width:100%;padding:8px;border-radius:8px;border:1px solid #2a3a55;background:#0b1220;color:#eaf0f7"></label>
    <label>Your town or county<br><input id="wtown" placeholder="Vineland, NJ" oninput="snRender()"
      style="width:100%;padding:8px;border-radius:8px;border:1px solid #2a3a55;background:#0b1220;color:#eaf0f7"></label>
    <label>Project near you (optional)<br><input id="wproj" placeholder="the 300 MW campus proposed on Route 55" oninput="snRender()"
      style="width:100%;padding:8px;border-radius:8px;border:1px solid #2a3a55;background:#0b1220;color:#eaf0f7"></label>
  </div>
  <div id="wcontacts" style="margin-top:14px"></div>
  <div id="wtabs" style="margin-top:14px;display:none">
    <p style="margin:0 0 8px">
      <button class="btn ghost" type="button" onclick="snTab('letter')">Letter or email</button>
      <button class="btn ghost" type="button" onclick="snTab('call')">30-second phone script</button>
      <button class="btn ghost" type="button" onclick="snTab('meet')">Request a meeting</button>
    </p>
    <textarea id="wout" rows="18" style="width:100%;padding:10px;border-radius:8px;
      border:1px solid #2a3a55;background:#0b1220;color:#eaf0f7;font:14px/1.45 inherit"></textarea>
    <p style="margin:8px 0 0">
      <button class="btn" type="button" onclick="snCopy()">Copy</button>
      <button class="btn ghost" type="button" onclick="snDownload()">Download .txt</button>
      <span id="wmsg" class="muted" style="margin-left:8px"></span></p>
    <p class="muted" style="font-size:13px;margin-top:8px">Senate offices don't
    publish direct email addresses; "Contact" opens the official webform. Paste
    the letter there, or read the phone script to whoever answers — a staffer
    tallies calls by issue and bill.</p>
  </div>
</section>
<script>
var SN={data};
var snTabName='letter';
function snPick(st){{var el=document.getElementById('wst');el.value=st;snRender();}}
(function(){{var m=/^#write-([a-z]{{2}})$/i.exec(location.hash);
  if(m){{snPick(m[1].toUpperCase());
    var w=document.getElementById('write'); if(w) w.scrollIntoView();}}}})();
function snTab(t){{snTabName=t;snRender();}}
function snEl(id){{return document.getElementById(id).value.trim();}}
function snRender(){{
  var st=snEl('wst'); var box=document.getElementById('wcontacts');
  var tabs=document.getElementById('wtabs');
  if(!st){{box.innerHTML='';tabs.style.display='none';return;}}
  var sens=SN.sen[st]; var h='';
  sens.forEach(function(s){{
    var links=[];
    if(s.contact)links.push('<a href="'+s.contact+'" rel="nofollow">Contact form</a>');
    if(s.website)links.push('<a href="'+s.website+'" rel="nofollow">Website</a>');
    if(s.phone)links.push('<a href="tel:'+s.phone+'">'+s.phone+'</a>');
    var rec=s.action?'<br><span class="muted">On record: '+s.action+'</span>':
      '<br><span class="muted">No documented action on data centers located.</span>';
    h+='<p style="margin:0 0 8px"><strong>Sen. '+s.name+'</strong> <span class="muted">('+s.party+
       (s.ballot?', on the 2026 ballot':', next on the ballot '+s.next)+')</span> — '+links.join(' · ')+rec+'</p>';
  }});
  box.innerHTML=h; tabs.style.display='';
  document.getElementById('wout').value=snText(st,sens);
}}
function snText(st,sens){{
  var name=snEl('wname')||'[your name]', town=snEl('wtown')||'[your town], '+st;
  var proj=snEl('wproj'); var stname=SN.names[st];
  var bills='the Power for the People Act, the GRID Act, and the Ratepayer Protection Act';
  var ask='I am asking you to cosponsor and push for a floor vote on '+bills+
    ' — the bills that require large loads like data centers to pay for the generation and grid upgrades they cause, instead of passing those costs to households through utility rates.';
  var local=proj?('In '+town+', we are facing '+proj+'. ') : ('I live in '+town+'. ');
  var out=[];
  sens.forEach(function(s){{
    var thanks=s.grade==='A'||s.grade==='B';
    if(snTabName==='letter'){{
      out.push('Dear Senator '+s.last+',\\n\\n'+local+
        (thanks?('Thank you for your work on this: '+s.action+' Please keep pushing — and please press leadership for a floor vote on '+bills+'.')
               :ask)+
        '\\n\\nData centers are the largest new source of electricity demand in '+stname+' and nationally. Utilities are already asking regulators to approve new generation and transmission for them, and the cost of that buildout lands on residential bills unless Congress and the states require the customers who cause it to pay for it. Local governments also need the authority to say no or to condition approval — a moratorium or a community benefits agreement should not be preempted from Washington.\\n\\n'+
        'Specifically, I ask you to:\\n'+
        '1. '+(thanks?'Keep cosponsoring, and':'Cosponsor')+' the ratepayer-protection bills above, and ask for a hearing in the Energy and Natural Resources Committee.\\n'+
        '2. Oppose any federal preemption of local zoning, moratoriums, or water rules for data centers.\\n'+
        '3. Support requiring data-center operators to disclose their electricity and water use publicly, by site.\\n'+
        '4. Tell me, in writing, where you stand on each of these.\\n\\n'+
        'I would welcome a reply, and I would be glad to meet with your '+stname+' staff.\\n\\nSincerely,\\n'+name+'\\n'+town);
    }} else if(snTabName==='call'){{
      out.push('CALL: Sen. '+s.name+(s.phone?' — '+s.phone:'')+'\\n\\n'+
        'Hi, my name is '+name+' and I am a constituent in '+town+'. '+
        (proj?'We have '+proj+' proposed near us. ':'')+
        'I am calling to ask Senator '+s.last+' to '+(thanks?'keep pushing':'cosponsor')+' the Power for the People Act, the GRID Act and the Ratepayer Protection Act, so data centers pay for the grid upgrades they cause instead of putting them on our electric bills. '+
        (thanks?'Please thank the senator for what they have already done on this. ':'')+
        'I would also like to know whether the senator opposes federal preemption of local zoning and moratoriums for data centers. Can you tell me where the senator stands, or have someone follow up? My contact is [phone or email]. Thank you.');
    }} else {{
      out.push('Subject: Meeting request — data-center costs in '+town+'\\n\\nDear Scheduler for Senator '+s.last+',\\n\\n'+
        'I am writing on behalf of residents of '+town+' to request a meeting with the senator or the '+stname+' state director. '+
        (proj?'We are facing '+proj+', and ':'')+'we want to brief the office on what data-center growth is doing to local electric bills, water, and land use, and to ask the senator to '+(thanks?'keep leading on':'support')+' ratepayer-protection legislation ('+bills+').\\n\\n'+
        'We can meet in the district office, by phone, or bring the senator to a site visit. We will bring a one-page brief and residents who can speak to specifics.\\n\\n'+
        'Proposed dates: [two or three options]\\nContact: '+name+', [phone], [email]\\n\\nThank you for your time.\\n\\n'+name+'\\n'+town);
    }}
  }});
  return out.join('\\n\\n' + '─'.repeat(40) + '\\n\\n');
}}
function snCopy(){{
  var t=document.getElementById('wout'); t.select();
  try{{navigator.clipboard.writeText(t.value);}}catch(e){{document.execCommand('copy');}}
  document.getElementById('wmsg').textContent='Copied.';
}}
function snDownload(){{
  var st=snEl('wst')||'senators';
  var b=new Blob([document.getElementById('wout').value],{{type:'text/plain'}});
  var a=document.createElement('a');a.href=URL.createObjectURL(b);
  a.download='letter-to-'+st.toLowerCase()+'-senators-'+snTabName+'.txt';a.click();
}}
</script>"""


# The legislation tracker publishes only once scripts/fetch_legislation.py
# (LEGISCAN_API_KEY) has written its cache. Without it build_legislation()
# renders a "being populated" placeholder, so main() skips the page and the
# sitemap entry rather than publishing and indexing an empty tracker.
_LEGISLATION_READY = (ROOT / "data" / "legislation_cache.json").exists()


def build_legislation():
    """AI & data-center legislation tracker powered by LegiScan."""
    from src.legislation import legislation_df, legislation_summary, PROGRESS_ORDER

    df = legislation_df()
    summary = legislation_summary()
    total = summary.get("total_bills", 0)
    n_states = summary.get("states", 0)
    by_cat = summary.get("by_category", {})
    by_progress = summary.get("by_progress", {})

    if df.empty:
        body = """
<header>
  <div class="kicker">Tracker</div>
  <h1>AI &amp; Data Center Legislation</h1>
  <p class="sub">State-level data center and AI bills across all 50 states.</p>
</header>
<section>
  <p class="note info">The legislation tracker is being populated.
  Check back soon for bills from state legislatures across the country.</p>
</section>"""
        return page("AI & Data Center Legislation Tracker",
                     "Track data center and AI bills in all 50 state legislatures.",
                     body, "legislation.html", modified=BUILD_DATE)

    # Stats bar
    dc_count = by_cat.get("Data Centers", 0)
    ai_count = by_cat.get("AI Regulation", 0)
    privacy_count = by_cat.get("Privacy", 0)
    deepfake_count = by_cat.get("Deepfakes & Synthetic Media", 0)
    healthcare_count = by_cat.get("Healthcare", 0)
    energy_count = by_cat.get("Energy & Grid", 0)

    signed = by_progress.get("Signed/Enacted", 0)

    # Category chips for the filter
    cat_order = ["Data Centers", "AI Regulation", "Deepfakes & Synthetic Media",
                 "Privacy", "Energy & Grid", "Healthcare", "Education",
                 "Employment & Labor", "Tax & Incentives", "Water", "Other"]
    cats_present = [c for c in cat_order if by_cat.get(c, 0) > 0]
    cat_options = '<option value="">All categories</option>' + "".join(
        f'<option value="{esc(c)}">{esc(c)} ({by_cat[c]})</option>'
        for c in cats_present)

    # State filter
    states_present = sorted(df["state"].unique())
    _abbrev_to_name = dict(zip(STATE_PUCS_DF["abbrev"], STATE_PUCS_DF["state"]))
    state_options = '<option value="">All states</option>' + "".join(
        f'<option value="{esc(s)}">{esc(_abbrev_to_name.get(s, s))}</option>'
        for s in sorted(states_present, key=lambda s: _abbrev_to_name.get(s, s)))

    # Progress filter
    progress_order = ["Prefiled", "Introduced", "Passed Committee",
                      "Passed One Chamber", "Passed Both Chambers",
                      "Signed/Enacted", "Vetoed"]
    progress_present = [p for p in progress_order if by_progress.get(p, 0) > 0]
    progress_options = '<option value="">All stages</option>' + "".join(
        f'<option value="{esc(p)}">{esc(p)} ({by_progress[p]})</option>'
        for p in progress_present)

    # Build table rows — same pattern as moratoriums: first N in HTML, rest in JSON
    LEG_PAGE = 25

    def _progress_badge(stage):
        colors = {
            "Prefiled": "#999",
            "Introduced": "#4361ee",
            "Passed Committee": "#3a86a8",
            "Passed One Chamber": "#f77f00",
            "Passed Both Chambers": "#e36414",
            "Signed/Enacted": "#2a9d4e",
            "Vetoed": "#d62828",
        }
        c = colors.get(stage, "#999")
        return f'<span class="badge" style="background:{c};color:#fff">{esc(stage)}</span>'

    def _cat_badges(cats):
        if not isinstance(cats, list):
            return ""
        return " ".join(
            f'<span class="badge outline">{esc(c)}</span>' for c in cats[:2])

    def _sponsor_summary(sponsors):
        if not sponsors or not isinstance(sponsors, list):
            return ""
        first = sponsors[0]
        name = first.get("name", "")
        party = first.get("party", "")
        extra = f" +{len(sponsors)-1}" if len(sponsors) > 1 else ""
        party_tag = f' <span class="muted">({party})</span>' if party else ""
        return f"{esc(name)}{party_tag}{extra}"

    _table_rows = []
    for _, b in df.iterrows():
        bid = str(b.get("bill_id", ""))
        state = str(b.get("state", ""))
        cats = b.get("categories", [])
        primary_cat = b.get("primary_category", "Other")
        progress = str(b.get("progress_stage", "Introduced"))
        state_link = b.get("state_link", "")
        legiscan_url = b.get("legiscan_url", "")

        bill_link = state_link or legiscan_url
        bill_num = esc(str(b.get("bill_number", "")))
        if bill_link:
            bill_ref = f'<a href="{esc(bill_link)}" target="_blank" rel="noopener">{bill_num}</a>'
        else:
            bill_ref = bill_num

        row_html = (
            f"<td>{esc(state)}</td>"
            f"<td>{bill_ref}</td>"
            f"<td>{esc(str(b.get('title', ''))[:120])}</td>"
            f"<td>{_cat_badges(cats)}</td>"
            f"<td>{_progress_badge(progress)}</td>"
            f"<td>{esc(str(b.get('status_date', '')))}</td>"
            f"<td>{_sponsor_summary(b.get('sponsors'))}</td>")

        _table_rows.append({
            "id": bid, "state": state, "category": primary_cat,
            "progress": progress, "html": row_html,
        })

    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "legislation-table.json").write_text(
        json.dumps({"count": len(_table_rows), "rows": _table_rows},
                   ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")

    rows_html = "\n".join(
        f'<tr id="b{esc(r["id"])}" data-state="{esc(r["state"])}" '
        f'data-category="{esc(r["category"])}" '
        f'data-progress="{esc(r["progress"])}">{r["html"]}</tr>'
        for r in _table_rows[:LEG_PAGE])

    body = f"""
<header>
  <div class="kicker">Tracker</div>
  <h1>AI &amp; Data Center Legislation</h1>
  <p class="sub">Data center and AI-related bills across all 50 state legislatures.
  Data from <a href="https://legiscan.com" target="_blank" rel="noopener">LegiScan</a>.</p>
</header>

<section>
  <div class="stats">
    <div class="stat"><b>{total:,}</b><span>bills tracked</span></div>
    <div class="stat"><b>{n_states}</b><span>states</span></div>
    <div class="stat"><b>{dc_count}</b><span>data center bills</span></div>
    <div class="stat"><b>{ai_count}</b><span>AI regulation bills</span></div>
    <div class="stat"><b>{signed}</b><span>signed / enacted</span></div>
  </div>
</section>

<section>
  <h2>All bills</h2>
  <div class="filters" style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px">
    <select id="legStateF" onchange="legFilter()" aria-label="Filter by state">{state_options}</select>
    <select id="legCatF" onchange="legFilter()" aria-label="Filter by category">{cat_options}</select>
    <select id="legProgressF" onchange="legFilter()" aria-label="Filter by progress">{progress_options}</select>
    <input id="legSearch" type="search" placeholder="Search bills…"
           oninput="legFilter()" aria-label="Search bills"
           style="flex:1;min-width:180px">
  </div>
  <p id="legCount" class="muted" style="margin-bottom:8px">{total:,} bills</p>
  <div style="overflow-x:auto">
    <table class="data-table" id="legTable">
      <thead><tr>
        <th>State</th><th>Bill</th><th>Title</th><th>Category</th>
        <th>Progress</th><th>Updated</th><th>Sponsor</th>
      </tr></thead>
      <tbody id="legBody">{rows_html}</tbody>
    </table>
  </div>
  <div id="legPager" style="text-align:center;padding:16px 0">
    <button id="legMore" class="btn" onclick="legLoadAll()"
            style="display:{'inline-block' if len(_table_rows) > LEG_PAGE else 'none'}">
      Show all {total:,} bills</button>
    <span id="legShowing" class="muted"
          style="display:{'inline' if len(_table_rows) > LEG_PAGE else 'none'}">
      Showing {min(LEG_PAGE, len(_table_rows))} of {total:,}</span>
  </div>

  <p class="src" style="margin-top:8px">
    Source: <a href="https://legiscan.com" target="_blank" rel="noopener">LegiScan</a>.
    Bill text and vote records link to each state legislature's official site.
    Updated {esc(summary.get('last_updated', 'periodically'))}.</p>
</section>

<section>
  <h2>About this tracker</h2>
  <p>This page tracks state-level bills related to data centers and artificial
  intelligence across all 50 states and D.C. Bills are identified by searching
  LegiScan's full-text index for data-center and AI terms, then classified into
  categories based on their content.</p>
  <p><strong>What's included:</strong> bills that mention data centers, AI, machine
  learning, deepfakes, or related terms in their title or text. Categories are
  assigned automatically and a bill may appear in more than one.</p>
  <p><strong>What's not included:</strong> federal legislation, ballot measures, and
  executive orders. Municipal and county ordinances (like moratoriums) are tracked
  on our <a href="moratoriums.html">moratorium tracker</a> instead.</p>
  <p>See also: <a href="moratoriums.html">Moratorium tracker</a> ·
  <a href="senate-winners.html">Senate winners 2026</a> ·
  <a href="house-races.html">House races 2026</a></p>
</section>

<script>
var legAllRows=null;
function legLoadAll(){{
  if(legAllRows)return legApply();
  fetch('data/legislation-table.json')
    .then(r=>r.json()).then(d=>{{legAllRows=d.rows;legApply()}})
    .catch(()=>{{document.getElementById('legMore').textContent='Load failed'}});
}}
function legFilter(){{
  if(legAllRows)legApply();
  else legApplyStatic();
}}
function legApplyStatic(){{
  var st=document.getElementById('legStateF').value;
  var cat=document.getElementById('legCatF').value;
  var prog=document.getElementById('legProgressF').value;
  var q=document.getElementById('legSearch').value.toLowerCase();
  var rows=document.querySelectorAll('#legBody tr');
  var n=0;
  rows.forEach(function(r){{
    var show=true;
    if(st&&r.dataset.state!==st)show=false;
    if(cat&&r.dataset.category!==cat)show=false;
    if(prog&&r.dataset.progress!==prog)show=false;
    if(q&&r.textContent.toLowerCase().indexOf(q)<0)show=false;
    r.hidden=!show;
    if(show)n++;
  }});
  document.getElementById('legCount').textContent=n+' bill'+(n!==1?'s':'');
  if(!legAllRows&&(st||cat||prog||q))legLoadAll();
}}
function legApply(){{
  if(!legAllRows)return;
  var st=document.getElementById('legStateF').value;
  var cat=document.getElementById('legCatF').value;
  var prog=document.getElementById('legProgressF').value;
  var q=document.getElementById('legSearch').value.toLowerCase();
  var filtered=legAllRows.filter(function(r){{
    if(st&&r.state!==st)return false;
    if(cat&&r.category!==cat)return false;
    if(prog&&r.progress!==prog)return false;
    if(q){{var t=document.createElement('tr');t.innerHTML=r.html;
      if(t.textContent.toLowerCase().indexOf(q)<0)return false}}
    return true;
  }});
  var body=document.getElementById('legBody');
  body.innerHTML=filtered.map(function(r){{
    return '<tr id="b'+r.id+'" data-state="'+r.state+'" data-category="'+r.category+'" data-progress="'+r.progress+'">'+r.html+'</tr>';
  }}).join('');
  document.getElementById('legCount').textContent=filtered.length+' bill'+(filtered.length!==1?'s':'');
  document.getElementById('legMore').style.display='none';
  document.getElementById('legShowing').style.display='none';
}}
</script>"""

    return page("AI & Data Center Legislation Tracker",
                "Track data center and AI bills in all 50 state legislatures — "
                f"{total:,} bills across {n_states} states.",
                body, "legislation.html", modified=BUILD_DATE)


def build_senators():
    """All 100 sitting U.S. senators and what each has done on data centers."""
    import src.senators as sn

    rows = sn.senators()
    cov = sn.coverage(rows)
    by_state = {}
    for s in rows:
        by_state.setdefault(s["state"], []).append(s)
    names = {abbr: st for st, abbr in _STATE_LIST}

    chips = (
        f'<span class="stat"><b>{cov["senators"]}</b><span>sitting senators</span></span>'
        f'<span class="stat"><b>{cov["documented"]}</b><span>with a documented record</span></span>'
        f'<span class="stat"><b>{cov["graded"]}</b><span>graded on an action</span></span>'
        f'<span class="stat"><b>{cov["on_ballot_2026"]}</b><span>seats on the 2026 ballot</span></span>')

    jump = '<div class="statelist">' + "".join(
        f'<a href="#state-{abbr.lower()}">{esc(names.get(abbr, abbr))}</a>'
        for abbr in sorted(by_state, key=lambda a: names.get(a, a))) + "</div>"

    cards = ""
    for abbr in sorted(by_state, key=lambda a: names.get(a, a)):
        st = names.get(abbr, abbr)
        sens = by_state[abbr]
        doc = any(x["documented"] for x in sens)
        cards += f"""
<section class="card" id="state-{esc(abbr.lower())}"
         data-state="{esc(st.lower())}"
         data-names="{esc(' '.join(x['name'] for x in sens).lower())}"
         data-documented="{'1' if doc else '0'}">
  <h3 style="margin:0 0 4px">{esc(st)}</h3>
  {_sr_stakes(abbr)}
  {''.join(_sen_block(x) for x in sens)}
  <p style="margin:10px 0 0"><a class="btn ghost" href="#write"
     onclick="snPick('{esc(abbr)}')">Write to {esc(st)}'s senators &rarr;</a>
     <a class="btn ghost" href="states/{slugify(st)}.html">{esc(st)} data-center page</a></p>
</section>"""

    body = f"""
<header>
  <div class="kicker">U.S. Senate</div>
  <h1>Where every U.S. senator stands on AI data centers</h1>
  <p class="sub">All 100 sitting senators, two per state, with what each has
  actually done or said about data centers — each claim with the link behind
  it. The <a href="senate-winners.html">2026 winners page</a> covers the 35
  seats decided this year; federal siting, tax and ratepayer bills get
  voted on by all 100, and two of them are yours.</p>
  <div class="stats">{chips}</div>
</header>

<div class="freshness"><p><strong>Most senators have no record here, and that
is the finding.</strong> {cov["documented"]} of {cov["senators"]} have a documented
action or statement on data centers; the other {cov["senators"] - cov["documented"]}
are shown as <em>no record found</em> rather than as neutral. If you have a
source for one of them, <a href="#method">send it to us</a>.</p></div>

<div class="panel" style="margin:18px 0">
  <label for="snq"><strong>Find your senators</strong></label>
  <input id="snq" type="search" placeholder="Type a state or a senator's name…"
         style="width:100%;max-width:420px;padding:9px;margin-top:6px;
                border-radius:8px;border:1px solid #2a3a55;background:#0b1220;
                color:#eaf0f7" oninput="snFilter()">
  <label class="muted" style="display:block;margin-top:8px;font-size:13px">
    <input type="checkbox" id="sndoc" onchange="snFilter()"> Only senators with a record</label>
  <p class="muted" id="sncount" style="margin:8px 0 0"></p>
</div>
{jump}

<h2 id="table">Every senator at a glance</h2>
{_records_cite_line()}
{_sen_table(rows, names)}

<h2 id="states">By state</h2>
{cards}

{_sen_write_section(rows, names)}

<section id="method">
  <h2>How this page is built</h2>
  <p><strong>The roster is the public record.</strong> Names, parties, seat
  class and term dates come from the @unitedstates congress-legislators
  dataset (<a href="{esc(cov["source"])}" rel="nofollow">source</a>), read
  {esc(str(cov["generated"]))}. When a seat is next on the ballot is derived
  from the term end, so an appointee finishing someone else's term shows the
  special-election year, not a full six.</p>
  <p><strong>Three kinds of record, kept apart.</strong> A <em>documented
  action</em> line is the entry the <a href="scorecard.html">officials
  scorecard</a> grades A–F on one axis: does it protect ratepayers and host
  communities? The <em>documented record</em> beneath it is everything else
  we could source — bills, letters to regulators, hearing questions, and
  on-the-record statements — each tagged <em>action</em> or
  <em>statement</em>, with a lean that summarises only those items. A
  <em>2026 campaign record</em> is what a senator running this year has said
  while asking for the job; it carries a lean, never a grade, because a
  promise is not an action.</p>
  <p><strong>How the record was researched.</strong> Each senator's own
  press-release archive and the reputable press were searched for
  data-center bills, letters, hearings and statements; every item kept was
  opened at its source and confirmed to name the senator. A senator with
  nothing found is listed as such. Items that could not be traced past a
  social post or a partisan aggregator were dropped, and the module notes
  which.</p>
  <p><strong>Silence is disclosed, never scored.</strong> A senator with no
  located record is shown as exactly that. Nothing is inferred from party.</p>
  <p><strong>Cosponsorship counts once per bill.</strong> The Power for the
  People Act cosponsors are each credited from the sponsors' own release, and
  each gets the same grade as the lead sponsor for the same action.</p>
  <p>Know of a senator's statement or vote we have missed? Send the link —
  <a href="about.html">contact</a>. That is how this page grows.</p>
  {provenance_html("SENATORS")}
</section>

<section>
  <h2>See also</h2>
  <ul>
    <li><a href="senate-winners.html">2026 Senate winners</a> — the 35 seats
      decided this year, including the senators-elect not yet on this page.</li>
    <li><a href="house-races.html">2026 House races</a> — the other chamber.</li>
    <li><a href="scorecard.html">Officials scorecard</a> — the same grades,
      plus governors and House members.</li>
    <li><a href="states/index.html">Your state page</a> — everything the site
      tracks in one state.</li>
  </ul>
</section>

<script>
function snFilter(){{
  var q=document.getElementById('snq').value.toLowerCase().trim();
  var only=document.getElementById('sndoc').checked;
  var cards=document.querySelectorAll('section.card[data-state]');
  var n=0;
  cards.forEach(function(c){{
    var hit=(!q||c.dataset.state.indexOf(q)>-1||c.dataset.names.indexOf(q)>-1)
            &&(!only||c.dataset.documented==='1');
    c.style.display=hit?'':'none'; if(hit)n++;
  }});
  document.getElementById('sncount').textContent=
    (q||only)?(n+' state'+(n===1?'':'s')+' shown'):'';
}}
</script>"""

    return page(
        "Every U.S. senator on AI data centers — AI GridWatch",
        "All 100 sitting U.S. senators and their documented record on AI data "
        "centers: bills, investigations and campaign positions, sourced claim "
        "by claim, with when each seat is next on the ballot.",
        body, f"{SITE_URL}/senators",
        jsonld=_breadcrumb(("Home", SITE_URL),
                           ("All U.S. senators", f"{SITE_URL}/senators")))


def build_official_scorecard():
    """Full federal + gubernatorial roster with A–F ratepayer/community-protection
    grades and sourced stances."""
    from src.services.officials import load_officials
    from src.official_grades import attach_grades, RUBRIC

    odf, ogen = load_officials()
    if odf.empty:
        body = "<header><h1>Officials scorecard</h1><p>Directory unavailable.</p></header>"
        return page("Officials scorecard — AI GridWatch",
                    "Data-center voting/action scorecard for Congress and governors.",
                    body, f"{SITE_URL}/scorecard")
    odf = odf.copy()
    odf["party"] = odf["party"].replace({"Democrat": "Democratic"})
    odf = attach_grades(odf)
    graded = odf[odf["grade"] != ""].sort_values(
        ["protect_score", "state_full"], ascending=[False, True])

    # ── graded scorecard, grouped A→F ──────────────────────────────────────
    dist = {g: int((graded["grade"] == g).sum()) for g in ["A", "B", "C", "D", "F"]}
    chips = " ".join(
        f'<span class="stat"><b style="color:{_GRADE_COLORS[g]}">{g}</b>'
        f'<span>{dist[g]}</span></span>' for g in ["A", "B", "C", "D", "F"])
    grade_rows = ""
    for o in graded.itertuples():
        color = _GRADE_COLORS.get(o.grade, "#888")
        srcref = _srcref(o.stance_src)
        src_html = f' <span class="muted">— {srcref}</span>' if srcref else ""
        dist_lbl = f" ({cell(o.district)})" if o.office in ("Representative", "Delegate") and has_value(o.district) else ""
        grade_rows += (
            f'<tr><td><span class="gradebadge" style="background:{color}">{esc(o.grade)}</span></td>'
            f"<td><strong>{esc(str(o.name))}</strong><br>"
            f'<span class="muted">{esc(str(o.party))} · {esc(str(o.office))}{dist_lbl} · {esc(str(o.state_full))}</span></td>'
            f"<td>{cell(o.stance, dash='—')}{src_html}</td></tr>")

    # ── full directory table (searchable) ──────────────────────────────────
    dir_rows = ""
    for o in odf.sort_values(["state_full", "office", "name"]).itertuples():
        web = (f'<a href="{esc(o.website)}" rel="nofollow">site</a>'
               if has_value(o.website) else "")
        con = (f'<a href="{esc(o.contact)}" rel="nofollow">contact</a>'
               if has_value(o.contact) else "")
        gbadge = (f'<span class="gradebadge" style="background:{_GRADE_COLORS.get(o.grade,"#888")}">{esc(o.grade)}</span>'
                  if o.grade else "")
        dir_rows += (
            f'<tr><td>{esc(str(o.name))}</td><td>{cell(o.office)}</td>'
            f"<td>{cell(o.state_full)}</td><td>{cell(o.district)}</td>"
            f"<td>{cell(o.party)}</td><td>{cell(o.committee, dash='')}</td>"
            f"<td>{gbadge}</td><td>{web}</td><td>{con}</td></tr>")

    body = f"""
<header>
  <div class="kicker">Officials scorecard</div>
  <h1>How your officials act on data centers</h1>
  <p class="sub">{RUBRIC}</p>
</header>
<section>
  <div class="stats">{chips}
    <span class="stat"><b>{len(graded)}</b><span>graded</span></span>
    <span class="stat"><b>{len(odf)}</b><span>officials</span></span></div>
  <p class="muted">Grades cross party — this is an issue axis, not a partisan one.
  Only officials with a documented, cited action are graded; blanks mean no public
  record, not neutrality. Point-in-time; see the update cadence in the repo.</p>
  <p class="muted">Looking for your senators? <a href="senators.html">All 100
  sitting senators</a>, by state, with when each seat is next on the ballot.</p>
</section>
<section>
  <h2>Graded officials ({len(graded)})</h2>
  <table><tr><th>Grade</th><th>Official</th><th>Documented action (sourced)</th></tr>
  {grade_rows}</table>
</section>
<section>
  <h2>Full contact directory ({len(odf)})</h2>
  <p><input type="text" id="ofilter" placeholder="Filter by name, state, party, committee…"
     onkeyup="ofilterFn()" style="width:100%;padding:10px;border-radius:8px;
     border:1px solid #334155;background:#0b1220;color:#e2e8f0"></p>
  <table id="otable"><tr><th>Name</th><th>Office</th><th>State</th><th>District</th>
  <th>Party</th><th>Committee</th><th>Grade</th><th>Site</th><th>Contact</th></tr>
  {dir_rows}</table>
  <p class="muted">Roster: {esc(ogen)}. Senators via the official Senate contact
  list; House via the @unitedstates congress-legislators dataset; governors from
  the current-governors list. Members don't publish direct emails — Contact opens
  the official webform.</p>
</section>
<style>
.gradebadge{{display:inline-block;min-width:1.4em;text-align:center;padding:2px 6px;
  border-radius:6px;color:#fff;font-weight:700;font-size:13px}}
</style>
<script>
function ofilterFn(){{
  var q=document.getElementById('ofilter').value.toLowerCase();
  var rows=document.querySelectorAll('#otable tr');
  for(var i=1;i<rows.length;i++){{
    rows[i].style.display = rows[i].innerText.toLowerCase().indexOf(q)>-1 ? '' : 'none';
  }}
}}
</script>
"""
    return page(
        "Officials scorecard — AI GridWatch",
        "A–F ratepayer & community-protection grades for U.S. senators, "
        "representatives, and governors on data centers, with sourced actions "
        "and full contact directory.",
        body, f"{SITE_URL}/scorecard",
        jsonld=_breadcrumb(("Home", SITE_URL),
                           ("Officials scorecard", f"{SITE_URL}/scorecard")))


def build_officials():
    """State-level directory of Congressional + local lookup links, snapshot-only."""
    from src.local_officials import build_lookup_links
    a2f = dict(zip(STATE_PUCS_DF["abbrev"], STATE_PUCS_DF["state"]))
    cards = []
    for state in sorted(STATE_GRID_PROFILES):
        abbr = _ABBREV.get(state, "")
        senate = f"https://www.senate.gov/senators/index.htm"
        house = f"https://www.house.gov/representatives/find-your-representative"
        gov_link = f"https://duckduckgo.com/?q={html.escape(f'{state} governor site:.gov')}"
        leg_search = f"https://openstates.org/{abbr.lower()}/legislators/" if abbr else ""
        lookups = build_lookup_links(abbr, "")
        lookup_html = "\n".join(
            f'<li><a href="{esc(lk["url"])}" rel="nofollow">{esc(lk["label"])}</a>'
            f' — <span class="muted">{esc(lk["why"])}</span></li>'
            for lk in lookups)
        leg_html = (
            f' · <a href="{esc(leg_search)}" rel="nofollow">State legislators (OpenStates)</a>'
            if leg_search else "")
        cards.append(f"""
<section id="{slugify(state)}">
  <h2>{esc(state)}</h2>
  <p><strong>Federal</strong> —
    <a href="{esc(senate)}" rel="nofollow">Your senators (senate.gov)</a> ·
    <a href="{esc(house)}" rel="nofollow">Find your representative (house.gov)</a></p>
  <p><strong>State</strong> —
    <a href="{esc(gov_link)}" rel="nofollow">Governor's office</a>{leg_html}</p>
  <p><strong>Local</strong>:</p>
  <ul style="font-size:14px">{lookup_html}</ul>
</section>""")

    toc = '<div class="statelist">' + "\n".join(
        f'<a href="#{slugify(s)}">{esc(s)}</a>' for s in sorted(STATE_GRID_PROFILES)
    ) + "</div>"
    body = f"""
<header>
  <div class="kicker">Officials directory</div>
  <h1>Who to call, by state</h1>
  <p class="sub">Land-use votes happen at the county and town level, but
  federal and state officials shape the ratepayer rules. Every jump-off point
  you need — Senate, House, governor, state legislature, county government —
  in one place.</p>
</header>
<input type="text" id="off-search" placeholder="Search by state name..."
       autocomplete="off"
       style="width:100%;max-width:400px;background:var(--card);color:var(--ink);
       border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
       font-size:15px;margin-bottom:14px">
<p class="muted" id="off-count" style="margin-bottom:8px">50 states &amp; D.C.</p>
<details class="more" open><summary>Jump to your state</summary>{toc}</details>
<div id="off-sections">{"".join(cards)}</div>
<p class="muted" id="off-noresult" style="display:none;margin:24px 0">No states match your search.</p>
<section>
  <p class="muted">Sources: senate.gov, house.gov, OpenStates, NACo, USA.gov,
  state municipal leagues. Each state's PUC has its own dedicated
  <a href="puc.html">PUC directory page</a>. Curated town/county rosters for
  localities with an active fight live in the
  <a href="start-here.html">GridWatch toolkit</a> (they change too often for a
  static page).</p>
</section>
<script>
(function() {{
  var q = document.getElementById('off-search');
  var secs = Array.from(document.querySelectorAll('#off-sections > section'));
  var ct = document.getElementById('off-count');
  var nr = document.getElementById('off-noresult');
  q.addEventListener('input', function() {{
    var s = q.value.toLowerCase();
    var n = 0;
    secs.forEach(function(sec) {{
      var show = !s || sec.querySelector('h2').textContent.toLowerCase().indexOf(s) >= 0;
      sec.style.display = show ? '' : 'none';
      if (show) n++;
    }});
    ct.textContent = s ? (n + ' match' + (n === 1 ? '' : 'es')) : '50 states & D.C.';
    nr.style.display = n ? 'none' : '';
  }});
}})();
</script>
"""
    return page(
        "Officials directory — AI GridWatch",
        "Senate, House, governor, state legislature, and county government contact links for all 50 states plus D.C.",
        body, f"{SITE_URL}/officials",
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Officials", f"{SITE_URL}/officials")))


def build_case_studies():
    """Merge MORATORIUM_OUTCOMES + CBA_BENCHMARKS + COMPANY_CONCESSIONS."""
    cat_class = {
        "CBA secured": "good",
        "Ban sustained": "info",
        "No protections": "bad",
        "Political shift": "warn",
    }
    outcome_cards = []
    for o in MORATORIUM_OUTCOMES:
        cls = cat_class.get(o["category"], "info")
        outcome_cards.append(f"""
<div class="note {cls}">
  <p><strong>{esc(o['locality'])}, {esc(o['state'])}</strong> —
  <span class="muted" style="font-size:12px;text-transform:uppercase;letter-spacing:.05em">
  {esc(o['category'])}</span></p>
  <p><strong>{esc(o['headline'])}</strong></p>
  <p>{esc(o['outcome'])}</p>
</div>""")

    bench_rows = "\n".join(
        f"<tr><td><strong>{esc(b['community'])}, {esc(b['state'])}</strong></td>"
        f"<td>{esc(b['company'])}</td>"
        f"<td>{esc(b['won'])}{_prov_links(b)}</td></tr>"
        for b in CBA_BENCHMARKS)

    concession_sections = []
    for company, info in COMPANY_CONCESSIONS.items():
        concession_items = info["concessions"]
        if concession_items:
            concessions = "\n".join(
                f"<li><strong>{esc(c['where'])}</strong> "
                f"({esc(c['year'])}) — {esc(c['what'])}{_prov_links(c)}</li>"
                for c in concession_items)
            concessions_html = f"<ul>{concessions}</ul>"
        else:
            concessions_html = ('<p class="muted"><em>No documented concessions yet '
                                '— if your community has negotiated with this company, '
                                '<a href="mailto:info@aigridwatch.com">let us know</a>.</em></p>')
        concession_sections.append(f"""
<section id="{slugify(company)}">
  <h3 style="color:var(--teal);font-size:16px;margin-top:24px">{esc(company)}</h3>
  <p class="muted"><em>Negotiation pattern:</em> {esc(info['pattern'])}</p>
  {concessions_html}
</section>""")

    body = f"""
<header>
  <div class="kicker">Case studies</div>
  <h1>What communities have actually won — and lost</h1>
  <p class="sub">Documented outcomes from six moratorium fights, four
  benchmark CBAs, and every hyperscaler's documented pattern of concession.
  If you want to know what's realistic to ask for, this is where to start.</p>
</header>

<section>
  <h2>Moratorium outcomes</h2>
  <p class="muted">Six real cases; the categories reflect what the community
  ended up with, not what was originally proposed.</p>
  {"".join(outcome_cards)}
</section>

<section>
  <h2>Benchmark CBAs — what similar communities won</h2>
  <div style="overflow-x:auto"><table>
    <tr><th>Community</th><th>Developer</th><th>What they won</th></tr>
    {bench_rows}
  </table></div>
  <p class="muted">Every one of these happened <em>before</em> final approval.
  Timing is the leverage.</p>
</section>

<section>
  <h2>How each hyperscaler negotiates</h2>
  <p class="muted">Documented concessions and the pattern behind them. Use
  these to anchor your ask to what the same company has already agreed to
  elsewhere.</p>
  {"".join(concession_sections)}
</section>

<section>
  <p class="muted"><strong>See also:</strong>
  <a href="tax-breaks.html">The opportunity cost of subsidy packages</a> ·
  <a href="cba-clauses.html">Model CBA clauses</a> ·
  <a href="moratoriums.html">Full moratorium tracker</a> ·
  <a href="start-here.html">Generate a meeting brief with these precedents pre-loaded</a></p>
</section>
"""
    return page(
        "Case studies — AI GridWatch",
        "What communities have actually won and lost in data-center fights: moratorium outcomes, benchmark CBAs, per-hyperscaler negotiation patterns.",
        body, f"{SITE_URL}/case-studies",
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Case studies", f"{SITE_URL}/case-studies")))


def build_hearing_questions():
    """Printable one-pager: questions to ask at your hearing."""
    body = f"""
<header>
  <div class="kicker">Hearing prep</div>
  <h1>Questions to ask at your next hearing</h1>
  <p class="sub">A one-page cheat sheet distilled from the wizard. Print it,
  screenshot it, hand it to a neighbor. Every question is designed to force
  a specific answer onto the record.</p>
</header>
<input type="text" id="hq-search" placeholder="Filter questions — e.g. water, noise, tax..."
       autocomplete="off"
       style="width:100%;max-width:440px;background:var(--card);color:var(--ink);
       border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
       font-size:15px;margin-bottom:14px">
<p class="muted" id="hq-count"></p>

<section class="hq-sec">
  <h2>Power &amp; the grid</h2>
  <ol>
    <li>What is the <strong>peak MW draw</strong> at full build-out, not
    at commissioning?</li>
    <li>What transmission and substation upgrades does this project require,
    and <strong>which side of the utility fence</strong> pays for each?</li>
    <li>If any transmission goes into the utility's rate base, what is the
    <strong>projected monthly impact on residential customers</strong>, per
    the utility's own filed testimony?</li>
    <li>Will the developer accept a <strong>large-load tariff</strong>
    guaranteeing 100% of grid-upgrade costs stay off residential bills?</li>
    <li>What backup generation is planned, how many hours per year is it
    permitted to run, and are the units <strong>Tier 4 or battery</strong>
    rather than legacy diesel?</li>
  </ol>
</section>

<section class="hq-sec">
  <h2>Water</h2>
  <ol>
    <li>What is the <strong>daily and annual water withdrawal</strong> at
    full build-out?</li>
    <li>What percentage of the municipal supply does that represent?</li>
    <li>Will the developer commit to a <strong>hard cap in gallons per
    day</strong>, with a surcharge for exceeding it, filed as a permit
    condition?</li>
    <li>If evaporative cooling is proposed, will the developer commit to
    <strong>recycled or non-potable water</strong> as Microsoft has for
    its new builds?</li>
    <li>Will water usage reports be filed as <strong>public record</strong>,
    not marked proprietary?</li>
  </ol>
</section>

<section class="hq-sec">
  <h2>Money &amp; taxes</h2>
  <ol>
    <li>What is the <strong>total value of all tax abatements</strong>
    (property, equipment, sales) over the abatement period?</li>
    <li>What annual <strong>community benefit payment</strong> is on offer,
    in $/MW/year, and is it CPI-adjusted?</li>
    <li>Are there <strong>clawback provisions</strong> if the developer
    doesn't hit hiring or investment targets?</li>
    <li>Will data-center tax revenue be <strong>allocated to reduce
    residential property taxes</strong>, as Loudoun County does?</li>
    <li>What is the <strong>decommissioning bond</strong>, in $/MW, and when
    is it posted?</li>
  </ol>
</section>

<section class="hq-sec">
  <h2>Noise &amp; light</h2>
  <ol>
    <li>What is the <strong>maximum modeled noise level</strong> at the
    nearest residential property line, and what limit will be recorded as
    a permit condition?</li>
    <li>Will noise be <strong>measured after commissioning</strong>, not
    just modeled beforehand, and reported publicly?</li>
    <li>Will exterior lighting be <strong>full-cutoff, shielded, and at or
    below 3000K</strong> per AMA community guidance?</li>
  </ol>
</section>

<section class="hq-sec">
  <h2>Process &amp; transparency</h2>
  <ol>
    <li>Who is the <strong>ultimate parent</strong> of the LLC on the
    application? What is the tenant chain?</li>
    <li>Are there <strong>NDAs</strong> between the developer and any
    municipal official or utility that limit what can be disclosed at this
    hearing?</li>
    <li>What is the <strong>proposed build-out ceiling</strong> on this
    parcel — not phase one, but the full site plan?</li>
    <li>Will the developer agree to <strong>quarterly public reporting</strong>
    on water, noise, and generator hours as a permit condition?</li>
    <li>What happens if the tenant walks after <strong>year ten</strong> of
    the abatement — who owns the stranded infrastructure?</li>
  </ol>
</section>

<section>
  <div class="note info"><p><strong>Bring receipts.</strong> Every one of
  these questions has a documented precedent elsewhere. The
  <a href="case-studies.html">case studies</a> page has the citations; the
  <a href="cba-clauses.html">CBA clause library</a> has drop-in language
  to attach to any answer you're not satisfied with.</p></div>
  <p><a class="btn" href="start-here.html">Generate a personalized brief with your community's numbers &rarr;</a></p>
</section>
<script>
(function() {{
  var q = document.getElementById('hq-search');
  var secs = Array.from(document.querySelectorAll('.hq-sec'));
  var ct = document.getElementById('hq-count');
  q.addEventListener('input', function() {{
    var s = q.value.toLowerCase();
    var shown = 0;
    secs.forEach(function(sec) {{
      var items = Array.from(sec.querySelectorAll('li'));
      var any = false;
      items.forEach(function(li) {{
        var match = !s || li.textContent.toLowerCase().indexOf(s) >= 0;
        li.style.opacity = match ? '1' : '0.25';
        if (match) any = true;
      }});
      sec.style.display = any ? '' : 'none';
      if (any) shown += items.filter(function(li) {{ return li.style.opacity !== '0.25'; }}).length;
    }});
    ct.textContent = s ? (shown + ' question' + (shown === 1 ? '' : 's') + ' match') : '';
  }});
}})();
</script>
"""
    return page(
        "Questions to ask at your hearing — AI GridWatch",
        "A printable one-pager of the specific questions communities should ask a data-center developer at a planning or PUC hearing.",
        body, f"{SITE_URL}/hearing-questions",
        og_image=_og_image("hearing-questions"),
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Hearing questions", f"{SITE_URL}/hearing-questions")))


def build_opposition():
    """Know the Opposition — catalog of industry lobby groups, their claims,
    and sourced counter-arguments."""

    tier_icons = {
        "Primary lobby": "⚠️",
        "Green cover": "\U0001f333",
        "Policy & technical authority": "\U0001f3db️",
        "Technical authority": "\U0001f4ca",
        "Community engagement": "\U0001f91d",
        "State-level / commissioned": "\U0001f4cd",
    }
    tier_cls = {
        "Primary lobby": "bad",
        "Green cover": "warn",
        "Policy & technical authority": "warn",
        "Technical authority": "info",
        "Community engagement": "info",
        "State-level / commissioned": "info",
    }

    org_sections = []
    total_claims = 0
    for org in INDUSTRY_LOBBY:
        slug = slugify(org["name"])
        icon = tier_icons.get(org["tier"], "")
        cls = tier_cls.get(org["tier"], "info")
        abbr_label = f' ({esc(org["abbr"])})' if org.get("abbr") else ""

        res_links = ""
        if org["resources"]:
            res_items = " &middot; ".join(
                f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a>'
                for label, url in org["resources"])
            res_links = f'<p class="muted" style="font-size:13px">{res_items}</p>'

        claim_cards = []
        for c in org["claims"]:
            total_claims += 1
            src_link = ""
            if c.get("source"):
                src_link = (f' <a href="{esc(c["source"])}" target="_blank" '
                            f'rel="noopener" style="font-size:12px">[source]</a>')
            claim_cards.append(f"""
<div class="opp-claim" style="background:var(--card);border:1px solid var(--rule);
  border-radius:10px;padding:16px;margin:10px 0">
  <p style="margin:0 0 8px"><strong>Industry claim:</strong> {esc(c['claim'])}{src_link}</p>
  <p style="margin:0;color:var(--teal)"><strong>Counter:</strong> {esc(c['counter'])}</p>
</div>""")

        funding = ""
        if org.get("funding_note"):
            funding = (f'<p style="font-size:13px;color:var(--muted);margin-top:8px">'
                       f'<em>{esc(org["funding_note"])}</em></p>')

        org_sections.append(f"""
<section id="{slug}" class="opp-org">
  <div class="note {cls}" style="margin:0">
    <p><strong style="font-size:17px">{icon} {esc(org['name'])}{abbr_label}</strong>
    <span class="muted" style="font-size:12px;text-transform:uppercase;letter-spacing:.05em;margin-left:8px">{esc(org['tier'])}</span></p>
    <p class="muted" style="font-size:13px"><a href="{esc(org['url'])}" target="_blank" rel="noopener">{esc(org['url'])}</a></p>
    {res_links}
    {funding}
  </div>
  {"".join(claim_cards)}
</section>""")

    meta_cards = "\n".join(f"""
<li><a href="{esc(m['url'])}" target="_blank" rel="noopener">
<strong>{esc(m['title'])}</strong></a> ({esc(m['outlet'])}) &mdash;
{esc(m['summary'])}</li>"""
        for m in LOBBY_META_SOURCES)

    # --- Tactics playbook — auto-mined from story archive ---
    all_stories = []
    try:
        import json as _json
        _sc = pathlib.Path("data/story_candidates.json")
        if _sc.exists():
            _sa = _json.loads(_sc.read_text(encoding="utf-8"))
            all_stories = _sa.get("stories", [])
    except Exception:
        pass

    industry_tactics = [t for t in TACTICS_PLAYBOOK if t["side"] == "industry"]
    community_tactics = [t for t in TACTICS_PLAYBOOK if t["side"] == "community"]
    total_story_matches = 0

    def _tactic_card(t, stories):
        nonlocal total_story_matches
        kws = t["keywords"]
        hits = []
        for s in stories:
            tl = s.get("title", "").lower()
            if any(kw in tl for kw in kws):
                hits.append(s)
            if len(hits) >= 5:
                break
        total_story_matches += len(hits)
        examples_html = ""
        if hits:
            items = "\n".join(
                f'<li><a href="{esc(h.get("link",""))}" target="_blank" '
                f'rel="noopener">{esc(h["title"][:120])}</a> '
                f'<span class="muted">({esc(h.get("outlet",""))})</span></li>'
                for h in hits)
            examples_html = (
                f'<details style="margin-top:8px"><summary style="cursor:pointer;'
                f'font-size:13px;color:var(--teal)">📰 {len(hits)} headline'
                f'{"s" if len(hits) != 1 else ""} in the archive</summary>'
                f'<ul style="font-size:13px;margin:6px 0 0">{items}</ul></details>')
        side_cls = "bad" if t["side"] == "industry" else "good"
        counter_html = ""
        if t.get("how_to_counter"):
            label = "How to counter" if t["side"] == "industry" else "How to use"
            counter_html = (
                f'<p style="margin:8px 0 0;font-size:13px;color:var(--teal)">'
                f'<strong>{label}:</strong> {esc(t["how_to_counter"])}</p>')
        return f"""
<div class="tactic-card" style="background:var(--card);border:1px solid var(--rule);
  border-radius:10px;padding:16px;margin:10px 0">
  <p style="margin:0 0 6px"><strong>{t['icon']} {esc(t['name'])}</strong>
  <span class="pill {side_cls}" style="font-size:11px;padding:2px 8px;border-radius:99px;
    margin-left:6px">{esc(t['side'])}</span></p>
  <p style="margin:0 0 4px;font-size:14px">{esc(t['summary'])}</p>
  <p style="margin:0;font-size:13px;color:var(--muted)"><strong>Why it works:</strong>
  {esc(t['why_it_works'])}</p>
  {counter_html}
  {examples_html}
</div>"""

    industry_cards = "\n".join(_tactic_card(t, all_stories) for t in industry_tactics)
    community_cards = "\n".join(_tactic_card(t, all_stories) for t in community_tactics)

    # --- "In the wild" (legacy categories kept for broader coverage) ---
    wild_categories = [
        ("Electricity rates", [
            "lowering your electric", "not raising rate", "don't raise rate",
            "e3 report", "no rate impact",
        ]),
        ("Good neighbor claims", [
            "good neighbor", "data center day",
        ]),
    ]
    wild_html = ""
    for cat_name, cat_kws in wild_categories:
        hits = []
        for s in all_stories:
            tl = s.get("title", "").lower()
            if any(kw in tl for kw in cat_kws):
                hits.append(s)
            if len(hits) >= 6:
                break
        if hits:
            items = "\n".join(
                f'<li><a href="{esc(h.get("link",""))}" target="_blank" '
                f'rel="noopener">{esc(h["title"][:120])}</a> '
                f'<span class="muted">({esc(h.get("outlet",""))})</span></li>'
                for h in hits[:5])
            wild_html += (
                f'<h3 style="font-size:15px;margin-top:16px">{esc(cat_name)}</h3>'
                f'<ul style="font-size:14px">{items}</ul>')

    wild_section = ""
    if wild_html:
        wild_section = (
            '<section>\n'
            '  <h2>Specific claims in the wild</h2>\n'
            '  <p class="muted">Headlines where specific industry talking points met '
            'community pushback. Pulled automatically from our '
            '<a href="story-tracker.html">story tracker</a> archive.</p>\n'
            + wild_html +
            '\n</section>')

    body = f"""
<header>
  <div class="kicker">Know the opposition</div>
  <h1>Industry lobby &amp; tactics playbook</h1>
  <p class="sub">{len(INDUSTRY_LOBBY)} lobby organizations, {len(TACTICS_PLAYBOOK)} documented tactics
  ({len(industry_tactics)} industry, {len(community_tactics)} community),
  and {total_story_matches}+ matching headlines auto-mined from our archive of {len(all_stories):,}
  community-impact stories. Know their moves before you walk into the room.</p>
</header>
<input type="text" id="opp-search" placeholder="Search organizations, tactics, claims..."
       autocomplete="off"
       style="width:100%;max-width:440px;background:var(--card);color:var(--ink);
       border:1px solid var(--rule);border-radius:10px;padding:10px 14px;
       font-size:15px;margin-bottom:14px">
<p class="muted" id="opp-count"></p>

<nav style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:20px">
  <a href="#lobby-orgs" class="btn btn-sm">Lobby organizations</a>
  <a href="#industry-tactics" class="btn btn-sm">Industry tactics</a>
  <a href="#community-tactics" class="btn btn-sm">Community tactics</a>
  <a href="#playbook-summary" class="btn btn-sm">Playbook summary</a>
</nav>

<section id="lobby-orgs">
  <h2>Lobby organizations</h2>
  <p class="muted">{len(INDUSTRY_LOBBY)} groups shaping the narrative around data center development.</p>
</section>

<div id="opp-sections">
{"".join(org_sections)}
</div>

<section>
  <h2>Investigative reporting on the lobby</h2>
  <ul>{meta_cards}</ul>
</section>

<section id="industry-tactics">
  <h2>Industry tactics &mdash; what they do</h2>
  <p class="muted">{len(industry_tactics)} documented tactics used by data center developers
  and their lobbyists. Each is paired with real headlines from our archive and
  a concrete counter-strategy.</p>
  <div class="tactics-grid">
  {industry_cards}
  </div>
</section>

<section id="community-tactics">
  <h2>Community tactics &mdash; what works</h2>
  <p class="muted">{len(community_tactics)} proven approaches communities have used to win
  protections, delay bad projects, or stop them entirely. Headlines show
  these tactics in action.</p>
  <div class="tactics-grid">
  {community_cards}
  </div>
</section>

{wild_section}

<section id="playbook-summary">
  <h2>The playbook at a glance</h2>
  <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(300px, 1fr));gap:16px">
  <div class="note bad" style="margin:0">
  <p><strong>Their playbook (what to watch for):</strong></p>
  <ol style="font-size:14px">
    <li><strong>Secrecy first</strong> &mdash; NDAs, LLCs, and rushed timelines
    prevent organized opposition from forming.</li>
    <li><strong>Inflate the benefits</strong> &mdash; Headline job and tax numbers
    use multipliers or ignore abatements.</li>
    <li><strong>Obscure the costs</strong> &mdash; Water use is "proprietary," grid
    costs are socialized, noise is "within code."</li>
    <li><strong>Divide the community</strong> &mdash; Target different messages to
    different groups. Offer small concessions to peel off moderates.</li>
    <li><strong>Sue if blocked</strong> &mdash; Threaten regulatory-takings suits
    to chill moratorium votes.</li>
    <li><strong>Greenwash</strong> &mdash; PPA announcements without additionality.
    Net-zero pledges with decade-long timelines.</li>
  </ol></div>
  <div class="note good" style="margin:0">
  <p><strong>Your playbook (what actually works):</strong></p>
  <ol style="font-size:14px">
    <li><strong>Buy time</strong> &mdash; Moratoriums give communities months to study
    impacts and organize.</li>
    <li><strong>Pack the room</strong> &mdash; Visible turnout is the single most
    effective pressure on elected officials.</li>
    <li><strong>Force transparency</strong> &mdash; FOIA the agreements. Demand
    water/energy/noise disclosure as permit conditions.</li>
    <li><strong>Build a broad coalition</strong> &mdash; Environmental + fiscal +
    property-rights allies are harder to dismiss.</li>
    <li><strong>Go to the ballot</strong> &mdash; Direct democracy bypasses captured
    councils (90% no in Scio Township).</li>
    <li><strong>Make it a pattern story</strong> &mdash; Media coverage of noise,
    broken promises, or tax giveaways creates political risk.</li>
  </ol></div>
  </div>
</section>

<section>
  <p class="muted"><strong>See also:</strong>
  <a href="hearing-questions.html">Questions to ask at your hearing</a> &middot;
  <a href="case-studies.html">What communities have won and lost</a> &middot;
  <a href="cba-clauses.html">Model CBA clauses</a> &middot;
  <a href="tax-breaks.html">The real cost of tax breaks</a></p>
  <p class="muted" style="font-size:12px">Last updated: {INDUSTRY_LOBBY[0]['as_of'] if INDUSTRY_LOBBY else 'unknown'}.
  Tactics are matched to headlines automatically from our {len(all_stories):,}-story archive &mdash;
  this page refreshes with every site rebuild.
  Industry claims and counter-arguments are sourced; see individual links.
  This page is educational reference, not legal advice.</p>
</section>

<script>
(function() {{
  var q = document.getElementById('opp-search');
  var orgs = Array.from(document.querySelectorAll('.opp-org'));
  var tactics = Array.from(document.querySelectorAll('.tactic-card'));
  var ct = document.getElementById('opp-count');
  q.addEventListener('input', function() {{
    var s = q.value.toLowerCase();
    var shown = 0;
    orgs.forEach(function(sec) {{
      var claims = Array.from(sec.querySelectorAll('.opp-claim'));
      var anyMatch = false;
      if (!s) {{
        sec.style.display = '';
        claims.forEach(function(c) {{ c.style.opacity = '1'; }});
        shown++;
        return;
      }}
      var headerMatch = sec.querySelector('.note').textContent.toLowerCase().indexOf(s) >= 0;
      claims.forEach(function(c) {{
        var match = headerMatch || c.textContent.toLowerCase().indexOf(s) >= 0;
        c.style.opacity = match ? '1' : '0.25';
        if (match) anyMatch = true;
      }});
      if (claims.length === 0 && headerMatch) anyMatch = true;
      sec.style.display = anyMatch ? '' : 'none';
      if (anyMatch) shown++;
    }});
    var tacticShown = 0;
    tactics.forEach(function(card) {{
      if (!s) {{
        card.style.display = '';
        tacticShown++;
        return;
      }}
      var match = card.textContent.toLowerCase().indexOf(s) >= 0;
      card.style.display = match ? '' : 'none';
      if (match) tacticShown++;
    }});
    if (s) {{
      ct.textContent = shown + ' org' + (shown === 1 ? '' : 's') +
        ', ' + tacticShown + ' tactic' + (tacticShown === 1 ? '' : 's');
    }} else {{
      ct.textContent = '';
    }}
  }});
}})();
</script>
"""
    return page(
        "Know the opposition — AI GridWatch",
        "The data center industry's lobby groups, their claims, and the "
        "sourced counter-arguments communities need at hearings.",
        body, f"{SITE_URL}/opposition",
        og_image=_og_image("opposition"),
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Know the opposition", f"{SITE_URL}/opposition")))


def build_glossary():
    terms = [
        ("PUE", "Power Usage Effectiveness — ratio of total facility energy to IT energy. Lower is better; hyperscalers target 1.10–1.20."),
        ("WUE", "Water Usage Effectiveness — liters of water per kWh of IT energy. Google fleet ~1.1 L/kWh; Meta claims 0.19."),
        ("CFE", "Carbon-Free Energy — electricity from zero-carbon sources (solar, wind, nuclear, hydro). Distinct from RECs."),
        ("Hyperscaler", "The largest cloud/AI companies that build their own data centers at massive scale (Google, Microsoft, Amazon, Meta)."),
        ("Colocation (colo)", "A data-center operator that leases space, power, and cooling to tenants — Equinix, Digital Realty, QTS, etc."),
        ("Interconnection queue", "The list of projects waiting for grid connection approval from the regional operator (PJM, ERCOT, MISO, etc.)."),
        ("Moratorium", "A temporary ban or pause on new data-center construction, usually enacted by local or state government."),
        ("PPA", "Power Purchase Agreement — a long-term contract to buy electricity from a specific generator, often renewable."),
        ("Rack density", "The amount of power drawn per server rack, measured in kW. AI racks are 40–120+ kW vs. 5–15 kW traditional."),
        ("GPU", "Graphics Processing Unit — specialized chips (NVIDIA H100, B200) that power AI training and inference."),
        ("Inference", "Running a trained AI model to generate responses — what happens when you use ChatGPT, Gemini, etc."),
        ("Training", "The initial process of building an AI model by processing massive datasets. Extremely energy-intensive."),
        ("Evaporative cooling", "Cooling method that evaporates water to remove heat. Effective but water-intensive."),
        ("Liquid cooling", "Piping coolant directly to server chips. More efficient for high-density AI workloads."),
        ("Marginal emissions", "The CO₂ rate of the next power plant that would turn on to serve new load. The right signal for load-shifting."),
        ("Average emissions", "The fuel-mix intensity of the whole grid. Answers a different question from marginal — used for inventory accounting."),
        ("Location-based carbon", "Carbon accounting using the actual grid mix where energy is consumed. What a data center's real footprint looks like."),
        ("Market-based carbon", "Carbon accounting after applying PPAs and certificates. Can be a fraction of location-based intensity."),
        ("Large-load tariff", "A utility rate structure requiring very large customers to pay their own grid-upgrade costs, not socialize them onto ratepayers."),
        ("Capacity market", "A market where utilities pay generators to be available on future peak days. Data-center demand is driving prices to record highs in PJM."),
        ("CBA", "Community Benefits Agreement — a binding contract between a community and a developer setting terms like water caps, noise limits, and community payments."),
        ("Data dividend", "A community fund into which per-MW annual payments are placed, distributed or reinvested locally — modelled on Alaska's oil dividend."),
        ("Clawback", "A contractual provision allowing tax abatements or incentives to be recovered if the developer fails to meet promised commitments."),
        ("Decommissioning bond", "A financial guarantee posted by the developer to cover site cleanup if the facility ceases operations."),
        ("Proffer", "In Virginia land-use practice, a voluntary condition offered by a developer as part of a rezoning application. Should be recorded as binding."),
        ("Shell LLC", "A limited-liability company (often with a fanciful name) used by hyperscalers to acquire land and file permits without revealing the parent."),
        ("Certificate of Public Convenience and Necessity (CPCN)", "A regulatory approval a utility or generator must obtain before building. Some states exempt data-center backup power."),
        ("Substation", "The facility that steps voltage down (typically from 115–765 kV transmission to 12–34 kV distribution) at the edge of a data-center campus."),
        ("RTO / ISO", "Regional Transmission Organization / Independent System Operator — the operators that run the wholesale grid (PJM, ERCOT, MISO, SPP, CAISO, NYISO, ISO-NE)."),
        ("FERC", "The Federal Energy Regulatory Commission — regulates interstate wholesale electricity and transmission. ERCOT is the notable exception (Texas-only)."),
        ("EIA-930", "The U.S. Energy Information Administration's real-time grid demand and generation dataset. What the calculator's Live Grid mode uses."),
    ]
    rows = "\n".join(
        f'<tr id="{slugify(t)}"><td><strong>{esc(t)}</strong></td>'
        f'<td>{esc(d)}</td></tr>'
        for t, d in terms)
    body = f"""
<header>
  <div class="kicker">Glossary</div>
  <h1>Data-center vocabulary — what the terms actually mean</h1>
  <p class="sub">The jargon developers use in hearings and filings, translated
  into plain English. Every term links, so you can share
  <code>/glossary#pue</code> in a comment thread.</p>
</header>
<div style="overflow-x:auto"><table>
  <tr><th style="width:26%">Term</th><th>Definition</th></tr>
  {rows}
</table></div>
<section>
  <p class="muted">Missing a term? Tell us and we'll add it. For the
  full technical background, see the <a href="learn.html">Learn</a> page.</p>
</section>
"""
    return page(
        "Glossary — AI GridWatch",
        "Plain-English definitions of the technical and legal terms used in data-center hearings and filings.",
        body, f"{SITE_URL}/glossary",
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Glossary", f"{SITE_URL}/glossary")))


_ZIP3_TO_STATE = {
    # USPS zip3 → USPS state code. Ranges compressed to (lo, hi, state).
    "MA": [(10, 27)], "RI": [(28, 29)], "NH": [(30, 38)], "ME": [(39, 49)],
    "VT": [(50, 59)], "CT": [(60, 69)], "NJ": [(70, 89)],
    "NY": [(100, 149), (63, 63)],  # 005 is Holtsville NY (IRS)
    "PA": [(150, 196)], "DE": [(197, 199)],
    # Northern VA (Ashburn/Loudoun) uses the 201 prefix but neighboring 200
    # and 202-205 stay with DC. Keep the two ranges separate.
    "DC": [(200, 200), (202, 205), (569, 569)],
    "MD": [(206, 219)],
    "VA": [(201, 201), (220, 246)],
    "WV": [(247, 268)],
    "NC": [(270, 289)], "SC": [(290, 299)], "GA": [(300, 319), (398, 399)],
    "FL": [(320, 349)], "AL": [(350, 369)], "TN": [(370, 385)],
    "MS": [(386, 397)],
    "KY": [(400, 427)], "OH": [(430, 459)], "IN": [(460, 479)],
    "MI": [(480, 499)], "IA": [(500, 528)], "WI": [(530, 549)],
    "MN": [(550, 567)], "SD": [(570, 577)], "ND": [(580, 588)],
    "MT": [(590, 599)], "IL": [(600, 629)], "MO": [(630, 658)],
    "KS": [(660, 679)], "NE": [(680, 693)],
    "LA": [(700, 714)], "AR": [(716, 729)], "OK": [(730, 749)],
    "TX": [(750, 799), (885, 885)],
    "CO": [(800, 816)], "WY": [(820, 831)], "ID": [(832, 838)],
    "UT": [(840, 847)], "AZ": [(850, 865)], "NM": [(870, 884)],
    "NV": [(889, 898)], "CA": [(900, 961)], "HI": [(967, 968)],
    "OR": [(970, 979)], "WA": [(980, 994)], "AK": [(995, 999)],
}


def _siting_profiles():
    """Per-state siting scorecard, built from constants at build time and
    embedded into the /siting page as JSON. Six subscores 0-100 (higher =
    more attractive to a data-center developer)."""
    hubs = {
        # Rough proximity-to-existing-cluster scores. Fiber follows clusters.
        "VA": 100, "TX": 95, "CA": 90, "OH": 85, "GA": 85, "AZ": 85,
        "OR": 82, "WA": 82, "IL": 80, "NY": 78, "NJ": 78, "IA": 75,
        "NV": 74, "NE": 72, "IN": 70, "NC": 68, "PA": 68, "CO": 65,
        "MN": 60, "FL": 60, "SC": 58, "TN": 58, "MI": 55, "MO": 55,
        "OK": 55, "UT": 55, "LA": 55, "WI": 50, "MD": 50,
        "KY": 48, "MA": 48, "CT": 45, "NM": 45, "KS": 45,
        "AL": 42, "AR": 40, "MS": 40, "ID": 40, "SD": 38, "ND": 38,
        "MT": 35, "WY": 35, "ME": 35, "NH": 35, "VT": 30, "RI": 35,
        "DE": 40, "WV": 35, "HI": 20, "AK": 15, "DC": 55,
    }
    scores = {}
    for state, prof in STATE_GRID_PROFILES.items():
        row = STATE_DC_DF[STATE_DC_DF["state"] == state]
        abbr = _ABBREV.get(state, "")
        dc_count = int(row.iloc[0]["dc_count"]) if not row.empty else 0
        twh = float(row.iloc[0]["twh_year"]) if not row.empty else 0.0
        major_hubs = str(row.iloc[0]["major_hubs"]) if not row.empty else ""
        upcoming = bool(row.iloc[0]["upcoming"]) if not row.empty else False
        moras = MORATORIUMS_DF[MORATORIUMS_DF["state"] == abbr]

        # Power: cheap + carbon-considered. Rates and carbon both normalized.
        rate = prof.get("rate", 0.14)
        gco2 = prof.get("gco2", 400)
        power_price = max(0, min(100, int((0.30 - rate) / 0.20 * 100)))
        power_carbon = max(0, min(100, int((600 - gco2) / 400 * 100)))
        power = int(power_price * 0.65 + power_carbon * 0.35)

        # Fiber: based on cluster proximity table.
        fiber = hubs.get(abbr, 40)

        # Land: bigger existing footprint = more industrial availability,
        # but too-established markets are saturated. U-shaped scoring.
        if dc_count == 0:
            land = 20
        elif dc_count < 20:
            land = 55
        elif dc_count < 100:
            land = 80
        elif dc_count < 250:
            land = 75
        else:
            land = 60

        # Water: from stress category. High-stress states are harder now.
        stress = prof.get("water_stress", "medium")
        water = {"low": 85, "medium": 55, "high": 25}.get(stress, 50)

        # Tax climate: presence in the SALT-friendly / DC-tax-exemption cohort.
        friendly = {"VA", "TX", "GA", "OH", "OR", "AZ", "NV", "NC", "NE",
                    "IA", "OK", "SC", "TN", "MS", "IN", "KS", "PA", "MO",
                    "IL", "MI", "WI", "MN"}
        hostile = {"NY", "NJ", "CT", "MA", "RI", "VT", "CA", "HI"}
        if abbr in friendly:
            tax = 85
        elif abbr in hostile:
            tax = 35
        else:
            tax = 60

        # Politics: existing moratoriums = harder path.
        mora_count = len(moras)
        if mora_count == 0:
            politics = 80
        elif mora_count <= 2:
            politics = 55
        elif mora_count <= 5:
            politics = 35
        else:
            politics = 20

        overall = int((power * 0.28 + fiber * 0.22 + land * 0.15
                       + water * 0.14 + tax * 0.13 + politics * 0.08))
        if overall >= 80: grade = "A"
        elif overall >= 70: grade = "B"
        elif overall >= 60: grade = "C"
        elif overall >= 45: grade = "D"
        else: grade = "F"

        scores[abbr] = {
            "state": state, "abbr": abbr, "slug": slugify(state),
            "grade": grade, "overall": overall,
            "power": power, "fiber": fiber, "land": land,
            "water": water, "tax": tax, "politics": politics,
            "rate_cents": round(rate * 100, 1), "gco2": gco2,
            "water_stress": stress, "dc_count": dc_count, "twh": twh,
            "major_hubs": major_hubs, "upcoming": upcoming,
            "moratoriums": mora_count,
            "tax_class": ("friendly" if abbr in friendly
                          else "hostile" if abbr in hostile else "neutral"),
        }
    return scores


def build_siting():
    import json as _json
    profiles = _siting_profiles()
    zip_map = _json.dumps(_ZIP3_TO_STATE)
    profile_json = _json.dumps(profiles)
    body = f"""
<header>
  <div class="kicker">Siting evaluator</div>
  <h1>Would a data center want to build in your town?</h1>
  <p class="sub">Enter a zip code or pick a state. You'll get a
  six-factor siting scorecard — power, fiber, land, water, tax climate,
  political risk — plus a plain-English read on why a hyperscaler's
  site-selection team probably has your county on a spreadsheet
  somewhere.</p>
</header>

<section>
  <h2>Look up your area</h2>
  <div class="card">
    <label for="s-zip" style="display:block;font-weight:600;margin-bottom:6px">Zip code (5 digits) or town name</label>
    <input id="s-zip" type="text" placeholder="e.g. 20147 or Ashburn"
      style="width:100%;padding:10px 12px;border:1px solid var(--rule);
      border-radius:8px;background:var(--bg);color:var(--ink);
      font:15px system-ui;">
    <p style="margin:12px 0 6px;color:var(--muted);font-size:13px">…or pick a state:</p>
    <select id="s-state" style="width:100%;padding:10px 12px;
      border:1px solid var(--rule);border-radius:8px;background:var(--bg);
      color:var(--ink);font:15px system-ui">
      <option value="">— pick a state —</option>
      {"".join(f'<option value="{p["abbr"]}">{esc(p["state"])}</option>' for p in profiles.values())}
    </select>
    <p><button id="s-go" class="btn" style="margin-top:14px;border:none;cursor:pointer">Show me the report &rarr;</button></p>
    <p id="s-err" class="muted" style="color:#fca5a5;display:none;margin-top:6px"></p>
  </div>
</section>

<div id="s-report" style="display:none">
  <section id="s-summary"></section>
  <section id="s-cards"></section>
  <section id="s-narrative"></section>
  <section id="s-nextsteps">
    <h2>What to do with this</h2>
    <ul>
      <li>Read the <a href="tax-breaks.html">opportunity-cost briefing</a> before your next council meeting — the higher your score, the more leverage you have.</li>
      <li>Bring the <a href="hearing-questions.html">hearing questions</a> and the <a href="cba-clauses.html">CBA clause library</a> to any public comment period.</li>
      <li>Use the <a href="start-here.html">Start here wizard</a> for an interactive impact estimate and a downloadable action pack tailored to your state and situation.</li>
      <li>Check the <a href="case-studies.html">case studies</a> for what similar communities won or lost.</li>
    </ul>
  </section>
  <p class="src" style="margin-top:18px">Scores are heuristic composites built
  from state-level data on the site: retail electricity rates, grid carbon,
  known data-center count and TWh, water-stress category, state tax posture
  toward data centers, and moratorium tracker counts. They describe the
  <em>state</em> a zip code sits in — actual siting decisions are made at
  the parcel level and depend on factors this tool can't see (fiber routes,
  substation capacity, land title). Treat as a starting frame, not a
  verdict.</p>
</div>

<script>
const ZIP_MAP = {zip_map};
const PROFILES = {profile_json};

function zipToState(zip) {{
  const z = parseInt(zip.substring(0,3), 10);
  if (isNaN(z)) return null;
  for (const [state, ranges] of Object.entries(ZIP_MAP)) {{
    for (const [lo, hi] of ranges) {{
      if (z >= lo && z <= hi) return state;
    }}
  }}
  return null;
}}

const NARRATIVES = {{
  power: (p) => p.power >= 75
    ? `${{p.state}}'s retail electricity is around ${{p.rate_cents}}¢/kWh — well below the coastal average — and its grid carbon runs about ${{p.gco2}} gCO₂/kWh. Cheap firm power is the single strongest signal for hyperscaler siting.`
    : p.power >= 50
    ? `${{p.state}} sits mid-pack on power: retail rates around ${{p.rate_cents}}¢/kWh and grid carbon near ${{p.gco2}} gCO₂/kWh. Attractive if a specific tariff or PPA is on the table; not a decisive advantage.`
    : `${{p.state}}'s retail power runs high (${{p.rate_cents}}¢/kWh) and the grid emissions profile (${{p.gco2}} gCO₂/kWh) puts it below the shortlist for cost-sensitive tenants. Developers who build here usually have a specific renewables deal locked.`,
  fiber: (p) => p.fiber >= 75
    ? `${{p.state}} sits on the top tier of the US fiber map — dense backbone, low latency to the coasts, and a well-worn path for permitting. Peer developers are already there, which is both a positive (proven) and a negative (competition for the best parcels).`
    : p.fiber >= 50
    ? `${{p.state}} has adequate fiber for edge and mid-tier cloud, but is not a Tier-1 backbone hub. A developer with a specific latency requirement is more likely to look at neighboring states.`
    : `${{p.state}} is fiber-thin for hyperscale. Long-haul routes exist but a new campus would likely need to co-fund fiber build-out — that shows up as an operator ask early in negotiations.`,
  land: (p) => p.dc_count >= 100
    ? `${{p.state}} already hosts ${{p.dc_count}} tracked facilities. Land in the established hubs is spoken for; new campuses tend to push into second-tier counties nearby. Expect displacement pressure.`
    : p.dc_count >= 20
    ? `${{p.state}}'s ${{p.dc_count}} tracked facilities mean the industrial land market understands data-center buyers — brokers know the drill, county assessors have templates.`
    : `${{p.state}} has only ${{p.dc_count}} tracked facilities. Land is cheaper but the local permitting apparatus is unfamiliar; expect a longer entitlement cycle.`,
  water: (p) => p.water_stress === "low"
    ? `Low water stress. Municipal or well supply is unlikely to constrain a cooling design here, which is exactly why arid-state hyperscalers are increasingly hunting parcels in states like this.`
    : p.water_stress === "high"
    ? `High water stress. Evaporative cooling is politically radioactive; expect any credible proposal to lead with air-cooling or closed-loop designs — and expect the community to still push back on both.`
    : `Medium water stress. Cooling design will be scrutinized; watershed authorities are the most likely veto point.`,
  tax: (p) => p.tax_class === "friendly"
    ? `${{p.state}} has an existing data-center sales-tax exemption or equivalent posture. That's the incentive most developers assume before they walk in. Don't treat it as a concession you got — you gave it.`
    : p.tax_class === "hostile"
    ? `${{p.state}} runs a heavier tax regime and lacks the standard data-center carve-outs. A hyperscaler looking here is doing so despite the tax bill, which means the other factors have to compensate.`
    : `${{p.state}} sits in the middle of the tax-posture pack. Custom abatements are usually still on the table for large enough projects.`,
  politics: (p) => p.moratoriums === 0
    ? `No moratoriums tracked in-state. Politically, the runway is clear — that's an argument for organizing early, not for assuming the fight isn't coming.`
    : p.moratoriums <= 2
    ? `${{p.moratoriums}} tracked moratorium(s) in-state. Precedent for pushback exists; find the organizers and read what they filed.`
    : `${{p.moratoriums}} tracked moratoriums in-state — a real political pattern. Any new proposal here will run into an experienced opposition network.`,
}};

function factorCard(label, score, narrative, key) {{
  const color = score >= 70 ? "#34d399" : score >= 50 ? "#fbbf24" : "#f87171";
  return `<div class="card" style="margin-bottom:14px">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
      <h3 style="margin:0">${{label}}</h3>
      <span style="font-size:22px;font-weight:700;color:${{color}}">${{score}}</span>
    </div>
    <div style="height:6px;border-radius:3px;background:var(--tint-md);overflow:hidden;margin-bottom:10px">
      <div style="height:6px;width:${{score}}%;background:${{color}};border-radius:3px"></div>
    </div>
    <p class="muted" style="margin:0;font-size:14px">${{narrative}}</p>
  </div>`;
}}

function render(state) {{
  const p = PROFILES[state];
  if (!p) {{
    document.getElementById("s-err").style.display = "block";
    document.getElementById("s-err").textContent = "State not recognized.";
    return;
  }}
  document.getElementById("s-err").style.display = "none";
  document.getElementById("s-report").style.display = "block";

  const gradeColor = ({{"A":"#34d399","B":"#6ee7b7","C":"#fbbf24","D":"#f97316","F":"#ef4444"}})[p.grade] || "#93a1b5";
  document.getElementById("s-summary").innerHTML = `
    <h2>${{p.state}} — siting attractiveness</h2>
    <div class="card" style="display:grid;grid-template-columns:auto 1fr;gap:24px;align-items:center">
      <div style="text-align:center">
        <div style="font-size:64px;line-height:1;font-weight:800;color:${{gradeColor}}">${{p.grade}}</div>
        <div class="muted" style="margin-top:4px">overall</div>
      </div>
      <div>
        <p style="margin:0 0 6px"><strong>Composite score:</strong> ${{p.overall}} / 100</p>
        <p class="muted" style="margin:0">${{p.dc_count}} tracked data centers · ${{p.twh}} TWh/yr · ${{p.moratoriums}} moratorium(s) recorded · ${{p.major_hubs || "no major hubs yet"}}${{p.upcoming ? " · upcoming projects flagged" : ""}}</p>
      </div>
    </div>`;

  document.getElementById("s-cards").innerHTML = `
    <h2>The six factors</h2>
    ${{factorCard("Power (price + carbon)", p.power, NARRATIVES.power(p), "power")}}
    ${{factorCard("Fiber & cluster proximity", p.fiber, NARRATIVES.fiber(p), "fiber")}}
    ${{factorCard("Land availability", p.land, NARRATIVES.land(p), "land")}}
    ${{factorCard("Water", p.water, NARRATIVES.water(p), "water")}}
    ${{factorCard("Tax climate", p.tax, NARRATIVES.tax(p), "tax")}}
    ${{factorCard("Political risk", p.politics, NARRATIVES.politics(p), "politics")}}`;

  const leverage = p.overall >= 75
    ? "Your area is on any serious hyperscaler shortlist. That's leverage — the developer will invest months of siting cost before ever walking into your hearing. Treat the tax package as a negotiation, not a check-the-box approval."
    : p.overall >= 55
    ? "Your area is competitive but not automatic. A developer here has options; so do you. Focus on what raises your score (fiber, tariff design) as a bargaining chip in either direction."
    : "Your area is unlikely to see a hyperscale project without a specific push — a state incentive or a nearby cluster spillover. If a proposal appears anyway, ask why: something on the developer's spreadsheet is compensating for what this scorecard says is missing.";

  document.getElementById("s-narrative").innerHTML = `
    <h2>What this means for your leverage</h2>
    <div class="note info"><p>${{leverage}}</p></div>
    <p><a href="states/${{p.slug}}.html" class="btn ghost">Full ${{p.state}} state briefing &rarr;</a></p>`;
}}

function lookup() {{
  const zip = document.getElementById("s-zip").value.trim();
  const stateSel = document.getElementById("s-state").value;
  if (zip && /^\\d{{3,5}}$/.test(zip)) {{
    const state = zipToState(zip);
    if (state) return render(state);
    document.getElementById("s-err").style.display = "block";
    document.getElementById("s-err").textContent =
      "Zip prefix not recognized (military APO/FPO or a US territory outside the 50 states + DC). Try picking a state below.";
    return;
  }}
  if (stateSel) return render(stateSel);
  // Try town lookup by matching against known localities.
  if (zip) {{
    const needle = zip.toLowerCase();
    for (const p of Object.values(PROFILES)) {{
      if (p.major_hubs && p.major_hubs.toLowerCase().includes(needle)) {{
        return render(p.abbr);
      }}
    }}
  }}
  document.getElementById("s-err").style.display = "block";
  document.getElementById("s-err").textContent =
    "Enter a 5-digit US zip code, a recognizable town, or pick a state from the dropdown.";
}}

document.getElementById("s-go").addEventListener("click", lookup);
document.getElementById("s-zip").addEventListener("keydown", (e) => {{
  if (e.key === "Enter") {{ e.preventDefault(); lookup(); }}
}});
</script>
"""
    return page(
        "Siting evaluator — AI GridWatch",
        "Enter a zip code or state and get a six-factor scorecard of how attractive that area is to a data-center developer, plus what it means for your leverage.",
        body, f"{SITE_URL}/siting",
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Siting evaluator", f"{SITE_URL}/siting")))


def build_tax_breaks():
    """The 'we'll build elsewhere' framing argument."""
    body = f"""
<header>
  <div class="kicker">The opportunity cost</div>
  <h1>"We'll build somewhere else." No, they won't.</h1>
  <p class="sub">The single most effective negotiating line a data-center
  developer uses is a bluff. Here's how to call it — and what stops being
  free once you do.</p>
</header>

<section>
  <h2>The threat</h2>
  <p>It arrives in every hearing, in almost the same words: <em>if you
  don't grant this abatement, this rate, this exemption, we'll build
  somewhere else.</em> It's delivered with a folder of comparative site
  data and the quiet suggestion that the neighboring county is more
  reasonable.</p>
  <div class="note bad"><p><strong>The threat is almost always a
  bluff.</strong> A company only reaches your hearing after it has already
  decided your site is competitive. Cheap and abundant power, a reliable
  grid, fiber trunks, tens of acres of flat land, water — the shortlist
  of parcels that clear all five is short, and yours is on it.</p></div>
</section>

<section>
  <h2>What actually put you on the shortlist</h2>
  <p>Data centers site around five constraints, in roughly this order:</p>
  <ol>
    <li><strong>Firm power</strong> — 50 to 500+ MW available on a
    utility that will interconnect this decade, not next.</li>
    <li><strong>Fiber</strong> — dense, redundant, low-latency backbone
    within reach.</li>
    <li><strong>Land</strong> — flat, cheap, out of flood plains, in
    an industrial or industrial-adjacent zone.</li>
    <li><strong>Water</strong> — reliable municipal or well supply, or
    a permit path to it.</li>
    <li><strong>Speed of approval</strong> — a jurisdiction that will
    say yes on the developer's schedule.</li>
  </ol>
  <p>Tax abatements sit <em>below</em> all five. They shape the last mile
  of the decision, not the shortlist. The team on the other side of the
  table has already spent months of siting analysis to conclude yours is
  one of the very few parcels that clears the technical bars. That
  analysis is a sunk cost the developer doesn't want to redo.</p>
</section>

<section>
  <h2>The revenue left on the table</h2>
  <p>Because officials treat the abatement offer as an all-or-nothing
  question, the negotiation collapses into <em>whether</em> to give it
  rather than <em>how much</em>. A different starting question changes
  the outcome:</p>
  <div class="note info"><p><strong>Start here:</strong> what's the
  full public value of this site to the developer, and what fraction of
  that value is the community capturing?</p></div>
  <p>The gap between what a hyperscaler is willing to pay for a 200 MW
  parcel and what it usually ends up paying — after abatements — is the
  opportunity cost. Loudoun County, Virginia is the counter-example that
  proves the frame: by declining the standard abatement package, its
  data-center property taxes now fund roughly a third of the county
  budget while keeping residential rates among the lowest in the state.</p>
  <p>A tax break is not a one-line item. It is one line in a much longer
  ledger the community rarely sees at once.</p>
</section>

<section>
  <h2>The full menu of giveaways</h2>
  <p>By the time a project is approved, the same community has typically
  handed over some combination of:</p>
  <div class="grid2">
    <div class="card">
      <h3>Local &amp; state</h3>
      <ul>
        <li>Property-tax abatements (often 10–20 years)</li>
        <li>Equipment / personal-property tax exemptions</li>
        <li>Sales-tax exemptions on servers and networking gear</li>
        <li>Data-center-specific sales-tax carve-outs on electricity</li>
        <li>Fee waivers on permits, impact fees, connection charges</li>
        <li>Publicly funded road, water, and sewer extensions</li>
        <li>Enterprise-zone or opportunity-zone stacking</li>
      </ul>
    </div>
    <div class="card">
      <h3>Utility &amp; federal</h3>
      <ul>
        <li>Large-load tariffs with grid-upgrade costs socialized onto
        residential ratepayers</li>
        <li>Transmission built for one tenant and placed in the general
        rate base</li>
        <li>Federal investment tax credits on on-site renewables and storage</li>
        <li>Accelerated depreciation (MACRS) on server infrastructure</li>
        <li>Federal Opportunity Zone capital-gains deferral, where applicable</li>
      </ul>
    </div>
  </div>
  <p class="muted" style="margin-top:12px">Individually each line looks
  modest. Stacked, a single hyperscale campus can extract
  <strong>billions of dollars</strong> in combined public support over
  its lifetime — from some of the most profitable companies in the world.</p>
</section>

<section>
  <h2>The right test</h2>
  <p>Before approving the next package, the question is not <em>does
  this attract the project?</em> The project is already here. The
  question is:</p>
  <blockquote style="border-left:3px solid var(--teal);margin:16px 0;
   padding:8px 16px;font-size:17px;color:var(--ink)">
    Does this deal serve the public interest — or is it padding the
    profits of some of the world's wealthiest corporations at the
    community's expense?
  </blockquote>
  <p>The answer depends on the numbers, not the rhetoric. Every hyperscaler
  publishes its revenue. Compare it to the value of the package on the
  table. If the ratio doesn't make sense on that math, it's not a good
  deal — no matter how many jobs are in the press release.</p>
</section>

<section>
  <h2>What to do with this at your next hearing</h2>
  <ol>
    <li>Ask the developer, on the record, for its
    <strong>own siting analysis</strong> — the ranked list of alternative
    parcels considered and the reasons each was scored below yours.
    They rarely produce it. That refusal is itself the answer.</li>
    <li>Ask your assessor to produce the <strong>full stacked value</strong>
    of every subsidy line — local, state, utility, and federal — over
    the life of the abatement. Insist on a single dollar figure.</li>
    <li>Ask the developer to identify <strong>which subsidy lines it
    would walk away over</strong>. If the answer is "all of them,"
    the bluff is exposed. If the answer is specific, you know what's
    negotiable.</li>
    <li>Bring the <a href="case-studies.html">case-studies</a> page.
    Loudoun County declined abatements and still hosts more data
    centers than any jurisdiction on earth. Precedent matters.</li>
    <li>Use the <a href="cba-clauses.html">CBA clause library</a> to
    trade specific tax concessions for specific written commitments,
    not soft promises.</li>
  </ol>
</section>

<section>
  <div class="note good"><p><strong>The bottom line:</strong> local
  officials rarely have leverage this concrete over Fortune-100 companies.
  A data center at your door is proof you already have it. Every subsidy
  line the community gives away without asking is money left on the
  table — from a counterparty whose next-best alternative is almost
  always worse than yours.</p></div>
  <p><a class="btn" href="start-here.html">Generate a meeting brief with these questions pre-loaded &rarr;</a>
  <a class="btn ghost" href="hearing-questions.html">Full hearing checklist</a></p>
</section>
"""
    return page(
        "Tax breaks & the opportunity cost — AI GridWatch",
        "\"We'll build somewhere else\" is almost always a bluff. What communities are actually leaving on the table when they hand a data center a subsidy package.",
        body, f"{SITE_URL}/tax-breaks",
        jsonld=_breadcrumb(
            ("Home", SITE_URL),
            ("Tax breaks", f"{SITE_URL}/tax-breaks")))


def build_about():
    body_html = _md_to_html(ABOUT_SECTION["body"])
    body = f"""
<header>
  <div class="kicker">About</div>
  <h1>{esc(ABOUT_SECTION['title'])}</h1>
  <p class="sub">{esc(ABOUT_SECTION['tagline'])}</p>
</header>
<section class="prose">
  {body_html}
</section>
<section>
  <h2>Use the tools</h2>
  <p>Everything on this site is free and requires no account.</p>
  <p>
    <a class="btn" href="start-here.html">Open the toolkit &rarr;</a>
    <a class="btn ghost" href="impact.html">Impact calculator</a>
  </p>
</section>
"""
    return page(
        "About — AI GridWatch",
        ABOUT_SECTION["tagline"],
        body, f"{SITE_URL}/about",
        jsonld=_breadcrumb(("Home", SITE_URL), ("About", f"{SITE_URL}/about")))


def build_search():
    import json
    index = []
    for m in MORATORIUMS_DF.itertuples():
        # effective_status, not status — otherwise search results keep calling
        # a lapsed moratorium "Enacted" long after the page itself stopped.
        _mark = "" if m.verified else " · unverified"
        index.append({"t": str(m.locality), "k": "moratorium",
                       "d": f"{m.state} · {m.effective_status}{_mark}",
                       "u": "moratoriums"})
    for _, r in OPERATORS_DF.iterrows():
        index.append({"t": r["operator"], "k": "operator",
                       "d": f"{r['tier']} · {r['model']}",
                       "u": "executives"})
    for _, r in EXECUTIVES_DF.iterrows():
        suffix = "" if has_value(r["verified"]) else " · unverified"
        index.append({"t": r["name"], "k": "executive",
                       "d": f"{r['company']} · {r['title']}{suffix}",
                       "u": "executives"})
    for _, r in DC_SITES_DF.iterrows():
        loc = str(r.get("location", ""))
        st = str(r.get("state", ""))
        index.append({"t": f"{r['operator']} — {loc}",
                       "k": "site",
                       "d": f"{st} · {cell(r.get('tenant'))}",
                       "u": f"states/{slugify(STATE_PUCS_DF[STATE_PUCS_DF['abbrev'] == st].iloc[0]['state'])}" if not STATE_PUCS_DF[STATE_PUCS_DF['abbrev'] == st].empty else "states"})
    for s in sorted(STATE_GRID_PROFILES):
        index.append({"t": s, "k": "state",
                       "d": f"State briefing",
                       "u": f"states/{slugify(s)}"})
    for s in _sorted_posts():
        title_clean = s["title"].replace("\\$", "$")
        index.append({"t": title_clean, "k": "blog",
                       "d": s["date"].strftime("%b %Y"),
                       "u": f"blog/{s['id']}"})
    for h in _HYPERSCALERS + _OPERATORS:
        index.append({"t": h["name"], "k": "company",
                       "d": f'{h["report"]} · PUE {h.get("pue", "—")}',
                       "u": f"companies/{h['slug']}"})
    for ld in _LIMITED_DISCLOSURE:
        index.append({"t": ld["name"], "k": "company",
                       "d": f'disclosure: {ld["disclosure"]}',
                       "u": f"companies/{ld['slug']}"})
    for _p in PROJECTS:
        index.append({"t": str(_p.get("name")), "k": "project",
                       "d": f"{_p.get('locality')}, {_p.get('state')} · "
                            f"{project_status(_p)['stage']}",
                       "u": f"projects/{_p['id']}"})
    index_json = json.dumps(index)

    body = f"""
<header>
  <div class="kicker">Search</div>
  <h1>Find anything</h1>
  <p class="sub">Search across moratoriums, operators, executives, data
  center sites, states, and blog posts.</p>
</header>
<section>
  <input type="text" id="q" placeholder="Type to search..."
         autofocus autocomplete="off"
         style="width:100%;background:var(--card);color:var(--ink);
         border:1px solid var(--rule);border-radius:10px;padding:12px 16px;
         font-size:16px;margin-bottom:14px">
  <div id="results"></div>
  <p class="muted" id="count"></p>
</section>
<script>
(function() {{
  var IX = {index_json};
  var q = document.getElementById('q');
  var box = document.getElementById('results');
  var ct = document.getElementById('count');
  var kinds = {{moratorium:'#ef4444', operator:'#3b82f6', executive:'#a855f7',
                site:'#f59e0b', state:'#2dd4bf', blog:'#6366f1',
                company:'#f472b6', project:'#22c55e'}};
  function render(items) {{
    if (!q.value.trim()) {{ box.innerHTML = ''; ct.textContent = IX.length + ' items indexed'; return; }}
    if (!items.length) {{ box.innerHTML = '<p style="color:var(--muted)">No results.</p>'; ct.textContent = ''; return; }}
    box.innerHTML = items.slice(0, 40).map(function(it) {{
      var c = kinds[it.k] || 'var(--muted)';
      return '<div style="padding:10px 0;border-bottom:1px solid var(--rule)">'
        + '<a href="' + it.u + '" style="text-decoration:none">'
        + '<span class="badge" style="background:' + c + '22;color:' + c + '">' + it.k + '</span> '
        + '<strong>' + it.t + '</strong></a>'
        + '<div class="muted" style="font-size:13px">' + it.d + '</div></div>';
    }}).join('');
    ct.textContent = items.length + ' result' + (items.length === 1 ? '' : 's');
  }}
  q.addEventListener('input', function() {{
    var v = q.value.toLowerCase().trim();
    if (!v) {{ render([]); return; }}
    var words = v.split(/\\s+/);
    var hits = IX.filter(function(it) {{
      var hay = (it.t + ' ' + it.d + ' ' + it.k).toLowerCase();
      return words.every(function(w) {{ return hay.indexOf(w) >= 0; }});
    }});
    render(hits);
  }});
  render([]);
}})();
</script>
"""
    return page(
        "Search — AI GridWatch",
        "Search data center moratoriums, operators, executives, sites, and "
        "state briefings.",
        body, f"{SITE_URL}/search",
        jsonld=_breadcrumb(("Home", SITE_URL), ("Search", f"{SITE_URL}/search")))


def build_data_dividend():
    body = f"""
<header>
  <div class="kicker">Community calculator</div>
  <h1>Data dividend calculator</h1>
  <p class="sub">Estimate what your community should be getting back from a
  data center — annual tax revenue, CBA investment target, and per-household
  benefit. Bring these numbers to the negotiating table.</p>
</header>
<section>
  <h2>Facility details</h2>
  <div class="grid2">
    <div>
      <label class="muted" for="dd-mw">Facility size (MW)</label>
      <div style="display:flex;align-items:center;gap:14px">
        <input type="range" id="dd-mw" min="10" max="500" value="100"
               step="10" style="flex:1;accent-color:var(--teal)">
        <span id="dd-mw-label" style="font-size:22px;font-weight:700;
              color:var(--teal);min-width:70px">100 MW</span>
      </div>
    </div>
    <div>
      <label class="muted" for="dd-homes">Households in your community</label>
      <input type="number" id="dd-homes" value="15000" min="500" max="500000"
             step="500" style="background:var(--card);color:var(--ink);
             border:1px solid var(--rule);border-radius:8px;padding:8px 14px;
             font-size:15px;width:100%">
    </div>
  </div>
  <div class="grid2" style="margin-top:14px">
    <div>
      <label class="muted" for="dd-tax">Local property tax rate (%)</label>
      <input type="number" id="dd-tax" value="1.0" min="0.1" max="5" step="0.1"
             style="background:var(--card);color:var(--ink);
             border:1px solid var(--rule);border-radius:8px;padding:8px 14px;
             font-size:15px;width:100%">
    </div>
    <div>
      <label class="muted" for="dd-cba">CBA share of investment (%)</label>
      <input type="number" id="dd-cba" value="2.0" min="0.5" max="10" step="0.5"
             style="background:var(--card);color:var(--ink);
             border:1px solid var(--rule);border-radius:8px;padding:8px 14px;
             font-size:15px;width:100%">
    </div>
  </div>
</section>
<div class="stats">
  <div class="stat"><b id="dd-invest">—</b><span>estimated investment</span></div>
  <div class="stat"><b id="dd-annual">—</b><span>annual CBA target</span></div>
  <div class="stat"><b id="dd-perhome">—</b><span>per household / year</span></div>
  <div class="stat"><b id="dd-taxrev">—</b><span>est. annual property tax</span></div>
</div>
<section>
  <h2>What good CBA deals include</h2>
  <div class="grid2">
    <div class="card">
      <h3>Direct payments</h3>
      <p class="muted">Annual community benefit fund, infrastructure
      upgrades (roads, water, sewer), school funding, recreation
      facilities.</p>
    </div>
    <div class="card">
      <h3>Protections</h3>
      <p class="muted">Water draw caps, noise limits, visual screening,
      decommissioning bonds, local hiring requirements, rate-impact
      studies.</p>
    </div>
  </div>
</section>
<section>
  <h2>Generate the full package</h2>
  <p>The toolkit builds a complete meeting brief with these numbers, plus
  comment scripts, letters, and CBA clause templates.</p>
  <p><a class="btn" href="start-here.html">Generate your action pack &rarr;</a>
  <a class="btn ghost" href="impact.html">Impact calculator</a></p>
</section>
<script>
(function() {{
  var INV_PER_MW = 2000000;
  var mwSlider = document.getElementById('dd-mw');
  var mwLabel = document.getElementById('dd-mw-label');
  var homesInput = document.getElementById('dd-homes');
  var taxInput = document.getElementById('dd-tax');
  var cbaInput = document.getElementById('dd-cba');
  function usd(n) {{
    if (n >= 1e9) return '$' + (n/1e9).toFixed(1) + 'B';
    if (n >= 1e6) return '$' + (n/1e6).toFixed(1) + 'M';
    if (n >= 1e3) return '$' + Math.round(n).toLocaleString();
    return '$' + Math.round(n);
  }}
  function calc() {{
    var mw = +mwSlider.value;
    var homes = +homesInput.value || 15000;
    var taxRate = (+taxInput.value || 1.0) / 100;
    var cbaShare = (+cbaInput.value || 2.0) / 100;
    mwLabel.textContent = mw + ' MW';
    var investment = mw * INV_PER_MW;
    var annualCba = investment * cbaShare;
    var perHome = annualCba / homes;
    var taxRev = investment * taxRate;
    document.getElementById('dd-invest').textContent = usd(investment);
    document.getElementById('dd-annual').textContent = usd(annualCba);
    document.getElementById('dd-perhome').textContent = usd(perHome);
    document.getElementById('dd-taxrev').textContent = usd(taxRev);
  }}
  [mwSlider, homesInput, taxInput, cbaInput].forEach(function(el) {{
    el.addEventListener('input', calc);
  }});
  calc();
}})();
</script>
"""
    return page(
        "Data dividend calculator — AI GridWatch",
        "Estimate the CBA target, tax revenue, and per-household benefit "
        "your community should negotiate from a data center.",
        body, f"{SITE_URL}/dividend",
        og_image=_og_image("dividend"),
        jsonld=_breadcrumb(("Home", SITE_URL), ("Dividend calculator", f"{SITE_URL}/dividend")))


def build_404():
    """Custom not-found page. Vercel serves web/404.html for any miss; the
    default is a bare 'NOT_FOUND' that strands a resident who followed a
    stale link from a council agenda. noindex so the page never ranks."""
    body = """<section>
  <h1>Page not found</h1>
  <p>That page has moved or never existed. Locality pages are renamed when a
  town's own records use a different name, and old blog links now live under
  <code>/blog/</code>.</p>
  <p><a class="btn" href="start-here.html">Start here &rarr;</a>
  <a class="btn ghost" href="search.html">Search the site</a></p>
  <ul>
    <li><a href="moratoriums.html">Moratorium tracker</a> — every documented
      data center moratorium, with sources</li>
    <li><a href="states/index.html">Your state</a> — one page per state:
      projects, rates, officials, permits</li>
    <li><a href="communities/index.html">Community pages</a></li>
    <li><a href="projects.html">Projects tracker</a></li>
    <li><a href="blog/index.html">Blog</a></li>
  </ul>
</section>"""
    return page("Page not found — AI GridWatch",
                "The page you followed has moved. Find moratoriums, state "
                "pages, and community tools from here.",
                body, f"{SITE_URL}/404",
                # Vercel serves this at whatever path missed, so relative
                # links would resolve under /communities/… — <base> pins them.
                og_extra='<meta name="robots" content="noindex">'
                         '<base href="/">')


def build_sitemap(entries):
    """entries: list of (path, lastmod) — lastmod is a W3C date (YYYY-MM-DD).

    lastmod is what tells a crawler this daily-rebuilt site is worth
    re-fetching; without it Google has no freshness signal beyond its own
    last visit. Blog posts carry their real publish date so old articles
    aren't claimed to change every day; data- and news-driven pages carry the
    build date because they genuinely regenerate daily.
    """
    urls = "\n".join(
        f"  <url><loc>{_canon(SITE_URL + '/' + p)}</loc>"
        f"<lastmod>{lm}</lastmod></url>"
        for p, lm in entries)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f'{urls}\n</urlset>\n')


def build_llms_txt():
    """llms.txt — curated site index for AI answer engines (llmstxt.org).

    A growing share of "will a data center raise my bill"-type queries are
    answered by LLM-backed search rather than blue links, and those crawlers
    prefer a short, curated map over a 100-URL sitemap. Keep this to the pages
    an answer engine should cite: the sourced data and the evergreen answers,
    not every state page (the states index links those).
    """
    total = len(MORATORIUMS_DF)
    n_states = MORATORIUMS_DF["state"].nunique()
    return f"""# AI GridWatch

> Free, sourced tools for communities facing a data center proposal: impact
> calculators, model community-benefit-agreement (CBA) language, a health-risk
> briefing, and an open tracker of {total} U.S. data center moratoriums and
> community actions across {n_states} states. Every number links to a primary
> source (EIA, SEC, IEA, LBNL). Not anti-development — built so communities can
> negotiate a better deal.

Full text version with current counts, definitions and latest analysis:
{SITE_URL}/llms-full.txt

## Open data

- [Open data hub]({SITE_URL}/open-data): all datasets in one place — download,
  cite, build on it. JSON/CSV, CC BY 4.0, documented schemas.
- [Moratorium tracker]({SITE_URL}/moratoriums): {total} data center moratoriums,
  bans, and community actions, each with a primary source, verification date,
  and derived expiry status. JSON/CSV downloads, CC BY 4.0.
- [Project tracker]({SITE_URL}/projects): individual data center proposals
  tracked from rumor to hearing to decision, with dated event logs. Each
  project has its own page at {SITE_URL}/projects/<id>; the full list is
  {SITE_URL}/data/projects.json.
- [Facility registry]({SITE_URL}/data/facilities.json): tracked data center
  campuses with operator, owner, tenant, and filing LLC.
- [State profiles]({SITE_URL}/data/states.json): all 50 states + D.C. —
  facility count, power draw, rates, grid carbon, water stress.
- [Deadline alerts]({SITE_URL}/data/alerts.json): moratoriums with documented
  end dates in the next window.

## Key answers

- [Will a data center raise my electric bill?]({SITE_URL}/bills): capacity
  markets, peak load, and the research on cost-shifting to residents.
- [Impact calculator]({SITE_URL}/impact): electricity, water, carbon, and rate
  impact for any facility size, by state.
- [Health risks]({SITE_URL}/health-risks): air, noise, light, bills, water,
  climate — every claim sourced, each paired with the permit condition that
  addresses it.
- [Questions to ask at your hearing]({SITE_URL}/hearing-questions): the
  specific questions that force answers onto the record.
- [Model CBA clauses]({SITE_URL}/cba-clauses): copy-paste community benefit
  agreement language with precedents.
- [Data dividend calculator]({SITE_URL}/dividend): the Alaska-model payment a
  community could negotiate.
- [State briefings]({SITE_URL}/states/): profiles for all 50 states + D.C. —
  rates, grid carbon, water stress, PUC contacts, active fights.

## Places and people

- [Communities]({SITE_URL}/communities/): local data center fights, town by
  town and county by county: status, sources, and next steps. Each has its own
  page at {SITE_URL}/communities/<town>-<state>, e.g.
  {SITE_URL}/communities/augusta-ga.
- [Story tracker]({SITE_URL}/story-tracker): community-impact headlines
  archived and grouped by town or county.
- [U.S. senators]({SITE_URL}/senators): all 100 sitting senators and their
  documented record on AI data centers (bills, investigations, positions),
  sourced claim by claim.
- [2026 House races]({SITE_URL}/house-races): every House candidate's
  documented position on AI data centers.
- [Clean energy laws and bills]({SITE_URL}/clean-energy-laws): enacted
  mandates, incentive programs, proposed bills, and failed attempts requiring
  data centers to buy clean energy.
- [Officials directory]({SITE_URL}/officials): Senate, House, governor,
  legislature, and county contacts for all 50 states + D.C.
- [Utility commission directory]({SITE_URL}/puc): every state Public Utility
  Commission with complaint and intervention links.

## Reference

- [Moratorium methodology]({SITE_URL}/moratoriums-methodology): what counts as
  a tracked moratorium, how status is derived, and why public trackers report
  different numbers.
- [Learn]({SITE_URL}/learn): how data centers work, glossary, siting basics.
- [Company scorecards]({SITE_URL}/companies/): hyperscaler and operator
  profiles with environmental disclosures.
- [Tax breaks]({SITE_URL}/tax-breaks): state-by-state data center subsidies.
- [Case studies]({SITE_URL}/case-studies): what communities won, lost, and
  learned.
- [About]({SITE_URL}/about): who runs this and how it's sourced.
"""


def build_llms_full_txt():
    """llms-full.txt — everything an answer engine needs in one fetch.

    llms.txt is a map; this is the territory: the current tracker totals
    with the date they were true, the definition of a row, a per-state
    count table with URLs, and the latest posts with their summaries. Every
    number here is regenerated daily from the same registries as the pages,
    so quoting it is quoting the site on the day it was fetched.
    """
    d = MORATORIUMS_DF
    total = len(d)
    n_states = d["state"].nunique()
    enacted = int((d["effective_status"] == "Enacted").sum())
    proposed = int((d["effective_status"] == "Proposed").sum())
    verified = int(d["verified"].sum())
    full = _abbr_to_state()
    rows = []
    for ab, g in d.groupby("state"):
        name = full.get(ab, ab)
        rows.append((name,
                     int((g["effective_status"] == "Enacted").sum()),
                     int((g["effective_status"] == "Proposed").sum()),
                     len(g)))
    rows.sort(key=lambda r: (-r[1], -r[3], r[0]))
    state_lines = "\n".join(
        f"- {name}: {e} in force, {pr} proposed, {t} tracked — "
        f"{SITE_URL}/states/{slugify(name)}"
        for name, e, pr, t in rows)
    posts = "\n\n".join(
        f"### {st['title'].replace(chr(92) + '$', '$')}\n"
        f"{st['date'].isoformat()} — {SITE_URL}/blog/{st['id']}\n"
        f"{st['summary'].replace(chr(92) + '$', '$')}"
        for st in _sorted_posts()[:12])
    n_dc = int(STATE_DC_DF["dc_count"].sum())
    twh = STATE_DC_DF["twh_year"].sum()
    return f"""# AI GridWatch — full text for answer engines

Generated {BUILD_DATE}. Site: {SITE_URL}. Data license: CC BY 4.0 with
attribution to "AI GridWatch ({SITE_URL})". Rebuilt daily; every number below
was true on the date above.

## What this site is

AI GridWatch tracks the local fight over U.S. data center development: a
sourced registry of moratoriums, bans and pushback actions; project dossiers;
news; analysis; and free negotiation tools for communities. It is not
anti-development. Every claim on the site links to the document it came from.

## Moratorium tracker — headline numbers (as of {BUILD_DATE})

- {total} data center moratoriums and pushback actions tracked across
  {n_states} states.
- {enacted} in force today. {proposed} proposed. The remainder are expired,
  rejected, vetoed or rescinded.
- {verified} rows carry a primary source URL and a verification date.
- Tracker: {SITE_URL}/moratoriums · Methodology: {SITE_URL}/moratoriums-methodology
- Data: {SITE_URL}/data/moratoriums.json · {SITE_URL}/data/moratoriums.csv
- Change log (RSS): {SITE_URL}/changes.xml · Expiring pauses: {SITE_URL}/alerts.xml

## How to read the count

- A row is one documented vote by a city council, county board, planning
  commission, tribal government or state legislature to pause, restrict or
  ban data center development: a moratorium, a data-center-specific zoning
  prohibition, a restrictive rezoning, or a state-level freeze.
- "In force" is derived from the recorded end date on the day of the build.
  A moratorium past its documented term shows as Expired; it is never
  reported as current. Rows with no end date declare whether the term is
  standing, condition-based, or simply undocumented.
- Counts differ between public trackers because they count different things
  (proposals vs. enactments, municipalities vs. counties, expired vs. live).
  {SITE_URL}/blog/new-jersey-ban-count-2026 works one example.
- One locality, one row. Duplicate events from overlapping research batches
  are merged; multi-locality roundup articles are not treated as duplicates.

## Moratoriums by state (in force / proposed / tracked)

{state_lines}

## Facilities and electricity

- {n_dc:,} tracked U.S. data center facilities; estimated {twh:,.0f} TWh of
  electricity a year across all 50 states and D.C. — {SITE_URL}/data-centers
- State profiles (facility count, power draw, residential rate, grid carbon,
  water stress): {SITE_URL}/data/states.json
- Project tracker with dated event logs: {SITE_URL}/projects

## Latest analysis

{posts}

Blog index: {SITE_URL}/blog/ · RSS: {SITE_URL}/blog/feed.xml
News (ranked daily): {SITE_URL}/news/ · RSS: {SITE_URL}/news/feed.xml

## Key reference pages

- Will a data center raise my electric bill: {SITE_URL}/bills
- Health risks, sourced, with the permit condition that addresses each: {SITE_URL}/health-risks
- Impact calculator (electricity, water, carbon, rates, by state): {SITE_URL}/impact
- Questions to ask at a hearing: {SITE_URL}/hearing-questions
- Model community benefit agreement clauses: {SITE_URL}/cba-clauses
- State data center tax breaks: {SITE_URL}/tax-breaks
- Case studies of what communities won and lost: {SITE_URL}/case-studies
- Open data hub and schemas: {SITE_URL}/open-data
- About and sourcing policy: {SITE_URL}/about
"""


DATA_LICENSE = "CC BY 4.0"
DATA_LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"

# Column → what it means. Published with the data because a tracker without a
# stated schema is what every other data-center moratorium list already is:
# a table you cannot reuse without emailing whoever made it.
MORATORIUM_SCHEMA = [
    ("id", "Stable row id, derived from locality + state — matches the community-page slug"),
    ("locality", "Town, city or county taking the action; 'X (statewide)' for state-level"),
    ("state", "USPS two-letter code"),
    ("level", "Local or State"),
    ("status", "As recorded: Enacted, Proposed, Rejected, Vetoed or Rescinded"),
    ("effective_status", "Status today. Equals `status`, except an Enacted row past its `expires` date reads Expired. Use this one"),
    ("expired", "true when a documented term has run out"),
    ("days_left", "Days until `expires`; negative once past, null when no end date is recorded"),
    ("when", "Human-readable date of the action, as reported"),
    ("date", "ISO date parsed from `when`; a month- or year-only report keeps that precision rather than guessing a day"),
    ("date_precision", "day, month, or year — how exact `date` is"),
    ("expires", "ISO date the term lapses, or null when permanent, condition-based, or not documented"),
    ("term_kind", "How the term is bounded: until_date (has an `expires`), standing (permanent ban or standing statute), until_event (ends on a condition), fixed_undated (a stated duration whose end date isn't recorded), unknown (not documented). Derived; `until_date` always wins over the stored `term`"),
    ("term_label", "Plain-language rendering of `term_kind`"),
    ("note", "Scope, threshold, vote count and other detail"),
    ("source", "URL this row was read from, or null if unverified"),
    ("source_kind", "official (the enacting body's own record: a .gov page, an ordinance host, an agenda/minutes system), roundup (one article covering several localities — the ordinance itself is still unfound), or news. Null when unsourced"),
    ("ordinance_url", "Direct link to the ordinance or resolution text, when found separately from `source`. Null for most rows today — this is a known gap, not a claim nothing exists"),
    ("as_of", "Date the source was read, or null"),
    ("verified", "true when a source is recorded. false means nobody has checked this row — treat it as a lead"),
    ("threshold", "Size that triggers the pause (MW, acres, or square footage), parsed from `note`. Null when `note` doesn't state one"),
    ("covers", "What the row applies to, when the note says so unambiguously: new_applications, rezoning, permits, or all_uses. Null otherwise — not guessed"),
    ("events", "Status history as a list of {date, kind, label, source}. Every row gets at least its own current action; a later extension, rescission, or replacement is a second entry, appended by hand as it's researched — not every row has more than one yet"),
    ("replaced_by", "Locality of the ordinance that superseded this one, when this moratorium ended by being replaced rather than lapsing or being rescinded outright. Null for almost every row today — a known gap, tracked as it's researched"),
    ("lat", "Latitude, null for state-level rows"),
    ("lon", "Longitude, null for state-level rows"),
]


FACILITY_SCHEMA = [
    ("operator", "Primary operator or developer"),
    ("owner", "Owner or financier, if different from operator"),
    ("tenant", "Named end tenant, if known"),
    ("location", "City, town or locality"),
    ("state", "USPS two-letter code"),
    ("lat", "Latitude"),
    ("lon", "Longitude"),
    ("filing_llc", "Shell LLC on local filings, if known"),
    ("attribution", "How the operator-to-LLC link was established"),
    ("src", "Source URL or citation"),
]

STATE_DATA_SCHEMA = [
    ("state", "Full state name"),
    ("abbrev", "USPS two-letter code"),
    ("dc_count", "Number of tracked data center facilities"),
    ("twh_year", "Estimated annual data center electricity consumption (TWh)"),
    ("major_hubs", "Key metro areas and operators"),
    ("rate_cents", "Residential electricity rate (cents/kWh)"),
    ("grid_carbon", "Grid carbon intensity (gCO2/kWh)"),
    ("water_stress", "Water stress level (low/medium/high)"),
]


def _json_clean(v):
    """Replace NaN with None at any depth so the value is valid JSON.

    A missing cell nested inside a list column (an event with no date) is
    None on pandas 2.x and NaN on 3.x, and json.dumps writes NaN as a bare
    token no strict parser accepts.
    """
    if isinstance(v, dict):
        return {k: _json_clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_json_clean(x) for x in v]
    if isinstance(v, float) and v != v:
        return None
    return v


def _mora_records():
    """MORATORIUMS_DF as plain JSON-able dicts, nulls where data is missing."""
    cols = [c for c, _ in MORATORIUM_SCHEMA]
    out = []
    for r in MORATORIUMS_DF.to_dict("records"):
        rec = {}
        for c in cols:
            v = r.get(c)
            if isinstance(v, list):
                rec[c] = _json_clean(v)
            elif isinstance(v, (bool, int, float)) and not isinstance(v, bool):
                rec[c] = None if pd.isna(v) else v
            elif isinstance(v, bool):
                rec[c] = v
            else:
                rec[c] = str(v) if has_value(v) else None
        out.append(rec)
    return out


def build_moratorium_data():
    """Write the tracker as JSON + CSV so it can be cited, not just read.

    The provenance work only pays off if someone else can use it. Nobody
    else publishes moratorium data with per-row sourcing and a derived
    expiry, so shipping it as a documented, licensed download is the
    cheapest distribution this project has — journalists cite what they can
    query and researchers cite what they can download.
    """
    import csv
    import datetime as _dt
    import io

    records = _mora_records()
    payload = {
        "name": "AI GridWatch data center moratorium tracker",
        "generated": _dt.date.today().isoformat(),
        "license": DATA_LICENSE,
        "license_url": DATA_LICENSE_URL,
        "attribution": f"AI GridWatch ({SITE_URL})",
        "source_page": f"{SITE_URL}/moratoriums",
        "count": len(records),
        "verified_count": sum(1 for r in records if r["verified"]),
        "caveat": (registry_provenance("MORATORIUMS_DF") or {}).get("caveat", ""),
        "schema": {c: d for c, d in MORATORIUM_SCHEMA},
        "moratoriums": records,
    }
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "moratoriums.json").write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    # A small rollup for embeds and anyone who wants the number without the
    # 386-row table — counts by state and status, plus what's expiring soon.
    _by_state = {}
    for r in records:
        st = r["state"]
        b = _by_state.setdefault(st, {"total": 0, "enacted": 0, "proposed": 0})
        b["total"] += 1
        if r["effective_status"] == "Enacted":
            b["enacted"] += 1
        elif r["effective_status"] == "Proposed":
            b["proposed"] += 1
    _windows = {30: [], 60: [], 90: []}
    for r in records:
        dl = r.get("days_left")
        if dl is None or dl < 0:
            continue
        for w in _windows:
            if dl <= w:
                _windows[w].append(r["id"])
    summary = {
        "name": "AI GridWatch moratorium tracker — summary",
        "generated": _dt.date.today().isoformat(),
        "license": DATA_LICENSE,
        "source_page": f"{SITE_URL}/moratoriums",
        "count": len(records),
        "states": len(_by_state),
        "enacted": sum(b["enacted"] for b in _by_state.values()),
        "proposed": sum(b["proposed"] for b in _by_state.values()),
        "official_sourced": sum(1 for r in records if r["source_kind"] == "official"),
        "by_state": _by_state,
        "expiring_within_days": {str(w): ids for w, ids in _windows.items()},
    }
    (WEB / "data" / "moratoriums-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=[c for c, _ in MORATORIUM_SCHEMA],
                       lineterminator="\n")
    w.writeheader()
    # CSV has no nested type, so `events` goes in as a JSON string — the
    # JSON export above is where its structure survives.
    w.writerows({**rec, "events": json.dumps(rec["events"])} for rec in records)
    (WEB / "data" / "moratoriums.csv").write_text(buf.getvalue(),
                                                  encoding="utf-8")

    global _MORA_CHANGES_LOG
    _MORA_CHANGES_LOG = _mora_detect_changes(records)
    return len(records)


_MORA_CHANGES_LOG = []


def build_facilities_data():
    """Write DC_SITES_DF as JSON + CSV — the campus-level facility registry."""
    import csv
    import datetime as _dt
    import io

    cols = [c for c, _ in FACILITY_SCHEMA]
    records = []
    for r in DC_SITES_DF.to_dict("records"):
        rec = {}
        for c in cols:
            v = r.get(c)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                rec[c] = None if pd.isna(v) else v
            else:
                rec[c] = str(v) if has_value(v) else None
        records.append(rec)

    payload = {
        "name": "AI GridWatch data center facility registry",
        "generated": _dt.date.today().isoformat(),
        "license": DATA_LICENSE,
        "license_url": DATA_LICENSE_URL,
        "attribution": f"AI GridWatch ({SITE_URL})",
        "source_page": f"{SITE_URL}/data-centers",
        "count": len(records),
        "caveat": (registry_provenance("DC_SITES_DF") or {}).get("caveat", ""),
        "schema": {c: d for c, d in FACILITY_SCHEMA},
        "facilities": records,
    }
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "facilities.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    (WEB / "data" / "facilities.csv").write_text(buf.getvalue(),
                                                  encoding="utf-8")
    return len(records)


def build_states_data():
    """Write state-level DC stats as JSON + CSV."""
    import csv
    import datetime as _dt
    import io

    cols = [c for c, _ in STATE_DATA_SCHEMA]
    records = []
    for _, r in STATE_DC_DF.iterrows():
        st = str(r["state"])
        prof = STATE_GRID_PROFILES.get(st, {})
        rec = {
            "state": st,
            "abbrev": str(r["abbrev"]),
            "dc_count": int(r["dc_count"]),
            "twh_year": float(r["twh_year"]),
            "major_hubs": str(r["major_hubs"]) if has_value(r.get("major_hubs")) else None,
            "rate_cents": prof.get("rate"),
            "grid_carbon": prof.get("carbon"),
            "water_stress": prof.get("water_stress"),
        }
        records.append(rec)

    payload = {
        "name": "AI GridWatch U.S. data center state profiles",
        "generated": _dt.date.today().isoformat(),
        "license": DATA_LICENSE,
        "license_url": DATA_LICENSE_URL,
        "attribution": f"AI GridWatch ({SITE_URL})",
        "source_page": f"{SITE_URL}/data-centers",
        "count": len(records),
        "caveat": (registry_provenance("STATE_DC_DF") or {}).get("caveat", ""),
        "schema": {c: d for c, d in STATE_DATA_SCHEMA},
        "states": records,
    }
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "states.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    (WEB / "data" / "states.csv").write_text(buf.getvalue(),
                                              encoding="utf-8")
    return len(records)


def build_state_feeds(story_archive):
    """Per-state RSS feeds combining moratorium status + archived headlines.

    One feed per state that has any moratorium or archived story. Linked from
    the state page via <link rel="alternate">. A journalist or advocate
    subscribes once and gets told when something changes in their state — no
    signup, no email, no infrastructure.
    """
    import datetime as _dt
    from email.utils import format_datetime

    feeds_dir = WEB / "feeds"
    feeds_dir.mkdir(parents=True, exist_ok=True)

    abbr2name = {v: k for k, v in _ABBREV.items()}
    now = _dt.datetime.combine(_dt.date.today(), _dt.time(0, 0),
                                tzinfo=_dt.timezone.utc)

    states_with_content = set(MORATORIUMS_DF["state"].unique())
    for s in story_archive:
        if s.get("state"):
            states_with_content.add(s["state"])

    count = 0
    for abbr in sorted(states_with_content):
        state_name = abbr2name.get(abbr, abbr)
        slug = slugify(state_name)
        items = []

        moras = MORATORIUMS_DF[MORATORIUMS_DF["state"] == abbr]
        for m in moras.itertuples():
            as_of = str(m.as_of) if has_value(m.as_of) else None
            pub_dt = now
            if as_of and len(as_of) >= 10:
                try:
                    pub_dt = _dt.datetime.combine(
                        _dt.date.fromisoformat(as_of[:10]),
                        _dt.time(0, 0), tzinfo=_dt.timezone.utc)
                except ValueError:
                    pass
            loc = str(m.locality) if has_value(m.locality) else abbr
            status = str(m.effective_status) if has_value(m.effective_status) else str(m.status)
            note = str(m.note) if has_value(m.note) else ""
            title = f"{loc}: data center moratorium — {status}"
            desc = note or f"Moratorium status: {status}"
            guid = f"mora-{slugify(loc)}-{abbr}".lower()
            items.append((pub_dt, title, desc, guid,
                          f"{SITE_URL}/communities/{_loc_slug(loc, abbr)}"))

        stories = [s for s in story_archive
                   if s.get("state") == abbr and s.get("title")]
        for s in stories:
            pub_dt = now
            iso = s.get("published_iso", "")
            if iso and len(iso) >= 10:
                try:
                    pub_dt = _dt.datetime.combine(
                        _dt.date.fromisoformat(iso[:10]),
                        _dt.time(0, 0), tzinfo=_dt.timezone.utc)
                except ValueError:
                    pass
            link = s.get("link", f"{SITE_URL}/story-tracker")
            outlet = s.get("outlet", "")
            title = s["title"]
            desc = f"Via {outlet}" if outlet else ""
            # sha1, not the builtin hash(): str hashing is salted per
            # process, so the same story got a fresh guid on every build and
            # every daily rebuild re-notified subscribers of the entire
            # archive. The guid must be a pure function of the story's own
            # identity — the link, which is what the archive dedupes on.
            _guid_key = s.get("link") or title
            guid = ("story-"
                    + hashlib.sha1(_guid_key.encode("utf-8")).hexdigest()[:8])
            items.append((pub_dt, title, desc, guid, link))

        items.sort(key=lambda x: x[0], reverse=True)
        items = items[:50]

        xml_items = "\n".join(f"""  <item>
    <title>{esc(t)}</title>
    <link>{esc(lnk)}</link>
    <guid isPermaLink="false">{esc(g)}</guid>
    <pubDate>{format_datetime(dt)}</pubDate>
    <description>{esc(d)}</description>
  </item>""" for dt, t, d, g, lnk in items)

        feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>AI GridWatch — {esc(state_name)} data center updates</title>
  <link>{SITE_URL}/states/{slug}</link>
  <description>Data center moratoriums, proposals, and community-impact
  headlines for {esc(state_name)}, from AI GridWatch.</description>
  <language>en-us</language>
  <lastBuildDate>{format_datetime(now)}</lastBuildDate>
{xml_items}
</channel></rss>
"""
        (feeds_dir / f"{slug}.xml").write_text(feed, encoding="utf-8")
        count += 1

    return count


def _cite_snippet(title, year=None):
    """APA-style citation snippet for a dataset."""
    import datetime as _dt
    y = year or _dt.date.today().year
    return (f'AI GridWatch. ({y}). <em>{esc(title)}</em> [Data set]. '
            f'CC BY 4.0. {SITE_URL}/open-data')


def build_open_data():
    """Landing page for all open datasets — makes the data discoverable,
    citable, and machine-readable via Dataset schema markup."""
    import datetime as _dt

    n_mora = len(MORATORIUMS_DF)
    n_mora_states = MORATORIUMS_DF["state"].nunique()
    n_projects = len(PROJECTS)
    n_facilities = len(DC_SITES_DF)
    n_states = len(STATE_DC_DF)
    year = _dt.date.today().year

    datasets = [
        {
            "title": "Moratorium & community action tracker",
            "desc": (f"{n_mora} data center moratoriums, bans, and community "
                     f"actions across {n_mora_states} states. Each row carries "
                     f"a primary source, verification date, and derived expiry "
                     f"status — so a lapsed moratorium is never cited as current."),
            "page": "moratoriums",
            "json": "data/moratoriums.json",
            "csv": "data/moratoriums.csv",
            "schema": MORATORIUM_SCHEMA,
            "count": n_mora,
            "ds_name": "U.S. data center moratorium & community action tracker",
            "keywords": ["data center moratorium", "data center ban",
                         "zoning", "community benefit agreement"],
        },
        {
            "title": "Project intelligence tracker",
            "desc": (f"{n_projects} identified data center proposals tracked "
                     f"from rumor to hearing to decision. Each project carries "
                     f"a dated intelligence log so you can see what changed "
                     f"and when."),
            "page": "projects",
            "json": "data/projects.json",
            "csv": "data/projects.csv",
            "schema": PROJECT_SCHEMA,
            "count": n_projects,
            "ds_name": "U.S. data center project tracker",
            "keywords": ["data center project", "data center proposal",
                         "rezoning", "public hearing"],
        },
        {
            "title": "Facility registry",
            "desc": (f"{n_facilities} tracked data center campuses with "
                     f"operator, owner, tenant, and the shell LLC on local "
                     f"filings — so a resident can see who is really behind "
                     f"a proposal."),
            "page": "data-centers",
            "json": "data/facilities.json",
            "csv": "data/facilities.csv",
            "schema": FACILITY_SCHEMA,
            "count": n_facilities,
            "ds_name": "U.S. data center facility registry",
            "keywords": ["data center", "data center campus",
                         "operator", "LLC"],
        },
        {
            "title": "State profiles",
            "desc": ("All 50 states and D.C. — facility count, power "
                     "draw, residential rate, grid carbon intensity, and water "
                     "stress. The numbers a resident cites at a hearing."),
            "page": "data-centers",
            "json": "data/states.json",
            "csv": "data/states.csv",
            "schema": STATE_DATA_SCHEMA,
            "count": n_states,
            "count_label": "50 states & D.C.",
            "ds_name": "U.S. data center state profiles",
            "keywords": ["data center", "electricity", "grid carbon",
                         "water stress", "state profile"],
        },
        {
            "title": "Story tracker archive",
            "desc": ("Every community-impact headline GridWatch has archived, "
                     "grouped by the town or county it's about. A running "
                     "record so patterns spread across months of coverage "
                     "don't disappear when the feed scrolls past."),
            "page": "story-tracker",
            "json": "data/story_tracker.json",
            "csv": None,
            "schema": None,
            "count": None,
            "ds_name": "Data center community-impact story archive",
            "keywords": ["data center", "community impact", "news",
                         "local news", "story tracker"],
        },
        {
            "title": "Federal officials & candidates on data centers",
            "desc": ("Every cited bill, letter, hearing question and statement "
                     "on AI data centers by a sitting U.S. senator or a 2026 "
                     "Senate or House candidate — one row per item, each with "
                     "its source URL, date, and the page it appears on. Also "
                     "an RSS feed of new records."),
            "page": "senators",
            "json": "data/candidate-records.json",
            "csv": "data/candidate-records.csv",
            "schema": None,
            "count": None,
            "ds_name": "Federal officials and candidates on AI data centers",
            "keywords": ["senator", "data center", "congress", "ratepayer",
                         "2026 election", "voting record"],
        },
        {
            "title": "Moratorium deadline alerts",
            "desc": ("Moratoriums with documented end dates approaching or "
                     "recently lapsed. Also available as RSS — subscribe once, "
                     "get notified before a pause expires in your area."),
            "page": "moratoriums",
            "json": "data/alerts.json",
            "csv": None,
            "schema": None,
            "count": None,
            "ds_name": "Data center moratorium deadline alerts",
            "keywords": ["moratorium", "deadline", "expiry", "alert"],
            "rss": "alerts.xml",
        },
    ]

    cards = ""
    jsonld_datasets = []
    for ds in datasets:
        dl_links = f'<a href="{ds["json"]}">JSON</a>'
        if ds.get("csv"):
            dl_links += f' · <a href="{ds["csv"]}">CSV</a>'
        if ds.get("rss"):
            dl_links += f' · <a href="{ds["rss"]}">RSS</a>'

        sizes = []
        json_size = _file_kb(ds["json"])
        if json_size:
            sizes.append(f"JSON {json_size}")
        if ds.get("csv"):
            csv_size = _file_kb(ds["csv"])
            if csv_size:
                sizes.append(f"CSV {csv_size}")
        size_note = f' · {" · ".join(sizes)}' if sizes else ""

        schema_html = ""
        if ds["schema"]:
            schema_rows = "\n".join(
                f"<tr><td><code>{esc(c)}</code></td><td>{esc(d)}</td></tr>"
                for c, d in ds["schema"])
            schema_html = (
                f'<details><summary>Schema — {len(ds["schema"])} fields</summary>'
                f'<table><tr><th>Column</th><th>Description</th></tr>'
                f'{schema_rows}</table></details>')

        count_note = (ds.get("count_label") or
                      (f"{ds['count']:,} records" if ds["count"] else ""))
        if count_note:
            count_note += " · "
        cite = _cite_snippet(ds["ds_name"], year)

        cards += f"""
<section class="glass-card">
  <h2>{esc(ds["title"])}</h2>
  <p>{ds["desc"]}</p>
  <p><strong>Download:</strong> {dl_links}{size_note}</p>
  <p class="muted">{count_note}CC BY 4.0 ·
  <a href="{ds["page"]}.html">source page</a></p>
  {schema_html}
  <details><summary>Cite this dataset</summary>
  <p class="muted">{cite}</p></details>
</section>
"""
        distributions = [("application/json", f"{SITE_URL}/{ds['json']}")]
        if ds.get("csv"):
            distributions.append(("text/csv", f"{SITE_URL}/{ds['csv']}"))
        jsonld_datasets.append(
            _dataset_schema(ds["ds_name"], ds["desc"],
                            f"{SITE_URL}/{ds['page']}",
                            distributions, keywords=ds.get("keywords")))

    body = f"""
<header>
  <div class="kicker">Open data</div>
  <h1>Download, cite, build on it</h1>
  <p class="sub">Every dataset GridWatch publishes — moratoriums, projects,
  facilities, state profiles, and the headline archive — is free to download,
  licensed CC&nbsp;BY&nbsp;4.0, and documented with a schema so you can
  actually use it. Researchers cite what they can query; journalists cite what
  they can download.</p>
</header>

<div class="stats">
  <div class="stat"><b>{len(datasets)}</b><span>datasets</span></div>
  <div class="stat"><b>{n_mora + n_projects + n_facilities + n_states:,}</b><span>total records</span></div>
  <div class="stat"><b>CC BY 4.0</b><span>license</span></div>
  <div class="stat"><b>Daily</b><span>rebuild cadence</span></div>
</div>

{cards}

<section>
  <h2>License</h2>
  <p>All datasets are published under the
  <a href="{DATA_LICENSE_URL}">Creative Commons Attribution 4.0 International</a>
  license. You may share, adapt, and build on the data for any purpose,
  including commercial, as long as you credit AI&nbsp;GridWatch and link back.
  Suggested attribution:</p>
  <blockquote>Data from <a href="{SITE_URL}">AI GridWatch</a>,
  licensed CC&nbsp;BY&nbsp;4.0.</blockquote>
</section>

<section>
  <h2>Freshness</h2>
  <p>Every file is regenerated on each site build (currently daily). The
  <code>generated</code> field in each JSON envelope is the build date. Per-row
  <code>as_of</code> fields tell you when each individual record was last
  verified against its source — a dataset can be freshly generated while
  individual rows are months old.</p>
</section>

<section>
  <h2>API access</h2>
  <p>There is no API yet — the JSON downloads are the interface. If you are
  building something that needs programmatic access or real-time updates,
  <a href="about.html">get in touch</a> and we will figure it out.</p>
</section>
"""
    return page(
        "Open data — download, cite, build on it — AI GridWatch",
        f"Free, licensed datasets on U.S. data center moratoriums, projects, "
        f"facilities, and state profiles — JSON, CSV, documented schemas, "
        f"CC BY 4.0.",
        body, f"{SITE_URL}/open-data",
        jsonld=[
            _breadcrumb(("Home", SITE_URL),
                        ("Open data", f"{SITE_URL}/open-data")),
            *jsonld_datasets,
        ])


def build_moratorium_changes_feed():
    """Publish the moratorium change log as RSS.

    The alerts feed covers deadlines that were already known in advance;
    this covers the opposite case — a row that moved since the last build
    at all (new, expired, extended, rescinded). A reporter tracking one
    state subscribes to this instead of re-diffing the CSV by hand.
    """
    import datetime as _dt
    from email.utils import format_datetime

    log = sorted(_MORA_CHANGES_LOG, key=lambda c: c["date"], reverse=True)
    _KIND_LABEL = {"added": "New", "status_changed": "Status changed",
                   "extended": "Extended", "shortened": "Shortened"}
    items = "\n".join(f"""  <item>
    <title>{esc(_KIND_LABEL.get(c['kind'], c['kind']))}: {esc(c['locality'])}</title>
    <link>{SITE_URL}/moratoriums#{esc(c['id'])}</link>
    <guid isPermaLink="false">{esc(c['id'])}-{esc(c['date'])}-{esc(c['kind'])}</guid>
    <pubDate>{format_datetime(_dt.datetime.combine(_dt.date.fromisoformat(c["date"]), _dt.time(0, 0), tzinfo=_dt.timezone.utc))}</pubDate>
    <description>{esc(c['detail'])}</description>
  </item>""" for c in log[:100])
    now = _dt.datetime.combine(_dt.date.today(), _dt.time(0, 0),
                               tzinfo=_dt.timezone.utc)
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>AI GridWatch — moratorium tracker changes</title>
  <link>{SITE_URL}/moratoriums</link>
  <description>Every row that changed since the last build: newly tracked
  actions, status changes, and extended or shortened terms. Re-verifications
  with no substantive change are not logged here.</description>
  <language>en-us</language>
  <lastBuildDate>{format_datetime(now)}</lastBuildDate>
{items}
</channel></rss>
"""
    (WEB / "changes.xml").write_text(feed, encoding="utf-8")
    return len(log)


def build_changes_page():
    """The change log as a page with a stable URL, grouped by ISO week.

    changes.xml already carries this for feed readers; this is the version a
    reporter or a council clerk can link to, and the one a search engine can
    index for "new data center moratoriums this week". Every entry links to
    the row on the tracker and, where the locality has one, its own page.
    """
    import datetime as _dt
    log = sorted(_MORA_CHANGES_LOG, key=lambda c: c["date"], reverse=True)
    _KIND = {"added": "New", "status_changed": "Status changed",
             "extended": "Extended", "shortened": "Shortened"}
    _slugs = {_loc_slug(r.locality, r.state) for r in MORATORIUMS_DF.itertuples()}
    weeks = {}
    for c in log:
        d = _dt.date.fromisoformat(c["date"])
        monday = d - _dt.timedelta(days=d.weekday())
        weeks.setdefault(monday, []).append(c)
    sections = []
    for monday, items in weeks.items():
        sunday = monday + _dt.timedelta(days=6)
        lis = "\n".join(
            f'<li><strong>{esc(c["date"])}</strong> · '
            f'<a href="moratoriums.html#{esc(c["id"])}">{esc(c["locality"])}</a>'
            + (f' (<a href="communities/{esc(c["id"])}.html">briefing</a>)'
               if c["id"] in _slugs else "")
            + f' — <span class="badge">{esc(_KIND.get(c["kind"], c["kind"]))}</span> '
            f'<span class="muted">{esc(c["detail"])}</span></li>'
            for c in items)
        n_new = sum(1 for c in items if c["kind"] == "added")
        sections.append(
            f'<section id="w-{monday.isoformat()}">'
            f'<h2>Week of {monday.strftime("%B %-d, %Y")}</h2>'
            f'<p class="muted">{len(items)} change{"s" if len(items) != 1 else ""}'
            f'{f", {n_new} newly tracked" if n_new else ""} · '
            f'{monday.isoformat()} to {sunday.isoformat()}</p>'
            f'<ul>{lis}</ul></section>')
    body = f"""
<header>
  <div class="kicker">Change log</div>
  <h1>Data center moratorium changes, week by week</h1>
  <p class="lede">Every row of the <a href="moratoriums.html">moratorium
  tracker</a> that moved: newly tracked actions, status changes, and terms
  that were extended or cut short. {len(log)} logged changes since the log
  began. Re-verifications with no substantive change are not listed.</p>
  <p class="muted"><a href="changes.xml">Subscribe by RSS</a> ·
  <a href="alerts.xml">Expiring pauses</a> ·
  <a href="data/moratoriums.csv">Download the full tracker</a></p>
</header>
{"".join(sections) if sections else '<section><p class="muted">No changes logged yet.</p></section>'}
<section>
  <p class="muted">Changes are detected by diffing each daily build against
  the previous snapshot of the registry. A row appears here the day it is
  added or the day its status or documented end date changes. See
  <a href="moratoriums-methodology.html">how we count</a>.</p>
</section>
"""
    return page(
        "Data center moratorium changes this week — AI GridWatch",
        f"Week-by-week log of every change to the U.S. data center moratorium "
        f"tracker: {len(log)} newly tracked actions, status changes, and "
        f"extended or expired terms, each linked to its source.",
        body, f"{SITE_URL}/changes",
        og_image=_og_image("moratoriums"), modified=BUILD_DATE,
        og_extra='<link rel="alternate" type="application/rss+xml" '
                 f'title="AI GridWatch — tracker changes" href="{SITE_URL}/changes.xml">',
        jsonld=_breadcrumb(("Home", SITE_URL),
                           ("Moratoriums", f"{SITE_URL}/moratoriums"),
                           ("Changes", f"{SITE_URL}/changes")))


def build_alerts_outputs():
    """Publish the expiry alerts as JSON and RSS.

    RSS because it needs no account, no email address and no infrastructure
    this project doesn't have: a resident, a reporter or a clerk subscribes
    and gets told when a pause near them is about to lapse. Email alerts need
    a subscriber list, which is PII, which lives outside git — so this is the
    half that can ship today rather than the half that waits on a webhook.
    """
    import datetime as _dt
    from email.utils import format_datetime

    alerts = build_alerts()
    (WEB / "data").mkdir(parents=True, exist_ok=True)
    (WEB / "data" / "alerts.json").write_text(
        json.dumps({
            "generated": _dt.date.today().isoformat(),
            "lookahead_days": ALERT_LOOKAHEAD,
            "license": DATA_LICENSE,
            "license_url": DATA_LICENSE_URL,
            "attribution": f"AI GridWatch ({SITE_URL})",
            "count": len(alerts),
            "alerts": alerts,
        }, indent=2) + "\n", encoding="utf-8")

    # Both timestamps are derived, never `now()`. Two reasons, and the second
    # is the one that bites: an unchanged alert re-dated every build resurfaces
    # as new in a reader, and — worse — the file's bytes change on every build,
    # so CI would commit alerts.xml on every single run. That is exactly the
    # "web/ churning when data didn't change" failure build-site.yml warns
    # about. Per item: the day the alert entered the lookahead window, which is
    # a fixed function of its expiry. Feed-level: midnight today, so the file
    # is byte-identical across same-day rebuilds.
    def _entered(a):
        end = _dt.date.fromisoformat(a["expires"])
        return _dt.datetime.combine(
            end - _dt.timedelta(days=ALERT_LOOKAHEAD),
            _dt.time(0, 0), tzinfo=_dt.timezone.utc)

    now = _dt.datetime.combine(_dt.date.today(), _dt.time(0, 0),
                               tzinfo=_dt.timezone.utc)
    items = "\n".join(f"""  <item>
    <title>{esc(a['title'])}</title>
    <link>{SITE_URL}/moratoriums#data</link>
    <guid isPermaLink="false">{esc(a['id'])}</guid>
    <pubDate>{format_datetime(_entered(a))}</pubDate>
    <description>{esc(a['body'])}</description>
  </item>""" for a in alerts)
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>AI GridWatch — moratorium deadline alerts</title>
  <link>{SITE_URL}/moratoriums</link>
  <description>Data center moratoriums lapsing in the next {ALERT_LOOKAHEAD}
  days, and those that recently lapsed. Derived from documented end dates —
  moratoriums are often extended, so treat a date as the earliest a pause
  could end, not proof that it did.</description>
  <language>en-us</language>
  <lastBuildDate>{format_datetime(now)}</lastBuildDate>
{items}
</channel></rss>
"""
    (WEB / "alerts.xml").write_text(feed, encoding="utf-8")
    return len(alerts)


def build_moratorium_embed():
    """Standalone iframe-able tracker for other people's sites.

    Rendered server-side rather than fetching the JSON: an embed that depends
    on a cross-origin fetch fails silently on somebody else's page, and the
    whole point is that it keeps working somewhere we cannot see. Self-
    contained, noindex (the canonical page should rank, not this), and it
    carries attribution back — that is the deal the licence asks for.
    """
    rows = "\n".join(
        f'<tr data-state="{esc(str(m.state))}">'
        f"<td>{esc(str(m.locality))}</td><td>{esc(str(m.state))}</td>"
        f'<td><span class="s s-{esc(str(m.effective_status).lower())}">'
        f"{esc(str(m.effective_status))}</span></td>"
        f"<td>{cell(m.when)}</td>"
        f"<td>{'<a href=' + chr(34) + esc(str(m.source)) + chr(34) + ' target=_blank rel=noopener>source</a>' if has_value(m.source) else '<span class=u>unverified</span>'}</td>"
        f"</tr>"
        for m in MORATORIUMS_DF.itertuples())
    states = "".join(
        f'<option value="{esc(s)}">{esc(s)}</option>'
        for s in sorted(MORATORIUMS_DF["state"].unique()))
    in_force = len(MORATORIUMS_DF[MORATORIUMS_DF["effective_status"] == "Enacted"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Data center moratorium tracker — AI GridWatch</title>
<style>
 :root {{ color-scheme: light dark; }}
 body {{ margin:0; font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
        background:#0b1220; color:#e6edf7; }}
 .wrap {{ padding:14px; }}
 h1 {{ font-size:15px; margin:0 0 2px; }}
 .sub {{ color:#93a1b5; font-size:12px; margin:0 0 10px; }}
 select {{ background:#121c30; color:#e6edf7; border:1px solid #22304a;
           border-radius:6px; padding:5px 8px; font-size:13px; margin-bottom:10px; }}
 .scroll {{ max-height:420px; overflow:auto; border:1px solid #22304a; border-radius:8px; }}
 table {{ border-collapse:collapse; width:100%; }}
 th,td {{ text-align:left; padding:7px 9px; border-bottom:1px solid #1b2740; font-size:13px; }}
 th {{ position:sticky; top:0; background:#121c30; font-size:11px;
       text-transform:uppercase; letter-spacing:.05em; color:#93a1b5; }}
 a {{ color:#2dd4bf; }}
 .u {{ color:#fca5a5; font-size:12px; }}
 .s {{ font-size:11px; font-weight:700; padding:1px 7px; border-radius:5px; }}
 .s-enacted {{ background:#065f46; color:#6ee7b7; }}
 .s-proposed {{ background:#713f12; color:#fde68a; }}
 .s-rejected {{ background:#7f1d1d; color:#fca5a5; }}
 .s-vetoed,.s-rescinded {{ background:#4c1d95; color:#c4b5fd; }}
 .s-expired {{ background:#374151; color:#d1d5db; }}
 footer {{ margin-top:9px; font-size:11px; color:#93a1b5; }}
</style></head><body><div class="wrap">
<h1>Data center moratoriums &amp; pushback</h1>
<p class="sub">{len(MORATORIUMS_DF)} tracked actions · {in_force} in force today ·
status shown is what applies now, so a lapsed term reads Expired.</p>
<select id="f" aria-label="Filter by state">
  <option value="">All states</option>{states}</select>
<div class="scroll"><table>
<tr><th>Locality</th><th>State</th><th>Status</th><th>When</th><th>Source</th></tr>
{rows}</table></div>
<footer>Data: <a href="{SITE_URL}/moratoriums" target="_blank" rel="noopener">AI
GridWatch</a> · <a href="{DATA_LICENSE_URL}" target="_blank" rel="license noopener">{DATA_LICENSE}</a>
· <a href="{SITE_URL}/data/moratoriums.json" target="_blank" rel="noopener">JSON</a></footer>
</div>
<!-- Pageviews only: each iframe load on a host site registers as a view of
     /embed/moratoriums, which is the embed-adoption metric. No click events
     here — clicks inside someone else's page are their visitors, not ours. -->
<script data-goatcounter="{GC_URL}" async src="//gc.zgo.at/count.js"></script>
<script>
document.getElementById('f').addEventListener('change', function (e) {{
  var v = e.target.value;
  document.querySelectorAll('tr[data-state]').forEach(function (r) {{
    r.style.display = (!v || r.dataset.state === v) ? '' : 'none';
  }});
}});
</script></body></html>"""


def main():
    global _NEWS_ITEMS, _VIDEO_ITEMS
    print("  [news] loading headlines + videos…")
    _NEWS_ITEMS, news_themes, top_stories, news_fetched_at = _load_news()
    _live_videos, _ = _load_youtube()
    _enrich_video_geo(_live_videos)   # locality + state tags for grouping/filter
    # Accumulate across builds so the video pool reaches ~6 weeks rather than
    # the thin live slice Google News RSS returns in one call.
    import datetime as _vdt
    _VIDEO_ITEMS = _persist_video_candidates(
        _live_videos, _vdt.date.today().isoformat())
    _STORY_ARCHIVE = _persist_story_candidates(_NEWS_ITEMS)

    # Computed once, shared by the story tracker page and every per-locality
    # community page below, so a town with archived news gets a "Recent
    # news" section on its moratorium page (if it has one) or its own
    # news-only page (if it doesn't) — see build_community/
    # build_locality_news_page and _story_news_section_html. MORATORIUMS_DF
    # localities carry parentheticals the gazetteer strips for matching
    # ("Monroe Township (Gloucester Co.)" -> "Monroe Township"), so every
    # comparison here goes through story_tracker.clean_locality() — comparing
    # the raw string once produced a second, wrong page for the same town.
    _story_groups = story_tracker.group_stories(_STORY_ARCHIVE, min_for_summary=4)
    _groups_by_locality = {(g["locality"], g["state"]): g
                           for g in _story_groups if g["locality"]}
    _mora_localities = {(story_tracker.clean_locality(str(_m.locality)), str(_m.state))
                        for _m in MORATORIUMS_DF.itertuples()}
    _news_only = [(loc, st, g) for (loc, st), g in _groups_by_locality.items()
                 if (loc, st) not in _mora_localities and g["count"] >= 4]
    _locality_slugs = {(story_tracker.clean_locality(str(_m.locality)), str(_m.state)):
                       _loc_slug(_m.locality, _m.state)
                       for _m in MORATORIUMS_DF.itertuples()}
    _locality_slugs.update({(loc, st): _loc_slug(loc, st) for loc, st, _ in _news_only})

    shutil.rmtree(WEB, ignore_errors=True)
    (WEB / "states").mkdir(parents=True)
    (WEB / "blog").mkdir(parents=True)
    (WEB / "news").mkdir(parents=True)
    (WEB / "companies").mkdir(parents=True)
    (WEB / "assets").mkdir()

    shutil.copy(ROOT / "assets" / "logo.svg", WEB / "assets" / "logo.svg")
    # Raster logo for Organization schema — Google won't take an SVG there.
    shutil.copy(ROOT / "assets" / "logo.png", WEB / "assets" / "logo.png")
    (WEB / CSS_FILE).write_text(CSS, encoding="utf-8")
    # Default og:image for every page — social platforms won't render an SVG
    # card, so the per-post inline art can't serve double duty here.
    shutil.copy(ROOT / "assets" / "hero.png", WEB / "assets" / "hero.png")
    # Pre-drawn OG cards (static, committed — see scripts/make_og_images.py).
    if (ROOT / "assets" / "og").is_dir():
        shutil.copytree(ROOT / "assets" / "og", WEB / "assets" / "og")
    (WEB / "assets" / "gridwatch_health_risks.pdf").write_bytes(
        build_health_pdf(HEALTH_RISKS, SOURCES))

    (WEB / "health-risks.html").write_text(build_health(), encoding="utf-8")
    # Write the datasets BEFORE the pages that link them, so the download
    # cards can stat the files and show real sizes.
    _n_data = build_moratorium_data()
    _n_projects = build_projects_data()
    _n_facilities = build_facilities_data()
    _n_states_data = build_states_data()
    _n_story = build_story_data(_STORY_ARCHIVE)
    (WEB / "moratoriums.html").write_text(build_moratoriums(), encoding="utf-8")
    (WEB / "map.html").write_text(build_map(), encoding="utf-8")
    (WEB / "story-tracker.html").write_text(
        build_story_tracker(_STORY_ARCHIVE, _VIDEO_ITEMS, groups=_story_groups,
                           locality_slugs=_locality_slugs), encoding="utf-8")
    print(f"  [data] {_n_story} archived headlines -> story-tracker.html + story_tracker.json")
    (WEB / "complaints.html").write_text(
        build_complaints(_STORY_ARCHIVE), encoding="utf-8")
    _n_alerts = build_alerts_outputs()
    print(f"  [data] {_n_alerts} deadline alerts -> alerts.json + alerts.xml")
    _n_changes = build_moratorium_changes_feed()
    (WEB / "changes.html").write_text(build_changes_page(), encoding="utf-8")
    # The home page's "what changed" block reads _MORA_CHANGES_LOG, which
    # build_moratoriums() populates — so the front door renders last.
    (WEB / "index.html").write_text(
        build_index(top_stories=top_stories,
                    news_only_communities=[(l, s) for l, s, _ in _news_only]),
        encoding="utf-8")
    print(f"  [data] {_n_changes} logged moratorium changes -> changes.xml")
    (WEB / "moratoriums-methodology.html").write_text(
        build_moratorium_methodology(), encoding="utf-8")
    (WEB / "moratoriums-list.html").write_text(
        build_moratorium_list(), encoding="utf-8")
    (WEB / "embed").mkdir(parents=True, exist_ok=True)
    (WEB / "embed" / "moratoriums.html").write_text(
        build_moratorium_embed(), encoding="utf-8")
    print(f"  [data] published {_n_data} moratoriums as JSON + CSV + embed")
    (WEB / "projects.html").write_text(build_projects(), encoding="utf-8")
    (WEB / "projects").mkdir(parents=True, exist_ok=True)
    _project_paths = []
    for _p in PROJECTS:
        _pid = str(_p["id"])
        _pg = _groups_by_locality.get(
            (story_tracker.clean_locality(str(_p.get("locality", ""))),
             str(_p.get("state", ""))))
        (WEB / "projects" / f"{_pid}.html").write_text(
            build_project_page(_p, news_group=_pg), encoding="utf-8")
        _project_paths.append(f"projects/{_pid}")
    print(f"  [pages] {len(_project_paths)} project pages -> projects/")
    print(f"  [data] published {_n_projects} projects as JSON + CSV")
    print(f"  [data] published {_n_facilities} facilities + {_n_states_data} states as JSON + CSV")
    (WEB / "open-data.html").write_text(build_open_data(), encoding="utf-8")
    _n_feeds = build_state_feeds(_STORY_ARCHIVE)
    print(f"  [feeds] {_n_feeds} per-state RSS feeds -> feeds/")
    (WEB / "impact.html").write_text(build_impact_calculator(), encoding="utf-8")
    (WEB / "start-here.html").write_text(build_start_here(), encoding="utf-8")
    (WEB / "bills.html").write_text(build_bills(), encoding="utf-8")
    (WEB / "outlook.html").write_text(build_outlook(), encoding="utf-8")
    (WEB / "learn.html").write_text(build_learn(), encoding="utf-8")
    (WEB / "puc.html").write_text(build_puc(), encoding="utf-8")
    (WEB / "executives.html").write_text(build_executives(), encoding="utf-8")
    (WEB / "about.html").write_text(build_about(), encoding="utf-8")
    (WEB / "search.html").write_text(build_search(), encoding="utf-8")
    (WEB / "dividend.html").write_text(build_data_dividend(), encoding="utf-8")
    (WEB / "data-centers.html").write_text(build_data_centers(), encoding="utf-8")
    (WEB / "environment.html").write_text(build_environment(), encoding="utf-8")
    # Token/footprint methodology (build_methodology) is intentionally NOT
    # published — GridWatch is a community-advocacy site, not an LLM-footprint
    # calculator. The function is kept for easy restore; see also the removed
    # footer link and sitemap entry.
    (WEB / "studies.html").write_text(build_studies(), encoding="utf-8")
    (WEB / "cba-clauses.html").write_text(build_cba_clauses(), encoding="utf-8")
    (WEB / "clean-energy-laws.html").write_text(build_clean_energy_laws(), encoding="utf-8")
    (WEB / "officials.html").write_text(build_officials(), encoding="utf-8")
    (WEB / "scorecard.html").write_text(build_official_scorecard(), encoding="utf-8")
    _n_records = publish_candidate_records()
    print(f"  [data] published {_n_records} candidate/official records as JSON + CSV + RSS")
    # A result on the wrong race, or a winner with no source, is the same
    # failure as a record on the wrong candidate - stop rather than publish it.
    import src.senate_races as _sr_mod, src.house_races as _hr_mod, src.race_common as _rc_mod
    _res_problems = _rc_mod.validate_results(_sr_mod.SENATE_RACES_2026,
                                             _hr_mod.HOUSE_RACES_2026)
    if _res_problems:
        raise SystemExit("election results invalid:\n  " + "\n  ".join(_res_problems[:20]))
    import src.senate_winners as _sw_mod
    _sw_problems = _sw_mod.validate()
    if _sw_problems:
        raise SystemExit("senate winner records invalid:\n  " + "\n  ".join(_sw_problems[:20]))
    (WEB / "senate-winners.html").write_text(build_senate_winners(), encoding="utf-8")
    (WEB / "senators.html").write_text(build_senators(), encoding="utf-8")
    (WEB / "house-races.html").write_text(build_house_races(), encoding="utf-8")
    if _LEGISLATION_READY:
        (WEB / "legislation.html").write_text(build_legislation(), encoding="utf-8")
    (WEB / "community-value.html").write_text(build_community_value(), encoding="utf-8")
    (WEB / "case-studies.html").write_text(build_case_studies(), encoding="utf-8")
    (WEB / "hearing-questions.html").write_text(
        build_hearing_questions(), encoding="utf-8")
    (WEB / "opposition.html").write_text(build_opposition(), encoding="utf-8")
    (WEB / "glossary.html").write_text(build_glossary(), encoding="utf-8")
    (WEB / "tax-breaks.html").write_text(build_tax_breaks(), encoding="utf-8")
    (WEB / "siting.html").write_text(build_siting(), encoding="utf-8")
    (WEB / "states" / "index.html").write_text(
        build_states_index(), encoding="utf-8")

    # _story_groups/_groups_by_locality/_mora_localities/_news_only were
    # already computed above, before the story tracker page was written.
    (WEB / "communities").mkdir(parents=True, exist_ok=True)
    (WEB / "communities" / "index.html").write_text(
        build_communities_index(_news_only), encoding="utf-8")
    _community_paths = []
    for _m in MORATORIUMS_DF.itertuples():
        _cslug = _loc_slug(_m.locality, _m.state)
        _news_group = _groups_by_locality.get(
            (story_tracker.clean_locality(str(_m.locality)), str(_m.state)))
        (WEB / "communities" / f"{_cslug}.html").write_text(
            build_community(_m, news_group=_news_group), encoding="utf-8")
        _community_paths.append(f"communities/{_cslug}")
    for _loc, _st, _g in _news_only:
        _cslug = _loc_slug(_loc, _st)
        (WEB / "communities" / f"{_cslug}.html").write_text(
            build_locality_news_page(_loc, _st, _g), encoding="utf-8")
        _community_paths.append(f"communities/{_cslug}")
    print(f"  [pages] {len(_community_paths)} community briefings "
          f"({len(_news_only)} news-only) -> communities/")

    posts = _sorted_posts()
    (WEB / "blog" / "index.html").write_text(
        build_blog_index(), encoding="utf-8")
    (WEB / "blog" / "feed.xml").write_text(build_rss(), encoding="utf-8")

    (WEB / "news" / "index.html").write_text(
        build_news_page(_NEWS_ITEMS, news_fetched_at,
                        videos=_VIDEO_ITEMS,
                        themes=news_themes,
                        top_stories=top_stories),
        encoding="utf-8")
    (WEB / "news" / "feed.xml").write_text(
        build_news_rss(_NEWS_ITEMS, news_fetched_at), encoding="utf-8")
    (WEB / "videos.html").write_text(
        build_videos_page(_VIDEO_ITEMS, news_fetched_at), encoding="utf-8")

    for i, story in enumerate(posts):
        prev_post = posts[i - 1] if i > 0 else None
        next_post = posts[i + 1] if i < len(posts) - 1 else None
        (WEB / "blog" / f"{story['id']}.html").write_text(
            build_blog_post(story, prev_post, next_post), encoding="utf-8")

    (WEB / "companies" / "index.html").write_text(
        build_scorecards_index(), encoding="utf-8")
    for h in _HYPERSCALERS:
        (WEB / "companies" / f"{h['slug']}.html").write_text(
            build_scorecard(h), encoding="utf-8")
    for h in _OPERATORS:
        (WEB / "companies" / f"{h['slug']}.html").write_text(
            build_operator_scorecard(h), encoding="utf-8")
    for ld in _LIMITED_DISCLOSURE:
        (WEB / "companies" / f"{ld['slug']}.html").write_text(
            build_limited_scorecard(ld), encoding="utf-8")

    paths = ["", "start-here", "health-risks", "moratoriums",
             "moratoriums-methodology", "moratoriums-list", "story-tracker",
             "projects", "impact", "bills", "outlook",
             "learn", "puc", "executives", "about", "search", "dividend",
             "data-centers", "environment", "studies", "complaints",
             "cba-clauses", "clean-energy-laws", "officials", "case-studies",
             "community-value", "open-data", "senate-winners", "senators", "house-races",
             "hearing-questions", "opposition", "glossary", "tax-breaks", "siting",
             "companies/", "states/", "blog/", "news/", "videos", "map",
             "changes",
             "communities/"]
    paths.extend(_community_paths)
    paths.extend(_project_paths)
    paths.extend(f"companies/{h['slug']}" for h in _HYPERSCALERS)
    paths.extend(f"companies/{h['slug']}" for h in _OPERATORS)
    paths.extend(f"companies/{ld['slug']}" for ld in _LIMITED_DISCLOSURE)
    paths.extend(f"blog/{s['id']}" for s in posts)
    for state in sorted(STATE_GRID_PROFILES):
        slug = slugify(state)
        (WEB / "states" / f"{slug}.html").write_text(
            build_state(state, news_only=_news_only), encoding="utf-8")
        paths.append(f"states/{slug}")

    # lastmod: content-hash tracking so lastmod only updates when a page
    # actually changes, rather than claiming every page changed on every build.
    # Blog posts keep their real publish date regardless of content hash.
    import datetime as _smdt
    _build_date = _smdt.datetime.now(_smdt.timezone.utc).date().isoformat()
    _hash_file = ROOT / "data" / "sitemap_hashes.json"
    _prev_hashes = {}
    if _hash_file.exists():
        try:
            _prev_hashes = json.loads(_hash_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    _new_hashes = {}
    _SITEMAP_MAIN_RE = re.compile(rb'<main id="main">(.*)</main>', re.S)
    _SITEMAP_HEAD_RE = re.compile(
        rb'<title>[^<]*</title>|<meta name="description" content="[^"]*">')
    _post_lastmod = {f"blog/{s['id']}": s["date"].isoformat() for s in posts}
    _sitemap_entries = []
    for p in paths:
        if p in _post_lastmod:
            _sitemap_entries.append((p, _post_lastmod[p]))
            continue
        html_path = WEB / (p.rstrip("/") + ".html" if not p.endswith("/") else p + "index.html")
        if html_path.exists():
            # Data pages print "As of <today>" and dateModified=<today> on
            # every build. Those strings are stripped before hashing, so a
            # page whose only change is the date it was regenerated keeps its
            # old lastmod — otherwise ~500 URLs would claim a change daily
            # and the IndexNow ping would submit the whole site every morning.
            #
            # Only the page's own content is hashed: its <title>, its meta
            # description and everything inside <main>. The shared header,
            # nav, footer and stylesheet link are left out, because a nav
            # edit is not a change to 1,400 pages. Adding one menu item on
            # 2026-11-28 marked 1,344 of 1,345 URLs as modified that day,
            # and a sitemap that says everything is new is one Google stops
            # believing. A page with no <main> (the embed) hashes whole.
            raw = html_path.read_bytes()
            _undated = lambda b: (b.replace(BUILD_DATE.encode(), b"")
                                   .replace(BUILD_DATE_LONG.encode(), b""))
            _legacy_hash = hashlib.sha256(_undated(raw)).hexdigest()[:16]
            _m = _SITEMAP_MAIN_RE.search(raw)
            if _m:
                _own = b"\n".join(
                    [x.group(0) for x in _SITEMAP_HEAD_RE.finditer(raw)]
                    + [_m.group(1)])
                _content_hash = hashlib.sha256(_undated(_own)).hexdigest()[:16]
            else:
                _content_hash = _legacy_hash
        else:
            raw = b""
            _content_hash = _legacy_hash = ""
        _new_hashes[p] = _content_hash
        prev = _prev_hashes.get(p)
        # Records written before the hash was narrowed (no "v") hold a
        # whole-file hash. Compare those the old way once, so the switch
        # itself does not stamp today's date on every page.
        _same = (isinstance(prev, dict) and (
            prev.get("hash") == _content_hash if prev.get("v") == 2
            else prev.get("hash") == _legacy_hash))
        if _same:
            lastmod = prev["lastmod"]
            # Keep the machine-readable modified date consistent with the
            # sitemap: the page says "as of today" (true — the counts were
            # checked today) but was last *changed* on lastmod.
            if raw and lastmod != _build_date and BUILD_DATE.encode() in raw:
                fixed = (raw.replace(
                    f'article:modified_time" content="{BUILD_DATE}"'.encode(),
                    f'article:modified_time" content="{lastmod}"'.encode())
                    .replace(f'"dateModified": "{BUILD_DATE}"'.encode(),
                             f'"dateModified": "{lastmod}"'.encode()))
                if fixed != raw:
                    html_path.write_bytes(fixed)
            _sitemap_entries.append((p, lastmod))
        else:
            _sitemap_entries.append((p, _build_date))
    _hash_data = {
        p: {"hash": _new_hashes[p], "lastmod": lm, "v": 2}
        for p, lm in _sitemap_entries if p in _new_hashes
    }
    _hash_file.write_text(
        json.dumps(_hash_data, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    (WEB / "sitemap.xml").write_text(
        build_sitemap(_sitemap_entries), encoding="utf-8")
    (WEB / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    (WEB / "robots.txt").write_text(
        "# All crawlers welcome\n"
        "User-agent: *\nAllow: /\n\n"
        # AI search and citation crawlers, named so a host-level or
        # template default that blocks "AI bots" can't silently drop them.
        # Tokens checked against each operator's docs on 2026-12-12:
        # OpenAI (developers.openai.com/api/docs/bots), Anthropic
        # (support.claude.com article 8896518), Perplexity
        # (docs.perplexity.ai perplexity-crawlers). The *-User agents fetch
        # on a person's request and may not consult robots.txt at all; they
        # are listed so the intent is explicit.
        "# AI engine crawlers — explicitly welcomed\n"
        "# OpenAI: ChatGPT search index, user-requested fetches, training\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ChatGPT-User\nAllow: /\n\n"
        "User-agent: GPTBot\nAllow: /\n\n"
        "# Perplexity: search index, user-requested fetches\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: Perplexity-User\nAllow: /\n\n"
        "# Anthropic: Claude search index, user-requested fetches, training\n"
        "User-agent: Claude-SearchBot\nAllow: /\n\n"
        "User-agent: Claude-User\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: anthropic-ai\nAllow: /\n\n"
        "# Google: Gemini and AI grounding\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        "User-agent: GoogleOther\nAllow: /\n\n"
        "# Other AI and answer engines\n"
        "User-agent: Applebot-Extended\nAllow: /\n\n"
        "User-agent: Bytespider\nAllow: /\n\n"
        "User-agent: CCBot\nAllow: /\n\n"
        "User-agent: cohere-ai\nAllow: /\n\n"
        "User-agent: Diffbot\nAllow: /\n\n"
        "User-agent: ImagesiftBot\nAllow: /\n\n"
        "User-agent: Omgilibot\nAllow: /\n\n"
        "User-agent: YouBot\nAllow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8")
    (WEB / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")
    (WEB / "llms-full.txt").write_text(build_llms_full_txt(), encoding="utf-8")
    (WEB / "404.html").write_text(build_404(), encoding="utf-8")
    _blog_redirects = [
        {"source": f"/{s['id']}", "destination": f"/blog/{s['id']}",
         "permanent": True}
        for s in _sorted_posts()
    ]
    # Root-level shortcuts for the 51 state pages, so /indiana → /states/indiana.
    _state_redirects = [
        {"source": f"/{slugify(row['state'])}",
         "destination": f"/states/{slugify(row['state'])}",
         "permanent": False}
        for _, row in STATE_PUCS_DF.iterrows()
    ]
    # Root-level shortcuts for company scorecards, so /cyrusone → /companies/cyrusone.
    _company_redirects = [
        {"source": f"/{h['slug']}", "destination": f"/companies/{h['slug']}",
         "permanent": False}
        for h in _HYPERSCALERS + _OPERATORS + _LIMITED_DISCLOSURE
    ]
    _community_redirects = [
        {"source": f"/communities/{old}",
         "destination": f"/communities/{_loc_slug(loc, st)}",
         "permanent": True}
        for old, (loc, st) in _COMMUNITY_SLUG_ALIASES.items()
    ]
    # Retired paths: every URL this site has ever published and since
    # dropped, redirected somewhere useful instead of 404ing. Search Console
    # showed 467 "Not found" URLs on 2026-09-02 — almost all news-only
    # community pages that vanished when their story group thinned out, and
    # which Google had already indexed. The file is seeded from git history
    # (every web/**/*.html ever deleted) and then maintained here: any path
    # in the previous build's sitemap that is missing from this one is
    # retired automatically (community page -> its state page, anything
    # else -> home), and a retired path that comes back is un-retired so
    # the redirect never shadows a live page.
    _retired_file = ROOT / "data" / "retired_paths.json"
    try:
        _retired = json.loads(_retired_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        _retired = {}
    _live = {"/" + p.rstrip("/") if p else "/" for p in paths}
    _abbr_state = {a.lower(): slugify(n) for a, n in
                   zip(STATE_PUCS_DF["abbrev"], STATE_PUCS_DF["state"])}
    for prev in _prev_hashes:
        url = "/" + prev.rstrip("/") if prev else "/"
        if url in _live or url in _retired:
            continue
        dest = "/"
        if url.startswith("/communities/"):
            st = url.rsplit("-", 1)[-1]
            dest = f"/states/{_abbr_state[st]}" if st in _abbr_state else "/communities"
        _retired[url] = dest
        print(f"  [retired] {url} -> {dest}")
    for url in [u for u in _retired if u in _live]:
        print(f"  [retired] {url} is live again; redirect dropped")
        del _retired[url]
    for url, dest in _retired.items():
        if dest not in _live:
            raise SystemExit(f"retired path {url} redirects to {dest}, "
                             f"which is not a live page")
    _retired_file.write_text(
        json.dumps(_retired, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    _retired_redirects = []
    for url, dest in sorted(_retired.items()):
        _retired_redirects.append(
            {"source": url, "destination": dest, "permanent": True})
        _retired_redirects.append(
            {"source": url + ".html", "destination": dest, "permanent": True})
    # Root-level community slugs: Google indexed /<slug>-<st> URLs before
    # the /communities/ prefix existed.  Two regex redirects catch them all
    # (the -XX suffix is unique to community slugs — no blog/state/company
    # slug ends that way, and specific redirects listed earlier win anyway).
    _root_community_redirects = [
        {"source": "/:s([a-z0-9]+-[a-z0-9-]+-[a-z]{2}).html",
         "destination": "/communities/:s", "permanent": True},
        {"source": "/:s([a-z0-9]+-[a-z0-9-]+-[a-z]{2})",
         "destination": "/communities/:s", "permanent": True},
        {"source": "/:s([a-z0-9]+-[a-z]{2}).html",
         "destination": "/communities/:s", "permanent": True},
        {"source": "/:s([a-z0-9]+-[a-z]{2})",
         "destination": "/communities/:s", "permanent": True},
    ]
    (WEB / "vercel.json").write_text(
        '{ "cleanUrls": true, "trailingSlash": false }\n', encoding="utf-8")
    # The load-bearing config Vercel actually reads lives at the repo root.
    # Keep outputDirectory/cleanUrls/trailingSlash intact; refresh redirects.
    (ROOT / "vercel.json").write_text(
        json.dumps({
            "outputDirectory": "web",
            "cleanUrls": True,
            "trailingSlash": False,
            "redirects": (_blog_redirects + _state_redirects
                          + _company_redirects + _community_redirects
                          + _retired_redirects
                          + _root_community_redirects),
            # Static assets and open-data files change rarely and are
            # re-fetched on every page view without this; HTML stays
            # must-revalidate so a daily rebuild is seen immediately.
            "headers": [
                {"source": "/assets/(.*)",
                 "headers": [{"key": "Cache-Control",
                              "value": "public, max-age=86400, "
                                       "stale-while-revalidate=604800"}]},
                # Listed after the generic /assets rule: Vercel applies every
                # matching rule in order and the last one wins.
                {"source": "/assets/site.(.*).css",
                 "headers": [{"key": "Cache-Control",
                              "value": "public, max-age=31536000, immutable"}]},
                {"source": "/data/(.*)",
                 "headers": [{"key": "Cache-Control",
                              "value": "public, max-age=3600, "
                                       "stale-while-revalidate=86400"}]},
            ],
        }, indent=2) + "\n",
        encoding="utf-8")

    # rmtree(ignore_errors=True) can silently leave a locked file behind, and
    # Finder / a bad merge can drop a "states 3"-style duplicate directory in
    # after a build. Either way the stale pages get served and indexed, so
    # fail loudly rather than ship them.
    expected_dirs = {"assets", "blog", "communities", "companies", "data",
                     "embed", "feeds", "news", "projects", "states"}
    actual_dirs = {d.name for d in WEB.iterdir() if d.is_dir()}
    unexpected = actual_dirs - expected_dirs
    if unexpected:
        raise SystemExit(
            f"build guard: unexpected director{'y' if len(unexpected)==1 else 'ies'} "
            f"in web/ — {sorted(unexpected)}. Delete the duplicate(s) (likely a "
            f"Finder 'name 2' copy) or add to expected_dirs if intentional.")
    # Same failure, file flavor: "sitemap 3.xml"-style strays appear when two
    # builds race or Finder deduplicates a copy. They get served and indexed
    # as real pages, so fail just as loudly. (This fired for real on
    # 2026-08-07 — five " 3" files at web/ root.)
    stray_files = sorted(
        f.name for f in WEB.rglob("*")
        if f.is_file() and re.search(r" \d+\.[a-z]+$", f.name))
    if stray_files:
        raise SystemExit(
            f"build guard: duplicate-suffixed file(s) in web/ — {stray_files}. "
            f"Delete them; they are stale copies from a racing build or a "
            f"Finder duplication, not build output.")

    n = len(list(WEB.rglob("*.html")))
    # Blog posts are markdown, auto-published with no review gate, and their
    # links are relative to /blog/. A post that wrote [x](moratoriums) or
    # [x](communities/huron-county-mi) instead of ../moratoriums shipped 31
    # links to pages that do not exist, and Search Console failed a 404
    # validation on two of them (2026-12-04). Fail the build instead.
    _dead = []
    for _f in sorted((WEB / "blog").glob("*.html")):
        for _h in re.findall(r'href="([^"]+)"', _f.read_text(encoding="utf-8")):
            if re.match(r"(?:[a-z]+:|#|//|/)", _h):
                continue
            _t = _h.split("#")[0].split("?")[0]
            if not _t:
                continue
            _p = (_f.parent / _t).resolve()
            if not (_p.is_file() or _p.with_name(_p.name + ".html").is_file()
                    or (_p / "index.html").is_file()):
                _dead.append(f"{_f.name}: {_h}")
    if _dead:
        raise SystemExit(
            "blog posts link to pages that do not exist (site pages need a "
            "../ prefix from /blog/):\n  " + "\n  ".join(_dead[:40]))

    print(f"built web/ — {n} pages, sitemap, robots.txt, vercel.json")
    print(f"SITE_URL={SITE_URL}")


if __name__ == "__main__":
    main()
