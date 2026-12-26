# Plurano design system (working name)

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

One source for the visual identity of the family: design tokens (colour, type,
spacing), wordmarks and marks, the shared documentation theme, and the
templates for social cards and organisation profiles. Repositories consume a
released version instead of keeping their own copies.

## Name

`design-system` is a working name. The real name is chosen before the first
release.

## Status

Private; nothing is released yet. The first units are the brand platform
pages, the name stories for the repositories' READMEs and the wordmarks.
Tokens and the documentation theme follow.

## Where a look has to work

[Places for the project look](docs/brand/places.md) lists every place where
people meet a project, from the profile picture to the site hero, with exact
size, safe area and source, and shows how to build all pictures at once.

## Licence

Code: EUPL-1.2, see [LICENSE](LICENSE). Names and marks are not licensed by
it; the trademark policy is added with the first unit.
