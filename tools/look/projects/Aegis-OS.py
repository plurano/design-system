"""Aegis-OS: image-based Linux. Hero = riveted steel shield and coastal lighthouse over a rocky bay."""

from functools import partial

from stage import block, grad, poly, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#0b1c30"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)
GULLS = ((113, -38), (120, -44))


class AegisOS(Project):
    """brisk clear day over a rocky bay: a riveted steel shield guards the headland beside a shining stone lighthouse"""

    name, tag, org = "Aegis-OS", "image-based Linux", "tekmora"
    says = "Explore the Rust shell and Linux image definitions of Aegis OS."
    accent = "#2563eb"
    ink = "#0b1e34"
    sky8 = "31"
    sky16 = ("#68a8e0", "#78b8e8", "#90c8f0", "#a8d8f0", "#c0e0f0", "#d8e8e8", "#f0e8d8")
    sky = ("#6eb0e4", "#aed8f0", "#eef0dc")
    cloud = ("#ffffff", "#d4e6f4")
    clouds = [(114, -52), (-114, -50), (-172, -60), (158, -47), (212, -58), (-216, -44), (266, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("1C", "0C")
    deep16 = ("#205878", "#184060", "#102840")
    deep = ("#215a78", "#0e263e")
    farw = 96
    tagw = 0.80
    namew = 0.82
    cuts = (26, 49, 72)
    seam = 72
    peak = -58
    mark = (55, -57)
    span = (0, 125)
    items = [(1, "skerry", 2)]
    more = [(5, "skerry", 2), (32, "buoy", 1), (56, "marker", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the bay swells: rocky headlands, shield and lighthouse stand in front"""

    def items_old(self, era, c, v):
        """sea rocks and channel buoys, then the headland shield bastion and lighthouse"""
        super().items_old(era, c, v)
        c.put(self.sp("bastion", era), 16, 4)

    def hero_new(self, v):
        """nothing behind the bay water in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """foaming coastal bay swells rolling across submerged reef shelves"""
        return rocky_bay_water(x0, w)

    def front_new(self, v):
        """bay rocks, basalt headlands, causeway, monumental steel shield and lighthouse beacon"""
        s = self.uses(v) + headlands_and_causeway() + steel_shield() + lighthouse_tower()
        return s + lantern_and_beams() + bay_gulls(v)

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def rocky_bay_water(x0, w):
    """three courses of deep bay swells with whitecap surf and reef shimmer"""
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    crest1 = f"M{start} 1.1" + "".join("q6-1.2 12 0t12 0" for _ in range(count)) + f"V12.5H{start}z"
    crest2 = f"M{start} 4.6" + "".join("q6-1 12 0t12 0" for _ in range(count)) + f"V12.5H{start}z"
    s = rect(x0, 0, w, 12, "#d8f6f8") + f'<path fill="url(#wa)" d="{crest1}"/><path fill="url(#wb)" d="{crest2}"/>'
    foam = "".join(
        f"M{start + 24 * idx + dx} {dy}h{ln}"
        for idx in range(count)
        for dx, dy, ln in ((3, 2.8, 5), (15, 3.4, 4), (8, 7.4, 6), (19, 9.6, 4))
    )
    return s + f'<path stroke="#e8ffff" stroke-width=".65" stroke-linecap="round" opacity=".75" d="{foam}"/>'


def headlands_and_causeway():
    """faceted basalt promontories, arched stone causeway and breaking white surf"""
    s = poly("M64 1V-9h18V1h-4v-3.5a5 4.2 0 0 0-10 0V1z", "url(#gr)", LINE)
    s += rect(64.5, -8.5, 17, 0.9, "#dce6f0")
    s += poly("M17 2.5L22-7l7-3h31l7 4 3 8.5z", "url(#rk)", LINE)
    s += poly("M22-7l7-3h31l4 2.3H25z", "#64788e")
    s += box(26, -10, 36, 4.5, "url(#gr)", 0.5) + rect(27, -9.3, 34, 0.8, "#e6eef6")
    s += poly("M77 2.8L81-11l6-4h23l7 6 4 11.8z", "url(#rk)", LINE)
    s += poly("M81-11l6-4h23l4 3.4H84z", "#64788e")
    facets = "M25-6l4 7M46-5l3 6M85-10l-3 11M104-11l5 12"
    s += f'<path stroke="#1c2c3e" stroke-width=".85" fill="none" d="{facets}"/>'
    surf = "M16 2.6q5-1.5 10-.2t11 0 11-.3 11 .3 10-.2M76 2.8q6-1.6 12-.2t12 .2 11-.3 10 .3"
    return s + f'<path fill="none" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" d="{surf}"/>'


def steel_shield():
    """monumental riveted heater shield of brushed marine steel with cross ribs and sapphire-gold boss"""
    outer = "M26-46Q44-49.2 62-46V-27C62-16.2 53.2-9.5 44-5.5 34.8-9.5 26-16.2 26-27z"
    inner = "M29.4-43.2Q44-45.8 58.6-43.2V-27.2C58.6-18.4 51.4-12.6 44-9.1 36.6-12.6 29.4-18.4 29.4-27.2z"
    s = poly(outer, "url(#rm)", LINE) + poly(inner, "url(#sh)", LINE)
    s += '<path fill="#ffffff" opacity=".28" d="M30-43l11-1.4v16.4H30z"/>'
    s += f'<path fill="url(#rm)"{LINE} d="M42.4-44.8h3.2v35.4h-3.2zM29.6-29.8h28.8v3.2H29.6z"/>'
    rivets = (
        (28, -44),
        (36, -45.6),
        (52, -45.6),
        (60, -44),
        (28, -34),
        (60, -34),
        (29.2, -23),
        (58.8, -23),
        (34.5, -14.5),
        (53.5, -14.5),
        (44, -7.6),
    )
    s += "".join(
        f'<circle cx="{rx}" cy="{ry}" r=".75" fill="#f0f6fc" stroke="{K}" stroke-width=".45"/>'
        for rx, ry in rivets
    )
    s += dot(44, -28.2, 5.4, "url(#br)") + dot(44, -28.2, 3.4, "url(#az)")
    return s + '<path fill="#e0f2fe" d="M44-30.6l2.1 2.4-2.1 2.4-2.1-2.4z"/>'


def lighthouse_tower():
    """tapered ashlar stone lighthouse with navy storm band, casement windows and oak door"""
    s = poly("M84-14L86.6-45h14.8L104-14z", "url(#tw)", LINE)
    s += poly("M85.4-27L86-34h16l.6 7z", "url(#nb)", LINE)
    s += poly("M97.8-45h3.6L104-14h-4.2z", "#7c90a8", ' opacity=".35"')
    courses = "M85-20h18M86.2-39h15.6"
    s += f'<path stroke="#98a8bc" stroke-width=".7" d="{courses}"/>'
    s += poly("M91.4-14v-5.2a2.6 2.6 0 0 1 5.2 0V-14z", "url(#wd)", LINE)
    s += box(92.6, -32.2, 2.8, 3.8, "#fef08a", 0.4) + box(92.6, -42.2, 2.8, 3.6, "#fef08a", 0.4)
    s += box(83.5, -47.4, 21, 2.6, "url(#gr)", 0.5)
    rails = "M84-47.4v-2.2h20v2.2M89-49.6v2.2M94-49.6v2.2M99-49.6v2.2"
    return s + f'<path fill="none" stroke="{K}" stroke-width=".75" d="{rails}"/>'


def lantern_and_beams():
    """glazed Fresnel lantern room, copper cupola dome and warm sweeping beacon beams"""
    s = '<path fill="url(#bl)" d="M87-51.5L63-46.5v5.5l24-8.5z"/>'
    s += '<path fill="url(#bm)" d="M101-51.5L124-56.2v10.5l-23-4.2z"/>'
    s += box(87, -53.8, 14, 6.4, "url(#gl)", 0.4)
    s += '<circle cx="94" cy="-50.6" r="2.9" fill="#fffbeb"/><circle cx="94" cy="-50.6" r="1.7" fill="#fbbf24"/>'
    mullions = "M90.5-53.8v6.4M94-53.8v6.4M97.5-53.8v6.4"
    s += f'<path stroke="{K}" stroke-width=".75" d="{mullions}"/>'
    s += poly("M85.8-53.8Q94-58.4 102.2-53.8z", "url(#cp)", LINE)
    return s + dot(94, -57.2, 1, "url(#br)")


def bay_gulls(v):
    """two crisp white sea-gulls wheeling above the eastern bay"""
    return "".join(
        f'<path fill="none" stroke="#ffffff" stroke-width="1.1" stroke-linecap="round" '
        f'd="M{gx} {gy}q2.2-1.8 4 .6 1.8-2.4 4-.6"/>'
        for gx, gy in GULLS
        if gx + 8 < v.right
    )


def headlands_far():
    """distant misty bay headlands and sea stacks on the horizon, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-4Q14-8 28-5T54-3 78-7 96-4V1z"/>'
    s += '<path fill="#96b8d2" d="M33 0l2-5 3 1 2 4zM83 0l1.5-6 2.5 6z"/>'
    return s + '<path stroke="#d8eef8" stroke-width=".7" d="M0-.4h96"/></g>'


def bay_skerry():
    """jagged sea-rock skerry ringed with white surf"""
    s = '<g id="skerry">' + poly("M1 0l2.5-5.5 3.5-1.5 3 3 2.5 4z", "url(#rk)", LINE)
    return (
        s
        + '<path fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" d="M.6 0q6-1.2 12.4 0"/></g>'
    )


def channel_buoy():
    """floating steel bell-buoy with a golden beacon cap"""
    s = '<g id="buoy">' + poly("M1.5 0l1.5-6h4l1.5 6z", "url(#az)", LINE)
    s += rect(2.4, -3.6, 4.2, 1.4, "#f8fafc") + rect(4.4, -9.5, 1.2, 3.5, K)
    return s + dot(5, -10.2, 1.3, "url(#br)") + "</g>"


def stone_marker():
    """coastal granite daymark cairn with a blue band"""
    s = '<g id="marker">' + poly("M1 0l1.5-8.5h4L8 0z", "url(#gr)", LINE)
    return s + rect(2.1, -5.8, 4.8, 1.8, "#2563eb") + "</g>"


DEFS = (
    grad("rm", (0, "#f0f6fc"), (0.5, "#94a8be"), (1, "#52667c"))
    + grad("sh", (0, "#d8e6f4"), (0.5, "#7e96b0"), (1, "#445870"), x2=1)
    + grad("tw", (0, "#ffffff"), (0.65, "#e2eaf2"), (1, "#a8b8cc"), x2=1, y2=0)
    + grad("nb", (0, "#3b6698"), (1, "#1c385c"), x2=1, y2=0)
    + grad("az", (0, "#60a5fa"), (1, "#1d4ed8"))
    + grad("br", (0, "#fff3a8"), (0.55, "#e2a834"), (1, "#966018"))
    + grad("cp", (0, "#f4925c"), (1, "#9a3e20"))
    + grad("gr", (0, "#c8d4e0"), (1, "#78889a"))
    + grad("rk", (0, "#506276"), (1, "#243242"))
    + grad("wd", (0, "#c68452"), (1, "#784424"))
    + grad("gl", (0, "#fef9c3"), (1, "#38bdf8"))
    + grad("wa", (0, "#46a0be"), (0.6, "#287898"), (1, "#1c5a78"))
    + grad("wb", (0, "#267292"), (1, "#174662"))
    + grad("fh", (0, "#94b8d4"), (1, "#c2dce8"))
    + grad("bl", (0, "#fef08a70"), (1, "#fef08a08"), x1=1, x2=0, y2=0)
    + grad("bm", (0, "#fef08a70"), (1, "#fef08a08"), x2=1, y2=0)
    + headlands_far()
    + bay_skerry()
    + channel_buoy()
    + stone_marker()
)


def sign():
    """right half of the sign in 32 units: steel shield framing a shining lighthouse over the rocky bay"""
    d, b = sign_sky("#6eb0e4", "#ecf0dc")
    d += (
        fade("sr", "#f0f6fc", "#566a80")
        + fade("sh", "#d2e2f2", "#485e76")
        + fade("st", "#ffffff", "#b0c0d4")
        + fade("sw", "#46a0be", "#174662")
        + fade("sk", "#506276", "#243242")
    )
    b += sign_cloud(24, 4.5)
    b += rect(14, 24, 31, 21, "url(#sw)") + rect(14, 24, 31, 1.1, "#e6ffff")
    b += poly("M14 25v-3.2h12l2.5 3.2z", "url(#sk)", LINE)
    b += '<path fill="none" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round" d="M14 25.2q5-1 10 0t9 0"/>'
    outer = "M5.5 5.2Q16 3.2 26.5 5.2V14.8C26.5 19.8 21.6 22.8 16 24.6 10.4 22.8 5.5 19.8 5.5 14.8z"
    inner = "M7.8 7.1Q16 5.5 24.2 7.1V14.6C24.2 18.4 20.3 20.8 16 22.3 11.7 20.8 7.8 18.4 7.8 14.6z"
    b += poly(outer, "url(#sr)", LINE) + poly(inner, "url(#sh)", LINE)
    b += '<path fill="#fef08a" opacity=".42" d="M18.2 9.5L26 7.5v4.2l-7.8-1z"/>'
    b += poly("M13.2 21.6L14 11.5h4l.8 10.1z", "url(#st)", LINE)
    b += rect(13.7, 15.2, 4.6, 2.4, "#2563eb")
    b += box(13.6, 8.6, 4.8, 3, "#fef08a", 0.3) + poly("M13 8.6Q16 6.2 19 8.6z", "#d95830", LINE)
    b += '<circle cx="24.2" cy="9" r=".6" fill="#f0f6fc"/><circle cx="23.5" cy="16.2" r=".6" fill="#f0f6fc"/>'
    return d, b


LOOK = AegisOS()
