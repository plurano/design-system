// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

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

/** Removes CSS comments; throws on a comment that is never closed. */
export function stripCssComments(cssText) {
  let out = '';
  let cursor = 0;
  const maxIterations = cssText.length + 1;
  for (let step = 0; step < maxIterations && cursor < cssText.length; step++) {
    const start = cssText.indexOf('/*', cursor);
    if (start === -1) {
      out += cssText.slice(cursor);
      break;
    }
    out += cssText.slice(cursor, start);
    const end = cssText.indexOf('*/', start + 2);
    if (end === -1) {
      throw new Error('Unclosed CSS comment in stylesheet');
    }
    cursor = end + 2;
  }
  return out;
}

/** Adds the declarations of one block to targetMap; throws on a malformed or repeated one. */
function parseDeclarationsInto(blockText, targetMap, blockKey) {
  const statements = blockText.split(';');
  for (let i = 0; i < statements.length; i++) {
    const stmt = statements[i].trim();
    if (stmt.length === 0) {
      continue;
    }
    const colonIndex = stmt.indexOf(':');
    if (colonIndex <= 0) {
      throw new Error(`Malformed CSS declaration "${stmt}" in "${blockKey}"`);
    }
    const prop = stmt.slice(0, colonIndex).trim();
    const val = stmt.slice(colonIndex + 1).trim();
    if (prop in targetMap) {
      throw new Error(`Duplicate declaration "${prop}" in "${blockKey}"`);
    }
    targetMap[prop] = val;
  }
}

/**
 * Reads a stylesheet into `{ selector: { property: value } }`.
 * Joins nested selectors with ` > ` and throws on unbalanced braces or more than four levels.
 */
export function parseCssBlocks(cssText) {
  const clean = stripCssComments(cssText);
  const blocks = {};
  const selectorStack = [];
  let tokenStart = 0;
  for (let i = 0; i < clean.length; i++) {
    const ch = clean[i];
    if (ch === '{') {
      const selector = clean.slice(tokenStart, i).trim().replace(/\s+/g, ' ');
      if (!selector) {
        throw new Error(`Empty CSS selector at offset ${i}`);
      }
      if (selectorStack.length >= 4) {
        throw new Error(`CSS nesting depth exceeds bound 4 at "${selector}"`);
      }
      selectorStack.push(selector);
      tokenStart = i + 1;
    } else if (ch === '}') {
      if (selectorStack.length === 0) {
        throw new Error(`Unmatched closing brace at offset ${i}`);
      }
      const body = clean.slice(tokenStart, i).trim();
      const blockKey = selectorStack.join(' > ');
      if (body.length > 0) {
        blocks[blockKey] ??= {};
        parseDeclarationsInto(body, blocks[blockKey], blockKey);
      }
      selectorStack.pop();
      tokenStart = i + 1;
    }
  }
  if (selectorStack.length !== 0) {
    throw new Error(`Unclosed CSS block "${selectorStack.join(' > ')}"`);
  }
  return blocks;
}

/** Marks each font as a family or a generic keyword, so quotes around a family do not matter. */
function normalizeFontList(rawValue) {
  const items = rawValue.split(',');
  const normalized = [];
  for (let i = 0; i < items.length; i++) {
    const part = items[i].trim();
    const quoted =
      (part.startsWith('"') && part.endsWith('"')) ||
      (part.startsWith("'") && part.endsWith("'"));
    if (quoted) {
      normalized.push(`family:${part.slice(1, -1)}`);
    } else if (GENERIC_FONT_KEYWORDS.has(part)) {
      normalized.push(`generic:${part}`);
    } else {
      normalized.push(`family:${part}`);
    }
  }
  return normalized.join(', ');
}

/** Brings equal colours, font lists and spacing to one spelling for comparison. */
export function normalizeCssValue(propName, rawValue) {
  const trimmed = rawValue.trim();
  const oklchMatch = trimmed.match(
    /^oklch\(\s*([+-]?[\d.]+)\s+([+-]?[\d.]+)\s+([+-]?[\d.]+)(?:\s*\/\s*([+-]?[\d.]+))?\s*\)$/,
  );
  if (oklchMatch) {
    const l = Number(oklchMatch[1]);
    const c = Number(oklchMatch[2]);
    const h = Number(oklchMatch[3]);
    if (oklchMatch[4] !== undefined) {
      return `oklch(${l} ${c} ${h} / ${Number(oklchMatch[4])})`;
    }
    return `oklch(${l} ${c} ${h})`;
  }
  if (/^#[0-9a-fA-F]+$/.test(trimmed)) {
    return trimmed.toLowerCase();
  }
  if (propName.includes('font-family') || propName.startsWith('--font-')) {
    return normalizeFontList(trimmed);
  }
  return trimmed.replace(/\s+/g, ' ');
}

/** Returns the missing, extra and different declarations between two parsed stylesheets. */
export function compareCssBlocks(expectedBlocks, actualBlocks) {
  const missing = [];
  const extra = [];
  const different = [];

  const expectedSelectors = Object.keys(expectedBlocks);
  for (let i = 0; i < expectedSelectors.length; i++) {
    const selector = expectedSelectors[i];
    const expDecls = expectedBlocks[selector];
    const actDecls = actualBlocks[selector];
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
      if (!(prop in actDecls)) {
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
    const expDecls = expectedBlocks[selector];
    const actProps = Object.keys(actDecls);
    for (let j = 0; j < actProps.length; j++) {
      const prop = actProps[j];
      if (!expDecls || !(prop in expDecls)) {
        extra.push(`${selector} ${prop}`);
      }
    }
  }

  return { missing, extra, different };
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
  return lines.join('\n');
}
