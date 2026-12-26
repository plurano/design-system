"""A windmill grinds the colours used by the printer next door."""

from stage import grad, poly, rect
from world import Project, fade

PAINT = (("#ff79aa", "#c22760"), ("#ffe463", "#ed851c"), ("#4addca", "#0d837d"), ("#ad94ff", "#6444bc"))
EDGE = ' stroke="#392439" stroke-width=".85" stroke-linejoin="round"'


def paints():
    """Mix the four colours shared by the canvas and the open tins."""
    return "".join(fade(f"p{j}", a, b, x2=0.55) for j, (a, b) in enumerate(PAINT))


def sails():
    """Stretch the canvas between wooden spars with three sewn seams."""
    blade = "M0 0 16.5-23 23-16.5 8-4 4-3Z"
    result = ""
    for j in range(4):
        result += f'<g transform="rotate({90 * j})">' + poly(blade, f"url(#p{j})", EDGE)
        result += '<path stroke="#633745" stroke-width="1.5" d="M0 0 16.5-23"/>'
        result += '<path stroke="#ffedc8" stroke-width=".6" opacity=".8" d="M5-6 17-22M13.5-17.5l5 5M10.5-13l4.6 4.2M7.5-9l3.8 3.6"/></g>'
    return (
        result
        + f'<circle r="3.6" fill="#ed9849"{EDGE}/><circle r="1.7" fill="#613047"/><circle cx="-.7" cy="-.7" r=".6" fill="#fff"/>'
    )


def tower():
    """Build the tapered stone tower, tiled cap and balcony behind the rotor."""
    s = poly("M-10-34H10L16 0H-16z", "url(#stone)", EDGE)
    s += poly("M-13-33Q-10-43 0-46Q10-43 13-33z", "url(#roof)", EDGE)
    s += '<path stroke="#9e684e" stroke-width=".7" d="M-17-21H17M-12-34H12M6-6h4M9-9h3M-11-6h4"/>'
    s += "".join(rect(x, -21, 0.8, 4, "#67374a") for x in range(-16, 17, 4))
    s += rect(-17, -18, 34, 2, "#653140") + rect(-17, -18, 34, 0.6, "#d3894e")
    s += poly("M-5 0V-8a5 5 0 0 1 10 0V0Z", "#a15a36", EDGE)
    s += (
        rect(-2.5, -26, 5, 6, "#3e677a", EDGE) + rect(-0.4, -26, 0.8, 6, "#ffe7bc") + rect(-2.5, -23, 5, 0.6, "#ffe7bc")
    )
    return f'<g transform="translate(53)">{s}<g transform="translate(0 -33)">{sails()}</g></g>'


def tins():
    """Put highlights and running paint on the lips of four open tins."""
    s = ""
    for j, (light, dark) in enumerate(PAINT):
        s += f'<g transform="translate({82 + j * 12} 1)">'
        s += '<ellipse cx="1" rx="5.6" ry="1.2" fill="#273a37" opacity=".3"/>'
        s += poly("M-4.3-9H4.3V-1Q0 .6-4.3-1Z", "url(#tin)", EDGE)
        s += poly("M-4-7Q0-5.8 4-7V-2Q0-.8-4-2Z", f"url(#p{j})")
        s += f'<ellipse cy="-9" rx="5" ry="2" fill="#fff8d8"{EDGE}/><ellipse cy="-8.8" rx="4" ry="1.25" fill="{dark}"/>'
        s += poly("M-3.7-8.3Q-2-9.5 3-8.6Q2-7.5.4-7.6Q-.7-7.6-.7-6V-4.5a1 1 0 0 1-2 0V-7Q-2.7-7.8-3.7-8.3Z", light)
        s += '<path stroke="#fff" stroke-width=".6" stroke-linecap="round" d="M-2.2-7v1.6M-2.5-8.5h2"/></g>'
    return s


def flowers():
    """Define tulip heads in alternating rows of pigment."""
    s = '<g id="bed">'
    for j, (light, _dark) in enumerate(PAINT):
        s += f'<g transform="translate({j % 2 * 2} {3 * j})">'
        s += poly("M0 0Q1 0 1.5.7Q2 0 3 0Q3 2.4 1.5 2.4T0 0", f"url(#p{j})")
        s += poly("M1.5 2.6Q.6 2 0 2.3Q.7 3.2 1.5 2.6Q3.5 2.7 3.8 1.7Q2.6 1.7 1.5 2.6", "#98db62")
        s += f'<circle cx=".8" cy=".7" r=".4" fill="{light}"/></g>'
    return s + "</g>"


class DesignSystem(Project):
    """The colour mill and the printer's tools stand in rows of flowers."""

    name, tag, org = "design-system", "one set of colours and type", "plurano"
    says = "Shared colours, typefaces and picture sizes for every project."
    accent, ink = "#c2417c", "#272037"
    sky8 = "31"
    sky16 = ("#70c8f0", "#80d0f0", "#98d8f0", "#b0e0f0", "#c8e8f0", "#d8f0e8", "#f8f0d8")
    sky = ("#7acbf4", "#cceef5", "#fff2d6")
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#603848", "#482838", "#302030")
    deep = ("#663948", "#271b32")
    clouds = [(-112, -47), (-45, -66), (88, -41), (142, -55), (220, -42)]
    tagw = 0.73
    cuts = (27, 53, 70)
    seam = 70
    span = (1, 124)
    mark = (53, -57)
    farw = 120
    items = [(-19, "tulips", 1), (-60, "tulips", 2)]
    more = [(6, "tulips", 1)]

    def hero_old(self, era, c, v):
        """Stand the mill and the carved printing block on the horizon."""
        c.put(self.sp("mill", era), 28, 0)
        c.put(self.sp("block", era), 1, 0)
        c.put(self.sp("pots", era), 77, 0)

    def hero_new(self, v):
        """Draw the tower and wheel behind the field."""
        return tower()

    def ground_new(self, v, x0, w):
        """Run the four colour strips to both edges of the window."""
        return rect(x0, 0, w, 12, "#327c52") + "".join(
            f'<use href="#bed" x="{x}"/>' for x in range(int(x0 // 4) * 4 - 4, int(v.right) + 4, 4)
        )

    def front_new(self, v):
        """Set the paint pots in front of the mill."""
        return self.uses(v) + tins()

    def sign(self):
        """Show the four sails and their brass fastener against the morning sky."""
        d = paints() + fade("day", "#82cdf4", "#ffefcd")
        b = rect(12, -10, 32, 55, "url(#day)")
        for j in (0, 1):
            b += f'<g transform="translate(16 16) rotate({90 * j})">'
            b += poly("M0 0 8-12.5 12.5-8 7-2 3-1Z", f"url(#p{j})", EDGE)
            b += '<path d="M0 0 8-12.5" stroke="#573147" stroke-width="1.4"/><path d="M7-10l4 4M5.5-7.5l3.6 3.6" stroke="#fff3cd" stroke-width=".6"/></g>'
        return (
            d,
            b
            + f'<circle cx="16" cy="16" r="3.6" fill="#ffc365"{EDGE}/><circle cx="16" cy="16" r="1.8" fill="#603349"/>',
        )

    def defs(self):
        """Define the distant hills, blooms and material gradients."""
        return (
            paints()
            + flowers()
            + fade("roof", "#f88056", "#912043")
            + grad("stone", (0, "#fff9e3"), (0.6, "#f9e3bc"), (1, "#aa8792"), x2=1, y2=0)
            + grad("tin", (0, "#f1bb82"), (0.3, "#fff6d8"), (1, "#a79199"), x2=1, y2=0)
            + '<g id="far"><path fill="#9ad49d" d="M0-5Q28-17 55-6T93-10Q106-12 120-5V1H0Z"/><path fill="#81be89" d="M0-3Q21-9 47-3T92-4Q110-8 120-3V1H0Z"/>'
            "</g>"
            + '<g id="tulips"><path stroke="#39794a" d="M2 0v-5M7 0v-8M12 0v-4"/>'
            + "".join(
                f'<path fill="url(#p{j})" d="M{x} {y}l1.5 1L{x + 3} {y}q0 3-1.5 3T{x} {y}z"/>'
                for j, (x, y) in enumerate(((0.5, -7), (5.5, -10), (10.5, -6)))
            )
            + "</g>"
        )


LOOK = DesignSystem()
