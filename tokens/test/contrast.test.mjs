// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { formatHex, wcagContrast } from 'culori';
import { parseCssBlocks } from './lib/parse-css.mjs';
import { DIST_DIR, TOKENS_ROOT, TZ_CLI } from './lib/paths.mjs';


// 22 WCAG 2.2 contrast pairs: 14 text pairs (4.5:1, WCAG 1.4.3) and 8 non-text
// pairs (3:1, WCAG 1.4.11). 20 come from packages/ui/src/presets/contrast.ts; the
// outline and the focus ring on the muted surface were added here.
const SVELTESENTIO_PAIRS = [
  { fg: '--color-foreground', bg: '--color-background', min: 4.5 },
  { fg: '--color-foreground', bg: '--color-card', min: 4.5 },
  { fg: '--color-card-foreground', bg: '--color-card', min: 4.5 },
  { fg: '--color-popover-foreground', bg: '--color-popover', min: 4.5 },
  { fg: '--color-muted-foreground', bg: '--color-background', min: 4.5 },
  { fg: '--color-muted-foreground', bg: '--color-card', min: 4.5 },
  { fg: '--color-muted-foreground', bg: '--color-muted', min: 4.5 },
  { fg: '--color-primary-foreground', bg: '--color-primary', min: 4.5 },
  { fg: '--color-secondary-foreground', bg: '--color-secondary', min: 4.5 },
  { fg: '--color-accent-foreground', bg: '--color-accent', min: 4.5 },
  { fg: '--color-destructive-foreground', bg: '--color-destructive', min: 4.5 },
  { fg: '--color-brand-foreground', bg: '--color-brand', min: 4.5, paletteOnly: true },
  { fg: '--color-nav-active-foreground', bg: '--color-nav-active', min: 4.5, paletteOnly: true },
  { fg: '--color-foreground', bg: '--color-muted', min: 4.5 },
  { fg: '--color-input', bg: '--color-background', min: 3 },
  { fg: '--color-input', bg: '--color-card', min: 3 },
  { fg: '--color-ring', bg: '--color-background', min: 3 },
  { fg: '--color-ring', bg: '--color-card', min: 3 },
  { fg: '--color-ring', bg: '--color-muted', min: 3 },
  { fg: '--color-input', bg: '--color-muted', min: 3 },
  { fg: '--color-brand', bg: '--color-background', min: 3, paletteOnly: true },
  { fg: '--color-primary', bg: '--color-background', min: 3 },
];

// Matching text (4.5:1) and non-text (3:1) contrast roles for Concordia.
const CONCORDIA_PAIRS = [
  { fg: '--concordia-color-text', bg: '--concordia-color-surface', min: 4.5 },
  { fg: '--concordia-color-text', bg: '--concordia-color-surface-raised', min: 4.5 },
  { fg: '--concordia-color-text-muted', bg: '--concordia-color-surface', min: 4.5 },
  { fg: '--concordia-color-text-muted', bg: '--concordia-color-surface-raised', min: 4.5 },
  { fg: '--concordia-color-on-accent', bg: '--concordia-color-accent', min: 4.5 },
  { fg: '--concordia-color-border', bg: '--concordia-color-surface', min: 3 },
  { fg: '--concordia-color-border', bg: '--concordia-color-surface-raised', min: 3 },
  { fg: '--concordia-color-focus-ring', bg: '--concordia-color-surface', min: 3 },
  { fg: '--concordia-color-focus-ring', bg: '--concordia-color-surface-raised', min: 3 },
  { fg: '--concordia-color-accent', bg: '--concordia-color-surface', min: 3 },
  { fg: '--concordia-color-accent', bg: '--concordia-color-surface-raised', min: 3 },
];

// Editorial roles: text on the paper surfaces, text on the dark shell, and the
// blue focus outline.
const EDITORIAL_PAPERS = ['--paper', '--paper-deep', '--paper-raised', '--shell-soft'];
const EDITORIAL_TEXT = ['--ink', '--muted', '--green', '--green-strong', '--blue', '--coral', '--violet'];
const EDITORIAL_PAIRS = [
  ...EDITORIAL_PAPERS.flatMap((bg) => EDITORIAL_TEXT.map((fg) => ({ fg, bg, min: 4.5 }))),
  ...EDITORIAL_PAPERS.map((bg) => ({ fg: '--blue', bg, min: 3 })),
  { fg: '--green-bright', bg: '--shell', min: 4.5 },
  { fg: '--paper', bg: '--shell', min: 4.5 },
];
// Named in the README as not for text; too faint for it on paper.
const EDITORIAL_NOT_FOR_TEXT = ['--amber', '--line', '--line-dark'];

/** Returns the colours of a stylesheet block that are in no contrast pair and not listed as exempt. */
function findUnclassifiedColours(vars, pairs, exempt) {
  const known = new Set([...exempt, ...pairs.flatMap(({ fg, bg }) => [fg, bg])]);
  return Object.keys(vars).filter((name) => /^#|^oklch\(/.test(vars[name]) && !known.has(name));
}

// Smallest sizes per stylesheet: targets of 24 CSS px (WCAG 2.2, 2.5.8) and a
// focus outline of 2 CSS px (the reference thickness in 2.4.13).
const INTERFACE_SIZES = ['desktop', '10foot', 'handheld', 'dashboard'].map((name) => ({
  selector: `[data-interface="${name}"]`,
  name: '--ui-min-target-size',
  min: 24,
}));
const CONCORDIA_SIZES = [
  { selector: ':root', name: '--concordia-target-min', min: 24 },
  { selector: ':root', name: '--concordia-focus-ring-width', min: 2 },
];

/** Returns every size that is below its limit, missing, or not in px or rem. */
function findSmallSizes(blocks, sizes) {
  return sizes.flatMap(({ selector, name, min }) => {
    const value = blocks[selector]?.[name];
    const [, number, unit] = /^([\d.]+)(px|rem)$/.exec(value ?? '') ?? [];
    const px = Number(number) * (unit === 'rem' ? 16 : 1);
    return px >= min ? [] : [`${selector} ${name}: ${value} is not at least ${min}px`];
  });
}

// Neutral-theme pairs that are allowed to fall short, with their ratio. None
// today: the neutral theme meets WCAG 2.2 AA in light and dark modes.
export const NEUTRAL_KNOWN_SHORTFALLS = [];

/**
 * Returns the lower of two unrounded WCAG contrast ratios: of the colours as written, and of the 8-bit sRGB
 * colours a screen paints, which is what a checker in the browser reads. Throws when a colour cannot be parsed.
 */
function measureContrast(fgValue, bgValue) {
  const written = wcagContrast(fgValue, bgValue);
  const painted = wcagContrast(formatHex(fgValue), formatHex(bgValue));
  if (!Number.isFinite(written) || !Number.isFinite(painted)) {
    throw new Error(`Unparseable colour pair: ${fgValue} vs ${bgValue}`);
  }
  return Math.min(written, painted);
}

/**
 * Measures every pair in every mode and returns the failures as text.
 * A listed shortfall fails too when its ratio changed, when it now passes or when it was never measured.
 */
export function evaluateContrastAgainstBaseline(blocksByMode, pairs, knownShortfalls) {
  const expectedMap = new Map();
  for (let i = 0; i < knownShortfalls.length; i++) {
    const item = knownShortfalls[i];
    expectedMap.set(`${item.mode}:${item.pair}`, item.ratio);
  }
  const seenShortfalls = new Set();
  const failures = [];
  const modes = Object.keys(blocksByMode);

  for (let m = 0; m < modes.length; m++) {
    const mode = modes[m];
    const vars = blocksByMode[mode];
    for (let i = 0; i < pairs.length; i++) {
      const { fg, bg, min } = pairs[i];
      if (!(fg in vars) || !(bg in vars)) {
        failures.push(`${mode} ${fg}/${bg}: missing token in stylesheet`);
        continue;
      }
      const pairId = `${fg}/${bg}`;
      const key = `${mode}:${pairId}`;
      // Compare the exact ratio with the limit; WCAG does not allow rounding up.
      const exact = measureContrast(vars[fg], vars[bg]);
      const ratio = Math.round(exact * 100) / 100;
      const knownRatio = expectedMap.get(key);
      if (exact < min) {
        if (knownRatio === undefined) {
          failures.push(`new shortfall ${mode} ${pairId}: ${ratio} < ${min}`);
        } else {
          seenShortfalls.add(key);
          if (ratio !== knownRatio) {
            failures.push(
              `shortfall ratio changed for ${mode} ${pairId}: expected ${knownRatio}, got ${ratio}`,
            );
          }
        }
      } else if (knownRatio !== undefined) {
        seenShortfalls.add(key);
        failures.push(`listed shortfall no longer falls short: ${mode} ${pairId} (${ratio} >= ${min})`);
      }
    }
  }

  for (const [key] of expectedMap) {
    if (!seenShortfalls.has(key)) {
      failures.push(`listed shortfall pair was never evaluated: ${key}`);
    }
  }
  return failures;
}

test('violet-amber meets all 22 text (4.5) and non-text (3) contrast pairs in light and dark modes', () => {
  const blocks = parseCssBlocks(fs.readFileSync(path.join(DIST_DIR, 'violet-amber.css'), 'utf8'));
  const failures = evaluateContrastAgainstBaseline(
    { light: blocks[':root'], dark: blocks['.dark'] },
    SVELTESENTIO_PAIRS,
    [],
  );
  assert.deepEqual(failures, []);
});

test('concordia meets all 11 text (4.5) and non-text (3) contrast role pairs', () => {
  const blocks = parseCssBlocks(fs.readFileSync(path.join(DIST_DIR, 'concordia.css'), 'utf8'));
  const failures = evaluateContrastAgainstBaseline({ light: blocks[':root'] }, CONCORDIA_PAIRS, []);
  assert.deepEqual(failures, []);
});

test('neutral meets every text (4.5) and non-text (3) contrast pair in light and dark modes', () => {
  const blocks = parseCssBlocks(fs.readFileSync(path.join(DIST_DIR, 'neutral.css'), 'utf8'));
  const semanticPairs = SVELTESENTIO_PAIRS.filter((p) => !p.paletteOnly);
  const failures = evaluateContrastAgainstBaseline(
    { light: blocks[':root'], dark: blocks['.dark'] },
    semanticPairs,
    NEUTRAL_KNOWN_SHORTFALLS,
  );
  assert.deepEqual(failures, []);
});

test('editorial meets its text (4.5) and focus outline (3) pairs, and every colour has a role', () => {
  const vars = parseCssBlocks(fs.readFileSync(path.join(DIST_DIR, 'editorial.css'), 'utf8'))[':root'];
  const evaluate = (light) => evaluateContrastAgainstBaseline({ light }, EDITORIAL_PAIRS, []);
  assert.deepEqual(evaluate(vars), []);
  assert.deepEqual(findUnclassifiedColours(vars, EDITORIAL_PAIRS, EDITORIAL_NOT_FOR_TEXT), []);

  // Planted defects: faint text, a faint focus outline and a colour without a role.
  assert.ok(evaluate({ ...vars, '--muted': vars['--line-dark'] }).includes('new shortfall light --muted/--paper-deep: 2.8 < 4.5'));
  assert.ok(evaluate({ ...vars, '--blue': vars['--line-dark'] }).includes('new shortfall light --blue/--paper-deep: 2.8 < 3'));
  const unlisted = { ...vars, '--rose': '#ff99aa' };
  assert.deepEqual(findUnclassifiedColours(unlisted, EDITORIAL_PAIRS, EDITORIAL_NOT_FOR_TEXT), ['--rose']);
});

test('interface and concordia keep the minimum target size, and concordia its focus outline width', () => {
  const read = (name) => parseCssBlocks(fs.readFileSync(path.join(DIST_DIR, name), 'utf8'));
  const ui = read('interface.css');
  const concordia = read('concordia.css');
  assert.deepEqual(findSmallSizes(ui, INTERFACE_SIZES), []);
  assert.deepEqual(findSmallSizes(concordia, CONCORDIA_SIZES), []);

  // Planted defects: a small target in px, a small target in rem, a thin outline and missing sizes.
  const smallTarget = { ...ui, '[data-interface="desktop"]': { '--ui-min-target-size': '23px' } };
  assert.deepEqual(findSmallSizes(smallTarget, INTERFACE_SIZES), [
    '[data-interface="desktop"] --ui-min-target-size: 23px is not at least 24px',
  ]);
  const small = { ':root': { '--concordia-target-min': '1.4rem', '--concordia-focus-ring-width': '1px' } };
  assert.deepEqual(findSmallSizes(small, CONCORDIA_SIZES), [
    ':root --concordia-target-min: 1.4rem is not at least 24px',
    ':root --concordia-focus-ring-width: 1px is not at least 2px',
  ]);
  assert.equal(findSmallSizes({ ':root': {} }, CONCORDIA_SIZES).length, 2);
});

/** Runs `tz check` with a temporary config that holds one contrast pair. */
function runTzMinContrastPair(tempDir, label, foreground, background) {
  const cfgPath = path.join(tempDir, `${label}.config.mjs`);
  const cfgSource = [
    'export default {',
    "  tokens: ['./src/palettes.resolver.json'],",
    '  lint: {',
    '    rules: {',
    `      'a11y/min-contrast': ['error', { level: 'AA', pairs: [{ foreground: '${foreground}', background: '${background}' }] }],`,
    '    },',
    '  },',
    '};',
  ].join('\n');
  fs.writeFileSync(cfgPath, cfgSource);
  return spawnSync(process.execPath, [TZ_CLI, 'check', '-c', cfgPath], {
    cwd: TOKENS_ROOT,
    encoding: 'utf8',
    timeout: 30000,
  });
}

test('experiment: Terrazzo a11y/min-contrast checks resolver default mode (light) but skips dark mode', () => {
  const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'tokens-a11y-'));
  try {
    // neutral.primary on neutral.ring passes in light and fails in dark; no
    // component uses this pair. tz check only evaluates default light -> exits 0.
    const darkOnly = runTzMinContrastPair(
      tempDir,
      'dark-only',
      'neutral.primary',
      'neutral.ring',
    );
    assert.equal(darkOnly.status, 0, darkOnly.stderr);

    // neutral.border on neutral.background is decoration and fails as text -> exits non-zero.
    const lightFail = runTzMinContrastPair(
      tempDir,
      'light-fail',
      'neutral.border',
      'neutral.background',
    );
    assert.notEqual(lightFail.status, 0);
    assert.match(`${lightFail.stdout}\n${lightFail.stderr}`, /expected 4\.5, got 1\.26/);
  } finally {
    fs.rmSync(tempDir, { recursive: true, force: true });
  }
});

test('planted defect: contrast check fails on a new shortfall AND when a listed shortfall no longer falls short', () => {
  const blocks = parseCssBlocks(fs.readFileSync(path.join(DIST_DIR, 'neutral.css'), 'utf8'));
  const semanticPairs = SVELTESENTIO_PAIRS.filter((p) => !p.paletteOnly);

  // Planted defect 1: degrade dark foreground so foreground/background falls below 4.5.
  const degradedDark = {
    light: blocks[':root'],
    dark: { ...blocks['.dark'], '--color-foreground': 'oklch(0.3 0 0)' },
  };
  const newShortfallErrors = evaluateContrastAgainstBaseline(
    degradedDark,
    semanticPairs,
    NEUTRAL_KNOWN_SHORTFALLS,
  );
  assert.equal(
    newShortfallErrors.some((msg) => msg.startsWith('new shortfall dark --color-foreground/--color-background')),
    true,
  );

  // Planted defect: 4.505 as written, but painted as #717171 on #f5f5f5, which is 4.477.
  const paintedErrors = evaluateContrastAgainstBaseline(
    { light: { ...blocks[':root'], '--color-muted-foreground': 'oklch(0.547 0 0)' } },
    semanticPairs,
    NEUTRAL_KNOWN_SHORTFALLS,
  );
  assert.deepEqual(paintedErrors, [
    'new shortfall light --color-muted-foreground/--color-muted: 4.48 < 4.5',
  ]);

  // Planted defect 2: keep a pair on the shortfall list after it was corrected.
  const staleListErrors = evaluateContrastAgainstBaseline(
    { light: blocks[':root'], dark: blocks['.dark'] },
    semanticPairs,
    [{ pair: '--color-ring/--color-background', mode: 'light', ratio: 2.59 }],
  );
  assert.equal(
    staleListErrors.some((msg) =>
      msg.startsWith('listed shortfall no longer falls short: light --color-ring/--color-background'),
    ),
    true,
  );
});
