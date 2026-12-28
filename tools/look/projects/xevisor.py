"""XeVisor reflects a bank of turquoise memory gauges in a curved lens."""

from functools import partial

from stage import block, grad, poly, rect
from world import Project, fade, sign_sky

LINE = ' stroke="#081830" stroke-width="1" stroke-linejoin="round"'
box = partial(block, LINE)


class XeVisor(Project):
    """A polished visor on a charging stand above a glacial inlet."""

    name, tag, org = "xevisor", "Intel Xe memory use", "tekmora"
    lines = ("XeVisor",)
    says = "A design for tracking memory use on Intel Xe GPUs."
    accent, ink = "#14cfc1", "#061a30"
    sky8 = "21"
    sky16 = ("#5898d0", "#68a8d8", "#78b8e0", "#90c8e8", "#a0d8e8", "#b8e0f0", "#c0e8f0")
    sky = ("#589bd1", "#91cbea", "#c7eef4")
    clouds = [(-164, -52), (-86, -49), (98, -48), (181, -37), (248, -54)]
    deep8 = ("0C", "0F")
    deep16 = ("#183850", "#102840", "#081830")
    deep = ("#173750", "#081730")
    farw = 80
    namew, tagw = 0.84, 0.9
    cuts = (28, 46, 63)
    seam = 63
    span = (0, 115)
    mark = (63, -53)
    items = [(0, "bank", 1)]
    more = [(8, "bank", 1), (39, "bank", 1)]

    def hero_old(self, era, c, v):
        """Seat the stand on the deck."""
        c.put(self.sp("visor", era), 11, 0)

    def hero_new(self, v):
        """The bridge of the visor meets the pixel half at the centre of its stand."""
        stand = box(55, -16, 16, 12, "url(#steel)") + box(39, -4, 48, 4, "url(#steel)")
        stand += box(55, -3.4, 16, 2.6, "#103058") + rect(58, -2.8, 10, 1, "#58f8e0")
        return stand + lens() + hinge()

    def ground_new(self, v, x0, w):
        """Brushed aluminium, with a turquoise strip and recessed cooling slots."""
        s = rect(x0, 0, w, 12, "#103058") + rect(x0, 0, w, 4, "url(#steel)")
        s += rect(x0, 5, w, 1, "#18b8b8") + rect(x0, 7, w, 4, "#185070")
        for x in range(int(x0 // 24) * 24, int(x0 + w) + 1, 24):
            s += rect(x + 5, 0, 0.7, 4, "#183858") + rect(x + 12, 2, 5, 1, "#88fff0")
            s += "".join(rect(x + i, 8, 1.5, 2, "#103058") for i in (3, 6, 9, 12))
        return s

    def front_new(self, v):
        """Memory cartridges on the deck."""
        return self.uses(v)

    def defs(self):
        """Distant ice, a spare cartridge and the finishes on the visor."""
        far = poly("M0 0v-2h7L18-7l7 3 5-1 9 3h7l13-4 14 4h7v2z", "#6088a0")
        far += poly("M18-7l7 3-4-.6-2 1-3-1-5 1zM59-6l8 3-7-1-4 1z", "#c2e2f0")
        far += poly("M0 0v-1q12-3 25-1t24 0q16-2 31 1v1z", "#244866")
        bank = box(1, -8, 8, 6, "#103058") + box(0, -3, 10, 3, "url(#steel)")
        bank += "".join(rect(x, -7, 1, 3, "#58f8e0") for x in (2, 4, 6))
        return finishes() + f'<g id="far">{far}</g><g id="bank">{bank}</g>'

    def sign(self):
        """A reduced lens with five reflected columns and a central foot."""
        defs, s = sign_sky("#60a8d8", "#c0e8f0")
        s += rect(14, 24, 31, 21, "#183850") + rect(14, 24, 31, 1, "#90e0e0")
        s += box(13, 16, 6, 6, "url(#steel)") + box(9, 21.5, 14, 2.5, "url(#steel)")
        s += box(25, 10, 5, 6, "url(#pin)", 2)
        s += poly("M4 8Q16 1 28 8L27 17Q26 22 20 18Q16 15 12 18Q6 22 5 17Z", "url(#steel)", LINE)
        s += poly("M5 9Q16 5 27 9L26 16Q24 19 20 16Q16 14 12 16L6 17Z", "url(#glass)", LINE)
        for x, count in ((15, 3), (19, 2), (23, 1)):
            s += "".join(rect(x, 13 - j * 2, 2.8, 1.3, "#6affeb") for j in range(count))
            s += rect(x, 15, 2.8, 0.7, "#13a3ab")
        return defs + finishes(), s


def finishes():
    """Cold metal, mirrored glass and warm brass pivots."""
    return (
        grad("steel", (0, "#f0fcff"), (0.32, "#aacfe2"), (0.7, "#6387a0"), (1, "#214263"))
        + grad("glass", (0, "#17628a"), (0.42, "#0b2249"), (0.65, "#11365a"), (1, "#0e8995"))
        + fade("pin", "#fff4a8", "#da741c")
        + fade("charge", "#abfff3", "#0fd9c4")
    )


def lens():
    """The gauge stacks have a shorter, fainter mirror image below the waterline."""
    s = poly("M17-44Q63-62 109-44L106-21Q101-6 75-9L63-16 51-9Q22-6 20-21Z", "url(#steel)", LINE)
    s += poly("M63-51.5Q88-51 103-45Q80-49 63-49Z", "#ffffff")
    glass = "M22-39Q63-56 104-39L101-22Q98-13 75-13L63-20 51-13Q28-13 25-22Z"
    s += poly(glass, "url(#glass)", LINE)
    s += poly("M63-46Q84-46 102-39Q81-44 63-44Z", "#85fff2")
    s += rect(63, -25, 38, 0.7, "#34e2d6")
    for x, count in ((63, 4), (71, 5), (79, 3), (87, 2)):
        for j in range(count):
            y = -30 - j * 4
            s += block("", x, y, 6, 3, "url(#charge)", 0.6)
            s += rect(x + 0.6, y + 0.4, 4.8, 0.5, "#efffff")
        s += rect(x, -24, 6, 2, "#26fbea", ' opacity=".5"')
        if x > 63:
            s += rect(x, -21, 6, 2, "#26fbea", ' opacity=".24"')
    return s + poly("M96-40l4 1-9 19h-4zM92-41l1.5.4-5 10h-1.6z", "#e0ffff", ' opacity=".34"')


def hinge():
    """Knurled brass pivot and the temple of the visor."""
    s = box(101, -40, 13, 22, "url(#steel)", 3) + box(103, -38, 9, 18, "#185070", 2)
    s += "".join(rect(104, y, 7, 1.5, "#e89838") for y in (-36, -23))
    for radius, fill in ((6.5, "url(#steel)"), (4, "#103058"), (2.8, "url(#pin)")):
        s += f'<circle cx="106" cy="-29" r="{radius}" fill="{fill}"{LINE}/>'
    return s + poly("M105-28l2-2", "none", ' stroke="#875024" stroke-width="1.2"')


LOOK = XeVisor()
