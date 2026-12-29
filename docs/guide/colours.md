# Colours

Each organisation in the family has one decided light-mode accent and one decided dark-mode accent, recorded on `2026-11-03` in the brand platform pages:

| Organisation | Source record | Light mode accent | Dark mode accent | Role |
| --- | --- | --- | --- | --- |
| [Plurano](../brand/plurano.md) | `brand-visual-plurano` | `#9C4221` | `#F07A48` | Library organisation |
| [Tekmora](../brand/tekmora.md) | `brand-visual-tekmora` | `#0052CC` | `#38BDF8` | Product organisation |
| [Vidiko](../brand/vidiko.md) | `brand-visual-vidiko` | `#A34A00` | `#F59E0B` | Video organisation |

## Warm neutral preview surfaces and contrast

The shared themes for the projects are released as the [design token package](https://github.com/plurano/lineamentum/blob/main/tokens/README.md). The accents of the three organisations on this page are not in it.

To render and test the decided accents, this documentation site uses a warm neutral preview frame that holds **at least `4.5:1` WCAG 2.2 contrast** against every decided brand accent in both schemes:

- **Light preview surfaces**: page `#FCF9F6`, panel `#F5EFEA`, card `#FFFFFF`, primary ink `#1F1916`, secondary ink `#574B44`, solid accent label `#FFFFFF`.
- **Dark preview surfaces**: page `#161210`, panel `#211B18`, card `#1C1714`, primary ink `#F5EFEA`, secondary ink `#C9BDB5`, solid accent label `#161210`.

Contrast is computed in the browser by `docs/javascripts/preview.js` and verified ahead of build by `scripts/check_site.py` using the WCAG 2.2 relative luminance formula:

1. Divide each 8-bit sRGB channel by 255. Call the result `s`. The linear value is `s / 12.92` when `s <= 0.04045`, otherwise `((s + 0.055) / 1.055) ^ 2.4`.
2. The relative luminance is `L = 0.2126 * R + 0.7152 * G + 0.0722 * B`, from the linear values.
3. The contrast ratio is `(lighter L + 0.05) / (darker L + 0.05)`. Normal text needs at least `4.5` (WCAG 2.2 AA).

## Interactive swatches and value preview

<div class="ds-live" data-ds-live="colours" markdown>

<div class="ds-live__fallback" markdown>

**Preview of decided values, not a released component.**

| Brand | Light accent | vs `#FCF9F6` | `#FFFFFF` on accent | Dark accent | vs `#161210` | `#161210` on accent |
| --- | --- | --- | --- | --- | --- | --- |
| [Plurano](../brand/plurano.md) | `#9C4221` | `6.23:1` (AA) | `6.53:1` (AA) | `#F07A48` | `6.72:1` (AA) | `6.72:1` (AA) |
| [Tekmora](../brand/tekmora.md) | `#0052CC` | `6.50:1` (AA) | `6.82:1` (AA) | `#38BDF8` | `8.69:1` (AAA) | `8.69:1` (AAA) |
| [Vidiko](../brand/vidiko.md) | `#A34A00` | `5.66:1` (AA) | `5.94:1` (AA) | `#F59E0B` | `8.67:1` (AAA) | `8.67:1` (AAA) |

</div>

<div data-ds-mount></div>

</div>
