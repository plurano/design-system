# Typography

Each brand platform record specifies the organisation's primary sans-serif typeface and its monospace companion:

| Organisation | Primary typeface | Monospace companion | Vendored on this site today |
| --- | --- | --- | --- |
| [Plurano](../brand/plurano.md) | `Plus Jakarta Sans` | monospace companion (`JetBrains Mono`) | Yes (`docs/assets/fonts/`) |
| [Tekmora](../brand/tekmora.md) | `Space Grotesk` | monospace companion | Not yet (open until [issue #2](https://github.com/plurano/design-system/issues/2)) |
| [Vidiko](../brand/vidiko.md) | `DM Sans` | `DM Mono` | Not yet (open until [issue #2](https://github.com/plurano/design-system/issues/2)) |

## Self-hosted variable fonts and zero external requests

`mkdocs.yml` sets `theme.font: false` so MkDocs Material makes no connection to `fonts.googleapis.com` or `fonts.gstatic.com`. Instead, `docs/stylesheets/design-system.css` serves Plurano's documentation fonts directly from this repository under the **SIL Open Font License 1.1**:

- **Plus Jakarta Sans** (`@fontsource-variable/plus-jakarta-sans` `5.3.1`, variable weight axis `200–800`, `latin` and `latin-ext` normal `.woff2` subsets) — metadata in [`../assets/fonts/plus-jakarta-sans/vendor.json`](../assets/fonts/plus-jakarta-sans/vendor.json) and licence text in [`../assets/fonts/plus-jakarta-sans/LICENSE`](../assets/fonts/plus-jakarta-sans/LICENSE).
- **JetBrains Mono** (`@fontsource-variable/jetbrains-mono` `5.3.1`, variable weight axis `100–800`, `latin` and `latin-ext` normal `.woff2` subsets) — metadata in [`../assets/fonts/jetbrains-mono/vendor.json`](../assets/fonts/jetbrains-mono/vendor.json) and licence text in [`../assets/fonts/jetbrains-mono/LICENSE`](../assets/fonts/jetbrains-mono/LICENSE).

Because this site permits no external font host, `Space Grotesk`, `DM Sans` and `DM Mono` are listed by name in the brand tables rather than fetched from a third-party CDN. Bundling per-organisation font assets with the shared theme belongs to [issue #2](https://github.com/plurano/design-system/issues/2).

## Live type specimen

<div class="ds-live" data-ds-live="type" markdown>

<div class="ds-live__fallback" markdown>

**Preview of decided values, not a released component.**

| Font family | Package & version | Subsets | Weight range | Licence |
| --- | --- | --- | --- | --- |
| `Plus Jakarta Sans` | `@fontsource-variable/plus-jakarta-sans` `5.3.1` | `latin`, `latin-ext` | `200–800` | SIL OFL 1.1 |
| `JetBrains Mono` | `@fontsource-variable/jetbrains-mono` `5.3.1` | `latin`, `latin-ext` | `100–800` | SIL OFL 1.1 |

</div>

<div data-ds-mount></div>

</div>

## Copyable commands on small screens

For a Material for MkDocs site, load [material-commands.css](../stylesheets/material-commands.css) after the theme. Put the command block inside a container with class `ds-hero__code` or `vx-hero__command`. Long lines wrap visually, so copying a command still yields the original text. The copy button has its own space. Other code blocks keep their original formatting.

Check at 320 pixels with a long URL. The command should fit inside its block, no text should sit under the copy button, and the copied URL should match the source.
