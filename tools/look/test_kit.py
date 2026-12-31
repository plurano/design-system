# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.69.1", "pillow==13.0.0"]
# ///
"""Tests of the picture kit: uv run tools/look/test_kit.py runs all of them, LOOK_QUICK=1 leaves out the slow ones"""

import contextlib
import copy
import datetime
import hashlib
import io
import math
import os
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
from PIL import Image, ImageChops

import eras
import kit
import marks
import places
import shapes
import share
import stage
from eras import LookError

QUICK = os.environ.get("LOOK_QUICK", "") == "1"
slow = unittest.skipIf(QUICK, "takes seconds, goes through many projects or shapes: make test-pictures")
asks = unittest.skipIf(QUICK, "asks GitHub: make test-pictures")

ASSETS = places.HERE.parents[1] / "docs" / "assets"
README_PICTURES = ("readme", "readme-phone")
EDGE = 32  # difference of one colour channel that a smoothed edge may have
STALE = 0.001  # share of the pixels that may differ by more

# Kits drawn before the rule that the far background stays below the text, with the most cells it may rise into the
# text until they are repaired. A repaired kit leaves the list and a limit may not be wider than the kit needs; after
# the last day (ten days, category C) all fail.
FAR_LAST_DAY = datetime.date(2027, 1, 6)
FAR_TO_REPAIR = {
    "20-watts-was-enough": 1.4,
    "alveus": 3.5,
    "epitrop": 3.8,
    "golusoris": 4.1,
    "horistes": 1.0,
    "jellysin": 5.8,
    "peritia": 3.9,
    "praetor": 7.7,
    "vidiko": 0.9,
}


def check_far_below_text(p, today):
    """The far background stays below the text in every shape, or within what the list still allows the kit."""
    if p.wall:
        return
    worst, shape = max((shapes.far_behind_text(p, name), name) for name in shapes.SHAPES)
    if worst > 0 and (today > FAR_LAST_DAY or worst > FAR_TO_REPAIR.get(p.name, 0)):
        raise LookError(f"{p.name}/{shape}: the far background rises {worst:.1f} cells into the text")
    if worst <= 0 and p.name in FAR_TO_REPAIR:
        raise LookError(f"{p.name}: the far background is below the text, take the kit off FAR_TO_REPAIR")
    if FAR_TO_REPAIR.get(p.name, 0) > max(worst, 0) + 0.2:
        raise LookError(f"{p.name}: FAR_TO_REPAIR allows more than the {worst:.1f} cells the kit needs")


def raised(p, rows):
    """the project with that many more rows under its far background"""
    p, load = copy.copy(p), p.sp

    def sp(name, era):
        """the sprite, the far background set higher"""
        part = load(name, era)
        if name != "far":
            return part
        solid = part.rows[-1].replace(".", next(k for k in part.rows[-1] if k != "."))
        part = copy.copy(part)
        part.rows, part.h = [*part.rows, *[solid] * rows], part.h + rows
        return part

    p.sp = sp
    return p


def with_post(p, post_era, at, high):
    """the project with a flat far background, and in one era a post of that many rows in the sprite column at"""
    p, load = copy.copy(p), p.sp

    def sp(name, era):
        """the sprite, the far background replaced"""
        part = load(name, era)
        if name != "far":
            return part
        ink = next(k for k in part.rows[-1] if k != ".")
        part = copy.copy(part)
        post = "." * at + ink + "." * (part.w - at - 1)
        part.rows = [*[post] * (high if era == post_era else 0), ink * part.w]
        part.h = len(part.rows)
        return part

    p.sp = sp
    return p


def pixels(p, name):
    """the picture without its text, as an RGB image"""
    return Image.open(io.BytesIO(kit.render(shapes.draw(p, name, text=False).svg))).convert("RGB")


def quiet(call, *args):
    """call without its printed lines"""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return call(*args)


def ink(path):
    """the box of an outline, measured on the finished path"""
    pen = BoundsPen(None)
    parse_path(path, pen)
    return pen.bounds


def phone_names(p):
    """width of the name in the phone picture, and in the desktop picture scaled to the same width"""
    phone, desktop = shapes.SHAPES["readme-phone"], shapes.SHAPES["readme"]
    boxes = [ink(shapes.title(p, shape)[0]) for shape in (phone, desktop)]
    small, large = (right - left for left, _, right, _ in boxes)
    return small, large * phone.w / desktop.w


def check_fresh(name, data):
    """Refuse a README picture of this repository that is not the one the kit draws. Another release of the renderer
    may smooth an edge differently, so a few pixels may differ."""
    drawn = Image.open(io.BytesIO(kit.render(shapes.draw(kit.load_project("lineamentum"), name).svg))).convert("RGBA")
    kept = Image.open(io.BytesIO(data)).convert("RGBA")
    if kept.size != drawn.size:
        raise LookError(f"{name}: {kept.size} instead of {drawn.size}")
    bands = ImageChops.difference(kept, drawn).split()
    worst = bands[0]
    for band in bands[1:]:
        worst = ImageChops.lighter(worst, band)
    wrong = sum(worst.histogram()[EDGE + 1 :]) / (worst.width * worst.height)
    if wrong > STALE:
        raise LookError(f"{name}: {wrong:.2%} of the picture is out of date, build it again")


def contents(folder):
    """every file below the folder with its bytes"""
    return {str(f.relative_to(folder)): f.read_bytes() for f in Path(folder).rglob("*") if f.is_file()}


class Table(unittest.TestCase):
    """places.toml: the rows and the refusals"""

    def setUp(self):
        """the table as it is in the repository"""
        self.places = {p.id: p for p in places.load_places()}

    def test_page_matches_the_table(self):
        """places.md was written after the last change of the table"""
        self.assertEqual(places.PAGE.read_text("utf-8"), places.page_text(list(self.places.values())))

    def test_safe_box_on_covered_box_is_refused(self):
        """no text under a card that the service puts on top"""
        p = self.places["discord-invite"]
        places.check_place(replace(p, safe=[[600, 200, 80, 680]]))
        with self.assertRaisesRegex(LookError, "covered"):
            places.check_place(replace(p, safe=[[600, 200, 81, 680]]))

    def test_safe_box_outside_the_crop_is_refused(self):
        """no text in the corners that a round crop removes"""
        with self.assertRaisesRegex(LookError, "crop"):
            places.check_place(replace(self.places["github-avatar"], safe=[[60, 60, 380, 380]]))

    def test_safe_box_outside_the_picture_is_refused(self):
        """no box beyond the edge"""
        p = self.places["post"]
        places.check_place(replace(p, safe=[[0, 0, 1080, 1080]]))
        with self.assertRaisesRegex(LookError, "picture"):
            places.check_place(replace(p, safe=[[0, 0, 1081, 1080]]))

    def test_missing_source_has_to_be_named(self):
        """a size without a source is fine only when the row says so"""
        places.check_place(replace(self.places["post"], source="", read="none"))
        with self.assertRaisesRegex(LookError, "source"):
            places.check_place(replace(self.places["post"], source=""))

    def test_broken_table_is_named(self):
        """a syntax error in the table is a named fault"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "places.toml"
            path.write_text("[[place]\n", "utf-8")
            with self.assertRaisesRegex(LookError, "TOML"):
                places.load_places(path)

    def test_text_outside_the_safe_area_is_refused(self):
        """a drawn name is compared with the safe box"""
        p = replace(self.places["post"], safe=[[10, 10, 100, 100]])
        places.check_text(p, (10, 10, 100, 100))
        with self.assertRaisesRegex(LookError, "leaves the safe area"):
            places.check_text(p, (9, 10, 100, 100))


class Palettes(unittest.TestCase):
    """the old side shows only colours its machine had"""

    def test_colours_of_each_machine(self):
        """allowed and refused colours of each era"""
        self.assertTrue(kit.allowed(0, (0x08, 0x18, 0x20)))
        self.assertFalse(kit.allowed(0, (0x08, 0x18, 0x21)))
        self.assertTrue(kit.allowed(1, (0x4A, 0x9F, 0xFF)))
        self.assertFalse(kit.allowed(1, (0x4A, 0x9F, 0xFE)))
        self.assertTrue(kit.allowed(2, (8, 16, 248)))
        self.assertFalse(kit.allowed(2, (8, 16, 255)))

    @slow
    def test_mixed_colour_on_the_old_side_is_refused(self):
        """a colour between two shades stops the build"""
        p = copy.copy(kit.load_project("goenvoy"))
        for name in shapes.SHAPES:
            with self.subTest(shape=name):
                kit.check_old_side(p, name)
                picture = shapes.draw(p, name, text=False)
                shade = next(c for c in eras.DMG.values() if c in picture.svg)
                blurred = shapes.Picture(picture.svg.replace(shade, "#123456"), picture.text)
                with mock.patch.object(shapes, "draw", return_value=blurred):
                    self.assertRaisesRegex(LookError, "palette", kit.check_old_side, p, name)

    def test_only_a_cut_corner_may_be_transparent(self):
        """the cells of the rim pass, one more cell next to them is a gap"""
        p, steps = kit.load_project("goenvoy"), shapes.STEPS
        kit.check_old_side(p, "readme")
        with mock.patch.object(shapes, "STEPS", (steps[0] - 1, *steps[1:])):
            with self.assertRaisesRegex(LookError, "outside the palette of part 0"):
                kit.check_old_side(p, "readme")
        self.assertEqual(shapes.corners(shapes.SHAPES["post-square"]), [])

    def test_see_through_pixel_is_foreign(self):
        """a half transparent pixel is a blurred edge, a clear one a gap"""
        self.assertTrue(kit.foreign(0, (0, 0, 0, 0)))
        self.assertTrue(kit.foreign(0, (0x08, 0x18, 0x20, 128)))
        self.assertFalse(kit.foreign(0, (0x08, 0x18, 0x20, 255)))

    def test_sprite_with_unknown_letter_or_colour_is_refused(self):
        """a typing error in a sprite file is named"""
        for text, reason in (("pal dmg\n01x\n", "no colour"), ("pal a=31\n0\n", "pal dmg")):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "a.4shade.txt").write_text(text, "utf-8")
                with mock.patch.object(eras, "SPRITES", Path(tmp)), self.assertRaisesRegex(LookError, reason):
                    eras.load("a", 0)


class Signs(unittest.TestCase):
    """the signs against the safe areas of the table"""

    def setUp(self):
        self.places = {p.id: p for p in places.load_places()}

    def test_every_project_file_is_known(self):
        """a name in capitals is a project too"""
        files = {f.stem for f in (kit.places.HERE / "projects").iterdir() if f.suffix == ".py"}
        self.assertEqual(files - {"__init__"}, set(kit.PROJECTS))

    def test_every_sign_keeps_to_its_places(self):
        """each project, each place that shows a sign"""
        for name in kit.PROJECTS:
            for p in self.places.values():
                if p.file.startswith("mark/"):
                    with self.subTest(project=name, place=p.id):
                        marks.check_sign(name, p)

    def test_wrong_margin_is_refused(self):
        """the stated box is compared with the drawn margin of 8 pixels"""
        p = self.places["linkedin-logo"]
        marks.check_sign("vmafx", replace(p, safe=[[8, 8, 384, 384]]))
        with self.assertRaisesRegex(LookError, "leaves the safe area"):
            marks.check_sign("vmafx", replace(p, safe=[[9, 9, 382, 382]]))

    def test_only_ground_may_leave_the_circle(self):
        """row 23 is ground and may be cut, row 22 belongs to the sign; the widest row fits the circle"""
        pal = {".": (0, 0, 0), "k": (0, 0, 1)}
        for y, lost in ((23, []), (22, [(0, 22), (31, 22)]), (15, [])):
            with self.subTest(y=y):
                rows = ["k" * 32 if i == y else "." * 32 for i in range(32)]
                self.assertEqual(marks.cut(rows, pal, 16), lost)

    def test_transparent_spot_is_refused(self):
        """one see-through pixel in a square sign is named"""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sign.png"
            image = Image.new("RGBA", (8, 8), (10, 20, 30, 255))
            image.save(path)
            kit.check_filled(path)
            image.putpixel((7, 7), (10, 20, 30, 254))
            image.save(path)
            with self.assertRaisesRegex(LookError, "transparent spot"):
                kit.check_filled(path)

    @slow
    def test_open_edge_stops_the_build(self):
        """the sky of the signs as it was, too small for the app icon"""
        small = '<path fill="url(#s)" d="M14-9h30v35H14z"/>'
        defs, body = kit.load_project("vidiko").sign()
        look = mock.patch.object(
            type(kit.load_project("vidiko")), "sign", lambda _: (defs, small + body.split("/>", 1)[1])
        )
        with tempfile.TemporaryDirectory() as folder, look, self.assertRaisesRegex(LookError, "transparent spot"):
            kit.build("vidiko", folder, places.load_places())

    def test_cut_sign_is_refused(self):
        """a sign cell in the corner stops the build"""
        rows, pal = marks.read("vmafx", 32)
        with mock.patch.object(marks, "read", return_value=(["k" + rows[0][1:], *rows[1:]], pal)):
            with self.assertRaisesRegex(LookError, "the circle cuts the sign"):
                marks.check_sign("vmafx", self.places["discord-icon"])


class Build(unittest.TestCase):
    """the command as a whole"""

    def test_banner_of_this_repository_is_the_built_one(self):
        """the SVG of the README header is the file that the command writes; a change of the kit renews it"""
        banner = ASSETS / "lineamentum-readme-banner.svg"
        drawn = shapes.draw(kit.load_project("lineamentum"), "readme").svg
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(kit, "render", return_value=b""):
            kit.write(Path(folder) / "readme", drawn)
            self.assertEqual(banner.read_bytes(), (Path(folder) / "readme.svg").read_bytes())

    def test_pictures_of_this_repository_are_the_built_ones(self):
        """readme.png and readme-phone.png in docs/assets show what the kit draws today"""
        for name in README_PICTURES:
            with self.subTest(name=name):
                check_fresh(name, (ASSETS / f"{name}.png").read_bytes())

    def test_stale_picture_is_refused(self):
        """a picture of another size, and one that differs by the name alone, are out of date"""
        p = kit.load_project("lineamentum")
        for name, other in (("readme", "readme-phone"), ("readme-phone", "readme")):
            with self.subTest(name=name):
                with self.assertRaisesRegex(LookError, "instead of"):
                    check_fresh(name, (ASSETS / f"{other}.png").read_bytes())
                with self.assertRaisesRegex(LookError, "out of date"):
                    check_fresh(name, kit.render(shapes.draw(p, name, text=False).svg))

    def test_name_is_larger_on_the_phone(self):
        """at the width of a phone the name is wider in the phone picture than in the scaled desktop picture"""
        for name in kit.PROJECTS:
            with self.subTest(name=name):
                phone, desktop = phone_names(kit.load_project(name))
                self.assertGreater(phone, desktop)

    @slow
    def test_build_checks_the_colours_of_every_shape(self):
        """no shape is written without the check"""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(kit, "check_old_side") as check:
            kit.build("goenvoy", tmp, places.load_places())
        self.assertEqual([call.args[1] for call in check.call_args_list], list(shapes.SHAPES))

    @slow
    def test_build_checks_the_ground_under_every_text(self):
        """no shape is written without the check"""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(kit, "check_text_clear") as check:
            kit.build("goenvoy", tmp, places.load_places())
        self.assertEqual([call.args[1] for call in check.call_args_list], list(shapes.SHAPES))

    @slow
    def test_text_box_holds_the_ink(self):
        """letters below the base line are inside the box, with and without a tagline"""
        for name in kit.PROJECTS:
            p = kit.load_project(name)
            for shape in shapes.SHAPES.values():
                path, (x, y, w, h) = shapes.words(p, shape)
                left, top, right, bottom = ink(path)
                with self.subTest(project=name, size=(shape.w, shape.h)):
                    self.assertGreaterEqual(min(left - x, top - y, x + w - right, y + h - bottom), -0.1)

    def test_whole_scene_is_shown_in_every_shape(self):
        """two columns stay free right of the hero, unless the project sets its own width"""
        for name in kit.PROJECTS:
            p = kit.load_project(name)
            for shape, s in shapes.SHAPES.items():
                with self.subTest(project=name, shape=shape):
                    seen = s.w // s.side - shapes.view(p, shape).hx
                    self.assertGreaterEqual(seen, p.whole or p.span[1] + 2)
        p = copy.copy(kit.load_project("torcul"))
        p.whole = 100
        s = shapes.SHAPES["discord-banner"]
        self.assertEqual(s.w // s.side - shapes.view(p, "discord-banner").hx, 122)

    def test_band_reaches_both_edges(self):
        """a stream or a track that ends inside the picture is refused, one that fills it is not"""
        v = stage.View(100, 40, 1, 60, 30, [(-9999, 0)])
        band = mock.Mock(w=stage.BAND, h=1, rows=["a" * stage.BAND], pal={"a": "#000000"})
        for x, fits in ((-60, True), (-59, False), (-120, True), (-121, False)):
            with self.subTest(x=x):
                refusal = contextlib.nullcontext() if fits else self.assertRaisesRegex(LookError, "band of 160 cells")
                with refusal:
                    stage.Canvas(v, 0, 100).put(band, x, 1)
        part = mock.Mock(w=stage.BAND - 1, h=1, rows=["a" * (stage.BAND - 1)], pal={"a": "#000000"})
        stage.Canvas(v, 0, 100).put(part, -59, 1)

    def test_long_name_takes_two_lines(self):
        """larger letters than on one line, ink inside the box of the name; three lines are refused"""
        p = copy.copy(kit.load_project("goenvoy"))
        p.name, p.lines = "twenty-letters-long", ()
        for name, shape in shapes.SHAPES.items():
            p.lines = ()
            one = shapes.title(p, shape)[2]
            p.lines = ("twenty", "letters long")
            path, (x, y, w, h) = shapes.words(p, shape)
            left, top, right, bottom = ink(path)
            with self.subTest(shape=name):
                self.assertGreater(shapes.title(p, shape)[2], one)
                self.assertGreaterEqual(min(left - x, top - y, x + w - right, y + h - bottom), -0.1)
        p.lines = ("a", "b", "c")
        with self.assertRaisesRegex(LookError, "one or two lines"):
            shapes.title(p, shapes.SHAPES["readme"])

    def test_id_given_twice_is_refused(self):
        """a project that takes the id of the rim would lose its round corners"""
        kit.check_ids('<path id="rim"/><path id="sky"/>')
        p = kit.load_project("goenvoy")
        svg = shapes.draw(p, "readme").svg.replace("<defs>", '<defs><linearGradient id="rim"/>', 1)
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(LookError, "id given twice: rim"):
            kit.write(Path(tmp) / "readme", svg)

    def test_app_icon_is_filled_to_its_edges(self):
        """the largest margin of all signs: a sky that starts too low leaves a clear strip at the top"""
        file = marks.MASKABLE[0]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / f"{file}.png"
            for name in kit.PROJECTS:
                with self.subTest(project=name):
                    path.write_bytes(kit.render(marks.files(kit.load_project(name))[file]))
                    kit.check_filled(path)
            p = copy.copy(kit.load_project("lineamentum"))
            defs, body = p.sign()
            low = f'{defs}<clipPath id="low"><path d="M0-10H45V45H0z"/></clipPath>'
            p.sign = lambda: (low, f'<g clip-path="url(#low)">{body}</g>')
            path.write_bytes(kit.render(marks.files(p)[file]))
            with self.assertRaisesRegex(LookError, "transparent spot"):
                kit.check_filled(path)

    @slow
    def test_two_runs_give_identical_files(self):
        """same source, same bytes"""
        table = places.load_places()
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            count = kit.build("goenvoy", one, table)
            kit.build("goenvoy", two, table)
            first = contents(one)
            self.assertEqual(first, contents(two))
        self.assertEqual(count, len(shapes.SHAPES) + len(marks.files(kit.load_project("goenvoy"))))
        self.assertEqual(len(first), 2 * count + len(table) + 1)

    @slow
    def test_every_project_keeps_its_name_in_the_safe_area(self):
        """every project against every shape in the table"""
        table = [p for p in places.load_places() if p.file in shapes.SHAPES]
        for name in kit.PROJECTS:
            for place in table:
                with self.subTest(project=name, place=place.id):
                    places.check_text(place, shapes.words(kit.load_project(name), shapes.SHAPES[place.file])[1])

    @slow
    def test_nothing_dark_stands_under_the_text(self):
        """README views of every project; the build checks every shape"""
        for name in kit.PROJECTS:
            for shape in ("readme", "readme-phone"):
                with self.subTest(project=name, shape=shape):
                    kit.check_text_clear(kit.load_project(name), shape)

    def test_tagline_that_runs_into_the_scene_is_refused(self):
        """the long tagline of plugin-lastfm reached the gramophone before it was set smaller"""
        p = copy.copy(kit.load_project("plugin-lastfm"))
        p.tagw = 0.95
        with self.assertRaisesRegex(LookError, "as dark as the text"):
            kit.check_text_clear(p, "readme")

    def test_far_background_stays_below_the_text(self):
        """every project in every shape; only the workshop of tornus stands before a wall"""
        for name in kit.PROJECTS:
            with self.subTest(project=name):
                check_far_below_text(kit.load_project(name), datetime.date.today())
        self.assertEqual([name for name in kit.PROJECTS if kit.load_project(name).wall], ["tornus"])
        self.assertLessEqual(set(FAR_TO_REPAIR), set(kit.PROJECTS))

    def test_far_background_behind_the_text_is_refused(self):
        """a raised background without an exception; with one, a kit that got worse and a kit after the last day"""
        clear = kit.load_project("goenvoy")
        crossing = raised(clear, 20)
        needs = max(shapes.far_behind_text(crossing, name) for name in shapes.SHAPES)
        check_far_below_text(clear, FAR_LAST_DAY)
        with self.assertRaisesRegex(LookError, "cells into the text"):
            check_far_below_text(crossing, FAR_LAST_DAY)
        with mock.patch.dict(FAR_TO_REPAIR, {"goenvoy": needs}):
            check_far_below_text(crossing, FAR_LAST_DAY)
            for p, day in ((raised(clear, 21), FAR_LAST_DAY), (crossing, FAR_LAST_DAY + datetime.timedelta(days=1))):
                with self.subTest(day=day), self.assertRaisesRegex(LookError, "cells into the text"):
                    check_far_below_text(p, day)
        with mock.patch.dict(FAR_TO_REPAIR, {"goenvoy": needs + 1}), self.assertRaisesRegex(LookError, "allows more"):
            check_far_below_text(crossing, FAR_LAST_DAY)

    def test_repaired_kit_leaves_the_list(self):
        """the list only gets shorter: a kit that needs no exception may not keep one"""
        with mock.patch.dict(FAR_TO_REPAIR, {"goenvoy": 1.0}), self.assertRaisesRegex(LookError, "take the kit off"):
            check_far_below_text(kit.load_project("goenvoy"), FAR_LAST_DAY)

    def test_far_background_is_measured_to_the_row(self):
        """one row more moves the measure by one cell"""
        p = kit.load_project("goenvoy")
        room = -shapes.far_behind_text(p, "reddit-banner")
        self.assertAlmostEqual(shapes.far_behind_text(raised(p, 1), "reddit-banner"), 1 - room)
        self.assertGreaterEqual(room, 0)

    def test_far_background_is_measured_where_it_is_drawn(self):
        """a post in the background of one era counts exactly when the picture shows it in the columns of the text"""
        p, name, high = kit.load_project("goenvoy"), "post-square", 70
        x, _, w, _ = shapes.words(p, shapes.SHAPES[name])[1]
        flat, low = pixels(with_post(p, 0, 0, 0), name), shapes.far_behind_text(with_post(p, 0, 0, 0), name)
        for era in range(3):
            seen = set()
            for at in range(0, p.farw, 6):
                post = with_post(p, era, at, high)
                strip = ImageChops.difference(flat, pixels(post, name)).crop((int(x), 0, math.ceil(x + w), flat.height))
                behind = strip.getbbox() is not None
                seen.add(behind)
                with self.subTest(era=era, at=at):
                    self.assertAlmostEqual(shapes.far_behind_text(post, name), low + high * behind)
            self.assertEqual(seen, {True, False}, f"era {era}: the posts must fall on both sides")

    def test_contrast_at_the_ends(self):
        """black on white and a colour on itself"""
        self.assertAlmostEqual(kit.contrast((0, 0, 0), (255, 255, 255)), 21)
        self.assertAlmostEqual(kit.contrast((9, 99, 199), (9, 99, 199)), 1)

    def test_wrong_size_and_file_at_the_limit_are_refused(self):
        """size and weight are read from the finished file"""
        place = replace(places.load_places()[0], size=[8, 8], limit=0)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.png"
            Image.new("RGB", (8, 8)).save(path)
            used = path.stat().st_size
            kit.check_file(replace(place, limit=used + 1), path)
            with self.assertRaisesRegex(LookError, "limit"):
                kit.check_file(replace(place, limit=used), path)
            with self.assertRaisesRegex(LookError, "instead of"):
                kit.check_file(replace(place, size=[8, 9]), path)

    def test_missing_renderer_is_named(self):
        """the message names the missing program"""
        with mock.patch.object(kit, "RENDERER", "no-such-renderer"), self.assertRaisesRegex(LookError, "librsvg"):
            kit.render("<svg/>")

    def test_exit_codes(self):
        """wrong use and a named fault differ"""
        self.assertEqual(quiet(kit.main, []), 2)
        self.assertEqual(quiet(kit.main, ["build"]), 2)
        self.assertEqual(quiet(kit.main, ["build", "out", "no-such-project"]), 1)


class Share(unittest.TestCase):
    """the list for the upload of share pictures"""

    replacement = "art that lusoris/SnatchArr supplies"

    def setUp(self):
        """two built pictures and a plain picture outside the build"""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "pictures"
        self.out.mkdir()
        self.art = Path(tmp.name) / ("own=art.png" if os.name == "nt" else "own:art=1.png")
        Image.new("RGB", (1280, 640), "white").save(self.art)
        for name in ("vidiko", "goenvoy"):
            (self.out / name).mkdir()
            Image.new("RGB", (1280, 640)).save(self.out / name / "github-social.png")

    def digest(self, path):
        """the hash the project gives the kit"""
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def refused(self, reason, *names):
        """both commands name the fault before they write or compare rows"""
        for command in ("share", "share-check"):
            with self.subTest(command=command), self.assertRaisesRegex(LookError, reason):
                kit.share_list(command, self.out, names, places.load_places())

    def test_supplied_picture_stays_in_place(self):
        """list the full path, also with a colon and an equals sign in it"""
        file = f"{self.art.parent}/./{self.art.name}"
        digest = self.digest(self.art)
        names = ("vidiko", f"SnatchArr={digest}:{file}")
        before = contents(self.out)
        self.assertEqual(self.run_kit("share", *names), 0)
        self.assertEqual(self.run_kit("share-check", *names), 0)
        after = contents(self.out)
        self.assertIn(f"| lusoris/SnatchArr | {os.path.abspath(file)} | {digest} |", after.pop("share.md").decode())
        self.assertEqual(before, after)
        self.assertEqual(self.digest(self.art), digest)
        Image.new("RGB", (1280, 640), "red").save(self.art)
        self.refused("SHA-256", *names)

    def test_only_replaced_pictures_need_a_render(self):
        """any project may supply a picture, even without the renderer"""
        with mock.patch.object(kit, "RENDERER", "no-such-renderer"):
            for kind in ("JPEG", "GIF", "PNG"):
                with self.subTest(kind=kind):
                    Image.new("RGB", (1280, 640)).save(self.art, kind)
                    name = f"goenvoy={self.digest(self.art)}:{self.art}"
                    self.assertEqual(self.run_kit("share", name), 0)
                    self.assertIn(str(self.art), (self.out / "share.md").read_text("utf-8"))

    def test_built_crane_is_refused(self):
        """even when the kit drew the old picture, ask for the new one"""
        path = self.out / "SnatchArr" / "github-social.png"
        path.parent.mkdir()
        path.write_bytes(kit.render(shapes.draw(kit.load_project("SnatchArr"), share.FILE).svg))
        self.refused(f"SnatchArr.*{self.replacement}.*PROJECT=SHA256:PATH", "SnatchArr")

    def test_supplied_crane_is_refused(self):
        """the right hash cannot bring back the crane, even with a new encoding"""
        crane = kit.render(shapes.draw(kit.load_project("SnatchArr"), share.FILE).svg)
        self.art.write_bytes(crane)
        with Image.open(io.BytesIO(crane)) as original:
            for kind in ("original", "PNG", "GIF", "JPEG"):
                with self.subTest(kind=kind):
                    if kind != "original":
                        original.convert("RGB").save(self.art, kind, quality=1)
                        self.assertNotEqual(crane, self.art.read_bytes())
                    self.refused("SnatchArr.*replaced", f"SnatchArr={self.digest(self.art)}:{self.art}")

    def test_crane_with_four_colours_is_refused(self):
        """the worst copy that still shows the crane"""
        crane = kit.render(shapes.draw(kit.load_project("SnatchArr"), share.FILE).svg)
        with Image.open(io.BytesIO(crane)) as original:
            original.convert("RGB").quantize(4).save(self.art)
        self.refused("SnatchArr.*replaced", f"SnatchArr={self.digest(self.art)}:{self.art}")

    def test_picture_the_comparison_cannot_see_is_refused(self):
        """an old picture in a later frame or in deep colours would pass as a new one"""
        frames = [Image.new("RGB", (1280, 640), colour) for colour in ("white", "red")]
        for kind in ("GIF", "PNG"):
            with self.subTest(kind=kind):
                frames[0].save(self.art, kind, save_all=True, append_images=frames[1:])
                self.refused("more than one picture", f"SnatchArr={self.digest(self.art)}:{self.art}")
        for mode, kind in (("I;16", "PNG"), ("CMYK", "JPEG")):
            with self.subTest(mode=mode):
                Image.new(mode, (1280, 640)).save(self.art, kind)
                self.refused("RGB or greyscale", f"SnatchArr={self.digest(self.art)}:{self.art}")

    def test_relative_path_is_listed_in_full(self):
        """the built rows start at the folder of the list, a supplied one must not look like them"""
        name = f"goenvoy={self.digest(self.art)}:{self.art.name}"
        with contextlib.chdir(self.art.parent):
            self.assertEqual(self.run_kit("share", name), 0)
            wanted = os.path.abspath(self.art.name)
        self.assertIn(f"| {wanted} |", (self.out / "share.md").read_text("utf-8"))

    def test_list_that_cannot_be_written_leaves_the_old_one(self):
        """a path outside UTF-8 stops before the file is opened"""
        self.run_kit("share")
        before = (self.out / "share.md").read_bytes()
        with self.assertRaisesRegex(LookError, "cannot write"):
            share.write([("a/b", "\udcff", "0")], self.out)
        self.assertEqual((self.out / "share.md").read_bytes(), before)

    def test_different_picture_is_accepted(self):
        """a second scene drawn by the kit is far enough from the crane"""
        self.art.write_bytes(kit.render(shapes.draw(kit.load_project("goenvoy"), share.FILE).svg))
        self.assertEqual(self.run_kit("share", f"SnatchArr={self.digest(self.art)}:{self.art}"), 0)

    def test_bad_supplied_file_is_refused(self):
        """check the hash, file type, size and weight of the file itself"""
        self.refused("SHA-256", f"goenvoy={'0' * 64}:{self.art}")
        self.refused("missing", f"goenvoy={'0' * 64}:{self.art}.missing")
        self.art.write_bytes(self.art.read_bytes()[:100])
        self.refused("PNG, JPEG or GIF", f"goenvoy={self.digest(self.art)}:{self.art}")
        for kind, size, reason in (("PNG", (1279, 640), "instead of"), ("PPM", (1280, 640), "PNG, JPEG or GIF")):
            with self.subTest(kind=kind):
                Image.new("1", size).save(self.art, kind)
                self.refused(reason, f"goenvoy={self.digest(self.art)}:{self.art}")
        Image.new("RGB", (1280, 640)).save(self.art)
        limit = next(p.limit for p in places.load_places() if p.file == share.FILE)
        self.art.write_bytes(self.art.read_bytes().ljust(limit, b"\0"))
        self.refused("limit", f"goenvoy={self.digest(self.art)}:{self.art}")

    def test_malformed_supply_is_refused(self):
        """only a full lower-case hash and one table cell for the path"""
        digest = "a" * 64
        for value in ("", "path", digest, digest + ":", digest[:-1] + ":a", digest.upper() + ":a", "g" * 64 + ":a"):
            with self.subTest(value=value):
                self.refused("PROJECT=SHA256:PATH", f"goenvoy={value}")
        self.refused("PROJECT=SHA256:PATH", f"={digest}:a")
        for mark in ("|", "\n", "\r", "\u2028"):
            with self.subTest(mark=mark):
                self.refused("PROJECT=SHA256:PATH", f"goenvoy={digest}:a{mark}b")

    def test_default_list_names_what_it_left_out(self):
        """leave out the crane and keep the companion plugin"""
        plugin = self.out / "plugin-snatcharr"
        plugin.mkdir()
        Image.new("RGB", (1280, 640)).save(plugin / "github-social.png")
        with mock.patch.object(kit, "PROJECTS", ("SnatchArr", "plugin-snatcharr")):
            for command in ("share", "share-check"):
                with self.subTest(command=command), contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(kit.main([command, str(self.out)]), 0)
                    self.assertIn("SnatchArr: left out", output.getvalue())
                    self.assertIn(self.replacement, output.getvalue())
                    table = (self.out / "share.md").read_text("utf-8")
                    self.assertNotIn("SnatchArr", table)
                    self.assertIn("plugin-snatcharr", table)

    def run_kit(self, command, *names):
        """exit code of one command on the two projects"""
        return quiet(kit.main, [command, str(self.out), *(names or ("vidiko", "goenvoy"))])

    def test_list_names_the_repository_and_reads_back(self):
        """an organisation is shown by its .github repository"""
        self.assertEqual(self.run_kit("share"), 0)
        text = (self.out / "share.md").read_text("utf-8")
        self.assertIn("| vidiko/.github | vidiko/github-social.png | ", text)
        self.assertIn("| plurano/goenvoy | goenvoy/github-social.png | ", text)
        self.assertEqual(self.run_kit("share-check"), 0)

    def test_changed_picture_is_refused(self):
        """a picture built again after the list was written"""
        self.run_kit("share")
        Image.new("RGB", (1280, 640), "red").save(self.out / "goenvoy" / "github-social.png")
        self.assertEqual(self.run_kit("share-check"), 1)

    def test_missing_extra_and_double_rows_are_refused(self):
        """the list holds exactly the projects asked for"""
        self.assertEqual(self.run_kit("share-check"), 1)
        self.run_kit("share", "vidiko")
        self.assertEqual(self.run_kit("share-check"), 1)
        self.run_kit("share")
        self.assertEqual(self.run_kit("share-check", "vidiko"), 1)
        path = self.out / "share.md"
        path.write_text(path.read_text("utf-8") + path.read_text("utf-8").splitlines()[-1] + "\n", "utf-8")
        self.assertEqual(self.run_kit("share-check"), 1)

    def test_project_named_twice_is_refused(self):
        """the same picture would be on the list two times"""
        self.assertEqual(self.run_kit("share", "vidiko", "vidiko"), 1)
        self.assertFalse((self.out / "share.md").exists())
        self.run_kit("share", "vidiko")
        self.assertEqual(self.run_kit("share-check", "vidiko", "vidiko"), 1)
        supplied = f"vidiko={self.digest(self.art)}:{self.art}"
        self.refused("twice", "vidiko", supplied)
        self.refused("twice", supplied, "vidiko")
        self.refused("twice", supplied, f"vidiko={'0' * 64}:{self.art}")

    def test_wrong_size_and_missing_picture_are_refused(self):
        """nothing gets on the list that GitHub would not take"""
        Image.new("RGB", (640, 320)).save(self.out / "goenvoy" / "github-social.png")
        self.assertEqual(self.run_kit("share"), 1)
        (self.out / "goenvoy" / "github-social.png").unlink()
        self.assertEqual(self.run_kit("share"), 1)

    @asks
    def test_every_repository_answers_under_its_present_name(self):
        """asks GitHub: a former owner answers with a redirect and is refused"""
        names = {share.repository(kit.load_project(name)) for name in kit.PROJECTS}
        for repo in sorted(names):
            with self.subTest(repository=repo):
                share.check_live(repo)
        with self.assertRaisesRegex(LookError, "answers 301"):
            share.check_live("golusoris/goenvoy")

    def test_project_can_name_its_repository(self):
        """a personal account has its page in the repository of the same name"""
        self.assertEqual(share.repository(kit.load_project("lusoris")), "lusoris/lusoris")
        p = copy.copy(kit.load_project("vidiko"))
        p.repo = "vidiko/vidiko"
        self.assertEqual(share.repository(p), "vidiko/vidiko")

    def test_project_without_owner_is_refused(self):
        """a new project file that forgot its owner"""
        p = copy.copy(kit.load_project("goenvoy"))
        p.org = ""
        with self.assertRaisesRegex(LookError, "no owner"):
            share.repository(p)


if __name__ == "__main__":
    unittest.main()
