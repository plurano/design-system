# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.69.1", "pillow==13.0.0"]
# ///
"""The picture kit of every project.

kit.py build OUT [PROJECT ...]   write every shape and sign, the guides and a contact sheet; default: all projects
kit.py table                     write docs/brand/places.md from places.toml
kit.py share OUT [PROJECT | PROJECT=SHA256:PATH ...]   list repository, file and SHA-256 in OUT/share.md
kit.py share-check OUT [PROJECT | PROJECT=SHA256:PATH ...]   read that list back against the files

Give 64 lower-case hex digits for a supplied picture. Both commands read it in place.
Without names, both skip projects that replaced the kit's picture and say why.
"""

import importlib
import io
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFilter

import marks
import places
import shapes
import share
import sheet
from eras import DMG, NES, LookError

RENDERER = "rsvg-convert"
CONTRAST = 3  # least contrast between ink and ground, WCAG 2.2 criterion 1.4.3 for large text
HIDDEN = 0.001  # share of the ground under the text that may miss it: a few pixels at the margin of the letters
PROJECTS = tuple(sorted(f.stem for f in (places.HERE / "projects").glob("[!_]*.py")))


def load_project(name):
    """the LOOK of one project file; an unknown name is refused before the import"""
    if name not in PROJECTS:
        raise LookError(f"unknown project {name}; known: {', '.join(PROJECTS)}")
    return importlib.import_module(f"projects.{name}").LOOK


def render(svg):
    """PNG bytes of an SVG at its own size."""
    try:
        done = subprocess.run([RENDERER], input=svg.encode(), capture_output=True, check=True, timeout=60)
    except FileNotFoundError as exc:
        raise LookError(f"{RENDERER} is not installed; it is part of librsvg") from exc
    except subprocess.SubprocessError as exc:
        raise LookError(f"{RENDERER}: {exc} {getattr(exc, 'stderr', '') or ''}") from exc
    return done.stdout


def check_ids(svg):
    """A name given twice: the viewer takes the first one, so a cut or a colour is lost without a word."""
    seen = Counter(re.findall(r'\sid="([^"]+)"', svg))
    twice = [name for name, count in seen.items() if count > 1]
    if twice:
        raise LookError(f"id given twice: {', '.join(twice)}")


def write(path, svg):
    """SVG and PNG next to each other."""
    check_ids(svg)
    path.parent.mkdir(parents=True, exist_ok=True)
    # bytes, not text: write_text would end the lines with CRLF on Windows
    path.with_name(path.name + ".svg").write_bytes(svg.encode("utf-8"))
    path.with_name(path.name + ".png").write_bytes(render(svg))


def allowed(era, colour):
    """Could the machine of this era show the colour?"""
    if era == 0:
        return "#%02x%02x%02x" % colour in DMG.values()
    if era == 1:
        return "#%02x%02x%02x" % colour in NES.values()
    return not any(c % 8 for c in colour)


def foreign(era, pixel):
    """Is the pixel transparent, half transparent or not a colour of its machine?"""
    return pixel[3] != 255 or not allowed(era, pixel[:3])


def scene(p, name):
    """The rendered picture without name and tagline."""
    return Image.open(io.BytesIO(render(shapes.draw(p, name, text=False).svg))).convert("RGBA")


def check_old_side(p, name, ground=None):
    """Every pixel of the three old parts has a colour of its machine: no blur, no mixed edge, no gap."""
    image = (ground or scene(p, name)).copy()
    s = shapes.SHAPES[name].side
    for box in shapes.corners(shapes.SHAPES[name]):
        image.paste(next(iter(DMG.values())), box)  # the rim cuts these cells; any other gap is a fault
    for era, first, last in shapes.view(p, name).spans():
        if era > 2:
            continue
        part = image.crop((first * s, 0, min(last * s, image.width), image.height))
        wrong = [c for _, c in part.getcolors(1 << 24) if foreign(era, c)]
        if wrong:
            raise LookError(f"{p.name}/{name}: {len(wrong)} colours outside the palette of part {era}: {wrong[:3]}")


def light(colour):
    """relative luminance of WCAG 2.2, 0 = black, 1 = white"""
    parts = [c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in colour[:3]]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(one, two):
    """contrast ratio of WCAG 2.2, 1 to 21"""
    low, high = sorted((light(one), light(two)))
    return (high + 0.05) / (low + 0.05)


def hidden_text(p, name, ground=None):
    """Share of the ground under the letters, one cell of margin included, that is too close to their ink."""
    shape = shapes.SHAPES[name]
    ground = (ground or scene(p, name)).copy()
    size = f'width="{shape.w}" height="{shape.h}"'
    letters = f'<svg xmlns="http://www.w3.org/2000/svg" {size}><path d="{shapes.words(p, shape)[0]}"/></svg>'
    mask = Image.open(io.BytesIO(render(letters))).convert("RGBA").getchannel("A")
    mask = mask.filter(ImageFilter.MaxFilter(2 * shape.side + 1)).point(lambda a: 255 if a > 127 else 0)
    ground.putalpha(mask)
    under = [(count, c) for count, c in ground.getcolors(1 << 24) if c[3]]
    ink = ImageColor.getrgb(p.ink)
    return sum(count for count, c in under if contrast(c, ink) < CONTRAST) / sum(count for count, _ in under)


def check_text_clear(p, name, ground=None):
    """Nothing dark of the scene stands under the name or the tagline."""
    share_hidden = hidden_text(p, name, ground)
    if share_hidden > HIDDEN:
        raise LookError(f"{p.name}/{name}: {share_hidden:.2%} of the ground under the text is as dark as the text")


def check_file(place, path, formats=None):
    """Read the picture once so the size, weight and hash refer to the same bytes."""
    if not path.is_file():
        raise LookError(f"{path}: missing picture")
    try:
        with path.open("rb") as source:
            data = source.read(place.limit or -1)
        if place.limit and len(data) >= place.limit:
            raise LookError(f"{path}: picture reaches the limit of {place.limit} bytes")
        with Image.open(io.BytesIO(data), formats=formats) as back:
            if back.size != tuple(place.size):
                raise LookError(f"{path}: {back.size} instead of {place.size}")
            if formats:
                share.check_still(path, back)
                back.load()  # a broken picture can still have a header of the right size
    except LookError:
        raise
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        kind = "PNG, JPEG or GIF" if formats else "picture"
        raise LookError(f"{path}: cannot read as a {kind}: {exc}") from exc
    return data


def check_filled(path):
    """A square sign has no transparent spot: the service would show its own background there."""
    with Image.open(path) as back:
        lowest = back.convert("RGBA").getextrema()[3][0]
    if lowest < 255:
        raise LookError(f"{path}: the picture has a transparent spot (alpha {lowest})")


def guide(place, image):
    """Copy with the safe boxes in green, the covered boxes in red and the crop in blue."""
    out = image.convert("RGB")
    pen = ImageDraw.Draw(out, "RGBA")
    line = max(2, max(place.size) // 200)
    for x, y, w, h in place.covered:
        pen.rectangle((x, y, x + w - 1, y + h - 1), fill=(210, 30, 30, 110), outline=(210, 30, 30, 255), width=line)
    for x, y, w, h in place.safe:
        pen.rectangle((x, y, x + w - 1, y + h - 1), outline=(20, 150, 60, 255), width=line)
    if place.crop in places.VISIBLE_RADIUS:
        w, h = place.size
        r = min(w, h) * places.VISIBLE_RADIUS[place.crop]
        pen.ellipse((w / 2 - r, h / 2 - r, w / 2 + r - 1, h / 2 + r - 1), outline=(30, 80, 220, 255), width=line)
    return out


def build(name, out, table):
    """The whole kit of one project; returns the number of pictures."""
    p, folder = load_project(name), Path(out) / name
    text = {}
    for shape in shapes.SHAPES:
        picture = shapes.draw(p, shape)
        text[shape] = picture.text
        write(folder / shape, picture.svg)
        ground = scene(p, shape)
        check_old_side(p, shape, ground)
        check_text_clear(p, shape, ground)
    signs = marks.files(p)
    for sign, svg in signs.items():
        write(folder / "mark" / sign, svg)
        if sign in marks.PLAIN or sign == marks.MASKABLE[0]:
            check_filled(folder / "mark" / f"{sign}.png")
    (folder / "guides").mkdir(exist_ok=True)
    for place in table:
        path = folder / f"{place.file}.png"
        if not path.is_file():
            raise LookError(f"{place.id}: the kit has no file {place.file}")
        check_file(place, path)
        if place.file in text:
            places.check_text(place, text[place.file])
        else:
            marks.check_sign(name, place)
        with Image.open(path) as image:
            guide(place, image).save(folder / "guides" / f"{place.id}.png")
    sheet.draw(p, folder).save(folder / "sheet.png")
    return len(text) + len(signs)


def share_row(p, out, place, digest, file):
    """use the supplied picture in place, or the built one if the project still uses it"""
    if file:
        path = Path(file)
    else:
        if p.replaced:
            raise LookError(f"{p.name}: picture replaced by {p.replaced}, use {share.FORM}")
        file = f"{p.name}/{share.FILE}.png"
        path = Path(out) / file
        if not path.is_file():
            raise LookError(f"{path}: missing, build {p.name} first")
    data = check_file(place, path, ("PNG", "JPEG", "GIF"))
    row = share.row(p, file, data, digest)
    if p.replaced:
        share.check_replaced(p, data, render(shapes.draw(p, share.FILE).svg))
    return row


def share_list(command, out, names, table):
    """write the list or read it back, naming each project left out of the default list"""
    place = next(p for p in table if p.file == share.FILE)
    rows = []
    for name, (digest, file) in share.requests(names or PROJECTS).items():
        p = load_project(name)
        if not names and p.replaced:
            print(f"{name}: left out, picture replaced by {p.replaced}")
            continue
        rows.append(share_row(p, out, place, digest, file))
    if command == "share":
        return f"wrote {share.write(rows, out)}"
    return f"{share.check(rows, out)} share pictures fit the list"


def main(argv):
    """run one command; 0 done, 1 a named fault, 2 wrong use"""
    try:
        if argv[:1] == ["build"] and len(argv) > 1:
            table = places.load_places()
            for name in argv[2:] or PROJECTS:
                print(f"{name}: {build(name, argv[1], table)} pictures, sheet: {Path(argv[1]) / name / 'sheet.png'}")
        elif argv[:1] in (["share"], ["share-check"]) and len(argv) > 1:
            print(share_list(argv[0], argv[1], argv[2:], places.load_places()))
        elif argv == ["table"]:
            places.PAGE.write_text(places.page_text(places.load_places()), "utf-8")
            print(f"wrote {places.PAGE}")
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except (LookError, OSError) as exc:
        print(f"kit: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
