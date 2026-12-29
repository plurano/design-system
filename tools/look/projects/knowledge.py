"""knowledge: signed knowledge registry with search and evidence. Hero = Greek stone record hall with scroll honeycomb."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#201818"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)

SCROLL_ROWS = (
    (-36, (42, 48, 54, 60, 66)),
    (-30, (45, 51, 57, 63)),
    (-24, (42, 48, 54, 66)),
    (-18, (45, 51, 57, 63)),
    (-12, (42, 48, 54, 60, 66)),
)


class Knowledge(Project):
    """clear late morning before the arkheion: four columns, honeycomb full of scrolls, bronze seal press beside it"""

    name, tag, org = "knowledge", "signed knowledge registry", "tekmora"
    lines = ("Archeion",)
    says = "Signed knowledge registry with search and evidence for AI agents."
    accent = "#b85030"
    ink = "#1c1810"
    sky8 = "31"
    sky16 = ("#78b8e8", "#88c0e8", "#98d0e8", "#b0d8e8", "#c8e0e0", "#e0e8d0", "#f0e8c8")
    sky = ("#80bce8", "#b8dce8", "#f4ecd0")
    cloud = ("#ffffff", "#e0ecf2")
    clouds = [(116, -54), (-112, -50), (-170, -60), (156, -46), (210, -58), (-216, -44), (264, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#706050", "#504038", "#302828")
    deep = ("#6e5e4e", "#28201e")
    farw = 96
    tagw = 0.74
    namew = 0.88
    cuts = (25, 49, 70)
    seam = 70
    peak = -58
    mark = (54, -56)
    span = (0, 125)
    items = [(0, "tablets", 2)]
    more = [(6, "jar", 1), (32, "tablets", 1), (57, "lamp", 1)]
    more_w = 80

    def hero_old(self, era, c, v):
        """nothing behind the stone slabs: hall and seal table stand on them, see items_old"""

    def items_old(self, era, c, v):
        """archive jars, lamps and tablets, then the record hall and seal press table"""
        super().items_old(era, c, v)
        c.put(self.sp("hall", era), 0, 1)
        c.put(self.sp("table", era), 93, 1)

    def hero_new(self, v):
        """nothing behind the stone slabs in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """fitted light limestone paving slabs"""
        return stone_slabs(x0, w)

    def front_new(self, v):
        """small archive things, then record hall with scroll honeycomb, then stone seal table"""
        return self.uses(v) + hall_honeycomb() + hall_columns() + hall_gable() + seal_table()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def stone_slabs(x0, w):
    """three courses of fitted light limestone paving slabs"""
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    s = rect(x0, 0, w, 12, "url(#sl)") + rect(x0, 0, w, 1, "#faf2e4")
    joints = ""
    for y, offsets in ((3.5, (7, 19)), (7.5, (2, 14)), (11.3, (9, 21))):
        s += rect(x0, y, w, 0.7, "#8c8072")
        if y < 10:
            s += rect(x0, y + 0.7, w, 0.7, "#f6eee0")
        for idx in range(count):
            base = start + 24 * idx
            joints += f"M{base + offsets[0]} {y - 3.2:.1f}v3.200M{base + offsets[1]} {y - 3.2:.1f}v3.200"
    return s + f'<path stroke="#8c8072" stroke-width=".8" d="{joints}"/>'


def hall_honeycomb():
    """recessed hall chamber with round honeycomb scroll cubbies and one scroll half pulled out"""
    s = box(24, -41, 60, 35, "#3e2e28", 0.5)
    for side_x in (28.5, 76.5):
        s += "".join(f'<use href="#ke" x="{side_x + 1.5}" y="{y + 2}"/>' for y in (-35, -27, -19, -12))
    s += "".join(f'<use href="#kh" x="{cx + 0.5}" y="{cy + 0.5}"/>' for cy, cols in SCROLL_ROWS for cx in cols)
    s += f'<circle cx="60.500" cy="-23.500" r="2.600" fill="#5c3824" stroke="{K}" stroke-width=".6"/>'
    s += box(58, -25, 9.5, 4, "url(#sc)", 1.4) + f'<ellipse cx="67" cy="-23" rx="1.600" ry="2" fill="#d8c098"{LINE}/>'
    return s + '<path stroke="#c85838" stroke-width="1.100" stroke-linecap="round" d="M66.200-21v2.200"/>'


def hall_columns():
    """stepped limestone base and four fluted columns framing the wide open front"""
    s = box(18, -3, 72, 3.4, "url(#lm)", 0.6) + box(20, -6, 68, 3.2, "url(#lm)", 0.6)
    for x in (22, 33, 70, 81):
        s += box(x, -39, 5, 33, "url(#cl3)", 0.5)
        s += f'<path stroke="#9c9282" stroke-width=".7" d="M{x + 1.8} -37.500v30M{x + 3.4} -37.500v30"/>'
        s += box(x - 1, -41, 7, 2.2, "url(#lm)", 0.5) + box(x - 1, -8, 7, 2.2, "url(#lm)", 0.5)
    return s


def hall_gable():
    """architrave with bronze-green triglyphs and low Greek gable roof trimmed with terracotta"""
    s = box(19, -45, 70, 4, "url(#lm)", 0.5)
    for x in range(23, 86, 10):
        s += rect(x, -44, 2.2, 2.2, "#307860")
    s += f'<path fill="url(#tc)"{LINE} d="M18-45L54-55.200 90-45z"/>'
    s += f'<path fill="url(#lm)"{LINE} d="M24-45.600L54-53.400 84-45.600z"/>'
    s += f'<circle cx="54" cy="-49" r="2.300" fill="url(#bz)"{LINE}/>'
    return s + box(52, -56.4, 4, 2, "url(#tc)", 0.6)


def seal_table():
    """carved stone table with one unrolled scroll under a bronze seal press"""
    s = ""
    for x in (97, 118):
        s += box(x, -14, 4, 14.2, "url(#cl3)", 0.4) + box(x - 1, -2, 6, 2.2, "url(#lm)", 0.4)
    s += box(94, -18, 31, 4, "url(#lm)", 0.6) + rect(95, -17.3, 29, 0.8, "#fff8ec")
    s += box(97, -20, 24, 2.2, "url(#sc)", 0.4)
    for rx in (95, 120):
        s += box(rx, -22.2, 3.2, 4.4, "url(#sc)", 1.4) + rect(rx + 1, -23.2, 1.2, 1.2, "#8c5430")
    s += f'<ellipse cx="111.500" cy="-19" rx="2.800" ry="1.100" fill="#c85034"{LINE}/>'
    s += box(105, -31, 3, 13, "url(#bz)", 0.5) + box(115, -31, 3, 13, "url(#bz)", 0.5)
    s += box(105, -33.2, 13, 3, "url(#bz)", 0.6) + box(110, -38, 3, 16, "url(#gd)", 0.5)
    s += box(104, -38, 15, 2, "url(#gd)", 0.8)
    s += f'<circle cx="104" cy="-37" r="1.500" fill="url(#gd)"{LINE}/><circle cx="119" cy="-37" r="1.500" fill="url(#gd)"{LINE}/>'
    return s + box(108, -23, 7, 3, "url(#bz)", 0.6)


def hill_wall_far():
    """pale hill with cypresses and a town wall, 96 wide and seamless"""
    s = '<g id="far"><g transform="translate(0 1)"><path fill="url(#fh)" d="M0 1V-2Q18-11 34-10T64-3Q80-1 96-2V1z"/>'
    merlons = "".join(f"M{mx} -13v-2h2.200v2z" for mx in range(17, 50, 4))
    s += f'<path fill="#e4dcc6" d="M16-7v-6h34v6z{merlons}"/>'
    trees = "".join(
        f'<path fill="#8cb48c" d="M{tx + 1.5} {by - th}Q{tx + 3.4} {by - th * 0.5:.1f} {tx + 2.8} {by}H{tx + 0.2}Q{tx - 0.4} {by - th * 0.5:.1f} {tx + 1.5} {by - th}z"/>'
        for tx, by, th in ((8, -4, 11), (56, -6, 12), (64, -4, 10), (86, -2, 11))
    )
    return s + trees + "</g></g>"


def scroll_jar():
    """terracotta clay jar holding three rolled scrolls"""
    s = '<g id="jar">' + box(3, -11, 2.2, 3.2, "url(#sc)", 0.8) + box(5, -11.2, 2.2, 3.4, "#e0c8a0", 0.8)
    s += box(7, -10.2, 2.2, 2.8, "url(#sc)", 0.8)
    s += f'<path fill="url(#tc)"{LINE} d="M3-8.200h5q2.400 2.800 1.400 6.200L8 0H3L1.600-2Q.6-5.400 3-8.200z"/>'
    return (
        s
        + '<path fill="none" stroke="#f2a480" stroke-width=".8" stroke-linecap="round" d="M3.200-6.800q-.8 2 0 4"/></g>'
    )


def oil_lamp():
    """bronze oil lamp with ring handle and warm flame"""
    s = f'<g id="lamp"><path fill="#ffe484"{LINE} d="M8.800-8.600Q10.400-6.800 9.600-5H8Q7.200-6.800 8.800-8.600z"/>'
    s += f'<path fill="none" stroke="{K}" stroke-width="1.800" d="M2.500-4.500q-1.800 0-1.600 1.600t1.800 1.200"/>'
    s += f'<path fill="url(#bz)"{LINE} d="M3-5h4.500L10-3.800 8.200-2 7 0H3.500L2-2.500z"/>'
    return s + rect(3.4, -4.6, 3.5, 0.7, "#7ad0b0") + "</g>"


def wax_tablets():
    """stack of three wooden-framed wax tablets with a bronze stylus"""
    s = '<g id="tablets">'
    for y, shift in ((-2.4, 1), (-4.8, 2), (-7.2, 1)):
        s += box(shift, y, 10, 2.4, "url(#wd)", 0.4) + rect(shift + 1.8, y + 0.4, 6.4, 0.8, "#3e2e28")
    return s + box(3, -8.4, 7.2, 1.3, "url(#gd)", 0.6) + "</g>"


DEFS = (
    grad("lm", (0, "#f2eadc"), (1, "#c4baa8"))
    + grad("cl3", (0, "#f6efe2"), (0.55, "#dcd2c0"), (1, "#a69c8c"), x2=1, y2=0)
    + grad("sl", (0, "#dfd6c4"), (1, "#b4aa98"))
    + grad("tc", (0, "#e67c58"), (1, "#a64028"))
    + grad("bz", (0, "#5cb090"), (0.55, "#307a60"), (1, "#184c3c"))
    + grad("gd", (0, "#ffe898"), (0.5, "#e0ac40"), (1, "#9c6e20"))
    + grad("sc", (0, "#fff8e4"), (1, "#dcc49c"))
    + grad("wd", (0, "#c8824c"), (1, "#844c28"))
    + grad("fh", (0, "#bed4ae"), (1, "#dce4c8"))
    + f'<g id="kh"><circle r="2.600" fill="#9c6038" stroke="{K}" stroke-width=".6"/><circle r="1.700" fill="#fbf2d4"/><circle r=".55" fill="#7c5030"/></g>'
    + '<g id="ke"><circle r="2.200" fill="#885230"/><circle r="1.400" fill="#f8f0d0"/></g>'
    + hill_wall_far()
    + scroll_jar()
    + oil_lamp()
    + wax_tablets()
)


def sign():
    """right half of the sign in 32 units: Greek stone record hall with columns and honeycomb scrolls"""
    d, b = sign_sky("#8ac4ec", "#eef2dc")
    d += fade("kl", "#f4ece0", "#bcb2a0") + fade("kt", "#e67c58", "#a64028") + fade("ks", "#fff8e4", "#dcc49c")
    b += sign_cloud(23, 2.5) + rect(14, 25, 31, 20, "#9c9282") + rect(14, 25, 31, 1.1, "#f2eadc")
    b += f'<path fill="url(#kt)"{LINE} d="M5 10L16 4l11 6z"/>'
    b += f'<path fill="url(#kl)"{LINE} d="M8 9.600L16 5.400l8 4.200z"/>'
    b += box(5, 10, 22, 2.2, "url(#kl)", 0.4) + box(11, 12, 10, 11, "#3e2e28", 0.3)
    for cx, cy in ((18, 15), (16, 18), (18, 21)):
        b += f'<circle cx="{cx}" cy="{cy}" r="1.200" fill="url(#ks)"/>'
    b += box(20, 12, 2.2, 11, "url(#kl)", 0.3) + box(25, 12, 2.2, 11, "url(#kl)", 0.3)
    return d, b + box(5, 23, 22, 2.2, "url(#kl)", 0.4)


LOOK = Knowledge()
