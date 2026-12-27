"""gateway: model gateway and inspector. Hero = cyan pulse through a copper vaulted gateway and inspection lens."""

import math
from functools import partial

from stage import block, grad, poly, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#081828"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Gateway(Project):
    """cool dusk-blue valley light: a bright cyan pulse crosses a copper vaulted gateway into an inspection lens"""

    name, tag, org = "gateway", "model gateway and inspector", "tekmora"
    says = "LiteLLM runtime patches and a read-only client for inspecting live gateway state."
    accent = "#06b6d4"
    ink = "#07182a"
    sky8 = "21"
    sky16 = ("#5088c8", "#6098d0", "#70a8d8", "#88b8e0", "#a0c8e8", "#b8d8e8", "#d0e0e0")
    sky = ("#548cca", "#86b6de", "#cfe2e4")
    cloud = ("#f2f8ff", "#c8dcf0")
    clouds = [(108, -52), (-114, -50), (-172, -60), (158, -47), (212, -58), (-216, -44), (266, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("01", "0F")
    deep16 = ("#203858", "#182840", "#101828")
    deep = ("#223a5a", "#0d1828")
    farw = 96
    tagw = 0.80
    namew = 0.82
    cuts = (25, 48, 71)
    seam = 71
    peak = -58
    mark = (50, -56)
    span = (0, 125)
    items = [(1, "ledger", 2)]
    more = [(5, "prism", 1), (30, "ledger", 2), (54, "lantern", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the dusk-blue basalt causeway: the vaulted gateway and lens stand on it"""

    def items_old(self, era, c, v):
        """causeway items, then the copper vaulted gateway, cyan pulse and precision inspection lens"""
        super().items_old(era, c, v)
        c.put(self.sp("vault", era), 15, 2)

    def hero_new(self, v):
        """nothing behind the dusk causeway in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """dressed dusk-blue basalt causeway inlaid with a burnished copper waveguide strip"""
        return dusk_causeway(x0, w)

    def front_new(self, v):
        """causeway tools, copper vaulted gateway, bright cyan pulse, precision lens and read-only console"""
        s = self.uses(v) + emitter_and_pillars() + copper_vault_arch()
        return s + cyan_pulse_beam() + inspection_lens_and_console()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def disc(x, y, r, fill):
    """one outlined circular lens or bezel"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def dusk_causeway(x0, w):
    """dusk-blue basalt ashlar courses with an inlaid copper waveguide rail and cyan optical ticks"""
    s = rect(x0, 0, w, 12, "url(#bs)") + rect(x0, 0, w, 0.9, "#a8c8e0")
    s += rect(x0, 3.8, w, 1.3, "url(#cp)") + rect(x0, 5.1, w, 0.7, K) + rect(x0, 11.1, w, 0.9, "#142238")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 18) + 4
    joints = "".join(f"M{start + 18 * idx + 4} .9v2.9M{start + 18 * idx + 13} 5.8v5.3" for idx in range(count))
    ticks = "".join(rect(start + 18 * idx + 8, 7.2, 1.8, 0.9, "#22d3ee") for idx in range(count))
    return s + f'<path stroke="#1a2c46" stroke-width=".8" d="{joints}"/>' + ticks


def emitter_and_pillars():
    """left pulse emitter pylon, twin dusk-stone plinths and ribbed copper gateway pillars"""
    s = box(16, -5, 7, 6, "url(#st)", 0.5) + box(17, -25, 5, 20, "url(#sl)", 0.5)
    s += box(16, -27, 7, 4, "url(#cp)", 0.6)
    for px in (23, 63):
        s += box(px, -3, 15, 4, "url(#st)", 0.6) + box(px + 1, -7, 13, 4.5, "url(#pl)", 0.6)
    for px in (25, 65):
        s += box(px, -31, 11, 24.5, "url(#cp)", 0.6) + rect(px + 1, -30, 1.3, 22.5, "#fed7aa", ' opacity=".75"')
        s += rect(px + 8.2, -30, 1.8, 22.5, "#6c2410", ' opacity=".65"')
        s += box(px - 1, -32, 13, 2.8, "url(#br)", 0.5) + box(px + 2, -18, 7, 7, "url(#br)", 0.5)
        s += f'<circle cx="{px + 5.5}" cy="-14.5" r=".7" fill="{K}"/>'
    return s


def copper_vault_arch():
    """concentric ribbed copper vaulted arch with brass astragal rib and cyan-set keystone"""
    s = f'<path fill="url(#va)"{LINE} d="M25-31a25 25 0 0 1 50 0H65a15 15 0 0 0-30 0z"/>'
    s += '<path fill="none" stroke="#fed7aa" stroke-width="1.2" opacity=".75" d="M26.5-31a23.5 23.5 0 0 1 19-23"/>'
    s += f'<path fill="none" stroke="{K}" stroke-width="2" d="M30-31a20 20 0 0 1 40 0"/>'
    s += '<path fill="none" stroke="#fbbf24" stroke-width="1" stroke-dasharray="2.4 1.6" d="M30-31a20 20 0 0 1 40 0"/>'
    s += box(46, -56, 8.6, 11, "url(#br)", 0.8) + box(48, -53.2, 4.6, 5.2, "url(#cy)", 0.6)
    return s + rect(49, -52.2, 2.4, 2, "#ecfeff")


def cyan_pulse_beam():
    """bright cyan horizontal pulse wave surging through the open copper vault into the inspection lens"""
    s = rect(21, -25.4, 80, 6.8, "url(#pg)")
    s += rect(21, -23.8, 80, 3.6, "url(#cy)") + rect(21, -22.8, 80, 1.6, "#ecfeff")
    for px in (25, 65):
        s += box(px - 0.3, -25.2, 11.6, 1.2, "url(#br)", 0.3) + box(px - 0.3, -19.8, 11.6, 1.2, "url(#br)", 0.3)
    crest = "M42-22h3.2l2-6.4 2.6 12.8 2.4-9.6 1.8 3.2H58"
    join = 'stroke-linecap="round" stroke-linejoin="round"'
    s += f'<path fill="none" stroke="#06b6d4" stroke-width="2.8" {join} d="{crest}"/>'
    return s + f'<path fill="none" stroke="#ffffff" stroke-width="1.4" {join} d="{crest}"/>'


def inspection_lens_and_console():
    """circular brass-rimmed precision inspection lens with magnified waveform and read-only console"""
    s = poly("M93.5-15.6L101-11.2v3L92.5-13z", "url(#br)", LINE)
    s += box(83.6, -37, 4.8, 4.8, "url(#br)", 0.8)
    s += disc(86, -22, 11, "url(#br)") + disc(86, -22, 8.2, "url(#gl)")
    ticks = ""
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        x1, y1 = 86 + 8.7 * math.cos(rad), -22 + 8.7 * math.sin(rad)
        x2, y2 = 86 + 10.4 * math.cos(rad), -22 + 10.4 * math.sin(rad)
        ticks += f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"
    s += f'<path stroke="#78350f" stroke-width=".7" d="{ticks}"/>'
    reticle = "M86-29.5v2.4M86-17.1v2.4M78.5-22h2.2M91.3-22h2.2"
    s += f'<path stroke="#083344" stroke-width=".8" d="{reticle}"/>'
    wave = "M79-22h2.6l1.8-4.8 2.4 9.6 2.2-6.8 1.6 2H93"
    join = 'stroke-linecap="round" stroke-linejoin="round"'
    s += f'<path fill="none" stroke="#0891b2" stroke-width="2.3" {join} d="{wave}"/>'
    s += f'<path fill="none" stroke="#ffffff" stroke-width="1.2" {join} d="{wave}"/>'
    glint = "M80.5-26.2A6.6 6.6 0 0 1 85.5-28.8"
    s += f'<path fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity=".75" d="{glint}"/>'
    s += box(99, -15, 22, 16, "url(#st)", 0.8) + rect(100, -14.2, 20, 0.8, "#b8d0e8")
    s += box(101, -19.2, 18, 4.6, "url(#cp)", 0.7) + box(103, -18, 14, 2.4, "url(#cy)", 0.4)
    s += box(102.6, -10.4, 14.8, 6.2, "url(#sl)", 0.5)
    bars = "M104.5-7.3h2.2M108.2-7.3h3.4M113-7.3h2.4"
    return s + f'<path stroke="#67e8f9" stroke-width="1.1" stroke-linecap="round" d="{bars}"/>'


def dusk_hills():
    """rolling dusk-blue hills and distant valley mist ribbon, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-4Q16-8 32-5T64-3 84-7 96-4V1z"/>'
    s += '<path fill="url(#fl)" d="M0 1V-2.5Q24-5 48-2.5T96-2.5V1z"/>'
    return s + '<path stroke="#9cc2e0" stroke-width=".75" d="M0-.5h96"/></g>'


def readonly_ledger():
    """copper-framed read-only inspection tablet on a low dusk-stone stand"""
    s = '<g id="ledger">' + box(2, -2.2, 7, 2.2, "url(#st)", 0.4) + box(0.6, -6.8, 9.8, 4.8, "url(#cp)", 0.7)
    return s + rect(1.8, -5.8, 7.4, 2.8, "#22d3ee") + rect(2.4, -5.1, 4.6, 0.9, "#ecfeff") + "</g>"


def optical_prism():
    """cyan calibration prism seated on a brass leveling foot"""
    s = '<g id="prism">' + box(1, -2.2, 7, 2.2, "url(#br)", 0.4)
    s += poly("M1.6-2.2L4.5-7.8 7.4-2.2z", "url(#cy)", LINE)
    return s + poly("M2.3-2.5L4.5-6.8v4.3z", "#ecfeff", ' opacity=".75"') + "</g>"


def dusk_lantern():
    """copper-hooded dusk waymark lantern with a bright cyan core"""
    s = '<g id="lantern">' + box(1, -3, 5, 3, "url(#st)", 0.4) + box(0.6, -7.8, 5.8, 4.8, "url(#cy)", 0.7)
    return s + rect(1.6, -7, 3.6, 2.8, "#ecfeff") + box(1, -9.6, 5, 1.8, "url(#cp)", 0.5) + "</g>"


DEFS = (
    grad("cp", (0, "#fba468"), (0.5, "#c85828"), (1, "#7c2d14"))
    + grad("va", (0, "#fcb078"), (0.5, "#c85828"), (1, "#782a12"), x2=1, y2=0.3)
    + grad("br", (0, "#fff3a8"), (0.55, "#e0a838"), (1, "#946018"))
    + grad("cy", (0, "#a5f3fc"), (0.45, "#06b6d4"), (1, "#0e7490"))
    + grad("gl", (0, "#e0faff"), (0.6, "#67e8f9"), (1, "#22d3ee"))
    + grad("pl", (0, "#c8dcf0"), (1, "#7892b0"))
    + grad("st", (0, "#7088a8"), (1, "#384e6c"))
    + grad("sl", (0, "#2c405c"), (1, "#162438"))
    + grad("bs", (0, "#344e70"), (1, "#1e304a"))
    + grad("fh", (0, "#567ea6"), (1, "#3a6088"))
    + grad("fl", (0, "#3c628a"), (1, "#2c4c70"))
    + grad("pg", (0, "#22d3ee00"), (0.5, "#22d3ee66"), (1, "#22d3ee00"))
    + dusk_hills()
    + readonly_ledger()
    + optical_prism()
    + dusk_lantern()
)


def sign():
    """right half of the sign in 32 units: copper vaulted arch with suspended inspection lens and cyan pulse"""
    d, b = sign_sky("#548cca", "#bfd8e8")
    d += (
        fade("sc", "#fba468", "#7c2d14")
        + fade("sb", "#fff3a8", "#946018")
        + fade("sq", "#a5f3fc", "#0891b2")
        + fade("sg", "#e0faff", "#38bdf8")
        + fade("ss", "#7892b0", "#384e6c")
    )
    b += sign_cloud(24.5, 4) + rect(14, 24, 31, 21, "#203858") + rect(14, 24, 31, 1.2, "#a8c8e0")
    b += f'<path fill="url(#sc)"{LINE} d="M5.4 13a10.6 10.6 0 0 1 21.2 0h-4.2a6.4 6.4 0 0 0-12.8 0z"/>'
    b += box(22, 12.8, 4.8, 8.8, "url(#sc)", 0.4) + box(21, 21.4, 6.8, 2.6, "url(#ss)", 0.4)
    b += box(13, 2.2, 6, 3.6, "url(#sb)", 0.5) + box(15, 6.4, 2, 3.8, "url(#sb)", 0.3)
    b += rect(14, 14, 16, 3, "url(#sq)") + rect(14, 14.9, 16, 1.2, "#ecfeff")
    b += disc(16, 15.2, 5.1, "url(#sb)") + disc(16, 15.2, 3.5, "url(#sg)")
    b += (
        '<path fill="none" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round" '
        'stroke-linejoin="round" d="M13.2 15.2h1.3l.9-1.8 1.2 3.4.9-1.6h1.3"/>'
    )
    return d, b


LOOK = Gateway()
