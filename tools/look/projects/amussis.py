"""amussis: shared Rust crates. Hero = wooden A-shaped mason's level with plumb bob at the notch on dressed stones, three stacked crates."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#181820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Amussis(Project):
    """a warm late afternoon in a stone yard: an A-frame mason's level checks dressed stones beside three true-stacked crates"""

    name, tag, org = "amussis", "shared Rust crates", "plurano"
    says = "Shared Rust crates of the Plurano framework family."
    accent = "#c45424"
    ink = "#1c1820"
    sky8 = "31"
    sky16 = ("#90b8e8", "#a0c0e8", "#b0c8e8", "#c8d0e0", "#e0d0d0", "#f0d0b8", "#f8d0a0")
    sky = ("#94bce8", "#d4d4dc", "#fcd4a0")
    cloud = ("#fff8ee", "#f4dccc")
    clouds = [(94, -53), (-112, -50), (-170, -60), (152, -48), (206, -58), (-215, -46), (262, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#685040", "#483830", "#302020")
    deep = ("#685040", "#281c1c")
    farw = 96
    tagw = 0.82
    namew = 0.82
    cuts = (24, 48, 68)
    seam = 68
    peak = -58
    mark = (53, -55)
    span = (0, 124)
    items = [(-16, "chalk", 2), (0, "blocks", 1)]
    more = [(7, "rule", 1), (30, "chalk", 2), (47, "blocks", 1)]
    more_w = 82

    def hero_old(self, era, c, v):
        """nothing behind the sand yard: the dressed stones, level and crates stand on it"""

    def items_old(self, era, c, v):
        """straight-edges, chalk reels and stone blocks, then the A-frame level and crates"""
        super().items_old(era, c, v)
        c.put(self.sp("level", era), 16, 2)

    def hero_new(self, v):
        """nothing behind the sand yard in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """warm sand yard with flat paving slabs"""
        return sand_yard(x0, w)

    def front_new(self, v):
        """yard items, dressed stone course, A-shaped mason's level and three true-stacked crates"""
        return self.uses(v) + dressed_stones() + mason_level() + crate_stack()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def sand_yard(x0, w):
    """sand yard with flat rectangular stone paving slabs"""
    s = rect(x0, 0, w, 12, "url(#sd)") + rect(x0, 0, w, 0.8, K) + rect(x0, 11.2, w, 0.8, "#8c7454")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    for idx in range(count):
        bx = start + 24 * idx
        for dx, y, sw in ((1, 2, 10), (13, 2, 10), (7, 7, 11)):
            s += rect(bx + dx, y, sw, 3, "url(#st)") + rect(bx + dx, y, sw, 0.8, "#ebe4dc")
            s += rect(bx + dx, y + 2.3, sw, 0.7, "#7c746c")
    return s


def dressed_stones():
    """straight level row of four finely dressed ashlar limestone blocks"""
    s = box(17, -8, 72, 9, "url(#st)", 0.5) + rect(17.6, -7.4, 70.8, 1.2, "#eee8e0")
    joints = "M35-7.6v8.2M53-7.6v8.2M71-7.6v8.2"
    return s + f'<path stroke="#787068" stroke-width=".85" d="{joints}"/>'


def mason_level():
    """large wooden A-shaped mason's level with plumb bob hanging right at the centre notch"""
    s = f'<path fill="url(#wd)"{LINE} d="M49-50h6L28-8h-6zM52-50h6L85-8h-6z"/>'
    s += '<path stroke="#f4ba80" stroke-width=".8" opacity=".7" d="M49.800-49L23.200-9M53-49L79.600-9"/>'
    s += box(21, -11, 7, 3, "url(#br)", 0.5) + box(78, -11, 7, 3, "url(#br)", 0.5)
    s += box(30, -22, 47, 5, "url(#wd)", 0.6) + rect(31, -21.2, 45, 0.8, "#f4ba80")
    s += box(35, -21, 2.2, 3, "url(#br)", 0.3) + box(69.8, -21, 2.2, 3, "url(#br)", 0.3)
    s += box(50, -22, 7, 4, "#f8f8f0", 0.4)
    s += f'<path fill="{K}" d="M52.200-22h2.600L53.500-20.200z"/><path stroke="{K}" stroke-width=".8" d="M53.500-20.400v2.200"/>'
    s += f'<circle cx="53.500" cy="-53.500" r="1.800" fill="none" stroke="{K}" stroke-width="2.200"/>'
    s += '<circle cx="53.500" cy="-53.500" r="1.800" fill="none" stroke="#f4c444" stroke-width="1"/>'
    s += f'<path fill="url(#br)"{LINE} d="M50-52h7l1.500 5h-10z"/>'
    s += f'<path stroke="{K}" stroke-width="1.500" d="M53.500-47v15"/><path stroke="#f8f8f0" stroke-width=".7" d="M53.200-47v15"/>'
    s += f'<path fill="url(#br)"{LINE} d="M51.500-32h4l1.500 2.500v2.500L53.500-22.400 50-27v-2.500z"/>'
    return s + '<circle cx="52.400" cy="-29.500" r=".8" fill="#fff6c0"/>'


def crate_box(x, y):
    """one equal small wooden transport crate with slats, battens and rust-orange corner brackets"""
    s = box(x, y, 22, 10, "url(#cr)", 0.5)
    s += f'<path stroke="#784420" stroke-width=".8" d="M{x + 3} {y + 3.4}h16M{x + 3} {y + 6.7}h16"/>'
    s += box(x, y, 3, 10, "url(#wd)", 0.3) + box(x + 19, y, 3, 10, "url(#wd)", 0.3)
    for cx, cy in ((x, y), (x + 19.8, y), (x, y + 7.8), (x + 19.8, y + 7.8)):
        s += rect(cx, cy, 2.2, 2.2, "url(#rs)")
    return s


def crate_stack():
    """three equal wooden transport crates stacked in a true line, top one open with straw and brass fitting"""
    s = f'<path fill="#f8d858"{LINE} d="M95.500-29l1.500-3.200 2.500 1.600 2-2.200 3 1.400 4-1.600 2.500 2 2.500-1.400 1 3.400z"/>'
    s += box(101, -35, 8, 6, "url(#br)", 0.6) + box(100, -36.5, 10, 2, "url(#br)", 0.5)
    s += box(103, -38.5, 4, 2.2, "url(#br)", 0.4) + f'<circle cx="105" cy="-32.500" r="1.200" fill="{K}"/>'
    s += f'<path fill="url(#wd)"{LINE} d="M115-33h2.600l5.400 12h-2.600z"/>'
    return s + crate_box(94, -9) + crate_box(94, -19) + crate_box(94, -29)


def arcade_far():
    """pale half-built arcade of round limestone arches, 96 wide"""
    s = '<g id="far" opacity=".82"><rect x="0" y="-2" width="96" height="3" fill="#cfc7b8"/>'
    s += '<path fill="#cfc7b8" fill-rule="evenodd" d="M4-19h54V0h-6V-10a9 9 0 0 0-18 0V0h-6V-10a9 9 0 0 0-18 0V0H4z"/>'
    s += '<rect x="2" y="-20" width="56" height="1.500" fill="#e6dfd0"/>'
    s += '<path fill="#cfc7b8" d="M58-11v-3h3v-2h3v-1.500h3v2.500a9 9 0 0 0-9 4zM76-11h6V0h-6z"/>'
    return s + '<path stroke="#dfd7c6" stroke-width="1" d="M58-10h16M66-14.500V-10"/></g>'


def straight_rule():
    """long mason straight-edge on two gauge blocks"""
    s = '<g id="rule">' + box(2, -3, 3, 3, "url(#st)", 0.3) + box(12, -3, 3, 3, "url(#st)", 0.3)
    s += box(1, -6, 15, 3, "url(#wd)", 0.4)
    return (
        s + f'<path stroke="{K}" stroke-width=".7" d="M4-5.500v1.400M7-5.500v1.400M10-5.500v1.400M13-5.500v1.400"/></g>'
    )


def chalk_reel():
    """wooden chalk-line reel with wound cord and crank"""
    s = '<g id="chalk">' + box(1, -8, 7, 8, "url(#wd)", 0.6) + box(2.8, -6, 3.4, 4, "#f8f8f0", 0.5)
    s += rect(3.4, -4.6, 2.2, 1.2, "url(#rs)") + box(8, -5, 2, 1.8, "#707888", 0.3)
    return s + box(8.6, -3.2, 1.6, 2.4, "url(#br)", 0.4) + "</g>"


def stone_blocks():
    """two dressed limestone blocks stacked ready for the mason"""
    return '<g id="blocks">' + box(1, -4, 11, 4, "url(#st)", 0.4) + box(2, -9, 8, 5, "url(#st)", 0.4) + "</g>"


DEFS = (
    grad("wd", (0, "#de9658"), (1, "#864a22"))
    + grad("cr", (0, "#d69a58"), (1, "#98602c"))
    + grad("br", (0, "#fff09c"), (0.55, "#e2aa34"), (1, "#9c6818"))
    + grad("st", (0, "#ded6cc"), (1, "#968e84"))
    + grad("sd", (0, "#e6ce9e"), (1, "#c4aa78"))
    + grad("rs", (0, "#e26838"), (1, "#9c3818"))
    + arcade_far()
    + straight_rule()
    + chalk_reel()
    + stone_blocks()
)


def sign():
    """right half of the sign in 32 units: A-shaped mason's level with plumb bob at the notch"""
    d, b = sign_sky("#9ec2ea", "#f4dab6")
    d += fade("sw", "#de9658", "#864a22") + fade("sb", "#fff09c", "#a46c1c") + fade("ss", "#ded6cc", "#968e84")
    b += sign_cloud(22, 4.5) + rect(14, 25, 31, 20, "#b89e72") + rect(14, 25, 31, 1.2, "#e6ce9e")
    b += rect(18, 28, 12, 3, "url(#ss)") + box(14, 23, 14, 2.2, "url(#ss)", 0.3)
    b += f'<path fill="url(#sw)"{LINE} d="M16.500 4h2.500L28 23h-2.800z"/>'
    b += box(7, 17, 18, 3, "url(#sw)", 0.4) + rect(15, 17.4, 2, 2, "#f8f8f0")
    b += f'<path fill="{K}" d="M15.200 17.200h1.600L16 18.600z"/>'
    b += box(13, 2, 6, 3, "url(#sb)", 0.5) + f'<path stroke="{K}" stroke-width="1.300" d="M16 5v6"/>'
    b += f'<path fill="url(#sb)"{LINE} d="M14.400 11h3.200l.6 2L16 15.800 13.800 13z"/>'
    return d, b


LOOK = Amussis()
