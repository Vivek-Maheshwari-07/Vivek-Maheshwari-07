"""Draws the hackathon tickets and the tools shelf in assets/night. Edit the lists here, then run: python scripts/extras.py"""
import math
from pins import CREAM, INK, SERIF, rect, t
from skyline import MONO, OUT, SANS

MUTED = "#7d6a70"
LIFT = '<filter id="lift" x="-.2" y="-.2" width="1.4" height="1.4"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#2a1e38" flood-opacity=".3"/></filter>'

# file, title lines, subtitle lines, result, stamp, projects built, colours, tilt
TICKETS = [
    ("sfic", ["SFIC 2026"], ["Seva First Innovation", "Challenge"], "Grand Finale finalist", "finalist", ["GovResolve-AI"], "#9a7196", "#5a4672", -2.5),
    ("odoo", ["Odoo", "Hackathon 2026"], [], "Finalist", "finalist", ["AssetFlow"], "#d08a6a", "#a35a4e", 2),
    ("ibm", ["IBM", "Bobathon 2026"], [], "Team lead", "team lead", ["PharmSignals"], "#7f8fb5", "#4d5583", -1.5),
    ("sih", ["Smart India", "Hackathon 2026"], [], "Entry", "built", ["Sovereign Workbench", "SatQuery AI"], "#8fae98", "#4f716c", 2.5),
]


def ticket(no, title, sub, result, stamp, built, c1, c2, angle):
    w, h, cut = 176, 252, 166
    dots = "".join(f'<circle cx="{14 + (i * 53) % 150}" cy="{12 + (i * 37) % 140}" r="{.8 + i % 3 * .5:.1f}" fill="#fff" opacity="{.25 + i % 4 * .12:.2f}"/>' for i in range(22))
    text = t(162, 20, f"no. {no:02d}", 10, "#f6e6ee", MONO, 'text-anchor="end"') + "".join(t(14, 44 + i * 26, s, 20, CREAM, SERIF) for i, s in enumerate(title))
    text += "".join(t(14, 96 + i * 14, s, 10.5, "#f6e6ee") for i, s in enumerate(sub))
    stamp_art = (f'<g transform="translate(134 128) rotate(-14)" fill="none" stroke="{CREAM}" stroke-opacity=".85"><circle r="26" stroke-width="1.6"/><circle r="21" stroke-width=".8"/></g>'
                 + t(134, 132, stamp, 11 if len(stamp) < 9 else 9.5, CREAM, SERIF, 'font-style="italic" text-anchor="middle" transform="rotate(-14 134 128)"'))
    lower = (t(14, cut + 26, result, 13, INK, SANS, 'font-weight="600"')
             + t(14, cut + 46, "built", 10, MUTED) + "".join(t(14, cut + 64 + i * 16, s, 13.5, INK, SERIF) for i, s in enumerate(built)))
    defs = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
            f'<mask id="m"><rect width="{w}" height="{h}" rx="12" fill="#fff"/><circle cy="{cut}" r="10"/><circle cx="{w}" cy="{cut}" r="10"/></mask>{LIFT}</defs>')
    card = (f'<g mask="url(#m)">{rect(0, 0, w, cut, "url(#g)")}{dots}{rect(0, cut, w, h - cut, CREAM)}'
            f'<path d="M14 {cut}H{w - 14}" stroke="{c2}" stroke-width="1.5" stroke-dasharray="2 5"/></g>{text}{stamp_art}{lower}')
    tape = f'<g transform="translate({w / 2} 0) rotate({-angle * 2})">{rect(-24, -8, 48, 16, "#f2d3b8", 1, 'opacity=".85"')}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="280" viewBox="0 0 200 280">{defs}'
            f'<g transform="rotate({angle} 100 140) translate({(200 - w) / 2} {(280 - h) / 2})"><g filter="url(#lift)">{card}</g>{tape}</g></svg>\n')


SHELF = [
    [("Languages", ["Python", "C++", "Java", "TypeScript", "Dart", "SQL"]), ("AI and ML", ["ChromaDB", "Ollama", "scikit-learn"])],
    [("Apps", ["React", "FastAPI", "Node", "Flutter"]), ("Data and infra", ["MySQL", "MongoDB", "Docker"])],
]
SPINES = ["#8d5d74", "#e9cfc0", "#6f86a0", "#c4705f", "#5f7a68", "#d9a5a0", "#54497a", "#efbd93", "#a37c9c", "#b98c86"]
LEAN = 9


def pale(c):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return .3 * r + .59 * g + .11 * b > 160


def book(x, base, w, h, c, label, lean=0):
    ink = INK if pale(c) else CREAM
    art = (rect(0, -h, w, h, c, 2) + rect(0, -h + 10, w, 3, ink, 0, 'opacity=".3"') + rect(0, -16, w, 3, ink, 0, 'opacity=".3"')
           + rect(w - 5, -h, 5, h, "#000", 0, 'opacity=".12"') + rect(1, -h, 3, h, "#fff", 0, 'opacity=".14"'))
    cx, cy = w / 2 + 4.4, -h / 2
    art += t(cx, cy, label, 12.5, ink, SANS, f'text-anchor="middle" transform="rotate(-90 {cx:.1f} {cy:.1f})"')
    return f'<g transform="translate({x:.1f} {base}) rotate({-lean})">{art}</g>'


def row(groups, base, x, first):
    """Books stand on base; the last one of the row leans on its neighbour."""
    out, plates, n = "", "", first
    labels = [(g, l) for g, (_, ls) in enumerate(groups) for l in ls]
    for g, (name, items) in enumerate(groups):
        x0 = x
        for j, label in enumerate(items):
            h = max(92, len(label) * 7.6 + 40) + (n * 13) % 18
            w = 30 + (n * 7) % 12
            last = g == len(groups) - 1 and j == len(items) - 1
            if last:
                x += h * math.sin(math.radians(LEAN)) - 1
            out += book(x, base, w, h, SPINES[n % len(SPINES)], label, LEAN if last else 0)
            x, n = x + w + 2, n + 1
        pw = len(name) * 6.2 + 20
        plates += rect(f"{(x0 + x) / 2 - pw / 2:.1f}", base + 8, f"{pw:.1f}", 13, "#d8b27a", 2) + t(f"{(x0 + x) / 2:.1f}", base + 18, name, 10, INK, SANS, 'text-anchor="middle"')
        x += 22
    return out, plates, n


def plank(base):
    return (rect(24, base, 552, 6, "#c48f72") + rect(24, base + 6, 552, 18, "#a06f59")
            + "".join(f'<path d="M{x} {base + 24}h10v26Z" fill="#8a5b4a"/>' for x in (64, 526)))


def shelf():
    W, H, top, bottom = 600, 480, 250, 440
    books1, plates1, n = row(SHELF[0], top, 44, 0)
    books2, plates2, _ = row(SHELF[1], bottom, 44, n)
    plant = ('<g transform="translate(506 250)"><path d="M-22-40H22L16 0H-16Z" fill="#c4705f"/><path d="M8-40H22L16 0H4Z" fill="#934a48"/>'
             '<path d="M0-40C-4-80-24-96-40-104M0-40C0-86 4-110 10-128M0-40C8-76 28-88 44-92M0-40C-12-60-30-64-44-62M0-40C4-64 18-70 30-70" fill="none" stroke="#5f7a68" stroke-width="6" stroke-linecap="round"/></g>')
    frame = ('<g transform="translate(452 44)"><rect width="104" height="120" rx="3" fill="#a06f59"/><rect x="8" y="8" width="88" height="104" fill="url(#dusk)"/>'
             '<circle cx="66" cy="40" r="13" fill="#fff1dc"/><path d="M8 112V86h12V74h10v12h8V64h12v22h10V78h10v34Z" fill="#33264f"/></g>')
    pencils = "".join(f'<g transform="translate({392 + i * 9} 440) rotate({(i - 1) * 7})">{rect(-2.5, -74 + i * 6, 5, 60, c, 1)}<path d="M-2.5 {-74 + i * 6}L0 {-84 + i * 6}L2.5 {-74 + i * 6}Z" fill="#f3d7b2"/></g>'
                      for i, c in enumerate(["#c4705f", "#6f86a0", "#efbd93"]))
    jar = rect(376, 396, 44, 44, "#dfe8e6", 6, 'opacity=".55"') + rect(376, 396, 44, 5, "#fff", 2, 'opacity=".6"')
    candle = ('<circle class="glow" cx="490" cy="380" r="80" fill="url(#warm)"/>' + rect(478, 398, 24, 42, "#f6ecdf", 3) + rect(478, 398, 24, 5, "#e9dccd", 2)
              + '<path d="M490 398v-6" stroke="#2a2138" stroke-width="1.5"/><g class="flame"><path d="M490 370C482 382 484 392 490 393C496 392 498 382 490 370Z" fill="#ffcf8a"/><path d="M490 380C487 386 488 391 490 391C492 391 493 386 490 380Z" fill="#fff4dc"/></g>')
    css = ('<style>.flame{transform-origin:490px 393px;animation:fl 2.6s ease-in-out infinite}@keyframes fl{0%,100%{transform:none}40%{transform:scale(.9,1.08) skewX(3deg)}70%{transform:scale(1.05,.94) skewX(-2deg)}}'
           '.glow{animation:gl 2.6s ease-in-out infinite}@keyframes gl{50%{opacity:.7}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>')
    defs = ('<defs><linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1e0d3"/><stop offset="1" stop-color="#e0c2b9"/></linearGradient>'
            '<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b416f"/><stop offset="1" stop-color="#e0a0a0"/></linearGradient>'
            '<radialGradient id="warm"><stop offset="0" stop-color="#ffd59a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd59a" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>{css}</defs>')
    body = (rect(0, 0, W, H, "url(#wall)") + t(32, 52, "On the shelf", 28, INK, SERIF) + t(33, 76, "What I reach for after dark", 13, MUTED)
            + frame + plank(top) + books1 + plant + plates1 + plank(bottom) + books2 + jar + pencils + candle + plates2)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}<g clip-path="url(#c)">{body}</g></svg>\n'


if __name__ == "__main__":
    for no, (key, *rest) in enumerate(TICKETS, 1):
        (OUT / f"ticket-{key}.svg").write_text(ticket(no, *rest), encoding="utf-8", newline="\n")
    (OUT / "shelf.svg").write_text(shelf(), encoding="utf-8", newline="\n")
