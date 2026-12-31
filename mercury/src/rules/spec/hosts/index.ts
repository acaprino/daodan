import path from 'node:path';

import { parse } from 'dotenv';
import { LineCounter, parseAllDocuments, visit } from 'yaml';

import { configurationSignals } from './configSignals.js';
import { grammars, sourceValues } from './source.js';
import { endpointHosts, rulesDotEnv } from '../../../loader.js';
import { envTemplate } from '../dotenv/index.js';
import { MAX_SOURCE_BYTES } from '../manifestTokens.js';

import type { Signal } from './configSignals.js';
import type { Emit, Slot } from './source.js';
import type { AnalyserOptions } from '../../../analyser/index.js';
import type { ProviderFile } from '../../../provider/base.js';
import type { HostHint, HostMention } from '../../../types/index.js';

export const configFile = /\.(?:json|ya?ml)$/i;
// Standalone file-name policy. An explicit caller perimeter already selects the project files.
const excluded =
  /(?:^|\/)(?:docs?|examples?|fixtures?|tests?|__tests__|__fixtures__|node_modules|vendor|generated)(?:\/|$)|(?:[.-](?:test|spec|min|generated)|(?:^|\/)test_[^/]*)\.[^.]+$|(?:^|\/)(?:package|composer)\.json$/i;
const locks = new Set([
  'package-lock.json',
  'packages.lock.json',
  'npm-shrinkwrap.json',
  'pnpm-lock.yaml',
  'composer.lock',
]);

interface Configuration {
  name: string;
  emit: Emit;
  relative: string;
  declare?: ((signal: Signal) => void) | undefined;
}

function configuration(content: string, { name, emit, relative, declare }: Configuration): boolean {
  if (name.endsWith('.json')) {
    // YAML supplies source positions but accepts documents that JSON rejects.
    const data: unknown = JSON.parse(content);
    if (
      data !== null &&
      typeof data === 'object' &&
      'schema' in data &&
      typeof data.schema === 'string' &&
      (data.schema.startsWith('daodan/service-registry/') ||
        data.schema.startsWith('daodan/registry-additions/'))
    )
      return true;
  }
  const lineCounter = new LineCounter();
  const docs = parseAllDocuments(content, { lineCounter, logLevel: 'silent' });
  for (const doc of docs) {
    if (doc.errors.length > 0) continue;
    if (declare) configurationSignals(doc, { path: relative, counter: lineCounter, declare });
    visit(doc, {
      // eslint-disable-next-line @typescript-eslint/naming-convention -- yaml visitor node type
      Scalar: (key, node) => {
        if (key !== 'key' && typeof node.value === 'string' && node.range)
          emit(node.value, { line: lineCounter.linePos(node.range[0]).line });
      },
    });
  }
  return docs.every((doc) => doc.errors.length === 0);
}

function template(content: string, emit: Emit): void {
  // dotenv returns no locations. Require the same assignment in the document and on the cited line.
  const values = parse(content);
  for (const [index, line] of content.split('\n').entries()) {
    for (const [key, value] of Object.entries(parse(line))) {
      if (values[key] === value) emit(value, { line: index + 1 });
    }
  }
}

function hostname(value: string, { partial = false, hint = false } = {}): string | undefined {
  const scheme = value.slice(0, 8).toLowerCase();
  if (!scheme.startsWith('http://') && scheme !== 'https://') return;
  const start = scheme === 'https://' ? 8 : 7;
  // WHATWG repairs extra slashes, backslashes and embedded control characters.
  if (
    value[start] === '/' ||
    value.includes('\\') ||
    value.includes('\n') ||
    value.includes('\r') ||
    value.includes('\t') ||
    value.trim() !== value
  )
    return;
  // A later interpolation or escape can still change an unfinished authority.
  if (partial && !['/', '?', '#'].some((c) => value.includes(c, start))) return;
  try {
    const url = new URL(value);
    if (hint && (url.username || url.password)) return;
    // Reject substitutions in config userinfo. A literal password may itself contain a dollar.
    if ([url.username, url.password].some((part) => part.includes('%7B') || part.includes('%7D')))
      return;
    return url.hostname.endsWith('.') ? url.hostname.slice(0, -1) : url.hostname;
  } catch {
    return;
  }
}

// Let WHATWG check the authority with a stand-in label. Only a unique catalogue pair can leave here.
function candidate(
  prefix: string,
  slot: Slot
): Pick<HostHint, 'basis' | 'host' | 'tech'> | undefined {
  if (!['https://', 'http://'].includes(prefix.toLowerCase())) return;
  const name = hostname(prefix + 'slot' + slot.tail, { partial: slot.partial, hint: true });
  if (!name) return;
  const basis = name === 'slot' ? 'variable' : 'domain';
  if (basis === 'domain' && (!name.startsWith('slot.') || name.split('.').length < 3)) return;
  const matches = [];
  if (basis === 'variable') {
    for (const rule of rulesDotEnv) {
      const match = rule([slot.name]);
      if (match === false) continue;
      const { tech, hosts } = match[0];
      for (const host of hosts ?? []) matches.push({ tech, host });
    }
  } else {
    for (const [host, owners] of endpointHosts) {
      if (host.slice(host.indexOf('.')) !== name.slice(4)) continue;
      for (const tech of owners) matches.push({ tech, host });
    }
  }
  if (matches.length === 1) return { ...matches[0], basis };
}

interface ReaderOptions extends AnalyserOptions {
  onDeclaration?: (file: string, signal: Signal) => void;
}

export async function findHostMentions(
  files: ProviderFile[],
  { provider, onHostGap: onGap, onHostHint: onHint, onDeclaration }: ReaderOptions
): Promise<HostMention[]> {
  const results: HostMention[] = [];
  if (endpointHosts.size === 0 && !onDeclaration) return results;
  const candidates = [];
  for (const file of files) {
    const name = file.name.toLowerCase();
    const env = envTemplate.test(file.name);
    const grammar = env ? undefined : grammars.get(path.extname(name).slice(1));
    if (file.type !== 'file' || locks.has(name) || (!env && !grammar && !configFile.test(name)))
      continue;
    const relative = path.relative(provider.basePath, file.fp).split(path.sep).join('/');
    if (
      relative.startsWith('../') ||
      path.isAbsolute(relative) ||
      (provider.skipDirs === undefined && excluded.test(relative))
    )
      continue;
    candidates.push({ file, relative, grammar, env, name });
  }

  // At most eight 2 MB files in flight. Parse in order and release each tree immediately.
  for (let start = 0; start < candidates.length; start += 8) {
    const batch = candidates.slice(start, start + 8);
    const contents = await Promise.all(
      batch.map(async ({ file }) => {
        try {
          return await provider.open(file.fp, MAX_SOURCE_BYTES);
        } catch {
          return null;
        }
      })
    );
    for (const [index, { file, relative, grammar, env, name }] of batch.entries()) {
      const content = contents[index];
      if (content === null) {
        if (!onGap) continue;
        const stat = await Promise.resolve()
          .then(() => provider.stat(file.fp))
          .catch(() => null);
        onGap({
          path: relative,
          reason: stat && stat.size > MAX_SOURCE_BYTES ? 'too-large' : 'unreadable',
        });
        continue;
      }
      if (Buffer.byteLength(content) > MAX_SOURCE_BYTES || content.includes('\0')) {
        onGap?.({ path: relative, reason: content.includes('\0') ? 'unreadable' : 'too-large' });
        continue;
      }
      // Reuse the same bounded file read and grammar for declaration evidence.
      const declare = onDeclaration
        ? (signal: Signal) => onDeclaration(file.fp, signal)
        : undefined;
      const onNodeTest =
        declare &&
        grammar &&
        ['javascript', 'typescript', 'tsx'].includes(grammar) &&
        content.includes('node:test')
          ? (line: number) => declare({ tech: 'node-test', value: 'node:test', line })
          : undefined;
      const config =
        declare &&
        !grammar &&
        !env &&
        (content.includes('networking.istio.io/') ||
          relative.startsWith('.buildkite/') ||
          name.includes('mergify'));
      if (
        !config &&
        !onNodeTest &&
        !content.includes('://') &&
        !content.includes('\\') &&
        (grammar || !onGap)
      )
        continue;
      const seen = new Set<string>();
      const emit: Emit = (value, { line, partial = false, slot }) => {
        const host = hostname(value, { partial });
        if (!host && onHint && slot) {
          const hint = candidate(value, slot);
          if (!hint) return;
          const key = hint.basis + ':' + hint.host + ':' + line;
          if (!seen.has(key)) onHint({ ...hint, path: relative, line });
          seen.add(key);
        }
        if (!host) return;
        const owners = endpointHosts.get(host);
        if (!owners || seen.has(host + ':' + line)) return;
        seen.add(host + ':' + line);
        for (const tech of owners) results.push({ tech, host, path: relative, line });
      };
      try {
        if (grammar) await sourceValues(content, { grammar, emit, onNodeTest });
        else if (env) template(content, emit);
        else {
          const input = { name, emit, relative, declare: config ? declare : undefined };
          if (!configuration(content, input)) onGap?.({ path: relative, reason: 'invalid' });
        }
      } catch {
        // Parser diagnostics may contain the entire line, including credentials.
        onGap?.({ path: relative, reason: grammar ? 'parser' : 'invalid' });
      }
    }
  }
  return results;
}
