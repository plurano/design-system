"""The table of places: every place where a project shows its look, with size, safe area and source."""

import math
import tomllib
from dataclasses import dataclass
from pathlib import Path

from eras import LookError

HERE = Path(__file__).resolve().parent
PLACES = HERE / "places.toml"
PAGE = HERE.parents[1] / "docs" / "brand" / "places.md"
VISIBLE_RADIUS = {"circle": 0.5, "maskable": 0.4}


@dataclass(frozen=True)
class Place:
    """one row of places.toml: where a picture is shown, its size, and what stays visible"""

    id: str
    service: str
    place: str
    file: str
    size: list
    crop: str
    safe: list
    covered: list
    limit: int
    source: str
    read: str
    checked: str
    says: str
    own: str


def overlap(a, b):
    """do two boxes (x, y, width, height) share any area?"""
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def inside(box, frame):
    """does the box lie within the frame?"""
    x, y, w, h = box
    fx, fy, fw, fh = frame
    return w > 0 and h > 0 and x >= fx and y >= fy and x + w <= fx + fw and y + h <= fy + fh


def check_box(p, box):
    """Refuse a safe box that leaves the picture or the crop, or touches a covered box."""
    w, h = p.size
    x, y, bw, bh = box
    if not inside(box, (0, 0, w, h)):
        raise LookError(f"{p.id}: safe box {box} leaves the picture")
    if any(overlap(box, c) for c in p.covered):
        raise LookError(f"{p.id}: safe box {box} touches a covered box")
    if p.crop in VISIBLE_RADIUS:
        corners = [(cx - w / 2, cy - h / 2) for cx in (x, x + bw) for cy in (y, y + bh)]
        if max(math.hypot(*c) for c in corners) > min(w, h) * VISIBLE_RADIUS[p.crop]:
            raise LookError(f"{p.id}: safe box {box} leaves the {p.crop} crop")


def check_place(p):
    """refuse a row whose boxes contradict its size, crop or source"""
    if p.crop not in ("none", *VISIBLE_RADIUS) or p.read not in ("page", "index", "none"):
        raise LookError(f"{p.id}: unknown crop or read value")
    if (p.read == "none") == bool(p.source):
        raise LookError(f"{p.id}: a source is required, or read = 'none' without a source")
    if p.source and not p.source.startswith("https://"):
        raise LookError(f"{p.id}: source is not an https address")
    if not p.says or not p.file or not (p.safe or p.crop == "circle"):
        raise LookError(f"{p.id}: file and says are required, and safe unless the crop is a circle")
    for box in p.safe:
        check_box(p, box)


def check_text(p, box):
    """The box of name and tagline lies in a safe box of the place."""
    if not any(inside(box, s) for s in p.safe):
        raise LookError(f"{p.id}: the text {tuple(round(v) for v in box)} leaves the safe area {p.safe}")


def load_places(path=PLACES):
    """all rows of the table, checked"""
    try:
        places = [Place(**row) for row in tomllib.loads(path.read_text("utf-8"))["place"]]
    except tomllib.TOMLDecodeError as exc:
        raise LookError(f"{path}: not valid TOML: {exc}") from exc
    except (TypeError, KeyError) as exc:
        raise LookError(f"{path}: missing or unknown field: {exc}") from exc
    if len({p.id for p in places}) != len(places):
        raise LookError(f"{path}: an id is used twice")
    for p in places:
        check_place(p)
    return places


HEAD = """# Picture sizes

A picture kit is one small world for a project, arranged anew for each place where people meet it. The projects drawn so far are the files in `tools/look/projects/`. This page lists every place with its exact size, safe area, crop and file limit, and the source of each number.

This page is generated. Change `tools/look/places.toml`, then run `uv run tools/look/kit.py table`.

## Build the pictures

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and `rsvg-convert` from [librsvg](https://gitlab.gnome.org/GNOME/librsvg).

```bash
uv run tools/look/kit.py build pictures vmafx
```

Leave out the project name to build all projects. For each project you get:

- one SVG and one PNG file for each shape, and the signs in `mark/`
- `guides/`: each place with the safe area in green, covered parts in red and the crop in blue
- `sheet.png`: the pictures in drawn pages, at exact size or at a whole fraction of it

The command stops when a picture has the wrong size, a file is too large, a name or a sign leaves the safe area, something as dark as the text stands under it, or the old side of a picture uses a colour that its machine did not have. A test refuses a kit whose far background rises behind the name or the tagline on the old side. Kits that still wait for this repair stand in `FAR_TO_REPAIR` in `tools/look/test_kit.py`, each with a limit and all with a last day; `tornus` stands before a wall on purpose. `make test` runs the quick tests, and `make test-pictures` runs all of them in one to four minutes.

## Licence of the pictures

The pictures that `tools/look` renders are under the EUPL-1.2, like the code, the drawings of the signs included. A repository that ships them names Lineamentum and this licence beside them. Article 5 of the [licence](https://github.com/plurano/lineamentum/blob/main/LICENSE) says what else you must do when you share or change a picture. The names and marks themselves are excluded: article 5 gives no right to use them, except to say where a work comes from.

## Share pictures for GitHub

GitHub takes the share picture of a repository on its settings page only. After a build, `uv run tools/look/kit.py share pictures` writes `pictures/share.md` with the repository, file and SHA-256 of each picture. `uv run tools/look/kit.py share-check pictures` reads the list back against the files and stops at a missing, changed or extra row. The hashes belong to one build on one machine, so the list is not kept in the repository. The tests ask GitHub for every repository name, so they need a connection.

Give both commands the same projects after the folder. Use `PROJECT` for a built picture or `PROJECT=SHA256:PATH` for a picture the project supplies. Give the SHA-256 as 64 lower-case hex digits. The kit checks the PNG, JPEG or GIF in place and lists its full path. It takes one still picture, RGB or greyscale, with 8 bits a channel. A path may contain `:` and `=`, but no vertical bar or line break.

With no names, both commands leave out projects that have replaced the kit's picture and say why. Today that is SnatchArr. With names, the list holds only the projects you name. So `uv run tools/look/kit.py share pictures SnatchArr=SHA256:PATH` writes a list with SnatchArr alone; for a longer list, name the other projects too. The kit refuses the old crane, also as a copy in another format or cut down to four colours.

## Add a project

A project is one file in `tools/look/projects/` and its pixel art in `tools/look/sprites/<project>/`, written as rows of letters. Start with a copy of `projects/goenvoy.py`.

## Sizes

Boxes are given as width x height at x,y, in pixels from the upper left corner. "None named" means that the source states no limit. "The circle" means that the sign keeps inside the round crop: above the ground, no cell of its 32 x 32 grid lies more than half outside. The ground, the lowest nine rows, runs to the edge and is cut.

| Place | File | Size | Safe area | Covered | Crop | File limit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
"""
MIDDLE = """
## Sources

"Page" means that the page itself was read. "Index" means that the page refuses automated readers and its text was read through a search index; open those pages by hand before an upload. "None" means that no official source was found. The last column is what no source states and this repository chose.

| Place | Source | Read | Checked | The source says | Chosen here |
| :--- | :--- | :--- | :--- | :--- | :--- |
"""


def boxes(rows):
    """the boxes of a row as one table cell"""
    return "<br>".join(f"{w}x{h} at {x},{y}" for x, y, w, h in rows) or "none"


def size_row(p):
    """one line of the table of sizes"""
    limit = f"{p.limit:,} bytes" if p.limit else "none named"
    size = f"{p.size[0]}x{p.size[1]}"
    cells = (
        f"{p.service}: {p.place}",
        f"`{p.file}.png`",
        size,
        boxes(p.safe) if p.safe else "the circle",
        boxes(p.covered),
        p.crop,
        limit,
    )
    return "| " + " | ".join(cells) + " |\n"


def source_row(p):
    """one line of the table of sources"""
    source = f"[{p.service}]({p.source})" if p.source else "none"
    cells = (f"{p.service}: {p.place}", source, p.read, p.checked, p.says, p.own or "nothing")
    return "| " + " | ".join(cells) + " |\n"


def page_text(places):
    """the whole text of docs/brand/places.md"""
    return HEAD + "".join(map(size_row, places)) + MIDDLE + "".join(map(source_row, places))
