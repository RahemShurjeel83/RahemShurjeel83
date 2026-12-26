"""Draws every picture on this profile from the numbers in data/.

    pip install fonttools brotli uharfbuzz
    python build.py

No image service, no widgets, no JavaScript: only SVG files that move by themselves.
"""
import csv
import io
import math
import random
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
ART = HERE / "art"
RED, YELLOW, BLUE, INK, PAPER = "#FF5533", "#FFB81C", "#2F55F0", "#14110F", "#FFFFFF"


def rows(name):
    with open(HERE / "data" / name, encoding="utf-8") as f:
        return [{k: _number(v) for k, v in r.items()} for r in csv.DictReader(f)]


def _number(v):
    try:
        return float(v)
    except ValueError:
        return v


class Face:
    """A font whose letters are written into the picture as shapes, so it looks the same everywhere."""

    def __init__(self, file):
        font = TTFont(HERE / "fonts" / file)
        font.flavor = None
        raw = io.BytesIO()
        font.save(raw)
        self.glyphs, self.order = font.getGlyphSet(), font.getGlyphOrder()
        self.upem = font["head"].unitsPerEm
        self.shaper = hb.Font(hb.Face(raw.getvalue()))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.shaper, buf)
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, text, size):
        return sum(p.x_advance for _, p in self.shape(text)) * size / self.upem

    def path(self, text, x, y, size, anchor="start"):
        s = size / self.upem
        x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * self.width(text, size)
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in self.shape(text):
            self.glyphs[self.order[info.codepoint]].draw(
                TransformPen(pen, (s, 0, 0, -s, x + pos.x_offset * s, y)))
            x += pos.x_advance * s
        return pen.getCommands()


BIG = Face("bricolage-grotesque-latin-800-normal.woff2")
MID = Face("bricolage-grotesque-latin-600-normal.woff2")
MONO = Face("martian-mono-latin-400-normal.woff2")
MONOB = Face("martian-mono-latin-700-normal.woff2")


def text(face, s, x, y, size, fill, anchor="start", extra=""):
    return f'<path fill="{fill}" {extra} d="{face.path(s, x, y, size, anchor)}"/>'


def svg(name, w, h, body, style="", label=""):
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
           f"<title>{label}</title><style>{style}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
           f"{body}</svg>")
    (ART / name).write_text(out, encoding="utf-8")
    print(f"{name:22}{len(out) / 1024:6.0f} KB")


# ---------------------------------------------------------------- the dots
W, H, TOP, BOTTOM = 840, 564, 196, 470


def question_mark(n, rng):
    """n points spread evenly inside a big question mark."""
    pts, cx, cy, r, half = [], 420, 262, 62, 23

    def inside(x, y):
        d, a = math.hypot(x - cx, y - cy), math.degrees(math.atan2(y - cy, x - cx))
        if abs(d - r) < half and (a <= 62 or a >= 165):
            return True
        ex, ey = cx + r * math.cos(math.radians(62)), cy + r * math.sin(math.radians(62))
        if ey - 14 <= y <= 385 and x < 520:                       # the neck
            mid = 420 + (ex - 420) * max(0, 1 - (y - ey) / 26)
            return abs(x - mid) < half
        return math.hypot(x - 420, y - 434) < 28                    # the dot
    while len(pts) < n:
        best, far = None, -1
        for _ in range(9):
            while True:
                p = (rng.uniform(330, 510), rng.uniform(170, 465))
                if inside(*p):
                    break
            d = min((math.dist(p, q) for q in pts), default=99)
            if d > far:
                best, far = p, d
        pts.append(best)
    return pts


def hero(name, ink, soft, red, yellow, blue, still=False):
    rng = random.Random(83)
    trips, days, dist = rows("trips.csv"), rows("news_days.csv"), rows("districts.csv")
    n = len(trips)
    left, right = 70, 770
    sx = lambda v, lo, hi: left + (v - lo) / (hi - lo) * (right - left)
    sy = lambda v, lo, hi: BOTTOM - (v - lo) / (hi - lo) * (BOTTOM - TOP)

    a = question_mark(n, rng)
    b = [(sx(math.log10(t["km"]), 1, math.log10(340)), sy(t["used"], 0, 90)) for t in trips]
    squash = lambda v: math.asinh(v)                              # keeps a few huge moves on the page
    lim = max(abs(squash(d["average"])) for d in days)
    rng.shuffle(days)
    days.sort(key=lambda d: d["news"] == "good")                  # bad first, then good
    c = [(sx(d["day"], -5.4, 5.4) + rng.gauss(0, 9), sy(squash(d["average"]), -lim, lim)) for d in days]
    e = [(sx(d["mpi"], 0, 0.58), sy(d["exposed_share"], 0, 0.95)) for d in dist]

    # Pair each dot with a near one in the next picture's left-to-right order, so the cloud flows.
    a.sort(key=lambda p: p[0] + rng.gauss(0, 40))
    b.sort(key=lambda p: p[0] + rng.gauss(0, 40))
    picks = list(range(len(days)))
    slots = sorted(range(n), key=lambda i: rng.random())
    day_of = {s: k for s, k in zip(slots, picks)}                 # slot -> company-day
    free = [s for s in slots if s in day_of]
    dist_of = {s: k for k, s in enumerate(free[:len(e)])}
    # reorder days inside each colour so they move sideways as little as possible
    for lo, hi in ((0, sum(d["news"] == "bad" for d in days)), (sum(d["news"] == "bad" for d in days), len(days))):
        ss = sorted((s for s, k in day_of.items() if lo <= k < hi), key=lambda s: b[s][0])
        for s, k in zip(ss, sorted(range(lo, hi), key=lambda k: c[k][0])):
            day_of[s] = k

    T = 24
    times = "0;.17;.25;.42;.5;.67;.75;.92;1"
    ease = ";".join([".6 0 .2 1"] * 8)
    groups = {}
    for i in range(n):
        p, q = a[i], b[i]
        r = c[day_of[i]] if i in day_of else q
        s = e[dist_of[i]] if i in dist_of else (r[0], r[1])
        kind = ("x" if i not in day_of else days[day_of[i]]["news"]) + ("+" if i in dist_of else "")
        f = lambda z: f"{z[0]:.0f} {z[1]:.0f}"
        if still:
            dot = f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="3.4"/>'
        else:
            v = ";".join(map(f, (p, p, q, q, r, r, s, s, p)))
            dot = (f'<circle r="3.4" transform="translate({f(p)})"><animateTransform attributeName="transform" '
                   f'type="translate" dur="{T}s" repeatCount="indefinite" calcMode="spline" keyTimes="{times}" '
                   f'keySplines="{ease}" values="{v}"/></circle>')
        groups.setdefault(kind, []).append(dot)
    body = ""
    for kind, dots in groups.items():
        news = {"g": blue, "b": yellow, "x": red}[kind[0]]
        colours = [ink, ink, red, red, news, news, blue, blue, ink]
        on = kind.endswith("+")
        fade = [1, 1, 1, 1, 0 if kind[0] == "x" else 1, 0 if kind[0] == "x" else 1, on * 1, on * 1, 1]
        if still:
            body += f'<g fill="{red}" fill-opacity=".85">{"".join(dots)}</g>'
            continue
        anim = "".join(f'<animate attributeName="{k}" dur="{T}s" repeatCount="indefinite" keyTimes="{times}" '
                       f'values="{";".join(map(str, v))}"/>' for k, v in (("fill", colours), ("opacity", fade)))
        body += f'<g fill="{ink}" fill-opacity=".85">{anim}{"".join(dots)}</g>'

    body += text(BIG, "I ask data awkward questions,", 420, 62, 50, ink, "middle")
    body += text(BIG, "then check if the answer is just luck.", 420, 118, 42, ink, "middle")

    captions = [
        (None, None, "Every dot comes from real data. Watch them rearrange."),
        ("distance driven", "battery used", "Can you predict the battery of a car you have never seen?"),
        ("days before and after big news", "price move", "Does news move stock prices, or follow them?"),
        ("poverty", "people exposed to floods", "Were poorer districts more exposed to the 2022 floods?"),
    ]
    style = ""
    for i, (xl, yl, q) in enumerate(captions):
        if still and i != 1:
            continue
        part = text(MID, q, 420, 546, 26, ink, "middle")
        if xl:
            part += f'<path d="M{left - 14} {TOP - 6}V{BOTTOM + 12}H{right + 14}" fill="none" stroke="{soft}" stroke-width="1.5"/>'
            part += text(MONO, xl, right - 8, 503, 14, soft, "end")
            part += f'<path d="M{right} 498h13m-5 -5l5 5l-5 5" fill="none" stroke="{soft}" stroke-width="1.6"/>'
            part += text(MONO, "\u2191 " + yl, left - 14, TOP - 16, 14, soft)
        lo, hi = i * 25, i * 25 + 17
        if i == 0:
            style += f"@keyframes k0{{0%,{hi}%{{opacity:1}}{hi + 2}%,97.5%{{opacity:0}}100%{{opacity:1}}}}"
        else:
            style += f"@keyframes k{i}{{0%,{lo - 3}%{{opacity:0}}{lo}%,{hi}%{{opacity:1}}{min(hi + 2, 100)}%,100%{{opacity:0}}}}"
        if not still:
            style += f".c{i}{{opacity:{int(i == 0)};animation:k{i} {T}s linear infinite}}"
        body += f'<g class="c{i}">{part}</g>'
    svg(name, W, H, body, style, "Hundreds of dots from real data rearrange into a question mark and three charts")


# ---------------------------------------------------------------- the three posters
def poster(name, colour, fore, number, lines, note, art, style, label):
    body = f'<rect width="840" height="320" rx="16" fill="{colour}"/>'
    body += text(MONOB, number, 36, 50, 15, fore)
    for i, line in enumerate(lines):
        body += text(BIG, line, 34, 112 + i * 47, 45, fore)
    for i, line in enumerate(note):
        body += text(MONO, line, 36, 288 - (len(note) - 1 - i) * 21, 13.5, fore)
    svg(name, 840, 320, body + art, style, label)


def panic():
    # The project's own model, for one winter drive: 120 km at 110 km/h and -4 C, leaving with 80 %.
    km, cold, speed, start = 120, 24, 1.1, 80
    used = (28.346987 + 0.5519742 * cold - 0.0544158 * start + 6.2664711 * speed ** 2) * km / 100
    end, low, high = start - used, start - used - 0.0732904 * km, start - used + 0.0592997 * km
    x0, x1, y = 500, 728, lambda v: 270 - v * 2.35
    print(f"  winter drive: arrives with {end:.1f} %, likely {low:.1f} to {high:.1f} %")
    a = (f'<path d="M{x0} {y(start):.1f}L{x1} {y(high):.1f}V{y(low):.1f}Z" fill="{INK}" fill-opacity=".16"/>'
         f'<path d="M{x0} {y(0):.0f}H804" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
         f'<path class="drain" pathLength="100" d="M{x0} {y(start):.1f}L{x1} {y(end):.1f}" stroke="{INK}" stroke-width="5" stroke-linecap="round" fill="none"/>')
    a += text(BIG, f"{start}%", x0, y(start) - 16, 24, INK, "middle")
    a += f'<g class="late">{text(BIG, f"{end:.0f}%", x1 + 38, y(end) + 26, 28, INK)}</g>'
    a += text(MONO, "0% = panic", 804, y(0) + 22, 13, INK, "end")
    rng = random.Random(4)
    for _ in range(26):
        x, s, d = rng.uniform(530, 825), rng.uniform(1.6, 3.4), rng.uniform(5, 10)
        a += (f'<circle class="snow" cx="{x:.0f}" cy="0" r="{s:.1f}" fill="{PAPER}" '
              f'style="animation-duration:{d:.1f}s;animation-delay:-{rng.uniform(0, 10):.1f}s"/>')
    angle = math.degrees(math.atan2(y(end) - y(start), x1 - x0))
    car = (f'<g transform="rotate({angle:.1f}) translate(-34 -34)">'
           f'<path d="M3 24q0-9 9-10l8-2q8-11 20-11h5q9 0 15 11l5 2q5 1 5 10v2H3z" fill="{PAPER}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
           f'<path d="M25 12q6-7 14-7v7zM43 5h2q6 0 10 7H43z" fill="{INK}"/>'
           f'<circle cx="18" cy="26" r="6.5" fill="{INK}"/><circle cx="54" cy="26" r="6.5" fill="{INK}"/>'
           f'<circle cx="18" cy="26" r="2.4" fill="{PAPER}"/><circle cx="54" cy="26" r="2.4" fill="{PAPER}"/></g>')
    a += f'<g class="car">{car}</g>'
    style = (f".car{{transform:translate({x1}px,{y(end):.1f}px);animation:drive 9s cubic-bezier(.45,0,.3,1) infinite}}"
             f"@keyframes drive{{0%,6%{{transform:translate({x0}px,{y(start):.1f}px)}}62%,100%{{transform:translate({x1}px,{y(end):.1f}px)}}}}"
             ".drain{stroke-dasharray:100;animation:drain 9s cubic-bezier(.45,0,.3,1) infinite}"
             "@keyframes drain{0%,6%{stroke-dashoffset:100}62%,100%{stroke-dashoffset:0}}"
             ".late{animation:late 9s infinite}@keyframes late{0%,58%{opacity:0}66%,100%{opacity:1}}"
             ".snow{transform:translateY(-10px);animation:snow 8s linear infinite}@keyframes snow{from{transform:translate(0,-8px)}to{transform:translate(-46px,268px)}}")
    poster("panic.svg", RED, INK, "QUESTION 1", ["Can you predict", "the battery of a car", "you have never seen?"],
           ["One winter drive: 120 km at \u22124 \u00b0C.", "Dark wedge = where it will probably land."], a, style,
           "An electric car drives through snow while its battery drains from 80 percent")


def news():
    avg = rows("news_average.csv")
    x, y = lambda d: 625 + d * 33, lambda v: 158 - v * 88
    a = f'<rect class="beam" x="{x(0) - 17}" y="30" width="34" height="246" fill="{PAPER}"/>'
    a += f'<path d="M448 {y(0)}H804" stroke="{INK}" stroke-width="1.5" stroke-dasharray="3 6"/>'
    for kind, colour in (("good", BLUE), ("bad", INK)):
        pts = [(x(r["day"]), y(r["average"])) for r in avg if r["news"] == kind]
        line = "M" + "L".join(f"{p[0]:.0f} {p[1]:.1f}" for p in pts)
        a += f'<path class="line" pathLength="100" d="{line}" fill="none" stroke="{colour}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
        for i, p in enumerate(pts):
            a += f'<circle class="pt" style="animation-delay:{i * 0.32:.2f}s" cx="{p[0]:.0f}" cy="{p[1]:.1f}" r="6" fill="{YELLOW}" stroke="{colour}" stroke-width="4"/>'
    a += text(BIG, "good news", 662, 72, 20, BLUE) + text(BIG, "bad news", 662, 262, 20, INK)
    a += text(MONO, "5 days before", 448, 298, 13, INK) + text(MONO, "5 days after", 804, 298, 13, INK, "end")
    style = (".beam{animation:beam 9s infinite}@keyframes beam{0%,16%{opacity:.25}20%{opacity:1}40%,100%{opacity:.55}}"
             ".line{stroke-dasharray:100;animation:line 9s linear infinite}@keyframes line{0%{stroke-dashoffset:100}38%,100%{stroke-dashoffset:0}}"
             ".pt{animation:pt 9s infinite both}@keyframes pt{0%,1%{opacity:0}4%,96%{opacity:1}100%{opacity:0}}")
    poster("news.svg", YELLOW, INK, "QUESTION 2", ["Does news move", "stock prices, or", "follow them?"],
           ["30 companies, 1,767 days of big news.", "Average price move, day by day."], a, style,
           "Two lines show average price moves before and after good and bad news")


def floods():
    d = rows("districts.csv")
    lon, lat = [r["longitude"] for r in d], [r["latitude"] for r in d]
    k = 244 / (max(lat) - min(lat))
    px = lambda v: 662 + (v - (max(lon) + min(lon)) / 2) * k * 0.86
    py = lambda v: 284 - (v - min(lat)) * k
    a = ""
    for r in sorted(d, key=lambda r: -r["exposed_share"]):
        x, y, size = px(r["longitude"]), py(r["latitude"]), 2.6 + 17 * math.sqrt(r["exposed_share"])
        delay = (292 - y) / 262 * 2.4
        a += f'<circle class="b" style="animation-delay:{delay:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}" fill="{PAPER}" fill-opacity=".72"/>'
    for r in d:
        if r["stable"]:
            size = 6 + 17 * math.sqrt(r["exposed_share"])
            a += f'<circle class="ring" cx="{px(r["longitude"]):.1f}" cy="{py(r["latitude"]):.1f}" r="{size:.1f}" fill="none" stroke="{YELLOW}" stroke-width="3.5"/>'
    style = (".b{transform-box:fill-box;transform-origin:center;animation:b 9s infinite both}"
             "@keyframes b{0%{transform:scale(.12)}14%{transform:scale(1.15)}20%,92%{transform:scale(1)}100%{transform:scale(.12)}}"
             ".ring{animation:ring 9s infinite}@keyframes ring{0%,38%{opacity:0}42%{opacity:1}46%{opacity:.2}50%,93%{opacity:1}98%,100%{opacity:0}}")
    poster("floods.svg", BLUE, PAPER, "QUESTION 3", ["Were poorer", "districts more", "exposed to floods?"],
           ["Pakistan 2022. Bigger = more people exposed.", "Ringed: 9 that stay top priority in every test."], a, style,
           "119 circles in the places of Pakistan's districts grow with the share of people exposed to floods")


# ---------------------------------------------------------------- the receipt
def receipt():
    w, x0, x1, y = 840, 190, 650, 0
    out, y = [], 78
    def add(s, step, **k):
        nonlocal y
        out.append(s)
        y += step
    add(text(BIG, "RECEIPT", 420, y, 46, INK, "middle"), 30)
    add(text(MONO, "claims checked before leaving the shop", 420, y, 13, INK, "middle"), 24)
    rule = lambda: f'<path d="M{x0 + 28} {y}H{x1 - 28}" stroke="{INK}" stroke-width="2" stroke-dasharray="7 6"/>'
    add(rule(), 34)
    items = [
        ("Beats a rule of thumb by", "19%", "...with an 8 in 100 chance it was luck"),
        ("Range that should hold 75%", "74.6%", "...missed by a hair, and it says so"),
        ("News predicts prices", "NO LINK", "...one extra check out of five disagrees"),
        ("Price move predicts news", "0.046", "...tiny, and a 2nd method is not sure"),
        ("Poverty links to flooding", "NO LINK", "...tested four ways, same answer"),
        ("Rain links to flooding", "+7.5", "...points more exposure per 100 mm"),
    ]
    for name, value, small in items:
        out.append(text(MONOB, value, x1 - 28, y, 14.5, INK, "end"))
        add(text(MONO, name, x0 + 28, y, 14.5, INK), 21)
        add(text(MONO, small, x0 + 28, y, 12.5, "#6B625A"), 33)
    add(rule(), 36)
    out.append(text(BIG, "never 100%", x1 - 28, y, 27, INK, "end"))
    add(text(BIG, "TOTAL CERTAINTY", x0 + 28, y, 27, INK), 30)
    rng, bx, bars = random.Random(83), x0 + 28, ""
    while bx < x1 - 32:
        b = rng.choice([2, 2, 3, 5])
        bars += f"M{bx} {y}h{b}v46h-{b}z"
        bx += b + rng.choice([2, 3, 4])
    add(f'<path d="{bars}" fill="{INK}"/>', 72)
    add(text(MONO, "no refunds on inconvenient results", 420, y, 12.5, INK, "middle"), 26)
    bottom, teeth = y, 23
    step = (x1 - x0) / teeth
    zig = "".join(f"l{-step / 2:.2f} 10l{-step / 2:.2f} -10" for _ in range(teeth))
    sheet = f'<path d="M{x0} 0H{x1}V{bottom}{zig}Z" fill="#FBF6EA"/>'
    stamp = (f'<g class="stamp"><g transform="translate(618 62) rotate(9)" opacity=".9">'
             f'<rect x="-92" y="-31" width="184" height="54" rx="7" fill="none" stroke="{RED}" stroke-width="5"/>'
             f'{text(BIG, "CHECKED", 0, 11, 35, RED, "middle")}</g></g>')
    h = bottom + 40
    slot = f'<rect x="{x0 - 34}" y="14" width="{x1 - x0 + 68}" height="16" rx="8" fill="#8B857C"/>'
    body = (f'<defs><clipPath id="c"><rect x="0" y="22" width="{w}" height="{h}"/></clipPath></defs>{slot}'
            f'<g clip-path="url(#c)"><g class="paper"><g transform="translate(0 22)">{sheet}{"".join(out)}{stamp}</g></g></g>')
    full = bottom + 12
    style = (f".paper{{animation:print 5s steps(26) both}}@keyframes print{{from{{transform:translateY(-{full}px)}}to{{transform:none}}}}"
             ".stamp{animation:stamp .35s 5.2s cubic-bezier(.2,1.6,.4,1) both;transform-box:fill-box;transform-origin:center}"
             "@keyframes stamp{from{opacity:0;transform:scale(2.4)}to{opacity:1;transform:none}}")
    svg("receipt.svg", w, round(h), body, style, "A shop receipt listing what each project could and could not show")


# ---------------------------------------------------------------- tools against projects
def evidence(name, ink, soft, line, red, yellow, blue):
    projects = [("Should I", "panic?", red), ("Fin", "Sight", yellow), ("Pakistan", "floods", blue), ("Farm", "Link", ink), ("Movie", "picks", ink)]
    tools = [("Python", "11101"), ("pandas", "11101"), ("Statistics and testing", "11100"), ("Automatic tests", "11100"),
             ("SQL", "10000"), ("Machine learning", "11001"), ("Maps", "00100"), ("Power BI", "01000"),
             ("Dashboards and live pages", "11100"), ("JavaScript", "10010"), ("React, Node and MongoDB", "00010")]
    cx = [400 + i * 96 for i in range(5)]
    body, y0, step = "", 92, 40
    for x, (p, q, c) in zip(cx, projects):
        body += text(BIG, p, x, 32, 19, c, "middle") + text(BIG, q, x, 54, 19, c, "middle")
    for r, (tool, marks) in enumerate(tools):
        y = y0 + r * step
        body += f'<path d="M24 {y + step / 2}H816" stroke="{line}"/>' + text(MID, tool, 24, y + 8, 22, ink)
        for i, m in enumerate(marks):
            if m == "1":
                body += f'<circle class="p" style="animation-delay:{(r + i) * .09:.2f}s" cx="{cx[i]}" cy="{y}" r="10.5" fill="{projects[i][2]}"/>'
            else:
                body += f'<circle cx="{cx[i]}" cy="{y}" r="2" fill="{soft}"/>'
    style = ".p{transform-box:fill-box;transform-origin:center;animation:p .5s cubic-bezier(.2,1.7,.4,1) both}@keyframes p{from{transform:scale(0)}}"
    svg(name, 840, y0 + len(tools) * step, body, style, "Which tool was used in which project")


if __name__ == "__main__":
    ART.mkdir(exist_ok=True)
    dark, light = ("#F4F1EA", "#8D96A0", "#FF6A4A", "#FFB81C", "#7C97FF"), ("#14110F", "#6B7280", "#E8411F", "#D98E00", "#2F55F0")
    for theme, c in (("dark", dark), ("light", light)):
        hero(f"dots-{theme}.svg", *c)
        hero(f"dots-{theme}-still.svg", *c, still=True)
    panic()
    news()
    floods()
    receipt()
    evidence("tools-dark.svg", dark[0], "#4B535D", "#2A313A", *dark[2:])
    evidence("tools-light.svg", light[0], "#C2C8CF", "#E3E7EB", *light[2:])
