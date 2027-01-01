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


def buildings(weeks, x0, step, ground, max_h):
    """Every window that is lit stands for one contribution."""
    cols = 3
    rows = max(1, math.ceil(max(n for _, n in weeks) / cols))
    pitch = min(6.0, (max_h - 12) / rows)
    out, months, last = [], [], None
    for i, (day, n) in enumerate(weeks):
        x, w = x0 + i * step, step - 2
        h = 9 + (i * 7) % 5 + (math.ceil(n / cols) * pitch + 5 if n else 0)
        top = ground - h
        out.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{"#33264f" if n else "#3d2f5a"}"/>')
        gap = w / cols
        for k in range(n):
            wx = x + gap * (k % cols) + (gap - 2.6) / 2
            wy = top + 5 + (k // cols) * pitch
            out.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="2.6" height="{pitch * .58:.1f}" '
                       f'fill="{LAMP if (k * 5 + i) % 7 else "#ffeac4"}"/>')
        middle = day + dt.timedelta(days=6)
        if middle.month != last:
            if last is not None and i < len(weeks) - 1:
                months.append((x, middle.strftime("%b")))
            last = middle.month
    return "".join(out), months


def far_city(width, ground):
    """Hazy, unlit silhouettes behind the skyline, for depth only."""
    x, i, out = 0, 0, []
    while x < width:
        w = 22 + (i * 13) % 27
        h = 40 + (i * 29) % 52
        out.append(f'<rect x="{x}" y="{ground - h}" width="{w + .5}" height="{h}"/>')
        x, i = x + w, i + 1
    return f'<g fill="#85618a" opacity=".75">{"".join(out)}</g>'


def hill(ground, base, amp, seed, fill):
    pts = "L".join(f"{x},{base + amp * (math.sin(x / 97 + seed) + .45 * math.sin(x / 39 + seed * 2)):.1f}" for x in range(0, W + 13, 12))
    return f'<path d="M0,{ground}L{pts}L{W},{ground}Z" fill="{fill}"/>'


def fairy_lights():
    """Two swags of string lights along the top edge."""
    wire, bulbs = "", ""
    for a, b, sag in [(-20, 300, 34), (300, 590, 28), (590, 870, 36)]:
        wire += f"M{a} 8Q{(a + b) / 2} {8 + sag * 2} {b} 8"
        for k in range(1, 9):
            u = k / 9
            x, y = a + (b - a) * u, 8 + 4 * sag * u * (1 - u)
            bulbs += (f'<g class="bulb" style="animation-delay:-{(k * 1.7) % 5:.1f}s"><circle cx="{x:.0f}" cy="{y + 7:.0f}" r="9" fill="#ffcf8a" opacity=".28"/>'
                      f'<ellipse cx="{x:.0f}" cy="{y + 7:.0f}" rx="3" ry="4.2" fill="#fff0cf"/></g>')
    return f'<path d="{wire}" fill="none" stroke="#1f1833" stroke-width="1.4"/>{bulbs}'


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
    clouds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{o}"/>' for x, y, rx, ry, c, o in [
        (610, 206, 120, 11, "#f3c0b8", .75), (742, 190, 110, 9, "#f7cfc0", .6), (700, 222, 170, 12, "#eeb0ac", .6),
        (120, 236, 190, 13, "#d79aae", .5), (330, 252, 170, 11, "#eeb0ac", .5), (40, 262, 120, 10, "#f3c0b8", .45), (520, 268, 200, 11, "#f7cfc0", .45)])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="d">
<desc id="d">Dusk skyline with one building per week and one lit window for each of {total} contributions this past year</desc>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#39305f"/><stop offset=".34" stop-color="#6b4f84"/><stop offset=".62" stop-color="#b57a94"/><stop offset=".84" stop-color="#efb09c"/><stop offset="1" stop-color="#f8d2ae"/></linearGradient>
<radialGradient id="halo"><stop offset=".3" stop-color="#ffeccc" stop-opacity=".6"/><stop offset="1" stop-color="#ffd9b8" stop-opacity="0"/></radialGradient>
<filter id="haze" x="-.3" y="-1" width="1.6" height="3"><feGaussianBlur stdDeviation="7"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .45  0 0 0 0 .45  0 0 0 1.1 -.42"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<style>.bulb{{animation:b 5s ease-in-out infinite}}.tail{{transform-origin:20px -5px;animation:t 6s ease-in-out infinite}}
@keyframes b{{50%{{opacity:.45}}}}@keyframes t{{0%,60%,100%{{transform:rotate(0)}}75%{{transform:rotate(9deg)}}}}
@media (prefers-reduced-motion:reduce){{.bulb,.tail{{animation:none}}}}
/* Applies when the image itself is displayed narrow, as on a phone. */
@media (max-width:520px){{.name{{font-size:69px}}.tag{{font-size:34px;transform:translateY(16px)}}.wide{{display:none}}.cap{{font-size:24px;transform:translateY(-9px)}}}}</style></defs>
<g clip-path="url(#frame)"><rect width="{W}" height="{GROUND}" fill="url(#sky)"/><g fill="{CREAM}">{stars}</g>
<circle cx="676" cy="168" r="150" fill="url(#halo)"/><circle cx="676" cy="168" r="62" fill="#fff1d9"/>
<g fill="#f3d9bd" opacity=".55"><circle cx="655" cy="150" r="13"/><circle cx="694" cy="182" r="18"/><circle cx="698" cy="140" r="7"/><circle cx="660" cy="192" r="8"/></g>
<g filter="url(#haze)">{clouds}</g>
{hill(GROUND, 292, 12, .6, "#cf8f9d")}{hill(GROUND, 318, 11, 2.7, "#ab7594")}{far_city(W, GROUND)}{city}
<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#dcbbae"/><rect y="{GROUND}" width="{W}" height="9" fill="#f6e3d3"/><rect y="{GROUND + 9}" width="{W}" height="4" fill="#b98f88" opacity=".5"/>
{SILL_ITEMS.format(y=GROUND + 3)}
<g class="wide" font-family="{SANS}" font-size="11.5" fill="#5d4358">{labels}</g>
<text class="cap" x="{W / 2}" y="{H - 17}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="15" fill="{PLUM}">{total:,} contributions, one lit window each</text>
{fairy_lights()}
<g font-family="{SERIF}" fill="{CREAM}"><text class="name" x="40" y="122" font-size="54">Vivek Maheshwari</text>
<text class="tag" x="42" y="158" font-size="20" font-style="italic">I build AI that has to be right</text>
<text class="wide" x="42" y="184" font-size="15.5" font-family="{SANS}">Cited answers, checked evidence, honest “I don’t know”</text></g>
<rect width="{W}" height="{H}" filter="url(#grain)" opacity=".2"/></g></svg>
"""


def main(user):
    weeks = fetch_weeks(user)
    total = sum(n for _, n in weeks)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "skyline.svg").write_text(scene(weeks, total), encoding="utf-8", newline="\n")
    print(f"{len(weeks)} weeks, {total} contributions, busiest week {max(n for _, n in weeks)}")


if __name__ == "__main__":
    main(sys.argv[1])
