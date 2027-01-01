// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

// Reads a project's own copy of a theme and compares it with expected.json.
// The files come from other repositories: they are read as text and never
// imported or run.

import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import postcss from 'postcss';
import { normalizeCssValue } from '../test/lib/parse-css.mjs';

const MAX_DEPTH = 32;
// Keeps the time to match one line small.
const MAX_LINE = 400;
const KNOWN = fileURLToPath(new URL('./known/', import.meta.url));
const MARKER = /^@@ ([A-Za-z0-9]+) @@$/;
const COMMENT = String.raw`(?:\/\/.*|\/\*(?:[^*]|\*(?!\/))*\*\/)`;
const COMMENT_LINE = new RegExp(`^${COMMENT}$`);
const ENTRY = new RegExp(
  String.raw`^([A-Za-z_$][A-Za-z0-9_$]*):\s*(?:'([^'\\]*)'|(-?[0-9]+(?:\.[0-9]+)?)|(true|false)|(\{))\s*(,?)\s*${COMMENT}?$`,
);

// A comment, a quoted string or one plain character; no backslash and no unquoted `url(`.
const CSS_TEXT =
  /\/\*[^]*?\*\/|"[^"\\\r\n\f]*"|'[^'\\\r\n\f]*'|(?!\/\*|url\([ \t\r\n]*[^"' \t\r\n])[\t\r\n !#-&(-[\]-~]/giy;
const PROPERTY = /^--[A-Za-z0-9_-]+$/;
// The at-rules the files use. Another one can change a token without declaring it, as `@property` does.
const AT_RULES = new Set(['bottom-center', 'import', 'media', 'page']);

const INTERFACE_NAMES = {
  presetDesktop: 'desktop',
  preset10Foot: '10foot',
  presetHandheld: 'handheld',
  presetDashboard: 'dashboard',
};
const INTERFACE_FIELDS = {
  minTargetSize: ['--ui-min-target-size', 'string'],
  controlHeight: ['--ui-control-height', 'string'],
  baseFontSize: ['--ui-font-size-base', 'string'],
  spacingScale: ['--ui-spacing-scale', 'number'],
  radius: ['--ui-radius', 'string'],
  emphasizeFocus: ['--ui-focus-emphasis', 'boolean'],
};

/**
 * Reads the lines of one object from `start` to its closing `};`: strings, numbers, booleans and one
 * nested level, one entry a line. Returns the object and the index of the closing line.
 */
function readObject(lines, start, file, name) {
  const top = Object.create(null);
  let target = top;
  let commaMissing = false;
  for (let i = start; i < lines.length; i++) {
    const line = lines[i].trim();
    const fail = (why) => new Error(`${file}: const ${name}, line ${i + 1}: ${why}`);
    if (line.length > MAX_LINE) throw fail(`is longer than ${MAX_LINE} characters`);
    if (line === '' || COMMENT_LINE.test(line)) continue;
    if (target === top && line === '};') return { value: top, end: i };
    if (target !== top && (line === '}' || line === '},')) {
      target = top;
      commaMissing = line === '}';
      continue;
    }
    const entry = line.match(ENTRY);
    if (entry === null) throw fail(`unreadable form ${JSON.stringify(line.slice(0, 80))}`);
    const [, key, string, number, boolean, brace, comma] = entry;
    if (commaMissing) throw fail('the entry before has no comma');
    commaMissing = brace === undefined && comma === '';
    if (Object.hasOwn(target, key)) throw fail(`key "${key}" is doubled`);
    if (brace !== undefined) {
      if (target !== top || comma !== '') throw fail('unreadable nested object');
      target[key] = Object.create(null);
      target = target[key];
    } else if (string !== undefined) {
      target[key] = string;
    } else {
      target[key] = number !== undefined ? Number(number) : boolean === 'true';
    }
  }
  throw new Error(`${file}: const ${name}, line ${start}: the object is not closed`);
}

/**
 * Reads the token objects of a TypeScript file. Every line outside them must equal the known file in
 * `known/`, where a line `@@ name @@` stands for the entries of an object: code that was never seen
 * could change a token in more ways than a search can find.
 */
function readObjects(theme, text, file) {
  const known = fs.readFileSync(`${KNOWN}${theme}.txt`, 'utf8').split('\n');
  const lines = text.split('\n');
  const unknown = (at) => {
    const found = at < lines.length ? JSON.stringify(lines[at].slice(0, 80)) : 'the end of the file';
    return new Error(`${file}: line ${at + 1} differs from drift/known/${theme}.txt: ${found}`);
  };
  const objects = Object.create(null);
  let at = 0;
  for (const line of known) {
    const name = line.match(MARKER)?.[1];
    if (name !== undefined) {
      const { value, end } = readObject(lines, at, file, name);
      objects[name] = value;
      at = end;
    } else if (lines[at] === line) {
      at += 1;
    } else {
      throw unknown(at);
    }
  }
  if (at !== lines.length) throw unknown(at);
  return objects;
}

/** Turns colour keys such as `cardForeground` into `--color-card-foreground` declarations. */
function colorBlock(tokens, file, name) {
  if (typeof tokens !== 'object') throw new Error(`${file}: const ${name}: an object of colours is missing`);
  const block = {};
  for (const [key, value] of Object.entries(tokens)) {
    if (typeof value !== 'string') throw new Error(`${file}: const ${name}: "${key}" is not a string`);
    block[`--color-${key.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`)}`] = value;
  }
  return block;
}

/** Reads the light and dark consts of the neutral theme. */
function readNeutral(text, file) {
  const { lightTokens, darkTokens } = readObjects('neutral', text, file);
  return {
    blocks: {
      ':root': colorBlock(lightTokens, file, 'lightTokens'),
      '.dark': colorBlock(darkTokens, file, 'darkTokens'),
    },
  };
}

/** Reads the palette preset of the violet-amber theme. */
function readPalette(text, file) {
  const name = 'presetSnatchArr';
  const preset = readObjects('violet-amber', text, file)[name];
  const unknown = Object.keys(preset).filter((key) => !['name', 'light', 'dark'].includes(key));
  if (unknown.length > 0) throw new Error(`${file}: const ${name}: unknown field "${unknown[0]}"`);
  return {
    blocks: { ':root': colorBlock(preset.light, file, name), '.dark': colorBlock(preset.dark, file, name) },
  };
}

/** Turns one interface preset into its `--ui-*` declarations. */
function interfaceBlock(preset, file, name) {
  const block = {};
  for (const [key, value] of Object.entries(preset)) {
    if (key === 'name') continue;
    if (!Object.hasOwn(INTERFACE_FIELDS, key)) throw new Error(`${file}: const ${name}: unknown field "${key}"`);
    const [property, type] = INTERFACE_FIELDS[key];
    if (typeof value !== type) throw new Error(`${file}: const ${name}: "${key}" is not a ${type}`);
    block[property] = type === 'boolean' ? String(Number(value)) : String(value);
  }
  return block;
}

/** Reads the four interface presets; each must keep its name, which the `presets` list relies on. */
function readInterface(text, file) {
  const blocks = {};
  for (const [name, preset] of Object.entries(readObjects('interface', text, file))) {
    const wanted = INTERFACE_NAMES[name];
    if (preset.name !== wanted) throw new Error(`${file}: const ${name}: "name" is not "${wanted}"`);
    blocks[`[data-interface="${wanted}"]`] = interfaceBlock(preset, file, name);
  }
  return { blocks };
}

/**
 * Empties the comments of a stylesheet and throws on text the check does not know. Without a backslash,
 * an unquoted `url(` and special characters outside quotes, postcss and a browser see the same words.
 */
function plainCss(text, file) {
  let end = 0;
  const plain = text.replace(CSS_TEXT, (part, offset) => {
    end = offset + part.length;
    return part.startsWith('/*') ? part.replace(/[^\n]/g, ' ') : part;
  });
  if (end !== text.length) {
    const line = text.slice(0, end).split('\n').length;
    throw new Error(`${file}: line ${line}: unsupported CSS text ${JSON.stringify(text.slice(end, end + 40))}`);
  }
  return plain;
}

/** Throws on an at-rule or a custom property in a form the check does not know. */
function assertKnownNode(node, file) {
  const fail = (what) => new Error(`${file}: line ${node.source.start.line}: unsupported ${JSON.stringify(what)}`);
  if (node.type === 'atrule' && !AT_RULES.has(node.name)) throw fail(`@${node.name} ${node.params}`);
  // postcss reads `--a, :root { ... }` as a property, a browser as a rule.
  if (node.type === 'decl' && node.prop.startsWith('--') && !(PROPERTY.test(node.prop) && !/[{}]/.test(node.value))) {
    throw fail(node.toString().slice(0, 80));
  }
}

/** Names the place of a declaration: its at-rules and selector, outermost first. */
function blockKey(decl) {
  // Directly in an at-rule there is no selector, and the key ends in an empty part.
  const parts = decl.parent.type === 'atrule' ? [''] : [];
  let node = decl.parent;
  for (let depth = 0; node.type !== 'root'; depth++) {
    if (depth === MAX_DEPTH) throw new Error('rules are nested too deeply');
    const label = node.type === 'atrule' ? `@${node.name} ${node.params}`.trim() : node.selector;
    parts.unshift(label.replace(/\s+/g, ' '));
    node = node.parent;
  }
  return parts.join(' > ');
}

/** Says whether only spaces and semicolons surround the name; postcss drops a `*` before it, browsers do not. */
function isPlainDecl({ raws }) {
  return /^[\s;]*$/.test(raws.before) && /^\s*:\s*$/.test(raws.between);
}

/**
 * Reads the custom properties a theme cares about from a whole stylesheet: every
 * one it owns, wherever declared, and every one on a selector of its blocks.
 * `order` lists for each property the places that declare it, first to last.
 */
export function readCss(text, file, expected) {
  const owned = new Set(Object.values(expected).flatMap((block) => Object.keys(block)));
  const blocks = Object.create(null);
  const order = Object.create(null);
  const root = postcss.parse(plainCss(text, file));
  root.walk((node) => assertKnownNode(node, file));
  root.walkDecls(/^--/, (decl) => {
    const key = blockKey(decl);
    if (!owned.has(decl.prop) && !Object.hasOwn(expected, key)) return;
    const where = `${file}: line ${decl.source.start.line}: "${decl.prop}" in "${key}"`;
    if (!isPlainDecl(decl)) throw new Error(`${where} has an unreadable form`);
    if (decl.important) throw new Error(`${where} is !important`);
    blocks[key] ??= Object.create(null);
    if (Object.hasOwn(blocks[key], decl.prop)) throw new Error(`${where} is declared twice`);
    blocks[key][decl.prop] = decl.value.trim();
    order[decl.prop] ??= [];
    order[decl.prop].push(key);
  });
  return { blocks, order };
}

const READERS = {
  neutral: readNeutral,
  'violet-amber': readPalette,
  interface: readInterface,
  concordia: readCss,
  editorial: readCss,
};

/** Reads a project file of one theme into `{ blocks: { selector: { property: value } }, order }`; only CSS has an order. */
export function readTheme(name, text, file, expected) {
  if (!Object.hasOwn(READERS, name)) throw new Error(`No reader for the theme "${name}"`);
  try {
    return READERS[name](text, file, expected);
  } catch (error) {
    if (error.message.startsWith(`${file}:`)) throw error;
    throw new Error(`${file}: ${error.reason ?? error.message}${error.line ? `, line ${error.line}` : ''}`);
  }
}

/** Says whether a project value equals a package value; a form the reader refuses equals nothing. */
function sameValue(property, live, wanted) {
  const normalized = normalizeCssValue(property, wanted);
  try {
    return normalizeCssValue(property, live) === normalized;
  } catch {
    return false;
  }
}

/** Sorts one package value into the report: silent, known, taken over or drift. */
function compareValue(report, theme, selector, property, live) {
  const source = theme.blocks[selector][property];
  const correction = (theme.corrections ?? []).find((c) => c.selector === selector && c.property === property);
  const row = { selector, property, package: correction?.value ?? source, project: live };
  if (live === undefined) {
    report.drift.push({ kind: 'missing', ...row });
  } else if (correction && sameValue(property, live, correction.source)) {
    report.known.push({ ...row, reason: correction.reason });
  } else if (correction && sameValue(property, live, correction.value)) {
    report.taken.push({ ...row, reason: correction.reason });
  } else if (!sameValue(property, live, source)) {
    report.drift.push({ kind: 'different', ...row });
  }
}

/** Reports a property whose places follow each other in another order: the last one wins in CSS. */
function compareOrder(report, theme, order) {
  for (const [property, places] of Object.entries(order)) {
    const wanted = Object.keys(theme.blocks).filter((key) => Object.hasOwn(theme.blocks[key], property));
    const project = places.filter((key) => wanted.includes(key)).join(', ');
    const own = wanted.filter((key) => places.includes(key)).join(', ');
    if (project !== own) report.drift.push({ kind: 'order', selector: 'all places of', property, package: own, project });
  }
}

/** Compares what was read from a project with one theme of expected.json. */
export function compareTheme(theme, { blocks: live, order = {} }) {
  const report = { drift: [], known: [], taken: [] };
  for (const [selector, block] of Object.entries(theme.blocks)) {
    for (const property of Object.keys(block)) {
      const found = Object.hasOwn(live, selector) && Object.hasOwn(live[selector], property);
      compareValue(report, theme, selector, property, found ? live[selector][property] : undefined);
    }
  }
  for (const [selector, block] of Object.entries(live)) {
    for (const [property, value] of Object.entries(block)) {
      if (Object.hasOwn(theme.blocks, selector) && Object.hasOwn(theme.blocks[selector], property)) continue;
      report.drift.push({ kind: 'extra', selector, property, package: undefined, project: value });
    }
  }
  compareOrder(report, theme, order);
  return report;
}
