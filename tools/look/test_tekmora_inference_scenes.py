# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.69.1", "pillow==13.0.0"]
# ///
"""Focused unit tests (positive, negative and boundary) for Tekmora kits qdo and gateway."""

import copy
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import kit
import marks
import places
import shapes
import share
from eras import LookError
from test_tekmora_scenes import check_tekmora_project, with_ground_gap, with_raised_far

INFERENCE_SCENES = (("qdo", "hopper"), ("gateway", "vault"))
MIN_ERA_SHADES = (4, 8, 8)
MIN_SILHOUETTE_DIFF = 0.22


def horizon_top(far_sp, col):
    """Opaque height of one column in a far horizon sprite."""
    hits = [idx for idx, row in enumerate(far_sp.rows) if row[col] != "."]
    return far_sp.h - hits[0] if hits else 0


def check_era_detail_and_horizon(p, hero_name):
    """Require multi-shade hero detail in every pixel era and a seamless hole-free horizon."""
    for era, min_shades in enumerate(MIN_ERA_SHADES):
        hero = p.sp(hero_name, era)
        used = {hero.pal[ch] for row in hero.rows for ch in row if ch != "."}
        if len(used) < min_shades:
            raise LookError(f"{p.name}: {hero_name} era {era} sprite detail dropped to {len(used)} shades")
        far = p.sp("far", era)
        if "." in far.rows[-1]:
            raise LookError(f"{p.name}: far era {era} has a sky hole at the horizon foot")
        if abs(horizon_top(far, 0) - horizon_top(far, far.w - 1)) > 1:
            raise LookError(f"{p.name}: far era {era} terrain disconnects across wrap seam")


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


def with_far_hole(p):
    """Return a shallow copy of project p with a sky hole planted at the foot of its far sprite."""
    holed_proj, load_sp = copy.copy(p), p.sp

    def sp(name, era):
        """Return far sprite with one transparent hole planted on its lowest horizon row."""
        part = load_sp(name, era)
        if name != "far":
            return part
        damaged = copy.copy(part)
        damaged.rows = [*part.rows[:-1], "." + part.rows[-1][1:]]
        return damaged

    holed_proj.sp = sp
    return holed_proj


def with_flat_hero(p, hero_name):
    """Return a shallow copy of project p whose 8-bit hero sprite collapses to two flat shades."""
    flat_proj, load_sp = copy.copy(p), p.sp

    def sp(name, era):
        """Collapse 8-bit hero palette letters to two shades."""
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


class TekmoraInferenceScenesTest(unittest.TestCase):
    """Positive, negative and boundary verification for tekmora/qdo and tekmora/gateway."""

    @classmethod
    def setUpClass(cls):
        """Load places.toml once for the focused suite."""
        cls.table = places.load_places()

    def test_exact_slugs_captions_and_distinct_silhouettes(self):
        """tekmora/qdo and tekmora/gateway register exact slugs, distinct palettes and distinct avatars."""
        seen_accents, seen_inks, seen_tags = set(), set(), set()
        for slug, hero_name in INFERENCE_SCENES:
            self.assertIn(slug, kit.PROJECTS)
            p = kit.load_project(slug)
            self.assertEqual(share.repository(p), f"tekmora/{slug}")
            check_tekmora_project(p, self.table)
            check_era_detail_and_horizon(p, hero_name)
            seen_accents.add(p.accent)
            seen_inks.add(p.ink)
            seen_tags.add(p.tag)
        self.assertEqual(len(seen_accents), 2)
        self.assertEqual(len(seen_inks), 2)
        self.assertEqual(len(seen_tags), 2)
        check_avatar_silhouettes_distinct("qdo", "gateway")

    def test_shapes_and_marks_pass_palette_contrast_and_fill_checks(self):
        """All 16 shapes pass retro palette and WCAG text clearance; square and maskable marks fill edges."""
        filled_signs = (*marks.PLAIN, marks.MASKABLE[0])
        with tempfile.TemporaryDirectory() as tmp:
            icon_path = Path(tmp) / "mark.png"
            for slug, _ in INFERENCE_SCENES:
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
        """Planted sky holes, flat-era sprites, colliding silhouettes, crop cuts and ground gaps fail closed."""
        qdo_proj = kit.load_project("qdo")
        gw_proj = kit.load_project("gateway")

        with self.assertRaisesRegex(LookError, "sky hole"):
            check_era_detail_and_horizon(with_far_hole(qdo_proj), "hopper")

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
        with mock.patch.object(marks, "read", return_value=(["k" + rows32[0][1:], *rows32[1:]], pal32)):
            with self.assertRaisesRegex(LookError, "the circle cuts the sign"):
                marks.check_sign("gateway", next(p for p in self.table if p.id == "discord-icon"))


if __name__ == "__main__":
    unittest.main()
