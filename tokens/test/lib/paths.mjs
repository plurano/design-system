// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const TEST_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const TOKENS_ROOT = path.resolve(TEST_DIR, '..');
export const DIST_DIR = path.join(TOKENS_ROOT, 'dist');
export const REPO_ROOT = path.resolve(TOKENS_ROOT, '..');
export const TZ_CLI = path.join(TOKENS_ROOT, 'node_modules/@terrazzo/cli/bin/cli.js');
