"""Draws the pinboard in assets/night. Edit text or art here, then run: python scripts/pins.py

GitHub cannot do masonry, so each image is one column holding two stacked pins. Three of them
side by side share a height while the splits inside land at different levels.
"""
import math
from html import escape
from skyline import MONO, OUT, SANS

W, H, GAP = 264, 640, 10
CREAM, INK = "#f6ecdf", "#2a2138"
SERIF = "Georgia,'Times New Roman',serif"


def t(x, y, s, size=12, fill=CREAM, font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def sky(name, *stops):
    parts = "".join(f'<stop offset="{i / (len(stops) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(stops))
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">{parts}</linearGradient>'


def ridge(h, base, amp, seed, fill):
    pts = [f"{x},{base + amp * (math.sin(x / 41 + seed) + .5 * math.sin(x / 17 + seed * 2.3)):.1f}" for x in range(0, W + 9, 8)]
    return f'<path d="M0,{h}L{"L".join(pts)}L{W},{h}Z" fill="{fill}"/>'


# ---- scenes: each takes its height and returns (defs, art) ----

def sea(h):
    hz = h * .62
    glints = "".join(rect(f"{150 - w / 2 + (i * 37 % 17) - 8:.0f}", f"{hz + 5 + i * 7:.0f}", w, 2, "#ffe9cf", 1, f'opacity="{.85 - i * .07:.2f}"')
                     for i, w in enumerate([44, 30, 52, 26, 40, 20, 34, 16, 24, 12]))
    clouds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .16:.0f}" fill="#f3c6bd" opacity=".38"/>'
                     for x, y, r in [(40, 92, 70), (96, 104, 60), (232, 66, 58), (214, 122, 80), (20, 128, 54)])
    return (sky("sea", "#4b416f", "#a9789a", "#f0b7a4") + sky("wat", "#a8748f", "#3d3560"),
            rect(0, 0, W, h, "url(#sea)") + '<circle cx="150" cy="78" r="60" fill="#fff1dc" opacity=".25" filter="url(#soft)"/>'
            '<circle cx="150" cy="78" r="27" fill="#fff1dc"/>' + f'<g filter="url(#haze)">{clouds}</g>'
            + rect(0, hz, W, h - hz, "url(#wat)") + glints)


def quote(h):
    c = h / 2
    return ("", rect(0, 0, W, h, "#ecdccb")
            + '<g fill="none" stroke="#8a6d78" stroke-width="1.4" stroke-linecap="round"><path d="M196 300C210 240 214 190 206 128"/></g>'.replace("300", str(h)).replace("240", str(h - 50)).replace("190", str(h - 90)).replace("128", str(h - 130))
            + "".join(f'<ellipse cx="0" cy="-11" rx="5" ry="12" fill="#a9808c" opacity=".75" transform="translate({x} {h - dy}) rotate({a})"/>'
                      for x, dy, a in [(203, 30, 50), (205, 46, -52), (209, 62, 48), (210, 78, -50), (210, 94, 46), (209, 110, -46), (206, 128, 4)])
            + "".join(t(28, c - 34 + i * 31, s, 25, INK, SERIF, 'font-style="italic"') for i, s in enumerate(["the city sleeps,", "the code", "compiles"])))


def rain(h):
    glow = "".join(f'<circle cx="{(i * 71 + 20) % W}" cy="{h * .42 + (i * 47) % (h * .5):.0f}" r="{9 + i * 5 % 13}" fill="{["#f7c48b", "#ef9f9a", "#c9a5dd", "#ffe2b8"][i % 4]}" opacity="{.38 + (i % 3) * .16:.2f}"/>' for i in range(25))
    drops = "".join(f'<ellipse cx="{(i * 89 + 13) % W}" cy="{(i * 53 + 11) % h}" rx="{1.3 + i % 3 * .6:.1f}" ry="{1.9 + i % 3 * .9:.1f}" fill="#fff" opacity="{.28 + i % 4 * .1:.2f}"/>' for i in range(75))
    trails = "".join(f'<path d="M{x} {y}v{n}" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".26"/>' for x, y, n in [(38, 30, 74), (92, 96, 88), (171, 18, 110), (222, 130, 80), (134, 190, 62)])
    frame = rect(128, 0, 8, h, "#1b1630") + rect(0, h * .36, W, 7, "#1b1630")
    return (sky("rn", "#2b2547", "#54406a", "#8d5d74"),
            rect(0, 0, W, h, "url(#rn)") + f'<g filter="url(#bokeh)">{glow}</g>' + trails + drops + frame)


def hills(h):
    birds = "".join(f'<path d="M{x} {y}q5-5 9 0q4-5 9 0" fill="none" stroke="#5a4668" stroke-width="1.5" stroke-linecap="round"/>' for x, y in [(70, 62), (98, 50), (118, 70)])
    return (sky("hl", "#cfa8b8", "#f2c6b0", "#f8dcc0"),
            rect(0, 0, W, h, "url(#hl)") + '<circle cx="190" cy="82" r="24" fill="#fff3e0"/>' + birds
            + ridge(h, h * .50, 13, .4, "#c99bac") + ridge(h, h * .61, 15, 2.1, "#a37c9c") + ridge(h, h * .73, 15, 3.9, "#755c86") + ridge(h, h * .86, 11, 5.2, "#473d66"))


def cat(h):
    stars = "".join(f'<circle cx="{132 + 92 * math.sqrt((i + .5) / 24) * math.cos(i * 2.4):.0f}" cy="{112 + 78 * math.sqrt((i + .5) / 24) * math.sin(i * 2.4):.0f}" r="{.8 + i % 3 * .4:.1f}" fill="#fff" opacity=".7"/>' for i in range(24))
    return (sky("ct", "#332c5c", "#7d5f8e", "#e0a0a0"),
            rect(0, 0, W, h, "#d9b9ae") + rect(30, 22, 204, h - 74, "url(#ct)", 102) + stars
            + '<circle cx="176" cy="84" r="19" fill="#fff1dc"/>'
            + rect(14, h - 54, 236, 10, "#f6ecdf", 3) + rect(0, h - 44, W, 44, "#c7a198")
            + f'<g transform="translate(104 {h - 54}) scale(1.35)" fill="#2a2138"><path class="tail" d="M20-5C35 0 40-12 33-20" fill="none" stroke="#2a2138" stroke-width="5" stroke-linecap="round"/><path d="M-15 2C-20-16-12-31-7-36C-14-41-15-50-12-61L-4-54H5L13-61C16-50 14-41 8-36C17-29 25-14 21 2Z"/></g>'
            + f'<g transform="translate(186 {h - 54})"><path d="M0-22H24L20 0H4Z" fill="#b8655c"/><path d="M12-22C10-40 2-46-4-50M12-22C12-44 14-52 16-60M12-22C16-38 24-42 30-44" fill="none" stroke="#5f7a68" stroke-width="3.5" stroke-linecap="round"/></g>')


def vinyl(h):
    cy = h * .44
    grooves = "".join(f'<circle cx="132" cy="{cy:.0f}" r="{r}" fill="none" stroke="#4b405f" stroke-width="1"/>' for r in range(38, 88, 7))
    return ("", rect(0, 0, W, h, "#c58f92") + rect(26, cy - 98, 212, 196, "#e9cfc0", 8)
            + f'<circle cx="132" cy="{cy:.0f}" r="90" fill="#2a2138"/>' + grooves
            + f'<circle cx="132" cy="{cy:.0f}" r="31" fill="#f0b48c"/><circle cx="132" cy="{cy:.0f}" r="23" fill="none" stroke="#b8655c" stroke-width="2"/><circle cx="132" cy="{cy:.0f}" r="4" fill="#e9cfc0"/>'
            + f'<path d="M224 {cy - 84:.0f}V{cy + 18:.0f}L188 {cy + 46:.0f}" fill="none" stroke="#f6ecdf" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
            + t(26, h - 34, "lo-fi beats", 20, "#fff6ea", SERIF, 'font-style="italic"') + t(26, h - 15, "late night builds", 12.5, "#fff6ea"))


# ---- projects ----

def paper(x, y, w, h, rot, body):
    return f'<g transform="translate({x} {y}) rotate({rot})" filter="url(#lift)">{rect(0, 0, w, h, CREAM, 3)}{body}</g>'


def rule(x, y, w, c="#cdbdb2"):
    return rect(x, y, w, 5, c, 2.5)


def tape(x, y, rot):
    return f'<g transform="translate({x} {y}) rotate({rot})">{rect(-26, -8, 52, 16, "#f2d3b8", 1, 'opacity=".85"')}</g>'


def gov(h):
    back = paper(104, 48, 124, 166, 8, "".join(rule(16, 24 + i * 16, w) for i, w in enumerate([92, 78, 88, 60])))
    front = paper(40, 46, 138, 186, -5, t(16, 30, "Resolution", 15, INK, SERIF) + rule(16, 46, 104) + rule(16, 60, 88)
                  + rect(10, 76, 118, 42, "#f3bd86", 3) + rule(16, 86, 100, "#7a5140") + rule(16, 101, 70, "#7a5140")
                  + rule(16, 130, 96) + rule(16, 144, 60) + t(16, 171, "page, date, quote", 10.5, "#7d6a70", MONO))
    return sky("gv", "#8a6488", "#5a4672"), rect(0, 0, W, h, "url(#gv)") + back + front + tape(104, 46, -8)


def prov(h):
    def polaroid(x, y, s, rot):
        pic = ('<rect x="9" y="9" width="112" height="100" fill="#e9a99a"/><circle cx="84" cy="42" r="13" fill="#fff1dc"/>'
               '<path d="M9 109V84L42 50L70 82L86 66L121 98V109Z" fill="#54497a"/>')
        return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})" filter="url(#lift)">{rect(0, 0, 130, 138, CREAM, 2)}{pic}</g>'
    # The same three features, found in both prints.
    def place(px, py, x, y, s, rot):
        a = math.radians(rot)
        return x + s * (px * math.cos(a) - py * math.sin(a)), y + s * (px * math.sin(a) + py * math.cos(a))
    A, B = (26, 40, 1, -6), (152, 124, .68, 9)
    links = ""
    for p in [(84, 42), (42, 50), (86, 66)]:
        (ax, ay), (bx, by) = place(*p, *A), place(*p, *B)
        links += f'<path d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}" stroke="#fff" stroke-width="1.4" stroke-dasharray="3 3"/>'
        links += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#6c86a8" stroke="#fff" stroke-width="1.6"/>' for x, y in ((ax, ay), (bx, by)))
    return sky("pv", "#8ea3bd", "#5d6690"), rect(0, 0, W, h, "url(#pv)") + polaroid(*A) + tape(88, 36, -6) + polaroid(*B) + links


def pharm(h):
    pill = ('<g transform="translate(70 62) rotate(-28)" filter="url(#lift)"><rect x="-38" y="-16" width="76" height="32" rx="16" fill="#f6ecdf"/>'
            '<path d="M0-16H22a16 16 0 0 1 0 32H0Z" fill="#a94f62"/></g>')
    return (sky("ph", "#e2a3a0", "#a85f7c"), rect(0, 0, W, h, "url(#ph)") + pill
            + '<path d="M28 124H236" stroke="#fff" stroke-dasharray="4 5" opacity=".75"/>'
            + t(28, 117, "signal threshold", 11, "#fff", MONO)
            + '<path d="M28 166L66 160L104 163L138 146L166 124L196 92L232 54" fill="none" stroke="#fff6ea" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
            '<circle cx="166" cy="124" r="6.5" fill="#a94f62" stroke="#fff6ea" stroke-width="3"/>')


def sov(h):
    term = rect(24, 40, 216, 136, "#25303a", 10) + "".join(f'<circle cx="{40 + i * 14}" cy="56" r="4" fill="{c}"/>' for i, c in enumerate(["#e39a8f", "#f3c98b", "#a9c9a4"]))
    term += t(40, 86, "$ run --network none", 12, "#f6ecdf", MONO) + t(40, 108, "model  127.0.0.1", 12, "#b9cabf", MONO) + t(40, 130, "sandbox  on", 12, "#b9cabf", MONO) + t(40, 158, "connections out: 0", 12, "#b6dcae", MONO)
    return sky("sv", "#a9bda4", "#5f7f7c"), rect(0, 0, W, h, "url(#sv)") + ridge(h, 196, 12, 1.2, "#587672") + f'<g filter="url(#lift)">{term}</g>'


def interview(h):
    def bubble(x, y, w, s, fill, ink):
        return f'<g filter="url(#lift)">{rect(x, y, w, 36, fill, 18)}</g>' + t(x + 16, y + 23, s, 13, ink)
    return (sky("iv", "#c3b0dd", "#80699f"), rect(0, 0, W, h, "url(#iv)")
            + bubble(22, 40, 186, "How does RAG retrieve?", CREAM, INK) + bubble(108, 90, 134, "Nearest vectors", "#5b4880", CREAM)
            + bubble(22, 140, 142, "Good. Harder one:", CREAM, INK) + bubble(22, 184, 200, "When does retrieval fail?", CREAM, INK))


def erp(h):
    slip = ('<g transform="translate(62 30) rotate(3)" filter="url(#lift)"><path d="M0 0H140V150l' + "-10-7-10 7" * 7 + f'Z" fill="{CREAM}"/>'
            + t(16, 28, "Tax invoice", 15, INK, SERIF) + "".join(rule(16, y, w) + rule(104, y, 20) for y, w in [(42, 60), (56, 72), (70, 48)])
            + '<path d="M16 88H124" stroke="#cdbdb2"/>' + t(16, 106, "GST", 11, "#7d6a70", MONO) + rule(104, 99, 20) + rule(16, 120, 40, INK) + rule(88, 120, 36, "#b8655c") + "</g>")
    return sky("er", "#e0a986", "#a9635a"), rect(0, 0, W, h, "url(#er)") + slip


def caption(h, title, note, body):
    """Title block on a soft fade so the text stays readable over the art."""
    top = h - 96
    out = f'<rect y="{top - 44}" width="{W}" height="{140}" fill="url(#fade)"/>'
    out += t(18, h - 62, title, 19, "#fff8ee", SERIF)
    if note:
        out += t(18, h - 84, note, 11.5, "#ffdcae", SANS, 'font-weight="600"')
    return out + "".join(t(18, h - 39 + i * 17, s, 12.5, "#f4e9e4") for i, s in enumerate(body))


PROJECTS = {
    "govresolve": (gov, "GovResolve-AI", "SFIC 2026 finalist", ["Gujarat government orders,", "answered and quoted word for word"]),
    "provenance": (prov, "Provenance", "151 of 160 copies caught", ["Proves a photo is yours, even", "after it's cropped or filtered"]),
    "pharmsignals": (pharm, "PharmSignals", "IBM Bobathon, team lead", ["Spots drug-safety signals", "in openFDA reports"]),
    "sovereign": (sov, "Sovereign AI Workbench", "SIH 2026", ["An AI agent for plant engineers", "that never goes online"]),
    "intervue": (interview, "Intervue AI", "", ["A technical interviewer that", "adapts to every answer"]),
    "erp": (erp, "Hari Krupa ERP", "", ["Stock, orders, GST bills and", "payroll for an engineering firm"]),
}

# file name: top pin, its height, bottom pin. Order here is the order on the board.
BOARD = [
    ("govresolve", sea, 224, "govresolve"), ("provenance", "provenance", 372, quote), ("pharmsignals", rain, 290, "pharmsignals"),
    ("sovereign", "sovereign", 330, hills), ("intervue", cat, 262, "intervue"), ("erp", "erp", 304, vinyl),
]

SHARED = f"""<filter id="soft" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="16"/></filter>
<filter id="haze" x="-.5" y="-.5" width="2" height="2"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="bokeh" x="-.2" y="-.2" width="1.4" height="1.4"><feGaussianBlur stdDeviation="1.6"/></filter>
<filter id="lift" x="-.3" y="-.3" width="1.6" height="1.7"><feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#2a1e38" flood-opacity=".35"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .45  0 0 0 0 .45  0 0 0 1.1 -.42"/></filter>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#241b33" stop-opacity="0"/><stop offset=".45" stop-color="#241b33" stop-opacity=".78"/><stop offset="1" stop-color="#241b33" stop-opacity=".94"/></linearGradient>
<style>.tail{{transform-origin:20px -5px;animation:t 6s ease-in-out infinite}}@keyframes t{{0%,60%,100%{{transform:rotate(0)}}75%{{transform:rotate(9deg)}}}}@media (prefers-reduced-motion:reduce){{.tail{{animation:none}}}}</style>"""


def pin(what, y, h, clip):
    if callable(what):
        defs, art = what(h)
    else:
        draw, *text = PROJECTS[what]
        defs, art = draw(h)
        art += caption(h, *text)
    return (f'{defs}<clipPath id="{clip}"><rect width="{W}" height="{h}" rx="18"/></clipPath>',
            f'<g transform="translate(0 {y})" clip-path="url(#{clip})">{art}{rect(0, 0, W, h, "#000", 0, 'filter="url(#grain)" opacity=".22"')}</g>')


if __name__ == "__main__":
    for name, top, split, bottom in BOARD:
        d1, a1 = pin(top, 0, split, "a")
        d2, a2 = pin(bottom, split + GAP, H - split - GAP, "b")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 8}" height="{H + 10}" viewBox="-4 -5 {W + 8} {H + 10}">'
               f"<defs>{SHARED}{d1}{d2}</defs>{a1}{a2}</svg>\n")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
