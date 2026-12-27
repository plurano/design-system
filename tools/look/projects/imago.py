"""imago: Linux image forge. Hero = arch forge press with luminous image stamp pressing stacked disk platters."""

from functools import partial

from stage import block, grad, poly, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#0e1a2c"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Imago(Project):
    """clear alpine morning at the image forge: a luminous matrix stamp presses a stack of gleaming disk platters"""

    name, tag, org = "imago", "Linux image forge", "tekmora"
    says = "Build Ubuntu disk images for virtual machines and bare metal with Packer."
    accent = "#0ea5e9"
    ink = "#0c1a30"
    sky8 = "3C"
    sky16 = ("#78c0e8", "#88c8e8", "#98d0f0", "#b0d8f0", "#c8e0e8", "#e0e8d8", "#f8e0c0")
    sky = ("#7cc0ea", "#bce0ee", "#fae4c4")
    cloud = ("#ffffff", "#d8ecf6")
    clouds = [(104, -52), (-114, -50), (-172, -60), (154, -47), (208, -58), (-216, -44), (264, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("0C", "0F")
    deep16 = ("#384860", "#283048", "#182030")
    deep = ("#38485e", "#161e2e")
    farw = 96
    tagw = 0.84
    namew = 0.82
    cuts = (25, 47, 68)
    seam = 68
    peak = -58
    mark = (53, -56)
    span = (0, 125)
    items = [(1, "ingots", 2)]
    more = [(4, "case", 1), (30, "ingots", 2), (54, "lamp", 1)]
    more_w = 76

    def hero_old(self, era, c, v):
        """nothing behind the foundry plates: the press and verification rack stand on them"""

    def items_old(self, era, c, v):
        """foundry floor items, then the image stamp press, platter stack and inspection rack"""
        super().items_old(era, c, v)
        c.put(self.sp("forge", era), 16, 2)

    def hero_new(self, v):
        """nothing behind the foundry floor in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """bolted basalt and steel foundry floor plates with a brass alignment rail"""
        return foundry_floor(x0, w)

    def front_new(self, v):
        """floor items, press frame, platter stack, luminous stamp and verification rack"""
        s = self.uses(v) + press_bed_and_columns() + press_head_and_screw()
        return s + platter_stack() + luminous_stamp() + outfeed_rack()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def spark(x, y, r=1.7):
    """four-rayed cyan-gold forge spark"""
    d = (
        f"M{x} {y - r}L{x + 0.55} {y - 0.55}L{x + r} {y}L{x + 0.55} {y + 0.55}"
        f"L{x} {y + r}L{x - 0.55} {y + 0.55}L{x - r} {y}L{x - 0.55} {y - 0.55}z"
    )
    return f'<path fill="#e8ffff" stroke="#0ea5e9" stroke-width=".45" d="{d}"/>'


def foundry_floor(x0, w):
    """dressed basalt and cast-iron floor plates inset with a brass rail and rivets"""
    s = rect(x0, 0, w, 12, "url(#fp)") + rect(x0, 0, w, 0.9, "#c8d6e4")
    s += rect(x0, 3.6, w, 1.4, "url(#br)") + rect(x0, 5, w, 0.7, K) + rect(x0, 11.1, w, 0.9, "#243244")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 16) + 4
    seams = "".join(f"M{start + 16 * idx} .9v2.7M{start + 16 * idx + 8} 5.7v5.4" for idx in range(count))
    studs = "".join(
        f'<circle cx="{start + 16 * idx + dx}" cy="2.2" r=".45" fill="#d8e4f0"/>'
        for idx in range(count)
        for dx in (2.5, 13.5)
    )
    return s + f'<path stroke="#36465a" stroke-width=".8" d="{seams}"/>' + studs


def press_bed_and_columns():
    """cast-steel anvil bed, twin ribbed columns and polished inner guide rods"""
    s = box(18, -3, 11, 4, "url(#ir)", 0.6) + box(77, -3, 11, 4, "url(#ir)", 0.6)
    s += box(20, -9, 66, 7, "url(#st)", 0.8) + rect(21, -8.2, 64, 0.9, "#dce8f4")
    s += box(33, -10.2, 40, 2, "url(#br)", 0.5)
    s += box(33, -44, 2.2, 34, "url(#pl)", 0.3) + box(70.8, -44, 2.2, 34, "url(#pl)", 0.3)
    for cx in (22, 76):
        s += box(cx, -45, 8, 36, "url(#st)", 0.6) + rect(cx + 1, -44, 1.1, 34, "#d4e2f0", ' opacity=".75"')
        s += rect(cx + 3.6, -42, 1.8, 30, "#38485c")
        s += box(cx - 0.8, -45, 9.6, 3.2, "url(#ir)", 0.5) + box(cx - 0.8, -12.5, 9.6, 3.2, "url(#ir)", 0.5)
    return s


def press_head_and_screw():
    """crowned arch headbeam, pressure dial, bronze flywheel bar and threaded press screw"""
    s = box(50, -44, 6, 11, "url(#ir)", 0.3)
    for idx in range(3):
        ty = -43 + idx * 3.2
        s += poly(f"M49 {ty + 1.1:.1f}L57 {ty:.1f}v1.7L49 {ty + 2.8:.1f}z", "url(#pl)", LINE)
    s += poly("M19-44v-7l5-2h58l5 2v7z", "url(#st)", LINE) + rect(24, -52.2, 58, 0.9, "#e2eef8")
    for sx in (23, 77):
        s += box(sx, -52.5, 6, 8.8, "url(#ir)", 0.4)
        s += f'<circle cx="{sx + 3}" cy="-49.8" r=".75" fill="#dce8f4"/>'
        s += f'<circle cx="{sx + 3}" cy="-46.2" r=".75" fill="#dce8f4"/>'
    s += dot(26, -48, 2.8, "#f8fafc")
    s += '<path stroke="#e04838" stroke-width=".85" stroke-linecap="round" d="M26-48l1.6-1.5"/>'
    s += box(35, -55.8, 36, 2.6, "url(#br)", 0.9)
    s += box(33, -57, 3.6, 5, "url(#br)", 1.1) + box(69.4, -57, 3.6, 5, "url(#br)", 1.1)
    return s + box(47.5, -57, 11, 4.5, "url(#ir)", 1) + dot(53, -54.8, 1.3, "url(#br)")


def platter_stack():
    """four stacked metallic disk platters on a brass spindle with a freshly stamped glowing ring"""
    s = '<ellipse cx="53" cy="-9.2" rx="17" ry="2.2" fill="#0e1a2c" opacity=".32"/>'
    for idx in range(4):
        py = -10.6 - idx * 2.5
        s += f'<path fill="url(#dk)"{LINE} d="M37 {py - 1.4:.1f}v1.8a16 2.6 0 0 0 32 0v-1.8z"/>'
        s += f'<ellipse cx="53" cy="{py - 1.4:.1f}" rx="16" ry="2.6" fill="url(#pl)"{LINE}/>'
        s += (
            f'<ellipse cx="53" cy="{py - 1.4:.1f}" rx="11.5" ry="1.7" '
            'fill="none" stroke="#38bdf8" stroke-width=".75"/>'
        )
    s += '<ellipse cx="53" cy="-19.5" rx="7.2" ry="1.1" fill="none" stroke="#fef08a" stroke-width=".8"/>'
    s += (
        '<path stroke="#ffffff" stroke-width=".75" stroke-linecap="round" '
        'opacity=".8" d="M41-20.1l6 .5M59-18.9l6 .4"/>'
    )
    s += box(51.4, -22.2, 3.2, 3.4, "url(#br)", 0.8) + '<ellipse cx="53" cy="-22.2" rx="1.6" ry=".6" fill="#fff7c2"/>'
    return s


def luminous_stamp():
    """sliding carriage, bronze die holder, radiant cyan-gold matrix stamp and forge sparks"""
    s = '<path fill="url(#gw)" d="M37-24h32l4 5.5H33z"/>'
    s += box(31.5, -34, 43, 5.2, "url(#st)", 0.8) + rect(32.5, -33.2, 41, 0.8, "#e6f0fa")
    s += box(32, -34.5, 4.4, 6.2, "url(#br)", 0.5) + box(69.6, -34.5, 4.4, 6.2, "url(#br)", 0.5)
    s += box(36, -29, 34, 3.2, "url(#br)", 0.6)
    s += box(37.5, -26, 31, 3.4, "url(#cy)", 0.7)
    s += rect(39, -25.1, 28, 1.5, "#e8ffff")
    glyphs = "M42-24.4h4M48-24.4h3M53-24.4h5M60-24.4h4"
    s += f'<path stroke="#0284c7" stroke-width=".9" stroke-linecap="round" d="{glyphs}"/>'
    for sx, sy in ((33.5, -22.5), (72.5, -22.5), (35.5, -19.2), (70.5, -19.2)):
        s += spark(sx, sy)
    return s


def outfeed_rack():
    """roller bridge, inspection table, two verified disk cartridges and optical seal arm"""
    s = box(85, -8, 9, 2.4, "url(#ir)", 0.4)
    s += dot(87.5, -6.8, 1, "url(#pl)") + dot(91.5, -6.8, 1, "url(#pl)")
    s += box(94, -10, 3, 11, "url(#ir)", 0.3) + box(118, -10, 3, 11, "url(#ir)", 0.3)
    s += box(92, -12, 31, 3, "url(#st)", 0.6) + rect(93, -11.3, 29, 0.7, "#e2eef8")
    for cx in (95, 103):
        s += box(cx, -23, 6.5, 11, "url(#ir)", 0.7) + dot(cx + 3.25, -18, 2, "url(#cy)")
        s += rect(cx + 1.2, -14.2, 4.1, 1.1, "#fde047")
    s += box(114, -27, 2.4, 15, "url(#br)", 0.4) + box(110, -29, 9, 2.8, "url(#br)", 0.7)
    s += box(109.5, -26.5, 4.5, 2.4, "url(#cy)", 0.5)
    return s + '<path fill="url(#gw)" d="M109.5-24.1h4.5l1.5 5h-7.5z"/>' + dot(119.5, -14, 1.8, "#38bdf8")


def quarry_far():
    """low stepped slate quarry ridge and distant kiln chimneys, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-5L14-8H30L42-5H58L70-8H84L96-5V1z"/>'
    s += '<path fill="url(#fl)" d="M0 1V-3L18-5H38L52-3H74L88-5L96-3V1z"/>'
    s += '<path fill="#90acc8" d="M22-8v-1h3v1zM75-8v-1h3v1z"/></g>'
    return s


def blank_ingots():
    """two stacked blank disk billets waiting on a wooden skid"""
    s = '<g id="ingots">' + box(1, -2, 10, 2, "url(#wd)", 0.3)
    s += box(2, -4.2, 8, 2.2, "url(#pl)", 0.8) + box(2.5, -6.2, 7, 2.1, "url(#br)", 0.8)
    return s + "</g>"


def platter_case():
    """archival steel case holding a sealed image platter"""
    s = '<g id="case">' + box(1, -8, 11, 8, "url(#ir)", 0.8) + dot(6.5, -4, 2.4, "url(#cy)")
    return s + rect(4.5, -9.4, 4, 1.5, "url(#br)") + "</g>"


def forge_lamp():
    """small foundry inspection lantern with a luminous cyan core"""
    s = '<g id="lamp">' + box(1, -2, 6, 2, "url(#ir)", 0.4) + box(1.6, -8, 4.8, 6, "url(#cy)", 0.6)
    return s + rect(2.4, -7, 3.2, 4, "#e8ffff") + box(1.2, -9.8, 5.6, 1.8, "url(#br)", 0.5) + "</g>"


DEFS = (
    grad("st", (0, "#b8c8da"), (0.5, "#8294aa"), (1, "#506076"))
    + grad("ir", (0, "#7c8ca0"), (1, "#38465a"))
    + grad("pl", (0, "#f2f8ff"), (0.55, "#b8cce0"), (1, "#7c92aa"))
    + grad("dk", (0, "#9cb4cc"), (0.5, "#5c748e"), (1, "#32445a"), x2=1, y2=0)
    + grad("br", (0, "#fff0a0"), (0.55, "#e0a838"), (1, "#986418"))
    + grad("cy", (0, "#a8f4ff"), (0.5, "#22b8f0"), (1, "#0369a1"))
    + grad("wd", (0, "#cf9058"), (1, "#824c28"))
    + grad("fp", (0, "#6c7c90"), (1, "#445266"))
    + grad("fh", (0, "#a8c2dc"), (1, "#c8dcf0"))
    + grad("fl", (0, "#bcd2e6"), (1, "#d8e8f4"))
    + grad("gw", (0, "#7dd3fc99"), (1, "#38bdf800"))
    + quarry_far()
    + blank_ingots()
    + platter_case()
    + forge_lamp()
)


def sign():
    """right half of the sign in 32 units: luminous image stamp pressing stacked disk platters"""
    d, b = sign_sky("#7cc0ea", "#f6e4c6")
    d += (
        fade("ss", "#b8c8da", "#54647a")
        + fade("si", "#7c8ca0", "#38465a")
        + fade("sb", "#fff0a0", "#9c6818")
        + fade("sc", "#bcf8ff", "#0284c7")
        + fade("sp", "#f2f8ff", "#7c92aa")
    )
    b += sign_cloud(23.5, 5.5) + rect(14, 24, 31, 21, "#4e5e72") + rect(14, 24, 31, 1.2, "#c8d6e4")
    b += '<path fill="#38bdf8" opacity=".3" d="M8 13h16l2 4H6z"/>'
    b += box(23.5, 6, 3.2, 17, "url(#ss)", 0.5)
    b += box(6, 4, 20, 3.4, "url(#ss)", 0.6) + box(11, 2, 10, 2.4, "url(#sb)", 0.6)
    b += box(14.2, 7.2, 3.6, 3, "url(#si)", 0.3)
    b += box(9, 9.8, 14, 2.4, "url(#sb)", 0.5) + box(9.6, 11.8, 12.8, 2.6, "url(#sc)", 0.5)
    b += rect(11, 12.4, 10, 1.1, "#e8ffff")
    for py in (20.2, 18.2, 16.2):
        b += f'<ellipse cx="16" cy="{py}" rx="6.6" ry="1.6" fill="url(#sp)"{LINE}/>'
        b += f'<ellipse cx="16" cy="{py}" rx="4.2" ry=".9" fill="none" stroke="#0ea5e9" stroke-width=".65"/>'
    b += box(14.8, 14.8, 2.4, 1.8, "url(#sb)", 0.4) + spark(22.6, 14.8, 1.2)
    b += box(5.5, 22, 21, 2.6, "url(#si)", 0.5)
    return d, b


LOOK = Imago()
