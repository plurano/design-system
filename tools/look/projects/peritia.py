"""peritia: expert skills for coding agents, credit kept. Hero = apothecary cabinet of sealed drawers and ladder."""

from stage import grad, rect
from world import Project, fade, sign_sky

K = "#181828"


class Peritia(Project):
    """sunlit study with windows: apothecary cabinet, open tool drawers with wax-seal tags, ladder and table"""

    name, tag, org = "peritia", "expert skills, credit kept", "plurano"
    says = "One library of expert skills for coding agents, each with its source."
    accent = "#186870"
    ink = "#102430"
    sky8 = "3C"
    sky16 = ("#a8d0d0", "#b0d8d8", "#b8e0d8", "#c8e0d8", "#d8e8d8", "#e8e8d8", "#f0e8d0")
    sky = ("#a6d0d2", "#cce2dc", "#f2ead4")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("0C", "0F")
    deep16 = ("#386068", "#284048", "#182830")
    deep = ("#345c64", "#16242c")
    farw = 72
    tagw = 0.86
    namew = 0.78
    cuts = (28, 54, 80)
    seam = 80
    mark = (66, -56)
    span = (3, 115)
    items = [(114, "folios", 1)]
    more = [(7, "jar", 1), (34, "folios", 1), (59, "jar", 1)]
    more_w = 80

    def hero_old(self, era, c, v):
        """nothing behind the tiled floor: the cabinet stands on it, see items_old"""

    def items_old(self, era, c, v):
        """sealed jars and folios on the tiles, then work table and apothecary cabinet"""
        super().items_old(era, c, v)
        c.put(self.sp("cabinet", era), 0, 1)

    def hero_new(self, v):
        """nothing behind the tiled floor in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """alternating cream limestone and deep-teal ceramic floor tiles"""
        return tiled_floor(x0, w)

    def front_new(self, v):
        """floor items, right half of apothecary cabinet, plumb-line drawer and rolling ladder"""
        return self.uses(v) + cabinet_new() + plumb_tool() + ladder_new()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def tiled_floor(x0, w):
    """alternating cream limestone and deep-teal ceramic floor tiles"""
    a = int(x0 // 24) * 24
    count = int((x0 + w - a) // 24) + 1
    s = rect(x0, 0, w, 12, "#f0ead8") + rect(x0, 0, w, 1.1, "#faf6ec") + rect(x0, 1.1, w, 0.8, "#586874")
    for idx in range(count):
        bx = a + 24 * idx
        s += rect(bx + 12, 1.9, 12, 4.4, "url(#tl)") + rect(bx, 6.9, 12, 4.4, "url(#tl)")
        s += f'<path stroke="#586874" stroke-width=".8" d="M{bx + 12} 1.9v9.4M{bx} 1.9v9.4"/>'
        s += f'<path stroke="#ffffff" stroke-width=".6" opacity=".55" d="M{bx + 1.5} 2.8h4M{bx + 13.5} 7.8h4"/>'
    return s + rect(x0, 6.2, w, 0.7, "#586874") + rect(x0, 11.2, w, 0.8, "#3e4e5a")


def svg_drawer(x, y, w, is_open):
    """one apothecary drawer with brass pull and wax-sealed provenance tag"""
    dy = 3 if is_open else 0
    s = rect(x, y, w, 4.5, "#3e221c") if is_open else ""
    s += f'<rect x="{x}" y="{y + dy}" width="{w}" height="{9 - dy}" rx=".4" fill="url(#wd)" stroke="{K}" stroke-width=".8"/>'
    s += rect(x + 0.6, y + dy + 0.6, w - 1.2, 0.7, "#eab282", ' opacity=".7"')
    s += f'<rect x="{x + 2}" y="{y + dy + 2.2}" width="3.2" height="1.2" rx=".4" fill="url(#br)" stroke="{K}" stroke-width=".45"/>'
    tx, ty = x + w - 5.8, y + dy + 1.2
    s += f'<rect x="{tx}" y="{ty}" width="4" height="4.2" rx=".4" fill="#faf2dc" stroke="{K}" stroke-width=".5"/>'
    s += f'<circle cx="{tx + 2}" cy="{ty + 2.8}" r="1.25" fill="#c83048" stroke="{K}" stroke-width=".45"/>'
    return s


def cabinet_new():
    """cornice, plinth, drawers and brass rail on the smooth side of the cabinet"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<rect x="78" y="-52.5" width="34.5" height="52" fill="#704028"/>'
    s += '<rect x="109" y="-52.5" width="3.5" height="52" fill="url(#wp)"/>'
    s += '<path fill="url(#wd)" d="M78-56.5h36.5v4.2H78zM78-4h35.5V0H78z"/></g>'
    for r_idx, ry in enumerate((-48, -38, -28, -18)):
        for c_idx, (cx, cw) in ((3, (80, 13)), (4, (94, 14))):
            s += svg_drawer(cx, ry, cw, c_idx == 4 and r_idx == 1)
    s += f'<rect x="78" y="-51" width="33.5" height="1.8" rx=".4" fill="url(#br)" stroke="{K}" stroke-width=".7"/>'
    return s + '<path stroke="#f4c494" stroke-width=".8" d="M78-55.7h35.5M78-3.2h34.5"/>'


def plumb_tool():
    """spool bar, taut cord and pointed brass plumb bob hanging from the open drawer"""
    s = f'<rect x="97" y="-37.2" width="6.2" height="2" rx=".5" fill="url(#br)" stroke="{K}" stroke-width=".75"/>'
    s += f'<path stroke="{K}" stroke-width="1.5" d="M100.1-35.2V-24.5"/>'
    s += '<path stroke="#faf2dc" stroke-width=".8" d="M99.9-35.2V-24.5"/>'
    s += f'<path fill="url(#br)" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M98.2-24.5h3.8l.8 2.2-2.7 3.8-2.7-3.8z"/>'
    return s + '<circle cx="99.5" cy="-23" r=".6" fill="#fff6c4"/>'


def ladder_new():
    """right stile, rungs, top brass roller and bottom caster of the rolling ladder"""
    s = ""
    for ly in range(-44, -4, 7):
        s += f'<rect x="76" y="{ly}" width="7.5" height="2" fill="url(#wd)" stroke="{K}" stroke-width=".75"/>'
    s += f'<rect x="83" y="-50.2" width="2.2" height="49.5" rx=".4" fill="url(#wp)" stroke="{K}" stroke-width=".85"/>'
    s += f'<circle cx="84.1" cy="-51.2" r="1.4" fill="url(#br)" stroke="{K}" stroke-width=".7"/>'
    return s + f'<circle cx="84.1" cy="-1" r="1.3" fill="#687080" stroke="{K}" stroke-width=".7"/>'


DEFS = (
    grad("wd", (0, "#cc8656"), (1, "#844c30"))
    + grad("wp", (0, "#d89868"), (0.6, "#a86840"), (1, "#6c3c26"), x2=1, y2=0)
    + grad("br", (0, "#ffe484"), (0.5, "#e6b03c"), (1, "#a66e20"))
    + grad("tl", (0, "#388c94"), (1, "#1c5862"))
    + grad("gl", (0, "#daf8fc"), (1, "#88ccd8"))
    + '<g id="far" opacity=".74"><rect x="0" y="-3.2" width="72" height="4.2" fill="#7aa6a6"/>'
    + '<rect x="0" y="-3.5" width="72" height=".9" fill="#648e8e"/>'
    + "".join(
        f'<path fill="#7aa6a6" d="M{wx} -3V-12q0-5 10-5t10 5V-3z"/>'
        f'<path fill="url(#gl)" d="M{wx + 2} -4V-12q0-3.5 8-3.5t8 3.5V-4z"/>'
        f'<path fill="none" stroke="#7aa6a6" stroke-width="1.8" d="M{wx + 10} -15.5V-4M{wx + 2} -9h16"/>'
        f'<rect x="{wx - 1}" y="-4.5" width="22" height="1.8" rx=".4" fill="#648e8e"/>'
        f'<path stroke="#ffffff" stroke-width="1" opacity=".65" d="M{wx + 4} -10l2.5-3.5M{wx + 13} -5.5l2.5-3"/>'
        for wx in (10, 44)
    )
    + "</g>"
    + f'<g id="jar"><g stroke="{K}" stroke-width=".85" stroke-linejoin="round">'
    + '<rect x="3" y="-13" width="5" height="2" rx=".4" fill="url(#wd)"/>'
    + '<rect x="2" y="-11" width="7" height="1.2" fill="url(#br)"/>'
    + '<path fill="url(#tl)" d="M2-9.8h7l.8 1.5v7L9 0H2L1.2-1.3v-7z"/>'
    + '<rect x="3.6" y="-7.2" width="4.2" height="4.2" rx=".4" fill="#faf2dc" stroke-width=".55"/>'
    + '<circle cx="5.7" cy="-4.4" r="1.2" fill="#c83048" stroke-width=".5"/></g>'
    + '<path stroke="#98e0e4" stroke-width=".7" stroke-linecap="round" d="M2.4-8.2v5.5"/></g>'
    + f'<g id="folios"><g stroke="{K}" stroke-width=".85" stroke-linejoin="round">'
    + '<rect x="1" y="-4.8" width="11" height="4.4" rx=".6" fill="url(#tl)"/>'
    + '<rect x="2" y="-3.6" width="9" height="2" fill="#faf2dc" stroke-width=".5"/>'
    + '<rect x="2" y="-9" width="9.2" height="4.2" rx=".6" fill="url(#wd)"/>'
    + '<rect x="3" y="-7.8" width="7.2" height="1.8" fill="#faf2dc" stroke-width=".5"/>'
    + '<path fill="#c83048" d="M7.2-6.8h2v4.6h-2z"/><circle cx="8.2" cy="-2" r="1.3" fill="#c83048"/></g></g>'
)


def sign():
    """right half of the sign in 32 units: tilted magnifying glass in an open sealed drawer"""
    d, b = sign_sky("#a6d0d2", "#eae6d2")
    d += (
        fade("sw", "#cc8656", "#7c462c")
        + fade("sb", "#ffe484", "#b07622")
        + fade("sg", "#d8f8fc", "#78c0d4")
        + fade("st", "#388c94", "#1c5862")
    )
    b += rect(14, 25, 31, 20, "url(#st)") + rect(14, 25, 31, 1.1, "#f4eee0")
    b += f'<path fill="{K}" d="M14 13h13v2h1v10H14z"/>'
    b += rect(14, 14, 12, 2, "#faf2dc") + rect(14, 16, 13, 8, "url(#sw)")
    b += rect(14, 16, 12, 0.9, "#eab282")
    b += f'<rect x="19" y="18" width="5" height="5" rx=".5" fill="#faf2dc" stroke="{K}" stroke-width=".7"/>'
    b += f'<circle cx="21.5" cy="21.3" r="1.6" fill="#c83048" stroke="{K}" stroke-width=".6"/>'
    b += f'<path stroke="{K}" stroke-width="3.2" stroke-linecap="round" d="M10 16.5L14.5 12"/>'
    b += '<path stroke="#8c5032" stroke-width="1.6" stroke-linecap="round" d="M10 16.5L14.5 12"/>'
    b += f'<circle cx="18" cy="9" r="6.4" fill="url(#sb)" stroke="{K}" stroke-width="1.1"/>'
    b += f'<circle cx="18" cy="9" r="4.1" fill="url(#sg)" stroke="{K}" stroke-width=".9"/>'
    b += '<path fill="none" stroke="#ffffff" stroke-width="1" stroke-linecap="round" d="M19.3 6.5q1.5.5 1.9 2"/>'
    return d, b


LOOK = Peritia()
