"""goenvoy: messenger between services. Hero = mail steamer on its way between islands, the ground = the sea."""

from stage import grad, n
from world import Project, fade, sign_cloud, sign_sky


def window(x, y, w, h):
    """a round cornered window with a glint"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx=".7" fill="url(#gl)"/><path fill="#fff" opacity=".45" d="M{x + 0.4} {y + h - 1}l{n(w * 0.55)}-{h - 1.4}h.9l-{n(w * 0.55)} {h - 1.4}z"/>'


class Goenvoy(Project):
    """a mail ship on its way, with lighthouses and buoys along the coast"""

    name, tag, org = "goenvoy", "Go clients for media services", "golusoris"
    says = "One Go module with a client for each media service."
    accent = "#d2453f"
    ink = "#10263a"
    sky8 = "3C"
    sky16 = ("#58b8d0", "#70c0d0", "#88d0d0", "#98d8d0", "#b8e0c8", "#d8e8b8", "#f8e0a0")
    sky = ("#6fcbd8", "#bfe8dd", "#ffe3b0")
    cloud = ("#ffffff", "#e3f1ee")
    clouds = [(-40, -66), (94, -41), (150, -48), (-110, -50), (-170, -60), (206, -58), (-215, -46), (262, -50)]
    deep4, deep8 = ("1", "0"), ("1C", "0C")
    deep16 = ("#307890", "#285878", "#183860")
    deep = ("#2f7f9a", "#12304f")
    farw = 96
    tagw = 0.8
    mark = (66, -56)

    def hero_old(self, era, c, v):
        """lighthouses, the ship, and smoke only where a whole puff fits"""
        for x in (-206, -114, 128, 236):
            if v.whole(x, 45) and v.free(x, 4, 24, 48):
                c.put(self.sp("light", era), x, 4)
        c.put(self.sp("ship", era), 2, 4)
        for x, y in SMOKE:
            if v.free(x, y, 16, 7) and y - 7 > v.top:
                c.put(self.sp("smoke", era), x, y)

    def items_old(self, era, c, v):
        """buoys in the water and gulls above it"""
        for x in (-44, -150, 176, 300):
            if v.free(x, 5, 12, 18):
                c.put(self.sp("buoy", era), x, 5)
        for x, y in GULLS:
            if v.free(x, y, 11, 4):
                c.put(self.sp("gull", era), x, y)

    def hero_new(self, v):
        """lighthouses where a whole one fits, then the ship"""
        s = "".join(f'<use href="#li" x="{x}" y="2"/>' for x in (128, 236) if v.whole(x, 45))
        return s + ship()

    def ground_new(self, v, x0, w):
        """the sea as rows of waves"""
        a = int(x0 // 24) * 24
        c = int((x0 + w - a) // 24) + 1

        def wave(y, d):
            """one row of waves at height y, d deep, filled to the bottom of the band"""
            return f"M{a} {y}" + "q3-{0} 6-{0}t6 {1} 6 {1} 6-{1}".format(d, d) * c + f"V13H{a}z"

        s = f'<path fill="#e8fbf4" d="{wave(1.2, 1.1)}"/><path fill="url(#wa)" d="{wave(2, 1.1)}"/>'
        s += f'<path fill="url(#wb)" transform="translate(9 3.600)" d="{wave(1.500, 0.9)}"/><path fill="url(#wc)" transform="translate(-4 7)" d="{wave(1.200, 0.8)}"/>'
        light = "".join(
            f"M{a + 24 * i + x} {y}h{q}"
            for i in range(c)
            for x, y, q in ((3, 4.4, 4), (15, 3.6, 3), (10, 7.6, 5), (21, 9.8, 3.5), (1, 10.6, 3))
        )
        s += f'<path stroke="#eafff8" stroke-width=".5" stroke-linecap="round" opacity=".6" d="{light}"/>'
        # foam at the bow, broken light of the hull
        s += '<path fill="#fff" d="M97 2.800q3-.5 4.500-3.300 1.200 1.700 3 1.300 1.700-.4 2.500-1.900 1 2 3 2.300 3 .4 5.500 1.600 1.500.6 3 .5-4 1.200-9 1T97 2.800z"/><path fill="#d8485a" opacity=".22" d="M62 5h34q-3 1.500-10 1.600-14 .3-24 0z"/>'
        return s

    def front_new(self, v):
        """what floats in front of the ship"""
        s = "".join(f'<use href="#bu" x="{x}" y="4"/>' for x in (176, 300) if x < v.right)
        return s + "".join(
            f'<path fill="none" stroke="#fff" stroke-width="1.100" stroke-linecap="round" stroke-linejoin="round" d="M{x + 1} {y - 3}q2.500-.5 4.500 2.200 2-2.700 4.500-2.200"/>'
            for x, y in GULLS
            if self.seam < x < v.right
        )

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


SMOKE = [(34, -54), (20, -53)]
GULLS = [(112, -36), (104, -52), (142, -50), (-104, -40)]

HULL = "M3.500-13H87.500V-18.500H116.500Q113-9 101.500 4.500H17Q14-6 6-9.500 3.800-10.500 3.500-13z"


def ship():
    """the ship of the newest era, hull first"""
    s = '<path fill="#0f2f4a" opacity=".25" d="M14 4h90l6 2H10z"/>'
    # mast and flag
    s += '<path stroke="#7a4638" stroke-width="1.600" d="M86-13.500V-52.500"/><path stroke="#b9785a" stroke-width=".5" d="M85.500-13.500V-52.500"/><path stroke="#7a4638" stroke-width=".9" stroke-linecap="round" d="M82-43.500H89.500"/>'
    s += '<path stroke="#3a566c" stroke-width=".3" fill="none" d="M86-52 59-46M86-51 112-19"/>'
    s += '<path fill="url(#fl)" d="M87-52.500q2.400 1.300 4.800.2t4.700.1l-2.200 2.600 2.200 2.800q-2.300-.9-4.700.1t-4.800-.1z"/><path fill="#8e2a37" opacity=".35" d="M91.400-52.100q1.300-.3 1.900-.6l-.3 5.600q-1 .3-1.600.4z"/>'
    # funnel
    s += '<path fill="url(#fu)" d="M39.500-54.500h16v19h-16z"/><path fill="url(#ft)" d="M39.500-54.500h16v3.500h-16z"/>'
    # upper house
    s += '<path fill="url(#wh)" d="M37.500-35.500h41v10h-41z"/><path fill="url(#ws)" d="M74.500-35.500h4v10h-4z"/><path fill="#6f7f9d" opacity=".35" d="M37.500-27.200h41v1.700h-41z"/>'
    s += (
        "".join(window(x, -32.4, 5, 3.6) for x in (42, 50, 58, 66))
        + '<path fill="#fff" d="M36.800-36.200h42.400v1.300H36.800z"/>'
    )
    # lower house
    s += '<path fill="url(#wh)" d="M27.500-25.500h55v12.500h-55z"/><path fill="url(#ws)" d="M77.500-25.500h5v12.500h-5z"/><path fill="#6f7f9d" opacity=".3" d="M27.500-15.200h55v2.200h-55z"/><path fill="#48587a" opacity=".25" d="M37.500-24.200h41.500v1h-41.500z"/>'
    s += (
        "".join(window(x, -22.2, 5, 4.2) for x in (32, 40, 48, 56, 64))
        + '<path fill="#fff" d="M26.800-26.200h56.400v1.300H26.800z"/>'
    )
    s += '<rect x="71.500" y="-22.500" width="5" height="9.500" rx=".6" fill="url(#do)"/><circle cx="75.300" cy="-17.500" r=".5" fill="#ffd970"/><rect x="72.600" y="-21.300" width="2.800" height="2.600" rx=".4" fill="#7cc6de"/>'
    s += '<g transform="translate(69 -29.800)"><circle r="0"/></g><circle cx="73" cy="-30.500" r="1.900" fill="#ef6b4f"/><circle cx="73" cy="-30.500" r="1" fill="#fff6e6"/>'
    # bridge
    s += (
        '<path fill="url(#wh)" d="M59.500-44.500h21v9.200h-21z"/><path fill="url(#ws)" d="M77-44.500h3.500v9.200H77z"/>'
        + "".join(window(x, -41.3, w, 4.2) for x, w in ((61.5, 4.3), (66.7, 4.3), (71.8, 4.3), (77, 2.6)))
    )
    s += '<path fill="url(#ye)" d="M58-46.500h24q.8 0 .8.8v1.500H57.200v-1.500q0-.8.8-.8z"/><path fill="#fff" opacity=".6" d="M58.200-46.100h23.600v.5H58.200z"/><path fill="#48587a" opacity=".3" d="M59.500-44.200h21v.9h-21z"/>'
    # hull
    s += f'<clipPath id="hu"><path d="{HULL}"/></clipPath><path fill="url(#hl)" d="{HULL}"/><g clip-path="url(#hu)"><path fill="url(#bo)" d="M0-4.200H120V6H0z"/><path fill="#fff" opacity=".9" d="M0-12.300H88V-15.200H120v1.200H89.300v2.900H0z"/>'
    s += '<path fill="#0d2540" opacity=".33" d="M118-19Q112-8 99 6h20z"/><path fill="#fff" opacity=".13" d="M88-18.500h29v3.300H88zM0-13h88v.7H0z"/><path fill="#0d2540" opacity=".35" d="M0-5h120v.9H0z"/><path stroke="#0d2540" stroke-width=".25" opacity=".45" d="M0-8.500h120M26-13V4M52-13V4M78-13V4M97-15V4"/></g>'
    s += "".join(
        f'<circle cx="{x}" cy="-8" r="2" fill="#dbe7ee"/><circle cx="{x}" cy="-8" r="1.400" fill="#173a5c"/><path fill="#8ed8ea" d="M{x - 1.1}-8.300a1.200 1.200 0 0 1 1.300-1q-.9.300-1.300 1z"/>'
        for x in (22, 32, 42, 52, 62, 72, 82)
    )
    s += '<path fill="none" stroke="#e9b04a" stroke-width=".8" stroke-linecap="round" d="M109-13v3.400M107-11q.3 1.800 2 1.800t2-1.800M108.200-12.300h1.600"/>'
    # rails
    s += '<path stroke="#eef6f8" stroke-width=".5" fill="none" d="M83-16h4.500M85-16v3M112-21.500h3.500M112-21.500v3M115.500-21.500l.5 3M28-28.500h9M29-28.500v3M33-28.500v3"/>'
    # letter on the front deck
    s += '<path fill="#0d2540" opacity=".25" d="M90-19h23l-1 .9H89z"/><rect x="89.500" y="-32.500" width="22" height="14" rx=".9" fill="url(#en)"/><path fill="#d9ab78" d="M90.200-18.700 98.300-26l2.200 1.700 2.200-1.700 8.100 7.300q-.2.200-.6.200H90.800q-.4 0-.6-.2z" opacity=".45"/>'
    s += '<path fill="#fffaf0" d="M89.700-32.200q.3-.3.7-.3h20.200q.4 0 .7.300L101.700-24q-1.200.9-2.400 0z"/><path fill="none" stroke="#c99560" stroke-width=".5" d="M89.800-32 99.300-24q1.200.9 2.400 0L111.200-32"/>'
    s += '<circle cx="100.500" cy="-24.600" r="2.900" fill="#a92f3f"/><circle cx="100.300" cy="-24.900" r="2.500" fill="#e2504f"/><path fill="none" stroke="#ffc9b8" stroke-width=".6" stroke-linecap="round" d="M98.700-25.400q.5-1.200 1.700-1.200"/>'
    return s


DEFS = (
    grad("fa", (0, "#8fc6cf"), (1, "#d5e7d3"))
    + grad("gl", (0, "#9be0ee"), (1, "#2d6f94"))
    + grad("wh", (0, "#fffdf6"), (1, "#ece4dc"))
    + grad("ws", (0, "#cfd0e0"), (1, "#aeb2cc"))
    + grad("hl", (0, "#3f86b3"), (0.35, "#2a6090"), (1, "#1d4470"))
    + grad("bo", (0, "#ea5f52"), (1, "#a32f42"))
    + grad("fu", (0, "#f08a5c"), (0.35, "#e4604a"), (1, "#a23644"), x2=1, y2=0)
    + grad("ft", (0, "#a4604a"), (1, "#5d3038"), x2=1, y2=0)
    + grad("fl", (0, "#f4745a"), (1, "#c23c48"))
    + grad("ye", (0, "#ffd673"), (1, "#e19a35"))
    + grad("do", (0, "#c27a55"), (1, "#844936"))
    + grad("en", (0, "#fff3d6"), (1, "#f0cc96"))
    + grad("wa", (0, "#6fd3cf"), (0.5, "#46adb9"), (1, "#3891a8"))
    + grad("wb", (0, "#4db4bf"), (1, "#3a94ab"))
    + grad("wc", (0, "#3d9cb1"), (1, "#2f7f9a"))
    + grad("lw", (0, "#fffdf6"), (0.55, "#f4ece2"), (1, "#b9bdd2"), x2=1, y2=0)
    + grad("lr", (0, "#f28064"), (0.55, "#e2574b"), (1, "#a23644"), x2=1, y2=0)
    + grad("is", (0, "#8ecb6d"), (1, "#3d8064"))
    + '<path id="far" fill="url(#fa)" d="M0 1Q6-2 8-6T14-9 18-5Q22-7 25-12T32-6 40 0V1zM54 1Q58-3 61-6T70-3L74 1z"/>'
    + '<g id="li"><path fill="url(#is)" d="M0 0Q2-6 8-7T21-7 29 0z"/><path fill="url(#lw)" d="M11-35h8L21-6H9z"/><path fill="url(#lr)" d="M10.800-31h8.500l.4 5H10.500zM10.100-19h9.800l.4 6H9.700z"/><path fill="#7a3d3c" d="M13-9q0-1.700 2-1.700t2 1.700v3h-4z"/><path fill="#285070" d="M14-25h2v3h-2zM14-16h2v3h-2z"/>'
    '<path fill="url(#ye)" d="M11-41h8v5h-8z"/><path fill="#fff" opacity=".8" d="M13-41h2v5h-2z"/><path fill="#7a3d3c" d="M8.700-36.200h12.600v1.900H8.700z"/><path fill="url(#lr)" d="M10-41q0-4 5-4.500 5 .5 5 4.500z"/><path fill="#ffe9a0" opacity=".45" d="M19-41 44-46V-32L19-36z"/></g>'
    + '<g id="bu"><path fill="url(#lr)" d="M4-9h4l2 7q1.500 1 .5 2.500h-9Q.5-1 2-2z"/><path fill="#fff6e6" d="M3.200-6h5.600l.6 2H2.600z"/><path fill="#7a3d3c" d="M5-13h2v4H5z"/><circle cx="6" cy="-14" r="1.300" fill="#ffd673"/></g>'
)


def sign():
    """right half of the sign, drawn in its 32 units; everything left of 16 is hidden behind the cells"""
    d, b = sign_sky("#6fcbd8", "#ffe7bd")
    d += (
        fade("e", "#fff4da", "#efc98f")
        + fade("r", "#f0705a", "#b4323f")
        + fade("h", "#3f86b3", "#1d4470")
        + fade("a", "#52bcc4", "#1f5f86")
        + fade("k", "#ea5f52", "#a32f42")
    )
    b += sign_cloud(25.500, 7)
    b += '<path fill="url(#e)" d="M14 6h11.300q.7 0 .7.700V19H14z"/><path fill="#d9ab78" opacity=".5" d="M16 14 18.500 12.500 25.800 18.600V19H14z"/><path fill="#fffaf0" d="M14 6h11.300q.4 0 .6.300L17.300 14.300Q16 15.300 14.700 14.300z"/><path fill="none" stroke="#c99560" stroke-width=".5" d="M25.900 6.400 17.300 14.300Q16 15.300 14.700 14.300"/>'
    b += '<circle cx="16" cy="14.200" r="3.400" fill="#8e2a37"/><circle cx="16" cy="14" r="3.100" fill="url(#r)"/><path fill="none" stroke="#ffc9b8" stroke-width=".55" stroke-linecap="round" d="M16.300 12q1.600.2 1.700 1.800"/>'
    b += '<path fill="url(#h)" d="M14 18.200H30.300Q28.600 22 25.500 25H14z"/><path fill="url(#k)" d="M14 22.300H27.600Q26.600 24 25 25.500H14z"/><path fill="#fff" d="M14 18H30.400q-.2 1-.7 1.500H14z"/><path fill="#0d2540" opacity=".25" d="M27 19.500h2.700Q28 23 25.500 25h-2.300Q26 22.500 27 19.500z"/>'
    b += "".join(
        f'<circle cx="{x}" cy="21" r=".85" fill="#dbe7ee"/><circle cx="{x}" cy="21" r=".55" fill="#173a5c"/>'
        for x in (18.5, 21.8)
    )
    b += '<path fill="#eafff8" d="M14 23.900q1.700-.9 3.400 0t3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0V45H14z"/><path fill="url(#a)" d="M14 24.600q1.700-.9 3.400 0t3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0V45H14z"/><path fill="#1f5f86" opacity=".5" d="M14 28q1.700-.9 3.400 0t3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0 3.400 0V45H14z"/><path stroke="#eafff8" stroke-width=".5" stroke-linecap="round" opacity=".6" d="M19 26.500h2.500M25 26.200h2M22 30h2.500M17.500 29.800h1"/>'
    return d, b


LOOK = Goenvoy()
