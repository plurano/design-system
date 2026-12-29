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

/** Fails when a built CSS file misses, adds or changes a value of its origin. */
function assertThemeMatchesExpected(themeName, themeSpec) {
  const cssPath = path.join(DIST_DIR, themeSpec.file);
  assert.equal(fs.existsSync(cssPath), true, `Missing built CSS file ${themeSpec.file}`);
  const actualBlocks = parseCssBlocks(fs.readFileSync(cssPath, 'utf8'));
  const diff = compareCssBlocks(themeSpec.blocks, actualBlocks);
  const clean =
    diff.missing.length === 0 && diff.extra.length === 0 && diff.different.length === 0;
  assert.equal(clean, true, formatDiffReport(themeName, diff));
}

/** Accepts a forward-slash path with a folder in it and no empty, `.` or `..` part. */
function isRelativeRepoPath(candidate) {
  if (typeof candidate !== 'string' || candidate.length === 0) {
    return false;
  }
  if (
    candidate.startsWith('/') ||
    candidate.includes('\\') ||
    path.posix.isAbsolute(candidate) ||
    path.win32.isAbsolute(candidate)
  ) {
    return false;
  }
  const segments = candidate.split('/');
  if (segments.length < 2) {
    return false;
  }
  for (let i = 0; i < segments.length; i++) {
    const seg = segments[i];
    if (seg.length === 0 || seg === '.' || seg === '..') {
      return false;
    }
  }
  return true;
}

/** Checks that a theme names its source repository, full commit and file path. */
function assertValidThemeSource(name, source) {
  assert.match(source.repository, /^https:\/\/github\.com\/[^/]+\/[^/]+$/);
  assert.equal(
    source.repository.endsWith('.git'),
    false,
    `Repository URL on ${name} must not end with .git`,
  );
  assert.match(source.commit, /^[0-9a-f]{40}$/, `Invalid commit SHA on ${name}`);
  assert.equal('snapshot' in source, false, `Legacy snapshot key must be replaced by path on ${name}`);
  assert.equal(
    isRelativeRepoPath(source.path),
    true,
    `Invalid source path on ${name}: ${JSON.stringify(source.path)}`,
  );
}

/** Formats an OKLCH token as CSS and leaves out an alpha of 1. */
function formatOklchFromToken(token) {
  assert.equal(token.$type, 'color');
  assert.equal(token.$value.colorSpace, 'oklch');
  const [l, c, h] = token.$value.components;
  const alpha = token.$value.alpha ?? 1;
  assert.equal(typeof alpha, 'number');
  return alpha === 1 ? `oklch(${l} ${c} ${h})` : `oklch(${l} ${c} ${h} / ${alpha})`;
}

/** Lists the expected token id and CSS value of both palettes for one selector. */
function collectExpectedPaletteEntries(selector, themes) {
  const prefixes = ['neutral', 'violet-amber'];
  const entries = [];
  for (let p = 0; p < prefixes.length; p++) {
    const prefix = prefixes[p];
    const block = themes[prefix].blocks[selector];
    const cssVars = Object.keys(block);
    for (let i = 0; i < cssVars.length; i++) {
      const cssVar = cssVars[i];
      entries.push({
        tokenId: `${prefix}.${cssVar.slice('--color-'.length)}`,
        cssVar,
        expectedCss: block[cssVar],
      });
    }
  }
  return entries;
}

/** Fails when the JavaScript module has other tokens or values than the origin in one mode. */
function assertResolvedModeMatchesExpected(selector, resolvedSet, themes) {
  const expectedEntries = collectExpectedPaletteEntries(selector, themes);
  const expectedIds = [];
  for (let i = 0; i < expectedEntries.length; i++) {
    expectedIds.push(expectedEntries[i].tokenId);
  }
  expectedIds.sort();
  assert.deepEqual(
    Object.keys(resolvedSet).sort(),
    expectedIds,
    `Token ID set mismatch (${selector})`,
  );
  for (let i = 0; i < expectedEntries.length; i++) {
    const { tokenId, cssVar, expectedCss } = expectedEntries[i];
    assert.equal(
      normalizeCssValue(cssVar, formatOklchFromToken(resolvedSet[tokenId])),
      normalizeCssValue(cssVar, expectedCss),
      `JS mismatch on ${tokenId} (${selector})`,
    );
  }
}

test('expected.json records source repository, 40-char commit SHA, and relative path for every theme', () => {
  const entries = Object.entries(EXPECTED.themes);
  assert.equal(entries.length, 5);
  for (let i = 0; i < entries.length; i++) {
    const [name, spec] = entries[i];
    assertValidThemeSource(name, spec.source);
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
  assertResolvedModeMatchesExpected(':root', light, EXPECTED.themes);
  assertResolvedModeMatchesExpected('.dark', dark, EXPECTED.themes);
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

test('planted defect: metadata check rejects .git repository suffix and non-relative or flat source paths', () => {
  const valid = {
    repository: 'https://github.com/tekmora/Aegis-OS',
    commit: 'fd5894d6bb9c5987842c05a0b94ea16b77264070',
    path: 'ui/concordia-tokens/concordia-tokens.css',
  };
  assertValidThemeSource('concordia', valid);

  assert.throws(
    () => assertValidThemeSource('concordia', { ...valid, repository: `${valid.repository}.git` }),
    /must not end with \.git/,
  );
  assert.throws(() => assertValidThemeSource('concordia', { ...valid, path: '' }), /Invalid source path/);
  assert.throws(
    () => assertValidThemeSource('concordia', { ...valid, path: 'concordia-tokens.css' }),
    /Invalid source path/,
  );
  assert.throws(
    () => assertValidThemeSource('concordia', { ...valid, path: '/ui/concordia-tokens.css' }),
    /Invalid source path/,
  );
  assert.throws(
    () => assertValidThemeSource('concordia', { ...valid, path: '../ui/concordia-tokens.css' }),
    /Invalid source path/,
  );
  assert.throws(
    () => assertValidThemeSource('concordia', { ...valid, snapshot: 'concordia-tokens.css' }),
    /Legacy snapshot key/,
  );
});

test('planted defect: JS resolver check fails on extra token ID, missing token ID, and alpha 0.5', () => {
  const light = resolver.apply({ mode: 'light' });

  const withExtra = {
    ...light,
    'neutral.invented': light['neutral.background'],
  };
  assert.throws(
    () => assertResolvedModeMatchesExpected(':root', withExtra, EXPECTED.themes),
    /Token ID set mismatch \(:root\)/,
  );

  const { 'neutral.ring': _omitted, ...withMissing } = light;
  assert.throws(
    () => assertResolvedModeMatchesExpected(':root', withMissing, EXPECTED.themes),
    /Token ID set mismatch \(:root\)/,
  );

  const withAlpha = {
    ...light,
    'neutral.background': {
      ...light['neutral.background'],
      $value: { ...light['neutral.background'].$value, alpha: 0.5 },
    },
  };
  assert.throws(
    () => assertResolvedModeMatchesExpected(':root', withAlpha, EXPECTED.themes),
    /JS mismatch on neutral\.background \(:root\)/,
  );

  const withImplicitOpaqueAlpha = {
    ...light,
    'neutral.background': {
      $type: 'color',
      $value: {
        colorSpace: 'oklch',
        components: light['neutral.background'].$value.components,
      },
    },
  };
  assertResolvedModeMatchesExpected(':root', withImplicitOpaqueAlpha, EXPECTED.themes);
});
