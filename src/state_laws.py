"""State laws and bills on data center energy and water use.

The registry lives in ``data/state_laws.json`` (one object per bill), not in
Python: ~150 rows of prose is roster, and inlining it would bury the code.
Rendered by ``build_site.py`` as ``data-center-laws.html`` and as a section on
every state page.

Every row carries ``source`` (the official page that was read: the
legislature's bill page wherever it would open) and ``as_of`` (the date it was
read). A row that could not be confirmed on an official page is not in this
file at all; it waits in ``data/state_law_candidates.json``.

**Read ``effective_status``, never ``status``.** A bill stored as *Pending*
stops being pending when its session adjourns, and no edit records that. So
``law_status()`` derives the published status: an in-play bill whose
``session_ends`` date has passed renders as *Session ended*, and any in-play
row not re-read for ``STALE_AFTER_DAYS`` is flagged stale. ``Enacted``,
``Vetoed`` and ``Failed`` are terminal and stored.

Pure functions, no network, no Streamlit.
"""

import datetime as _dt
import json
import re
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
LAWS_PATH = _ROOT / "data" / "state_laws.json"

# Stored statuses. The three in-play ones are time-sensitive.
STATUSES = ("Enacted", "Passed both chambers", "Passed one chamber",
            "Pending", "Vetoed", "Failed")
IN_PLAY = ("Passed both chambers", "Passed one chamber", "Pending")
SESSION_ENDED = "Session ended"          # derived, never stored

# Sort order on every page: law first, then live bills, then the dead ones.
STATUS_ORDER = {"Enacted": 0, "Passed both chambers": 1,
                "Passed one chamber": 2, "Pending": 3,
                SESSION_ENDED: 4, "Vetoed": 5, "Failed": 6}

TOPICS = {
    "energy_cost": "Rates & who pays",
    "grid": "Grid connection & reliability",
    "clean_energy": "Clean energy",
    "water": "Water",
    "reporting": "Energy & water reporting",
}

SOURCE_KINDS = {
    "legislature": "legislature's bill page",
    "official_other": "official state page",
    "legiscan": "LegiScan copy of the bill record",
}

STALE_AFTER_DAYS = 120

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _date(v):
    if isinstance(v, str) and _ISO.match(v):
        try:
            return _dt.date.fromisoformat(v)
        except ValueError:
            return None
    return None


def bill_key(state, bill):
    """Dedupe key: 'S.B. 6 (2025)' and 'SB 6' are the same bill in a state."""
    b = re.sub(r"\(.*?\)", "", str(bill)).lower()
    return (str(state).upper(), re.sub(r"[^a-z0-9]", "", b))


def bill_ids(state, bill):
    """Every bill number named in a row: 'A796 / S731' -> {(NJ, a796), (NJ, s731)}.

    Rows often carry a bill with its companion, or a package ('AB 2383 +
    6-bill package'), so matching whole strings misses the overlap.
    """
    b = re.sub(r"\(.*?\)", "", str(bill)).lower().replace(".", "")
    ids = {re.sub(r"[^a-z0-9]", "", m) for m in re.findall(r"[a-z]{1,4}\s?\d+[a-z]?", b)}
    return {(str(state).upper(), i) for i in (ids or {bill_key(state, bill)[1]})}


def law_status(row, today=None):
    """Derive what the page may assert about a row today.

    Returns ``effective_status``, ``in_play`` and ``stale``. Terminal statuses
    pass through. An in-play bill whose ``session_ends`` has passed is no
    longer pending, whatever the stored value says.
    """
    today = today or _dt.date.today()
    status = row.get("status")
    eff = status
    if status in IN_PLAY:
        ends = _date(row.get("session_ends"))
        if ends and ends < today:
            eff = SESSION_ENDED
    read = _date(row.get("as_of"))
    stale = (eff in IN_PLAY
             and (read is None or (today - read).days > STALE_AFTER_DAYS))
    return {"effective_status": eff, "in_play": eff in IN_PLAY, "stale": stale}


def load_laws(today=None):
    """Registry rows, each with its derived status, sorted for display."""
    rows = json.loads(LAWS_PATH.read_text(encoding="utf-8")) if LAWS_PATH.exists() else []
    out = []
    for r in rows:
        r = dict(r)
        r.update(law_status(r, today))
        out.append(r)
    out.sort(key=lambda r: (r["state"], STATUS_ORDER.get(r["effective_status"], 9),
                            str(r.get("bill"))))
    return out


def validate(rows, known_states):
    """Problems that must fail the build. Returns a list of strings."""
    bad, seen = [], set()
    for r in rows:
        tag = f'{r.get("state")} {r.get("bill")}'
        if r.get("state") not in known_states:
            bad.append(f"{tag}: unknown state")
        if r.get("status") not in STATUSES:
            bad.append(f"{tag}: unknown status {r.get('status')!r}")
        topics = r.get("topics") or []
        if not topics or any(t not in TOPICS for t in topics):
            bad.append(f"{tag}: topics {topics!r}")
        if not str(r.get("source") or "").startswith("http"):
            bad.append(f"{tag}: no source URL")
        if _date(r.get("as_of")) is None:
            bad.append(f"{tag}: as_of missing or not ISO")
        if not str(r.get("summary") or "").strip():
            bad.append(f"{tag}: no summary")
        for f in ("status_date", "effective", "session_ends"):
            if r.get(f) and _date(r.get(f)) is None:
                bad.append(f"{tag}: {f} not ISO: {r.get(f)!r}")
        ids = bill_ids(r.get("state"), r.get("bill"))
        if ids & seen:
            bad.append(f"{tag}: bill number already on another row")
        seen |= ids
    return bad
