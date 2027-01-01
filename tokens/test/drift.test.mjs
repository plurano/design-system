// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { COPIES, checkCopies, fetchSource, run as runCheck } from '../drift/check.mjs';
import { TEST_DIR, TOKENS_ROOT } from './lib/paths.mjs';

const { themes } = JSON.parse(fs.readFileSync(path.join(TEST_DIR, 'expected.json'), 'utf8'));
const CHECK = path.join(TOKENS_ROOT, 'drift/check.mjs');

const camel = (property) => property.replace('--color-', '').replace(/-([a-z])/g, (_, c) => c.toUpperCase());
const colorLines = (block, indent) =>
  Object.entries(block).map(([property, value]) => `${indent}${camel(property)}: '${value}',`);

/** The neutral theme in the shape of tokens/index.ts. */
function neutralTs() {
  const object = (name, selector) =>
    [
      `/** Neutral tokens. */`,
      `export const ${name}: SemanticTokens = {`,
      ...colorLines(themes.neutral.blocks[selector], '\t'),
      '};',
    ].join('\n');
  return [
    'export interface SemanticTokens {\n\treadonly background: string;\n}',
    object('lightTokens', ':root'),
    object('darkTokens', '.dark'),
    'export const css = (k: string) => `\\t--color-${k.replace(/[A-Z]/g, (c) => `-${c}`)}: x;`;',
    '',
  ].join('\n\n');
}

/** The violet-amber theme in the shape of presets/palette.ts. */
function paletteTs() {
  const mode = (name, selector) => [
    `\t${name}: {`,
    ...colorLines(themes['violet-amber'].blocks[selector], '\t\t'),
    '\t},',
  ];
  return [
    "import { tokensToCssVars } from '../tokens/index.js';",
    'export const presetSnatchArr: PalettePreset = {',
    "\tname: 'snatcharr', // the product",
    ...mode('light', ':root'),
    ...mode('dark', '.dark'),
    '};',
    '',
  ].join('\n');
}

const PRESETS = `export const presets: Record<InterfaceType, InterfacePreset> = {
\tdesktop: presetDesktop,
\t'10foot': preset10Foot,
\thandheld: presetHandheld,
\tdashboard: presetDashboard,
};
`;

/** The interface theme in the shape of presets/index.ts. */
function interfaceTs() {
  const consts = {
    desktop: 'presetDesktop',
    '10foot': 'preset10Foot',
    handheld: 'presetHandheld',
    dashboard: 'presetDashboard',
  };
  const objects = Object.entries(consts).map(([name, constName]) => {
    const block = themes.interface.blocks[`[data-interface="${name}"]`];
    return [
      `export const ${constName}: InterfacePreset = {`,
      `\tname: '${name}',`,
      `\tminTargetSize: '${block['--ui-min-target-size']}',`,
      `\tcontrolHeight: '${block['--ui-control-height']}',`,
      `\tbaseFontSize: '${block['--ui-font-size-base']}',`,
      `\tspacingScale: ${block['--ui-spacing-scale']},`,
      `\tradius: '${block['--ui-radius']}',`,
      `\temphasizeFocus: ${block['--ui-focus-emphasis'] === '1'},`,
      '};',
    ].join('\n');
  });
  return `${objects.join('\n\n')}\n\n${PRESETS}`;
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
 * the file out) and runs the check on them.
 */
function check(t, edits = {}) {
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
  const run = spawnSync(process.execPath, [CHECK, '--from', dir], { encoding: 'utf8', timeout: 30000 });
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
  ['editorial', '--ink: #17231b', '--ink: #000000', ':root --ink: package "#17231b", project "#000000"'],
];

for (const [name, from, to, line] of DIFFERENCES) {
  test(`a different value in ${name} is drift`, (t) => {
    expectRun(check(t, { [name]: swap(from, to) }), 1, `drift, different: ${line}`, 'drift: 1,');
  });
}

test('equal values in another spelling are not drift', (t) => {
  expectRun(check(t, { editorial: swap('#17231b', '#17231B') }), 0);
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
    'drift, extra: .hero --ink',
    'drift, extra: @media (max-width: 760px) > :root --paper',
  );
});

test('a value the reader refuses is drift that shows it', (t) => {
  const result = check(t, { editorial: swap('--ink: #17231b', '--ink: var(--paper)') });
  expectRun(result, 1, ':root --ink: package "#17231b", project "var(--paper)"');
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
    expectRun(result, 1, `drift, extra: ${selector} --ink`);
  }
});

test('escaped names and @property rules cannot hide an owned property', (t) => {
  const add = (css) => check(t, { editorial: (text) => `${text}${css}\n` });
  expectRun(add('@property --ink { syntax: "*"; inherits: false; }'), 2, 'unsupported "@property --ink"');
  expectRun(add(':root { --\\69 nk: #000000; }'), 2, '"--ink" in ":root" is declared twice');
  expectRun(add('.a { --\\69 nk: #000000; }'), 1, 'drift, extra: .a --ink');
  for (const name of ['--\\69\r\nnk', '--\\69\tnk', '--\\000069nk', '--i\\nk', '\\--ink']) {
    expectRun(add(`.a { ${name}: #000000; }`), 1, 'drift, extra: .a --ink');
  }
  expectRun(add('.a { --\\69\u00a0nk: 1px; --gap-0\\.5: 2px; colo\\110000 : red; }'), 0);
  expectRun(add('@property --\\69 nk { syntax: "*"; inherits: false; }'), 2, 'unsupported "@property');
  expectRun(add('@property --gap-0\\.5 { syntax: "*"; inherits: false; }'), 0);
  expectRun(add('@property --other { syntax: "*"; inherits: false; }'), 0);
});

test('a line break in a name does not start a line of the report', (t) => {
  const css = ':root { --q\\a \\3a\\3a error\\3a\\3a forged: 1; }\n';
  const result = check(t, { editorial: (text) => `${text}${css}` });
  expectRun(result, 1, 'drift, extra: :root --q\\u{a}::error::forged');
  assert.doesNotMatch(result.out, /^::/m);
});

const append = (line) => (text) => `${text}${line}\n`;
const REFUSED = [
  ['neutral', append("lightTokens.card = 'x';"), 'const lightTokens, line'],
  ['neutral', append("Object.assign(darkTokens, { card: 'x' });"), 'unknown use "Object.assign(darkTokens'],
  [
    'neutral',
    append("export const lightTokensHigh = Object.assign(lightTokens, { card: 'x' });"),
    'unknown use "export const lightTokensHigh',
  ],
  ['neutral', append("export const darkTokensX = (darkTokens.card = 'x');"), 'unknown use "export const darkTokensX'],
  ['neutral', append('export const dimTokens: SemanticTokens = {\n};'), 'const dimTokens is not known'],
  ['neutral', swap("card: 'oklch(1 0 0)',", 'card: 1,'), '"card" is not a string'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)', // x\r\tcard: 'y',"), 'unreadable form'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)', // x\u2028\tcard: 'y',"), 'unreadable form'],
  ['neutral', swap('lightTokens: SemanticTokens = {', 'lightTokens = make({'), 'unreadable form'],
  ['violet-amber', swap('\tlight: {', "\thue: '1',\n\tlight: {"), 'unknown field "hue"'],
  ['violet-amber', swap('\tlight: {', '\tlight: {\n\t\tdeep: {'), 'unreadable nested object'],
  ['violet-amber', swap(/\t\},\n\};\n$/, ''), 'the object is not closed'],
  ['violet-amber', append('export const presetTeal: PalettePreset = {\n};'), 'const presetTeal is not known'],
  ['interface', swap("radius: '0.5rem',", "radius: '0.5rem',\n\tshadow: '1px',"), 'unknown field "shadow"'],
  ['interface', swap("radius: '0.5rem',", 'radius: 2,'), '"radius" is not a string'],
  ['interface', swap("name: '10foot'", "name: 'desktop'"), 'name "desktop" is doubled'],
  ['interface', append('export const presetTv = {\n};'), 'const presetTv is not known'],
  [
    'interface',
    swap('desktop: presetDesktop,', "desktop: { ...presetDesktop, radius: '2rem' },"),
    'const presetDesktop, line',
  ],
  ['neutral', append("const s = `${Object.assign(lightTokens, { card: 'x' })}`;"), 'unknown use "const s'],
  ['neutral', append("const s = `${f(`a`, (lightTokens.card = 'x'), `b`)}`;"), 'unknown use "const s'],
  ['neutral', append("const p = /[/*]/;\nlightTokens.card = 'x';\n/* end */"), 'unknown use "lightTokens.card'],
  ['neutral', append("const p = /`/;\ndarkTokens.card = 'x';\nconst q = /`/;"), 'unknown use "darkTokens.card'],
  ['neutral', append('const p = /[/*]/;\nexport const dimTokens: SemanticTokens = {\n};\n/* end */'), 'const dimTokens is not'],
  ['neutral', append('/*\nexport const lightTokens = {\n*/'), 'unknown use "export const lightTokens = {"'],
  ['interface', append('export const /* tv */ presetTv = {\n};'), 'const presetTv is not known'],
  ['interface', append('export /* tv */ const // tv\n presetTv = {\n};'), 'const presetTv is not known'],
  ['neutral', append('export const dimTokens /* a */ : /* b */ SemanticTokens = {\n};'), 'const dimTokens is not known'],
  ['interface', append("export const version = 1, presetTv = { radius: '2rem' };"), 'const presetTv is not known'],
  ['interface', append("export const version = 1, tv: InterfacePreset = { radius: '2rem' };"), 'const tv is not known'],
  ['interface', append('export let presetTv = {\n};'), 'const presetTv is not known'],
  ['interface', append('export const tv: InterfacePreset & { x: 1 } = {\n};'), 'const tv is not known'],
  ['interface', swap('handheld: presetHandheld,', 'handheld: presetDesktop,'), 'const presetDesktop, line'],
  [
    'neutral',
    append("Object.assign(false ?\n  fallback: lightTokens,\n  { card: 'x' });"),
    'unknown use "fallback: lightTokens,"',
  ],
  ['neutral', append('const pale = options.light ?? lightTokens;'), 'unknown use "const pale'],
  ['neutral', (text) => `${text}//${'x'.repeat(65536 - text.length - 1)}`, 'is longer than 65536 characters'],
  ['neutral', append('// lightTokens is a comment'), 'unknown use "// lightTokens'],
  ['neutral', swap("card: 'oklch(1 0 0)',", "card: 'oklch(1 0 0)'"), 'the entry before has no comma'],
  ['violet-amber', swap('\t},\n\tdark', '\t}\n\tdark'), 'the entry before has no comma'],
  ['editorial', swap('--ink:', '*--ink:'), '"--ink" in ":root" has an unreadable form'],
  ['editorial', swap('--ink:', '--ink *:'), '"--ink" in ":root" has an unreadable form'],
  ['editorial', append(`/*${'x'.repeat(1024 * 1024)}*/`), 'is larger than 1048576 bytes'],
];

for (const [i, [name, edit, message]] of REFUSED.entries()) {
  test(`refused form ${i + 1}, ${name}: ${message}`, (t) => {
    expectRun(check(t, { [name]: edit }), 2, message, 'not checked: 1, drift: 0');
  });
}

test('plain uses and template strings without a token name are read', (t) => {
  const edit = (text) =>
    `${text}const s = \`\nexport const other = {\n\`;\n\tconst light = options.light ?? lightTokens;\n`;
  expectRun(check(t, { neutral: edit }), 0);
});

test('a TypeScript file of the longest accepted length is read, also when it is full of comment openings', (t) => {
  const fill = (text) => `${text}//${'a/*'.repeat(65536)}`.slice(0, 65536);
  expectRun(check(t, { neutral: fill }), 0);
});

test('the order of different tokens in one block is no drift', (t) => {
  const edit = (text) => text.replace(/(  --ink:.*\n)([\s\S]*?)(  --muted:.*\n)/, '$3$2$1');
  expectRun(check(t, { editorial: edit }), 0);
});

test('the local semantic object of the palette functions is read', (t) => {
  const edit = (text) => `${text}function f() {\n\tconst semantic: SemanticTokens = {\n\t};\n}\n`;
  expectRun(check(t, { 'violet-amber': edit }), 0);
});

test('the last entry of an object needs no comma', (t) => {
  const edit = (text) => text.replaceAll(/,(\n\t*\})/g, '$1');
  expectRun(check(t, { neutral: edit, 'violet-amber': edit }), 0);
});

test('spaces, comments and semicolons around a CSS name are read', (t) => {
  expectRun(check(t, { editorial: swap('--ink: #17231b', ';/* a */ --ink /* b */ : /* c */ #17231b') }), 0);
});

const UNREADABLE = [
  ['template string', swap("card: 'oklch(1 0 0)'", 'card: `oklch(1 0 0)`'), 'unreadable form'],
  ['spread', swap('= {\n', '= {\n\t...base,\n'), 'unreadable form'],
  [
    'doubled key',
    swap("\tcard: 'oklch(1 0 0)',\n", "\tcard: 'oklch(1 0 0)',\n\tcard: 'oklch(1 0 0)',\n"),
    'key "card" is doubled',
  ],
  ['missing const', swap('const lightTokens', 'const paleTokens'), 'const lightTokens is missing'],
  ['doubled const', (text) => `${text}export const lightTokens = {\n};\n`, 'const lightTokens is declared twice'],
  [
    'commented-out const',
    (text) => text.replace('export const lightTokens', '/*\nexport const lightTokens').replace('};', '};\n*/'),
    'const lightTokens is missing',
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
  expectRun(
    check(t, { concordia: (text) => `${text}a {\n` }),
    2,
    'not checked: ui/concordia-tokens/concordia-tokens.css: Unclosed block',
  );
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
  expectRun(start(path.join(dir, 'drift/check.mjs'), '--from', dir), 2, "Cannot find package 'postcss'");
});

/** Starts a local server that answers request number n with `answers[n]`. */
async function serve(t, ...answers) {
  const seen = [];
  const server = http.createServer((request, response) => {
    const [status, body] = answers[Math.min(seen.length, answers.length - 1)];
    seen.push(request.url);
    if (status === 0) {
      request.socket.destroy();
      return;
    }
    response.writeHead(status).end(body);
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  t.after(() => server.close());
  const source = { owner: 'o', repo: 'r', path: 'a/b.css' };
  return { seen, fetch: () => fetchSource(source, `http://127.0.0.1:${server.address().port}`) };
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

test('fetch: a partial answer is refused and not retried', async (t) => {
  const server = await serve(t, [206, 'part']);
  await assert.rejects(server.fetch(), /HTTP 206/);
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
  }
});

test('fetch: a body of the cap passes, one byte more fails and is not retried', async (t) => {
  const exact = await serve(t, [200, 'x'.repeat(1024 * 1024)]);
  assert.equal((await exact.fetch()).length, 1024 * 1024);
  const over = await serve(t, [200, 'x'.repeat(1024 * 1024 + 1)]);
  await assert.rejects(over.fetch(), /is larger than 1048576 bytes/);
  assert.equal(over.seen.length, 1);
});
