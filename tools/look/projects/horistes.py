"""horistes: one check for many projects. Hero = brass theodolite; a stencil and three equal gates beside it."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#281820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
FOOT = -4  # row under the small things: they stand on the wall
GATES = (86, 99, 112)
POLES = (18,)


class Horistes(Project):
    """meadows at a clear noon: the instrument sights along a wall into three plots with the same gate"""

    name, tag, org = "horistes", "one check for many projects", "plurano"
    says = "Reusable CI workflows and templates of the Plurano family."
    accent = "#6a6c20"
    ink = "#20240c"
    sky8 = "31"
    sky16 = ("#78b0e8", "#88b8e8", "#98c0e8", "#a8d0e8", "#c0d8e8", "#d0e0e0", "#e8f0d8")
    sky = ("#8abcec", "#bcdcee", "#ecf2dc")
    cloud = ("#ffffff", "#dceaf6")
    clouds = [(108, -55), (-112, -50), (-170, -60), (150, -46), (206, -58), (-215, -44), (262, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("08", "0F")
    deep16 = ("#686038", "#484028", "#302820")
    deep = ("#6a623c", "#2a241a")
    farw = 96
    tagw = 0.8
    namew = 0.86
    cuts = (33, 52, 71)
    seam = 71
    peak = -61
    mark = (51, -60)
    span = (0, 127)
    whole = 129
    items = [(2, "boundary", 1), (10, "shrub", 1), (25, "boundary", 1)]
    more = [(4, "boundary", 1), (30, "shrub", 1), (52, "boundary", 1)]
    more_w = 72

    def hero_old(self, era, c, v):
        """nothing behind the meadow: everything stands on it, see items_old"""

    def items_old(self, era, c, v):
        """wall, small things, pole, plots, stencil, theodolite and the chain on the path"""
        c.tile(self.sp("wall", era), 1)
        for x, s, _ in self.spots(v):
            c.put(self.sp(s, era), x, FOOT)
        c.put(self.sp("plots", era), 84, 1)
        for x in POLES:
            c.put(self.sp("pole", era), x, FOOT)
        c.put(self.sp("easel", era), 66, FOOT)
        c.put(self.sp("theodolite", era), 0, 1)
        c.put(self.sp("chain", era), 6, 9)

    def hero_new(self, v):
        """nothing behind the meadow in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """meadow with a trodden path"""
        return path(x0, w)

    def front_new(self, v):
        """wall, small things, pole, plots, stencil, theodolite and chain"""
        s = wall(v)
        for x, t, _ in self.spots(v):
            if v.left - 24 < x < v.right:
                s += f'<use href="#{t}" x="{x}" y="{FOOT}"/>'
        s += plots() + "".join(f'<use href="#pole" x="{x}" y="-4"/>' for x in POLES) + easel()
        return s + theodolite() + chain()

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


def path(x0, w):
    """grass, a sandy path with pebbles, grass again"""
    s = rect(x0, 0, w, 12, "url(#gs)") + rect(x0, 2, w, 7, "url(#pa)")
    start = int(x0 // 24) * 24 - 24
    for n in range(int((x0 + w - start) // 24) + 2):
        for dx, y in ((3, 4), (11, 6.5), (19, 3.5), (15, 7.8), (7, 7.4)):
            s += f'<ellipse cx="{start + 24 * n + dx}" cy="{y}" rx="1.100" ry=".6" fill="#c09c64"/>'
    return s + rect(x0, 11, w, 1, "#3c7c3c")


def wall(v):
    """low wall of fitted stones with a flat coping"""
    a, w = v.left - 2, v.right - v.left + 4
    s = rect(a, -5, w, 6, "url(#st)") + rect(a, -5, w, 1, "#e0dcd4") + rect(a, -4, w, 0.6, "#6c6460")
    joints = "".join(f"M{x + 3} -3.400v3M{x + 7} -.6v1.600" for x in range(int(a // 8) * 8, int(a + w), 8))
    s += f'<path stroke="#6c6460" stroke-width=".7" d="M{a:g} -.7h{w:g}{joints}"/>'
    return s + rect(a, 0.8, w, 0.7, K)


def gate_path(x):
    """outline of the one gate shape: two posts, three bars and a brace"""
    s = f"M{x} -24h2v19h-2zM{x + 9} -24h2v19h-2z"
    s += "".join(f"M{x + 2} {y}h7v2h-7z" for y in (-21, -15, -9))
    return s + f"M{x + 2} -10L{x + 9} -20.500v2.600L{x + 2} -8z"


def plots():
    """three equal garden gates of one template, the same clipped hedge bush between them"""
    s = ""
    for x in (83, 96, 109, 123):
        s += f'<path fill="url(#hd)"{LINE} d="M{x - 1} -5V-15q0-2.500 2.500-2.500T{x + 4} -15V-5z"/>'
        s += f'<circle cx="{x + 2}" cy="-13" r=".9" fill="#e85840"/><circle cx="{x + 1}" cy="-8.500" r=".9" fill="#e85840"/>'
    for x in GATES:
        s += f'<path fill="url(#wd)"{LINE} d="{gate_path(x)}"/>'
    return s


def easel():
    """stencil plate on an easel with the gate shape cut out"""
    s = box(69, -15, 2, 11, "#8c5830", 0.3) + box(80, -15, 2, 11, "#8c5830", 0.3) + box(74, -40, 3, 5, "#8c5830", 0.3)
    s += box(67, -37, 17, 25, "url(#pl)", 1.2) + rect(68, -36.2, 15, 0.8, "#fff0c0")
    s += f'<g transform="translate(70 -9) translate(0 -5)"><path fill="#382838" fill-rule="evenodd" d="{gate_path(0)}"/></g>'
    return s + box(66, -13, 19, 2, "url(#wd)", 0.5)


def leg(top, foot, fill):
    """one wooden tripod leg with a brass shoe"""
    s = f'<path fill="{fill}"{LINE} d="M{top} -34h3L{foot + 3} -5h-3z"/>'
    return s + box(foot, -8, 3, 3.4, "url(#br)", 0.4)


def theodolite():
    """tripod, base circle, standards, upright circle, telescope with hood and eyepiece, spirit level"""
    s = leg(49, 49, "#784028") + leg(45, 36, "url(#wd)") + leg(53, 62, "url(#wd)")
    s += box(43, -36, 15, 4, "url(#wd)", 0.8) + box(40, -40, 21, 4, "url(#br)", 0.8)
    s += f'<path stroke="{K}" stroke-width=".7" d="{"".join(f"M{x + 0.5} -38.500v2.500" for x in range(43, 60, 3))}"/>'
    s += dot(50.5, -48.5, 9.2, "url(#br)") + dot(50.5, -48.5, 6, "#f8e8a8")
    s += f'<path stroke="{K}" stroke-width=".6" d="M50.500-54.500v2M56-52.500l-1.500 1.200M45-52.500l1.500 1.200"/>'
    s += box(43, -49, 4, 9, "url(#br)", 0.6) + box(54, -49, 4, 9, "url(#br)", 0.6)
    s += box(32, -53, 40, 8, "url(#br)", 1.5) + rect(33, -52, 38, 1, "#fff4c0")
    s += box(38, -54, 3, 10, "#b88830", 0.5) + box(62, -54, 3, 10, "#b88830", 0.5)
    s += box(71, -55, 7, 12, "url(#ir)", 1.2) + '<ellipse cx="76.800" cy="-49" rx="1" ry="4.200" fill="#88c8f0"/>'
    s += box(27, -52, 5, 6, "url(#ir)", 0.8) + box(25, -51, 2, 4, "#382838", 0.4)
    s += dot(50.5, -48.5, 2.4, "url(#ir)") + '<circle cx="49.800" cy="-49.200" r=".7" fill="#e8e8f0"/>'
    return (
        s + box(42, -44, 17, 3, "#b0e070", 1.5) + '<ellipse cx="50.500" cy="-42.500" rx="1.800" ry=".8" fill="#fff"/>'
    )


def chain():
    """measuring chain of brass links with two handles"""
    s = ""
    for n, x in enumerate(range(10, 66, 4)):
        y = 3 + [0.3, 1, 1.4, 1.2, 0.6, -0.2, -0.9, -1.4, -1.3, -0.8, 0, 0.8, 1.3, 1.3][n]
        ry = 1.3 if n % 2 == 0 else 0.6
        s += f'<ellipse cx="{x + 2}" cy="{y:.1f}" rx="2.600" ry="{ry}" fill="none" stroke="#80581c" stroke-width="1.500"/>'
        s += f'<ellipse cx="{x + 2}" cy="{y:.1f}" rx="2.600" ry="{ry}" fill="none" stroke="#f0c458" stroke-width=".7"/>'
    return s + box(6, 1, 4, 4, "url(#br)", 1.5) + box(66, 3, 4, 4, "url(#br)", 1.5)


def fields():
    """pale patchwork of fields with hedges, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-18Q24-23 48-17T96-18V1z"/>'
    s += '<path fill="#e4e4b4" d="M16-17q12-2 24 1v5q-12-3-24-1zM64-16q12-3 24-1v5q-12-2-24 1z"/>'
    hedges = "M0-9Q24-13 48-9T96-9M16-13l3 9M40-12l3 8M64-13l3 9M88-13l3 8"
    return s + f'<path fill="none" stroke="#98bc94" stroke-width="1.200" stroke-dasharray="3 .8" d="{hedges}"/></g>'


def stone():
    """one boundary stone with a red band"""
    s = f'<g id="boundary"><path fill="url(#st)"{LINE} d="M1 0V-9q2.500-3 5 0V0z"/>'
    return s + rect(1.4, -6, 4.2, 2, "#d84830") + "</g>"


def round_shrub():
    """small round shrub"""
    s = f'<g id="shrub"><path fill="url(#hd)"{LINE} d="M1 0q-2-5 3-5.500Q6-11 9.500-6q4.500 0 2.500 6z"/>'
    return s + '<path stroke="#98d060" stroke-width="1" stroke-linecap="round" d="M3-4h1M6-7h1M9-4h1M6-3h1"/></g>'


def survey_pole():
    """red and white survey pole"""
    s = '<g id="pole">' + box(1, -29, 2, 28, "#f8f8f0", 0.3)
    s += "".join(rect(1, y, 2, 5, "#d84830") for y in range(-29, -4, 10))
    return s + f'<path fill="{K}" d="M.8-1h2.400L2 1z"/></g>'


DEFS = (
    grad("wd", (0, "#d89058"), (1, "#8c5030"))
    + grad("br", (0, "#ffe89a"), (0.5, "#e8b440"), (1, "#a07020"))
    + grad("ir", (0, "#8c8a9c"), (1, "#404050"))
    + grad("st", (0, "#ccc4bc"), (1, "#8c847c"))
    + grad("pl", (0, "#e8c484"), (1, "#b88850"))
    + grad("hd", (0, "#58a048"), (1, "#286030"))
    + grad("gs", (0, "#8cc458"), (1, "#4c9040"))
    + grad("pa", (0, "#e8d4a0"), (1, "#d0b478"))
    + grad("fh", (0, "#bcd8a8"), (1, "#d4e4bc"))
    + fields()
    + stone()
    + round_shrub()
    + survey_pole()
)


def sign():
    """right half of the sign in 32 units: theodolite on its tripod"""
    d, b = sign_sky("#a0c8f0", "#e8f4e0")
    d += fade("hw", "#d89058", "#8c5030") + fade("hb", "#ffe89a", "#b88028") + fade("hi", "#8c8a9c", "#404050")
    line = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'

    def block(x, y, w, h, fill):
        """one outlined block of the sign"""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx=".6" fill="{fill}"{line}/>'

    b += sign_cloud(21, 2.5) + rect(14, 28, 31, 17, "#6c9c44") + rect(14, 28, 31, 1.1, "#a8d870")
    b += f'<path fill="url(#hw)"{line} d="M15 19h2v11h-2zM18 19h2.500l5 11h-2.500z"/>'
    b += block(19, 10, 4, 8, "url(#hb)") + block(7, 16, 18, 4, "url(#hb)")
    b += block(5, 6, 19, 6, "url(#hb)") + rect(16, 7, 7, 1, "#fff4c0") + block(21, 5, 5, 9, "url(#hi)")
    return d, b


LOOK = Horistes()
