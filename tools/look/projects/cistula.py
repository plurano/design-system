"""cistula: shared Python helpers. Hero = open wicker chest with raised lid, brass clasp and five tools, three small baskets on a bench."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_sky

K = "#201810"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Cistula(Project):
    """a warm afternoon in an airy loft: an open wicker tool chest shares its helpers into three small woven baskets"""

    name, tag, org = "cistula", "shared Python helpers", "plurano"
    says = "Shared Python helpers of the Plurano framework family."
    accent = "#b84028"
    ink = "#24160c"
    sky8 = "37"
    sky16 = ("#d8c8a8", "#e0d0b0", "#e8d8b8", "#f0e0c0", "#f8e8c8", "#f8e0b8", "#f8d8a8")
    sky = ("#decba8", "#efe0c2", "#fce2b4")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#684028", "#482818", "#301810")
    deep = ("#684028", "#281610")
    farw = 96
    tagw = 0.82
    namew = 0.82
    cuts = (24, 48, 68)
    seam = 68
    peak = -56
    mark = (48, -54)
    span = (0, 125)
    items = [(-15, "rods", 1), (1, "pots", 2)]
    more = [(5, "halfbasket", 1), (27, "rods", 1), (49, "pots", 2)]
    more_w = 80

    def hero_old(self, era, c, v):
        """nothing behind the floorboards: the chest and bench stand on them"""

    def items_old(self, era, c, v):
        """willow bundles, half-woven baskets and clay pots, then the wicker chest and bench"""
        super().items_old(era, c, v)
        c.put(self.sp("chest", era), 15, 2)

    def hero_new(self, v):
        """nothing behind the floorboards in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """warm wooden loft floorboards"""
        return floorboards(x0, w)

    def front_new(self, v):
        """floor items, large open wicker chest with tools, and three small baskets on a bench"""
        return self.uses(v) + chest_back() + chest_tools() + chest_front() + bench_baskets()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def floorboards(x0, w):
    """warm wooden loft boards in three staggered courses"""
    s = rect(x0, 0, w, 12, "url(#fl)") + rect(x0, 0, w, 0.8, K)
    for y in (1, 5, 9):
        s += rect(x0, y, w, 0.8, "#f0c48c", ' opacity=".65"')
    s += rect(x0, 4, w, 0.8, "#6c401c") + rect(x0, 8, w, 0.8, "#6c401c") + rect(x0, 11.2, w, 0.8, "#543014")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    joints = ""
    for idx in range(count):
        bx = start + 24 * idx
        joints += f"M{bx + 7} 0.8v3.2M{bx + 19} 4.8v3.2M{bx + 13} 8.8v2.6"
    return s + f'<path stroke="#5c3416" stroke-width=".8" d="{joints}"/>'


def wicker_weave(x, y, w, h, step=3.5):
    """woven willow ribs and cross-plaits inside a wicker panel"""
    rib_count = max(1, int((h - 1) // 2.4))
    stake_count = max(1, int((w - 2) // step))
    ribs = "".join(f"M{x + 0.8} {y + 1.4 + 2.4 * idx:.1f}h{w - 1.6:.1f}" for idx in range(rib_count))
    stakes = "".join(f"M{x + 2 + step * idx:.1f} {y + 0.6}v{h - 1.2:.1f}" for idx in range(stake_count))
    s = f'<path stroke="#8c5420" stroke-width=".85" stroke-linecap="round" d="{ribs}"/>'
    return s + f'<path stroke="#f8d484" stroke-width=".9" stroke-dasharray="1.6 1.6" d="{stakes}"/>'


def chest_back():
    """lid stays, dark chest recess and raised open wicker lid with upper brass clasp"""
    s = box(20, -43, 2, 19, "url(#ir)", 0.4) + box(76, -43, 2, 19, "url(#ir)", 0.4)
    s += box(19, -27, 58, 4, "#3c2410", 0.5)
    s += box(18, -52, 60, 9, "url(#wk)", 1) + wicker_weave(19, -51, 58, 7, 4)
    s += box(17.5, -52.5, 61, 2.2, "url(#wl)", 0.9)
    return s + box(46, -45, 5, 4, "url(#br)", 0.6)


def chest_tools():
    """five tidy hand tools rising clearly from the open wicker chest"""
    s = f'<path fill="none" stroke="{K}" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round" d="M23-24l4-16 4 11 2-8"/>'
    s += '<path fill="none" stroke="#f8e8a8" stroke-width="1.600" stroke-linecap="round" stroke-linejoin="round" d="M23-24l4-16 4 11 2-8"/>'
    s += f'<circle cx="27" cy="-40" r="1.100" fill="url(#br)"{LINE}/>'
    s += box(37, -34, 3, 10, "url(#rd)", 0.5) + box(35, -37, 7, 3, "url(#ir)", 0.4)
    s += f'<path fill="#f8e6a8"{LINE} d="M34.500-37h8l-.8-6h-6.400z"/>'
    s += '<path stroke="#c88c38" stroke-width=".7" d="M36.800-42.500v4.500M38.500-42.500v4.500M40.200-42.500v4.500"/>'
    s += box(47, -27, 3, 3, "url(#wd)", 0.3) + box(44, -29, 9, 2, "url(#wd)", 0.5)
    s += (
        box(45, -38, 7, 9, "url(#rd)", 0.6)
        + '<path stroke="#882418" stroke-width=".7" d="M45.600-35h5.800M45.600-32h5.800"/>'
    )
    s += box(44, -40, 9, 2, "url(#wd)", 0.5)
    s += box(55, -30, 8, 6, "url(#br)", 0.8) + box(56, -39, 6, 9, "url(#gl)", 0.8)
    s += '<ellipse cx="59" cy="-34" rx="1.400" ry="2.200" fill="#ffe048"/>'
    s += box(55, -41, 8, 2, "url(#br)", 0.6) + f'<circle cx="59" cy="-42.200" r="1.200" fill="none"{LINE}/>'
    s += box(69, -35, 3, 11, "#e8b47c", 0.5) + box(65, -43, 11, 8.5, "url(#wd)", 1)
    return s + rect(66, -42.2, 9, 1, "#f4c892", ' opacity=".75"') + box(69, -44.2, 3, 1.4, "#e8b47c", 0.3)


def chest_front():
    """woven wicker chest body, braided rim and base, side handles and front brass clasp"""
    s = box(16, -16, 2.5, 6, "url(#wk)", 1) + box(77.5, -16, 2.5, 6, "url(#wk)", 1)
    s += box(18, -22, 60, 21, "url(#wk)", 1) + wicker_weave(19, -21, 58, 19, 4)
    s += box(17, -25, 62, 3.2, "url(#wl)", 1.1) + box(17, -2, 62, 3, "url(#wk)", 1)
    return (
        s
        + box(45, -25, 7, 7, "url(#br)", 0.8)
        + f'<path fill="{K}" d="M48.500-23a1 1 0 1 1-.010 0zm-.6 1.400h1.200v2.200h-1.200z"/>'
    )


def mini_tool_svg(idx, x):
    """one matching helper tool rising from a small basket on the bench"""
    if idx == 0:
        s = f'<path fill="none" stroke="{K}" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round" d="M{x + 2.5}-17l3-9 2.800 7"/>'
        return (
            s
            + f'<path fill="none" stroke="#f8e8a8" stroke-width="1.300" stroke-linecap="round" stroke-linejoin="round" d="M{x + 2.5}-17l3-9 2.800 7"/>'
        )
    if idx == 1:
        s = box(x + 4, -21, 2, 4, "url(#rd)", 0.3) + box(x + 2.8, -23, 4.4, 2, "url(#ir)", 0.3)
        return s + f'<path fill="#f8e6a8"{LINE} d="M{x + 2.2}-23h5.600l-.6-4h-4.400z"/>'
    return box(x + 4, -22, 2, 5, "#e8b47c", 0.3) + box(x + 2, -27, 6.2, 5, "url(#wd)", 0.8)


def bench_baskets():
    """wooden bench with three equal small woven baskets, each holding one shared helper"""
    s = box(89, -3, 30, 2, "#804c24", 0.3) + box(87, -6, 3, 7, "url(#wd)", 0.4) + box(118, -6, 3, 7, "url(#wd)", 0.4)
    s += box(84, -8, 40, 3, "url(#wd)", 0.6) + rect(85, -7.3, 38, 0.7, "#f4c892")
    for idx, bx in enumerate((86, 99, 112)):
        s += mini_tool_svg(idx, bx)
        s += box(bx, -16, 10, 8, "url(#wk)", 0.9) + wicker_weave(bx + 0.6, -15.4, 8.8, 6.8, 2.8)
        s += box(bx - 0.3, -17.2, 10.6, 2, "url(#wl)", 0.8)
    return s


def loft_far():
    """pale airy barn loft with timber posts, braces and one round window, 96 wide"""
    s = '<g id="far" opacity=".82"><rect x="0" y="-3" width="96" height="4" fill="#cbb28a"/>'
    s += '<rect x="0" y="-15" width="96" height="2" fill="#cbb28a"/><rect x="0" y="-15" width="96" height=".9" fill="#e4cfa8"/>'
    for px in (10, 62):
        s += f'<rect x="{px}" y="-13" width="4" height="11" fill="#cbb28a"/>'
        s += f'<path stroke="#cbb28a" stroke-width="1.800" d="M{px - 6}-13l6 6M{px + 4}-7l6-6"/>'
    s += '<circle cx="38" cy="-8.500" r="4" fill="#f8f2dc" stroke="#cbb28a" stroke-width="1.800"/>'
    return s + '<path stroke="#cbb28a" stroke-width="1.100" d="M34-8.500h8M38-12.500v8"/></g>'


def willow_rods():
    """bundle of golden willow rods tied with two warm red bands"""
    s = '<g id="rods">' + box(2, -6, 10, 2.2, "url(#wl)", 0.8) + box(1, -4.2, 11, 2.2, "url(#wk)", 0.8)
    s += box(1, -2.2, 10, 2.2, "#a86c28", 0.8)
    return s + box(4, -6.2, 1.8, 6.2, "url(#rd)", 0.4) + box(8.2, -6.2, 1.8, 6.2, "url(#rd)", 0.4) + "</g>"


def half_basket():
    """half-woven wicker basket with upright willow stakes"""
    s = '<g id="halfbasket">'
    stakes = "".join(f"M{sx} -10.500v6" for sx in (2.5, 4.5, 6.5, 8.5, 10.5))
    s += f'<path stroke="{K}" stroke-width="2.100" stroke-linecap="round" d="{stakes}"/>'
    s += f'<path stroke="#ecc470" stroke-width="1" stroke-linecap="round" d="{stakes}"/>'
    return s + box(2, -5, 9, 5, "url(#wk)", 0.8) + wicker_weave(2.5, -4.5, 8, 4, 2.5) + "</g>"


def clay_pots():
    """pair of small terracotta clay pots"""
    s = f'<g id="pots"><path fill="url(#rd)"{LINE} d="M1.500-6h4l.6 6h-5.200z"/>' + box(1, -8, 5, 2, "url(#rd)", 0.6)
    return s + box(6, -4.2, 4, 4.2, "url(#rd)", 0.7) + box(5.8, -5.2, 4.4, 1.4, "url(#rd)", 0.5) + "</g>"


DEFS = (
    grad("wk", (0, "#e6ac52"), (1, "#a46824"))
    + grad("wl", (0, "#fae094"), (1, "#cc8e38"))
    + grad("wd", (0, "#d89458"), (1, "#884e26"))
    + grad("fl", (0, "#c88448"), (1, "#8a5228"))
    + grad("br", (0, "#fff09c"), (0.55, "#e0a834"), (1, "#9c6818"))
    + grad("rd", (0, "#e86e4c"), (1, "#9c2e1e"))
    + grad("ir", (0, "#a8b0bc"), (1, "#545c68"))
    + grad("gl", (0, "#e6f8fc"), (1, "#98d0dc"))
    + loft_far()
    + willow_rods()
    + half_basket()
    + clay_pots()
)


def sign():
    """right half of the sign in 32 units: open wicker chest with raised lid, clasp and tools"""
    d, b = sign_sky("#e4d2b2", "#fae4be")
    d += (
        fade("sk", "#e8b056", "#a46824")
        + fade("sl", "#fae298", "#c88c36")
        + fade("sw", "#d89458", "#884e26")
        + fade("sb", "#fff09c", "#a46c1c")
        + fade("sr", "#e86e4c", "#9c2e1e")
    )
    b += rect(14, 25, 31, 20, "#94582c") + rect(14, 25, 31, 1.2, "#dca062")
    b += '<path stroke="#683c1c" stroke-width=".8" d="M14 30h31M14 35h31M22 25v5M29 30v5"/>'
    b += box(24.8, 7, 1.8, 8, "#78808c", 0.4)
    b += box(7, 4, 18, 3.2, "url(#sk)", 0.8) + box(14, 6, 4, 2.2, "url(#sb)", 0.4)
    b += box(15, 11, 2.2, 4, "url(#sr)", 0.3) + box(14.2, 8.2, 3.8, 3, "#f8e8a8", 0.4)
    b += box(20.8, 11, 2, 4, "#e8b47c", 0.3) + box(19.6, 8.2, 4.4, 3.2, "url(#sw)", 0.6)
    b += box(5, 15, 22, 9, "url(#sk)", 0.9) + wicker_weave(15.5, 16, 10.8, 7, 3)
    b += box(4.6, 14, 22.8, 2.2, "url(#sl)", 0.8)
    b += box(14, 14, 4, 5, "url(#sb)", 0.6) + rect(15.4, 16, 1.2, 1.8, "#f8e8a8")
    return d, b


LOOK = Cistula()
