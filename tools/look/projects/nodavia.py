"""Nodavia plots a route from a workstation to a cluster on a violet star chart."""

from functools import partial

from stage import block, grad, poly, pts, rect
from world import Project, fade, sign_sky

LINE = ' stroke="#100830" stroke-width="1" stroke-linejoin="round"'
box = partial(block, LINE)


class Nodavia(Project):
    """An astronomical dial links the desktop GPU at left to a bank of servers."""

    name, tag, org = "nodavia", "workstation GPU sharing", "tekmora"
    lines = ("Nodavia",)
    says = "A design for sharing workstation GPUs with a cluster."
    accent, ink = "#9755ed", "#140927"
    sky8 = "23"
    sky16 = ("#9878d8", "#a888e8", "#b098f0", "#b8a0f0", "#c8b0f8", "#d0c0f8", "#e0d0f8")
    sky = ("#9374d9", "#bda4f5", "#e5d6ff")
    cloud = ("#f8f2ff", "#d6c3f6")
    clouds = [(-153, -49), (-61, -53), (127, -41), (214, -51)]
    deep8 = ("03", "0F")
    deep16 = ("#302058", "#281848", "#180830")
    deep = ("#302058", "#130a30")
    farw = 80
    namew, tagw = 0.84, 0.9
    cuts = (26, 44, 63)
    seam = 63
    mark = (63, -57)
    items = [(0, "relay", 1)]
    more = [(9, "relay", 1), (56, "relay", 1)]
    more_w = 88

    def hero_old(self, era, c, v):
        """Begin the route on the workstation display."""
        c.put(self.sp("chart", era), 11, 0)

    def hero_new(self, v):
        """Finish the route at the top rack, in front of the dial."""
        s = box(45, -4, 36, 4, "url(#rimMetal)") + dial() + cluster()
        s += star(98, -48, 3.5) + star(108, -41, 2.4)
        return s + route([(28, -17), (50, -33), (61, -29), (73, -42), (83, -26), (98, -29)], 1)

    def ground_new(self, v, x0, w):
        """A violet rail with repeating diamond inlays."""
        s = rect(x0, 0, w, 12, "#281858") + rect(x0, 0, w, 3, "url(#rimMetal)")
        s += rect(x0, 4, w, 1, "#a078e8") + rect(x0, 6, w, 5, "#382070")
        for x in range(int(x0 // 6) * 6, int(x0 + w) + 1, 6):
            s += poly([(x + 1, 8.5), (x + 3, 7), (x + 5, 8.5), (x + 3, 10)], "url(#rimMetal)")
        return s

    def front_new(self, v):
        """Small crystal relays on the rail."""
        return self.uses(v)

    def defs(self):
        """Low observatory domes in the distance and a faceted relay."""
        far = poly("M0 0v-4l13 2a4 5 0 0 1 8 0Q35-5 46-2a4 4 0 0 1 8 0L68-2 80-4V0Z", "#7860b0")
        far += rect(0, -1.3, 80, 1.3, "#281858")
        far += rect(16, -4, 2, 1, "#dbc4ff") + rect(49, -4, 2, 1, "#dbc4ff")
        relay = box(1, -3, 7, 3, "url(#rimMetal)") + rect(4, -5, 1, 2, "#241950")
        relay += poly("M4.5-10L8-6.5 4.5-3 1-6.5Z", "#78ecfa", LINE)
        relay += poly("M4.5-9L7-6.5 4.5-4Z", "#8664e6")
        return finishes() + f'<g id="far">{far}</g><g id="relay">{relay}</g>'

    def sign(self):
        """A reduced dial, three rack lights and the rising arm of the route."""
        defs, s = sign_sky("#a888e8", "#e0d0f8")
        s += rect(14, 24, 31, 21, "#302058") + rect(14, 24, 31, 1, "#b8a8e8")
        s += box(9, 21, 14, 3, "url(#rimMetal)")
        s += '<circle cx="16" cy="12.5" r="10.5" fill="url(#rimMetal)"' + LINE + "/>"
        s += '<circle cx="16" cy="12.5" r="9" fill="url(#night)"/>'
        s += '<circle cx="16" cy="12.5" r="6.5" fill="none" stroke="#674ab2" stroke-width=".6"/>'
        for y in (12, 16, 20):
            s += box(22, y, 7, 4, "url(#rimMetal)") + rect(23, y + 1, 5, 1.8, "#281858")
            s += rect(23.4, y + 1.2, 1.4, 1.4, "#80f8f0")
        return defs + finishes(), s + route([(6, 17), (12, 10), (16, 12), (20, 7), (24, 14)], 0.45)


def finishes():
    """Amethyst metal and the deep violet interior of the chart."""
    return grad("rimMetal", (0, "#eee3ff"), (0.45, "#ae87ed"), (1, "#5946aa")) + fade("night", "#150e44", "#472080")


def star(x, y, radius):
    """A four-point star with a fine luminous core."""
    shape = "M0-1L.26-.26 1 0 .26 .26 0 1-.26 .26-1 0-.26-.26Z"
    return f'<g transform="translate({x} {y}) scale({radius})">' + poly(shape, "#fffde2") + "</g>"


def dial():
    """Graduated ring, latitude circles and a faint background constellation."""
    s = '<g transform="translate(63 -29)"><circle r="27" fill="url(#rimMetal)"' + LINE + "/>"
    s += '<circle r="23" fill="url(#night)"' + LINE + "/>"
    for angle in range(0, 360, 15):
        s += rect(-0.4, -26, 0.8, 2 if angle % 45 == 0 else 1, "#382070", f' transform="rotate({angle})"')
    for radius in (12, 18.5):
        s += f'<circle r="{radius}" fill="none" stroke="#7249b7" stroke-width=".6"/>'
    s += poly("M0-22V22M-22 0H22", "none", ' stroke="#58348d" stroke-width=".7"')
    s += poly("M-9 14L3 9 11 15 14 8M-6-17L2-11 6-17", "none", ' stroke="#ab8ae4" stroke-width=".7"')
    for x, y in ((3, 9), (11, 15), (14, 8), (2, -11), (6, -17), (8, -5), (18, 3), (16, -8)):
        s += f'<circle cx="{x}" cy="{y}" r=".85" fill="#d0bcff"/>'
    return s + star(7, 13, 2.7) + star(3, -18, 1.4) + "</g>"


def cluster():
    """Three rack units with turquoise activity lights and cooling fins."""
    s = box(91, -34, 28, 33, "#382070")
    for y in (-34, -23, -12):
        s += box(92, y, 26, 11, "url(#rimMetal)", 1.4) + box(94, y + 2, 22, 7, "#281858")
        s += rect(96, y + 4, 3, 3, "#80f8f0") + rect(101, y + 4, 2, 3, "#30b8d0")
        s += "".join(rect(x, y + 3.5, 1, 4, "#bda2ee") for x in (106, 108, 110, 112))
    return s + box(90, -3, 30, 3, "url(#rimMetal)")


def route(points, scale):
    """A pearl-white track inside a gold rim, with a star at each bend."""
    path = pts(points, close=False)
    s = ""
    for width, colour in ((5, "#160f3d"), (3.4, "#f89c38"), (1.6, "#fffbd4")):
        stroke = f' stroke="{colour}" stroke-width="{width * scale}" stroke-linejoin="round" stroke-linecap="round"'
        s += poly(path, "none", stroke)
    for x, y in points[1:-1]:
        s += f'<circle cx="{x}" cy="{y}" r="{3.6 * scale}" fill="#f3a332"/>'
        s += star(x, y, 5 * scale)
    return s


LOOK = Nodavia()
