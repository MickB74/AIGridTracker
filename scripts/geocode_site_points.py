#!/usr/bin/env python3
"""Turn sourced site addresses into exact Site View points in data/projects.json.

A project dossier's map shows "Approximate location" until the project has a
`sites` list: exact, sourced points that the map rings at ½, 1 and 2 miles and
that scripts/fetch_site_context.py measures school distances from. This script
fills that list from data/site_point_leads.json, where each lead names the
document that states the site's address (`source`) and how precise it is:

  coords          the source itself publishes coordinates -> used as given
  street_address  "6539 Burkhalter Road, Statesboro, GA" -> OpenStreetMap
                  Nominatim (only a match on the same house number counts),
                  then the US Census Bureau geocoder
  intersection    "Glade Street & Bethania-Rural Hall Road, Rural Hall, NC"
                  -> the node where both roads meet in OpenStreetMap road data

Every point must land within MAX_KM of the project's recorded locality point
(or, for a project without one, in the right state). A point that fails the
check, or an address no geocoder can place, is left out and listed in the
report: a wrong pin is worse than an honest "Approximate location", because
the page then draws school-distance rings around it.

It never edits or removes a site point that is already there; a lead whose
label is already on the project is skipped. Rerun scripts/fetch_site_context.py
afterwards so the new points get their nearby-schools table.

    python3 scripts/geocode_site_points.py             # geocode + write
    python3 scripts/geocode_site_points.py --dry-run   # report, write nothing
    python3 scripts/geocode_site_points.py --only ID   # one project

Stdlib only. Needs network access to nominatim.openstreetmap.org,
overpass-api.de and geocoding.geo.census.gov, so it runs in CI
(.github/workflows/site-points.yml), not in the build.
"""
import argparse
import json
import math
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "data" / "projects.json"
LEADS = ROOT / "data" / "site_point_leads.json"
REPORT = ROOT / "data" / "site_point_report.md"

UA = "AIGridWatch site-point geocoder (+https://aigridwatch.com)"
NOMINATIM = "https://nominatim.openstreetmap.org/search"
OVERPASS = ("https://overpass-api.de/api/interpreter",
            "https://overpass.private.coffee/api/interpreter",
            "https://maps.mail.ru/osm/tools/overpass/api/interpreter")
CENSUS = "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress"
MAX_KM = 40.0          # locality points are town or county centroids
ROAD_RADIUS_M = 15000  # search radius for the two named roads

STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
    "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
    "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana",
    "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan",
    "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina",
    "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah",
    "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}

OSM_CREDIT = "© OpenStreetMap contributors, ODbL"


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #

def km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


_last_call = {}


def _get(url, host_gap=1.1, data=None):
    """GET (or POST) with a polite per-host gap and one retry."""
    host = urllib.parse.urlparse(url).netloc
    wait = _last_call.get(host, 0) + host_gap - time.time()
    if wait > 0:
        time.sleep(wait)
    for attempt in (1, 2):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as resp:
                _last_call[host] = time.time()
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 - report and move on
            _last_call[host] = time.time()
            if attempt == 2:
                raise RuntimeError(f"{host}: {exc}") from exc
            time.sleep(5)


def _house_number(address):
    m = re.match(r"\s*(\d+[A-Za-z]?)\b", address)
    return m.group(1) if m else None


# --------------------------------------------------------------------------- #
# geocoders
# --------------------------------------------------------------------------- #

def _one_address(address):
    """'6030–6070 Technology Blvd' -> '6030 Technology Blvd' for the geocoders."""
    a = re.sub(r"^\s*(\d+)\s*[-–]\s*\d+\b", r"\1", address)
    a = re.sub(r"\bLp\b", "Loop", a)
    return re.sub(r",?\s*USA\s*$", "", a)


def nominatim_address(address):
    """A Nominatim hit on the same house number, or None."""
    address = _one_address(address)
    want = _house_number(address)
    if not want:
        return None
    q = urllib.parse.urlencode({"q": address, "format": "jsonv2", "limit": 5,
                                "addressdetails": 1, "countrycodes": "us"})
    for hit in _get(f"{NOMINATIM}?{q}") or []:
        got = (hit.get("address") or {}).get("house_number", "")
        if got.split(";")[0].strip().lower() == want.lower():
            state = (hit.get("address") or {}).get("ISO3166-2-lvl4", "")[-2:]
            return {"lat": float(hit["lat"]), "lon": float(hit["lon"]), "state": state,
                    "how": f"OpenStreetMap Nominatim address match ({OSM_CREDIT})"}
    return None


def census_address(address):
    address = _one_address(address)
    q = urllib.parse.urlencode({"address": address, "benchmark": "Public_AR_Current",
                                "format": "json"})
    res = _get(f"{CENSUS}?{q}", host_gap=0.3)
    matches = ((res or {}).get("result") or {}).get("addressMatches") or []
    if not matches:
        return None
    m = matches[0]
    st = re.search(r",\s*([A-Z]{2}),\s*\d{5}", m.get("matchedAddress", ""))
    return {"lat": float(m["coordinates"]["y"]), "lon": float(m["coordinates"]["x"]),
            "state": st.group(1) if st else "",
            "how": ("US Census Bureau geocoder, interpolated along the address "
                    f"range for \"{m.get('matchedAddress', '')}\"")}


_SUFFIX = {
    "rd": "road", "st": "street", "ave": "avenue", "av": "avenue",
    "blvd": "boulevard", "dr": "drive", "ln": "lane", "pkwy": "parkway",
    "hwy": "highway", "ct": "court", "cir": "circle", "pl": "place",
    "trl": "trail", "ter": "terrace",
}
# Overpass regexes are POSIX ERE inside a QL string: no backslashes, no (?:).
_DIR = "(north|south|east|west|n|s|e|w|ne|nw|se|sw)"


def _route(low, state):
    """(ref regex, name regex) for a numbered route such as 'US 321', or None."""
    m = re.match(r"^(interstate|i|us|u s|united states|fm|farm to market|cr|county road|"
                 r"county|co|state route|state road|state highway|sr|sh|route|rt|"
                 r"highway|hwy|[a-z]{2})(?: highway| route| hwy| road)?[ -]?([0-9]+[a-z]?)$", low)
    if not m:
        return None
    fam, n = m.group(1), m.group(2).upper()
    if fam in ("interstate", "i"):
        refs, names = "I", "(interstate|i)"
    elif fam in ("us", "u s", "united states"):
        refs, names = "US", "(us|u[.] ?s[.]|united states)( highway| route| hwy)?"
    elif fam in ("fm", "farm to market"):
        refs, names = "FM", "(fm|farm[ -]to[ -]market)( road)?"
    elif fam in ("cr", "county road", "county", "co"):
        refs, names = "(CR|CO|CH|CTH|County Road)", "(county road|cr|county highway)"
    else:
        refs = f"({state}|SR|SH|State Route|State Highway)"
        names = f"({state.lower()}|state route|state road|state highway|route|highway|sr)"
    return (f"(^|;) *{refs}[ -]?{n} *($|;)",
            f"^{names}[ -]?{n}([^0-9a-z]|$)")


def road_filter(road, state):
    """Overpass tag filters (any may match) for one road named in a lead."""
    r = re.sub(r"\s*\(.*?\)", "", road)            # 'Richmond Hwy (US-1)'
    r = re.sub(r"\s+", " ", r.replace("U.S.", "US").replace(".", "")).strip()
    low = r.lower()
    route = _route(low, state)
    if route:
        return [f'["ref"~"{route[0]}",i]', f'["name"~"{route[1]}",i]']
    words = low.replace("-", " ").split()
    if words and words[0] in ("n", "s", "e", "w", "north", "south", "east", "west"):
        words = words[1:]
    if words and words[-1] in ("ne", "nw", "se", "sw", "n", "s", "e", "w"):
        words = words[:-1]
    if not words or not all(re.fullmatch(r"[a-z0-9']+", w) for w in words):
        return None
    last = _SUFFIX.get(words[-1], words[-1])
    core = words[:-1] if len(words) > 1 and last in _SUFFIX.values() else words
    pat = "[ -]".join(w.replace("'", ".?") for w in core)
    if core is not words:
        abbr = [k for k, v in _SUFFIX.items() if v == last]
        pat += " (" + "|".join([last] + abbr) + ")"
    return [f'["name"~"^({_DIR} )?{pat}( {_DIR})?$",i]']


def town_point(address):
    """Centre of the town an intersection lead names. Only a search centre for
    the two roads, never a site point itself."""
    place = ",".join(address.split(",")[1:]).strip()
    place = re.sub(r"\(.*?\)", "", place).strip()
    if not place:
        return None
    q = urllib.parse.urlencode({"q": place, "format": "jsonv2", "limit": 1,
                                "countrycodes": "us"})
    hits = _get(f"{NOMINATIM}?{q}") or []
    return (float(hits[0]["lat"]), float(hits[0]["lon"])) if hits else None


def osm_intersection(address, anchor, state):
    """Node where the two roads in 'A & B, place' meet, nearest the anchor."""
    head = address.split(",")[0]
    parts = re.split(r"\s+(?:&|and)\s+", head)
    if len(parts) != 2 or anchor is None:
        return None
    fa, fb = road_filter(parts[0], state), road_filter(parts[1], state)
    if not fa or not fb:
        return None
    lat, lon = anchor
    around = f"(around:{ROAD_RADIUS_M},{lat},{lon})"

    def union(filters, name):
        inner = "".join(f"way[highway]{around}{f};" for f in filters)
        return f"({inner})->.{name};"

    q = (f"[out:json][timeout:90];{union(fa, 'a')}{union(fb, 'b')}"
         "node(w.a)->.na;node(w.b)->.nb;node.na.nb;out;")
    res, err = None, None
    for attempt in range(3):
        for url in OVERPASS:
            try:
                res = _get(url, host_gap=2.0, data=urllib.parse.urlencode({"data": q}).encode())
                break
            except RuntimeError as exc:
                err = exc
        if res is not None:
            break
        time.sleep(20)
    if res is None:
        raise err
    nodes = (res or {}).get("elements") or []
    if not nodes:
        return None
    best = min(nodes, key=lambda n: km(lat, lon, n["lat"], n["lon"]))
    return {"lat": best["lat"], "lon": best["lon"], "state": state,
            "how": (f"Junction of {parts[0].strip()} and {parts[1].strip()} in "
                    f"OpenStreetMap road data ({OSM_CREDIT}), the intersection "
                    "the source names; the site adjoins it")}


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #

def place(lead, project):
    anchor = None
    if isinstance(project.get("lat"), (int, float)) and isinstance(project.get("lon"), (int, float)):
        anchor = (project["lat"], project["lon"])
    state = project.get("state", "")
    prec = lead.get("precision")
    if prec == "coords":
        if lead.get("lat") is None or lead.get("lon") is None:
            return None, "precision is coords but the lead has no lat/lon"
        hit = {"lat": lead["lat"], "lon": lead["lon"], "state": state,
               "how": lead.get("coords") or "Coordinates published by the source"}
    elif prec == "street_address":
        hit = nominatim_address(lead["address"]) or census_address(lead["address"])
    elif prec == "intersection":
        hit = osm_intersection(lead["address"], anchor or town_point(lead["address"]), state)
    else:
        return None, f"precision {prec!r} is not a site point"
    if not hit:
        return None, "no geocoder match"
    if anchor:
        d = km(anchor[0], anchor[1], hit["lat"], hit["lon"])
        if d > MAX_KM:
            return None, f"match lands {d:.0f} km from the project's locality point"
    elif hit.get("state") and hit["state"] != state:
        return None, f"match is in {hit['state']}, project is in {state}"
    return hit, None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="geocode leads for one project id")
    args = ap.parse_args()

    payload = json.loads(PROJECTS.read_text())
    by_id = {p["id"]: p for p in payload["projects"]}
    leads = json.loads(LEADS.read_text())["leads"]

    pinned, failed, kept, prior = [], [], 0, []
    for lead in leads:
        pid = lead["project_id"]
        if args.only and pid != args.only:
            continue
        project = by_id.get(pid)
        if project is None:
            failed.append((lead, "unknown project id"))
            continue
        if any(s.get("label") == lead["label"] for s in project.get("sites") or []):
            kept += 1
            prior.append(lead)
            continue
        try:
            hit, why = place(lead, project)
        except RuntimeError as exc:
            hit, why = None, f"lookup failed ({exc})"
        if not hit:
            failed.append((lead, why))
            print(f"  -- {pid}: {lead['address']} ({why})", file=sys.stderr)
            continue
        how = hit["how"]
        note = lead.get("source_note", "")
        if lead["source"].startswith("https://epoch.ai/") and "Epoch" not in how:
            how = f"{how}, from the street address in Epoch AI's 'AI data centers' dataset (CC BY 4.0)"
        site = {"label": lead["label"], "kind": lead.get("kind", "data_center"),
                "address": lead["address"], "lat": round(hit["lat"], 6),
                "lon": round(hit["lon"], 6), "source": lead["source"],
                "coords": how, "as_of": lead.get("as_of")}
        project.setdefault("sites", []).append(site)
        pinned.append((lead, site, note))
        print(f"  ok {pid}: {site['lat']}, {site['lon']}", file=sys.stderr)

    lines = ["# Site point geocoding report", "",
             f"Leads in data/site_point_leads.json: **{len(leads)}**",
             f"- Pinned this run: **{len(pinned)}** "
             f"({len({l['project_id'] for l, _, _ in pinned})} projects)",
             f"- Already on the project: **{kept}**",
             f"- Not placed: **{len(failed)}**", "",
             "## Not placed", "",
             "These stay *Approximate location* until a better address or a "
             "published coordinate turns up.", ""]
    for lead, why in failed:
        lines.append(f"- `{lead['project_id']}` {lead['label']}: {lead['address']} ({why})")
    lines += ["", "## Pinned", ""]
    for lead, site, _ in pinned:
        lines.append(f"- `{lead['project_id']}` {site['label']}: "
                     f"{site['lat']}, {site['lon']} ({site['coords']})")
    if prior:
        lines += ["", "## Placed in an earlier run", ""]
        lines += [f"- `{l['project_id']}` {l['label']}" for l in prior]
    report = "\n".join(lines) + "\n"
    if args.dry_run:
        print(report)
        return 0
    PROJECTS.write_text(json.dumps(payload, indent=2) + "\n")
    REPORT.write_text(report)
    print(f"pinned {len(pinned)}, not placed {len(failed)}, kept {kept}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
