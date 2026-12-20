"""Groups tracked data-center news headlines by locality so a pattern spread
across many separate stories — six headlines about the same fight over two
months — is visible as one thread instead of scrolling out of a 7-day feed.
Also produces a lightweight extractive summary once a locality has enough
coverage to be a pattern rather than a one-off.

Pure functions, no Streamlit and no network I/O — importable by build_site.py
(which must stay stdlib-only beyond pandas) and by the app.
"""
import json
import re
from pathlib import Path

from src.constants import (
    DC_SITES_DF, LOCAL_BODIES_DF, MORATORIUMS_DF, STATE_PUCS_DF, STORY_ANGLES,
)

_PAREN_RE = re.compile(r"\s*\(.*?\)\s*")

# Locality names imported from Moratorium Nation (CC-BY-4.0) by
# scripts/import_moratorium_nation.py. Names only — this file records that a
# place exists and is in scope, never what it did, so it carries none of the
# source/as_of burden a registry row does and can feed the matcher directly.
# Without it ~70% of the story archive stays "not yet localized" for want of a
# town name we simply never had.
_EXTERNAL_GAZETTEER = Path(__file__).resolve().parent.parent / "data" / "external_gazetteer.json"


def _external_entries():
    """[(name, state_abbrev), ...] from the imported gazetteer; empty when the
    file is absent or unreadable. Never fatal — a missing import degrades
    matching, it doesn't break the build."""
    try:
        payload = json.loads(_EXTERNAL_GAZETTEER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = []
    for entry in payload.get("entries", []):
        name = str(entry.get("name") or "").strip()
        state = str(entry.get("state") or "").strip()
        if name and state:
            out.append((name, state))
    return out

# Full state names, lowercased. A registry row like "Ohio (ballot measure)"
# strips down to bare "Ohio" once the parenthetical is dropped — without this
# guard that reads as a specific locality and matches any headline that
# merely mentions the state, mislabeling a statewide story as a town-level one.
_STATE_NAMES_LOWER = {str(n).strip().lower() for n in STATE_PUCS_DF["state"]}


def clean_locality(name):
    return _PAREN_RE.sub(" ", str(name)).strip()


def build_gazetteer():
    """[(display_name, state_abbrev, compiled_word_boundary_regex), ...],
    longest name first so "Council Bluffs" is matched before a shorter,
    coincidentally-overlapping name would be.
    """
    seen = {}
    pairs = []
    for df, col in ((DC_SITES_DF, "location"), (LOCAL_BODIES_DF, "locality"),
                    (MORATORIUMS_DF, "locality")):
        for _, row in df.iterrows():
            pairs.append((clean_locality(row[col]), str(row["state"]).strip()))
    # Curated rows first so their display spelling wins the setdefault over an
    # imported variant of the same place.
    pairs.extend(_external_entries())
    for name, state in pairs:
        if not name or not state or state == "nan":
            continue
        if name.lower() in _STATE_NAMES_LOWER:
            continue
        seen.setdefault((name.lower(), state), (name, state))
    # Headlines rarely say "Stafford County": the Free Lance-Star writes
    # "Stafford supervisors", WTOP writes "Loudoun". So a county whose bare
    # name is unambiguous also matches bare — but only when that bare name
    # names one place in the gazetteer (Stafford County exists in Kansas
    # too; if both were tracked neither would get the variant), is not a
    # common-word or presidential county name (Orange, Franklin, Warren…),
    # and is not already a tracked locality in its own right (Chesterfield
    # is a county and Chesterfield the place; Henrico is stored bare).
    # The variant keeps the county's display name so stories group with
    # the county page rather than spawning a second page for the bare name.
    bare_counts = {}
    for name, state in seen.values():
        if name.lower().endswith(" county"):
            bare = name[:-7].strip()
            bare_counts.setdefault(bare.lower(), set()).add(state)
    taken = {name.lower() for name, _ in seen.values()}
    variants = []
    for name, state in list(seen.values()):
        if not name.lower().endswith(" county"):
            continue
        bare = name[:-7].strip()
        if (len(bare) < 6 or bare.lower() in _AMBIGUOUS_BARE_COUNTIES
                or bare.lower() in taken or bare.lower() in _STATE_NAMES_LOWER
                or len(bare_counts.get(bare.lower(), ())) != 1
                or " " in bare):
            continue
        variants.append((name, state, bare))
    entries = sorted(seen.values(), key=lambda e: len(e[0]), reverse=True)
    out = [(name, state, re.compile(rf"\b{re.escape(name)}\b", re.IGNORECASE))
           for name, state in entries]
    # Bare variants go last so any full name (including another locality
    # that contains the bare word) wins first.
    out.extend((name, state, re.compile(rf"\b{re.escape(bare)}\b", re.IGNORECASE))
               for name, state, bare in sorted(variants, key=lambda v: len(v[2]), reverse=True))
    return out


# Bare county names that are also common words, people, or places in many
# states. A headline saying "Washington" or "Orange" is not a locality hit.
_AMBIGUOUS_BARE_COUNTIES = {
    "washington", "jefferson", "franklin", "lincoln", "jackson", "madison",
    "monroe", "marion", "orange", "warren", "wayne", "union", "grant", "lake",
    "clark", "clarke", "montgomery", "greene", "henry", "carroll", "douglas",
    "butler", "hamilton", "fayette", "clinton", "boone", "harris", "dallas",
    "sussex", "essex", "chester", "morgan", "lawrence", "howard", "johnson",
    "williams", "richmond", "columbia", "cumberland", "lancaster", "york",
    "prince", "charles", "james", "george", "frederick", "augusta", "hanover",
    "bedford", "nelson", "campbell", "russell", "mercer", "pike", "mason",
    "putnam", "tucker", "wood", "berkeley", "morgan", "ohio", "hancock",
    "jasper", "porter", "marshall", "shelby", "knox", "tipton", "blount",
    "summit", "stark", "wayne", "ross", "logan", "harrison", "perry",
    "fulton", "cobb", "coweta", "newton", "walton", "forsyth", "douglas",
    "lee", "polk", "scott", "adams", "allen", "brown", "clay", "cook",
    "hall", "hill", "kent", "long", "love", "page", "park", "rich", "wise",
    "gloucester", "cape", "salem", "surry", "sterling", "central", "eagle",
    "grand", "san", "santa", "saint", "st", "el", "la", "de", "new",
}


def guess_locality(title, gazetteer):
    """Best-effort (locality, state_abbrev) match against the gazetteer, or
    (None, None). A headline naming no locality we track still gets archived
    — it just groups by state (or "not yet localized") instead."""
    for name, state, pattern in gazetteer:
        if pattern.search(title or ""):
            return name, state
    return None, None


_NON_STATE_PHRASES = ("Washington Post", "Washington, D.C.", "Washington DC",
                     "Washington, DC", "New Yorker", "New York Times",
                     "Georgia Tech",
                     # Cities carrying a state's name but sitting in another
                     # state, or straddling the line. Bare, they are a
                     # locality, not a state: "Kansas City officials denied a
                     # data center" is the Missouri side as often as not, and
                     # guessing KS is worse than guessing nothing. The city is
                     # stripped, so an explicit ", MO"/", KS" still resolves.
                     "Kansas City", "Oklahoma City", "New York City",
                     "Iowa City", "Idaho Falls")
# Abbreviations that must NOT be matched as a bare uppercase token.
#
# Two classes, both measured against the 2,807-headline story archive rather
# than guessed at. Demonstrated collisions: DC ("DC Blox", an operator), OK
# ("OK'ing"), ID ("Google ID'd"), IN (inside an ALL-CAPS headline, where the
# usual lowercase-prose guard stops applying). And the rest are ordinary
# English words that would collide the moment a headline is set in caps —
# zero hits across the archive today, so denying them costs nothing now and
# protects against the all-caps case. Uppercase matching is what makes this
# tractable: "in"/"or" in normal prose are lowercase and never match.
_BARE_ABBREV_DENY = frozenset({
    "DC", "OK", "ID", "IN",                     # demonstrated collisions
    "OR", "ME", "HI", "LA", "MA", "DE", "CO", "AL",   # English words / Co. / Los Angeles
})

# Everything else matches either in a tight postal-style context (a comma
# before it, "state of X", or right before a bill/regulator token) — the same
# guard build_site.py's _post_states/_news_states_for use — or as a bare
# uppercase token, which recovers the very common "More NJ towns ban…" and
# "WV leaders pledge…" forms that the postal-only guard threw away.
_ABBREV_TOKEN = {}
for _, abbrev in zip(STATE_PUCS_DF["state"], STATE_PUCS_DF["abbrev"]):
    _postal = (rf"(?:,\s*|\bstate\s+of\s+){re.escape(abbrev)}\b"
               rf"|\b{re.escape(abbrev)}(?=\s+(?:H\.?B\.?|S\.?B\.?|PUC|PSC))")
    if abbrev not in _BARE_ABBREV_DENY:
        # Not before an apostrophe: "OK'ing"/"ID'd" are how this class fails.
        _postal += rf"|\b{re.escape(abbrev)}\b(?!')"
    _ABBREV_TOKEN[abbrev] = re.compile(_postal)
_STATE_NAME_TO_ABBREV = dict(zip(STATE_PUCS_DF["state"], STATE_PUCS_DF["abbrev"]))


def guess_state(text):
    """Best-effort state abbrev mentioned in `text` (a headline, typically),
    or None. Used as the fallback when guess_locality finds no known town —
    "Ohio residents sue..." still archives as OH instead of unclassified."""
    haystack = text or ""
    cleaned = haystack
    for bad in _NON_STATE_PHRASES:
        cleaned = cleaned.replace(bad, " ")
    # Earliest match in the text wins, not the first in registry order. A
    # headline naming two states ("Ohio utility sues Indiana regulator") is
    # almost always about the one it leads with; registry order would hand
    # back whichever happens to sort first in STATE_PUCS_DF.
    best, best_at = None, len(haystack) + 1
    for name, abbrev in _STATE_NAME_TO_ABBREV.items():
        m = re.search(rf"\b{re.escape(name)}\b", cleaned, re.IGNORECASE)
        if m and m.start() < best_at:
            best, best_at = abbrev, m.start()
        m = _ABBREV_TOKEN[abbrev].search(haystack)
        if m and m.start() < best_at:
            best, best_at = abbrev, m.start()
    return best


def date_from_iso(iso, default=None):
    """YYYY-MM-DD from an ISO datetime string, or `default` if blank/unparseable."""
    if iso and len(iso) >= 10:
        return iso[:10]
    return default


def merge_stories(existing, fresh_records, today):
    """Fold `fresh_records` into `existing` (mutated in place), deduped by
    link. A record already present only gets `last_seen` bumped and, if the
    fresh copy's own published date is earlier than what's on file,
    `first_seen` is pulled back to it — first_seen means the earliest known
    date this coverage existed, not "the day a crawler happened to see it",
    so a later backfill can correct an entry the live feed recorded late.
    Returns the number of genuinely new records added."""
    by_link = {s["link"]: s for s in existing if s.get("link")}
    added = 0
    for record in fresh_records:
        link = record.get("link")
        if not link:
            continue
        prior = by_link.get(link)
        if prior:
            prior["last_seen"] = today
            if record.get("first_seen") and record["first_seen"] < prior.get("first_seen", today):
                prior["first_seen"] = record["first_seen"]
            continue
        existing.append(record)
        by_link[link] = record
        added += 1
    return added


def classify_angle(title):
    """(emoji, one-line blurb) for the headline's dominant concern, same
    taxonomy the live app feed uses (STORY_ANGLES)."""
    t = (title or "").lower()
    for keys, emoji, blurb in STORY_ANGLES:
        if any(k in t for k in keys):
            return emoji, blurb
    return "⚠️", "A community is pushing back on a nearby data center."


# A state-only story (no town matched) is usually one of two very different
# things: a genuine statewide policy/politics story (a governor, a legislature,
# a statewide bill or tax program, statewide polling) or a specific local story
# whose town simply isn't in the gazetteer yet. Labeling both "(locality not
# identified)" reads as a detection failure and buries the statewide ones.
# These signals pull the statewide ones into their own bucket; anything without
# a signal (e.g. "a plant in her neighborhood") stays as an unidentified town.
STATEWIDE_SIGNALS = (
    "governor", "gov.", " gov ", "legislat", "lawmaker", "senate",
    "assembly", "statehouse", "state house", " bill ", " bills",
    "bill to", "tariff", "statewide",
    "first state", "ratepayer", "tax break", "tax credit", "tax incentive",
    "rein in", "regulators", "public utilit", "utility board", " puc",
    " psc", " bpu", "moratorium bill", "communities are moving",
    "residents support", "residents oppose", "half of", "state law",
    "state to ", "state moves", "state would", "attorney general",
)


def is_statewide(title):
    """True when a state-only story reads as state-level policy or politics
    rather than a specific-but-undetected town."""
    t = (title or "").lower()
    return any(sig in t for sig in STATEWIDE_SIGNALS)


# Topic taxonomy for organizing stories that share a group — and for giving
# the no-place-at-all stories (national policy, industry, finance) real
# groups instead of one undifferentiated "Not yet localized" blob. Checked in
# order, first match wins; keywords are \b-prefixed regexes so "ban" matches
# "ban/bans/banning" but not "urban".
STORY_TOPICS = [
    ("bans", "Bans & moratoriums",
     ("moratorium", "ban", "ordinance", "rezon", "zoning", "pause")),
    ("legal", "Lawsuits & legal fights",
     ("lawsuit", "sue", "sued", "court", "litigation", "legal", "settlement",
      "judge", "appeal")),
    ("policy", "Policy & legislation",
     ("legislat", "bill", "governor", "gov.", "regulat", "tax credit",
      "tax break", "tax incentive", "lawmaker", "senate", "congress",
      "guardrail", "oversight", "statehouse", "moratorium bill")),
    ("grid", "Electric bills & the grid",
     ("electric bill", "power bill", "utility bill", "ratepayer", "rate hike",
      "rates", "grid", "transmission", "pjm", "ercot", "electricity",
      "power demand", "energy cost", "power", "energy", "nuclear",
      "utility", "utilities", "fuel cell", "gas plant", "turbine",
      "solar", "megawatt", "gigawatt")),
    ("water", "Water & environment",
     ("water", "drought", "aquifer", "pollution", "emission", "air quality",
      "environment", "diesel", "climate")),
    ("noise", "Noise & health",
     ("noise", "hum", "decibel", "health")),
    ("pushback", "Community pushback",
     ("protest", "oppos", "backlash", "outcry", "resident", "hearing",
      "packed", "rally", "fight", "revolt", "pushback")),
    ("build", "Projects & construction",
     ("construction", "build", "approv", "propos", "campus", "megawatt",
      "gigawatt", "expansion", "breaks ground", "invest")),
    # Added December 2026: "Other coverage" was a third of every state's
    # headlines. These sit after the original eight so a headline that
    # already had a topic keeps it.
    ("elections", "Elections & polling",
     ("election", "voter", "ballot", "poll", "candidate", "primary",
      "midterm", "referendum", "campaign", "runoff", "recall")),
    ("meetings", "Local meetings & votes",
     ("council", "commission", "supervisor", "planning board",
      "town hall", "forum", "meeting", "public comment", "mayor",
      "township", "vote", "votes", "voted", "trustees", "aldermen")),
    ("taxes", "Tax breaks & incentives",
     ("tax", "incentive", "abatement", "subsid", "exemption")),
    ("jobs", "Jobs & local economy",
     ("job", "worker", "workforce", "hiring", "union", "labor", "wage",
      "property value", "home value", "farmland", "farm")),
    ("sites", "Sites, permits & plans",
     ("permit", "plan", "plans", "planned", "site", "developer", "project",
      "acre", "land", "facility", "data center coming", "tracker")),
    ("industry", "Deals, stocks & industry",
     ("stock", "share", "investor", "revenue", "earning", "deal", "billion",
      "bond", "financ", "acquire", "acquisition", "startup", "ceo",
      "nasdaq", "wall st", "market", "contract", "lease")),
    ("opinion", "Opinion & commentary",
     ("opinion", "editorial", "letter", "column", "commentary", "op-ed",
      "viewpoint", "guest essay")),
]
_TOPIC_PATTERNS = [
    (key, label, re.compile("|".join(rf"\b{re.escape(k)}" for k in kws),
                            re.IGNORECASE))
    for key, label, kws in STORY_TOPICS
]


def classify_topic(title):
    """(key, label) for the headline's dominant topic; ("other",
    "Other coverage") when nothing matches."""
    for key, label, pattern in _TOPIC_PATTERNS:
        if pattern.search(title or ""):
            return key, label
    return "other", "Other coverage"


def group_key_for(locality, state, statewide=False):
    if locality and state:
        return f"{locality}|{state}"
    if state and statewide:
        return f"statewide|{state}"
    if state:
        return f"|{state}"
    return "unclassified"


def group_label_for(locality, state, statewide=False):
    if locality and state:
        return f"{locality}, {state}"
    if state and statewide:
        return f"{state} (statewide)"
    if state:
        return f"{state} (town not identified)"
    return "Not yet localized"


def summarize_group(stories):
    """Heuristic extractive summary — no LLM call, no API key. Counts how
    often each STORY_ANGLES theme recurs across the group's headlines and
    surfaces the most common ones plus the freshest story, so a resident
    scanning the tracker sees the shape of the pattern without reading every
    headline in the group."""
    outlets = sorted({s.get("outlet") for s in stories if s.get("outlet")})
    seen_dates = sorted(s.get("first_seen") for s in stories if s.get("first_seen"))
    since = seen_dates[0] if seen_dates else None

    theme_counts = {}
    for s in stories:
        _, blurb = classify_angle(s.get("title", ""))
        theme_counts[blurb] = theme_counts.get(blurb, 0) + 1
    top_themes = sorted(theme_counts.items(), key=lambda kv: kv[1], reverse=True)[:2]

    bits = [f"{len(stories)} stories"]
    if since:
        bits.append(f"tracked since {since}")
    if outlets:
        bits.append(f"across {len(outlets)} outlet{'s' if len(outlets) != 1 else ''}")
    lead = " ".join(bits) + "."
    theme_line = " ".join(f"{n}× {blurb}" for blurb, n in top_themes)
    latest = stories[0]
    latest_line = (f'Most recent: “{latest.get("title", "")}” '
                   f'({latest.get("outlet", "")}, {latest.get("first_seen", "")}).')
    return " ".join(x for x in (lead, theme_line, latest_line) if x)


# ── Place hints ──────────────────────────────────────────────────────────── #
# The gazetteer only knows places a registry already tracks, so a headline
# about "Hudspeth County residents" or "Evansville City Council" fell into a
# state-wide or national catch-all. These patterns read the place straight
# off the headline. They only ever regroup the story tracker: a hinted place
# never sets a story's `locality`, so it cannot create a community page or
# reach a state page. Promotion to a real locality stays a human step
# (scripts/scan_locality_candidates.py).
_NAME_TOKEN = r"(?:St\.|Mt\.|[A-Z][a-zA-Z'’]+)"
_HINT_STRONG = re.compile(
    rf"((?:{_NAME_TOKEN}[ -]){{1,3}})(County|Parish|Township|Twp\.?|Borough|Co\.)(?=\W|$)")
_HINT_BODY = re.compile(
    rf"((?:{_NAME_TOKEN}[ -]){{1,3}})(City Council|Town Council|Township Board|"
    r"Board of Supervisors|Planning Commission|city council|town council|council|"
    r"commissioners|supervisors|planning commission|zoning board|"
    r"residents|voters|officials|mayor|neighbors)\b")
_HINT_KIND = {"County": "County", "Co.": "County", "Parish": "Parish",
              "Township": "Township", "Twp": "Township", "Twp.": "Township",
              "Borough": "Borough"}
# One-word "places" that are really an adjective, a company or a whole state.
_HINT_STOP = _STATE_NAMES_LOWER | {a.lower() for a in STATE_PUCS_DF["abbrev"]} | {
    "us", "u.s.", "usa", "american", "america", "local", "rural", "area",
    "city", "county", "town", "township", "state", "some", "many", "most",
    "more", "angry", "concerned", "nearby", "the", "as", "and", "but", "why",
    "how", "when", "where", "what", "after", "before", "data", "center",
    "centers", "ai", "meta", "google", "amazon", "microsoft", "openai",
    "oracle", "musk", "xai", "gop", "republican", "democratic", "democrat",
    "black", "latino", "tribal", "native", "indigenous", "valley", "north",
    "south", "east", "west", "northern", "southern", "eastern", "western",
    "central", "southside", "northside", "va.", "n.j.", "ga.", "pa.", "fla.",
    "calif.", "mich.", "wis.", "ind.", "ill.", "ariz.", "tenn.", "okla.",
    "new", "top", "former", "election", "county's", "senior", "federal",
    "school", "hundreds", "dozens", "thousands", "these", "those", "their",
    "our", "your", "his", "her", "two", "three", "four", "five", "six",
    "seven", "eight", "nine", "ten", "another", "one", "big", "small",
    "large", "giant", "massive", "proposed", "planned", "future", "next",
    "data-center", "trump", "biden", "utility", "energy", "power", "water",
    "tech", "midwest", "midwestern", "appalachian", "coastal", "suburban",
    "island", "lake", "river", "mountain", "mexico", "york", "jersey",
    "hampshire", "carolina", "dakota", "virginia", "england", "ohioans", "texans", "georgians",
    "virginians", "hoosiers", "arizonans", "michiganders", "wisconsinites",
}


def _hint_candidates(title):
    """[(name_tokens, kind_or_None), ...] read off one headline; the strong
    forms (County/Parish/Township/Borough) are tried before the weak ones
    ("Buxton voters"), since "Hudspeth County residents" is both."""
    t = title or ""
    m = _HINT_STRONG.search(t)
    if m:
        return re.split(r"[ ]", m.group(1).strip()), _HINT_KIND[m.group(2)]
    m = _HINT_BODY.search(t)
    if m:
        return re.split(r"[ ]", m.group(1).strip()), None
    return None, None


def _hint_name(tokens, kind):
    return " ".join(tokens) + (f" {kind}" if kind else "")


def place_hints(stories):
    """{id(story): place name} for the stories whose headline names a place.

    A headline in title case offers no boundary between the place and the
    word before it ("Large Dauphin County data center"), so the name's
    length is settled across the archive rather than per headline: the
    one-word name is kept unless the longer form turns up nearly as often
    ("Eau Claire County" 6 times against "Claire County" 6)."""
    found = []
    counts = {}
    for s in stories:
        tokens, kind = _hint_candidates(s.get("title", ""))
        if not tokens:
            continue
        found.append((s, tokens, kind))
        for k in range(1, len(tokens) + 1):
            name = _hint_name(tokens[-k:], kind)
            counts[name] = counts.get(name, 0) + 1
    out = {}
    for s, tokens, kind in found:
        k = 1
        while k < len(tokens):
            longer = counts[_hint_name(tokens[-(k + 1):], kind)]
            if longer >= 2 and longer >= 0.7 * counts[_hint_name(tokens[-k:], kind)]:
                k += 1
            else:
                break
        chosen = tokens[-k:]
        if chosen[0].lower().strip("’'") in _HINT_STOP or (
                k == 1 and len(chosen[0]) < 4):
            continue
        if chosen[-1].lower() == "city" and k == 1:
            continue
        out[id(s)] = _hint_name(chosen, kind)
    return out


# Headlines about another country. Without this they sat among the "National
# & industry" topics, where a reader takes them for U.S. coverage.
_INTERNATIONAL = re.compile(
    r"\b(India|Indian|Indonesia|China|Chinese|Japan|Korea|Ireland|Irish|"
    r"Dublin|UK|U\.K\.|Britain|British|England|Scotland|Wales|London|"
    r"Canada|Canadian|Alberta|Ontario|Quebec|Mexico|Mexican|Querétaro|"
    r"Queretaro|Brazil|Chile|Uruguay|Argentina|Germany|German|France|French|"
    r"Spain|Spanish|Netherlands|Dutch|Amsterdam|Sweden|Norway|Denmark|"
    r"Finland|Europe|European|EU|Australia|Australian|New Zealand|Singapore|"
    r"Malaysia|Johor|Thailand|Vietnam|Philippines|Saudi|UAE|Dubai|Abu Dhabi|"
    r"Qatar|Israel|Africa|African|Kenya|Nigeria|Ukraine|Russia|Italy|"
    r"Portugal|Poland|Taiwan|Pakistan)\b")


def is_international(title):
    cleaned = (title or "").replace("New Mexico", " ")
    return bool(_INTERNATIONAL.search(cleaned))


def _dedupe_key(title):
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def collapse_duplicates(stories):
    """[(story, [other outlets]), ...] — a wire or chain story syndicated to
    forty mastheads is one story, shown once with the others counted. Order
    follows the input; the first copy seen is the one kept."""
    out, index = [], {}
    for s in stories:
        key = _dedupe_key(s.get("title", ""))
        if key and key in index:
            others = out[index[key]][1]
            outlet = s.get("outlet")
            if outlet and outlet != out[index[key]][0].get("outlet") and outlet not in others:
                others.append(outlet)
            continue
        index[key] = len(out)
        out.append((s, []))
    return out


# A hinted place needs this many headlines before it gets its own group;
# below that the story stays in its state or topic bucket.
MIN_FOR_PLACE_GROUP = 3


def effective_state(s):
    """The state a story groups under. The stored tag is set at ingest from
    the headline *and the outlet name*, and for state-scoped feeds from the
    query that found it, so it is wrong in two known ways: a headline about
    West Virginia tagged VA, and anything from the Washington Examiner
    tagged WA. A state the headline itself names always wins."""
    tag = s.get("state")
    named = guess_state(s.get("title", ""))
    if named:
        return named
    if tag == "WA" and "washington" in (s.get("outlet") or "").lower():
        return None
    return tag


def _fallback_group(s, st):
    """(key, label, statewide) for a story with no tracked or hinted place."""
    title = s.get("title", "")
    tkey, tlabel = classify_topic(title)
    if st:
        if is_statewide(title):
            return f"statewide|{st}", f"{st} — State policy & politics", True
        return f"state:{st}:{tkey}", f"{st} — {tlabel}", False
    if is_international(title):
        return "international", "International", False
    return f"topic:{tkey}", f"National & industry — {tlabel}", False


def group_stories(stories, min_for_summary=4):
    """Groups persisted story dicts (each with title/outlet/link/published/
    published_iso/first_seen/locality/state) by place, then by topic.
    Returns a list sorted by story count (most-covered first), then
    most-recent. Each group carries `summary` (str) once it has
    `min_for_summary`+ stories, else None.

    Four kinds of group, in the order a story is tried against them:
    a tracked locality (`locality` set — the only kind that feeds community
    pages); a place read off the headline (`auto_place` set, `locality`
    None); a state bucket, either state policy or one topic; and, for a
    headline naming no U.S. place at all, a national topic or International.
    """
    hints = place_hints([s for s in stories if not s.get("locality")])
    eff = {id(s): effective_state(s) for s in stories if not s.get("locality")}
    by_name = {}
    for s in stories:
        name = hints.get(id(s))
        if name:
            by_name.setdefault(name, []).append(s)
    hinted = {}
    for name, members in by_name.items():
        # A hinted place gets a state only when a headline about it names
        # one. The stored tag (inherited from whichever feed found the
        # story) put Santa Clara County in Virginia and Chelan County in
        # New Jersey, and an outlet's home state fails at every border:
        # Memphis stations cover Southaven, MS. No state is the honest
        # label when no headline says.
        own = {id(s): guess_state(s.get("title", "")) for s in members}
        votes = {}
        for st in own.values():
            if st:
                votes[st] = votes.get(st, 0) + 1
        top = max(votes.items(), key=lambda kv: kv[1]) if votes else None
        default = top[0] if top and top[1] >= 0.7 * sum(votes.values()) else None
        for s in members:
            st = own[id(s)] or default
            if votes and not st:
                continue        # contested name, and this headline can't say
            hinted.setdefault((name, st), []).append(s)
    placed = {id(s): key for key, members in hinted.items()
              if len(members) >= MIN_FOR_PLACE_GROUP for s in members}

    groups = {}
    for s in stories:
        loc, st = s.get("locality"), s.get("state")
        auto = None
        if loc and st:
            key, label, sw = group_key_for(loc, st), group_label_for(loc, st), False
        elif id(s) in placed:
            auto, st = placed[id(s)]
            key = f"place:{auto}|{st or ''}"
            label = f"{auto}, {st}" if st else auto
            sw = False
        else:
            st = eff[id(s)]
            key, label, sw = _fallback_group(s, st)
        g = groups.setdefault(key, {
            "key": key,
            "locality": loc if (loc and st) else None,
            "state": st,
            "statewide": sw,
            "auto_place": auto,
            "label": label,
            "stories": [],
        })
        g["stories"].append(s)

    out = []
    for g in groups.values():
        g["stories"].sort(
            key=lambda s: s.get("published_iso") or s.get("published") or "",
            reverse=True)
        g["count"] = len(g["stories"])
        firsts = [s.get("first_seen") for s in g["stories"] if s.get("first_seen")]
        g["first_seen"] = min(firsts) if firsts else None
        g["summary"] = (summarize_group(g["stories"])
                        if g["count"] >= min_for_summary else None)
        out.append(g)

    out.sort(key=lambda g: (g["count"],
                            g["stories"][0].get("published_iso", "") if g["stories"] else ""),
             reverse=True)
    return out
