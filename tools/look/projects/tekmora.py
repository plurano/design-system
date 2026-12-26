"""A telescope follows the evening star above a waymarked mountain trail."""

from stage import grad, poly, rect
from world import Project, fade

INK = "#101938"
EDGE = f' stroke="{INK}" stroke-width=".85" stroke-linejoin="round"'
STARS = (
    (-126, -55),
    (-59, -79),
    (-15, -53),
    (19, -46),
    (30, -54),
    (47, -62),
    (76, -52),
    (104, -30),
    (122, -42),
    (134, -69),
    (166, -37),
    (192, -58),
    (242, -41),
    (10, -105),
    (65, -92),
    (102, -119),
    (-50, -129),
    (136, -141),
)


def star(x, y):
    """Give the guiding star four long rays and a warm halo."""
    return (
        f'<g transform="translate({x} {y})"><circle r="8" fill="url(#halo)"/>'
        '<path fill="#fff9bd" stroke="#fffde7" stroke-width=".55" d="M0-5.3Q.6-.7 5.3 0Q.6.7 0 5.3Q-.6.7-5.3 0Q-.6-.7 0-5.3Z"/>'
        '<circle r="1.5" fill="#fff"/></g>'
    )


def telescope():
    """Mount a silver tube with two brass bands and a sky-blue objective."""
    s = '<g transform="translate(64 -31) rotate(-26.565)">'
    s += rect(0, -3, 15, 6, "url(#silver)", EDGE) + rect(10, -4, 21, 8, "url(#silver)", EDGE)
    for x in (9, 27):
        s += rect(x, -4.5, 2.4, 9, "url(#brass)", EDGE)
    s += rect(30, -5.3, 5, 10.6, "url(#steel)", EDGE)
    s += f'<ellipse cx="35" rx="1.8" ry="5.3" fill="url(#lens)"{EDGE}/>'
    s += '<path fill="none" stroke="#f1ffff" stroke-width=".7" stroke-linecap="round" d="M13-2.6h12M31-3.5h2M35-3.8q-.9 1.4-.7 3"/>'
    return s + "</g>"


def observatory():
    """Build the rock terrace and the round hall beneath its split dome."""
    s = poly("M18 0 30-9H83L88-5H91L98 0Z", "url(#rock)", EDGE)
    s += poly("M30-9H84L87-6 81-7H30Z", "#51ae78")
    s += poly("M77-6h6l-3 5H71ZM87-4h3l4 4H83Z", "#454979")
    s += rect(34, -26, 46, 16, "url(#wall)", EDGE) + rect(34, -13, 46, 3, "#263157")
    for x in (38, 45, 65, 72):
        s += rect(x, -21, 4, 6, "url(#lamp)", EDGE) + rect(x, -18.5, 4, 0.8, INK)
    s += poly("M51-10v-8a5.5 5.5 0 0 1 11 0v8Z", "url(#lamp)", EDGE)
    s += rect(56, -22, 1, 12, INK) + rect(51, -19, 11, 1, INK)
    s += poly("M33-26A24 22 0 0 1 81-26Z", "url(#blue)", EDGE)
    s += poly("M58-48Q63-43 63-27H73Q72-44 62-47.6Z", INK)
    s += '<path fill="none" stroke="#8dd7ff" stroke-width=".8" d="M62-28Q62-43 57-48M74-28Q74-40 66-46"/>'
    s += rect(31, -28, 52, 4, "url(#steel)", EDGE) + rect(32, -27.5, 49, 0.7, "#52bffa")
    s += "".join(f'<circle cx="{x}" cy="-25.5" r=".55" fill="#85b5ec"/>' for x in range(34, 82, 5))
    for j in range(5):
        s += rect(51 - j, -10 + 2 * j, 11 + 2 * j, 2, "url(#silver)", EDGE)
    return s + telescope()


def cairn():
    """Stack slate stones around a pole with a notched pennant."""
    s = '<g id="cairn">' + rect(6, -18, 1, 11, INK)
    s += poly("M6.6-18Q9-19 11-18T16-18L13.5-15.5 16-13Q13-12 11-13T6.6-13Z", "url(#flag)", EDGE)
    s += poly("M10-18Q11-18 12-17.5V-12.6L10-13Z", "#bf354c")
    for x, y, w in ((1, -4, 12), (3, -7, 8), (4, -10, 5)):
        s += f'<rect x="{x}" y="{y}" width="{w}" height="3.6" rx="1.7" fill="url(#slate)"{EDGE}/>'
        s += rect(x + 1.3, y + 0.6, w * 0.4, 0.5, "#f1dae2")
    return s + "</g>"


def trail():
    """Make a repeating stretch of grass, stepping stones and fractured rock."""
    s = '<g id="trail">'
    for x, w in ((1, 6), (9, 9), (20, 5), (26, 5)):
        s += f'<rect x="{x}" y="2" width="{w}" height="2.3" rx="1.1" fill="url(#path)"/>'
        s += poly(f"M{x} 2l-1-3 1.7 1.7.7-2.1.3 2.4 1.7-1.6L{x + 2} 2Z", "#9eda87")
    for x, y, w in ((0, 6, 8), (10, 7, 6), (18, 6, 9), (28, 7, 4), (4, 10, 8), (15, 10, 6), (24, 9, 6)):
        s += poly(f"M{x} {y}h{w}l-1 1.7h-{w - 2}Z", "url(#slate)")
    return s + "</g>"


class Tekmora(Project):
    """The observatory and its flagged path overlook a chain of mountains."""

    name, tag, org = "tekmora", "evidence before compute", "tekmora"
    says = "Tools that ask for evidence before they spend compute."
    accent, ink = "#38BDF8", "#07142d"
    sky8 = "32"
    sky16 = ("#7890d8", "#8098e0", "#98a8e8", "#b0b0e8", "#d0c0e0", "#e8c8d0", "#f8d8c0")
    sky = ("#708ddb", "#baaee6", "#ffdab9")
    clouds = []
    high = []
    deep4, deep8 = ("1", "0"), ("0C", "0F")
    deep16 = ("#383868", "#282850", "#181830")
    deep = ("#37345d", "#101734")
    cuts = (27, 53, 78)
    seam = 78
    span = (1, 119)
    mark = (57, -49)
    farw = 96
    peak = -60
    namew = 0.92
    tagw = 0.83
    items = [(1, "cairn", 1), (102, "cairn", 1)]
    more = [(25, "cairn", 1)]
    more_w = 68

    def hero_old(self, era, c, v):
        """Set the dome below the star and scatter faint stars away from the name."""
        for x, y in STARS:
            if v.free(x - 1, y + 2, 3, 3) and y > v.top + 2:
                c.rect(x, y, 1, 1, ("#88c070", "#ffffff", "#f8f8f8")[era])
        c.put(self.sp("dome", era), 15, 0)
        c.put(self.sp("star", era), 105, -48)

    def hero_new(self, v):
        """Point the telescope up towards the brightest star."""
        s = "".join(
            f'<circle cx="{x}" cy="{y}" r=".65" fill="#fff" opacity=".86"/>'
            for x, y in STARS
            if self.seam < x < v.right and y > v.top + 2 and v.free(x - 1, y + 2, 3, 3)
        )
        return s + star(110, -54) + observatory()

    def ground_new(self, v, x0, w):
        """Run the stone path along the grassy ridge."""
        s = rect(x0, 0, w, 12, "url(#rock)") + rect(x0, 0, w, 5, "#837694") + rect(x0, 0, w, 2, "#409a82")
        return s + "".join(f'<use href="#trail" x="{x}"/>' for x in range(int(x0 // 32) * 32, int(v.right) + 1, 32))

    def front_new(self, v):
        """Stand the flagged cairns on the trail."""
        return self.uses(v)

    def sign(self):
        """Pair the open dome with one star in the square evening sky."""
        d = fade("dusk", "#587bcb", "#f9c5b7") + BLUE + HALO
        s = (
            rect(12, -10, 32, 55, "url(#dusk)")
            + '<circle cx="23.5" cy="5.5" r="7" fill="url(#halo)"/><path fill="#fffbc8" stroke="#fff" stroke-width=".5" d="M23.5 2Q24 5 27 5.5Q24 6 23.5 9Q23 6 20 5.5Q23 5 23.5 2Z"/>'
        )
        s += rect(4, 20, 22.5, 7.5, "#b7bade", EDGE) + rect(12.5, 22, 5, 5.4, "#ffe26f", EDGE)
        s += rect(21, 22, 2, 3, INK) + poly("M3 19A12 10.5 0 0 1 27 19Z", "url(#blue)", EDGE)
        s += poly("M15 8.5Q17 14 17 20H20.3Q20 11 18 8.7Z", INK)
        s += '<path d="M21 18Q20 13 18.9 10.1" stroke="#82ddff" stroke-width=".75" stroke-linecap="round" fill="none"/>'
        return d, s + rect(2, 19, 26, 2, INK)

    def defs(self):
        """Define the mountain skyline, the glass and the stone finishes."""
        return (
            BLUE
            + HALO
            + cairn()
            + trail()
            + fade("flag", "#ff9561", "#e74350")
            + fade("lamp", "#fffbc5", "#ffa133")
            + grad("wall", (0, "#fff9e7"), (0.6, "#cbcee6"), (1, "#696c99"), x2=1, y2=0)
            + fade("rock", "#494873", "#23284a")
            + fade("path", "#e1cfdb", "#898bbc")
            + grad("slate", (0, "#b6aed0"), (0.42, "#8181a7"), (1, "#424373"))
            + grad("silver", (0, "#aeb2d8"), (0.2, "#fffefa"), (0.6, "#d7e5f5"), (1, "#70749d"))
            + fade("brass", "#ffec90", "#e38639")
            + fade("steel", "#2f4983", "#172044")
            + fade("lens", "#a4f5ff", "#38BDF8", x2=0.8)
            + '<g id="far"><path fill="#ada4cd" d="M0 0V-6L8-15 16-8 24-17 36-6 44-12 52-6 64-16 80-4 88-8 96-6V0Z"/>'
            '<path fill="#8f8fc2" d="M0 0V-3L9-6 19-4 30-8 45-4 56-8 74-3 82-6 96-3V0Z"/></g>'
        )


BLUE = grad("blue", (0, "#76deff"), (0.4, "#38BDF8"), (1, "#0052CC"), x2=0.8)
HALO = '<radialGradient id="halo"><stop stop-color="#fff5a9" stop-opacity=".85"/><stop offset="1" stop-color="#fffddd" stop-opacity="0"/></radialGradient>'
LOOK = Tekmora()
