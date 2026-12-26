"""pelorus: video is cleaned before the encoder. Hero = a dolphin leaping from cloudy into clear water, by a pier."""

from stage import grad
from world import Project, fade, sign_cloud, sign_sky

K = "#102840"
POSTS = (-46, -128, 140, 214, -214, 292)
FISH = [(130, -8), (190, -10)]


class Pelorus(Project):
    """early morning at the pier: the leap, the sighting instrument, mooring posts"""

    name, tag, org = "pelorus", "clean frames before the encoder", "vidiko"
    says = "Cleans up video on the graphics card before the encoder sees it."
    accent = "#1c8884"
    ink = "#0c2440"
    sky8 = "32"
    sky16 = ("#88b8e8", "#98c0e8", "#a8d0e8", "#c0d8e0", "#e0e0d0", "#f8e0b8", "#f8c8a0")
    sky = ("#8cbce8", "#cfdde0", "#fccfa4")
    cloud = ("#fff6ee", "#f4d4cc")
    clouds = [(-40, -66), (30, -64), (150, -50), (-112, -50), (-170, -62), (204, -60), (-215, -44), (260, -50)]
    deep4, deep8 = ("1", "0"), ("0C", "0C")
    deep16 = ("#186078", "#184860", "#102840")
    deep = ("#1d6a80", "#102440")
    farw = 96
    tagw = 0.92
    namew = 0.9
    cuts = (34, 58, 76)
    seam = 76
    mark = (64, -57)
    span = (2, 123)

    def hero_old(self, era, c, v):
        """nothing behind the water: the leap stands in front of it, see items_old"""

    def items_old(self, era, c, v):
        """cloudy water up to the dolphin, then posts, fish and the leap"""
        murk = self.sp("murk", era)
        for k in range(1, int(-v.left // 24) + 3):
            c.put(murk, 26 - 24 * k, 12)
        for x in POSTS:
            if v.whole(x, 11) and v.free(x, 2, 11, 18):
                c.put(self.sp("post", era), x, 6)
        for x, y in FISH:
            if v.free(x, y, 12, 8):
                c.put(self.sp("fish", era), x, y)
        c.put(self.sp("leap", era), -2, 9)

    def hero_new(self, v):
        """fish that jump further out"""
        return "".join(f'<use href="#fi" x="{x}" y="{y}"/>' for x, y in FISH if x < v.right)

    def ground_new(self, v, x0, w):
        """clear sea as rows of small waves with light in them"""
        a = int(x0 // 20) * 20
        k = int((x0 + w - a) // 20) + 1

        def row(y, d):
            """one row of waves at height y, d high, filled to the bottom of the band"""
            return f"M{a} {y}" + f"q5-{d} 10 0t10 0" * k + f"V13H{a}z"

        s = f'<path fill="#d4f8ea" d="{row(0.8, 1.6)}"/><path fill="url(#wa)" d="{row(1.8, 1.6)}"/>'
        s += f'<path fill="url(#wb)" transform="translate(7 4)" d="{row(1.4, 1.2)}"/>'
        light = "".join(
            f"M{a + 20 * i + x} {y}q{q / 2}-.8 {q} 0"
            for i in range(k)
            for x, y, q in ((2, 4.4, 5), (13, 3.6, 4), (8, 8.4, 6), (0, 10.4, 3))
        )
        return (
            s
            + f'<path fill="none" stroke="#e4fff4" stroke-width=".6" stroke-linecap="round" opacity=".7" d="{light}"/>'
        )

    def front_new(self, v):
        """posts, pier, instrument, dolphin and the wave before it"""
        s = "".join(f'<use href="#po" x="{x}" y="6"/>' for x in POSTS if v.whole(x, 11) and x > self.seam)
        return s + dolphin() + wave() + pier() + instrument()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


def pier():
    """planks on three posts"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    for x in (94, 107, 119):
        s += f'<path fill="url(#wd)" d="M{x} -10h4V7q-2 1.500-4 0z"/><path fill="#d85048" stroke="none" d="M{x + 0.5} 2h3v1.600h-3z"/>'
    s += '<path fill="url(#pl)" d="M91-13h33v4H91z"/></g><path stroke="#e8b080" stroke-width=".8" d="M92-12.200h31"/>'
    return (
        s
        + '<path stroke="#684038" stroke-width=".5" d="M97-11.500v2.500M103-11.500v2.500M115-11.500v2.500M95.500-7v5M108.500-6v5M120.500-7v5"/>'
    )


def instrument():
    """brass dial on its post, sight bar and vanes"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<path fill="url(#br)" d="M106-24h4v9h3v2h-10v-2h3z"/>'
    s += '<circle cx="108" cy="-34" r="11" fill="url(#br)"/><circle cx="108" cy="-34" r="8.200" fill="url(#fc)"/></g>'
    s += '<circle cx="108" cy="-34" r="9.600" fill="none" stroke="#8c5c28" stroke-width="1" stroke-dasharray=".5 2"/>'
    s += '<path stroke="#684038" stroke-width="1" d="M108-29v3M100.500-34h3M112.500-34h3"/><path stroke="#d85048" stroke-width="1.200" d="M108-42v3"/>'
    s += f'<path fill="#d85048" stroke="{K}" stroke-width=".5" d="M111.500-40.500 109-33.500 106.500-34.800z"/><path fill="#48586c" stroke="{K}" stroke-width=".5" d="M104.500-27.500 106.500-34.800 109-33.500z"/><circle cx="108" cy="-34" r="1.400" fill="#f0c050" stroke="{K}" stroke-width=".6"/>'
    s += f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round" fill="url(#br)"><path d="M95-56h3v10h-3zM119-53h3v7h-3z"/><rect x="94" y="-47" width="29" height="2.200" rx=".6"/></g>'
    s += f'<path stroke="{K}" stroke-width=".8" d="M96.500-54v5M120.500-51v3"/>'
    return (
        s
        + '<path fill="none" stroke="#fff6c0" stroke-width=".9" stroke-linecap="round" d="M99.500-38q1.500-4 6-5.500"/>'
    )


BODY = (
    "M15-23q0-3 3-3h5c2.500-1 2.500-5 5-8 4-6 11-10 18-11.500 3-6 9-10 15-9.500q-4.500 4-3 9 .5 1.500 3 2.500"
    "C72-37 78-24 86-16.500c2-4.500 4-5.500 9-5.500q-1 5-6 8.500 3 3.500 3 5.500t-3 4q-3.500 0-3-3-1-3-3-3.500"
    "C76-14 68-26 56-26.500S42-20 32-20l-15-1q-2-.5-2-2z"
)


def dolphin():
    """the leaping bottlenose: grey blue back, pale belly, one border that starts at the smile"""
    s = f'<path fill="#507890" d="{BODY}"/>'
    s += f'<clipPath id="dc"><path d="{BODY}"/></clipPath><g clip-path="url(#dc)">'
    s += '<path fill="url(#be)" d="M14-22.500H27C34-23.500 42-31.500 55-31.500S75-20 86-12V0H14z"/>'
    s += '<path fill="#305068" d="M44-44h20l-2-14H44zM83-24h16v24H83z"/></g>'
    s += f'<path fill="none" stroke="{K}" stroke-width="1.100" stroke-linejoin="round" d="{BODY}"/>'
    s += '<path fill="none" stroke="#80a8b8" stroke-width="1.100" stroke-linecap="round" d="M32-36.500q7-7 18-7.500"/>'
    s += f'<path fill="#305068" stroke="{K}" stroke-width="1" stroke-linejoin="round" d="M37-24q7 0 11 5t4 10q-6-1-9.500-6T37-24z"/>'
    s += f'<path fill="none" stroke="{K}" stroke-width=".9" stroke-linecap="round" d="M16.500-22.500H27q2 0 3-2.500"/>'
    return (
        s
        + f'<circle cx="32.500" cy="-29.500" r="1.800" fill="{K}"/><circle cx="31.900" cy="-30.100" r=".6" fill="#fff"/>'
    )


def wave():
    """the clear wave under the tail, in the tones of the sea, with foam and drops"""
    crest = "M46-2q14 0 22-5 7-5 13-3 5 1.500 6 6"
    s = f'<path fill="url(#wv)" d="{crest} 10 3 30 5V8H46z"/>'
    s += f'<path fill="none" stroke="#d4f8ea" stroke-width="1.400" stroke-linecap="round" d="{crest}"/>'
    s += "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>'
        for x, y, r in ((73, -13, 1.1), (80, -12, 0.8), (94, -8, 1), (96, -12, 0.6))
    )
    return (
        s
        + '<path fill="none" stroke="#e4fff4" stroke-width=".6" stroke-linecap="round" opacity=".7" d="M78 2h5M90 3h4M82 6h6M96 6h4"/>'
    )


DEFS = (
    grad("be", (0, "#f0f8f8"), (1, "#b8c8d0"))
    + grad("br", (0, "#ffe694"), (0.5, "#e8b448"), (1, "#a06c28"), x2=1)
    + grad("fc", (0, "#fffbe4"), (1, "#e4cc9c"))
    + grad("wd", (0, "#b87850"), (1, "#684038"), x2=1, y2=0)
    + grad("pl", (0, "#c88c60"), (1, "#885038"))
    + grad("wa", (0, "#54c4bc"), (0.6, "#2e9ca4"), (1, "#20808e"))
    + grad("wb", (0, "#2c96a0"), (1, "#1d6a80"))
    + '<linearGradient id="wv" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="13">'
    '<stop offset="0" stop-color="#54c4bc"/><stop offset=".6" stop-color="#2e9ca4"/><stop offset="1" stop-color="#20808e"/></linearGradient>'
    + grad("fa", (0, "#82a8bc"), (1, "#c4ccc4"))
    + '<path id="far" fill="url(#fa)" d="M6 0Q10-4 14-6T23-9.500Q29-12 33-8T43-3 48 0zM58 0q4-6 9-8 4-2 7 2T84 0z"/>'
    + f'<g id="po"><g transform="translate(0 -18)" stroke="{K}" stroke-width=".9" stroke-linejoin="round"><path fill="url(#wd)" d="M3 3.500q2.500-2 5 0V19H3z"/><path fill="#f8f0d0" d="M2 8h7v3H2z"/><path fill="none" stroke="#e0c898" d="M9 11v2l1.500 1"/></g></g>'
    + f'<g id="fi"><g transform="translate(0 -8)"><path fill="#4c98b0" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M1 5q2-4 6-3.500l2.500-1v2.500l2 1.500-3 .5-1 2.500-1-2q-3 .5-5.500-.5z"/><circle cx="3.500" cy="4" r=".7" fill="{K}"/></g></g>'
)


def sign():
    """right half of the sign in its 32 units: back, fin and flukes over the clear sea"""
    d, b = sign_sky("#8cbce8", "#fcd4ac")
    d += fade("m", "#507890", "#507890") + fade("v", "#54c4bc", "#1d6a80")
    b += sign_cloud(23, 4)
    shape = (
        "M2 18q0-1 1.500-1L5 16.500C6 12 9 9 14 8q.5-3 6-5-1.500 3 .5 5.200C24 10 26 14 27 19l3-1q0 3-3 4"
        "L25 25q-3 .5-3-1.500l2-2C22 18 20 16 17 16S10 18 6 19l-2.500.3Q2 19 2 18z"
    )
    b += f'<path fill="url(#m)" d="{shape}"/>'
    b += '<path fill="#e8f0f0" d="M5 18.500C10 17 12 12.500 17 12S24.500 15 26 20.500l-2 1C22 18 20 16 17 16S10 18 6 19z"/>'
    b += f'<path fill="none" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="{shape}"/>'
    b += '<path fill="#c0f0e0" d="M14 25q2-1.500 4 0t4 0 4 0 4 0 4 0t4 0 4 0 4 0V45H14z"/><path fill="url(#v)" d="M14 26.500q2-1.500 4 0t4 0 4 0 4 0 4 0t4 0 4 0 4 0V45H14z"/>'
    return d, b


LOOK = Pelorus()
