"""vidiko: screens and film. Hero = television with a sunset on it, a film reel beside it, the ground = the film strip."""

import math

from stage import grad, n, rect
from world import Project, fade, sign_sky


class Vidiko(Project):
    """a television with a film reel, on a strip of film"""

    name, tag, org = "vidiko", "video quality and processing", "vidiko"
    says = "Read, change and check video in one place."
    accent = "#e8613c"
    ink = "#2a1d44"
    sky8 = "32"
    sky16 = ("#b8a0e0", "#c0a8e0", "#c8b0e0", "#d0a8d8", "#e8b8d0", "#f8c8c8", "#f8d8b8")
    sky = ("#c5b6ea", "#ecd3e6", "#ffe6cf")
    cloud = ("#ffffff", "#f3e4f3")
    clouds = [(-40, -66), (104, -48), (150, -56), (-110, -50), (-170, -60), (206, -48), (-215, -46), (262, -56)]
    deep4, deep8 = ("1", "0"), ("04", "0F")
    deep16 = ("#584888", "#403060", "#282040")
    deep = ("#584583", "#20163a")
    cuts = (22, 40, 57)
    seam = 57
    namew, tagw, dx = 0.83, 1, 2
    span = (6, 142)
    whole = 122  # what stands further right is company and may end at the edge
    mark = (56, -62)
    items = ()
    more = [(8, "clap", 2), (46, "clap", 1)]
    more_w = 110

    def hero_old(self, era, c, v):
        """the television"""
        c.put(self.sp("tv", era), 6, 1)

    def items_old(self, era, c, v):
        """clapper boards, then the reel"""
        super().items_old(era, c, v)
        c.put(self.sp("reel", era), 93, 2)

    def hero_new(self, v):
        """the television"""
        return tv()

    def ground_new(self, v, x0, w):
        """a strip of film: holes at the edges, frames between"""
        a = int(x0 // 20) * 20
        c = int((x0 + w - a) // 20) + 1
        s = rect(x0, 0, w, 12, "url(#fs)") + rect(x0, 0, w, 0.5, "#7b6ba6")
        s += "".join(f'<use href="#fr" x="{a + 20 * i}"/>' for i in range(c))
        return (
            s
            + '<path fill="#120b22" opacity=".4" d="M16 0H96q-3 1.800-10 1.800H26Q18 1.800 16 0zM98 1h48q-4 1.700-12 1.700h-28Q99 2.600 98 1z"/>'
        )

    def front_new(self, v):
        """clapper boards and the reel"""
        return self.uses(v) + '<use href="#re" x="108" y="1"/>'

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


def knob(cy, a):
    """a dial at height cy that points to angle a"""
    x, y = math.cos(a), math.sin(a)
    s = f'<circle cx="88.500" cy="{cy + 0.7}" r="4.300" fill="#1c5a68" opacity=".5"/><circle cx="88.500" cy="{cy}" r="4" fill="url(#kn)"/><circle cx="88.500" cy="{cy}" r="2.500" fill="url(#kt)"/>'
    s += f'<path stroke="#4a3f66" stroke-width=".8" stroke-linecap="round" d="M{n(88.5 + x * 0.4)} {n(cy + y * 0.4)}L{n(88.5 + x * 2.1)} {n(cy + y * 2.1)}"/>'
    return (
        s
        + f'<path fill="none" stroke="#fff" stroke-width=".5" stroke-linecap="round" opacity=".9" d="M85.300 {cy - 1}q.7-2 2.700-2.500"/>'
    )


def tv():
    """the television of the newest era, legs first"""
    # legs, antenna
    s = "".join(f'<path fill="url(#le)" d="M{x}-5h6l-1.200 6h-3.200z"/>' for x in (23.5, 81.5))
    s += '<path stroke="#6d6590" stroke-width="1.700" stroke-linecap="round" d="M52-46 38.500-58.500M60-46 73.500-58.500"/><path stroke="#e8e4f4" stroke-width=".6" stroke-linecap="round" d="M51.700-46.500 38.200-59M59.700-46.500 73-58.900"/>'
    s += "".join(
        f'<circle cx="{x}" cy="-59" r="2" fill="url(#ba)"/><circle cx="{x - 0.6}" cy="-59.700" r=".55" fill="#fff" opacity=".85"/>'
        for x in (37.8, 74.2)
    )
    s += '<path fill="url(#me)" d="M50-43.500q0-4.500 4-4.500h4q4 0 4 4.500z"/><path fill="#fff" opacity=".45" d="M51.500-45.800q.8-1.600 2.600-1.600h3.800q1.200 0 1.900.5z"/>'
    # case
    s += '<rect x="12" y="-44" width="86" height="40" rx="6" fill="url(#ca)"/><path fill="url(#cs)" d="M92-44q6 0 6 6v28q0 6-6 6z"/><path fill="#123f50" opacity=".35" d="M12-10.500q1 4 6 4h74q5 0 6-4v.5q0 6-6 6H18q-6 0-6-6z"/>'
    s += '<path fill="none" stroke="#dffaf0" stroke-width=".8" stroke-linecap="round" opacity=".85" d="M12.900-34v-4q.3-5 5.100-5.200h72"/>'
    # screen: frame, picture, glass
    s += '<rect x="16.500" y="-40.700" width="65" height="32.200" rx="5.500" fill="#e9fff6" opacity=".35"/><rect x="17" y="-40.500" width="64" height="31.500" rx="5" fill="url(#fm)"/><clipPath id="sc"><rect x="20" y="-37" width="58" height="25" rx="4"/></clipPath><g clip-path="url(#sc)">'
    s += (
        rect(20, -37, 58, 17, "url(#su)")
        + '<circle cx="56" cy="-21.500" r="14" fill="#ffe9a0" opacity=".22"/><circle cx="56" cy="-21.500" r="9" fill="url(#sn)"/>'
    )
    s += '<path fill="#ffd9b8" opacity=".7" d="M60-32.500q2-1.300 4-.6 1.500-1.300 3.500-.3 2.500-.5 3.500.9zM67-28.300q1.500-1 3-.4 2-.9 3.500.4z"/>'
    s += '<path fill="#5b3f86" d="M20-28q8-7 14-2t9 9.500H20zM66-20.500q3-1.500 5-4t7-4.500v8.500z"/><path fill="#9a5a9c" opacity=".6" d="M71-24.500q2.500-3 7-4.500v1.300q-3.500 1-6 3.600z"/>'
    s += (
        rect(20, -20.6, 58, 9, "url(#se)")
        + '<path fill="#ffe08a" d="M47.500-20h17q-.5.9-2 .9h-13q-1.500 0-2-.9zM49.500-18.200h13.500q-.8.9-2 .9h-9.500q-1.300 0-2-.9zM51.200-16.400h10q-.8.9-1.800.9h-6.400q-1 0-1.800-.9zM53-14.600h6.500q-.7.9-1.600.9h-3.300q-1 0-1.600-.9z"/>'
    )
    s += '<path stroke="#b9d8f2" stroke-width=".5" stroke-linecap="round" opacity=".7" d="M67-18.500h5M70-16.300h4M64.500-14h5M73-19.400h3"/>'
    s += '<path fill="#fff" opacity=".16" d="M60-38h12L62-11H46z"/><path fill="#fff" opacity=".13" d="M74-38h2.500l-10 27H64z"/></g><rect x="20" y="-37" width="58" height="25" rx="4" fill="none" stroke="#1a1030" stroke-width=".7" opacity=".7"/>'
    # panel
    s += (
        knob(-34, -1.57)
        + knob(-24.8, -0.5)
        + "".join(
            f'<path stroke="#1b5262" stroke-width=".9" stroke-linecap="round" d="M84.500 {y}h9"/><path stroke="#c9f5ea" stroke-width=".3" stroke-linecap="round" opacity=".6" d="M84.500 {y + 0.7}h9"/>'
            for y in (-17.6, -15.6, -13.6)
        )
    )
    return (
        s
        + '<circle cx="85.500" cy="-10.300" r="1.900" fill="#ff7a5c" opacity=".3"/><circle cx="85.500" cy="-10.300" r=".9" fill="#ff7a5c"/><circle cx="85.300" cy="-10.500" r=".3" fill="#fff"/>'
    )


def reel():
    """the film reel"""
    h = "".join(
        f'<circle cx="{n(8 * math.sin(a))}" cy="{n(-13 - 8 * math.cos(a))}" r="3.100" fill="url(#ho)"/><path fill="none" stroke="#fff" stroke-width=".4" opacity=".6" d="M{n(8 * math.sin(a) + 1)} {n(-13 - 8 * math.cos(a) + 2.95)}a3.100 3.100 0 0 0 1.900-1.700"/>'
        for a in [2 * math.pi * i / 5 for i in range(5)]
    )
    s = (
        '<path fill="#2b2045" d="M4-2Q12-6.500 18-3.800T34-1V.6H4z"/><path fill="#f3ead8" d="'
        + "".join(f"M{x} -1.200h1.600v1h-1.600z" for x in range(9, 33, 4))
        + '"/>'
    )
    s += '<circle cx="1.300" cy="-12.600" r="13" fill="#4d4570"/><circle cy="-13" r="13" fill="url(#rl)"/><circle cy="-13" r="12" fill="none" stroke="#fff" stroke-width=".4" opacity=".55"/><path fill="none" stroke="#fff" stroke-width=".9" stroke-linecap="round" opacity=".85" d="M-11.300-17.500q1.700-4 5.500-6.200"/>'
    return (
        s
        + h
        + '<circle cy="-13" r="2.700" fill="url(#ba)"/><circle cy="-13" r="1" fill="#2b2045"/><circle cx="-.9" cy="-13.900" r=".5" fill="#fff" opacity=".8"/>'
    )


CLAP = (
    '<g id="clap"><ellipse cx="13" cy="0" rx="12" ry=".9" fill="#120b22" opacity=".35"/><rect x="1" y="-12.500" width="23" height="12.500" rx="1.200" fill="url(#fm)"/><path stroke="#8d80b8" stroke-width=".5" d="M3-8.500h18M3-5.500h18M3-2.500h18"/><path stroke="#fff6e4" stroke-width="1" stroke-linecap="round" d="M4-7.300h6M4-4.300h4"/>'
    '<path fill="#fff6e4" d="M1-15.500h23v3H1z"/><path fill="#33264f" d="M1-15.500h3l3 3H4zM8-15.500h3l3 3h-3zM15-15.500h3l3 3h-3z"/><g transform="rotate(-11 1 -15.500)"><path fill="#fff6e4" d="M1-18.700h23v3H1z"/><path fill="#33264f" d="M4-18.700h3l-3 3H1zM11-18.700h3l-3 3H8zM18-18.700h3l-3 3h-3z"/></g></g>'
)
DEFS = (
    grad("fa", (0, "#c4a6d8"), (1, "#e6cfe4"))
    + grad("fs", (0, "#4b3d70"), (1, "#2a1e47"))
    + grad("le", (0, "#c98a5e"), (1, "#7a4a44"))
    + grad("ba", (0, "#ff927a"), (1, "#c23f58"))
    + grad("me", (0, "#c9c3de"), (1, "#7a7199"))
    + grad("ca", (0, "#7fdccb"), (0.5, "#4fb5b0"), (1, "#338a96"))
    + grad("cs", (0, "#2f8794" + "00"), (1, "#1f6478" + "bb"), x2=1, y2=0)
    + grad("fm", (0, "#4d4070"), (1, "#251a40"))
    + grad("su", (0, "#6a4fae"), (0.4, "#c264a6"), (0.72, "#f58a80"), (1, "#ffc27a"))
    + grad("sn", (0, "#fff3b0"), (1, "#ffbf58"))
    + grad("se", (0, "#7d6fc0"), (0.35, "#4a68b0"), (1, "#2d4488"))
    + grad("kn", (0, "#fffaf0"), (1, "#b9aebf"))
    + grad("kt", (0, "#d9cfd8"), (1, "#fff8ec"))
    + grad("rl", (0, "#e2ddf0"), (0.5, "#b3abcd"), (1, "#7d7399"), x2=0.8)
    + grad("ho", (0, "#3a2c5a"), (1, "#6a5c90"))
    + grad("pi", (0, "#c264a6"), (1, "#ffb877"))
    + '<g id="fr"><path fill="#fff2dc" d="M1 1.300h3v1.800H1zM6 1.300h3v1.800H6zM11 1.300h3v1.800h-3zM16 1.300h3v1.800h-3zM1 9.200h3V11H1zM6 9.200h3V11H6zM11 9.200h3V11h-3zM16 9.200h3V11h-3z"/><rect x="1" y="4.200" width="18" height="4" rx=".5" fill="url(#pi)"/><circle cx="10" cy="6.300" r="1.400" fill="#fff0ac"/><path fill="#4a68b0" d="M1 6.400h18v1.300q0 .5-.5.5h-17q-.5 0-.5-.5z"/></g>'
    + '<g id="far"><path fill="url(#fa)" d="M0-6H8V-10H15V-7H24V-13H27V-16H28V-13H30V-9H38V-5H43V-12H52V-8H59V-14H63V-17H64V-14H67V-6H72V1H0z"/><path stroke="#fff0dc" stroke-width=".8" stroke-dasharray="1 2" opacity=".75" d="M10-7.500h4M17-4.500h6M26-10h4M26-6.500h3M32-6h5M45-9h6M46-5.500h4M54-5h4M61-11h5M61-7.500h4M61-4h5"/></g>'
    + CLAP
    + '<g id="re">'
    + reel()
    + "</g>"
)


def sign():
    """right half of the sign, drawn in its 32 units; everything left of 16 is hidden behind the cells"""
    d, b = sign_sky("#c3b4ea", "#f8dbe6")
    d += (
        fade("c", "#7fdccb", "#2f8f8c")
        + fade("w", "#5b3a9c", "#f7a06a")
        + fade("o", "#fff0a0", "#ffb84d")
        + fade("q", "#4a62b8", "#2a3576")
        + fade("b", "#4a3666", "#241a3c")
        + fade("k", "#ffffff", "#c9c4d8")
    )
    b += '<path stroke="#6d6290" stroke-width="1" stroke-linecap="round" d="M16 8 22 2.300"/><circle cx="22.200" cy="2.200" r="1.300" fill="#ef6b5f"/><circle cx="21.800" cy="1.800" r=".4" fill="#ffd0c4"/><path fill="#6d6290" d="M12.500 8.500q.5-1.800 3.500-1.800t3.500 1.800z"/>'
    b += '<path fill="#7a4a3c" d="M22.700 23h2.800l-.6 3.200h-1.500z"/><rect x="3" y="8" width="26" height="16" rx="2.200" fill="url(#c)"/><path fill="#fff" opacity=".55" d="M14 8.500H27.200q.8.100 1 .7H14z"/><path fill="#1c5a62" opacity=".35" d="M14 22.200H29q-.2 1.700-2 1.800H14z"/>'
    b += '<rect x="6" y="10" width="18" height="12" rx="1.600" fill="url(#b)"/><clipPath id="v"><rect x="7" y="11" width="16" height="10" rx="1"/></clipPath><g clip-path="url(#v)"><path fill="url(#w)" d="M7 11H23V18H7z"/><circle cx="16" cy="16.800" r="4.600" fill="#ffd98a" opacity=".35"/><circle cx="16" cy="16.800" r="3.500" fill="url(#o)"/><path fill="#5a3a88" d="M19 17.500Q21 13.500 24 13.500V18H19z"/><path fill="url(#q)" d="M7 17.200H23V21H7z"/><path stroke="#ffe08a" stroke-width=".55" stroke-linecap="round" d="M14 18H19M14 19.100H18M14 20.200H17"/><path fill="#fff" opacity=".14" d="M20 11h2.200L17 21h-2z"/></g>'
    b += '<circle cx="26.300" cy="12.600" r="1.300" fill="url(#k)"/><circle cx="26.300" cy="15.800" r="1.300" fill="url(#k)"/><path stroke="#4a3666" stroke-width=".35" stroke-linecap="round" d="M26.300 12.600l.6-.7M26.300 15.800l-.7-.5"/><path stroke="#1c5a62" stroke-width=".5" stroke-linecap="round" d="M25.200 18.300h2.200M25.200 19.400h2.200M25.200 20.500h2.200"/>'
    b += '<path fill="#2c2144" d="M14 26H45V45H14z"/><path fill="url(#w)" d="M14 29.300H45V45H14z"/>' + "".join(
        f'<rect x="{x}" y="27" width="2" height="1.200" rx=".3" fill="#f6eefc"/>' for x in (17, 21, 25, 29, 33, 37)
    )
    return d, b


LOOK = Vidiko()
