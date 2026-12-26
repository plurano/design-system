"""golusoris: parts that fit to a whole app. Hero = a house of plug-in rooms, the crane brings the last one; the ground = the base plate."""

from stage import grad, n, rect
from world import Project, fade, sign_cloud, sign_sky


class Golusoris(Project):
    """a house put together from rooms, the next one hangs on the crane"""

    name, tag, org = "golusoris", "composable Go framework", "plurano"
    says = "Take the parts you need and fit them to one application."
    accent = "#e0a020"
    ink = "#2b2036"
    sky8 = "31"
    sky16 = ("#88b0f0", "#90b8f0", "#a0c0f0", "#b0c8f0", "#c8d0e8", "#e8d0d8", "#f8d0b8")
    sky = ("#a3c6f2", "#dfe3ee", "#ffdfcb")
    cloud = ("#ffffff", "#f6e6e6")
    clouds = [(-40, -70), (128, -40), (150, -58), (-110, -50), (-170, -60), (206, -48), (-215, -46), (262, -56)]
    deep4, deep8 = ("1", "0"), ("0C", "0F")
    deep16 = ("#686080", "#484060", "#302840")
    deep = ("#6d6484", "#2a2138")
    span = (4, 124)
    whole = 124  # the full hero, no free columns: README and share picture stay as they are
    mark = (48, -58)
    cuts = (24, 46, 68)
    seam = 68
    items = ()
    namew, tagw, dx = 0.84, 0.95, 3
    more = [(8, "tree", 1), (24, "part", 1), (62, "tree", 1)]
    more_w = 82

    def hero_old(self, era, c, v):
        """crane first, the house stands in front of it"""
        c.put(self.sp("crane", era), 60, 1)
        c.put(self.sp("house", era), 4, 1)

    def hero_new(self, v):
        """crane first, the house stands in front of it"""
        return crane() + house()

    def ground_new(self, v, x0, w):
        """paving slabs"""
        a = int(x0 // 24) * 24
        c = int((x0 + w - a) // 24) + 1
        s = rect(x0, 0, w, 12, "url(#gp)")
        s += "".join(f'<use href="#gt" x="{a + 24 * i}"/>' for i in range(c))
        return (
            s
            + '<path fill="#2b2036" opacity=".28" d="M4 0H92q-3 1.600-9 1.600H14Q6 1.600 4 0zM96 0h22q-3 1.400-8 1.400h-8Q98 1.400 96 0z"/>'
        )

    def front_new(self, v):
        """trees and spare rooms on the pavement"""
        return self.uses(v)

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and parts used more than once"""
        return DEFS


def body(x, y, g, plug=True):
    """the shell of one room in colour g; plug draws the part that fits the room above"""
    s = (
        f'<path fill="url(#{g})" d="M{x + 9.5} {y + 0.4}v-1.900q0-.5.5-.5h8q.5 0 .5.5v1.900z"/><path fill="#fff" opacity=".45" d="M{x + 10.2} {y - 1.6}h7.600v.6h-7.600z"/>'
        if plug
        else ""
    )
    s += f'<rect x="{x + 0.2}" y="{y + 0.2}" width="27.600" height="14.700" rx="1.600" fill="url(#{g})"/><path fill="url(#sh)" d="M{x + 22} {y + 0.2}h4.200q1.600 0 1.600 1.600v11.500q0 1.600-1.600 1.600H{x + 22}z"/>'
    s += f'<path fill="#fff" opacity=".5" d="M{x + 1.4} {y + 0.8}h25.200v.6H{x + 1.4}zM{x + 0.8} {y + 1.6}h.6v11h-.6z"/><path fill="#2b2036" opacity=".22" d="M{x + 0.3} {y + 13.2}h27.400q0 1.700-1.600 1.700H{x + 1.9}q-1.600 0-1.600-1.700z"/>'
    return s


def pane(x, y, w, h, bar=True):
    """a framed window, with or without a bar"""
    s = f'<rect x="{x - 0.8}" y="{y - 0.8}" width="{w + 1.6}" height="{h + 1.6}" rx=".8" fill="#fff8ec"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx=".4" fill="url(#gl)"/><path fill="#fff" opacity=".4" d="M{x + 0.6} {y + h - 0.3}l{n(w * 0.5)}-{n(h - 0.6)}h1.300l-{n(w * 0.5)} {n(h - 0.6)}z"/>'
    return s + (f'<path fill="#fff8ec" d="M{n(x + w / 2 - 0.35)} {y}h.7v{h}h-.7z"/>' if bar else "")


def house():
    """the rooms that already stand"""
    s = body(6, -15, "te", False)
    s += (
        '<rect x="10.200" y="-12" width="8.600" height="12" rx="1" fill="#fff8ec"/><rect x="11" y="-11.200" width="7" height="11.200" rx=".6" fill="url(#wo)"/><rect x="12.800" y="-10" width="3.400" height="3.600" rx=".5" fill="#ffedb0"/><circle cx="16.500" cy="-4" r=".5" fill="#fff"/>'
        + pane(23, -11, 7, 5)
    )
    s += body(34, -15, "ye", False) + pane(38, -8, 20, 6)
    s += (
        '<path fill="#2b2036" opacity=".2" d="M37-9h22v1.700H37z"/><path fill="#fff8ec" d="M37-13.500h22l.8 4.300H36.200z"/><path fill="url(#aw)" d="'
        + "".join(f"M{x}-13.500h2v4.300q-1 .9-2 0z" for x in range(37, 59, 4))
        + '"/>'
    )
    s += (
        body(62, -15, "co")
        + '<rect x="67.200" y="-11.800" width="17.600" height="11.800" rx=".9" fill="#8c3b46" opacity=".55"/><rect x="68" y="-11" width="16" height="11" rx=".4" fill="url(#ga)"/><path stroke="#b9a9bb" stroke-width=".45" d="M68-8.800h16M68-6.600h16M68-4.400h16M68-2.200h16"/><path stroke="#6a5570" stroke-width=".8" stroke-linecap="round" d="M74.500-1.300h3"/>'
    )
    s += '<path fill="#2b2036" opacity=".16" d="M68-11h16v1.300H68z"/>'
    s += (
        body(6, -30, "bl", False)
        + pane(11, -26, 7, 7)
        + pane(22, -26, 7, 7)
        + '<path fill="#fff8ec" d="M9.500-18h10v1h-10zM20.500-18h10v1h-10z"/>'
    )
    s += (
        body(34, -30, "gr")
        + pane(44, -27, 8, 11.5)
        + '<path fill="none" stroke="#fff8ec" stroke-width=".9" stroke-linecap="round" d="M38.500-20.800h19M38.500-16.300h19'
        + "".join(f"M{x}-20.800v4.500" for x in range(39, 58, 2))
        + '"/>'
    )
    # flowers on the balcony
    s += '<path fill="#4d8a4c" d="M39-21q1-2 2-.6 1-1.700 2 .6zM53.500-21q1-2 2-.6 1-1.700 2 .6z"/><circle cx="40" cy="-22" r=".7" fill="#ff8a78"/><circle cx="42" cy="-22" r=".7" fill="#ffd85e"/><circle cx="54.600" cy="-22" r=".7" fill="#ffd85e"/><circle cx="56.500" cy="-22" r=".7" fill="#ff8a78"/>'
    s += (
        body(20, -45, "ye", False)
        + '<circle cx="34" cy="-37" r="4.500" fill="#fff8ec"/><circle cx="34" cy="-37" r="3.700" fill="url(#gl)"/><path stroke="#fff8ec" stroke-width=".7" d="M34-40.700v7.400M30.300-37h7.400"/>'
    )
    s += '<path fill="url(#ga)" d="M40-56h5v8h-5z"/><path fill="#fff" d="M39.500-56.500h6v1.200h-6z"/><path fill="#2b2036" opacity=".2" d="M17.800-45h32.400l-1 1.200H18.800z"/><path fill="url(#rf)" d="M28.500-51.500h11q1 0 2 .7L51-45.700q.6.900-.6.900H17.600q-1.200 0-.6-.9l9.500-5.100q1-.7 2-.7z"/><path fill="#fff" opacity=".35" d="M28.500-51.200h11.200l1 .6H27.400z"/>'
    return s


def crane():
    """the crane with the room on its hook"""
    s = '<rect x="97.500" y="-3.200" width="16" height="3.200" rx=".8" fill="url(#ga)"/><path fill="#fff" opacity=".7" d="M98.200-2.900h14.600v.5H98.200z"/>'
    zig = "".join(f"M{102 if i % 2 else 108.500}-{4 + 5 * i}L{108.5 if i % 2 else 102}-{9 + 5 * i}" for i in range(9))
    s += f'<path stroke="#c98338" stroke-width=".8" d="{zig}"/><path fill="url(#mo)" d="M101-52h2v49h-2z"/><path fill="#c07a34" d="M108-52h2v49h-2z"/>'
    zag = "".join(f"M{66 + 4 * i}-{52 if i % 2 else 55}l4-{3 if i % 2 else -3}".replace("--", "") for i in range(8))
    s += f'<path fill="none" stroke="#c98338" stroke-width=".7" d="{zag}"/><path fill="url(#mo)" d="M66-56h56v1.200H66z"/><path fill="#d6903c" d="M66-52.300h50v1.200H66zM66-56h1.200v5H66z"/>'
    s += '<path stroke="#8f7a8c" stroke-width=".5" d="M105.500-61 72-56M105.500-61 119-56"/><path fill="#d6903c" d="M104.500-61.500h2v5h-2z"/>'
    s += '<rect x="113.500" y="-56.500" width="9" height="10" rx="1" fill="url(#cw)"/><path fill="#fff" opacity=".35" d="M114.300-56h7.400v.6h-7.400z"/><rect x="99.500" y="-57.300" width="12" height="7.500" rx="1.200" fill="url(#mo)"/><rect x="101.300" y="-55.700" width="5.600" height="4.400" rx=".7" fill="url(#gl)"/><path fill="#fff" opacity=".45" d="M102-51.600l2.800-3.900h1l-2.800 3.900z"/>'
    # hanging room
    s += '<rect x="72.500" y="-51.500" width="7" height="2" rx=".7" fill="#4a3f5e"/><path stroke="#4a3f5e" stroke-width=".7" d="M76-50v3"/><path fill="none" stroke="#4a3f5e" stroke-width=".6" stroke-linejoin="round" d="M64.500-39 76-46.300 87.500-39"/><circle cx="76" cy="-46.600" r="1.300" fill="none" stroke="#4a3f5e" stroke-width=".9"/><path fill="#4a3f5e" d="M63.500-39.800h2.200v1.400h-2.200zM86.300-39.800h2.200v1.400h-2.200z"/>'
    s += (
        body(62, -39, "pu")
        + "".join(
            f'<circle cx="{x}" cy="-31" r="3.900" fill="#fff8ec"/><circle cx="{x}" cy="-31" r="3.100" fill="url(#gl)"/><path fill="#fff" opacity=".45" d="M{x - 2.3}-29.500l2.600-3.900h1.300l-2.900 4.500z"/>'
            for x in (71, 82)
        )
        + '<path fill="#3c2a58" d="M72-25.700h8v1.700h-8z"/>'
    )
    # light marks: the part goes down here
    return (
        s
        + '<path fill="none" stroke="#fff" stroke-width=".8" stroke-linecap="round" stroke-dasharray=".1 2" d="M72-22.700v3.800M80-22.700v3.800"/>'
    )


DEFS = (
    grad("fa", (0, "#f0b9ac"), (1, "#fbdccb"))
    + grad("sh", (0, "#2b203600"), (1, "#2b203640"), x2=1, y2=0)
    + grad("gl", (0, "#a9e2f2"), (1, "#4a7fae"))
    + grad("te", (0, "#6fd0c2"), (1, "#3a9a96"))
    + grad("ye", (0, "#ffd873"), (1, "#eaa63c"))
    + grad("co", (0, "#ff9f85"), (1, "#d95f55"))
    + grad("bl", (0, "#86bdf0"), (1, "#4a83c6"))
    + grad("gr", (0, "#b3d67c"), (1, "#7dab52"))
    + grad("pu", (0, "#b69ae6"), (1, "#7f5fbe"))
    + grad("rf", (0, "#e8756a"), (1, "#b84652"))
    + grad("wo", (0, "#eeb260"), (1, "#c37a3c"))
    + grad("aw", (0, "#f58670"), (1, "#d95751"))
    + grad("ga", (0, "#fffaf2"), (1, "#d6c9d6"))
    + grad("mo", (0, "#ffd070"), (1, "#e39b3d"))
    + grad("cw", (0, "#66b07a"), (1, "#37745c"))
    + grad("gp", (0, "#e9dfe6"), (1, "#aa9cb4"))
    + '<g id="gt"><path fill="#8f819d" d="M8 0h8v1.500q0 .5-.5.5h-7Q8 2 8 1.500z"/><path fill="#fff" opacity=".8" d="M0 0h8v.7H0zM16 0h8v.7h-8zM0 6h24v.6H0z"/><path fill="#7d7090" d="M0 5.200h24v.7H0zM0 11.300h24v.7H0zM23.300.5h.7v5h-.7zM11.300 6h.7v5.500h-.7z"/></g>'
    + '<g id="far"><path fill="url(#fa)" d="M0 1V-7H3V-8H6V-7H9V1zM10 1V-12H13V-13H16V-12H19V1zM20 1V-5H23V-6H26V-5H29V1zM29 1V-14H32V-15H35V-14H38V1zM39 1V-9H42V-10H45V-9H48V1zM49 1V-15H52V-16H55V-15H58V1zM59 1V-6H62V-7H68V-6H71V1z"/><path fill="#fff1e2" opacity=".8" d="M2-5h2v1H2zM5-5h2v1H5zM12-10h2v1h-2zM15-10h2v1h-2zM12-5h2v1h-2zM15-5h2v1h-2zM31-12h2v1h-2zM34-12h2v1h-2zM31-7h2v1h-2zM34-7h2v1h-2zM41-7h2v1h-2zM44-7h2v1h-2zM51-13h2v1h-2zM54-13h2v1h-2zM51-8h2v1h-2zM54-8h2v1h-2zM61-4h2v1h-2zM66-4h2v1h-2z"/></g>'
    + '<g id="tree"><ellipse cx="6" cy="0" rx="5.500" ry=".8" fill="#2b2036" opacity=".25"/><path fill="#a9684a" d="M5-6h2.200v6H5z"/><circle cx="6" cy="-9" r="5" fill="url(#cw)"/><path fill="#a7d889" d="M2.400-10q.4-2.800 3-3.200.6.900-.6 1.600-1.300.7-2.400 1.600z"/></g>'
    + '<g id="part">'
    + body(0, -15, "te")
    + '<path stroke="#2c7b80" stroke-width=".9" stroke-linecap="round" d="M5.500-9.500h17M5.500-6.500h17M5.500-3.500h17"/></g>'
)


def sign():
    """right half of the sign, drawn in its 32 units; everything left of 16 is hidden behind the cells"""
    d, b = sign_sky("#9fc4f2", "#f6e3e8")
    d += (
        fade("r", "#f8806c", "#c23c48")
        + fade("v", "#b4dc74", "#6fa844")
        + fade("l", "#c9f0fa", "#6aa9d4")
        + fade("u", "#c9c4d6", "#77708e")
        + fade("y", "#ffdb74", "#e79c34")
    )
    b += sign_cloud(25.500, 5)
    b += '<path stroke="#40324f" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" fill="none" d="M16-13V2.500L23.800 6"/><rect x="14" y="1.600" width="4" height="1.800" rx=".6" fill="#40324f"/>'
    # the room on the crane, with its plug
    b += '<path fill="url(#y)" d="M19.500 13h3v2.700q0 .8-.8.800h-1.400q-.8 0-.8-.800z"/><path fill="#7a4a1c" opacity=".35" d="M19.500 13.800h3v.8h-3z"/>'
    b += '<path fill="url(#r)" d="M12 6H23.600q1.200 0 1.200 1.200V12.700q0 1.200-1.200 1.200H12z"/><path fill="#fff" opacity=".45" d="M12 6.500H23.800v.5H12z"/><path fill="#6e1f34" opacity=".3" d="M12 12.400H24.800v.3q0 1.200-1.200 1.200H12z"/>'
    b += '<path fill="#fff" d="M12 8H20.300q.6 0 .6.600v2.800q0 .6-.6.600H12z"/><path fill="url(#l)" d="M12 8.700H20.200v2.600H12z"/><path fill="#fff" opacity=".6" d="M16.700 11.300l1.500-2.600h1l-1.500 2.600z"/>'
    # the room that waits for it, with its socket
    b += '<path fill="#40324f" opacity=".3" d="M14 25.500H29.600v.8H14z"/><rect x="16.300" y="18" width="12.600" height="8" rx="1.100" fill="url(#v)"/><path fill="#fff" opacity=".45" d="M17.200 18.400h10.800v.5H17.200z"/><path fill="#2c5a34" opacity=".25" d="M16.300 24.600h12.600v.3q0 1.100-1.100 1.100H17.400q-1.100 0-1.100-1.100z"/>'
    b += '<path fill="#33502c" d="M19.300 18h3.400v1.900q0 .6-.6.600h-2.200q-.6 0-.6-.600z"/><rect x="23.200" y="20.300" width="4.200" height="3.700" rx=".5" fill="#fff"/><path fill="url(#l)" d="M23.800 20.900h3v2.500h-3z"/><path fill="#fff" opacity=".6" d="M24.200 23.400l1.300-2.500h.8L25 23.400z"/>'
    b += '<path fill="url(#u)" d="M14 26H45V45H14z"/><path fill="#fff" opacity=".6" d="M14 26H45v.5H14z"/><path stroke="#5d5676" stroke-width=".35" d="M20.500 26.500V29M28.500 26.500V29M14 29.200H45M24 29.500V34"/>'
    return d, b


LOOK = Golusoris()
