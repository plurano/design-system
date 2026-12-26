# Plurano design system

Shared colours, typefaces and picture sizes for the Plurano, Tekmora and Vidiko open-source projects.

You need it when you make a web page, a README or a picture for one of these projects and want it to look like it belongs. The list of picture sizes helps with any other project too: it tells you how large a profile picture, banner or link preview has to be on GitHub, Discord, YouTube and other services, and which part of it stays visible.

## Try it

You need [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/getting-started/installation/), which fetches Python and the one library for you.

```bash
git clone https://github.com/plurano/design-system.git
cd design-system
uv run tools/look/frame.py build tools/look/placeholder.toml pictures
```

The last line you see is `26 pictures, sheet: pictures/sheet.png`. Open that file: it shows a grey test picture for every service, with the area that stays visible in green and the parts that get covered in red. To use your own name, colours and pixel art, copy `tools/look/placeholder.toml`, change it, and put your file in the command.

## What you find here

| You want | Read |
| :--- | :--- |
| Colours, typeface and tagline of Plurano, the libraries | [Plurano](docs/brand/plurano.md) |
| Colours, typeface and tagline of Tekmora, the tools | [Tekmora](docs/brand/tekmora.md) |
| Colours, typeface and tagline of Vidiko, the video projects | [Vidiko](docs/brand/vidiko.md) |
| The right size for every picture, with sources | [Picture sizes](docs/brand/places.md) |

## Status

Nothing is released yet: the colours and typefaces are decided, while logos, ready-made style files and a documentation theme are still to come.

## Contribute

Questions and ideas are welcome as [issues](https://github.com/plurano/design-system/issues). Before you send a change, read [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems as described in [SECURITY.md](SECURITY.md).

## Licence

The code is under the EUPL-1.2, see [LICENSE](LICENSE). The licence does not cover names and logos.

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
