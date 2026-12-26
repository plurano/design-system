# Plurano design system

Shared colours, typefaces and picture sizes for the Plurano, Tekmora and Vidiko open-source projects.

You need it when you make a web page, a README or a picture for one of these projects and want it to look like it belongs. The list of picture sizes helps with any other project too: it tells you how large a profile picture, banner or link preview has to be on GitHub, Discord, YouTube and other services, and which part of it stays visible.

## Try it

You need [Git](https://git-scm.com/), [uv](https://docs.astral.sh/uv/getting-started/installation/), which fetches Python and its libraries for you, and `rsvg-convert`, which comes with [librsvg](https://gitlab.gnome.org/GNOME/librsvg).

```bash
git clone https://github.com/plurano/design-system.git
cd design-system
uv run tools/look/kit.py build pictures vmafx
```

The last line you see is `vmafx: 45 pictures, sheet: pictures/vmafx/sheet.png`. Open that file: it shows the pictures of one project, vmafx, as they look on a README page, in a chat, on a profile and in a post. The pictures themselves lie next to it, as SVG and as PNG.

## What you find here

| You want | Read |
| :--- | :--- |
| Colours, typeface and tagline of Plurano, the libraries | [Plurano](docs/brand/plurano.md) |
| Colours, typeface and tagline of Tekmora, the tools | [Tekmora](docs/brand/tekmora.md) |
| Colours, typeface and tagline of Vidiko, the video projects | [Vidiko](docs/brand/vidiko.md) |
| The right size for every picture, with sources, and how to build a picture kit | [Picture sizes](docs/brand/places.md) |

## Status

Nothing is released yet: the colours, the typefaces and the look of the pictures are decided, and the first projects have their pictures. The other projects, ready-made style files and a documentation theme are still to come.

## Contribute

Questions and ideas are welcome as [issues](https://github.com/plurano/design-system/issues). Before you send a change, read [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems as described in [SECURITY.md](SECURITY.md).

## Licence

The code is under the EUPL-1.2, see [LICENSE](LICENSE). The licence does not cover names and logos. The font in `tools/look/fonts/` is under the SIL Open Font License 1.1, see [the note next to it](tools/look/fonts/README.md). The blue figure in the `lusoris` pictures is based on the Go gopher, designed by Renee French and licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Name

A design system is a shared set of colours, type and parts that keeps many pages looking alike. `design-system` is a working name and says just that; the final name is chosen before the first release.

## Governance

<!-- praetor:readme-governance:start -->
[![HISS Adopted][praetor-hiss-badge]][praetor-hiss-agents]

Praetor manages this repository's declared governance policy. This managed
block records adoption state; it is not a verification certificate.

**Verification**: `make verify-all` runs the repository's configured
verification cascade.

**HISS Audit**: `praetorctl audit` enforces policy, generated-surface
integrity, and the debt ratchet.

**Context Sync**: `praetorctl compile-context --verify` verifies every
generated agent context against `AGENTS.md`.

**Debt Baseline**: `.standards-baseline.json` anchors the debt ratchet at
0 recorded infractions; audit forbids growth.

[praetor-hiss-badge]: https://img.shields.io/badge/Standards-HISS%20Adopted-blue
[praetor-hiss-agents]: https://github.com/plurano/design-system/blob/HEAD/AGENTS.md
<!-- praetor:readme-governance:end -->
