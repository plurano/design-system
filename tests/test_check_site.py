"""Unit tests (positive, negative and boundary) for ``scripts/check_site.py``."""

from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import Path
import shutil
import tempfile
import time
from typing import Any
import unittest

from scripts import check_site

REPO_ROOT = Path(__file__).resolve().parent.parent


class BrandValuesTest(unittest.TestCase):
    """Positive, negative and boundary tests for ``check_brand_values``."""

    def _copy_minimal_repo(self, tmp: Path) -> Path:
        """Copy brand pages and brands.json into an isolated temporary root."""
        (tmp / "docs" / "brand").mkdir(parents=True)
        (tmp / "docs" / "reference").mkdir(parents=True)
        for name in ("plurano.md", "tekmora.md", "vidiko.md"):
            shutil.copy2(REPO_ROOT / "docs" / "brand" / name, tmp / "docs" / "brand" / name)
        shutil.copy2(
            REPO_ROOT / "docs" / "reference" / "brands.json",
            tmp / "docs" / "reference" / "brands.json",
        )
        shutil.copy2(
            REPO_ROOT / "docs" / "reference" / "index.md",
            tmp / "docs" / "reference" / "index.md",
        )
        return tmp

    def _check_edited_brands(
        self,
        edit: Callable[[dict[str, Any]], None],
        prepare: Callable[[Path], None] | None = None,
    ) -> list[str]:
        """Copy minimal brand files, edit brands.json in place and return check_brand_values errors."""
        with tempfile.TemporaryDirectory() as raw:
            root = self._copy_minimal_repo(Path(raw))
            if prepare is not None:
                prepare(root)
            data_path = root / "docs" / "reference" / "brands.json"
            data = json.loads(data_path.read_text(encoding="utf-8"))
            edit(data)
            data_path.write_text(json.dumps(data), encoding="utf-8")
            return check_site.check_brand_values(root)

    def test_repository_brand_values_pass(self) -> None:
        """Real repository brand data, reference table and font manifests pass."""
        self.assertEqual(check_site.check_brand_values(REPO_ROOT), [])
        self.assertEqual(
            check_site.main(["--repo-root", str(REPO_ROOT), "--check-values"]),
            0,
        )

    def test_wcag_contrast_math_bounds(self) -> None:
        """Boundary test: black/white is 21:1 and identical colours are 1:1."""
        self.assertAlmostEqual(check_site.contrast_ratio("#000000", "#FFFFFF"), 21.0, places=2)
        self.assertAlmostEqual(check_site.contrast_ratio("#9C4221", "#9C4221"), 1.0, places=4)
        self.assertGreaterEqual(check_site.contrast_ratio("#9C4221", "#FCF9F6"), 4.5)
        self.assertGreaterEqual(check_site.contrast_ratio("#F07A48", "#161210"), 4.5)

    def test_accent_mismatch_against_brand_markdown_fails(self) -> None:
        """Negative test: drifting a hex value in brands.json fails validation."""
        def drift_accent(data: dict[str, Any]) -> None:
            """Set an unexpected light accent colour on Plurano."""
            data["brands"][0]["accent"]["light"] = "#123456"

        errors = self._check_edited_brands(drift_accent)
        self.assertTrue(any("plurano: accent.light" in err for err in errors), errors)

    def test_tagline_or_type_mismatch_fails(self) -> None:
        """Negative test: drifting tagline or typeface in brands.json fails."""
        def drift_tagline_and_type(data: dict[str, Any]) -> None:
            """Set mismatched Tekmora tagline and Vidiko primary typeface."""
            data["brands"][1]["tagline"] = "Wrong tagline."
            data["brands"][2]["type"]["primary"] = "Wrong Font"

        errors = self._check_edited_brands(drift_tagline_and_type)
        self.assertTrue(any("tekmora: tagline" in err for err in errors), errors)
        self.assertTrue(any("vidiko: type.primary" in err for err in errors), errors)

    def test_missing_summary_fields_report_diagnostics(self) -> None:
        """Incomplete brand data produces actionable errors instead of a traceback."""
        def drop_summary_fields(data: dict[str, Any]) -> None:
            """Remove role, focus and companion typeface from Plurano."""
            brand = data["brands"][0]
            del brand["role"], brand["focus"], brand["type"]["companion"]

        errors = self._check_edited_brands(drop_summary_fields)
        for field in ("role", "focus", "companion"):
            self.assertIn(field, " ".join(errors))

    def test_summary_table_drift_fails(self) -> None:
        """Negative and boundary tests: each summary column and the row itself are compared."""
        cases = (
            ("| `#9C4221` | `#F07A48` |", "| `#123456` | `#F07A48` |", "Plurano light accent"),
            ("Equal peers from the start:", "Equal peers:", "Plurano focus"),
            ("| Evidence before compute. |", "| Evidence first. |", "Tekmora tagline"),
            ("| `Space Grotesk` |", "| `DM Sans` |", "Tekmora primary type"),
            ("| video organisation |", "| product organisation |", "Vidiko role"),
            ("| `DM Mono` |", "| `Comic Mono` |", "Vidiko companion type"),
            ("(`JetBrains Mono` on this site)", "(`DM Mono` on this site)", "Plurano companion type"),
            ("| `Raster` (", "| `Horos` (", "Vidiko mark"),
            ("| [Vidiko](../brand/vidiko.md) | video organisation |", "| Vidiko | video organisation |", "for Vidiko, found 0"),
        )
        for old, new, message in cases:
            with self.subTest(message), tempfile.TemporaryDirectory() as raw:
                root = self._copy_minimal_repo(Path(raw))
                page = root / "docs" / "reference" / "index.md"
                text = page.read_text(encoding="utf-8")
                self.assertEqual(text.count(old), 1)
                page.write_text(text.replace(old, new), encoding="utf-8")
                errors = check_site.check_brand_values(root)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(message, errors[0])

    def test_private_repository_regression_fails(self) -> None:
        """Negative test: reverting plurano.md back to 'private repository' fails."""
        with tempfile.TemporaryDirectory() as raw:
            root = self._copy_minimal_repo(Path(raw))
            plurano_md = root / "docs" / "brand" / "plurano.md"
            plurano_md.write_text(
                plurano_md.read_text(encoding="utf-8").replace(
                    "the public repository that holds this page",
                    "the private repository that holds this page",
                ),
                encoding="utf-8",
            )
            errors = check_site.check_brand_values(root)
            self.assertTrue(any("private repository" in err for err in errors), errors)

    def test_preview_text_contrast(self) -> None:
        """All body text pairs on the three preview backgrounds must remain legible."""
        base = dict(page="#FFFFFF", surface="#FFFFFF", card="#FFFFFF",
                    ink="#000000", muted="#000000", on_accent="#FFFFFF")
        self.assertEqual(check_site._check_surface_palette("test", base), [])
        for text in ("ink", "muted"):
            for background in ("page", "surface", "card"):
                palette = {**base, background: base[text]}
                errors = check_site._check_surface_palette("test", palette)
                self.assertTrue(any(f"{text} vs {background}" in row for row in errors), errors)

    def test_low_contrast_accent_fails(self) -> None:
        """Negative test: accent failing the 4.5:1 WCAG 2.2 threshold is rejected."""
        def lower_markdown_accent(root: Path) -> None:
            """Replace the Plurano light accent in plurano.md with a low-contrast hex."""
            plurano_md = root / "docs" / "brand" / "plurano.md"
            plurano_md.write_text(
                plurano_md.read_text(encoding="utf-8").replace("#9C4221", "#E0B0A0"),
                encoding="utf-8",
            )

        def lower_json_accent(data: dict[str, Any]) -> None:
            """Set the matching low-contrast Plurano light accent in brands.json."""
            data["brands"][0]["accent"]["light"] = "#E0B0A0"

        errors = self._check_edited_brands(lower_json_accent, prepare=lower_markdown_accent)
        self.assertTrue(any("contrast" in err for err in errors), errors)

    def test_missing_brands_json_fails(self) -> None:
        """Boundary test: absent brands.json fails cleanly."""
        with tempfile.TemporaryDirectory() as raw:
            errors = check_site.check_brand_values(Path(raw))
            self.assertEqual(len(errors), 1)
            self.assertIn("missing brand data file", errors[0])


class SiteExternalLoadsTest(unittest.TestCase):
    """Positive, negative and boundary tests for ``check_site_external_loads``."""

    def test_self_hosted_site_passes(self) -> None:
        """Positive test: local assets, canonical link, SVG xmlns and external <a> pass."""
        with tempfile.TemporaryDirectory() as raw:
            site = Path(raw)
            (site / "stylesheets").mkdir()
            (site / "javascripts").mkdir()
            (site / "assets").mkdir()
            (site / "index.html").write_text(
                '<!doctype html><html><head>'
                '<link rel="canonical" href="https://plurano.github.io/design-system/">'
                '<link rel="stylesheet" href="stylesheets/design-system.css">'
                '<script type="module" src="javascripts/preview.js"></script>'
                '</head><body>'
                '<a href="https://github.com/plurano/design-system">Repository</a>'
                '<img src="assets/picture.svg" alt="Picture">'
                "</body></html>",
                encoding="utf-8",
            )
            (site / "stylesheets" / "design-system.css").write_text(
                '/* Licence: https://scripts.sil.org/OFL */\n'
                '@font-face { src: url("../assets/fonts/font.woff2") format("woff2"); }\n',
                encoding="utf-8",
            )
            (site / "javascripts" / "preview.js").write_text(
                'const NS = "http://www.w3.org/2000/svg";\n'
                'const DATA = new URL("../reference/brands.json", import.meta.url);\n',
                encoding="utf-8",
            )
            (site / "assets" / "picture.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 120">'
                '<rect width="1200" height="120" fill="#181310"/></svg>',
                encoding="utf-8",
            )
            self.assertEqual(check_site.check_site_external_loads(site), [])

    def test_external_html_loads_fail(self) -> None:
        """Negative test: external stylesheet, preconnect, script, img and srcset fail."""
        cases = (
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">',
            '<link rel="preconnect" href="https://fonts.gstatic.com">',
            '<script src="https://cdn.jsdelivr.net/npm/pkg@1/index.js"></script>',
            '<svg><script href="https://cdn.example.com/a.js"></script></svg>',
            '<img src="//img.shields.io/badge/test-blue">',
            '<img src="local.png" srcset="local.png 1x, https://cdn.example.com/2x.png 2x">',
            '<meta http-equiv="refresh" content="0; url=https://example.com/">',
            '<div style="background-image: url(https://cdn.example.com/bg.png)"></div>',
            '<link rel="preload" as="image" imagesrcset="https://cdn.example.com/2x.png 2x">',
            '<img src="\\\\cdn.example.com\\a.png">',
            "<iframe srcdoc=\"<img src='https://cdn.example.com/a.png'>\"></iframe>",
            "<iframe srcdoc=\"<iframe srcdoc='x'></iframe>\"></iframe>",
            '<style>.a { background: image-set("https://cdn.example.com/a.png" 1x); }</style>',
            "<script>fetch(`https://api.example.com/${name}`);</script>",
            f'<link rel="preload" as="image" imagesrcset="{"a.png 1x, " * 200}//cdn.example.com/b.png">',
            f'<img srcset="{"a.png 1x, " * 300}">',
            '<pre class="mermaid">flowchart TD; A-->B;</pre>',
            '<a data-md-component="source" href="https://github.com/plurano/design-system">R</a>',
        )
        for snippet in cases:
            with self.subTest(snippet=snippet), tempfile.TemporaryDirectory() as raw:
                site = Path(raw)
                (site / "index.html").write_text(
                    f"<!doctype html><html><head></head><body>{snippet}</body></html>",
                    encoding="utf-8",
                )
                errors = check_site.check_site_external_loads(site)
                self.assertTrue(errors, f"expected external load failure for {snippet}")

    def test_image_preload_candidate_limit(self) -> None:
        """A local candidate list passes at the limit and fails past it."""
        with tempfile.TemporaryDirectory() as raw:
            site = Path(raw)
            data = "data:image/svg+xml,%3Csvg%3E" + "," * 300 + "%3C/svg%3E"
            (site / "index.html").write_text(f'<img srcset="{data} 1x">', encoding="utf-8")
            self.assertEqual(check_site.check_site_external_loads(site), [])
            limit = check_site.MAX_SRCSET_ITEMS
            for count in (limit, limit + 1):
                candidates = ", ".join(f"local-{i},dark.png {i}w" for i in range(1, count + 1))
                (site / "index.html").write_text(
                    f'<link rel="preload" as="image" imagesrcset="{candidates}">',
                    encoding="utf-8",
                )
                errors = check_site.check_site_external_loads(site)
                if count == limit:
                    self.assertEqual(errors, [])
                else:
                    self.assertIn(f"srcset exceeds {limit}", " ".join(errors))

    def test_preview_grid_tracks_can_shrink_on_narrow_phones(self) -> None:
        """A fixed track floor pushed the specimen past the 320px viewport."""
        css = (REPO_ROOT / "docs/stylesheets/design-system.css").read_text(encoding="utf-8")
        grids = [line.strip() for line in css.splitlines() if "repeat(auto-fit," in line]
        self.assertTrue(grids)
        for grid in grids:
            self.assertIn("minmax(min(100%,", grid)

    def test_external_css_js_and_svg_loads_fail(self) -> None:
        """Negative test: external CSS @import/url, JS URL literal and SVG image fail."""
        with tempfile.TemporaryDirectory() as raw:
            site = Path(raw)
            (site / "javascripts").mkdir()
            (site / "index.html").write_text("<!doctype html><title>ok</title>", encoding="utf-8")
            (site / "app.css").write_text(
                '@import "https://fonts.googleapis.com/css";\n'
                "body { background: url(//evil.example/a.woff2); }\n",
                encoding="utf-8",
            )
            (site / "javascripts" / "preview.js").write_text(
                'fetch("https://api.example.com/tokens.json");\n',
                encoding="utf-8",
            )
            (site / "bad.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg">'
                '<image href="https://example.com/logo.png"/></svg>',
                encoding="utf-8",
            )
            errors = check_site.check_site_external_loads(site)
            self.assertGreaterEqual(len(errors), 4, errors)

    def test_script_address_spellings(self) -> None:
        """Boundary test: every spelling a browser reads as another host fails, own paths pass."""
        external = (
            '"https://cdn.example.com/a.js"',
            '"//cdn.example.com/a.js"',
            r'"https:\/\/cdn.example.com\/a.js"',
            r'"\\\\cdn.example.com/a.js"',
            r"'\\/cdn.example.com/a.js'",
            '" https://cdn.example.com/a b.js"',
            '"https://b\u00fccher.example/a.js"',
            "`https://cdn.example.com/${name}.js`",
            "`https://cdn.example.com/${\n  name\n}.js`",
            '{Accept: "*/*"}; b = "https://cdn.example.com/a.js"; /* end */ c = 1',
        )
        own = ('"/javascripts/a.js"', '"a//b"', '"//"', '"http://www.w3.org/2000/svg"', "`${base}/a.js`")
        for literal in external:
            with self.subTest(literal=literal):
                self.assertEqual(len(check_site.scan_js_text(f"s.src = {literal};", "a.js")), 1)
        for literal in own:
            with self.subTest(literal=literal):
                self.assertEqual(check_site.scan_js_text(f"s.src = {literal};", "a.js"), [])

    def test_script_literal_boundaries(self) -> None:
        """Only active URL strings count, including templates after ordinary strings."""
        for code in (
            'const tick = "`"; fetch(`https://cdn.example.com/a.js`);',
            '/* ` */ fetch(`https://cdn.example.com/a.js`);',
            'const t = `x ${fetch("https://cdn.example.com/a.js")}`;',
        ):
            with self.subTest(code=code):
                self.assertEqual(len(check_site.scan_js_text(code, "a.js")), 1)
        for code in (
            '/* fetch("https://cdn.example.com/a.js"); */',
            '// fetch("https://cdn.example.com/a.js");',
            r'"http:\/\/www.w3.org\/2000\/svg"',
        ):
            with self.subTest(code=code):
                self.assertEqual(check_site.scan_js_text(code, "a.js"), [])

    def test_import_only_loads_its_first_argument(self) -> None:
        """The supports condition after an import names a font without loading it."""
        for source in ('"local.css"', 'url("local.css")', 'url(local.css)'):
            css = f'@import {source} supports(font-family: "https://example.com");'
            with self.subTest(css=css):
                self.assertEqual(check_site.scan_css_text(css, "a.css"), [])

    def test_parentheses_in_image_descriptors(self) -> None:
        """A descriptor comma cannot hide the next candidate or inflate the count."""
        with tempfile.TemporaryDirectory() as raw:
            site = Path(raw)
            for target, expected in (("https://cdn.example/a.png", 1), ("local.png", 0)):
                value = f"local.png min(400px,50vw),{target} 2x"
                (site / "index.html").write_text(f'<img srcset="{value}">', encoding="utf-8")
                errors = check_site.check_site_external_loads(site)
                self.assertEqual(len(errors), expected, errors)

    def test_import_prelude_boundaries(self) -> None:
        """Only the import target and resources after the terminator can load."""
        image = 'image-set("https://cdn.example/a.png" 1x)'
        for target in ('"local.css"', 'url("local.css")', 'url(local.css)'):
            for query in (f"(background: {image})", f"screen and (background: {image})"):
                css = f"@import {target} {query};"
                with self.subTest(css=css):
                    self.assertEqual(check_site.scan_css_text(css, "a.css"), [])
                    css += ' @import url("https://cdn.example/next.css");'
                    self.assertEqual(len(check_site.scan_css_text(css, "a.css")), 1)

        for target in ('"local.css"', '', 'url(local.css) supports(display: grid)'):
            css = f'@import {target} {{}} .hero {{ background: url(https://cdn.example/image.png); }}'
            with self.subTest(css=css):
                self.assertEqual(len(check_site.scan_css_text(css, "a.css")), 1)

    def test_feature_conditions_are_not_downloads(self) -> None:
        """Check resources in the rule body and ignore tests of hypothetical values."""
        for image in ('image-set("https://example.com/a.png" 1x)', 'url("//cdn.example.com/q")'):
            for css in (
                f'@import "local.css" supports(background-image: {image});',
                f'@supports (background-image: {image}) {{ a {{ color: red }} }}',
                f'@container style(--bg: {image}) {{ .a {{ color: red }} }}',
                f'@media (background: {image}) {{ a {{ color: red }} }}',
                f'@supports not ((color: blue) and (background: {image})) {{}}',
            ):
                with self.subTest(css=css):
                    self.assertEqual(check_site.scan_css_text(css, "a.css"), [])
            for css in (
                f'@container (width > 10px) {{ a {{ background: {image} }} }}',
                f'@media print {{ a {{ background: {image} }} }}',
                f'@supports (display: grid) {{ a {{ background: {image} }} }}',
                f'@import "local.css" supports(display: grid); a {{ background: {image} }}',
                f'@import "https://example.com/style.css" supports(background: {image});',
            ):
                with self.subTest(css=css):
                    self.assertEqual(len(check_site.scan_css_text(css, "a.css")), 1)

    def test_css_addresses(self) -> None:
        """Boundary test: CSS that loads from another host fails, own files and plain text pass."""
        external = (
            'a { background: image-set("https://cdn.example.com/a.png" 1x); }',
            "a { background: image-set(linear-gradient(rgb(0,0,0), red) 1x, '//cdn.example.com/a' 2x); }",
            'a { background: -webkit-image-set(url("https://cdn.example.com/a.png") 1x); }',
            'a { content: "/*"; background: url(//cdn.example.com/a.png); }',
            'a { content: ")"; background: url( "//cdn.example.com/a(1).png" ); }',
            r'a { background: url("https:\2f\2f cdn.example.com/a.png"); }',
            r"a { background: url(\2f\2f cdn.example.com/a.png); }",
            '@import url("https://cdn.example.com/a.css") screen;',
            "@import 'https://cdn.example.com/a.css';",
            r'.c-\[\"x\"\]{color:red}.b{background:url("//cdn.example.com/a")}',
            r".a\/*{}.b{background:url(//cdn.example.com/a)}",
            r"a { background: u\72l(//cdn.example.com/a); }",
            r'@\69mport "//cdn.example.com/a.css";',
            '@import "//cdn.example.com/a.css',
            "a { background: url(//cdn.example.com/a.png",
            "@media print { a { background: url(//cdn.example.com/a.png) } }",
        )
        own = (
            r'a { background: url("\/assets/logo.png"); }',
            r"a { background: url(\/assets/logo.png); }",
            'a { content: "https://example.com/"; }',
            "/* url(https://example.com/a.png) */ a { color: red; }",
            'a { background: image-set("a.png" type("image/png") 1x, linear-gradient(red, rgb(0,0,0)) 2x); }',
            "a { background: url(data:image/svg+xml;base64,AAAA//BB); }",
            '@import "local.css"; a { content: "//"; }',
            '@import "local.css" layer(base); a { content: "//example.com"; }',
        )
        for css in external:
            with self.subTest(css=css):
                self.assertEqual(len(check_site.scan_css_text(css, "a.css")), 1)
        for css in own:
            with self.subTest(css=css):
                self.assertEqual(check_site.scan_css_text(css, "a.css"), [])

    def test_css_run_time_stays_bounded(self) -> None:
        """Boundary test: long or broken CSS is read in linear time, nesting has no depth limit."""
        for css in ("url(" + r"\a" * 5_000 + '"', "a" * 200_000, '"' + "a" * 200_000, "calc(" * 5_000):
            with self.subTest(css=css[:12]):
                start = time.monotonic()
                self.assertEqual(check_site.scan_css_text(css, "a.css"), [])
                self.assertLess(time.monotonic() - start, 20)

    def test_comment_after_a_template_string_passes(self) -> None:
        """Positive test: a line comment between two template strings is not an address."""
        script = "const a = `x`\n//eslint-disable-next-line\nconst b = `y`;"
        self.assertEqual(check_site.scan_js_text(script, "a.js"), [])

    def test_template_followed_by_inline_comment(self) -> None:
        """The end of a template must not absorb a later remote address."""
        script = "const a = `x` //TODO\nconst b = `y`;"
        self.assertEqual(check_site.scan_js_text(script, "a.js"), [])
        remote = script.replace("`y`", "`//cdn.example.com/b`")
        errors = check_site.scan_js_text(remote, "a.js")
        self.assertEqual(len(errors), 1)
        self.assertIn("//cdn.example.com/b", errors[0])

    def test_text_that_names_srcdoc_passes(self) -> None:
        """Positive test: only a real nested ``srcdoc`` attribute is refused, not the word."""
        with tempfile.TemporaryDirectory() as raw:
            site = Path(raw)
            (site / "index.html").write_text(
                '<!doctype html><iframe srcdoc="<p>The srcdoc attribute</p>"></iframe>',
                encoding="utf-8",
            )
            self.assertEqual(check_site.check_site_external_loads(site), [])

    def test_empty_or_missing_site_dir_fails(self) -> None:
        """Boundary test: missing or HTML-empty site directory fails closed."""
        with tempfile.TemporaryDirectory() as raw:
            empty_site = Path(raw)
            self.assertIn("zero built HTML", check_site.check_site_external_loads(empty_site)[0])
            missing = empty_site / "does-not-exist"
            self.assertIn("does not exist", check_site.check_site_external_loads(missing)[0])


if __name__ == "__main__":
    unittest.main()
