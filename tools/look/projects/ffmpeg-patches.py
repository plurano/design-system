"""ffmpeg-patches: fixes in one series. Hero = a patched hot-air balloon by a river, and a sewing table."""

from stage import grad, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#301820"
FAR_BALLOON = (104, -44)


class FfmpegPatches(Project):
    """morning in the meadow: the balloon being patched, pegs, table, a second balloon far off"""

    name, tag, org = "ffmpeg-patches", "fixes for FFmpeg", "vidiko"
    says = "Fixes for FFmpeg, kept in one series and sent upstream."
    accent = "#c43c34"
    ink = "#3a1018"
    sky8 = "32"
    sky16 = ("#90c0f0", "#98c8f0", "#a8d0f0", "#b8d8e8", "#c8e0e0", "#d8e8d8", "#e8f0d0")
    sky = ("#94c4f2", "#c4def0", "#eef2d4")
    cloud = ("#ffffff", "#dce8f4")
    clouds = [(-108, -58), (10, -66), (160, -52), (-180, -48), (230, -64), (-250, -60), (300, -46)]
    deep4, deep8 = ("1", "0"), ("1C", "1C")
    deep16 = ("#305880", "#284868", "#203850")
    deep = ("#2c5c9c", "#14203c")
    farw = 96
    namew = 1.0
    cuts = (46, 70, 86)
    seam = 86
    mark = (62, -58)
    span = (22, 125)
    items = [(-28, "flowers", 1), (-66, "bush", 1), (136, "flowers", 1), (-134, "flowers", 1), (164, "bush", 1)]
    more = [(-190, "bush", 1), (204, "flowers", 1), (250, "bush", 1), (-240, "flowers", 1), (6, "flowers", 1)]

    def hero_old(self, era, c, v):
        """the balloon with its table, and the far one high on the right"""
        c.put(self.sp("balloon", era), 20, 1)
        c.put(self.sp("tiny", era), *FAR_BALLOON)

    def hero_new(self, v):
        """the far balloon"""
        x, y = FAR_BALLOON
        return f'<use href="#tiny" x="{x}" y="{y}"/>'

    def ground_new(self, v, x0, w):
        """meadow, a strip of sand and the river with light that runs along it"""
        a = int(x0 // 24) * 24
        k = int((x0 + w - a) // 24) + 1
        s = rect(x0, 0, w, 5.5, "url(#me)") + rect(x0, 5, w, 1.2, "#d8b888") + rect(x0, 6, w, 7, "url(#ri)")
        flow = "".join(
            f"M{a + 24 * i + x} {y}q{q / 2}-1 {q} 0t{q} 0"
            for i in range(k)
            for x, y, q in ((2, 8, 4), (13, 10, 4), (7, 12, 3))
        )
        tufts = "".join(f"M{a + 24 * i + 3} 2l1-2 1 2M{a + 24 * i + 16} 4l1-2 1 2" for i in range(k))
        s += f'<path fill="none" stroke="#e4f6ff" stroke-width=".6" stroke-linecap="round" opacity=".85" d="{flow}"/>'
        return s + f'<path fill="none" stroke="#2f7c40" stroke-width=".6" stroke-linecap="round" d="{tufts}"/>'

    def front_new(self, v):
        """flowers, pegs and ropes, basket, cloth with its patches, needle and table"""
        return self.uses(v) + ropes() + basket() + envelope() + needle() + table()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


CLOTH = (
    "M55-61Q62-62.500 69-61C83-58 90.500-52 90.500-44C90.500-35 79-29 69-21.500H55"
    "C45-29 33.500-35 33.500-44C33.500-52 41-58 55-61z"
)


def ropes():
    """two ropes down to their pegs"""
    s = f'<path stroke="{K}" stroke-width="1" d="M38-34 24.500-2M83-32 77.500-2"/>'
    return (
        s
        + f'<g fill="url(#wd)" stroke="{K}" stroke-width=".8" stroke-linejoin="round"><path d="M23-4h3V0h-3zM76-4h3V0h-3z"/><path d="M22-5.500h5v2h-5zM75-5.500h5v2h-5z"/></g>'
    )


def basket():
    """cords and wicker basket"""
    s = '<path stroke="#684030" stroke-width=".9" d="M55.500-23v10M69.500-23v10M59.500-23 58.500-13M65.500-23l1 10"/>'
    s += f'<g stroke="{K}" stroke-width=".9" stroke-linejoin="round"><path fill="url(#wd)" d="M53-12.500h19L70.500-1q-8 2-16 0z"/><rect x="52" y="-14" width="21" height="3" rx="1.500" fill="#e0a864"/></g>'
    weave = "".join(f"M{54 + 2 * (j % 2)} {y}h2m2 0h2m2 0h2m2 0h2m2 0h1" for j, y in enumerate((-9, -6.5, -4)))
    return s + f'<path stroke="#f0c488" stroke-width="1.100" d="{weave}"/>'


def stitched(x, y, w, h, colour, turn):
    """one patch with stitches across its edge, turned a little on the cloth"""
    cross = "".join(f"M{x + i + 1.5} {y - 1.2}v2.400M{x + i + 1.5} {y + h - 1.2}v2.400" for i in range(0, w - 2, 3))
    cross += "".join(f"M{x - 1.2} {y + j + 2}h2.400M{x + w - 1.2} {y + j + 2}h2.400" for j in range(0, h - 2, 3))
    s = f'<g transform="rotate({turn} {x + w / 2} {y + h / 2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.200" fill="{colour}" stroke="{K}" stroke-width=".6"/>'
    s += f'<path stroke="#fff" opacity=".6" stroke-width=".8" stroke-linecap="round" d="M{x + 2} {y + 2.2}h{w - 5}"/>'
    return s + f'<path stroke="{K}" stroke-width=".7" stroke-linecap="round" d="{cross}"/></g>'


def envelope():
    """the cloth of the balloon with its seams and patches, one of them half sewn"""
    s = f'<path fill="url(#fpcloth)" d="{CLOTH}"/><clipPath id="fpclip"><path d="{CLOTH}"/></clipPath><g clip-path="url(#fpclip)">'
    s += '<path fill="none" stroke="#8c2830" stroke-width=".8" opacity=".75" d="M62-62Q32-45 56-22M62-62Q50-45 59-22M62-62Q76-45 66-22M62-62Q94-45 69-22"/>'
    s += '<ellipse cx="46" cy="-51" rx="10" ry="6" fill="url(#fpglint)"/><rect x="30" y="-25" width="64" height="4" fill="#f8c840"/></g>'
    s += f'<path fill="none" stroke="{K}" stroke-width="1.100" stroke-linejoin="round" d="{CLOTH}"/>'
    s += stitched(36, -41, 10, 9, "#f8c840", -6) + stitched(50, -36, 11, 10, "#58b868", 4)
    s += stitched(51, -55, 9, 8, "#f8e8c0", -3) + stitched(63, -55, 10, 9, "#3c74cc", 6)
    s += f'<path fill="#f8e8c0" stroke="{K}" stroke-width=".7" stroke-linejoin="round" d="M72-44h12v7l-5 5h-7z"/>'
    s += f'<path fill="#d8b888" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M84-37H79v5z"/>'
    stitches = "".join(f"M{73.5 + i} -45.200v2.400M70.800 {i - 42.5}h2.400" for i in (0, 3, 6, 9))
    return s + f'<path stroke="{K}" stroke-width=".8" stroke-linecap="round" d="{stitches}"/>'


def needle():
    """the thread from the last stitch and the needle that hangs on it"""
    s = f'<path fill="none" stroke="{K}" stroke-width=".8" stroke-linecap="round" d="M82.500-44q12 3 10.500 11t-.5 7"/>'
    s += f'<path stroke="{K}" stroke-width="2.200" stroke-linecap="round" d="M92.500-26 95.500-17"/>'
    return s + '<path stroke="#f0f4f8" stroke-width="1" stroke-linecap="round" d="M92.500-26 95.500-17"/>'


def table():
    """sewing table, two rolls of cloth and two spools"""
    s = f'<g stroke="{K}" stroke-width=".8" stroke-linejoin="round">'
    s += '<path fill="url(#wd)" d="M101-12h3V0h-3zM119-12h3V0h-3zM104-6h15v2h-15z"/><rect x="98" y="-15" width="27" height="3" rx=".8" fill="#d89858"/>'
    for x, y, w, colour in ((100, -20, 13, "#3c74cc"), (102, -25, 12, "#f8c840")):
        s += f'<rect x="{x}" y="{y}" width="{w}" height="5" rx="2.400" fill="{colour}"/><ellipse cx="{x + 2}" cy="{y + 2.5}" rx="1.700" ry="2.500" fill="#f8e8c0"/>'
        s += f'<circle cx="{x + 2}" cy="{y + 2.5}" r=".6" fill="{K}" stroke="none"/><path stroke="#fff" opacity=".6" d="M{x + 5} {y + 1.4}h{w - 7}"/>'
    for x, colour in ((115, "#58b868"), (120, "#9858b8")):
        s += f'<path fill="{colour}" d="M{x} -21h4v5h-4z"/><path fill="#d89858" d="M{x - 0.4} -22.500h4.800v1.500h-4.800zM{x - 0.4} -16.500h4.800v1.500h-4.800z"/>'
    return s + "</g>"


DEFS = (
    grad("fpcloth", (0, "#f4805c"), (0.45, "#d84838"), (1, "#8c2c40"), x2=1, y2=0.6)
    + '<radialGradient id="fpglint"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    + grad("wd", (0, "#bc7c44"), (1, "#74442c"), x2=1, y2=0)
    + grad("me", (0, "#78cc70"), (1, "#3c9450"))
    + grad("ri", (0, "#5c9cdc"), (1, "#2c5c9c"))
    + grad("h1", (0, "#90bcb0"), (1, "#c8e0c8"))
    + grad("h2", (0, "#70a884"), (1, "#a8d0a0"))
    + '<g id="far"><path fill="url(#h1)" d="M0 0Q14-13 28-13T52 0zM44 0Q58-9 70-9T96 0z"/><path fill="url(#h2)" d="M26 0q10-8 20-3 6 1 10 3zM76 0q10-9 20-6V0z"/></g>'
    + f'<g id="tiny"><g transform="translate(0 -16)" stroke="{K}" stroke-width=".7" stroke-linejoin="round"><path fill="url(#fpcloth)" d="M5.500.5c3 0 5 2 5 4.500 0 3-3 4-4 6h-2c-1-2-4-3-4-6 0-2.500 2-4.500 5-4.500z"/><path fill="#f8c840" d="M5.500.5q-3 4.500-1 10.500h2q2-6-1-10.500z"/><path fill="#a86838" d="M4 13h3v3H4z"/><path fill="none" d="M4.500 11v2M6.500 11v2"/></g></g>'
    + f'<g id="flowers"><g transform="translate(0 -9)"><path fill="none" stroke="#2f7c40" stroke-width="1" stroke-linecap="round" d="M2.500 3q0 4 2 6M6 5v4M9.500 3q0 4-2 6"/><g stroke="{K}" stroke-width=".5"><circle cx="2.500" cy="2.500" r="2" fill="#fff"/><circle cx="6" cy="4.500" r="2" fill="#d84838"/><circle cx="9.500" cy="2" r="2" fill="#f8c840"/></g></g></g>'
    + f'<g id="bush"><g transform="translate(0 -11)"><path fill="#48985c" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M0 11q-.5-5 4-6 1-5 6-4 4 0 4 4 3 1 3 6z"/><path fill="none" stroke="#88d088" stroke-width="1" stroke-linecap="round" d="M4 7q1-3 4-3"/></g></g>'
)


def sign():
    """right half of the sign in its 32 units: the balloon with its patch over the meadow"""
    d, b = sign_sky("#94c4f2", "#e4eedc")
    d += fade("e", "#e45c44", "#8c2c40") + fade("h", "#78cc70", "#3c9450")
    b += sign_cloud(24, 3)
    b += f'<path fill="url(#e)" stroke="{K}" stroke-width=".9" stroke-linejoin="round" d="M16 3c7 0 11.500 4 11.500 9.500 0 5-5 7-8.500 8.500h-6c-3.500-1.500-8.500-3.500-8.500-8.500C4.500 7 9 3 16 3z"/>'
    b += f'<path fill="#f8e8c0" stroke="{K}" stroke-width=".7" d="M17 7h8v8h-8z"/>'
    b += f'<path stroke="{K}" stroke-width=".8" stroke-linecap="round" d="M19.500 6v2M22.500 6v2M19.500 14v2M22.500 14v2M16 9.500h2M16 12.500h2M24 9.500h2M24 12.500h2"/>'
    b += '<path fill="url(#h)" d="M14 27.500q8-1.500 31 0V45H14z"/>'
    b += f'<path stroke="{K}" stroke-width=".8" d="M19.500 21v4M12.500 21v4"/><path fill="#a86838" stroke="{K}" stroke-width=".8" stroke-linejoin="round" d="M11 25h10v4H11z"/>'
    return d, b


LOOK = FfmpegPatches()
