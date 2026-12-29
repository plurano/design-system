# Get started

`plurano/lineamentum` ([what the name means](name.md)) is a public repository. Its design tokens are [released](https://github.com/plurano/lineamentum/releases/latest) as a package with CSS files and a JavaScript module; [the package README](https://github.com/plurano/lineamentum/blob/main/tokens/README.md) shows how to install and import them. There is **no UI component or drawn logo mark yet**; the [status page](status.md) says what comes next.

You can also use the decided brand record for the three sibling organisations — [Plurano](brand/plurano.md), [Tekmora](brand/tekmora.md) and [Vidiko](brand/vidiko.md) — together with the machine-readable data file [`reference/brands.json`](reference/brands.json) and the verification script `scripts/check_site.py`.

## 1. Apply the decided Plurano values in CSS

For documentation or prototypes under Plurano (the library organisation), copy the decided light and dark accents (`#9C4221` and `#F07A48`) and typeface stack (`Plus Jakarta Sans` with a monospace companion) from [`docs/brand/plurano.md`](brand/plurano.md):

```css
:root {
  color-scheme: light;
  --plurano-accent: #9C4221;
  --plurano-surface: #FCF9F6;
  --plurano-ink: #1F1916;
  --plurano-font-sans: "Plus Jakarta Sans", ui-sans-serif, system-ui, sans-serif;
  --plurano-font-mono: "JetBrains Mono", ui-monospace, monospace;
}

@media (prefers-color-scheme: dark) {
  :root {
    color-scheme: dark;
    --plurano-accent: #F07A48;
    --plurano-surface: #161210;
    --plurano-ink: #F5EFEA;
  }
}
```

!!! note "Preview surfaces vs shared tokens"
    The accent values `#9C4221` and `#F07A48` and the `Plus Jakarta Sans` typeface are decided ledger records in [Plurano brand platform](brand/plurano.md). The warm neutral background and ink pairs above (`#FCF9F6` / `#1F1916` and `#161210` / `#F5EFEA`) are this documentation site's preview surfaces (`>= 4.5:1` WCAG 2.2 contrast); they are not part of the released [shared token set](https://github.com/plurano/lineamentum/blob/main/tokens/README.md).

For Tekmora and Vidiko accent pairs, see [Colours](guide/colours.md) and the [Reference table](reference/index.md).

## 2. Clone and verify the brand records

Clone the repository to read the brand platform pages and run the standard-library checks (Python 3, zero third-party packages required):

```sh
git clone https://github.com/plurano/lineamentum.git
cd lineamentum
cat docs/brand/plurano.md docs/brand/tekmora.md docs/brand/vidiko.md
python3 scripts/check_site.py --check-values
```

`scripts/check_site.py --check-values` parses `docs/brand/*.md` directly and compares them with the brand fields in [`docs/reference/brands.json`](reference/brands.json) that the [reference page](reference/index.md) lists, and with the summary table in [`docs/reference/index.md`](reference/index.md). It also compares the font files with the SHA-256 digests in `docs/assets/fonts/*/vendor.json`, and fails if an accent or the preview's text colour falls below the `4.5:1` WCAG 2.2 contrast floor.

## 3. Build the documentation site locally

To build this MkDocs Material site locally with hash-verified dependencies in an external virtual environment:

```sh
python3 -m venv /tmp/lineamentum-docs-venv
/tmp/lineamentum-docs-venv/bin/pip install --require-hashes -r docs/requirements-lock.txt
/tmp/lineamentum-docs-venv/bin/mkdocs build --strict
/tmp/lineamentum-docs-venv/bin/python scripts/check_site.py --check-site site
/tmp/lineamentum-docs-venv/bin/python -m unittest discover -s tests -v
```

`scripts/check_site.py --check-site site` scans the generated HTML, CSS, JavaScript and SVG files in `site/` and fails when one names an external host as the source of a stylesheet, font, script, image or frame. It skips the theme's own bundled scripts in `assets/javascripts/`, and it guards against slips, not against intent. CSS is read with [tinycss2](https://github.com/Kozea/tinycss2), a parser that follows the CSS standard. In scripts it finds addresses at the start of a string. Among others, it does not see an address that a script puts together while the page runs, one written with character codes, one inside a longer string, or one in an event attribute such as `onerror`.
