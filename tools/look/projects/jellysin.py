"""jellysin: plugins for Jellyfin. Hero = a jellyfish whose arms end in plugs, coral sockets on a sandy sea floor."""

from stage import grad, rect
from world import Project, fade, sign_sky

K = "#301850"


class Jellysin(Project):
    """under water: the jellyfish, two plugs in their sockets and one still free"""

    name, tag, org = "jellysin", "plugins for Jellyfin", "jellysin"
    says = "Independent plugins for Jellyfin and the tools to release them."
    accent = "#aa5cc3"
    ink = "#1c0c40"
    sky8 = "32"
    sky16 = ("#a098e8", "#98a8e8", "#98b8e8", "#90c8e0", "#90d8d8", "#a8e0d0", "#c8e8d0")
    sky = ("#a090e4", "#90cce0", "#c6ecd4")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("17", "07")
    deep16 = ("#a07068", "#805060", "#583858")
    deep = ("#9a6a66", "#2c1a3c")
    farw = 96
    tagw = 0.8
    cuts = (42, 66, 86)
    seam = 86
    mark = (64, -57)
    span = (6, 117)
    more = [(10, "grass", 1), (44, "coral", 1), (70, "grass", 2)]
    more_w = 92
    items = [(-9, "grass", 1), (35, "coral", 1), (52, "grass", 2), (95, "coral", 2), (112, "grass", 1)]

    def hero_old(self, era, c, v):
        """bubbles and fish where nothing covers the name, then the jellyfish"""
        for name, spots in (("bubble", BUBBLES), ("fish", FISH)):
            for x, y in spots:
                sp = self.sp(name, era)
                if v.free(x, y, sp.w, sp.h) and y - sp.h > v.top:
                    c.put(sp, x, y)

    def items_old(self, era, c, v):
        """plants on the sand (4 shades: two of every five, so the gaps differ), then the jellyfish"""
        for n, (x, s, d) in enumerate(sorted(self.spots(v))):
            if era or n % 5 in (0, 3):
                c.put(self.sp(s, era), x, 1 + (d > 1))
        c.put(self.sp("jelly", era), -4, 1)

    def hero_new(self, v):
        """light from above, bubbles and fish"""
        s = '<path fill="#fff" opacity=".13" d="M20-70h9L70 0H50zM96-70h6L150 0h-20zM-80-70h7L-30 0h-18zM160-70h7L214 0h-16z"/>'
        for x, y in BUBBLES:
            if v.left - 9 < x < v.right and y - 11 > v.top and v.free(x, y, 9, 11):
                s += f'<use href="#bubble" x="{x}" y="{y}"/>'
        for x, y in FISH:
            if v.left - 12 < x < v.right and y - 7 > v.top and v.free(x, y, 12, 7):
                s += f'<use href="#fish" x="{x}" y="{y}"/>'
        return s

    def ground_new(self, v, x0, w):
        """sand with ripples, shells and pebbles"""
        a = int(x0 // 24) * 24
        k = int((x0 + w - a) // 24) + 1
        s = rect(x0, 0, w, 12, "url(#sa)")
        s += f'<path fill="#fbe6bc" d="M{a} 1.400' + "q3-1.400 6-.4t6 0 6 .2 6 .2" * k + f'V0H{a}z"/>'
        marks = "".join(
            f"M{a + 24 * i + x} {y}q{n / 2}-1.200 {n} 0"
            for i in range(k)
            for x, y, n in ((1, 4.4, 7), (13, 3.6, 6), (7, 7.6, 8), (18, 9, 5), (0, 10.4, 5))
        )
        s += f'<path fill="none" stroke="#bc8468" stroke-width=".8" stroke-linecap="round" d="{marks}"/>'
        for i in range(k):
            x = a + 24 * i
            s += f'<path fill="#fff4ea" d="M{x + 9} 6q0-2.800 2.200-2.800T{x + 13.4} 6z"/><path stroke="#d89090" stroke-width=".3" d="M{x + 11.2} 6v-2.700M{x + 11.2} 6 {x + 9.7} 4M{x + 11.2} 6l1.500-2"/>'
            s += f'<ellipse cx="{x + 20}" cy="6" rx="1.400" ry=".9" fill="#e87888"/>'
        return s

    def front_new(self, v):
        """plants, then arms, dome, corals and plugs"""
        return self.uses(v) + arms() + bell() + block(7, 24, -9) + block(67, 24, -8) + plugs()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


BUBBLES = [(24, -44), (101, -49), (113, -37), (-92, -24), (138, -46), (190, -30), (-140, -48), (236, -52)]
BUBBLES += [(42, -74), (96, -92), (16, -118), (70, -150), (-30, -90), (110, -66), (30, -186)]
FISH = [(108, -42), (-46, -26), (146, -26), (-112, -40), (210, -44), (14, -66), (84, -76), (48, -108)]

DOME = "M33-33C33-45 45-56.500 64-56.500S95-45 95-33q-1 2.500-4 2.500t-5-1.800q-2 1.800-5 1.800t-5-1.800q-2 1.800-5 1.800t-5-1.800q-2 1.800-5 1.800t-5-1.800q-2 1.800-5 1.800t-5-1.800q-2 1.800-5 1.800T33-33z"

ARMS = (
    "M43-32C41-27 38-25 30-23S20-24 19-19",
    "M59-32C57-28 57-22 61-18S75-15 77-20 79-21 79-19",
    "M84-32C85-27 90-26 96-28S107-29 109-24",
)
THREADS = "M50-32q-4 4-1 9t-2 6M70-32q4 5 0 9t1 4M92-32q2 6-1 10t1 5"


def arms():
    """threads and thick arms with a light and a dark side"""
    s = f'<path fill="none" stroke="{K}" stroke-width="2.600" stroke-linecap="round" d="{THREADS}"/>'
    s += f'<path fill="none" stroke="#9850b8" stroke-width="1" stroke-linecap="round" d="{THREADS}"/>'
    d = "".join(ARMS)
    for colour, width, move in ((K, 5, ""), ("url(#ar)", 3, ""), ("#e8a8f0", 0.8, "translate(-.8 -.8)")):
        s += f'<path fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" transform="{move}" d="{d}"/>'
    return s


def bell():
    """the glowing dome and its friendly face"""
    s = '<ellipse cx="64" cy="-43" rx="42" ry="24" fill="url(#gw)"/>'
    s += f'<path fill="url(#be)" stroke="{K}" stroke-width="1.100" stroke-linejoin="round" d="{DOME}"/>'
    s += '<path fill="#8c40b0" opacity=".45" d="M86-52q9 8 9 19-3 3-8 1 4-9-1-20z"/>'
    s += '<path fill="none" stroke="#f0c0f4" stroke-width="1" stroke-linecap="round" opacity=".55" d="M55-53q-10 4-13 14M66-54v5M77-52q8 4 11 12"/>'
    s += '<path fill="none" stroke="#f4c8f8" stroke-width="1.800" stroke-linecap="round" opacity=".8" d="M34.500-35.500q14 3 29.500 3t29.500-3"/>'
    s += '<path fill="#fff" opacity=".6" d="M38-41q2-10 14-13.500 3 0 1 1.500-9 3-12 12-2 3-3 0z"/>'
    for x in (56.5, 72.5):
        s += f'<ellipse cx="{x}" cy="-43" rx="2.600" ry="3.600" fill="#281040"/><circle cx="{x - 0.8}" cy="-44.500" r="1.100" fill="#fff"/><circle cx="{x + 0.9}" cy="-41.500" r=".5" fill="#fff"/>'
    s += '<path fill="#70205c" stroke="#281040" stroke-width=".8" stroke-linejoin="round" d="M61-40h7q-.5 3.500-3.500 3.500T61-40z"/>'
    s += '<ellipse cx="51" cy="-39" rx="2.600" ry="1.300" fill="#f06ca0" opacity=".8"/><ellipse cx="78" cy="-39" rx="2.600" ry="1.300" fill="#f06ca0" opacity=".8"/>'
    return s + "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fbe4fc" opacity=".8"/>'
        for x, y, r in ((45, -46, 1), (49, -35.5, 0.8), (67, -51, 1.2), (84, -46, 0.9), (88, -39, 0.7))
    )


def block(x, w, top):
    """a coral block with two knobs, a socket on top and pores"""
    mid = x + w / 2
    s = f'<g stroke="{K}" stroke-width="1.100" stroke-linejoin="round" fill="url(#co)">'
    s += f'<path d="M{x + 1} {top}v-1.500q0-1.800 1.500-1.800t1.500 1.800v3zM{x + w - 4} {top}v-3.500q0-1.800 1.500-1.800t1.500 1.800v6z"/>'
    s += f'<path d="M{x} 1V{top + 5}q0-3 3-3v-2h{w - 6}v2q3 0 3 3V1z"/></g>'
    s += f'<path fill="#502048" d="M{mid - 6} {top + 0.3}h12v1.500q0 1.200-1.200 1.200h-9.600q-1.200 0-1.200-1.200z"/>'
    s += f'<path fill="#a83c68" opacity=".55" d="M{x + w - 5} {top + 2.5}q4 1 4.400 3V0h-4.400z"/>'
    s += f'<path fill="none" stroke="#ffd0b0" stroke-width=".8" stroke-linecap="round" d="M{x + 2} {top + 5}v-1.500q.5-1.500 2-1.500h2M{mid + 6} {top + 0.8}h3"/>'
    return s + "".join(
        f'<circle cx="{x + dx}" cy="{top + dy}" r="1.100" fill="#b84870"/>'
        for dx, dy in ((4, 6), (10, 4.5), (w - 8, 7), (w / 2, 7.5), (6.5, 8.5))
        if top + dy < -0.5
    )


def plug(x, y, prongs):
    """one plug: collar, body and, if it hangs free, its two metal prongs"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    if prongs:
        s += f'<path fill="#f8c850" d="M{x + 1} {y + 6}h2v4h-2zM{x + 5} {y + 6}h2v4h-2z"/>'
    s += f'<rect x="{x + 2}" y="{y - 2}" width="4" height="3" rx=".6" fill="#9850b8"/><path fill="url(#pl)" d="M{x} {y + 0.8}q0-.8.8-.8h6.400q.8 0 .8.8v4.400q0 2.800-4 2.800t-4-2.800z"/></g>'
    return (
        s
        + f'<path stroke="#aa5cc3" stroke-width="1" d="M{x + 1} {y + 3.5}h6"/><path stroke="#fff" stroke-width=".8" d="M{x + 1.5} {y + 1.2}h2"/>'
    )


def plugs():
    """two plugs sit in their sockets, the third swings free"""
    s = plug(15, -19, True) + plug(75, -18, True) + plug(106, -23, True)
    return (
        s
        + '<path fill="none" stroke="#fff6c0" stroke-width=".8" stroke-linecap="round" d="M104-15l-2 1.500M116-15l2 1.500M110-11v1.800"/>'
    )


CORAL = (
    "M7.500 12V8L3.500 5 2.500 2M7.500 8 8.500 4 7.500 1M7.500 10 11.500 7 13.500 4M4 5.500 5 2M11 7.500 10.500 3.500"
)

DEFS = (
    grad("be", (0, "#e49cec"), (0.5, "#c06ed4"), (1, "#8c46b4"), x1=0.2, x2=0.8)
    + '<radialGradient id="gw"><stop offset=".4" stop-color="#f4c0ff" stop-opacity=".75"/><stop offset="1" stop-color="#f4c0ff" stop-opacity="0"/></radialGradient>'
    + grad("ar", (0, "#c470d8"), (1, "#9a50bc"))
    + grad("co", (0, "#f89c84"), (1, "#c04c72"))
    + grad("pl", (0, "#ffffff"), (1, "#a8a8cc"), x2=1, y2=0)
    + grad("sa", (0, "#f4d29c"), (0.5, "#d8a478"), (1, "#9a6a66"))
    + grad("fa", (0, "#8a96d2"), (1, "#94c4d4"))
    + '<path id="far" fill="url(#fa)" d="M4 0V-5Q6-17 14-17T27-13Q33-9 34 0H25Q25-11 17.500-11T10 0zM60 0Q61-11 67-11T75 0H71Q71-6 67.500-6T64 0z"/>'
    + '<g id="coral"><g transform="translate(0 -12)">'
    + f'<path fill="none" stroke="{K}" stroke-width="3.800" stroke-linecap="round" stroke-linejoin="round" d="{CORAL}"/>'
    + f'<path fill="none" stroke="#f48880" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="{CORAL}"/>'
    + '<path fill="none" stroke="#ffd0b0" stroke-width=".7" stroke-linecap="round" d="M2.200 2v1.500M6.800 1v2M13 4.200l-1 1.500"/></g></g>'
    + '<g id="grass"><g transform="translate(0 -13)" fill="none" stroke-linecap="round">'
    + '<path stroke="#1c6468" stroke-width="3" d="M3 13q-3-4 0-7t-1-6M10 13q2-4-1-7t2-5"/><path stroke="#38a080" stroke-width="1.600" d="M3 13q-3-4 0-7t-1-6M10 13q2-4-1-7t2-5"/>'
    + '<path stroke="#62cc98" stroke-width="1.800" d="M6.500 13q3-3 0-6t1-4"/></g></g>'
    + f'<g id="fish"><g transform="translate(0 -6)"><path fill="url(#fi)" stroke="{K}" stroke-width=".7" stroke-linejoin="round" d="M.5.800 3.500 2.500Q5.500-.3 9 .8T11.500 3Q10.500 5.500 7 5.500T3.500 4L.5 5.500 1.500 3z"/><circle cx="9" cy="2.400" r=".8" fill="{K}"/></g></g>'
    + grad("fi", (0, "#ffc860"), (1, "#e87038"))
    + '<g id="bubble"><g transform="translate(0 -11)" fill="#fff" fill-opacity=".2" stroke="#f0fcff" stroke-width=".7"><circle cx="4" cy="3.500" r="3.200"/><circle cx="6.500" cy="9.500" r="1.400"/><path fill="none" stroke-linecap="round" d="M2.300 3q.3-1.500 1.700-1.800"/></g></g>'
)


def sign():
    """right half of the sign in its 32 units: dome, face, arm and plug"""
    d, b = sign_sky("#a090e4", "#b0e4d8")
    b += '<path fill="#b0e4d8" d="M14 25.500h31V45H14z"/><path fill="#8cd4c8" d="M14 26h31v19H14z"/>'
    d += fade("j", "#e49cec", "#8c46b4") + fade("p", "#ffffff", "#a8a8cc")
    for colour, width in ((K, 3.4), ("#b462cc", 1.8)):
        b += f'<path fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" d="M16 13q1.500 2.500 0 4.500t0 5M24 13q1.500 2 0 3.500t0 3.500 0 3 0 2.500"/>'
    b += f'<path fill="url(#j)" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="M3.500 14Q3.500 2.800 16 2.800T28.500 14z"/>'
    b += '<path fill="none" stroke="#f4c8f8" stroke-width=".9" stroke-linecap="round" d="M19 5q5 1.500 6.500 5.500M5 13h22"/>'
    b += '<ellipse cx="20" cy="10" rx="1.200" ry="1.400" fill="#281040"/>'
    b += f'<path fill="#f8c850" stroke="{K}" stroke-width=".7" d="M13 26h1.400v3H13zM17.600 26H19v3h-1.400z"/><path fill="url(#p)" stroke="{K}" stroke-width=".9" d="M11.800 21.800h8.400V25q0 2.200-2.200 2.200h-4q-2.200 0-2.200-2.200z"/>'
    b += '<path stroke="#aa5cc3" stroke-width="1" d="M12.300 24h7.400"/>'
    return d, b


LOOK = Jellysin()
