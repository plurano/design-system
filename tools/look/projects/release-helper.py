"""release-helper: plugins packed, signed and released. Hero = packing bench under wooden arch, strapped crate and three equal parcels."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_sky

K = "#281818"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class ReleaseHelper(Project):
    """bright forenoon on the loading dock: arch with strap rollers, sealed crate and three identical parcels"""

    name, tag, org = "release-helper", "packed, signed, released", "jellysin"
    says = "Build and release helper for JellySin plugins."
    accent = "#2c7c50"
    ink = "#241812"
    sky8 = "37"
    sky16 = ("#d8e8f8", "#e0e8f8", "#e8f0f0", "#f0f0e8", "#f8f0d8", "#f8e8d0", "#f8e8c0")
    sky = ("#d6e8f8", "#eef2ea", "#faead0")
    cloud = ("#ffffff", "#e8eef6")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#684028", "#482818", "#281810")
    deep = ("#6c442c", "#24160e")
    farw = 48
    tagw = 0.78
    namew = 0.84
    cuts = (26, 50, 70)
    seam = 70
    peak = -58
    mark = (55, -57)
    span = (-36, 125)
    items = [(-44, "basket", 1), (-23, "spool", 2), (1, "scale", 1)]
    more = [(10, "spool", 1), (36, "basket", 2), (58, "scale", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the floorboards: bench and arch stand on them, see items_old"""

    def items_old(self, era, c, v):
        """basket, spool and scale, then packing bench under arch and stack of parcels"""
        super().items_old(era, c, v)
        c.put(self.sp("bench", era), 0, 1)

    def hero_new(self, v):
        """nothing behind the floorboards in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """sunlit wooden boards of the dock"""
        return floorboards(x0, w)

    def front_new(self, v):
        """ground items, wooden arch with rollers, strapped crate with seal and three equal parcels"""
        return self.uses(v) + wooden_arch() + middle_crate() + packing_bench() + parcel_stack()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def floorboards(x0, w):
    """three courses of dock floorboards with joints and nails"""
    s = rect(x0, 0, w, 12, "url(#fl)")
    start = int(x0 // 24) * 24 - 24
    for y, joint in ((0, 7), (4, 18), (8, 11)):
        s += rect(x0, y, w, 0.8, "#e0a870") + rect(x0, y + 3.2, w, 0.8, "#60341c")
        joints = "".join(f"M{x + joint} {y}v3.2" for x in range(start, int(x0 + w) + 24, 24))
        s += f'<path stroke="#60341c" stroke-width=".8" d="{joints}"/>'
    return s


def wooden_arch():
    """tall wooden arch with knee braces and two overhead green strap rollers"""
    s = f'<path fill="#7c4424"{LINE} d="M32 -43l6-6h3l-9 9zM78 -43l-6-6h-3l9 9z"/>'
    for x in (26, 78):
        s += box(x, -49, 6, 34, "url(#wp)")
        s += rect(x + 0.9, -48, 1, 32, "#f0bc84", ' opacity=".7"')
        s += f'<path stroke="#6c3820" stroke-width=".7" d="M{x + 3.2} -44v5M{x + 3.2} -34v5M{x + 3.2} -24v4"/>'
    s += f'<path fill="url(#wd)"{LINE} d="M24 -48v-5q16-3.5 31-3.5T86 -53v5z"/>'
    s += '<path fill="none" stroke="#f4c48c" stroke-width=".9" d="M25.2 -52.3q15.5-3.2 29.8-3.2t29.8 3.2"/>'
    for x in (27, 79):
        s += box(x, -53, 4, 6, "url(#ir)", 0.4) + f'<circle cx="{x + 2}" cy="-50" r=".8" fill="#e4e8f0"/>'
    for rx in (42, 61):
        s += box(rx + 2, -49, 4, 3, "url(#ir)", 0.3)
        s += box(rx, -47, 8, 5, "url(#sg)", 1.4) + box(rx + 2.8, -46, 2.4, 3, "url(#wd)", 0.5)
    return s


def packing_bench():
    """heavy timber packing bench supporting the arch and crate"""
    s = box(26, -11, 5, 12, "url(#wp)") + box(79, -11, 5, 12, "url(#wp)") + box(31, -5, 48, 2.2, "#7c4424")
    s += box(22, -15, 66, 4, "url(#wd)") + rect(23, -14.2, 64, 0.8, "#f4c48c")
    return s + box(23, -14.2, 3, 2.4, "url(#ir)", 0.3) + box(84, -14.2, 3, 2.4, "url(#ir)", 0.3)


def middle_crate():
    """crate in the middle with two straps from the overhead rollers and round lead seal"""
    s = box(44.8, -42.5, 2.4, 7.5, "url(#sg)", 0.2) + box(62.8, -42.5, 2.4, 7.5, "url(#sg)", 0.2)
    s += box(40, -36, 30, 21, "url(#cr)", 0.6)
    s += '<path stroke="#986434" stroke-width=".7" d="M43 -30h24M43 -24h24M43 -19h24"/>'
    s += box(40, -36, 3, 21, "url(#cr)", 0.4) + box(67, -36, 3, 21, "url(#cr)", 0.4)
    s += box(44.8, -36, 2.4, 21, "url(#sg)", 0.2) + box(62.8, -36, 2.4, 21, "url(#sg)", 0.2)
    cross = "M42 -34.8L68 -16.2M68 -34.8L42 -16.2"
    s += f'<path stroke="{K}" stroke-width="3.6" stroke-linecap="round" d="{cross}"/>'
    s += f'<path stroke="#38945c" stroke-width="2" stroke-linecap="round" d="{cross}"/>'
    s += '<path stroke="#c83830" stroke-width="1.3" d="M55 -25.5v3.5"/>'
    s += (
        dot(55, -21, 3.4, "url(#ld)")
        + '<circle cx="55" cy="-21" r="1.7" fill="none" stroke="#586478" stroke-width=".7"/>'
    )
    return s + '<circle cx="53.9" cy="-22.1" r=".8" fill="#eef4fc"/>'


def parcel_stack():
    """neat stack of three equal finished parcels, each with the same strap cross and seal"""
    s = box(93, -2, 28, 3, "#7c4424", 0.4)
    for top in (-12, -22, -32):
        s += box(95, top, 24, 10, "url(#cr)", 0.6)
        s += f'<path stroke="#986434" stroke-width=".6" d="M96 {top + 5}h22"/>'
        s += box(105.9, top, 2.2, 10, "url(#sg)", 0.2) + box(95, top + 3.9, 24, 2.2, "url(#sg)", 0.2)
        s += f'<path stroke="#c83830" stroke-width="1.1" d="M107 {top + 3.2}v1.8"/>'
        s += dot(107, top + 6, 2.1, "url(#ld)") + f'<circle cx="106.4" cy="{top + 5.4}" r=".55" fill="#eef4fc"/>'
    return s


def dock_wall():
    """low pale wall of the loading dock, 48 wide and seamless; it ends below the text of every shape"""
    s = '<g id="far"><path fill="url(#wl)" d="M0 1V-14H48V1z"/><path fill="#d4c4ac" d="M0-15H48v2H0z"/>'
    return s + '<path stroke="#ded0ba" stroke-width=".8" d="M10-8h7M34-8h7M2-2h7"/></g>'


def wool_basket():
    """wicker basket heaped with wood wool"""
    s = '<g id="basket">'
    s += f'<path fill="#f0d888"{LINE} d="M2 -7q1-3.5 5-3.2 3.5-.3 5 3.2z"/>'
    s += '<path fill="none" stroke="#c89c40" stroke-width=".8" stroke-linecap="round" d="M4-8.4q1.5-1 3 0M7.5-8.8q1.5-.8 2.5.4"/>'
    s += f'<path fill="url(#wd)"{LINE} d="M1 -7h12L11.2 0H2.8z"/>'
    return s + '<path stroke="#784020" stroke-width=".7" d="M2 -4.6h10M2.5 -2.3h9"/></g>'


def strap_spool():
    """spool of green packing strap"""
    s = '<g id="spool">' + box(1, -9, 2.2, 9.4, "url(#wd)", 0.4) + box(7, -9, 2.2, 9.4, "url(#wd)", 0.4)
    s += box(3.2, -8, 3.8, 7.4, "url(#sg)", 0.3)
    return (
        s
        + f'<path fill="none" stroke="{K}" stroke-width="2" stroke-linecap="round" d="M8.5 -.6h2.6"/>'
        + '<path fill="none" stroke="#38945c" stroke-width="1" stroke-linecap="round" d="M8.5 -.6h2.6"/></g>'
    )


def platform_scale():
    """small platform scale with upright dial"""
    s = '<g id="scale">' + box(10, -11, 2, 8.5, "url(#ir)", 0.3)
    s += (
        dot(10.5, -11.5, 2.4, "#f4f6fa")
        + '<path stroke="#c83830" stroke-width=".8" stroke-linecap="round" d="M10.5 -11.5l1-1.3"/>'
    )
    return s + box(1, -3, 12, 3.4, "url(#ir)", 0.5) + rect(2, -2.5, 7.5, 0.8, "#dce2ec") + "</g>"


DEFS = (
    grad("wd", (0, "#de9c64"), (1, "#8c4e2c"))
    + grad("wp", (0, "#c8804a"), (0.5, "#a45e34"), (1, "#743e20"), x2=1, y2=0)
    + grad("cr", (0, "#f2ce96"), (0.5, "#d8a060"), (1, "#a46c38"))
    + grad("sg", (0, "#54b474"), (1, "#246c44"))
    + grad("ld", (0, "#dce4f2"), (0.5, "#98a4b8"), (1, "#586274"))
    + grad("ir", (0, "#9c9eae"), (1, "#4e5060"))
    + grad("fl", (0, "#c4844c"), (1, "#8e5430"))
    + grad("wl", (0, "#f4e8d4"), (1, "#e8d8c0"))
    + dock_wall()
    + wool_basket()
    + strap_spool()
    + platform_scale()
)


def sign():
    """right half of the sign in 32 units: crate with strap cross and lead seal under wooden arch"""
    d, b = sign_sky("#d8e8f8", "#faecd0")
    d += (
        fade("sw", "#de9c64", "#884a28")
        + fade("sc", "#f2ce96", "#a87038")
        + fade("st", "#54b474", "#246c44")
        + fade("sl", "#dce4f2", "#5c6678")
    )
    b += rect(14, 24, 31, 21, "#8e5430") + rect(14, 24, 31, 1.1, "#e0a870")
    b += box(4, 21, 24, 3, "url(#sw)", 0.5) + box(24, 6, 3, 15, "url(#sw)", 0.4)
    b += f'<path fill="url(#sw)"{LINE} d="M5 7V5q5-2.2 11-2.2T27 5v2z"/>'
    b += box(19, 7, 2.2, 3.5, "url(#st)", 0.2)
    b += box(9, 10, 14, 11, "url(#sc)", 0.5)
    b += box(15, 10, 2, 11, "url(#st)", 0.2) + box(9, 14, 14, 2, "url(#st)", 0.2)
    b += dot(16, 16, 2.4, "url(#sl)") + '<circle cx="16.5" cy="15.5" r=".6" fill="#eef4fc"/>'
    return d, b


LOOK = ReleaseHelper()
