"""What all projects share: sky, clouds, far hills, ground band, the deep below it, order of the layers.
A project gives its parts; x and y are always sprite pixels, y = 0 is the top of the ground."""

from eras import DMG, NES, load, snes
from stage import grad, rect

CLOUD = "M2 0q-3-.6-1-2.200Q3-4 5-4.300 6-6.400 8.500-6.400q2 0 2.800.9Q13-8.900 16.500-8.900q3.600 0 4.700 3.200Q24-6.800 25.600-4.600q3.400-.5 4.300 1.700Q31.500-1 29 0z"
FAR_START = 20  # column where one copy of the far background begins


def ugrad(i, y0, y1, *stops):
    """a gradient from height y0 to y1 in world units"""
    return grad(i, *stops, x1=0, y1=y0, x2=0, y2=y1, units=True)


class Project:
    """what a picture shows; a project overrides the parts that are its own"""

    name = tag = org = says = ""
    lines = ()  # a long name on two lines, for example ("one half", "other half"); empty = the name on one line
    repo = ""  # owner/name on GitHub where the usual rule does not fit, see share.py
    replaced = ""  # what the project uses now in place of the share picture drawn here
    accent = "#0b1f2e"
    ink = "#0b1f2e"
    sky8 = "31"
    sky16 = ("#70b8e8", "#80c0e8", "#90d0e8", "#a8d8e8", "#c0e0e0", "#e0e8d0", "#f8e0b8")
    sky = ("#8ccbe6", "#cfe7ec", "#fdebd0")
    cloud = ("#ffffff", "#dbeaf5")
    clouds = [
        (25, -51),
        (92, -47),
        (-40, -72),
        (-120, -52),
        (-170, -60),
        (150, -56),
        (210, -50),
        (-215, -46),
        (262, -58),
    ]
    high = [
        (60, -96),
        (-40, -104),
        (20, -128),
        (130, -118),
        (-120, -100),
        (-190, -120),
        (210, -92),
        (84, -160),
        (-20, -170),
        (30, -200),
    ]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#503038", "#402830", "#302028")
    deep = ("#4a2f3b", "#1f1620")
    farw = 72
    seam = 66
    cuts = (24, 45, 66)  # columns where the 8 bit, 16 bit and full part begin
    tagw = 0.9
    peak = -57
    dx = 0  # hero moved to the right, in sprite pixels
    namew = 1  # share of the name box the hero leaves free
    haze_front = False
    wall = False  # the far background is one even wall that stands behind the text on purpose
    items = more = ()
    more_w = 78
    span = (0, 122)  # hero from, to
    whole = 0  # columns right of the hero's start that every shape must show; 0 = up to two behind the hero
    mark = (66, -54)  # centre column and top row of the sign

    def sp(self, name, era):
        """a sprite of this project in one era"""
        return load(f"{self.name}/{name}", era)

    def sky_free(self, v):
        """places for clouds that touch neither the name nor an edge"""
        return [
            (x, y) for x, y in self.clouds + self.high if v.free(x, y, 32, 10) and y - 10 >= v.clear and v.whole(x, 32)
        ]

    def spots(self, v):
        """small parts: set by hand near the hero, repeated further out"""
        k = int(v.left // self.more_w) - 1
        while k * self.more_w < v.right and self.more:
            for x, s, d in self.more:
                X = k * self.more_w + x
                sp = self.sp(s, 0)
                if (
                    (X < self.span[0] - 14 or X > self.span[1] + 4)
                    and v.free(X, 1, sp.w, sp.h)
                    and (sp.w < 20 or v.whole(X, sp.w))
                ):
                    yield X, s, d
            k += 1
        yield from self.items

    def old(self, era, c, v):
        """sky, clouds and far hills of a pixel era, then the middle and the deep"""
        if era < 2:
            c.rect(v.left, v.top, v.cols, v.rows, DMG["3"] if era == 0 else NES[self.sky8])
        else:
            c.bands([-58, -48, -39, -31, -24, -17], [snes(x) for x in self.sky16])
        for x, y in self.sky_free(v):
            c.put(load("shared/cloud", era), x, y)
        c.tile(self.sp("far", era), 0, FAR_START)
        self.old_mid(era, c, v)
        if v.rows - v.hy > 12:
            self.old_deep(era, c, v)

    def old_deep(self, era, c, v):
        """the layers below the ground band, dithered where they meet"""
        cols = (
            [DMG[k] for k in self.deep4]
            if era == 0
            else [NES[k] for k in self.deep8]
            if era == 1
            else [snes(k) for k in self.deep16]
        )
        step = 40 // len(cols) + 8
        for y in range(12, v.rows - v.hy):
            i = min((y - 12) // step, len(cols) - 1)
            c.rect(v.left, y, v.cols, 1, cols[i])
            d = step - 1 - (y - 12) % step
            if i < len(cols) - 1 and d < 4:
                for x in range(c.a - v.hx, c.b - v.hx):
                    if (d < 2 and (x + y) % 2 == 0) or (d >= 2 and y % 2 == 0 and (x + 2 * (d == 2)) % 4 == 0):
                        c.rect(x, y, 1, 1, cols[i + 1])

    def old_mid(self, era, c, v):
        """hero, ground band and small things, back to front"""
        self.hero_old(era, c, v)
        c.tile(self.sp("ground", era), 12, 0)
        self.items_old(era, c, v)

    def items_old(self, era, c, v):
        """the small things on the ground"""
        for x, s, d in self.spots(v):
            c.put(self.sp(s, era), x, 1 + (d > 1))

    # ---- newest era ----
    def new(self, v):
        """the newest era as (drawing, definitions)"""
        x0, w = v.left - 1, v.right - v.left + 2
        s = rect(x0, v.top - 1, w, -v.top + 5, "url(#sky)")
        for x, y in self.sky_free(v):
            if v.left - 32 < x < v.right and y > v.top:
                s += f'<use href="#cl" x="{x}" y="{y}"/>'
        k = int((v.left - FAR_START) // self.farw)
        while k * self.farw + FAR_START < v.right:
            s += f'<use href="#far" x="{k * self.farw + FAR_START}"/>'
            k += 1
        haze = rect(x0, -20, w, 21, "url(#hz)")
        s += self.hero_new(v) + haze if self.haze_front else haze + self.hero_new(v)
        s += self.ground_new(v, x0, w)
        if v.bottom > 12:
            s += rect(x0, 12, w, v.bottom - 11, "url(#deep)")
        s += self.front_new(v)
        d = (
            ugrad("sky", -64, 0, (0, self.sky[0]), (0.55, self.sky[1]), (1, self.sky[2]))
            + ugrad("deep", 12, 100, (0, self.deep[0]), (1, self.deep[1]))
            + ugrad("hz", -20, 0, (0, self.sky[2] + "00"), (1, self.sky[2] + "66"))
            + grad("clg", (0, self.cloud[0]), (1, self.cloud[1]))
            + f'<path id="cl" fill="url(#clg)" d="{CLOUD}"/>'
            + self.defs()
        )
        return s, d

    def uses(self, v):
        """the small things of the newest era, each defined once"""
        s = ""
        for x, t, d in self.spots(v):
            if v.left - 24 < x < v.right:
                s += f'<use href="#{t}" x="{x}" y="{1 + (d > 1)}"/>'
        return s


# pine and bush, foot at y = 0; used by vmafx and fae
PLANTS = (
    grad("tl", (0, "#8fd05c"), (1, "#3f9455"))
    + grad("td", (0, "#3c8a55"), (1, "#1c5a4c"))
    + '<g id="pine"><g transform="translate(0 -20)"><ellipse cx="8.5" cy="20" rx="8" ry="1.1" fill="#1a3f3a" opacity=".28"/><path fill="#8b5a48" d="M6.6 16h2v4h-2z"/><path fill="#5f3b3c" d="M7.7 16h.9v4h-.9z"/>'
    '<path fill="url(#td)" d="M7.5 9 14.6 17q-3.500 1.300-7.100 1.200T.4 17zM7.500 4.500 12.600 11.700q-2.500 1-5.100 1T2.400 11.700zM7.500 0 10.800 6.300q-1.600.8-3.300.8T4.200 6.300z"/>'
    '<path fill="url(#tl)" d="M7.500 12.500 5.800 18.100Q2.800 18 .4 17L4 12.900zM7.500 6.800 6.200 12.600Q4.200 12.500 2.400 11.700L5 8zM7.500 0 6.700 7Q5.400 6.900 4.200 6.300z"/></g></g>'
    + '<g id="bush"><g transform="translate(0 -10)"><ellipse cx="5" cy="9.700" rx="5" ry=".8" fill="#1a3f3a" opacity=".28"/><path fill="url(#td)" d="M4.500 3 8.900 8.500q-2.200.9-4.400.9T.1 8.500zM4.500 0 7.500 5q-1.500.6-3 .6T1.500 5z"/>'
    '<path fill="url(#tl)" d="M4.500 5 3.500 9.300Q1.600 9.200.1 8.500L2.400 5.600zM4.500 0 3.800 5.500Q2.600 5.500 1.500 5z"/></g></g>'
)


def meadow(v):
    """tufts and flowers in front, newest era"""
    s, k = "", int(v.left // 41) - 1
    while k * 41 < v.right:
        for x, f in ((3, 0), (12, "#fff6d8"), (18, 0), (25, "#f2705c"), (30, 0), (38, "#ffd54f")):
            x += k * 41
            if v.left < x < v.right:
                s += f'<path fill="#3f8d48" d="M{x} 3.4l-1.2-2.6 1.5 1.7.3-2.7.7 2.6 1.5-1.7-1.1 2.7z"/>'
                s += f'<circle cx="{x + 3}" cy="1.5" r=".8" fill="{f}"/>' if f else ""
        k += 1
    return s


# ---- parts of a sign, in its 32 units ----
def fade(i, a, b, **k):
    """a gradient from colour a to colour b"""
    return grad(i, (0, a), (1, b), **k)


def sign_sky(a, b):
    """Sky behind a sign: its gradient and its area. The area fills the widest margin, that of the app icon, on all
    sides, so no spot below or beside the ground is left open."""
    return fade("s", a, b, y1=-9, y2=26, units=True), '<path fill="url(#s)" d="M14-13h31v58H14z"/>'


def sign_cloud(x, y):
    """one small cloud in a sign"""
    return f'<path fill="#fff" opacity=".92" transform="translate({x} {y})" d="M.7 0q-1-.2-.4-.9.500-.6 1.300-.6.500-1.300 1.800-1.100.9-.8 1.900.200 1.300 0 1.400 1.200 1.200.2.6 1.200z"/>'
