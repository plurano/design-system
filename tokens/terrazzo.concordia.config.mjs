// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import { defineConfig } from '@terrazzo/cli';
import css from '@terrazzo/plugin-css';
import { CORE_LINT_RULES, transformTokenForCss } from './terrazzo.shared.mjs';

// CSS system colours (Highlight, CanvasText) are dynamic OS-provided keywords
// rather than static colour coordinates, so DTCG 2025.10 colour tokens cannot
// represent them. Reduced-motion zeroes the motion duration token in place.
const CONCORDIA_MEDIA_BLOCKS = [
  '@media (prefers-reduced-motion: reduce) {',
  '  :root {',
  '    --concordia-motion-duration: 0ms;',
  '  }',
  '}',
  '',
  '/* System colours Highlight and CanvasText are CSS keywords, not DTCG colours. */',
  '@media (forced-colors: active) {',
  '  :root {',
  '    --concordia-color-focus-ring: Highlight;',
  '    --concordia-color-border: CanvasText;',
  '  }',
  '}',
].join('\n');

const CONCORDIA_CONTRAST_PAIRS = [
  { foreground: 'concordia.color.text', background: 'concordia.color.surface' },
  { foreground: 'concordia.color.text', background: 'concordia.color.surface-raised' },
  { foreground: 'concordia.color.text-muted', background: 'concordia.color.surface' },
  { foreground: 'concordia.color.text-muted', background: 'concordia.color.surface-raised' },
  { foreground: 'concordia.color.on-accent', background: 'concordia.color.accent' },
  { foreground: 'concordia.color.border', background: 'concordia.color.surface', largeText: true },
  { foreground: 'concordia.color.border', background: 'concordia.color.surface-raised', largeText: true },
  { foreground: 'concordia.color.focus-ring', background: 'concordia.color.surface', largeText: true },
  { foreground: 'concordia.color.focus-ring', background: 'concordia.color.surface-raised', largeText: true },
  { foreground: 'concordia.color.accent', background: 'concordia.color.surface', largeText: true },
  { foreground: 'concordia.color.accent', background: 'concordia.color.surface-raised', largeText: true },
];

export default defineConfig({
  tokens: ['./src/concordia.resolver.json'],
  outDir: './dist/',
  alphabetize: true,
  plugins: [
    css({
      filename: 'concordia.css',
      variableName: (token) => `--${token.id.replaceAll('.', '-')}`,
      transform: transformTokenForCss,
      permutations: [
        {
          input: {},
          prepare: (contents) => `:root {\n  ${contents}\n}\n\n${CONCORDIA_MEDIA_BLOCKS}`,
        },
      ],
    }),
  ],
  lint: {
    build: { enabled: true },
    rules: {
      ...CORE_LINT_RULES,
      'a11y/min-contrast': ['error', { level: 'AA', pairs: CONCORDIA_CONTRAST_PAIRS }],
    },
  },
});
