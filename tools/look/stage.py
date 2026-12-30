"""Stage for round 3: one world in whole sprite pixels, cut into eras, shown through a window of any shape.

World units = sprite pixels. x = 0 is the left edge of the hero, y = 0 is the top of the ground, y grows downwards.
Old eras are put together from the character maps on one pixel canvas and written as merged squares.
The newest era is an ordinary drawing in the same units.
"""

from eras import LookError
from outline import n

BAND = 160  # cells: no hero is this wide, a sprite that is runs through the whole picture


class View:
    """Window: W x H pixels, s = pixels per sprite pixel, hx/hy = canvas cell of the world origin."""

    def __init__(self, w, h, s, hx, hy, cuts):
        """a picture of w by h with s pixels to a cell; hx and hy place the hero, cuts end the eras"""
        self.w, self.h, self.s, self.hx, self.hy, self.cuts = w, h, s, hx, hy, cuts
        self.cols, self.rows = -(-w // s), -(-h // s)
        self.left, self.right, self.top, self.bottom = -hx, w / s - hx, -hy, h / s - hy

        self.quiet = None  # world box of the name: nothing small may stand behind it
        self.clear = self.top  # no cloud above this row: a cut cloud looks broken

    def free(self, x, y, w, h):
        """no overlap of the box (foot row y, height h) with the name"""
        q = self.quiet
        return not q or x >= q[2] or x + w <= q[0] or y - h >= q[3] or y <= q[1]

    def whole(self, x, w):
        """a large part is only drawn when all of it is in the window"""
        return self.left <= x and x + w <= self.right

    def spans(self):
        """(era, first column, last column) of every era that is in the window"""
        for i, (x, era) in enumerate(self.cuts):
            a = max(0, x + self.hx if x > -9999 else 0)
            b = self.cuts[i + 1][0] + self.hx if i + 1 < len(self.cuts) else self.cols
            b = min(self.cols, b)
            if b > a:
                yield era, a, b


class Canvas:
    """the cells of one era, from column a to column b"""

    def __init__(self, v, a, b):
        """columns a to b of the view, all cells open"""
        self.v, self.a, self.b = v, a, b
        self.px = [[None] * v.cols for _ in range(v.rows)]
        self.log = []  # sprites as they were put down: sprite, x, y, cells with the colour before and after

    def rect(self, x, y, w, h, col):
        """fill a box; what lies outside the columns is cut"""
        for r in range(max(0, y + self.v.hy), min(self.v.rows, y + h + self.v.hy)):
            for c in range(max(self.a, x + self.v.hx), min(self.b, x + w + self.v.hx)):
                self.px[r][c] = col

    def put(self, sp, x, y):
        """y = row under the lowest row of the sprite; a band that ends before the edge of its columns is refused"""
        first, last = self.a - self.v.hx, self.b - self.v.hx
        if sp.w >= BAND and (x > first or x + sp.w < last):
            raise LookError(f"band of {sp.w} cells covers {x} to {x + sp.w}, the picture shows {first} to {last}")
        cells = []
        for j, row in enumerate(sp.rows):
            r = y - sp.h + j + self.v.hy
            if 0 <= r < self.v.rows:
                for i, k in enumerate(row):
                    c = x + i + self.v.hx
                    if k != "." and self.a <= c < self.b:
                        cells.append((r, c, self.px[r][c], sp.pal[k]))
                        self.px[r][c] = sp.pal[k]
        self.log.append((sp, x, y, cells))

    def tile(self, sp, y, x=0):
        """repeat a sprite over the whole width"""
        w = sp.w
        k = (-self.v.hx - x) // w
        while x + k * w < self.v.cols - self.v.hx:
            self.put(sp, x + k * w, y)
            k += 1

    def bands(self, rows, cols):
        """sky in steps with ordered dither rows between two colours; rows = world y where the next colour starts"""
        v = self.v
        for r in range(v.rows):
            y = r - v.hy
            i = sum(y >= t for t in rows)
            for c in range(self.a, self.b):
                col = cols[i]
                if i < len(rows):
                    d = rows[i] - y
                    if (
                        (d == 1 and (c + r) % 2 == 0)
                        or (d == 2 and r % 2 == 0 and c % 4 == 0)
                        or (d == 2 and r % 2 and c % 4 == 2)
                    ):
                        col = cols[i + 1]
                if i and y - rows[i - 1] == 1 and c % 4 == (0 if rows[i - 1] % 2 else 2):
                    col = cols[i - 1]
                self.px[r][c] = col


def squares(px, cols):
    """one path per colour, most frequent colour first; a square may run under cells that a later colour paints"""
    count, rows = {}, len(px)
    for row in px:
        for k in row:
            if k is not None:
                count[k] = count.get(k, 0) + 1
    rank = {k: i for i, k in enumerate(sorted(count, key=lambda k: -count[k]))}
    lv = [[-1 if k is None else rank[k] for k in row[:cols]] for row in px]
    out = {}
    for k, z in rank.items():
        done = [[False] * cols for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if lv[r][c] != z or done[r][c]:
                    continue
                e = last = c
                while e < cols and lv[r][e] >= z:
                    if lv[r][e] == z and not done[r][e]:
                        last = e
                    e += 1
                e = last + 1
                b, low = r + 1, r + 1
                while b < rows and min(lv[b][c:e]) >= z:
                    b += 1
                    if any(lv[b - 1][i] == z and not done[b - 1][i] for i in range(c, e)):
                        low = b
                for q in range(r, low):
                    for i in range(c, e):
                        done[q][i] = True
                out.setdefault(k, []).append((c, r, e - c, low - r))
    s = ""
    for k, boxes in out.items():
        d, X, Y = "", 0, 0
        for c, r, w, h in boxes:
            d += f"m{c - X} {r - Y}h{w}v{h}h-{w}z".replace(" -", "-")
            X, Y = c, r
        s += f'<path fill="{k}" d="{d}"/>'
    return s


def repeats(c):
    """A sprite object that stands in full more than once is written once and used again; sprites loaded anew for
    each place are written each time.  Undone from the top down, so a sprite is only lifted out when nothing that
    stays covers it; cells go back to what was there before."""
    seen, up = {}, []
    for sp, *_ in c.log:
        seen[id(sp)] = seen.get(id(sp), 0) + 1
    for sp, x, y, cells in reversed(c.log):
        full = len(cells) == sum(k != "." for row in sp.rows for k in row)
        if seen[id(sp)] > 1 and full and all(c.px[r][q] == new for r, q, _, new in cells):
            for r, q, before, _ in cells:
                c.px[r][q] = before
            up.append((sp, x + c.v.hx, y - sp.h + c.v.hy))
    names, body, defs = {}, "", ""
    for sp, x, y in reversed(up):
        if id(sp) not in names:
            names[id(sp)] = f"o{len(names)}"
            defs += f'<g id="{names[id(sp)]}">{squares([[None if k == "." else sp.pal[k] for k in row] for row in sp.rows], sp.w)}</g>'
        body += f'<use href="#{names[id(sp)]}" x="{x}" y="{y}"/>'
    return body, defs


def world(p, v):
    """all eras of project p seen through window v: SVG body and defs"""
    px = [[None] * v.cols for _ in range(v.rows)]
    body, defs, rep, rd = "", "", "", ""
    for era, a, b in v.spans():
        if era < 3:
            c = Canvas(v, a, b)
            p.old(era, c, v)
            if era == 0:
                rep, rd = repeats(c)
            for r in range(v.rows):
                px[r][a:b] = c.px[r][a:b]
        else:
            g, defs = p.new(v)
            defs += f'<clipPath id="wc"><path d="M{a - v.hx} {-v.hy}H{b - v.hx + 1}V{v.rows - v.hy}H{a - v.hx}z"/></clipPath>'
            body += (
                f'<g transform="translate({v.hx * v.s} {v.hy * v.s})scale({v.s})"><g clip-path="url(#wc)">{g}</g></g>'
            )
    old = squares(px, v.cols)
    if old:
        body += f'<g transform="scale({v.s})" shape-rendering="crispEdges">{old}{rep}</g>'
    return body, defs + rd


# ---- small drawing helpers for the newest era ----
def pts(points, close=True):
    """path through a list of points"""
    d = ""
    for i, (a, b) in enumerate(points):
        d += ("M" if i == 0 else "L") + f"{n(a)} {n(b)}".replace(" -", "-")
    return d + ("z" if close else "")


def poly(shape, fill, extra=""):
    """a filled shape, from points or from a finished path"""
    return f'<path fill="{fill}" d="{pts(shape) if isinstance(shape, list) else shape}"{extra}/>'


def grad(i, *stops, x1=0, y1=0, x2=0, y2=1, units=False):
    """a gradient with its stops"""
    st = "".join(
        '<stop offset="%s" stop-color="%s"%s/>'
        % (o, c[:7], f' stop-opacity="{int(c[7:9], 16) / 255:.2f}"' if len(c) > 7 else "")
        for o, c in stops
    )
    u = ' gradientUnits="userSpaceOnUse"' if units else ""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{st}</linearGradient>'


def rect(x, y, w, h, fill, extra=""):
    """a filled box as a path, shorter than a rect element"""
    return f'<path fill="{fill}" d="M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z"{extra}/>'


def block(line, x, y, w, h, fill, rx=0.6):
    """a box with round corners and the outline given as attributes"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{line}/>'


def pebbles(x0, w, spots, rx, fill):
    """small flat stones on a path: the same spots again every 24 cells, over the whole width"""
    start = int(x0 // 24) * 24 - 24
    count = int((x0 + w - start) // 24) + 2
    return "".join(
        f'<ellipse cx="{start + 24 * idx + dx}" cy="{y}" rx="{rx}" ry=".55" fill="{fill}"/>'
        for idx in range(count)
        for dx, y in spots
    )
