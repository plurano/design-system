"""lusoris: one workshop of one person. Hero = a long workbench with four models and a pine marten behind it."""

from stage import grad, rect
from world import Project, fade, sign_sky

INK = "#241c30"


class Lusoris(Project):
    """the workbench with its models, the figure, and the wall behind them"""

    name, tag, org = "lusoris", "", "lusoris"
    repo = "lusoris/lusoris"
    says = "A workshop for software that can be checked."
    accent = "#b4562c"
    ink = "#152a34"
    sky8 = "3C"
    sky16 = ("#90c8c0", "#a0d0c0", "#b0d8c8", "#c0e0c8", "#d8e8c8", "#e8f0c8", "#f8e8c0")
    sky = ("#8ecac2", "#c4e4d2", "#f6e6c2")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#804828", "#583028", "#382830")
    deep = ("#6b4232", "#2a1a20")
    cuts = (27, 47, 73)
    seam = 73
    peak = -57
    dx = 1
    namew = 0.76
    span = (0, 121)
    mark = (59, -48)
    more = [(12, "stool", 1), (50, "toolbox", 1)]

    def hero_old(self, era, c, v):
        """nothing behind the ground: the bench stands on it, see items_old"""

    def items_old(self, era, c, v):
        """stools and tool boxes, then the bench over them"""
        super().items_old(era, c, v)
        c.put(self.sp("bench", era), -1, 2)

    def hero_new(self, v):
        """nothing behind the ground: the bench stands on it, see front_new"""
        return ""

    def ground_new(self, v, x0, w):
        """floor boards with joints and nails"""
        a = int(x0 // 32) * 32
        k = int((x0 + w - a) // 32) + 1
        s = rect(x0, 0, w, 12, "url(#fl)") + rect(x0, 0, w, 0.8, INK)
        s += rect(x0, 1, w, 0.6, "#f4bc78") + rect(x0, 5.4, w, 0.6, "#6a3a24") + rect(x0, 10.6, w, 1.4, "#4a2a24")
        for i in range(k):
            x = a + 32 * i
            s += rect(x + 9, 1, 0.6, 4.4, "#6a3a24") + rect(x + 25, 6, 0.6, 4.6, "#6a3a24")
            s += "".join(
                f'<circle cx="{x + p}" cy="{q}" r=".5" fill="#5a3022"/>' for p, q in ((7, 3), (12, 3), (23, 8))
            )
        return s

    def front_new(self, v):
        """the bench, then what hangs above it and stands on it"""
        hero = bench() + pegboard() + lamp() + marten() + mountain() + crate() + tractor() + book()
        return self.uses(v) + hero

    def sign(self):
        """the head of the pine marten with its ears, muzzle and throat bib"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


def box(x, y, w, h, fill, rx=0.6, line=0.8):
    """a part with the dark edge all the pictures share"""
    edge = f' stroke="{INK}" stroke-width="{line}"' if line else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{edge}/>'


def path(d, fill, line=0.8, extra=""):
    """a free shape with the dark edge all the parts share"""
    edge = f' stroke="{INK}" stroke-width="{line}" stroke-linejoin="round"' if line else ""
    return f'<path d="{d}" fill="{fill}"{edge}{extra}/>'


def stroke(d, colour, width):
    """an open line with round ends"""
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>'


def dot(x, y, r, fill, line=0):
    """a circle, with the dark edge if line is set"""
    edge = f' stroke="{INK}" stroke-width="{line}"' if line else ""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{edge}/>'


def bench():
    """table top, legs, drawers and what lies on the lower board"""
    s = '<ellipse cx="61" cy="1" rx="66" ry="1.800" fill="#2b1520" opacity=".3"/>'
    s += box(8, -5, 108, 2, "url(#wd)")
    s += box(13, -10, 7, 5, "url(#st)") + rect(13, -9, 7, 2, "#d84840")
    s += box(25, -9, 16, 4, "url(#te)") + box(30, -11, 6, 2, "#8088a0") + rect(31.5, -8, 3, 1.4, "#f8d060")
    for r in (5.4, 3.6):
        s += f'<ellipse cx="50" cy="-7.500" rx="{r}" ry="{r / 2.4:.1f}" fill="none" stroke="#e0a838" stroke-width="1.500"/>'
    for x in (3, 58, 113):
        s += box(x, -12, 6, 13, "url(#lg)")
    for x in (69, 91):
        s += box(x, -11, 20, 5.5, "url(#wd)") + box(x + 7, -9.2, 6, 1.6, "#f8d060", 0.8, 0.5)
    s += box(0, -15, 122, 3.4, "url(#wd)", 1)
    s += rect(1, -14.6, 120, 0.7, "#ffd49a")
    return s + stroke("M8-13.200h19M36-13.700h11M70-13.200h24M101-13.700h13", "#8a4c28", 0.5)


def pegboard():
    """the board with its tools"""
    s = box(79, -56.5, 42, 13.5, "url(#pg)", 1)
    s += "".join(dot(x, y, 0.45, "#a87848") for x in range(81, 121, 4) for y in (-53, -49, -46))
    s += box(85, -52, 3, 7.5, "url(#lg)") + box(82, -54.5, 9, 3.4, "url(#st)")
    s += path(
        "M94-54h2v2h2v-2h2v3q0 1.500-1.800 2v3.500q1.800.5 1.800 2.200 0 1.800-3 1.800t-3-1.800q0-1.700 1.800-2.200V-49Q94-49.500 94-51z",
        "url(#st)",
    )
    s += path("M103-50h5l-1.500 5.500-1-.8-.7 1-.8-1-1 .8z", "url(#st)") + box(103, -54.5, 5.5, 4.5, "#d84840", 1.4)
    s += dot(105.7, -52.2, 1, INK)
    for colour, width in ((INK, 2.6), ("#d84840", 1.4)):
        s += stroke("M112.500-49.500q-2 3 .5 4.500M116.500-49.500q2 3-.5 4.500", colour, width)
    return s + path("M112-54l2.500 3 2.500-3 .5 1-2 3.500 1 1-2 1.500-2-1.500 1-1-2-3.500z", "#8088a0", 0.6)


def lamp():
    """lamp on a wall arm"""
    s = box(47.6, -59, 1.8, 7.5, "#8890a8", 0.5, 0.7)
    neck = "M37.500-54Q37.500-57.500 41-57.500H48M43.500-53 47-56.500"
    s += stroke(neck, INK, 2) + stroke(neck, "#8890a8", 0.8)
    s += '<ellipse cx="38" cy="-43" rx="9" ry="6" fill="url(#gl)"/>'
    s += box(36, -54.5, 4, 3, "#8088a0")
    s += path("M29-47.500Q30-52.500 38-52.500T47-47.500z", "url(#te)")
    s += path("M34-47.500h8q-.5 3-4 3t-4-3z", "#fff6c0", 0.6)
    return s + stroke("M31.500-49q2-2.500 6-2.700", "#b8f0e0", 0.8)


def paw(x, y):
    """one dark furred paw of the pine marten"""
    s = path(f"M{x} {y}q0-2.400 2.500-2.400t2.600 2.200v1.400q-.4 1.300-2.500 1.300T{x} {y + 1.3}z", "url(#pw)", 0.7)
    return s + stroke(f"M{x + 1.1} {y - 0.2}v1.400M{x + 2.6} {y - 0.3}v1.500", INK, 0.5)


def ear(outer, rim, hollow):
    """one upright rounded-triangle ear with a pale cream rim and warm hollow"""
    return path(outer, "url(#fu)") + path(rim, "#fff4c4", 0) + path(hollow, "#9c6040", 0)


def marten():
    """the pine marten behind the bench: bushy tail, cream-yellow bib and screwdriver raised"""
    s = path(
        "M56.200-15.800c-4.200-2.400-6.800-7.800-6.600-13.400.1-2.800 1.500-4.400 3.300-4.100"
        " 1.800.3 2.800 2.200 2.700 5.200-.1 3 1 5.800 2.400 8.200v4.100z",
        "url(#tl)",
    )
    s += path(
        "M50-31.300c.4-1.500 1.400-2.300 2.500-2.100 1.100.2 1.800 1.300 2 2.900-1.500-.6-3-.8-4.500-.8z", "#3c201c", 0
    )
    s += stroke("M50.300-30.800c-.4 2.600.2 6.800 2.300 11.200", "#b8d4d0", 0.75)
    s += ear(
        "M52.800-39.200c0-2.600.8-5.200 2.100-5.700 1.200-.4 2.700 1.200 3.600 3.800z",
        "M53.800-39.700c.1-1.900.7-3.600 1.500-3.800.7-.2 1.600.9 2.200 2.800z",
        "M54.400-39.900c.1-1.100.5-2.100 1-2.200.5-.1 1.100.6 1.500 1.700z",
    )
    s += ear(
        "M59.800-41.100c.6-2.300 1.800-4.200 2.900-4.200 1.100 0 1.800 2 1.900 4.700z",
        "M60.800-41c.5-1.500 1.300-2.900 1.900-2.900.6 0 1 1.300 1.100 3.200z",
        "M61.300-40.800c.3-.9.8-1.800 1.300-1.800.4 0 .7.8.8 2z",
    )
    s += path(
        "M54.200-15.800c.3-4.800 1.100-9.800 1.800-14.400-1.900-1.500-2.800-4-2.400-7 .5-3 2.700-4.800 6.100-4.800"
        " 3.100 0 4.800 1.300 5.300 3.600l1.700 2.300q.8.9-.1 1.800c-1.100 1.100-2.500 2.100-4.100 2.600"
        " 1.400 4.400 2.500 10.300 2.900 15.900z",
        "url(#fu)",
    )
    s += path(
        "M58.300-31.200h3.900c1.500 3.400 1.800 8.200.3 11.400-.7 1.400-1.800 2.100-2.700 2.100"
        "-1.100 0-2-1.100-2.400-3.200-.5-2.800-.1-6.800.9-10.300z",
        "url(#bi)",
        0,
    )
    s += stroke("M58.100-31.200q2.300.5 4.400-.5", INK, 0.7)
    s += stroke("M54.400-38.400q.7-2.400 3.600-2.900M55-17.200c.3-4 .9-8.100 1.500-11.600", "#b8d4d0", 0.7)
    s += dot(56.8, -36.4, 1.15, INK) + dot(61.5, -36.4, 1.1, INK)
    s += dot(56.4, -36.9, 0.45, "#fff") + dot(61.1, -36.9, 0.42, "#fff")
    s += path("M65.100-35.400 66.900-34.600q.4.7-.4 1.200l-1.400.1z", INK, 0) + dot(65.8, -34.8, 0.28, "#c4e0dc")
    s += stroke("M62.800-32.600q1.400.5 2.400-.3", INK, 0.55)
    return s + paw(53.4, -17.3) + driver()


def driver():
    """raised arm and paw with the screwdriver"""
    s = box(70, -43, 2, 9, "url(#st)", 0.3) + box(69, -44.5, 4, 2, "#e0e8f0", 0.3, 0.6)
    s += box(69, -35, 4, 8.5, "url(#rd)", 1.6) + rect(69.4, -34, 3.2, 1.1, "#f8d060")
    s += path("M63.800-26.600q2.200.8 4.800-.8l.7 2.800q-3.600 2-5.700.9z", "url(#fu)", 0.7)
    return s + paw(67.8, -30.2)


def mountain():
    """the model for video measuring"""
    s = path("M1.500-19 11-36.800 14.500-31 18-33.500 24.500-19z", "url(#rk)")
    s += path("M11-36.800 14.500-31 13-27 16-23 14-19h10.500L18-33.500 14.500-31z", "#504878", 0, ' opacity=".55"')
    s += path("M11-36.800 14.300-31.300 12.500-30 11.300-32 10-29.500 9-31.500 7.300-30z", "#fff", 0)
    s += path("M18-33.500 20.300-28.500 19-29 18-27.500 17-30 15.800-29 16.300-31.300z", "#fff", 0)
    s += stroke("M10-28 5.500-21M16-26l-2 5", "#d8d0e8", 0.6)
    s += box(1, -19.5, 23, 3.8, "url(#wd)") + box(9, -18.6, 7, 1.8, "#f8d060", 0.3, 0.4)
    s += box(23.7, -37, 2.6, 21.5, "#fff", 0.3)
    s += "".join(rect(23.9, y, 2.2, 3, "#d84840") for y in (-37, -31, -25, -19.2))
    return s + box(23, -40.5, 4, 3.6, "#f8d060", 1) + dot(25, -38.8, 0.7, INK)


def brick(x, y, w, h, fill):
    """one block with two studs"""
    s = box(x + 1.2, y - 2, 2.8, 2.6, fill, 0.6, 0.7) + box(x + w - 4, y - 2, 2.8, 2.6, fill, 0.6, 0.7)
    s += box(x, y, w, h, fill, 0.8)
    return s + f'<path stroke="#fff" opacity=".55" stroke-width=".8" d="M{x + 0.8} {y + 1.1}h{w - 1.6}"/>'


def crate():
    """the model for the Go parts"""
    s = brick(30, -33, 9, 8, "url(#te)") + brick(40, -33, 9, 8, "url(#br)") + brick(39, -40, 9, 6.5, "url(#co)")
    s += box(29, -27, 20, 12, "url(#wd)") + box(32, -24.5, 14, 7, "#7a4228", 0.3, 0.6)
    s += stroke("M33-18.500 45-23.500", "#e8a860", 2) + rect(29.5, -26.6, 19, 0.8, "#ffd49a")
    return s + "".join(dot(x, y, 0.6, INK) for x in (30.7, 47.3) for y in (-25.5, -17))


def wheel(x, y, r, rim):
    """tyre, rim and hub of the small tractor"""
    s = dot(x, y, r, "url(#ty)", 0.8)
    s += f'<circle cx="{x}" cy="{y}" r="{r - 1.2}" fill="none" stroke="#6b6b80" stroke-width="1" stroke-dasharray="1.200 1.200"/>'
    return s + dot(x, y, rim, "url(#br)", 0.6) + dot(x, y, rim * 0.3, INK)


def tractor():
    """the model for the field machine"""
    s = box(93, -37, 2.2, 8, "url(#st)", 0.3) + box(92.2, -38.6, 4, 2, "#686078", 0.5, 0.6)
    s += path("M85-30.500h12q2 .2 2 3v5.500H85z", "url(#rd)") + rect(86, -29.8, 11, 0.8, "#ffb09a")
    s += stroke("M91-27.500h5M91-25.500h5", "#7d1f30", 0.7) + box(97, -29, 2.4, 3, "#fff6c0", 0.6, 0.5)
    s += box(85, -22, 11, 2, "#8088a0", 0.3, 0.6)
    s += box(78, -39.5, 11, 14, "url(#rd)") + box(80, -37, 7, 9, "url(#gs)", 0.4, 0.6)
    s += stroke("M81-33l3-3M81-30.500l5-5", "#fff", 0.8) + box(76, -42.5, 15, 3.4, "#f8f8f8", 1.4)
    s += wheel(82, -23, 7.6, 4) + path("M74-24Q74.500-32 82-32t8.500 7l-2 .2Q87-30 82-30t-6.500 6z", "url(#rd)")
    return s + wheel(95, -20, 4.6, 2)


def leaf(x, side):
    """one page block; side 1 is left of the spine, -1 right"""
    return path(
        f"M{x} -21V-34q{3 * side}-4 {6 * side}-3t{3 * side} 3v13q{-4 * side}-1.500 {-9 * side} 0z", "url(#pp)", 0.7
    )


def book():
    """the model for the rule book"""
    s = box(100, -20.5, 22, 4.5, "url(#vi)", 1) + box(101, -34.5, 20, 15, "url(#vi)", 1)
    s += leaf(102, 1) + leaf(120, -1) + stroke("M111-34v13", "#8880a8", 1)
    for x in (102.5, 113):
        for y in (-31, -24.5):
            s += stroke(f"M{x + 0.4} {y}l1.800 2 3.600-4.200", "#2f9048", 1.5)
    s += stroke("M103.500-22h5M113.500-22h5", "#9890a0", 0.6)
    return s + path("M110.500-18.500h2.400v6l-1.200-1.200-1.200 1.200z", "#d84840", 0.6)


def far_wall():
    """arched window and a shelf of jars, one 72 wide tile, pale"""
    s = '<g id="far" opacity=".75"><path fill="#7fbcb4" d="M4 0V-18q0-7 10-7t10 7V0z"/><path fill="#d6f0e4" d="M6-2V-18q0-5 8-5t8 5V-2z"/>'
    s += '<path fill="none" stroke="#7fbcb4" stroke-width="1.400" d="M14-23V-2M6-13H22"/><path stroke="#fff" opacity=".7" d="M8-10 13-18M15-5 19-11"/>'
    s += '<path fill="#7fbcb4" d="M2-2h24v2H2zM36-14h30v2H36zM39-12h2v3h-2zM61-12h2v3h-2zM39-14v-6h1v-1h4v1h1v6zM47-14v-8h1v-1h4v1h1v8zM56-14v-5h1v-1h4v1h1v5z"/>'
    return s + '<path stroke="#d6f0e4" d="M41-18v3M49-20v5M58-17v2"/></g>'


def floor_things():
    """stool and tool box, defined once and used along the floor"""
    s = '<g id="stool">' + box(2, -8, 2.4, 7, "url(#lg)") + box(9.6, -8, 2.4, 7, "url(#lg)")
    s += rect(4, -4.8, 6, 1.2, "#804828") + box(1, -11, 12, 2.6, "url(#wd)", 1) + '</g><g id="toolbox">'
    s += stroke("M5.500-9V-12h7V-9", INK, 2) + stroke("M5.500-9V-12h7V-9", "#8088a0", 0.8)
    s += box(1, -8.5, 16, 7.5, "url(#rd)", 1) + rect(1.5, -5, 15, 0.8, "#982838")
    return s + box(8, -6, 2.4, 2.4, "#f8d060", 0.4, 0.5) + "</g>"


DEFS = (
    fade("fl", "#c8804a", "#7c4428")
    + fade("wd", "#eeb06a", "#a05c30")
    + grad("lg", (0, "#e0a060"), (1, "#7c4428"), x2=1, y2=0)
    + fade("pg", "#f4d8a0", "#d0a468")
    + fade("st", "#f0f6fc", "#8890a8", x2=1)
    + fade("te", "#66c8b8", "#207078")
    + fade("br", "#ffe070", "#c89030")
    + fade("co", "#ffa080", "#c05850")
    + fade("rd", "#f87058", "#b02c38")
    + fade("vi", "#a888e0", "#5c4490")
    + fade("pp", "#ffffff", "#d8d0e4")
    + fade("rk", "#c4bcdc", "#6c649c", x2=1)
    + fade("fu", "#804838", "#482820", x2=0.85)
    + fade("tl", "#744030", "#3c201c", x2=0.8)
    + fade("bi", "#fff6c8", "#dfa850", x2=0.4)
    + fade("pw", "#683828", "#3c201c")
    + fade("gs", "#d0f4f8", "#70b0c8")
    + fade("ty", "#5c5470", "#2c2438", x2=0.7)
    + '<radialGradient id="gl"><stop offset="0" stop-color="#fff6c0" stop-opacity=".8"/><stop offset="1" stop-color="#fff6c0" stop-opacity="0"/></radialGradient>'
    + far_wall()
    + floor_things()
)


def sign():
    """right half of the sign, drawn in its 32 units; everything left of 16 is hidden behind the cells"""
    d, sky = sign_sky("#8ecac2", "#f6e6c2")
    d += fade("h", "#804838", "#482820", x2=0.85) + fade("b", "#fff6c8", "#dfa850", x2=0.4)
    b = path("M17.200 9.400c.8-3.400 2.300-5.900 3.900-5.800 1.500.1 2.200 2.900 1.900 7.200z", "url(#h)", 1)
    b += path("M18.500 9.300c.6-2.400 1.600-4.100 2.500-4 .9.1 1.300 1.900 1.100 4.800z", "#fff4c4", 0)
    b += path("M19.200 9.400c.4-1.500 1-2.600 1.600-2.500.6.1.8 1.200.7 3.100z", "#9c6040", 0)
    b += path(
        "M14 7.500h2.200c3.400 0 6.200 1.200 7.700 3.700.6 1 1.300 1.900 3.100 3.200 1 .7 1 1.600.1 2.300"
        "-1.500 1.300-3.600 2.200-6 2.600 1.500 2.500 2.100 5.700 1.200 8.400-.5 1.300-1.700 1.800-3.300 1.800"
        "H14z",
        "url(#h)",
        1,
    )
    b += path(
        "M14 19.800h5.700c1.500 2.200 1.900 5.100.6 6.900-.7.9-1.900 1.300-3.900 1.300H14z",
        "url(#b)",
        0,
    )
    b += stroke("M14 19.500h2.600q2.300 0 4.100-.5", INK, 1)
    b += path("M18.100 13.300c.6-1.800 2.800-1.900 3.600-.2-.6 1.700-2.800 1.800-3.600.2z", INK, 0)
    b += dot(19.3, 12.8, 0.56, "#fff")
    b += path("M25 14.300q1.300.2 2.100.8.5.8-.4 1.400-1 .3-1.700.1-.5-.9 0-2.300z", INK, 0)
    b += dot(25.7, 14.9, 0.34, "#c4e0dc")
    b += stroke("M22.200 17.400q1.800.5 3.100-.4", INK, 0.65)
    return d, sky + b


LOOK = Lusoris()
