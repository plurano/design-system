"""plugin-lastfm: listening kept and counted. Hero = a gramophone whose notes land as tally marks in a book."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#301828"


class PluginLastfm(Project):
    """late afternoon on a garden terrace: gramophone, notes, tally book, records and a plant"""

    name, tag, org = "plugin-lastfm", "your listening, kept and counted", "jellysin"
    says = "Last.fm music integration for Jellyfin 12."
    accent = "#d83840"
    ink = "#2a1232"
    sky8 = "37"
    sky16 = ("#a0a8e0", "#b8b0e0", "#d0b8d8", "#e8c0c8", "#f8c8b0", "#f8d8a8", "#f8e8b8")
    sky = ("#a9b0e6", "#f2c6bc", "#ffe6ae")
    cloud = ("#fff8ee", "#f6d8d0")
    clouds = [(-40, -66), (76, -64), (146, -50), (-112, -50), (-170, -62), (204, -60), (-215, -44), (262, -50)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#784838", "#503038", "#382030")
    deep = ("#6e4032", "#2a1822")
    farw = 96
    tagw = 0.74
    cuts = (20, 44, 68)
    seam = 68
    mark = (55, -58)
    span = (-4, 118)
    items = [(-15, "plant", 0), (46, "stack", 0)]
    more = [(8, "plant", 1), (52, "stack", 1)]
    more_w = 88

    def hero_old(self, era, c, v):
        """nothing behind the terrace: the gramophone stands on it, see items_old"""

    def items_old(self, era, c, v):
        """plants and records on the planks, then the gramophone with its book"""
        super().items_old(era, c, v)
        c.put(self.sp("gramophone", era), -2, 1)

    def hero_new(self, v):
        """nothing stands behind the hero in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """wooden planks with joints and nails"""
        a = int(x0 // 24) * 24
        k = int((x0 + w - a) // 24) + 1
        s = rect(x0, 0, w, 12, "url(#pk)") + rect(x0, 0, w, 1.2, "#f0b070") + rect(x0, 1.2, w, 0.5, K)
        for y, joint in ((2, 6), (5, 17), (8, 2)):
            s += rect(x0, y + 2.4, w, 0.6, "#683828") + rect(x0, y + 3, w, 0.4, "#e0a060")
            s += "".join(
                f'<path stroke="#582c24" stroke-width=".7" d="M{a + 24 * i + joint} {y}v2.400"/>'
                f'<circle cx="{a + 24 * i + joint - 2}" cy="{y + 1.2}" r=".6" fill="#f8d880"/>'
                f'<circle cx="{a + 24 * i + joint + 2}" cy="{y + 1.2}" r=".6" fill="#f8d880"/>'
                for i in range(k)
            )
        grain = "".join(
            f"M{a + 24 * i + x} {y}q{q / 2}-.7 {q} 0"
            for i in range(k)
            for x, y, q in ((10, 3.2, 6), (19, 6.2, 4), (6, 9.4, 7))
        )
        return s + f'<path fill="none" stroke="#8c4c30" stroke-width=".4" stroke-linecap="round" d="{grain}"/>'

    def front_new(self, v):
        """plants and records, then gramophone, notes and book"""
        return self.uses(v) + stand() + horn() + book() + notes()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


def stand():
    """wooden stand, box with crank, record and brass neck"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<path fill="url(#wo)" d="M5-6h4V0H5zM35-6h4V0h-4zM9-3h26v2H9zM2-9h40v3H2z"/>'
    s += '<path fill="url(#wo)" d="M6-18h32v8H6z"/><path fill="#784030" d="M5-11h34v1.500H5z"/>'
    s += '<path fill="url(#go)" d="M9-14h20v3H9z"/><path fill="url(#go)" d="M1-17h3v3h3v2H1z"/>'
    s += '<circle cx="2.500" cy="-18" r="1.800" fill="#d83840"/>'
    s += '<ellipse cx="22" cy="-20" rx="14" ry="2.600" fill="#382840"/><ellipse cx="22" cy="-20.200" rx="4" ry="1" fill="#d83840"/></g>'
    s += '<path fill="none" stroke="#685880" stroke-width=".5" d="M11-20q4-1.800 8-1.800M27-18.400q4-.4 6-1.400"/>'
    neck = "M23-22Q18-24 20-27T28-29"
    s += f'<path fill="none" stroke="{K}" stroke-width="6" d="{neck}"/>'
    return (
        s
        + f'<path fill="none" stroke="#d89830" stroke-width="4" d="{neck}"/><path fill="none" stroke="#f8e088" stroke-width="1.200" d="{neck}"/>'
    )


def horn():
    """the fluted cone and the open mouth"""
    cone = "M26-32Q44-37 55-57V-17Q44-24 26-26z"
    s = f'<path fill="url(#co)" stroke="{K}" stroke-width="1" stroke-linejoin="round" d="{cone}"/>'
    s += '<path fill="none" stroke="#982038" stroke-width=".8" d="M27-30Q42-32 52-46M27-29H54M27-28Q42-26 52-28"/>'
    s += '<path fill="none" stroke="#f87868" stroke-width=".9" stroke-linecap="round" d="M29-32.500Q42-36 50-49"/>'
    s += f'<path fill="url(#go)" stroke="{K}" stroke-width="1" d="M54-19v-2h2v4h-2z"/>'
    s += f'<ellipse cx="55" cy="-37" rx="11.200" ry="20.200" fill="url(#go)" stroke="{K}" stroke-width="1"/>'
    s += '<ellipse cx="55" cy="-37" rx="8.800" ry="17.600" fill="url(#mo)"/><ellipse cx="51.500" cy="-34" rx="3.600" ry="6" fill="#581028"/>'
    s += (
        '<path fill="none" stroke="#f87868" stroke-width=".8" stroke-linecap="round" opacity=".8" '
        'd="M53-40 55-53M54-39 61-47M55-35 63-36M54-31 61-27M52-28 55-22"/>'
    )
    s += '<path fill="none" stroke="#fff6d8" stroke-width="1.100" stroke-linecap="round" d="M46.500-44q2-9 7-11"/>'
    return s


def tallies():
    """the counting strokes on both pages, the last group still open"""
    full = [(x, y) for y in (-28, -21, -14) for x in (74, 83)] + [(96, -28), (105, -28), (96, -21)]
    groups = [(x, y, 4) for x, y in full] + [(105, -21, 3)]
    ink = "".join(f"M{x + 2 * i + 0.5} {y}v5" for x, y, k in groups for i in range(k))
    slash = "".join(f"M{x - 1} {y + 3.8}l9-2.600" for x, y in full)
    return f'<path stroke="{K}" stroke-width=".9" d="{ink}"/><path stroke="#d83840" stroke-width=".9" d="{slash}"/>'


def book():
    """lectern, cover, the two open pages and the ribbon"""
    s = f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round">'
    s += '<path fill="url(#wo)" d="M89-5h8v5h-8zM83-2h20v2H83z"/>'
    s += '<path fill="#a02848" d="M69-30h48v26H69z"/>'
    s += '<path fill="url(#pa)" d="M71-31Q80-35 93-30V-6Q80-9 71-6zM115-31Q106-35 93-30V-6Q106-9 115-6z"/>'
    s += '<path fill="#d83840" d="M104-7h3V1l-1.500-1.500L104 1z"/></g>'
    s += '<path fill="none" stroke="#e0c8a0" stroke-width=".8" d="M91-29.500V-8M113.500-30V-8M96-12h13M96-10h9"/>'
    return s + tallies()


def notes():
    """four round notes on a dotted way from the horn to the book"""
    s = '<path fill="none" stroke="#fff0b0" stroke-width="1.200" stroke-linecap="round" stroke-dasharray="0 3" d="M67-38Q74-52 86-50T107-36"/>'
    for x, y in ((69, -49), (80, -56), (92, -52), (102, -45)):
        s += f'<path fill="none" stroke="{K}" stroke-width="1.200" stroke-linecap="round" stroke-linejoin="round" d="M{x + 5.5} {y + 8}V{y + 0.5}q.5 2 3 3.500"/>'
        s += f'<ellipse cx="{x + 3}" cy="{y + 8}" rx="3.200" ry="2.500" fill="#d83840" stroke="{K}" stroke-width=".8"/>'
        s += f'<circle cx="{x + 2}" cy="{y + 7.2}" r=".8" fill="#f89888"/>'
    return s


DEFS = (
    grad("wo", (0, "#d08048"), (1, "#8c482c"))
    + grad("go", (0, "#ffe490"), (0.5, "#f0b840"), (1, "#b87028"), x2=1, y2=1)
    + grad("co", (0, "#f06858"), (0.45, "#d83840"), (1, "#8c1c34"))
    + grad("mo", (0, "#e84c48"), (1, "#8c1834"), x1=1, x2=0)
    + grad("pa", (0, "#fffaec"), (1, "#ecdcb8"))
    + grad("pk", (0, "#c87c48"), (0.5, "#a86038"), (1, "#784030"))
    + grad("fa", (0, "#aab49c"), (1, "#d8c8a8"))
    + '<g id="far" fill="url(#fa)"><path d="M0 0V-5Q14-14 24-12T48-5 58-10 74-6 96-5V0z"/>'
    + "".join(
        f'<path d="M{x + 2} {y}h1v3h-1z"/><circle cx="{x + 2.5}" cy="{y}" r="2.800" fill="#8ca088"/>'
        for x, y in ((14, -12), (21, -13), (49, -7), (60, -9), (84, -5))
    )
    + "</g>"
    + f'<g id="plant"><g transform="translate(0 -19)" stroke="{K}" stroke-width=".8" stroke-linejoin="round">'
    + '<path fill="url(#le)" d="M7 13Q0 11 1 5q6 0 7 6zM8 13Q4 4 7 .5q6 3 3 11zM8 13q0-9 7-9 1 8-6 10z"/>'
    + '<path fill="url(#po)" d="M3 13h10v2.500h-1L11 19H5l-1-3.500H3z"/></g></g>'
    + grad("le", (0, "#80c860"), (1, "#307850"))
    + grad("po", (0, "#e88858"), (1, "#a84830"))
    + f'<g id="stack" stroke="{K}" stroke-width=".8" stroke-linejoin="round">'
    + '<path fill="#7858a8" d="M0-14h11V0H0z"/><circle cx="14" cy="-6" r="6" fill="#382840"/>'
    + '<circle cx="14.500" cy="-6" r="2.200" fill="#d83840"/><path fill="#68b850" d="M1-12h11V0H1z"/>'
    + '<path fill="#f8d058" stroke="none" d="M3-9.500h7v2H3zM1.400-3.200h10.200v1H1.400z"/><path fill="none" d="M3-5.500h5"/></g>'
)


def sign():
    """right half of the sign in its 32 units: the mouth of the horn, its cone and the box"""
    d, b = sign_sky("#b8b0d8", "#f8d0b0")
    d += fade("m", "#e84c48", "#8c1834") + fade("g", "#ffe490", "#c88030") + fade("w", "#d08048", "#8c482c")
    b += sign_cloud(24, 27)
    b += rect(14, 26, 31, 19, "#b86838") + rect(14, 26, 31, 0.9, "#784030")
    b += f'<path fill="#d83840" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="M13 16.500Q19 12 22 4V25Q19 20 13 20z"/>'
    b += f'<path fill="url(#w)" stroke="{K}" stroke-width=".9" d="M5 22h15v6H5z"/>' + rect(13, 24, 4, 1, "#f8d058")
    b += f'<ellipse cx="22" cy="14" rx="6.500" ry="10.500" fill="url(#g)" stroke="{K}" stroke-width=".9"/>'
    b += '<ellipse cx="22" cy="14" rx="4.400" ry="8.200" fill="url(#m)"/><ellipse cx="20.800" cy="15" rx="2" ry="3.400" fill="#581028"/>'
    b += '<path fill="none" stroke="#fff6d8" stroke-width=".8" stroke-linecap="round" d="M18.500 11q1-4.500 3.500-5.500"/>'
    return d, b


LOOK = PluginLastfm()
