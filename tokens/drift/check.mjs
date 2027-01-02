// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

// Compares each project's own copy of the design tokens with this package.
// Exit 0: no drift. Exit 1: drift. Exit 2: a source could not be read or
// understood, or the command line is wrong; 2 wins over 1.

import fs from 'node:fs';
import path from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

/** The themes that a project still has its own copy of. */
export const COPIES = ['neutral', 'violet-amber', 'interface', 'concordia', 'editorial'];

const RAW_BASE = 'https://raw.githubusercontent.com';
const EXPECTED = new URL('../test/expected.json', import.meta.url);
const MAX_BYTES = 1024 * 1024;
const TIMEOUT_MS = 20000;
const ATTEMPTS = 2;
// GitHub advises to wait one minute when a limit is hit and the answer names no time.
const MAX_WAIT_MS = 60000;
const USAGE = 'usage: node drift/check.mjs [--from DIR]';

/** An error that a second request cannot mend. */
class FinalError extends Error {}

/** The advice for a source that is not there. */
class GoneError extends FinalError {
  constructor(where) {
    super(`the file is gone: ${where}`);
  }
}

/** Decodes a source file; a damaged file must not pass for a clean one. */
function decode(bytes, where) {
  try {
    return new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
  } catch {
    throw new FinalError(`${where} is not valid UTF-8`);
  }
}

/** Reads a response body or a file stream and stops as soon as it is larger than the cap. */
async function readBody(body, where) {
  const chunks = [];
  let size = 0;
  // Ends with the body, at the cap, or when the request's signal times out.
  for await (const chunk of body ?? []) {
    size += chunk.length;
    if (size > MAX_BYTES) throw new FinalError(`${where} is larger than ${MAX_BYTES} bytes`);
    chunks.push(chunk);
  }
  return decode(Buffer.concat(chunks), where);
}

/**
 * The milliseconds that an answer asks to wait; `otherwise` when it does not ask. GitHub
 * sends whole seconds. HTTP also allows three date formats; those and all other text end
 * the try, because a wrong guess would ask again too early.
 */
function retryAfter(response, otherwise, message) {
  const value = response.headers.get('retry-after');
  if (value === null) return otherwise;
  if (!/^\d+$/.test(value)) throw new FinalError(`${message}; the server asks to wait in a form that this check does not read`);
  return Number(value) * 1000;
}

/** Sends one request; throws FinalError when another try is useless. */
async function request(url, timeout) {
  const response = await fetch(url, { signal: AbortSignal.timeout(timeout) });
  // Any other success, such as 206, may carry only a part of the file.
  if (response.status === 200) return readBody(response.body, url);
  await response.body?.cancel();
  if (response.status === 404) throw new GoneError(`HTTP 404 for ${url}`);
  const message = `HTTP ${response.status} for ${url}`;
  const limited = response.status === 429;
  if (!limited && response.status < 500) throw new FinalError(message);
  const wait = retryAfter(response, limited ? MAX_WAIT_MS : 0, message);
  if (wait > MAX_WAIT_MS) throw new FinalError(`${message}; the server asks to wait ${Math.ceil(wait / 1000)} s`);
  throw Object.assign(new Error(message), { wait });
}

/**
 * Fetches the newest text of a source file, with one retry on a network error, a 429 or
 * a 5xx answer. Each theme is one file and is compared alone, so files of different
 * commits never meet in one comparison.
 */
export async function fetchSource(source, base = RAW_BASE, timeout = TIMEOUT_MS, pause = sleep) {
  const url = `${base}/${source.owner}/${source.repo}/HEAD/${source.path}`;
  let last;
  for (let attempt = 0; attempt < ATTEMPTS; attempt++) {
    if (last !== undefined) await pause(last.wait ?? 0);
    try {
      return await request(url, timeout);
    } catch (error) {
      if (error instanceof FinalError) throw error;
      last = error;
    }
  }
  throw new Error(`cannot fetch ${url}: ${last.cause?.message ?? last.message}`);
}

/** Reads the source file from a folder laid out as DIR/<owner>/<repo>/<path>. */
async function readLocal(dir, source) {
  const file = path.join(dir, source.owner, source.repo, source.path);
  // Opening a named pipe would wait for ever without O_NONBLOCK, which Windows does not have.
  const flags = fs.constants.O_RDONLY | (fs.constants.O_NONBLOCK ?? 0);
  const handle = await fs.promises.open(file, flags).catch((error) => {
    // Only these mean that nothing is there; a folder that may not be read is another error.
    throw ['ENOENT', 'ENOTDIR'].includes(error.code) ? new GoneError(file) : error;
  });
  try {
    // The open file is checked and read, not the path: another file may be there by now.
    if (!(await handle.stat()).isFile()) throw new FinalError(`${file} is not a file`);
    return await readBody(handle.createReadStream({ autoClose: false }), file);
  } finally {
    await handle.close();
  }
}

/** Throws when there is nothing to check or a listed theme has no expected values. */
export function checkCopies(copies, themes) {
  if (copies.length === 0) throw new Error('the list COPIES in drift/check.mjs is empty');
  const unknown = copies.filter((name) => !Object.hasOwn(themes, name));
  if (unknown.length > 0) throw new Error(`no theme "${unknown[0]}" in test/expected.json`);
}

/** Loads and compares one theme; a failure is returned, not thrown, so the others still run. */
async function checkTheme(name, theme, from, { compareTheme, readTheme }) {
  const [owner, repo] = new URL(theme.source.repository).pathname.slice(1).split('/');
  const source = { owner, repo, path: theme.source.path };
  const file = `${owner}/${repo} ${source.path}`;
  try {
    const text = from === undefined ? await fetchSource(source) : await readLocal(from, source);
    return { name, file, ...compareTheme(theme, readTheme(name, text, source.path, theme.blocks)) };
  } catch (error) {
    const advice =
      error instanceof GoneError
        ? `; when the project reads its tokens from the package, take "${name}" off the list COPIES in drift/check.mjs`
        : '';
    return { name, file, error: `${error.message}${advice}` };
  }
}

/** Writes one drift, known or taken-over row as text. */
function formatRow(label, row) {
  const value = (text) => (text === undefined ? 'none' : JSON.stringify(text));
  const reason = row.reason === undefined ? '' : ` (${row.reason})`;
  const values = `package ${value(row.package)}, project ${value(row.project)}`;
  return `  ${label}: ${row.selector} ${row.property}: ${values}${reason}`;
}

/** Writes the report of all themes, then the counts. */
function formatReport(results) {
  const lines = [];
  const total = { drift: 0, known: 0, taken: 0, unread: 0 };
  // Names come from other repositories: a line break in one must not start a line of the report.
  const oneLine = (line) => line.replace(/\p{Cc}|[\u2028\u2029]/gu, (c) => `\\u{${c.codePointAt(0).toString(16)}}`);
  for (const result of results) {
    lines.push(`${result.name}: ${result.file}`);
    if (result.error !== undefined) {
      total.unread += 1;
      lines.push(`  not checked: ${result.error}`);
      continue;
    }
    total.drift += result.drift.length;
    total.known += result.known.length;
    total.taken += result.taken.length;
    // One by one: a spread of very many rows into one call overflows the stack.
    for (const row of result.drift) lines.push(formatRow(`drift, ${row.kind}`, row));
    for (const row of result.known) lines.push(formatRow('known correction', row));
    for (const row of result.taken) lines.push(formatRow('correction taken over', row));
    if (result.drift.length === 0) lines.push('  no drift');
  }
  lines.push(
    `themes: ${results.length}, not checked: ${total.unread}, drift: ${total.drift}, ` +
      `known corrections: ${total.known}, taken over: ${total.taken}`,
  );
  const code = total.unread > 0 ? 2 : Number(total.drift > 0);
  return { text: lines.map(oneLine).join('\n'), code };
}

/** Runs the check for the given command line arguments and returns the exit code. */
export async function run(args, copies = COPIES) {
  const local = args.length === 2 && args[0] === '--from';
  if (args.length !== 0 && !local) {
    console.error(USAGE);
    return 2;
  }
  const { themes } = JSON.parse(fs.readFileSync(EXPECTED, 'utf8'));
  checkCopies(copies, themes);
  const from = local ? args[1] : undefined;
  if (local && !fs.statSync(from, { throwIfNoEntry: false })?.isDirectory()) throw new Error(`no folder ${from}`);
  // Loaded here and not at the top: a package that is not installed must end in exit 2, not 1.
  const reader = await import('./read.mjs');
  const results = await Promise.all(copies.map((name) => checkTheme(name, themes[name], from, reader)));
  const { text, code } = formatReport(results);
  console.log(text);
  return code;
}

// Real paths on both sides: started through a link, the check must still run.
if (process.argv[1] && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url))) {
  try {
    process.exitCode = await run(process.argv.slice(2));
  } catch (error) {
    // Node would exit 1 here, which means drift.
    console.error(`drift check failed: ${error.message}`);
    process.exitCode = 2;
  }
}
