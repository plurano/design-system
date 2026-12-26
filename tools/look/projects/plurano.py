"""Three loads share the same wagon fittings behind a wooden toy engine."""

from stage import grad, poly, rect
from world import Project, fade

INK = "#352031"
EDGE = f' stroke="{INK}" stroke-width=".85" stroke-linejoin="round"'


def box(x, y, w, h, fill, r=0.7):
    """Round the edges of a painted wooden piece."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{EDGE}/>'


def wheel(x, r):
    """Turn a dark rim and a brass hub around the axle."""
    return (
        f'<g transform="translate({x} {-r})"><circle r="{r}" fill="url(#iron)"{EDGE}/>'
        f'<circle r="{r * 0.58:.2f}" fill="url(#brass)"{EDGE}/>'
        f'<path d="M{-r + 0.9} 0Q{-r + 0.9} {-r + 0.9} 0 {-r + 0.9}" fill="none" stroke="#ada5bc" stroke-width=".6"/>'
        '<circle r="1.25" fill="#573135"/><circle cx="-.3" cy="-.4" r=".55" fill="#fff5c3"/></g>'
    )


def engine():
    """Assemble a lacquered locomotive with a maple roof and brass trim."""
    s = box(76, -11.5, 9, 2.6, "url(#brass)") + box(78, -12.5, 3.8, 4.6, "url(#metal)")
    s += box(83, -37, 16, 27, "url(#red)", 1.5)
    s += box(85.5, -33.5, 10.5, 13, "#ffe7a7", 1.3) + box(86.7, -32.3, 8.1, 10.6, "url(#glass)", 1)
    s += poly("M87-26l4-6h2l-6 9zM90-22l4.6-7v2L91-22Z", "#fff", ' opacity=".55"')
    s += poly("M81-36.5v-2Q91-43 101-39v2.5Z", "url(#iron)", EDGE)
    s += '<path d="M82-38.4Q90-41.4 99-39" fill="none" stroke="#98b9c9" stroke-width=".7"/>'
    s += box(109, -38, 6, 13, "url(#iron)") + box(107, -40.5, 10, 5, "url(#iron)", 1.4)
    s += box(108, -36.5, 8, 2.5, "url(#brass)") + rect(110, -33, 1, 6, "#657a94")
    s += box(99, -26.5, 21, 15, "url(#boiler)", 2.5)
    for x in (102, 114):
        s += box(x, -26.5, 2.4, 15, "url(#brass)")
    s += box(118, -25.5, 3.5, 14, "url(#iron)", 1.5) + box(120.5, -24, 3, 5, "url(#brass)", 1)
    s += rect(121, -23, 1.8, 2.6, "#fffee0")
    s += box(82, -12.5, 41, 4.7, "url(#red)") + rect(83, -12, 39, 1, "#ffcb59")
    s += '<path stroke="#fff1bc" stroke-linecap="round" stroke-width=".7" d="M105-24h7M84.5-34v12M85-18h9"/>'
    s += '<path fill="none" stroke="#812e31" stroke-width=".45" opacity=".8" d="M85-16q2 .6 5 0t7 0M94-14.5h3M83-10h8m7 0h12"/>'
    s += '<path fill="none" stroke="#176c68" stroke-width=".45" d="M105-18q1.5-.6 3.5 0t5 0M109-16h4"/>'
    s += wheel(91, 6.8) + wheel(106, 4.8) + wheel(117, 4.8)
    s += box(90, -7, 17, 2, "url(#metal)", 1)
    return s + '<circle cx="91" cy="-6" r=".7" fill="#674243"/><circle cx="106" cy="-6" r=".7" fill="#674243"/>'


def landscape():
    """Set a viaduct over sunlit hills and a bush beside the line."""
    return (
        '<g id="far"><path fill="#d2c382" d="M0-6Q10-13 25-6T48-6V1H0Z"/>'
        '<path fill="#db9873" d="M0-13h48v14h-2v-7a6 6 0 0 0-12 0v7h-4v-7a6 6 0 0 0-12 0v7h-4v-7A6 6 0 0 0 2-6v7H0Z"/>'
        '<path stroke="#ffe0a6" d="M0-13.5h48"/></g>'
        '<g id="bush"><path fill="url(#leaf)" d="M1 0Q-1-8 5-7Q10-14 14-7Q19-6 17 0Z"/>'
        '<path fill="#b9dd61" d="M1-4Q1-7 5-7L4-5ZM6-7Q9-12 12-8L9-8Z"/></g>'
        '<g id="signal">'
        + box(4, -19, 3, 18, "#fff8cd")
        + box(2, -4, 7, 3, "url(#iron)")
        + box(4, -17, 10, 4, "url(#red)")
        + rect(10, -17, 2, 4, "#fff")
        + box(2, -18, 6, 6, "url(#iron)")
        + '<circle cx="5" cy="-15" r="2" fill="#ffc651"/><path stroke="#e65337" stroke-width="3" d="M5.5-12v3M5.5-6v2"/></g>'
    )


class Plurano(Project):
    """A toy train carries three different loads across a valley."""

    name, tag, org = "plurano", "many components, one craft", "plurano"
    says = "Libraries for Go, the web and Rust that fit together."
    accent, ink = "#F07A48", "#361f1c"
    sky8 = "38"
    sky16 = ("#f8b878", "#f8c080", "#f8c890", "#f8d098", "#f8d8a0", "#f8e0b0", "#f8e8c0")
    sky = ("#f6ae74", "#ffda9d", "#fff0ca")
    cloud = ("#fffce7", "#ffe3c3")
    clouds = [(-126, -51), (-52, -68), (24, -47), (152, -37), (206, -58)]
    deep4, deep8 = ("1", "0"), ("00", "0F")
    deep16 = ("#685058", "#503840", "#382830")
    deep = ("#694946", "#35232b")
    cuts = (16, 44, 78)
    seam = 78
    mark = (92, -54)
    span = (1, 124)
    namew = 0.75
    tagw = 0.8
    farw = 48
    items = [(-29, "bush", 1)]
    more_w = 130
    more = [(24, "signal", 1), (69, "bush", 1)]

    def hero_old(self, era, c, v):
        """Set the semaphore beside the wagons and trail steam above the cab."""
        if v.whole(-16, 15) and v.free(-16, 0, 15, 20):
            c.put(self.sp("signal", era), -16, 0)
        c.put(self.sp("train", era), 0, 0)
        c.put(self.sp("steam", era), 85, -42)

    def hero_new(self, v):
        """Pull the last coupling taut and let steam drift back."""
        return (
            engine() + '<path fill="url(#vapour)" d="M106-46Q104-51 109-51Q113-54 116-50Q121-45 114-42Q109-41 106-46Z'
            'M95-51Q96-56 101-55Q107-54 105-49Q102-45 97-48Q94-48 95-51ZM86-53Q86-56 90-56T94-53Q94-50 90-50T86-53Z"/>'
        )

    def ground_new(self, v, x0, w):
        """Lay the rail over an unbroken run of wooden sleepers."""
        s = rect(x0, 0, w, 12, "url(#gravel)") + rect(x0, 0, w, 3, "url(#metal)") + rect(x0, 2.2, w, 3.8, INK)
        return s + "".join(f'<use href="#sleeper" x="{x}"/>' for x in range(int(x0 // 8) * 8, int(v.right) + 1, 8))

    def front_new(self, v):
        """Draw the trackside shrubs and signals."""
        return self.uses(v)

    def sign(self):
        """Join the orange and rust blocks around a round tenon."""
        d = (
            fade("sun", "#ffc189", "#ffedbc")
            + fade("orange", "#ffaf55", "#e0612c")
            + fade("rust", "#cd6947", "#923526")
        )
        s = rect(12, -13, 33, 58, "url(#sun)")
        s += box(21.1, 9.5, 9.4, 13, "url(#rust)", 1.1)
        s += poly("M10 9.5H20.4V14H21.5a2.8 2.8 0 1 1 0 4H20.4V22.5H10Z", "url(#orange)", EDGE)
        s += '<path stroke="#ffdaa1" stroke-width=".8" d="M15 10.6h4.5M22.4 10.6h7"/><path fill="#873428" d="M22 20.5h8V22h-8Z"/>'
        return d, s

    def defs(self):
        """Define the lacquer, steam, viaduct and gravel around each sleeper."""
        return (
            fade("red", "#ff7950", "#ba3028")
            + fade("brass", "#ffe692", "#e99120", x2=0.45)
            + fade("iron", "#495673", "#201c32", x2=0.6)
            + fade("glass", "#bce9ed", "#5091b4")
            + fade("leaf", "#a7d54b", "#317354")
            + fade("vapour", "#fffef4", "#f6e1d0")
            + grad("boiler", (0, "#20958b"), (0.23, "#6bd4b2"), (0.62, "#28afa0"), (1, "#146168"))
            + grad("metal", (0, "#fff8da"), (0.45, "#a4a8ba"), (1, "#515065"))
            + fade("gravel", "#a4958c", "#655864")
            + landscape()
            + '<g id="sleeper">'
            + box(1, 3, 6, 3, "#a86040", 0.3)
            + rect(1.4, 3.4, 5.2, 0.7, "#f3ab66")
            + '<circle cx="3.5" cy="4.3" r=".6" fill="#492d36"/><path fill="#bcb0a0" d="M.6 8l1-1 2 .8-1 1ZM5 10l1-1 1.6 1-1.6.7Z"/><path fill="#453846" d="M1 10h2l-1 1ZM6 7h1l-.5 1Z"/></g>'
        )


LOOK = Plurano()
