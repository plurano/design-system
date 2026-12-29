// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import postcss from 'postcss';

const GENERIC_FONT_KEYWORDS = new Set([
  'cursive',
  'emoji',
  'fangsong',
  'fantasy',
  'math',
  'monospace',
  'sans-serif',
  'serif',
  'system-ui',
  'ui-monospace',
  'ui-rounded',
  'ui-sans-serif',
  'ui-serif',
]);

/** Returns true for the five CSS whitespace characters; a no-break space is part of a name. */
function isCssSpace(ch) {
  return /^[ \t\n\f\r]$/.test(ch);
}

/** Returns true when a character belongs to a CSS identifier or number token. */
function isCssWordChar(ch) {
  return /^[0-9A-Za-z_\-\u0080-\uffff]$/.test(ch ?? '');
}

/** Reads a single- or double-quoted CSS string literal starting at `start`. */
function readQuotedCssString(rawText, start) {
  const quote = rawText[start];
  for (let i = start + 1; i < rawText.length; i++) {
    if (rawText[i] === '\\' && i + 1 < rawText.length) {
      i += 1;
    } else if (rawText[i] === quote) {
      return { literal: rawText.slice(start, i + 1), endIndex: i };
    }
  }
  throw new Error('Unclosed CSS string');
}

/** Appends a token to `out`, inserting a single space when outer whitespace preceded it. */
function appendCssChunk(out, pendingSpace, chunk) {
  if (pendingSpace && out.length > 0) {
    return `${out} ${chunk}`;
  }
  return out + chunk;
}

/** Strips real CSS comments and collapses whitespace outside quoted strings. */
function cleanCssFragment(rawText) {
  let out = '';
  let pendingSpace = false;
  for (let i = 0; i < rawText.length; i++) {
    const ch = rawText[i];
    if (ch === '"' || ch === "'") {
      const quoted = readQuotedCssString(rawText, i);
      out = appendCssChunk(out, pendingSpace, quoted.literal);
      pendingSpace = false;
      i = quoted.endIndex;
    } else if (ch === '/' && rawText[i + 1] === '*') {
      const close = rawText.indexOf('*/', i + 2);
      if (close === -1) {
        throw new Error('Unclosed CSS comment');
      }
      if (isCssWordChar(out[out.length - 1]) && isCssWordChar(rawText[close + 2])) {
        pendingSpace = true;
      }
      i = close + 1;
    } else if (isCssSpace(ch)) {
      pendingSpace = out.length > 0;
    } else if (ch === '\\' && i + 1 < rawText.length) {
      out = appendCssChunk(out, pendingSpace, ch + rawText[i + 1]);
      pendingSpace = false;
      i += 1;
    } else {
      out = appendCssChunk(out, pendingSpace, ch);
      pendingSpace = false;
    }
  }
  return out;
}

/** Formats a PostCSS rule or at-rule node as a normalized block-key segment. */
function formatBlockSegment(node) {
  if (node.type === 'rule') {
    const selector = cleanCssFragment(node.selector);
    if (selector.length === 0) {
      throw new Error('Empty CSS selector');
    }
    return selector;
  }
  if (!Array.isArray(node.nodes)) {
    throw new Error(`At-rule "@${node.name}" has no block`);
  }
  const name = cleanCssFragment(node.name);
  const params = cleanCssFragment(node.params ?? '');
  return params.length > 0 ? `@${name} ${params}` : `@${name}`;
}

/** Records an empty leaf block key so duplicate empty blocks also throw. */
function finalizeContainerFrame(frame, seenBlockKeys) {
  if (frame.path.length === 0 || frame.hasDecls || frame.hasChildContainers) {
    return;
  }
  const emptyKey = frame.path.join(' > ');
  if (seenBlockKeys.has(emptyKey)) {
    throw new Error(`Duplicate CSS block "${emptyKey}"`);
  }
  seenBlockKeys.add(emptyKey);
}

/** Validates one PostCSS declaration and records it under its block key. */
function recordDeclaration(frame, decl, blocks, seenBlockKeys) {
  if (frame.path.length === 0) {
    throw new Error(`Declaration "${decl.prop}" outside CSS block`);
  }
  const blockKey = frame.path.join(' > ');
  const before = decl.raws?.before ?? '';
  const between = decl.raws?.between ?? '';
  if (!/^[ \t\n\f\r;]*$/.test(before) || cleanCssFragment(between) !== ':') {
    throw new Error(`Malformed CSS declaration "${decl.toString().trim()}" in "${blockKey}"`);
  }
  if (!frame.hasDecls) {
    if (seenBlockKeys.has(blockKey)) {
      throw new Error(`Duplicate CSS block "${blockKey}"`);
    }
    seenBlockKeys.add(blockKey);
    blocks[blockKey] = {};
    frame.hasDecls = true;
  }
  const prop = cleanCssFragment(decl.prop);
  if (Object.hasOwn(blocks[blockKey], prop)) {
    throw new Error(`Duplicate declaration "${prop}" in "${blockKey}"`);
  }
  let value = cleanCssFragment(decl.value);
  if (decl.important) {
    value = value.length > 0 ? `${value} !important` : '!important';
  }
  blocks[blockKey][prop] = value;
}

/**
 * Reads a stylesheet into `{ selector: { property: value } }` using PostCSS.
 * Joins nested selectors with ` > ` and throws on duplicate blocks/declarations, malformed CSS or depth > 4.
 */
export function parseCssBlocks(cssText) {
  const root = postcss.parse(cssText);
  const blocks = {};
  const seenBlockKeys = new Set();
  const stack = [
    { container: root, path: [], index: 0, hasDecls: false, hasChildContainers: false },
  ];
  const maxSteps = cssText.length * 2 + 2;

  for (let step = 0; step < maxSteps && stack.length > 0; step++) {
    const frame = stack[stack.length - 1];
    const nodes = frame.container.nodes ?? [];
    if (frame.index >= nodes.length) {
      stack.pop();
      finalizeContainerFrame(frame, seenBlockKeys);
      continue;
    }
    const node = nodes[frame.index];
    frame.index += 1;
    if (node.type === 'comment') {
      continue;
    }
    if (node.type === 'rule' || node.type === 'atrule') {
      frame.hasChildContainers = true;
      const segment = formatBlockSegment(node);
      if (frame.path.length >= 4) {
        throw new Error(`CSS nesting depth exceeds bound 4 at "${segment}"`);
      }
      stack.push({
        container: node,
        path: [...frame.path, segment],
        index: 0,
        hasDecls: false,
        hasChildContainers: false,
      });
    } else if (node.type === 'decl') {
      recordDeclaration(frame, node, blocks, seenBlockKeys);
    } else {
      throw new Error(`Unsupported CSS node "${node.type}"`);
    }
  }
  return blocks;
}

/** Splits a cleaned CSS value at its outer commas; PostCSS's own splitter also drops no-break spaces. */
function splitAtCommas(cleaned) {
  const items = [];
  let start = 0;
  let depth = 0;
  for (let i = 0; i < cleaned.length; i++) {
    const ch = cleaned[i];
    if (ch === '"' || ch === "'") {
      i = readQuotedCssString(cleaned, i).endIndex;
    } else if (ch === '\\') {
      i += 1;
    } else if (ch === '(') {
      depth += 1;
    } else if (ch === ')') {
      depth -= 1;
    } else if (ch === ',' && depth === 0) {
      items.push(cleaned.slice(start, i));
      start = i + 1;
    }
  }
  items.push(cleaned.slice(start));
  return items.map((item) => item.replace(/^ | $/g, ''));
}

/** Marks each font as a family or a generic keyword, preserving inner whitespace of quoted names. */
function normalizeFontList(rawValue) {
  const items = splitAtCommas(rawValue);
  const normalized = [];
  for (let i = 0; i < items.length; i++) {
    const part = items[i];
    let singleQuoted = null;
    if (part.startsWith('"') || part.startsWith("'")) {
      const parsed = readQuotedCssString(part, 0);
      if (parsed.endIndex === part.length - 1) {
        singleQuoted = part.slice(1, -1);
      }
    }
    if (singleQuoted !== null) {
      normalized.push(`family:${JSON.stringify(singleQuoted)}`);
    } else if (GENERIC_FONT_KEYWORDS.has(part)) {
      normalized.push(`generic:${part}`);
    } else {
      normalized.push(`family:${JSON.stringify(part)}`);
    }
  }
  return normalized.join(', ');
}

/** Separates a trailing unquoted `!important` annotation from a cleaned CSS value. */
function splitImportantSuffix(cleaned) {
  let lastUnquotedBang = -1;
  for (let i = 0; i < cleaned.length; i++) {
    const ch = cleaned[i];
    if (ch === '"' || ch === "'") {
      i = readQuotedCssString(cleaned, i).endIndex;
    } else if (ch === '\\' && i + 1 < cleaned.length) {
      i += 1;
    } else if (ch === '!') {
      lastUnquotedBang = i;
    }
  }
  if (lastUnquotedBang !== -1 && /^! ?important$/i.test(cleaned.slice(lastUnquotedBang))) {
    return {
      baseValue: cleaned.slice(0, lastUnquotedBang).replace(/ $/, ''),
      important: true,
    };
  }
  return { baseValue: cleaned, important: false };
}

/** Brings equal colours, font lists and outer spacing to one spelling while keeping quoted spaces and `!important`. */
export function normalizeCssValue(propName, rawValue) {
  const cleaned = cleanCssFragment(rawValue);
  const { baseValue, important } = splitImportantSuffix(cleaned);
  let normalized = baseValue;
  const oklchMatch = baseValue.match(
    /^oklch\( ?([+-]?[\d.]+) ([+-]?[\d.]+) ([+-]?[\d.]+)(?: ?\/ ?([+-]?[\d.]+))? ?\)$/,
  );
  if (oklchMatch) {
    const l = Number(oklchMatch[1]);
    const c = Number(oklchMatch[2]);
    const h = Number(oklchMatch[3]);
    normalized =
      oklchMatch[4] !== undefined
        ? `oklch(${l} ${c} ${h} / ${Number(oklchMatch[4])})`
        : `oklch(${l} ${c} ${h})`;
  } else if (/^#[0-9a-fA-F]+$/.test(baseValue)) {
    normalized = baseValue.toLowerCase();
  } else if (propName.includes('font-family') || propName.startsWith('--font-')) {
    normalized = normalizeFontList(baseValue);
  }
  if (!important) {
    return normalized;
  }
  return normalized.length > 0 ? `${normalized} !important` : '!important';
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
