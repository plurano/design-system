# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow==13.0.0"]
# ///
"""Tests of the frame: uv run tools/look/test_frame.py"""

import contextlib
import io
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import frame
from PIL import Image

PLACEHOLDER = frame.HERE / "placeholder.toml"
ART = {"palette": {"a": "#ff0000"}, "mark": "aa\naa", "scene": "a.\n.a"}


def quiet(call, *args):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return call(*args)


class Table(unittest.TestCase):
    def setUp(self):
        self.places = {p.id: p for p in frame.load_places()}

    def test_page_matches_the_table(self):
        self.assertEqual(frame.TABLE.read_text("utf-8"), frame.table_text(list(self.places.values())))

    def test_safe_box_on_covered_box_is_refused(self):
        p = self.places["discord-invite"]
        frame.check_place(replace(p, safe=[[600, 200, 80, 680]]))
        with self.assertRaisesRegex(frame.FrameError, "covered"):
            frame.check_place(replace(p, safe=[[600, 200, 81, 680]]))

    def test_safe_box_outside_the_crop_is_refused(self):
        with self.assertRaisesRegex(frame.FrameError, "crop"):
            frame.check_place(replace(self.places["github-avatar"], safe=[[60, 60, 380, 380]]))

    def test_safe_box_outside_the_picture_is_refused(self):
        p = self.places["post"]
        frame.check_place(replace(p, safe=[[0, 0, 1200, 1200]]))
        with self.assertRaisesRegex(frame.FrameError, "picture"):
            frame.check_place(replace(p, safe=[[0, 0, 1201, 1200]]))

    def test_place_without_source_is_refused(self):
        with self.assertRaisesRegex(frame.FrameError, "source"):
            frame.check_place(replace(self.places["post"], source=""))


class Art(unittest.TestCase):
    def test_enlargement_is_whole_and_sharp(self):
        image = frame.GridArt(ART).fit("mark", 7, 9)
        self.assertEqual(image.size, (6, 6))
        self.assertEqual(image.getcolors(), [(36, (255, 0, 0, 255))])

    def test_grid_larger_than_the_box_is_refused(self):
        with self.assertRaisesRegex(frame.FrameError, "fit"):
            frame.GridArt(ART).fit("mark", 1, 9)

    def test_uneven_rows_and_unknown_colours_are_refused(self):
        for mark in ("aa\na", "ab\naa", ""):
            with self.subTest(mark=mark), self.assertRaises(frame.FrameError):
                frame.GridArt({**ART, "mark": mark})


class Build(unittest.TestCase):
    def test_every_place_has_its_exact_size(self):
        expected = {frame.file_name(p, t): tuple(p.size) for p in frame.load_places() for t in p.themes}
        found = {}
        with tempfile.TemporaryDirectory() as tmp:
            count = quiet(frame.build, PLACEHOLDER, tmp)
            for path in Path(tmp).glob("*.png"):
                with Image.open(path) as image:
                    found[path.name] = image.size
        found.pop("sheet.png")
        self.assertEqual(found, expected)
        self.assertEqual(count, len(expected))

    def test_everything_drawn_stays_in_the_safe_boxes(self):
        project = frame.load_project(PLACEHOLDER)
        for place, theme in [(p, t) for p in frame.load_places() for t in p.themes]:
            with self.subTest(place=place.id, theme=theme):
                image = frame.compose(place, project, theme)
                ground = image.getpixel((0, 0))
                self.assertGreater(len(image.getcolors(1 << 20)), 1)
                for x, y, w, h in place.safe:
                    image.paste(ground, (x, y, x + w, y + h))
                self.assertEqual(len(image.getcolors(1 << 20)), 1)

    def test_file_at_the_limit_is_refused(self):
        place = replace(frame.load_places()[0], size=[8, 8], limit=1)
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(frame.FrameError, "limit"):
            frame.write_checked(Image.new("RGB", (8, 8)), Path(tmp) / "a.png", place)

    def test_name_that_cannot_fit_is_refused(self):
        with self.assertRaisesRegex(frame.FrameError, "does not fit"):
            frame.fit_font("a very long project name", 40, 40)

    def test_exit_codes(self):
        self.assertEqual(quiet(frame.main, []), 2)
        self.assertEqual(quiet(frame.main, ["build", "missing.toml", "out"]), 1)


if __name__ == "__main__":
    unittest.main()
