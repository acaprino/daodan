// Download and verify the CLI-only binaries of Vago's latest production release and of Mukade's pinned release
// (`MUKADE_TAG`, checked against the bundled binary's `--identity`)
// (`vago.exe`, `mukade.exe` + licenses, never `vago-ui.exe` or `mukade-ui.exe`) into `<dest>`
// for Daodan's Windows desktop zip, recording tag, version and SHA-256 in `PROVENANCE.json`.
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const MUKADE_TAG = 'v0.1.6'; // `MUKADE_VERSION` of `daodan/core/engines.py`

const TOOLS = [
  {
    id: 'vago',
    repo: 'acaprino/vago',
    binary: 'vago.exe',
    forbidden: ['vago-ui.exe'],
    licenseDest: 'Vago-LICENSE.txt',
    verify(exe, _scratch) {
      const identity = JSON.parse(execFileSync(exe, ['--identity'], { encoding: 'utf8' }));
      if (identity.name !== 'vago') {
        throw new Error(`unexpected vago --identity: ${JSON.stringify(identity)}`);
      }
      const listed = JSON.parse(execFileSync(exe, ['list', 'claude_code', '--json'], { encoding: 'utf8' }));
      if (listed.schema !== 'vago.installations/1') {
        throw new Error(`unexpected vago list schema: ${listed.schema}`);
      }
      return identity.version || null;
    },
  },
  {
    id: 'mukade',
    repo: 'acaprino/mukade',
    tag: MUKADE_TAG,
    binary: 'mukade.exe',
    forbidden: ['mukade-ui.exe', 'intent-prompts', 'mukade-data'],
    licenseDest: 'Mukade-LICENSE.txt',
    verify(exe, scratch) {
      const env = {
        ...process.env,
        MUKADE_DATA_DIR: path.join(scratch, 'mukade-data'),
        MUKADE_INTENT_DIR: path.join(scratch, 'mukade-intents'),
      };
      const identity = JSON.parse(execFileSync(exe, ['--identity'], { encoding: 'utf8', env }));
      if (identity.name !== 'mukade' || identity.version !== MUKADE_TAG.slice(1)) {
        throw new Error(`unexpected mukade --identity (want ${MUKADE_TAG}): ${JSON.stringify(identity)}`);
      }
      const askHelp = execFileSync(exe, ['ask', '--help'], { encoding: 'utf8', env });
      if (!askHelp.includes('remote') || !askHelp.includes('--base-url') || !askHelp.includes('--mcp') || !askHelp.includes('--schema')) {
        throw new Error('bundled mukade does not support `mukade ask remote --base-url --mcp --schema` (requires >= v0.1.1)');
      }
      const modelsHelp = execFileSync(exe, ['models', '--help'], { encoding: 'utf8', env });
      if (!modelsHelp.includes('remote')) {
        throw new Error('bundled mukade does not support `mukade models remote`');
      }
      const harnesses = JSON.parse(execFileSync(exe, ['harnesses', 'claude_code', '--json'], { encoding: 'utf8', env }));
      if (harnesses.schema !== 'mukade.harnesses/1' || !harnesses.harnesses?.[0]?.no_tools) {
        throw new Error('bundled mukade does not say what `--no-tools` takes away (`mukade harnesses --json`, `no_tools`)');
      }
      return identity.version || null;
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
    for (const tool of TOOLS) {
      const release = await fetchJson(tool.tag
        ? `https://api.github.com/repos/${tool.repo}/releases/tags/${tool.tag}`
        : `https://api.github.com/repos/${tool.repo}/releases/latest`);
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
      if (typeof asset.digest === 'string' && asset.digest.startsWith('sha256:')) {
        const expected = asset.digest.slice('sha256:'.length).toLowerCase();
        if (actualZipSha !== expected) {
          throw new Error(`${asset.name}: SHA-256 mismatch (got ${actualZipSha}, expected ${expected})`);
        }
      }
      const extractDir = path.join(scratch, tool.id);
      expandZip(zipPath, extractDir);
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
