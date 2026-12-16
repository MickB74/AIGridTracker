#!/usr/bin/env python3
"""Refresh the vendored copy of Epoch AI's "AI data centers" dataset.

Epoch AI (https://epoch.ai/data/ai-data-centers) publishes per-site estimates
of IT power, compute and capital cost for the largest AI data centers, plus a
dated construction timeline, as plain CSVs:

    https://epoch.ai/data/data_centers/data_centers.csv
    https://epoch.ai/data/data_centers/data_center_timelines.csv

This script copies them into data/external/ so the build reads a committed
file instead of the network (deterministic, offline-safe, and an upstream
change shows up as a reviewable diff). src/epoch_estimates.py turns the copy
into the "Epoch AI estimate" box on matched project pages.

It never edits data/projects.json. Matching an Epoch site to a project page
is a human call recorded in data/epoch_ai_matches.json; this script only
reports coverage, renamed sites, Epoch sites with no page yet, and where a
page's own size_mw disagrees with Epoch's current or projected IT power.

Files are rewritten only when Epoch's content changes, and epoch_meta.json's
`retrieved` date moves only then, so an unchanged dataset leaves web/ alone.

Licence: CC BY 4.0. Credit Epoch AI wherever the data is shown.

Usage:
    python3 scripts/fetch_epoch_data_centers.py              # fetch + report
    python3 scripts/fetch_epoch_data_centers.py --offline    # report only
    python3 scripts/fetch_epoch_data_centers.py --report out.md

Stdlib only, like its sibling scripts.
"""

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src import epoch_estimates as ee  # noqa: E402

BASE = "https://epoch.ai/data/data_centers/"
FILES = {
    "data_centers.csv": (ee.SITES_CSV, ee.SITE_COLS),
    "data_center_timelines.csv": (ee.TIMELINES_CSV, ee.TIMELINE_COLS),
}
UA = "GridWatchAI/1.0 (+https://aigridwatch.com; data-center tracking)"
PROJECTS = ROOT / "data" / "projects.json"


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def _check(raw, cols, name):
    text = raw.decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(text)))
    head = set(rows[0].keys()) if rows else set()
    missing = [c for c in cols if c not in head]
    if missing or len(rows) < 10:
        raise ValueError(f"{name}: unexpected shape (missing {missing}, "
                         f"{len(rows)} rows)")
    return len(rows)


def fetch():
    """Download both CSVs; write them only if valid and changed."""
    got = {}
    for name, (dest, cols) in FILES.items():
        raw = _get(BASE + name)
        n = _check(raw, cols, name)
        got[name] = (dest, raw, n)
    digest = hashlib.sha256(b"".join(got[k][1] for k in sorted(got))).hexdigest()
    meta = {}
    if ee.META_JSON.exists():
        meta = json.loads(ee.META_JSON.read_text(encoding="utf-8"))
    changed = meta.get("sha256") != digest
    if changed:
        ee.EXTERNAL.mkdir(parents=True, exist_ok=True)
        for dest, raw, _ in got.values():
            dest.write_bytes(raw)
        meta = {
            "source": ee.HUB_URL,
            "files": [BASE + k for k in sorted(got)],
            "licence": "CC BY 4.0, credit Epoch AI",
            "retrieved": dt.date.today().isoformat(),
            "sha256": digest,
        }
        ee.META_JSON.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return changed, {k: v[2] for k, v in got.items()}


def report(changed=None, counts=None):
    out = ["### Epoch AI data centers"]
    if changed is not None:
        out.append(f"- Fetched: {', '.join(f'{k} ({n} rows)' for k, n in counts.items())}; "
                   + ("content changed, copy updated." if changed else "unchanged."))
    if not ee.SITES_CSV.exists():
        out.append("- No vendored copy yet.")
        return "\n".join(out)
    sites = {r["Name"].strip(): r for r in ee.read_csv(ee.SITES_CSV)}
    matches = ee.load_matches()
    projects = {p["id"]: p for p in json.loads(PROJECTS.read_text())["projects"]}
    matched_names = {m["epoch_name"] for m in matches}
    gone = [m["epoch_name"] for m in matches if m["epoch_name"] not in sites]
    bad_ids = [m["project_id"] for m in matches if m["project_id"] not in projects]
    est = ee.load_estimates()
    out.append(f"- Epoch sites: {len(sites)}; matched to a project page: "
               f"{len(est)}.")
    if gone:
        out.append(f"- Matched names no longer in Epoch's table (renamed?): {', '.join(gone)}")
    if bad_ids:
        out.append(f"- Matches pointing at a missing project id: {', '.join(bad_ids)}")
    new = sorted(n for n in sites if n not in matched_names)
    if new:
        out.append("- Epoch sites with no project page:")
        for n in new:
            r = sites[n]
            out.append(f"  - {n} ({r.get('Country', '').strip() or '?'}; "
                       f"{r.get('Address', '').strip()[:60]})")
    conf = []
    for pid, e in sorted(est.items()):
        mw = projects[pid].get("size_mw")
        if not isinstance(mw, (int, float)):
            continue
        cur = e.get("it_mw") or 0
        proj = (e.get("projected") or {}).get("it_mw") or 0
        near = lambda a: a and abs(mw - a) / max(mw, a) <= 0.15
        if not (near(cur) or near(proj)):
            conf.append(f"  - {pid}: page says {mw:,.0f} MW; Epoch now "
                        f"{cur:,.0f} MW" + (f", projected {proj:,.0f} MW" if proj else ""))
    if conf:
        out.append(f"- size_mw more than 15% off Epoch's current and projected IT power ({len(conf)}):")
        out.extend(conf)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--offline", action="store_true",
                    help="report from the vendored copy, fetch nothing")
    ap.add_argument("--report", help="also write the report to this file")
    a = ap.parse_args()
    changed = counts = None
    if not a.offline:
        changed, counts = fetch()
    text = report(changed, counts)
    print(text)
    if a.report:
        Path(a.report).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
