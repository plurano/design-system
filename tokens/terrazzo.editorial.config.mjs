// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import { defineConfig } from '@terrazzo/cli';
import css from '@terrazzo/plugin-css';
import { CORE_LINT_RULES, transformTokenForCss } from './terrazzo.shared.mjs';

export default defineConfig({
  tokens: ['./src/editorial.resolver.json'],
  outDir: './dist/',
  alphabetize: true,
  plugins: [
    css({
      filename: 'editorial.css',
      variableName: (token) => `--${token.id.slice('editorial.'.length)}`,
      transform: transformTokenForCss,
      permutations: [
        {
          input: {},
          prepare: (contents) => `:root {\n  ${contents}\n}`,
        },
      ],
    }),
  ],
  lint: {
    build: { enabled: true },
    rules: CORE_LINT_RULES,
  },
});
