"""vmafx: picture quality, measured. Hero = snow mountain, the ground = a ruler whose scale gets finer with every era."""

from stage import grad, poly, rect
from world import PLANTS, Project, fade, meadow, sign_cloud, sign_sky

SX = 102  # place of the level


class Vmafx(Project):
    """a mountain measured by a surveyor's instrument, over a ruler as ground"""

    peak = -61  # highest cell of the hero
    name, tag, org = "vmafx", "video quality, measured", "vidiko"
    says = "Compare a video with its source and get one number for each frame."
    accent = "#f0a93a"
    haze_front = True
    items = [
        (-9, "pine", 0),
        (3, "bush", 2),
        (31, "bush", 2),
        (52, "pine", 1),
        (62, "bush", 2),
        (69, "pine", 0),
        (80, "bush", 1),
        (85, "pine", 2),
        (97, "bush", 2),
    ]
    more = [(9, "pine", 1), (20, "bush", 1), (43, "bush", 2), (55, "pine", 0), (66, "bush", 2)]

    def hero_old(self, era, c, v):
        """the flag, then the mountain in front of its pole"""
        c.put(self.sp("flag", era), 66, -49)
        c.put(self.sp("mountain", era), 0, 0)

    def items_old(self, era, c, v):
        """trees, then the instrument"""
        super().items_old(era, c, v)
        c.put(self.sp("survey", era), SX, 2)

    def hero_new(self, v):
        """flag, mountain and the line of sight"""
        s = '<path stroke="#5a2f33" stroke-width="1" stroke-linecap="round" d="M66.500-48V-57.500"/><path fill="url(#fl)" d="M67-57.500q2 .9 4 .1t4 .1q-.8 1.800-.4 4-2-.8-3.800.1t-3.800-.1z"/>'
        s += f'<g transform="translate(0 -50)">{mountain()}</g>'
        return (
            s
            + f'<path fill="none" stroke="#c8413a" stroke-width=".55" stroke-dasharray="1.600 1.200" d="M{SX} -15 68 -50"/>'
        )

    def ground_new(self, v, x0, w):
        """a ruler with its marks"""
        s = (
            rect(x0, 0, w, 3.6, "url(#gr)")
            + rect(x0, 3, w, 9, "url(#ru)")
            + rect(x0, 3, w, 1.6, "url(#gs)")
            + rect(x0, 11.3, w, 0.7, "#8a4f35")
        )
        d1 = d2 = ""
        for i in range(max(int(x0), self.seam - 60), int(v.right) + 2):
            d2 += f"M{i} 3v5.500" if i % 20 == 0 else f"M{i} 3v4" if i % 10 == 0 else ""
            d1 += "" if i % 10 == 0 else f"M{i} 3v{3 if i % 5 == 0 else 2}"
        return (
            s
            + f'<path stroke="#6b3b35" stroke-width=".3" d="{d1}"/><path stroke="#5a2f33" stroke-width=".6" d="{d2}"/>'
        )

    def front_new(self, v):
        """trees, meadow and the instrument"""
        return self.uses(v) + meadow(v) + survey(SX, 1.5)

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS + PLANTS


DEFS = (
    grad("fl", (0, "#ef6353"), (1, "#b93240"))
    + '<path id="far" fill="url(#fa)" d="M0 1V-4Q4-5 6-7T12-12Q15-11 18-8.500T23-6Q27-8 29-9T34-6 39-4Q43-6 46-10T51-14Q54-12 57-9T65-5L72-4V1z"/>'
    + grad("fa", (0, "#a9c4e6"), (1, "#d9e4ee"))
    + grad("sh", (0, "#7d6aa0"), (1, "#4b3f69"))
    + grad("lit", (0, "#e6b08c"), (1, "#c07f6c"))
    + grad("li2", (0, "#c98f79"), (1, "#a56a63"))
    + grad("sn", (0, "#ffffff"), (1, "#e3eefb"), x2=0.7)
    + grad("ss", (0, "#a9c1ee"), (1, "#7389cc"))
    + grad("me", (0, "#a9d260"), (1, "#6fb04c"))
    + grad("md", (0, "#4f8f68"), (1, "#376f56"))
    + grad("ru", (0, "#ffd966"), (0.75, "#f7bd45"), (1, "#dd922f"))
    + grad("gr", (0, "#a6d65c"), (1, "#5aa04c"))
    + grad("gs", (0, "#3a203066"), (1, "#3a203000"))
    + grad("ye", (0, "#ffdf6b"), (1, "#eb9f2e"))
    + grad("gl", (0, "#bfe6ff"), (1, "#5aa7de"))
)


# fill, opacity, outline; from the back to the front: rock, folds, snow, meadow
MOUNTAIN = (
    (
        "url(#sh)",
        "",
        "M6 50L14 41.5L22 33L28 27.5L32.6 23.8L36.3 26.3L40.6 30.4L43.5 27.5L46 24L50.5 19L55 13.5L60 7.5"
        "L63 2.5L66-0.4L69.6 2.2L74 8.6L79 15.6L83.5 20.6L88 26.3L92 31.6L95.6 29.5L98.6 31.8L103 36L109 "
        "42L116 50z",
    ),
    ("#3d3459", ".75", "M76.6 24.5L80.5 32L84 41L82.5 45L78.5 35z"),
    ("#3d3459", ".5", "M72 32L75.5 36L77 42L73.5 47L72 40z"),
    ("#3d3459", ".5", "M97 34L100.5 38L104 46L99 44z"),
    (
        "url(#lit)",
        "",
        "M66-0.4L67.3 3L66.8 6L69.4 9L70 10.6L68 13L70.4 16L73 19L71.4 22L74.5 25L75 28L73 30L71.5 34L69."
        "2 39L67 44L64 50L28.5 50L31 45L34 39.5L37 33.5L40.6 30.4L43.5 27.5L46 24L50.5 19L55 13.5L60 7.5L"
        "63 2.5z",
    ),
    ("url(#lit)", "", "M32.6 23.8L34.6 26L34 29L31.6 34L29.5 40L26 45L23.5 50L6 50L14 41.5L22 33L28 27.5z"),
    ("url(#lit)", "", "M95.6 29.5L96.6 32L95.4 35L96.6 38L94 43L91.6 47L90.5 50L83 50L86.5 43L89.5 37.5L92 31.6z"),
    ("url(#li2)", "", "M60 17L57.5 25L52 33L47.5 41L44 46L40.5 46L44 38L49 30L54 23z"),
    ("url(#li2)", "", "M69.5 27L66 33.5L62.5 40L59 46L55 46L59 38L64 31z"),
    ("url(#li2)", "", "M55.5 34L52 41L49.5 46L47.5 46L50.5 39z"),
    ("url(#li2)", "", "M27 35.5L24 40L21 45L18 45L22 39z"),
    ("url(#li2)", "", "M36.8 38L35 43L33.5 46L32 46L34 41z"),
    ("url(#li2)", "", "M93.5 37L91 43L88.5 47L86.5 47L90 41z"),
    ("#b98a92", "", "M74.6 14L77.5 19L80.5 24L84 30L86.8 36.5L84.5 34.5L80.5 28L77 21.5z"),
    (
        "url(#ss)",
        "",
        "M66-0.4L69.6 2.2L74 8.6L79 15.6L85.5 23.3L83 22.6L80.5 18.8L81.5 24.5L78.8 21L77.5 25.5L74.6 20."
        "5L74 23L73 19L70.4 16L68 13L70 10.6L69.4 9L66.8 6L67.3 3z",
    ),
    ("#6a5a92", ".7", "M71 6.5L75.5 12.5L78 17.5L75 14.5L72.5 11z"),
    (
        "url(#sn)",
        "",
        "M66-0.4L67.3 3L66.8 6L69.4 9L70 10.6L68 13L70.4 16L73 19L71.4 22L74.5 25L75 28L72.5 29.2L70.8 25"
        ".5L67.2 28.5L64.5 27.2L61.8 32L57.5 34.6L60 28.5L56.5 29L52 33L50.5 32L55.5 26L59.5 21.5L62.5 18"
        "L61 14.5L57 19.5L52.5 25.5L47.5 31L43 34.2L41.5 32.2L40.6 30.4L43.5 27.5L46 24L50.5 19L55 13.5L6"
        "0 7.5L63 2.5z",
    ),
    ("#b7ccf0", "", "M61.5 11L60.5 15L56.5 19.8L52 25.6L47.3 31L43 34.2L42.5 33L47.5 27L52.5 20.5L57.5 14z"),
    ("#d3e1f7", "", "M65 6L66.8 6L69.4 9L70 10.6L68 13L70.4 16L73 19L71.4 22L69 18.5L66.5 15.5L65.5 11.5L64 9z"),
    ("url(#sn)", "", "M32.6 23.8L34.6 26L34 29L32 32.5L30 30.5L27 34L24.5 33.5L20 37.5L18 37.2L22 33L28 27.5z"),
    ("url(#ss)", "", "M32.6 23.8L36.3 26.3L39 29L36.5 31L34.6 28.8L34 29L34.6 26z"),
    ("url(#sn)", "", "M95.6 29.5L96.6 32L95.6 34L93.5 33.4L91.5 35.5L90.8 34L92 31.6z"),
    ("url(#ss)", "", "M95.6 29.5L98.6 31.8L100 33.5L96.6 32.5z"),
    (
        "url(#me)",
        "",
        "M4 51L12.5 43L17 43.8L21 45.5L25 45L30 47.5L34 43.5L39 44.5L44 45.8L50 44.5L56 46.5L61 45L66 46L66 51z",
    ),
    ("url(#md)", "", "M63.5 51L66 45.5L72 46.5L78 45L84 46.5L92 46L98 45L104 45.5L111.5 44.6L118 51z"),
)

RIDGE = "M43.6 27.5L46 24.1L50.5 19.1L55 13.6L60 7.6L63 2.6L65.9 0"


def mountain():
    """the faces of the mountain, from the table MOUNTAIN"""
    s = "".join(poly(d, fill, f' opacity="{o}"' if o else "") for fill, o, d in MOUNTAIN)
    return f'{s}<path fill="none" stroke="#fff" stroke-width=".7" stroke-linejoin="round" d="{RIDGE}"/>'


def survey(x, y):
    """level on three legs"""
    return (
        f'<g transform="translate({x} {y})"><ellipse cx="10" cy="0" rx="10" ry="1.100" fill="#3a2030" opacity=".3"/>'
        '<path stroke="#7a4338" stroke-width="1.600" stroke-linecap="round" d="M9.200-9V-.6"/><path stroke="#a9654a" stroke-width="1.700" stroke-linecap="round" d="M6.800-9 3-.5M11.500-9 15.500-.5"/><path stroke="#e2a06b" stroke-width=".6" stroke-linecap="round" d="M6.400-9 2.700-1M11.100-9 15-1"/>'
        '<path fill="#5b6381" d="M6.500-14.500h5.500v3h-5.500z"/><path fill="#c9d3e6" d="M6.500-14.500h2v3h-2z"/><rect x="5" y="-12" width="9" height="3" rx="1" fill="url(#ye)"/>'
        '<rect x="4" y="-19" width="10.500" height="5" rx="1.600" fill="url(#ye)"/><path fill="#fff" opacity=".55" d="M5.500-18.300h7a.4.4 0 0 1 0 .9h-7a.4.4 0 0 1 0-.9z"/><path fill="#3c3654" d="M.8-18.700q0-.8.8-.8h2.400v6H1.600q-.8 0-.8-.8zM14.500-18h2v3h-2z"/><rect x="0" y="-18.800" width="1.900" height="4.600" rx=".9" fill="url(#gl)"/><path fill="#3c3654" d="M8-21h2.400v2H8z"/></g>'
    )


def sign():
    """right half of the sign, drawn in its 32 units; everything left of 16 is hidden behind the cells"""
    d, b = sign_sky("#7cc3e6", "#fbe9cf")
    d += (
        fade("m", "#7a7ad0", "#4b3a68")
        + fade("n", "#f4f7ff", "#b9c8f2")
        + fade("f", "#f4745a", "#c23c48")
        + fade("y", "#ffcf5e", "#f0a93a")
        + fade("gr", "#5fbf62", "#2c8154")
    )
    b += sign_cloud(24.500, 11) + '<path fill="#9db4d6" opacity=".7" d="M22 23.500Q28 17 32 19.500T45 17V24H22z"/>'
    b += '<path fill="url(#m)" d="M16 7 20 11.200 22.300 14.500 25 17 30.200 23.800H14V7z"/><path fill="#3f2f5e" opacity=".55" d="M16 15 18.500 17.500 20.500 23.800H25L21 18.500 19.500 14.500z"/><path fill="#c98a7c" opacity=".7" d="M22.500 16.500 25 19 28 23.800H26.500z"/>'
    b += '<path fill="url(#n)" d="M16 7 20 11.200 22.300 14.500 23.600 15.800 21.800 15.500 20.500 13.900 19.800 16.800 18.200 14.300 17 17.300 16 15.200 14 17V7z"/><path fill="#8ea3e0" opacity=".6" d="M16 7 20 11.200 22.300 14.500 20.500 13.900 18.500 11z"/>'
    b += '<path fill="#4a2f38" d="M16 1.200q.45-.500.900 0V8H16z"/><path fill="url(#f)" d="M16.900 1.300q2 1 3.600.2t3.500.2L22.400 3.300 24 5.200q-1.900-.8-3.500 0t-3.600 0z"/>'
    b += '<path fill="url(#gr)" d="M14 23.300q3-.7 6-.2t7-.2T45 23.200V25H14z"/><path fill="url(#y)" d="M14 24.600H45V45H14z"/><path fill="#fff" opacity=".45" d="M14 24.600H45v.4H14z"/><path stroke="#5a3a2c" stroke-width=".6" stroke-linecap="round" d="M19.500 25v2.800M22.500 25v1.500M25.500 25v2.800M28.500 25v1.500M31.500 25v2.800"/>'
    b += '<path fill="#1f6b50" d="M28 15.800 30.600 20.200H29.800L31.600 23.700H24.400L26.200 20.200H25.400z"/><path fill="#58b45c" d="M28 15.800V23.700H24.400L26.200 20.200H25.400z"/>'
    return d, b


LOOK = Vmafx()
