"""diallak: answers from project documentation with named sources. Hero = harbour information booth with bell and book."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#182038"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Diallak(Project):
    """cool clear morning on the harbour cobbles: round booth with bell and open book, pigeonhole rack beside it"""

    name, tag, org = "diallak", "answers with sources", "tekmora"
    says = "Community bot that answers from project documentation and names its sources."
    accent = "#24689c"
    ink = "#0e2038"
    sky8 = "31"
    sky16 = ("#78b8e8", "#88c0f0", "#98c8f0", "#b0d8f0", "#c8e0f0", "#d8e8f0", "#e8f0e8")
    sky = ("#82bce8", "#badcf0", "#eef4ea")
    cloud = ("#ffffff", "#d4e6f4")
    clouds = [(114, -54), (-112, -50), (-170, -60), (156, -46), (208, -58), (-216, -44), (264, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#586070", "#404858", "#283040")
    deep = ("#5a6272", "#222836")
    farw = 96
    tagw = 0.78
    namew = 0.88
    cuts = (24, 48, 70)
    seam = 70
    peak = -58
    mark = (55, -55)
    span = (0, 125)
    items = [(0, "stool", 2)]
    more = [(6, "signpost", 1), (34, "stool", 1), (59, "lantern", 1)]
    more_w = 80

    def hero_old(self, era, c, v):
        """nothing behind the harbour cobbles: booth and rack stand on them, see items_old"""

    def items_old(self, era, c, v):
        """small harbour things, then the information booth and pigeonhole rack"""
        super().items_old(era, c, v)
        c.put(self.sp("kiosk", era), 0, 1)
        c.put(self.sp("rack", era), 92, 1)

    def hero_new(self, v):
        """nothing behind the cobbles in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """pale harbour cobbles in three staggered courses"""
        return cobbles(x0, w)

    def front_new(self, v):
        """small harbour things, then booth with bell and open book, then pigeonhole rack"""
        return self.uses(v) + kiosk_base() + counter_items() + kiosk_roof() + pigeon_rack()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def cobbles(x0, w):
    """mortar band with pale harbour stones, each course shifted"""
    start = max(48, int(x0 // 24) * 24 - 24)
    count = max(1, int((x0 + w - start) // 8) + 3)
    s = rect(x0, 0, w, 12, "#6c7c8c")
    stones = "".join(
        f"M{start + shift + 8 * idx + 1.5:.1f} {y + 0.3}h3.8q1.2 0 1.2 1.5t-1.2 1.6h-3.8q-1.2 0-1.2-1.6t1.2-1.5z"
        for y, shift in ((0, 0), (4, 5), (8, 2))
        for idx in range(count)
    )
    return s + f'<path fill="url(#cb)" d="{stones}"/>' + rect(x0, 0, w, 0.7, "#dce8f2")


def kiosk_base():
    """round stone plinth, curved harbour-blue wooden drum, interior shelves, posts and oak counter"""
    s = box(23, -3, 64, 4, "url(#st)", 1) + box(25, -20, 60, 17, "url(#kb)", 1.2)
    staves = "".join(f"M{x} -18v13" for x in (29, 34, 41, 49, 57, 65, 73, 79))
    s += f'<path stroke="#184878" stroke-width=".8" d="{staves}"/>'
    s += rect(25.5, -20, 59, 1.8, "#f8f0e0") + rect(25.5, -5, 59, 1.8, "url(#br)")
    s += box(27, -39, 56, 15, "#482820", 0.4) + rect(35, -33, 39, 1, "#784028")
    for x, fill in (
        (37, "#2868a0"),
        (40, "#c83838"),
        (43, "#e0ac40"),
        (65, "#5898c8"),
        (68, "#c83838"),
        (71, "#2868a0"),
    ):
        s += rect(x, -38, 2.2, 5, fill)
    for x in (25, 32, 75, 82):
        s += box(x, -39, 3.2, 15, "url(#wp)", 0.4)
    return s + box(21, -24, 68, 4, "url(#wd)", 0.8) + rect(22, -23.3, 66, 0.8, "#f6ca94")


def counter_items():
    """brass bell and open documentation book with hanging ribbon on the counter"""
    s = box(36, -25, 14, 2.2, "#784028", 0.6)
    s += f'<path fill="url(#br)"{LINE} d="M36.500-25C36.500-30.500 39.500-33 43-33S49.500-30.500 49.500-25z"/>'
    s += '<path fill="none" stroke="#fff6c8" stroke-width="1" stroke-linecap="round" d="M39-27q.5-3.500 3.200-4.500"/>'
    s += box(41, -35.5, 4, 2.6, "url(#br)", 1)
    s += box(53, -33, 27, 11, "url(#kb)", 0.8)
    s += f'<path fill="url(#pg)"{LINE} d="M55-35Q61-36.500 66.500-34.500V-24Q61-25.500 55-24zM78-35Q72-36.500 66.500-34.500V-24Q72-25.500 78-24z"/>'
    rules = "M57-32h7M57-29.500h7M57-27h6M69-32h7M69-29.500h7M69-27h6"
    s += f'<path stroke="#788898" stroke-width=".8" stroke-linecap="round" d="{rules}"/>'
    return s + f'<path fill="url(#rd)"{LINE} d="M68-24.200h3v11.800l-1.500-1.600-1.500 1.600z"/>'


def kiosk_roof():
    """conical striped awning with scalloped valance and brass finial"""
    s = ""
    for idx in range(9):
        x0, x1 = 19 + 8 * idx, 27 + 8 * idx
        t0, t1 = 47 + (16 * idx) / 9, 47 + (16 * (idx + 1)) / 9
        fill = "url(#kb)" if idx % 2 == 0 else "url(#pg)"
        s += f'<path fill="{fill}" d="M{x0} -41L{t0:.2f} -51H{t1:.2f}L{x1} -41v2.200q-4 2.400-8 0z"/>'
    outline = "M19-41L47-51H63L91-41v2.200" + "".join("q-4 2.400-8 0" for _ in range(9)) + "z"
    s += f'<path fill="none"{LINE} d="{outline}"/>'
    return s + box(52, -53, 6, 2.2, "url(#br)", 0.8) + f'<circle cx="55" cy="-54.500" r="1.600" fill="url(#br)"{LINE}/>'


def pigeon_rack():
    """pigeonhole rack on a post with folded letters and one red wax-sealed source letter"""
    s = box(107, -15, 4, 16, "url(#wp)", 0.4) + box(101, -3, 16, 3.4, "url(#wd)", 0.8)
    s += box(95, -42, 28, 27, "url(#wd)", 1)
    for row_y in (-40, -31, -22):
        for col_x in (97, 106, 115):
            s += rect(col_x, row_y, 6, 6, "#482820")
            s += rect(col_x + 0.8, row_y + 1.8, 4.4, 3.8, "#f8f0e0") + rect(
                col_x + 0.8, row_y + 3.2, 4.4, 0.7, "#c8beb4"
            )
    s += box(104, -32, 9.5, 8, "url(#pg)", 0.6)
    s += '<path stroke="#b8afa4" stroke-width=".7" fill="none" d="M104.600-31.400l4.100 3.200 4.200-3.200"/>'
    s += f'<circle cx="108.800" cy="-27.500" r="2.100" fill="url(#rd)"{LINE}/>'
    s += f'<path fill="url(#kb)"{LINE} d="M93-42l3-3.200h26l3 3.200z"/>'
    return s + rect(96.5, -44.6, 19, 0.8, "#88c0e8")


def harbour_far():
    """pale harbour town with low houses and masts, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-6h4v-4l7-4 7 4v4h6v-4l6-3.500 6 3.500v4h12v-4l8-4.500 8 4.500v4h8v-4l7-3.500 7 3.500v4h10V1z"/>'
    wins = "M7-6h2v2H7zM13-6h2v2h-2zM27-6h2v2h-2zM31-6h2v2h-2zM52-6h2v2h-2zM58-6h2v2h-2zM75-6h2v2h-2zM81-6h2v2h-2z"
    masts = "M20.500-19v13M17.500-15h6M42.500-19v13M39.500-15h6M67.500-19v13M64.500-15h6M90.500-19v13M87.500-15h6"
    s += f'<path fill="#d8ecf6" d="{wins}"/>'
    return s + f'<path stroke="#86aec8" stroke-width=".9" stroke-linecap="round" d="{masts}"/></g>'


def letter_stool():
    """two folded letters on a small wooden stool"""
    s = '<g id="stool">' + box(2, -6, 2.2, 6.2, "#784028", 0.3) + box(9.8, -6, 2.2, 6.2, "#784028", 0.3)
    s += box(1, -8, 12, 2.4, "url(#wd)", 0.6)
    s += box(2, -11, 8.5, 3, "url(#pg)", 0.5) + box(4, -10.2, 8, 2.4, "#e8dfd2", 0.5)
    return s + '<circle cx="6.500" cy="-9.500" r=".9" fill="#c83838"/></g>'


def storm_lantern():
    """brass and iron harbour lantern"""
    s = '<g id="lantern"><path fill="none" stroke="#182038" stroke-width=".9" d="M3.200-11q1.800-2.600 3.600 0"/>'
    s += box(2, -11, 6, 2, "url(#ir)", 0.5) + box(2.2, -9, 5.6, 6, "url(#br)", 0.6)
    return s + rect(3.2, -8, 2.8, 4, "#fff6c8") + box(1, -3, 8, 3.2, "url(#ir)", 0.6) + "</g>"


def blank_signpost():
    """small harbour signpost with two blank boards"""
    s = '<g id="signpost">' + box(6, -14, 2.2, 14.2, "url(#wp)", 0.4) + box(4, -2, 6.2, 2.2, "#784028", 0.5)
    s += f'<path fill="url(#pg)"{LINE} d="M2.200-13H8v3H2.200L.8-11.500z"/>'
    return s + f'<path fill="#68a4d0"{LINE} d="M6-9h5.800l1.400 1.500L11.800-6H6z"/></g>'


DEFS = (
    grad("wd", (0, "#e0985c"), (1, "#90502c"))
    + grad("wp", (0, "#c87e48"), (0.5, "#a45e34"), (1, "#743e24"), x2=1, y2=0)
    + grad("kb", (0, "#3880b8"), (1, "#1c4c7c"))
    + grad("pg", (0, "#fffaf0"), (1, "#dcd2c2"))
    + grad("br", (0, "#ffe898"), (0.5, "#e4ac38"), (1, "#a4701c"))
    + grad("rd", (0, "#e44844"), (1, "#941e28"))
    + grad("ir", (0, "#94a4b4"), (1, "#4c5c6c"))
    + grad("st", (0, "#d0dce8"), (1, "#8494a8"))
    + grad("cb", (0, "#c8d6e2"), (1, "#92a2b2"))
    + grad("fh", (0, "#9ec2da"), (1, "#c2dce8"))
    + harbour_far()
    + letter_stool()
    + storm_lantern()
    + blank_signpost()
)


def sign():
    """right half of the sign in 32 units: brass bell above an open book"""
    d, b = sign_sky("#8cc2ec", "#dff0f2")
    d += (
        fade("db", "#ffe898", "#ac741c")
        + fade("dk", "#3880b8", "#1c4c7c")
        + fade("dp", "#fffaf0", "#dcd2c2")
        + fade("dr", "#e44844", "#941e28")
    )
    b += sign_cloud(23, 3.5) + rect(14, 25, 31, 20, "#687888") + rect(14, 25, 31, 1.1, "#c8d6e2")
    b += box(14, 3, 4, 2.5, "url(#db)", 0.8)
    b += f'<path fill="url(#db)"{LINE} d="M8.500 11.200C8.500 6.500 11.800 5 16 5s7.500 1.500 7.500 6.200z"/>'
    b += '<path fill="none" stroke="#fff6c8" stroke-width=".9" stroke-linecap="round" d="M18 6.400q3 .8 4 3.200"/>'
    b += box(8, 11, 16, 2, "#784028", 0.6)
    b += box(5, 17, 22, 7, "url(#dk)", 0.8)
    b += f'<path fill="url(#dp)"{LINE} d="M6.500 16Q11 15 16 16.600V23Q11 22 6.500 23zM25.500 16Q21 15 16 16.600V23Q21 22 25.500 23z"/>'
    b += '<path stroke="#788898" stroke-width=".7" stroke-linecap="round" d="M18 18.200h5.500M18 20.400h5"/>'
    return d, b + box(17, 22, 3, 5, "url(#dr)", 0.4)


LOOK = Diallak()
