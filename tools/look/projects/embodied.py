"""embodied: consent is the only hard boundary. Hero = round wooden garden gate in brick wall with two open padlocks, drawing board."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#202020"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Embodied(Project):
    """soft morning by a brick garden wall: round wooden gate with brass and steel padlocks, trestle drawing board"""

    name, tag, org = "embodied", "consent comes first", "lusoris"
    says = "Concept documents for a platform in which consent is the only hard boundary."
    accent = "#3c8848"
    ink = "#18241c"
    sky8 = "31"
    sky16 = ("#88c0e8", "#98c8e8", "#a8d0e8", "#b8d8e8", "#c8e0e0", "#d8e8d8", "#f0f0d8")
    sky = ("#8cc2ea", "#c0dce8", "#f2f0d8")
    cloud = ("#ffffff", "#dceaf2")
    clouds = [(114, -54), (-114, -50), (-174, -60), (156, -46), (212, -58), (-220, -44), (266, -50)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("08", "0F")
    deep16 = ("#605848", "#484038", "#282820")
    deep = ("#625a48", "#24221c")
    farw = 96
    tagw = 0.80
    namew = 0.84
    cuts = (20, 44, 64)
    seam = 64
    peak = -58
    mark = (53, -57)
    span = (-35, 125)
    items = [(-43, "pots", 1), (-22, "roll", 2), (0, "can", 1)]
    more = [(10, "can", 1), (35, "pots", 2), (58, "roll", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the gravel path: wall and board stand on it, see items_old"""

    def items_old(self, era, c, v):
        """pots, rolled plan and watering can, then brick wall with round gate and drawing board"""
        super().items_old(era, c, v)
        c.put(self.sp("gate", era), 0, 1)

    def hero_new(self, v):
        """nothing behind the gravel path in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """gravel path with a low green grass edge"""
        return gravel_path(x0, w)

    def front_new(self, v):
        """ground items, brick garden wall, round wooden gate, two open padlocks and drawing board"""
        return self.uses(v) + garden_wall() + round_gate() + open_padlocks() + trestle_board()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def gravel_path(x0, w):
    """low grass verges framing a warm pale gravel path"""
    s = rect(x0, 0, w, 3, "url(#gr)") + rect(x0, 0, w, 1, "#84c464")
    s += rect(x0, 3, w, 7, "url(#gv)") + rect(x0, 3, w, 0.8, "#eae2d0")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 2
    for idx in range(count):
        base = start + 24 * idx
        for dx, y in ((2.5, 5.2), (7.5, 7.4), (12.5, 4.6), (16.5, 8.2), (21.5, 6.2)):
            s += f'<ellipse cx="{base + dx}" cy="{y}" rx="1.1" ry=".55" fill="#9c9282"/>'
    return s + rect(x0, 10, w, 2, "#2c6434")


def garden_wall():
    """brick garden wall with mortar courses, stone plinth and tiled coping roof"""
    s = box(18, -49, 70, 48, "url(#bk)", 0.4)
    courses = "".join(f"M18.6 {y}h68.8" for y in range(-45, -3, 4))
    joints = "".join(
        f"M{x + 4 * (idx % 2)} {y - 4}v4" for idx, y in enumerate(range(-41, -3, 4)) for x in range(24, 84, 8)
    )
    s += f'<path stroke="#e4d6c8" stroke-width=".6" opacity=".65" d="{courses}{joints}"/>'
    s += box(17, -2, 72, 3, "url(#st)", 0.4)
    s += f'<path fill="url(#tl)"{LINE} d="M17 -49l3-6h66l3 6z"/>'
    tiles = "".join(f"M{x} -54.5l-.6 5.2" for x in range(22, 86, 4))
    return s + f'<path stroke="#6c281c" stroke-width=".7" d="{tiles}"/>'


def round_gate():
    """large circular stone frame and two wooden door leaves, one a hand wide open"""
    s = dot(53, -24, 21, "url(#st)")
    s += '<clipPath id="eg"><circle cx="53" cy="-24" r="17.4"/></clipPath><g clip-path="url(#eg)">'
    s += rect(35, -42, 36, 28, "#bce0f4") + rect(35, -14, 36, 4, "#84c464") + rect(35, -10, 36, 6, "#dcd2bc")
    s += box(34, -42, 16, 37, "url(#wd)", 0.2) + box(55, -42, 17, 37, "url(#wd)", 0.2)
    planks = "M40 -42v37M45 -42v37M60 -42v37M65 -42v37"
    s += f'<path stroke="#6c3c1e" stroke-width=".7" d="{planks}"/>'
    for hy in (-34, -14):
        s += box(35, hy, 8, 2, "url(#ir)", 0.3) + box(63, hy, 8, 2, "url(#ir)", 0.3)
    s += f'</g><circle cx="53" cy="-24" r="17.4" fill="none"{LINE}/>'
    return s


def open_padlocks():
    """two separate open padlocks with own keys in them, left brass and right steel"""
    s = f'<path fill="none" stroke="{K}" stroke-width="3.2" stroke-linecap="round" d="M47 -26v-4.2a2.5 2.5 0 0 0-5 0v1.4"/>'
    s += '<path fill="none" stroke="#f8d464" stroke-width="1.6" stroke-linecap="round" d="M47 -26v-4.2a2.5 2.5 0 0 0-5 0v1.4"/>'
    s += box(41, -26, 7, 8, "url(#br)", 0.8) + rect(44.1, -23.2, 0.9, 3, K)
    s += box(36, -23.2, 3, 4, "url(#br)", 0.5) + box(39, -22, 2, 1.6, "url(#br)", 0.2)
    s += f'<path fill="none" stroke="{K}" stroke-width="3.2" stroke-linecap="round" d="M59 -26v-4.2a2.5 2.5 0 0 1 5 0v1.4"/>'
    s += '<path fill="none" stroke="#dce4f2" stroke-width="1.6" stroke-linecap="round" d="M59 -26v-4.2a2.5 2.5 0 0 1 5 0v1.4"/>'
    s += box(58, -26, 7, 8, "url(#ir)", 0.8) + rect(61.1, -23.2, 0.9, 3, K)
    return s + box(67, -23.2, 3, 4, "url(#ir)", 0.5) + box(65, -22, 2, 1.6, "url(#ir)", 0.2)


def trestle_board():
    """drawing board on a trestle with a blank garden plan, round compass and straight ruler"""
    s = box(95, -18, 3, 19, "url(#wp)") + box(118, -18, 3, 19, "url(#wp)") + box(97, -7, 22, 2, "#744020")
    s += box(93, -44, 30, 27, "url(#wd)", 0.8) + rect(95, -42, 26, 22, "#f8f8f2")
    s += '<rect x="97.5" y="-39.5" width="21" height="17" fill="none" stroke="#a4bed2" stroke-width=".7"/>'
    s += '<circle cx="107.5" cy="-31.5" r="4.2" fill="none" stroke="#a4bed2" stroke-width=".7" stroke-dasharray="1.5 1"/>'
    s += box(99, -45, 4, 2.8, "url(#ir)", 0.4) + box(113, -45, 4, 2.8, "url(#ir)", 0.4)
    s += f'<path fill="none" stroke="{K}" stroke-width="2" stroke-linecap="round" d="M116 -37.5l-2 7M116 -37.5l2 7"/>'
    s += '<path fill="none" stroke="#9aa4b8" stroke-width=".9" stroke-linecap="round" d="M116 -37.5l-2 7M116 -37.5l2 7"/>'
    s += dot(116, -38.2, 1.4, "url(#br)")
    s += box(97, -23.2, 14.5, 2.2, "url(#br)", 0.3)
    return s + box(92, -18, 32, 2.2, "url(#wd)", 0.5)


def morning_garden():
    """pale tree crowns and distant garden house, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-8Q16-13 32-8T64-9 96-8V1z"/>'
    for cx, cy, r in ((12, -10, 4.5), (26, -11, 5), (42, -9.5, 4), (82, -10.5, 4.8)):
        s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#b8d8b0"/>'
    s += '<path fill="#ecece0" d="M58 0v-10h14V0z"/><path fill="#a8cca4" d="M56.5-10L65-14.5 73.5-10z"/>'
    return s + '<path fill="#b8d8b0" d="M60.5-8h3v4h-3zM66.5-8h3v4h-3z"/></g>'


def garden_can():
    """metal watering can with arched handle and brass rose spout"""
    s = '<g id="can"><path fill="none" stroke="#586078" stroke-width="1.3" d="M2.5 -4.5q-1.5-5 3-5t3 3"/>'
    s += f'<path stroke="{K}" stroke-width="2.4" stroke-linecap="round" d="M8.5 -4L12 -8"/>'
    s += '<path stroke="#54a458" stroke-width="1.1" stroke-linecap="round" d="M8.5 -4L12 -8"/>'
    return s + dot(12, -8.2, 1.2, "url(#br)") + box(3, -8, 6, 8.4, "url(#gr)", 0.8) + "</g>"


def leaf_pots():
    """two clay flower pots with small plain green leaves"""
    s = '<g id="pots">'
    for px, ph, lh in ((1, 5, -9), (8, 4.2, -8)):
        d = f"M{px + 2.5} {-ph}V{lh}M{px + 2.5} {lh + 1.5}q-2-.5-2-2 2-.2 2 2zM{px + 2.5} {lh + 1.5}q2-.5 2-2-2-.2-2 2z"
        s += f'<path fill="#54a458" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="{d}"/>'
        s += box(px, -ph, 5, ph + 0.4, "url(#bk)", 0.5)
    return s + "</g>"


def plan_roll():
    """rolled architectural plan tied with a green ribbon"""
    s = '<g id="roll">' + box(1, -4.6, 11, 4, "#f4f4ec", 1.6)
    return s + rect(5.8, -4.6, 1.8, 4, "#3c8848") + '<circle cx="2.6" cy="-2.6" r=".8" fill="#a8a49c"/></g>'


DEFS = (
    grad("bk", (0, "#d46a4e"), (0.5, "#b85038"), (1, "#843424"))
    + grad("tl", (0, "#a84430"), (1, "#6c281c"))
    + grad("st", (0, "#e2dcd2"), (1, "#9c948a"))
    + grad("wd", (0, "#dc9860"), (1, "#8c4e2c"))
    + grad("wp", (0, "#c47c48"), (0.5, "#9c5c34"), (1, "#6e3c1e"), x2=1, y2=0)
    + grad("br", (0, "#ffe894"), (0.5, "#e0a838"), (1, "#98681c"))
    + grad("ir", (0, "#dce4f2"), (0.5, "#98a2b8"), (1, "#586076"))
    + grad("gr", (0, "#68b45c"), (1, "#34743c"))
    + grad("gv", (0, "#dfd4bc"), (1, "#b4a68e"))
    + grad("fh", (0, "#cce6c4"), (1, "#e2f0d8"))
    + morning_garden()
    + garden_can()
    + leaf_pots()
    + plan_roll()
)


def sign():
    """right half of the sign in 32 units: round wooden gate in brick wall with open steel padlock"""
    d, b = sign_sky("#8ec4ea", "#eff0d8")
    d += (
        fade("sk", "#d46a4e", "#843424")
        + fade("ss", "#e2dcd2", "#9c948a")
        + fade("sw", "#dc9860", "#884a28")
        + fade("si", "#dce4f2", "#5c647a")
    )
    b += sign_cloud(24, 3) + rect(14, 24, 31, 21, "#b0a488") + rect(14, 24, 31, 1.4, "#589c50")
    b += box(5, 7, 22, 17, "url(#sk)", 0.5)
    b += f'<path fill="#843424"{LINE} d="M4 7l2.5-3h19L28 7z"/>'
    b += dot(16, 15.5, 8.2, "url(#ss)")
    b += '<clipPath id="sgc"><circle cx="16" cy="15.5" r="6.3"/></clipPath><g clip-path="url(#sgc)">'
    b += rect(14, 9, 10, 14, "#bce0f4") + box(17.2, 9, 6, 14, "url(#sw)", 0.2)
    b += f'</g><circle cx="16" cy="15.5" r="6.3" fill="none"{LINE}/>'
    b += f'<path fill="none" stroke="{K}" stroke-width="2.2" stroke-linecap="round" d="M19.2 15v-2a1.4 1.4 0 0 1 2.8 0v.8"/>'
    b += '<path fill="none" stroke="#dce4f2" stroke-width="1" stroke-linecap="round" d="M19.2 15v-2a1.4 1.4 0 0 1 2.8 0v.8"/>'
    b += box(18, 15, 5, 5, "url(#si)", 0.6)
    return d, b


LOOK = Embodied()
