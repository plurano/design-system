<!--
SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
SPDX-License-Identifier: EUPL-1.2
-->

# Design tokens

Design tokens are the named values behind a look: colours, typeface stacks, focus rings, motion and control sizes. This folder is the one shared source for them.

- `src/` holds the tokens as JSON in the format of the Design Tokens Community Group (DTCG, 2025.10).
- `dist/` holds the stylesheets and the typed JavaScript module built from them with Terrazzo 2.11.0.

The values are the ones three projects use today, unchanged. [ADR 0001](../docs/adr/0001-design-token-source.md) explains the format and the tool.

## Status

Nothing is published yet. No npm package is released, and `tokens/package.json` stays `"private": true` without a `name` field until the permanent package name is chosen.

## Import a theme

Import the built stylesheet for one colour theme from `tokens/dist/` in your application entry point or global stylesheet:

```css
/* Pick one theme stylesheet: neutral.css, violet-amber.css, concordia.css, or editorial.css. */
@import "./dist/neutral.css";

/* Optional: add per-interface sizing custom properties (--ui-*) scoped to [data-interface="..."]. */
@import "./dist/interface.css";
```

- `dist/neutral.css` and `dist/violet-amber.css` set light `--color-*` custom properties on `:root` and dark overrides on `.dark`.
- `dist/concordia.css` sets `--concordia-*` custom properties on `:root`, zeroes `--concordia-motion-duration` under `prefers-reduced-motion: reduce`, and maps focus-ring and border colours to CSS system keywords under `forced-colors: active`.
- `dist/editorial.css` sets the editorial `--ink`, paper, accent, and `--font-*` custom properties on `:root`.
- `dist/interface.css` sets `--ui-*` sizing custom properties on `[data-interface="desktop"]`, `[data-interface="10foot"]`, `[data-interface="handheld"]`, and `[data-interface="dashboard"]`.

For JavaScript or TypeScript consumers such as `sveltesentio`, import `resolver` from `tokens/dist/index.js` (typed by `tokens/dist/index.d.ts`) and call `resolver.apply({ mode: "light" })` or `resolver.apply({ mode: "dark" })`.

## Add or change a token

1. Edit the corresponding `*.tokens.json` file in `tokens/src/` (and the matching `*.resolver.json` file only when adding a new token file or modifier). Keep OKLCH colours in `colorSpace: "oklch"` with exact source coordinates, and keep hex colours in `colorSpace: "srgb"` with lowercase six-digit `"hex"`.
2. Update the matching `tokens/terrazzo*.config.mjs` file if a new group or contrast pair needs CSS variable mapping or lint coverage, and update `tokens/test/expected.json` (plus `tokens/test/contrast.test.mjs` for colour-role changes).
3. Rebuild and run the checks below, then commit the updated files in `tokens/src/`, `tokens/dist/`, and `tokens/test/` together so the committed outputs match a clean build.

## Build and test

From the repository root, `make test-tokens` installs, lints and tests. To run the steps one by one, work inside `tokens/` with Node.js and `pnpm@12.14.0`:

```bash
pnpm install --frozen-lockfile
pnpm run lint
pnpm run build
pnpm test
```

You can also run a single test file directly with Node's built-in test runner:

```bash
node --test test/equivalence.test.mjs
node --test test/reproducibility.test.mjs
node --test test/contrast.test.mjs
```

## Sources

Every token value is taken without change from three fleet repositories (pinned in `tokens/test/expected.json`):

- `plurano/sveltesentio` at commit `c48b42302a48973d88fc34a45d76fa7ae22c62ec` — the 19-token `neutral` light/dark theme, the 23-token `violet-amber` (`presetSnatchArr`) light/dark palette, the four `interface` sizing presets (`desktop`, `10foot`, `handheld`, `dashboard`), and the 20 WCAG 2.2 AA text (4.5:1) and non-text (3:1) contrast pairs. Known contrast shortfalls in `neutral` are recorded in `tokens/test/contrast.test.mjs` under issue 4.
- `tekmora/Aegis-OS` at commit `fd5894d6bb9c5987842c05a0b94ea16b77264070` — the 24 `concordia` base tokens (`--concordia-*`) together with the `prefers-reduced-motion` and `forced-colors` media blocks; consumer layout and utility rules (`body`, `:focus-visible`, `.concordia-sr-only`) stay in the consumer.
- `tekmora/20-watts-was-enough` at commit `a9c3505c4860e5b11e8731aeb997be9fbe4d7d7b` — the 19 `editorial` custom properties (16 sRGB colours and the `--font-sans`, `--font-serif`, and `--font-mono` stacks).
