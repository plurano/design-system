# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.69.1", "pillow==13.0.0"]
# ///
"""Focused unit tests (positive, negative and boundary) for Tekmora kits imago, nucleus and Aegis-OS."""

import copy
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
from PIL import ImageColor

import eras
import kit
import marks
import places
import shapes
import share
from eras import LookError

TEKMORA_SCENES = ("imago", "nucleus", "Aegis-OS")


def path_bounds(svg_path):
    """Exact ink bounding box of an outline path."""
    pen = BoundsPen(None)
    parse_path(svg_path, pen)
    return pen.bounds


def with_ground_gap(p):
    """Return a shallow copy of project p with one transparent cell planted in its ground sprite."""
    damaged_proj, load_sp = copy.copy(p), p.sp

    def sp(name, era):
        """Return the sprite with a transparent cell planted in the top-left of ground."""
        part = load_sp(name, era)
        if name != "ground":
            return part
        damaged = copy.copy(part)
        damaged.rows = ["." + part.rows[0][1:], *part.rows[1:]]
        return damaged

    damaged_proj.sp = sp
    return damaged_proj


def with_raised_far(p, extra_rows):
    """Return a shallow copy of project p with extra opaque rows added under its far background."""
    raised_proj, load_sp = copy.copy(p), p.sp

    def sp(name, era):
        """Return the sprite with extra solid rows appended to the far horizon."""
        part = load_sp(name, era)
        if name != "far":
            return part
        ink_ch = next(k for k in part.rows[-1] if k != ".")
        solid = part.rows[-1].replace(".", ink_ch)
        lifted = copy.copy(part)
        lifted.rows = [*part.rows, *[solid] * extra_rows]
        lifted.h = part.h + extra_rows
        return lifted

    raised_proj.sp = sp
    return raised_proj


def check_ground_opaque(p):
    """Every cell of the 12-row ground tile in all three pixel eras must be opaque."""
    for era in range(3):
        sp = p.sp("ground", era)
        if sp.h != 12:
            raise LookError(f"{p.name}: ground era {era} has height {sp.h}, expected 12")
        if any("." in row for row in sp.rows):
            raise LookError(f"{p.name}: ground era {era} has a transparent gap")


def check_tekmora_project(p, table):
    """Validate Tekmora ownership, sky contrast, opaque ground, far horizon, safe boxes and SVG ids."""
    if p.org != "tekmora" or share.repository(p) != f"tekmora/{p.name}":
        raise LookError(f"{p.name}: expected tekmora/{p.name}, got {p.org}")
    if not p.tag or not p.says:
        raise LookError(f"{p.name}: missing tagline or description")
    ink_rgb = ImageColor.getrgb(p.ink)
    for tone in p.sky16:
        eras.snes(tone)
    for tone in (eras.DMG["3"], eras.NES[p.sky8], *p.sky16, *p.sky):
        if kit.contrast(ImageColor.getrgb(tone), ink_rgb) < kit.CONTRAST:
            raise LookError(f"{p.name}: sky tone {tone} fails contrast against ink {p.ink}")
    check_ground_opaque(p)
    for shape_name, shape in shapes.SHAPES.items():
        if shapes.far_behind_text(p, shape_name) > 0:
            raise LookError(f"{p.name}/{shape_name}: far background rises into text")
        seen = shape.w // shape.side - shapes.view(p, shape_name).hx
        if seen < (p.whole or p.span[1] + 2):
            raise LookError(f"{p.name}/{shape_name}: hero clipped at right edge")
        picture = shapes.draw(p, shape_name)
        kit.check_ids(picture.svg)
        outline, (bx, by, bw, bh) = shapes.words(p, shape)
        left, top, right, bottom = path_bounds(outline)
        if min(left - bx, top - by, bx + bw - right, by + bh - bottom) < -0.1:
            raise LookError(f"{p.name}/{shape_name}: glyph ink leaves text box")
    for sign_svg in marks.files(p).values():
        kit.check_ids(sign_svg)
    for place in table:
        if place.file in shapes.SHAPES:
            places.check_text(place, shapes.words(p, shapes.SHAPES[place.file])[1])
        else:
            marks.check_sign(p.name, place)


class TekmoraScenesTest(unittest.TestCase):
    """Positive, negative and boundary verification for imago, nucleus and Aegis-OS."""

    @classmethod
    def setUpClass(cls):
        """Load the places table once for the focused suite."""
        cls.table = places.load_places()

    def test_exact_slugs_registered_and_distinct(self):
        """All three exact slugs load with distinct palettes, taglines, descriptions and compositions."""
        accents, inks, tags, heroes, signs = set(), set(), set(), set(), set()
        for slug in TEKMORA_SCENES:
            self.assertIn(slug, kit.PROJECTS)
            p = kit.load_project(slug)
            self.assertEqual(p.name, slug)
            check_tekmora_project(p, self.table)
            accents.add(p.accent)
            inks.add(p.ink)
            tags.add(p.tag)
            heroes.add(shapes.draw(p, "readme", text=False).svg)
            signs.add(p.sign()[1])
        self.assertEqual(len(accents), 3)
        self.assertEqual(len(inks), 3)
        self.assertEqual(len(tags), 3)
        self.assertEqual(len(heroes), 3)
        self.assertEqual(len(signs), 3)

    def test_all_shapes_and_marks_pass_palette_contrast_and_fill_checks(self):
        """Every shape passes retro palette and WCAG text clearance; square and maskable marks fill edges."""
        filled_signs = (*marks.PLAIN, marks.MASKABLE[0])
        with tempfile.TemporaryDirectory() as tmp:
            icon_path = Path(tmp) / "mark.png"
            for slug in TEKMORA_SCENES:
                p = kit.load_project(slug)
                rendered_signs = marks.files(p)
                for sign_name in filled_signs:
                    with self.subTest(project=slug, sign=sign_name):
                        icon_path.write_bytes(kit.render(rendered_signs[sign_name]))
                        kit.check_filled(icon_path)
                for shape_name in shapes.SHAPES:
                    with self.subTest(project=slug, shape=shape_name):
                        ground = kit.scene(p, shape_name)
                        kit.check_old_side(p, shape_name, ground)
                        kit.check_text_clear(p, shape_name, ground)

    def test_planted_negative_cases_are_refused(self):
        """Planted defects in ownership, sky contrast, ground opacity, far height and mark circle fail closed."""
        base = kit.load_project("imago")

        wrong_org = copy.copy(base)
        wrong_org.org = "plurano"
        with self.assertRaisesRegex(LookError, "tekmora/imago"):
            check_tekmora_project(wrong_org, self.table)

        dark_sky = copy.copy(base)
        dark_sky.sky = ("#122034", "#bce0ee", "#fae4c4")
        with self.assertRaisesRegex(LookError, "contrast"):
            check_tekmora_project(dark_sky, self.table)

        with self.assertRaisesRegex(LookError, "transparent gap"):
            check_tekmora_project(with_ground_gap(base), self.table)

        with self.assertRaisesRegex(LookError, "far background rises"):
            check_tekmora_project(with_raised_far(kit.load_project("Aegis-OS"), 12), self.table)

        rows, pal = marks.read("nucleus", 32)
        with mock.patch.object(marks, "read", return_value=(["k" + rows[0][1:], *rows[1:]], pal)):
            with self.assertRaisesRegex(LookError, "the circle cuts the sign"):
                marks.check_sign("nucleus", next(p for p in self.table if p.id == "discord-icon"))


if __name__ == "__main__":
    unittest.main()
