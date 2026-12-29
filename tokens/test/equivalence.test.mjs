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

// The blocks hold the values of the source project. A correction names the one
// value it replaces, so any other difference still fails.
export function applyCorrections(blocks, corrections) {
  assert.equal(blocks !== null && typeof blocks === 'object', true, 'Invalid blocks object');
  assert.equal(Array.isArray(corrections), true, 'Invalid corrections list');
  const result = structuredClone(blocks);
  const seen = new Set();
  for (let i = 0; i < corrections.length; i++) {
    const entry = corrections[i];
    assert.equal(
      entry !== null && typeof entry === 'object',
      true,
      `Invalid correction entry at index ${i}`,
    );
    const { selector, property, source, value } = entry;
    assert.equal(typeof selector, 'string', `Invalid correction selector ${String(selector)}`);
    assert.equal(
      typeof property,
      'string',
      `Invalid correction property ${selector} ${String(property)}`,
    );
    assert.equal(typeof source, 'string', `Invalid correction source ${selector} ${property}`);
    assert.equal(typeof value, 'string', `Invalid correction value ${selector} ${property}`);
    assert.equal(
      Object.hasOwn(blocks, selector) &&
        blocks[selector] !== null &&
        typeof blocks[selector] === 'object',
      true,
      `Unknown correction selector ${selector}`,
    );
    assert.equal(
      Object.hasOwn(blocks[selector], property),
      true,
      `Unknown correction property ${selector} ${property}`,
    );
    const key = JSON.stringify([selector, property]);
    assert.equal(seen.has(key), false, `Duplicate correction ${selector} ${property}`);
    seen.add(key);
    assert.equal(blocks[selector][property], source, `Stale correction ${selector} ${property}`);
    assert.notEqual(
      normalizeCssValue(property, source),
      normalizeCssValue(property, value),
      `Empty correction ${selector} ${property}`,
    );
    result[selector][property] = value;
  }
  return result;
}

for (const spec of Object.values(EXPECTED.themes)) {
  spec.blocks = applyCorrections(spec.blocks, spec.corrections ?? []);
}

/** Fails when a built CSS file misses, adds, reorders or changes a value of its origin with the corrections applied. */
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

test('planted defect: a correction that does not match the source value is refused', () => {
  const blocks = { ':root': { '--color-ring': 'oklch(0.708 0 0)' } };
  const fix = { selector: ':root', property: '--color-ring', value: 'oklch(0.64 0 0)' };
  const valid = { ...fix, source: 'oklch(0.708 0 0)' };
  assert.deepEqual(applyCorrections(blocks, [valid]), {
    ':root': { '--color-ring': 'oklch(0.64 0 0)' },
  });
  assert.equal(blocks[':root']['--color-ring'], 'oklch(0.708 0 0)');
  assert.throws(() => applyCorrections(blocks, [{ ...fix, source: 'oklch(0.7 0 0)' }]), /Stale correction/);
  assert.throws(
    () => applyCorrections(blocks, [{ ...valid, value: 'oklch(0.708 0 0)' }]),
    /Empty correction/,
  );
  assert.throws(
    () => applyCorrections(blocks, [{ ...valid, value: 'oklch(0.7080 0 0)' }]),
    /Empty correction/,
    'another spelling of the source value corrects nothing',
  );
  assert.throws(() => applyCorrections(blocks, [fix]), /Invalid correction source/);
  assert.throws(
    () => applyCorrections(blocks, [{ selector: ':root', property: '--color-invented' }]),
    /Invalid correction source/,
  );
  assert.throws(() => applyCorrections(blocks, [{ ...fix, source: 123 }]), /Invalid correction source/);
  assert.throws(
    () => applyCorrections(blocks, [{ selector: ':root', property: '--color-ring', source: 'oklch(0.708 0 0)' }]),
    /Invalid correction value/,
  );
  assert.throws(() => applyCorrections(blocks, [{ ...valid, value: null }]), /Invalid correction value/);
  assert.throws(
    () => applyCorrections(blocks, [{ ...valid, property: '--color-unknown' }]),
    /Unknown correction property/,
  );
  assert.throws(() => applyCorrections(blocks, [{ ...valid, property: 'toString' }]), /Unknown correction property/);
  assert.throws(() => applyCorrections(blocks, [{ ...valid, selector: '.unknown' }]), /Unknown correction selector/);
  assert.throws(() => applyCorrections(blocks, [{ ...valid, selector: 'toString' }]), /Unknown correction selector/);
  const step1 = { ...valid, value: 'oklch(0.68 0 0)' };
  assert.throws(
    () => applyCorrections(blocks, [step1, { ...fix, source: 'oklch(0.68 0 0)' }]),
    /Duplicate correction/,
  );
  assert.throws(
    () => applyCorrections(blocks, [valid, { ...valid, source: 'oklch(0.64 0 0)', value: 'oklch(0.708 0 0)' }]),
    /Duplicate correction/,
  );
  assert.throws(() => applyCorrections(blocks, [step1, valid]), /Duplicate correction/);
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

test('planted defect: a changed font name or a merged pair of names reports different', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const expectedBlocks = EXPECTED.themes.editorial.blocks;
  const planted = [
    ['"Aptos"', '"Aptos2"', '--font-sans'],
    ['"Palatino", "Georgia"', '"Palatino Georgia"', '--font-serif'],
    [', monospace', ', "monospace"', '--font-mono'],
  ];
  for (const [target, replacement, prop] of planted) {
    const diff = compareCssBlocks(
      expectedBlocks,
      parseCssBlocks(replaceRequired(editorialCss, target, replacement)),
    );
    assert.deepEqual([diff.missing, diff.extra, diff.order], [[], [], null]);
    assert.deepEqual(
      diff.different.map((d) => d.key),
      [`:root ${prop}`],
    );
  }
});

test('equal spellings of a value and comments between declarations produce no diff', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const equal = [
    ['  --blue: #176b91;', '  /* a comment; with { marks } */\n  --blue: #176B91;'],
    ['"Consolas"', 'Consolas'],
    ['--ink: #17231b;', '--ink:\n    #17231b;'],
  ];
  for (const [target, replacement] of equal) {
    const actual = parseCssBlocks(replaceRequired(editorialCss, target, replacement));
    assert.deepEqual(
      compareCssBlocks(EXPECTED.themes.editorial.blocks, actual),
      { missing: [], extra: [], different: [], order: null },
      replacement,
    );
  }
  assert.equal(normalizeCssValue('--x', '1.50rem'), '1.5rem');
  assert.equal(normalizeCssValue('--x', 'oklch(0.50 0 0 / 0.5)'), 'oklch(0.5 0 0 / 0.5)');
});

test('planted defect: a value outside the forms of the token files throws', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  const values = [
    '',
    '#17231',
    '#/* c */17231b',
    '/* c */ #17231b',
    '#17231b /* c */',
    '#17231b !important',
    '#17231b !import/* c */ant',
    '#17231b\u00a0',
    '10/* c */px',
    '10 px',
    '1.',
    'oklch(1. 0 0)',
    'oklch(1 0)',
    'oklch/* c */(1 0 0)',
    'var(--paper)',
    'url(https://example.com/*a*/b.svg)',
    'a\\20 b',
    'inherit',
    '"serif"',
    'inherit, serif',
    'MONOSPACE, serif',
    '20th Century, serif',
    '"Aptos" Mono, serif',
    ', serif',
    '"", serif',
    '"Ap/* c */tos", serif',
    '"Aptos; { }", serif',
    '"Aptos  Pro", serif',
    '"Aptos\u00a0Pro", serif',
    'Cascadia Mono, serif',
    'Cascadia\u00a0Mono, serif',
    "'Aptos', serif",
  ];
  for (const value of values) {
    const css = replaceRequired(editorialCss, '--ink: #17231b;', `--ink: ${value};`);
    assert.throws(() => parseCssBlocks(css), /Unsupported|Malformed/, JSON.stringify(value));
  }
});

test('planted defect: anything but one colon between property and value throws', () => {
  const editorialCss = fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8');
  for (const separator of [' /: ', ' /* c */: ', ': /* c */ ', ' x: ', ':: ', '\u00a0: ', ' ']) {
    const css = replaceRequired(editorialCss, '--ink: #17231b;', `--ink${separator}#17231b;`);
    assert.throws(() => parseCssBlocks(css), JSON.stringify(separator));
  }
});

test('planted defect: a semicolon that no declaration needs throws', () => {
  const ink = '--ink: #17231b;';
  const media = '@media (forced-colors: active)';
  const sheets = [
    `:root { ${ink} }; .dark { ${ink} }`,
    `:root { ${ink} }; ${media} { :root { ${ink} } }`,
    `; :root { ${ink} }`,
    `; /* c */ :root { ${ink} }`,
    `${media} { ; :root { ${ink} } }`,
    `${media} { ; /* c */ :root { ${ink} } }`,
    `${media} { :root { ${ink} }; }`,
    `:root { ${ink}; }`,
    `:root { ; /* c */ ${ink} }`,
    `:root { ${ink} } ;`,
    `:root { ${ink} } /* c */ ;`,
  ];
  for (const css of sheets) {
    assert.throws(() => parseCssBlocks(css), /Unsupported CSS text/, css);
  }
});

test('planted defect: an integer written as a decimal reports different', () => {
  const css = (value) => parseCssBlocks(`:root { --scale: ${value}; }`);
  assert.deepEqual(
    compareCssBlocks(css('1'), css('1.0')).different.map((d) => d.key),
    [':root --scale'],
  );
});

test('planted defect: a block outside the forms of the token files throws', () => {
  const ink = '{ --ink: #17231b; }';
  const media = '@media (forced-colors: active)';
  assert.deepEqual(Object.keys(parseCssBlocks(`${media} { :root ${ink} }`)), [`${media} > :root`]);
  const sheets = [
    `.a > .b ${ink}`,
    `:root { .dark ${ink} }`,
    `:root/* c */ ${ink}`,
    `:ro/* c */ot ${ink}`,
    `:root, .dark ${ink}`,
    `.dark\u00a0 ${ink}`,
    `:not(.dark) ${ink}`,
    ':root {}',
    ':root { color: #17231b; }',
    ':root { *--ink: #17231b; }',
    `${media} {}`,
    `${media} { ${media} { :root ${ink} } }`,
    `${media} { --ink: #17231b; }`,
    `@media (forced-colors:/* c */ active) { :root ${ink} }`,
    `@media/* c */ (forced-colors: active) { :root ${ink} }`,
    `@media (forced-colors: active), print { :root ${ink} }`,
    `@container (forced-colors: active) { :root ${ink} }`,
    `@layer base { :root ${ink} }`,
    '@layer base, theme;',
    '@import "other.css";',
    '--ink: #17231b;',
  ];
  for (const css of sheets) {
    assert.throws(() => parseCssBlocks(css), /Unsupported|Malformed|Empty/, css);
  }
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

test('planted defect: duplicate block, duplicate declaration, unclosed block or comment, and malformed CSS throw', () => {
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
});
