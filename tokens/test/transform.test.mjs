// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import assert from 'node:assert/strict';
import test from 'node:test';
import { transformTokenForCss } from '../terrazzo.shared.mjs';
import { compareCssBlocks, parseCssBlocks } from './lib/parse-css.mjs';

/** Makes an sRGB colour token; leaves out alpha when none is given. */
function makeSrgbHexToken(hex, alpha) {
  const $value = {
    colorSpace: 'srgb',
    components: [0.10588235294117647, 0.12156862745098039, 0.1411764705882353],
    hex,
  };
  if (alpha !== undefined) {
    $value.alpha = alpha;
  }
  return { $type: 'color', $value };
}

/** Makes an OKLCH colour token; leaves out alpha when none is given. */
function makeOklchToken(components, alpha) {
  const $value = { colorSpace: 'oklch', components };
  if (alpha !== undefined) {
    $value.alpha = alpha;
  }
  return { $type: 'color', $value };
}

test(
  'transformTokenForCss keeps opaque sRGB hex unchanged and formats alpha < 1 as 8-digit lowercase #rrggbbaa',
  () => {
    assert.equal(transformTokenForCss(makeSrgbHexToken('#1b1f24', 1)), '#1b1f24');
    assert.equal(transformTokenForCss(makeSrgbHexToken('#1B1F24')), '#1b1f24');
    assert.equal(transformTokenForCss(makeSrgbHexToken('#1b1f24', 0.5)), '#1b1f2480');
    assert.equal(transformTokenForCss(makeSrgbHexToken('#1b1f24', 0)), '#1b1f2400');
    assert.equal(transformTokenForCss(makeSrgbHexToken('#1b1f24', 0.02)), '#1b1f2405');
    assert.equal(transformTokenForCss(makeSrgbHexToken('#1B1F24', 0.75)), '#1b1f24bf');
    assert.equal(transformTokenForCss(makeSrgbHexToken('#ABC')), '#abc');
    assert.equal(transformTokenForCss(makeSrgbHexToken('#ABC', 0.5)), '#aabbcc80');
    assert.equal(
      transformTokenForCss({
        $type: 'color',
        $value: { colorSpace: 'srgb', components: [1, 1, 1], alpha: 1 },
      }),
      undefined,
    );
  },
);

test('transformTokenForCss formats opaque and translucent OKLCH tokens', () => {
  assert.equal(transformTokenForCss(makeOklchToken([0.38, 0.22, 285], 1)), 'oklch(0.38 0.22 285)');
  assert.equal(transformTokenForCss(makeOklchToken([0.38, 0.22, 285])), 'oklch(0.38 0.22 285)');
  assert.equal(transformTokenForCss(makeOklchToken([1, 0, null], 1)), 'oklch(1 0 none)');
  assert.equal(
    transformTokenForCss(makeOklchToken([0.38, 0.22, 285], 0.5)),
    'oklch(0.38 0.22 285 / 0.5)',
  );
  assert.equal(
    transformTokenForCss(makeOklchToken([0.38, 0.22, 285], 0)),
    'oklch(0.38 0.22 285 / 0)',
  );
});

test('transformTokenForCss returns undefined for aliases and non-color tokens', () => {
  assert.equal(
    transformTokenForCss({
      ...makeSrgbHexToken('#1b1f24', 1),
      aliasChain: ['concordia.color.text'],
    }),
    undefined,
  );
  assert.equal(
    transformTokenForCss({
      $type: 'dimension',
      $value: { value: 16, unit: 'px' },
    }),
    undefined,
  );
});

test('planted defect: sRGB hex alpha < 1 output differs from opaque hex in CSS equivalence', () => {
  const opaqueCss = `:root { --swatch: ${transformTokenForCss(makeSrgbHexToken('#1b1f24', 1))}; }`;
  const alphaCss = `:root { --swatch: ${transformTokenForCss(makeSrgbHexToken('#1b1f24', 0.5))}; }`;
  const diff = compareCssBlocks(parseCssBlocks(opaqueCss), parseCssBlocks(alphaCss));
  assert.equal(diff.different.length, 1);
  assert.equal(diff.different[0].expected, '#1b1f24');
  assert.equal(diff.different[0].actual, '#1b1f2480');
});
