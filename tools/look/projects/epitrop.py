"""epitrop: tasks run in order. Hero = signal box and mast; one track splits into three and never runs back."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#281820"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'


class Epitrop(Project):
    """a signal box at early dawn: coloured levers, two signal arms, wagons on three tracks"""

    name, tag, org = "epitrop", "runs the task graph in order", "tekmora"
    says = "Agent runtime and task-graph engine: plans in Git, every step in a signed log."
    accent = "#2e5c8a"
    ink = "#141c30"
    sky8 = "32"
    sky16 = ("#a0b0e0", "#b0b8e0", "#c0c0e0", "#d0c8e0", "#e8d0d8", "#f8d8c8", "#f8e0b0")
    sky = ("#a4b6e4", "#dcd0e0", "#fcd8b4")
    cloud = ("#fbeef0", "#e4cede")
    clouds = [(116, -50), (-118, -52), (-176, -60), (160, -46), (214, -58), (-226, -44), (268, -50)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#585060", "#403848", "#282830")
    deep = ("#5a5262", "#242028")
    farw = 96
    tagw = 0.8
    namew = 0.9
    cuts = (42, 66, 76)
    seam = 76
    peak = -60
    mark = (76, -56)
    span = (-30, 127)
    whole = 129
    more = [(6, "lantern", 1)]
    more_w = 72

    def hero_old(self, era, c, v):
        """nothing behind the gravel: box and mast stand on it, see items_old"""

    def items_old(self, era, c, v):
        """lanterns and stands, then box, mast, tracks and the three wagons from back to front"""
        super().items_old(era, c, v)
        c.put(self.sp("box", era), 0, 1)
        c.put(self.sp("wagon_g", era), 106, 1)
        c.put(self.sp("mast", era), 88, 1)
        c.put(self.sp("tracks", era), -240, 12)
        c.put(self.sp("switch", era), -34, 3)
        c.put(self.sp("switch", era), -4, 3)
        c.put(self.sp("wagon_b", era), 80, 5)
        c.put(self.sp("wagon_r", era), 43, 9)

    def hero_new(self, v):
        """nothing behind the gravel in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """gravel bed with small stones"""
        return gravel(x0, w)

    def front_new(self, v):
        """lanterns and stands, then box, mast, tracks and wagons"""
        s = self.uses(v) + brickwork() + cabin() + roof()
        s += wagon(106, 1, "#48a050", "#88c878") + mast() + tracks()
        s += '<use href="#switch" x="-34" y="3"/><use href="#switch" x="-4" y="3"/>'
        return s + wagon(80, 5, "#3870b8", "#78a8e0") + wagon(43, 9, "#c83830", "#f07860")

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def box(x, y, w, h, fill, rx=0.6):
    """one outlined block"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{LINE}/>'


def gravel(x0, w):
    """gravel band with scattered stones"""
    s = rect(x0, 0, w, 12, "url(#gr)")
    start = int(x0 // 24) * 24 - 24
    stones = ((1, 1.5), (9, 0.8), (16, 2.6), (5, 6.5), (20, 7.5), (13, 9.8), (2, 11), (22, 3.8), (11, 4.5), (17, 11))
    for n in range(int((x0 + w - start) // 24) + 2):
        for idx, (dx, dy) in enumerate(stones):
            c = ("#b8aab0", "#706470", "#988a94")[idx % 3]
            s += f'<ellipse cx="{start + 24 * n + dx}" cy="{dy}" rx="1.3" ry=".8" fill="{c}"/>'
    return s + rect(x0, 0, w, 0.7, "#b8aab0")


def brickwork():
    """brick base with courses, two barred windows and an arched door"""
    s = box(31, -18, 52, 19, "url(#bk)")
    joints = ""
    for row, y in enumerate(range(-15, 1, 3)):
        joints += f"M31.500 {y + 0.5}h51"
        for x in range(32 + (row % 2) * 3, 83, 6):
            joints += f"M{x + 0.5} {y - 2}v2"
    s += f'<path stroke="#783830" stroke-width=".6" fill="none" d="{joints}"/>' + rect(31.5, -17.3, 51, 0.9, "#e8b090")
    for x in (38, 53):
        s += box(x, -12, 8, 7, "url(#gl)") + f'<path stroke="{K}" stroke-width=".8" d="M{x + 3.5} -12v7M{x} -8.500h8"/>'
        s += box(x - 1, -5, 10, 2, "#e8e0e0")
    s += f'<path fill="url(#wd)"{LINE} d="M68 1V-10q0-3.500 4.500-3.500t4.500 3.500V1z"/>'
    return (
        s
        + '<path stroke="#683018" stroke-width=".7" d="M72.500-12.500V1"/><circle cx="74.500" cy="-5" r=".8" fill="#f8d068"/>'
    )


def lever(x, colour, lean):
    """signal lever with its handle"""
    top = x + 4 + lean * 8 / 6
    s = f'<path stroke="{K}" stroke-width="2.800" stroke-linecap="round" d="M{x + 4} -21L{top:.1f} -31"/>'
    s += f'<path stroke="{colour}" stroke-width="1.400" stroke-linecap="round" d="M{x + 4} -21L{top:.1f} -31"/>'
    return s + box(f"{top - 2:.1f}", -33.5, 4, 3, colour, 1)


def cabin():
    """timber upper floor with tall windows, levers and the two floor beams"""
    s = box(29, -37, 56, 18, "url(#cr)")
    levers = (("#c83830", -1), ("#f8b030", 1), ("#3870b8", -1), ("#c83830", 1), ("#383040", -1))
    for n, (colour, lean) in enumerate(levers):
        x = 33 + 10 * n
        s += box(x, -36, 8, 15, "url(#gl)", 0.4)
        s += f'<path fill="#fff" opacity=".45" d="M{x + 1} -35h3l-3 7z"/>' + lever(x, colour, lean)
    return s + box(28, -20, 58, 2.4, "url(#wd)") + rect(29, -19.5, 56, 0.7, "#f8c890")


def roof():
    """hip roof of slate with a chimney"""
    s = box(70, -57, 6, 10, "url(#bk)") + box(69, -58.5, 8, 2.4, "#586078")
    s += f'<path fill="url(#sl)"{LINE} d="M29-38L40-50H74L85-38z"/>'
    rows = "M37-47h40M34-44h46M32-41h50"
    joints = "".join(f"M{x} -50v3M{x + 3} -47v3M{x} -44v3M{x + 3} -41v3" for x in range(40, 74, 6))
    s += f'<path stroke="#485070" stroke-width=".6" fill="none" d="{rows}{joints}"/>'
    s += rect(40, -49.6, 34, 1, "#d8d8f0")
    return s + box(27, -39, 60, 2.4, "url(#wd)") + rect(28, -38.5, 58, 0.7, "#f8c890")


def arm(x, y, rise):
    """semaphore arm with its white band"""
    s = f'<path fill="url(#rd)"{LINE} d="M{x} {y}l14 {-rise}v5l-14 {rise}z"/>'
    return (
        s + f'<path fill="#fff4e0" d="M{x + 9} {y - rise * 9 / 14 + 0.4:.1f}l2.200 {-rise * 2.2 / 14:.1f}v4.200'
        f'l-2.200 {rise * 2.2 / 14:.1f}z"/>'
    )


def mast():
    """signal mast with two arms, two lamps and a ladder"""
    s = f'<path stroke="{K}" stroke-width=".9" fill="none" d="M95.500-45V-3'
    s += "".join(f"M95 {y + 0.5}h4" for y in range(-44, -4, 4)) + '"/>'
    s += box(99, -57, 3, 55, "url(#pl)") + box(95, -3, 11, 3.5, "url(#ir)")
    s += f'<circle cx="100.500" cy="-58.500" r="2.400" fill="#f8b030"{LINE}/>'
    s += arm(102, -53, 0) + arm(102, -38, 9)
    for y, lamp in ((-52, "#f04838"), (-37, "#60c868")):
        s += box(93, y, 6, 6, "url(#ir)", 1.5) + f'<circle cx="96" cy="{y + 3}" r="1.700" fill="{lamp}"/>'
        s += f'<circle cx="95.400" cy="{y + 2.4}" r=".6" fill="#fff"/>'
    return s


def wagon(x, foot, colour, light):
    """small goods wagon with one plain block, wheels on the rail at y = foot"""
    s = f'<g transform="translate({x} {foot})">' + box(3, -13, 13, 8, colour) + rect(3.8, -12.3, 11.4, 1.4, light)
    s += box(2, -9, 1.2, 4, "#585868", 0.2) + box(15.8, -9, 1.2, 4, "#585868", 0.2) + box(1, -5, 17, 2.4, "url(#wd)")
    for cx in (4.5, 14.5):
        s += f'<circle cx="{cx}" cy="-2" r="2.200" fill="#505868"{LINE}/><circle cx="{cx}" cy="-2" r=".8" fill="#d8d0d8"/>'
    return s + "</g>"


def tracks():
    """the three tracks behind the splits, where the newest era begins"""
    ties = "".join(f"M{x + 0.5} {y}v4" for x in range(64, 340, 4) for y in (0, 4, 8))
    s = f'<path stroke="#6c4434" stroke-width="1.200" d="{ties}"/>'
    for y in (0, 4, 8):
        for dy, c, w in ((0.6, "#e8e8f8", 0.9), (1.6, K, 0.8), (2.5, "#b0a8b8", 0.8)):
            s += rect(64, y + dy - w / 2, 276, w, c)
    return s


def pole_hills():
    """pale hills with telegraph poles and sagging wires, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-6Q16-9 32-6T64-3 96-6V1z"/>'
    wires = "M-38-15.500Q-14-11 10-15.500Q34-11 58-15.500Q82-11 106-15.500M-38-12.500Q-14-8 10-12.500Q34-8 58-12.500Q82-8 106-12.500"
    s += f'<svg x="0" y="-20" width="96" height="21" viewBox="0 -20 96 21"><path fill="none" stroke="#8890b0" stroke-width=".6" d="{wires}"/></svg>'
    for x in (10, 58):
        s += (
            rect(x, -18, 1.8, 16, "#8890b0") + rect(x - 3, -17, 8, 1.2, "#8890b0") + rect(x - 2, -14, 6, 1.2, "#8890b0")
        )
    return s + "</g>"


def lamp_post():
    """lineside lantern"""
    s = '<g id="lantern">' + box(3, -8, 2, 8, "url(#ir)", 0.2) + box(2, -1, 4, 1.6, "#505868", 0.3)
    s += box(1, -13, 6, 6, "url(#ir)", 1) + rect(2, -12, 4, 4, "#f8c860") + rect(2, -12, 2, 2, "#fff4d0")
    return s + box(2, -14.6, 4, 1.8, "#505868", 0.5) + "</g>"


def switch_stand():
    """switch stand with weighted lever and round target"""
    s = '<g id="switch">' + box(3, -4, 6, 3.5, "url(#ir)")
    s += f'<path stroke="{K}" stroke-width="1.800" stroke-linecap="round" d="M5.500-3L2.500-9M8.500-3v-4"/>'
    s += f'<circle cx="2.500" cy="-10.500" r="2.600" fill="#f8b030"{LINE}/><circle cx="2.500" cy="-10.500" r=".9" fill="#c83830"/>'
    return s + box(7, -9, 3, 2.4, "#f8f0e0", 0.5) + "</g>"


DEFS = (
    grad("wd", (0, "#e09858"), (1, "#944c28"))
    + grad("bk", (0, "#c86854"), (1, "#8c3c34"))
    + grad("cr", (0, "#f8e4b8"), (1, "#d0a870"))
    + grad("gl", (0, "#d4ecf8"), (1, "#5890c0"))
    + grad("sl", (0, "#90a0c0"), (1, "#586488"))
    + grad("rd", (0, "#f06050"), (1, "#a82828"))
    + grad("pl", (0, "#f0eaf0"), (1, "#9890a0"), x2=1, y2=0)
    + grad("ir", (0, "#9098b0"), (1, "#404860"))
    + grad("gr", (0, "#948690"), (1, "#786a78"))
    + grad("fh", (0, "#aab0d0"), (1, "#ccbcd0"))
    + pole_hills()
    + lamp_post()
    + switch_stand()
)


def sign():
    """right half of the sign in 32 units: signal mast with two arms before the signal box"""
    d, b = sign_sky("#b8c4f0", "#fcd8b0")
    d += (
        fade("ec", "#f8e4b8", "#c89860")
        + fade("es", "#90a0c0", "#505c80")
        + fade("er", "#f06050", "#a82828")
        + fade("eg", "#d4ecf8", "#5890c0")
    )
    line = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'

    def block(x, y, w, h, fill):
        """one outlined block of the sign"""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx=".3" fill="{fill}"{line}/>'

    b += sign_cloud(24, 0.5) + rect(14, 25, 31, 20, "#786a78") + rect(14, 25, 31, 1.1, "#b8aab0")
    b += f'<path fill="url(#es)"{line} d="M5 14.500L9.500 9h8l4.500 5.500z"/>' + block(5, 15, 16, 10, "url(#ec)")
    b += block(7, 17, 13, 5, "url(#eg)") + rect(13, 18, 2, 4, "#f8b030") + rect(17, 18, 2, 4, "#3870b8")
    b += block(20, 5, 3, 20, "#e8e0e8") + block(23, 7, 6, 3, "url(#er)") + block(23, 13, 5, 3, "url(#er)")
    b += rect(26, 7.4, 1.6, 2.2, "#fff4e0") + rect(25, 13.4, 1.6, 2.2, "#fff4e0")
    b += f'<circle cx="21.500" cy="4" r="1.800" fill="#f8b030"{line}/>'
    return d, b


LOOK = Epitrop()
