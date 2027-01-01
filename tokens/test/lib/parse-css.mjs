// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import postcss from 'postcss';

// The reader knows only the CSS forms the token files use and throws on any
// other. A new form in the token source needs an entry here.
const SELECTOR = /^(?::root|\.dark|\[data-interface="[0-9a-z]+"\])$/;
const MEDIA_PARAMS = /^\([a-z-]+: [a-z-]+\)$/;
const PROPERTY = /^--[a-z0-9]+(?:-[a-z0-9]+)*$/;
// At most fourteen digits: `Number` keeps them all, so two different numbers never become equal.
const NUMBER = '-?(?:0|[1-9][0-9]{0,5})(?:\\.[0-9]{1,8})?';
const SCALAR = new RegExp(`^(${NUMBER})(px|rem|ms)?$`);
const OKLCH = new RegExp(`^oklch\\((${NUMBER}) (${NUMBER}) (${NUMBER})(?: / (${NUMBER}))?\\)$`);
const CUBIC_BEZIER = new RegExp(`^cubic-bezier\\(${NUMBER}(?:, ${NUMBER}){3}\\)$`);
const HEX_COLOR = /^#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/i;
const KEYWORDS = new Set(['CanvasText', 'Highlight', 'solid']);
const GENERIC_FONTS = new Set(['monospace', 'sans-serif', 'serif', 'system-ui']);
const UNQUOTED_FONTS = new Set(['Consolas', 'Georgia', 'Palatino']);
const QUOTED_FONT = /^"([A-Za-z0-9]+(?:[ -][A-Za-z0-9]+)*)"$/;

/** Marks each font of a list as a family or a generic keyword; returns null for any other form. */
function normalizeFontList(value) {
  const items = value.split(', ');
  if (items.length < 2) {
    return null;
  }
  const normalized = [];
  for (const item of items) {
    const quoted = item.match(QUOTED_FONT);
    if (quoted !== null) {
      normalized.push(`family:${quoted[1]}`);
    } else if (UNQUOTED_FONTS.has(item)) {
      normalized.push(`family:${item}`);
    } else if (GENERIC_FONTS.has(item)) {
      normalized.push(`generic:${item}`);
    } else {
      return null;
    }
  }
  return normalized.join(', ');
}

/** Brings equal numbers, hex colours and font names to one spelling; throws on a form the token files do not use. */
export function normalizeCssValue(propName, value) {
  if (KEYWORDS.has(value) || CUBIC_BEZIER.test(value)) {
    return value;
  }
  if (HEX_COLOR.test(value)) {
    return value.toLowerCase();
  }
  const scalar = value.match(SCALAR);
  if (scalar !== null) {
    // Without a unit `1` is an integer in CSS and `1.0` is not, so the spelling stays.
    return scalar[2] === undefined ? value : `${Number(scalar[1])}${scalar[2]}`;
  }
  const oklch = value.match(OKLCH);
  if (oklch !== null) {
    const alpha = oklch[4] === undefined ? '' : ` / ${Number(oklch[4])}`;
    return `oklch(${Number(oklch[1])} ${Number(oklch[2])} ${Number(oklch[3])}${alpha})`;
  }
  const fonts = normalizeFontList(value);
  if (fonts === null) {
    throw new Error(`Unsupported CSS value ${JSON.stringify(value)} of "${propName}"`);
  }
  return fonts;
}

/**
 * Throws when PostCSS kept anything but whitespace beside a node. PostCSS drops
 * comments, hacks and stray semicolons from the clean fields and leaves them only in `raws`.
 */
function assertPlainRaws(node) {
  for (const [name, raw] of Object.entries(node.raws)) {
    const text = node.type === 'decl' && name === 'between' ? raw.replace(/^:/, '') : raw;
    if (typeof text !== 'boolean' && !/^[ \t\n\f\r]*$/.test(typeof text === 'string' ? text : 'object')) {
      throw new Error(`Unsupported CSS text beside "${node.toString().slice(0, 80)}"`);
    }
  }
}

/** Checks one declaration and adds it to the declarations of its block. */
function recordDeclaration(decls, node, blockKey) {
  if (node.type !== 'decl' || !PROPERTY.test(node.prop)) {
    throw new Error(`Malformed CSS declaration "${node.toString()}" in "${blockKey}"`);
  }
  assertPlainRaws(node);
  if (node.important) {
    throw new Error(`Unsupported !important on "${node.prop}" in "${blockKey}"`);
  }
  if (Object.hasOwn(decls, node.prop)) {
    throw new Error(`Duplicate declaration "${node.prop}" in "${blockKey}"`);
  }
  normalizeCssValue(node.prop, node.value);
  decls[node.prop] = node.value;
}

/** Reads one rule into `blocks` under its media query and selector. */
function recordRule(blocks, rule, keyPrefix) {
  if (rule.type !== 'rule' || !SELECTOR.test(rule.selector)) {
    throw new Error(`Unsupported CSS block "${rule.toString().slice(0, 80)}"`);
  }
  assertPlainRaws(rule);
  const blockKey = `${keyPrefix}${rule.selector}`;
  if (Object.hasOwn(blocks, blockKey)) {
    throw new Error(`Duplicate CSS block "${blockKey}"`);
  }
  const decls = {};
  for (const node of rule.nodes) {
    if (node.type === 'comment') {
      assertPlainRaws(node);
    } else {
      recordDeclaration(decls, node, blockKey);
    }
  }
  if (Object.keys(decls).length === 0) {
    throw new Error(`Empty CSS block "${blockKey}"`);
  }
  blocks[blockKey] = decls;
}

/**
 * Reads a built stylesheet into `{ selector: { property: value } }`; a block in a
 * media query gets the key `@media (...) > selector`. Comments between
 * declarations and blocks are skipped, any other form throws.
 */
export function parseCssBlocks(cssText) {
  const blocks = {};
  const root = postcss.parse(cssText);
  assertPlainRaws(root);
  for (const node of root.nodes) {
    if (node.type === 'comment') {
      assertPlainRaws(node);
      continue;
    }
    if (node.type !== 'atrule') {
      recordRule(blocks, node, '');
      continue;
    }
    const rules = [];
    for (const child of node.nodes ?? []) {
      if (child.type === 'comment') {
        assertPlainRaws(child);
      } else {
        rules.push(child);
      }
    }
    if (node.name !== 'media' || !MEDIA_PARAMS.test(node.params) || rules.length === 0) {
      throw new Error(`Unsupported CSS block "${node.toString().slice(0, 80)}"`);
    }
    assertPlainRaws(node);
    for (const rule of rules) {
      recordRule(blocks, rule, `@media ${node.params} > `);
    }
  }
  return blocks;
}

/** Compares the relative sequence of block keys shared by expected and actual stylesheets. */
function compareBlockOrder(expectedSelectors, actualSelectors, expectedBlocks, actualBlocks) {
  const commonExpected = [];
  for (let i = 0; i < expectedSelectors.length; i++) {
    if (Object.hasOwn(actualBlocks, expectedSelectors[i])) {
      commonExpected.push(expectedSelectors[i]);
    }
  }
  const commonActual = [];
  for (let i = 0; i < actualSelectors.length; i++) {
    if (Object.hasOwn(expectedBlocks, actualSelectors[i])) {
      commonActual.push(actualSelectors[i]);
    }
  }
  for (let i = 0; i < commonExpected.length; i++) {
    if (commonExpected[i] !== commonActual[i]) {
      return { expected: commonExpected, actual: commonActual };
    }
  }
  return null;
}

/** Returns the missing, extra, different declarations and common-block order mismatch between two stylesheets. */
export function compareCssBlocks(expectedBlocks, actualBlocks) {
  const missing = [];
  const extra = [];
  const different = [];

  const expectedSelectors = Object.keys(expectedBlocks);
  for (let i = 0; i < expectedSelectors.length; i++) {
    const selector = expectedSelectors[i];
    const expDecls = expectedBlocks[selector];
    const actDecls = Object.hasOwn(actualBlocks, selector) ? actualBlocks[selector] : undefined;
    if (!actDecls) {
      const props = Object.keys(expDecls);
      for (let j = 0; j < props.length; j++) {
        missing.push(`${selector} ${props[j]}`);
      }
      continue;
    }
    const expProps = Object.keys(expDecls);
    for (let j = 0; j < expProps.length; j++) {
      const prop = expProps[j];
      if (!Object.hasOwn(actDecls, prop)) {
        missing.push(`${selector} ${prop}`);
      } else if (normalizeCssValue(prop, expDecls[prop]) !== normalizeCssValue(prop, actDecls[prop])) {
        different.push({
          key: `${selector} ${prop}`,
          expected: expDecls[prop],
          actual: actDecls[prop],
        });
      }
    }
  }

  const actualSelectors = Object.keys(actualBlocks);
  for (let i = 0; i < actualSelectors.length; i++) {
    const selector = actualSelectors[i];
    const actDecls = actualBlocks[selector];
    const expDecls = Object.hasOwn(expectedBlocks, selector) ? expectedBlocks[selector] : undefined;
    const actProps = Object.keys(actDecls);
    for (let j = 0; j < actProps.length; j++) {
      const prop = actProps[j];
      if (!expDecls || !Object.hasOwn(expDecls, prop)) {
        extra.push(`${selector} ${prop}`);
      }
    }
  }

  const order = compareBlockOrder(expectedSelectors, actualSelectors, expectedBlocks, actualBlocks);
  return { missing, extra, different, order };
}

/** Turns the result of compareCssBlocks into a readable test message. */
export function formatDiffReport(themeName, diff) {
  const lines = [`Theme "${themeName}" CSS equivalence mismatch:`];
  if (diff.missing.length > 0) {
    lines.push(`  missing (${diff.missing.length}): ${diff.missing.join(', ')}`);
  }
  if (diff.extra.length > 0) {
    lines.push(`  extra (${diff.extra.length}): ${diff.extra.join(', ')}`);
  }
  if (diff.different.length > 0) {
    const items = diff.different.map(
      (d) => `${d.key} (expected ${JSON.stringify(d.expected)}, got ${JSON.stringify(d.actual)})`,
    );
    lines.push(`  different (${diff.different.length}): ${items.join('; ')}`);
  }
  if (diff.order !== null && diff.order !== undefined) {
    lines.push(
      `  order: expected [${diff.order.expected.join(', ')}], got [${diff.order.actual.join(', ')}]`,
    );
  }
  return lines.join('\n');
}
