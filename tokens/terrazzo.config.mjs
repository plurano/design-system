// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import { defineConfig } from '@terrazzo/cli';
import css from '@terrazzo/plugin-css';
import js from '@terrazzo/plugin-js';
import { CORE_LINT_RULES, transformTokenForCss } from './terrazzo.shared.mjs';

const PALETTE_TEXT_PAIRS = [
  ['foreground', 'background'],
  ['foreground', 'card'],
  ['card-foreground', 'card'],
  ['popover-foreground', 'popover'],
  ['muted-foreground', 'background'],
  ['muted-foreground', 'card'],
  ['muted-foreground', 'muted'],
  ['primary-foreground', 'primary'],
  ['secondary-foreground', 'secondary'],
  ['accent-foreground', 'accent'],
  ['destructive-foreground', 'destructive'],
  ['brand-foreground', 'brand'],
  ['nav-active-foreground', 'nav-active'],
  ['foreground', 'muted'],
];

const PALETTE_NON_TEXT_PAIRS = [
  ['input', 'background'],
  ['input', 'card'],
  ['ring', 'background'],
  ['ring', 'card'],
  ['brand', 'background'],
  ['primary', 'background'],
];

// Known neutral light-mode shortfalls tracked under issue 4; verified with
// exact ratios and bidirectional checks in test/contrast.test.mjs.
const NEUTRAL_LIGHT_SHORTFALLS = new Set([
  'muted-foreground/muted',
  'input/background',
  'input/card',
  'ring/background',
  'ring/card',
]);

const NEUTRAL_EXTRA_PALETTE_KEYS = new Set([
  'brand',
  'brand-foreground',
  'nav-active',
  'nav-active-foreground',
]);

/**
 * Lists the contrast pairs of one theme for the min-contrast rule.
 * Skips every pair that names a skipped key or is listed in skipPairs.
 */
function buildThemeContrastPairs(prefix, skipKeys, skipPairs) {
  const pairs = [];
  for (const [fg, bg] of PALETTE_TEXT_PAIRS) {
    if (skipKeys?.has(fg) || skipKeys?.has(bg) || skipPairs?.has(`${fg}/${bg}`)) {
      continue;
    }
    pairs.push({ foreground: `${prefix}.${fg}`, background: `${prefix}.${bg}` });
  }
  for (const [fg, bg] of PALETTE_NON_TEXT_PAIRS) {
    if (skipKeys?.has(fg) || skipKeys?.has(bg) || skipPairs?.has(`${fg}/${bg}`)) {
      continue;
    }
    pairs.push({
      foreground: `${prefix}.${fg}`,
      background: `${prefix}.${bg}`,
      largeText: true,
    });
  }
  return pairs;
}

/** Writes light values under `:root` and dark values under `.dark`. */
function lightDarkPermutations() {
  return [
    {
      input: { mode: 'light' },
      prepare: (contents) => `:root {\n  ${contents}\n}`,
    },
    {
      input: { mode: 'dark' },
      prepare: (contents) => `.dark {\n  ${contents}\n}`,
    },
  ];
}

// Note: Terrazzo 2.11.0 runs a11y/min-contrast only on the resolver's default
// permutation (mode: "light"); dark-mode pairs and issue-4 shortfall ratios
// are verified across all permutations in test/contrast.test.mjs with culori.
const PALETTE_MIN_CONTRAST_PAIRS = [
  ...buildThemeContrastPairs('violet-amber'),
  ...buildThemeContrastPairs('neutral', NEUTRAL_EXTRA_PALETTE_KEYS, NEUTRAL_LIGHT_SHORTFALLS),
];

export default defineConfig({
  tokens: ['./src/palettes.resolver.json'],
  outDir: './dist/',
  alphabetize: true,
  plugins: [
    css({
      filename: 'neutral.css',
      include: ['neutral.**'],
      variableName: (token) => `--color-${token.id.slice('neutral.'.length)}`,
      transform: transformTokenForCss,
      permutations: lightDarkPermutations(),
    }),
    css({
      filename: 'violet-amber.css',
      include: ['violet-amber.**'],
      variableName: (token) => `--color-${token.id.slice('violet-amber.'.length)}`,
      transform: transformTokenForCss,
      permutations: lightDarkPermutations(),
    }),
    js({
      filename: 'index.js',
    }),
  ],
  lint: {
    build: { enabled: true },
    rules: {
      ...CORE_LINT_RULES,
      'a11y/min-contrast': ['error', { level: 'AA', pairs: PALETTE_MIN_CONTRAST_PAIRS }],
    },
  },
});
