"""Draws the hotel. Run: pip install fonttools brotli && python3 build.py

Lettering is turned into outlines so it looks the same everywhere. To change a
joke on a card, edit ROOMS below, run this, and update the alt text in README.md.
"""
import math
import random
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"

CREAM, PAPER, PINK, ROSE, DEEP = "#fbeee0", "#fff8ef", "#f3bfc3", "#dd8893", "#b4505f"
PLUM, INK, GOLD, LIT, SKY = "#5a2a4b", "#3a1a33", "#c9973f", "#ffdf8e", "#f7d5cf"
RED, LILAC = "#a8323e", "#a98bb5"


class Face:
    def __init__(self, name):
        self.f = TTFont(HERE / "fonts" / name)
        self.gs, self.cmap = self.f.getGlyphSet(), self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm

    def width(self, s, size, sp=0):
        return sum(self.gs[self.cmap[ord(c)]].width for c in s) * size / self.upm + sp * (len(s) - 1)

    def draw(self, x, y, s, size, fill, anchor="middle", sp=0, extra=""):
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * self.width(s, size, sp)
        k, pen = size / self.upm, SVGPathPen(self.gs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.gs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, Transform(k, 0, 0, -k, x, y)))
            x += g.width * k + sp
        return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'

    def wrap(self, s, size, width):
        lines, cur = [], ""
        for w in s.split():
            t = f"{cur} {w}".strip()
            if self.width(t, size) > width and cur:
                lines.append(cur)
                cur = w
            else:
                cur = t
        return lines + [cur]


SIGN = Face("limelight-latin-400-normal.woff2")
BODY = Face("zilla-slab-latin-500-normal.woff2")
BOLD = Face("zilla-slab-latin-700-normal.woff2")
ITAL = Face("zilla-slab-latin-500-italic.woff2")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>'


def circ(x, y, r, fill, extra=""):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" {extra}/>'


def path(d, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def arch(x, y, w, h, fill, extra=""):
    """Round-arched opening; x, y is the top left of its box."""
    r = w / 2
    return path(f"M{x:g} {y+h:g}V{y+r:g}a{r:g} {r:g} 0 0 1 {w:g} 0V{y+h:g}z", fill, extra)


def frame(w, h, bg=PAPER):
    return (rect(0, 0, w, h, bg, 'rx="10"')
            + rect(7, 7, w - 14, h - 14, "none", f'rx="5" stroke="{DEEP}" stroke-width="2.5"')
            + rect(12, 12, w - 24, h - 24, "none", f'rx="3" stroke="{GOLD}"'))


def save(name, w, h, title, body, css=""):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>.b{{transform-box:fill-box}}{css}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f"{''.join(body)}</svg>\n")


# ---------------------------------------------------------------- facade
def hotel():
    rnd = random.Random(7)
    W, H, G = 900, 640, 538          # G is the ground line
    b, css = [], ""
    b.append(f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#c)">')
    b += [rect(0, 0, W, H, "#f2c3c4"), rect(0, 150, W, H, "#f6d0ca"), rect(0, 270, W, H, "#fadfd2")]
    b.append(circ(738, 196, 30, "#fdf0dc"))
    b.append(path("M0 400L90 270 150 330 250 190 360 330 450 250 560 340 660 200 760 320 830 250 900 330V560H0z", "#d9a9b8"))
    b.append(path("M250 190l-36 50 20-8 14 14 16-16 22 8zM660 200l-34 48 20-6 14 12 16-14 20 4z", "#fdf0e6"))
    b.append(path("M0 470L120 370 260 460 420 390 600 460 770 370 900 450V560H0z", "#b98aa5"))

    def tree(x, y, s, c):
        return "".join(path(f"M{x:g} {y-s*(1-.26*i):g}l{s*(.2+.09*i):g} {s*.42:g}h{-2*s*(.2+.09*i):g}z", c) for i in range(3)) \
            + rect(x - s * .04, y - s * .08, s * .08, s * .1, INK)
    for x, s in [(30, 120), (78, 90), (112, 130), (870, 120), (822, 90), (788, 130)]:
        b.append(tree(x, G + 4, s, "#6d4468"))

    def window(x, y, w=22, h=36):
        nonlocal css
        n = rnd.random()
        out = arch(x - 4, y - 4, w + 8, h + 6, PAPER) + arch(x, y, w, h, PLUM)
        if n < .74:
            cls = f"w{rnd.randrange(6)}" if n < .5 else ""
            out += arch(x, y, w, h, LIT, f'class="{cls}"' if cls else "")
        return out + rect(x + w / 2 - 1, y, 2, h, PAPER) + rect(x, y + h * .48, w, 2, PAPER) + rect(x - 6, y + h, w + 12, 4, DEEP)
    for i in range(6):
        css += f".w{i}{{animation:w{i} {13+i*3}s steps(1) infinite}}@keyframes w{i}{{0%{{opacity:1}}{22+i*8}%{{opacity:0}}{46+i*8}%{{opacity:1}}}}"

    # wings, mirrored about x=450
    for side in (-1, 1):
        X = lambda x, w=0: 450 + side * x - (w if side < 0 else 0)
        x0 = X(110, 200)
        b.append(rect(x0, 318, 200, G - 318, PINK))
        b.append(path(f"M{x0-8} 318L{x0+12} 274H{x0+188}L{x0+208} 318z", PLUM))
        b.append(rect(x0 - 10, 314, 220, 8, PAPER))
        for k in range(4):
            b.append(circ(x0 + 34 + k * 44, 298, 9, PAPER) + circ(x0 + 34 + k * 44, 298, 6, LIT))
        for r in range(3):
            for k in range(4):
                b.append(window(x0 + 23 + k * 44, 338 + r * 62))
        b.append(rect(x0, 522, 200, 16, ROSE))
        # end towers
        t = X(300, 62)
        b.append(rect(t, 290, 62, G - 290, ROSE))
        b.append(path(f"M{t-6} 290q2-52 37-60 35 8 37 60z", PLUM) + rect(t - 8, 286, 78, 8, PAPER))
        b.append(rect(t + 29.5, 204, 3, 30, GOLD) + circ(t + 31, 204, 5, GOLD))
        for r in range(4):
            b.append(window(t + 20, 306 + r * 57))
    # centre block
    b.append(rect(330, 236, 240, G - 236, CREAM))
    b.append(rect(330, 236, 10, G - 236, PINK) + rect(560, 236, 10, G - 236, PINK))
    b.append(path("M318 236L450 176 582 236z", PLUM) + path("M352 228L450 184 548 228z", ROSE))
    b.append(rect(316, 232, 268, 9, PAPER))
    b.append(circ(450, 211, 14, PAPER) + circ(450, 211, 11, "none", f'stroke="{GOLD}" stroke-width="2"'))
    b.append(f'<g stroke="{INK}" stroke-width="2" stroke-linecap="round"><path d="M450 211v-8"/><path class="hand" d="M450 211h6"/></g>')
    css += ".hand{transform-origin:450px 211px;animation:hand 12s linear infinite}@keyframes hand{to{transform:rotate(360deg)}}"
    for r in range(4):
        for x in (352, 388, 490, 526):
            b.append(window(x, 256 + r * 56))
    # lift shaft: floors at 0, 57, 114, 171
    b.append(arch(425, 250, 50, 230, GOLD) + arch(429, 254, 42, 226, INK))
    b.append(f'<clipPath id="shaft">{arch(429, 254, 42, 226, INK)}</clipPath><g clip-path="url(#shaft)"><g class="lift">{rect(449, 40, 2, 218, GOLD)}{rect(432, 258, 36, 46, RED, "rx=\'3\'")}{rect(436, 263, 28, 37, LIT)}'
             f'{circ(450, 277, 5, "#c98d6b")}{rect(445, 268, 10, 5, PLUM)}{path("M442 300v-10q8-10 16 0v10z", PLUM)}</g></g>')
    css += ".lift{transform:translateY(57px);animation:lift 18s ease-in-out infinite}@keyframes lift{0%,8%{transform:translateY(171px)}20%,30%{transform:translateY(57px)}40%,50%{transform:translateY(114px)}64%,76%{transform:translateY(0)}92%,to{transform:translateY(171px)}}"
    # door, awning, carpet, porter
    b.append(rect(398, 480, 104, 58, PLUM) + rect(406, 488, 42, 50, LIT) + rect(452, 488, 42, 50, LIT))
    b.append(circ(444, 516, 2.5, GOLD) + circ(456, 516, 2.5, GOLD))
    for i in range(8):
        b.append(path(f"M{386+i*16} 470h16v18a8 8 0 0 1-16 0z", RED if i % 2 else PAPER))
    b.append(rect(384, 465, 132, 7, GOLD))
    b.append(rect(0, G, W, H, "#fdf1ea") + path(f"M410 {G}h80l26 {H-G}H384z", RED) + path(f"M417 {G}h4l-18 {H-G}h-6zM479 {G}h4l20 {H-G}h-6z", GOLD))
    b.append(f'<g transform="translate(528 {G+6})">{rect(-9,-34,18,34,PLUM)}{rect(-1,-4,2,4,"#fdf1ea")}{circ(0,-42,8,"#c98d6b")}{rect(-8,-54,16,9,PLUM)}{rect(-8,-47,16,2,GOLD)}'
             f'{circ(0,-27,1.4,GOLD)}{circ(0,-20,1.4,GOLD)}<path class="wave" d="M8-31l12-14" stroke="{PLUM}" stroke-width="5" stroke-linecap="round"/></g>')
    css += ".wave{transform-origin:8px -31px;animation:wv 6s ease-in-out infinite}@keyframes wv{0%,60%,to{transform:none}66%,78%{transform:rotate(-28deg)}72%,84%{transform:rotate(10deg)}}"
    b.append(f'<g>{rect(340,G-20,34,24,"#8d5a3c","rx=\'2\'")}{rect(346,G-38,24,18,DEEP,"rx=\'2\'")}{rect(340,G-11,34,3,GOLD)}{rect(353,G-42,10,4,INK)}</g>')
    # snow: each flake falls the full height, so the loop has no seam
    for i in range(46):
        x, r, d = rnd.uniform(0, W), rnd.uniform(1.4, 3.6), rnd.uniform(11, 24)
        b.append(circ(round(x), round(rnd.uniform(130, 520)), round(r, 1), "#fff",
                      f'class="s" style="animation-duration:{d:.1f}s;animation-delay:-{rnd.uniform(0,d):.1f}s"'))
    css += f".s{{animation:s linear infinite}}@keyframes s{{from{{transform:translate(0,-560px)}}50%{{transform:translate(16px,0)}}to{{transform:translate(0,560px)}}}}"
    # sign
    b.append(rect(300, 118, 6, 160, INK) + rect(594, 118, 6, 160, INK))
    b.append(rect(92, 34, 716, 104, PLUM, 'rx="8"') + rect(99, 41, 702, 90, "none", f'rx="5" stroke="{GOLD}" stroke-width="2"'))
    b.append(SIGN.draw(450, 105, "THE GRAND SHTAYAT", 58, LIT, sp=3))
    for i in range(24):
        for y in (34, 138):
            b.append(circ(104 + i * 30.1, y, 4, LIT, f'class="l{i%2}"'))
    css += ".l0,.l1{animation:l 2.4s steps(1) infinite}.l1{animation-delay:-1.2s}@keyframes l{0%{opacity:1}50%{opacity:.45}}"
    # caption
    b.append(rect(130, 568, 640, 50, PAPER, f'rx="4" stroke="{DEEP}" stroke-width="2"'))
    b.append(BOLD.draw(450, 602, "Full-stack software in C#, ASP.NET Core & React", 27, INK))
    b.append(f'</g>{rect(5,5,W-10,H-10,"none",f"rx=\'10\' stroke=\'{DEEP}\' stroke-width=\'4\'")}{rect(13,13,W-26,H-26,"none",f"rx=\'6\' stroke=\'{GOLD}\' stroke-width=\'1.5\'")}')
    save("hotel.svg", W, H, "The Grand Shtayat", b, css)


# ---------------------------------------------------------------- key racks
def rack(name, title, sub, keys, cols):
    W, H = 400, 372
    b = [frame(W, H), SIGN.draw(200, 50, title, 25, PLUM), ITAL.draw(200, 73, sub, 17, DEEP)]
    b.append(rect(24, 88, 352, 260, "#8d5a3c", 'rx="6"') + rect(31, 95, 338, 246, "#a8714c", 'rx="3"'))
    cw, ch = 338 / cols, 123
    for i, k in enumerate(keys):
        x, y = 31 + cw * (i % cols + .5), 95 + ch * (i // cols)
        b.append(rect(x - cw / 2 + 5, y + 5, cw - 10, ch - 10, "#7b4a31", 'rx="3"'))
        b.append(f'<g class="k" style="transform-origin:{x:g}px {y+14:g}px;animation-delay:-{i*1.3:g}s">'
                 f'<g fill="none" stroke="{LIT}" stroke-width="4"><circle cx="{x:g}" cy="{y+24:g}" r="8"/><path d="M{x:g} {y+32:g}v27m0-9h9m-9 8h9"/></g></g>'
                 + circ(x, y + 14, 3.5, INK))
        lines = k.split("|")
        b.append(rect(x - cw / 2 + 9, y + 68, cw - 18, 44, PAPER, f'rx="3" stroke="{GOLD}"'))
        for j, t in enumerate(lines):
            b.append(BOLD.draw(x, y + (96 if len(lines) == 1 else 87 + 17 * j), t, 16.5, INK))
    save(name, W, H, title, b, ".k{animation:k 5s ease-in-out infinite}@keyframes k{0%,60%,to{transform:none}68%{transform:rotate(9deg)}78%{transform:rotate(-7deg)}88%{transform:rotate(3deg)}}")


# ---------------------------------------------------------------- rooms; scenes are drawn in a 360x150 box
def cinema():
    b = [rect(0, 0, 360, 150, "#6d2d45")]
    b += [path(f"M{x} 0h22q-5 75 0 150h-22z", RED) for x in (0, 26, 312, 338)]
    b.append(rect(92, 12, 176, 88, LIT, f'stroke="{INK}" stroke-width="4"'))
    for i, (c, d) in enumerate([(ROSE, "M-9 6l7 7 13-15"), (LILAC, "M-8-8l16 16m0-16l-16 16")]):
        b.append(f'<g class="c{i}"><g transform="translate(180 56)">{rect(-24,-33,48,66,c,f"rx=\'4\' stroke=\'{INK}\' stroke-width=\'2\'")}{path(d,"none",f"stroke=\'{PAPER}\' stroke-width=\'5\' stroke-linecap=\'round\'")}</g></g>')
    for x in (108, 156, 204, 252):
        b.append(circ(x, 119, 11, INK) + path(f"M{x-19} 150q0-20 19-20t19 20z", INK))
    return b, (".c0{animation:c0 7s ease-in-out infinite}@keyframes c0{0%,45%{transform:none;opacity:1}58%,94%{transform:translate(52px,0);opacity:0}to{transform:none;opacity:1}}"
               ".c1{opacity:0;animation:c1 7s ease-in-out infinite}@keyframes c1{0%,46%{transform:none;opacity:0}52%,82%{transform:none;opacity:1}94%,to{transform:translate(-52px,0);opacity:0}}")


def chat():
    b = [rect(0, 0, 360, 150, "#d9b7c9")] + [rect(x, 0, 12, 150, "#cfa6bc") for x in range(0, 360, 36)] + [rect(0, 128, 360, 22, PLUM)]
    b.append(rect(177, 0, 6, 128, PLUM))
    for x, cls in ((88, ""), (272, "bot")):
        if cls:
            b.append(f'<g class="ant">{rect(x-1.5,38,3,24,INK)}{circ(x,38,5,RED)}</g>')
        b.append(rect(x - 42, 78, 84, 56, DEEP, 'rx="12"') + circ(x, 76, 17, INK) + path(f"M{x-28} 130q0-36 28-36t28 36z", INK)
                 + rect(x - 48, 100, 14, 36, ROSE, 'rx="6"') + rect(x + 34, 100, 14, 36, ROSE, 'rx="6"'))
    for i, x in enumerate((126, 206)):
        b.append(rect(x - 24, 22, 52, 28, PAPER, 'rx="13"') + path(f"M{x-16+i*24} 44l{-8+i*16} 14 18-8z", PAPER))
        b += [circ(x - 10 + j * 12, 36, 4, PLUM, f'class="d" style="animation-delay:{j*.2+i*.7:.1f}s"') for j in range(3)]
    return b, (".d{animation:d 1.4s infinite}@keyframes d{0%,60%,to{opacity:.3}30%{opacity:1}}"
               ".ant{animation:a 9s ease-in-out infinite}@keyframes a{0%,50%,to{transform:translateY(26px)}58%,74%{transform:none}}")


def cars():
    b = [rect(0, 0, 360, 150, SKY), circ(300, 34, 16, PAPER), path("M0 96L70 50 130 90 210 40 290 92 360 60V150H0z", "#d9a9b8"), rect(0, 94, 360, 56, PLUM)]
    b.append(f'<path class="r" d="M-60 122H420" stroke="{LIT}" stroke-width="4" stroke-dasharray="28 20"/>')

    def car(x, solid):
        s = "" if solid else f'stroke="{PAPER}" stroke-width="2.5" stroke-dasharray="6 4"'
        f = (lambda c: c) if solid else (lambda c: "none")
        body = path("M0 0v-16q2-8 14-9l16-19h44l18 19q20 1 22 10v15z", f(RED), s) + path("M36-26l10-12h11v12zM62-38h9l11 12H62z", f(LIT), s)
        return f'<g transform="translate({x} 112)"><g class="v">{body}</g>{circ(28,0,11,f(INK),s)}{circ(88,0,11,f(INK),s)}{circ(28,0,4,f(GOLD),s)}{circ(88,0,4,f(GOLD),s)}</g>'
    b += [car(38, True), car(206, False)]
    b.append(path("M162 84h34m-34 8h34", "none", f'stroke="{GOLD}" stroke-width="3"'))
    return b, ".r{animation:r 1.1s linear infinite}@keyframes r{to{transform:translateX(-48px)}}.v{animation:v .55s ease-in-out infinite alternate}@keyframes v{to{transform:translateY(-1.8px)}}"


def seats():
    b = [rect(0, 0, 360, 150, "#7d3650")]
    b.append(path("M130 0h100l50 150H80z", LIT, 'opacity=".28" class="g"'))
    for r in range(3):
        for k in range(8):
            x, y = 28 + k * 39 + (r % 2) * 8, 22 + r * 42
            mine = r == 1 and k == 4
            b.append(rect(x, y, 27, 27, LIT if mine else ROSE, 'rx="7"') + rect(x - 3, y + 17, 33, 13, GOLD if mine else DEEP, 'rx="5"'))
    b.append(f'<g class="t"><g transform="translate(196 58) rotate(-10)">{path("M-34-15h68v9a6 6 0 0 0 0 12v9h-68v-9a6 6 0 0 0 0-12z",PAPER,f"stroke=\'{INK}\' stroke-width=\'2\'")}{BOLD.draw(0,6,"SOLD",17,RED)}</g></g>')
    return b, ".g{animation:g 5s ease-in-out infinite alternate}@keyframes g{from{transform:translateX(-30px)}to{transform:translateX(30px)}}.t{transform-origin:196px 58px;animation:t 6s ease-in-out infinite}@keyframes t{0%,70%,to{transform:none}76%{transform:scale(1.18)}82%{transform:scale(.96)}}"


def paperwork():
    b = [rect(0, 0, 360, 150, "#cdbbd3")]
    b += [rect(x, 0, 5, 150, "#8d5a3c") for x in (18, 338)] + [rect(0, 22, 360, 6, "#a8714c"), path("M20 28L340 130M340 28L20 130", "none", 'stroke="#b08a94" stroke-width="3"')]
    b.append(rect(0, 104, 360, 10, INK))
    b += [circ(14 + i * 30, 118, 7, GOLD) for i in range(12)]
    b += [f'<g class="p" style="animation-delay:-{i*2:g}s">{rect(-34,66,30,38,PAPER,f"stroke=\'{INK}\' stroke-width=\'1.5\'")}{path("M-28 75h18m-18 7h18m-18 7h12","none",f"stroke=\'{LILAC}\' stroke-width=\'2.5\'")}</g>' for i in range(4)]
    for x, n in ((62, "I"), (156, "II"), (250, "III")):
        b.append(rect(x, 44, 50, 66, DEEP, 'rx="4"') + rect(x - 4, 38, 58, 9, PLUM, 'rx="2"') + circ(x + 25, 73, 15, PAPER) + SIGN.draw(x + 25, 79, n, 17, PLUM))
    return b, ".p{animation:p 8s linear infinite}@keyframes p{to{transform:translateX(420px)}}"


def vacant():
    b = [rect(0, 0, 360, 150, PINK)] + [rect(x, 0, 14, 150, "#eeb0b6") for x in range(8, 360, 34)] + [rect(0, 124, 360, 26, PLUM)]
    b.append(arch(150, 14, 62, 110, PAPER) + arch(156, 20, 50, 104, DEEP) + circ(197, 80, 3.5, GOLD))
    b.append(f'<g class="h">{path("M181 38l-22 18m22-18l22 18","none",f"stroke=\'{INK}\' stroke-width=\'2\'")}{rect(141,55,80,27,LIT,f"rx=\'3\' stroke=\'{INK}\' stroke-width=\'2\'")}{BOLD.draw(181,74,"VACANT",17,INK)}</g>' + circ(181, 38, 3, INK))
    b.append(rect(40, 92, 62, 34, "#8d5a3c", 'rx="3"') + rect(40, 104, 62, 4, GOLD) + rect(60, 85, 22, 7, INK))
    b.append(rect(268, 98, 40, 28, "#8d5a3c") + path("M288 98V60", "none", f'stroke="{GOLD}" stroke-width="4"') + path("M270 66l8-26h20l8 26z", LIT))
    return b, ".h{transform-origin:181px 38px;animation:h 4s ease-in-out infinite alternate}@keyframes h{from{transform:rotate(-7deg)}to{transform:rotate(7deg)}}"


ROOMS = [
    (101, "Ithaca", cinema, "For parties who cannot agree on a film. Some have been here since March.",
     "Swipe alone or in a shared room until everyone says yes to the same movie.", "ASP.NET Core · React · PostgreSQL · Claude"),
    (102, "HUMAI", chat, "One of the guests may be a machine. We do not say which. It would be impolite.",
     "Two minutes of anonymous chat, then you guess: human or AI?", "Go · React · TypeScript · SQLite"),
    (103, "RoadWeave", cars, "A car stays here with its twin. Only one is real, and it is not the one who complains.",
     "A digital twin research prototype for autonomous vehicles.", "Unity · C# · Python"),
    (104, "Encore", seats, "We have never sold the same seat twice. We are quietly insufferable about it.",
     "Event discovery and ticket booking that holds up when everyone clicks at once.", "ASP.NET Core · SQL Server · React"),
    (105, "FlowOps", paperwork, "Under renovation. Submit complaints in triplicate; the software will route them.",
     "A workflow platform for requests, tasks and approvals. In active development.", "ASP.NET Core · PostgreSQL · React"),
    (106, "Your project", vacant, "Freshly aired. The previous occupant was a to-do app, and we do not discuss it.",
     "Reserved for a team that needs a software engineer or an intern.", "Enquire at the front desk"),
]


def rooms():
    W, H = 400, 380
    for no, name, scene, joke, fact, stack in ROOMS:
        art, css = scene()
        b = [frame(W, H), f'<clipPath id="r"><rect width="360" height="150" rx="3"/></clipPath><g transform="translate(20 20)"><g clip-path="url(#r)">{"".join(art)}</g></g>',
             rect(20, 20, 360, 150, "none", f'rx="3" stroke="{PLUM}" stroke-width="2"')]
        b.append(rect(158, 156, 84, 30, GOLD, f'rx="4" stroke="{INK}" stroke-width="1.5"') + SIGN.draw(200, 178, str(no), 21, INK, sp=1))
        b.append(SIGN.draw(200, 220, name, 29, PLUM))
        y = 246
        for font, text, size, color, lead in ((ITAL, joke, 18, DEEP, 21), (BODY, fact, 17, INK, 20)):
            for line in font.wrap(text, size, 338):
                b.append(font.draw(200, y, line, size, color))
                y += lead
            y += 7
        b.append(rect(28, 334, 344, 1, GOLD) + BOLD.draw(200, 356, stack, 16, PLUM))
        assert y < 345, (name, y)
        save(f"room-{no}.svg", W, H, f"Room {no}: {name}", b, css)


# ---------------------------------------------------------------- bell
def bell():
    W, H = 400, 210
    b = [frame(W, H, "#f6d0ca"), rect(14, 150, 372, 46, "#8d5a3c") + rect(14, 150, 372, 6, "#a8714c")]
    for s in (-1, 1):
        for i in range(3):
            a = math.radians(24 + i * 24)
            x, y = 200 + s * 92 * math.cos(a), 128 - 92 * math.sin(a)
            b.append(f'<path class="n" d="M{x:.0f} {y:.0f}L{x+s*20*math.cos(a):.0f} {y-20*math.sin(a):.0f}" stroke="{DEEP}" stroke-width="5" stroke-linecap="round"/>')
    b.append(f'<g class="bl">{path("M136 134a64 62 0 0 1 128 0z",GOLD)}{path("M152 124a50 46 0 0 1 28-36","none",f"stroke=\'{LIT}\' stroke-width=\'6\' stroke-linecap=\'round\'")}</g>')
    b.append(rect(126, 134, 148, 16, INK, 'rx="4"') + f'<g class="kn">{rect(196,58,8,16,INK)}{rect(186,52,28,9,INK,"rx=\'4\'")}</g>')
    b.append(BOLD.draw(200, 181, "PLEASE RING FOR THE ENGINEER", 19, CREAM, sp=.5))
    save("bell.svg", W, H, "The front desk bell", b,
         ".bl{transform-origin:200px 134px;animation:bl 5s infinite}@keyframes bl{0%,8%,30%,to{transform:none}11%,19%{transform:rotate(2.5deg)}15%,23%{transform:rotate(-2.5deg)}}"
         ".kn{animation:kn 5s infinite}@keyframes kn{0%,4%,12%,to{transform:none}8%{transform:translateY(8px)}}.n{animation:n 5s infinite}@keyframes n{0%,8%{opacity:0}10%,28%{opacity:1}40%,to{opacity:0}}")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hotel()
    rack("keys-backend.svg", "Below Stairs", "where the backend is kept",
         ["C#", "ASP.NET|Core", "Entity|Framework", "SQL|Server", "Postgre|SQL", "JWT &|roles"], 3)
    rack("keys-frontend.svg", "Front of House", "where the guests may look",
         ["React", "TypeScript", "Tailwind CSS", "TanStack Query"], 2)
    rooms()
    bell()
