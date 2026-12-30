"""template-native-gpu: one mould, many builds. Hero = open gear casting mould on foundry bench, brick furnace and five gears."""

import math
from functools import partial

from stage import block, grad, n, rect
from world import Project, fade, sign_sky

K = "#201818"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)
GEARS = (
    (95, -22, "url(#gg)"),
    (106, -22, "url(#gc)"),
    (117, -22, "url(#gs)"),
    (100, -14, "url(#gb)"),
    (112, -14, "url(#gv)"),
)


class TemplateNativeGpu(Project):
    """late afternoon in the foundry: an open gear mould before a glowing brick furnace, five cast gears beside it"""

    name, tag, org = "template-native-gpu", "one mould, many builds", "plurano"
    lines = ("template-", "native-gpu")
    says = "Project template for C and C++ with GPU code, FFmpeg filters and signed releases."
    accent = "#d85818"
    ink = "#241612"
    sky8 = "37"
    sky16 = ("#d8c8b8", "#e0d0b8", "#e8d8b8", "#f0d8b0", "#f8e0b0", "#f8e0a8", "#f8d898")
    sky = ("#dccab8", "#eed8b6", "#fad69a")
    cloud = ("#fff6ea", "#ead8c6")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#504038", "#382820", "#201818")
    deep = ("#52423a", "#1e1616")
    farw = 96
    tagw = 0.78
    namew = 0.82
    cuts = (23, 47, 66)
    seam = 66
    peak = -59
    mark = (58, -57)
    span = (18, 125)
    more = [(4, "ladle", 1), (29, "sand", 1), (50, "ingots", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the stone floor: furnace, bench and tray stand on it, see items_old"""

    def items_old(self, era, c, v):
        """ladle, sand bucket and ingots, then furnace, open gear mould and tray of five gears"""
        super().items_old(era, c, v)
        c.put(self.sp("mould", era), 18, 1)

    def hero_new(self, v):
        """nothing behind the stone floor in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """heavy foundry stone floor slabs"""
        return stone_floor(x0, w)

    def front_new(self, v):
        """ground items, brick furnace, foundry bench with open two-part gear mould, and five cast gears"""
        return self.uses(v) + furnace() + open_mould() + gear_tray()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def stone_floor(x0, w):
    """three courses of dressed foundry stone floor slabs"""
    s = rect(x0, 0, w, 12, "url(#fl)") + rect(x0, 0, w, 0.8, K) + rect(x0, 0.8, w, 0.9, "#d6cec6")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    joints = ""
    for y, j1, j2 in ((4, 6, 17), (8, 11, 22)):
        s += rect(x0, y, w, 0.8, "#645c54") + rect(x0, y + 0.8, w, 0.7, "#cec6be")
        for idx in range(count):
            bx = start + 24 * idx
            joints += f"M{bx + j1} {y - 3.2}V{y}M{bx + j2} {y + 0.8}v3.2"
    return s + f'<path stroke="#645c54" stroke-width=".8" d="{joints}"/>'


def gear_path(cx, cy, outer_r, inner_r, teeth=8):
    """closed SVG path of an eight-toothed gear centered at (cx, cy)"""
    pts = []
    steps = teeth * 4
    for idx in range(steps):
        ang = 2 * math.pi * idx / steps - math.pi / (2 * teeth)
        rad = outer_r if (idx % 4) in (0, 1) else inner_r
        pts.append(f"{'M' if idx == 0 else 'L'}{n(cx + rad * math.cos(ang))} {n(cy + rad * math.sin(ang))}")
    return "".join(pts) + "z"


def furnace():
    """round brick furnace behind the bench with glowing mouth and short chimney"""
    s = box(29, -57, 8, 13, "url(#bk)", 0.4) + box(28, -58.2, 10, 2.2, "url(#ir)", 0.5)
    s += f'<path fill="url(#bk)"{LINE} d="M19 0V-40Q19-45.5 33-45.5T47-40V0z"/>'
    joints = "M19.5-37h27M19.5-29h27M19.5-23h27"
    s += f'<path stroke="#682418" stroke-width=".6" d="{joints}"/>'
    s += box(18.5, -33.2, 29, 2.2, "url(#ir)", 0.4) + box(18.5, -19.2, 29, 2.2, "url(#ir)", 0.4)
    s += f'<path fill="{K}" d="M25-20V-26.5a6 6 0 0 1 12 0V-20z"/>'
    s += '<path fill="url(#gl)" d="M26.2-20V-26a4.8 4.8 0 0 1 9.6 0V-20z"/>'
    return s + '<circle cx="31" cy="-22.5" r="2" fill="#fffbe0"/>'


def open_mould():
    """foundry bench holding the open two-part casting mould with gear-shaped hollows"""
    s = box(30, -11, 5, 11.2, "url(#wd)", 0.3) + box(78, -11, 5, 11.2, "url(#wd)", 0.3)
    s += box(34, -5, 45, 2.2, "#704020", 0.3) + box(27, -15, 60, 4.2, "url(#wd)", 0.6)
    for fx, cx in ((35, 46.5), (60, 71.5)):
        s += box(fx, -43, 23, 28, "url(#ir)", 1)
        s += box(fx + 2, -41, 19, 24, "url(#sd)", 0.5)
        s += rect(cx - 1.2, -43, 2.4, 7, K) + rect(cx - 0.6, -42.5, 1.2, 6, "#f06820")
        s += f'<path fill="#201616" stroke="#e87830" stroke-width="1" stroke-linejoin="round" d="{gear_path(cx, -29, 7.2, 5.1)}"/>'
        s += f'<circle cx="{cx}" cy="-29" r="1.8" fill="url(#ir)"{LINE}/>'
    for lx in (33, 83):
        s += box(lx, -38, 2.2, 3, "url(#ir)", 0.4) + box(lx, -23, 2.2, 3, "url(#ir)", 0.4)
    return s + box(58, -39, 2.2, 4, "#dce4ec", 0.5) + box(58, -24, 2.2, 4, "#dce4ec", 0.5)


def gear_tray():
    """tray on the right holding five equal cast gears in five metal colours"""
    s = box(91, -8, 3, 8.2, "url(#wd)", 0.3) + box(119, -8, 3, 8.2, "url(#wd)", 0.3)
    s += box(88, -29, 37, 21, "url(#wd)", 0.9) + box(90, -27, 33, 17, "#4c3e38", 0.5)
    for gx, gy, fill in GEARS:
        s += f'<path fill="{fill}"{LINE} d="{gear_path(gx + 0.5, gy + 0.5, 4.4, 3.1)}"/>'
        s += f'<circle cx="{gx + 0.5}" cy="{gy + 0.5}" r="1.2" fill="#2c2220" stroke="{K}" stroke-width=".6"/>'
    return s


def sawtooth_wall():
    """pale workshop wall with saw-tooth roof windows, 96 wide and seamless"""
    s = '<g id="far"><g transform="translate(0 1)">'
    roof = "M0 1V-3L6-10L24-3L30-10L48-3L54-10L72-3L78-10L96-3V1z"
    s += f'<path fill="url(#fw)" d="{roof}"/>'
    for bx in range(0, 96, 24):
        s += f'<path fill="url(#fg)" d="M{bx}-2L{bx + 6}-9.5V-2z"/>'
        s += f'<path stroke="#d0c0a8" stroke-width=".9" d="M{bx + 3}-6v4M0-2h96"/>'
    return s + "</g></g>"


def pouring_ladle():
    """long-handled iron foundry ladle on a notched rest"""
    s = '<g id="ladle">' + box(9, -3, 3, 3.2, "url(#ir)", 0.3)
    s += f'<path stroke="{K}" stroke-width="2.4" stroke-linecap="round" d="M6-4.5H14.5"/>'
    s += '<path stroke="#98a2ae" stroke-width="1.1" stroke-linecap="round" d="M6-4.5H14.5"/>'
    s += f'<path fill="url(#ir)"{LINE} d="M1-6h5.5v2.5a2.8 2.8 0 0 1-5.5 0z"/>'
    return s + f'<ellipse cx="3.8" cy="-5.8" rx="2.4" ry=".8" fill="#f47820"{LINE}/>' + "</g>"


def sand_bucket():
    """bucket filled with dark foundry moulding sand"""
    s = f'<g id="sand"><ellipse cx="5.5" cy="-8.2" rx="3.6" ry="1.8" fill="#6e5a4e"{LINE}/>'
    s += f'<path fill="url(#wd)"{LINE} d="M1.2-8h8.6L9 0H2z"/>'
    return s + '<path stroke="#505860" stroke-width="1.2" d="M1.4-6.4h8.2M1.8-2.4h7.4"/></g>'


def ingot_stack():
    """small stack of three cast metal ingots"""
    s = '<g id="ingots">'
    for ix, iy, fill in ((1, -3, "url(#gc)"), (7.2, -3, "url(#gs)"), (4.1, -6, "url(#gg)")):
        s += f'<path fill="{fill}"{LINE} d="M{ix + 0.8} {iy}h4.2l.8 3h-5.8z"/>'
    return s + "</g>"


DEFS = (
    grad("ir", (0, "#9aa4b0"), (1, "#48505a"))
    + grad("sd", (0, "#705c52"), (1, "#483a34"))
    + grad("bk", (0, "#c25038"), (1, "#7c2c1c"))
    + grad("gl", (0, "#fff298"), (0.5, "#f89824"), (1, "#d84818"))
    + grad("wd", (0, "#da9858"), (1, "#844a22"))
    + grad("gg", (0, "#fff098"), (0.5, "#eab22e"), (1, "#9e6c14"))
    + grad("gc", (0, "#f69c64"), (0.5, "#ce602e"), (1, "#883416"))
    + grad("gs", (0, "#eef2f8"), (0.5, "#9ea8b4"), (1, "#5c6470"))
    + grad("gb", (0, "#8cc0f0"), (0.5, "#467cb8"), (1, "#224678"))
    + grad("gv", (0, "#8ad8a4"), (0.5, "#429864"), (1, "#205c3a"))
    + grad("fl", (0, "#aca49c"), (1, "#807870"))
    + grad("fw", (0, "#ece0ca"), (1, "#dcd0b8"))
    + grad("fg", (0, "#dcecf8"), (1, "#f6f4e6"))
    + sawtooth_wall()
    + pouring_ladle()
    + sand_bucket()
    + ingot_stack()
)


def sign():
    """right half of the sign in 32 units: open casting mould frame with gear-shaped hollow"""
    d, b = sign_sky("#e0cfb8", "#fae0ac")
    d += fade("si", "#a6b0bc", "#4a525c") + fade("ss", "#725e54", "#463832")
    b += rect(14, 25, 31, 20, "#968e86") + rect(14, 25, 31, 1.1, "#d6cec6")
    b += box(26, 12, 2.2, 4, "url(#si)", 0.4) + box(14, 4, 12, 20, "url(#si)", 1)
    b += box(14, 6, 10, 16, "url(#ss)", 0.5) + rect(15, 4, 2, 4, "#f8f8e0")
    b += f'<path fill="#f8f8e0" stroke="#e87830" stroke-width=".9" stroke-linejoin="round" d="{gear_path(16, 14, 6.4, 4.4)}"/>'
    return d, b + f'<circle cx="16" cy="14" r="1.6" fill="url(#si)"{LINE}/>'


LOOK = TemplateNativeGpu()
