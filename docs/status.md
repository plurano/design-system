# Status and roadmap

## True status today

- **Repository visibility**: public (`https://github.com/plurano/lineamentum`).
- **Repository name**: `lineamentum`, final since 2026-12-29 ([what it means](name.md)).
- **Releases and packages**: the shared design tokens are released as the package `@lineamentum/tokens`, first as [version 0.1.0](https://github.com/plurano/lineamentum/releases/tag/v0.1.0) on 2026-12-29. You install it from the downloaded file; it is not on npm. There is no UI component library yet.
- **Marks and trademark policy**: wordmarks are used now. The mark concepts (*Compages*, *Horos*, *Raster*) are decided in text only and are not drawn yet. Names and marks are excluded from the repository's EUPL-1.2 code licence, and the trademark policy is still open.
- **What is live today**:
  - Decided brand platform records, each with its own date, for [Plurano](brand/plurano.md), [Tekmora](brand/tekmora.md) and [Vidiko](brand/vidiko.md).
  - Single-source machine-readable brand data in [`docs/reference/brands.json`](reference/brands.json), with the brand fields listed on the [reference page](reference/index.md) checked against `docs/brand/*.md` by `scripts/check_site.py`.
  - Self-hosted documentation site at `https://plurano.github.io/lineamentum/` previewing the decided colours and typography with zero external asset hosts.

## What comes next: milestone 0.2.0

[**Milestone 0.2.0**](https://github.com/plurano/lineamentum/milestone/4) brings the released tokens into the projects.

| Issue | Scope |
| --- | --- |
| [#48 — Switch the three projects to the shared design tokens](https://github.com/plurano/lineamentum/issues/48) | The projects the tokens came from use the package in place of their own copies. |
| [#17 — Picture kit for every public project](https://github.com/plurano/lineamentum/issues/17) | Every public project gets its own pictures. |
| [#2 — Design system per org (tokens, components)](https://github.com/plurano/lineamentum/issues/2) | Token packages and UI components for Plurano, Tekmora and Vidiko. |
