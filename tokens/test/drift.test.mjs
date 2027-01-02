// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { COPIES, checkCopies, fetchSource, run as runCheck } from '../drift/check.mjs';
import { customProperties } from '../drift/read.mjs';
import { TEST_DIR, TOKENS_ROOT } from './lib/paths.mjs';

const { themes } = JSON.parse(fs.readFileSync(path.join(TEST_DIR, 'expected.json'), 'utf8'));
const CHECK = path.join(TOKENS_ROOT, 'drift/check.mjs');

const camel = (property) => property.replace('--color-', '').replace(/-([a-z])/g, (_, c) => c.toUpperCase());
const colorLines = (block, indent) =>
  Object.entries(block).map(([property, value]) => `${indent}${camel(property)}: '${value}',`);

const KNOWN_DIR = path.join(TOKENS_ROOT, 'drift/known');

/** Fills the known text of a TypeScript file: each `@@ name @@` line becomes the lines `objects[name]`. */
function fillKnown(theme, objects) {
  const known = fs.readFileSync(path.join(KNOWN_DIR, `${theme}.txt`), 'utf8');
  const filled = known.replace(/^@@ (\w+) @@$/gm, (_, name) => objects[name].join('\n'));
  assert.equal(known.match(/^@@ /gm).length, Object.keys(objects).length);
  return filled;
}

/** The neutral theme as in tokens/index.ts. */
const neutralTs = () =>
  fillKnown('neutral', {
    lightTokens: colorLines(themes.neutral.blocks[':root'], '\t'),
    darkTokens: colorLines(themes.neutral.blocks['.dark'], '\t'),
  });

/** The violet-amber theme as in presets/palette.ts. */
function paletteTs() {
  const mode = (name, selector) => [
    `\t${name}: {`,
    ...colorLines(themes['violet-amber'].blocks[selector], '\t\t'),
    '\t},',
  ];
  return fillKnown('violet-amber', {
    presetSnatchArr: ["\tname: 'snatcharr', // the product", ...mode('light', ':root'), ...mode('dark', '.dark')],
  });
}

/** The interface theme as in presets/index.ts. */
function interfaceTs() {
  const lines = (name) => {
    const block = themes.interface.blocks[`[data-interface="${name}"]`];
    return [
      `\tname: '${name}',`,
      `\tminTargetSize: '${block['--ui-min-target-size']}',`,
      `\tcontrolHeight: '${block['--ui-control-height']}',`,
      `\tbaseFontSize: '${block['--ui-font-size-base']}',`,
      `\tspacingScale: ${block['--ui-spacing-scale']},`,
      `\tradius: '${block['--ui-radius']}',`,
      `\temphasizeFocus: ${block['--ui-focus-emphasis'] === '1'},`,
    ];
  };
  return fillKnown('interface', {
    presetDesktop: lines('desktop'),
    preset10Foot: lines('10foot'),
    presetHandheld: lines('handheld'),
    presetDashboard: lines('dashboard'),
  });
}

/** A CSS theme: its blocks, then ordinary rules that use them. */
function themeCss(name) {
  const rules = Object.entries(themes[name].blocks).map(([key, block]) => {
    const [selector, media] = key.split(' > ').reverse();
    const rule = `${selector} {\n${Object.entries(block)
      .map(([property, value]) => `  ${property}: ${value};`)
      .join('\n')}\n}`;
    return media === undefined ? rule : `${media} {\n${rule}\n}`;
  });
  const [property] = Object.keys(Object.values(themes[name].blocks)[0]);
  const ordinary = `body { color-scheme: light; color: var(${property}); }\n.card { --local-gap: 2px; }\n`;
  return `/* tokens */\n${rules.join('\n')}\n${ordinary}`;
}

const FIXTURES = {
  neutral: neutralTs,
  'violet-amber': paletteTs,
  interface: interfaceTs,
  concordia: () => themeCss('concordia'),
  editorial: () => themeCss('editorial'),
};

const repository = (name) => new URL(themes[name].source.repository).pathname.slice(1);
const relative = (name) => path.join(...repository(name).split('/'), themes[name].source.path);

/**
 * Writes the five copies, applies `edits` (theme -> text change, or null to leave
 * the file out), lets `prepare` change the folder and runs the check on them,
 * with `nodeArgs` for Node.js itself.
 */
function check(t, edits = {}, prepare = () => {}, nodeArgs = []) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'drift-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  for (const name of COPIES) {
    if (edits[name] === null) continue;
    const clean = FIXTURES[name]();
    const text = edits[name] ? edits[name](clean) : clean;
    if (edits[name]) assert.notEqual(text, clean, `the edit of ${name} changed nothing`);
    fs.mkdirSync(path.dirname(path.join(dir, relative(name))), { recursive: true });
    fs.writeFileSync(path.join(dir, relative(name)), text);
  }
  prepare(dir);
  const options = { encoding: 'utf8', timeout: 30000, maxBuffer: 64 * 1024 * 1024 };
  const run = spawnSync(process.execPath, [...nodeArgs, CHECK, '--from', dir], options);
  return { code: run.status, out: run.stdout + run.stderr };
}

const swap = (from, to) => (text) => text.replace(from, to);

/** Asserts the exit code and that the output holds every given part. */
function expectRun(result, code, ...parts) {
  assert.equal(result.code, code, result.out);
  for (const part of parts) {
    assert.ok(result.out.includes(part), `missing ${JSON.stringify(part)} in:\n${result.out}`);
  }
}

test('clean copies: exit 0, every theme named, five known corrections listed', (t) => {
  const result = check(t);
  expectRun(result, 0, 'themes: 5, not checked: 0, drift: 0, known corrections: 5, taken over: 0');
  assert.equal(result.out.match(/^ {2}known correction: /gm).length, 5, result.out);
  for (const name of COPIES) {
    assert.ok(result.out.includes(`${name}: ${repository(name)} ${themes[name].source.path}`), result.out);
  }
});

const DIFFERENCES = [
  [
    'neutral',
    "card: 'oklch(1 0 0)'",
    "card: 'oklch(0.5 0 0)'",
    ':root --color-card: package "oklch(1 0 0)", project "oklch(0.5 0 0)"',
  ],
  [
    'violet-amber',
    "brand: 'oklch(0.38 0.22 285)'",
    "brand: 'oklch(0.4 0.22 285)'",
    ':root --color-brand: package "oklch(0.38 0.22 285)", project "oklch(0.4 0.22 285)"',
  ],
  [
    'interface',
    "radius: '0.75rem'",
    "radius: '1rem'",
    '[data-interface="10foot"] --ui-radius: package "0.75rem", project "1rem"',
  ],
  [
    'concordia',
    '--concordia-motion-duration: 0ms',
    '--concordia-motion-duration: 5ms',
    '@media (prefers-reduced-motion: reduce) > :root --concordia-motion-duration: package "0ms", project "5ms"',
  ],
  ['editorial', '--ink: #17231b', '--ink: #17231c', ':root --ink: package "#17231b", project "#17231c"'],
];

for (const [name, from, to, line] of DIFFERENCES) {
  test(`a different value in ${name} is drift`, (t) => {
    expectRun(check(t, { [name]: swap(from, to) }), 1, `drift, different: ${line}`, 'drift: 1,');
  });
}

test('equal values in another spelling are not drift', (t) => {
  expectRun(check(t, { editorial: swap('#17231b', '#17231B') }), 0);
  const edit = (text) => text.replaceAll('0.5rem', '.5rem').replace('#ffffff', '#FFF');
  expectRun(check(t, { concordia: edit }), 0);
});

test('a corrected property with a third value is drift, not known', (t) => {
  const result = check(t, {
    neutral: swap("mutedForeground: 'oklch(0.556 0 0)'", "mutedForeground: 'oklch(0.6 0 0)'"),
  });
  expectRun(
    result,
    1,
    'drift, different: :root --color-muted-foreground: package "oklch(0.546 0 0)", project "oklch(0.6 0 0)"',
    'known corrections: 4',
  );
});

test('a corrected value taken over is listed and is not drift', (t) => {
  const result = check(t, {
    neutral: swap("mutedForeground: 'oklch(0.556 0 0)'", "mutedForeground: 'oklch(0.546 0 0)'"),
  });
  expectRun(result, 0, 'correction taken over: :root --color-muted-foreground', 'known corrections: 4, taken over: 1');
});

test('a missing property is drift', (t) => {
  expectRun(
    check(t, { editorial: swap('  --ink: #17231b;\n', '') }),
    1,
    'drift, missing: :root --ink: package "#17231b", project none',
  );
});

test('an extra property is drift, in CSS and in TypeScript', (t) => {
  expectRun(
    check(t, { editorial: swap(':root {\n', ':root {\n  --new: 1px;\n') }),
    1,
    'drift, extra: :root --new: package none, project "1px"',
  );
  expectRun(
    check(t, { neutral: swap('= {\n', "= {\n\tsidebar: 'oklch(1 0 0)',\n") }),
    1,
    'drift, extra: :root --color-sidebar',
  );
});

test('an owned property under another selector or media query is drift', (t) => {
  const edit = (text) =>
    `${text}.hero { --ink: #ffffff; }\n@media (max-width: 760px) { :root { --paper: #000000; } }\n`;
  expectRun(
    check(t, { editorial: edit }),
    1,
    'drift, extra: rule in line 25, column 1 --ink',
    'drift, extra: rule in line 26, column 29 --paper',
  );
});

test('two rules in one line are both named', (t) => {
  const edit = (text) => `${text}.a { --ink: red; } .b { --ink: blue; }\n`;
  expectRun(check(t, { editorial: edit }), 1, 'line 25, column 1 --ink', 'line 25, column 20 --ink', 'drift: 2,');
});

test('a value the reader refuses is drift that shows it', (t) => {
  for (const value of ['var(--paper)', 'var(--paper, 1px)', '{ a: b }', '"a b;"', 'env(a)', 'calc(1px + 2.5%)', 'url("a")']) {
    const result = check(t, { editorial: swap('--ink: #17231b', `--ink: ${value}`) });
    expectRun(result, 1, `drift, different: :root --ink: package "#17231b", project ${JSON.stringify(value)}\n`, 'drift: 1,');
  }
  for (const edit of [swap('style: solid;', 'style: solid\u00a0;'), swap('style: solid;', 'style: \u00a0solid;')]) {
    expectRun(check(t, { concordia: edit }), 1, 'drift, different: :root --concordia-stroke-style: package "solid"', 'drift: 1,');
  }
});

test('a new block is drift for every selector function the parser knows', (t) => {
  const selectors = [
    'a:is(.a)',
    'a:not(.a)',
    'a:has(.a)',
    'a:where(.a)',
    'a:-webkit-any(.a)',
    'a:-moz-any(.a)',
    'a:nth-child(2n + 1 of .a)',
    'a:nth-last-child(2n)',
    'a:nth-of-type(2n)',
    'a:nth-last-of-type(odd)',
    'a:nth-col(2n)',
    'a:nth-last-col(2n)',
    ':lang(en)',
    ':dir(rtl)',
    ':host(.a)',
    'a:state(a)',
    ':active-view-transition-type(a)',
    '::slotted(.a)',
    '::part(a)',
    '::highlight(a)',
    '::cue(.a)',
    '::cue-region(.a)',
    '::picker(select)',
    '::view-transition-group(a)',
    '::view-transition-image-pair(a)',
    '::view-transition-old(a)',
    '::view-transition-new(*)',
  ];
  const blocks = selectors.map((selector) => `${selector} { --ink: #000; }\n`);
  const result = check(t, { editorial: (text) => text + blocks.join('') });
  const line = /^ +drift, extra: rule in line (\d+), column 1 --ink: package none, project "#000"$/gm;
  const found = [...result.out.matchAll(line)].map((match) => Number(match[1]));
  assert.deepEqual(found, selectors.map((_, k) => found[0] + k), result.out);
  expectRun(result, 1, `drift: ${selectors.length},`);
});

test('the known texts keep their line endings on every platform', () => {
  const files = fs.readdirSync(KNOWN_DIR).filter((name) => name.endsWith('.txt'));
  assert.equal(files.length, 3);
  // Without the variables that git sets for a hook, which would name another folder.
  const options = { cwd: KNOWN_DIR, encoding: 'utf8', timeout: 30000, env: { PATH: process.env.PATH } };
  const git = spawnSync('git', ['check-attr', 'eol', '--', ...files], options);
  assert.equal(git.stdout, files.map((name) => `${name}: eol: lf\n`).join(''));
});

test('hidden function names must leave every property as it is', () => {
  const css = ':root { --a: red; --b: f(1px); }';
  assert.equal(customProperties(css).length, 2);
  const faults = {
    a: [['--a: red;', ''], ['--a: red', '--c: red'], ['red', 'blue'], [':root', '\n:root'], [':root', ' :root'], [':root', '.dark']],
    b: [[' --b: f(1px);', ''], ['f(1px)', 'f(1px) !important']],
    d: [['}', '--d: 1; }']],
  };
  for (const [name, edits] of Object.entries(faults)) {
    for (const [from, to] of edits) {
      const hide = (text) => text.replace(from, to);
      assert.notEqual(hide(css), css);
      assert.throws(() => customProperties(css, hide), { message: new RegExp(`^line 1, column 1: --${name} is lost, added or changed`) });
    }
  }
});

test('a media block moved above the block it overrides is drift', (t) => {
  const edit = (text) => {
    const [block] = text.match(/@media \(prefers-reduced-motion: reduce\) \{[\s\S]*?\n\}\n\}\n/);
    return block + text.replace(block, '');
  };
  expectRun(check(t, { concordia: edit }), 1, 'drift, order: all places of --concordia-motion-duration: package ":root, @media');
});

test('a value declared again after its media block is drift, wherever the block started', (t) => {
  const line = /  --concordia-motion-duration: (?!0ms)[^;]+;\n/;
  const edit = (text) => `${text.replace(line, '')}:root {\n${text.match(line)[0]}}\n`;
  expectRun(check(t, { concordia: edit }), 1, 'drift, order: all places of --concordia-motion-duration', 'drift: 1,');
});

test('selectors named like object members are read', (t) => {
  for (const selector of ['__proto__', 'constructor']) {
    const result = check(t, { editorial: (text) => `${text}${selector} { --ink: #000000; }\n` });
    expectRun(result, 1, 'drift, extra: rule in line 25, column 1 --ink');
  }
});

const append = (line) => (text) => `${text}${line}\n`;
const exchange = (a, b) => (text) => text.replaceAll(new RegExp(`\\b(?:${a}|${b})\\b`, 'g'), (m) => (m === a ? b : a));
const other = (theme) => `differs from drift/known/${theme}.txt`;
const REFUSED = [
  // Any text outside the token objects that is not the known text.
  ['neutral', append("lightTokens.card = 'x';"), `${other('neutral')}: "lightTokens.card`],
  ['neutral', append("light\\u0054okens.card = 'x';"), other('neutral')],
  ['neutral', append("Object.assign(darkTokens, { card: 'x' });"), other('neutral')],
  ['neutral', append('export const dimTokens: SemanticTokens = {\n};'), other('neutral')],
  ['neutral', append('// a comment'), other('neutral')],
  ['neutral', swap(/\n$/, ''), `${other('neutral')}: the end of the file`],
  ['neutral', (text) => text.replaceAll('\n', '\r\n'), other('neutral')],
  ['neutral', swap('= {\n\tbackground', '= make({\n\tbackground'), other('neutral')],
  ['neutral', swap('options.light ?? lightTokens', 'options.light ?? darkTokens'), other('neutral')],
  ['neutral', swap('`--color-$', '`--colour-$'), other('neutral')],
  ['neutral', exchange('lightTokens', 'darkTokens'), other('neutral')],
  ['violet-amber', append('export const presetTeal: PalettePreset = {\n};'), other('violet-amber')],
  ['violet-amber', swap('ring: tokens.ring', 'ring: tokens.input'), other('violet-amber')],
  ['interface', append('export const presetTv = {\n};'), other('interface')],
  ['interface', append('export const version = 1, tv /* , */ : InterfacePreset /* , */ = {\n};'), other('interface')],
  ['interface', append("presets.desktop.radius = '2rem';"), other('interface')],
  ['interface', swap('handheld: presetHandheld,', 'handheld: presetDesktop,'), other('interface')],
  ['interface', swap('desktop: presetDesktop,', "desktop: { ...presetDesktop, radius: '2rem' },"), other('interface')],
  ['interface', swap(/export const presets: [\s\S]*?\n\};\n/, ''), other('interface')],
  // Entries of a token object.
  ['neutral', swap("card: 'oklch(1 0 0)',", 'card: 1,'), '"card" is not a string'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)', // x\r\tcard: 'y',"), 'unreadable form'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)', // x\u2028\tcard: 'y',"), 'unreadable form'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)\r',"), 'unreadable form'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)'"), 'the entry before has no comma'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "c\\u0061rd: 'oklch(1 0 0)',"), 'unreadable form'],
  ['neutral', swap("card: 'oklch(1 0 0)',", `card:${' '.repeat(400)}'oklch(1 0 0)',`), 'is longer than 400 characters'],
  ['violet-amber', swap('\tlight: {', "\thue: '1',\n\tlight: {"), 'unknown field "hue"'],
  ['violet-amber', swap('\tlight: {', '\tlight: {\n\t\tdeep: {'), 'unreadable nested object'],
  ['violet-amber', swap('\t},\n\tdark', '\t}\n\tdark'), 'the entry before has no comma'],
  ['violet-amber', (text) => text.slice(0, text.indexOf('\n};\n')), 'the object is not closed'],
  ['interface', swap("radius: '0.5rem',", "radius: '0.5rem',\n\tshadow: '1px',"), 'unknown field "shadow"'],
  ['interface', swap("radius: '0.5rem',", 'radius: 2,'), '"radius" is not a string'],
  ['interface', swap("name: 'desktop'", "name: 'handheld'"), 'const presetDesktop: "name" is not "desktop"'],
  ['interface', swap("\tname: '10foot',\n", ''), 'const preset10Foot: "name" is not "10foot"'],
  // CSS.
  ['editorial', swap('--ink:', '*--ink:'), 'line 3: Unexpected token'],
  ['editorial', swap('--ink:', '--ink *:'), 'line 3: Unexpected token'],
  ['editorial', append(':root { --\\69 nk: #000000; }'), 'line 25: unsupported escape'],
  ['editorial', append(':r\\6fot { --ink: #000000; }'), 'line 25: unsupported escape'],
  ['editorial', append('.a { src: url(/*); } :root { --ink: #000000; } /**/'), '"--ink" in ":root" is declared twice'],
  ['editorial', append('.a { --x: f(<!--url(/*)); }\n:root { --ink: #000000; }\n.b { --x: f(g(/**/)); }'), 'line 25: unsupported name that ends in "url("'],
  ['editorial', swap('--ink: #17231b;', 'src: f(<!--url(/*)); --ink: #000000; content: "*/)); --ink: #17231b; color: red /*"; /**/'), 'line 3: unsupported name'],
  ['editorial', append('<!-- :root { --ink: #000000; } -->'), '"--ink" in ":root" is declared twice'],
  ['editorial', append('.a { content: "\n:root { --ink: #000000; }\n"; }'), 'line 25: Unexpected token BadString'],
  ['editorial', append('.a { src: URL( a"b ); }'), 'line 25: Unexpected token BadUrl'],
  ['editorial', append(':root\u00a0{ --ink: #000000; }'), 'is not recognized as a valid pseudo-class'],
  ['editorial', append(':unknown, :root { --ink: #000000; }'), 'is not recognized as a valid pseudo-class'],
  ['concordia', swap('reduce) {', 'reduce)\u00a0{'), 'Unexpected token'],
  ['concordia', swap('@media (prefers', ';@media (prefers'), 'Invalid empty selector'],
  ['editorial', append('@property --ink { syntax: "*"; inherits: false; }'), 'line 25: unsupported rule of type "property"'],
  ['editorial', append('@propert\\y --ink { syntax: "*"; inherits: false; }'), 'line 25: unsupported escape'],
  ['editorial', append('<!-- @property --ink { syntax: "*"; inherits: false; }'), 'unsupported rule of type "property"'],
  ['editorial', append('--widget:hover, :root { --ink: #000000; }'), 'Invalid qualified rule'],
  ...['.a {', '.a { /* } */', '.a { b: "}"; ', '.a { b: u\\72l(}); ', ':is(', '@media ('].map((text) => [
    'editorial',
    append(text.repeat(1001) + '}'.repeat(1001)),
    'more than 1000 opening brackets',
  ]),
  ['editorial', swap('--ink: #17231b', '--ink: r\\67 b(23.1 35 27)'), 'line 3: unsupported escape'],
  ['editorial', append(':root { --release\\2d 20270101: 1px; }'), 'line 25: unsupported escape'],
  ['editorial', swap('--ink: #17231b', '--ink: \ue072gb(23 35 27)'), 'line 3: unsupported character'],
  ['editorial', append(':unknown(a), :root { --ink: #000000; }'), 'is not recognized as a valid pseudo-class'],
  ['concordia', append('.a { width: 1.0000001px; }'), 'the number 1.0000001 is too exact'],
  ['concordia', append('.a { width: 1e-9px; }'), 'the number 1e-9 is too exact'],
  ['interface', swap('spacingScale: 1,', 'spacingScale: 01,'), 'unreadable form'],
  ['interface', swap('spacingScale: 1,', 'spacingScale: 1.00000000000000001,'), 'unreadable form'],
  ['editorial', append(':root { .a { color: red; } --ink: #000000; }'), '"--ink" in ":root" is declared twice'],
  ['editorial', append('@layer a { :root { --ink: #000000; } }'), 'unsupported rule of type "layer-block"'],
  ['editorial', append('@keyframes a { to { --ink: #000000; } }'), 'unsupported rule of type "keyframes"'],
  ['editorial', append('@theme { --ink: #000000; }'), 'Unknown at rule: @theme'],
  ['editorial', (text) => `@import "./more.css";\n${text}`, 'line 1: unsupported import "./more.css"'],
  ['editorial', (text) => Buffer.from(`${text}/* \xff */`, 'latin1'), 'is not valid UTF-8'],
  ['neutral', (text) => Buffer.concat([Buffer.from(text), Buffer.from([0xff])]), 'is not valid UTF-8'],
  ['editorial', append(`/*${'x'.repeat(1024 * 1024)}*/`), 'is larger than 1048576 bytes'],
];

for (const [i, [name, edit, message]] of REFUSED.entries()) {
  test(`refused form ${i + 1}, ${name}: ${message}`, (t) => {
    expectRun(check(t, { [name]: edit }), 2, message, 'not checked: 1, drift: 0');
  });
}

test('two interface constants with exchanged contents are refused', (t) => {
  const edit = (text) => {
    const entries = (name) => text.match(new RegExp(`const ${name}: InterfacePreset = \\{\\n([\\s\\S]*?)\\};`))[1];
    const [desktop, handheld] = [entries('presetDesktop'), entries('presetHandheld')];
    return text.replace(desktop, '@').replace(handheld, desktop).replace('@', handheld);
  };
  expectRun(check(t, { interface: edit }), 2, 'const presetDesktop: "name" is not "desktop"');
});

test('line breaks and comments in a media query change nothing', (t) => {
  for (const space of ['\n\t', '\r\n', '/* x */']) {
    expectRun(check(t, { concordia: swap('motion: reduce', `motion:${space}reduce`) }), 0);
  }
});

test('a media query right after its keyword is read', (t) => {
  const edit = swap('@media (prefers-reduced-motion', '@media(prefers-reduced-motion');
  expectRun(check(t, { concordia: edit }), 0);
});

test('quotes are no drift around a font name, but they are around a generic one', (t) => {
  expectRun(check(t, { editorial: swap('Consolas', '"Consolas"') }), 0);
  expectRun(check(t, { editorial: swap('monospace', '"monospace"') }), 1, 'drift: 1,');
});

test('a selector written into the media query is refused', (t) => {
  const edit = swap(/\(prefers-reduced-motion: reduce\) \{\n:root \{([^}]*)\}\n\}/, '(prefers-reduced-motion: reduce) > :root {$1}');
  expectRun(check(t, { concordia: edit }), 2, "Unexpected token Delim('>')");
});

test('a token on any other rule is drift', (t) => {
  const rules = ['--widget, :root { @ }', '.a/**/.b { @ }', '.a { &:hover { @ } }'];
  for (const rule of [...rules, '.a { @media print { @ } }', '@page { @ }', '@page { @bottom-center { @ } }']) {
    const css = rule.replace(/@(?= \})/, '--ink: #000000;');
    expectRun(check(t, { editorial: (text) => `${text}${css}\n` }), 1, 'drift, extra: rule in line 25, column ');
  }
});

test('a new token on the same selector is found, however the selector is written', (t) => {
  for (const selector of [':/**/root', ':ROOT', '/* a */ :root\f']) {
    expectRun(check(t, { editorial: (text) => `${text}${selector} { --new: 1px; }\n` }), 1, 'drift, extra: :root --new');
  }
});

test('a new token beside or inside a nested rule of a block is found', (t) => {
  const places = [
    [':root { & .a { color: red; } --new: 1px; }', ':root --new'],
    [':root { @media print { --new: 1px; } }', 'rule in line 25, column '],
    [':root { & { --new: 1px; } }', 'rule in line 25, column '],
  ];
  for (const [css, place] of places) {
    expectRun(check(t, { editorial: (text) => `${text}${css}\n` }), 1, `drift, extra: ${place}`, 'drift: 1,');
  }
});

test('a change behind many digits is drift in every file', (t) => {
  const zeros = '0'.repeat(16);
  const radius = swap("radius: '0.5rem'", `radius: '0.5${zeros}1rem'`);
  expectRun(check(t, { interface: radius }), 1, `--ui-radius: package "0.5rem", project "0.5${zeros}1rem"`, 'drift: 1,');
  const card = swap("card: 'oklch(1 0 0)'", `card: 'oklch(1.${zeros}1 0 0)'`);
  expectRun(check(t, { neutral: card }), 1, `package "oklch(1 0 0)", project "oklch(1.${zeros}1 0 0)"`, 'drift: 1,');
});

test('digits in the name of a new token are no number', (t) => {
  for (const name of ['--release-20270101', '--20270101', '--caf\u00e9-1e9']) {
    const edit = append(`:root { ${name}: 1px; }`);
    expectRun(check(t, { editorial: edit }), 1, `drift, extra: :root ${name}: package none, project "1px"`, 'drift: 1,');
  }
});

test('a number that is too exact is found beside any other text', (t) => {
  expectRun(check(t, { editorial: append(':root { --new: -.12345678px; }') }), 2, 'the number .12345678 is too exact');
  const places = ['#', '0-#', '0+#', '0.5-#', '0px -#', '1a/**/#', '#17231b/**/-#', '<!--#', '<!---#', '--a>#', '"a"#', 'f(#)'];
  for (const place of places) {
    for (const number of ['1e2', '1E-2', '.1e+2', '12345678', '1.2345678', '.12345678']) {
      const css = `:root { --a: ${place.replace(/#(?!1)/, number)}px; }`;
      assert.throws(() => customProperties(css), { message: `the number ${number} is too exact to compare` }, css);
    }
  }
});

test('a colour function is compared as it is written', (t) => {
  const colors = [
    'rgb(23.1 35 27)',
    'RGBA(23, 35, 27, .999)',
    'color-mix(in srgb, #17231b 99.9%, #17231b)',
    'alpha(from #17231b / .999)',
    'unknown(rgb(23.1 35 27))',
    '-x-new(rgb(23.1 35 27))',
  ];
  for (const color of colors) {
    const result = check(t, { editorial: swap('--ink: #17231b', `--ink:${color}`) });
    expectRun(result, 1, `drift, different: :root --ink: package "#17231b", project "${color}"`, 'drift: 1,');
  }
});

test('CSS that declares no token changes nothing', (t) => {
  const quoted = '.a { content: "; } :root { --ink: #000000; } .b { content: "; }';
  const other = '/* ........ \u2014 " */ .caf\u00e9::after { content: "\u2192 /* { "; } .b { src: url( "a\u00e9" ); }';
  const edit = (text) => `@import "tailwindcss";\n${text}${quoted}\n${other}\n/* not closed`;
  expectRun(check(t, { editorial: edit }), 0);
});

test('the order of different tokens in one block is no drift', (t) => {
  const edit = (text) => text.replace(/(  --ink:.*\n)([\s\S]*?)(  --muted:.*\n)/, '$3$2$1');
  expectRun(check(t, { editorial: edit }), 0);
});

test('the last entry of an object needs no comma', (t) => {
  const edit = (text) => text.replaceAll(/('oklch[^\n]*),(\n\t*\})/g, '$1$2');
  expectRun(check(t, { neutral: edit, 'violet-amber': edit }), 0);
});

test('a value that Lightning CSS cannot write or rounds is drift', (t) => {
  const values = { '100000px': 100000, '2126504': 2126504, '83.5rad': 83.5, '1259.1s': 1259100 };
  for (const [value, shown] of Object.entries(values)) {
    const result = check(t, { editorial: swap('--ink: #17231b', `--ink: ${value}`) });
    expectRun(result, 1, '--ink: package "#17231b", project "parsed as [', `value\\":${shown}`, 'drift: 1,');
  }
});

test('a time in another unit is no drift', (t) => {
  const edit = (text) => text.replace('150ms', '.15s');
  expectRun(check(t, { concordia: edit }), 0);
});

test('a comment that splits a word is drift', (t) => {
  for (const value of ['sol/**/id', 'sol/* a *//* b */id']) {
    const result = check(t, { concordia: swap('style: solid;', `style: ${value};`) });
    expectRun(result, 1, '--concordia-stroke-style: package "solid", project "sol/**/id"', 'drift: 1,');
  }
});

test('other spaces and comments in a list or a function are no drift', (t) => {
  const edits = [
    (text) => text.replaceAll(/, (?=[a-z"])/g, ','),
    (text) => text.replaceAll(/, (?=[a-z"])/g, ' /* a */ ,\n/* b *//* c */ '),
    (text) => text.replaceAll(/cubic-bezier\(([^)]*)\)/g, (_, list) => `cubic-bezier( ${list.replaceAll(', ', ' ,')}/**/ )`),
  ];
  for (const edit of edits) {
    const changed = ['concordia', 'editorial'].filter((name) => edit(FIXTURES[name]()) !== FIXTURES[name]());
    assert.ok(changed.length > 0);
    expectRun(check(t, Object.fromEntries(changed.map((name) => [name, edit]))), 0);
  }
});

test('spaces, comments and semicolons around a CSS name are read', (t) => {
  expectRun(check(t, { editorial: swap('--ink: #17231b', ';/* a */ --ink /* b */ : /* c */ #17231b /* d */') }), 0);
});

const UNREADABLE = [
  ['template string', swap("card: 'oklch(1 0 0)'", 'card: `oklch(1 0 0)`'), 'unreadable form'],
  ['spread', swap('= {\n', '= {\n\t...base,\n'), 'unreadable form'],
  [
    'doubled key',
    swap("\tcard: 'oklch(1 0 0)',\n", "\tcard: 'oklch(1 0 0)',\n\tcard: 'oklch(1 0 0)',\n"),
    'key "card" is doubled',
  ],
  ['string concatenation', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)' + '',"), 'unreadable form'],
];

for (const [form, edit, message] of UNREADABLE) {
  test(`TypeScript with a ${form} is not checked, the others are`, (t) => {
    const result = check(t, { neutral: edit });
    expectRun(
      result,
      2,
      'not checked: packages/ui/src/tokens/index.ts: const lightTokens',
      message,
      'themes: 5, not checked: 1, drift: 0',
    );
  });
}

test('an unreadable form is named with its line', (t) => {
  const source = neutralTs().split('\n');
  const line = source.indexOf('export const lightTokens: SemanticTokens = {') + 2;
  expectRun(check(t, { neutral: swap('= {\n', '= {\n\t...base,\n') }), 2, `const lightTokens, line ${line}:`);
});

test('CSS with !important, a doubled property or broken syntax is not checked', (t) => {
  expectRun(check(t, { editorial: swap('#17231b;', '#17231b !important;') }), 2, 'is !important');
  expectRun(check(t, { editorial: (text) => `${text}:root { --ink: #17231b; }\n` }), 2, 'is declared twice');
  const file = 'ui/concordia-tokens/concordia-tokens.css';
  expectRun(check(t, { concordia: (text) => `}\n${text}` }), 2, `not checked: ${file}: line 1: Invalid empty selector`);
});

test('a missing file is not checked and gets the advice', (t) => {
  const result = check(t, { concordia: null });
  expectRun(result, 2, 'the file is gone', 'take "concordia" off the list COPIES in drift/check.mjs', 'not checked: 1');
});

test('drift and a missing file: exit 2, and the drift is still printed', (t) => {
  const result = check(t, { concordia: null, editorial: swap('--ink: #17231b', '--ink: #000000') });
  expectRun(result, 2, 'the file is gone', 'drift, different: :root --ink', 'drift: 1,');
});

test('any other argument is refused', () => {
  for (const args of [['--help'], ['--from'], ['--from', 'a', 'b']]) {
    const run = spawnSync(process.execPath, [CHECK, ...args], { encoding: 'utf8', timeout: 30000 });
    assert.equal(run.status, 2, run.stderr);
    assert.match(run.stderr, /^usage: /);
  }
});

test('the list of copies names themes of expected.json and is not empty', () => {
  checkCopies(COPIES, themes);
  assert.throws(() => checkCopies([], themes), /is empty/);
  assert.throws(() => checkCopies(['neutral', 'gone'], themes), /no theme "gone"/);
});

test('a check that cannot start exits 2, not 1', async (t) => {
  const start = (file, ...args) => {
    const run = spawnSync(process.execPath, [file, ...args], { encoding: 'utf8', timeout: 30000 });
    return { code: run.status, out: run.stdout + run.stderr };
  };
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'drift-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  expectRun(start(CHECK, '--from', path.join(dir, 'none')), 2, 'drift check failed: no folder');
  await assert.rejects(runCheck(['--from', dir], []), /is empty/);
  // A copy outside this folder does not find the installed packages.
  fs.cpSync(path.dirname(CHECK), path.join(dir, 'drift'), { recursive: true });
  fs.cpSync(path.join(TEST_DIR, 'lib'), path.join(dir, 'test/lib'), { recursive: true });
  fs.copyFileSync(path.join(TEST_DIR, 'expected.json'), path.join(dir, 'test/expected.json'));
  expectRun(start(path.join(dir, 'drift/check.mjs'), '--from', dir), 2, "Cannot find package 'lightningcss'");
});

/** Starts a local server that answers request number n with `answers[n]`. */
async function serve(t, ...answers) {
  const seen = [];
  const times = [];
  const waits = [];
  // Takes a moment, so a request sent before the end of the wait is noticed.
  const pause = async (ms) => {
    const before = seen.length;
    await sleep(100);
    // One failed request stands before each wait and the next one comes after it.
    waits.push(before === waits.length + 1 && seen.length === before ? ms : 'not waited for');
  };
  const server = http.createServer((request, response) => {
    const [status, body, headers = {}] = answers[Math.min(seen.length, answers.length - 1)];
    seen.push(request.url);
    times.push(performance.now());
    if (status === 0) {
      request.socket.destroy();
      return;
    }
    response.writeHead(status, headers).end(body);
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  t.after(() => server.close());
  const source = { owner: 'o', repo: 'r', path: 'a/b.css' };
  const base = `http://127.0.0.1:${server.address().port}`;
  return { seen, times, waits, source, base, fetch: () => fetchSource(source, base, 20000, pause) };
}

test('fetch: 200 returns the text of the newest commit', async (t) => {
  const server = await serve(t, [200, 'text']);
  assert.equal(await server.fetch(), 'text');
  assert.deepEqual(server.seen, ['/o/r/HEAD/a/b.css']);
});

test('fetch: 404 says the file is gone and is not retried', async (t) => {
  const server = await serve(t, [404, 'no']);
  await assert.rejects(server.fetch(), /the file is gone: HTTP 404/);
  assert.equal(server.seen.length, 1);
});

test('fetch: 403 is not retried', async (t) => {
  const server = await serve(t, [403, 'no']);
  await assert.rejects(server.fetch(), /HTTP 403/);
  assert.equal(server.seen.length, 1);
});

test('fetch: a server that does not answer is given up', { timeout: 10000 }, async (t) => {
  const server = http.createServer(() => {});
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  t.after(() => {
    server.closeAllConnections();
    server.close();
  });
  const source = { owner: 'o', repo: 'r', path: 'a' };
  await assert.rejects(fetchSource(source, `http://127.0.0.1:${server.address().port}`, 50), /cannot fetch .*timeout/);
});

test('a file in place of a folder on the way means that the source is gone', (t) => {
  const block = (dir) => {
    const folder = path.dirname(path.join(dir, relative('concordia')));
    fs.rmSync(folder, { recursive: true });
    fs.writeFileSync(folder, '');
  };
  expectRun(check(t, {}, block), 2, 'the file is gone', 'not checked: 1, drift: 0');
});

// Windows has no such mode bits, and root may read every folder.
const modesHold = process.platform !== 'win32' && process.getuid() !== 0;

test('a file in a folder that may not be read is not reported as gone', { skip: !modesHold }, (t) => {
  let folder;
  const result = check(t, {}, (dir) => {
    folder = path.dirname(path.join(dir, relative('concordia')));
    fs.chmodSync(folder, 0o000);
  });
  // Else the folder could not be removed after the test.
  fs.chmodSync(folder, 0o700);
  expectRun(result, 2, 'EACCES', 'not checked: 1, drift: 0');
  assert.ok(!result.out.includes('the file is gone'), result.out);
});

test('a file full of new keys is drift and the report is complete', (t) => {
  const count = 130000;
  // Three base-52 letters name each key: 52 ** 3 is 140608.
  const letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const key = (i) => letters[Math.floor(i / 2704)] + letters[Math.floor(i / 52) % 52] + letters[i % 52];
  const entries = Array.from({ length: count }, (_, i) => `${key(i)}:'',\n`).join('');
  const result = check(t, { neutral: (text) => text.replace(/^.*const lightTokens.*\n/m, (line) => line + entries) });
  assert.equal(result.code, 1, result.out.slice(0, 2000));
  const rows = result.out.match(/^ +drift, extra: :root --color-\S+: package none, project ""$/gm);
  assert.equal(new Set(rows).size, count);
  assert.ok(result.out.includes(`drift: ${count},`));
});

// On Windows the file would really take up its size on the disk.
test('only the start of a huge file is read', { skip: process.platform === 'win32' }, (t) => {
  const grow = (dir) => fs.truncateSync(path.join(dir, relative('editorial')), 2 ** 40);
  expectRun(check(t, {}, grow), 2, 'is larger than 1048576 bytes', 'not checked: 1, drift: 0');
});

test('fetch: a partial answer is refused and not retried', async (t) => {
  const server = await serve(t, [206, 'part']);
  await assert.rejects(server.fetch(), /HTTP 206/);
  assert.equal(server.seen.length, 1);
});

test('a named pipe in place of a file is refused', { skip: process.platform === 'win32' }, (t) => {
  const pipe = (dir) => {
    const file = path.join(dir, relative('editorial'));
    fs.rmSync(file);
    assert.equal(spawnSync('mkfifo', [file]).status, 0);
  };
  expectRun(check(t, {}, pipe), 2, 'is not a file', 'not checked: 1, drift: 0');
});

// Another process may put a named pipe there at any time. The hook does it at the worst
// moment: after the first look at the path, or right before the file is opened.
const SWAP_FOR_PIPE = `
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
let swapped = false;
const swap = (file) => {
  if (swapped || !String(file).endsWith(process.env.DRIFT_TEST_SWAP)) return;
  swapped = true;
  fs.rmSync(file);
  if (spawnSync('mkfifo', [file]).status !== 0) throw new Error('mkfifo failed');
  console.error('swapped for a pipe');
};
const { statSync } = fs;
const { open } = fs.promises;
fs.statSync = (file, ...rest) => {
  const stat = statSync(file, ...rest);
  swap(file);
  return stat;
};
fs.promises.open = (file, ...rest) => {
  swap(file);
  return open(file, ...rest);
};
`;

test('a file swapped for a named pipe during the check is refused', { skip: process.platform === 'win32' }, (t) => {
  process.env.DRIFT_TEST_SWAP = relative('editorial');
  t.after(() => delete process.env.DRIFT_TEST_SWAP);
  const hook = `--import=data:text/javascript,${encodeURIComponent(SWAP_FOR_PIPE)}`;
  const result = check(t, {}, () => {}, [hook]);
  expectRun(result, 2, 'swapped for a pipe', 'is not a file', 'not checked: 1, drift: 0');
});

// Puts a folder in place of the source file right after the check has opened the file.
const SWAP_AFTER_OPEN = `
import fs from 'node:fs';
const { open } = fs.promises;
fs.promises.open = async (file, ...rest) => {
  const handle = await open(file, ...rest);
  if (String(file).endsWith(process.env.DRIFT_TEST_SWAP)) {
    fs.rmSync(file);
    fs.mkdirSync(file);
    console.error('swapped for a folder');
  }
  return handle;
};
`;

test('the file that was opened is checked and read, not its path', { skip: process.platform === 'win32' }, (t) => {
  process.env.DRIFT_TEST_SWAP = relative('editorial');
  t.after(() => delete process.env.DRIFT_TEST_SWAP);
  const hook = `--import=data:text/javascript,${encodeURIComponent(SWAP_AFTER_OPEN)}`;
  expectRun(check(t, {}, () => {}, [hook]), 0, 'swapped for a folder', 'not checked: 0, drift: 0');
});

test('fetch: a file that is not UTF-8 is refused and not retried', async (t) => {
  const server = await serve(t, [200, Buffer.from([0x61, 0xff])]);
  await assert.rejects(server.fetch(), /is not valid UTF-8/);
  assert.equal(server.seen.length, 1);
});

test('fetch: two 500 answers fail after one retry', async (t) => {
  const server = await serve(t, [500, 'no']);
  await assert.rejects(server.fetch(), /HTTP 500/);
  assert.equal(server.seen.length, 2);
});

test('fetch: a 500 or a dropped connection, then 200, succeeds', async (t) => {
  for (const first of [500, 0]) {
    const server = await serve(t, [first, 'no'], [200, 'text']);
    assert.equal(await server.fetch(), 'text');
    assert.equal(server.seen.length, 2);
    assert.deepEqual(server.waits, [0]);
  }
});

test('fetch: 429, then 200, waits as long as the server asks', async (t) => {
  // Without a usable header: one minute, as GitHub advises.
  const cases = [['0', 0], ['7', 7000], ['60', 60000], [undefined, 60000], ['soon', 60000]];
  // Date.parse reads each of these as a day in the past; none is a date of HTTP.
  for (const wrong of ['1.5', '-1', '+3', '2026-01-01', 'Fri, 31 Feb 2026 00:00:00 GMT', 'Sat, 01 Jan 10000 00:00:00 GMT']) cases.push([wrong, 60000]);
  for (const [asked, wait] of cases) {
    const headers = asked === undefined ? {} : { 'Retry-After': asked };
    const server = await serve(t, [429, 'no', headers], [200, 'text']);
    assert.equal(await server.fetch(), 'text');
    assert.deepEqual(server.waits, [wait], `Retry-After: ${asked}`);
    assert.equal(server.seen.length, 2);
  }
});

test('fetch: the real wait takes the time that the server asks for', async (t) => {
  const server = await serve(t, [429, 'no', { 'Retry-After': '1' }], [200, 'text']);
  assert.equal(await fetchSource(server.source, server.base), 'text');
  const passed = server.times[1] - server.times[0];
  assert.ok(passed > 900, `${passed} ms`);
});

test('fetch: Retry-After may be a date', async (t) => {
  const inSeconds = (seconds) => new Date(Date.now() + seconds * 1000).toUTCString();
  const soon = await serve(t, [429, 'no', { 'Retry-After': inSeconds(30) }], [200, 'text']);
  assert.equal(await soon.fetch(), 'text');
  assert.ok(soon.waits[0] > 20000 && soon.waits[0] <= 30000, String(soon.waits));
  const past = await serve(t, [429, 'no', { 'Retry-After': inSeconds(-30) }], [200, 'text']);
  assert.equal(await past.fetch(), 'text');
  assert.deepEqual(past.waits, [0]);
});

test('fetch: two 429 answers fail after one retry', async (t) => {
  const server = await serve(t, [429, 'no', { 'Retry-After': '1' }]);
  await assert.rejects(server.fetch(), /HTTP 429/);
  assert.equal(server.seen.length, 2);
  assert.deepEqual(server.waits, [1000]);
});

test('fetch: a wait of more than one minute is refused and not retried', async (t) => {
  for (const status of [429, 503]) {
    const server = await serve(t, [status, 'no', { 'Retry-After': '61' }]);
    await assert.rejects(server.fetch(), new RegExp(`HTTP ${status} .*asks to wait 61 s`));
    assert.equal(server.seen.length, 1);
    assert.deepEqual(server.waits, []);
  }
});

test('fetch: a 503 waits only when the server asks', async (t) => {
  const asked = await serve(t, [503, 'no', { 'Retry-After': '5' }], [200, 'text']);
  assert.equal(await asked.fetch(), 'text');
  assert.deepEqual(asked.waits, [5000]);
  const plain = await serve(t, [503, 'no'], [200, 'text']);
  assert.equal(await plain.fetch(), 'text');
  assert.deepEqual(plain.waits, [0]);
});

test('fetch: a body of the cap passes, one byte more fails and is not retried', async (t) => {
  const exact = await serve(t, [200, 'x'.repeat(1024 * 1024)]);
  assert.equal((await exact.fetch()).length, 1024 * 1024);
  const over = await serve(t, [200, 'x'.repeat(1024 * 1024 + 1)]);
  await assert.rejects(over.fetch(), /is larger than 1048576 bytes/);
  assert.equal(over.seen.length, 1);
});
