"""One arrangement for each shape: the same world, seen through another window, with the name in its own box."""

import math
from dataclasses import dataclass

from eras import LookError
from outline import Font
from stage import View, world
from world import FAR_START

FONT = Font("NationalPark-Bold.ttf")
START = -(10**5)


@dataclass(frozen=True)
class Shape:
    """one arrangement: size, scale, where the hero stands and where the name goes"""

    w: int
    h: int
    side: int  # pixels for one sprite pixel
    col: int  # column of the hero
    row: int  # row of the ground
    name: tuple  # box of the name: x, base line, width, largest size
    tag: int  # largest size of the tagline, 0 = none
    clear: int = 0  # rows at the top without a cloud
    rim: bool = False  # own corners: steps on the old side, round on the new side


SHAPES = {
    "readme": Shape(830, 296, 4, 80, 62, (32, 122, 368, 112), 26, rim=True),
    "readme-phone": Shape(360, 192, 2, 56, 86, (12, 48, 166, 50), 0, rim=True),
    "github-social": Shape(1280, 640, 6, 86, 80, (56, 300, 440, 170), 34),
    "link-preview": Shape(1200, 630, 6, 74, 78, (48, 296, 384, 150), 30),
    "linkedin-post": Shape(1200, 627, 6, 74, 78, (48, 296, 384, 150), 30),
    "discord-banner": Shape(960, 540, 4, 118, 110, (36, 312, 420, 146), 30, clear=24),
    "discord-invite": Shape(1920, 1080, 6, 198, 146, (72, 700, 560, 190), 40),
    "slide": Shape(1920, 1080, 10, 66, 84, (76, 520, 570, 220), 44),
    "cover": Shape(1500, 500, 5, 174, 76, (440, 226, 420, 140), 30),
    "linkedin-cover": Shape(1512, 256, 3, 252, 69, (400, 104, 340, 96), 24),
    "reddit-banner": Shape(1080, 128, 2, 300, 58, (352, 58, 230, 50), 16),
    "youtube-banner": Shape(2560, 1440, 6, 214, 148, (532, 690, 740, 200), 48),
    "post-square": Shape(1080, 1080, 8, 6, 111, (108, 240, 864, 230), 48),
    "post-tall": Shape(1080, 1350, 8, 6, 128, (64, 340, 900, 240), 50),
    "story": Shape(1080, 1920, 8, 6, 152, (64, 480, 900, 240), 50),
    "site-hero": Shape(1440, 560, 6, 112, 76, (72, 280, 540, 180), 38),
}


@dataclass(frozen=True)
class Picture:
    """a finished drawing and the box its name covers"""

    svg: str
    text: tuple  # box of name and tagline in pixels: x, y, width, height


LEAD = 0.9  # from one base line to the next, in letter sizes
LIFT = (
    0.62  # share of the second line that goes above the base line of a short name, so the tagline stays off the scene
)


def title(p, shape):
    """Outline of the name, its right end, its size, its first and its last base line; two lines share one size."""
    x, y, width, largest = shape.name
    lines = p.lines or (p.name,)
    if len(lines) > 2:
        raise LookError(f"{p.name}: a name takes one or two lines, not {len(lines)}")
    cap = largest if len(lines) == 1 else largest * 0.66
    size = min(FONT.fit(line, width * p.namew, cap) for line in lines)
    first = y - LIFT * LEAD * size * (len(lines) - 1)
    path, right = "", x
    for i, line in enumerate(lines):
        more, end = FONT.text(line, x, first + i * LEAD * size, size)
        path, right = path + more, max(right, end)
    return path, right, size, first, first + (len(lines) - 1) * LEAD * size


def words(p, shape):
    """Outlines of name and tagline and the box they fill."""
    x, _, width, _ = shape.name
    path, right, size, first, y = title(p, shape)
    last = p.lines[-1] if p.lines else p.name
    low = y + FONT.depth(last, size)
    if shape.tag and p.tag:
        tag = FONT.fit(p.tag, width * p.namew * p.tagw, shape.tag, 0.2)
        base = y + size * (0.24 if set(last) & set("gyjpq") else 0.06) + tag * 1.25
        more, tag_right = FONT.text(p.tag, x + size * 0.02, base, tag, 0.2)
        path, right, low = path + more, max(right, tag_right), base + FONT.depth(p.tag, tag)
    top = first - size * 0.75
    return path, (x, top, right - x, low - top)


STEPS = (4, 2, 1, 1)  # cells that the rim cuts from each row at the left corners, outermost row first


def corners(shape):
    """boxes in pixels that the rim cuts from the old side; none without a rim"""
    s, h = shape.side, shape.h
    rows = [(n * s, i * s) for i, n in enumerate(STEPS)] if shape.rim else []
    return [box for w, y in rows for box in ((0, y, w, y + s), (0, h - y - s, w, h - y))]


def rim(w, h, u):
    """clip with corners cut in steps on the old side and round on the new one"""
    r = 4 * u
    return (
        f'<clipPath id="rim"><path d="M{r} 0H{w - r}a{r} {r} 0 0 1 {r} {r}V{h - r}a{r} {r} 0 0 1-{r} {r}H{r}'
        f'v-{u}h-{2 * u}v-{u}h-{u}v-{2 * u}h-{u}V{r}h{u}v-{2 * u}h{u}v-{u}h{2 * u}z"/></clipPath>'
    )


def view(p, name):
    """The window of project p in the named shape."""
    if name not in SHAPES:
        raise LookError(f"unknown shape {name}")
    shape = SHAPES[name]
    cuts = [(START, 0)] + [(x, i + 1) for i, x in enumerate(p.cuts)]
    col = min(shape.col + p.dx, shape.w // shape.side - (p.whole or p.span[1] + 2))
    v = View(shape.w, shape.h, shape.side, col, max(shape.row, -p.peak), cuts)
    v.clear += shape.clear
    return v


def far_behind_text(p, name):
    """Cells by which the far background of the old eras rises above the foot of the text, in the columns behind the
    text. 0 or less: it stays below. The newest era is not measured: its background is a smooth drawing."""
    v, s = view(p, name), SHAPES[name].side
    x, y, w, h = words(p, SHAPES[name])[1]
    tops = []
    for era, first, last in v.spans():
        if era > 2:
            continue
        far = p.sp("far", era)
        for col in range(max(first, int(x // s)), min(last, math.ceil((x + w) / s))):
            cells = [row[(col - v.hx - FAR_START) % far.w] != "." for row in far.rows]
            tops.append(far.h - cells.index(True) if True in cells else 0)
    return max(tops, default=0) - (v.hy - (y + h) / s)


def draw(p, name, text=True):
    """The picture of project p in the named shape; text=False leaves name and tagline out."""
    v, shape = view(p, name), SHAPES[name]
    s, w, h = shape.side, shape.w, shape.h
    path, box = words(p, shape)
    x, y, bw, bh = box
    v.quiet = (x / s - v.hx - 2, y / s - v.hy - 1, (x + bw) / s - v.hx + 2, (y + bh) / s - v.hy)
    body, defs = world(p, v)
    if text:
        body += f'<path fill="{p.ink}" d="{path}"/>'
    if shape.rim:
        body, defs = f'<g clip-path="url(#rim)">{body}</g>', defs + rim(w, h, s)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-labelledby="t"><title id="t">{p.name}: {p.tag or p.says}</title><defs>{defs}</defs>{body}</svg>\n'
    )
    return Picture(svg, box)
