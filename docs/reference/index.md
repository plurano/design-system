# Reference: decided brand values

All live previews on this site and the verification checks in `scripts/check_site.py` read from one machine-readable file: [`brands.json`](brands.json) (`docs/reference/brands.json`). The check compares its brand fields (role, decision date, name origin, tagline, focus, accents, type families, mark and listed repositories) with the brand pages for [Plurano](../brand/plurano.md), [Tekmora](../brand/tekmora.md) and [Vidiko](../brand/vidiko.md), and then compares the role, tagline, focus, accents, type families and mark name in each row of the summary table below. The other tables on this page are kept by hand.

## Decided brand summary (`2026-11-03`)

| Brand | Role | Tagline | Focus | Light accent | Dark accent | Primary type | Companion type | Mark concept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [Plurano](../brand/plurano.md) | library organisation | Many components, one craft. | Equal peers from the start: Go, web and Rust side by side. | `#9C4221` | `#F07A48` | `Plus Jakarta Sans` | `monospace companion` (`JetBrains Mono` on this site) | `Compages` (wordmarks used now) |
| [Tekmora](../brand/tekmora.md) | product organisation | Evidence before compute. | Proof and governance first. | `#0052CC` | `#38BDF8` | `Space Grotesk` | `monospace companion` | `Horos` (wordmarks used now) |
| [Vidiko](../brand/vidiko.md) | video organisation | See quality before encoding. | Measurement and pre-encoding told as one pipeline story. | `#A34A00` | `#F59E0B` | `DM Sans` | `DM Mono` | `Raster` (wordmarks used now) |

## Naming rules, name origins and listed repositories

| Brand | Naming rule | Organisation name origin | Listed libraries or products |
| --- | --- | --- | --- |
| [Plurano](../brand/plurano.md) | Library names under Plurano take Latin roots; Greek roots belong to Tekmora. | Open ([issue #11](https://github.com/plurano/design-system/issues/11)) | `columen`, `Amussis`, `pertica`, `design-system` (working name; [issue #6](https://github.com/plurano/design-system/issues/6)) |
| [Tekmora](../brand/tekmora.md) | Product names under Tekmora take Greek roots; Latin roots belong to Plurano. | Tekmora comes from Greek tekmor (Homeric tekmor): a set goal, and the sign that shows the way to it. It is said TEK-mo-ra. | `Brabeus`, `Epitrop`, `Diallak`, `prytanis`, `grapheus` |
| [Vidiko](../brand/vidiko.md) | New video products get plain descriptive names. | Open ([issue #11](https://github.com/plurano/design-system/issues/11)) | `vmafx`, `Pelorus`, `torcul` |

## Mark concepts and current mark status

Wordmarks are used across all three organisations today; none of the three geometric marks has been drawn or released as an SVG/icon asset yet (`ledger: org-marks`):

- **Plurano — `Compages`**: three interlocking prisms forming an open cube that resolves into a capital P, with Go, web and Rust as equals.
- **Tekmora — `Horos`**: a containment delta with truncated corners framing a nested inverted prism, read as a verification seal.
- **Vidiko — `Raster`**: a 16:9 aperture with three waveform scan lines converging into a diamond pupil.

## Vendored site fonts

| Family | Source package | Version | Licence | Provenance manifest |
| --- | --- | --- | --- | --- |
| `Plus Jakarta Sans` | `@fontsource-variable/plus-jakarta-sans` | `5.3.1` | SIL OFL 1.1 | [`../assets/fonts/plus-jakarta-sans/vendor.json`](../assets/fonts/plus-jakarta-sans/vendor.json) |
| `JetBrains Mono` | `@fontsource-variable/jetbrains-mono` | `5.3.1` | SIL OFL 1.1 | [`../assets/fonts/jetbrains-mono/vendor.json`](../assets/fonts/jetbrains-mono/vendor.json) |

## Open items (not decided or not released yet)

- **Real repository name**: `design-system` is a working name; the real name is chosen before `0.1.0` ([issue #6](https://github.com/plurano/design-system/issues/6)).
- **Plurano and Vidiko `Name` sections**: etymology and pronunciation paragraphs for Plurano and Vidiko are open ([issue #11](https://github.com/plurano/design-system/issues/11)).
- **Shared token set and accessibility baseline**: open in [issue #4](https://github.com/plurano/design-system/issues/4) and [issue #5](https://github.com/plurano/design-system/issues/5).
- **Per-organisation token packages, components and drawn marks**: open in [issue #2](https://github.com/plurano/design-system/issues/2).
- **Trademark policy**: names and marks are excluded from EUPL-1.2; the trademark policy ships with the first release unit.
