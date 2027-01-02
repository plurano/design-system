// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

// Reads a project's own copy of a theme and compares it with expected.json.
// The files come from other repositories: they are read as text and never
// imported or run.

import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { transform } from 'lightningcss';
import { normalizeCssValue } from '../test/lib/parse-css.mjs';

// Lightning CSS ends the process on very deep nesting: 1000 levels work, 2000 `@media` blocks do not.
// Counting every opening bracket needs no knowledge of CSS, and nesting cannot be deeper than the count.
const MAX_BRACKETS = 1000;
// Lightning CSS rounds the numbers in functions it knows: `rgb(23.1 35 27)` becomes `#17231b`. It gets to see
// only these names, which stand in selectors or, as `url(`, have content with rules of its own.
const SHOWN = new Set(
  [
    'url is not has where -webkit-any -moz-any nth-child nth-last-child nth-of-type nth-last-of-type nth-col nth-last-col',
    'lang dir host state slotted part highlight cue cue-region picker active-view-transition-type view-transition-group',
    'view-transition-image-pair view-transition-old view-transition-new',
  ].flatMap((names) => names.split(' ')),
);
// Any other function name gets its first character moved to this private part of Unicode.
const HIDE = 0xe000;
const HIDDEN = /[\ue000-\ue07f]/g;
// A CSS name, and the bracket that makes it a function.
const NAME = /@?[\w\x80-\uffff-]+\(?/g;
// Reads from left to right as CSS does, so that digits in `--release-20270101` and `#17231b` are part of a
// name, while `0-1e2px` is two numbers. Only a number is captured, without its sign and its unit.
const IDENT = String.raw`(?:--|-?[a-z_\x80-\uffff])[\w\x80-\uffff-]*`;
const NUMBER = new RegExp(String.raw`<!--|#[\w\x80-\uffff-]*|${IDENT}|((?:\d*\.)?\d+(?:e[+-]?\d+)?)(?:${IDENT})?`, 'gi');
// Lightning CSS keeps about seven digits of a number, so eight characters or an exponent are too many.
const MAX_NUMBER = 7;
// Keeps the time to match one line small.
const MAX_LINE = 400;
const KNOWN = fileURLToPath(new URL('./known/', import.meta.url));
const MARKER = /^@@ ([A-Za-z0-9]+) @@$/;
const COMMENT = String.raw`(?:\/\/.*|\/\*(?:[^*]|\*(?!\/))*\*\/)`;
const COMMENT_LINE = new RegExp(`^${COMMENT}$`);
const ENTRY = new RegExp(
  String.raw`^([A-Za-z_$][A-Za-z0-9_$]*):\s*(?:'([^'\\\r]*)'|(-?(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,8})?)|(true|false)|(\{))\s*(,?)\s*${COMMENT}?$`,
);

// The rules the files use. Another one can change a token without declaring it, as `@property` does.
const RULES = new Set(['import', 'margin-box', 'media', 'nested-declarations', 'page', 'style']);
// The check does not read imported files, so a new import needs a look.
const IMPORTS = new Set(['tailwindcss']);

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
 * Prepares a stylesheet so that Lightning CSS keeps every value as it is written. It does not know the
 * hidden function names, so it leaves their content alone, and every column stays the same.
 */
function hideFunctions(text) {
  if (text.split(/[{([]/).length - 1 > MAX_BRACKETS) throw new Error(`more than ${MAX_BRACKETS} opening brackets`);
  // An escape can hide a name or a number from the patterns; the other characters mark the hidden names.
  const wrong = text.search(/[\\\ue000-\ue07f]/);
  if (wrong !== -1) {
    const line = text.slice(0, wrong).split('\n').length;
    throw new Error(`line ${line}: unsupported ${text[wrong] === '\\' ? 'escape' : 'character'}`);
  }
  // CSS may see `url(` at the end of a longer name, as in `<!--url(`. Only this function has content with
  // rules of its own, so a changed `url(` is the one change that alters how the text after it is read.
  const longer = text.match(/[\w\x80-\uffff-]url\(/i);
  if (longer !== null) {
    const line = text.slice(0, longer.index).split('\n').length;
    throw new Error(`line ${line}: unsupported name that ends in "url("`);
  }
  for (const [, number = ''] of text.matchAll(NUMBER)) {
    if (number.length > MAX_NUMBER || /e/i.test(number)) {
      throw new Error(`the number ${number.slice(0, 20)} is too exact to compare`);
    }
  }
  return text.replace(NAME, (name) => {
    // `@media(` is the name of a rule, not of a function.
    if (!name.endsWith('(') || name.startsWith('@') || name.charCodeAt(0) > 0x7f || SHOWN.has(name.slice(0, -1).toLowerCase())) return name;
    return String.fromCharCode(HIDE + name.charCodeAt(0)) + name.slice(1);
  });
}

/** Gives the functions their names back. */
function showFunctions(text) {
  return text.replace(HIDDEN, (first) => String.fromCharCode(first.charCodeAt(0) - HIDE));
}

/** Runs a stylesheet through Lightning CSS, whose parser is the one of Firefox; text it must skip or repair throws. */
function parseCss(text, StyleSheet) {
  const { code, warnings } = transform({
    filename: 'theme.css',
    code: Buffer.from(text),
    errorRecovery: false,
    visitor: { StyleSheet },
  });
  if (warnings.length > 0) throw Object.assign(new Error(warnings[0].message), { loc: warnings[0].loc });
  return code.toString();
}

/** Lists the rules inside a rule; the margin boxes of `@page` get a type like the others. */
function innerRules({ type, value }) {
  if (type !== 'page') return value.rules ?? [];
  return value.rules.map((box) => ({ type: 'margin-box', value: box }));
}

const SPACE = { type: 'token', value: { type: 'white-space', value: ' ' } };
// Keeps two words apart: `sol/**/id` is not `solid`.
const EMPTY_COMMENT = { type: 'token', value: { type: 'comment', value: '' } };
const isGap = ({ type, value }) => type === 'token' && (value.type === 'white-space' || value.type === 'comment');
const isComma = ({ type, value }) => type === 'token' && value.type === 'comma';
const isSlash = ({ type, value }) => type === 'token' && value.type === 'delim' && value.value === '/';

/** Lightning CSS reads `150ms` and writes `.15s`. It keeps seven digits, the rest is rounding. */
function milliseconds({ type, value }) {
  return { type: 'milliseconds', value: Number((type === 'seconds' ? value * 1000 : value).toPrecision(7)) };
}

/**
 * Gives equal values one form: no space at the ends, one after a comma, one on each side of a slash, and
 * one for any other run of spaces and comments. Functions are at most MAX_BRACKETS deep.
 */
function tidy(value) {
  const parts = [];
  let gap = null;
  for (const part of value) {
    if (isGap(part)) {
      gap = gap === SPACE || part.value.type === 'white-space' ? SPACE : EMPTY_COMMENT;
      continue;
    }
    const last = parts.at(-1);
    if (last !== undefined && !isComma(part)) {
      if (isComma(last) || isSlash(last) || isSlash(part)) parts.push(SPACE);
      else if (gap !== null) parts.push(gap);
    }
    parts.push(part.type === 'time' ? { type: 'time', value: milliseconds(part.value) } : part);
    gap = null;
  }
  return parts;
}

/** Tidies a value and the content of every function in it. The place of a `url(` in the file is not part of it. */
function tidyAll(value) {
  const root = tidy(value);
  const waiting = [root];
  while (waiting.length > 0) {
    const parts = waiting.pop();
    for (const [i, part] of parts.entries()) {
      if (part.type === 'url') parts[i] = { type: 'url', value: { ...part.value, loc: { line: 1, column: 1 } } };
      if (part.type !== 'function') continue;
      const inner = tidy(part.value.arguments);
      parts[i] = { type: 'function', value: { ...part.value, arguments: inner } };
      waiting.push(inner);
    }
  }
  return root;
}

/**
 * Lists every custom property of a stylesheet in document order. `place` is the same text for two rules
 * with the same selectors and at-rules, however they are written. Declarations after a nested rule belong
 * to the rule around them. `line` and `column` are those of the rule.
 */
function listProperties(text) {
  let sheet;
  parseCss(text, (parsed) => void (sheet = parsed));
  const found = [];
  const waiting = sheet.rules.map((rule) => ({ rule, outer: '' })).reverse();
  while (waiting.length > 0) {
    const { rule, outer } = waiting.pop();
    const { type, value } = rule;
    const line = (value?.loc?.line ?? 0) + 1;
    const column = value?.loc?.column ?? 1;
    if (!RULES.has(type)) throw new Error(`line ${line}: unsupported rule of type "${type}"`);
    if (type === 'import' && !IMPORTS.has(value.url)) throw new Error(`line ${line}: unsupported import "${value.url}"`);
    const own = JSON.stringify([type, value.query, value.selectors, value.marginBox]);
    const place = type === 'nested-declarations' ? outer : outer + own;
    const { declarations = [], importantDeclarations = [] } = value.declarations ?? {};
    for (const [list, important] of [[declarations, false], [importantDeclarations, true]]) {
      for (const { property, value: custom } of list) {
        if (property !== 'custom' || !custom.name.startsWith('--')) continue;
        found.push({ place, line, column, important, name: custom.name, value: custom.value });
      }
    }
    for (const inner of innerRules(rule).reverse()) waiting.push({ rule: inner, outer: place });
  }
  return found;
}

/**
 * Lists the custom properties with every value as it is written. `hideFunctions` finds names by a pattern
 * and not as CSS does, so the text as written must declare the same properties in the same order, in rules
 * at the same line and column, and with the same rule, importance and value where no name is hidden. The
 * parser gives no position for a declaration. No stylesheet is known to fail this, so the tests pass a
 * faulty `hide`.
 */
export function customProperties(text, hide = hideFunctions) {
  const hidden = listProperties(hide(text));
  const written = listProperties(text);
  const spot = (found) => found && `line ${found.line}, column ${found.column}: ${found.name}`;
  const isSame = (a, b) => {
    if (spot(a) !== spot(b) || a.important !== b.important) return false;
    return ['place', 'value'].every((key) => {
      const text = JSON.stringify(a[key]);
      return text.search(HIDDEN) !== -1 || text === JSON.stringify(b[key]);
    });
  };
  for (let i = 0; i < Math.max(hidden.length, written.length); i += 1) {
    if (isSame(hidden[i], written[i])) continue;
    throw new Error(`${spot(written[i] ?? hidden[i])} is lost, added or changed when the function names are hidden`);
  }
  return hidden.map((found) => ({ ...found, value: tidyAll(found.value) }));
}

/** Writes a parsed value as CSS text. */
function printCss(value) {
  const code = parseCss(':root { --v: 0; }', (sheet) => {
    sheet.rules[0].value.declarations.declarations = [{ property: 'custom', value: { name: '--v', value } }];
    return sheet;
  });
  return showFunctions(code.slice(code.indexOf('--v: ') + 5, code.lastIndexOf(';')));
}

/**
 * Writes a parsed value for the report. Lightning CSS cannot write every value, and it rounds some. Text
 * that does not read back as the same value could equal another one, so such a value is shown as parsed.
 */
function printValue(value) {
  const parsed = JSON.stringify(value);
  let reason = 'it reads back as another value';
  try {
    const text = printCss(value);
    const [again] = customProperties(`:root { --v: ${text}; }`);
    if (JSON.stringify(again.value) === parsed) return text;
  } catch (error) {
    reason = error.message;
  }
  return `parsed as ${parsed}, not written as CSS: ${reason}`;
}

/** Parses the blocks of a theme, with keys such as `@media (a: b) > :root`: the key of each place and the parsed values. */
function parseExpected(expected) {
  const keys = new Map();
  const values = Object.create(null);
  for (const [key, block] of Object.entries(expected)) {
    const parts = key.split(' > ');
    const body = Object.entries(block).map(([name, value]) => `${name}: ${value};`);
    const text = `${parts.join(' { ')} { ${body.join(' ')} }${' }'.repeat(parts.length - 1)}`;
    values[key] = Object.create(null);
    for (const { place, name, value } of customProperties(text)) {
      keys.set(place, key);
      values[key][name] = JSON.stringify(value);
    }
  }
  return { keys, values };
}

/**
 * Reads the custom properties a theme cares about from a whole stylesheet: every
 * one it owns, wherever declared, and every one in its blocks or in a rule nested there.
 * `order` lists for each property the places that declare it, first to last.
 */
export function readCss(text, file, expected) {
  const owned = new Set(Object.values(expected).flatMap((block) => Object.keys(block)));
  const wanted = parseExpected(expected);
  const isInside = (place) => [...wanted.keys.keys()].some((key) => place.startsWith(key));
  const blocks = Object.create(null);
  const order = Object.create(null);
  const found = customProperties(text).filter(({ name, place }) => owned.has(name) || isInside(place));
  for (const { name, place, line, column, important, value } of found) {
    const key = wanted.keys.get(place) ?? `rule in line ${line}, column ${column}`;
    const where = `line ${line}: "${name}" in "${key}"`;
    if (important) throw new Error(`${where} is !important`);
    blocks[key] ??= Object.create(null);
    if (Object.hasOwn(blocks[key], name)) throw new Error(`${where} is declared twice`);
    // An equal value gets the spelling of the package: `.5rem` is `0.5rem`.
    const equal = wanted.values[key]?.[name] === JSON.stringify(value);
    blocks[key][name] = equal ? expected[key][name] : printValue(value);
    order[name] ??= [];
    order[name].push(key);
  }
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
    throw new Error(`${file}: ${error.loc ? `line ${error.loc.line}: ` : ''}${error.message}`);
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
