"""praetor: one set of rules, proven. Hero = a Roman gate with its barrier half open, a balance and tablets."""

from stage import grad, rect
from world import Project, fade, sign_sky

K = "#201838"
ARCH = "M47 0V-24Q48-33 58-33T69-24V0"


class Praetor(Project):
    """clear noon on a Roman road: the gate, the bronze balance and a cart of checked tablets"""

    name, tag, org = "praetor", "one set of rules, proven", "tekmora"
    says = "Keeps many repositories to one set of rules and proves it."
    accent = "#a81838"
    ink = "#140c30"
    sky8 = "31"
    sky16 = ("#70a0e8", "#80b0e8", "#90b8f0", "#a0c8f0", "#b0d0f0", "#c8e0f8", "#e0e8f0")
    sky = ("#74a6ea", "#abcdf2", "#e8eef4")
    cloud = ("#ffffff", "#d4e2f6")
    clouds = [(-42, -65), (128, -63), (176, -46), (-116, -52), (-182, -64), (226, -62), (-228, -44), (282, -50)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#887870", "#585060", "#383048")
    deep = ("#807068", "#2a2036")
    farw = 96
    tagw = 0.95
    cuts = (28, 54, 80)
    seam = 80
    mark = (58, -56)
    span = (-1, 125)
    items = [(-13, "milestone", 0), (131, "cypress", 0), (144, "cypress", 1)]
    more = [(12, "milestone", 1), (44, "cypress", 1), (70, "milestone", 0)]
    more_w = 92

    def hero_old(self, era, c, v):
        """nothing behind the road: the gate stands on it, see items_old"""

    def items_old(self, era, c, v):
        """cypresses and milestones, then cart, gate and balance in one drawing"""
        super().items_old(era, c, v)
        c.put(self.sp("gate", era), -2, 1)

    def hero_new(self, v):
        """nothing stands behind the hero in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """the road: large flat stones fitted to each other"""
        a = int(x0 // 24) * 24
        k = int((x0 + w - a) // 24) + 1
        s = rect(x0, 0, w, 12, "url(#rd)") + rect(x0, 0, w, 1.1, "#f8ecd4")
        seams = "".join(f"M{a + 24 * i} 4.800l8 .4 8-.8 8 .4M{a + 24 * i} 9.500l6-.3 9 .6 9-.3" for i in range(k))
        joints = "".join(f"M{a + 24 * i + x} {y}l{dx} {dy}" for i in range(k) for x, y, dx, dy in ROAD_JOINTS)
        lights = "".join(f"M{a + 24 * i + x} {y}h3" for i in range(k) for x, y in ((1, 5.8), (9, 1.8), (14, 6.8)))
        s += f'<path fill="none" stroke="#585870" stroke-width=".9" stroke-linejoin="round" d="{seams}{joints}"/>'
        return s + f'<path fill="none" stroke="#f8ecd4" stroke-width=".7" stroke-linecap="round" d="{lights}"/>'

    def front_new(self, v):
        """cypresses and milestones, then gate, cart and balance"""
        gate = wall() + portcullis() + tower(32) + tower(71) + banner(34) + banner(73)
        return self.uses(v) + gate + cart() + scale()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


ROAD_JOINTS = ((5.5, 1, 1.2, 4.1), (17.5, 1, -1, 3.4), (11.5, 5.2, 1, 4.2), (22.5, 4.6, -1, 4.9), (3, 9.6, -0.4, 2.4))


def tower(x):
    """one gate tower: plinth, ashlar shaft, cornice, merlons and an arched window"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    merlons = "".join(f"M{x + m} -50v-4h3v4z" for m in (-1, 5, 11))
    s += f'<path fill="url(#sn)" d="M{x} -48h13V0h-13z{merlons}M{x - 1} -50h15v3h-15zM{x - 1} -4h15v4h-15z"/></g>'
    joints = "".join(f"M{x + 0.5} {y}h12" for y in range(-43, -5, 5))
    joints += "".join(f"M{x + (3.5 if n % 2 else 7.5)} {y}v4" for n, y in enumerate(range(-43, -8, 5)))
    s += f'<path fill="none" stroke="#a08880" stroke-width=".6" d="{joints}"/>'
    s += rect(x + 9.6, -47, 3, 43, "#8a7490", ' opacity=".35"')
    s += f'<path stroke="#fff8e4" stroke-width=".9" d="M{x + 0.9} -46.500v42M{x - 0.4} -49.400h13.800"/>'
    return s + f'<path fill="{K}" d="M{x + 4} -38v-3.500q0-2.800 2.500-2.800t2.500 2.800v3.500z"/>'


def banner(x):
    """a crimson cloth with a swallow tail on a golden rod, no letters"""
    s = f'<path fill="url(#cr)" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M{x + 1} -34h7v19l-3.500-3.500-3.500 3.500z"/>'
    s += f'<path fill="#f8c848" d="M{x + 1.4} -32.500h6.200v1.200h-6.200zM{x + 4.5} -29l2.500 3.500-2.500 3.500-2.500-3.500z"/>'
    return s + f'<path stroke="#d89040" stroke-width="1.400" stroke-linecap="round" d="M{x + 0.3} -34.600h8.400"/>'


def wall():
    """the wall between the towers with one large arch and its ring of stones"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round" fill="url(#sn)">'
    merlons = "".join(f"M{x} -45v-4h5v4z" for x in (47, 55, 63))
    s += f'<path d="M45 0V-45H71V0H69V-24Q68-33 58-33T47-24V0z{merlons}"/></g>'
    s += '<path fill="none" stroke="#a08880" stroke-width=".6" d="M45.500-40h25M52-45v5M63-45v5M48-40v4M68-40v4"/>'
    s += '<path fill="none" stroke="#fff4d8" stroke-width="3.400" d="M46-1V-24Q46.500-35 58-35T70-24V-1"/>'
    s += '<path fill="none" stroke="#a08880" stroke-width=".8" d="M44.500-27l3.500.8M47.500-32l2.800 2.400M52.500-36l1.300 3.400M63.500-36l-1.300 3.400M68.500-32l-2.800 2.400M71.500-27l-3.500.8M44.500-18h3M44.500-9h3M68.500-18h3M68.500-9h3"/>'
    s += f'<path fill="none" stroke="{K}" stroke-width=".9" d="{ARCH}"/>'
    return s + f'<path fill="url(#br)" stroke="{K}" stroke-width=".8" d="M55.500-37.500h5l-1 5h-3z"/>'


def portcullis():
    """the barrier in the arch, raised half way"""
    bars = "".join(f"M{x} {top}V-15" for x, top in ((50, -29.5), (54, -32.5), (58, -33), (62, -32.5), (66, -29.5)))
    s = f'<path stroke="#585870" stroke-width="1.800" d="{bars}M47.500-26h21M47.500-19h21"/>'
    s += f'<path fill="#585870" d="{"".join(f"M{x - 0.9} -15h1.800l-.9 2z" for x in (50, 54, 58, 62, 66))}"/>'
    return (
        s
        + '<path stroke="#b8b8d0" stroke-width=".5" d="M49.500-28.500V-15M53.500-32V-15M57.500-32.500V-15M61.500-32V-15M65.500-28.500V-15M47.500-26.600h21M47.500-19.600h21"/>'
    )


def tablet(x, y, w, h):
    """one clay tablet with a single tick"""
    s = f'<path fill="url(#cl2)" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M{x} {y + h}v-{h - 1.5}q0-1.500 1.500-1.500h{w - 3}q1.500 0 1.500 1.500v{h - 1.5}z"/>'
    tick = f"M{x + w / 2 - 1.8} {y + h * 0.5}l1.400 1.500 2.400-3.200"
    return (
        s
        + f'<path fill="none" stroke="{K}" stroke-width="1.100" stroke-linecap="round" stroke-linejoin="round" d="{tick}"/>'
    )


def cart():
    """a low cart with four equal tablets, one tick on each"""
    s = f'<path fill="url(#wd)" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="M0-9h29v1h3v2h-3v1H0z"/>'
    s += "".join(tablet(x, -20, 6, 11) for x in (1, 8, 15, 22))
    for x in (7, 22):
        s += f'<circle cx="{x}" cy="-5" r="4.600" fill="#8a5638" stroke="{K}" stroke-width=".9"/>'
        s += f'<circle cx="{x}" cy="-5" r="3" fill="#b07848"/>'
        s += f'<path stroke="#583424" stroke-width=".8" d="M{x - 3} -5h6M{x} -8v6"/><circle cx="{x}" cy="-5" r="1.200" fill="#f8c848"/>'
    return s


def scale():
    """a large bronze balance with a level beam and two hanging pans"""
    s = '<path fill="none" stroke="#985828" stroke-width=".9" d="M85-22l6-15 5 15M111-22l6-15 5 15"/>'
    s += f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round" fill="url(#br)">'
    s += '<path d="M96 0v-3h3v-3h3v-32h4v32h3v3h3v3zM101-22h6v3h-6zM91-40h26v3H91zM103-40v-6h2v6z"/>'
    s += '<circle cx="104" cy="-39" r="3"/><circle cx="104" cy="-47" r="1.200"/></g>'
    s += f'<circle cx="104" cy="-39" r="1" fill="{K}"/><path stroke="#fff0b8" stroke-width=".8" d="M103-35v12M103-18v11M92-39.200h8M108-39.200h8"/>'
    for x in (91, 117):
        s += tablet(x - 3, -29, 6, 7)
        s += f'<path fill="url(#br)" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="M{x - 7} -22h14v1.500q-2 3.500-7 3.500t-7-3.500z"/>'
        s += f'<path stroke="#fff0b8" stroke-width=".8" d="M{x - 6} -21.200h11"/>'
    return s


DEFS = (
    grad("sn", (0, "#f4e6c4"), (1, "#c8b498"))
    + grad("cr", (0, "#d02844"), (1, "#881034"))
    + grad("br", (0, "#ffe098"), (0.5, "#e0a048"), (1, "#a06028"), x1=0.1, x2=0.9)
    + grad("cl2", (0, "#f09868"), (1, "#c06048"))
    + grad("wd", (0, "#c88858"), (1, "#805038"))
    + grad("rd", (0, "#e0d0b0"), (0.45, "#b8a898"), (1, "#807068"))
    + grad("cy", (0, "#58a060"), (1, "#20503c"), x1=0.2, x2=0.8)
    + grad("fa", (0, "#90acdc"), (1, "#bcd2ee"))
    + '<g id="far" fill="url(#fa)" opacity=".62"><path d="M0 0V-20H96V0H94V-4a4 4 0 0 0-8 0V0H82V-4a4 4 0 0 0-8 0V0H70V-4a4 4 0 0 0-8 0V0H58V-4'
    + "a4 4 0 0 0-8 0V0H46V-4a4 4 0 0 0-8 0V0H34V-4a4 4 0 0 0-8 0V0H22V-4a4 4 0 0 0-8 0V0H10V-4a4 4 0 0 0-8 0V0z"
    + "".join(f"M{x} -11h4v-3a2 2 0 0 0-4 0z" for x in range(1, 96, 6))
    + '"/><path fill="#d8e6f8" d="M0-20h96v1.500H0zM0-11h96v1.500H0z"/></g>'
    + f'<g id="cypress"><path fill="url(#cy)" stroke="{K}" stroke-width=".8" d="M5.500-33C8-29 10-20 10-13S9-3 5.500-3 1-6 1-13 3-29 5.500-33z"/>'
    + '<path fill="none" stroke="#88c878" stroke-width=".7" stroke-linecap="round" d="M3.500-22q1-2 1-4M2.500-13q1.500-2 1.500-4M4.500-7q1-1 1-3"/>'
    + '<path fill="#704838" d="M4.500-3h2v3h-2z"/></g>'
    + f'<g id="milestone" stroke="{K}" stroke-width=".8" stroke-linejoin="round"><path fill="url(#sn)" d="M2 0v-9q0-2.500 2.500-2.500T7-9v9z"/>'
    + '<path fill="url(#sn)" d="M1-2h7v2H1z"/><path stroke="#a08880" d="M3.500-6.500h2"/></g>'
)


def sign():
    """the sign in 32 units: the arch with the balance standing in it"""
    d, b = sign_sky("#74a6ea", "#d8e8f6")
    d += fade("w", "#f4e6c4", "#c8b498") + fade("m", "#f0b050", "#985820") + fade("r", "#d8c8a8", "#807068")
    b += rect(14, 28, 31, 17, "url(#r)") + rect(14, 28, 31, 0.9, "#f8ecd4")
    gate = "M5 28V5h2V3h2v2h3V3h2v2h4V3h2v2h3V3h2v2h2v23h-3V15q0-7-8-7t-8 7v13z"
    b += f'<path fill="url(#w)" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="{gate}"/>'
    b += '<path fill="none" stroke="#985820" stroke-width=".8" d="M10.500 14 8 19.500M10.500 14 13 19.500M21.500 14 19 19.500M21.500 14 24 19.500"/>'
    b += f'<g fill="url(#m)" stroke="{K}" stroke-width=".5" stroke-linejoin="round">'
    b += '<path d="M15 10h2v3h6v2h-6v11h3v2h-8v-2h3V15H9v-2h6z"/>'
    b += '<path d="M7.500 19h6q-.5 2.500-3 2.500t-3-2.500zM18.500 19h6q-.5 2.500-3 2.500t-3-2.500z"/></g>'
    return d, b + '<circle cx="16" cy="10.500" r="1.200" fill="#f8c848"/>'


LOOK = Praetor()
