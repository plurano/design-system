# Status and roadmap

## True status today

- **Repository visibility**: public (`https://github.com/plurano/lineamentum`).
- **Repository name**: `lineamentum`, final since 2026-12-29 ([what it means](name.md)). The repository was called `design-system` before; old repository links are forwarded.
- **Releases and packages**: **nothing is released yet**. There is no release tag, no published package, no tokens package and no UI component library yet.
- **Marks and trademark policy**: wordmarks are used now. The mark concepts (*Compages*, *Horos*, *Raster*) are decided in text only and are not drawn yet. Names and marks are excluded from the repository's EUPL-1.2 code licence, and the trademark policy is still open.
- **What is live today**:
  - Decided brand platform records as of `2026-11-03` for [Plurano](brand/plurano.md), [Tekmora](brand/tekmora.md) and [Vidiko](brand/vidiko.md).
  - Single-source machine-readable brand data in [`docs/reference/brands.json`](reference/brands.json), with the brand fields listed on the [reference page](reference/index.md) checked against `docs/brand/*.md` by `scripts/check_site.py`.
  - Self-hosted documentation site at `https://plurano.github.io/lineamentum/` previewing the decided colours and typography with zero external asset hosts.

## Roadmap: Milestone 0.1.0

All work required for the first release is tracked in [**Milestone `0.1.0 — First release: tokens and components`**](https://github.com/plurano/lineamentum/milestone/3). The table shows the token work; the milestone holds the full list.

| Order | Issue | Scope | Dependency in `0.1.0` |
| --- | --- | --- | --- |
| 1 | [#4 — Accessibility baseline in the shared token set](https://github.com/plurano/lineamentum/issues/4) | Embeds WCAG 2.2 AA and EN 301 549 (V4.1.1 target, V3.2.1 legally binding) contrast and focus rules into the shared token set so every consumer inherits them. | First in the token chain; blocks [#5](https://github.com/plurano/lineamentum/issues/5). |
| 2 | [#5 — Move the duplicated design tokens into this repository](https://github.com/plurano/lineamentum/issues/5) | Consolidates duplicated design token trees, OKLCH palettes and layout presets from consuming repositories into this shared home. | Depends on [#4](https://github.com/plurano/lineamentum/issues/4); blocks [#2](https://github.com/plurano/lineamentum/issues/2). |
| 3 | [#2 — Design system per org (tokens, components)](https://github.com/plurano/lineamentum/issues/2) | Ships the per-organisation token packages and UI components for Plurano, Tekmora and Vidiko on top of the consolidated baseline. | Depends on [#5](https://github.com/plurano/lineamentum/issues/5). |
