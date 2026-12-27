# Status and roadmap

## True status today

- **Repository visibility**: public (`https://github.com/plurano/design-system`).
- **Repository name**: `design-system` is a working name; the real repository name is chosen before the first release ([issue #6](https://github.com/plurano/design-system/issues/6)).
- **Releases and packages**: **nothing is released yet**. There is no release tag, no published package, no tokens package and no UI component library yet.
- **Marks and trademark policy**: wordmarks are used now. The mark concepts (*Compages*, *Horos*, *Raster*) are decided in text only and are not drawn yet. Names and marks are excluded from the repository's EUPL-1.2 code licence, and the trademark policy is still open.
- **What is live today**:
  - Decided brand platform records as of `2026-11-03` for [Plurano](brand/plurano.md), [Tekmora](brand/tekmora.md) and [Vidiko](brand/vidiko.md).
  - Single-source machine-readable brand data in [`docs/reference/brands.json`](reference/brands.json), with the brand fields listed on the [reference page](reference/index.md) checked against `docs/brand/*.md` by `scripts/check_site.py`.
  - Self-hosted documentation site at `https://plurano.github.io/design-system/` previewing the decided colours and typography with zero external asset hosts.

## Roadmap: Milestone 0.1.0

All work required for the first release is tracked in [**Milestone `0.1.0 — First release: tokens and components`**](https://github.com/plurano/design-system/milestone/3). The table shows the token work and the two naming tasks; the milestone holds the full list.

| Order | Issue | Scope | Dependency in `0.1.0` |
| --- | --- | --- | --- |
| 1 | [#4 — Accessibility baseline in the shared token set](https://github.com/plurano/design-system/issues/4) | Embeds WCAG 2.2 AA and EN 301 549 (V4.1.1 target, V3.2.1 legally binding) contrast and focus rules into the shared token set so every consumer inherits them. | First in the token chain; blocks [#5](https://github.com/plurano/design-system/issues/5). |
| 2 | [#5 — Move the duplicated design tokens into this repository](https://github.com/plurano/design-system/issues/5) | Consolidates duplicated design token trees, OKLCH palettes and layout presets from consuming repositories into this shared home. | Depends on [#4](https://github.com/plurano/design-system/issues/4); blocks [#2](https://github.com/plurano/design-system/issues/2). |
| 3 | [#2 — Design system per org (tokens, components)](https://github.com/plurano/design-system/issues/2) | Ships the per-organisation token packages and UI components for Plurano, Tekmora and Vidiko on top of the consolidated baseline. | Depends on [#5](https://github.com/plurano/design-system/issues/5). |
| Parallel | [#11 — Add the Name sections to the brand platform pages](https://github.com/plurano/design-system/issues/11) | Adds the `Name` origin sections to [`docs/brand/plurano.md`](brand/plurano.md) and [`docs/brand/vidiko.md`](brand/vidiko.md) once operator input is recorded. | Independent of [#4](https://github.com/plurano/design-system/issues/4), [#5](https://github.com/plurano/design-system/issues/5) and [#2](https://github.com/plurano/design-system/issues/2); blocks the `0.1.0` release. |
| Before release | [#6 — Pick the real repository name before the first release](https://github.com/plurano/design-system/issues/6) | Replaces the working name `design-system` with the permanent Latin-root name before tagging `0.1.0`. | Final gate before the `0.1.0` release; does not block [#4](https://github.com/plurano/design-system/issues/4), [#5](https://github.com/plurano/design-system/issues/5) or [#2](https://github.com/plurano/design-system/issues/2). |
