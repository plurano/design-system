"""sveltesentio: composable SvelteKit framework. Hero = upright wooden loom with block cloth and opt-in spool rack."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#181830"
BLOCKS = (
    "RCTYRTYR",
    "TYRCTCRO",
    "CRTYCRTC",
    "YTCRYTCR",
)
FILLS = {
    "R": "url(#br)",
    "O": "url(#br)",
    "Y": "url(#by)",
    "T": "url(#bt)",
    "C": "url(#bc)",
}


class Sveltesentio(Project):
    """early evening on a stone terrace: stepped spool rack, chosen threads and upright block-pattern loom"""

    name, tag, org = "sveltesentio", "web apps from chosen parts", "plurano"
    says = "Composable SvelteKit framework: take only the modules you need."
    accent = "#e04828"
    ink = "#141c34"
    sky8 = "32"
    sky16 = ("#88a8e0", "#98b0e0", "#a8c0e8", "#b8c8e8", "#c8c8e0", "#e0c8d8", "#f0d0c8")
    sky = ("#88a8de", "#bcc8e6", "#f0d0c6")
    cloud = ("#fff8f4", "#dcd6ee")
    clouds = [(-44, -66), (118, -62), (168, -48), (-116, -52), (-178, -62), (222, -58), (-224, -44), (276, -50)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#606880", "#404860", "#282840")
    deep = ("#5c667e", "#222438")
    farw = 72
    tagw = 0.92
    namew = 0.80
    cuts = (26, 52, 80)
    seam = 80
    mark = (66, -56)
    span = (0, 112)
    items = [(113, "basket", 1)]
    more = [(7, "stone", 1), (34, "basket", 1), (59, "stone", 1)]
    more_w = 80

    def hero_old(self, era, c, v):
        """nothing behind the stone terrace: the loom stands on it, see items_old"""

    def items_old(self, era, c, v):
        """standing stones and yarn baskets, then the spool rack and upright loom"""
        super().items_old(era, c, v)
        c.put(self.sp("loom", era), 0, 1)

    def hero_new(self, v):
        """nothing behind the terrace in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """coursed bluestone terrace slabs with bevelled edges"""
        return terrace_ground(x0, w)

    def front_new(self, v):
        """yarn baskets, woven block cloth, shuttle and upright wooden loom"""
        return self.uses(v) + loom_cloth() + loom_shuttle() + loom_frame()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def terrace_ground(x0, w):
    """coursed bluestone terrace slabs with bevelled edges and evening glints"""
    a = int(x0 // 24) * 24
    count = int((x0 + w - a) // 24) + 1
    s = rect(x0, 0, w, 12, "url(#st)") + rect(x0, 0, w, 1.1, "#dce4f2")
    s += rect(x0, 5.2, w, 0.9, "#404860") + rect(x0, 6.1, w, 0.8, "#d4dcec")
    s += rect(x0, 11.1, w, 0.9, "#343a50")
    joints = "".join(
        f"M{a + 24 * idx + 8} 1.1V5.2M{a + 24 * idx + 20} 1.1V5.2"
        f"M{a + 24 * idx + 2} 6.1V11.1M{a + 24 * idx + 14} 6.1V11.1"
        for idx in range(count)
    )
    glints = "".join(f"M{a + 24 * idx + 9.2} 2h4M{a + 24 * idx + 15.2} 7.2h5" for idx in range(count))
    s += f'<path fill="none" stroke="#404860" stroke-width=".9" d="{joints}"/>'
    return s + f'<path fill="none" stroke="#e4ecf8" stroke-width=".6" stroke-linecap="round" d="{glints}"/>'


def loom_cloth():
    """vertical warp strings in the top quarter and square-block cloth in the lower three quarters"""
    warps = "".join(f"M{x + 0.5} -48.5V-39" for x in range(79, 100, 4))
    warps += "M91.5-39v3.2M95.5-39v3.2M99.5-39v3.2"
    s = f'<path fill="none" stroke="{K}" stroke-width="1.600" d="{warps}"/>'
    s += f'<path fill="none" stroke="#f4e6d0" stroke-width=".9" d="{warps}"/>'
    s += f'<rect x="44" y="-44.2" width="57" height="2" rx=".6" fill="url(#wd)" stroke="{K}" stroke-width=".8"/>'
    s += f'<g stroke="{K}" stroke-width=".8" stroke-linejoin="round">'
    for row_idx, pat in enumerate(BLOCKS):
        for col_idx in range(4, 8):
            bx, by = 45 + 7 * col_idx, -39 + 7 * row_idx
            top_off = 3 if row_idx == 0 and col_idx >= 6 else 0
            h = 7 - top_off
            s += f'<rect x="{bx}" y="{by + top_off}" width="7" height="{h}" fill="{FILLS[pat[col_idx]]}"/>'
            s += rect(bx + 0.6, by + top_off + 0.6, 5.6, 0.7, "#ffffff", ' opacity=".28"')
    return s + "</g>"


def loom_shuttle():
    """wooden boat shuttle carrying orange-red weft yarn at the active weaving line"""
    s = f'<g stroke="{K}" stroke-width=".85" stroke-linejoin="round">'
    s += '<path fill="url(#wd)" d="M83.5-37.5Q86-39.6 90.5-39.6T97.5-37.5Q95-35.4 90.5-35.4T83.5-37.5z"/>'
    s += '<rect x="87.5" y="-38.3" width="6" height="1.6" rx=".6" fill="#e04828"/></g>'
    return s + '<path fill="none" stroke="#e04828" stroke-width=".9" d="M80-36.2H87.5"/>'


def loom_frame():
    """beams, right upright timber post, crown finial, trestle foot and side ratchet wheel"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<rect x="44" y="-52" width="58" height="4" rx=".6" fill="url(#wd)"/>'
    s += '<rect x="44" y="-11" width="58" height="3.2" rx=".5" fill="url(#wd)"/>'
    s += '<rect x="44" y="-5" width="58" height="2" fill="#804830"/>'
    s += '<circle cx="107.5" cy="-24.5" r="4.2" fill="#804830"/>'
    s += '<circle cx="107.5" cy="-24.5" r="1.8" fill="#f0b840"/>'
    s += '<rect x="105.5" y="-50" width="3.5" height="2" rx=".5" fill="#804830"/>'
    s += '<path fill="url(#wp)" d="M101-53h5V0h-5zM100-55h7v2.2h-7zM102-56.2h3v1.4h-3z"/>'
    s += '<path fill="url(#wd)" d="M98-3.2h11V0H98z"/></g>'
    wraps = "".join(f"M{x} -51.4v2.8" for x in range(80, 100, 3))
    s += f'<path fill="none" stroke="#f0e0c8" stroke-width="1" d="{wraps}"/>'
    s += rect(79, -10.5, 22, 1.1, "#e04828")
    return s + '<path fill="none" stroke="#f4c490" stroke-width=".8" d="M101.9-52v48M98.8-2.4h9.4"/>'


DEFS = (
    grad("wd", (0, "#e2a268"), (1, "#8c4e32"))
    + grad("wp", (0, "#e8aa72"), (0.6, "#b87848"), (1, "#7c462e"), x2=1, y2=0)
    + grad("br", (0, "#f26440"), (1, "#b83220"))
    + grad("by", (0, "#f8cc58"), (1, "#c48828"))
    + grad("bt", (0, "#40a8ac"), (1, "#1c6270"))
    + grad("bc", (0, "#faf0dc"), (1, "#cfb698"))
    + grad("st", (0, "#9aa4bc"), (0.5, "#78829c"), (1, "#58627a"))
    + grad("fa", (0, "#94a6ca"), (1, "#b4c0dc"))
    + '<g id="far" opacity=".68"><path fill="url(#fa)" d="M0 1V-5Q7-10 14-12T25-10Q31-7 36-9T46-10Q53-7 60-8T72-5V1z"/>'
    + "".join(
        f'<path stroke="#dce6f6" stroke-width="1.1" d="M{x} 1V-{h}"/><path stroke="#7c8cb0" stroke-width=".6" d="M{x} -{h // 2}v1M{x} -{h // 3}v.8"/>'
        for x, h in ((6, 8), (14, 10), (24, 9), (33, 7), (44, 8), (53, 7), (62, 6), (68, 5))
    )
    + "</g>"
    + f'<g id="basket"><g stroke="{K}" stroke-width=".85" stroke-linejoin="round">'
    + '<circle cx="7" cy="-10" r="2.6" fill="url(#by)"/>'
    + '<circle cx="4" cy="-8" r="3.1" fill="url(#br)"/><circle cx="10" cy="-8" r="3.1" fill="url(#bt)"/>'
    + '<path fill="url(#wd)" d="M1-6.5h12L11.2 0H2.8z"/><rect x=".8" y="-7.2" width="12.4" height="1.5" rx=".5" fill="#e8aa72"/></g>'
    + '<path fill="none" stroke="#7c462e" stroke-width=".7" d="M2.2-4.4h9.6M2.6-2.4h8.8"/></g>'
    + f'<g id="stone"><g stroke="{K}" stroke-width=".85" stroke-linejoin="round">'
    + '<path fill="url(#st)" d="M2 0v-11q0-3 3.5-3T9-11V0z"/><rect x="1" y="-2" width="9" height="2" rx=".4" fill="#78829c"/></g>'
    + '<path fill="none" stroke="#3c445c" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round" d="M6-11L4.2-8 6.2-5 5-3.6"/>'
    + '<path fill="none" stroke="#dce4f4" stroke-width=".6" stroke-linecap="round" d="M2.8-10.5v8"/></g>'
)


def sign():
    """right half of the sign in 32 units: upright loom frame, warp threads and block cloth"""
    d, b = sign_sky("#88a8de", "#e6cad0")
    d += (
        fade("sw", "#e6a66c", "#8c4e32")
        + fade("sr", "#f26440", "#b83220")
        + fade("sy", "#f8cc58", "#c48828")
        + fade("st", "#40a8ac", "#1c6270")
        + fade("sc", "#faf0dc", "#cfb698")
        + fade("sg", "#9aa4bc", "#58627a")
    )
    b += sign_cloud(25, 6)
    b += rect(14, 25, 31, 20, "url(#sg)") + rect(14, 25, 31, 1, "#dce4f2")
    for x in (17, 20):
        b += rect(x - 0.8, 7.5, 0.9, 3.6, "#faf0dc") + rect(x, 7.5, 1, 3.6, K)
    b += rect(14, 11, 9, 11, K)
    for row_idx, row in enumerate((("sy", "st"), ("sr", "sy"), ("sc", "sr"))):
        for col_idx, key in enumerate(row):
            bx, by = 14 + 4 * col_idx, 12 + 3 * row_idx
            w = 3 if col_idx == 0 else 4
            h = 3 if row_idx == 2 else 2
            b += rect(bx, by, w, h, f"url(#{key})")
    b += f'<circle cx="25.2" cy="15.5" r="2.2" fill="#804830" stroke="{K}" stroke-width=".9"/>'
    b += '<circle cx="25.2" cy="15.5" r=".9" fill="#f8cc58"/>'
    b += f'<path fill="{K}" d="M14 4h12v22h-5v-1H14v-4h8V8h-8V4zM22 3h3v1h-3z"/>'
    b += '<path fill="url(#sw)" d="M14 5h10v2H14zM14 22h10v2H14zM22 5h3v20h-3zM23 4h1v1h-1z"/>'
    b += rect(14, 5, 11, 0.7, "#f4c490") + rect(22.2, 8, 0.7, 14, "#f4c490")
    return d, b


LOOK = Sveltesentio()
