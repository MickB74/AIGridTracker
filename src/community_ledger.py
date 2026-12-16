"""Costs, incentives and community payments for operating AI data centers.

data/community_ledger.json records, for each Epoch-matched campus that is
already running, the public incentives it received and what it paid or
pledged to its community (payments in lieu of taxes, fees, community benefit
agreements, donations and grants, infrastructure it paid for, jobs promised),
each with the page it came from. The project page shows them beside Epoch
AI's capital cost estimate, and community-ledger builds one comparison page.

Figures are as each source states them: nominal, and a total, a yearly
amount or a projection. Nothing here adds them up, because reports overlap
and periods differ; a sum would be a number no source supports.

Stdlib only and no network: this runs on the build path. When the data file
is absent, every page renders without the section.
"""

import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
LEDGER_JSON = ROOT / "data" / "community_ledger.json"

INCENTIVE_ORDER = (
    "Property tax breaks",
    "Sales tax exemptions",
    "Income tax credits and exemptions",
    "Grants, loans, land and utility credits",
    "Reported totals",
    "Other incentives",
)
COMMUNITY_ORDER = (
    "Payments in lieu of taxes",
    "Guaranteed minimum payments",
    "Host, impact and mitigation fees",
    "Community benefit agreements",
    "Infrastructure paid for by the company",
    "Donations and grants",
    "Taxes paid (reported)",
    "Projected tax revenue",
    "Other contributions",
)
JOB_CATS = ("Jobs", "Construction jobs")
# Money the company paid or committed to the community. Projections of
# ordinary tax revenue and taxes paid are shown on the project page but kept
# out of this headline, because they are not a payment the deal added.
PAID_CATS = (
    "Payments in lieu of taxes", "Guaranteed minimum payments",
    "Host, impact and mitigation fees", "Community benefit agreements",
    "Infrastructure paid for by the company", "Donations and grants",
)


def load(path=LEDGER_JSON):
    if not Path(path).exists():
        return {"as_of": None, "sites": {}}
    return json.loads(Path(path).read_text(encoding="utf-8"))


def source_name(url):
    """Short, readable name for a source link: the site's host."""
    host = urlparse(url or "").netloc.lower()
    return host[4:] if host.startswith("www.") else host or "source"


def grouped(items, order):
    out = {}
    for it in items:
        out.setdefault(it.get("category") or order[-1], []).append(it)
    return [(c, out[c]) for c in order if c in out]


def has_dollar_figure(site):
    """True when the campus has at least one stated dollar figure on either
    side of the ledger (a break's value or a payment), jobs aside."""
    for it in site.get("incentives", []):
        if it.get("estimated_value_usd"):
            return True
    for it in site.get("community", []):
        if it.get("category") not in JOB_CATS and it.get("amount_usd"):
            return True
    return False


def break_values(site):
    """Stated values of tax breaks, largest first, as the source words them."""
    vals = [it for it in site.get("incentives", []) if it.get("estimated_value_usd")]
    vals.sort(key=lambda it: -float(it["estimated_value_usd"]))
    return vals


def paid_items(site):
    """Dollar payments and contributions, largest stated figure first."""
    vals = [it for it in site.get("community", [])
            if it.get("category") in PAID_CATS and it.get("amount_usd")]
    vals.sort(key=lambda it: -float(it["amount_usd"]))
    return vals


def permanent_jobs(site):
    """(low, high) of the permanent job figures sources give, or None."""
    n = [int(it["jobs"]) for it in site.get("community", [])
         if it.get("category") == "Jobs" and it.get("jobs")]
    return (min(n), max(n)) if n else None
