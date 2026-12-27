"""nucleus: Linux kernel builds. Hero = copper and gold kernel core orb held in a precision assembly cradle."""

import math
from functools import partial

from stage import block, grad, poly, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#181428"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)


class Nucleus(Project):
    """warm high-altitude atelier light: a copper and gold kernel core orb rests in a micrometer assembly cradle"""

    name, tag, org = "nucleus", "Linux kernel builds", "tekmora"
    says = "Build Linux kernels from pinned sources and check their configuration."
    accent = "#d97706"
    ink = "#181428"
    sky8 = "32"
    sky16 = ("#90a8e0", "#a0b0e0", "#b0b8e8", "#c8c8e8", "#e0d0e0", "#f0d8c8", "#f8e0b0")
    sky = ("#92aae2", "#c8cbe6", "#fce0b4")
    cloud = ("#fffaf2", "#e4d8ec")
    clouds = [(106, -52), (-114, -50), (-172, -60), (156, -47), (210, -58), (-216, -44), (264, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("07", "0F")
    deep16 = ("#583830", "#402828", "#281820")
    deep = ("#5a3a32", "#22161e")
    farw = 96
    tagw = 0.84
    namew = 0.84
    cuts = (26, 49, 70)
    seam = 70
    peak = -58
    mark = (54, -56)
    span = (0, 125)
    items = [(1, "gears", 2)]
    more = [(5, "coil", 1), (29, "gears", 2), (53, "phial", 1)]
    more_w = 78

    def hero_old(self, era, c, v):
        """nothing behind the workbench parquet: the cradle and module tray stand on it"""

    def items_old(self, era, c, v):
        """atelier items, then the precision assembly cradle, kernel orb and module bench"""
        super().items_old(era, c, v)
        c.put(self.sp("cradle", era), 17, 2)

    def hero_new(self, v):
        """nothing behind the atelier bench in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """walnut atelier bench inlaid with a copper bus rail and vernier ticks"""
        return atelier_bench(x0, w)

    def front_new(self, v):
        """small tools, cradle base and yoke, copper-gold kernel orb, micrometers and module stand"""
        s = self.uses(v) + cradle_base() + cradle_yoke()
        return s + core_orb() + micrometer_jaws() + module_stand()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def dot(x, y, r, fill):
    """one outlined disc"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def atelier_bench(x0, w):
    """fitted walnut parquet courses with an inlaid copper trace and vernier scale"""
    s = rect(x0, 0, w, 12, "url(#wn)") + rect(x0, 0, w, 0.9, "#f0c28c")
    s += rect(x0, 4.2, w, 1.3, "url(#cp)") + rect(x0, 5.5, w, 0.6, K) + rect(x0, 11.1, w, 0.9, "#48281a")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 12) + 5
    ticks = "".join(
        f"M{start + 12 * idx + 3 * t} 1.2v{1.8 if t == 0 else 1.1}" for idx in range(count) for t in range(4)
    )
    joints = "".join(f"M{start + 12 * idx + 6} 6.1v5" for idx in range(count))
    return s + f'<path stroke="#5c3420" stroke-width=".75" d="{ticks}{joints}"/>'


def cradle_base():
    """metrology slate bed, brass leveling feet, bubble level and trunnion pedestals"""
    s = box(20, -2.5, 9, 3.5, "url(#br)", 0.6) + box(79, -2.5, 9, 3.5, "url(#br)", 0.6)
    s += box(19, -8, 70, 6.2, "url(#sl)", 0.8) + rect(20, -7.2, 68, 0.8, "#c8d0e0")
    s += box(47, -6.2, 14, 2.8, "#d4f5b8", 1.2) + '<ellipse cx="54" cy="-4.8" rx="2" ry=".8" fill="#ffffff"/>'
    for px in (24, 75):
        s += box(px, -32, 9, 24.5, "url(#st)", 0.7) + rect(px + 1, -31, 1.1, 22, "#dce4f0", ' opacity=".75"')
        s += box(px - 0.8, -11, 10.6, 3.2, "url(#br)", 0.5) + box(px + 1, -34, 7, 3, "url(#br)", 0.6)
    return s


def cradle_yoke():
    """lower graduated steel cradle arc and upper arched alignment bridge"""
    s = f'<path fill="url(#st)"{LINE} d="M31-30a23 23 0 0 0 46 0h-4.8a18.2 18.2 0 0 1-36.4 0z"/>'
    s += f'<path fill="url(#sl)"{LINE} d="M29-31a25 23.5 0 0 1 50 0h-3.6a21.4 20 0 0 0-42.8 0z"/>'
    ticks = ""
    for deg in range(25, 160, 15):
        rad = math.radians(deg)
        x1, y1 = 54 + 19 * math.cos(rad), -30 + 19 * math.sin(rad)
        x2, y2 = 54 + 21.8 * math.cos(rad), -30 + 21.8 * math.sin(rad)
        ticks += f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"
    return s + f'<path stroke="#fde68a" stroke-width=".8" d="{ticks}"/>'


def core_orb():
    """segmented copper outer shell parted around a glowing 24-karat gold kernel core and gimbal rings"""
    s = '<circle cx="54" cy="-30" r="17.8" fill="url(#gw)"/>'
    s += dot(54, -30, 14.2, "url(#cp)")
    s += (
        '<path fill="none" stroke="#fed7aa" stroke-width="1.2" stroke-linecap="round" '
        'opacity=".8" d="M43.5-36.5A12.2 12.2 0 0 1 52-42"/>'
    )
    s += f'<rect x="52.2" y="-44.2" width="3.6" height="28.4" rx=".6" fill="#2c1c28"{LINE}/>'
    s += f'<rect x="39.8" y="-31.8" width="28.4" height="3.6" rx=".6" fill="#2c1c28"{LINE}/>'
    for angle in (-24, 24):
        s += (
            f'<ellipse cx="54" cy="-30" rx="15.4" ry="5" transform="rotate({angle} 54 -30)" '
            f'fill="none" stroke="{K}" stroke-width="2.1"/>'
            f'<ellipse cx="54" cy="-30" rx="15.4" ry="5" transform="rotate({angle} 54 -30)" '
            'fill="none" stroke="#fbbf24" stroke-width="1"/>'
        )
    s += dot(54, -30, 8.4, "#2c1c28") + dot(54, -30, 7.1, "url(#au)")
    s += '<circle cx="54" cy="-30" r="4.3" fill="none" stroke="#92400e" stroke-width=".8"/>'
    for px, py in ((54, -37.6), (54, -22.4), (46.4, -30), (61.6, -30)):
        s += dot(px, py, 1.05, "url(#au)")
    return s + '<circle cx="51.6" cy="-32.4" r="1.7" fill="#fffef2" opacity=".9"/>'


def micrometer_jaws():
    """left, right and top knurled brass micrometer spindles locking the kernel orb at center"""
    s = box(17.5, -31.8, 7.5, 3.6, "url(#br)", 0.7) + box(32.5, -31.3, 6.2, 2.6, "url(#st)", 0.4)
    s += box(83, -31.8, 7.5, 3.6, "url(#br)", 0.7) + box(69.3, -31.3, 6.2, 2.6, "url(#st)", 0.4)
    s += poly("M38.7-31.6l1.8 1.6-1.8 1.6z", "#f43f5e", LINE)
    s += poly("M69.3-31.6l-1.8 1.6 1.8 1.6z", "#f43f5e", LINE)
    s += box(50.5, -57, 7, 4.5, "url(#br)", 0.9) + box(49, -53, 10, 3.4, "url(#st)", 0.6)
    s += box(52.2, -49.6, 3.6, 4.2, "url(#br)", 0.4) + poly("M52.4-45.4h3.2L54-43.6z", "#f43f5e", LINE)
    knurl = "M19.5-31.5v3M21.5-31.5v3M23.5-31.5v3M84.5-31.5v3M86.5-31.5v3M88.5-31.5v3M52-56.5h4M52-54.5h4"
    return s + f'<path stroke="#8c5818" stroke-width=".7" d="{knurl}"/>'


def module_stand():
    """walnut parts stand with spare copper shell segments and a brass dial comparator"""
    s = box(95, -9, 3, 10, "url(#wd)", 0.3) + box(118, -9, 3, 10, "url(#wd)", 0.3)
    s += box(93, -11.5, 30, 3, "url(#wd)", 0.6) + rect(94, -10.8, 28, 0.7, "#f6c894")
    s += box(95, -14.2, 14, 2.8, "#4c2838", 0.5)
    s += f'<path fill="url(#cp)"{LINE} d="M96.5-14.2a4.5 4.5 0 0 1 9 0z"/>'
    s += dot(106.8, -15.4, 1.8, "url(#au)")
    s += box(115, -31, 2.2, 19.5, "url(#br)", 0.4) + box(112, -13.5, 8, 2.2, "url(#st)", 0.4)
    s += dot(116, -32.5, 4.2, "url(#br)") + dot(116, -32.5, 2.9, "#fffbeb")
    s += '<path stroke="#d97706" stroke-width=".9" stroke-linecap="round" d="M116-32.5l1.6-1.8"/>'
    return s + f'<path stroke="{K}" stroke-width="1.2" stroke-linecap="round" d="M111.8-32.5l-3.6 1.5"/>'


def colonnade_far():
    """low warm stone aqueduct arches across lavender hills, 96 wide and seamless"""
    s = '<g id="far"><path fill="url(#fh)" d="M0 1V-6Q24-9 48-6T96-6V1z"/>'
    arches = (
        "M0 0V-5H96V0H92V-2.5a3.5 2.5 0 0 0-7 0V0H76V-2.5a3.5 2.5 0 0 0-7 0V0"
        "H60V-2.5a3.5 2.5 0 0 0-7 0V0H44V-2.5a3.5 2.5 0 0 0-7 0V0"
        "H28V-2.5a3.5 2.5 0 0 0-7 0V0H12V-2.5a3.5 2.5 0 0 0-7 0V0z"
    )
    return s + f'<path fill="#c4bcd8" opacity=".78" d="{arches}"/></g>'


def brass_gears():
    """pair of meshed precision brass gears resting on the bench"""
    s = '<g id="gears">' + dot(4.5, -3.5, 3.2, "url(#br)") + dot(4.5, -3.5, 1.1, K)
    return s + dot(9.5, -2.6, 2.4, "url(#cp)") + dot(9.5, -2.6, 0.8, K) + "</g>"


def copper_coil():
    """wound copper wire spool between two brass flanges"""
    s = '<g id="coil">' + box(1, -2, 8, 2, "url(#br)", 0.4) + box(2, -7.5, 6, 5.5, "url(#cp)", 0.4)
    s += '<path stroke="#7c2d12" stroke-width=".7" d="M2.4-6h5.2M2.4-4.2h5.2"/>'
    return s + box(1, -9.2, 8, 1.8, "url(#br)", 0.4) + "</g>"


def oil_phial():
    """glass metrology oil phial corked with gold"""
    s = '<g id="phial">' + box(1.5, -6.5, 5, 6.5, "#e0f2fe", 1.2) + rect(2.1, -3.8, 3.8, 3.1, "#fbbf24")
    return s + box(2.6, -8.5, 2.8, 2.1, "url(#cp)", 0.4) + "</g>"


DEFS = (
    grad("cp", (0, "#fba468"), (0.5, "#c85628"), (1, "#7c2d14"))
    + grad("au", (0, "#fffbeb"), (0.45, "#f8c63c"), (1, "#b46c10"))
    + grad("br", (0, "#fff2a6"), (0.55, "#e0a838"), (1, "#946018"))
    + grad("st", (0, "#c8d0e0"), (0.55, "#8892a8"), (1, "#525a70"))
    + grad("sl", (0, "#707890"), (1, "#383e52"))
    + grad("wd", (0, "#d89258"), (1, "#844c26"))
    + grad("wn", (0, "#a86c42"), (1, "#6c3e22"))
    + grad("fh", (0, "#b8b4d8"), (1, "#dcd0e2"))
    + '<radialGradient id="gw"><stop offset=".2" stop-color="#fde68a" stop-opacity=".75"/>'
    '<stop offset="1" stop-color="#f59e0b" stop-opacity="0"/></radialGradient>'
    + colonnade_far()
    + brass_gears()
    + copper_coil()
    + oil_phial()
)


def sign():
    """right half of the sign in 32 units: copper and gold kernel orb in its precision cradle"""
    d, b = sign_sky("#94ace2", "#fae0b6")
    d += (
        fade("sc", "#fba468", "#802e14")
        + fade("sa", "#fffbeb", "#bd7412")
        + fade("ss", "#c8d0e0", "#525a70")
        + fade("sb", "#fff2a6", "#986218")
    )
    b += sign_cloud(23.5, 4.5) + rect(14, 24, 31, 21, "#744426") + rect(14, 24, 31, 1.2, "#e09c60")
    b += f'<path fill="url(#ss)"{LINE} d="M5 14a11 11 0 0 0 22 0h-3a8 8 0 0 1-16 0z"/>'
    b += box(23.5, 13, 4.2, 10, "url(#ss)", 0.5) + box(5, 22, 22, 2.5, "url(#sb)", 0.5)
    b += dot(16, 13.5, 6.8, "url(#sc)")
    b += f'<rect x="14.9" y="6.8" width="2.2" height="13.4" fill="#2c1c28"{LINE}/>'
    b += f'<rect x="9.3" y="12.4" width="13.4" height="2.2" fill="#2c1c28"{LINE}/>'
    b += (
        '<ellipse cx="16" cy="13.5" rx="7.4" ry="2.6" transform="rotate(-22 16 13.5)" '
        'fill="none" stroke="#fbbf24" stroke-width="1"/>'
    )
    b += dot(16, 13.5, 3.8, "url(#sa)") + '<circle cx="15" cy="12.5" r=".9" fill="#ffffff"/>'
    b += box(13.8, 2.5, 4.4, 3.2, "url(#sb)", 0.6) + box(25, 12, 3.8, 3, "url(#sb)", 0.6)
    return d, b


LOOK = Nucleus()
