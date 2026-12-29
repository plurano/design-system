"""plugin-snatcharr: Jellyfin companion plugin for SnatchArr. Hero = stone landing stage with hand-turned rope hoist."""

from functools import partial

from stage import block, grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#201838"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)

STONE_JOINTS = ((11.5, 0, 3), (4.5, 4, 4), (16.5, 4, 4), (10.5, 8, 4), (22.5, 8, 4))


class PluginSnatcharr(Project):
    """dusk on the stone quay: landing stage with hand-turned rope hoist lifting a lidded crate to a tower door"""

    name, tag, org = "plugin-snatcharr", "companion for Jellyfin", "jellysin"
    says = "Jellyfin companion plugin for SnatchArr. The plugin code is not written yet."
    accent = "#7850b8"
    ink = "#1e1030"
    sky8 = "33"
    sky16 = ("#9898e0", "#b0a0e0", "#c8a8d8", "#e0b0c8", "#f0b8a8", "#f8c898", "#f8d898")
    sky = ("#9896e2", "#e2b0c4", "#fbd094")
    cloud = ("#ffe8dc", "#dfb8d8")
    clouds = [(116, -54), (-112, -50), (-170, -60), (156, -46), (210, -58), (-216, -44), (264, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#584870", "#403058", "#282040")
    deep = ("#56466e", "#201836")
    farw = 96
    tagw = 0.78
    namew = 0.88
    cuts = (26, 50, 70)
    seam = 70
    peak = -58
    mark = (54, -56)
    span = (0, 125)
    items = [(1, "coil", 2)]
    more = [(5, "crates", 1), (32, "coil", 1), (54, "cart", 1)]
    more_w = 80

    def hero_old(self, era, c, v):
        """nothing behind the stone quay: hoist and tower stand on it, see items_old"""

    def items_old(self, era, c, v):
        """crates, rope coils and carts, then the hoist stage and storehouse tower"""
        super().items_old(era, c, v)
        c.put(self.sp("hoist", era), 0, 1)
        c.put(self.sp("tower", era), 90, 1)

    def hero_new(self, v):
        """nothing behind the stone quay in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """stone quay of large cut blocks under a dusk-lit cap"""
        return quay(x0, w)

    def front_new(self, v):
        """small harbour things, then landing stage, hoist with wheel and crate in net, and store tower"""
        return self.uses(v) + landing_stage() + hoist_frame() + hanging_crate() + store_tower()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def quay(x0, w):
    """quay of large cut stones under a warm dusk edge cap"""
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 3
    s = rect(x0, 0, w, 12, "url(#st)") + rect(x0, 0, w, 1.1, "#ece0ee") + rect(x0, 3, w, 0.8, K)
    for y in (4, 8):
        s += rect(x0, y, w, 0.7, "#d4c6dc") + rect(x0, y + 3.3, w, 0.7, "#504670")
    cuts = "".join(f"M{start + 24 * idx + x} {y}v{h}" for idx in range(count) for x, y, h in STONE_JOINTS)
    return s + f'<path stroke="{K}" stroke-width=".8" d="{cuts}"/>'


def landing_stage():
    """small stone landing stage with steps and a closed crate ready on top"""
    s = box(18, -3, 8, 3.2, "url(#st)", 0.4) + box(21, -6, 7, 3.2, "url(#st)", 0.4)
    s += box(24, -9, 6, 3.2, "url(#st)", 0.4) + box(26, -10, 38, 10.2, "url(#st)", 0.6)
    s += rect(26.8, -9.4, 36.4, 1, "#f0e4f2")
    s += '<path stroke="#584e78" stroke-width=".8" d="M26.500-5h37M39-9v4M52-9v4M45-5v4.500"/>'
    s += f'<circle cx="33.500" cy="-4.500" r="1.400" fill="none" stroke="{K}" stroke-width="1"/>'
    return s + box(28, -18, 11, 8, "url(#wd)", 0.5) + box(27, -20, 13, 2.2, "url(#wl)", 0.5)


def hoist_frame():
    """tall timber frame, hand-turned spoked wheel, pulley and hoist rope"""
    s = f'<path fill="url(#wp)"{LINE} d="M37-10l6-7v3l-4 4zM65-45v-3l6-4h3z"/>'
    s += box(43, -51, 5, 41, "url(#wp)", 0.5) + box(60, -51, 5, 51.2, "url(#wp)", 0.5)
    s += box(39, -55, 51, 4.2, "url(#wd)", 0.6) + rect(40, -54.3, 49, 0.8, "#f6c88c")
    s += box(44, -55, 3, 4.2, "url(#ir)", 0.3) + box(61, -55, 3, 4.2, "url(#ir)", 0.3)
    s += f'<path fill="url(#rf)"{LINE} d="M47-55l3-2.400h10l3 2.400z"/>'
    s += box(76, -51, 6, 5, "url(#ir)", 0.8) + f'<circle cx="79" cy="-48.500" r="1.200" fill="#d8d4e4"{LINE}/>'
    s += f'<path stroke="{K}" stroke-width="2.400" d="M56-51v22M79-46v10"/>'
    s += '<path stroke="#dfc084" stroke-width="1.200" d="M56-51v22M79-46v10"/>'
    spokes = "M43.500-26h17M52-34.500v17M46-32l12 12M58-32l-12 12"
    pegs = "M52-37.500v3M52-17.500v3M40.500-26h3M60.500-26h3M43.800-34.200l2.200 2.200M58-20l2.200 2.200M60.200-34.200L58-32M46-20l-2.200 2.200"
    s += f'<path stroke="{K}" stroke-width="2.800" stroke-linecap="round" d="{spokes}{pegs}"/>'
    s += f'<path stroke="#d89050" stroke-width="1.400" stroke-linecap="round" d="{spokes}{pegs}"/>'
    s += f'<circle cx="52" cy="-26" r="8.800" fill="none" stroke="{K}" stroke-width="3.600"/>'
    s += '<circle cx="52" cy="-26" r="8.800" fill="none" stroke="url(#wd)" stroke-width="2"/>'
    return s + f'<circle cx="52" cy="-26" r="2.600" fill="url(#br)"{LINE}/>'


def hanging_crate():
    """one lidded wooden crate in a rope cargo net half way up to the tower door"""
    s = box(77, -37, 4, 2.2, "url(#ir)", 0.6)
    slings = "M79-35L71.500-31M79-35L76-31M79-35L82-31M79-35L86.500-31"
    s += f'<path stroke="{K}" stroke-width="2" d="{slings}"/><path stroke="#dfc084" stroke-width="1" d="{slings}"/>'
    s += box(71, -30, 16, 11, "url(#wd)", 0.6) + box(70, -32.2, 18, 2.4, "url(#wl)", 0.6)
    net = "M71.500-29.500L81-19.200M76.500-29.500L86.500-19.500M86.500-29.500L77-19.200M81.500-29.500L71.500-19.500M71-19.600h16"
    s += f'<path stroke="{K}" stroke-width="1.900" stroke-linecap="round" d="{net}"/>'
    return s + f'<path stroke="#f0d498" stroke-width=".95" stroke-linecap="round" d="{net}"/>'


def store_tower():
    """stone storehouse tower with round loading door facing the hoist"""
    s = box(91, -4, 32, 4.2, "url(#st)", 0.5) + box(93, -49, 28, 45, "url(#tw)", 0.5)
    courses = "".join(f"M93.500 {y}h27" for y in range(-44, -6, 6))
    courses += "".join(
        f"M{98 + (idx % 2) * 7} {y - 6}v6M{109 + (idx % 2) * 5} {y - 6}v6" for idx, y in enumerate(range(-38, -6, 6))
    )
    s += f'<path stroke="#685e88" stroke-width=".7" d="{courses}"/>'
    s += box(91, -52, 32, 3.2, "url(#st)", 0.5)
    s += f'<path fill="url(#rf)"{LINE} d="M90-52l9-5h16l9 5z"/>'
    s += f'<circle cx="104" cy="-27" r="8.200" fill="#ece0ee"{LINE}/>'
    s += f'<circle cx="104" cy="-27" r="6.100" fill="#3a2234"{LINE}/>'
    s += '<circle cx="102.400" cy="-28.600" r="1.400" fill="#f8c868" opacity=".75"/>'
    s += box(112, -33, 6, 12, "url(#wd)", 0.6)
    s += rect(112, -30.2, 5.2, 1.2, "#6c6888") + rect(112, -24.2, 5.2, 1.2, "#6c6888")
    s += box(95, -20, 18, 2.2, "url(#st)", 0.5) + box(103, -11, 6, 5, "#3a2234", 0.4)
    return s + '<path stroke="#8c88a8" stroke-width="1" d="M105-11v5M107-11v5"/>'


def evening_bridge_far():
    """pale evening hills, water and a low three-arch bridge, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-8Q20-15 38-13T68-8Q82-10 96-8V1z"/>'
    s += rect(0, -4, 96, 5, "#b2aed8") + rect(0, -4, 96, 0.9, "#ead0e0")
    bridge = "M12-4V-8h52v4h-6a4 3.200 0 0 0-8 0h-8a4 3.200 0 0 0-8 0h-8a4 3.200 0 0 0-8 0z"
    return s + f'<path fill="#d8b8d0" d="{bridge}"/></g>'


def closed_crates():
    """two closed lidded wooden crates"""
    s = '<g id="crates">' + box(1, -9, 8, 9.2, "url(#wd)", 0.5) + box(0, -10.4, 10, 2, "url(#wl)", 0.5)
    return s + box(9, -6, 6, 6.2, "url(#wd)", 0.5) + box(8, -7.2, 8, 1.8, "url(#wl)", 0.5) + "</g>"


def rope_coil():
    """coiled hemp rope on the quay"""
    s = f'<g id="coil"><ellipse cx="5.500" cy="-2" rx="4.600" ry="2.200" fill="#c89658"{LINE}/>'
    s += f'<ellipse cx="5.500" cy="-3.600" rx="3.800" ry="1.800" fill="#dfc084"{LINE}/>'
    return s + f'<ellipse cx="5.500" cy="-4.800" rx="2.400" ry="1.100" fill="#f0d498"{LINE}/></g>'


def hand_cart():
    """small two-wheeled wooden hand cart"""
    s = f'<g id="cart"><path fill="url(#wd)"{LINE} d="M1-9l10 5-.8 1.800-10-5z"/>'
    s += box(3.2, -3.2, 1.8, 3.2, "#784028", 0.3) + f'<path fill="url(#ir)"{LINE} d="M11-6h3v4h-3z"/>'
    return (
        s
        + f'<circle cx="10" cy="-2.600" r="2.500" fill="url(#ir)"{LINE}/><circle cx="10" cy="-2.600" r=".9" fill="#ece0ee"/></g>'
    )


DEFS = (
    grad("wd", (0, "#e09454"), (1, "#8e4c28"))
    + grad("wl", (0, "#f4bc7c"), (1, "#b46c38"))
    + grad("wp", (0, "#cc8248"), (0.5, "#a65e34"), (1, "#723c24"), x2=1, y2=0)
    + grad("st", (0, "#beb4d0"), (0.45, "#968cb2"), (1, "#625882"))
    + grad("tw", (0, "#d2c4dc"), (1, "#887ca6"), x2=1, y2=0.3)
    + grad("rf", (0, "#946ce0"), (1, "#4e3488"))
    + grad("ir", (0, "#9c98b4"), (1, "#4c4868"))
    + grad("br", (0, "#ffe494"), (0.5, "#e4a83c"), (1, "#a26a1c"))
    + grad("fh", (0, "#b6a4d6"), (1, "#dab8cc"))
    + evening_bridge_far()
    + closed_crates()
    + rope_coil()
    + hand_cart()
)


def sign():
    """right half of the sign in 32 units: timber hoist with wheel and hanging lidded crate"""
    d, b = sign_sky("#a49ae2", "#fbd098")
    d += fade("pw", "#e09454", "#8e4c28") + fade("pl", "#f4bc7c", "#b46c38") + fade("ps", "#beb4d0", "#625882")
    b += sign_cloud(23, 3) + rect(14, 25, 31, 20, "url(#ps)") + rect(14, 25, 31, 1.1, "#ece0ee")
    b += box(25, 8, 2.2, 17, "url(#pw)", 0.4) + box(5, 6, 22, 2.4, "url(#pw)", 0.5)
    b += f'<path stroke="{K}" stroke-width="2" d="M16 4v8M12 8h8"/>'
    b += f'<circle cx="16" cy="8" r="4.200" fill="none" stroke="{K}" stroke-width="2.800"/>'
    b += '<circle cx="16" cy="8" r="4.200" fill="none" stroke="url(#pl)" stroke-width="1.400"/>'
    b += f'<circle cx="16" cy="8" r="1.400" fill="#ffe494"{LINE}/>'
    b += f'<path stroke="{K}" stroke-width="2.200" d="M16 12.500v3.500"/><path stroke="#f0d498" stroke-width="1" d="M16 12.500v3.500"/>'
    b += box(12, 17, 8, 5.2, "url(#pw)", 0.5) + box(11, 15.8, 10, 1.8, "url(#pl)", 0.4)
    return (
        d,
        b
        + '<path stroke="#f0d498" stroke-width=".9" stroke-linecap="round" d="M16 17.600L19.400 21.600M19.400 17.600L16 21.600"/>',
    )


LOOK = PluginSnatcharr()
