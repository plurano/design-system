# ADR-0001: Design tokens in the DTCG format, built with Terrazzo

- **Status**: Accepted
- **Date**: 2026-12-29
- **Authors**: Lineamentum maintainers

## Context

Three projects each keep their own copy of colours, typeface stacks and control sizes: Sveltesentio, Aegis-OS and 20 Watts Was Enough. A correction in one copy does not reach the others. One shared source has to serve plain CSS and TypeScript, keep OKLCH colours exactly as written, and hold light and dark values side by side.

## Decision

The tokens are JSON files in the format of the Design Tokens Community Group (DTCG), version 2025.10, under `tokens/src/`. Terrazzo 2.11.0 builds CSS custom properties and a typed JavaScript module from them.

- The DTCG format is an open specification, so the source is not tied to the tool.
- Terrazzo reads the 2025.10 colour objects and resolver files, which describe light and dark as variants of one set.
- The built files in `tokens/dist/` are committed. A test builds them again and fails when a byte differs.
- The move itself changes no value. A test compares each built value with the value in the project it came from. A correction is listed by name in `tokens/test/expected.json`.

## Consequences

- **Positive**: one correction reaches every project that uses the shared files, and contrast is measured in one place.
- **Negative**: the neutral theme came with eleven contrast shortfalls. Correcting them changes five values, so projects that use this theme look slightly different after they switch.
- **Negative**: changing a token needs Node.js and pnpm. Using the built files needs neither.

## When to look again

Look at this decision again when Terrazzo stops following the DTCG format, or when a project needs an output that Terrazzo cannot build.
