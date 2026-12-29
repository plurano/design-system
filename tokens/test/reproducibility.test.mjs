// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const TEST_DIR = path.dirname(fileURLToPath(import.meta.url));
const TOKENS_ROOT = path.resolve(TEST_DIR, '..');
const TZ_CLI = path.join(TOKENS_ROOT, 'node_modules/@terrazzo/cli/bin/cli.js');

/** Reads the files directly in a folder as `{ name: { sha256, content } }`. */
function readDirSnapshot(dirPath) {
  const names = fs.readdirSync(dirPath).sort();
  const snapshot = {};
  for (let i = 0; i < names.length; i++) {
    const name = names[i];
    const full = path.join(dirPath, name);
    if (!fs.statSync(full).isFile()) {
      continue;
    }
    const content = fs.readFileSync(full, 'utf8');
    const sha256 = crypto.createHash('sha256').update(content).digest('hex');
    snapshot[name] = { sha256, content };
  }
  return snapshot;
}

/** Lists the files that differ between two snapshots or exist in only one. */
export function compareSnapshots(labelA, snapA, labelB, snapB) {
  const diffs = [];
  const keys = Array.from(new Set([...Object.keys(snapA), ...Object.keys(snapB)])).sort();
  for (let i = 0; i < keys.length; i++) {
    const file = keys[i];
    if (!(file in snapA)) {
      diffs.push(`only in ${labelB}: ${file}`);
    } else if (!(file in snapB)) {
      diffs.push(`only in ${labelA}: ${file}`);
    } else if (snapA[file].sha256 !== snapB[file].sha256) {
      diffs.push(`content differs in ${file}: ${snapA[file].sha256} !== ${snapB[file].sha256}`);
    }
  }
  return diffs;
}

const CONFIG_FILES = [
  'terrazzo.config.mjs',
  'terrazzo.interface.config.mjs',
  'terrazzo.concordia.config.mjs',
  'terrazzo.editorial.config.mjs',
];

/** Builds all token files in a fresh folder and returns a snapshot of the result. */
function runIsolatedBuild(tempRoot, runName) {
  const workDir = path.join(tempRoot, runName);
  fs.mkdirSync(workDir, { recursive: true });
  fs.cpSync(path.join(TOKENS_ROOT, 'src'), path.join(workDir, 'src'), { recursive: true });
  fs.copyFileSync(
    path.join(TOKENS_ROOT, 'terrazzo.shared.mjs'),
    path.join(workDir, 'terrazzo.shared.mjs'),
  );
  for (let i = 0; i < CONFIG_FILES.length; i++) {
    const cfg = CONFIG_FILES[i];
    fs.copyFileSync(path.join(TOKENS_ROOT, cfg), path.join(workDir, cfg));
  }
  fs.symlinkSync(
    path.join(TOKENS_ROOT, 'node_modules'),
    path.join(workDir, 'node_modules'),
    'dir',
  );
  for (let i = 0; i < CONFIG_FILES.length; i++) {
    const cfgAbs = path.join(workDir, CONFIG_FILES[i]);
    execFileSync(process.execPath, [TZ_CLI, 'build', '-c', cfgAbs], {
      cwd: workDir,
      stdio: 'pipe',
      timeout: 30000,
    });
  }
  return readDirSnapshot(path.join(workDir, 'dist'));
}

test('two consecutive Terrazzo builds are byte-for-byte identical and match committed dist/', () => {
  const committed = readDirSnapshot(path.join(TOKENS_ROOT, 'dist'));
  const tempRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'tokens-repro-'));
  try {
    const firstBuild = runIsolatedBuild(tempRoot, 'run-1');
    const secondBuild = runIsolatedBuild(tempRoot, 'run-2');

    const betweenBuilds = compareSnapshots('build-1', firstBuild, 'build-2', secondBuild);
    assert.deepEqual(betweenBuilds, [], `Non-reproducible build:\n${betweenBuilds.join('\n')}`);

    const vsCommitted = compareSnapshots('committed-dist', committed, 'build-1', firstBuild);
    assert.deepEqual(
      vsCommitted,
      [],
      `Committed dist/ is out of sync with fresh build:\n${vsCommitted.join('\n')}`,
    );
  } finally {
    fs.rmSync(tempRoot, { recursive: true, force: true });
  }
});

test('planted defect: reproducibility check fails when a second build mutates or adds output', () => {
  const committed = readDirSnapshot(path.join(TOKENS_ROOT, 'dist'));
  const drifted = {
    ...committed,
    'neutral.css': {
      content: `${committed['neutral.css'].content}\n/* drift */\n`,
      sha256: crypto
        .createHash('sha256')
        .update(`${committed['neutral.css'].content}\n/* drift */\n`)
        .digest('hex'),
    },
    'stray.css': {
      content: ':root {}\n',
      sha256: crypto.createHash('sha256').update(':root {}\n').digest('hex'),
    },
  };

  const diffs = compareSnapshots('build-1', committed, 'build-2', drifted);
  assert.equal(diffs.length, 2);
  assert.match(diffs[0], /content differs in neutral\.css/);
  assert.match(diffs[1], /only in build-2: stray\.css/);
});
