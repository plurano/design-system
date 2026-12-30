"""mcp-images: built from locked recipes. Hero = enamel preserving pot with three wax-sealed jars and locked recipe board."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_sky

K = "#182030"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)
JARS = ((32, "url(#ja)"), (46, "url(#jg)"), (60, "url(#jb)"))


class McpImages(Project):
    """bright noon in the kitchen: three sealed jars rise from an enamel pot beside a padlocked recipe board"""

    name, tag, org = "mcp-images", "built from locked recipes", "tekmora"
    says = "Container images of third-party MCP servers, built from lockfiles you can inspect."
    accent = "#22589c"
    ink = "#121e30"
    sky8 = "31"
    sky16 = ("#c8e0f8", "#d0e8f8", "#d8f0f8", "#e8f0f0", "#f0f0e8", "#f8f0e0", "#f8f0d8")
    sky = ("#cae2f8", "#e4f2f4", "#faf2dc")
    cloud = ("#ffffff", "#dcecf8")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("0C", "0F")
    deep16 = ("#385068", "#283848", "#182830")
    deep = ("#3a526a", "#16222e")
    farw = 96
    tagw = 0.78
    namew = 0.85
    cuts = (23, 47, 66)
    seam = 66
    peak = -59
    mark = (51, -57)
    span = (18, 125)
    more = [(2, "lids", 1), (18, "fruit", 1), (40, "cloth", 1), (62, "ladle", 1)]
    more_w = 94

    def hero_old(self, era, c, v):
        """nothing behind the kitchen tiles: stove, pot and recipe stand sit on them, see items_old"""

    def items_old(self, era, c, v):
        """lids, fruit basket, cloth and ladle, then the preserving pot and padlocked recipe board"""
        super().items_old(era, c, v)
        c.put(self.sp("pot", era), 18, 1)

    def hero_new(self, v):
        """nothing behind the kitchen tiles in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """alternating cream and slate-blue kitchen floor tiles"""
        return kitchen_tiles(x0, w)

    def front_new(self, v):
        """ground items, iron stove, enamel pot, wire rack with three sealed jars, lid and locked board"""
        return self.uses(v) + stove_and_pot() + rack_and_jars() + slanted_lid() + recipe_board()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def kitchen_tiles(x0, w):
    """grouted cream and slate-blue ceramic kitchen floor tiles"""
    s = rect(x0, 0, w, 12, "#f2eadc") + rect(x0, 0, w, 0.8, K) + rect(x0, 0.8, w, 0.9, "#fcf8f0")
    start = int(x0 // 12) * 12 - 12
    count = int((x0 + w - start) // 12) + 3
    grout = ""
    for idx in range(count):
        bx = start + 12 * idx
        s += rect(bx + 6, 1.8, 6, 4.4, "url(#kt)") + rect(bx, 6.8, 6, 4.4, "url(#kt)")
        grout += f"M{bx} 1.7v9.6M{bx + 6} 1.7v9.6"
    s += f'<path stroke="#c4b49c" stroke-width=".8" d="{grout}"/>'
    return s + rect(x0, 6.1, w, 0.7, "#c4b49c") + rect(x0, 11.2, w, 0.8, "#9c8c78")


def stove_and_pot():
    """small cast-iron stove holding a large cobalt-blue enamel preserving pot"""
    s = box(25, -3, 4, 3.2, "url(#ir)", 0.4) + box(74, -3, 4, 3.2, "url(#ir)", 0.4)
    s += box(23, -11, 56, 8.2, "url(#ir)", 0.6) + box(21, -13, 60, 2.2, "#c8d0d8", 0.5)
    s += box(46, -9, 10, 4, K, 0.4) + rect(48, -8, 6, 2, "#f8b430") + rect(49.5, -7.8, 3, 1.2, "#fff8d8")
    for hx in (19.5, 77.5):
        s += f'<path fill="none" stroke="{K}" stroke-width="3.2" stroke-linejoin="round" d="M{hx + 4.5}-28h-4v4h4"/>'
        s += (
            f'<path fill="none" stroke="#2860a8" stroke-width="1.6" stroke-linejoin="round" d="M{hx + 4.5}-28h-4v4h4"/>'
        )
    s += box(24, -32.5, 54, 19.8, "url(#en)", 1)
    s += rect(26.5, -30.5, 2.2, 15.5, "#ffffff", ' opacity=".75"')
    return s + box(23, -34.2, 56, 2.2, "#f8f8f0", 0.6)


def rack_and_jars():
    """half-raised steel wire rack holding three equal closed jars with three colours and matching wax seals"""
    s = f'<path fill="none" stroke="{K}" stroke-width="2.4" d="M30-34V-46h3M72-34V-46h-3"/>'
    s += '<path fill="none" stroke="#d8e0e8" stroke-width="1.1" d="M30-34V-46h3M72-34V-46h-3"/>'
    for x, fill in JARS:
        s += box(x + 1, -45, 9, 2.4, "#d8f2fc", 0.5) + box(x, -43.2, 11, 10, fill, 0.8)
        s += rect(x + 1.2, -42.2, 1.4, 8, "#ffffff", ' opacity=".7"')
        s += box(x + 1, -47, 9, 2.2, "#e0e6ec", 0.5)
        s += f'<path stroke="#f8f8f0" stroke-width="1" d="M{x + 3.2}-38.5h4.6"/>'
        s += f'<circle cx="{x + 5.5}" cy="-38.5" r="2" fill="#c82838" stroke="{K}" stroke-width=".6"/>'
    wires = "M29-36.8h44M29-33.8h44M31-36.8v3M44-36.8v3M58-36.8v3M71-36.8v3"
    s += f'<path fill="none" stroke="{K}" stroke-width="2" d="{wires}"/>'
    return s + f'<path fill="none" stroke="#e4ecf4" stroke-width=".9" d="{wires}"/>'


def slanted_lid():
    """domed enamel preserving pot lid lifted at a clear slant above the three jars"""
    s = '<g transform="translate(53 -52) rotate(-7)">'
    s += f'<path fill="none" stroke="{K}" stroke-width="2.8" stroke-linecap="round" d="M-4-2.5V-5h8v2.5"/>'
    s += '<path fill="none" stroke="#3c78c8" stroke-width="1.4" stroke-linecap="round" d="M-4-2.5V-5h8v2.5"/>'
    s += f'<path fill="url(#en)"{LINE} d="M-25 1Q-14-3.6 0-3.6T25 1z"/>'
    return s + box(-26, 0.4, 52, 1.8, "#f8f8f0", 0.6) + "</g>"


def recipe_board():
    """wooden recipe board on a stand, plain lines and small ticks, held shut by one clear brass padlock"""
    s = box(93, -13, 3, 13.2, "url(#wd)", 0.3) + box(113, -13, 3, 13.2, "url(#wd)", 0.3)
    s += box(88, -14.2, 31, 2.2, "url(#wd)", 0.5) + box(89, -42, 28, 28, "url(#wd)", 0.9)
    s += box(92, -39, 21, 22, "#faf4e6", 0.4) + '<path stroke="#d0c0a8" stroke-width=".8" d="M103-38.5v21"/>'
    ticks = ""
    lines = ""
    for ry in (-35, -30, -25, -20):
        ticks += f"M94 {ry + 0.6}l1.1 1.1 2-2.2"
        lines += f"M98.5 {ry + 0.8}h11.5"
    s += f'<path fill="none" stroke="#3c9c48" stroke-width="1.2" stroke-linecap="round" d="{ticks}"/>'
    s += f'<path fill="none" stroke="#586474" stroke-width=".9" stroke-linecap="round" d="{lines}"/>'
    s += box(111, -29, 8, 2.8, "url(#ir)", 0.4)
    s += f'<path fill="none" stroke="{K}" stroke-width="2.8" d="M116.2-25v-3a2.3 2.3 0 0 1 4.6 0v3"/>'
    s += '<path fill="none" stroke="#dce4ec" stroke-width="1.3" d="M116.2-25v-3a2.3 2.3 0 0 1 4.6 0v3"/>'
    s += box(114, -25, 9, 8, "url(#br)", 1)
    return (
        s
        + f'<circle cx="118.5" cy="-21.6" r="1" fill="{K}"/><path stroke="{K}" stroke-width="1.1" d="M118.5-21.6v2.2"/>'
    )


def pantry_shelves():
    """pale pantry shelves with rows of equal closed jars, 96 wide and seamless"""
    s = '<g id="far">' + rect(0, -11, 96, 12, "url(#fw)")
    for sy in (-11, -3):
        s += rect(0, sy, 96, 1.8, "#d4c4ac") + rect(0, sy, 96, 0.7, "#faf4ec")
    for jx in range(4, 92, 12):
        s += rect(jx, -8.8, 6, 5.8, "#cde6ee", ' rx=".6"') + rect(jx + 1, -9.8, 4, 1.1, "#d4c4ac")
    return s + "</g>"


def fruit_basket():
    """basket with three plain round golden fruit"""
    s = '<g id="fruit">'
    for fx, fy in ((3.5, -7.2), (6.5, -8), (9.5, -7.2)):
        s += f'<circle cx="{fx}" cy="{fy}" r="2" fill="#f4b028"{LINE}/>'
    s += f'<path fill="url(#wd)"{LINE} d="M1-5.5h11L10.5 0h-8z"/>'
    return s + box(0.8, -6.4, 11.4, 1.6, "#e6ad70", 0.6) + "</g>"


def folded_cloth():
    """neatly folded blue and white kitchen cloth"""
    s = '<g id="cloth">' + box(1, -3, 10, 3.2, "url(#en)", 0.6)
    return s + box(1.8, -5, 8.4, 2.4, "#f8f8f0", 0.6) + "</g>"


def ladle_block():
    """enamel ladle resting on a wooden block"""
    s = '<g id="ladle">' + box(1, -3, 8, 3.2, "url(#wd)", 0.4)
    s += f'<path stroke="{K}" stroke-width="2.2" stroke-linecap="round" d="M6.5-5.2L13-7.8"/>'
    s += '<path stroke="#dce4ec" stroke-width="1" stroke-linecap="round" d="M6.5-5.2L13-7.8"/>'
    return s + f'<path fill="url(#en)"{LINE} d="M2-6h5v1.6a2.5 2.5 0 0 1-5 0z"/>' + "</g>"


def lid_stack():
    """small stack of preserving jar lids"""
    s = '<g id="lids">'
    for idx, ly in enumerate((-2, -4, -6)):
        s += box(1 + (idx % 2) * 0.8, ly, 7, 2, "#e0e6ec", 0.7)
        s += rect(1.8 + (idx % 2) * 0.8, ly + 1.1, 5.4, 0.6, "#c82838")
    return s + "</g>"


DEFS = (
    grad("en", (0, "#5c9ce0"), (0.5, "#265ca6"), (1, "#163a70"), x2=1, y2=0.4)
    + grad("ir", (0, "#8892a2"), (1, "#424a58"))
    + grad("br", (0, "#fff09c"), (0.5, "#e6ae34"), (1, "#9c6a18"))
    + grad("wd", (0, "#dc9c62"), (1, "#8a5028"))
    + grad("ja", (0, "#ffd868"), (1, "#df9218"))
    + grad("jg", (0, "#88d86c"), (1, "#3c9444"))
    + grad("jb", (0, "#e66c9c"), (1, "#9e2e60"))
    + grad("kt", (0, "#7ea6cc"), (1, "#5880a8"))
    + grad("fw", (0, "#efe8da"), (1, "#e2d8c6"))
    + pantry_shelves()
    + fruit_basket()
    + folded_cloth()
    + ladle_block()
    + lid_stack()
)


def sign():
    """right half of the sign in 32 units: closed jar with crimson wax seal and brass padlock"""
    d, b = sign_sky("#cae2f8", "#f4f0e0")
    d += fade("se", "#5c9ce0", "#184078") + fade("sb", "#fff09c", "#a06c18") + fade("st", "#7ea6cc", "#486888")
    b += rect(14, 25, 31, 20, "url(#st)") + rect(14, 25, 31, 1.1, "#fcf8f0")
    b += box(14, 3, 6, 3, "#e0e6ec", 0.5) + box(14, 6, 6, 2.2, "#d8f2fc", 0.4)
    b += f'<path fill="url(#se)"{LINE} d="M14 8h6.5q1.5 0 1.5 1.8v11q0 1.8-1.8 1.8H14z"/>'
    b += f'<circle cx="14" cy="14.5" r="2.6" fill="#c82838"{LINE}/>'
    b += f'<path fill="none" stroke="{K}" stroke-width="2.8" d="M20.4 15.2v-2.6a2.1 2.1 0 0 1 4.2 0v2.6"/>'
    b += '<path fill="none" stroke="#dce4ec" stroke-width="1.3" d="M20.4 15.2v-2.6a2.1 2.1 0 0 1 4.2 0v2.6"/>'
    b += box(18, 15, 9, 8, "url(#sb)", 1)
    return (
        d,
        b
        + '<circle cx="22.5" cy="18.3" r="1.1" fill="#fff8f0"/><rect x="21.9" y="18.6" width="1.2" height="2.4" fill="#fff8f0"/>',
    )


LOOK = McpImages()
