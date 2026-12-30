"""homebrew-tap: fresh from the tap. Hero = round copper brewing kettle with brass tap, golden stream and cask."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_sky

K = "#201810"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class HomebrewTap(Project):
    """morning light in the brewhouse: a round copper kettle pours a golden stream into a stone jug beside a cask"""

    name, tag, org = "homebrew-tap", "fresh from the tap", "vidiko"
    says = "Homebrew formulae for VMAFx and the tools Vidiko builds on it."
    accent = "#c46228"
    ink = "#281610"
    sky8 = "37"
    sky16 = ("#c8e0f0", "#d0e0f0", "#d8e8e8", "#e8e8d8", "#f0e8c8", "#f8e0b8", "#f8d8a8")
    sky = ("#cae0f2", "#e8ead8", "#fad8aa")
    cloud = ("#fff8ee", "#f0e0d0")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#584840", "#403028", "#282018")
    deep = ("#5a4840", "#241c18")
    farw = 96
    tagw = 0.78
    namew = 0.85
    cuts = (22, 46, 65)
    seam = 65
    peak = -59
    mark = (46, -57)
    span = (18, 125)
    more = [(4, "grain", 1), (27, "paddle", 1), (52, "basket", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the flagstones: hearth, kettle and cask stand on them, see items_old"""

    def items_old(self, era, c, v):
        """grain sack, paddle on bucket and basket, then the copper kettle, jug and cask"""
        super().items_old(era, c, v)
        c.put(self.sp("kettle", era), 18, 1)

    def hero_new(self, v):
        """nothing behind the flagstones in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """fitted brewhouse flagstones in three courses"""
        return flagstones(x0, w)

    def front_new(self, v):
        """ground items, brick hearth, copper kettle, brass tap with stream, stone jug and cask"""
        return self.uses(v) + hearth() + copper_kettle() + tap_and_jug() + cask_on_trestle()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def flagstones(x0, w):
    """three courses of warm grey flagstones with mortar joints"""
    s = rect(x0, 0, w, 12, "url(#fs)") + rect(x0, 0, w, 0.8, K) + rect(x0, 0.8, w, 0.9, "#dcd4cc")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    joints = ""
    for y, offsets in ((4, (7, 18)), (8, (3, 14))):
        s += rect(x0, y, w, 0.8, "#6c645c") + rect(x0, y + 0.8, w, 0.7, "#d4ccc4")
        for idx in range(count):
            bx = start + 24 * idx
            joints += f"M{bx + offsets[0]} {y - 3.2}V{y}M{bx + offsets[1]} {y + 0.8}v3.2"
    return s + f'<path stroke="#6c645c" stroke-width=".8" d="{joints}"/>'


def hearth():
    """red-brick hearth with stone coping and small bright fire in its arched firebox"""
    s = box(21, -12.5, 50, 12.8, "url(#bk)", 0.4)
    joints = "M21.5-9h49M21.5-6h49M21.5-3h49" + "".join(
        f"M{x} -12v3M{x + 3} -9v3M{x} -6v3M{x + 3} -3v3" for x in range(25, 68, 6)
    )
    s += f'<path stroke="#682418" stroke-width=".6" fill="none" d="{joints}"/>'
    s += f'<path fill="{K}" d="M39 0V-6.5a6.5 6.5 0 0 1 13 0V0z"/>'
    s += '<path fill="#f06828" d="M41.5 0q-.5-5 4-7.5 4.5 2.5 4 7.5z"/>'
    s += '<path fill="#ffd438" d="M43 0q0-3.5 2.5-5.2 2.5 1.7 2.5 5.2z"/><circle cx="45.5" cy="-1.6" r="1.1" fill="#fffbe0"/>'
    return s + box(19, -14.2, 54, 2.2, "#c8c0b8", 0.5)


def copper_kettle():
    """big round copper brewing kettle with domed lid, rivet band and tall bent vapour pipe"""
    pipe = "M46-44V-54.5Q46-57 52-57T58.5-53V-41"
    s = f'<path fill="none" stroke="{K}" stroke-width="5.2" stroke-linecap="round" d="{pipe}"/>'
    s += f'<path fill="none" stroke="url(#cp)" stroke-width="3.4" stroke-linecap="round" d="{pipe}"/>'
    s += '<path fill="none" stroke="#ffd0a0" stroke-width=".9" stroke-linecap="round" d="M45.2-46v-8q0-2.4 5-2.6"/>'
    s += box(41, -45, 10, 3, "url(#br)", 0.6) + box(56, -42, 5, 3, "url(#br)", 0.5)
    body = "M31-14C20-16 20-38 31-42.5Q46-45.5 61-42.5C72-38 72-16 61-14z"
    s += f'<path fill="url(#cp)"{LINE} d="{body}"/>'
    s += '<path fill="none" stroke="#ffd8b0" stroke-width="1.8" stroke-linecap="round" opacity=".85" d="M26.5-33q1.5-6 7.5-8.2"/>'
    s += box(19, -24, 3, 5, "url(#ir)", 0.6) + box(23, -31, 46, 2.2, "url(#cp)", 0.6)
    s += box(21, -27, 50, 4, "url(#cp)", 0.8) + rect(22, -26.3, 48, 0.8, "#ffd0a0")
    for rx in range(25, 70, 6):
        s += f'<circle cx="{rx}" cy="-25" r="1.1" fill="#ffe898" stroke="{K}" stroke-width=".5"/>'
    return s


def tap_and_jug():
    """large brass tap low on the right side, clear golden stream and stoneware jug"""
    s = f'<path stroke="{K}" stroke-width="3.6" stroke-linecap="round" d="M78.2-15V-9.5"/>'
    s += '<path stroke="#ffd038" stroke-width="2" stroke-linecap="round" d="M78.2-15V-9.5"/>'
    s += '<path stroke="#fffbe0" stroke-width=".7" stroke-linecap="round" d="M77.7-14.8V-9.8"/>'
    s += box(68, -21, 4, 6, "url(#br)", 0.5)
    s += f'<path fill="url(#br)"{LINE} d="M72-20h6q2 0 2 2v3.5h-3.2V-17H72z"/>'
    s += box(74, -23, 2, 3, "url(#br)", 0.3) + box(72, -24.2, 6, 1.8, "#fff0a0", 0.6)
    s += f'<path fill="none" stroke="{K}" stroke-width="2.4" d="M83-8.2q3.2.5 3.2 2.6T83-3.2"/>'
    s += '<path fill="none" stroke="#b8b0a8" stroke-width="1.1" d="M83-8.2q3.2.5 3.2 2.6T83-3.2"/>'
    s += f'<path fill="url(#jg)"{LINE} d="M75.5-10h5.5v1.8c3.5 1 3.8 7 1.5 8.5h-8.5c-2.3-1.5-2-7.5 1.5-8.5z"/>'
    return s + f'<path fill="#9c6038"{LINE} d="M75.5-10h5.5v1.8q2.2.7 2.8 2.7H72.7q.6-2 2.8-2.7z"/>'


def cask_on_trestle():
    """horizontal wooden cask on a trestle with four iron hoops and its own small tap"""
    s = box(94, -9, 4, 9.2, "url(#wd)", 0.3) + box(115, -9, 4, 9.2, "url(#wd)", 0.3)
    s += box(92, -10.5, 27, 3, "url(#wd)", 0.5)
    cask = "M93-25h25q4.5 8 0 16H93q-4.5-8 0-16z"
    s += f'<path fill="url(#wd)"{LINE} d="{cask}"/>'
    s += '<path stroke="#6c3c1c" stroke-width=".7" fill="none" d="M90.5-19.5h30M90.5-14.5h30"/>'
    for hx in (94.5, 101.5, 110, 117):
        s += box(hx, -24.5, 2, 15, "url(#ir)", 0.3)
    s += box(105, -26.8, 2.2, 2, "#e0a870", 0.4)
    return s + box(121.5, -17.2, 3.2, 2, "url(#br)", 0.4) + box(122.5, -19, 1.5, 2, "#fff0a0", 0.3)


def brewhouse_wall():
    """pale brewhouse wall with morning arched windows, 96 wide and seamless"""
    s = '<g id="far">' + rect(0, -12, 96, 13, "url(#fw)") + rect(0, -13, 96, 1.2, "#faf2e4")
    for wx in (10, 42, 74):
        s += f'<path fill="#d2c2aa" d="M{wx}-1V-5a6.5 6.5 0 0 1 13 0V-1z"/>'
        s += f'<path fill="url(#fg)" d="M{wx + 1.8}-2V-5a4.7 4.7 0 0 1 9.4 0V-2z"/>'
        s += f'<path stroke="#d2c2aa" stroke-width="1.3" d="M{wx + 6.5}-9.5V-2M{wx + 1.8}-5h9.4"/>'
        s += rect(wx - 1, -2, 15, 1.4, "#faf2e4")
    return s + "</g>"


def grain_sack():
    """open burlap sack showing golden malted grain"""
    s = f'<g id="grain"><ellipse cx="6.5" cy="-7.8" rx="4.6" ry="2.2" fill="#f8c830"{LINE}/>'
    s += f'<path fill="url(#sk)"{LINE} d="M1.5-7h10l.8 7h-11.6z"/>'
    return s + box(1, -7.6, 11, 2, "#ebd098", 0.8) + "</g>"


def mash_paddle():
    """wooden mash paddle leaning on a staved bucket"""
    s = f'<g id="paddle"><path fill="url(#wd)"{LINE} d="M1-7h8l-.8 7H1.8z"/>'
    s += '<path stroke="#505860" stroke-width="1.1" d="M1.2-5.5h7.6M1.6-2h6.8"/>'
    s += f'<path stroke="{K}" stroke-width="2.4" stroke-linecap="round" d="M2.5-14L7.8-6"/>'
    s += '<path stroke="#e0a468" stroke-width="1.2" stroke-linecap="round" d="M2.5-14L7.8-6"/>'
    return s + box(7, -6.2, 4, 6.2, "#e0a468", 0.6) + "</g>"


def malt_basket():
    """woven willow basket with two handles"""
    s = f'<g id="basket"><path fill="url(#sk)"{LINE} d="M1.5-7h11L11 0H3z"/>'
    s += '<path stroke="#8c5828" stroke-width=".7" d="M2.2-4.5h9.6M2.8-2.2h8.4"/>'
    return s + box(1, -8.2, 12, 1.8, "#ebd098", 0.7) + "</g>"


DEFS = (
    grad("cp", (0, "#f69c62"), (0.5, "#cc5e2c"), (1, "#863416"), x2=1, y2=0.6)
    + grad("br", (0, "#fff09e"), (0.5, "#e6ad36"), (1, "#9e6c18"))
    + grad("bk", (0, "#c2523a"), (1, "#7c2c1c"))
    + grad("wd", (0, "#da985c"), (1, "#884e26"))
    + grad("sk", (0, "#e6c484"), (1, "#b48848"))
    + grad("jg", (0, "#dcd4ca"), (1, "#948c84"), x2=1, y2=0)
    + grad("ir", (0, "#8c949e"), (1, "#485058"))
    + grad("fs", (0, "#b4aca4"), (1, "#8c847c"))
    + grad("fw", (0, "#ece0ca"), (1, "#dfd0b6"))
    + grad("fg", (0, "#daf0fc"), (1, "#f4f6ea"))
    + brewhouse_wall()
    + grain_sack()
    + mash_paddle()
    + malt_basket()
)


def sign():
    """right half of the sign in 32 units: copper kettle with rivet band, brass tap and golden drop"""
    d, b = sign_sky("#c8e0f2", "#fae0b6")
    d += fade("sc", "#f69c62", "#8c3618") + fade("sb", "#fff09e", "#a8721a") + fade("sh", "#c2523a", "#782818")
    b += rect(14, 25, 31, 20, "#9e968e") + rect(14, 25, 31, 1.1, "#dcd4cc")
    b += f'<path fill="none" stroke="{K}" stroke-width="3.2" stroke-linecap="round" d="M14.5 7V3.2H19V5.5"/>'
    b += '<path fill="none" stroke="url(#sc)" stroke-width="1.8" stroke-linecap="round" d="M14.5 7V3.2H19V5.5"/>'
    b += box(14, 22, 8, 3.2, "url(#sh)", 0.4)
    b += f'<path fill="url(#sc)"{LINE} d="M14 7.5Q24 7.8 24 15T14 22.2z"/>'
    b += box(14, 13, 10.5, 3, "url(#sc)", 0.5)
    b += f'<circle cx="19" cy="14.5" r=".9" fill="#fff8d8" stroke="{K}" stroke-width=".4"/>'
    b += box(23, 16, 4, 2.2, "url(#sb)", 0.4) + box(24, 14.2, 2.6, 1.8, "#fff0a0", 0.3)
    return d, b + f'<circle cx="25.8" cy="21.5" r="1.4" fill="#ffd030"{LINE}/>'


LOOK = HomebrewTap()
