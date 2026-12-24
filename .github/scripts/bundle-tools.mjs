// Download and verify the CLI-only binaries of Mukade's pinned release (`MUKADE_TAG`, checked against each bundled
// binary's `--identity`): `mukade.exe` with `mukade-chat.exe` beside it (the release's `mukade` hands `ask remote`,
// `models remote`, `chat` and `endpoints` to it) and `vago.exe`, which came into Mukade with 0.1.7, + licenses, never
// `mukade-ui.exe` or `vago-ui.exe`, into `<dest>` for Daodan's Windows desktop zip, recording tag, version and SHA-256
// in `PROVENANCE.json`.
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

function readMukadeTag() {
  const src = fs.readFileSync(new URL('../../daodan/core/engines.py', import.meta.url), 'utf8');
  const match = /^MUKADE_VERSION\s*=\s*"([^"]+)"/m.exec(src);
  if (!match) throw new Error('MUKADE_VERSION not found in daodan/core/engines.py');
  return `v${match[1]}`;
}

const MUKADE_TAG = readMukadeTag();

function scratchEnv(scratch) {
  return {
    ...process.env,
    MUKADE_DATA_DIR: path.join(scratch, 'mukade-data'),
    MUKADE_INTENT_DIR: path.join(scratch, 'mukade-intents'),
    VAGO_PORTABLES_FILE: path.join(scratch, 'vago-portables.json'),
  };
}

function checkIdentity(exe, name, env) {
  const identity = JSON.parse(execFileSync(exe, ['--identity'], { encoding: 'utf8', env }));
  if (identity.name !== name || identity.version !== MUKADE_TAG.slice(1)) {
    throw new Error(`unexpected ${path.basename(exe)} --identity (want ${name} ${MUKADE_TAG}): ${JSON.stringify(identity)}`);
  }
  return identity.version;
}

const TOOLS = [
  {
    id: 'vago',
    repo: 'acaprino/mukade',
    tag: MUKADE_TAG,
    binary: 'vago.exe',
    companions: [],
    forbidden: ['vago-ui.exe'],
    licenseDest: 'Vago-LICENSE.txt',
    verify(exe, scratch) {
      const env = scratchEnv(scratch);
      const version = checkIdentity(exe, 'vago', env);
      const listed = JSON.parse(execFileSync(exe, ['list', 'claude_code', '--json'], { encoding: 'utf8', env }));
      if (listed.schema !== 'vago.installations/1') {
        throw new Error(`unexpected vago list schema: ${listed.schema}`);
      }
      return version;
    },
  },
  {
    id: 'mukade',
    repo: 'acaprino/mukade',
    tag: MUKADE_TAG,
    binary: 'mukade.exe',
    companions: ['mukade-chat.exe'],
    forbidden: ['mukade-ui.exe', 'intent-prompts', 'mukade-data'],
    licenseDest: 'Mukade-LICENSE.txt',
    verify(exe, scratch) {
      const env = scratchEnv(scratch);
      const version = checkIdentity(exe, 'mukade', env);
      checkIdentity(path.join(path.dirname(exe), 'mukade-chat.exe'), 'mukade-chat', env);
      const askHelp = execFileSync(exe, ['ask', '--help'], { encoding: 'utf8', env });
      for (const option of ['remote', '--base-url', '--mcp', '--schema', '--system-file', '--vision', '--max-vision-bytes']) {
        if (!askHelp.includes(option)) {
          throw new Error(`bundled mukade ${MUKADE_TAG} is missing ${option} in \`mukade ask --help\``);
        }
      }
      const modelsHelp = execFileSync(exe, ['models', '--help'], { encoding: 'utf8', env });
      if (!modelsHelp.includes('remote')) {
        throw new Error('bundled mukade does not support `mukade models remote`');
      }
      // Handed to `mukade-chat` beside it: proves the hand-over works from this folder.
      execFileSync(exe, ['endpoints', 'list'], { encoding: 'utf8', env });
      const harnesses = JSON.parse(execFileSync(exe, ['harnesses', 'claude_code', '--json'], { encoding: 'utf8', env }));
      if (harnesses.schema !== 'mukade.harnesses/1' || !harnesses.harnesses?.[0]?.no_tools) {
        throw new Error('bundled mukade does not say what `--no-tools` takes away (`mukade harnesses --json`, `no_tools`)');
      }
      return version;
    },
  },
];

function sha256File(filePath) {
  return createHash('sha256').update(fs.readFileSync(filePath)).digest('hex');
}

function githubHeaders() {
  const headers = {
    Accept: 'application/vnd.github+json',
    'User-Agent': 'daodan-release-bundle-tools',
  };
  const token = process.env.GH_TOKEN || process.env.GITHUB_TOKEN;
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

const FETCH_TIMEOUT_MS = 120_000;

async function fetchJson(url) {
  const res = await fetch(url, { headers: githubHeaders(), signal: AbortSignal.timeout(FETCH_TIMEOUT_MS) });
  if (!res.ok) throw new Error(`HTTP ${res.status} fetching ${url}: ${await res.text()}`);
  return res.json();
}

async function downloadAsset(asset, destPath) {
  const token = process.env.GH_TOKEN || process.env.GITHUB_TOKEN;
  if (token && asset.url) {
    const apiRes = await fetch(asset.url, {
      headers: { ...githubHeaders(), Accept: 'application/octet-stream' },
      signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
    });
    if (apiRes.ok) {
      fs.writeFileSync(destPath, Buffer.from(await apiRes.arrayBuffer()));
      return;
    }
    console.warn(`authenticated asset API download returned HTTP ${apiRes.status} for ${asset.name}; falling back to browser_download_url`);
  }
  const res = await fetch(asset.browser_download_url, {
    headers: { 'User-Agent': 'daodan-release-bundle-tools', Accept: 'application/octet-stream' },
    signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status} downloading ${asset.browser_download_url}`);
  fs.writeFileSync(destPath, Buffer.from(await res.arrayBuffer()));
}

function findFileRecursive(root, wantedName) {
  const lower = wantedName.toLowerCase();
  const queue = [root];
  while (queue.length) {
    const dir = queue.shift();
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        queue.push(full);
      } else if (entry.name.toLowerCase() === lower) {
        return full;
      }
    }
  }
  return null;
}

function expandZip(zipPath, outDir) {
  fs.mkdirSync(outDir, { recursive: true });
  execFileSync(
    'pwsh',
    ['-NoProfile', '-Command', `Expand-Archive -LiteralPath '${zipPath.replace(/'/g, "''")}' -DestinationPath '${outDir.replace(/'/g, "''")}' -Force`],
    { stdio: 'inherit' },
  );
}

async function fetchRelease(tool, scratch, index) {
  const release = await fetchJson(`https://api.github.com/repos/${tool.repo}/releases/tags/${tool.tag}`);
  if (release.prerelease || release.draft) {
    throw new Error(`${tool.repo}: release ${release.tag_name} is prerelease/draft`);
  }
  const asset = (release.assets || []).find(a => a.name.toLowerCase().endsWith('-windows-x64.zip'));
  if (!asset) {
    throw new Error(`${tool.repo} ${release.tag_name}: missing *-windows-x64.zip asset`);
  }
  const zipPath = path.join(scratch, asset.name);
  await downloadAsset(asset, zipPath);
  const actualZipSha = sha256File(zipPath);
  if (typeof asset.digest !== 'string' || !asset.digest.startsWith('sha256:')) {
    throw new Error(`${asset.name}: missing sha256 digest in release metadata`);
  }
  const expected = asset.digest.slice('sha256:'.length).toLowerCase();
  if (actualZipSha !== expected) {
    throw new Error(`${asset.name}: SHA-256 mismatch (got ${actualZipSha}, expected ${expected})`);
  }
  const extractDir = path.join(scratch, `release-${index}`);
  expandZip(zipPath, extractDir);
  return { release, asset, actualZipSha, extractDir };
}

async function main() {
  const destDir = process.argv[2];
  if (!destDir) {
    console.error('Usage: node .github/scripts/bundle-tools.mjs <dest-tools-dir>');
    process.exit(1);
  }
  fs.mkdirSync(destDir, { recursive: true });
  const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'daodan-bundle-tools-'));
  const provenance = { generated_at: new Date().toISOString(), tools: {} };
  try {
    const fetched = new Map(); // one download of each release asset, shared by the tools it carries
    for (const tool of TOOLS) {
      const key = `${tool.repo}@${tool.tag}`;
      if (!fetched.has(key)) fetched.set(key, await fetchRelease(tool, scratch, fetched.size));
      const { release, asset, actualZipSha, extractDir } = fetched.get(key);
      const binarySrc = findFileRecursive(extractDir, tool.binary);
      if (!binarySrc) {
        throw new Error(`${asset.name}: missing ${tool.binary}`);
      }
      const licenseSrc = findFileRecursive(extractDir, 'LICENSE');
      if (!licenseSrc) {
        throw new Error(`${asset.name}: missing LICENSE`);
      }
      const binaryDest = path.join(destDir, tool.binary);
      const licenseDest = path.join(destDir, tool.licenseDest);
      fs.copyFileSync(binarySrc, binaryDest);
      fs.copyFileSync(licenseSrc, licenseDest);
      const companions = {};
      for (const name of tool.companions) {
        const src = findFileRecursive(extractDir, name);
        if (!src) {
          throw new Error(`${asset.name}: missing ${name}`);
        }
        fs.copyFileSync(src, path.join(destDir, name));
        companions[name] = sha256File(path.join(destDir, name));
      }
      const verifiedVersion = tool.verify(binaryDest, scratch);
      for (const forbidden of tool.forbidden) {
        const unwanted = path.join(destDir, forbidden);
        if (fs.existsSync(unwanted)) {
          throw new Error(`forbidden artifact present in tools dir: ${forbidden}`);
        }
      }
      provenance.tools[tool.id] = {
        repo: tool.repo,
        tag: release.tag_name,
        version: verifiedVersion,
        published_at: release.published_at || null,
        asset: asset.name,
        asset_sha256: actualZipSha,
        binary: tool.binary,
        binary_sha256: sha256File(binaryDest),
        companions,
        license: tool.licenseDest,
      };
      console.log(`Bundled ${tool.id} ${release.tag_name} (${verifiedVersion}) -> ${binaryDest}`);
    }
    fs.writeFileSync(path.join(destDir, 'PROVENANCE.json'), `${JSON.stringify(provenance, null, 2)}\n`, 'utf8');
  } finally {
    fs.rmSync(scratch, { recursive: true, force: true });
  }
}

main().catch(error => {
  console.error(`bundle-tools failed: ${error.message}`);
  process.exit(1);
});
