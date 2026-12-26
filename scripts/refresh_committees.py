"""
Refresh data/committees.json — which sitting members of Congress sit on the
committees that write energy, electricity and environmental-permit law.

Source: the @unitedstates congress-legislators dataset (public domain), the
same one scripts/refresh_senators.py reads: `committee-membership-current`
for who sits where, `committees-current` for names and links, and
`legislators-current` for each member's state and district.

    python3 scripts/refresh_committees.py            # fetch + write
    python3 scripts/refresh_committees.py --offline  # rebuild from cached copies
    python3 scripts/refresh_committees.py --check    # fetch, report, write nothing

Only the committees in TRACKED are kept, and the reason each is tracked is
written into the output so the page can say why a seat matters. A seat on a
committee is a fact about jurisdiction, never a position: the site renders it
as a label, not as a grade or a lean.

Upstream describes the *current* Congress. Members-elect have no assignments
until the new Congress organises, so a newly elected member is absent here by
construction, not by omission.

Stdlib only; runs off requirements-build.txt.
"""

import datetime
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://unitedstates.github.io/congress-legislators/"
FILES = ("committee-membership-current", "committees-current", "legislators-current")
CACHE = ROOT / "data" / "external"
OUT = ROOT / "data" / "committees.json"

# thomas_id -> (short label, why a data-center reader should care, tracked
# subcommittee ids). Kept deliberately short: a member who sits on one of
# these votes first on the bills this site follows.
TRACKED = {
    "SSEG": ("Senate Energy & Natural Resources",
             "Writes federal energy and electricity law and oversees FERC and "
             "the Department of Energy.",
             {"01": "Energy", "07": "Water and Power"}),
    "SSEV": ("Senate Environment & Public Works",
             "Oversees the EPA and the air and water permit programs large "
             "data centers and their backup generators fall under.",
             {"10": "Clean Air, Climate, and Nuclear Innovation and Safety"}),
    "HSIF": ("House Energy & Commerce",
             "Writes federal energy and electricity law in the House and "
             "oversees FERC and the Department of Energy.",
             {"03": "Energy", "18": "Environment"}),
}


def fetch(name, offline):
    path = CACHE / f"{name}.json"
    if offline:
        return json.loads(path.read_text())
    req = urllib.request.Request(BASE + name + ".json",
                                 headers={"User-Agent": "aigridwatch.com build"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return json.loads(raw)


def build(membership, committees, legislators):
    info = {c["thomas_id"]: c for c in committees}
    people = {}
    for leg in legislators:
        t = leg["terms"][-1]
        n = leg["name"]
        people[leg["id"].get("bioguide")] = {
            "name": n.get("official_full") or f"{n['first']} {n['last']}",
            "last": n["last"],
            "chamber": "Senate" if t.get("type") == "sen" else "House",
            "state": t["state"],
            "district": ("" if t.get("type") == "sen"
                         else ("AL" if t.get("district") in (0, None) else str(t["district"]))),
        }
    members = {}
    for code, (label, _why, subs) in TRACKED.items():
        for m in membership.get(code, []):
            who = people.get(m.get("bioguide"))
            if not who:
                continue        # left office since upstream was built
            entry = members.setdefault(m["bioguide"], dict(who, seats=[]))
            seat = {"committee": code, "label": label,
                    "title": m.get("title") or "", "subcommittees": []}
            for sub_id, sub_name in subs.items():
                for sm in membership.get(code + sub_id, []):
                    if sm.get("bioguide") == m["bioguide"]:
                        seat["subcommittees"].append(
                            {"name": sub_name, "title": sm.get("title") or ""})
            entry["seats"].append(seat)
    return {
        "generated": datetime.date.today().isoformat(),
        "source": BASE + "committee-membership-current.json",
        "source_name": "@unitedstates congress-legislators (committee-membership-current)",
        "note": ("Assignments in the current Congress. Members-elect have "
                 "none until the new Congress organises."),
        "committees": {
            code: {"label": label, "name": info.get(code, {}).get("name", label),
                   "why": why, "url": info.get(code, {}).get("url", "")}
            for code, (label, why, _subs) in TRACKED.items()},
        "members": dict(sorted(members.items())),
    }


def main(argv):
    offline, check = "--offline" in argv, "--check" in argv
    data = [fetch(f, offline) for f in FILES]
    out = build(*data)
    by = {}
    for m in out["members"].values():
        for s in m["seats"]:
            by[s["label"]] = by.get(s["label"], 0) + 1
    for label, n in by.items():
        print(f"  {label}: {n} members")
    if len(out["members"]) < 60:
        # 20 + 18 + 54 seats upstream; far fewer means a bad fetch, and an
        # empty file would silently strip every flag from the site.
        print("refusing to write: too few members found", file=sys.stderr)
        return 1
    if check:
        return 0
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} — {len(out['members'])} members")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
