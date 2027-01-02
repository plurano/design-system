<!--
SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
SPDX-License-Identifier: EUPL-1.2
-->

# Design tokens

Design tokens are the named values behind a look: colours, typeface stacks, focus rings, motion and control sizes. This folder is the one shared source for them.

- `src/` holds the tokens as JSON in the format of the Design Tokens Community Group (DTCG, 2025.10).
- `dist/` holds the stylesheets and the typed JavaScript module built from them with Terrazzo 2.11.0.

The values are the ones three projects use today, with five corrections listed below. [ADR 0001](https://github.com/plurano/lineamentum/blob/main/docs/adr/0001-design-token-source.md) explains the format and the tool.

## Contrast

`neutral`, `violet-amber`, `concordia` and `editorial` meet WCAG 2.2 AA for their colour pairs in `test/contrast.test.mjs`: 4.5:1 for text, 3:1 for control outlines and focus rings. Each pair is measured as written and as the 8-bit colours a screen shows; the lower ratio counts. `neutral` and `violet-amber` are measured in light and dark. `concordia` has one mode and is measured in it. A measured pair that falls short fails the test.

`editorial` has one mode too. Its dark text colours and its blue focus outline are measured on the four light surfaces only. On the dark `shell`, use `green-bright` or `paper` for text; these two are measured there and are too faint on the light surfaces. `amber`, `line` and `line-dark` are not for text on the light surfaces. The same test checks sizes: at least 24 px for the smallest target of each interface and of `concordia`, and at least 2 px for the focus outline of `concordia`. The other themes set no outline width. These checks cover the token values, not a finished page.

Five values of the neutral theme were corrected for this:

| Mode | Token | Before | Now | Why |
| --- | --- | --- | --- | --- |
| Light | `muted-foreground` | `oklch(0.556 0 0)` | `oklch(0.546 0 0)` | Text on the muted surface had 4.34:1. |
| Light | `input` | `oklch(0.922 0 0)` | `oklch(0.64 0 0)` | The outline of a field had 1.26:1. |
| Light | `ring` | `oklch(0.708 0 0)` | `oklch(0.64 0 0)` | The focus ring had 2.59:1. |
| Dark | `input` | `oklch(0.269 0 0)` | `oklch(0.55 0 0)` | The outline of a field had 1.19:1 on a card. |
| Dark | `destructive-foreground` | `oklch(0.985 0 0)` | `oklch(0.145 0 0)` | Light text on the red had 2.75:1. The red stays, because it is also used as text. |

Use `border` for decoration only. It is too faint to be the only sign of where a control is.

## Status

The package is called `@lineamentum/tokens`. It is not on npm: download the `.tgz` file from the [releases page](https://github.com/plurano/lineamentum/releases/latest) and run `npm install` with the path of that file. `"private": true` in `tokens/package.json` keeps it from being sent to npm by accident. [Releasing](https://github.com/plurano/lineamentum/blob/main/docs/guide/releasing.md) explains how a release is made.

## Import a theme

Import the stylesheet for one colour theme in your global stylesheet:

```css
/* Pick one theme stylesheet: neutral.css, violet-amber.css, concordia.css, or editorial.css. */
@import "@lineamentum/tokens/neutral.css";

/* Optional: add per-interface sizing custom properties (--ui-*) scoped to [data-interface="..."]. */
@import "@lineamentum/tokens/interface.css";
```

The package name works once the package is installed. In a checkout of this repository, use the same files from `tokens/dist/`.

- `neutral.css` and `violet-amber.css` set light `--color-*` custom properties on `:root` and dark overrides on `.dark`.
- `concordia.css` sets `--concordia-*` custom properties on `:root`, zeroes `--concordia-motion-duration` under `prefers-reduced-motion: reduce`, and maps focus-ring and border colours to CSS system keywords under `forced-colors: active`.
- `editorial.css` sets the editorial `--ink`, paper, accent, and `--font-*` custom properties on `:root`.
- `interface.css` sets `--ui-*` sizing custom properties on `[data-interface="desktop"]`, `[data-interface="10foot"]`, `[data-interface="handheld"]`, and `[data-interface="dashboard"]`.

In JavaScript or TypeScript, read the values through `resolver`; the types come with the package:

```js
import { resolver } from "@lineamentum/tokens";

const light = resolver.apply({ mode: "light" });
const dark = resolver.apply({ mode: "dark" });
```

## Add or change a token

1. Edit the corresponding `*.tokens.json` file in `tokens/src/` (and the matching `*.resolver.json` file only when adding a new token file or modifier). Keep OKLCH colours in `colorSpace: "oklch"` with exact source coordinates, and keep hex colours in `colorSpace: "srgb"` with lowercase six-digit `"hex"`.
2. Update the matching `tokens/terrazzo*.config.mjs` file if a new group or contrast pair needs CSS variable mapping or lint coverage, and update `tokens/test/expected.json` (plus `tokens/test/contrast.test.mjs` for colour-role changes).
3. Rebuild and run the checks below, then commit the updated files in `tokens/src/`, `tokens/dist/`, and `tokens/test/` together so the committed outputs match a clean build.

## Build and test

From the repository root, `make test-tokens` installs, lints and tests. To run the steps one by one, work inside `tokens/` with Node.js and the pnpm version named in `package.json`:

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

## Drift check

Some projects still keep their own copy of a theme. In a checkout of this repository, `pnpm run drift` in `tokens/` fetches the newest version of each copy and names every token that differs from the package: another value, missing, extra or, in CSS, set in several places that follow each other in another order. The order of different tokens inside one block changes nothing and is not reported. The known accessibility corrections are listed apart, either as still open or as taken over by the project. The files are read as text and never run.

In the TypeScript files the check reads the entries of the token objects. All other text of those files must equal the known text in `drift/known/`, where a line such as `@@ lightTokens @@` stands for the entries of one object. Any other text, even a new comment, gives exit code 2. Then read the change in the project: if it changes no token and adds none, copy the new text into the file in `drift/known/`; otherwise teach `drift/read.mjs` to read it.

In the CSS files the check reads the custom properties. Lightning CSS parses the files with the CSS parser of Firefox, so a token is found however the spaces, comments and brackets are written. Text that this parser must skip or repair, an import other than `tailwindcss`, and a kind of rule the files do not use today, such as `@property` or `@layer`, give exit code 2, because they can change a token without declaring it. These limits also stop on harmless text; that is intended, because a stop is seen and a missed change is not. The parser rounds long numbers, so a number of more than seven characters or with an exponent gives exit code 2. So do a backslash anywhere in the file, a longer name that ends in `url(`, and more than 1000 opening brackets. A comment, string or bracket that is still open at the end of the file ends there, as the CSS standard says. Equal numbers, times and hex colours in another spelling, such as `.5rem` for `0.5rem`, `.15s` for `150ms` or `#FFF` for `#ffffff`, other spaces or comments, and the font names `Consolas`, `Georgia` and `Palatino` with or without quotes are no drift. Any other spelling of the same value is reported: `rgb(...)` for a hex colour, or a keyword in other letter case. It finds a changed token everywhere, but a new property only in a block the theme already has, with the same selector and media query, or in a rule nested there. It does not read files that a stylesheet imports. The product name of a palette is not compared.

A download that fails on the network, with a server error or because of a request limit (HTTP 429) is tried once more. The check first waits as long as the server asks, or one minute when a limit names no time. If the server asks for more than one minute, or in another form than whole seconds, the check gives that file up with exit code 2.

- Exit code 0: no drift.
- Exit code 1: drift.
- Exit code 2: a file could not be fetched or understood, and the other files are still checked; or the check itself could not start.

`pnpm run drift --from DIR` reads `DIR/<owner>/<repository>/<path>` in place of the network. The list `COPIES` in `drift/check.mjs` names the themes that are checked. When a project reads its tokens from the package, take its theme off that list. The workflow `Token drift` runs the check every Monday and on request.

## Sources

Every token value comes from three fleet repositories, pinned in `tokens/test/expected.json`. The same file lists the corrections, and the test accepts no other difference:

- `plurano/sveltesentio` at commit `c48b42302a48973d88fc34a45d76fa7ae22c62ec` — the 19-token `neutral` light/dark theme, the 23-token `violet-amber` (`presetSnatchArr`) light/dark palette, the four `interface` sizing presets (`desktop`, `10foot`, `handheld`, `dashboard`), and 20 of the 22 contrast pairs.
- `tekmora/Aegis-OS` at commit `fd5894d6bb9c5987842c05a0b94ea16b77264070` — the 24 `concordia` base tokens (`--concordia-*`) together with the `prefers-reduced-motion` and `forced-colors` media blocks; consumer layout and utility rules (`body`, `:focus-visible`, `.concordia-sr-only`) stay in the consumer.
- `tekmora/20-watts-was-enough` at commit `a9c3505c4860e5b11e8731aeb997be9fbe4d7d7b` — the 19 `editorial` custom properties (16 sRGB colours and the `--font-sans`, `--font-serif`, and `--font-mono` stacks).
