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

/** Fails when a built CSS file misses, adds, reorders or changes a value of its origin. */
function assertThemeMatchesExpected(themeName, themeSpec) {
  const cssPath = path.join(DIST_DIR, themeSpec.file);
  assert.equal(fs.existsSync(cssPath), true, `Missing built CSS file ${themeSpec.file}`);
  const actualBlocks = parseCssBlocks(fs.readFileSync(cssPath, 'utf8'));
  const diff = compareCssBlocks(themeSpec.blocks, actualBlocks);
  const clean =
    diff.missing.length === 0 &&
    diff.extra.length === 0 &&
    diff.different.length === 0 &&
    diff.order === null;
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

/** Replaces one substring and asserts that the text actually changed. */
function replaceRequired(source, target, replacement) {
  const mutated = source.replace(target, replacement);
  assert.notEqual(mutated, source, `Expected mutation of ${JSON.stringify(target)} to change input`);
  return mutated;
}

test('planted defect: comment marks inside the quoted font name of editorial.css report different', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.editorial.blocks;
  const mutatedCss = replaceRequired(editorialCss, '"Aptos"', '"Ap/* changed font */tos"');

  const diff = compareCssBlocks(expectedBlocks, parseCssBlocks(mutatedCss));
  assert.deepEqual(diff, {
    missing: [],
    extra: [],
    different: [
      {
        key: ':root --font-sans',
        expected: expectedBlocks[':root']['--font-sans'],
        actual: '"Ap/* changed font */tos", "Segoe UI Variable", "Segoe UI", sans-serif',
      },
    ],
    order: null,
  });
});

test('planted defect: semicolons, braces, and commas inside a quoted font name report different without throwing', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.editorial.blocks;

  const delimiterCss = replaceRequired(editorialCss, '"Aptos"', '"Aptos; { }, Pro"');
  assert.deepEqual(compareCssBlocks(expectedBlocks, parseCssBlocks(delimiterCss)), {
    missing: [],
    extra: [],
    different: [
      {
        key: ':root --font-sans',
        expected: expectedBlocks[':root']['--font-sans'],
        actual: '"Aptos; { }, Pro", "Segoe UI Variable", "Segoe UI", sans-serif',
      },
    ],
    order: null,
  });

  const mergedCommaCss = replaceRequired(
    editorialCss,
    '"Palatino", "Georgia"',
    '"Palatino, Georgia"',
  );
  assert.deepEqual(compareCssBlocks(expectedBlocks, parseCssBlocks(mergedCommaCss)), {
    missing: [],
    extra: [],
    different: [
      {
        key: ':root --font-serif',
        expected: expectedBlocks[':root']['--font-serif'],
        actual: '"Iowan Old Style", "Palatino Linotype", "Palatino, Georgia", serif',
      },
    ],
    order: null,
  });
});

test('planted defect: whitespace inside a quoted string stays significant in comparison', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.editorial.blocks;

  const spacedQuoteCss = replaceRequired(editorialCss, '"Iowan Old Style"', '"Iowan  Old  Style"');
  assert.deepEqual(compareCssBlocks(expectedBlocks, parseCssBlocks(spacedQuoteCss)), {
    missing: [],
    extra: [],
    different: [
      {
        key: ':root --font-serif',
        expected: expectedBlocks[':root']['--font-serif'],
        actual: '"Iowan  Old  Style", "Palatino Linotype", "Palatino", "Georgia", serif',
      },
    ],
    order: null,
  });

  const baseLabelCss = ':root { --label: "two words"; }';
  const spacedLabelCss = replaceRequired(baseLabelCss, '"two words"', '"two  words"');
  assert.deepEqual(compareCssBlocks(parseCssBlocks(baseLabelCss), parseCssBlocks(spacedLabelCss)), {
    missing: [],
    extra: [],
    different: [{ key: ':root --label', expected: '"two words"', actual: '"two  words"' }],
    order: null,
  });
});

test('planted defect: real CSS comments between and inside declarations produce no diff', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.editorial.blocks;
  const withBetween = replaceRequired(
    editorialCss,
    '  --blue: #176b91;',
    '  /* comment between declarations */\n  --blue: /* comment inside value */ #176b91 /* trailing comment */;',
  );
  const commentedCss = replaceRequired(
    withBetween,
    '"Aptos", "Segoe UI Variable"',
    '"Aptos"/* tight comment */, /* spaced comment */ "Segoe UI Variable"',
  );

  const diff = compareCssBlocks(expectedBlocks, parseCssBlocks(commentedCss));
  assert.deepEqual(diff, {
    missing: [],
    extra: [],
    different: [],
    order: null,
  });
});

test('planted defect: swapping whole :root and .dark blocks of neutral.css fails on order', () => {
  const neutralCss = fs.readFileSync(path.join(DIST_DIR, 'neutral.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.neutral.blocks;
  const rootStart = neutralCss.indexOf(':root {');
  const darkStart = neutralCss.indexOf('.dark {');
  assert.equal(rootStart >= 0 && darkStart > rootStart, true);

  const header = neutralCss.slice(0, rootStart);
  const rootBlock = neutralCss.slice(rootStart, darkStart).trim();
  const darkBlock = neutralCss.slice(darkStart).trim();
  const swappedCss = `${header}${darkBlock}\n\n${rootBlock}\n`;
  assert.notEqual(swappedCss, neutralCss);

  const diff = compareCssBlocks(expectedBlocks, parseCssBlocks(swappedCss));
  assert.deepEqual(diff, {
    missing: [],
    extra: [],
    different: [],
    order: {
      expected: [':root', '.dark'],
      actual: ['.dark', ':root'],
    },
  });
  assert.match(
    formatDiffReport('neutral', diff),
    /order: expected \[:root, \.dark\], got \[\.dark, :root\]/,
  );

  const swappedSpec = {
    ...EXPECTED.themes.neutral,
    blocks: { '.dark': expectedBlocks['.dark'], ':root': expectedBlocks[':root'] },
  };
  assert.throws(
    () => assertThemeMatchesExpected('neutral', swappedSpec),
    /order: expected \[\.dark, :root\], got \[:root, \.dark\]/,
  );
});

test('planted defect: moving a media override of concordia.css before :root fails on order', () => {
  const concordiaCss = fs.readFileSync(path.join(DIST_DIR, 'concordia.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.concordia.blocks;
  const rootStart = concordiaCss.indexOf(':root {');
  const reducedStart = concordiaCss.indexOf('@media (prefers-reduced-motion: reduce)');
  const forcedStart = concordiaCss.indexOf('/* System colours');
  assert.equal(rootStart >= 0 && reducedStart > rootStart && forcedStart > reducedStart, true);

  const header = concordiaCss.slice(0, rootStart);
  const rootBlock = concordiaCss.slice(rootStart, reducedStart).trim();
  const reducedBlock = concordiaCss.slice(reducedStart, forcedStart).trim();
  const forcedBlock = concordiaCss.slice(forcedStart).trim();
  const reorderedCss = `${header}${reducedBlock}\n\n${rootBlock}\n\n${forcedBlock}\n`;
  assert.notEqual(reorderedCss, concordiaCss);

  const diff = compareCssBlocks(expectedBlocks, parseCssBlocks(reorderedCss));
  assert.deepEqual(diff, {
    missing: [],
    extra: [],
    different: [],
    order: {
      expected: [
        ':root',
        '@media (prefers-reduced-motion: reduce) > :root',
        '@media (forced-colors: active) > :root',
      ],
      actual: [
        '@media (prefers-reduced-motion: reduce) > :root',
        ':root',
        '@media (forced-colors: active) > :root',
      ],
    },
  });
  assert.match(
    formatDiffReport('concordia', diff),
    /order: expected \[:root, @media \(prefers-reduced-motion: reduce\) > :root, @media \(forced-colors: active\) > :root\]/,
  );
});

test('planted defect: duplicate block, duplicate declaration, unclosed block or comment, deep nesting, and malformed CSS throw', () => {
  const neutralCss = fs.readFileSync(path.join(DIST_DIR, 'neutral.css'), 'utf8');
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');

  const duplicateBlockCss = `${neutralCss}\n:root {\n  --color-extra: oklch(0.5 0 0);\n}\n`;
  assert.notEqual(duplicateBlockCss, neutralCss);
  assert.throws(() => parseCssBlocks(duplicateBlockCss), /Duplicate CSS block ":root"/);

  const duplicateDeclCss = replaceRequired(
    editorialCss,
    '  --ink: #17231b;',
    '  --ink: #17231b;\n  --ink: #000000;',
  );
  assert.throws(() => parseCssBlocks(duplicateDeclCss), /Duplicate declaration "--ink"/);

  const lastBrace = editorialCss.lastIndexOf('}');
  assert.equal(lastBrace > 0, true);
  const unclosedBlockCss = editorialCss.slice(0, lastBrace);
  assert.notEqual(unclosedBlockCss, editorialCss);
  assert.throws(() => parseCssBlocks(unclosedBlockCss), /Unclosed/i);

  const unclosedCommentCss = `${editorialCss}\n/* unclosed comment`;
  assert.notEqual(unclosedCommentCss, editorialCss);
  assert.throws(() => parseCssBlocks(unclosedCommentCss), /Unclosed/i);

  const malformedDeclCss = replaceRequired(editorialCss, '--ink: #17231b;', '--ink #17231b;');
  assert.throws(() => parseCssBlocks(malformedDeclCss));

  const missingPropCss = replaceRequired(editorialCss, '--ink: #17231b;', ': #17231b;');
  assert.throws(() => parseCssBlocks(missingPropCss), /Malformed CSS declaration/);

  const baseNested = ':root { --ink: #17231b; }';
  const tooDeepCss = `@layer a { @media screen { @supports (color: red) { .scope { ${baseNested} } } } }`;
  assert.notEqual(tooDeepCss, baseNested);
  assert.throws(() => parseCssBlocks(tooDeepCss), /nesting depth exceeds bound 4/);
});

test('planted defect: a no-break space in or around an unquoted font name reports different', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const spacedCss = replaceRequired(editorialCss, '"Cascadia Mono"', 'Cascadia Mono');
  const spacedBlocks = parseCssBlocks(spacedCss);
  const planted = ['Cascadia\u00a0Mono', '\u00a0Cascadia Mono', 'Cascadia Mono\u00a0', 'Cascadia\u000bMono'];
  for (const name of planted) {
    const mutatedCss = replaceRequired(editorialCss, '"Cascadia Mono"', name);
    const diff = compareCssBlocks(spacedBlocks, parseCssBlocks(mutatedCss));
    assert.deepEqual(
      diff.different.map((d) => d.key),
      [':root --font-mono'],
      JSON.stringify(name),
    );
  }
  for (const name of ['Cascadia\tMono', 'Cascadia\n    Mono', ' Cascadia \f\r\n Mono ']) {
    const equalCss = replaceRequired(editorialCss, '"Cascadia Mono"', name);
    const diff = compareCssBlocks(spacedBlocks, parseCssBlocks(equalCss));
    assert.deepEqual(diff, { missing: [], extra: [], different: [], order: null }, JSON.stringify(name));
  }
});

test('planted defect: anything but one colon between property and value never passes', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  for (const separator of [' /: ', ' /* note */ /: ', ' x: ', '\u00a0 : ', ' \u00a0: ']) {
    const malformedCss = replaceRequired(editorialCss, '--ink: #17231b;', `--ink${separator}#17231b;`);
    const readsAsExpected = () => {
      const diff = compareCssBlocks(EXPECTED.themes.editorial.blocks, parseCssBlocks(malformedCss));
      assert.deepEqual(diff, { missing: [], extra: [], different: [], order: null });
    };
    assert.throws(readsAsExpected, JSON.stringify(separator));
  }
  assert.throws(
    () => parseCssBlocks(replaceRequired(editorialCss, '--ink: #17231b;', '--ink /: #17231b;')),
    /Malformed CSS declaration/,
  );
  for (const separator of [' /**/: ', ':', '\n  :\t', ' /* a: b */ : /* c */ ']) {
    const validCss = replaceRequired(editorialCss, '--ink: #17231b;', `--ink${separator}#17231b;`);
    const diff = compareCssBlocks(EXPECTED.themes.editorial.blocks, parseCssBlocks(validCss));
    assert.deepEqual(diff, { missing: [], extra: [], different: [], order: null }, JSON.stringify(separator));
  }
});

test('planted defect: adding !important to a declaration reports different', () => {
  const neutralCss = fs.readFileSync(path.join(DIST_DIR, 'neutral.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.neutral.blocks;
  const importantCss = replaceRequired(
    neutralCss,
    '--color-background: oklch(1 0 0);',
    '--color-background: oklch(1 0 0) !important;',
  );

  const diff = compareCssBlocks(expectedBlocks, parseCssBlocks(importantCss));
  assert.deepEqual(diff, {
    missing: [],
    extra: [],
    different: [
      {
        key: ':root --color-background',
        expected: 'oklch(1 0 0)',
        actual: 'oklch(1 0 0) !important',
      },
    ],
    order: null,
  });
});
