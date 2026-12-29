"""qdo: drain queues before GPU swaps. Hero = emerald token train converging through a brass hopper into one GPU."""

from functools import partial

from stage import block, grad, poly, rect
from world import Project, fade, sign_cloud, sign_sky

K = "#081028"
LINE = f' stroke="{K}" stroke-width=".9" stroke-linejoin="round"'
box = partial(block, LINE)
TOKENS = ((17, -53), (27, -51), (37, -48), (47, -45), (58, -43))


class Qdo(Project):
    """deep indigo twilight over cluster towers: glowing emerald tokens drain through a brass hopper into one GPU"""

    name, tag, org = "qdo", "drain queues before GPU swaps", "tekmora"
    says = "Kubernetes controller that drains inference queues before swapping GPU models."
    accent = "#10b981"
    ink = "#060a20"
    sky8 = "22"
    sky16 = ("#5868c8", "#6878d8", "#7888e0", "#8898e8", "#98a8f0", "#b0c0f0", "#c8d8f0")
    sky = ("#5c6cd0", "#8c9ee8", "#c8daf2")
    cloud = ("#eef4ff", "#c8d4f4")
    clouds = [(106, -52), (-114, -50), (-172, -60), (156, -47), (210, -58), (-216, -44), (264, -52)]
    high = [(-40, -104), (60, -96), (20, -128), (130, -118), (-120, -100), (-190, -120), (210, -92), (-20, -170)]
    deep4, deep8 = ("1", "0"), ("02", "0F")
    deep16 = ("#283068", "#182048", "#101830")
    deep = ("#262e66", "#0e132c")
    farw = 96
    tagw = 0.80
    namew = 0.82
    cuts = (26, 48, 70)
    seam = 70
    peak = -58
    mark = (62, -55)
    span = (0, 125)
    items = [(1, "tokenset", 2)]
    more = [(4, "spool", 1), (28, "tokenset", 2), (52, "beacon", 1)]
    more_w = 76

    def hero_old(self, era, c, v):
        """nothing behind the server deck plates: the hopper, token chute and swap dock stand on them"""

    def items_old(self, era, c, v):
        """deck items, then the token chute, brass hopper, single GPU chip and swap dock"""
        super().items_old(era, c, v)
        c.put(self.sp("hopper", era), 15, 2)

    def hero_new(self, v):
        """nothing behind the indigo deck in the newest era"""
        return ""

    def ground_new(self, v, x0, w):
        """anodized indigo-slate deck plates inlaid with a brass bus rail and emerald status pips"""
        return indigo_deck(x0, w)

    def front_new(self, v):
        """small deck gear, token train and chute, brass hopper, single GPU chip and swap dock"""
        s = self.uses(v) + token_chute_and_train() + brass_hopper()
        return s + gpu_chip_socket() + swap_model_dock()

    def sign(self):
        """the sign of the newest era"""
        return sign()

    def defs(self):
        """gradients and reusable parts of the newest era"""
        return DEFS


def ring_dot(x, y, r, fill):
    """one outlined circular indicator or wheel"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{LINE}/>'


def emerald_token(x, y):
    """one faceted glowing emerald token capsule with specular highlight"""
    s = f'<circle cx="{x + 4}" cy="{y + 3}" r="5.4" fill="url(#eg)"/>'
    s += box(x, y, 8, 6, "url(#em)", 1.3)
    s += rect(x + 1.2, y + 0.9, 5.6, 1.3, "#dcfff0")
    return s + rect(x + 1.5, y + 3.8, 5, 1.1, "#047857")


def indigo_deck(x0, w):
    """bolted dark-indigo server deck plates with a brass bus trace and emerald LED pips"""
    s = rect(x0, 0, w, 12, "url(#dk)") + rect(x0, 0, w, 0.9, "#98a8d8")
    s += rect(x0, 3.8, w, 1.3, "url(#br)") + rect(x0, 5.1, w, 0.7, K) + rect(x0, 11.1, w, 0.9, "#141a3c")
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 16) + 4
    seams = "".join(f"M{start + 16 * idx} .9v2.9M{start + 16 * idx + 8} 5.8v5.3" for idx in range(count))
    pips = "".join(
        f'<circle cx="{start + 16 * idx + 3.5}" cy="2.3" r=".55" fill="#34d399"/>'
        f'<circle cx="{start + 16 * idx + 12.5}" cy="2.3" r=".45" fill="#98a8d8"/>'
        for idx in range(count)
    )
    return s + f'<path stroke="#1c2450" stroke-width=".8" d="{seams}"/>' + pips


def token_chute_and_train():
    """trestle stanchion, queue-drain level gauge, curved guide rail and converging emerald token train"""
    s = box(20, -3, 10, 4, "url(#st)", 0.6) + box(22, -44, 6, 41, "url(#st)", 0.6)
    s += rect(23, -43, 1.1, 39, "#c8d8f0", ' opacity=".7"')
    s += box(19, -29, 12, 12, "url(#sl)", 0.8)
    for gy in (-26.4, -23.4, -20.4):
        s += rect(21, gy, 8, 1.9, "#34d399") + rect(21, gy, 2.2, 1.9, "#d1fae5")
    s += f'<path fill="url(#pl)"{LINE} d="M17-44C26-44 34-41 44-38v3C34-38 26-41 17-41z"/>'
    return s + "".join(emerald_token(tx, ty) for tx, ty in TOKENS)


def brass_hopper():
    """flared riveted brass hopper, A-frame support stanchions, emerald sight-window and drain valve"""
    s = ""
    for sx in (43, 76):
        s += box(sx, -36, 6, 33, "url(#st)", 0.6) + rect(sx + 1, -35, 1, 30, "#c8d8f0", ' opacity=".7"')
        s += box(sx - 1, -36, 8, 3, "url(#br)", 0.5)
    s += poly("M43-36h38L69-22H55z", "url(#hp)", LINE)
    s += poly("M44.2-35.4h7.5L58-22.4h-2.4z", "#fff3a8", ' opacity=".55"')
    s += poly("M50-30h24l-1.5 2.2h-21z", "url(#br)", LINE)
    rivets = "".join(f'<circle cx="{rx}" cy="-28.9" r=".55" fill="#fffbeb"/>' for rx in (53, 57, 67, 71))
    s += rivets + box(41, -40, 43, 4.8, "url(#br)", 1) + rect(42.5, -39.2, 40, 0.9, "#fff9c4")
    s += box(59, -35, 6.4, 12.6, "url(#sl)", 0.7) + box(60, -34.2, 4.4, 11, "url(#em)", 0.5)
    s += rect(60.6, -33.6, 1.4, 9.8, "#dcfff0")
    s += box(54, -22, 16.5, 4.4, "url(#br)", 0.7) + ring_dot(72, -19.8, 2.3, "url(#br)")
    return s + box(59.4, -17.8, 5.6, 3.4, "url(#em)", 0.4) + rect(60.5, -17.5, 1.6, 2.8, "#dcfff0")


def gpu_chip_socket():
    """socket bed, single brushed-metal GPU package, gold contact pins and emerald silicon die"""
    s = box(41, -4, 43, 5, "url(#sl)", 0.7) + rect(42, -3.2, 41, 0.8, "#8898c8")
    for py in (-13, -10, -7):
        s += box(45, py, 3.5, 1.6, "url(#br)", 0.3) + box(75.9, py, 3.5, 1.6, "url(#br)", 0.3)
    pins = "".join(rect(px, -3.2, 1.6, 1.6, "#fbbf24") for px in range(50, 75, 3))
    s += pins + box(48, -15, 28.4, 11.4, "url(#pl)", 0.9)
    s += box(50.2, -13.8, 24, 9, "#dce6f6", 0.5)
    s += box(55, -13, 14.4, 7.4, "url(#sl)", 0.6) + box(56, -12.2, 12.4, 5.8, "url(#em)", 0.4)
    grid = "M60.1-12.1v5.6M64.3-12.1v5.6M56.1-9.3h12.2"
    return s + f'<path stroke="#065f46" stroke-width=".75" d="{grid}"/>' + rect(56.8, -11.6, 4.4, 1.1, "#e6fff5")


def swap_model_dock():
    """bus conduit, standby model cassette dock and emerald drain-clearance beacon"""
    s = box(83, -7, 11, 3.6, "url(#st)", 0.4)
    s += '<path stroke="#34d399" stroke-width="1" stroke-dasharray="1.8 1.2" d="M84.2-5.2h8.6"/>'
    s += box(93, -12, 28, 13, "url(#st)", 0.8) + rect(94, -11.2, 26, 0.8, "#c8d8f0")
    s += box(99, -27, 9, 3.6, "url(#br)", 0.7) + box(96, -24, 15, 12, "url(#sl)", 0.8)
    s += box(99, -20.2, 9, 5, "url(#em)", 0.5) + rect(100, -19.4, 7, 1.1, "#dcfff0")
    s += box(114, -23, 4, 11, "url(#br)", 0.5) + box(113, -28.4, 6, 5.6, "url(#em)", 0.8)
    return s + '<circle cx="116" cy="-25.6" r="2.2" fill="#e6fff5" opacity=".85"/>'


def indigo_skyline():
    """deep indigo cluster skyline with tiny emerald and amber window lights, 96 wide and seamless"""
    towers = "M0 1V-4H10V-6H22V-4H32V-7H46V-5H58V-4H68V-7H84V-5H92V-4H96V1z"
    fore = "M0 1V-3H16V-4H28V-2H44V-4H62V-3H78V-5H90V-3H96V1z"
    s = f'<g id="far"><path fill="url(#fh)" d="{towers}"/><path fill="url(#fl)" d="{fore}"/>'
    lights = (
        '<path fill="#34d399" d="M14-5h1.3v1.1H14zM36-6h1.3v1.1H36zM36-4h1.3v1.1H36z'
        'M73-6h1.3v1.1H73zM78-5h1.3v1.1H78z"/>'
        '<path fill="#fde68a" d="M17-5h1.2v1H17zM40-5h1.2v1H40zM51-3.5h1.2v1H51z"/>'
    )
    return s + lights + "</g>"


def spare_tokenset():
    """two glowing emerald token gems waiting on a brass carrier tray"""
    s = '<g id="tokenset">' + box(0.5, -2.2, 11, 2.2, "url(#br)", 0.4)
    s += box(1.5, -6.2, 4.2, 4, "url(#em)", 0.7) + box(6.5, -6.2, 4.2, 4, "url(#em)", 0.7)
    return s + rect(2.2, -5.5, 2.6, 0.9, "#dcfff0") + rect(7.2, -5.5, 2.6, 0.9, "#dcfff0") + "</g>"


def queue_spool():
    """brass queue-buffer spool with emerald charge core"""
    s = '<g id="spool">' + box(1, -2.2, 7, 2.2, "url(#br)", 0.4) + box(2.2, -6.8, 4.6, 4.6, "url(#sl)", 0.4)
    return s + rect(3.3, -6, 2.4, 3.2, "#34d399") + box(1, -8.8, 7, 2, "url(#br)", 0.4) + "</g>"


def drain_beacon():
    """small Kubernetes drain-lock bollard glowing emerald"""
    s = '<g id="beacon">' + box(1, -3, 5, 3, "url(#st)", 0.4) + box(0.6, -7.8, 5.8, 4.8, "url(#em)", 0.7)
    return s + rect(1.6, -7, 3.6, 2.8, "#dcfff0") + box(1, -9.6, 5, 1.8, "url(#br)", 0.5) + "</g>"


DEFS = (
    grad("em", (0, "#bbf7d0"), (0.45, "#10b981"), (1, "#065f46"))
    + grad("br", (0, "#fff3a8"), (0.55, "#e0a838"), (1, "#946018"))
    + grad("hp", (0, "#fff0a0"), (0.45, "#e0a838"), (1, "#8c5814"), x2=1, y2=0.3)
    + grad("pl", (0, "#f4f8ff"), (0.55, "#98a8cc"), (1, "#586894"))
    + grad("st", (0, "#8898c8"), (0.55, "#505c8c"), (1, "#2c345c"))
    + grad("sl", (0, "#3c4678"), (1, "#1a2044"))
    + grad("dk", (0, "#343e72"), (1, "#1e244c"))
    + grad("fh", (0, "#3a4892"), (1, "#28326e"))
    + grad("fl", (0, "#2a3472"), (1, "#1c2252"))
    + '<radialGradient id="eg"><stop offset=".15" stop-color="#6ee7b7" stop-opacity=".65"/>'
    '<stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>'
    + indigo_skyline()
    + spare_tokenset()
    + queue_spool()
    + drain_beacon()
)


def sign():
    """right half of the sign in 32 units: emerald tokens draining through a V-hopper into one pinned GPU chip"""
    d, b = sign_sky("#5c6cd0", "#b4c6f2")
    d += (
        fade("sb", "#fff3a8", "#966018")
        + fade("se", "#bbf7d0", "#059669")
        + fade("sp", "#f4f8ff", "#6878a4")
        + fade("si", "#3c4678", "#1a2044")
    )
    b += sign_cloud(24.5, 3.6) + rect(14, 24, 31, 21, "#283068") + rect(14, 24, 31, 1.2, "#98a8d8")
    b += box(14, 2, 4, 3, "url(#se)", 0.6) + box(21, 4, 4, 3, "url(#se)", 0.6)
    b += poly("M6 8.6h20L19.4 14h-6.8z", "url(#sb)", LINE) + box(14.5, 15.6, 3, 1.8, "url(#se)", 0.2)
    b += box(5, 7, 22, 2, "url(#sb)", 0.5) + box(12, 13.8, 8, 2.2, "url(#sb)", 0.4)
    b += rect(15, 8.8, 2, 7, "#6ee7b7")
    for py in (18, 20, 22):
        b += box(22.4, py, 2.6, 1.1, "url(#sb)", 0.2)
    b += box(9, 17, 14, 7, "url(#sp)", 0.7) + box(11, 18.4, 10, 4.2, "url(#si)", 0.4)
    b += box(12.6, 19.2, 6.8, 2.6, "url(#se)", 0.3) + rect(13.4, 19.6, 5.2, 0.8, "#e6fff5")
    return d, b


LOOK = Qdo()
