"""20-watts-was-enough: learning on little power. Hero = bell jar with a sparse glowing tree, fed by a hand crank."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#281820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
JAR_X = 0
BRANCHES = (
    ("M48 -12V-24L46.500 -30", 4),
    ("M47 -22L40 -28L34 -30L30.500 -35", 2.2),
    ("M34 -30L30 -28L26 -30", 1.2),
    ("M40 -28L38 -36L33.500 -41", 1.2),
    ("M46.500 -30L44.500 -38L46.500 -44L43.500 -48", 2.2),
    ("M44.500 -38L38.500 -44", 1.2),
    ("M46.500 -44L50.500 -49", 1.2),
    ("M48 -24L55 -31L57 -38L63 -42", 2.2),
    ("M57 -38L54.500 -45", 1.2),
    ("M55 -31L62 -31L67 -34", 1.2),
    ("M63 -42L67 -41", 1.2),
    ("M63 -42L62.500 -47", 1.2),
)
WARM = ((30.5, -35.5), (43.5, -48.5), (63.5, -42.5), (67.5, -34.5))
DARK = ((25.5, -30.5), (33.5, -41.5), (37.5, -44.5), (51, -49.5), (54.5, -45.5), (68, -40.5), (62.5, -47.5))


class TwentyWatts(Project):
    """a potting bench on a blue evening: a tree under glass, few buds glow, a small crank gives the power"""

    name, tag, org = "20-watts-was-enough", "research on frugal AI", "tekmora"
    lines = ("20 watts", "was enough")
    says = "Research on AI that learns with the power a brain needs, about 20 watts."
    accent = "#a85808"
    ink = "#141830"
    sky8 = "32"
    sky16 = ("#88a0e0", "#90a8e0", "#98a8e0", "#a8b0e0", "#b8b0e0", "#c8b8d8", "#d8c0d0")
    sky = ("#8aa2e0", "#a8b0e2", "#d8c0d4")
    cloud = ("#c8c4ec", "#aaa6d8")
    clouds = [(114, -52), (-118, -52), (-176, -60), (160, -46), (214, -58), (-226, -44), (268, -50)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#583828", "#402820", "#302020")
    deep = ("#5c3828", "#24181c")
    farw = 96
    tagw = 0.8
    namew = 0.82
    cuts = (28, 47, 66)
    seam = 66
    peak = -61
    mark = (66, -58)
    span = (0, 127)
    whole = 129
    more = [(8, "mushrooms", 1), (38, "fern", 1), (64, "tray", 1)]
    more_w = 82

    def hero_old(self, era, c, v):
        """nothing behind the planks: jar and dynamo stand on them, see items_old"""

    def items_old(self, era, c, v):
        """plants, then the jar, its wire and the dynamo"""
        super().items_old(era, c, v)
        c.put(self.sp("jar", era), JAR_X, 1)
        c.put(self.sp("wire", era), 74 + JAR_X, 2)
        c.put(self.sp("dynamo", era), 96, 1)

    def hero_new(self, v):
        """nothing behind the planks in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """potting bench planks with mossy seams"""
        return planks(x0, w)

    def front_new(self, v):
        """plants, then the jar with tree and glass, the wire and the dynamo"""
        jar = f'<g transform="translate({JAR_X} 0)">' + base() + tree() + glass() + wire() + "</g>"
        return self.uses(v) + jar + dynamo()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def box(x, y, w, h, fill, rx=0.6):
    """one outlined block"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{LINE}/>'


def planks(x0, w):
    """three planks with seams, knots and moss"""
    s = rect(x0, 0, w, 12, "#8c5434")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 2
    for y, shift in ((0, 3), (4, 15), (8, 9)):
        s += rect(x0, y, w, 1, "#c88858") + rect(x0, y + 3, w, 1, "#4c2c1c")
        for n in range(count):
            x = start + 24 * n + shift
            s += rect(x, y, 0.8, 3, "#4c2c1c") + f'<circle cx="{x + 2.5}" cy="{y + 1.7}" r=".6" fill="#3c2014"/>'
            s += f'<ellipse cx="{x + 8}" cy="{y + 3.2}" rx="2.200" ry=".9" fill="#5c8844"/>'
    return s


def base():
    """turned wooden base with a brass binding post"""
    s = box(18, -11, 60, 4, "url(#wd)", 1.5) + box(21, -7, 54, 5, "url(#wk)") + box(17, -2, 62, 3, "url(#wd)", 1.2)
    s += rect(19, -10.3, 58, 0.8, "#f8c088") + rect(18, -1.4, 60, 0.7, "#f8c088")
    return s + box(72, -6.5, 3.4, 3.4, "url(#br)", 1.6)


def tree():
    """sparse branching tree: four warm buds, seven dark ones"""
    s = ""
    for d, width in BRANCHES:
        s += f'<path fill="none" stroke="#704028" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'
    s += '<path fill="none" stroke="#a86c40" stroke-width="1.200" stroke-linecap="round" d="M47 -13V-24L45.500 -30"/>'
    s += '<path fill="#704028" d="M42 -11q4-1 4.500-4h3q.5 3 5 4z"/>'
    for x, y in DARK:
        s += f'<circle cx="{x}" cy="{y}" r="1.500" fill="#583424" stroke="{K}" stroke-width=".5"/>'
    for x, y in WARM:
        s += f'<circle cx="{x}" cy="{y}" r="6.500" fill="url(#gw)"/>'
        s += f'<circle cx="{x}" cy="{y}" r="2.500" fill="url(#bud)" stroke="#985808" stroke-width=".5"/>'
    return s


def glass():
    """bell jar: tinted glass, outline, highlights and knob"""
    shape = "M21 -11V-38C21-48.500 33-56.500 48-56.500S75-48.500 75-38V-11"
    s = f'<path fill="#e8f4ff" fill-opacity=".16" d="{shape}z"/>'
    s += f'<path fill="none" stroke="{K}" stroke-width="1.800" d="{shape}"/>'
    s += f'<path fill="none" stroke="#f0f8ff" stroke-width=".8" d="{shape}"/>'
    s += '<path fill="none" stroke="#fff" stroke-width="1.300" stroke-linecap="round" d="M25 -20V-38q.5-6 7-10.500M25.500 -16.500v.5"/>'
    s += '<path fill="none" stroke="#fff" stroke-width=".9" stroke-linecap="round" opacity=".6" d="M71 -34v6"/>'
    return s + box(45, -61, 6, 4.5, "url(#gk)", 1.8)


def wire():
    """one thin copper wire from the binding post to the dynamo"""
    d = "M75.500 -4.500C81-4 81 1 89.500 .5S96-6.500 102 -6.500"
    return (
        f'<path fill="none" stroke="{K}" stroke-width="2" stroke-linecap="round" d="{d}"/>'
        f'<path fill="none" stroke="#e8a048" stroke-width=".9" stroke-linecap="round" d="{d}"/>'
    )


def dynamo():
    """hand crank dynamo: coil block, post, brass spoked wheel and wooden handle; left edge x = 96"""
    s = '<g transform="translate(96 0)">' + box(2, -3, 26, 3.4, "url(#wd)") + box(3, -11, 9, 8, "url(#ir)", 1)
    s += '<path stroke="#d89040" stroke-width="1" d="M4.500 -10v6M6.500 -10v6M8.500 -10v6M10.500 -10v6"/>'
    s += box(17, -15, 3, 12, "url(#ir)")
    s += f'<circle cx="18.500" cy="-14.500" r="8" fill="none" stroke="{K}" stroke-width="3.800"/>'
    s += '<circle cx="18.500" cy="-14.500" r="8" fill="none" stroke="url(#br)" stroke-width="2.200"/>'
    spokes = "M11.500 -14.500h14M18.500 -21.500v14M13.500 -19.500l10 10M23.500 -19.500l-10 10"
    s += f'<path stroke="#c89030" stroke-width="1.100" d="{spokes}"/>'
    s += f'<circle cx="18.500" cy="-14.500" r="2.300" fill="#f8e8a0"{LINE}/><circle cx="18.500" cy="-14.500" r=".8" fill="#505868"/>'
    s += f'<path stroke="{K}" stroke-width="2.400" stroke-linecap="round" d="M19 -15L25 -22"/>'
    s += '<path stroke="#9098a8" stroke-width="1" stroke-linecap="round" d="M19 -15L25 -22"/>'
    return s + box(24.5, -27.5, 3.4, 6, "url(#wd)", 1.6) + "</g>"


def greenhouse():
    """pale greenhouse frame with panes, 96 wide and seamless"""
    s = '<g id="far">' + rect(0, -2, 96, 3, "#8c9ccc")
    frame = "M0-6L24-11 48-6 72-11 96-6M0-6h96M0-3h96"
    frame += "".join(f"M{x} {-6 - (5 - abs((x % 48) - 24) * 5 / 24):.1f}V0" for x in range(0, 96, 12))
    s += '<path fill="#c8d4f4" fill-opacity=".35" d="M0-6L24-11 48-6 72-11 96-6V0H0z"/>'
    s += f'<path fill="none" stroke="#7888b8" stroke-width=".7" d="{frame}"/>'
    return s + "</g>"


def toadstools():
    """two small mushrooms"""
    s = '<g id="mushrooms">' + box(3.5, -8, 3, 8.5, "#f4ecec", 1) + box(9.8, -4, 2.4, 4.5, "#f4ecec", 0.8)
    s += f'<path fill="url(#rd)"{LINE} d="M0 -7q.5-5.500 5-5.500t5 5.500z"/><path fill="url(#rd)"{LINE} d="M8 -3q0-3.500 3-3.500t3 3.500z"/>'
    return (
        s
        + '<circle cx="3.500" cy="-9.500" r=".8" fill="#fff"/><circle cx="6.500" cy="-10.500" r=".6" fill="#fff"/></g>'
    )


def fern_pot():
    """small fern in a clay pot"""
    s = '<g id="fern">'
    fronds = "M8.500-4.500Q5-8 1.500-7M8.500-4.500Q6-9 3.500-9M8.500-4.500V-10M8.500-4.500Q11-9 13.500-9M8.500-4.500Q12-8 15.500-7"
    s += f'<path fill="none" stroke="{K}" stroke-width="3" stroke-linecap="round" d="{fronds}"/>'
    s += f'<path fill="none" stroke="#68a850" stroke-width="1.600" stroke-linecap="round" d="{fronds}"/>'
    return s + box(5, -4, 7, 4.4, "url(#wd)") + box(4, -5, 9, 2, "url(#wd)") + "</g>"


def seed_tray():
    """low seed tray with seedlings"""
    s = '<g id="tray">'
    for x in (4.5, 8.5, 12.5, 16.5):
        leaves = f"M{x}-4v-2.500q-.5-1.500-2-1M{x}-6.500q.5-1.500 2-1"
        s += f'<path fill="none" stroke="{K}" stroke-width="2" stroke-linecap="round" d="{leaves}"/>'
        s += f'<path fill="none" stroke="#88c860" stroke-width="1" stroke-linecap="round" d="{leaves}"/>'
    return s + box(1, -4, 18, 4.4, "url(#wd)") + "</g>"


DEFS = (
    grad("wd", (0, "#e09858"), (1, "#944c28"))
    + grad("wk", (0, "#90502c"), (1, "#5c2c1c"))
    + grad("br", (0, "#ffe89a"), (0.55, "#e8ac40"), (1, "#a87020"))
    + grad("ir", (0, "#9098b0"), (1, "#404860"))
    + grad("rd", (0, "#f06050"), (1, "#a82828"))
    + grad("gk", (0, "#f0f8ff"), (1, "#88a8d8"))
    + '<radialGradient id="gw"><stop offset=".2" stop-color="#ffd860" stop-opacity=".9"/>'
    '<stop offset="1" stop-color="#ffc040" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="bud" cx=".35" cy=".35"><stop offset="0" stop-color="#fffbe0"/>'
    '<stop offset=".5" stop-color="#ffd040"/><stop offset="1" stop-color="#f08818"/></radialGradient>'
    + greenhouse()
    + toadstools()
    + fern_pot()
    + seed_tray()
)


def sign():
    """right half of the sign in 32 units: the bell jar with the glowing tree"""
    d, b = sign_sky("#98a8e8", "#e0c4d4")
    d += fade("tw", "#e09858", "#884824") + fade("tb", "#fff4b8", "#f89820")
    line = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
    b += sign_cloud(25, 3) + rect(14, 25, 31, 20, "#784830") + rect(14, 25, 31, 1.1, "#c88858")
    b += f'<path fill="#e8f4ff" fill-opacity=".45"{line} d="M7 22V13C7 8 11 4.500 16 4.500S25 8 25 13v9z"/>'
    b += '<path fill="none" stroke="#704028" stroke-width="2.200" stroke-linecap="round" d="M16 22v-8M16 17l4-4"/>'
    for x, y in ((20.5, 12.5), (15.5, 8.5)):
        b += f'<circle cx="{x}" cy="{y}" r="2.700" fill="url(#tb)"{line}/>'
    b += f'<rect x="14" y="2" width="4" height="2.600" rx=".8" fill="#d8ecff"{line}/>'
    b += f'<rect x="6" y="22" width="20" height="3" rx=".5" fill="url(#tw)"{line}/>'
    return d, b


LOOK = TwentyWatts()
