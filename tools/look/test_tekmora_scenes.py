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
import xml.etree.ElementTree as ET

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
SKY16_CUTS = (-58, -48, -39, -31, -24, -17)
SVG_NS = "{http://www.w3.org/2000/svg}"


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


def with_far_rows(p, target_era, rows, pal=None):
    """Return a shallow copy of project p overriding its far sprite in one pixel era."""
    patched_proj, load_sp = copy.copy(p), p.sp

    def sp(name, era):
        """Return the patched far sprite in target_era and original sprites elsewhere."""
        part = load_sp(name, era)
        if name != "far" or era != target_era:
            return part
        return eras.Sprite(rows, pal or part.pal)

    patched_proj.sp = sp
    return patched_proj


def with_prop_rows(p, prop_name, target_era, rows, pal=None):
    """Return a shallow copy of project p overriding one foreground prop sprite in target_era."""
    patched_proj, load_sp = copy.copy(p), p.sp

    def sp(name, era):
        """Return the patched prop sprite in target_era and original sprites elsewhere."""
        part = load_sp(name, era)
        if name != prop_name or era != target_era:
            return part
        return eras.Sprite(rows, pal or part.pal)

    patched_proj.sp = sp
    return patched_proj


def far_sky_colour(p, era, world_y):
    """Background sky colour rendered behind a far cell at world_y in the given pixel era."""
    if era == 0:
        return eras.DMG["3"]
    if era == 1:
        return eras.NES[p.sky8]
    band = sum(world_y >= cut for cut in SKY16_CUTS)
    return eras.snes(p.sky16[band])


def ground_reachable(solid):
    """Return all (row, col) coordinates 4-connected (with horizontal wrap) to the bottom ground row."""
    h, w = len(solid), len(solid[0])
    seen = {(h - 1, col) for col in range(w) if solid[h - 1][col]}
    queue = sorted(seen)
    for idx in range(h * w):
        if idx >= len(queue):
            break
        r, c = queue[idx]
        neighbors = ((r - 1, c), (r + 1, c), (r, (c - 1) % w), (r, (c + 1) % w))
        for nr, nc in neighbors:
            if 0 <= nr < h and solid[nr][nc] and (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append((nr, nc))
    return seen


def check_far_connected(p):
    """Permit sky-only rows before terrain starts; require all terrain silhouettes to connect through ground."""
    for era in range(3):
        sp = p.sp("far", era)
        solid = [
            [ch != "." and sp.pal[ch] != far_sky_colour(p, era, -sp.h + j) for ch in row]
            for j, row in enumerate(sp.rows)
        ]
        active_rows = [j for j, row in enumerate(solid) if any(row)]
        if not active_rows:
            raise LookError(f"{p.name}: far era {era} has no non-sky terrain")
        first = active_rows[0]
        for j in range(first, sp.h):
            if not any(solid[j]):
                raise LookError(f"{p.name}: far era {era} row {j} is sky-only below terrain start {first}")
        reachable = ground_reachable(solid)
        floating = [(j, i) for j in range(first, sp.h) for i in range(sp.w) if solid[j][i] and (j, i) not in reachable]
        if floating:
            raise LookError(f"{p.name}: far era {era} silhouette floats disconnected from ground at {floating[0]}")


def is_collapsed_outline_row(row, pal, darkest):
    """True when a row has at least four opaque cells and every opaque cell uses the darkest outline colour."""
    opaque = [pal[ch] for ch in row if ch != "."]
    return len(opaque) >= 4 and all(col == darkest for col in opaque)


def prop_sprites(p):
    """Yield (prop, era, sprite, used_colours) for every distinct foreground prop across pixel eras 0..2."""
    for prop in sorted({name for _, name, _ in (*p.items, *p.more)}):
        for era in range(3):
            sp = p.sp(prop, era)
            used = {sp.pal[ch] for row in sp.rows for ch in row if ch != "."}
            yield prop, era, sp, used


def check_prop_shading(p):
    """Every foreground prop sprite in all pixel eras must have multi-tone interior shading without collapsed caps."""
    for prop, era, sp, used in prop_sprites(p):
        if len(used) < 3:
            raise LookError(f"{p.name}/{prop} era {era}: expected >=3 shaded colours, got {len(used)}")
        darkest = min(used, key=lambda col: kit.light(ImageColor.getrgb(col)))
        flags = [is_collapsed_outline_row(row, sp.pal, darkest) for row in sp.rows]
        if any(a and b for a, b in zip(flags, flags[1:])):
            raise LookError(f"{p.name}/{prop} era {era}: consecutive outline-only rows indicate stroke collapse")


def check_mark16_detail(p):
    """Every 16x16 mark must render multi-tone interior shading in both 4-shade and 16-bit colour."""
    rows, pal = marks.read(p.name, 16)
    ink_shades = {pal[ch][0] for row in rows for ch in row if pal[ch][2]}
    ink_colours = {pal[ch][1] for row in rows for ch in row if pal[ch][2]}
    if len(ink_shades) < 2 or len(ink_colours) < 3:
        raise LookError(
            f"{p.name}: mark16.map lacks interior shading ({len(ink_shades)} shades, {len(ink_colours)} colours)"
        )


def check_aegis_beams(svg_text):
    """Westward and eastward lighthouse beams must use distinct opposing horizontal gradients."""
    root = ET.fromstring(svg_text)
    grads = {
        el.attrib["id"]: (el.attrib.get("x1", "0"), el.attrib.get("x2", "0"))
        for el in root.iter(f"{SVG_NS}linearGradient")
    }
    beam_fills = {
        el.attrib["d"]: el.attrib.get("fill", "")
        for el in root.iter(f"{SVG_NS}path")
        if "-51.5" in el.attrib.get("d", "")
    }
    west_beam = "M87-51.5L63-46.5v5.5l24-8.5z"
    east_beam = "M101-51.5L124-56.2v10.5l-23-4.2z"
    if west_beam not in beam_fills or east_beam not in beam_fills:
        raise LookError("Aegis-OS: expected separate westward and eastward lighthouse beam paths")
    west_id = beam_fills[west_beam].removeprefix("url(#").removesuffix(")")
    east_id = beam_fills[east_beam].removeprefix("url(#").removesuffix(")")
    if west_id == east_id or grads.get(west_id) != ("1", "0") or grads.get(east_id) != ("0", "1"):
        raise LookError(f"Aegis-OS: opposing horizontal beam gradients required, got {west_id}/{east_id}")


def check_ground_opaque(p):
    """Every cell of the 12-row ground tile in all three pixel eras must be opaque."""
    for era in range(3):
        sp = p.sp("ground", era)
        if sp.h != 12:
            raise LookError(f"{p.name}: ground era {era} has height {sp.h}, expected 12")
        if any("." in row for row in sp.rows):
            raise LookError(f"{p.name}: ground era {era} has a transparent gap")


def check_tekmora_identity(p):
    """Validate Tekmora repository ownership, copy fields and sky contrast against text ink."""
    expected_repo = f"tekmora/{p.name}"
    actual_repo = share.repository(p)
    if p.org != "tekmora" or actual_repo != expected_repo:
        got = actual_repo if actual_repo != expected_repo else f"org={p.org} (repo={actual_repo})"
        raise LookError(f"{p.name}: expected {expected_repo}, got {got}")
    if not p.tag or not p.says:
        raise LookError(f"{p.name}: missing tagline or description")
    ink_rgb = ImageColor.getrgb(p.ink)
    for tone in p.sky16:
        eras.snes(tone)
    for tone in (eras.DMG["3"], eras.NES[p.sky8], *p.sky16, *p.sky):
        if kit.contrast(ImageColor.getrgb(tone), ink_rgb) < kit.CONTRAST:
            raise LookError(f"{p.name}: sky tone {tone} fails contrast against ink {p.ink}")


def check_tekmora_shapes(p):
    """Validate far horizon clearance, hero unclipped width, SVG ids and glyph bounds across all shapes."""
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


def check_tekmora_project(p, table):
    """Validate Tekmora ownership, sky contrast, ground, far continuity, prop/mark shading, safe boxes and SVG ids."""
    check_tekmora_identity(p)
    check_ground_opaque(p)
    check_far_connected(p)
    check_prop_shading(p)
    check_mark16_detail(p)
    check_tekmora_shapes(p)
    for sign_svg in marks.files(p).values():
        kit.check_ids(sign_svg)
    for place in table:
        if place.file in shapes.SHAPES:
            places.check_text(place, shapes.words(p, shapes.SHAPES[place.file])[1])
        else:
            marks.check_sign(p.name, place)


def check_shapes_and_marks(case, slugs, check_signs=None):
    """Verify filled square/maskable marks, retro palette and WCAG text clearance across all shapes for slugs."""
    filled_signs = (*marks.PLAIN, marks.MASKABLE[0])
    with tempfile.TemporaryDirectory() as tmp:
        icon_path = Path(tmp) / "mark.png"
        for slug in slugs:
            p = kit.load_project(slug)
            rendered_signs = marks.files(p)
            if check_signs is not None:
                check_signs(rendered_signs)
            for sign_name in filled_signs:
                with case.subTest(project=slug, sign=sign_name):
                    icon_path.write_bytes(kit.render(rendered_signs[sign_name]))
                    kit.check_filled(icon_path)
            for shape_name in shapes.SHAPES:
                with case.subTest(project=slug, shape=shape_name):
                    ground = kit.scene(p, shape_name)
                    kit.check_old_side(p, shape_name, ground)
                    kit.check_text_clear(p, shape_name, ground)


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
        check_shapes_and_marks(self, TEKMORA_SCENES)

    def test_far_ground_continuity_permits_leading_sky_and_refuses_floating_silhouettes(self):
        """Leading sky-only rows pass; sky-coloured gaps below terrain start or floating islands fail closed."""
        aegis = kit.load_project("Aegis-OS")
        leading_sky = [
            "." * 96,
            "3" * 96,
            "." * 20 + "2" * 24 + "." * 52,
            "2" * 96,
            "2" * 96,
        ]
        check_far_connected(with_far_rows(aegis, 0, leading_sky))

        imago = kit.load_project("imago")
        bottom_sky_gap = ["." * 12 + "2" * 30 + "." * 54, "2" * 96, "3" * 96, "3" * 96]
        with self.assertRaisesRegex(LookError, "sky-only below terrain start"):
            check_far_connected(with_far_rows(imago, 0, bottom_sky_gap))

        nucleus = kit.load_project("nucleus")
        era1_sky_gap = ["." * 10 + "f" * 20 + "." * 66, "a" * 96, "f" * 96]
        with self.assertRaisesRegex(LookError, "sky-only below terrain start"):
            check_far_connected(with_far_rows(nucleus, 1, era1_sky_gap, {"a": eras.NES[nucleus.sky8], "f": "#797eff"}))

        floating_island = [
            "2" * 16 + "." * 32 + "2" * 16 + "." * 32,
            "2" * 16 + "3" * 80,
            "2" * 16 + "3" * 80,
        ]
        with self.assertRaisesRegex(LookError, "floats disconnected from ground"):
            check_far_connected(with_far_rows(aegis, 0, floating_island))

        with self.assertRaisesRegex(LookError, "no non-sky terrain"):
            check_far_connected(with_far_rows(aegis, 0, ["." * 96, "3" * 96]))

    def test_repaired_beams_composite_seam_and_bastion_arch_water(self):
        """Lighthouse beams fade outward in opposing directions; nucleus plinth spans x=16; bastion arch water is clean."""
        aegis = kit.load_project("Aegis-OS")
        check_aegis_beams(shapes.draw(aegis, "readme", text=False).svg)

        for era in range(3):
            bastion = aegis.sp("bastion", era)
            self.assertTrue(all(ch != "." for ch in bastion.rows[59][54:61]))
            self.assertEqual(bastion.rows[60][54:61], "." * 7)
            self.assertEqual(bastion.rows[61][54:61], "." * 7)

        nucleus = kit.load_project("nucleus")
        _, sign_body = nucleus.sign()
        self.assertIn('x="5" y="22" width="22" height="2.5"', sign_body)
        rows32, pal32 = marks.read("nucleus", 32)
        for row_idx in (22, 23, 24):
            self.assertTrue(all(pal32[rows32[row_idx][col]][2] == 1 for col in range(5, 27)))
        self.assertIn(rows32[23][15], ("Y", "B", "b"))
        self.assertEqual(rows32[25], "z" * 32)
        self.assertEqual(marks.cut(rows32, pal32, 16), [])

    def test_planted_negative_cases_are_refused(self):
        """Planted defects in ownership, repo override, sky contrast, ground opacity, far height and mark circle fail."""
        base = kit.load_project("imago")

        wrong_org = copy.copy(base)
        wrong_org.org = "plurano"
        with self.assertRaisesRegex(LookError, r"expected tekmora/imago, got plurano/imago"):
            check_tekmora_project(wrong_org, self.table)

        wrong_repo = copy.copy(base)
        wrong_repo.repo = "plurano/custom-imago"
        with self.assertRaisesRegex(LookError, r"expected tekmora/imago, got plurano/custom-imago"):
            check_tekmora_project(wrong_repo, self.table)

        mismatch_org = copy.copy(base)
        mismatch_org.org = "plurano"
        mismatch_org.repo = "tekmora/imago"
        with self.assertRaisesRegex(LookError, r"got org=plurano"):
            check_tekmora_project(mismatch_org, self.table)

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

    def test_planted_prop_mark16_and_beam_defects_are_refused(self):
        """Planted stroke-collapsed props, unshaded mark16 maps and shared single-direction beams fail closed."""
        base = kit.load_project("imago")

        collapsed_ingots = with_prop_rows(base, "ingots", 0, ["..0000000...", "..0000000..."])
        with self.assertRaisesRegex(LookError, "expected >=3 shaded colours"):
            check_prop_shading(collapsed_ingots)

        collapsed_cap = with_prop_rows(base, "lamp", 0, [".000000.", ".000000.", ".032210.", ".000000."])
        with self.assertRaisesRegex(LookError, "stroke collapse"):
            check_prop_shading(collapsed_cap)

        flat_pal = {"k": (eras.DMG["0"], "#101828", 1), "n": (eras.DMG["3"], "#78c0e8", 0)}
        with mock.patch.object(marks, "read", return_value=(["n" * 16, *["nn" + "k" * 12 + "nn"] * 15], flat_pal)):
            with self.assertRaisesRegex(LookError, "mark16.map lacks interior shading"):
                check_mark16_detail(base)

        shared_beam_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg"><defs>'
            '<linearGradient id="bm" x1="0" y1="0" x2="1" y2="0"/></defs>'
            '<path fill="url(#bm)" d="M87-51.5L63-46.5v5.5l24-8.5zM101-51.5L124-56.2v10.5l-23-4.2z"/></svg>'
        )
        with self.assertRaisesRegex(LookError, "separate westward and eastward"):
            check_aegis_beams(shared_beam_svg)


if __name__ == "__main__":
    unittest.main()
