// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { resolver } from '../dist/index.js';
import {
  compareCssBlocks,
  formatDiffReport,
  normalizeCssValue,
  parseCssBlocks,
} from './lib/parse-css.mjs';

const TEST_DIR = path.dirname(fileURLToPath(import.meta.url));
const DIST_DIR = path.resolve(TEST_DIR, '../dist');
const EXPECTED = JSON.parse(fs.readFileSync(path.join(TEST_DIR, 'expected.json'), 'utf8'));

function assertThemeMatchesExpected(themeName, themeSpec) {
  const cssPath = path.join(DIST_DIR, themeSpec.file);
  assert.equal(fs.existsSync(cssPath), true, `Missing built CSS file ${themeSpec.file}`);
  const actualBlocks = parseCssBlocks(fs.readFileSync(cssPath, 'utf8'));
  const diff = compareCssBlocks(themeSpec.blocks, actualBlocks);
  const clean =
    diff.missing.length === 0 && diff.extra.length === 0 && diff.different.length === 0;
  assert.equal(clean, true, formatDiffReport(themeName, diff));
}

function formatOklchFromToken(token) {
  assert.equal(token.$type, 'color');
  assert.equal(token.$value.colorSpace, 'oklch');
  const [l, c, h] = token.$value.components;
  return `oklch(${l} ${c} ${h})`;
}

test('expected.json records source repository and 40-char commit SHA for every theme', () => {
  const entries = Object.entries(EXPECTED.themes);
  assert.equal(entries.length, 5);
  for (let i = 0; i < entries.length; i++) {
    const [name, spec] = entries[i];
    assert.match(spec.source.repository, /^https:\/\/github\.com\/.+/);
    assert.match(spec.source.commit, /^[0-9a-f]{40}$/, `Invalid commit SHA on ${name}`);
  }
});

test('built CSS files reproduce every consumer custom property with zero missing, extra, or different values', () => {
  const entries = Object.entries(EXPECTED.themes);
  const expectedFiles = new Set();
  for (let i = 0; i < entries.length; i++) {
    const [themeName, themeSpec] = entries[i];
    expectedFiles.add(themeSpec.file);
    assertThemeMatchesExpected(themeName, themeSpec);
  }
  const actualCssFiles = fs.readdirSync(DIST_DIR).filter((f) => f.endsWith('.css'));
  for (let i = 0; i < actualCssFiles.length; i++) {
    assert.equal(
      expectedFiles.has(actualCssFiles[i]),
      true,
      `Unexpected CSS output file in dist/: ${actualCssFiles[i]}`,
    );
  }
});

test('built JS + .d.ts resolver exposes light/dark values for sveltesentio', () => {
  const dtsPath = path.join(DIST_DIR, 'index.d.ts');
  assert.equal(fs.existsSync(dtsPath), true, 'Missing dist/index.d.ts');
  const dtsText = fs.readFileSync(dtsPath, 'utf8');
  assert.match(dtsText, /"mode":\s*"light"\s*\|\s*"dark"/);
  assert.match(dtsText, /export const resolver:/);

  const light = resolver.apply({ mode: 'light' });
  const dark = resolver.apply({ mode: 'dark' });
  const modes = [
    [':root', light],
    ['.dark', dark],
  ];
  for (let m = 0; m < modes.length; m++) {
    const [selector, resolvedSet] = modes[m];
    const neutralExpected = EXPECTED.themes.neutral.blocks[selector];
    const neutralVars = Object.keys(neutralExpected);
    for (let i = 0; i < neutralVars.length; i++) {
      const cssVar = neutralVars[i];
      const tokenId = `neutral.${cssVar.slice('--color-'.length)}`;
      assert.equal(
        normalizeCssValue(cssVar, formatOklchFromToken(resolvedSet[tokenId])),
        normalizeCssValue(cssVar, neutralExpected[cssVar]),
        `JS mismatch on ${tokenId} (${selector})`,
      );
    }
    const violetExpected = EXPECTED.themes['violet-amber'].blocks[selector];
    const violetVars = Object.keys(violetExpected);
    for (let i = 0; i < violetVars.length; i++) {
      const cssVar = violetVars[i];
      const tokenId = `violet-amber.${cssVar.slice('--color-'.length)}`;
      assert.equal(
        normalizeCssValue(cssVar, formatOklchFromToken(resolvedSet[tokenId])),
        normalizeCssValue(cssVar, violetExpected[cssVar]),
        `JS mismatch on ${tokenId} (${selector})`,
      );
    }
  }
  assert.deepEqual(resolver.listPermutations(), [{ mode: 'light' }, { mode: 'dark' }]);
});

test('planted defect: equivalence check fails and reports missing, extra, and different declarations', () => {
  const expected = {
    ':root': {
      '--color-background': 'oklch(1 0 0)',
      '--color-destructive': 'oklch(0.577 0.245 27.325)',
      '--color-ring': 'oklch(0.708 0 0)',
    },
  };
  const mutatedCss = [
    ':root {',
    '  --color-background: #ffffff;',
    '  --color-destructive: oklch(0.577 0.245 27.33);',
    '  --color-invented: oklch(0.5 0 0);',
    '}',
  ].join('\n');

  const diff = compareCssBlocks(expected, parseCssBlocks(mutatedCss));
  assert.deepEqual(diff.missing, [':root --color-ring']);
  assert.deepEqual(diff.extra, [':root --color-invented']);
  assert.equal(diff.different.length, 2);
  const report = formatDiffReport('planted', diff);
  assert.match(report, /missing \(1\): :root --color-ring/);
  assert.match(report, /extra \(1\): :root --color-invented/);
  assert.match(report, /different \(2\):/);
});
