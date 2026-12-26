"""pertica: re-evaluates only touched dependency graph parts. Hero = Roman groma, banded rod and one lit plot strip."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#182018"


class Pertica(Project):
    """clear morning over surveyed plots: groma with four plumb lines, banded pertica rod and one bright strip"""

    name, tag, org = "pertica", "measure only what changed", "plurano"
    says = "Re-evaluates only the part of a dependency graph that an event touched."
    accent = "#d8941c"
    ink = "#14241c"
    sky8 = "31"
    sky16 = ("#78b8f0", "#88c8f0", "#98d0f0", "#b0d8f0", "#c8e0e8", "#e0e8d8", "#f8e8c0")
    sky = ("#7ab8ee", "#b4dcf2", "#f8eac4")
    cloud = ("#ffffff", "#dcedf8")
    clouds = [(-44, -66), (118, -62), (168, -48), (-116, -52), (-178, -62), (222, -58), (-224, -44), (276, -50)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#584030", "#403028", "#282020")
    deep = ("#543c2c", "#221a1a")
    farw = 96
    tagw = 0.90
    namew = 0.84
    cuts = (26, 51, 75)
    seam = 75
    mark = (75, -56)
    span = (11, 111)
    items = [(-6, "grain", 1), (114, "grain", 1)]
    more = [(7, "bstone", 1), (32, "grain", 1), (58, "bstone", 1)]
    more_w = 80

    def hero_old(self, era, c, v):
        """nothing behind the plot net: the lit strip and groma lie over it, see items_old"""

    def items_old(self, era, c, v):
        """boundary stones and grain tufts, then lit strip, measuring rod and groma"""
        super().items_old(era, c, v)
        c.put(self.sp("groma", era), 12, 12)

    def hero_new(self, v):
        """nothing behind the field net in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """dull net of square plots with small crossing stones"""
        return dull_field(x0, w)

    def front_new(self, v):
        """companions, one bright plot strip, banded pertica rod and Roman groma"""
        return self.uses(v) + lit_strip_new() + rod_new() + stones_new() + groma_new()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dull_field(x0, w):
    """dull shaded net of square plots with small grey crossing stones"""
    a = int(x0 // 24) * 24
    count = int((x0 + w - a) // 24) + 1
    s = rect(x0, 0, w, 12, "url(#df)") + rect(x0, 0, w, 0.9, "#5a7a58")
    grid = "".join(f"M{a + 12 * idx} 0v12" for idx in range(2 * count + 1))
    grid += f"M{x0} 4h{w}M{x0} 8h{w}M{x0} 11.4h{w}"
    s += f'<path fill="none" stroke="#283828" stroke-width=".9" d="{grid}"/>'
    for idx in range(2 * count):
        sx = a + 12 * idx - 0.8
        s += rect(sx, 3.1, 1.8, 1.8, "#7e8890") + rect(sx, 7.1, 1.8, 1.8, "#7e8890")
    return s


def lit_strip_new():
    """the single brightly lit strip of square plots touched by the rod"""
    s = f'<rect x="74" y="-0.4" width="34" height="10.8" fill="url(#lf)" stroke="{K}" stroke-width=".9"/>'
    s += '<path stroke="#78c43c" stroke-width="1" d="M85.5 0v10M107.5 0v10M74 8.2h34"/>'
    return s


def stones_new():
    """lit crossing boundary stones framing the touched plot strip"""
    s = f'<g stroke="{K}" stroke-width=".8" stroke-linejoin="round">'
    for x in (85, 107):
        for y, h in ((-3, 4.2), (8, 3.2)):
            s += f'<rect x="{x - 1}" y="{y}" width="3" height="{h}" rx=".5" fill="#eef2f6"/>'
    return s + "</g>"


def rod_new():
    """long crimson-and-ivory banded Roman pertica measuring rod with bronze end cap"""
    s = f'<g stroke="{K}" stroke-width=".85" stroke-linejoin="round">'
    for seg in range(7, 11):
        sx = 18 + 8 * seg
        fill = "url(#rd)" if seg % 2 == 0 else "#faf8ea"
        s += f'<rect x="{sx}" y="2.8" width="8" height="2.4" fill="{fill}"/>'
    s += '<rect x="103" y="2.7" width="3.2" height="2.6" rx=".4" fill="url(#br)"/></g>'
    return s


def svg_plumb(x, top_y, bob_y):
    """one taut plumb cord and pointed brass plumb bob"""
    s = f'<path stroke="{K}" stroke-width="1.5" d="M{x} {top_y}V{bob_y}"/>'
    s += f'<path stroke="#faf8ea" stroke-width=".8" d="M{x - 0.2} {top_y}V{bob_y}"/>'
    s += f'<path fill="url(#br)" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M{x - 1.8} {bob_y}h3.6l.7 1.8-2.5 3.6-2.5-3.6z"/>'
    return s + f'<circle cx="{x - 0.6}" cy="{bob_y + 1.3}" r=".55" fill="#fff8c8"/>'


def groma_new():
    """upright staff, four-arm horizontal cross and right-side hanging plumb lines"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<rect x="73" y="-52" width="4" height="50" fill="url(#wp)"/>'
    s += '<rect x="71" y="-2" width="8" height="4" rx=".5" fill="url(#br)"/>'
    for y in (-38, -24, -12):
        s += f'<rect x="72" y="{y}" width="6" height="2" rx=".3" fill="url(#br)"/>'
    s += '<path fill="url(#wd)" d="M75-49.5L91.5-43l-.9 2L74.1-47.5z"/>'
    s += '<rect x="89" y="-43.2" width="3.2" height="2.2" rx=".4" fill="url(#br)"/>'
    s += '<rect x="74" y="-50" width="28.2" height="3" rx=".4" fill="url(#wd)"/>'
    s += '<rect x="99.8" y="-50.1" width="2.4" height="3.2" rx=".4" fill="url(#br)"/>'
    s += '<rect x="71" y="-51" width="8" height="5" rx=".6" fill="url(#br)"/>'
    s += '<path fill="url(#br)" d="M73-55.5h4v4.5h-4z"/><circle cx="75" cy="-56" r="1.2" fill="#fff4a8"/></g>'
    return s + svg_plumb(90, -41, -14) + svg_plumb(101, -46.8, -18)


DEFS = (
    grad("wd", (0, "#de9e64"), (1, "#844e2e"))
    + grad("wp", (0, "#e2a46c"), (0.6, "#b07040"), (1, "#744428"), x2=1, y2=0)
    + grad("br", (0, "#ffe888"), (0.5, "#e2a42c"), (1, "#9e6818"))
    + grad("rd", (0, "#e64a3e"), (1, "#982220"))
    + grad("lf", (0, "#d6f886"), (1, "#8ed248"))
    + grad("df", (0, "#4c6e4c"), (1, "#324a34"))
    + grad("fa", (0, "#9ed098"), (1, "#c4e4b4"))
    + '<g id="far" opacity=".78"><path fill="url(#fa)" d="M0 1V-4Q12-12 24-11T46-8Q58-11 68-8T96-4V1z"/>'
    + '<path fill="#ece0be" d="M22 1L41-9h2L27 1z"/><path stroke="#cabca0" stroke-width=".6" d="M27 1L43-9"/></g>'
    + f'<g id="bstone"><g stroke="{K}" stroke-width=".85" stroke-linejoin="round">'
    + '<path fill="#a4acb4" d="M2 0v-9.5q0-2 3-2t3 2V0z"/><rect x="1" y="-2" width="8" height="2" rx=".4" fill="#7c848e"/></g>'
    + '<path stroke="#e8eef4" stroke-width=".7" stroke-linecap="round" d="M2.8-9v6.5"/></g>'
    + f'<g id="grain"><g stroke="{K}" stroke-width=".75" stroke-linejoin="round">'
    + '<path fill="none" stroke="#9e6c20" stroke-width="1.2" d="M2.5 0V-7M6.5 0V-9M10.5 0V-6.5"/>'
    + '<path fill="#70b840" d="M2.5 0Q.5-2 .8-3.4 2.4-2.2 3.2 0zM6.5 0Q8.8-2 9.2-3.4 7.3-2.2 5.8 0z"/>'
    + '<path fill="url(#br)" d="M2.5-6.2q-2.2-2.6 0-5.6 2.2 3 0 5.6zM6.5-8.2q-2.3-2.8 0-6 2.3 3.2 0 6z'
    + 'M10.5-5.6q-2.1-2.4 0-5.2 2.1 2.8 0 5.2z"/></g>'
    + '<path stroke="#fff6bc" stroke-width=".65" stroke-linecap="round" d="M2.2-8.2v-2.4M6.2-10.4v-2.6M10.2-7.4v-2.2"/></g>'
)


def sign():
    """right half of the sign in 32 units: Roman groma cross, plumb line and banded rod"""
    d, b = sign_sky("#7ab8ee", "#e2f2dc")
    d += (
        fade("sw", "#de9e64", "#7c4828")
        + fade("sb", "#ffe888", "#a86e1c")
        + fade("sr", "#e64a3e", "#982220")
        + fade("sf", "#4c6e4c", "#2e4630")
    )
    b += sign_cloud(24.5, 4.5)
    b += rect(14, 25, 31, 20, "url(#sf)") + rect(14, 25, 14, 2.2, "#cef680")
    b += rect(24, 9, 1, 7.5, K)
    b += f'<path fill="{K}" d="M22.1 16h4.8v2.3l-2.4 2.7-2.4-2.7z"/>'
    b += '<path fill="url(#sb)" d="M23 16.9h3v1.2l-1.5 1.7-1.5-1.7z"/>'
    b += f'<path fill="{K}" d="M14 2h4v2h2v1h7v4h-7v1h-2v11h1v2h8v4H14z"/>'
    b += rect(15, 3, 2, 2, "url(#sb)") + rect(14, 5, 5, 4, "url(#sb)")
    b += rect(19, 6, 5, 2, "url(#sw)") + rect(24, 6, 2, 2, "url(#sb)")
    b += rect(15, 9, 2, 13, "url(#sw)") + rect(14, 22, 4, 2, "url(#sb)")
    b += rect(16, 24, 5, 2, "url(#sr)") + rect(21, 24, 5, 2, "#faf8ea")
    return d, b


LOOK = Pertica()
