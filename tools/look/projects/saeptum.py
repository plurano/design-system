"""saeptum: closed rooms for risky jobs. Hero = cut-stone ring wall and glass dome over a wild boiler, two hurdle pens."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#182028"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Saeptum(Project):
    """a clear cool morning on calm turf: a wild boiler steams and sparks inside a domed stone ring while outside stays still"""

    name, tag, org = "saeptum", "closed rooms for risky jobs", "plurano"
    says = "Runs untrusted jobs in small closed rooms with fixed limits. Written in Rust, with a Go binding."
    accent = "#3c6488"
    ink = "#142230"
    sky8 = "31"
    sky16 = ("#78b8e8", "#88c0e8", "#98c8f0", "#a8d8f0", "#c0e0f0", "#d8e8e8", "#e8f0e0")
    sky = ("#84bce8", "#bce0f0", "#ecf4e4")
    cloud = ("#ffffff", "#dcecf8")
    clouds = [(93, -52), (-112, -50), (-170, -60), (152, -46), (206, -58), (-215, -44), (262, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("0A", "0F")
    deep16 = ("#486048", "#304838", "#203028")
    deep = ("#4a624c", "#1c2c24")
    farw = 96
    tagw = 0.78
    namew = 0.86
    cuts = (24, 48, 70)
    seam = 70
    peak = -59
    mark = (50, -56)
    span = (0, 125)
    items = [(2, "tuft", 2)]
    more = [(4, "hurdle", 1), (28, "tuft", 2), (50, "posts", 1)]
    more_w = 72

    def hero_old(self, era, c, v):
        """nothing stands behind the meadow: everything stands on the ground"""

    def items_old(self, era, c, v):
        """small meadow items, then the stone ring enclosure, hourglass and hurdle pens"""
        super().items_old(era, c, v)
        c.put(self.sp("enclosure", era), 12, 5)

    def hero_new(self, v):
        """nothing behind the ground in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """turf with a cut-stone ring path"""
        return turf_path(x0, w)

    def front_new(self, v):
        """small things, big domed stone enclosure, hourglass post and two closed hurdle pens"""
        s = self.uses(v) + big_dome_back() + wild_machine() + big_dome_front() + ring_wall()
        return s + hourglass_post(74) + small_pen(89, True) + small_pen(108, False)

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def turf_path(x0, w):
    """meadow turf with a band of fitted path stones"""
    s = rect(x0, 0, w, 12, "url(#tf)") + rect(x0, 3, w, 6, "url(#st)")
    s += rect(x0, 3, w, 0.8, "#e0e6ea") + rect(x0, 8.2, w, 0.8, "#58626a") + rect(x0, 6, w, 0.6, "#68727a")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 8) + 3
    joints = "".join(f"M{start + 8 * idx + 4} 3.600v2.400M{start + 8 * idx} 6.600v2" for idx in range(count))
    return s + f'<path stroke="#68727a" stroke-width=".7" d="{joints}"/>' + rect(x0, 11, w, 1, "#306838")


def big_dome_back():
    """tinted glass backdrop and far inner curve of the stone ring wall"""
    s = '<path fill="url(#gl)" opacity=".55" d="M17-16a33 33 0 0 1 66 0z"/>'
    s += rect(19, -20, 62, 4, "#687480") + rect(19, -20, 62, 0.8, "#909ca8")
    joints = "".join(f"M{x} -19.500v3" for x in range(24, 80, 9))
    return s + f'<path stroke="#48525c" stroke-width=".7" d="{joints}"/>'


def spring_svg(x, y_top, turns):
    """bouncing steel coil spring with brass weight cap"""
    pts = f"M{x + 0.5} {y_top + 3}"
    for idx in range(turns):
        y = y_top + 3 + idx * 3
        pts += f"L{x + 5.5} {y + 1.2:.1f}L{x + 0.5} {y + 2.8:.1f}"
    s = f'<path fill="none" stroke="{K}" stroke-width="2.400" stroke-linecap="round" stroke-linejoin="round" d="{pts}"/>'
    s += f'<path fill="none" stroke="#c8d0dc" stroke-width="1.100" stroke-linecap="round" stroke-linejoin="round" d="{pts}"/>'
    return s + box(x, y_top, 7, 3, "url(#br)", 0.8)


def spark_svg(x, y, r=1.8):
    """four-pointed bright spark kept inside the dome"""
    d = f"M{x} {y - r}L{x + 0.6} {y - 0.6}L{x + r} {y}L{x + 0.6} {y + 0.6}L{x} {y + r}L{x - 0.6} {y + 0.6}L{x - r} {y}L{x - 0.6} {y - 0.6}z"
    return f'<path fill="#ffe858" stroke="#e06020" stroke-width=".45" d="{d}"/>'


def wild_machine():
    """boiler with pressure gauge, whistling valve, steam puffs, springs, wheel and sparks"""
    s = spring_svg(23, -34, 5) + spring_svg(69, -32, 4)
    s += box(36, -19, 4, 4, "url(#ir)", 0.4) + box(55, -19, 4, 4, "url(#ir)", 0.4)
    s += box(34, -33, 27, 15, "url(#cp)", 2.2) + rect(35.5, -32, 24, 1.2, "#f8a870", ' opacity=".75"')
    for bx in (39, 54):
        s += box(bx, -33.3, 2.2, 15.6, "url(#ir)", 0.4)
    s += box(49, -25.5, 4.5, 4.2, "#241c24", 0.6) + rect(50, -24.5, 2.5, 2.2, "#ffcf48")
    s += (
        dot(44, -26, 3.4, "#f8fafc")
        + '<path stroke="#d83828" stroke-width=".9" stroke-linecap="round" d="M44-26l2-2"/>'
    )
    s += box(46, -40, 5, 7, "url(#br)", 0.6) + box(45, -42, 7, 2.4, "url(#br)", 0.8)
    s += box(60, -26.5, 4, 3, "url(#ir)", 0.4) + dot(64.5, -25, 5.2, "url(#ir)") + dot(64.5, -25, 2, "url(#br)")
    for sx, sy, rx, ry in ((39, -43, 4.2, 2.8), (48.5, -45, 5, 3.2), (58, -43, 4.2, 2.8), (66, -40, 3.2, 2.2)):
        s += f'<ellipse cx="{sx}" cy="{sy}" rx="{rx}" ry="{ry}" fill="#ffffff" stroke="#b8d8ea" stroke-width=".6"/>'
    for sx, sy in ((27, -38), (33, -41), (62, -36), (68, -38), (74, -25)):
        s += spark_svg(sx, sy)
    return s


def big_dome_front():
    """glossy glass highlights, dark dome rim and top brass crown"""
    s = '<path fill="none" stroke="#ffffff" stroke-width="2.200" stroke-linecap="round" opacity=".7" d="M23-25A28 28 0 0 1 41-43"/>'
    s += '<path fill="none" stroke="#ffffff" stroke-width="1.600" stroke-linecap="round" opacity=".65" d="M65-41A28 28 0 0 1 77-27"/>'
    s += '<path fill="none" stroke="#a8d8f0" stroke-width="1.600" d="M18-16a32 32 0 0 1 64 0"/>'
    s += f'<path fill="none"{LINE} d="M17-16a33 33 0 0 1 66 0z"/>'
    return s + box(44, -51, 13, 3, "url(#br)", 0.8) + box(47, -54, 7, 3, "url(#br)", 0.8)


def ring_wall():
    """cut-stone circular wall, brass dome collar and heavy iron-strapped oak gate"""
    s = box(16, -18, 69, 3, "url(#br)", 0.6)
    s += "".join(f'<circle cx="{x}" cy="-16.500" r=".7" fill="{K}"/>' for x in range(20, 82, 8))
    s += f'<path fill="url(#st)"{LINE} d="M14-15h73V0q-16 1.600-36.500 1.600T14 0z"/>'
    joints = "".join(f"M14.600 {y}h71.800" for y in (-11, -7, -3))
    joints += "".join(f"M{x} -15v4M{x + 4} -11v4M{x + 1} -7v4M{x + 5} -3v3" for x in range(21, 82, 9))
    s += f'<path stroke="#68727a" stroke-width=".7" d="{joints}"/>'
    s += box(13, -16, 75, 2.2, "#dce2e8", 0.6)
    for px in (38, 58):
        s += box(px, -21, 5, 22.5, "url(#st)", 0.5) + box(px - 1, -22, 7, 2, "#dce2e8", 0.5)
    s += box(42, -21, 17, 4, "url(#st)", 0.4) + box(43, -17, 15, 19, "url(#wd)", 0.4)
    s += '<path stroke="#f4ba80" stroke-width=".6" opacity=".7" d="M44-16.400v17.800M47.400-16.400v17.800M51.400-16.400v17.800M55.400-16.400v17.800"/>'
    s += f'<path stroke="{K}" stroke-width=".85" d="M46.500-16.600v18.200M50.500-16.600v18.200M54.500-16.600v18.200"/>'
    for gy in (-15, -3):
        s += f'<path fill="url(#ir)" stroke="{K}" stroke-width=".75" stroke-linejoin="round" d="M43 {gy}h9.800l1.200 1-1.200 1H43z"/>'
        s += "".join(f'<circle cx="{rx}" cy="{gy + 1}" r=".5" fill="#e0e6ec"/>' for rx in (44.8, 48.5, 52))
    s += dot(54.4, -10.2, 1.1, "url(#ir)")
    s += f'<circle cx="54.400" cy="-8.200" r="2" fill="none" stroke="{K}" stroke-width="1.900"/>'
    return s + '<circle cx="54.400" cy="-8.200" r="2" fill="none" stroke="#f0c048" stroke-width=".9"/>'


def hourglass_post(x):
    """brass-framed hourglass on a post in front of the stone ring wall"""
    s = box(x + 2, -4, 3, 8, "url(#wd)", 0.4)
    s += f'<path fill="#d8f0fc"{LINE} d="M{x + 1}-13h5l-2 3.500 2 3.500h-5l2-3.500z"/>'
    s += f'<path fill="#f4c848" d="M{x + 1.7}-12.200h3.600L{x + 3.5}-10zM{x + 1.5}-6.500h4L{x + 3.5}-8.800z"/>'
    s += f'<path stroke="#f4c848" stroke-width=".7" d="M{x + 3.5}-10v1.500"/>'
    return s + box(x, -15, 7, 2, "url(#br)", 0.5) + box(x, -6, 7, 2, "url(#br)", 0.5)


def small_pen(x0, active):
    """smaller closed pen of woven hurdle with small glass dome and machine"""
    cx = x0 + 8.5
    s = f'<path fill="url(#gl)" opacity=".55" d="M{x0 + 1}-8a7.5 7.5 0 0 1 15 0z"/>'
    fill = "url(#cp)" if active else "url(#ir)"
    s += box(x0 + 5, -13, 7, 5, fill, 0.8) + box(x0 + 7.5, -14.5, 2, 1.8, "url(#br)", 0.4)
    if active:
        s += f'<circle cx="{x0 + 6.5}" cy="-14.200" r="1.200" fill="#ffffff"/>' + spark_svg(x0 + 12, -12, 1.2)
    else:
        s += f'<circle cx="{x0 + 8.5}" cy="-10.500" r=".9" fill="#78d860"/>'
    s += f'<path fill="none" stroke="#ffffff" stroke-width="1.100" stroke-linecap="round" opacity=".7" d="M{x0 + 3}-10A5.5 5.5 0 0 1 {x0 + 7}-14"/>'
    s += f'<path fill="none"{LINE} d="M{x0 + 1}-8a7.5 7.5 0 0 1 15 0z"/>' + box(
        cx - 1.8, -17.2, 3.6, 1.8, "url(#br)", 0.5
    )
    s += box(x0, -8, 17, 9, "url(#hd)", 0.8)
    weave = "".join(f"M{x0 + 0.8} {y}h15.400" for y in (-6, -4, -2))
    stakes = "".join(f"M{sx} -9v9.500" for sx in range(x0 + 1, x0 + 17, 4))
    return s + f'<path stroke="#704020" stroke-width=".8" stroke-linecap="round" d="{weave}{stakes}"/>'


def meadow_hills():
    """calm meadow hills with low hedges, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-13Q24-18 48-13T96-13V1z"/>'
    s += '<path fill="url(#fl)" d="M0 1V-7Q16-10 32-7T64-6 96-7V1z"/>'
    return (
        s
        + '<path fill="none" stroke="#98c098" stroke-width="1.200" stroke-dasharray="3 1" d="M0-7Q16-10 32-7T64-6 96-7"/></g>'
    )


def fence_posts():
    """two wooden fence posts"""
    return '<g id="posts">' + box(1, -10, 3, 10, "url(#wd)", 0.4) + box(5, -8, 3, 8, "url(#hd)", 0.4) + "</g>"


def folded_hurdle():
    """folded woven hurdles stacked ready for use"""
    s = '<g id="hurdle">' + box(2, -9, 11, 8, "#94582c", 0.5) + box(1, -7, 11, 7, "url(#hd)", 0.5)
    weave = "M1.800-5h9.400M1.800-3h9.400M3.500-7.600v7.400M7-7.600v7.400M10-7.600v7.400"
    return s + f'<path stroke="#68381c" stroke-width=".7" stroke-linecap="round" d="{weave}"/></g>'


def grass_tuft():
    """calm grass tuft with two tiny white clover buds"""
    s = '<g id="tuft"><path fill="#58a848" stroke="#182028" stroke-width=".7" stroke-linejoin="round" d="M1 0l-.4-3 1.4 1.2.4-3.4 1.2 2.2.8-3 1 2.8 1.4-1.6-.4 4.8z"/>'
    return (
        s
        + '<circle cx="2.500" cy="-4.500" r=".8" fill="#ffffff"/><circle cx="5.400" cy="-3.800" r=".7" fill="#ffffff"/></g>'
    )


DEFS = (
    grad("st", (0, "#ccd4dc"), (1, "#8c96a0"))
    + grad("wd", (0, "#d89860"), (1, "#885028"))
    + grad("hd", (0, "#d89c58"), (1, "#94582c"))
    + grad("ir", (0, "#949cac"), (1, "#4c5464"))
    + grad("br", (0, "#ffe89a"), (0.55, "#e4b040"), (1, "#9c6c1c"))
    + grad("cp", (0, "#f49058"), (0.55, "#cc5830"), (1, "#88341c"))
    + grad("gl", (0, "#e4f6ff"), (1, "#8cc8e8"))
    + grad("tf", (0, "#88c850"), (1, "#4c9440"))
    + grad("fh", (0, "#bcdcb4"), (1, "#d4ecd0"))
    + grad("fl", (0, "#cce8c4"), (1, "#e2f2dc"))
    + meadow_hills()
    + fence_posts()
    + folded_hurdle()
    + grass_tuft()
)


def sign():
    """right half of the sign in 32 units: glass dome with wild boiler inside stone ring wall"""
    d, b = sign_sky("#a4cef0", "#e2f2e8")
    d += (
        fade("sc", "#f49058", "#983820")
        + fade("sb", "#ffe89a", "#a87420")
        + fade("ss", "#ccd4dc", "#88929c")
        + fade("sw", "#d89860", "#885028")
        + fade("sg", "#e4f6ff", "#94cce8")
    )
    b += sign_cloud(22, 5) + rect(14, 25, 31, 20, "#508844") + rect(14, 25, 31, 1.1, "#88c850")
    b += f'<path fill="url(#sg)"{LINE} d="M5 17a11 11 0 0 1 22 0z"/>'
    b += '<path fill="none" stroke="#ffffff" stroke-width="1.300" stroke-linecap="round" opacity=".75" d="M20 8.500A8.5 8.5 0 0 1 24.500 14"/>'
    b += box(13, 3, 6, 3, "url(#sb)", 0.6) + box(14, 8, 4, 3, "url(#sb)", 0.5)
    b += box(10, 11, 12, 7, "url(#sc)", 1) + dot(16, 14, 1.7, "#ffffff") + spark_svg(22, 13, 1.3)
    b += (
        box(4, 17, 24, 7.5, "url(#ss)", 0.6)
        + '<path stroke="#68727a" stroke-width=".7" d="M16 20.500h11.500M21 17.500v3"/>'
    )
    b += box(13, 18, 6, 6.5, "url(#sw)", 0.4)
    b += f'<path stroke="{K}" stroke-width=".55" d="M15 18.400v5.700M17 18.400v5.700"/>'
    b += rect(13.3, 19.2, 3.6, 0.9, "#606878") + rect(13.3, 22.4, 3.6, 0.9, "#606878")
    b += f'<circle cx="17.600" cy="21.300" r=".8" fill="none" stroke="{K}" stroke-width=".9"/>'
    b += '<circle cx="17.600" cy="21.300" r=".8" fill="none" stroke="#f0c048" stroke-width=".45"/>'
    return d, b


LOOK = Saeptum()
