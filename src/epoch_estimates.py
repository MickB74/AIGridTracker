"""Epoch AI's per-site estimates for the project pages.

Epoch AI's "AI data centers" hub estimates IT power, compute (H100
equivalents) and capital cost for the largest AI campuses, mostly from
satellite imagery and permits, and keeps a dated construction timeline for
each. Those are exactly the numbers a resident asks about and a filing rarely
states, so a project page that Epoch also covers shows them in a box of their
own, credited to Epoch and kept apart from our own sourced fields.

Inputs, all committed so a rebuild is deterministic and offline:

    data/external/epoch_data_centers.csv           Epoch's site table
    data/external/epoch_data_center_timelines.csv  Epoch's dated timeline
    data/external/epoch_meta.json                  when that copy changed
    data/epoch_ai_matches.json                     Epoch name -> project id

The two CSVs are refreshed by scripts/fetch_epoch_data_centers.py (daily CI).
When they are absent this module returns nothing and pages render without
the box, so a fresh clone still builds.

Stdlib only and no network: this runs on the build path.

Licence: Epoch AI publishes the dataset under CC BY 4.0, which requires
crediting Epoch AI. Every rendered box carries that credit and a link back.
"""

import csv
import datetime as dt
import json
import os
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTERNAL = Path(os.environ.get("EPOCH_DATA_DIR") or (ROOT / "data" / "external"))
SITES_CSV = EXTERNAL / "epoch_data_centers.csv"
TIMELINES_CSV = EXTERNAL / "epoch_data_center_timelines.csv"
META_JSON = EXTERNAL / "epoch_meta.json"
MATCHES_JSON = ROOT / "data" / "epoch_ai_matches.json"

HUB_URL = "https://epoch.ai/data/ai-data-centers"
DIRECTORY_URL = HUB_URL + "/directory/"
CITATION = "Epoch AI, “AI data centers”, epoch.ai/data/ai-data-centers"

# Column names as Epoch publishes them. Checked by the fetch script, so a
# rename upstream fails the refresh instead of silently blanking every box.
SITE_COLS = ("Name", "Current H100 equivalents", "Current power (MW)",
             "Current total capital cost (2025 USD billions)")
TIMELINE_COLS = ("Data center", "Date", "Construction status",
                 "Buildings operational", "IT power (MW)",
                 "H100 equivalents", "Total capital cost (2025 USD billions)")


def epoch_slug(name):
    """Epoch's directory slug: accents folded, lower-case, kebab."""
    s = unicodedata.normalize("NFKD", str(name))
    s = s.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def _num(v):
    try:
        x = float(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return None
    return x if x == x else None  # NaN guard


def _date(v):
    try:
        return dt.date.fromisoformat(str(v).strip()[:10])
    except ValueError:
        return None


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def load_matches(path=MATCHES_JSON):
    if not Path(path).exists():
        return []
    return json.loads(Path(path).read_text(encoding="utf-8")).get("matches", [])


def _timeline_view(rows, today):
    """Latest observed row on or before today, and the last projected row."""
    dated = sorted((r for r in rows if _date(r.get("Date"))),
                   key=lambda r: _date(r["Date"]))
    seen = [r for r in dated if _date(r["Date"]) <= today]
    ahead = [r for r in dated if _date(r["Date"]) > today]
    out = {}
    if seen:
        r = seen[-1]
        out["status"] = {
            "date": _date(r["Date"]).isoformat(),
            "text": str(r.get("Construction status") or "").strip(),
            "buildings": _num(r.get("Buildings operational")),
        }
    if ahead:
        r = ahead[-1]
        out["projected"] = {
            "date": _date(r["Date"]).isoformat(),
            "it_mw": _num(r.get("IT power (MW)")),
            "h100e": _num(r.get("H100 equivalents")),
            "capex_bn": _num(r.get("Total capital cost (2025 USD billions)")),
        }
    return out


def load_estimates(today=None):
    """{project_id: estimate} for every matched Epoch site in the vendored
    copy. Empty when the copy is missing."""
    if not SITES_CSV.exists():
        return {}
    today = today or dt.date.today()
    sites = {str(r.get("Name", "")).strip(): r for r in read_csv(SITES_CSV)}
    timelines = {}
    if TIMELINES_CSV.exists():
        for r in read_csv(TIMELINES_CSV):
            timelines.setdefault(str(r.get("Data center", "")).strip(), []).append(r)
    meta = {}
    if META_JSON.exists():
        meta = json.loads(META_JSON.read_text(encoding="utf-8"))

    out = {}
    for m in load_matches():
        row = sites.get(m["epoch_name"])
        if row is None:
            continue  # renamed or dropped upstream; the fetch report says so
        est = {
            "epoch_name": m["epoch_name"],
            "url": DIRECTORY_URL + (m.get("epoch_slug") or epoch_slug(m["epoch_name"])),
            "it_mw": _num(row.get("Current power (MW)")),
            "h100e": _num(row.get("Current H100 equivalents")),
            "capex_bn": _num(row.get("Current total capital cost (2025 USD billions)")),
            "retrieved": meta.get("retrieved"),
        }
        est.update(_timeline_view(timelines.get(m["epoch_name"], []), today))
        out[m["project_id"]] = est
    return out


# ---------------------------------------------------------------- formatting

def fmt_mw(x):
    return f"{x:,.0f} MW" if x is not None else None


def fmt_h100e(x):
    if x is None:
        return None
    if x >= 1_000_000:
        return f"{x / 1_000_000:.2f} million H100e"
    return f"{round(x, -3):,.0f} H100e" if x >= 10_000 else f"{x:,.0f} H100e"


def fmt_bn(x):
    if x is None:
        return None
    return f"${x:,.1f} billion" if x >= 1 else f"${x * 1000:,.0f} million"
