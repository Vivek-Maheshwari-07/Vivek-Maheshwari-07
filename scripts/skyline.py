"""Draws the profile header: a night skyline built from real GitHub activity.

One building per week, one lit window per contribution. Standard library only.
Usage: python scripts/skyline.py <github-username>
"""
import datetime as dt
import math
import re
import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "night"
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Consolas,Menlo,monospace"
SERIF = "Georgia,'Times New Roman',serif"
CREAM, PLUM, LAMP = "#fff4e6", "#2a2138", "#ffcf8a"


def fetch_weeks(user):
    """Return [(first_day, contributions)] per calendar week, oldest first."""
    url = f"https://github.com/users/{user}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "profile-skyline"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()

    days = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        date = re.search(r'data-date="([\d-]+)"', tag).group(1)
        days[re.search(r'\bid="([^"]+)"', tag).group(1)] = dt.date.fromisoformat(date)
    counts = dict(re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', html))
    if len(days) < 300 or len(counts) < 300:
        sys.exit("Contribution calendar not understood; keeping the previous skyline.")

    weeks = {}
    for key, day in days.items():
        n = counts.get(key, "No")
        sunday = day - dt.timedelta(days=(day.weekday() + 1) % 7)
        weeks[sunday] = weeks.get(sunday, 0) + (0 if n == "No" else int(n.replace(",", "")))
    return sorted(weeks.items())


# The camera glides between these two x positions; HORIZON and DEPTH set the perspective.
CAMERA, HORIZON, DEPTH, GLIDE = (300, 600), 196, .062, 18
EASE = 'calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"'


def solid(points, fill):
    """A face with some corners pushed back in depth, redrawn as the camera moves.

    points: (x, y, is_back). Returns the animated face and a still one for reduced motion.
    """
    def at(cam):
        return " ".join(f"{x + (cam - x) * DEPTH * back:.1f},{y + (HORIZON - y) * DEPTH * back:.1f}" for x, y, back in points)
    a, b = at(CAMERA[0]), at(CAMERA[1])
    return (f'<polygon points="{a}" fill="{fill}"><animate attributeName="points" values="{a};{b};{a}" dur="{GLIDE}s" {EASE} repeatCount="indefinite"/></polygon>',
            f'<polygon points="{at(sum(CAMERA) / 2)}" fill="{fill}"/>')


def buildings(weeks, x0, step, ground, max_h):
    """Solid blocks, one per week. Every lit window stands for one contribution."""
    cols = 3
    rows = max(1, math.ceil(max(n for _, n in weeks) / cols))
    pitch = min(6.0, (max_h - 12) / rows)
    blocks, fronts, months, last = [], "", [], None
    lit = {LAMP: "", "#ffeac4": ""}  # one path per colour: far cheaper to animate behind than a shape per window
    late = None  # the newest window, drawn on its own so it can flicker
    for i, (day, n) in enumerate(weeks):
        x, w = x0 + i * step, step - 2
        h = 9 + (i * 7) % 5 + (math.ceil(n / cols) * pitch + 5 if n else 0)
        top = ground - h
        faces = []
        if x > CAMERA[0]:
            faces.append(solid([(x, top, 0), (x, ground, 0), (x, ground, 1), (x, top, 1)], "#231a3b"))
        if x + w < CAMERA[1]:
            faces.append(solid([(x + w, top, 0), (x + w, ground, 0), (x + w, ground, 1), (x + w, top, 1)], "#5f4474"))
        faces.append(solid([(x, top, 0), (x + w, top, 0), (x + w, top, 1), (x, top, 1)], "#9a7094"))
        front = f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{"#33264f" if n else "#3d2f5a"}"/>'
        gap = w / cols
        for k in range(n):
            wx = x + gap * (k % cols) + (gap - 2.6) / 2
            wy = top + 5 + (k // cols) * pitch
            if late:
                lit[late[0]] += late[1]
            late = (LAMP if (k * 5 + i) % 7 else "#ffeac4", f"M{wx:.1f} {wy:.1f}h2.6v{pitch * .58:.1f}h-2.6z", wx, wy)
        fronts += front
        blocks.append((abs(x - sum(CAMERA) / 2), "".join(a for a, _ in faces), "".join(b for _, b in faces)))
        middle = day + dt.timedelta(days=6)
        if middle.month != last:
            if last is not None and i < len(weeks) - 1:
                months.append((x, middle.strftime("%b")))
            last = middle.month
    # Depth faces go outermost first, then every front, since nothing sits before the front plane.
    blocks.sort(key=lambda b: -b[0])
    moving, still = "".join(b[1] for b in blocks), "".join(b[2] for b in blocks)
    windows = "".join(f'<path class="lit" d="{d}" fill="{c}"/>' for c, d in lit.items())
    if late:
        windows += f'<circle class="late" cx="{late[2] + 1.3:.1f}" cy="{late[3] + 2:.1f}" r="7" fill="#ffcf8a" opacity=".45"/><path class="late" d="{late[1]}" fill="#fff6dc"/>'
    return f'<g class="move">{moving}</g><g class="still">{still}</g>{fronts}{windows}', months


def far_city(width, ground):
    """Hazy, unlit silhouettes behind the skyline, for depth only."""
    x, i, out = -30, 0, []
    while x < width + 30:
        w = 22 + (i * 13) % 27
        h = 48 + (i * 29) % 52
        out.append(f'<rect x="{x}" y="{ground - h}" width="{w + .5}" height="{h}" fill="#85618a"/><rect x="{x}" y="{ground - h}" width="5" height="{h}" fill="#6f4f7b"/>')
        x, i = x + w, i + 1
    return f'<g opacity=".8">{"".join(out)}</g>'


def hill(ground, base, amp, seed, fill):
    pts = "L".join(f"{x},{base + amp * (math.sin(x / 97 + seed) + .45 * math.sin(x / 39 + seed * 2)):.1f}" for x in range(-36, W + 49, 12))
    return f'<path d="M-36,{ground}L{pts}L{W + 36},{ground}Z" fill="{fill}"/>'


def fairy_lights():
    """Two swags of string lights along the top edge."""
    wire, bulbs = "", ["", "", "", ""]  # four groups twinkle out of step
    for a, b, sag in [(-20, 300, 34), (300, 590, 28), (590, 870, 36)]:
        wire += f"M{a} 8Q{(a + b) / 2} {8 + sag * 2} {b} 8"
        for k in range(1, 9):
            u = k / 9
            x, y = a + (b - a) * u, 8 + 4 * sag * u * (1 - u)
            bulbs[k * 3 % 4] += (f'<circle cx="{x:.0f}" cy="{y + 7:.0f}" r="9" fill="#ffcf8a" opacity=".28"/>'
                      f'<ellipse cx="{x:.0f}" cy="{y + 7:.0f}" rx="3" ry="4.2" fill="#fff0cf"/>')
    return f'<path d="{wire}" fill="none" stroke="#1f1833" stroke-width="1.4"/>' + "".join(f'<g class="bulb" style="animation-delay:-{i * 1.25}s">{b}</g>' for i, b in enumerate(bulbs))


SILL_ITEMS = """<g transform="translate(20 {y})"><rect x="0" y="-11" width="62" height="11" rx="2" fill="#8d5d74"/><rect x="5" y="-21" width="54" height="10" rx="2" fill="#e9cfc0"/><rect x="2" y="-32" width="56" height="11" rx="2" fill="#6f86a0"/>
<path d="M19-54H43L39-32H23Z" fill="#c4705f"/><path d="M31-54C28-76 18-84 10-88M31-54C31-80 33-90 37-100M31-54C36-72 46-78 54-80M31-54C25-64 16-66 8-66" fill="none" stroke="#4f6b5c" stroke-width="4.5" stroke-linecap="round"/></g>
<g transform="translate(112 {y}) scale(1.22)" fill="#2a2138"><path class="tail" d="M20-5C35 0 40-12 33-20" fill="none" stroke="#2a2138" stroke-width="5" stroke-linecap="round"/>
<path d="M-15 0C-20-16-12-31-7-36C-14-41-15-50-12-61L-4-54H5L13-61C16-50 14-41 8-36C17-29 25-14 21 0Z"/></g>"""

W, H, GROUND = 840, 460, 384


def scene(weeks, total):
    step = 12.5
    city, months = buildings(weeks, W - step * len(weeks) - 6, step, GROUND, 190)
    labels = "".join(f'<text x="{x:.1f}" y="{GROUND + 29}">{m}</text>' for x, m in months)
    # Golden-angle scatter keeps the stars from lining up; none land behind the text or the moon.
    stars = ""
    for i in range(110):
        d, a = 520 * math.sqrt((i + .5) / 110), i * 2.39996
        x, y = 440 + d * math.cos(a), 110 + d * .36 * math.sin(a)
        if 0 < x < W and 46 < y < 235 and not (x < 530 and 66 < y < 196) and math.hypot(x - 676, y - 168) > 92:
            stars += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{.7 + i % 3 * .4:.1f}" opacity="{.45 + i % 4 * .15:.2f}"/>'
    clouds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx * 1.15:.0f}" ry="{ry * 1.9:.0f}" fill="url(#cl)" opacity="{o}"/>' for x, y, rx, ry, c, o in [
        (610, 206, 120, 11, "#f3c0b8", .75), (742, 190, 110, 9, "#f7cfc0", .6), (700, 222, 170, 12, "#eeb0ac", .6),
        (120, 236, 190, 13, "#d79aae", .5), (330, 252, 170, 11, "#eeb0ac", .5), (40, 262, 120, 10, "#f3c0b8", .45), (520, 268, 200, 11, "#f7cfc0", .45)])
    craters = "".join(f'<circle cx="{x + o}" cy="{y}" r="{q}" fill="#e9c6a8" opacity=".75"/><circle cx="{x + o + q * .18:.1f}" cy="{y + q * .18:.1f}" r="{q * .78:.1f}" fill="#f4d9bd"/>'
                      for o in (-200, 0, 200) for x, y, q in [(630, 148, 13), (668, 190, 17), (700, 140, 9), (742, 176, 14), (776, 138, 11), (790, 200, 8), (650, 216, 7)])
    depth = "".join(f'<text class="name" x="{40 + d}" y="{122 + d}" font-size="54" fill="{"#54386a" if d > 1 else "#a8708c"}">Vivek Maheshwari</text>' for d in (4, 3, 2, 1))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="d">
<desc id="d">Dusk skyline with one building per week and one lit window for each of {total} contributions this past year</desc>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#39305f"/><stop offset=".34" stop-color="#6b4f84"/><stop offset=".62" stop-color="#b57a94"/><stop offset=".84" stop-color="#efb09c"/><stop offset="1" stop-color="#f8d2ae"/></linearGradient>
<radialGradient id="halo"><stop offset=".3" stop-color="#ffeccc" stop-opacity=".6"/><stop offset="1" stop-color="#ffd9b8" stop-opacity="0"/></radialGradient>
<radialGradient id="cl"><stop offset="0" stop-color="#fbd3c4" stop-opacity=".95"/><stop offset=".55" stop-color="#f3bdb6" stop-opacity=".55"/><stop offset="1" stop-color="#eeb0ac" stop-opacity="0"/></radialGradient>
<radialGradient id="ball" cx=".36" cy=".34" r=".78"><stop offset="0" stop-color="#fffaf0" stop-opacity=".75"/><stop offset=".45" stop-color="#ffe9c9" stop-opacity="0"/><stop offset="1" stop-color="#a8607a" stop-opacity=".62"/></radialGradient>
<clipPath id="disc"><circle cx="676" cy="168" r="62"/></clipPath>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<style>.still{{display:none}}.far,.mid,.near,.front{{animation:far {GLIDE}s cubic-bezier(.45,0,.55,1) infinite}}.mid{{animation-name:mid}}.near{{animation-name:near}}.front{{animation-name:front}}
@keyframes far{{0%,100%{{transform:translateX(-20px)}}50%{{transform:translateX(20px)}}}}@keyframes mid{{0%,100%{{transform:translateX(-14px)}}50%{{transform:translateX(14px)}}}}
@keyframes near{{0%,100%{{transform:translateX(-9px)}}50%{{transform:translateX(9px)}}}}@keyframes front{{0%,100%{{transform:translateX(7px)}}50%{{transform:translateX(-7px)}}}}
.turn{{animation:turn 36s linear infinite}}@keyframes turn{{to{{transform:translateX(200px)}}}}.drift{{animation:drift 30s ease-in-out infinite alternate}}@keyframes drift{{from{{transform:translateX(-34px)}}to{{transform:translateX(34px)}}}}
.shoot{{opacity:0;animation:shoot 13s linear infinite}}@keyframes shoot{{0%,86%{{opacity:0;transform:translate(0,0)}}88%{{opacity:.95}}94%,100%{{opacity:0;transform:translate(-190px,76px)}}}}
.late{{animation:late 7s steps(1) infinite}}@keyframes late{{0%,62%,70%,100%{{opacity:1}}64%,68%{{opacity:.15}}}}.bulb{{animation:b 5s ease-in-out infinite}}.tail{{transform-origin:20px -5px;animation:t 6s ease-in-out infinite}}
@keyframes b{{50%{{opacity:.45}}}}@keyframes t{{0%,60%,100%{{transform:rotate(0)}}75%{{transform:rotate(9deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.move{{display:none}}.still{{display:inline}}}}
/* Applies when the image itself is displayed narrow, as on a phone. */
@media (max-width:520px){{.name{{font-size:69px}}.tag{{font-size:34px;transform:translateY(16px)}}.wide{{display:none}}.cap{{font-size:24px;transform:translateY(-9px)}}}}</style></defs>
<g clip-path="url(#frame)"><rect width="{W}" height="{GROUND}" fill="url(#sky)"/><g fill="{CREAM}">{stars}</g>
<path class="shoot" d="M600 62l46-18" stroke="{CREAM}" stroke-width="2" stroke-linecap="round"/>
<g class="far"><circle cx="676" cy="168" r="150" fill="url(#halo)"/><circle cx="676" cy="168" r="62" fill="#fff1d9"/>
<g clip-path="url(#disc)"><g class="turn">{craters}</g></g><circle cx="676" cy="168" r="62" fill="url(#ball)"/></g>
<g class="drift">{clouds}</g>
<g class="far">{hill(GROUND, 292, 12, .6, "#cf8f9d")}</g><g class="mid">{hill(GROUND, 318, 11, 2.7, "#ab7594")}</g><g class="near">{far_city(W, GROUND)}</g>
<rect y="{GROUND + (HORIZON - GROUND) * DEPTH:.1f}" width="{W}" height="30" fill="#5b4270"/>{city}
<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#dcbbae"/><rect y="{GROUND}" width="{W}" height="9" fill="#f6e3d3"/><rect y="{GROUND + 9}" width="{W}" height="4" fill="#b98f88" opacity=".5"/>
<g class="front">{SILL_ITEMS.format(y=GROUND + 3)}</g>
<g class="wide" font-family="{SANS}" font-size="11.5" fill="#5d4358">{labels}</g>
<text class="cap" x="{W / 2}" y="{H - 17}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="15" fill="{PLUM}">{total:,} contributions, one lit window each</text>
{fairy_lights()}
<g font-family="{SERIF}" fill="{CREAM}">{depth}<text class="name" x="40" y="122" font-size="54">Vivek Maheshwari</text>
<text class="tag" x="42" y="158" font-size="20" font-style="italic">I build AI that has to be right</text>
<text class="wide" x="42" y="184" font-size="15.5" font-family="{SANS}">Cited answers, checked evidence, honest “I don’t know”</text></g></g></svg>
"""


def dawn(weeks):
    """The closing scene: the same city at sunrise, its lights going out left to right."""
    W2, H2, G = 840, 330, 262
    cols = 3
    rows = max(1, math.ceil(max(n for _, n in weeks) / cols))
    pitch, step = min(6.0, 130 / rows), 12.5
    x0 = W2 - step * len(weeks) - 6
    fronts, bins = "", [""] * 6
    for i, (_, n) in enumerate(weeks):
        x, w = x0 + i * step, step - 2
        h = 9 + (i * 7) % 5 + (math.ceil(n / cols) * pitch + 5 if n else 0)
        top = G - h
        fronts += f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
        gap = w / cols
        for k in range(n):
            wx, wy = x + gap * (k % cols) + (gap - 2.6) / 2, top + 5 + (k // cols) * pitch
            bins[i * 6 // len(weeks)] += f"M{wx:.1f} {wy:.1f}h2.6v{pitch * .58:.1f}h-2.6z"
    windows = "".join(f'<path class="off" style="animation-delay:{b * .9:.1f}s" d="{d}"/>' for b, d in enumerate(bins))
    hills = "".join(f'<path d="M-10 {G}' + "".join(f"L{x} {base + amp * math.sin(x / 90 + seed):.1f}" for x in range(-10, W2 + 21, 20)) + f'L{W2 + 10} {G}Z" fill="{c}"/>'
                    for base, amp, seed, c in [(212, 10, .4, "#eab9b0"), (230, 9, 2.2, "#d7a4ad")])
    far, x, i = "", -20, 0
    while x < W2 + 20:
        w = 22 + (i * 13) % 27
        h = 40 + (i * 29) % 46
        far += f'<rect x="{x}" y="{G - h}" width="{w + .5}" height="{h}"/>'
        x, i = x + w, i + 1
    birds = "".join(f'<path class="flap" style="transform-origin:{bx + 9}px {by}px;animation-delay:-{k * .3:.1f}s" d="M{bx} {by}q5-6 9 0q4-6 9 0" fill="none" stroke="#5a4668" stroke-width="1.6" stroke-linecap="round"/>'
                    for k, (bx, by) in enumerate([(0, 20), (26, 10), (46, 28)]))
    zs = "".join(f'<text class="zz" style="animation-delay:-{k * 1.3:.1f}s" x="{92 + k * 7}" y="{G - 30 - k * 4}" font-family="{SERIF}" font-style="italic" font-size="{15 - k * 3}" fill="{PLUM}">z</text>' for k in range(3))
    css = ("<style>.off{animation:off 14s ease-in-out infinite backwards}@keyframes off{0%,12%{opacity:1}30%,82%{opacity:.06}95%,100%{opacity:1}}"
           ".sun{animation:sun 16s ease-in-out infinite alternate}@keyframes sun{from{transform:translateY(34px)}to{transform:translateY(-6px)}}"
           ".fly{animation:fly 26s linear infinite}@keyframes fly{from{transform:translate(-90px,70px)}to{transform:translate(900px,10px)}}"
           ".flap{animation:flap .9s ease-in-out infinite}@keyframes flap{50%{transform:scaleY(.3)}}.drift{animation:drift 30s ease-in-out infinite alternate}@keyframes drift{from{transform:translateX(-30px)}to{transform:translateX(30px)}}"
           ".zz{animation:zz 4s linear infinite}@keyframes zz{0%{opacity:0;transform:none}25%{opacity:.9}100%{opacity:0;transform:translate(10px,-26px)}}"
           ".tail{transform-origin:20px -5px;animation:tail 6s ease-in-out infinite}@keyframes tail{0%,60%,100%{transform:rotate(0)}75%{transform:rotate(6deg)}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
           "@media (max-width:520px){.name{font-size:66px}.sub{font-size:30px;transform:translateY(20px)}.cap{font-size:24px;transform:translateY(-6px)}}</style>")
    clouds = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#cl2)"/>' for cx, cy, rx, ry in [(560, 96, 150, 18), (700, 130, 130, 14), (250, 150, 160, 14), (80, 178, 120, 12)])
    cat = (f'<g transform="translate(110 {G + 4})" fill="#2a2138"><path d="M-30 0C-34-22-12-30 8-28C28-26 38-14 36 0Z"/><circle cx="-26" cy="-14" r="12"/>'
           '<path d="M-37-21L-36-34L-28-24ZM-22-25L-16-36L-14-22Z"/><path d="M36-2C42 5 20 9-8 4" fill="none" stroke="#2a2138" stroke-width="5" stroke-linecap="round"/></g>')
    mug = f'<g transform="translate(176 {G + 4})"><path d="M22-17h4a5 5 0 0 1 0 11h-4" fill="none" stroke="#d98873" stroke-width="3"/><path d="M0-22H22V-3a4 4 0 0 1-4 4H4a4 4 0 0 1-4-4Z" fill="#d98873"/></g>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}" role="img" aria-labelledby="d">
<desc id="d">Dawn over the same city, its lights going out one by one while the cat sleeps. Shipped by morning</desc>
<defs><linearGradient id="sky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9a5d2"/><stop offset=".45" stop-color="#dcb5c9"/><stop offset=".78" stop-color="#f7c4ae"/><stop offset="1" stop-color="#ffdca6"/></linearGradient>
<radialGradient id="sunhalo"><stop offset=".25" stop-color="#fff3d2" stop-opacity=".9"/><stop offset="1" stop-color="#ffe2b0" stop-opacity="0"/></radialGradient>
<radialGradient id="cl2"><stop offset="0" stop-color="#fff0e4" stop-opacity=".9"/><stop offset="1" stop-color="#ffe6da" stop-opacity="0"/></radialGradient>
<clipPath id="frame2"><rect width="{W2}" height="{H2}" rx="20"/></clipPath>{css}</defs>
<g clip-path="url(#frame2)"><rect width="{W2}" height="{G}" fill="url(#sky2)"/>
<g class="sun"><circle cx="450" cy="{G - 62}" r="170" fill="url(#sunhalo)"/><circle cx="450" cy="{G - 62}" r="46" fill="#fff4d8"/></g>
<g class="drift">{clouds}</g><g class="fly"><g transform="translate(0 40)">{birds}</g></g>{hills}
<g fill="#b597b2" opacity=".85">{far}</g><g fill="#6f5d8c">{fronts}</g><g fill="#ffe3ae">{windows}</g>
<rect y="{G}" width="{W2}" height="{H2 - G}" fill="#e8cfc2"/><rect y="{G}" width="{W2}" height="9" fill="#f8ebe0"/><rect y="{G + 9}" width="{W2}" height="4" fill="#c9a59a" opacity=".5"/>
{cat}{zs}{mug}
<text class="cap" x="{W2 / 2}" y="{H2 - 20}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="15" fill="{PLUM}">thanks for stopping by</text>
<text class="name" x="40" y="80" font-family="{SERIF}" font-size="44" fill="{PLUM}">shipped by morning</text>
<text class="sub" x="42" y="112" font-family="{SANS}" font-size="16" fill="#4a3a55">Open to AI/ML and full-stack internships</text></g></svg>
"""


def main(user):
    weeks = fetch_weeks(user)
    total = sum(n for _, n in weeks)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "skyline.svg").write_text(scene(weeks, total), encoding="utf-8", newline="\n")
    (OUT / "dawn.svg").write_text(dawn(weeks), encoding="utf-8", newline="\n")
    print(f"{len(weeks)} weeks, {total} contributions, busiest week {max(n for _, n in weeks)}")


if __name__ == "__main__":
    main(sys.argv[1])
