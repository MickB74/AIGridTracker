"""Data visuals for the static site — rows in, HTML out.

Four components, each a pure function over plain dicts so `build_site.py`
stays the only place that knows about registries, slugs and page chrome:

  mora_wave()        animated map of moratorium actions on real state outlines
  project_lanes()    how decided project fights ended, and how long they ran
  operator_matrix()  which operators have tracked projects in which states
  news_heat()        archived headlines by state and week

Rules these follow (the same ones the rest of the site does):

* No network, no dependencies, no framework. Markup is rendered here; the
  only scripts are a shared tooltip and the map's playback.
* Every figure states its denominator and what it leaves out. A chart is the
  easiest place on a page to overstate the data.
* Colour does one job per chart and never carries identity alone: groups are
  labelled, counts are printed, and each chart sits beside the table or list
  that holds the same rows.
* Series colours are the validated categorical slots (blue, orange, aqua,
  yellow) stepped separately for the dark and light surfaces — not the
  site's accent teal/amber, which fail the lightness band as chart fills.
"""
import datetime as _dt
import functools
import html
import json
import math
import re
from collections import Counter, defaultdict

from src.us_map_data import US_MAP_PATHS, US_MAP_LABELS, US_MAP_VIEWBOX

esc = html.escape

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _has(v):
    """True for a real value; False for None, NaN and blank strings."""
    if v is None:
        return False
    if isinstance(v, float) and math.isnan(v):
        return False
    return str(v).strip() not in ("", "nan", "None", "NaT")


def _fmt_day(iso):
    y, m, d = int(iso[:4]), int(iso[5:7]), int(iso[8:10])
    return f"{_MONTHS[m - 1]} {d}, {y}"


def _fmt_month(ym):
    return f"{_MONTHS[int(ym[5:7]) - 1]} {ym[:4]}"


# ── Shared chrome ───────────────────────────────────────────────────────────

BASE_CSS = """
.gwv { --s1:#338ced; --s2:#e76624; --s3:#00a888; --s4:#d28e05; --ctx:#6b7689;
  --on-fill:#fff; border:1px solid var(--rule); border-radius:14px;
  background:var(--card); padding:18px 18px 14px; margin:0 0 10px; }
:root[data-theme="light"] .gwv { --s1:#257de0; --s2:#f47230; --s3:#00b894;
  --s4:#f2a600; --ctx:#8a93a3; }
@media (prefers-color-scheme:light) {
  :root:not([data-theme="dark"]) .gwv { --s1:#257de0; --s2:#f47230;
    --s3:#00b894; --s4:#f2a600; --ctx:#8a93a3; } }
.gwv-top { display:flex; flex-wrap:wrap; gap:14px 28px; align-items:flex-end;
  justify-content:space-between; margin-bottom:14px; }
.gwv-hero { font-size:54px; font-weight:650; line-height:1;
  letter-spacing:-.02em; color:var(--ink); }
.gwv-sub { color:var(--muted); font-size:13.5px; margin-top:6px;
  max-width:60ch; }
.gwv-legend { display:flex; flex-wrap:wrap; gap:6px 16px; font-size:12.5px;
  color:var(--muted); align-items:center; }
.gwv-legend span { display:inline-flex; align-items:center; gap:6px; }
.gwv-legend i { width:10px; height:10px; border-radius:3px;
  display:inline-block; background:var(--c); }
.gwv-legend b { color:var(--ink); font-weight:600;
  font-variant-numeric:tabular-nums; }
.gwv-note { color:var(--muted); font-size:12.5px; margin:10px 0 0; }
.gwv-tip { position:fixed; z-index:60; pointer-events:none; left:0; top:0;
  background:#0b1220; color:#eaf0f7; border:1px solid rgba(255,255,255,.16);
  border-radius:8px; padding:7px 10px; font-size:12.5px; line-height:1.35;
  max-width:280px; box-shadow:0 8px 24px rgba(0,0,0,.35); opacity:0;
  transition:opacity .08s; }
.gwv-tip b { display:block; font-size:13.5px; }
.gwv-tip span { color:#b7c2d3; }
@media print { .gwv-tip, .gwv-controls { display:none !important; } }
"""

# One tooltip for every chart on the page. Text goes in via textContent —
# locality and project names are registry data, not markup.
TIP_JS = """
(function(){
  if (window.gwvShow) return;
  var tip = document.createElement('div');
  tip.className = 'gwv-tip'; tip.setAttribute('role', 'status');
  tip.appendChild(document.createElement('b'));
  tip.appendChild(document.createElement('span'));
  document.body.appendChild(tip);
  window.gwvShow = function(head, body, x, y){
    tip.firstChild.textContent = head; tip.lastChild.textContent = body || '';
    tip.style.opacity = 1;
    var w = tip.offsetWidth, h = tip.offsetHeight;
    var L = Math.min(window.innerWidth - w - 8, Math.max(8, x + 14));
    var T = y - h - 12; if (T < 8) T = y + 18;
    tip.style.left = L + 'px'; tip.style.top = T + 'px';
  };
  window.gwvHide = function(){ tip.style.opacity = 0; };
  function parts(el){ var p = el.getAttribute('data-t').split('|');
    return [p[0], p.slice(1).join('|')]; }
  document.addEventListener('pointerover', function(e){
    var el = e.target.closest && e.target.closest('[data-t]'); if (!el) return;
    var p = parts(el); gwvShow(p[0], p[1], e.clientX, e.clientY); });
  document.addEventListener('pointerout', function(e){
    if (e.target.closest && e.target.closest('[data-t]')) gwvHide(); });
  document.addEventListener('focusin', function(e){
    var el = e.target.closest && e.target.closest('[data-t]'); if (!el) return;
    var r = el.getBoundingClientRect(), p = parts(el);
    gwvShow(p[0], p[1], r.left + r.width / 2, r.top); });
  document.addEventListener('focusout', gwvHide);
})();
"""


def _chrome():
    return f"<style>{BASE_CSS}</style><script>{TIP_JS}</script>"


# ── Map geometry ────────────────────────────────────────────────────────────
#
# US_MAP_PATHS (from @svg-maps/usa) is drawn in d3's Albers USA projection.
# The constants below were fitted by least squares to sixteen straight-line
# state corners (WY, CO, ND, KS, NM, UT, SD, NE) and checked against points
# the fit never saw: the Maine, south Texas and Key West extremes land within
# 3 px on a 1,028 px wide map. That is what lets a real lat/lon sit on a real
# state outline instead of on a bounding-box scatter.

_ALB_N = (math.sin(math.radians(29.5)) + math.sin(math.radians(45.5))) / 2
_ALB_C = math.cos(math.radians(29.5)) ** 2 + 2 * _ALB_N * math.sin(math.radians(29.5))
_ALB_K, _ALB_TX, _ALB_TY = 1278.602, 764.619, -1339.454


def project(lat, lon):
    """Lower-48 lat/lon → map coordinates in US_MAP_VIEWBOX space."""
    rho = math.sqrt(_ALB_C - 2 * _ALB_N * math.sin(math.radians(lat))) / _ALB_N
    th = _ALB_N * math.radians(lon + 96)
    return (_ALB_K * rho * math.sin(th) + _ALB_TX,
            _ALB_K * rho * math.cos(th) + _ALB_TY)


def _parse_path(d):
    toks = re.findall(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?", d)
    i, x, y, rings, cur, cmd = 0, 0.0, 0.0, [], None, None
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd in "zZ":
                if cur:
                    x, y = cur[0]
                continue
        if cmd in "Mm":
            a, b = float(toks[i]), float(toks[i + 1])
            i += 2
            x, y = (a, b) if cmd == "M" else (x + a, y + b)
            cur = [(x, y)]
            rings.append(cur)
            cmd = "L" if cmd == "M" else "l"
        elif cmd in "Ll":
            a, b = float(toks[i]), float(toks[i + 1])
            i += 2
            x, y = (a, b) if cmd == "L" else (x + a, y + b)
            cur.append((x, y))
        elif cmd in "Hh":
            a = float(toks[i])
            i += 1
            x = a if cmd == "H" else x + a
            cur.append((x, y))
        elif cmd in "Vv":
            a = float(toks[i])
            i += 1
            y = a if cmd == "V" else y + a
            cur.append((x, y))
        else:
            raise ValueError(f"unsupported path command {cmd!r}")
    return rings


def _simplify(pts, tol):
    """Douglas–Peucker, iterative. The source paths are densified — long
    straight borders arrive as hundreds of collinear points."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        seg = dx * dx + dy * dy
        best, idx = 0.0, None
        for k in range(a + 1, b):
            px, py = pts[k]
            if seg == 0:
                dist = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / seg))
                dist = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if dist > best:
                best, idx = dist, k
        if idx is not None and best > tol * tol:
            keep[idx] = True
            stack.append((a, idx))
            stack.append((idx, b))
    return [p for p, k in zip(pts, keep) if k]


@functools.lru_cache(maxsize=1)
def state_paths(tol=0.7):
    """{abbr: compact path} — the 140 KB of source geometry cut to about a
    fifth, with sub-pixel islands dropped."""
    out = {}
    for abbr, d in US_MAP_PATHS.items():
        parts = []
        for ring in _parse_path(d):
            xs = [p[0] for p in ring]
            ys = [p[1] for p in ring]
            if max(xs) - min(xs) < 1.6 and max(ys) - min(ys) < 1.6:
                continue
            # Split a closed ring at its farthest point so the simplifier
            # has a real chord to measure against.
            far = max(range(len(ring)),
                      key=lambda k: (ring[k][0] - ring[0][0]) ** 2
                      + (ring[k][1] - ring[0][1]) ** 2)
            pts = _simplify(ring[:far + 1], tol) + _simplify(ring[far:], tol)[1:]
            if len(pts) < 3:
                continue
            parts.append("M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
        if parts:
            out[abbr] = "".join(parts)
    return out


# ── 1. The moratorium wave ──────────────────────────────────────────────────

_WAVE_CATS = ["In force", "Proposed or under review", "Lapsed, rejected or withdrawn"]


def _wave_cat(status):
    if status == "Enacted":
        return 0
    if status in ("Proposed", "Under Review"):
        return 1
    return 2


_WAVE_CSS = """
.gwv-wave { background:#0b1220; border-color:#22304a; color:#eaf0f7;
  --s2:#e76624; --s3:#00a888; --ctx:#6b7689; --ink:#eaf0f7; --muted:#93a1b5; }
:root[data-theme="light"] .gwv.gwv-wave { --s2:#e76624; --s3:#00a888; --ctx:#6b7689; }
@media (prefers-color-scheme:light) {
  :root:not([data-theme="dark"]) .gwv.gwv-wave { --s2:#e76624; --s3:#00a888;
    --ctx:#6b7689; } }
.gwv-wave svg { width:100%; height:auto; display:block; touch-action:pan-y; }
.gwv-wave .st path { fill:#131e33; stroke:#2b3c5c; stroke-width:.8;
  transition:fill .12s; }
.gwv-wave .st a:hover path, .gwv-wave .st a:focus path { fill:#1b2a47; }
.gwv-wave .st path.sw0 { stroke:var(--s3); stroke-width:1.8; }
.gwv-wave .st path.sw1 { stroke:var(--s2); stroke-width:1.8;
  stroke-dasharray:4 3; }
.gwv-wave .gwv-dots circle { stroke:#0b1220; stroke-width:.7;
  pointer-events:none; transform-box:fill-box; transform-origin:center; }
.gwv-wave .c0 { fill:var(--s3); }
.gwv-wave .c1 { fill:#0b1220; stroke:var(--s2) !important;
  stroke-width:1.5 !important; }
.gwv-wave .c2 { fill:var(--ctx); opacity:.75; }
.gwv-wave circle.hv { stroke:#fff !important; stroke-width:1.6 !important; }
.gwv-wave circle.pop { animation:gwvPop .7s ease-out; }
@keyframes gwvPop { 0% { transform:scale(4.5); opacity:.15; }
  60% { transform:scale(1.5); opacity:1; } 100% { transform:scale(1); } }
@media (prefers-reduced-motion:reduce) { .gwv-wave circle.pop { animation:none; } }
.gwv-wave .gwv-legend i.ring { background:transparent; border:2px solid var(--c);
  border-radius:50%; box-sizing:border-box; }
.gwv-wave .gwv-legend i.dot { border-radius:50%; }
.gwv-wave .gwv-legend i.line { width:16px; height:0; border-radius:0;
  border-top:2px solid var(--c); background:none; }
.gwv-controls { display:flex; gap:10px; align-items:center; flex:1 1 280px;
  max-width:460px; }
.gwv-controls button { background:var(--s3); color:#04211b; border:0;
  border-radius:999px; padding:8px 16px; font:600 13.5px system-ui,sans-serif;
  cursor:pointer; min-width:92px; }
.gwv-controls button:focus-visible { outline:2px solid #fff; outline-offset:2px; }
.gwv-controls input[type=range] { flex:1; accent-color:var(--s3); min-width:120px; }
"""

_WAVE_JS = """
(function(){
  var root = document.getElementById('gwv-wave'); if (!root) return;
  var D = JSON.parse(document.getElementById('gwv-wave-data').textContent);
  var svg = root.querySelector('svg'), g = svg.querySelector('.gwv-dots');
  var NS = 'http://www.w3.org/2000/svg', M = D.months, LAST = M.length;
  var hero = root.querySelector('.gwv-hero'), sub = root.querySelector('.gwv-when');
  var counts = root.querySelectorAll('.gwv-legend b[data-c]');
  var btn = root.querySelector('button'), rng = root.querySelector('input');
  var MN = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  function fr(d){ return d[3] < 0 ? LAST : d[3]; }
  var els = D.dots.map(function(d){
    var c = document.createElementNS(NS, 'circle');
    c.setAttribute('cx', d[0]); c.setAttribute('cy', d[1]);
    c.setAttribute('class', 'c' + d[2]); g.appendChild(c); return c; });
  // Radii are in map units, so a phone-width map would shrink a dot to about
  // a pixel. Hold every dot near 2 px on screen.
  function size(){
    var k = 1028 / (svg.clientWidth || 1028), lo = 1.7 * k;
    for (var i = 0; i < els.length; i++)
      els[i].setAttribute('r', Math.max(D.dots[i][2] === 2 ? 2.9 : 3.7,
        D.dots[i][2] === 2 ? lo * .8 : lo).toFixed(1));
  }
  size(); window.addEventListener('resize', size);
  var cur = LAST, timer = null, shown = [];
  function label(f){
    if (f >= LAST) return 'local actions tracked to date' +
      (D.undated ? ', including ' + D.undated + ' with no month on record' : '');
    var ym = M[f];
    return 'local actions dated ' + (f === 0 ? 'up to ' : 'through ') +
      MN[+ym.slice(5) - 1] + ' ' + ym.slice(0, 4);
  }
  function render(f, animate){
    var n = [0, 0, 0], tot = 0; shown = [];
    for (var i = 0; i < els.length; i++){
      var d = D.dots[i], on = fr(d) <= f;
      els[i].style.display = on ? '' : 'none';
      els[i].setAttribute('class', 'c' + d[2] +
        (on && animate && fr(d) === f ? ' pop' : ''));
      if (on){ n[d[2]]++; tot++; shown.push(i); }
    }
    hero.textContent = tot.toLocaleString('en-US'); sub.textContent = label(f);
    for (var k = 0; k < counts.length; k++)
      counts[k].textContent = n[+counts[k].getAttribute('data-c')];
    rng.value = f; cur = f;
    rng.setAttribute('aria-valuetext', f >= LAST ? 'All' : M[f]);
  }
  function stop(){ if (timer){ clearInterval(timer); timer = null; }
    btn.textContent = cur >= LAST ? 'Replay' : 'Play'; }
  function play(){
    if (timer) return stop();
    if (cur >= LAST) render(0, true);
    btn.textContent = 'Pause';
    timer = setInterval(function(){
      if (cur >= LAST) return stop();
      render(cur + 1, true); if (cur >= LAST) stop(); }, 520);
  }
  btn.addEventListener('click', play);
  rng.addEventListener('input', function(){ stop(); render(+rng.value, false); stop(); });
  render(LAST, false); btn.textContent = 'Play';

  var still = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!still && 'IntersectionObserver' in window){
    var io = new IntersectionObserver(function(en){
      if (en[0].isIntersecting){ io.disconnect(); play(); } }, {threshold: .55});
    io.observe(svg);
  }

  // Nearest-point hover: a 3 px dot is not a hit target, the pointer only
  // has to be closest.
  var hv = -1, armed = -1;
  function nearest(e){
    var m = svg.getScreenCTM(); if (!m) return -1;
    var p = svg.createSVGPoint(); p.x = e.clientX; p.y = e.clientY;
    p = p.matrixTransform(m.inverse());
    var reach = 14 / m.a, best = reach * reach, idx = -1;
    for (var k = 0; k < shown.length; k++){
      var d = D.dots[shown[k]], dx = d[0] - p.x, dy = d[1] - p.y, q = dx*dx + dy*dy;
      if (q < best){ best = q; idx = shown[k]; }
    }
    return idx;
  }
  function point(e){
    var i = nearest(e);
    if (hv >= 0 && hv !== i) els[hv].classList.remove('hv');
    hv = i;
    if (i >= 0){
      var d = D.dots[i]; els[i].classList.add('hv');
      gwvShow(d[4], D.status[d[5]] + ' \u00b7 ' + d[6], e.clientX, e.clientY);
      svg.style.cursor = 'pointer';
      return;
    }
    svg.style.cursor = '';
    var a = e.target.closest && e.target.closest('[data-s]');
    if (a){ var s = a.getAttribute('data-s').split('|');
      gwvShow(s[0], s[1], e.clientX, e.clientY); } else gwvHide();
  }
  svg.addEventListener('pointermove', point);
  svg.addEventListener('pointerleave', function(){
    if (hv >= 0) els[hv].classList.remove('hv'); hv = -1; gwvHide(); });
  svg.addEventListener('click', function(e){
    var i = nearest(e); if (i < 0) return;
    e.preventDefault();
    // Touch has no hover: the first tap names the place, the second opens it.
    if (e.pointerType === 'touch' && armed !== i){ armed = i; point(e); return; }
    window.location.href = D.base + D.dots[i][7];
  });
})();
"""


def mora_wave(rows, state_names, state_href, community_href, base=""):
    """Animated map of moratorium actions.

    `rows`: dicts with locality, state, level, lat, lon, status (the derived
    effective status), date, precision, when. `state_names`: {abbr: name}.
    `state_href(abbr)` returns a page path relative to the page this renders
    on; `community_href(locality, state)` returns the part after `base`, so
    the shared prefix is stored once rather than on every point.

    Only day- and month-precision dates animate. A row whose source gives
    just a year (or nothing) joins on the last frame and is counted in the
    caption — putting it on "January" would invent a surge.
    """
    local = [r for r in rows if r.get("level") != "State"
             and _has(r.get("lat")) and _has(r.get("lon"))]
    if not local:
        return ""
    dated = sorted(str(r["date"])[:7] for r in local
                   if _has(r.get("date")) and r.get("precision") in ("day", "month"))
    months, start = [], None
    if dated:
        # Start where the wave starts: the long thin tail before it (under
        # 4% of rows) is preloaded on the first frame, labelled "up to".
        start = dated[min(len(dated) - 1, int(len(dated) * 0.04))]
        y, m = int(start[:4]), int(start[5:7])
        end = dated[-1]
        while f"{y:04d}-{m:02d}" <= end:
            months.append(f"{y:04d}-{m:02d}")
            m += 1
            if m == 13:
                y, m = y + 1, 1
    idx = {ym: i for i, ym in enumerate(months)}

    dots, undated, inset, statuses = [], 0, Counter(), []
    for r in local:
        st = str(r["state"])
        if st in ("AK", "HI"):
            # The insets are not in the lower-48 projection; park these on
            # the inset's label point and say so in the caption.
            lx, ly = US_MAP_LABELS.get(st, (0, 0))
            x, y = lx + 9 * inset[st], ly - 16
            inset[st] += 1
        else:
            x, y = project(float(r["lat"]), float(r["lon"]))
        if _has(r.get("date")) and r.get("precision") in ("day", "month"):
            ym = str(r["date"])[:7]
            f = idx.get(ym, 0 if ym < months[0] else len(months) - 1)
        else:
            f, undated = -1, undated + 1
        status = str(r.get("status") or "")
        when = str(r["when"]) if _has(r.get("when")) else "date not recorded"
        if status not in statuses:
            statuses.append(status)
        dots.append([round(x, 1), round(y, 1), _wave_cat(status), f,
                     f"{r['locality']}, {st}", statuses.index(status), when,
                     community_href(r["locality"], st)])
    # Quiet marks first so the in-force dots are never buried.
    dots.sort(key=lambda d: (-d[2], d[3] if d[3] >= 0 else 10 ** 6))

    per_state = Counter(str(r["state"]) for r in rows)
    statewide = defaultdict(list)
    for r in rows:
        if r.get("level") == "State":
            statewide[str(r["state"])].append(str(r.get("status") or ""))
    paths = []
    for abbr, d in state_paths().items():
        name = state_names.get(abbr, abbr)
        n = per_state.get(abbr, 0)
        cls, extra = "", ""
        if abbr in statewide:
            sw = statewide[abbr]
            cls = ' class="sw0"' if "Enacted" in sw else (
                ' class="sw1"' if any(_wave_cat(s) == 1 for s in sw) else "")
            extra = " · statewide: " + ", ".join(sorted(set(sw))).lower()
        tip = f"{name}|{n} tracked action{'s' if n != 1 else ''}{extra}"
        paths.append(f'<a href="{esc(state_href(abbr))}" data-s="{esc(tip)}" '
                     f'aria-label="{esc(name)}: {n} tracked actions">'
                     f'<path d="{d}"{cls}/></a>')
    # Statewide outlines last, so a shared border never paints over them.
    paths.sort(key=lambda p: 'class="sw' in p)

    n_cat = Counter(d[2] for d in dots)
    data = json.dumps({"months": months, "dots": dots, "undated": undated,
                       "base": base, "status": statuses}, separators=(",", ":"), ensure_ascii=False)
    data = data.replace("</", "<\\/")
    legend = "".join(
        f'<span><i class="{shape}" style="--c:var({var})"></i>{esc(lbl)} '
        f'<b data-c="{i}">{n_cat.get(i, 0)}</b></span>'
        for i, (lbl, var, shape) in enumerate([
            (_WAVE_CATS[0], "--s3", "dot"), (_WAVE_CATS[1], "--s2", "ring"),
            (_WAVE_CATS[2], "--ctx", "dot")]))
    n_sw = len(statewide)
    if n_sw:
        legend += ('<span><i class="line" style="--c:var(--s3)"></i>'
                   f'State outlined: statewide action ({n_sw})</span>')
    inset_note = (" Alaska and Hawaii points sit on their inset, not at true "
                  "coordinates." if inset else "")
    undated_note = (
        f" {undated} action{'s' if undated != 1 else ''} whose source gives "
        f"only a year, or no date, join on the last frame rather than being "
        f"assigned a month." if undated else "")
    span = (f"{_fmt_month(months[0])} to {_fmt_month(months[-1])}"
            if months else "")
    return f"""{_chrome()}<style>{_WAVE_CSS}</style>
<div class="gwv gwv-wave" id="gwv-wave">
  <div class="gwv-top">
    <div>
      <div class="gwv-hero">{len(dots):,}</div>
      <div class="gwv-sub gwv-when">local actions tracked to date</div>
    </div>
    <div class="gwv-controls">
      <button type="button">Play</button>
      <input type="range" min="0" max="{len(months)}" value="{len(months)}"
        step="1" aria-label="Month shown on the map, {esc(span)}">
    </div>
  </div>
  <svg viewBox="{US_MAP_VIEWBOX}" role="img" aria-label="Map of the United
    States with one point per tracked local data center moratorium action,
    {len(dots)} in all, appearing month by month from {esc(span)}. The table
    below lists every row.">
    <g class="st">{"".join(paths)}</g>
    <g class="gwv-dots"></g>
  </svg>
  <div class="gwv-legend" style="margin-top:10px">{legend}</div>
  <p class="gwv-note">Each point is one city, county or township action at
  its own coordinates, colored by its status <em>today</em> and appearing in
  the month it is dated. Hover or tap a point for the place; click through
  for its community page.{undated_note}{inset_note}</p>
  <noscript><p class="gwv-note">The points are drawn by a script. Every row
  is in the table below.</p></noscript>
</div>
<script type="application/json" id="gwv-wave-data">{data}</script>
<script>{_WAVE_JS}</script>"""


# ── 2. Project fights and how they ended ────────────────────────────────────

_OUTCOMES = [
    # key, label, css var, ink inside the fill
    ("approved", "Approved", "--s1", "#fff"),
    ("denied", "Denied", "--s2", "#fff"),
    ("withdrawn", "Withdrawn", "--s3", "#fff"),
    ("moratorium", "Halted by a moratorium", "--s4", "#0b0b0b"),
]

_LANES_CSS = """
.gwv-seg { display:flex; gap:2px; height:28px; margin:4px 0 8px; }
.gwv-seg div { background:var(--c); border-radius:4px; min-width:3px;
  color:var(--on); font:600 12.5px/28px system-ui,sans-serif;
  padding-left:8px; white-space:nowrap; overflow:visible; }
.gwv-lanes .ln-axis, .gwv-lanes .ln-row { display:grid;
  grid-template-columns:minmax(150px,250px) 1fr; gap:0 14px; align-items:center; }
.gwv-lanes .ln-axis { margin-top:16px; font-size:11.5px; color:var(--muted);
  font-variant-numeric:tabular-nums; }
.gwv-lanes .ln-axis div { position:relative; height:16px; }
.gwv-lanes .ln-axis span { position:absolute; transform:translateX(-50%); }
.gwv-lanes .ln-axis span:first-child { transform:none; }
.gwv-lanes h3 { font-size:13.5px; margin:16px 0 4px; display:flex; gap:8px;
  align-items:center; }
.gwv-lanes h3 i { width:10px; height:10px; border-radius:3px; background:var(--c); }
.gwv-lanes h3 span { color:var(--muted); font-weight:400; }
.gwv-lanes .ln-row { min-height:24px; }
.gwv-lanes .ln-l { font-size:12.5px; color:var(--ink); text-decoration:none;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.gwv-lanes .ln-l:hover { text-decoration:underline; }
.gwv-lanes .ln-l span { color:var(--muted); }
.gwv-lanes .ln-t { position:relative; height:24px;
  background:linear-gradient(to right, var(--rule) 1px, transparent 1px)
    0 0 / var(--yr) 100%; border-right:1px solid var(--rule); }
.gwv-lanes .ln-bar { position:absolute; top:11px; height:2px; background:var(--c);
  opacity:.55; border-radius:1px; }
.gwv-lanes .ln-bar.clip { background:linear-gradient(to right, transparent,
  var(--c) 28px); }
.gwv-lanes .ev, .gwv-lanes .end { position:absolute; top:50%; border-radius:50%;
  background:var(--c); box-shadow:0 0 0 2px var(--card);
  transform:translate(-50%,-50%); }
.gwv-lanes .ev { width:8px; height:8px; opacity:.7; }
.gwv-lanes .end { width:12px; height:12px; }
.gwv-lanes .ev:hover, .gwv-lanes .end:hover { opacity:1;
  box-shadow:0 0 0 2px var(--ink); }
.gwv-lanes details summary { cursor:pointer; font-size:12.5px;
  color:var(--muted); margin:4px 0; }
@media (max-width:640px) {
  .gwv-lanes .ln-axis, .gwv-lanes .ln-row { grid-template-columns:1fr; }
  .gwv-lanes .ln-axis div:first-child { display:none; }
  .gwv-lanes .ln-row { margin-top:6px; } }
"""


def project_lanes(projects, project_href, today=None, first_rows=8):
    """Decided projects as lanes on a shared time axis, grouped by outcome.

    One lane per project: a thin line from its first dated log entry to its
    decision, a dot per logged event, and a heavier end marker. Grouped
    under labelled headings, so the outcome never rests on colour alone.
    """
    today = today or _dt.date.today()
    decided = [p for p in projects if _has(p.get("outcome"))
               and p["outcome"] in {o[0] for o in _OUTCOMES}]
    if not decided:
        return ""
    d0 = _dt.date(today.year - 2, 1, 1)
    d1 = _dt.date(today.year + 1, 1, 1)
    span = (d1 - d0).days
    n_years = d1.year - d0.year

    def pct(iso):
        d = _dt.date.fromisoformat(iso[:10])
        return max(0.0, min(100.0, (d - d0).days / span * 100))

    counts = Counter(p["outcome"] for p in decided)
    total = len(decided)
    not_built = total - counts.get("approved", 0)
    undecided = len(projects) - total

    seg = "".join(
        f'<div style="flex:{counts[k]} 1 0;--c:var({var});--on:{ink}" '
        f'tabindex="0" data-t="{counts[k]} of {total}|{esc(lbl)} '
        f'({counts[k] / total:.0%})">{counts[k]}</div>'
        for k, lbl, var, ink in _OUTCOMES if counts.get(k))
    legend = "".join(
        f'<span><i style="--c:var({var})"></i>{esc(lbl)}</span>'
        for k, lbl, var, _ in _OUTCOMES if counts.get(k))

    axis = "".join(
        f'<span style="left:{i / n_years * 100:.2f}%">{d0.year + i}</span>'
        for i in range(n_years))

    groups = []
    for key, lbl, var, _ in _OUTCOMES:
        rows = []
        for p in (x for x in decided if x["outcome"] == key):
            evs = sorted((str(e["date"])[:10], str(e.get("kind") or "event"))
                         for e in (p.get("events") or []) if _has(e.get("date")))
            end = str(p["decided_date"])[:10] if _has(p.get("decided_date")) else (
                evs[-1][0] if evs else None)
            if not end:
                continue
            start = min([e[0] for e in evs] + [end])
            rows.append((end, start, evs, p))
        rows.sort(key=lambda r: r[0], reverse=True)
        if not rows:
            continue
        out = []
        for end, start, evs, p in rows:
            lo, hi = pct(start), pct(end)
            bar = ""
            if hi > lo:
                clip = " clip" if start < d0.isoformat() else ""
                bar = (f'<i class="ln-bar{clip}" style="left:{lo:.2f}%;'
                       f'width:{hi - lo:.2f}%"></i>')
            marks = "".join(
                f'<b class="ev" style="left:{pct(d):.2f}%" '
                f'data-t="{esc(k.replace("-", " ").capitalize())}|{_fmt_day(d)}"></b>'
                for d, k in evs if d != end and d >= d0.isoformat())
            days = (_dt.date.fromisoformat(end) - _dt.date.fromisoformat(start)).days
            ran = (f" · {days:,} days after the first logged event"
                   if days > 0 else "")
            marks += (f'<b class="end" style="left:{hi:.2f}%" tabindex="0" '
                      f'data-t="{esc(lbl)}|{_fmt_day(end)}{ran}"></b>')
            where = f"{p.get('locality')}, {p.get('state')}"
            out.append(
                f'<div class="ln-row"><a class="ln-l" '
                f'href="{esc(project_href(p))}" title="{esc(str(p.get("name")))} — '
                f'{esc(where)}">{esc(str(p.get("name")).strip())} '
                f'<span>{esc(where)}</span></a>'
                f'<div class="ln-t">{bar}{marks}</div></div>')
        head, rest = out[:first_rows], out[first_rows:]
        more = (f'<details><summary>Show {len(rest)} more</summary>'
                f'{"".join(rest)}</details>' if rest else "")
        groups.append(
            f'<div style="--c:var({var})"><h3><i></i>{esc(lbl)} '
            f'<span>{len(rows)}</span></h3>{"".join(head)}{more}</div>')

    return f"""{_chrome()}<style>{_LANES_CSS}</style>
<div class="gwv gwv-lanes" style="--yr:{100 / n_years:.4f}%">
  <div class="gwv-top">
    <div>
      <div class="gwv-hero">{not_built} of {total}</div>
      <div class="gwv-sub">tracked projects with a recorded outcome were
      denied, withdrawn, or halted by a moratorium. {counts.get("approved", 0)}
      were approved.</div>
    </div>
    <div class="gwv-legend">{legend}</div>
  </div>
  <div class="gwv-seg" role="img" aria-label="Outcomes of {total} decided
    projects: {", ".join(f"{counts[k]} {l.lower()}" for k, l, _, _ in _OUTCOMES if counts.get(k))}">{seg}</div>
  <div class="ln-axis"><div></div><div>{axis}</div></div>
  {"".join(groups)}
  <p class="gwv-note">One lane per decided project: each small dot is a dated
  entry in its log (a filing, hearing, vote, lawsuit), the large dot is the
  decision, and any dots to its right are what happened afterwards. A lane
  that fades in on the left began before {d0.year}. The
  other {undecided} tracked projects have no outcome on record yet. These
  are projects GridWatch tracks, and contested proposals are more likely to
  be tracked, so this is not a national approval rate.</p>
</div>"""


# ── 3. Who is building where ────────────────────────────────────────────────

# Same company, three spellings in the registry. Only merge what is the same
# legal entity; joint ventures stay as written.
_OPERATOR_ALIASES = {
    "Amazon (AWS)": "Amazon", "Amazon Web Services": "Amazon",
    "QTS Data Centers": "QTS",
}

_MATRIX_CSS = """
.gwv-mx-wrap { overflow-x:auto; }
.gwv-mx { border-collapse:separate; border-spacing:2px; font-size:12.5px;
  font-variant-numeric:tabular-nums; }
.gwv-mx th { font-weight:500; color:var(--muted); padding:2px 4px;
  background:none; border:0; }
.gwv-mx thead th a { color:var(--muted); text-decoration:none; }
.gwv-mx thead th a:hover { color:var(--ink); text-decoration:underline; }
.gwv-mx tbody th { text-align:left; white-space:nowrap; color:var(--ink);
  position:sticky; left:0; background:var(--card); padding-right:10px; z-index:1; }
.gwv-mx td { width:28px; min-width:28px; height:26px; text-align:center;
  border:0; padding:0; border-radius:4px; color:var(--ink);
  background:color-mix(in srgb, var(--s1) calc(var(--v) * 100%), var(--tint)); }
.gwv-mx td.hi { color:#fff; }
.gwv-mx td.z { background:var(--tint); }
.gwv-mx td:not(.z):hover, .gwv-mx td:focus { outline:2px solid var(--ink);
  outline-offset:-1px; }
.gwv-mx td.tot { background:none; text-align:left; padding-left:8px;
  width:auto; min-width:112px; color:var(--ink); white-space:nowrap; }
.gwv-mx td.tot i { display:inline-block; height:8px; border-radius:0 4px 4px 0;
  background:var(--s1); margin-right:6px; vertical-align:middle; }
.gwv-scale { display:inline-flex; align-items:center; gap:6px; }
.gwv-scale u { display:inline-block; width:90px; height:10px; border-radius:3px;
  background:linear-gradient(to right,
    color-mix(in srgb, var(--s1) 22%, var(--tint)), var(--s1)); }
"""


def operator_matrix(projects, state_names, state_href, min_projects=2,
                    max_states=12):
    """Operators × states: how many tracked projects each has where.

    A table first and a heatmap second — every cell prints its count, and
    the shade only repeats it.
    """
    named = [(_OPERATOR_ALIASES.get(str(p["operator"]).strip(),
                                    str(p["operator"]).strip()), p)
             for p in projects if _has(p.get("operator")) and _has(p.get("state"))]
    unnamed = sum(1 for p in projects if not _has(p.get("operator")))
    by_op = Counter(op for op, _ in named)
    ops = [op for op, n in by_op.most_common() if n >= min_projects]
    if len(ops) < 2:
        return ""
    cell = defaultdict(list)
    for op, p in named:
        if op in by_op and by_op[op] >= min_projects:
            cell[(op, str(p["state"]))].append(str(p.get("name") or "").strip())
    by_state = Counter()
    for (op, st), names in cell.items():
        by_state[st] += len(names)
    states = [s for s, _ in by_state.most_common()]
    shown, folded = states[:max_states], states[max_states:]
    peak = max(len(v) for v in cell.values())
    top = max(by_op[o] for o in ops)

    def td(op, sts, label):
        names = [n for s in sts for n in cell.get((op, s), [])]
        if not names:
            return '<td class="z"></td>'
        n = len(names)
        v = 0.22 + 0.78 * (n - 1) / max(1, peak - 1)
        listed = ", ".join(names[:6]) + (f", +{n - 6} more" if n > 6 else "")
        tip = f"{n} project{'s' if n != 1 else ''}|{op} in {label}: {listed}"
        hi = ' class="hi"' if v > 0.55 else ""
        return (f'<td style="--v:{v:.2f}"{hi} tabindex="0" '
                f'data-t="{esc(tip)}">{n}</td>')

    head = "".join(
        f'<th scope="col"><a href="{esc(state_href(s))}" '
        f'title="{esc(state_names.get(s, s))}">{esc(s)}</a></th>' for s in shown)
    if folded:
        head += '<th scope="col" title="All other states">Other</th>'
    body = []
    for op in ops:
        tds = "".join(td(op, [s], state_names.get(s, s)) for s in shown)
        if folded:
            tds += td(op, folded, "other states")
        n = by_op[op]
        n_st = len({s for (o, s) in cell if o == op})
        body.append(
            f'<tr><th scope="row">{esc(op)}</th>{tds}'
            f'<td class="tot"><i style="width:{n / top * 44:.0f}px"></i>{n} '
            f'<span class="muted">&middot; {n_st} state{"s" if n_st != 1 else ""}'
            f'</span></td></tr>')
    lead = ops[0]
    return f"""{_chrome()}<style>{_MATRIX_CSS}</style>
<div class="gwv gwv-matrix">
  <div class="gwv-top">
    <div>
      <div class="gwv-hero">{len(ops)} operators</div>
      <div class="gwv-sub">have two or more tracked projects, across
      {len(states)} states. {esc(lead)} leads with {by_op[lead]}.</div>
    </div>
    <div class="gwv-legend"><span class="gwv-scale">1 project <u></u>
      {peak} projects</span></div>
  </div>
  <div class="gwv-mx-wrap">
  <table class="gwv-mx">
    <caption class="sr-only" style="position:absolute;left:-9999px">Tracked
    data center projects by operator and state</caption>
    <thead><tr><th></th>{head}<th scope="col" style="text-align:left;padding-left:8px">Total</th></tr></thead>
    <tbody>{"".join(body)}</tbody>
  </table>
  </div>
  <p class="gwv-note">Counts are projects in GridWatch's tracker, not every
  facility an operator runs. {unnamed} tracked projects
  ({unnamed / max(1, len(projects)):.0%}) have no operator on record at all:
  the filing names only an LLC or a developer. Hover or focus a cell for the
  project names.</p>
</div>"""


# ── 4. News heat ────────────────────────────────────────────────────────────

_HEAT_CSS = """
.gwv-heat-grid { display:grid; gap:2px; align-items:center;
  grid-template-columns:minmax(92px,150px) repeat(var(--n), minmax(9px,1fr)) 56px;
  font-size:12.5px; }
.gwv-heat-grid .hl { color:var(--ink); text-decoration:none; white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis; padding-right:8px; }
.gwv-heat-grid a.hl:hover { text-decoration:underline; }
.gwv-heat-grid .hc { height:20px; border-radius:3px;
  background:color-mix(in srgb, var(--s2) calc(var(--v) * 100%), var(--tint)); }
.gwv-heat-grid .hc:hover, .gwv-heat-grid .hc:focus { outline:2px solid var(--ink);
  outline-offset:-1px; }
.gwv-heat-grid .ht { text-align:right; color:var(--ink);
  font-variant-numeric:tabular-nums; padding-left:6px; }
.gwv-heat-grid .hm { font-size:11.5px; color:var(--muted); white-space:nowrap;
  overflow:visible; height:16px; }
.gwv-heat-grid .col { height:54px; display:flex; align-items:flex-end; }
.gwv-heat-grid .col i { display:block; width:100%; background:var(--s2);
  border-radius:4px 4px 0 0; min-height:2px; }
.gwv-heat-grid .col.part i { opacity:.45; }
.gwv-heat-grid .cap { font-size:11.5px; color:var(--muted); }
@media (max-width:560px) {
  .gwv-heat-grid { gap:1px; font-size:11.5px;
    grid-template-columns:minmax(64px,92px) repeat(var(--n), minmax(5px,1fr)) 40px; }
  .gwv-heat-grid .hl { padding-right:4px; } }
.gwv-scale2 u { display:inline-block; width:90px; height:10px; border-radius:3px;
  background:linear-gradient(to right, var(--tint), var(--s2)); }
"""


def news_heat(stories, state_names, state_href, today=None, weeks=18,
              max_states=18):
    """Archived headlines by state and week.

    Each row is scaled to that state's own busiest week, because the archive
    is uneven by construction — the row total, printed at the right, is the
    magnitude; the shade is the timing.
    """
    today = today or _dt.date.today()
    # Anchor on the newest archived headline, not the build date: a build
    # from a days-old cache would otherwise end on an empty "this week"
    # that reads as coverage collapsing.
    seen = [str(s["published_iso"])[:10] for s in stories
            if _has(s.get("published_iso"))]
    seen = [d for d in seen if d <= today.isoformat()]
    if seen:
        today = min(today, _dt.date.fromisoformat(max(seen)))
    this_mon = today - _dt.timedelta(days=today.weekday())
    mons = [this_mon - _dt.timedelta(weeks=k) for k in range(weeks - 1, -1, -1)]
    first, idx = mons[0], {m: i for i, m in enumerate(mons)}
    grid = defaultdict(lambda: [0] * weeks)
    national = [0] * weeks
    for s in stories:
        iso = s.get("published_iso")
        if not _has(iso):
            continue
        try:
            d = _dt.date.fromisoformat(str(iso)[:10])
        except ValueError:
            continue
        if d < first or d > today:
            continue
        i = idx[d - _dt.timedelta(days=d.weekday())]
        national[i] += 1
        if _has(s.get("state")):
            grid[str(s["state"])][i] += 1
    in_window = sum(national)
    if not in_window or not grid:
        return ""
    ranked = sorted(grid, key=lambda st: -sum(grid[st]))[:max_states]
    partial = today.weekday() < 6        # the current week is still filling
    nat_peak = max(national)

    def wk(i):
        m = mons[i]
        return f"week of {_MONTHS[m.month - 1]} {m.day}" + (
            " (so far)" if partial and i == weeks - 1 else "")

    cells = ['<span class="cap">All headlines</span>']
    for i, n in enumerate(national):
        part = " part" if partial and i == weeks - 1 else ""
        cells.append(
            f'<span class="col{part}" tabindex="0" data-t="{n:,} headlines|'
            f'Every state · {wk(i)}"><i style="height:{n / nat_peak * 100:.0f}%">'
            f'</i></span>')
    cells.append(f'<span class="ht">{in_window:,}</span>')
    cells.append("<span></span>")
    for i, m in enumerate(mons):
        new_month = i == 0 or m.month != mons[i - 1].month
        cells.append(f'<span class="hm">{_MONTHS[m.month - 1] if new_month else ""}</span>')
    cells.append('<span class="hm" style="text-align:right">Total</span>')
    for st in ranked:
        row = grid[st]
        peak = max(row) or 1
        name = state_names.get(st, st)
        cells.append(f'<a class="hl" href="{esc(state_href(st))}">{esc(name)}</a>')
        for i, n in enumerate(row):
            cells.append(
                f'<span class="hc" style="--v:{n / peak:.2f}" tabindex="0" '
                f'data-t="{n:,} headline{"s" if n != 1 else ""}|{esc(name)} · '
                f'{wk(i)}"></span>')
        cells.append(f'<span class="ht">{sum(row):,}</span>')

    peak_i = max(range(weeks), key=lambda i: national[i])
    return f"""{_chrome()}<style>{_HEAT_CSS}</style>
<div class="gwv gwv-heat">
  <div class="gwv-top">
    <div>
      <div class="gwv-hero">{in_window:,}</div>
      <div class="gwv-sub">data center headlines archived in the last
      {weeks} weeks. The busiest was the {wk(peak_i)}, with
      {national[peak_i]:,}.</div>
    </div>
    <div class="gwv-legend"><span class="gwv-scale2">Quiet week <u></u>
      That state's busiest week</span></div>
  </div>
  <div class="gwv-heat-grid" style="--n:{weeks}" role="img" aria-label="Weekly
    count of archived data center headlines for the {len(ranked)} states with
    the most coverage over {weeks} weeks. The community list below holds
    every headline.">{"".join(cells)}</div>
  <p class="gwv-note">Each row is shaded against that state's own busiest
  week, so read across a row for <em>when</em> a state heated up and use the
  total for <em>how much</em>. Counts are headlines in GridWatch's archive,
  which depends on what the feed searches for as well as on what happened,
  and only headlines the archive could place in a state appear in a row.</p>
</div>"""
