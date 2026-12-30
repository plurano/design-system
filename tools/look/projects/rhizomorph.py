"""rhizomorph: a home that runs itself. Hero = cosy cottage over a living underground cord network."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_sky

K = "#181820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)
BEADS = (
    (28, 2),
    (31, -4.5),
    (41, 1.5),
    (49, -3.5),
    (54, 7),
    (59, 1.2),
    (66, -4.5),
    (76, 1.5),
    (85, -4.5),
    (96, 1.2),
    (107, -4.5),
    (112, 6),
)


class Rhizomorph(Project):
    """dusk on own ground: a warm cottage, garden lamp and glasshouse fed by one branching cord network below"""

    name, tag, org = "rhizomorph", "a home that runs itself", "lusoris"
    says = "Local-first smart-home and building-automation engine: Rust core, SvelteKit interface."
    accent = "#d07818"
    ink = "#181c2c"
    sky8 = "32"
    sky16 = ("#90a8e0", "#98b0e0", "#a8b8e0", "#b8c0d8", "#d0c8d0", "#e8d0c0", "#f8d8a8")
    sky = ("#92aae2", "#c6c6dc", "#fad8aa")
    cloud = ("#e8e4f6", "#c8c2e2")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#483028", "#382018", "#201818")
    deep = ("#4a3026", "#1e1416")
    farw = 96
    tagw = 0.78
    namew = 0.84
    cuts = (22, 46, 65)
    seam = 65
    peak = -58
    mark = (49, -56)
    span = (16, 125)
    more = [(4, "mushrooms", 1), (26, "woodpile", 1), (52, "barrel", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the ground band: the homestead cut sits in front, see items_old"""

    def items_old(self, era, c, v):
        """mushrooms, wood pile and rain barrel, then the cottage and its underground cord cut"""
        super().items_old(era, c, v)
        c.put(self.sp("homestead", era), 16, 11)

    def hero_new(self, v):
        """nothing behind the ground band in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """low dusk grass over dark earth with scattered stones"""
        return earth_band(x0, w)

    def front_new(self, v):
        """ground items, earth cut with glowing cords, cottage, garden lamp and glasshouse"""
        return self.uses(v) + earth_cut() + cottage() + garden_lamp() + glasshouse()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def earth_band(x0, w):
    """low moss grass with earth and small stones below"""
    s = rect(x0, 0, w, 4, "url(#gr)") + rect(x0, 4, w, 8, "url(#ea)") + rect(x0, 0, w, 0.9, "#84c454")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    for idx in range(count):
        bx = start + 24 * idx
        for dx, dy in ((4, 6.5), (15, 8.5), (20, 5.5)):
            s += f'<ellipse cx="{bx + dx}" cy="{dy}" rx="1.3" ry=".8" fill="#888078"/>'
    return s + rect(x0, 3.4, w, 0.8, "#285828")


def earth_cut():
    """dark cut-away soil bed under the home with thick branching cords and light beads"""
    s = box(17, -8.5, 108, 18.8, "url(#ec)", 1.4)
    s += box(17, -10.2, 108, 2.4, "url(#gr)", 1) + rect(18, -9.8, 106, 0.8, "#90d058")
    for sx, sy in ((23.5, -3), (40.5, 7.5), (63.5, -4), (79.5, 7.5), (101.5, -3), (118.5, 6.5)):
        s += f'<ellipse cx="{sx}" cy="{sy}" rx="1.6" ry="1" fill="#686058"/>'
    trunk = (
        "M24 2Q36 .8 49 2T76 1.5 107 1.2L116 3"
        "M32 1.2V-8M49 2V-8M66 1.4V-8M85 1.8V-8M107 1.2V-8"
        "M35 2Q30 6 23 7.2M49 2.5Q54 7 60 8M74 1.8Q82 6.2 91 7.2M104 1.8Q111 6 117 7.2"
    )
    s += f'<path fill="none" stroke="{K}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" d="{trunk}"/>'
    s += f'<path fill="none" stroke="url(#cd)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" d="{trunk}"/>'
    for bx, by in BEADS:
        s += f'<circle cx="{bx}" cy="{by}" r="2.6" fill="url(#gw)"/>'
        s += f'<circle cx="{bx}" cy="{by}" r="1.2" fill="#fffbe0" stroke="#c87818" stroke-width=".4"/>'
    return s


def lit_window(x, y, w, h):
    """warm glowing window with mullion cross and wooden sill"""
    mx, my = x + w / 2, y + h / 2
    s = box(x, y, w, h, "url(#wn)", 0.5)
    s += f'<path stroke="#683818" stroke-width=".9" d="M{mx:g} {y + 0.5:g}v{h - 1:g}M{x + 0.5:g} {my:g}h{w - 1:g}"/>'
    return s + box(x - 1, y + h - 0.3, w + 2, 2, "url(#wd)", 0.4)


def cottage():
    """steep-roofed cottage with brick chimney, three warm windows and a round oak door"""
    s = box(67, -55, 6, 17, "url(#rf)", 0.4) + box(66, -56.4, 8, 2.2, "#c8c0b8", 0.5)
    s += f'<path fill="url(#wl)"{LINE} d="M22-10V-31L49-51L77-31V-10z"/>'
    s += box(22, -31, 2.2, 21, "url(#wd)", 0.2) + box(74.8, -31, 2.2, 21, "url(#wd)", 0.2)
    s += box(21.5, -12, 56, 2.2, "#b8b0a8", 0.3)
    s += f'<path fill="url(#rf)"{LINE} d="M18-30.5L49-53.5L80-30.5L77.5-28.5L49-49.5L20.5-28.5z"/>'
    s += '<path stroke="#682420" stroke-width=".7" fill="none" d="M31-38h36M26-34h46"/>'
    s += lit_window(45, -42, 9, 7) + lit_window(27, -24, 9, 8) + lit_window(62, -24, 9, 8)
    s += f'<circle cx="49" cy="-15" r="5.2" fill="url(#wd)"{LINE}/>'
    s += '<path stroke="#683818" stroke-width=".7" d="M47-19.6v9.2M49-20v10M51-19.6v9.2"/>'
    s += f'<circle cx="51.8" cy="-15" r="1.1" fill="#f8d860" stroke="{K}" stroke-width=".5"/>'
    return s + box(43, -11, 13, 2, "#c8c0b8", 0.4)


def garden_lamp():
    """iron garden lamp glowing above its cord"""
    s = box(84, -20, 3, 10, "url(#ir)", 0.3) + box(82, -11.8, 7, 2, "url(#ir)", 0.4)
    s += '<circle cx="85.5" cy="-23" r="6" fill="url(#gw)"/>'
    s += box(82, -26, 7, 6, "url(#wn)", 0.6)
    return s + f'<path fill="url(#ir)"{LINE} d="M81-26h9l-2.5-3h-4z"/>'


def glasshouse():
    """small glasshouse on the right with pitched panes and warm plants inside"""
    glass = "M94-12V-21L108-30L122-21V-12z"
    s = f'<path fill="url(#gl)"{LINE} d="{glass}"/>'
    for px in (99, 107, 115):
        s += f'<path fill="#488838" stroke="{K}" stroke-width=".6" d="M{px - 1.5}-12q0-5 2-5.5t2 5.5z"/>'
        s += f'<circle cx="{px + 0.5}" cy="-15" r="1" fill="#f8d860"/>'
    bars = "M94-21h28M101-25.5V-12M108-30V-12M115-25.5V-12"
    s += f'<path fill="none" stroke="#505868" stroke-width=".9" d="{bars}"/>'
    s += '<path stroke="#ffffff" stroke-width=".8" stroke-linecap="round" opacity=".65" d="M97-19l4-4M111-19l3-3"/>'
    return s + box(93, -12, 30, 3, "url(#rf)", 0.4)


def forest_hills():
    """pale hills and a soft forest edge, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-8Q24-13 48-8T96-8V1z"/>'
    trees = "M0 1V-3" + "".join(f"L{x + 2} -6L{x + 4} -3L{x + 6} -7L{x + 8} -3L{x + 12} -4" for x in range(0, 96, 12))
    return s + f'<path fill="url(#ft)" d="{trees}V1z"/></g>'


def brown_mushrooms():
    """small group of three brown mushrooms, plain caps without spots"""
    s = '<g id="mushrooms">'
    for sx, sy, sw, sh in ((2, -4, 2, 4.2), (6, -6, 2.2, 6.2), (9, -3, 1.8, 3.2)):
        s += box(sx, sy, sw, sh, "#f0e0c8", 0.5)
    s += f'<path fill="url(#wd)"{LINE} d="M0-4q.5-3.5 3-3.5T6-4zM4-6q.5-3.8 3.2-3.8T10.4-6zM8-3q.4-2.5 2-2.5T12-3z"/>'
    return s + "</g>"


def rain_barrel():
    """wooden rain barrel with two iron hoops and water gleaming at the top"""
    s = f'<g id="barrel"><path fill="url(#wd)"{LINE} d="M2-12h8q1.8 6 0 12H2Q.2-6 2-12z"/>'
    s += f'<ellipse cx="6" cy="-11.6" rx="4.2" ry="1.2" fill="#88c8e0"{LINE}/>'
    s += '<path stroke="#505868" stroke-width="1.5" fill="none" d="M1.3-8.5h9.4M1.4-3.5h9.2"/>'
    return s + "</g>"


def wood_pile():
    """stacked split firewood logs"""
    s = '<g id="woodpile">'
    for ry, xs in ((-2.8, (1.5, 5, 8.5, 12)), (-5.6, (3, 6.8, 10.5)), (-8, (5, 8.8))):
        for lx in xs:
            s += box(lx, ry, 3.2, 2.8, "url(#wd)", 1.3)
            s += f'<circle cx="{lx + 1.6}" cy="{ry + 1.4}" r=".8" fill="#f0d8a8"/>'
    return s + "</g>"


DEFS = (
    grad("rf", (0, "#c85844"), (1, "#803028"))
    + grad("wl", (0, "#f6e8d2"), (1, "#ccb292"))
    + grad("wd", (0, "#cf8848"), (1, "#7c4420"))
    + grad("wn", (0, "#fff8c8"), (0.5, "#f8c848"), (1, "#e08818"))
    + grad("cd", (0, "#ffe478"), (1, "#df8818"))
    + grad("ec", (0, "#38241c"), (1, "#201412"))
    + grad("ea", (0, "#543828"), (1, "#301e18"))
    + grad("gr", (0, "#70b448"), (1, "#387430"))
    + grad("ir", (0, "#8c94a6"), (1, "#444c5c"))
    + grad("gl", (0, "#d4f0f8"), (1, "#7cb4cc"))
    + grad("fh", (0, "#b8c8e2"), (1, "#d4d4e4"))
    + grad("ft", (0, "#96aec6"), (1, "#b4c4d6"))
    + '<radialGradient id="gw"><stop offset="0" stop-color="#ffe068" stop-opacity=".75"/>'
    '<stop offset="1" stop-color="#f09820" stop-opacity="0"/></radialGradient>'
    + forest_hills()
    + brown_mushrooms()
    + rain_barrel()
    + wood_pile()
)


def sign():
    """right half of the sign in 32 units: cottage over branching glowing cord roots"""
    d, b = sign_sky("#94ace2", "#f0d2b4")
    d += (
        fade("sr", "#c85844", "#803028")
        + fade("sw", "#f6e8d2", "#ccb292")
        + fade("sc", "#ffe478", "#df8818")
        + fade("se", "#442c20", "#221412")
    )
    b += rect(14, 21, 31, 24, "url(#se)") + box(14, 19, 13, 2, "#589c3c", 0.4)
    b += box(20, 4, 3, 6, "url(#sr)", 0.3) + box(14, 11, 11, 8, "url(#sw)", 0.3)
    b += f'<path fill="url(#sr)"{LINE} d="M14 3L26 11.5H14z"/>'
    b += box(20, 13, 3, 3, "#f8d860", 0.3) + f'<circle cx="16" cy="15.8" r="2.3" fill="#cf8848"{LINE}/>'
    roots = "M14 23.5H23.5M16 21v6.5M19.8 23.8L23.5 28"
    b += f'<path fill="none" stroke="{K}" stroke-width="3.4" stroke-linecap="round" d="{roots}"/>'
    b += f'<path fill="none" stroke="url(#sc)" stroke-width="2" stroke-linecap="round" d="{roots}"/>'
    return d, b + '<circle cx="19.8" cy="23.8" r="1.1" fill="#fffbe0"/>'


LOOK = Rhizomorph()
