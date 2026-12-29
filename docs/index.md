---
hide:
  - navigation
  - toc
---

<!-- markdownlint-disable MD013 MD033 MD041 -->

<div class="ds-hero" markdown>

<div class="ds-hero__intro" markdown>

<p class="ds-hero__eyebrow">Design tokens released</p>

# Lineamentum

The design system of Plurano, Tekmora and Vidiko: the colours and typefaces their projects share, in one place.

If you build a page or an app for one of these projects, take the values from here, so that it looks like the others and stays readable in light and dark. You can copy the brand colours and typefaces from these pages. The shared app themes are [a package you can install](https://github.com/plurano/lineamentum/releases/latest); the brand colours are not in it. Ready-made components [come later](status.md).

[Get started](start.md){ .md-button .md-button--primary }
[Reference values](reference/index.md){ .md-button }

</div>

<div class="ds-hero__code" markdown>

The Plurano values, ready to copy

```css
:root {
  color-scheme: light;
  --plurano-accent: #9C4221;
  --plurano-font-sans: "Plus Jakarta Sans", system-ui, sans-serif;
  --plurano-font-mono: "JetBrains Mono", ui-monospace, monospace;
}

@media (prefers-color-scheme: dark) {
  :root {
    color-scheme: dark;
    --plurano-accent: #F07A48;
  }
}
```

</div>

</div>

## Start here

<div class="ds-steps" markdown>

1. [Use what works today](start.md): copy the CSS values into your project.
2. [Check the colour pairs](guide/colours.md): see which accent colour is readable on which background.
3. [Inspect the typography](guide/type.md): see the typefaces and how to serve them from your own site.
4. [See what is planned](status.md): what exists today and what comes next.

</div>

<div class="grid cards" markdown>

- **[Plurano brand platform](brand/plurano.md)**

    Library organisation · `#9C4221` / `#F07A48` · `Plus Jakarta Sans` · Latin roots

- **[Tekmora brand platform](brand/tekmora.md)**

    Product organisation · `#0052CC` / `#38BDF8` · `Space Grotesk` · Greek roots

- **[Vidiko brand platform](brand/vidiko.md)**

    Video organisation · `#A34A00` / `#F59E0B` · `DM Sans` + `DM Mono`

- **[Reference table and JSON](reference/index.md)**

    Every value in one table, and as a [JSON file](reference/brands.json) for your scripts

</div>

## See the values in use

<div class="ds-live" data-ds-live="all" markdown>

<div class="ds-live__fallback" markdown>

**Preview of decided values, not a released component.**

| Brand | Role | Light accent | Dark accent | Primary type | Companion type | Mark concept (wordmarks used now) | Tagline |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Plurano](brand/plurano.md) | Library organisation | `#9C4221` | `#F07A48` | `Plus Jakarta Sans` | monospace companion (`JetBrains Mono` on this site) | *Compages* (not drawn yet) | Many components, one craft. |
| [Tekmora](brand/tekmora.md) | Product organisation | `#0052CC` | `#38BDF8` | `Space Grotesk` | monospace companion | *Horos* (not drawn yet) | Evidence before compute. |
| [Vidiko](brand/vidiko.md) | Video organisation | `#A34A00` | `#F59E0B` | `DM Sans` | `DM Mono` | *Raster* (not drawn yet) | See quality before encoding. |

</div>

<div data-ds-mount></div>

</div>
