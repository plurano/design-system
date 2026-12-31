<p align="center">
  <picture>
    <source media="(max-width: 600px)" srcset="docs/assets/readme-phone.png">
    <img src="docs/assets/readme.png" alt="A windmill that grinds colours, next to a printing block with the letter a and four open paint tins" width="100%">
  </picture>
</p>

# Lineamentum

Shared colours, typefaces and picture sizes for the Plurano, Tekmora and Vidiko open-source projects.

[![Documentation](https://img.shields.io/badge/Documentation-read-9C4221?style=for-the-badge&labelColor=272037)](https://plurano.github.io/lineamentum/)
[![Licence](https://img.shields.io/badge/Licence-EUPL--1.2-0d837d?style=for-the-badge&labelColor=272037)](LICENSE)
[![Discord](https://img.shields.io/badge/Discord-join-6444bc?style=for-the-badge&labelColor=272037&logo=discord&logoColor=white)](https://discord.gg/xrNmh56vb7)

This is their design system. You need it when you make a web page, a README or a picture for one of these projects and want it to look like it belongs. The list of picture sizes helps with any other project too: it tells you how large a profile picture, banner or link preview has to be on GitHub, Discord, YouTube and other services, and which part of it stays visible.

## Try it

You need [Git](https://git-scm.com/), [uv](https://docs.astral.sh/uv/getting-started/installation/), which fetches Python and its libraries for you, and `rsvg-convert`, which comes with [librsvg](https://gitlab.gnome.org/GNOME/librsvg).

```bash
git clone https://github.com/plurano/lineamentum.git
cd lineamentum
uv run tools/look/kit.py build pictures vmafx
```

The last line you see is `vmafx: 45 pictures, sheet: pictures/vmafx/sheet.png`. Open that file: it shows the pictures of one project, vmafx, as they look on a README page, in a chat, on a profile and in a post. The pictures themselves lie next to it, as SVG and as PNG.

The picture at the top of this page comes from the same command, with `lineamentum` in place of `vmafx`. It is `pictures/lineamentum/readme.png`, and on a narrow screen `readme-phone.png` from the same folder; copies of both are kept in `docs/assets/`:

```mermaid
flowchart LR
    project["One project file<br/>name, tagline, colours"]:::input
    sprites["Pixel art<br/>rows of letters"]:::input
    places["List of places<br/>sizes and safe areas"]:::rule
    kit["kit.py build<br/>draws and checks"]:::tool
    readme["README header"]:::output
    share["Link previews<br/>and posts"]:::output
    signs["Profile pictures<br/>and icons"]:::output

    project --> kit
    sprites --> kit
    places --> kit
    kit --> readme
    kit --> share
    kit --> signs

    classDef input fill:#9C4221,stroke:#F07A48,color:#ffffff
    classDef rule fill:#6444bc,stroke:#ad94ff,color:#ffffff
    classDef tool fill:#a81f54,stroke:#ff79aa,color:#ffffff
    classDef output fill:#0b6f6a,stroke:#4addca,color:#ffffff
```

## What you find here

The [documentation site](https://plurano.github.io/lineamentum/) has a short guide to the colours and typefaces. The pages behind it:

| You want | Read |
| :--- | :--- |
| Colours, typeface and tagline of Plurano, the libraries | [Plurano](docs/brand/plurano.md) |
| Colours, typeface and tagline of Tekmora, the tools | [Tekmora](docs/brand/tekmora.md) |
| Colours, typeface and tagline of Vidiko, the video projects | [Vidiko](docs/brand/vidiko.md) |
| The right size for every picture, with sources, and how to build a picture kit | [Picture sizes](docs/brand/places.md) |
| The colours, typefaces and control sizes as CSS and JavaScript files | [Design tokens](tokens/README.md) |

## Status

The style files are released as a package you can [download](https://github.com/plurano/lineamentum/releases/latest) and install; it is not on npm. The colours, the typefaces and the look of the pictures are decided, and the first projects have their pictures. The projects still have to switch to the package. Pictures for the other projects and a documentation theme are still to come.

## Contribute

Questions and ideas are welcome as [issues](https://github.com/plurano/lineamentum/issues). Before you send a change, read [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems as described in [SECURITY.md](SECURITY.md).

## Licence

The code is under the EUPL-1.2, see [LICENSE](LICENSE). The pictures that `tools/look` renders are under the EUPL-1.2 as well, the drawings of the signs included; a repository that ships them names Lineamentum and this licence beside them. Article 5 of the licence says what else you must do when you share or change a picture. The names and marks themselves are excluded: article 5 gives no right to use them, except to say where a work comes from. The font in `tools/look/fonts/` is under the SIL Open Font License 1.1, see [the note next to it](tools/look/fonts/README.md).

## Name

*Lineamentum* is Latin for a drawn line or an outline, from *linea*, a line. This repository draws the outline that every project then fills in: the colours, the type and the shape of the pictures. It is said lin-ee-ah-MEN-tum. The word is in [Wiktionary](https://en.wiktionary.org/wiki/lineamentum#Latin); more on the [name page](docs/name.md).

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
[praetor-hiss-agents]: https://github.com/plurano/lineamentum/blob/HEAD/AGENTS.md
<!-- praetor:readme-governance:end -->
