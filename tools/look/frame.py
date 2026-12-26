# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0"]
# ///
"""Fill every place of places.toml from one project file.

frame.py build PROJECT.toml OUT   write one PNG per place and theme, plus sheet.png with the guides drawn in
frame.py table                    write docs/brand/places.md from places.toml
"""

import math
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PLACES = HERE / "places.toml"
TABLE = HERE.parents[1] / "docs" / "brand" / "places.md"
ARRANGEMENTS = ("icon", "beside", "stack", "backdrop")
VISIBLE_RADIUS = {"circle": 0.5, "maskable": 0.4}
SMALLEST_TEXT = 12
LARGEST_TEXT = 220


class FrameError(ValueError):
    """The table, the project file or a finished picture breaks a rule of the frame."""


@dataclass(frozen=True)
class Place:
    id: str
    service: str
    place: str
    size: list
    arrange: str
    crop: str
    safe: list
    covered: list
    limit: int
    themes: list
    source: str
    read: str
    checked: str
    says: str
    own: str


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def check_box(p, box):
    """Refuse a safe box that leaves the picture or the crop, or touches a covered box."""
    w, h = p.size
    x, y, bw, bh = box
    if x < 0 or y < 0 or bw <= 0 or bh <= 0 or x + bw > w or y + bh > h:
        raise FrameError(f"{p.id}: safe box {box} leaves the picture")
    if any(overlap(box, c) for c in p.covered):
        raise FrameError(f"{p.id}: safe box {box} touches a covered box")
    if p.crop in VISIBLE_RADIUS:
        corners = [(cx - w / 2, cy - h / 2) for cx in (x, x + bw) for cy in (y, y + bh)]
        if max(math.hypot(*c) for c in corners) > min(w, h) * VISIBLE_RADIUS[p.crop]:
            raise FrameError(f"{p.id}: safe box {box} leaves the {p.crop} crop")


def check_place(p):
    if p.arrange not in ARRANGEMENTS or p.crop not in ("none", *VISIBLE_RADIUS) or p.read not in ("page", "index"):
        raise FrameError(f"{p.id}: unknown arrange, crop or read value")
    if not p.source.startswith("https://") or not p.says or not p.safe or not p.themes:
        raise FrameError(f"{p.id}: source, says, safe and themes are required")
    for box in p.safe:
        check_box(p, box)


def load_places(path=PLACES):
    try:
        places = [Place(**row) for row in tomllib.loads(path.read_text("utf-8"))["place"]]
    except (TypeError, KeyError) as exc:
        raise FrameError(f"{path}: missing or unknown field: {exc}") from exc
    if len({p.id for p in places}) != len(places):
        raise FrameError(f"{path}: an id is used twice")
    for p in places:
        check_place(p)
    return places


class GridArt:
    """Art set by hand on one pixel grid. Any object with the same `fit` method can take its place."""

    def __init__(self, spec):
        self.palette = {k: ImageColor.getcolor(v, "RGBA") for k, v in spec["palette"].items()}
        self.grids = {part: self.parse(part, spec[part]) for part in ("mark", "scene")}

    def parse(self, part, text):
        rows = text.split()
        if not rows or len({len(r) for r in rows}) != 1:
            raise FrameError(f"art.{part}: rows need the same length")
        unknown = set("".join(rows)) - set(self.palette) - {"."}
        if unknown:
            raise FrameError(f"art.{part}: no palette entry for {sorted(unknown)}")
        image = Image.new("RGBA", (len(rows[0]), len(rows)))
        image.putdata([self.palette.get(ch, (0, 0, 0, 0)) for row in rows for ch in row])
        return image

    def fit(self, part, width, height):
        """Largest whole-number enlargement of a part that fits; never blurred, never a fraction."""
        grid = self.grids[part]
        scale = min(width // grid.width, height // grid.height)
        if scale < 1:
            raise FrameError(f"art.{part}: {grid.width}x{grid.height} does not fit into {width}x{height}")
        return grid.resize((grid.width * scale, grid.height * scale), Image.Resampling.NEAREST)


@dataclass(frozen=True)
class Project:
    name: str
    tagline: str
    colours: dict
    art: object


def load_project(path):
    data = tomllib.loads(Path(path).read_text("utf-8"))
    try:
        return Project(data["name"], data["tagline"], data["colours"], GridArt(data["art"]))
    except KeyError as exc:
        raise FrameError(f"{path}: missing {exc}") from exc


def put_art(canvas, art, part, box):
    x, y, w, h = box
    image = art.fit(part, w, h)
    canvas.paste(image, (x + (w - image.width) // 2, y + (h - image.height) // 2), image)


def fit_font(text, width, height):
    """Largest font size at which the ink of the text fits, with the ink box."""
    for size in range(min(LARGEST_TEXT, height * 2), SMALLEST_TEXT - 1, -1):
        font = ImageFont.load_default(size)
        left, top, right, bottom = font.getbbox(text)
        if right - left <= width and bottom - top <= height:
            return font, (left, top, right, bottom)
    raise FrameError(f"text {text!r} does not fit into {width}x{height} at {SMALLEST_TEXT} pixels or more")


def put_text(canvas, project, ink, box):
    """Name first, tagline below; a box too low for a readable tagline carries the name alone."""
    x, y, w, h = box
    draw = ImageDraw.Draw(canvas)
    font, (left, top, _, bottom) = fit_font(project.name, w, h * 6 // 10)
    lines = [(project.name, font, left, top, bottom - top)]
    room = min(h * 3 // 10, (bottom - top) * 6 // 10)
    if room >= SMALLEST_TEXT:
        font, (left, top, _, bottom) = fit_font(project.tagline, w, room)
        lines.append((project.tagline, font, left, top, bottom - top))
    gap = min(h // 10, lines[0][4] // 2)
    at = y + (h - sum(line[4] for line in lines) - gap * (len(lines) - 1)) // 2
    for text, line_font, ink_left, ink_top, height in lines:
        draw.text((x - ink_left, at - ink_top), text, font=line_font, fill=ink)
        at += height + gap


def compose(place, project, theme):
    if theme not in project.colours:
        raise FrameError(f"{place.id}: the project has no colours for the {theme} theme")
    colours = project.colours[theme]
    canvas = Image.new("RGB", tuple(place.size), colours["ground"])
    x, y, w, h = place.safe[0]
    if place.arrange == "icon":
        put_art(canvas, project.art, "mark", (x, y, w, h))
    elif place.arrange == "backdrop":
        for box in place.safe:
            put_art(canvas, project.art, "scene", box)
    elif place.arrange == "stack":
        put_art(canvas, project.art, "scene", (x, y, w, h * 6 // 10))
        put_text(canvas, project, colours["ink"], (x, y + h * 65 // 100, w, h * 35 // 100))
    else:
        put_text(canvas, project, colours["ink"], (x, y, w * 45 // 100, h))
        put_art(canvas, project.art, "scene", (x + w // 2, y, w // 2, h))
    return canvas


def file_name(place, theme):
    return f"{place.id}-{theme}.png" if len(place.themes) > 1 else f"{place.id}.png"


def write_checked(image, path, place):
    """Write the file, then read size and bytes back from disk."""
    image.save(path, optimize=True)
    with Image.open(path) as back:
        if back.size != tuple(place.size):
            raise FrameError(f"{path}: {back.size} instead of {place.size}")
    used = path.stat().st_size
    if place.limit and used >= place.limit:
        raise FrameError(f"{path}: {used} bytes, limit {place.limit}")
    return used


def guide(place, image):
    """Copy with the safe boxes in green, the covered boxes in red and the crop in blue."""
    out = image.copy()
    draw = ImageDraw.Draw(out, "RGBA")
    line = max(2, max(place.size) // 200)
    for x, y, w, h in place.covered:
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill=(210, 30, 30, 110), outline=(210, 30, 30, 255), width=line)
    for x, y, w, h in place.safe:
        draw.rectangle((x, y, x + w - 1, y + h - 1), outline=(20, 150, 60, 255), width=line)
    if place.crop in VISIBLE_RADIUS:
        w, h = place.size
        r = min(w, h) * VISIBLE_RADIUS[place.crop]
        draw.ellipse((w / 2 - r, h / 2 - r, w / 2 + r - 1, h / 2 + r - 1), outline=(30, 80, 220, 255), width=line)
    return out


def contact_sheet(items, columns=5, cell=(380, 270)):
    rows = math.ceil(len(items) / columns)
    sheet = Image.new("RGB", (columns * cell[0], rows * cell[1]), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(14)
    for i, (label, image) in enumerate(items):
        x, y = i % columns * cell[0], i // columns * cell[1]
        small = image.copy()
        small.thumbnail((cell[0] - 20, cell[1] - 50))
        sheet.paste(small, (x + 10, y + 32))
        draw.text((x + 10, y + 8), label, font=font, fill="black")
    return sheet


def build(project_path, out):
    project, out = load_project(project_path), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    items = []
    for place in load_places():
        for theme in place.themes:
            image, name = compose(place, project, theme), file_name(place, theme)
            used = write_checked(image, out / name, place)
            print(f"{name:26} {place.size[0]}x{place.size[1]} {used} bytes, limit {place.limit or 'none named'}")
            items.append((f"{name[:-4]}  {place.size[0]}x{place.size[1]}", guide(place, image)))
    contact_sheet(items).save(out / "sheet.png", optimize=True)
    return len(items)


HEAD = """# Places for the project look

A project look is a kit: the same parts, arranged once for each place where people meet the project. This page lists every place with its exact size, safe area, crop and file limit, and the source of each number.

This page is generated. Change `tools/look/places.toml`, then run `uv run tools/look/frame.py table`.

## Build the pictures

```bash
uv run tools/look/frame.py build tools/look/placeholder.toml /path/to/output
```

The project file holds the name, the tagline, the colours and the art. The command writes one PNG for each place and theme, reads its size and bytes back, and stops at the first broken rule. `sheet.png` shows all of them with the safe area in green, covered parts in red and the crop in blue.

The placeholder art proves the frame only. No picture goes live before a design round is accepted. Run the tests with `uv run tools/look/test_frame.py`.

## Sizes

Boxes are given as width x height at x,y, in pixels from the upper left corner. "None named" means that the source states no limit.

| Place | File | Size | Safe area | Covered | Crop | File limit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
"""
MIDDLE = """
## Sources

"Page" means that the page itself was read. "Index" means that the page refuses automated readers and its text was read through a search index; open those pages by hand before rollout. The last column is what no source states and this repository chose.

| File | Source | Read | Checked | The source says | Chosen here |
| :--- | :--- | :--- | :--- | :--- | :--- |
"""


def boxes(rows):
    return "<br>".join(f"{w}x{h} at {x},{y}" for x, y, w, h in rows) or "none"


def size_row(p):
    files = "<br>".join(f"`{file_name(p, t)}`" for t in p.themes)
    limit = f"{p.limit:,} bytes" if p.limit else "none named"
    size = f"{p.size[0]}x{p.size[1]}"
    return (
        f"| {p.service}: {p.place} | {files} | {size} | {boxes(p.safe)} | {boxes(p.covered)} | {p.crop} | {limit} |\n"
    )


def source_row(p):
    return f"| `{p.id}` | [{p.service}]({p.source}) | {p.read} | {p.checked} | {p.says} | {p.own or 'nothing'} |\n"


def table_text(places):
    return HEAD + "".join(map(size_row, places)) + MIDDLE + "".join(map(source_row, places))


def main(argv):
    try:
        if len(argv) == 3 and argv[0] == "build":
            print(f"{build(argv[1], argv[2])} pictures, sheet: {Path(argv[2]) / 'sheet.png'}")
        elif argv == ["table"]:
            TABLE.write_text(table_text(load_places()), "utf-8")
            print(f"wrote {TABLE}")
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except (FrameError, OSError, tomllib.TOMLDecodeError) as exc:
        print(f"frame: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
