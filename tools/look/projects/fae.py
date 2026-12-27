"""fae: planned, guided and automated work in the field, first in a farming game. Hero = tractor with a sensor head and an empty cab."""

import math

from stage import grad, n, rect
from world import PLANTS, Project, fade, sign_cloud, sign_sky


class Fae(Project):
    """a tractor at work; sprouts behind it, wheat in front, a building site far off"""

    name, tag, org = "fae", "work in the field, game first", "lusoris"
    says = "A framework for farm, forest, transport and building work, first as a mod for Farming Simulator 25."
    accent = "#3f9a52"
    ink = "#23261a"
    sky8 = "3B"
    sky16 = ("#88c8c0", "#98d0b8", "#a0d0a8", "#b8d8a0", "#d8e098", "#f0e090", "#f8d080")
    sky = ("#a5d8d2", "#e6efc4", "#ffe3a0")
    cloud = ("#ffffff", "#f6efd2")
    clouds = [(-40, -66), (60, -52), (150, -48), (-110, -50), (-170, -60), (206, -58), (-215, -46), (262, -50)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#704840", "#503038", "#382830")
    deep = ("#6b4238", "#2a1c22")
    mark = (48, -57)
    cuts = (22, 38, 52)
    seam = 52
    tagw = 0.72
    items = [(-15, "pine", 0), (104, "wheat", 2), (113, "wheat", 1), (122, "wheat", 2)]
    more = [(14, "bush", 2), (56, "wheat", 1)]

    def hero_old(self, era, c, v):
        """cranes and half built houses, left out where they would touch the name"""
        for x in (90, 226, -170):
            if not v.free(x, 0, 66, 48):
                continue
            c.put(self.sp("crane", era), x, 0)
            c.put(self.sp("house", era), x + 28, 1)

    def items_old(self, era, c, v):
        """rows of sprouts, then the tractor over them"""
        for x in list(range(-242, -20, 20)) + list(range(118, 300, 20)):
            c.put(self.sp("sprout", era), x, 2)
        super().items_old(era, c, v)
        c.put(self.sp("tractor", era), 0, 3)

    def hero_new(self, v):
        """the building site right of the seam"""
        return "".join(f'<use href="#cr" x="{x}"/>' for x in (90, 226) if x < v.right)

    def ground_new(self, v, x0, w):
        """ploughed earth: furrows on top, clods below"""
        a = int(x0 // 20) * 20
        c = int((x0 + w - a) // 10) + 1
        s = rect(x0, 0, w, 12, "url(#so)")
        s += (
            f'<path fill="url(#sr)" d="M{a} 5'
            + "q.6-5 5-5t5 5" * c
            + 'z"/>'
            + '<path fill="none" stroke="#e3a06f" stroke-width=".6" stroke-linecap="round" d="'
            + "".join(f"M{a + 10 * i + 1.6} 2.400Q{a + 10 * i + 3} .5 {a + 10 * i + 5} .5" for i in range(c))
            + '"/>'
        )
        s += (
            '<path fill="#b9805a" d="'
            + "".join(
                f"M{a + 20 * i + x} {y}h{q}q.6.9-.4 1.500h-{q - 0.6}q-1-.5-.2-1.500z"
                for i in range(c // 2 + 1)
                for x, y, q in ((3, 7, 2.6), (12, 8.6, 3), (17, 6.4, 1.8))
            )
            + '"/>'
        )
        return s

    def front_new(self, v):
        """wheat, tractor and the clods at its wheels"""
        return (
            self.uses(v)
            + tractor()
            + '<g fill="url(#wt)">'
            + "".join(f'<use href="#cl0" x="{x}" y="3.400"/>' for x in (47, 90))
            + "</g>"
        )

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS + PLANTS


def lugs(cx, cy, r, k):
    """path of the k tyre lugs around a wheel"""
    d = ""
    for i in range(k):
        a = 2 * math.pi * i / k
        d += f"M{n(cx + r * math.cos(a))} {n(cy + r * math.sin(a))}L{n(cx + (r - 2.6) * math.cos(a + 0.14))} {n(cy + (r - 2.6) * math.sin(a + 0.14))}"
    return d


def wheel(cx, cy, r, rim, k):
    """tyre, rim and bolts; r outer radius, rim radius of the rim"""
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#ty)"/><path stroke="#1d1d2b" stroke-width="1.700" d="{lugs(cx, cy, r - 0.2, k)}"/><circle cx="{cx}" cy="{cy}" r="{r - 3.2}" fill="none" stroke="#6b6b80" stroke-width=".5"/>'
    s += f'<path fill="none" stroke="#9494a8" stroke-width=".8" stroke-linecap="round" opacity=".7" d="M{cx - r * 0.82:.1f} {cy - r * 0.45:.1f}A{r * 0.935:.1f} {r * 0.935:.1f} 0 0 1 {cx - r * 0.2:.1f} {cy - r * 0.91:.1f}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{rim + 0.7}" fill="#2a2a38"/><circle cx="{cx}" cy="{cy}" r="{rim}" fill="url(#ri)"/><circle cx="{cx}" cy="{cy}" r="{rim * 0.72:.1f}" fill="#c5822f" opacity=".45"/><circle cx="{cx}" cy="{cy}" r="{rim * 0.66:.1f}" fill="url(#ri)"/>'
    q = rim * 0.5
    s += "".join(
        f'<circle cx="{n(cx + a * q)}" cy="{n(cy + b * q)}" r="{rim * 0.085:.1f}" fill="#6d4320"/>'
        for a, b in ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -0.87), (0.5, -0.87))
    )
    return (
        s
        + f'<circle cx="{cx}" cy="{cy}" r="{rim * 0.27:.1f}" fill="#b87530"/><circle cx="{cx - 0.2}" cy="{cy - 0.3}" r="{rim * 0.2:.1f}" fill="#fff3cf"/>'
    )


def tractor():
    """the tractor of the newest era"""
    s = '<ellipse cx="54" cy="3.200" rx="50" ry="2" fill="#2b1520" opacity=".35"/><g transform="translate(0 2)">'
    # exhaust, frame
    s += '<path fill="url(#me)" d="M73.500-44.500h4v7.500h1.500v6.500h-6.500V-37h1z"/><path fill="#fff" opacity=".4" d="M74-44h.8v13H74z"/><path fill="#4b4b60" d="M50-15h44v7H50z"/><path fill="#8c8ca2" d="M50-15h44v1.200H50z"/>'
    # hood
    s += '<path fill="url(#bo)" d="M57-31.500h41q3.500.2 3.800 4v10.500q0 3-3 3H57z"/><path fill="#fff" opacity=".35" d="M58-30.800h40q2 .2 2.700 1.500-1.500-.4-3-.4H58z"/><path fill="#6f1f35" opacity=".4" d="M57-17.500h44.700q0 3.500-3 3.500H57z"/>'
    s += '<path stroke="#7d2436" stroke-width=".9" stroke-linecap="round" d="M66.500-25.600h12M66.500-23.500h12M66.500-21.400h12"/><rect x="84" y="-25.300" width="9.500" height="4.600" rx=".8" fill="#fff4dc"/><path fill="#d85040" d="M85.400-23.500h6.700v1h-6.700z"/>'
    s += '<rect x="98" y="-28" width="3.600" height="5" rx="1.200" fill="#fffbe6"/>'
    # cab, one can look through
    s += '<path fill="url(#gs)" d="M33-48.500h26l1 26H33z"/><path fill="#4b4b60" d="M37-37q0-1 1-1t1.200 1l.6 5.500h3.700q1 0 1 1v5.500h-6.300z"/><path fill="none" stroke="#4b4b60" stroke-width="1.100" stroke-linecap="round" d="M53-25V-31.500M50.500-33 55-31"/>'
    s += '<path fill="#fff" opacity=".5" d="M37-34.500 48-48.500h3.500L38.500-32zM50-31 57.200-41v4L53-31z"/><path fill="url(#bo)" d="M32.500-48.500h2.700v26h-2.700zM45.200-48.500h2.200v26h-2.200zM56.800-48.500h2.700l.8 26h-2.900zM32.500-25.500H60v4H32.500z"/>'
    s += '<rect x="29.500" y="-51.700" width="33" height="3.700" rx="1.300" fill="url(#ro)"/><path fill="#5b3b4a" opacity=".3" d="M33-48h26.500v1.200H33z"/>'
    # sensor head
    s += '<path fill="none" stroke="#2f9fb5" stroke-width=".6" stroke-linecap="round" opacity=".75" d="M53-58.500q2 3 .3 6M55.500-60q3 4.500.4 9M38.800-58.500q-2 3-.3 6M36.300-60q-3 4.500-.4 9"/>'
    s += '<rect x="41.500" y="-56.500" width="9" height="5" rx="1.600" fill="url(#ro)"/><rect x="41.500" y="-54.600" width="9" height="1.500" fill="#29b6cf"/><circle cx="46" cy="-53.900" r=".7" fill="#eaffff"/><path fill="#3a3a4c" d="M55-54.300h4.600q.8 0 .8.8v1.800H55z"/><circle cx="59" cy="-53" r=".8" fill="#6fe3f2"/>'
    s += wheel(42, -15, 15, 9, 22) + wheel(88, -10, 10, 5.2, 16)
    # mudguard
    s += '<path fill="url(#bo)" d="M23.700-28Q30-34.500 40-34.500T61-28l-1.600.8Q52-31.300 42-31.300T25-27.200z"/><path fill="none" stroke="#fff" stroke-width=".6" stroke-linecap="round" opacity=".5" d="M27-29.900q6-3.900 13-3.900 6 0 11 1.500"/>'
    return s + "</g>"


DEFS = (
    grad("fa", (0, "#a9cf8c"), (1, "#dbe6ac"))
    + grad("so", (0, "#a9694a"), (1, "#74473a"))
    + grad("sr", (0, "#c98760"), (1, "#8f563f"))
    + grad("bo", (0, "#ef6a4e"), (0.6, "#d64a3f"), (1, "#a83444"))
    + grad("me", (0, "#a9a9bd"), (1, "#5c5c74"), x2=1, y2=0)
    + grad("ty", (0, "#56566c"), (1, "#26262f"), x2=0.7)
    + grad("ri", (0, "#ffd976"), (1, "#dc9433"), x2=0.7)
    + grad("gs", (0, "#c9efef"), (1, "#7fb9c6"))
    + grad("ro", (0, "#fffdf4"), (1, "#c9c4cc"))
    + grad("wt", (0, "#c98760"), (1, "#8f563f"))
    + '<path id="far" fill="url(#fa)" d="M0 1V-3Q8-8 17-9T36-4L39-7 41-6 44-10 46-8 50-12 53-9 55-11 59-7 61-9 65-5 72-3V1z"/><path id="cl0" d="M0 0q1-2.600 3-2t3 .6 1.600 1.400z"/>'
    + '<g id="cr"><path fill="none" stroke="#cf9668" stroke-width="1" d="M14.500 0V-44M18.500 0V-44M2-45.500H43M6-48.300H40L43-45.500"/><path fill="none" stroke="#cf9668" stroke-width=".5" d="M14.500-2l4-4-4-4 4-4-4-4 4-4-4-4 4-4-4-4 4-4-4-4M6-48l3 2.500 3-2.500 3 2.500 3-2.500 3 2.500 3-2.500 3 2.500 3-2.500 3 2.500 3-2.500 3 2.500 3-2.500M16.500-48V-52M35-45V-30"/>'
    '<path fill="#b9775a" d="M13-44h7v3.500h-7zM2-45h6v4H2z"/><path fill="#cf9668" d="M32-29.500h7v3.500h-7z"/><path fill="none" stroke="#b9775a" stroke-width=".5" d="M35-31.500l-3 2M35-31.500l4 2"/>'
    '<g transform="translate(28)"><path fill="#dcae80" d="M3-19.500h10V0H3zM25-8h10V0H25z"/><path fill="none" stroke="#c08a63" stroke-width="1.300" d="M2-19H36M2-9H36M2.500 0V-23.500M13.500 0V-23.500M24.500 0V-23.500M35.500 0V-23.500"/><path fill="#a9684f" d="M6-16h4v4H6zM6-6h4v4H6z"/></g></g>'
    + '<g id="wheat"><path fill="none" stroke="#b9792f" stroke-width=".7" d="M1.500 0Q2-4 1-7M4.500 0V-9M7.500 0Q7.500-4 8.300-6M10.500 0V-8M13.500 0Q13.500-6 13-9M16.500 0V-7M18.500 0Q18.500-3 19-6"/><path fill="#f4c04a" d="'
    + "".join(
        f"M{x} {y}q-1.900-2.600 0-5.500 1.900 2.900 0 5.500z"
        for x, y in ((1, -5.500), (4.5, -7.5), (8.3, -4.5), (10.5, -6.5), (13, -7.5), (16.5, -5.500), (19, -4.500))
    )
    + '"/><path stroke="#fff0b0" stroke-width=".5" stroke-linecap="round" d="M.6-9.500v2M4-11.500v2M7.900-8.500v2M10-10.500v2M12.600-11.500v2M16-9.500v2"/></g>'
)


def sign_wheel(x, y, r):
    """a wheel in the few strokes a small sign can carry"""
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#2a2633"/><circle cx="{x}" cy="{y}" r="{r - 0.5}" fill="none" stroke="#4b4558" stroke-width=".8" stroke-dasharray=".9 .8"/><circle cx="{x}" cy="{y}" r="{r * 0.56:.2f}" fill="url(#h)"/>'
    return (
        s
        + f'<circle cx="{x}" cy="{y}" r="{r * 0.2:.2f}" fill="#7a4a34"/><circle cx="{x}" cy="{y}" r="{r * 0.11:.2f}" fill="#fff0c4"/>'
    )


def sign():
    """right half of the sign, drawn in its 32 units; everything left of 16 is hidden behind the cells"""
    d, b = sign_sky("#a5d8cf", "#ffe9b8")
    d += (
        fade("r", "#f27a5e", "#b8303c")
        + fade("h", "#ffd25e", "#dc922e")
        + fade("u", "#8f5a40", "#4f2f2c")
        + fade("l", "#c4ecf4", "#7dbccf")
        + fade("x", "#9a98ac", "#55516a", x2=1, y2=0)
    )
    b += sign_cloud(24, 5.500) + '<path fill="#9ccf86" opacity=".7" d="M24 26Q30 20 36 22T45 21V27H24z"/>'
    b += '<path fill="url(#l)" d="M9 7H16.500V14H9z"/><path fill="url(#r)" d="M15.500 6.500h1.600L18.500 13H15.500z"/><path fill="#fff" d="M6.500 5q.2-1 1.200-1H18q1 0 1.200 1l.2 1.600H6.300z"/><path fill="#5d5a70" opacity=".35" d="M14 6h5.300l.1.700H14z"/>'
    b += '<path fill="url(#x)" d="M21.300 6h1.700v7h-1.700z"/><path fill="#55516a" d="M21 5.600q1.200-.6 2.300 0v.8H21z"/><path fill="#3a3546" d="M14 18.500H28V21.500H14z"/>'
    b += '<path fill="url(#r)" d="M16 12.300H26.500Q28.700 12.500 28.900 14.500V19.500H16z"/><path fill="#fff" opacity=".4" d="M16.500 12.800H26.300q.9.100 1.400.6H16.500z"/><path stroke="#7d1f30" stroke-width=".55" stroke-linecap="round" d="M19 15.200h4M19 16.500h4M19 17.800h4"/><rect x="26.300" y="14.700" width="2.600" height="1.900" rx=".7" fill="#ffe9a0"/>'
    b += (
        '<path fill="url(#u)" d="M14 26q4-.7 8 0t8 0 8 0 8 0V45H14z"/><path fill="#c98d5e" opacity=".6" d="M18 28.500q1-.8 2 0zM24 30q1.200-.9 2.400 0zM28.500 28.200q1-.7 1.900 0z"/>'
        + sign_wheel(10, 20, 7)
        + sign_wheel(24, 23, 4)
    )
    return d, b


LOOK = Fae()
