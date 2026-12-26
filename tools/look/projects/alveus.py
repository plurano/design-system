"""alveus: a media framework. Hero = wooden sluice gate on a stone channel that leaves in three clean lanes."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#281820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
FOOT = -7  # row under the small things: they stand on the stone rim behind the water


class Alveus(Project):
    """a river valley on a fresh morning: the gate holds one wide stream and lets three narrow ones go"""

    name, tag, org = "alveus", "clean-room media framework", "vidiko"
    says = "Media framework in Rust, written from public specifications. Planning stage."
    accent = "#1a7078"
    ink = "#0c282c"
    sky8 = "31"
    sky16 = ("#88c0e8", "#98c8e8", "#a8d0e8", "#b8d8e8", "#c8e0e8", "#d8e8e0", "#e8f0d8")
    sky = ("#94c6ea", "#c6e2ea", "#eef2da")
    cloud = ("#ffffff", "#dcecf4")
    clouds = [(122, -55), (-112, -50), (-170, -60), (150, -46), (206, -58), (-215, -44), (262, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("0C", "0F")
    deep16 = ("#506058", "#384840", "#203028")
    deep = ("#56665a", "#1e2a26")
    farw = 96
    tagw = 0.82
    namew = 0.88
    cuts = (41, 60, 79)
    seam = 79
    peak = -63
    mark = (61, -63)
    span = (0, 127)
    whole = 129
    items = [(2, "reeds", 1), (14, "stones", 1), (120, "bucket", 1)]
    more = [(10, "reeds", 1), (44, "stones", 1)]
    more_w = 72

    def hero_old(self, era, c, v):
        """nothing behind the turf: the gate stands on it, see items_old"""

    def items_old(self, era, c, v):
        """channel, gate and drawing board, then the small things on the rim and the pegs"""
        c.put(self.sp("channel", era), -240, 12)
        c.put(self.sp("gate", era), 0, 12)
        c.put(self.sp("board", era), 92, FOOT)
        for x, s, _ in self.spots(v):
            c.put(self.sp(s, era), x, FOOT)
        c.put(self.sp("pegs", era), 103, 12)

    def hero_new(self, v):
        """nothing behind the turf in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """turf over a stone edge"""
        return turf(x0, w)

    def front_new(self, v):
        """channel, gate, drawing board, small things and pegs"""
        s = channel(v) + gate() + drawing_board()
        for x, t, _ in self.spots(v):
            if v.left - 24 < x < v.right:
                s += f'<use href="#{t}" x="{x}" y="{FOOT}"/>'
        return s + pegs()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def box(x, y, w, h, fill, rx=0.6):
    """one outlined block"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{LINE}/>'


def turf(x0, w):
    """grass with tufts above a course of cut stone"""
    s = rect(x0, 0, w, 7, "url(#tf)") + rect(x0, 6, w, 1, "#6c5440") + rect(x0, 7, w, 5, "#9ca0a0")
    s += rect(x0, 7, w, 0.8, "#d8dcd8") + rect(x0, 11, w, 1, "#687070")
    joints = "".join(f"M{x} 8v3" for x in range(int(x0 // 12) * 12 + 5, int(x0 + w), 12))
    return s + f'<path stroke="#687070" stroke-width=".8" d="{joints}"/>'


def stones_course(x0, x1, y):
    """one rim of cut stone two units high"""
    s = rect(x0, y, x1 - x0, 2, "#a4a8a8") + rect(x0, y, x1 - x0, 0.7, "#dce0dc")
    joints = "".join(f"M{x} {y}v2" for x in range(int(x0 // 8) * 8 + 8, int(x1), 8))
    return s + f'<path stroke="#5c646c" stroke-width=".7" d="{joints}"/>'


def ripples(x0, x1, y0, rows, colour):
    """short light strokes on the water"""
    d = ""
    for row in range(0, rows, 2):
        start = int(x0 // 13) * 13 - (5 * (y0 + row)) % 13
        d += "".join(f"M{x + 0.3} {y0 + row + 0.5}h2.400" for x in range(start, int(x1), 13) if x > x0)
    return f'<path stroke="{colour}" stroke-width=".8" stroke-linecap="round" fill="none" d="{d}"/>'


def channel(v):
    """the wide stream, the three tinted lanes with their rims and what floats on them"""
    a, b = max(-240, int(v.left) - 2), min(340, int(v.right) + 2)
    s = rect(a, -6, max(0, 84 - a), 16, "url(#wa)") + ripples(a, 84, -6, 16, "#c8f4ee")
    s += stones_course(a, b, -8) + stones_course(a, min(84, b), 10)
    for y, fill, edge, light, x1 in (
        (-6, "url(#wa)", "#146068", "#c8f4ee", b),
        (0, "url(#wb)", "#30389c", "#d8d8ff", b),
        (6, "url(#we)", "#8c5030", "#fff0c8", 106),
    ):
        s += rect(84, y, x1 - 84, 4, fill) + rect(84, y, x1 - 84, 0.8, edge) + ripples(84, x1, y, 4, light)
        s += stones_course(84, x1, y + 4)
    s += box(105, 4, 2, 8, "#8c9090", 0.2)
    tufts = "".join(f"M{x} -8l-1-2 1.300 1 .5-1.800 .6 1.800 1.300-1-.9 2z" for x in range(a - a % 11, b, 11))
    s += f'<path fill="#4c9c48" d="{tufts}"/>'
    for x, y in ((-70, -3), (-31, 3), (6, 1), (27, -4), (92, -5), (130, -5), (188, -5)):
        s += floating_frame(x, y)
    for x, y in ((-52, 2), (17, -5), (30, 4), (90, 0), (122, 1), (168, 1), (-110, -2)):
        s += floating_disc(x, y)
    for x, y in ((-90, 4), (-12, -4), (90, 6), (-150, 1)):
        s += box(x, y, 6, 4, "#fff4dc", 0.8) + f'<path stroke="#78747c" stroke-width=".6" d="M{x + 1} {y + 1.4}h4'
        s += f'M{x + 1} {y + 2.7}h3"/>'
    return s


def floating_frame(x, y):
    """a small film frame afloat"""
    s = box(x, y, 7, 5, "#382838", 0.8) + rect(x + 1, y + 1.1, 5, 2.8, "#f8c858")
    return s + "".join(rect(x + i, y + j, 1, 0.8, "#f8f0d8") for i in (1, 3, 5) for j in (0.2, 4))


def floating_disc(x, y):
    """a small sound disc afloat"""
    s = f'<ellipse cx="{x + 2.5}" cy="{y + 2}" rx="2.700" ry="2.100" fill="#382838"{LINE}/>'
    s += f'<ellipse cx="{x + 2.5}" cy="{y + 2}" rx=".9" ry=".7" fill="#e06888"/>'
    return s + f'<path stroke="#b8b0c8" stroke-width=".5" fill="none" d="M{x + 0.8} {y + 1.6}q.4-.9 1.500-1"/>'


def post(x):
    """one heavy gate post on its stone foot"""
    s = box(x, -46, 7, 57, "url(#wp)", 1) + rect(x + 0.9, -45, 1, 52, "#f4bc80", ' opacity=".8"')
    grain = "".join(f"M{x + 3.5} {y}v4" for y in range(-38, 4, 9))
    s += f'<path stroke="#6c3a24" stroke-width=".7" stroke-linecap="round" d="{grain}"/>'
    return s + box(x - 1, 8, 9, 4, "#9ca0a0", 0.8)


def board_planks():
    """the raised board of upright planks with two iron bands"""
    s = box(42, -30, 37, 30, "url(#wd)", 0.4)
    s += f'<path stroke="#6c3a24" stroke-width=".7" d="{"".join(f"M{x + 0.5} -29.500v29" for x in range(48, 78, 6))}"/>'
    s += rect(42.8, -29.4, 35.4, 0.8, "#f4bc80")
    for y in (-25, -9):
        s += box(42, y, 37, 4, "url(#ir)", 0.3)
        s += "".join(f'<circle cx="{x + 0.5}" cy="{y + 1.8}" r=".8" fill="#e8e8f0"/>' for x in range(45, 78, 6))
    return s + box(55, -33, 11, 5, "url(#ir)", 1)


def spindle():
    """threaded iron spindle"""
    s = box(58.5, -59, 4, 30, "url(#ir)", 0.3)
    turns = "".join(f"M58.500 {y + 1.5}l4-2" for y in range(-57, -31, 4))
    return s + f'<path stroke="#e8e8f0" stroke-width=".9" d="{turns}"/>'


def gate():
    """board, spindle, posts, crossbeam with iron caps, turning bar and the foam"""
    s = spindle() + board_planks() + post(35) + post(79)
    s += box(30, -50, 61, 8, "url(#wd)", 0.8) + rect(31, -49.2, 59, 0.9, "#f4bc80")
    s += '<path stroke="#6c3a24" stroke-width=".8" stroke-linecap="round" d="M44 -45.500h4M55 -44h5M66 -45.500h4"/>'
    for x in (36, 80):
        s += box(x, -51, 5, 10, "url(#ir)", 0.4)
        s += f'<circle cx="{x + 2.5}" cy="-48" r=".8" fill="#e8e8f0"/><circle cx="{x + 2.5}" cy="-44" r=".8" fill="#e8e8f0"/>'
    s += box(54, -53, 13, 4, "url(#ir)", 1) + box(46, -61, 29, 3, "url(#wd)", 1)
    for x in (43, 75):
        s += box(x, -63, 3, 7, "url(#br)", 1.4)
    s += box(57, -63, 7, 6, "url(#ir)", 1.4) + '<circle cx="60.500" cy="-60" r="1.200" fill="#e8e8f0"/>'
    foam = (
        (45, 1.4, 3),
        (50, 2, 2),
        (58, 0.8, 3.4),
        (64, 1.8, 2.4),
        (72, 1.2, 3),
        (76, 3, 1.6),
        (55, 3.6, 1.6),
        (68, 4, 1.4),
    )
    return s + "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{r + 1}" ry="{r * 0.55:.2f}" fill="#f0fcfc"/>' for x, y, r in foam
    )


def drawing_board():
    """board on a stand with a blue plan of one stream, a gate and three courses, the last one dashed"""
    s = (
        '<g transform="translate(-4 0)">'
        + box(101, -27, 3, 20, "url(#wp)", 0.3)
        + box(118, -27, 3, 20, "url(#wp)", 0.3)
    )
    s += box(102, -16, 18, 2, "#784028")
    s += box(97, -50, 28, 25, "url(#wd)", 1) + rect(99, -48, 24, 21, "#2850a8")
    lines = "M99 -39.500h9M99 -33.500h9M108.500 -43v13M110 -43.500h12M110 -41.500h12M110 -37.500h12M110 -35.500h12"
    s += f'<path stroke="#e8f4f8" stroke-width=".8" fill="none" d="{lines}"/>'
    s += '<path stroke="#e8f4f8" stroke-width=".8" fill="none" stroke-dasharray="1.600 1.200" d="M110 -31.500h12M110 -29.500h12"/>'
    return s + box(107, -53, 8, 4, "url(#ir)", 0.8) + box(96, -26, 30, 2, "url(#wd)", 0.5) + "</g>"


def pegs():
    """pegs and a taut string along the unfinished lane"""
    s = rect(106, 4, 23, 8, "#685038")
    s += '<path stroke="#fff4dc" stroke-width=".8" d="M106 4.500h23M106 9.500h23"/>'
    for x in (108, 117, 125):
        s += box(x, 1, 2, 10, "url(#wd)", 0.3) + rect(x, 1, 2, 2, "#e06888")
    return s


def valley():
    """pale hills of a river valley with a far bend of water, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-19Q24-27 48-19T96-19V1z"/>'
    s += '<path fill="url(#fl)" d="M0 1V-14Q12-18 24-14T48-12 72-15 96-14V1z"/>'
    return s + '<path fill="none" stroke="#c4e4e8" stroke-width="1.400" d="M0-10Q24-13 48-10T96-10"/></g>'


def stone_stack():
    """three cut stones"""
    s = '<g id="stones">'
    for x, y, w, h in ((0, -3, 8, 3), (9, -3, 7, 3), (3, -7, 10, 3), (5, -10, 6, 2)):
        s += box(x, y, w, h, "url(#st)", 1.2)
    return s + "</g>"


def water_bucket():
    """wooden bucket with two hoops"""
    s = '<g id="bucket"><path fill="none" stroke="#484058" stroke-width=".8" d="M.5-7q0-4 3-4t3 4"/>'
    s += f'<path fill="url(#wp)"{LINE} d="M0-7h7l-1 7H1z"/>'
    return s + '<path stroke="#484058" stroke-width="1" d="M.4-5.500h6.200M.8-1.800h5.400"/></g>'


def reed_clump():
    """reeds with two brown heads"""
    s = '<g id="reeds"><path fill="none" stroke="#3c8c40" stroke-width="1.100" stroke-linecap="round" d="'
    s += 'M.5 0V-4.500M2.500 0V-8M4.500 0V-5.500M6.500 0V-9M8.500 0V-4.500"/>'
    return (
        s + '<path stroke="#885030" stroke-width="1.800" stroke-linecap="round" d="M2.500-8v2.500M6.500-9v2.500"/></g>'
    )


DEFS = (
    grad("wd", (0, "#e09c60"), (1, "#985430"))
    + grad("wp", (0, "#cc8450"), (0.5, "#a86038"), (1, "#784028"), x2=1, y2=0)
    + grad("ir", (0, "#9c9cb0"), (1, "#505064"))
    + grad("br", (0, "#ffe89a"), (1, "#b07820"))
    + grad("st", (0, "#d0d4d0"), (1, "#8c9498"))
    + grad("wa", (0, "#38b0b4"), (1, "#1c7884"))
    + grad("wb", (0, "#8088e0"), (1, "#4850a8"))
    + grad("we", (0, "#e8a050"), (1, "#b06830"))
    + grad("tf", (0, "#8cc858"), (1, "#4c9444"))
    + grad("fh", (0, "#b4d8d0"), (1, "#d0e4d0"))
    + grad("fl", (0, "#bcdcb4"), (1, "#dcead0"))
    + valley()
    + stone_stack()
    + water_bucket()
    + reed_clump()
)


def sign():
    """right half of the sign in 32 units: sluice gate over water"""
    d, b = sign_sky("#a8d0f0", "#e8f4e0")
    d += fade("aw", "#e09c60", "#985430") + fade("ai", "#9c9cb0", "#505064") + fade("aa", "#38b0b4", "#186870", y1=0.2)
    line = f' stroke="{K}" stroke-width=".9"'

    def block(x, y, w, h, fill):
        """one outlined block of the sign"""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx=".3" fill="{fill}"{line}/>'

    b += sign_cloud(27, 4.5) + block(14, 4, 4, 5, "url(#ai)") + block(10, 11, 11, 9.4, "url(#aw)")
    b += rect(10, 14, 10.6, 1.2, "#505064") + rect(10, 17.6, 10.6, 1.2, "#505064") + block(22, 9, 4, 17, "url(#aw)")
    b += block(5, 7, 22, 4, "url(#aw)") + block(9, 2, 14, 2, "url(#aw)")
    b += rect(14, 25, 31, 20, "url(#aa)") + rect(14, 27, 31, 1, "#a4a8a8") + rect(14, 25, 31, 0.8, "#c8f4ee")
    b += rect(19, 25.8, 3, 0.9, "#f0fcfc") + rect(27, 26, 3, 0.9, "#c8f4ee") + rect(21, 29.5, 4, 0.9, "#c8f4ee")
    return d, b


LOOK = Alveus()
