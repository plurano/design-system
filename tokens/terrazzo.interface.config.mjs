// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import { defineConfig } from '@terrazzo/cli';
import css from '@terrazzo/plugin-css';
import { CORE_LINT_RULES, transformTokenForCss } from './terrazzo.shared.mjs';

const INTERFACE_PRESETS = ['desktop', '10foot', 'handheld', 'dashboard'];

export default defineConfig({
  tokens: ['./src/interface.resolver.json'],
  outDir: './dist/',
  alphabetize: true,
  plugins: [
    css({
      filename: 'interface.css',
      variableName: (token) => `--${token.id.replaceAll('.', '-')}`,
      transform: transformTokenForCss,
      permutations: INTERFACE_PRESETS.map((preset) => ({
        input: { interface: preset },
        prepare: (contents) => `[data-interface="${preset}"] {\n  ${contents}\n}`,
      })),
    }),
  ],
  lint: {
    build: { enabled: true },
    rules: CORE_LINT_RULES,
  },
});
