"""plugin-trakt: watching kept and counted. Hero = brass and red magic lantern, screen with moon over hills, bead frame."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#201028"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class PluginTrakt(Project):
    """early evening on a meadow path: magic lantern projecting a moon over hills, bead frame counting views"""

    name, tag, org = "plugin-trakt", "keeps track of watching", "jellysin"
    says = "Trakt integration for Jellyfin 12: watched history, ratings and lists."
    accent = "#c83838"
    ink = "#141430"
    sky8 = "32"
    sky16 = ("#7088d8", "#8098e0", "#98a8e0", "#b0b0e0", "#d0b8d8", "#e8b8c8", "#f8c8b8")
    sky = ("#728ad8", "#b8b2e0", "#f6c4b8")
    cloud = ("#f8eef6", "#d4c8e4")
    clouds = [(116, -54), (-114, -50), (-174, -60), (156, -46), (212, -58), (-220, -44), (266, -50)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#483848", "#302838", "#201828")
    deep = ("#4a3848", "#1c1424")
    farw = 96
    tagw = 0.78
    namew = 0.84
    cuts = (22, 46, 65)
    seam = 65
    peak = -58
    mark = (40, -56)
    span = (-34, 125)
    items = [(-42, "blanket", 2), (-21, "stool", 1), (-1, "slides", 1)]
    more = [(8, "stool", 1), (32, "blanket", 2), (54, "slides", 1)]
    more_w = 76

    def hero_old(self, era, c, v):
        """nothing behind the meadow: the lantern stands on it, see items_old"""

    def items_old(self, era, c, v):
        """blanket, stool and slide box, then the magic lantern, screen and bead frame"""
        super().items_old(era, c, v)
        c.put(self.sp("lantern", era), 0, 1)

    def hero_new(self, v):
        """nothing behind the meadow in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """evening meadow with a short sandy path"""
        return meadow_path(x0, w)

    def front_new(self, v):
        """ground items, light cone, screen on post, lantern on stand and bead frame"""
        return self.uses(v) + light_cone() + screen_post() + lantern_stand() + magic_lantern() + bead_frame()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def meadow_path(x0, w):
    """meadow turf with a short trodden sandy path and pebbles"""
    s = rect(x0, 0, w, 12, "url(#mg)") + rect(x0, 0, w, 1.4, "#7cc05c") + rect(x0, 3, w, 5, "url(#mp)")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 2
    for idx in range(count):
        base = start + 24 * idx
        for dx, y in ((3, 5.2), (10, 6.4), (16, 4.4), (21, 6.1)):
            s += f'<ellipse cx="{base + dx}" cy="{y}" rx="1.2" ry=".55" fill="#9c744c"/>'
    return s + rect(x0, 10.6, w, 1.4, "#285034")


def lantern_stand():
    """sturdy wooden stand with brass corner plates and lower shelf"""
    s = box(21, -14, 5, 15, "url(#wp)") + box(55, -14, 5, 15, "url(#wp)")
    s += box(25, -6, 31, 3, "#784024") + box(32, -8, 10, 2, "#a8e8f0", 0.4)
    s += box(18, -18, 46, 4, "url(#wd)") + rect(19, -17.2, 44, 0.8, "#f0b478")
    return s + rect(18.8, -17, 3, 2, "#e8b440") + rect(60.2, -17, 3, 2, "#e8b440")


def magic_lantern():
    """brass and red enamel magic lantern with chimney, half-pushed glass slide and front lens"""
    s = box(17, -35, 5, 7, "url(#br)", 1) + box(25, -20, 28, 3, "url(#br)", 0.8)
    s += box(34, -52, 9, 7, "url(#ir)", 0.5)
    s += f'<path fill="url(#br)"{LINE} d="M32 -52q2-3.5 6.5-3.5T45 -52z"/>'
    s += box(32, -46, 13, 3, "url(#br)", 0.8)
    s += box(22, -44, 33, 25, "url(#re)", 4)
    s += rect(25, -42.8, 26, 1.3, "#ff9080", ' opacity=".7"')
    s += box(24, -43, 3, 23, "url(#br)", 0.6) + box(51, -43, 3, 23, "url(#br)", 0.6)
    s += dot(38.5, -31.5, 5.2, "url(#br)") + dot(38.5, -31.5, 3.2, "#ffe888")
    s += '<circle cx="37.4" cy="-32.6" r="1" fill="#fffbe8"/>'
    s += box(56, -49, 5, 13, "url(#wd)", 0.5) + rect(57, -47.5, 3, 9.5, "#a8eef8")
    s += '<path stroke="#fff" stroke-width=".7" d="M57.5 -46.8l2 3"/>'
    s += box(55, -40, 6, 17, "url(#br)", 0.8) + box(61, -37, 8, 11, "url(#ir)", 0.6)
    s += '<path stroke="#201028" stroke-width=".8" d="M63.5 -36.5v10M66.5 -36.5v10"/>'
    s += dot(65.5, -24.5, 1.8, "url(#br)")
    s += f'<path fill="url(#br)"{LINE} d="M69 -39h6q2.2 0 2.2 2.5v11q0 2.5-2.2 2.5h-6z"/>'
    s += f'<ellipse cx="76" cy="-31" rx="1.6" ry="6.2" fill="url(#gl)"{LINE}/>'
    return s + '<path fill="none" stroke="#fff" stroke-width=".8" stroke-linecap="round" d="M75.5 -35.2v3.5"/>'


def light_cone():
    """soft warm light cone from the front lens onto the white screen"""
    return '<path fill="url(#lc)" d="M77 -36.5L87 -43v24L77 -25.5z"/>'


def screen_post():
    """small white screen on a wooden post showing a plain moon over hills"""
    s = box(93, -18, 3, 19, "url(#wp)", 0.4) + box(89, -2, 11, 3, "url(#wd)")
    s += box(86, -44, 16, 26, "#faf4ec", 0.8)
    s += rect(88, -41.5, 12, 19.5, "#3c548c")
    s += '<circle cx="92" cy="-35.5" r="2.3" fill="#fff2a6"/>'
    s += '<path fill="#387448" d="M88 -22v-3.5q2.5-2.5 5-.5t7-1v5z"/>'
    s += '<path fill="none" stroke="#64a468" stroke-width=".6" d="M88 -25.5q2.5-2.5 5-.5t7-1"/>'
    return s + box(85, -46, 18, 2.2, "url(#wd)", 0.6) + box(85, -19, 18, 2.2, "url(#wd)", 0.6)


def bead_frame():
    """wooden bead frame with three rows, most beads pushed to the left side"""
    s = box(107, -6, 4, 7, "url(#wp)") + box(119, -6, 4, 7, "url(#wp)")
    s += box(106, -34, 3, 29, "url(#wd)") + box(121, -34, 3, 29, "url(#wd)")
    s += box(106, -35, 18, 3, "url(#wd)") + box(106, -8, 18, 3, "url(#wd)")
    rows = (
        (-27, "url(#re)", (109.2, 111.4, 113.6, 115.8, 118.8)),
        (-20, "url(#br)", (109.2, 111.4, 113.6, 115.8, 118.0)),
        (-13, "url(#re)", (109.2, 111.4, 113.6, 118.8)),
    )
    for ry, fill, cols in rows:
        s += f'<path stroke="{K}" stroke-width="1.6" d="M109 {ry}h12"/>'
        s += f'<path stroke="#d8a038" stroke-width=".8" d="M109 {ry - 0.2}h12"/>'
        for bx in cols:
            s += box(bx, ry - 2.1, 2.1, 4.2, fill, 0.9)
    return s


def dusk_village():
    """pale village roofs and dusk trees, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-6Q24-10 48-6T96-6V1z"/>'
    roofs = "M10-3v-5l5-3 5 3v5zM23-3v-6l4-3 4 3v6zM58-3v-5l6-3 6 3v5zM73-3v-5l4-3 4 3v5z"
    s += f'<path fill="#9494c4" d="{roofs}"/>'
    for tx, ty in ((6.5, -9), (38.5, -10.5), (46.5, -8.5), (88.5, -9.5)):
        s += f'<circle cx="{tx}" cy="{ty}" r="3.4" fill="#8888bc"/>'
    return s + "</g>"


def slide_box():
    """open wooden box with upright glass slides"""
    s = '<g id="slides">' + box(1, -11, 3, 7, "#784024", 0.5)
    for sx in (5, 7.6, 10.2):
        s += box(sx, -10, 2.2, 5, "#a8eef8", 0.3)
    return s + box(2, -6, 11, 6.4, "url(#wd)", 0.6) + rect(6, -4, 3, 1.8, "#e8b440") + "</g>"


def small_stool():
    """small wooden stool"""
    s = '<g id="stool">' + box(2, -7, 2.2, 7.4, "url(#wp)", 0.3) + box(7.8, -7, 2.2, 7.4, "url(#wp)", 0.3)
    return s + box(3.5, -4, 5, 1.8, "#784024", 0.3) + box(1, -10, 10, 3, "url(#wd)", 0.8) + "</g>"


def folded_blanket():
    """neatly folded striped blanket"""
    s = '<g id="blanket">' + box(1, -4, 12, 4.4, "#902430", 1) + rect(2, -2.2, 10, 1, "#f0d898")
    return s + box(2, -7, 10, 3.6, "url(#re)", 1) + rect(3, -5.4, 8, 1, "#ffe888") + "</g>"


DEFS = (
    grad("wd", (0, "#dc945c"), (1, "#8c4c2c"))
    + grad("wp", (0, "#c07844"), (0.5, "#9c5830"), (1, "#6c381c"), x2=1, y2=0)
    + grad("re", (0, "#f06858"), (0.5, "#c83838"), (1, "#841c28"))
    + grad("br", (0, "#ffe898"), (0.5, "#e0a838"), (1, "#98681c"))
    + grad("ir", (0, "#9898b0"), (1, "#484860"))
    + grad("gl", (0, "#e8fcff"), (1, "#68c0d8"))
    + grad("mg", (0, "#5c9c58"), (1, "#30643c"))
    + grad("mp", (0, "#e8d098"), (1, "#b89460"))
    + grad("fh", (0, "#b8acd8"), (1, "#d8c4dc"))
    + grad("lc", (0, "#fff2a888"), (1, "#fff6d018"), x1=0, y1=0, x2=1, y2=0)
    + dusk_village()
    + slide_box()
    + small_stool()
    + folded_blanket()
)


def sign():
    """right half of the sign in 32 units: magic lantern with chimney, glass slide and front lens"""
    d, b = sign_sky("#7890dc", "#ecc0c8")
    d += (
        fade("sr", "#f06858", "#882028")
        + fade("sb", "#ffe898", "#9c681c")
        + fade("sw", "#dc945c", "#844828")
        + fade("si", "#9898b0", "#484860")
    )
    b += sign_cloud(23, 4.5) + rect(14, 24, 31, 21, "#386840") + rect(14, 24, 31, 1.2, "#68a858")
    b += box(6, 21, 18, 3, "url(#sw)", 0.5)
    b += box(11, 5, 6, 6, "url(#si)", 0.4) + box(10, 3, 8, 3, "url(#sb)", 0.8) + box(10, 9, 8, 2, "url(#sb)", 0.4)
    b += box(7, 11, 13, 10, "url(#sr)", 1.5) + box(18, 11.4, 2, 9.2, "url(#sb)", 0.4)
    b += dot(13.5, 16, 2.5, "#ffe888")
    b += box(20, 8, 3, 6, "#a8eef8", 0.4) + box(20, 12, 3, 8, "url(#sb)", 0.5)
    b += box(23, 11, 4, 9, "url(#sb)", 0.8) + f'<ellipse cx="27" cy="15.5" rx="1" ry="3.2" fill="#c8f6ff"{LINE}/>'
    return d, b


LOOK = PluginTrakt()
