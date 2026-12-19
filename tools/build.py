"""Draw the README figures from the files in data/.

The charts below are written twice, for GitHub's light and dark themes. All type is
converted to outlines (Barlow, SIL Open Font License) so the figures look the
same on every device and inside GitHub's image sandbox.

Usage: python tools/build.py
"""
import io
import json
import math
from datetime import date
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "assets"
FONTS = Path(__file__).resolve().parent / "fonts"
W = 800

THEMES = {
    "light": dict(ink="#1f2328", muted="#59636e", rule="#d1d9e0", surface="#ffffff",
                  accent="#b88a00", base="#8c959f"),
    "dark": dict(ink="#f0f6fc", muted="#9198a1", rule="#3d444d", surface="#0d1117",
                 accent="#d4a72c", base="#7d8590"),
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def short_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


# ------------------------------------------------------------------ type
class Face:
    def __init__(self, key, filename):
        tt = TTFont(FONTS / filename)
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        self.key = key
        self.tt = TTFont(io.BytesIO(buf.getvalue()))
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(buf.getvalue()))

    def shape(self, s):
        b = hb.Buffer()
        b.add_str(s)
        b.guess_segment_properties()
        hb.shape(self.hb, b, {"kern": True, "liga": False})
        out, x = [], 0
        for info, pos in zip(b.glyph_infos, b.glyph_positions):
            out.append((info.codepoint, x + pos.x_offset))
            x += pos.x_advance
        return out, x


F = {
    "name": Face("n", "barlow-condensed-latin-600-normal.woff2"),
    "r": Face("r", "barlow-latin-400-normal.woff2"),
    "m": Face("m", "barlow-latin-500-normal.woff2"),
    "b": Face("b", "barlow-latin-600-normal.woff2"),
}


class Doc:
    def __init__(self, w, h, theme, title, desc):
        self.w, self.h, self.t = w, h, THEMES[theme]
        self.title, self.desc = title, desc
        self.defs, self.body, self.css = {}, [], []

    def width(self, s, face, size):
        return F[face].shape(s)[1] * size / F[face].upem

    def text(self, x, y, s, face="r", size=14, fill=None, anchor="start", cls=None):
        f = F[face]
        glyphs, adv = f.shape(s)
        k = size / f.upem
        w = adv * k
        if anchor == "end":
            x -= w
        elif anchor == "middle":
            x -= w / 2
        uses = []
        for gid, gx in glyphs:
            ref = f"{f.key}{gid}"
            if ref not in self.defs:
                pen = SVGPathPen(f.glyphs)
                f.glyphs[f.order[gid]].draw(pen)
                self.defs[ref] = pen.getCommands()
            if self.defs[ref]:
                uses.append(f'<use href="#{ref}" x="{gx:.0f}"/>')
        c = f' class="{cls}"' if cls else ""
        self.body.append(
            f'<g{c} fill="{fill or self.t["ink"]}" transform="translate({x:.2f} {y:.2f}) scale({k:.5f} {-k:.5f})">'
            + "".join(uses) + "</g>"
        )
        return w

    def add(self, s):
        self.body.append(s)

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items())
        css = "".join(self.css)
        if css:
            css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>'
            f'<defs>{defs}{"<style>" + css + "</style>" if css else ""}</defs>'
            + "".join(self.body) + "</svg>\n"
        )
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text(svg, encoding="utf-8")


def wilson(hits, n, z=1.96):
    """95% Wilson interval, in percent."""
    p = hits / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * max(0, mid - half), 100 * min(1, mid + half)


def minutes(clock):
    parts = [int(p) for p in clock.split(":")]
    return parts[0] * 60 + parts[1] + (parts[2] / 60 if len(parts) > 2 else 0)


# ---------------------------------------------------------------- banner
def banner(theme):
    t = THEMES[theme]
    run = load("identity-run.json")
    name = "Sarvarbek Fazliddinov"
    size = W / (F["name"].shape(name)[1] / F["name"].upem)
    cap = F["name"].tt["OS/2"].sCapHeight / F["name"].upem * size
    y_name = cap + 4
    ya = y_name + 150
    spoken = "; ".join(f'{e["time"]} {e["text"]}' for e in run["early"] + run["late"])
    ins = run["inset"]
    span_ms = max(ins["disabled_ms"]) - min(ins["disabled_ms"])
    d = Doc(W, round(ya + 128), theme, name,
            f"Security operations and detection engineering. Timeline of one test run from the identity lab "
            f"on {run['date']}: {spoken}. An inset magnifies the final moments: {len(ins['disabled_ms'])} "
            f"accounts disabled within {span_ms} ms, then the Active Directory check.")
    d.text(0, y_name, name, "name", size)
    d.text(1, y_name + 34, "Security operations and detection engineering. "
           "M.S. Cybersecurity student at Georgia Tech.", "r", 17, t["muted"])

    x0, x1 = 4, W - 4
    m0, m1 = minutes(run["axis"]["start"]), minutes(run["axis"]["end"])

    def tx(clock):
        return x0 + (minutes(clock) - m0) / (m1 - m0) * (x1 - x0)

    total = x1 - x0
    dur = 2.4
    d.css.append(f"@keyframes draw{{from{{stroke-dashoffset:{total:.0f}}}}}"
                 f".ax{{stroke-dasharray:{total:.0f};animation:draw {dur}s cubic-bezier(.4,0,.2,1) backwards}}"
                 "@keyframes in{from{opacity:0}}")

    def at(x):  # a mark appears as the drawn line reaches it
        return 0.25 + dur * (0.18 + 0.72 * (x - x0) / total)

    n = [0]

    def cls(delay):
        n[0] += 1
        c = f"e{n[0]}"
        d.css.append(f".{c}{{animation:in .4s ease-out {delay:.2f}s backwards}}")
        return c

    ticks = []
    for m in range(int(m0), int(m1) + 1):
        clock = f"{m // 60:02d}:{m % 60:02d}"
        x = tx(clock)
        ticks.append(f'<path d="M{x:.1f} {ya:.1f}v{7 if m % 4 == 2 else 4}" stroke="{t["muted"]}" stroke-width="1"/>')
        if clock in run["axis"]["labels"]:
            d.text(x, ya + 23, clock, "r", 13, t["muted"], "middle")
    d.add("".join(ticks))
    d.add(f'<path class="ax" d="M{x0} {ya:.1f}H{x1}" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round" fill="none"/>')

    def label(x, y, time, msg, anchor, c):
        if anchor == "start":
            w = d.text(x, y, time, "b", 15, cls=c)
            d.text(x + w + 9, y, msg, "r", 15, cls=c)
        else:
            w = d.text(x, y, msg, "r", 15, anchor="end", cls=c)
            d.text(x - w - 9, y, time, "b", 15, anchor="end", cls=c)

    def dot(x, y, c, r=5.0):
        d.add(f'<circle class="{c}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{t["accent"]}" stroke="{t["surface"]}" stroke-width="2"/>')

    def leader(x, y_from, y_to, c):
        d.add(f'<path class="{c}" d="M{x:.1f} {y_from:.1f}V{y_to:.1f}" stroke="{t["muted"]}" stroke-width="1"/>')

    # early events share one marker, with labels below the axis
    xa = tx(run["early"][0]["time"])
    c = cls(at(xa))
    leader(xa, ya, ya + 47 + 21 * len(run["early"]), c)
    for i, e in enumerate(run["early"]):
        label(xa + 8, ya + 50 + 21 * i, e["time"], e["text"], "start", c)
    dot(xa, ya, c)

    # late events, labels stepped above the axis
    xe = x1
    for i, e in enumerate(run["late"]):
        x, y = tx(e["time"]), ya - 23 * (i + 1)
        last = i == len(run["late"]) - 1
        c = cls(at(x))
        leader(x, ya, y - 4, c)
        label(x - 8, y, e["time"], e["text"], "end", c)
        dot(x, ya, c, 6.5 if last else 5.0)
        xe = x

    # inset: the final milliseconds, magnified
    t_end = 0.25 + dur + 0.25
    ix0, ix1, iy = 522, W - 4, ya + 74
    ms = ins["disabled_ms"]
    lo = min(ms) - 44
    hi = max(max(ms), ins["ad_check_ms"]) + 47

    def fx(v):
        return ix0 + (v - lo) / (hi - lo) * (ix1 - ix0)

    c = cls(t_end)
    d.add(f'<path class="{c}" d="M{xe - 5:.1f} {ya + 8:.1f}L{ix0} {ya + 40:.1f}V{iy - 5:.1f}M{xe + 5:.1f} {ya + 8:.1f}L{ix1} {ya + 40:.1f}V{iy - 5:.1f}" '
          f'stroke="{t["muted"]}" stroke-width="1" fill="none"/>')
    d.add(f'<path class="{c}" d="M{ix0} {iy - 5:.1f}v10M{ix1} {iy - 5:.1f}v10M{ix0} {iy:.1f}H{ix1}" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round" fill="none"/>')
    for i, v in enumerate(ms):
        dot(fx(v), iy, cls(t_end + 0.25 + i * 0.09), 4.5)
    cc = cls(t_end + 0.25 + len(ms) * 0.09 + 0.15)
    xc = fx(ins["ad_check_ms"])
    d.add(f'<circle class="{cc}" cx="{xc:.1f}" cy="{iy:.1f}" r="5" fill="{t["surface"]}" stroke="{t["ink"]}" stroke-width="1.75"/>')
    c2 = cls(t_end + 0.3)
    d.text(fx(min(ms)), iy - 14, f'{ins["second"]}.{min(ms)}', "r", 12.5, t["muted"], "middle", cls=c2)
    d.text(fx(max(ms)), iy - 14, f".{max(ms)}", "r", 12.5, t["muted"], "middle", cls=c2)
    d.text(xc, iy - 14, f'.{ins["ad_check_ms"]}', "r", 12.5, t["muted"], "middle", cls=cc)
    d.text((fx(min(ms)) + fx(max(ms))) / 2, iy + 23, f"{len(ms)} accounts disabled within {span_ms} ms",
           "r", 13.5, anchor="middle", cls=c2)
    leader(xc, iy + 7, iy + 30, cc)
    d.text(ix1, iy + 44, "then the Active Directory check", "r", 13.5, anchor="end", cls=cc)

    d.text(0, iy + 44, f'One test run from my identity lab, {run["date"]}. Times in {run["timezone"]}.',
           "r", 13, t["muted"], cls=cls(t_end + 0.6))
    d.save(f"banner-{theme}.svg")


# -------------------------------------------------------- AWS lab figure
def gap_label(seconds):
    if seconds < 60:
        return f"{seconds:g} s"
    if seconds < 3600:
        return f"{seconds / 60:g} min"
    return f"{seconds / 3600:g} hr"


def fig_aws(theme):
    t = THEMES[theme]
    lab = load("aws-lab.json")
    pts = lab["points"]
    cred = [(p["credwatch"], p["attacks"]) for p in pts]
    rate = [(p["rate_limit"], p["attacks"]) for p in pts]
    pct = lambda hn: 100 * hn[0] / hn[1]
    per_point = round(sum(p["attacks"] for p in pts) / len(pts) / 10) * 10
    fa = lab["false_alarms_per_day"]
    d = Doc(W, 366, theme, "Attacks caught by time between attacker actions, and false alarms per day",
            f"Line chart with 95 percent interval bands. CredWatch catches between {min(map(pct, cred)):.0f} and "
            f"{max(map(pct, cred)):.0f} percent of planted attacks at every speed from {gap_label(pts[0]['gap_seconds'])} "
            f"to {gap_label(pts[-1]['gap_seconds'])} between actions. The rate limit ranges from {min(map(pct, rate)):.0f} to "
            f"{max(map(pct, rate)):.0f} percent and is high only for the fastest attacks. Bar chart: false alarms per "
            f"day, rate limit {fa['rate_limit']}, CredWatch {fa['credwatch']}.")
    px0, px1, py0, py1 = 46, 494, 62, 282
    d.text(0, 17, "Attacks caught, by time between the attacker's actions", "b", 15)
    d.text(0, 37, f"Shaded bands are 95% intervals. About {per_point} attacks per point.", "r", 13, t["muted"])

    def y(v):
        return py1 - (py1 - py0) * v / 100

    for v in (0, 25, 50, 75, 100):
        d.add(f'<path d="M{px0} {y(v):.1f}H{px1}" stroke="{t["rule"]}" stroke-width="1"/>')
        d.text(px0 - 8, y(v) + 4.5, f"{v}%", "r", 13, t["muted"], "end")
    xs = [px0 + 16 + i * (px1 - px0 - 32) / (len(pts) - 1) for i in range(len(pts))]
    for x, p in zip(xs, pts):
        d.text(x, py1 + 21, gap_label(p["gap_seconds"]), "r", 13, t["muted"], "middle")

    def band(vals, color):
        ci = [wilson(h, n) for h, n in vals]
        up = " ".join(f"{x:.1f} {y(hi):.1f}" for x, (lo, hi) in zip(xs, ci))
        dn = " ".join(f"{x:.1f} {y(lo):.1f}" for x, (lo, hi) in reversed(list(zip(xs, ci))))
        d.add(f'<polygon points="{up} {dn}" fill="{color}" fill-opacity=".14"/>')

    def line(vals, color):
        xy = [(x, y(pct(v))) for x, v in zip(xs, vals)]
        d.add('<path d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in xy)
              + f'" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        d.add("".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="{color}" stroke="{t["surface"]}" stroke-width="2"/>'
                      for a, b in xy))
        return xy

    band(rate, t["base"])
    band(cred, t["accent"])
    r = line(rate, t["base"])
    c = line(cred, t["accent"])
    # end labels in text ink; nudge apart if the two lines ever end close together
    yc, yr = c[-1][1] + 5, r[-1][1] + 5
    if abs(yc - yr) < 18:
        mid = (yc + yr) / 2
        yc, yr = (mid - 9, mid + 9) if yc <= yr else (mid + 9, mid - 9)
    lx = px1 + 12
    for yy, nm, vals in ((yc, "CredWatch", cred), (yr, "Rate limit", rate)):
        w = d.text(lx, yy, nm, "b", 14.5)
        d.text(lx + w + 6, yy, f"{pct(vals[-1]):.0f}%", "r", 14.5)
    # annotate the cliff only while the data still shows one
    drops = [i for i in range(1, len(rate)) if pct(rate[i - 1]) > 75 and pct(rate[i]) < 25]
    if drops:
        i = drops[0]
        d.text(xs[i] + 14, y(36), f"Slower than {gap_label(pts[i - 1]['gap_seconds']).replace(' s', ' seconds')},", "r", 13.5, t["muted"])
        d.text(xs[i] + 14, y(36) + 18, "the rate limit stops firing.", "r", 13.5, t["muted"])
    src = lab["source"]
    d.text(0, py1 + 62, f'Drawn from {src["path"]} in the lab repo, last changed {short_date(src["changed"])}.',
           "r", 13, t["muted"])

    bx0, bx1 = 644, W - 2
    d.text(bx0, 17, "False alarms per day", "b", 15)
    rows = [("Rate limit", fa["rate_limit"], t["base"]), ("CredWatch", fa["credwatch"], t["accent"])]
    top = max(v for _, v, _ in rows) or 1
    span = bx1 - bx0 - 42
    for i, (lab_, v, col) in enumerate(rows):
        yy = 78 + i * 76
        d.text(bx0, yy, lab_, "m", 14.5)
        w = max(3.0, span * v / top)
        rr = min(4, w / 2)
        d.add(f'<path d="M{bx0} {yy + 12}h{w - rr:.1f}a{rr} {rr} 0 0 1 {rr} {rr}v{20 - 2 * rr}a{rr} {rr} 0 0 1 -{rr} {rr}h-{w - rr:.1f}z" fill="{col}"/>')
        d.text(bx0 + w + 8, yy + 27, f"{v}", "b", 14.5)
    d.save(f"fig-aws-{theme}.svg")


# ----------------------------------------------------- Defender figure
def fig_defender(theme):
    t = THEMES[theme]
    lab = load("defender-lab.json")
    stages = lab["stages"]
    covered = [" ".join(s["name"]).strip() for s in stages if s["my_rule"]]
    d = Doc(W, 298, theme, "Attack stages against Defender for Endpoint",
            f"Matrix of {len(stages)} attack stages. Defender logged {sum(s['logged'] for s in stages)}. Built-in "
            f"detections raised an incident for {sum(s['built_in_incident'] for s in stages)}. Custom KQL rules cover "
            f"{len(covered)}: {', '.join(covered)}. Defender merged two of those alerts into one multi-stage incident. "
            f"Incidents raised: {lab['incidents']['before']} before the rules, {lab['incidents']['after']} after.")
    gx = 150
    cols = [gx + 44 + i * (W - gx - 44 - 50) / (len(stages) - 1) for i in range(len(stages))]
    yh = 16
    # the attack ran in this order, so the steps are numbered
    d.add(f'<path d="M{cols[0]:.1f} {yh}H{cols[-1]:.1f}" stroke="{t["rule"]}" stroke-width="1.5"/>')
    for i, (x, s) in enumerate(zip(cols, stages)):
        d.add(f'<circle cx="{x:.1f}" cy="{yh}" r="12.5" fill="{t["surface"]}" stroke="{t["ink"]}" stroke-width="1.5"/>')
        d.text(x, yh + 5.2, str(i + 1), "b", 14.5, anchor="middle")
        d.text(x, yh + 38, s["name"][0], "m", 14.5, anchor="middle")
        if s["name"][1]:
            d.text(x, yh + 56, s["name"][1], "m", 14.5, anchor="middle")
        d.text(x, yh + 76, s["technique"], "r", 13, t["muted"], "middle")
    rows = [
        ("Logged by Defender", "logged", t["base"]),
        ("Built-in incident", "built_in_incident", t["base"]),
        ("My KQL rule", "my_rule", t["accent"]),
    ]
    y0 = 132
    a, b = (cols[i - 1] for i in lab["merged_stages"])
    for j, (label, key, col) in enumerate(rows):
        yy = y0 + j * 34
        d.add(f'<path d="M0 {yy - 17}H{W}" stroke="{t["rule"]}" stroke-width="1"/>')
        d.text(0, yy + 5, label, "b" if key == "my_rule" else "r", 14.5)
        if key == "my_rule":  # the two alerts Defender correlated
            d.add(f'<path d="M{a:.1f} {yy}H{b:.1f}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>')
        for x, s in zip(cols, stages):
            if s[key]:
                d.add(f'<circle cx="{x:.1f}" cy="{yy}" r="6.5" fill="{col}"/>')
            else:
                d.add(f'<path d="M{x - 5:.1f} {yy}h10" stroke="{t["muted"]}" stroke-width="1.5" stroke-linecap="round"/>')
    yb = y0 + 3 * 34 - 17
    d.add(f'<path d="M0 {yb}H{W}" stroke="{t["rule"]}" stroke-width="1"/>')
    mid = (a + b) / 2
    d.add(f'<path d="M{mid:.1f} {y0 + 74}V{yb + 12}" stroke="{t["muted"]}" stroke-width="1"/>')
    d.text(mid, yb + 28, "Defender merged these two alerts", "r", 13.5, anchor="middle")
    d.text(mid, yb + 46, "into one multi-stage incident", "r", 13.5, anchor="middle")
    ky = yb + 28
    d.add(f'<circle cx="6" cy="{ky - 4.5}" r="5" fill="{t["base"]}"/>')
    w = d.text(18, ky, "yes", "r", 13, t["muted"])
    kx = 18 + w + 16
    d.add(f'<path d="M{kx:.1f} {ky - 4.5}h10" stroke="{t["muted"]}" stroke-width="1.5" stroke-linecap="round"/>')
    d.text(kx + 17, ky, "no", "r", 13, t["muted"])
    d.text(W, yb + 28, "Incidents raised:", "r", 14, t["muted"], "end")
    d.text(W, yb + 46, f'{lab["incidents"]["before"]} before my rules, {lab["incidents"]["after"]} after', "b", 14.5, anchor="end")
    d.save(f"fig-defender-{theme}.svg")


# -------------------------------------------------- test status figure
RESULT_WORDS = {"success": "passing", "failure": "failing", "cancelled": "cancelled",
                "timed_out": "timed out", "skipped": "skipped"}


def fig_tests(theme):
    t = THEMES[theme]
    projects = load("projects.json")
    runs = {r["repo"]: r for r in load("tests.json")}
    step, y0 = 36, 52
    spoken = []
    d = Doc(W, y0 + step * len(projects) - 6, theme, "Latest test run on main for each project", "")
    cx = (0, 206, 640, W)
    d.text(cx[0], 14, "Project", "r", 13, t["muted"])
    d.text(cx[1], 14, "What runs on every push", "r", 13, t["muted"])
    d.text(cx[2], 14, "Latest run", "r", 13, t["muted"])
    for i, p in enumerate(projects):
        yy = y0 + i * step
        run = runs.get(p["repo"], {"result": "no runs"})
        word = RESULT_WORDS.get(run["result"], str(run["result"]).replace("_", " "))
        d.add(f'<path d="M0 {yy - 22}H{W}" stroke="{t["rule"]}" stroke-width="1"/>')
        d.text(cx[0], yy, p["label"], "m", 14.5)
        d.text(cx[1], yy, p["checks"], "r", 14)
        if run["result"] == "success":
            d.add(f'<circle cx="{cx[2] + 6}" cy="{yy - 5}" r="6" fill="{t["accent"]}"/>')
            d.text(cx[2] + 20, yy, word, "r", 14.5)
        elif run["result"] == "failure":
            d.add(f'<circle cx="{cx[2] + 6}" cy="{yy - 5}" r="5" fill="{t["surface"]}" stroke="{t["ink"]}" stroke-width="1.75"/>')
            d.text(cx[2] + 20, yy, word, "b", 14.5)
        else:
            d.add(f'<path d="M{cx[2] + 1} {yy - 5}h10" stroke="{t["muted"]}" stroke-width="1.5" stroke-linecap="round"/>')
            d.text(cx[2] + 20, yy, word, "r", 14.5, t["muted"])
        when = short_date(run["date"]) if "date" in run else ""
        if when:
            d.text(cx[3], yy, when, "r", 14, t["muted"], "end")
        spoken.append(f'{p["label"]}: {word}{", " + when if when else ""}')
    d.desc = "Latest finished test run on main. " + ". ".join(spoken) + "."
    d.save(f"fig-tests-{theme}.svg")


if __name__ == "__main__":
    from desktop import panels

    panels()
    for theme in THEMES:
        banner(theme)
        fig_aws(theme)
        fig_defender(theme)
        fig_tests(theme)
    print("built", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
