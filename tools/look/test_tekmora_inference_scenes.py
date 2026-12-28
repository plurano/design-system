# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.69.1", "pillow==13.0.0"]
# ///
"""Registration, art and output checks for Tekmora product kits."""

import copy
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

from PIL import ImageColor

import eras
import kit
import marks
import places
import shapes
import share
from eras import LookError
from test_tekmora_scenes import (
    SVG_NS,
    check_tekmora_project,
    far_sky_colour,
    with_far_rows,
    with_ground_gap,
    with_prop_rows,
    with_raised_far,
)

PRODUCT_SCENES = (
    ("qdo", "qdo", "hopper"),
    ("gateway", "gateway", "vault"),
    ("xevisor", "XeVisor", "visor"),
    ("actasig", "ActaSig", "seal"),
    ("nodavia", "Nodavia", "chart"),
)
MIN_ERA_SHADES = (4, 8, 8)
MIN_SILHOUETTE_DIFF = 0.22


def is_visible_far_cell(p, era, far_sp, row_idx, ch):
    """True when a far sprite cell is opaque and distinct from the era sky behind that row."""
    return ch != "." and far_sp.pal[ch] != far_sky_colour(p, era, -far_sp.h + row_idx)


def horizon_top(p, era, far_sp, col):
    """Visible non-sky height of one column in a far horizon sprite."""
    hits = [idx for idx, row in enumerate(far_sp.rows) if is_visible_far_cell(p, era, far_sp, idx, row[col])]
    return far_sp.h - hits[0] if hits else 0


def check_far_horizon(p, era):
    """Require visible non-sky horizon ridge, hole-free foot and <=1 cell wrap step in one pixel era."""
    far = p.sp("far", era)
    if not all(is_visible_far_cell(p, era, far, far.h - 1, ch) for ch in far.rows[-1]):
        raise LookError(f"{p.name}: far era {era} has a sky hole at the horizon foot")
    for col in range(far.w):
        opaque = [idx for idx, row in enumerate(far.rows) if row[col] != "."]
        if opaque and not is_visible_far_cell(p, era, far, opaque[0], far.rows[opaque[0]][col]):
            raise LookError(f"{p.name}: far era {era} terrain colour matches sky at col {col}")
    if era > 0:
        sky_hits = [
            (idx, col)
            for idx, row in enumerate(far.rows)
            for col, ch in enumerate(row)
            if ch != "." and not is_visible_far_cell(p, era, far, idx, ch)
        ]
        if sky_hits:
            row_idx, col = sky_hits[0]
            raise LookError(f"{p.name}: far era {era} terrain colour matches sky at ({row_idx}, {col})")
    if abs(horizon_top(p, era, far, 0) - horizon_top(p, era, far, far.w - 1)) > 1:
        raise LookError(f"{p.name}: far era {era} terrain disconnects across wrap seam")
    return [horizon_top(p, era, far, col) for col in range(far.w)]


def check_era_detail_and_horizon(p, hero_name):
    """Require multi-shade hero detail and matching visible non-sky horizons across all pixel eras."""
    profiles = []
    for era, min_shades in enumerate(MIN_ERA_SHADES):
        hero = p.sp(hero_name, era)
        used = {hero.pal[ch] for row in hero.rows for ch in row if ch != "."}
        if len(used) < min_shades:
            raise LookError(f"{p.name}: {hero_name} era {era} sprite detail dropped to {len(used)} shades")
        profiles.append(check_far_horizon(p, era))
    for era in (1, 2):
        if profiles[era] != profiles[0]:
            raise LookError(f"{p.name}: far era {era} visible horizon diverges from era 0")


def check_prop_outlines(p):
    """Require every non-empty row of every foreground prop to close left and right with its darkest outline."""
    prop_names = sorted({name for _, name, _ in (*p.items, *p.more)})
    for prop in prop_names:
        for era in range(3):
            sp = p.sp(prop, era)
            used = {sp.pal[ch] for row in sp.rows for ch in row if ch != "."}
            darkest = min(used, key=lambda col: kit.light(ImageColor.getrgb(col)))
            for row_idx, row in enumerate(sp.rows):
                opaque = [sp.pal[ch] for ch in row if ch != "."]
                if opaque and (opaque[0] != darkest or opaque[-1] != darkest):
                    raise LookError(f"{p.name}/{prop} era {era} row {row_idx}: missing dark lateral outline")


def check_mark_grounded(p):
    """Require 16px, 32px and vector 32+ marks to seat on ground and close structural lateral outlines."""
    rows16, pal16 = marks.read(p.name, 16)
    if not any(pal16[ch][2] == 1 for ch in rows16[12]):
        raise LookError(f"{p.name}: mark16.map floats above ground row 13")
    rows32, pal32 = marks.read(p.name, 32)
    if not any(pal32[ch][2] == 1 for ch in rows32[marks.GROUND]):
        raise LookError(f"{p.name}: mark32.map floats above ground row {marks.GROUND + 1}")
    if p.name == "gateway":
        for row_idx in range(marks.GROUND + 1):
            if row_idx in (14, 15, 16):
                continue
            runs = [run for run in re.split(r"[nlez]+", rows32[row_idx]) if run]
            if any(run[0] != "k" or run[-1] != "k" for run in runs):
                raise LookError(f"{p.name}: mark32.map row {row_idx} omits dark lateral outline")
    defs, body = p.sign()
    root = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{body}</svg>')
    foot = max((float(el.attrib["y"]) + float(el.attrib["height"]) for el in root.iter(f"{SVG_NS}rect")), default=0.0)
    if not 23.8 <= foot <= 24.8:
        raise LookError(f"{p.name}: vector sign() base ends at y={foot:g}, expected grounded on y=24")


def check_avatar_silhouettes_distinct(slug_a, slug_b, min_diff=MIN_SILHOUETTE_DIFF):
    """Require 16px and 32px monochrome avatar silhouettes to differ by at least min_diff."""
    for size in marks.SMALL:
        one_a = marks.one(slug_a, size, marks.INK)
        one_b = marks.one(slug_b, size, marks.INK)
        diff = sum(
            bool(one_a[r][c]) != bool(one_b[r][c]) for r in range(size) for c in range(size)
        ) / (size * size)
        if diff < min_diff:
            raise LookError(f"{slug_a}/{slug_b}: {size}px avatar silhouette diff {diff:.2f} < {min_diff:.2f}")


def with_flat_hero(p, hero_name):
    """Return a shallow copy of project p whose 8-bit hero sprite collapses to one flat shade."""
    flat_proj, load_sp = copy.copy(p), p.sp

    def sp(name, era):
        """Collapse 8-bit hero palette letters to one shade."""
        part = load_sp(name, era)
        if name != hero_name or era != 1:
            return part
        keys = sorted({ch for row in part.rows for ch in row if ch != "."})
        keep = keys[0]
        collapsed = copy.copy(part)
        collapsed.rows = ["".join("." if ch == "." else keep for ch in row) for row in part.rows]
        return collapsed

    flat_proj.sp = sp
    return flat_proj


def check_registration(p, slug, display_name):
    """Keep the repository slug separate from the lettering on the hero."""
    if p.name != slug or share.repository(p) != f"tekmora/{slug}":
        raise LookError(f"{slug}: wrong repository registration")
    if (p.lines or (p.name,)) != (display_name,):
        raise LookError(f"{slug}: expected lettering {display_name}")


def check_sign_set(signs):
    """Require each size, crop and one-colour variant, including the platform-specific signs."""
    suffixes = ("", "-round", *(f"-one-colour-on-{theme}" for theme, _ in marks.THEMES))
    expected = {f"{size}{suffix}" for size in marks.SMALL + marks.LARGE for suffix in suffixes}
    expected.update(marks.PLAIN)
    expected.add(marks.MASKABLE[0])
    missing = expected.difference(signs)
    if missing:
        raise LookError(f"missing signs: {sorted(missing)}")


class TekmoraInferenceScenesTest(unittest.TestCase):
    """Positive, negative and boundary verification for the Tekmora product scenes."""

    @classmethod
    def setUpClass(cls):
        """Load places.toml once for the focused suite."""
        cls.table = places.load_places()

    def test_exact_slugs_captions_and_distinct_silhouettes(self):
        """Check exact slugs, display names, distinct palettes, grounded marks and clean seams."""
        seen_accents, seen_inks, seen_tags = set(), set(), set()
        for slug, display_name, hero_name in PRODUCT_SCENES:
            self.assertIn(slug, kit.PROJECTS)
            p = kit.load_project(slug)
            check_registration(p, slug, display_name)
            with self.subTest(project=slug, check="project"):
                check_tekmora_project(p, self.table)
            with self.subTest(project=slug, check="horizon"):
                check_era_detail_and_horizon(p, hero_name)
            with self.subTest(project=slug, check="prop_outlines"):
                check_prop_outlines(p)
            with self.subTest(project=slug, check="mark_grounded"):
                check_mark_grounded(p)
            seen_accents.add(p.accent)
            seen_inks.add(p.ink)
            seen_tags.add(p.tag)
        self.assertEqual(len(seen_accents), len(PRODUCT_SCENES))
        self.assertEqual(len(seen_inks), len(PRODUCT_SCENES))
        self.assertEqual(len(seen_tags), len(PRODUCT_SCENES))
        check_avatar_silhouettes_distinct("qdo", "gateway")

    def test_shapes_and_marks_pass_palette_contrast_and_fill_checks(self):
        """All 16 shapes pass retro palette and WCAG text clearance; square and maskable marks fill edges."""
        filled_signs = (*marks.PLAIN, marks.MASKABLE[0])
        with tempfile.TemporaryDirectory() as tmp:
            icon_path = Path(tmp) / "mark.png"
            for slug, _, _ in PRODUCT_SCENES:
                p = kit.load_project(slug)
                rendered_signs = marks.files(p)
                check_sign_set(rendered_signs)
                for sign_name in filled_signs:
                    with self.subTest(project=slug, sign=sign_name):
                        icon_path.write_bytes(kit.render(rendered_signs[sign_name]))
                        kit.check_filled(icon_path)
                for shape_name in shapes.SHAPES:
                    with self.subTest(project=slug, shape=shape_name):
                        ground = kit.scene(p, shape_name)
                        kit.check_old_side(p, shape_name, ground)
                        kit.check_text_clear(p, shape_name, ground)

    def test_planted_misregistration_and_incomplete_sign_sets(self):
        """Reject a swapped owner, lost display case and missing small, large or maskable outputs."""
        misplaced = copy.copy(kit.load_project("xevisor"))
        misplaced.org = "plurano"
        with self.assertRaisesRegex(LookError, "wrong repository"):
            check_registration(misplaced, "xevisor", "XeVisor")
        unlabelled = copy.copy(kit.load_project("actasig"))
        unlabelled.lines = ()
        with self.assertRaisesRegex(LookError, "expected lettering ActaSig"):
            check_registration(unlabelled, "actasig", "ActaSig")
        signs = marks.files(kit.load_project("nodavia"))
        for name in ("16", "32-round", "512-one-colour-on-dark", "github-500", marks.MASKABLE[0]):
            with self.subTest(missing=name), self.assertRaisesRegex(LookError, f"missing signs: .*{name}"):
                check_sign_set(signs.keys() - {name})

    def test_planted_far_sky_collisions_and_wrap_seams_across_all_pixel_eras(self):
        """Sky-coloured far terrain, horizon foot holes, wrap-seam cliffs and cross-era steps fail in eras 0..2."""
        gw_proj = kit.load_project("gateway")
        qdo_proj = kit.load_project("qdo")

        far0 = gw_proj.sp("far", 0)
        sky0_rows = [*far0.rows[:3], far0.rows[3].replace("2", "3"), *far0.rows[4:]]
        with self.assertRaisesRegex(LookError, "far era 0 terrain colour matches sky"):
            check_far_horizon(with_far_rows(gw_proj, 0, sky0_rows), 0)

        far1 = qdo_proj.sp("far", 1)
        sky1_pal = {**far1.pal, "h": eras.NES[qdo_proj.sky8]}
        with self.assertRaisesRegex(LookError, "far era 1 terrain colour matches sky"):
            check_far_horizon(with_far_rows(qdo_proj, 1, far1.rows, sky1_pal), 1)

        far2 = gw_proj.sp("far", 2)
        sky2_pal = {**far2.pal, "f": far_sky_colour(gw_proj, 2, -far2.h + 3)}
        with self.assertRaisesRegex(LookError, "far era 2 terrain colour matches sky"):
            check_far_horizon(with_far_rows(gw_proj, 2, far2.rows, sky2_pal), 2)

        for era in range(3):
            far_sp = gw_proj.sp("far", era)
            holed_rows = [*far_sp.rows[:-1], "." + far_sp.rows[-1][1:]]
            with self.assertRaisesRegex(LookError, rf"far era {era} has a sky hole"):
                check_far_horizon(with_far_rows(gw_proj, era, holed_rows), era)

            seam_rows = [r[:-1] + "." if idx in (3, 4, 5) else r for idx, r in enumerate(far_sp.rows)]
            with self.assertRaisesRegex(LookError, rf"far era {era} terrain disconnects across wrap seam"):
                check_far_horizon(with_far_rows(gw_proj, era, seam_rows), era)

        stepped_era2 = ["." * far2.w, *far2.rows[1:3], "f" * far2.w, *far2.rows[4:]]
        patched_step = with_far_rows(
            with_far_rows(gw_proj, 1, gw_proj.sp("far", 2).rows, gw_proj.sp("far", 2).pal),
            2,
            stepped_era2,
        )
        with self.assertRaisesRegex(LookError, "far era 2 visible horizon diverges from era 0"):
            check_era_detail_and_horizon(patched_step, "vault")

    def test_planted_negative_cases_are_refused(self):
        """Planted clipped outlines across eras 0..2, ungrounded marks, flat sprites and crop cuts fail closed."""
        qdo_proj = kit.load_project("qdo")
        gw_proj = kit.load_project("gateway")

        for era in range(3):
            ledger = gw_proj.sp("ledger", era)
            fill_ch = "2" if era == 0 else "C"
            clipped = [ledger.rows[0], ledger.rows[1][:-1] + fill_ch, *ledger.rows[2:]]
            with self.assertRaisesRegex(LookError, rf"gateway/ledger era {era} row 1: missing dark lateral outline"):
                check_prop_outlines(with_prop_rows(gw_proj, "ledger", era, clipped))

        with self.assertRaisesRegex(LookError, "sprite detail"):
            check_era_detail_and_horizon(with_flat_hero(gw_proj, "vault"), "vault")

        qdo_m16 = marks.read("qdo", 16)
        with mock.patch.object(marks, "read", return_value=qdo_m16):
            with self.assertRaisesRegex(LookError, "avatar silhouette"):
                check_avatar_silhouettes_distinct("qdo", "gateway")

        with self.assertRaisesRegex(LookError, "transparent gap"):
            check_tekmora_project(with_ground_gap(qdo_proj), self.table)

        with self.assertRaisesRegex(LookError, "far background rises"):
            check_tekmora_project(with_raised_far(gw_proj, 12), self.table)

        rows32, pal32 = marks.read("gateway", 32)
        floating_rows32 = [*rows32[: marks.GROUND], "l" * 32, *rows32[marks.GROUND + 1 :]]
        with mock.patch.object(marks, "read", side_effect=[(marks.read("gateway", 16)), (floating_rows32, pal32)]):
            with self.assertRaisesRegex(LookError, "mark32.map floats above ground"):
                check_mark_grounded(gw_proj)

        grounded_rows32 = [*rows32[: marks.GROUND], "l" * 4 + "k" * 7 + "l" * 10 + "k" * 7 + "l" * 4, *rows32[24:]]
        bad_row8 = grounded_rows32[8][:17] + "n" + grounded_rows32[8][18:]
        unoutlined_stem = [*grounded_rows32[:8], bad_row8, *grounded_rows32[9:]]
        with mock.patch.object(marks, "read", side_effect=[(marks.read("gateway", 16)), (unoutlined_stem, pal32)]):
            with self.assertRaisesRegex(LookError, "mark32.map row 8 omits dark lateral outline"):
                check_mark_grounded(gw_proj)

        floating_vec = copy.copy(qdo_proj)
        floating_vec.sign = lambda: ("", '<rect x="9" y="16" width="14" height="7" fill="#fff"/>')
        qdo_rows32, qdo_pal32 = marks.read("qdo", 32)
        seated_qdo32 = [*qdo_rows32[: marks.GROUND], "l" * 9 + "k" * 14 + "l" * 9, *qdo_rows32[marks.GROUND + 1 :]]
        with mock.patch.object(marks, "read", side_effect=[(marks.read("qdo", 16)), (seated_qdo32, qdo_pal32)]):
            with self.assertRaisesRegex(LookError, r"vector sign\(\) base ends at y=23"):
                check_mark_grounded(floating_vec)

        with mock.patch.object(marks, "read", return_value=(["k" + rows32[0][1:], *rows32[1:]], pal32)):
            with self.assertRaisesRegex(LookError, "the circle cuts the sign"):
                marks.check_sign("gateway", next(p for p in self.table if p.id == "discord-icon"))


if __name__ == "__main__":
    unittest.main()
