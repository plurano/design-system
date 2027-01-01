// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

// Reads a project's own copy of a theme and compares it with expected.json.
// The files come from other repositories: they are read as text and never
// imported or run.

import postcss from 'postcss';
import { normalizeCssValue } from '../test/lib/parse-css.mjs';

const MAX_DEPTH = 32;
// The project files have a few thousand characters. The searches below grow with the square of the
// length for a text of unclosed comments; at this size they still end within seconds.
const MAX_TS_LENGTH = 64 * 1024;
// Comments, strings and template strings, in the order they open.
const LEXEMES = /\/\*[\s\S]*?\*\/|\/\/[^\n\r\u2028\u2029]*|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\[\s\S]|[^`\\])*`/g;
const ENTRY = /^([A-Za-z_$][A-Za-z0-9_$]*):\s*(?:'([^'\\]*)'|(-?[0-9]+(?:\.[0-9]+)?)|(true|false)|(\{))\s*(,?)$/;

// The statements of the project files that name a token object or type after its declaration, line by
// line. Only these exact statements are accepted: a line alone could be part of another expression.
const KNOWN_USES = {
  neutral: [['const light = options.light ?? lightTokens;'], ['const dark = options.dark ?? darkTokens;']],
  'violet-amber': [['const semantic: SemanticTokens = {']],
  interface: [
    [
      'export const presets: Record<InterfaceType, InterfacePreset> = {',
      'desktop: presetDesktop,',
      "'10foot': preset10Foot,",
      'handheld: presetHandheld,',
      'dashboard: presetDashboard,',
      '};',
    ],
  ],
};
// What may stand between two words: spaces and comments. Each comment matches in one way only.
const GAP = String.raw`(?:\s|\/\*(?:[^*]|\*(?!\/))*\*\/|\/\/[^\n\r\u2028\u2029]*[\n\r\u2028\u2029])`;
const TYPES = '(?:SemanticTokens|PaletteTokens|PalettePreset|InterfacePreset)';
// A new token object: a name that starts with `preset` or has one of the token types, and gets a
// value. It may stand anywhere in a declaration, also after a comma.
const TOKEN_CONST = new RegExp(
  String.raw`(?<![A-Za-z0-9_$.])(?:(preset(?!s\b)[A-Za-z0-9_$]+)${GAP}*(?::|=(?!=))|([A-Za-z0-9_$]+)${GAP}*:${GAP}*${TYPES}\b[^;,(){}=]*=)`,
  'g',
);
// An exported one is found by its type alone, whatever follows the type.
const EXPORTED_CONST = new RegExp(
  String.raw`\bexport${GAP}+const${GAP}+([A-Za-z0-9_$]+)${GAP}*:${GAP}*${TYPES}\b`,
  'g',
);

const INTERFACE_CONSTS = ['presetDesktop', 'preset10Foot', 'presetHandheld', 'presetDashboard'];
const INTERFACE_FIELDS = {
  minTargetSize: ['--ui-min-target-size', 'string'],
  controlHeight: ['--ui-control-height', 'string'],
  baseFontSize: ['--ui-font-size-base', 'string'],
  spacingScale: ['--ui-spacing-scale', 'number'],
  radius: ['--ui-radius', 'string'],
  emphasizeFocus: ['--ui-focus-emphasis', 'boolean'],
};

/** Empties comments and template strings and keeps every line break, so line numbers stay. */
function blankComments(text) {
  return text.replace(LEXEMES, (found) => {
    if (found.startsWith("'") || found.startsWith('"')) return found;
    const blank = found.replace(/[^\n]/g, ' ');
    return found.startsWith('`') ? `\`${blank.slice(2)}\`` : blank;
  });
}

/** Finds the one declaration of a const and returns the lines and the index after its opening line. */
function findConst(text, file, name) {
  if (text.length > MAX_TS_LENGTH) throw new Error(`${file} is longer than ${MAX_TS_LENGTH} characters`);
  const code = blankComments(text);
  const found = [...code.matchAll(new RegExp(`\\bconst\\s+${name}(?![A-Za-z0-9_$])`, 'g'))];
  const lineOf = (match) => code.slice(0, match.index).split('\n').length;
  if (found.length !== 1) {
    const where = found.length === 0 ? 'is missing' : `is declared twice, lines ${found.map(lineOf).join(' and ')}`;
    throw new Error(`${file}: const ${name} ${where}`);
  }
  const lines = code.split('\n');
  const start = lineOf(found[0]);
  const opening = new RegExp(`^export const ${name}(?:\\s*:\\s*[A-Za-z0-9_]+)?\\s*=\\s*\\{$`);
  if (!opening.test(lines[start - 1].trim())) {
    throw new Error(`${file}: const ${name}, line ${start}: unreadable form`);
  }
  return { lines, start };
}

/** Splits a text into trimmed lines and empties the known statements, so line numbers stay. */
function withoutKnownUses(text, uses) {
  const lines = text.split('\n').map((line) => line.trim());
  for (const use of uses) {
    for (let i = 0; i + use.length <= lines.length; i++) {
      if (use.every((line, k) => lines[i + k] === line)) lines.fill('', i, i + use.length);
    }
  }
  return lines;
}

/**
 * Throws when a token object is used in a way that could change it, or when the file declares one more.
 * Reads the raw text, comments and strings included: code that blankComments takes for a comment,
 * for example after the regular expression `/[/*]/`, cannot hide a use here.
 */
function assertOnlyConsts(text, file, names, uses) {
  const lines = withoutKnownUses(text, uses);
  const rest = lines.join('\n');
  for (const match of [...rest.matchAll(TOKEN_CONST), ...rest.matchAll(EXPORTED_CONST)]) {
    const name = match[1] ?? match[2];
    if (!names.includes(name)) throw new Error(`${file}: const ${name} is not known to the check`);
  }
  const declared = new Set();
  for (const [i, line] of lines.entries()) {
    const used = names.find((name) => new RegExp(`(?<![A-Za-z0-9_$])${name}(?![A-Za-z0-9_$])`).test(line));
    if (used === undefined) continue;
    // readTsConst has already accepted one declaration of this name.
    if (!declared.has(used) && new RegExp(`^export const ${used}(?![A-Za-z0-9_$])`).test(line)) {
      declared.add(used);
      continue;
    }
    throw new Error(`${file}: const ${used}, line ${i + 1}: unknown use ${JSON.stringify(line.slice(0, 80))}`);
  }
}

/** Reads the object of an exported const: strings, numbers, booleans and one nested level. */
export function readTsConst(text, file, name) {
  const { lines, start } = findConst(text, file, name);
  const top = Object.create(null);
  let target = top;
  let commaMissing = false;
  for (let i = start; i < lines.length; i++) {
    const line = lines[i].trim();
    const fail = (why) => new Error(`${file}: const ${name}, line ${i + 1}: ${why}`);
    if (line === '') continue;
    if (target === top && line === '};') return top;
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
  const block = (name) => colorBlock(readTsConst(text, file, name), file, name);
  const blocks = { ':root': block('lightTokens'), '.dark': block('darkTokens') };
  assertOnlyConsts(text, file, ['lightTokens', 'darkTokens'], KNOWN_USES.neutral);
  return { blocks };
}

/** Reads the palette preset of the violet-amber theme. */
function readPalette(text, file) {
  const name = 'presetSnatchArr';
  const preset = readTsConst(text, file, name);
  const unknown = Object.keys(preset).filter((key) => !['name', 'light', 'dark'].includes(key));
  if (unknown.length > 0) throw new Error(`${file}: const ${name}: unknown field "${unknown[0]}"`);
  assertOnlyConsts(text, file, [name], KNOWN_USES['violet-amber']);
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

/** Reads the four interface presets. */
function readInterface(text, file) {
  const blocks = {};
  for (const name of INTERFACE_CONSTS) {
    const preset = readTsConst(text, file, name);
    if (typeof preset.name !== 'string') throw new Error(`${file}: const ${name}: "name" is not a string`);
    const selector = `[data-interface="${preset.name}"]`;
    if (Object.hasOwn(blocks, selector)) throw new Error(`${file}: const ${name}: name "${preset.name}" is doubled`);
    blocks[selector] = interfaceBlock(preset, file, name);
  }
  assertOnlyConsts(text, file, INTERFACE_CONSTS, KNOWN_USES.interface);
  return { blocks };
}

/** Names the place of a declaration: its at-rules and selector, outermost first. */
function blockKey(decl) {
  const parts = [];
  let node = decl.parent;
  for (let depth = 0; node.type !== 'root'; depth++) {
    if (depth === MAX_DEPTH) throw new Error('rules are nested too deeply');
    const label = node.type === 'atrule' ? `@${node.name} ${node.params}`.trim() : node.selector;
    parts.unshift(label.replace(/\s+/g, ' '));
    node = node.parent;
  }
  return parts.join(' > ');
}

/** Resolves the escapes of a property name, which can spell an owned name in another way. */
function plainName(prop) {
  return prop.replace(/\\(?:([0-9a-f]{1,6})(?:\r\n|[ \t\r\n\f])?|([\s\S]))/gi, (_, hex, char) => {
    if (hex === undefined) return char;
    const code = Number.parseInt(hex, 16);
    // CSS reads a number outside Unicode as the replacement character.
    return String.fromCodePoint(code > 0x10ffff ? 0xfffd : code);
  });
}

/** Says whether only spaces, semicolons and comments surround the name; postcss drops a `*` before it, browsers do not. */
function isPlainDecl({ raws }) {
  const between = raws.between.replace(/\/\*[\s\S]*?\*\//g, '');
  return /^[ \t\r\n\f;]*$/.test(raws.before) && /^[ \t\r\n\f]*:[ \t\r\n\f]*$/.test(between);
}

/** Throws on an `@property` rule that gives an owned property another start value. */
function assertNoPropertyRule(root, file, owned) {
  root.walkAtRules(/^property$/i, (rule) => {
    const name = plainName(rule.params);
    if (/^--[A-Za-z0-9_.-]+$/.test(name) && !owned.has(name)) return;
    throw new Error(`${file}: line ${rule.source.start.line}: unsupported "@property ${rule.params}"`);
  });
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
  const root = postcss.parse(text);
  assertNoPropertyRule(root, file, owned);
  root.walkDecls((decl) => {
    const prop = plainName(decl.prop);
    if (!prop.startsWith('--')) return;
    const key = blockKey(decl);
    if (!owned.has(prop) && !Object.hasOwn(expected, key)) return;
    const where = `${file}: line ${decl.source.start.line}: "${prop}" in "${key}"`;
    if (!isPlainDecl(decl)) throw new Error(`${where} has an unreadable form`);
    if (decl.important) throw new Error(`${where} is !important`);
    blocks[key] ??= Object.create(null);
    if (Object.hasOwn(blocks[key], prop)) throw new Error(`${where} is declared twice`);
    blocks[key][prop] = decl.value;
    order[prop] ??= [];
    order[prop].push(key);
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
