"""The sign of a project: set by hand for 16 and 32 pixels; larger sizes repeat the 32 pixel map on the left and
show the full drawing on the right.

Map file sprites/<project>/mark16.map and mark32.map: first line 'mark', then letter=shade/colour/ink. Shade is one of
the 4 shades for the left half, colour a 16 bit colour for the right half, ink 1 when the cell belongs to the sign in
one colour.
"""

import math

from eras import DMG, SPRITES, LookError, snes
from places import inside
from stage import squares

INK, PAPER = "#0d1117", "#f0f6fc"  # signs in one colour, on light and on dark pages
THEMES = (("light", INK), ("dark", PAPER))
SMALL, LARGE = (16, 32), (64, 128, 512)
# square files without rounded corners, for places that cut the picture on their own: name, side
PLAIN = {
    "github-500": 500,
    "linkedin-mastodon-x-400": 400,
    "youtube-800": 800,
    "youtube-watermark-150": 150,
    "docker-hub-1000": 1000,
    "reddit-300": 300,
    "discord-1024": 1024,
    "favicon-96": 96,
}
GROUND = 23  # from this row down a 32 pixel map holds the ground, which runs to the edge and may be cut
MASKABLE = ("app-icon-512", 512, 9)  # name, side, pixels per cell: the sign fits the circle that always stays visible


def read(name, size):
    """cells and colours of a hand set sign, 16 or 32 cells wide"""
    head, *rows = (SPRITES / name / f"mark{size}.map").read_text("utf-8").splitlines()
    pal = {}
    for t in head.split()[1:]:
        k, v = t.split("=", 1)
        shade, colour, ink = v.split("/")
        pal[k] = (DMG[shade], snes(colour), int(ink))
    if len(rows) != size or {len(r) for r in rows} != {size}:
        raise LookError(f"{name}: mark{size}.map is not {size} by {size}")
    return rows, pal


def two(name, size):
    """left half 4 shades, right half colour"""
    rows, pal = read(name, size)
    return [[pal[k][0 if x < size // 2 else 1] for x, k in enumerate(r)] for r in rows]


def one(name, size, ink):
    """the sign in one flat colour, for places that allow no second one"""
    rows, pal = read(name, size)
    return [[ink if pal[k][2] else None for k in r] for r in rows]


def cells(px, size, k):
    """a square map as sharp squares, k units to a cell"""
    return f'<g transform="scale({k})" shape-rendering="crispEdges">{squares(px, size)}</g>'


def big(p, px, k=0):
    """Square of px pixels: k whole pixels for each cell, the rest is margin on all sides."""
    k = k or px // 32
    pad = (px - 32 * k) / 2
    m = int(-(-pad // k))
    grid = two(p.name, 32)
    size = 32 + 2 * m
    near = [min(31, max(0, i - m)) for i in range(size)]
    left = [[grid[y][x] if i < 16 + m else None for i, x in enumerate(near)] for y in near]
    defs, body = p.sign()
    o = pad - m * k
    return (
        f'<defs>{defs}<clipPath id="z"><path d="M16-13H45V45H16z"/></clipPath></defs>'
        f'<g transform="translate({pad:g} {pad:g})scale({k})"><g clip-path="url(#z)">{body}</g></g>'
        f'<g transform="translate({o:g} {o:g})scale({k})" shape-rendering="crispEdges">{squares(left, size)}</g>'
    )


def scale(file, px):
    """pixels per cell in a file of the sign"""
    return MASKABLE[2] if file == f"mark/{MASKABLE[0]}" else px // 32


def cut(rows, pal, radius):
    """Cells of the sign with more than half outside a circle, radius in cells. The ground rows are not looked at."""
    cells = ((x, y) for y in range(GROUND) for x in range(32) if pal[rows[y][x]][2])
    return [(x, y) for x, y in cells if math.hypot(x - 15.5, y - 15.5) > radius]


def check_sign(name, place):
    """The sign lies in a safe box of the place; without a box it keeps inside the round crop. Read from the map, which
    the drawing on the right follows by eye."""
    px = place.size[0]
    k = scale(place.file, px)
    pad = (px - 32 * k) / 2
    if place.safe:
        if not any(inside((pad, pad, 32 * k, 32 * k), s) for s in place.safe):
            raise LookError(f"{name}, {place.id}: the sign with margin {pad:g} leaves the safe area {place.safe}")
        return
    lost = cut(*read(name, 32), px / 2 / k)
    if lost:
        raise LookError(f"{name}, {place.id}: the circle cuts the sign at {lost[:4]}")


def rounded(px):
    """corners in the old and in the new way: steps on the left, a curve on the right"""
    u = px // 32
    r, a = 5 * u, 4 * u
    return (
        f'<path d="M{a} 0H{px - r}a{r} {r} 0 0 1 {r} {r}V{px - r}a{r} {r} 0 0 1-{r} {r}H{a}'
        f'v-{u}h-{2 * u}v-{u}h-{u}v-{2 * u}h-{u}V{a}h{u}v-{2 * u}h{u}v-{u}h{2 * u}z"/>'
    )


def circle(px):
    """the clip of a round crop"""
    return f'<circle cx="{px // 2}" cy="{px // 2}" r="{px // 2}"/>'


def svg(title, px, body, crop=""):
    """a square file with a title; crop is the clip shape, empty for the full square"""
    if crop:
        body = f'<clipPath id="rd">{crop}</clipPath><g clip-path="url(#rd)">{body}</g>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 {px} {px}" role="img" '
        f'aria-labelledby="t"><title id="t">{title}</title>{body}</svg>\n'
    )


def files(p):
    """Every file of the sign as name and SVG."""
    out = {}
    for px in SMALL + LARGE:
        size = min(px, 32)
        body = cells(two(p.name, px), px, 1) if px in SMALL else big(p, px)
        out[f"{px}"] = svg(p.name, px, body, "" if px in SMALL else rounded(px))
        out[f"{px}-round"] = svg(p.name, px, body, circle(px))
        for theme, ink in THEMES:
            out[f"{px}-one-colour-on-{theme}"] = svg(p.name, px, cells(one(p.name, size, ink), size, px // size))
    for name, px in PLAIN.items():
        out[name] = svg(p.name, px, big(p, px))
    name, px, k = MASKABLE
    out[name] = svg(p.name, px, big(p, px, k))
    return out
