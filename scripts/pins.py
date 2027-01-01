"""Draws the pinboard in assets/night. Edit text or art here, then run: python scripts/pins.py

GitHub cannot do masonry, so each image is one column holding two stacked pins. Three of them
side by side share a height while the splits inside land at different levels.
Depth is drawn by hand (isometric planes, stacked layers, parallax); motion is plain CSS.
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
    pts = [f"{x},{base + amp * (math.sin(x / 41 + seed) + .5 * math.sin(x / 17 + seed * 2.3)):.1f}" for x in range(-32, W + 41, 8)]
    return f'<path d="M-32,{h}L{"L".join(pts)}L{W + 32},{h}Z" fill="{fill}"/>'


def move(name, art, seconds, delay=0, extra=""):
    """Wrap art in a looping motion from SHARED. Negative delays start mid-loop, so nothing loads empty."""
    return f'<g class="a {name}" style="animation-duration:{seconds}s;animation-delay:{delay}s;{extra}">{art}</g>'


def iso(x, y, art):
    """Lay flat art down as the top of an isometric plane."""
    return f'<g transform="matrix(.866 .5 -.866 .5 {x} {y})">{art}</g>'


def sheet(x, y, w, h, top, edge, art="", thick=5):
    """An isometric slab: top face plus its two visible edges."""
    lx, ly, bx, by, rx, ry = x - .866 * h, y + .5 * h, x + .866 * (w - h), y + .5 * (w + h), x + .866 * w, y + .5 * w
    return (f'<path d="M{lx:.1f} {ly:.1f}L{bx:.1f} {by:.1f}v{thick}L{lx:.1f} {ly + thick:.1f}Z" fill="{edge[0]}"/>'
            f'<path d="M{rx:.1f} {ry:.1f}L{bx:.1f} {by:.1f}v{thick}L{rx:.1f} {ry + thick:.1f}Z" fill="{edge[1]}"/>'
            + iso(x, y, rect(0, 0, w, h, top) + art))


def ball(x, y, r, name="ball"):
    return f'<circle cx="{x}" cy="{y}" r="{r * 2.4:.0f}" fill="url(#glow)"/><circle cx="{x}" cy="{y}" r="{r}" fill="#fff1dc"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#{name})"/>'


# ---- scenes: each takes its height and returns (defs, art) ----

def sea(h):
    hz = h * .58
    clouds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .24:.0f}" fill="url(#puff)"/>' for x, y, r in [(40, 86, 84), (104, 104, 74), (236, 62, 70), (214, 112, 92)])
    glints = "".join(move("flick", rect(f"{150 - w / 2 + (i * 37 % 17) - 8:.0f}", f"{hz + 5 + i * 8:.0f}", w, 2.4, "#ffe9cf", 1), 3 + i % 3, -i * .7) for i, w in enumerate([44, 30, 52, 26, 40, 20, 34]))
    waves = ""
    for i, c in enumerate(["#8c6386", "#6f4f7c", "#54406c", "#3d3059"]):
        y, a = hz + 26 + i * 19, 3 + i * 1.4
        d = f"M-90 {y}" + "".join(f"q15 {-a * 2:.1f} 30 0t30 0" for _ in range(8)) + f"V{h + 9}H-90Z"
        waves += move("wave", f'<path d="{d}" fill="{c}" opacity=".82"/>', 9 - i * 1.7)
        if i == 1:
            waves += move("rock", f'<g transform="translate(74 {y + 3:.0f})"><path d="M-21 0H21L13 10H-13Z" fill="#2a2138"/><path d="M-1-3V-42L-19-3Z" fill="#f6ecdf"/><path d="M3-3V-36L17-3Z" fill="#dcb7ae"/></g>', 5, 0, f"transform-origin:74px {y + 8:.0f}px")
    return (sky("sea", "#4b416f", "#a9789a", "#f0b7a4") + sky("wat", "#b98196", "#4b3b69"),
            rect(0, 0, W, h, "url(#sea)") + move("bob", ball(150, 72, 28), 9) + move("sway2", clouds, 16) + rect(0, hz, W, h - hz, "url(#wat)") + glints + waves)


def quote(h):
    c, words = h / 2, ["the city sleeps,", "the code", "compiles"]
    stem = f'<path d="M196 {h}C210 {h - 50} 214 {h - 90} 206 {h - 130}" fill="none" stroke="#8a6d78" stroke-width="1.6" stroke-linecap="round"/>' + "".join(
        f'<g transform="translate({x} {h - dy}) rotate({a})"><ellipse cx="0" cy="-11" rx="5.5" ry="12" fill="#a9808c"/><path d="M0 1V-23A5.5 12 0 0 1 0 1Z" fill="#8d6475"/></g>'
        for x, dy, a in [(203, 30, 50), (205, 46, -52), (209, 62, 48), (210, 78, -50), (210, 94, 46), (209, 110, -46), (206, 128, 4)])
    raised = "".join("".join(t(28 + d, c - 34 + i * 31 + d, s, 25, INK if d == 0 else ["#b98f86", "#c9a399", "#d6b5aa"][d - 1], SERIF, 'font-style="italic"') for d in (3, 2, 1, 0)) for i, s in enumerate(words))
    return sky("qt", "#f3e5d5", "#e3cdbb"), rect(0, 0, W, h, "url(#qt)") + move("sway2", f'<circle cx="222" cy="36" r="78" fill="#e9c3b3" opacity=".6"/>', 15) + move("lean", stem, 8, 0, f"transform-origin:196px {h}px") + move("bob", raised, 7)


def rain(h):
    lights = ["", ""]
    for i in range(24):
        x, y, r = (i * 71 + 20) % (W + 30) - 15, h * .42 + (i * 47) % (h * .52), 10 + i * 5 % 15
        lights[i % 2] += f'<circle cx="{x}" cy="{y:.0f}" r="{r}" fill="{["#f7c48b", "#ef9f9a", "#c9a5dd", "#ffe2b8"][i % 4]}" opacity="{.34 + (i % 3) * .15:.2f}"/><circle cx="{x}" cy="{y:.0f}" r="{r - 1}" fill="none" stroke="#fff" stroke-opacity=".28"/>'
    layers = ""
    for n, size, secs, op in [(26, .8, 2.6, .35), (16, 1.3, 1.7, .5), (8, 2.1, 1.1, .7)]:
        d = "".join(f"M{(i * 89 + n * 7) % W} {(i * 53 + n * 3) % h}l{-size:.1f} {size * 9:.0f}" for i in range(n))
        layers += f'<g class="a fall" style="--h:{h}px;animation-duration:{secs}s"><path d="{d}" transform="translate(0 {-h})" stroke="#fff" stroke-width="{size}" stroke-linecap="round" opacity="{op}"/><path d="{d}" stroke="#fff" stroke-width="{size}" stroke-linecap="round" opacity="{op}"/></g>'
    bars = rect(125, 0, 13, h, "#1b1630") + rect(125, 0, 4, h, "#4a3c63") + rect(0, h * .36, W, 12, "#1b1630") + rect(0, h * .36, W, 4, "#4a3c63")
    return sky("rn", "#2b2547", "#54406a", "#8d5d74"), rect(0, 0, W, h, "url(#rn)") + move("sway3", lights[0], 14) + move("sway1", lights[1], 14) + layers + bars


def hills(h):
    birds = "".join(move("flap", f'<path d="M{x} {y}q5-6 9 0q4-6 9 0" fill="none" stroke="#5a4668" stroke-width="1.6" stroke-linecap="round"/>', .9, -i * .3, f"transform-origin:{x + 9}px {y}px") for i, (x, y) in enumerate([(0, 62), (28, 50), (48, 70)]))
    layers = "".join(move(cls, ridge(h, h * b, a, s, c), 14) for cls, b, a, s, c in [("sway1", .48, 13, .4, "#d3a5b3"), ("sway2", .58, 15, 2.1, "#b58ba6"), ("sway3", .69, 15, 3.9, "#8b6c94"), ("sway4", .8, 12, 5.2, "#655080"), ("sway5", .92, 8, 1.3, "#443a63")])
    return sky("hl", "#cfa8b8", "#f2c6b0", "#f8dcc0"), rect(0, 0, W, h, "url(#hl)") + move("bob", ball(188, 78, 25), 10) + move("fly", birds, 22) + layers


def cat(h):
    stars = "".join(f'<circle cx="{132 + 190 * math.sqrt((i + .5) / 90) * math.cos(i * 2.4):.0f}" cy="{112 + 190 * math.sqrt((i + .5) / 90) * math.sin(i * 2.4):.0f}" r="{.8 + i % 3 * .4:.1f}"/>' for i in range(90))
    return (sky("ct", "#332c5c", "#7d5f8e", "#e0a0a0") + f'<clipPath id="port"><rect x="38" y="30" width="188" height="{h - 84}" rx="94"/></clipPath>',
            rect(0, 0, W, h, "#d9b9ae") + rect(22, 14, 220, h - 62, "#f0d8ca", 108) + rect(30, 22, 204, h - 70, "#a8808a", 102) + rect(38, 30, 188, h - 78, "url(#ct)", 94)
            + f'<g clip-path="url(#port)">{move("spin", f"""<g fill="#fff" opacity=".8">{stars}</g>""", 90, 0, "transform-origin:132px 112px")}{move("sway1", ball(174, 82, 19), 14)}</g>'
            + rect(10, h - 54, 244, 7, "#fdf1e4", 2) + rect(10, h - 47, 244, 9, "#cfa79b", 2) + rect(0, h - 38, W, 38, "#c7a198")
            + f'<g transform="translate(104 {h - 52}) scale(1.35)" fill="#2a2138"><path class="tail" d="M20-5C35 0 40-12 33-20" fill="none" stroke="#2a2138" stroke-width="5" stroke-linecap="round"/><path d="M-15 0C-20-16-12-31-7-36C-14-41-15-50-12-61L-4-54H5L13-61C16-50 14-41 8-36C17-29 25-14 21 0Z"/><path d="M13-61C16-50 14-41 8-36C17-29 25-14 21 0" fill="none" stroke="#8b6c94" stroke-width="1.3" opacity=".9"/></g>'
            + f'<g transform="translate(186 {h - 52})">{move("lean", """<path d="M12-22C10-40 2-46-4-50M12-22C12-44 14-52 16-60M12-22C16-38 24-42 30-44" fill="none" stroke="#5f7a68" stroke-width="3.5" stroke-linecap="round"/>""", 6, 0, "transform-origin:12px -22px")}<path d="M0-22H24L20 0H4Z" fill="#b8655c"/><path d="M17-22H24L20 0H15Z" fill="#934a48"/></g>')


def vinyl(h):
    cy = h * .44
    def plate(r, fill, extra=""):
        return f'<ellipse cx="132" cy="{cy:.0f}" rx="{r}" ry="{r * .5:.1f}" fill="{fill}" {extra}/>'
    grooves = "".join(plate(r, "none", 'stroke="#564a6c" stroke-width=".8"') for r in range(38, 88, 7))
    spinner = '<path d="M0 0L86-20A88 88 0 0 1 86 20ZM0 0L-86 20A88 88 0 0 1-86-20Z" fill="#fff" opacity=".1"/><circle r="30" fill="#f0b48c"/><path d="M-30 0A30 30 0 0 0 30 0Z" fill="#b8655c"/><circle cx="14" cy="-13" r="4" fill="#fff1dc"/>'
    deck = (f'<path d="M132 {cy - 78:.0f}L256 {cy:.0f}L132 {cy + 78:.0f}L8 {cy:.0f}Z" fill="#ecd5c6"/><path d="M8 {cy:.0f}L132 {cy + 78:.0f}v22L8 {cy + 22:.0f}Z" fill="#b98c86"/><path d="M256 {cy:.0f}L132 {cy + 78:.0f}v22L256 {cy + 22:.0f}Z" fill="#96686f"/>')
    notes = "".join(move("rise", t(x, cy - 34, "♪", 22, "#fff6ea", SERIF), 6, -d) for x, d in [(70, 0), (150, 2), (196, 4)])
    return (sky("vn", "#d9a5a0", "#a96f80"), rect(0, 0, W, h, "url(#vn)") + deck + f'<g transform="translate(0 7)">{plate(88, "#150f22")}</g>' + plate(88, "#2a2138") + grooves
            + f'<g transform="translate(132 {cy:.0f}) scale(1 .5)">{move("spin", spinner, 4)}</g>' + plate(3.5, "#ecd5c6")
            + f'<ellipse cx="226" cy="{cy - 8:.0f}" rx="9" ry="5" fill="#8d5d6a"/><path d="M226 {cy - 14:.0f}L206 {cy + 18:.0f}L180 {cy + 16:.0f}" fill="none" stroke="#f6ecdf" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>' + notes
            + t(26, h - 34, "lo-fi beats", 20, "#fff6ea", SERIF, 'font-style="italic"') + t(26, h - 15, "late night builds", 12.5, "#fff6ea"))


# ---- projects ----

def rule(x, y, w, c="#cdbdb2"):
    return rect(x, y, w, 5, c, 2.5)


PAPER = ("#c9b4ab", "#b09a98")


def gov(h):
    """Resolutions stacked in space; the quoted one floats up out of the pile."""
    lines = "".join(rule(10, 14 + i * 14, w) for i, w in enumerate([78, 64, 72, 50, 74, 60, 68]))
    top = (t(10, 21, "Resolution", 14, INK, SERIF) + rule(10, 32, 76) + rule(10, 44, 62) + rect(6, 56, 90, 34, "#f3bd86", 2)
           + move("flick", rect(6, 56, 90, 34, "#ffd9a0", 2), 4) + rule(12, 64, 76, "#7a5140") + rule(12, 77, 52, "#7a5140") + rule(10, 98, 70) + rule(10, 110, 48))
    shade = f'<g opacity=".3">{iso(140, 138, rect(0, 0, 104, 124, "#1f1630"))}</g>'
    return (sky("gv", "#9a7196", "#5a4672"), rect(0, 0, W, h, "url(#gv)") + shade + sheet(140, 122, 104, 124, "#cdb7c0", PAPER, lines)
            + move("bob", sheet(140, 86, 104, 124, "#e2d0cb", PAPER, lines), 7, -.5) + move("lift", sheet(140, 44, 104, 124, CREAM, PAPER, top), 7))


def prov(h):
    """Original above, edited copy below, joined where their features match."""
    pic = ('<rect x="6" y="6" width="100" height="78" fill="#e9a99a"/><circle cx="78" cy="28" r="10" fill="#fff1dc"/>'
           '<path d="M6 84V62L32 38L54 64L68 50L106 76V84Z" fill="#54497a"/>')
    A, B, k = (132, 24), (128, 142), .8
    def at(p, o, s=1):
        return o[0] + .866 * s * (p[0] - p[1]), o[1] + .5 * s * (p[0] + p[1])
    links = ""
    for i, p in enumerate([(78, 28), (32, 38), (68, 50), (96, 76)]):
        (ax, ay), (bx, by) = at(p, A), at(p, B, k)
        links += f'<path class="a flow" d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}" stroke="#fff" stroke-width="1.6" stroke-dasharray="4 5"/>'
        links += "".join(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="5" ry="3.2" fill="#6c86a8" stroke="#fff" stroke-width="1.6"/>' for x, y in ((ax, ay), (bx, by)))
    low = f'<g transform="translate({B[0]} {B[1]}) scale({k})">{sheet(0, 0, 112, 90, CREAM, PAPER, pic)}</g>'
    shade = f'<g opacity=".28">{iso(128, 160, rect(0, 0, 92, 74, "#1d2340"))}</g>'
    return sky("pv", "#93a9c2", "#5d6690"), rect(0, 0, W, h, "url(#pv)") + shade + move("bob", low + sheet(*A, 112, 90, CREAM, PAPER, pic) + links, 7)


def block(x, y, w, tall, colors, d=9):
    """An upright bar with a side and a top, sitting on baseline y."""
    f, s, top = colors
    return (rect(x, y - tall, w, tall, f) + f'<path d="M{x + w} {y - tall}l{d}-{d * .6:.1f}V{y - d * .6:.1f}L{x + w} {y}Z" fill="{s}"/><path d="M{x} {y - tall}l{d}-{d * .6:.1f}h{w}l-{d} {d * .6:.1f}Z" fill="{top}"/>')


def pharm(h):
    low, hot = ("#f6dcd2", "#d8aaa6", "#fff2e8"), ("#a94f62", "#7d3650", "#d07f8a")
    bars = "".join(move("grow", block(28 + i * 35, 206, 22, v, hot if v > 62 else low), 6, -i * .35, f"transform-origin:0 206px") for i, v in enumerate([22, 30, 26, 46, 84, 112]))
    pill = ('<g transform="translate(78 62) rotate(-28)"><rect x="-38" y="-16" width="76" height="32" rx="16" fill="#f6ecdf"/><path d="M0-16H22a16 16 0 0 1 0 32H0Z" fill="#a94f62"/>'
            '<rect x="-38" y="-16" width="76" height="32" rx="16" fill="url(#tube)"/><rect x="-25" y="-11" width="48" height="5" rx="2.5" fill="#fff" opacity=".65"/></g>')
    return (sky("ph", "#e9b0aa", "#a85f7c") + sky("tube", "rgba(255,255,255,.35)", "rgba(80,20,50,0)", "rgba(80,20,50,.45)"), rect(0, 0, W, h, "url(#ph)")
            + move("pulse", '<ellipse cx="80" cy="112" rx="34" ry="6" fill="#6d2f4c" opacity=".35"/>', 6, 0, "transform-origin:80px 112px") + move("tumble", pill, 6, 0, "transform-origin:78px 62px")
            + '<path d="M22 144H246" stroke="#fff" stroke-dasharray="4 5" opacity=".85"/>' + t(22, 137, "signal threshold", 11, "#fff", MONO) + bars)


def sov(h):
    """A sealed local machine: screen above, its own models stacked below."""
    rows = [("$ run --network none", CREAM), ("model  127.0.0.1", "#b9cabf"), ("sandbox  on", "#b9cabf"), ("connections out: 0", "#b6dcae")]
    face = (rect(0, 0, 204, 112, "#25303a", 9) + "".join(f'<circle cx="{15 + i * 13}" cy="15" r="3.6" fill="{c}"/>' for i, c in enumerate(["#e39a8f", "#f3c98b", "#a9c9a4"]))
            + "".join(f'<g class="a type" style="animation-delay:{i * .9 - 4.5:.1f}s">{t(14, 40 + i * 20, s, 12, c, MONO)}</g>' for i, (s, c) in enumerate(rows)) + move("blink", rect(152, 91, 7, 12, "#b6dcae"), 1))
    back = "".join(rect(d, d * .7, 204, 112, "#131b23" if d > 1 else "#3d4d58", 9) for d in range(9, 0, -1))
    slab = lambda y, led: sheet(132, y, 84, 84, "#dfe8d9", ("#8da693", "#6d8a80"), rect(8, 8, 68, 68, "#c3d3c0", 4), 11) + "".join(move("blink", f'<circle cx="{78 + i * 9}" cy="{y + 56 + i * 5}" r="2.2" fill="{led}"/>', 1.4, -i * .5) for i in range(3))
    return sky("sv", "#b4c6ae", "#5f7f7c"), rect(0, 0, W, h, "url(#sv)") + slab(138, "#ffe9a8") + slab(118, "#c9ffc0") + move("lift", f'<g transform="translate(28 26) skewY(-5) translate(0 12)">{back}{face}</g>', 7)


def interview(h):
    out = ""
    for i, (x, y, w, s, fill, side, ink) in enumerate([(22, 40, 186, "How does RAG retrieve?", CREAM, "#a58fb5", INK), (104, 92, 134, "Nearest vectors", "#5b4880", "#33264f", CREAM),
                                                       (22, 144, 142, "Good. Harder one:", CREAM, "#a58fb5", INK), (22, 194, 200, "When does retrieval fail?", CREAM, "#a58fb5", INK)]):
        depth = "".join(rect(x + d, y + d, w, 36, side, 18) for d in range(7, 0, -1))
        out += move("pop", depth + rect(x, y, w, 36, fill, 18) + rect(x + 16, y + 4, w - 32, 3, "#fff", 1.5, 'opacity=".35"') + t(x + 16, y + 23, s, 13, ink), 12, i * 1.1 - 6, f"transform-origin:{x + 20}px {y + 18}px")
    return sky("iv", "#cbb9e3", "#80699f"), rect(0, 0, W, h, "url(#iv)") + move("sway2", '<circle cx="220" cy="44" r="70" fill="#dccdf0" opacity=".5"/><circle cx="30" cy="250" r="54" fill="#a98fca" opacity=".5"/>', 14) + out


def crate(x, y, s=44):
    """An isometric parts crate; x, y is its back corner."""
    a, b = .866 * s, .5 * s
    return (f'<path d="M{x - a:.1f} {y + b}L{x} {y + 2 * b}V{y + 2 * b + s}L{x - a:.1f} {y + b + s}Z" fill="#c9825f"/><path d="M{x + a:.1f} {y + b}L{x} {y + 2 * b}V{y + 2 * b + s}L{x + a:.1f} {y + b + s}Z" fill="#97553f"/>'
            + iso(x, y, rect(0, 0, s, s, "#efbd93") + rect(s * .4, 0, s * .2, s, "#f8ddc0")) + f'<path d="M{x - a * .6:.1f} {y + b * 1.4:.1f}l{a * .2:.1f} {b * .2:.1f}v{s * .36:.0f}l-{a * .2:.1f}-{b * .2:.1f}Z" fill="#f8ddc0"/>')


def erp(h):
    slip = ('<path d="M0 0H84V112l' + "-7-5-7 5" * 6 + f'Z" fill="{CREAM}"/>' + t(10, 20, "Tax invoice", 11.5, INK, SERIF) + "".join(rule(10, y, w) + rule(60, y, 14) for y, w in [(30, 36), (42, 42), (54, 30)])
            + t(10, 78, "GST", 10, "#7d6a70", MONO) + rule(60, 73, 14) + rule(10, 90, 26, INK) + rule(50, 90, 24, "#b8655c"))
    back = '<path d="M5 4H89V114l' + "-7-5-7 5" * 6 + 'Z" fill="#b98d80"/>'
    return (sky("er", "#ecb994", "#a9635a"), rect(0, 0, W, h, "url(#er)") + '<ellipse cx="176" cy="188" rx="84" ry="20" fill="#5e2b30" opacity=".28"/>'
            + crate(176, 78) + crate(137, 100) + crate(215, 100) + crate(176, 122) + move("drop", crate(176, 74), 6, -2) + move("lift", f'<g transform="translate(20 34) skewY(5)">{back}{slip}</g>', 7))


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

SHARED = """<radialGradient id="glow"><stop offset=".35" stop-color="#ffeccc" stop-opacity=".55"/><stop offset="1" stop-color="#ffe0c0" stop-opacity="0"/></radialGradient>
<radialGradient id="ball" cx=".35" cy=".33" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".7"/><stop offset=".45" stop-color="#ffe9c9" stop-opacity="0"/><stop offset="1" stop-color="#b0687c" stop-opacity=".6"/></radialGradient>
<radialGradient id="puff"><stop offset="0" stop-color="#fbd3c8" stop-opacity=".8"/><stop offset="1" stop-color="#f3c6bd" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#241b33" stop-opacity="0"/><stop offset=".45" stop-color="#241b33" stop-opacity=".78"/><stop offset="1" stop-color="#241b33" stop-opacity=".94"/></linearGradient>
<style>.a{animation:0s ease-in-out infinite}.tail{transform-origin:20px -5px;animation:tail 6s ease-in-out infinite}
.bob{animation-name:bob}@keyframes bob{50%{transform:translateY(-6px)}}
.lift{animation-name:lift}@keyframes lift{0%,100%{transform:translateY(4px)}50%{transform:translateY(-12px)}}
.sway1{animation-name:s1}@keyframes s1{50%{transform:translateX(5px)}}.sway2{animation-name:s2}@keyframes s2{50%{transform:translateX(10px)}}.sway3{animation-name:s3}@keyframes s3{50%{transform:translateX(16px)}}
.sway4{animation-name:s4}@keyframes s4{50%{transform:translateX(23px)}}.sway5{animation-name:s5}@keyframes s5{50%{transform:translateX(31px)}}
.wave{animation-name:wave;animation-timing-function:linear}@keyframes wave{to{transform:translateX(60px)}}
.rock{animation-name:rock}@keyframes rock{0%,100%{transform:rotate(-4deg)}50%{transform:translate(9px,-3px) rotate(4deg)}}
.flick{animation-name:flick}@keyframes flick{50%{opacity:.25}}.blink{animation-name:blink;animation-timing-function:steps(1)}@keyframes blink{50%{opacity:.15}}
.spin{animation-name:spin;animation-timing-function:linear}@keyframes spin{to{transform:rotate(360deg)}}
.lean{animation-name:lean}@keyframes lean{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(4deg)}}
.fall{animation-name:fall;animation-timing-function:linear}@keyframes fall{to{transform:translateY(var(--h))}}
.fly{animation-name:fly;animation-timing-function:linear}@keyframes fly{from{transform:translate(-90px,16px)}to{transform:translate(290px,-24px)}}.flap{animation-name:flap}@keyframes flap{50%{transform:scaleY(.3)}}
.rise{animation-name:rise;animation-timing-function:linear}@keyframes rise{0%{opacity:0;transform:none}25%{opacity:.9}100%{opacity:0;transform:translate(14px,-64px) rotate(16deg)}}
.flow{animation:flow 1.2s linear infinite}@keyframes flow{to{stroke-dashoffset:-18}}
.grow{animation-name:grow}@keyframes grow{50%{transform:scaleY(.88)}}.pulse{animation-name:pulse}@keyframes pulse{50%{transform:scaleX(.75)}}
.tumble{animation-name:tumble}@keyframes tumble{0%,100%{transform:translateY(4px) rotate(-9deg)}50%{transform:translateY(-10px) rotate(14deg)}}
.type{animation:type 9s steps(1) infinite backwards}@keyframes type{0%{opacity:0}3%,100%{opacity:1}}
.pop{animation-name:pop;animation-fill-mode:backwards}@keyframes pop{0%{opacity:0;transform:scale(.6)}5%{opacity:1;transform:scale(1.04)}7%,92%{opacity:1;transform:none}97%,100%{opacity:0;transform:translateY(-8px)}}
.drop{animation-name:drop}@keyframes drop{0%{opacity:0;transform:translateY(-70px)}18%,24%{opacity:1;transform:none}80%{opacity:1;transform:none}92%,100%{opacity:0;transform:translateY(-40px)}}
@keyframes tail{0%,60%,100%{transform:rotate(0)}75%{transform:rotate(9deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"""


def pin(what, y, h, clip):
    if callable(what):
        defs, art = what(h)
    else:
        draw, *text = PROJECTS[what]
        defs, art = draw(h)
        art += caption(h, *text)
    return (f'{defs}<clipPath id="{clip}"><rect width="{W}" height="{h}" rx="18"/></clipPath>',
            f'<g transform="translate(0 {y})" clip-path="url(#{clip})">{art}</g>')


if __name__ == "__main__":
    for name, top, split, bottom in BOARD:
        d1, a1 = pin(top, 0, split, "a")
        d2, a2 = pin(bottom, split + GAP, H - split - GAP, "b")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 8}" height="{H + 10}" viewBox="-4 -5 {W + 8} {H + 10}">'
               f"<defs>{SHARED}{d1}{d2}</defs>{a1}{a2}</svg>\n")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
