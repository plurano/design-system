"""SnatchArr: missing media at a fair pace. Hero = a harbour claw crane with an hourglass in its tower."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#182040"


class SnatchArr(Project):
    """cool morning on the quay: claw crane, one reel lifted, the shelf with two gaps"""

    name, tag, org = "SnatchArr", "missing media, at a fair pace", "lusoris"
    replaced = "art that lusoris/SnatchArr supplies"
    says = "Fetches missing media at a pace every service allows."
    accent = "#c85010"
    ink = "#101838"
    sky8 = "31"
    sky16 = ("#88b0e8", "#98b8e8", "#a8c8e8", "#b8d8f0", "#c8e0f0", "#d8e8f0", "#e8f0e8")
    sky = ("#8cb4ea", "#bcd8f0", "#eef2e4")
    cloud = ("#ffffff", "#d0dcf0")
    clouds = [(-44, -64), (128, -62), (172, -46), (-116, -52), (-180, -64), (222, -62), (-225, -44), (280, -50)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#586888", "#384060", "#202840")
    deep = ("#56647e", "#1c2236")
    farw = 96
    tagw = 0.74
    cuts = (28, 54, 80)
    seam = 80
    mark = (61, -61)
    span = (-1, 121)
    items = [(-18, "crate", 0), (132, "barrel", 0)]
    more = [(20, "barrel", 1), (44, "crate", 1), (62, "barrel", 0)]
    more_w = 96

    def hero_old(self, era, c, v):
        """nothing behind the quay: the crane stands on it, see items_old"""

    def items_old(self, era, c, v):
        """crates and barrels, then shelf, crane and pile in one drawing"""
        super().items_old(era, c, v)
        c.put(self.sp("crane", era), -1, 1)

    def hero_new(self, v):
        """nothing stands behind the hero in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """quay of large cut stones under a light edge cap"""
        a = int(x0 // 24) * 24
        k = int((x0 + w - a) // 24) + 1
        s = rect(x0, 0, w, 12, "url(#st)") + rect(x0, 0, w, 1.1, "#e8f0f8") + rect(x0, 3, w, 0.8, K)
        for y in (4, 8):
            s += rect(x0, y, w, 0.7, "#c8d4e4") + rect(x0, y + 3.3, w, 0.7, "#48567a")
        cuts = "".join(f"M{a + 24 * i + x} {y}v{h}" for i in range(k) for x, y, h in STONE_JOINTS)
        chips = "".join(
            f"M{a + 24 * i + x} {y}l1.800-.3 1.400.7" for i in range(k) for x, y in ((7, 5.6), (19, 6.4), (2, 9.6))
        )
        s += f'<path stroke="{K}" stroke-width=".8" d="{cuts}"/>'
        return s + f'<path fill="none" stroke="#586888" stroke-width=".4" d="{chips}"/>'

    def front_new(self, v):
        """crates and barrels, then shelf, crane, claw and pile"""
        return self.uses(v) + tower() + hourglass() + shelf() + pile() + claw()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


STONE_JOINTS = ((11.5, 0, 3), (4.5, 4, 4), (16.5, 4, 4), (10.5, 8, 4), (22.5, 8, 4))


def reel(cx, cy, r, tone):
    """a film reel from the front: flange, four windows and the hub"""
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tone}" stroke="{K}" stroke-width=".9"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.76:.2f}" fill="url(#me)"/>'
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        s += f'<circle cx="{cx + dx * r * 0.43:.2f}" cy="{cy + dy * r * 0.43:.2f}" r="{r * 0.2:.2f}" fill="#506080"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.14:.2f}" fill="{K}"/>'
    shine = f"M{cx - r * 0.66:.2f} {cy - r * 0.2:.2f}q{r * 0.1:.2f}-{r * 0.4:.2f} {r * 0.46:.2f}-{r * 0.46:.2f}"
    return s + f'<path fill="none" stroke="#fff" stroke-width=".8" stroke-linecap="round" d="{shine}"/>'


def tower():
    """carriage, lattice legs, jib with counterweight and the engine house"""
    stays = "M60.500-61 103.500-56M60.500-61 41-55"
    s = f'<path fill="none" stroke="#607088" stroke-width=".9" d="{stays}"/>'
    s += f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<path fill="url(#or)" d="M59-61h3v5h-3zM73-56h38v2H73zM73-51h34v2H73zM107-54h4v4h-4z"/></g>'
    lattice = "M74-50 78-55 82-50 86-55 90-50 94-55 98-50 102-55 106-50"
    s += f'<path fill="none" stroke="#b85028" stroke-width=".9" stroke-linejoin="round" d="{lattice}"/>'
    braces = "M52-46 68-38M68-46 52-38M52-16 68-8M68-16 52-8"
    s += f'<path fill="none" stroke="{K}" stroke-width="2.800" d="{braces}"/>'
    s += f'<path fill="none" stroke="#e87828" stroke-width="1.400" d="{braces}"/>'
    s += f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<path fill="url(#or)" d="M48-46h4v40h-4zM68-46h4v40h-4zM44-7h32v4H44z"/>'
    s += '<path fill="#607088" d="M46-3h6v3h-6zM68-3h6v3h-6z"/>'
    s += '<path fill="url(#me)" d="M36-55h10v9H36z"/><path fill="url(#or)" d="M47-56h26v11H47z"/>'
    s += '<path fill="#c8e8f8" d="M61-52h8v5h-8z"/><path fill="#607088" d="M45-46h30v2H45z"/></g>'
    s += '<path stroke="#b85028" stroke-width="1" d="M50-51.500h8M50-49.500h8M65-52v5"/>'
    s += '<path stroke="#f8c068" stroke-width=".9" d="M47.800-55.200h24.400M73.500-55.500h33M49-45v-.5M49-42v34M69-42v34"/>'
    return s + '<circle cx="71" cy="-58" r="1.400" fill="#f8c848" stroke="#182040" stroke-width=".6"/>'


def hourglass():
    """the round frame with the glass: sand runs, one piece at a time"""
    s = f'<g stroke="{K}" stroke-width=".9"><path fill="#f8c068" d="M45-32h3v4h-3zM72-32h3v4h-3z"/>'
    s += '<circle cx="60" cy="-30" r="13" fill="url(#te)"/><circle cx="60" cy="-30" r="10.600" fill="url(#gl)"/>'
    glass = "M53.500-39h13v3q0 3-5.500 6 5.500 3 5.500 6v3h-13v-3q0-3 5.500-6-5.500-3-5.500-6z"
    s += f'<path fill="#f4faff" stroke-linejoin="round" d="{glass}"/></g>'
    s += '<path fill="url(#sn)" d="M55-35h10q-1 2.500-5 4.800-4-2.300-5-4.800zM54-22q0-2.500 6-5.500 6 3 6 5.500z"/>'
    s += '<path stroke="#f0a828" stroke-width=".9" d="M60-30.500v4"/>'
    s += f'<path fill="url(#or)" stroke="{K}" stroke-width=".8" d="M52-41h16v2.500H52zM52-21.500h16v2.500H52z"/>'
    return s + '<path fill="none" stroke="#fff" stroke-width="1" stroke-linecap="round" d="M50.500-34q1.500-4 5-6"/>'


def shelf():
    """the shelf: two reels, discs, boxes and two dashed gaps"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round" fill="url(#wd)">'
    s += '<path d="M0-22h3V0H0zM39-22h3V0h-3z"/><path d="M0-23h42v2H0zM0-12h42v2H0zM0-2h42v2H0z"/></g>'
    s += reel(8.5, -16.6, 4.6, "url(#me)") + reel(21.5, -16.6, 4.6, "url(#te)")
    s += f'<g stroke="{K}" stroke-width=".8" stroke-linejoin="round">'
    for x, w, h, tone in ((15, 4, 8, "#c84850"), (19, 3, 9, "#58a870"), (22, 4, 7, "#7858a8"), (29, 9, 6, "url(#wd)")):
        s += f'<path fill="{tone}" d="M{x} -2h{w}v-{h}h-{w}z"/>'
    s += '</g><path stroke="#fff" stroke-width=".8" d="M16-8h1.500M20-9h1M23-7h2M31-6h5"/>'
    s += f'<path fill="none" stroke="{K}" stroke-width=".8" stroke-dasharray="2 1.400" d="M28.500-20.500h9v7h-9zM3.500-9.500h9v6.500h-9z"/>'
    return s


def pile():
    """the heap of reels under the claw"""
    spots = (
        (86, -6, "url(#me)"),
        (114, -6, "#c84850"),
        (93, -9, "url(#te)"),
        (108, -9, "#7858a8"),
        (100, -6, "#f0b830"),
    )
    return "".join(reel(x, y, 5.8, tone) for x, y, tone in spots)


def claw():
    """cable, hub, the lifted reel and four fingers"""
    s = '<path stroke="#607088" stroke-width="1.800" d="M100-49v9"/>'
    s += f'<path fill="url(#or)" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="M95-41h10v3h2v4H93v-4h2z"/>'
    s += reel(100, -24, 8.4, "url(#me)")
    outer = "M94-34 89-29.500V-21L92-16.500 95-15M106-34 111-29.500V-21L108-16.500 105-15"
    inner = "M97.500-33.500 96-31.500 96.800-30M102.500-33.500 104-31.500 103.200-30"
    for d, wide in ((outer, 2.8), (inner, 1.8)):
        for tone, width in ((K, wide + 1.6), ("url(#me)", wide)):
            s += f'<path fill="none" stroke="{tone}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'
    s += '<path fill="none" stroke="#fff" stroke-width=".7" stroke-linecap="round" d="M88.400-28.500v6M95-40h4"/>'
    return s + '<circle cx="100" cy="-37" r="1.200" fill="#f8c848"/>'


DEFS = (
    grad("or", (0, "#f8a040"), (1, "#d86020"))
    + grad("te", (0, "#48c0b8"), (1, "#187078"), x1=0.2, x2=0.8)
    + grad("gl", (0, "#e8f6ff"), (1, "#a8d4f0"))
    + grad("sn", (0, "#f8d058"), (1, "#e89820"))
    + '<linearGradient id="me" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f8fc"/><stop offset="1" stop-color="#8ca0b8"/></linearGradient>'
    + grad("wd", (0, "#c88858"), (1, "#8c5438"))
    + grad("st", (0, "#b0c0d4"), (0.4, "#90a0bc"), (1, "#606e90"))
    + grad("fa", (0, "#90a8d0"), (1, "#bcd0e4"))
    + '<g id="far" fill="url(#fa)"><path d="M2 0V-9L12-14V-9L22-14V-9L32-14V0zM40 0V-8H41L44-10 48-12H56L61-10 64-8V0zM70 0V-11H73V-15H76V-11H83V-14H86V-11H90V0z"/>'
    + '<path fill="#dce8f4" d="M5-5h2v2H5zM11-5h2v2h-2zM17-5h2v2h-2zM23-5h2v2h-2zM43-5h2v2h-2zM49-5h2v2h-2zM55-5h2v2h-2zM73-5h2v2h-2zM79-5h2v2h-2zM85-5h2v2h-2z"/></g>'
    + f'<g id="crate" stroke="{K}" stroke-width=".9" stroke-linejoin="round"><path fill="url(#wd)" d="M1-13h13V0H1z"/>'
    + '<path fill="none" stroke="#784838" stroke-width="2" d="M3.500-2.500 11.500-10.500M2.500-12v11M12.500-12v11"/>'
    + '<path fill="none" stroke="#f0c090" stroke-width=".8" d="M2-12h11"/></g>'
    + f'<g id="barrel" stroke="{K}" stroke-width=".9"><path fill="url(#te)" d="M3.500-15.500h6Q12-12 12-8T9.500 0h-6Q1-4 1-8t2.500-7.500z"/>'
    + '<path fill="none" stroke="#a8b8c8" stroke-width="1.600" d="M1.800-11.500h9.400M1.800-4h9.400"/>'
    + '<path fill="none" stroke="#c8e8f8" stroke-width=".8" stroke-linecap="round" d="M3.500-10v4"/></g>'
)


def sign():
    """the sign in 32 units: the claw with one reel on its cable"""
    d, b = sign_sky("#8cb4ea", "#e0ecf0")
    d += fade("o", "#f8a040", "#d06020") + fade("me", "#f4f8fc", "#8ca0b8") + fade("q", "#b0c0d4", "#606e90")
    b += sign_cloud(24, 24)
    b += rect(14, 28, 31, 17, "url(#q)") + rect(14, 28, 31, 0.9, "#e8f0f8")
    b += rect(15, -1, 2, 6, "#607088")
    b += f'<path fill="url(#o)" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="M13 4h6v2h2v4H11V6h2z"/>'
    fingers = "M12 9.500 6.500 14.500V20.500L9.500 25.500M20 9.500 25.500 14.500V20.500L22.500 25.500"
    for tone, width in ((K, 3.8), ("url(#o)", 2.4)):
        b += f'<path fill="none" stroke="{tone}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" d="{fingers}"/>'
    b += reel(16, 18, 5.8, "url(#me)")
    return d, b


LOOK = SnatchArr()
