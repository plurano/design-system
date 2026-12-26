"""tornus: geometry checks for CAD. Hero = treadle lathe with a turned solid; test solids and calipers beside it."""

import math

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#281820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
SOLIDS = (("cube", 88), ("cylinder", 99), ("cone", 108), ("ring", 118))
TOP = -18  # the bench top the test solids stand on


class Tornus(Project):
    """a workshop in warm late morning light: a lathe at work and every part measured"""

    name, tag, org = "tornus", "geometry checks for CAD", "plurano"
    says = "Geometric modelling kernel in Rust for CAD, with a public conformance corpus."
    accent = "#9a5428"
    ink = "#2a1a12"
    sky8 = "37"
    sky16 = ("#e8c8a0", "#e8d0a8", "#f0d8b0", "#f0d8b8", "#f8e0c0", "#f8e8c8", "#f8f0d0")
    sky = ("#ecd0ac", "#f6e2c2", "#fcf0d8")
    cloud = ("#fff8ee", "#f8e8d8")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#684028", "#482818", "#281810")
    deep = ("#6c442c", "#24160e")
    farw = 48
    tagw = 0.8
    namew = 0.86
    cuts = (35, 54, 72)
    seam = 72
    peak = -58
    mark = (55, -56)
    span = (0, 127)
    whole = 129
    items = [(1, "blocks", 1), (21, "curls", 2), (88, "oilcan", 2), (106, "curls", 2)]
    more = [(6, "oilcan", 1), (30, "blocks", 1), (54, "curls", 2)]
    more_w = 72

    def hero_old(self, era, c, v):
        """nothing behind the floor: everything stands on it, see items_old"""

    def old(self, era, c, v):
        """the back wall runs behind the whole floor"""
        super().old(era, c, v)

    def items_old(self, era, c, v):
        """small things, bench with solids and calipers, then the lathe"""
        c.put(self.sp("bench", era), 86, 1)
        for name, x in SOLIDS:
            c.put(self.sp(name, era), x, TOP)
        c.put(self.sp("calipers", era), 94, TOP)
        super().items_old(era, c, v)
        c.put(self.sp("lathe", era), 0, 2)

    def hero_new(self, v):
        """nothing behind the floor in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """wooden floor boards"""
        return boards(x0, w)

    def front_new(self, v):
        """bench, solids, calipers, small things and the lathe"""
        return bench() + solids() + calipers() + self.uses(v) + lathe()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def box(x, y, w, h, fill, rx=0.6):
    """one outlined block"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{LINE}/>'


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def boards(x0, w):
    """three courses of floor boards with joints"""
    s = rect(x0, 0, w, 12, "url(#fl)")
    start = int(x0 // 24) * 24 - 24
    for y, joint in ((0, 6), (4, 17), (8, 11)):
        s += rect(x0, y, w, 0.8, "#dca06c") + rect(x0, y + 3.2, w, 0.8, "#5c3018")
        joints = "".join(f"M{x + joint} {y}v3" for x in range(start, int(x0 + w) + 24, 24))
        s += f'<path stroke="#5c3018" stroke-width=".8" d="{joints}"/>'
    return s


def wheel(cx, cy, radius):
    """flywheel with a heavy rim, six spokes and a brass hub"""
    spokes = ""
    for n in range(6):
        a = math.pi * n / 3
        spokes += f"M{cx} {cy}L{cx + (radius - 2) * math.cos(a):.1f} {cy + (radius - 2) * math.sin(a):.1f}"
    s = f'<path stroke="{K}" stroke-width="3" d="{spokes}"/><path stroke="#4878b0" stroke-width="1.600" d="{spokes}"/>'
    for r, width, colour in ((radius - 1.5, 4.4, K), (radius - 1.5, 2.8, "url(#sb)")):
        s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{colour}" stroke-width="{width}"/>'
    s += f'<path fill="none" stroke="#b0d8f0" stroke-width=".8" stroke-linecap="round" d="M{cx - 9} {cy - 7}q3-4.500 8-5"/>'
    return s + dot(cx, cy, 3.4, "url(#br)") + f'<circle cx="{cx}" cy="{cy}" r="1" fill="{K}"/>'


def bed():
    """heavy bed with iron rails on two wooden legs"""
    s = ""
    for x in (24, 74):
        s += box(x, -20, 7, 20, "url(#wp)") + box(x - 2, -2, 11, 3, "url(#wd)")
    s += box(22, -26, 62, 6, "url(#wd)") + box(22, -28, 62, 2.4, "url(#st)", 0.4)
    s += rect(23, -25, 60, 0.8, "#f4bc80")
    return s + "".join(f'<circle cx="{x + 0.5}" cy="-23" r=".9" fill="#e8e8f0"/>' for x in (27, 77))


def heads():
    """headstock with pulley and tailstock with hand wheel, both with pointed centres"""
    s = box(28, -44, 17, 16, "url(#sb)", 2) + rect(29.2, -43, 14.6, 1, "#b0d8f0")
    s += (
        box(30, -40, 4, 8, "url(#br)", 0.8)
        + box(34, -42, 4.4, 12, "url(#br)", 0.8)
        + box(38.4, -39, 3.6, 6, "url(#br)", 0.8)
    )
    s += f'<path fill="url(#st)"{LINE} d="M45 -39L49.500 -35.500 45 -32z"/>'
    s += box(71, -42, 11, 14, "url(#sb)", 2) + rect(72, -41, 9, 1, "#b0d8f0")
    s += f'<path fill="url(#st)"{LINE} d="M71 -40L67 -35.500 71 -31z"/>'
    return s + box(82, -37, 2, 4, "#585860", 0.3) + dot(85.5, -34.5, 3.3, "url(#br)") + dot(85.5, -34.5, 1, K)


def work():
    """the turned solid: ball, waist, cone and ring"""
    s = box(58, -37, 4, 3, "url(#mp)", 0.3) + dot(53.5, -35.5, 6.3, "url(#mb)")
    s += '<ellipse cx="51.200" cy="-38.200" rx="1.800" ry="1.300" fill="#fff4d8" transform="rotate(-35 51.200 -38.200)"/>'
    s += f'<path fill="url(#mp)"{LINE} d="M61 -42L67 -36.800v2L61 -29z"/>'
    s += box(67, -41, 4, 11, "url(#mp)", 1.4)
    return s + '<path stroke="#a86030" stroke-width=".7" fill="none" d="M63 -40v9M69 -39v7"/>'


def shaving():
    """one curl of shaving that rises from the work"""
    d = "M62.500 -42.500q-1-2.500-3.500-3c-5 0-4.500-6 0-5.500s3.500 6 0 5q-2-1-.5-2.500"
    s = f'<path fill="none" stroke="{K}" stroke-width="3" stroke-linecap="round" d="{d}"/>'
    return s + f'<path fill="none" stroke="#f4d498" stroke-width="1.500" stroke-linecap="round" d="{d}"/>'


def lathe():
    """legs, bed, belt, wheel, treadle, heads, work, tool rest and shaving"""
    s = bed()
    s += '<path stroke="#806850" stroke-width="2" fill="none" d="M30 -36L24 -13M44 -36L49 -13"/>'
    s += wheel(36.5, -13.5, 13.4)
    s += f'<path stroke="{K}" stroke-width="2.400" d="M37 -13.500L49 -3"/><path stroke="#c8c8d0" stroke-width=".9" d="M37 -13.500L49 -3"/>'
    s += box(44, -4, 26, 3, "url(#wd)", 1) + box(68, -2, 4, 3, "#585860", 0.8)
    s += heads() + work() + box(56, -30, 11, 2, "url(#st)", 0.5) + box(60, -28, 3, 2, "#585860", 0.3)
    return s + shaving()


def bench():
    """plain bench that holds the test solids"""
    s = box(89, -15, 4, 16, "url(#wp)") + box(121, -15, 4, 16, "url(#wp)") + box(91, -7, 32, 2, "#784020")
    return s + box(87, -18, 40, 4, "url(#wd)") + rect(88, -17.2, 38, 0.8, "#f4bc80")


def solids():
    """cube, cylinder, cone and ring on the bench"""
    s = f'<g transform="translate(88 {TOP})"><path fill="#80b0d8"{LINE} d="M0 -7l3-3h7l-2 3z"/>'
    s += f'<path fill="#305888"{LINE} d="M8 -7l2-3v7l-2 3z"/>' + box(0, -7, 8, 7, "url(#sb)", 0.3) + "</g>"
    s += f'<g transform="translate(99 {TOP})"><path fill="url(#mp)"{LINE} d="M1 -10v9q3.500 2 7 0v-9z"/>'
    s += f'<ellipse cx="4.500" cy="-10" rx="3.500" ry="1.500" fill="#f8e0b0"{LINE}/></g>'
    s += f'<g transform="translate(108 {TOP})"><path fill="url(#cn)"{LINE} d="M5.500 -11L10 -1q-4.500 2-9 0z"/></g>'
    s += (
        f'<g transform="translate(123.500 {TOP - 5})"><circle r="3.200" fill="none" stroke="{K}" stroke-width="3.800"/>'
    )
    return s + '<circle r="3.200" fill="none" stroke="#f0c050" stroke-width="2.200"/></g>'


def calipers():
    """brass calipers standing open around the cylinder"""
    d = "M103.500 -41C95 -36 94.500 -25 99 -19M103.500 -41C112 -36 112.500 -25 108 -19"
    s = f'<path fill="none" stroke="{K}" stroke-width="3.200" stroke-linecap="round" d="{d}"/>'
    s += f'<path fill="none" stroke="#f0c050" stroke-width="1.600" stroke-linecap="round" d="{d}"/>'
    s += box(102, -47, 3, 5, "url(#br)", 1)
    return s + dot(103.5, -41, 2.6, "url(#br)") + '<circle cx="103.500" cy="-41" r=".8" fill="#281820"/>'


def workshop_wall():
    """pale back wall with an arched window below the name, 48 wide and seamless"""
    s = '<g id="far"><path fill="url(#wl)" d="M0 1V-40H48V1z"/><path fill="#f4e4c8" d="M0-42H48v2H0z"/>'
    s += '<path fill="#cdb49c" d="M11-4V-14q0-9 12-9t12 9V-4z"/><path fill="url(#gl)" d="M14-6V-14q0-6 9-6t9 6V-6z"/>'
    s += '<path stroke="#cdb49c" stroke-width="1.400" d="M23-20V-6M14-13.500h18"/>'
    s += '<path fill="#fff" opacity=".5" d="M16-8l4-10h3l-4 10z"/><path fill="#f4e4c8" d="M10-5h26v2H10z"/>'
    return s + '<path stroke="#d4bca0" stroke-width=".8" d="M0-28h6M40-22h8M2-16h6M39-10h6M1-4h6"/></g>'


def wood_blocks():
    """three wood blocks"""
    s = '<g id="blocks">'
    for x, y in ((0, -4), (9, -4), (4, -9)):
        s += (
            box(x, y, 7, 5, "url(#mp)", 0.8)
            + f'<circle cx="{x + 3.5}" cy="{y + 2.5}" r="1.300" fill="none" stroke="#a86030" stroke-width=".6"/>'
        )
    return s + "</g>"


def oil_can():
    """oil can with a long spout"""
    s = f'<g id="oilcan"><path fill="none" stroke="{K}" stroke-width="2.400" stroke-linecap="round" d="M6-5L11.500-10.500"/>'
    s += '<path fill="none" stroke="#c8c8d0" stroke-width=".9" stroke-linecap="round" d="M6-5L11.500-10.500"/>'
    s += box(3, -9, 3, 3, "#585860", 0.4) + box(1, -6, 7, 6, "url(#st)", 1.6)
    return s + '<path fill="none" stroke="#585860" stroke-width=".9" d="M1-5q-2 0-1 3h1"/></g>'


def floor_curls():
    """two small shavings on the floor"""
    d = "M1-1q-2-4 2-4t1 3M7-1q1-3 4-2.500t0 2.500"
    s = f'<g id="curls"><path fill="none" stroke="{K}" stroke-width="2.200" stroke-linecap="round" d="{d}"/>'
    return s + f'<path fill="none" stroke="#f4d498" stroke-width="1" stroke-linecap="round" d="{d}"/></g>'


DEFS = (
    grad("wd", (0, "#d89058"), (1, "#8c5030"))
    + grad("wp", (0, "#c07844"), (0.5, "#a06034"), (1, "#704020"), x2=1, y2=0)
    + grad("sb", (0, "#6c9cd0"), (1, "#2c5080"))
    + grad("br", (0, "#ffe89a"), (0.5, "#e8b440"), (1, "#a07020"))
    + grad("st", (0, "#d0d0d8"), (1, "#787884"))
    + grad("mp", (0, "#f8e0b0"), (0.45, "#e0ac64"), (1, "#a86834"))
    + grad("mb", (0, "#f8e0b0"), (0.45, "#e0ac64"), (1, "#a86834"), x2=0.6)
    + grad("cn", (0, "#f08060"), (1, "#a83020"), x2=1, y2=0)
    + grad("fl", (0, "#bc7c48"), (1, "#8c5430"))
    + grad("wl", (0, "#e8d4b8"), (1, "#dcc4a4"))
    + grad("gl", (0, "#d4ecf8"), (1, "#f4f4e4"))
    + workshop_wall()
    + wood_blocks()
    + oil_can()
    + floor_curls()
)


def sign():
    """right half of the sign in 32 units: a turned solid between two lathe centres"""
    d, b = sign_sky("#e8c8a0", "#fcf0d8")
    d += (
        fade("tb", "#6c9cd0", "#2c5080")
        + fade("tm", "#f8e0b0", "#b87838")
        + fade("tw", "#d89058", "#8c5030")
        + fade("ts", "#d0d0d8", "#787884")
    )
    line = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'

    def block(x, y, w, h, fill):
        """one outlined block of the sign"""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx=".6" fill="{fill}"{line}/>'

    b += sign_cloud(20, 5.5) + rect(14, 26, 31, 19, "#a86c40") + rect(14, 26, 31, 1, "#dca06c")
    b += block(23, 8, 5, 15, "url(#tb)") + f'<path fill="url(#ts)"{line} d="M23 13l-3 3 3 3z"/>'
    b += f'<circle cx="14.500" cy="15.500" r="4.600" fill="url(#tm)"{line}/>'
    b += f'<path fill="url(#tm)"{line} d="M18 11.500L22 15.500v1L18 20.500z"/>' + block(2, 23, 28, 3, "url(#tw)")
    return d, b


LOOK = Tornus()
