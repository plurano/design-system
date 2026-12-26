"""torcul: a video is made smaller and checked. Hero = wooden screw press, film strip in and out, balance scale."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#281820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'


class Torcul(Project):
    """a courtyard on a late summer afternoon: the press squeezes a film strip onto a small new reel"""

    name, tag, org = "torcul", "smaller video, checked", "vidiko"
    says = "Encodes a video smaller, checks the picture, keeps the original when that is better."
    accent = "#8a2f52"
    ink = "#2a1420"
    sky8 = "31"
    sky16 = ("#90b8e8", "#a0c0e8", "#b0c8e8", "#c8d0e0", "#e0d0d0", "#f0d0b8", "#f8d0a0")
    sky = ("#9cbcea", "#d6d4e0", "#fcd6a8")
    cloud = ("#fff8ee", "#f4dccc")
    clouds = [(118, -55), (-112, -50), (-170, -60), (150, -48), (206, -60), (-215, -46), (262, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#685058", "#483840", "#302830")
    deep = ("#6a5058", "#2a2028")
    farw = 96
    tagw = 0.8
    namew = 0.9
    cuts = (24, 43, 62)
    seam = 62
    peak = -60
    mark = (59, -58)
    span = (0, 127)
    whole = 129
    more = [(2, "cans", 1), (40, "barrel", 1)]
    more_w = 72

    def hero_old(self, era, c, v):
        """nothing behind the courtyard stones: the press stands on them, see items_old"""

    def items_old(self, era, c, v):
        """cans and barrels, then the press with reels and scale"""
        super().items_old(era, c, v)
        c.put(self.sp("press", era), 0, 1)

    def hero_new(self, v):
        """nothing behind the courtyard in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """courtyard cobbles in three courses"""
        return cobbles(x0, w)

    def front_new(self, v):
        """cans and barrels, then the press with its film, reel and scale"""
        return self.uses(v) + press_frame() + press_screw() + film() + tight_reel() + balance()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def cobbles(x0, w):
    """mortar band with rounded stones, each course shifted"""
    a = int(x0 // 24) * 24 - 24
    count = int((x0 + w - a) // 8) + 2
    s = rect(x0, 0, w, 12, "#7a6668")
    for y, shift in ((0, 0), (4, 5), (8, 2)):
        for idx in range(count):
            x = a + shift + 8 * idx
            s += f'<rect x="{x + 0.3}" y="{y + 0.2}" width="6" height="3.2" rx="1.4" fill="url(#cb)"/>'
    return s + rect(x0, 0, w, 0.7, "#5c4850")


def box(x, y, w, h, fill, rx=0.6):
    """one outlined block"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{LINE}/>'


def press_frame():
    """feet, bed, posts, crossbeam with iron bands"""
    s = box(32, -5, 10, 6, "url(#wk)") + box(78, -5, 10, 6, "url(#wk)") + box(43, -4, 34, 2, "url(#wk)")
    s += box(30, -10, 60, 4, "url(#wd)")
    for x in (33, 77):
        s += box(x, -46, 9, 36, "url(#wp)")
        s += f'<path stroke="#6c3a24" stroke-width=".7" stroke-linecap="round" d="M{x + 3} -37v5M{x + 6} -30v4M{x + 3} -20v4M{x + 6} -14v2"/>'
        s += rect(x + 0.9, -45, 1, 34, "#f0b478", ' opacity=".7"')
    s += box(28, -48, 63, 9, "url(#wd)") + rect(28.8, -47.2, 61, 0.9, "#f4bc80")
    s += (
        '<path stroke="#6c3a24" stroke-width=".8" stroke-linecap="round" d="M43 -43.500h5M52 -42h6M63 -44h5M71 -42h4"/>'
    )
    for x in (35, 79):
        s += box(x, -48, 5, 9, "url(#ir)", 0.3)
        s += f'<circle cx="{x + 2.5}" cy="-45.500" r=".8" fill="#e8e0e0"/><circle cx="{x + 2.5}" cy="-41.500" r=".8" fill="#e8e0e0"/>'
    return s


def thread(y0, y1):
    """one piece of the thick screw: a dark core with slanting wooden turns around it"""
    s = box(56, y0, 6, y1 - y0, "#6c3018", 0.3)
    y = y0 + 0.4
    while y + 3 <= y1 + 0.5:
        s += f'<path fill="url(#sc)"{LINE} d="M52 {y + 1.6:.1f}L66 {y:.1f}V{y + 2:.1f}L52 {y + 3.6:.1f}z"/>'
        y += 4
    return s


def press_screw():
    """screw above and below the beam, turning bar with knobs, iron head, pressing plate"""
    s = thread(-54, -48) + thread(-39, -27)
    s += box(25, -57, 68, 3, "url(#wd)", 1) + rect(26, -56.4, 66, 0.7, "#f4bc80")
    s += box(22, -58, 3, 5, "url(#br)", 1.2) + box(93, -58, 3, 5, "url(#br)", 1.2)
    s += box(51, -59, 16, 6, "url(#ir)", 1.4) + '<circle cx="59" cy="-56" r="1.300" fill="#d0c8d0"/>'
    s += box(43, -27, 32, 5, "url(#br2)") + box(55, -28, 8, 2, "url(#ir)", 0.3)
    return s + rect(44, -26.3, 30, 0.8, "#fbe0a8")


def holes(x0, x1, y):
    """one row of sprocket holes"""
    return "".join(rect(x, y, 1, 1, "#f8f0d8") for x in range(x0, x1, 3))


def film():
    """the wide strip that runs into the press and the narrow one that leaves it"""
    s = box(12, -22, 65, 12, "#382838", 0.4) + holes(13, 76, -21) + holes(13, 76, -12)
    for idx, x in enumerate(range(13, 66, 8)):
        sky, land = (("#68b0d8", "#589850"), ("#f0b848", "#902850"), ("#c04870", "#902850"))[idx % 3]
        s += rect(x, -19, 6, 6, sky)
        s += f'<path fill="{land}" d="M{x} -13v-2.500q1.500-1.500 3-.5t3 .5v2.500z"/>'
        s += f'<circle cx="{x + 1.8}" cy="-17.500" r=".9" fill="#fdf4dc"/>'
    s += box(33, -46, 9, 23, "url(#wp)") + rect(34, -45, 1, 21, "#f0b478", ' opacity=".7"')
    s += box(84, -19, 17, 8, "#382838", 0.3) + holes(85, 94, -18) + holes(85, 94, -13)
    for x, (sky, land) in ((85, (("#68b0d8", "#589850"))), (90, ("#c04870", "#902850"))):
        s += rect(x, -16.5, 3.5, 3, sky) + rect(x, -14.5, 3.5, 1, land)
    return s


def tight_reel():
    """the small new reel on its stand"""
    s = box(100, -10, 3, 10, "url(#wk)", 0.3) + box(96, -2, 11, 3, "url(#wk)")
    s += f'<circle cx="101.500" cy="-14.500" r="7.600" fill="#382838"{LINE}/>'
    s += '<circle cx="101.500" cy="-14.500" r="5.600" fill="none" stroke="#6a5468" stroke-width="1"/>'
    s += '<circle cx="101.500" cy="-14.500" r="3.800" fill="none" stroke="#584458" stroke-width=".7"/>'
    s += f'<circle cx="101.500" cy="-14.500" r="2.600" fill="url(#br)"{LINE}/><circle cx="101.500" cy="-14.500" r=".9" fill="#a87828"/>'
    return (
        s
        + '<path fill="none" stroke="#fff" stroke-width=".8" stroke-linecap="round" opacity=".7" d="M95.800-16.500q1-3.500 4.300-4.500"/>'
    )


def balance():
    """balance scale with the old loose reel low and the new tight one high"""
    s = box(117, -40, 2.4, 38, "url(#br)", 0.3) + box(113, -3, 10, 4, "url(#br)")
    s += f'<path stroke="{K}" stroke-width=".9" fill="none" d="M112 -36.500L109.500 -22M112 -36.500L114.500 -22M123.500 -40L121 -30M123.500 -40L126 -30"/>'
    s += f'<path fill="url(#br)"{LINE} d="M110 -38.500L125.600 -42.400 126 -40.600 110.400 -36.200z"/>'
    s += box(116, -44, 4.5, 4.5, "url(#br)", 2)
    s += box(109, -22, 7, 2, "url(#br)", 0.8) + box(120, -30, 7, 2, "url(#br)", 0.8)
    s += f'<circle cx="112.500" cy="-25.500" r="3.600" fill="#c8c0c8"{LINE}/><circle cx="112.500" cy="-25.500" r="1" fill="url(#br)"/>'
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        s += f'<circle cx="{112.5 + dx}" cy="{-25.5 + dy}" r=".75" fill="#382838"/>'
    s += f'<circle cx="123.500" cy="-32.700" r="2.800" fill="#382838"{LINE}/>'
    return s + '<circle cx="123.500" cy="-32.700" r="1" fill="#f8d068"/>'


def vine_hills():
    """pale hills with rows of vines, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-10Q12-15 24-15T48-9 72-5 96-10V1z"/>'
    s += '<path fill="none" stroke="#e8e0b0" stroke-width=".9" d="M0-10Q12-15 24-15T48-9 72-5 96-10"/>'
    rows = ""
    for x, top in (
        (4, -9),
        (13, -12),
        (22, -12),
        (31, -11),
        (40, -8),
        (49, -6),
        (58, -4),
        (67, -3),
        (76, -4),
        (85, -5),
    ):
        y = top
        while y < 0:
            rows += f"M{x + (y - top) * 0.4:.1f} {y}h.1"
            y += 2.6
    return (
        s
        + f'<path fill="none" stroke="#92ac74" stroke-width="1.700" stroke-linecap="round" opacity=".8" d="{rows}"/></g>'
    )


def can_stack():
    """three round film cans"""
    s = '<g id="cans">'
    for x, y, c in ((0, -3, "#f0b848"), (2, -7, "#c04870"), (0, -11, "#f0b848")):
        s += box(x + 1, y, 13.5, 3.4, "url(#tin)", 1.7) + rect(x + 5, y + 1.2, 5, 1, c)
    return s + "</g>"


def wine_barrel():
    """small barrel with two iron hoops and a bung"""
    s = f'<g id="barrel"><path fill="url(#wp)"{LINE} d="M4-14.500h6q6.500 7.500 0 15H4q-6.500-7.500 0-15z"/>'
    s += '<path stroke="#6c3a24" stroke-width=".6" fill="none" d="M5.500-14q-1.600 7 0 14M9-14q1.600 7 0 14"/>'
    s += '<path stroke="#484058" stroke-width="1.700" fill="none" d="M2.200-10.500h9.600M2.200-3h9.600"/>'
    return s + '<circle cx="7" cy="-7" r="1.100" fill="#4c2414"/></g>'


DEFS = (
    grad("wd", (0, "#d8905c"), (1, "#94522e"))
    + grad("wp", (0, "#c87c4a"), (0.5, "#a86038"), (1, "#784028"), x2=1, y2=0)
    + grad("wk", (0, "#94522e"), (1, "#5c2c1c"))
    + grad("sc", (0, "#f0c080"), (0.5, "#c88850"), (1, "#80421c"), x2=1, y2=0)
    + grad("ir", (0, "#8c8a9c"), (1, "#48485a"))
    + grad("br", (0, "#ffe89a"), (0.55, "#e0ac40"), (1, "#a87020"))
    + grad("br2", (0, "#e8b068"), (1, "#a86830"))
    + grad("tin", (0, "#e0d8e0"), (1, "#88808c"))
    + grad("cb", (0, "#c8b4ac"), (1, "#948084"))
    + grad("fh", (0, "#bcca94"), (1, "#dcd6a8"))
    + vine_hills()
    + can_stack()
    + wine_barrel()
)


def sign():
    """right half of the sign in 32 units: the screw press"""
    d, b = sign_sky("#b8c8f0", "#fcd8b0")
    d += (
        fade("sw", "#d8905c", "#884828")
        + fade("ss", "#f8cc90", "#a86030")
        + fade("si", "#8c8a9c", "#48485a")
        + fade("sq", "#ffe89a", "#b07820")
    )
    line = f' stroke="{K}" stroke-width=".9"'

    def block(x, y, w, h, fill):
        """one outlined block of the sign"""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx=".3" fill="{fill}"{line}/>'

    b += sign_cloud(24, 8.5) + rect(14, 25, 31, 20, "#8a7074") + rect(14, 25, 31, 1.1, "#c8b4ac")
    b += block(22, 11, 3, 12, "url(#sw)") + rect(16, 5, 3, 12, "#6c3018")
    for y in (7, 10, 13.5):
        b += f'<path fill="url(#ss)"{line} d="M13 {y + 1}l6-1v2l-6 1z"/>'
    b += block(6, 10, 20, 3, "url(#sw)") + block(7, 5, 18, 2, "url(#sw)") + block(24, 4, 2, 4, "url(#sq)")
    b += block(12, 3, 8, 4, "url(#si)") + block(11, 17, 10, 2, "url(#si)") + rect(11, 20, 10, 2, "#382838")
    b += rect(18, 20.5, 1, 1, "#f8f0d8") + block(7, 22, 18, 3, "url(#sw)")
    return d, b


LOOK = Torcul()
