"""
Refresh data/roll_calls.json — how every member of Congress voted on the
recorded floor votes this site follows on data centers and the grid.

Sources are the chambers' own roll-call XML: clerk.house.gov for the House,
senate.gov for the Senate. Every member's vote is kept (Yea, Nay, Present,
Not Voting), keyed by bioguide ID, so a page can show one member's vote next
to the link that proves it.

    python3 scripts/refresh_roll_calls.py            # fetch + write
    python3 scripts/refresh_roll_calls.py --check    # fetch, report, write nothing

The list of votes (VOTES) is curated by hand. A vote goes on it only when the
roll call itself has been read; `about` says what the question was, in the
record's own terms, and never characterises a Yea or a Nay as good or bad.
A procedural vote (cloture, a motion to proceed) is labelled as one, because
a Nay on cloture is not a Nay on the bill.

This file is separate from data/house_roll_calls.json, which holds only the
yea votes of 2026 ballot candidates and feeds the House record items.

Stdlib only; runs off requirements-build.txt.
"""

import datetime
import json
import pathlib
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEGISLATORS = ROOT / "data" / "external" / "legislators-current.json"
OUT = ROOT / "data" / "roll_calls.json"

VOTES = [
    {"id": "house-2026-312", "chamber": "House",
     "url": "https://clerk.house.gov/evs/2026/roll312.xml",
     "bill": "H.R. 9340", "title": "Ratepayer Protection Act",
     "short": "Ratepayer Protection Act, House passage",
     "about": ("Passage of H.R. 9340, which directs state utility commissions "
               "to consider rate designs making data centers with 100 MW or "
               "more of peak demand at one site pay the full incremental cost "
               "of the generation and grid upgrades they require."),
     "procedural": False},
    {"id": "senate-119-2-254", "chamber": "Senate",
     "url": "https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00254.xml",
     "bill": "H.R. 9340", "title": "Ratepayer Protection Act",
     "short": "Ratepayer Protection Act, Senate cloture",
     "about": ("Cloture on the motion to proceed to H.R. 9340, the "
               "House-passed Ratepayer Protection Act. Sixty votes were "
               "needed to take the bill up."),
     "procedural": True},
    {"id": "senate-119-2-270", "chamber": "Senate",
     "url": "https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00270.xml",
     "bill": "H.R. 2347", "title": "Affordability and Jobs Act of 2026",
     "short": "Affordability and Jobs Act, Senate passage",
     "about": ("Passage of H.R. 2347 as amended, the vehicle for the "
               "Affordability and Jobs Act of 2026, a permitting bill whose "
               "supporters say it requires data centers to pay for the grid "
               "costs they create."),
     "procedural": False},
]

_MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct",
     "Nov", "Dec"], 1)}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (aigridwatch.com build)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return ET.fromstring(r.read())


def house(root):
    meta = root.find("vote-metadata")
    d, mon, y = meta.findtext("action-date").split("-")
    cast = {}
    for rv in root.iter("recorded-vote"):
        cast[rv.find("legislator").get("name-id")] = rv.findtext("vote")
    totals = meta.find("vote-totals/totals-by-vote")
    tally = f'{totals.findtext("yea-total")}-{totals.findtext("nay-total")}'
    return {"date": f"{y}-{_MONTHS[mon]:02d}-{int(d):02d}",
            "question": meta.findtext("vote-question"),
            "result": f'{meta.findtext("vote-result")} {tally}',
            "roll": int(meta.findtext("rollcall-num"))}, cast


def senate(root, lis):
    when = root.findtext("vote_date").split(",")
    month, day = when[0].split()
    date = datetime.datetime.strptime(
        f"{month} {day} {when[1].strip()}", "%B %d %Y").date().isoformat()
    cast, unknown = {}, []
    for m in root.iter("member"):
        bio = lis.get(m.findtext("lis_member_id"))
        if bio:
            cast[bio] = m.findtext("vote_cast")
        else:
            unknown.append(m.findtext("member_full"))
    if unknown:
        print(f"  note: no bioguide for {', '.join(unknown)} (left office?)")
    return {"date": date, "question": root.findtext("vote_question_text"),
            "result": root.findtext("vote_result_text"),
            "roll": int(root.findtext("vote_number"))}, cast


def main(argv):
    check = "--check" in argv
    lis = {leg["id"]["lis"]: leg["id"]["bioguide"]
           for leg in json.loads(LEGISLATORS.read_text()) if leg["id"].get("lis")}
    out = []
    for v in VOTES:
        root = get(v["url"])
        meta, cast = house(root) if v["chamber"] == "House" else senate(root, lis)
        if len(cast) < (400 if v["chamber"] == "House" else 90):
            # A short tally means a bad fetch or a failed ID join, and a
            # missing vote would render as "did not vote".
            print(f"refusing to write: {v['id']} has only {len(cast)} votes",
                  file=sys.stderr)
            return 1
        tally = {}
        for c in cast.values():
            tally[c] = tally.get(c, 0) + 1
        print(f"  {v['id']}: {meta['result']} — {tally}")
        out.append({**{k: v[k] for k in ("id", "chamber", "bill", "title",
                                         "short", "about", "procedural")},
                    **meta, "source": v["url"],
                    "as_of": datetime.date.today().isoformat(),
                    "cast": dict(sorted(cast.items()))})
    if check:
        return 0
    OUT.write_text(json.dumps({
        "_readme": ("Recorded floor votes on data-center and grid bills, every "
                    "member's vote keyed by bioguide ID, read from the "
                    "chambers' own roll-call XML by "
                    "scripts/refresh_roll_calls.py."),
        "votes": out}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} — {len(out)} votes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
