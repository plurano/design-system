// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { REPO_ROOT, TOKENS_ROOT } from './lib/paths.mjs';

const MAX_EXPORT_ENTRIES = 64;
const WIN32_SAFE_ARG_RE = /^[-\p{L}\p{N}_./\\:~+()[\]'@#$=, ]+$/u;

/** Quotes one argument for cmd.exe; throws on characters cmd.exe would interpret. */
export function quoteWin32CmdArg(arg) {
  if (typeof arg !== 'string' || arg.length === 0 || !WIN32_SAFE_ARG_RE.test(arg)) {
    throw new Error(`Unsafe Windows cmd.exe argument: ${String(arg)}`);
  }
  const escaped = arg.replace(/(\\+)$/, '$1$1');
  return `"${escaped}"`;
}

/** Returns the `pnpm pack` call; Windows needs a shell to start `pnpm.cmd`. */
export function buildPnpmPackInvocation(packDest, platform = process.platform) {
  if (platform === 'win32') {
    const command = [
      'pnpm.cmd',
      'pack',
      '--pack-destination',
      quoteWin32CmdArg(packDest),
    ].join(' ');
    return { file: command, args: undefined, options: { shell: true } };
  }
  return {
    file: 'pnpm',
    args: ['pack', '--pack-destination', packDest],
    options: {},
  };
}

// Lists the files in the archive with the system tar (GNU tar, bsdtar on macOS
// and Windows). Folders end with a slash and are left out.
function readTarEntries(tgzPath) {
  const list = execFileSync('tar', ['-tzf', path.basename(tgzPath)], {
    cwd: path.dirname(tgzPath),
    encoding: 'utf8',
    timeout: 30000,
  });
  return list
    .split(/\r?\n/)
    .filter((name) => name && !name.endsWith('/'))
    .sort();
}

/** Lists every file path named in the exports field, including nested conditions. */
function collectExportTargets(exportsField) {
  if (!exportsField || typeof exportsField !== 'object') {
    return { targets: [], errors: ['missing package.json exports object'] };
  }
  const targets = [];
  const errors = [];
  const queue = Object.values(exportsField);
  for (let i = 0; i < MAX_EXPORT_ENTRIES && i < queue.length; i++) {
    const item = queue[i];
    if (typeof item === 'string') {
      if (!item.startsWith('./')) {
        errors.push(`export target must start with "./": ${item}`);
      } else {
        targets.push(item);
      }
    } else if (item && typeof item === 'object') {
      const nested = Object.values(item);
      for (let j = 0; j < nested.length; j++) {
        queue.push(nested[j]);
      }
    }
  }
  return { targets, errors };
}

/** Lists the packed files that a `*` export matches; the star does not cross a folder. */
function matchWildcardFiles(patternRel, packedFiles) {
  const starIdx = patternRel.indexOf('*');
  const prefix = patternRel.slice(0, starIdx);
  const suffix = patternRel.slice(starIdx + 1);
  const matches = [];
  for (let i = 0; i < packedFiles.length; i++) {
    const file = packedFiles[i];
    if (file.startsWith(prefix) && file.endsWith(suffix)) {
      const stem = file.slice(prefix.length, file.length - suffix.length);
      if (stem.length > 0 && !stem.includes('/')) {
        matches.push(file);
      }
    }
  }
  return matches;
}

/** Checks name, version, licence and that the package stays private. */
function checkPackageMetadata(pkg) {
  const errors = [];
  if (pkg.name !== '@lineamentum/tokens') {
    errors.push(`unexpected package name: ${pkg.name}`);
  }
  if (typeof pkg.version !== 'string' || pkg.version.length === 0) {
    errors.push(`missing package version: ${pkg.version}`);
  }
  if (pkg.private !== true) {
    errors.push('package.json must keep "private": true');
  }
  if (pkg.license !== 'EUPL-1.2') {
    errors.push(`unexpected license: ${pkg.license}`);
  }
  return errors;
}

/** Checks that every export leads to a file in the archive. */
function checkExportResolution(pkg, packedFiles, packedSet, expectedCssFiles) {
  const { targets, errors } = collectExportTargets(pkg.exports);
  for (let i = 0; i < targets.length; i++) {
    const rel = targets[i].slice(2);
    if (rel.includes('*')) {
      const matched = matchWildcardFiles(rel, packedFiles);
      if (matched.length === 0) {
        errors.push(`wildcard export matches no packed file: ${targets[i]}`);
      } else if (rel === 'dist/*.css' && matched.length !== expectedCssFiles.length) {
        errors.push(`dist/*.css matched ${matched.length} files, expected ${expectedCssFiles.length}`);
      }
    } else if (!packedSet.has(rel)) {
      errors.push(`missing export target in tarball: ${targets[i]}`);
    }
  }
  return errors;
}

/** Returns every difference between the archive and the expected files as text. */
function validatePackedTarball({
  pkg,
  tarEntries,
  expectedCssFiles,
  expectedSrcFiles,
  expectLicense,
}) {
  const errors = checkPackageMetadata(pkg);
  const packedFiles = [];
  for (let i = 0; i < tarEntries.length; i++) {
    const entry = tarEntries[i];
    if (!entry.startsWith('package/')) {
      errors.push(`tar entry outside package/ prefix: ${entry}`);
      continue;
    }
    const rel = entry.slice('package/'.length);
    if (rel.startsWith('test/') || rel.includes('/test/')) {
      errors.push(`forbidden test/ file in tarball: ${rel}`);
    }
    if (rel.startsWith('node_modules/') || rel.includes('node_modules')) {
      errors.push(`forbidden node_modules file in tarball: ${rel}`);
    }
    packedFiles.push(rel);
  }

  const packedSet = new Set(packedFiles);
  const required = [
    'README.md',
    'dist/index.d.ts',
    'dist/index.js',
    'package.json',
    ...expectedCssFiles.map((f) => `dist/${f}`),
    ...expectedSrcFiles.map((f) => `src/${f}`),
  ];
  if (expectLicense) {
    required.push('LICENSE');
  }
  const requiredSet = new Set(required);
  for (let i = 0; i < required.length; i++) {
    if (!packedSet.has(required[i])) {
      errors.push(`missing required file in tarball: ${required[i]}`);
    }
  }
  for (let i = 0; i < packedFiles.length; i++) {
    if (!requiredSet.has(packedFiles[i])) {
      errors.push(`unexpected file in tarball: ${packedFiles[i]}`);
    }
  }

  errors.push(...checkExportResolution(pkg, packedFiles, packedSet, expectedCssFiles));
  return errors;
}

/** Packs a folder with pnpm and returns the path of the one archive it made. */
function packToDir(sourceDir, packDest) {
  const inv = buildPnpmPackInvocation(packDest);
  const execOpts = { cwd: sourceDir, stdio: 'pipe', timeout: 30000, ...inv.options };
  if (inv.args) {
    execFileSync(inv.file, inv.args, execOpts);
  } else {
    execFileSync(inv.file, execOpts);
  }
  const archives = fs.readdirSync(packDest).filter((name) => name.endsWith('.tgz'));
  assert.equal(archives.length, 1, `Expected 1 .tgz in ${packDest}, found ${archives.length}`);
  return path.join(packDest, archives[0]);
}

/** Lists the names in a folder in order, only those with the suffix when one is given. */
function listDirFiles(dirPath, suffix) {
  return fs
    .readdirSync(dirPath)
    .filter((name) => !suffix || name.endsWith(suffix))
    .sort();
}

test('pnpm pack in tokens/ packs dist, src and metadata without test/ or node_modules/ and resolves every export', () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(TOKENS_ROOT, 'package.json'), 'utf8'));
  const expectedCssFiles = listDirFiles(path.join(TOKENS_ROOT, 'dist'), '.css');
  const expectedSrcFiles = listDirFiles(path.join(TOKENS_ROOT, 'src'), '.json');
  assert.equal(expectedCssFiles.length >= 5, true, 'Expected built CSS files in tokens/dist/');
  const licenseInTokensByDefault = fs.existsSync(path.join(TOKENS_ROOT, 'LICENSE'));

  const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'tokens-pack-'));
  try {
    const tgzPath = packToDir(TOKENS_ROOT, tempDir);
    const tarEntries = readTarEntries(tgzPath);
    const errors = validatePackedTarball({
      pkg,
      tarEntries,
      expectedCssFiles,
      expectedSrcFiles,
      expectLicense: licenseInTokensByDefault,
    });
    assert.deepEqual(errors, [], `Invalid packed archive:\n${errors.join('\n')}`);
  } finally {
    fs.rmSync(tempDir, { recursive: true, force: true });
  }
});

test('staged release pack with root LICENSE includes package/LICENSE inside the tarball', () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(TOKENS_ROOT, 'package.json'), 'utf8'));
  const expectedCssFiles = listDirFiles(path.join(TOKENS_ROOT, 'dist'), '.css');
  const expectedSrcFiles = listDirFiles(path.join(TOKENS_ROOT, 'src'), '.json');
  const tempRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'tokens-release-pack-'));
  try {
    const stageDir = path.join(tempRoot, 'tokens');
    const outDir = path.join(tempRoot, 'dist with spaces');
    fs.mkdirSync(stageDir, { recursive: true });
    fs.mkdirSync(outDir, { recursive: true });
    fs.copyFileSync(path.join(TOKENS_ROOT, 'package.json'), path.join(stageDir, 'package.json'));
    fs.copyFileSync(path.join(TOKENS_ROOT, 'README.md'), path.join(stageDir, 'README.md'));
    fs.copyFileSync(path.join(REPO_ROOT, 'LICENSE'), path.join(stageDir, 'LICENSE'));
    fs.cpSync(path.join(TOKENS_ROOT, 'dist'), path.join(stageDir, 'dist'), { recursive: true });
    fs.cpSync(path.join(TOKENS_ROOT, 'src'), path.join(stageDir, 'src'), { recursive: true });

    const tgzPath = packToDir(stageDir, outDir);
    const tarEntries = readTarEntries(tgzPath);
    assert.equal(tarEntries.includes('package/LICENSE'), true, 'Expected package/LICENSE in tar');
    const errors = validatePackedTarball({
      pkg,
      tarEntries,
      expectedCssFiles,
      expectedSrcFiles,
      expectLicense: true,
    });
    assert.deepEqual(errors, [], `Invalid staged release archive:\n${errors.join('\n')}`);
  } finally {
    fs.rmSync(tempRoot, { recursive: true, force: true });
  }
});

test('planted defect: validation fails on missing CSS or export target and on leaked test/ or node_modules/', () => {
  const brokenPkg = {
    name: '@lineamentum/tokens',
    version: '0.1.0',
    private: true,
    license: 'EUPL-1.2',
    exports: {
      '.': { types: './dist/index.d.ts', default: './dist/missing.js' },
      './*.css': './dist/*.css',
      './*.missing': './dist/*.missing',
    },
  };
  const flawedEntries = [
    'package/README.md',
    'package/dist/index.d.ts',
    'package/dist/index.js',
    'package/node_modules/culori/package.json',
    'package/package.json',
    'package/src/concordia.tokens.json',
    'package/test/package.test.mjs',
  ];

  const errors = validatePackedTarball({
    pkg: brokenPkg,
    tarEntries: flawedEntries,
    expectedCssFiles: ['neutral.css'],
    expectedSrcFiles: ['concordia.tokens.json'],
    expectLicense: true,
  });
  assert.equal(errors.some((e) => e.includes('forbidden test/ file')), true);
  assert.equal(errors.some((e) => e.includes('forbidden node_modules file')), true);
  assert.equal(errors.some((e) => e.includes('missing required file in tarball: dist/neutral.css')), true);
  assert.equal(errors.some((e) => e.includes('missing required file in tarball: LICENSE')), true);
  assert.equal(errors.some((e) => e.includes('missing export target in tarball: ./dist/missing.js')), true);
  assert.equal(errors.some((e) => e.includes('wildcard export matches no packed file: ./dist/*.missing')), true);
});

test('buildPnpmPackInvocation quotes Windows paths with spaces via shell and keeps POSIX direct exec', () => {
  const winSpaceDir = 'C:\\Users\\Jane Doe\\AppData\\Local\\Temp\\tokens pack 123';
  const winInv = buildPnpmPackInvocation(winSpaceDir, 'win32');
  assert.deepEqual(winInv, {
    file: `pnpm.cmd pack --pack-destination "${winSpaceDir}"`,
    args: undefined,
    options: { shell: true },
  });

  const winTrailingSlash = buildPnpmPackInvocation('C:\\Temp\\pack out\\', 'win32');
  assert.equal(
    winTrailingSlash.file,
    'pnpm.cmd pack --pack-destination "C:\\Temp\\pack out\\\\"',
  );

  const linuxInv = buildPnpmPackInvocation('/tmp/tokens pack 123', 'linux');
  assert.deepEqual(linuxInv, {
    file: 'pnpm',
    args: ['pack', '--pack-destination', '/tmp/tokens pack 123'],
    options: {},
  });
  const macInv = buildPnpmPackInvocation('/var/folders/tokens pack', 'darwin');
  assert.equal(macInv.options.shell, undefined);
});

test('planted defect: buildPnpmPackInvocation rejects cmd.exe metacharacters and empty arguments on win32', () => {
  const unsafePaths = [
    '',
    'C:\\Temp\\bad"quote',
    'C:\\Temp\\%APPDATA%\\out',
    'C:\\Temp\\!DELAYED!\\out',
    'C:\\Temp\\dir & calc.exe',
    'C:\\Temp\\dir | more',
    'C:\\Temp\\dir > out.txt',
    'C:\\Temp\\dir^caret',
    'C:\\Temp\\line\nbreak',
  ];
  for (let i = 0; i < unsafePaths.length; i++) {
    assert.throws(
      () => buildPnpmPackInvocation(unsafePaths[i], 'win32'),
      /Unsafe Windows cmd\.exe argument/,
      `Expected win32 invocation to reject: ${JSON.stringify(unsafePaths[i])}`,
    );
  }
});

const WORKFLOWS = path.join(REPO_ROOT, '.github', 'workflows');
const TAG_ONLY = "    if: github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')";
const WRITE_RIGHT = /^\s*(?:permissions:\s*write-all|(?!#)[\w-]+:\s*write)\b/m;

// Names every job of the release workflow, or its head, that holds a write
// right without being limited to a version tag push.
export function findUnguardedRights(workflow) {
  const [head, jobs = ''] = workflow.split(/^jobs:\n/m);
  const blocks = jobs.split(/^(?= {2}[\w-]+:\n)/m).filter((b) => /^ {2}[\w-]+:\n/.test(b));
  const found = WRITE_RIGHT.test(head) ? ['head'] : [];
  for (const block of blocks) {
    if (WRITE_RIGHT.test(block) && !block.split('\n').includes(TAG_ONLY)) {
      found.push(block.trimStart().split(':')[0]);
    }
  }
  return found;
}

test('only version tags get signing or write rights in the release workflow', () => {
  const release = fs.readFileSync(path.join(WORKFLOWS, 'release.yml'), 'utf8');
  const builder = fs.readFileSync(path.join(WORKFLOWS, 'release-build.yml'), 'utf8');
  assert.match(release, /^ {6}id-token: write$/m);
  assert.deepEqual(findUnguardedRights(release), []);
  assert.doesNotMatch(builder, /^\s*permissions:/m, 'the builder takes its rights from the caller');
});

test('planted defect: a write right outside a version tag job is named', () => {
  const release = fs.readFileSync(path.join(WORKFLOWS, 'release.yml'), 'utf8');
  assert.deepEqual(findUnguardedRights(release.replaceAll(`${TAG_ONLY}\n`, '')), ['build', 'draft']);
  assert.deepEqual(
    findUnguardedRights(release.replace('      contents: read\n', '      contents: read\n      id-token: write\n')),
    ['dry-run'],
  );
  assert.deepEqual(
    findUnguardedRights(release.replace('permissions:\n  contents: read', 'permissions: write-all')),
    ['head'],
  );
});
