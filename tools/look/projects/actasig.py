"""ActaSig pairs a gilt review seal with a stack of bound records."""

import math
from functools import partial

from stage import block, grad, poly, rect
from world import Project, fade, sign_sky

LINE = ' stroke="#281830" stroke-width="1" stroke-linejoin="round"'
box = partial(block, LINE)


class ActaSig(Project):
    """Late afternoon in the archive, with a scarlet ribbon and a teal quill."""

    name, tag, org = "actasig", "task evidence and signed reviews", "tekmora"
    lines = ("ActaSig",)
    says = "A design for keeping task evidence alongside signed reviews."
    accent, ink = "#da9420", "#2a1420"
    sky8 = "36"
    sky16 = ("#e89878", "#f0a080", "#f0b088", "#f8b890", "#f8c898", "#f8d8a8", "#f8e0b0")
    sky = ("#e89979", "#ffc194", "#ffe4b9")
    cloud = ("#fff8df", "#ffd9b1")
    clouds = [(-145, -51), (-75, -46), (12, -48), (128, -45), (207, -55)]
    deep8 = ("06", "0F")
    deep16 = ("#602838", "#482030", "#281828")
    deep = ("#602838", "#291726")
    namew, tagw = 0.81, 0.92
    cuts = (28, 46, 64)
    seam = 64
    mark = (76, -53)
    items = [(1, "inkwell", 1)]
    more = [(9, "inkwell", 1), (58, "inkwell", 1)]
    more_w = 96

    def hero_old(self, era, c, v):
        """The spines and left edge of the seal pass through the three pixel eras."""
        c.put(self.sp("seal", era), 13, 0)

    def hero_new(self, v):
        """The seal sits in front of the records, with a quill to the right."""
        stack = record(15, -12, "#b83840") + record(20, -24, "#408080") + record(17, -36, "#b83840")
        return stack + ribbons() + medallion(76, -31, 1) + quill()

    def ground_new(self, v, x0, w):
        """A walnut writing desk with slim brass drawer pulls."""
        s = rect(x0, 0, w, 12, "#682830") + rect(x0, 0, w, 4, "url(#gold)")
        s += rect(x0, 10, w, 1, "#e39c30")
        for x in range(int(x0 // 16) * 16, int(x0 + w) + 1, 16):
            s += box(x + 3, 5, 12, 4.5, "#a45426") + box(x + 5, 6.5, 8, 1.5, "url(#gold)")
        return s

    def front_new(self, v):
        """Small ink bottles spaced along the desk."""
        return self.uses(v)

    def defs(self):
        """Roofline, ink bottle and materials."""
        roofs = "M0 0v-2h5l7-4 8 4 6-3 6 3h8v-4h7v4h6l5-3 6 3h8v2z"
        far = poly(roofs, "#b96742") + rect(0, -1.2, 72, 1.2, "#733047")
        far += "".join(rect(x, -3.4, 1, 1.6, "#ffd287") for x in (11, 14, 25, 42, 44, 58))
        bottle = box(0.5, -6, 9, 6, "url(#ink)") + box(2, -8, 6, 2, "url(#gold)")
        bottle += rect(2, -5, 1.4, 3, "#e6ffee")
        return materials() + f'<g id="far">{far}</g><g id="inkwell">{bottle}</g>'

    def sign(self):
        """Three folios and a scaled impression of the same die."""
        defs, s = sign_sky("#e89878", "#f8d8a8")
        s += rect(14, 24, 31, 21, "#603038") + rect(14, 24, 31, 1, "#e09848")
        for x, y, colour in ((4, 19, "#b83840"), (6, 14, "#408080"), (4, 9, "#b83840")):
            s += box(x, y, 22, 5, colour) + rect(x + 2, y + 1.6, 19, 1.8, "#fff8d8")
        s += poly("M16 12h6l5 12-4-2-3 2z", "#bd283e", LINE)
        return defs + materials(), s + medallion(17, 11, 0.42)


def materials():
    """Warm reflected light on gold leaf, linen paper and coloured glass."""
    return (
        grad("gold", (0, "#fffaac"), (0.32, "#f9bf39"), (0.56, "#ffe373"), (1, "#a94c13"), x2=0.6)
        + grad("face", (0, "#fff8b6"), (0.45, "#ffdf63"), (1, "#f49a1c"), x2=0.7)
        + fade("paper", "#fffbe5", "#e7ba75")
        + fade("ink", "#45b7ab", "#183354")
    )


def record(x, y, cloth):
    """Linen boards, gilt corners and deckled page edges."""
    s = box(x, y, 74, 12, cloth, 1.4) + box(x + 6, y + 2, 67, 8, "url(#paper)")
    s += rect(x + 8, y + 7, 62, 0.6, "#cc984e") + rect(x + 50, y + 5, 21, 0.5, "#cfab6e")
    return s + box(x + 68, y + 0.2, 5, 2, "url(#gold)") + box(x + 68, y + 9.8, 5, 2, "url(#gold)")


def ribbons():
    """Two forked satin tails emerge from under the seal."""
    s = poly("M65-31H87L99-1 90-5 83 0 76-20 69 0 62-5 53-1Z", "#aa2238", LINE)
    s += poly("M65-24L57-4 62-7 69-22ZM82-22L90-7 95-5 86-25Z", "#f35645")
    return s + poly("M64-7L71-23M89-7L82-23", "none", ' stroke="#ffb544" stroke-width="1.2"')


def medallion(x, y, scale):
    """A fluted edge, beaded rim and raised enamel check, centred at the origin."""
    rim = []
    for i in range(64):
        angle = math.tau * i / 64
        radius = (22, 21.5, 20, 21.5)[i % 4]
        rim.append((radius * math.cos(angle), radius * math.sin(angle)))
    s = poly(rim, "url(#gold)", LINE)
    for r, fill in ((18, "#a75213"), (16.5, "url(#gold)"), (14, "url(#face)")):
        s += f'<circle r="{r}" fill="{fill}" stroke="#8e4613" stroke-width=".8"/>'
    s += "".join(f'<circle cy="-17.8" r=".7" fill="#fff5a8" transform="rotate({a})"/>' for a in range(0, 360, 10))
    check = "M-10 0l3-3 5 5 10-10 3 3L-2 8Z"
    s += poly(check, "#fff6b0", ' transform="translate(0 1.5)"')
    s += poly(check, "url(#ink)", LINE)
    return f'<g transform="translate({x} {y}) scale({scale})">{s}</g>'


def quill():
    """A split teal feather, gold shaft and square-cut inkwell."""
    s = poly("M105-13Q103-38 121-47L120-32 115-27 119-29Q117-21 105-13Z", "url(#ink)", LINE)
    s += poly("M106-14Q110-29 118-41Q111-26 108-14Z", "#ffda6c")
    s += poly("M110-27Q111-37 117-41L113-34Z", "#90f4d0")
    s += box(98, -11, 16, 11, "url(#ink)", 2) + box(101, -14, 10, 4, "url(#gold)")
    return s + rect(100, -9, 1.5, 6, "#a6f2de") + box(104, -8, 7, 5, "url(#paper)")


LOOK = ActaSig()
