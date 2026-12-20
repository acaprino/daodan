"""Runs INSIDE the Modal VM Sandbox with real Docker (`benchmarks/frontiers/modal_frontiers.py`).

Measures official OpenTelemetry auto-instrumentation (Node + Python, file exporter, zero network in execution)
against Daodan's real static pipeline (`flows.cached_links`, `stores`, `entries`, `routes`) and Daodan's
call recorders (`javascript_record.js`, `python_record.py`).
"""
from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

sys.path[:0] = ["/daodan"]
os.environ["PATH"] = "/opt/docker:" + os.environ["PATH"]
os.environ.pop("DAODAN_CONTAINER", None)

from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.dynamic import javascript, python as python_obs  # noqa: E402
from daodan.core.indexers import typescript  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402

IN, T, OUT = preparation.IN, preparation.T, "/daodan/out"
OTEL_NODE_JS = Path("/daodan/otel_node.cjs")
OTEL_PY_EXPORTER = Path("/daodan/otel_file_exporter.py")
ROUNDS = 4

POSTGRES_SVC = {
    "name": "db",
    "image": "postgres:16",
    "host": "db",
    "aliases": ["db"],
    "env": {"POSTGRES_USER": "orders", "POSTGRES_PASSWORD": "orders", "POSTGRES_DB": "orders"},
    "args": ["--health-cmd", "pg_isready -U orders", "--health-interval", "1s", "--health-timeout", "2s", "--health-retries", "30"],
    "command": [],
}
REDIS_SVC = {
    "name": "cache",
    "image": "redis:7",
    "host": "cache",
    "aliases": ["cache"],
    "env": {},
    "args": ["--health-cmd", "redis-cli ping", "--health-interval", "1s", "--health-timeout", "2s", "--health-retries", "30"],
    "command": [],
}

CASES = [
    {
        "name": "js-vue-pnpm",
        "tier": "primary",
        "family": "node",
        "src": "/work/fixtures/js-vue-pnpm",
        "command": "pnpm run dev",
        "port": None,
        "requests": ["/", "/src/main.ts"],
        "services": [],
        "env": {},
        "seed": None,
    },
    {
        "name": "py-fastapi-compose",
        "tier": "primary",
        "family": "python",
        "src": "/work/fixtures/py-fastapi-compose",
        "command": "uvicorn app.main:app --host 127.0.0.1 --port 8000",
        "port": 8000,
        "requests": ["/health"],
        "services": [POSTGRES_SVC, REDIS_SVC],
        "env": {
            "DATABASE_URL": "postgresql+psycopg://orders:orders@db:5432/orders",
            "REDIS_URL": "redis://cache:6379/0",
        },
        "seed": None,
    },
    {
        "name": "node-pg-pnpm",
        "tier": "diagnostic",
        "family": "node",
        "src": "/work/fixtures/node-pg-pnpm",
        "command": "pnpm run dev",
        "port": 3000,
        "requests": ["/health", "/orders", "/orders/1"],
        "services": [POSTGRES_SVC],
        "env": {"DATABASE_URL": "postgresql://orders:orders@db:5432/orders"},
        "seed": "node",
    },
    {
        "name": "py-fastapi-active",
        "tier": "diagnostic",
        "family": "python",
        "src": "/work/fixtures/py-fastapi-active",
        "command": "uvicorn app.main:app --host 127.0.0.1 --port 8000",
        "port": 8000,
        "requests": ["/health", "/orders", "/orders/1"],
        "services": [POSTGRES_SVC, REDIS_SVC],
        "env": {
            "DATABASE_URL": "postgresql+psycopg://orders:orders@db:5432/orders",
            "REDIS_URL": "redis://cache:6379/0",
        },
        "seed": "python",
    },
]

CODE_ATTRS = ("code.filepath", "code.file.path", "code.lineno", "code.line.number", "code.function", "code.function.name")


def _init_project(src: str, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("node_modules", "__pycache__", "expected.json", ".git"))
    for cmd in (
        ["git", "init", "-q"],
        ["git", "add", "-A"],
        ["git", "-c", "user.name=bench", "-c", "user.email=bench@daodan", "commit", "-q", "-m", "fixture"],
    ):
        subprocess.run(cmd, cwd=dst, check=True)


def _static_baseline(project: Path, manifest: Path) -> dict:
    """Run Daodan's real static pipeline (steps 1-6 + assemble_graph) and return static link facts."""
    snapshot.read_project(project, manifest)
    rounds = []
    for _ in range(ROUNDS):
        pipeline.run(manifest, stop="assemble_graph", run_commands="none")
        asked = egress.pending(egress.name(project))
        if not asked:
            break
        hosts = [row["host"] for row in asked]
        rounds.append(hosts)
        egress.reply(egress.name(project), hosts, "once")
    links = flows.cached_links(manifest, [])
    with open_snapshot(manifest) as store:
        snap_files = sorted(store.iter_paths())
    offered_routes = sorted({
        (str(e.get("method") or "").upper(), str(e.get("path") or ""))
        for e in links.get("entries") or ()
        if e.get("kind") == "rotta" and e.get("path")
    })
    called_routes = sorted({
        tuple(edge["route"]) for edge in links.get("edges") or () if edge.get("route")
    })
    return {
        "snapshot_files": snap_files,
        "routes": links.get("routes", {}),
        "offered_routes": [list(r) for r in offered_routes],
        "called_routes": [list(r) for r in called_routes],
        "stores": links.get("stores", {}),
        "external": [m["id"] for m in links.get("external") or ()],
        "entries_count": len(links.get("entries") or ()),
        "edges_count": len(links.get("edges") or ()),
        "egress_rounds": rounds,
    }


def _node_probe_script(case: dict) -> tuple[str, str]:
    """Prepare + execute shell scripts for a Node pnpm case under OTel + javascript_record.js."""
    otel_dir = f"{T}/otel-node"
    babel_dir = f"{T}/npm"
    reqs_json = json.dumps(case["requests"])
    port_arg = str(case["port"] or 0)
    seed_code = (
        "const { Client } = require(require.resolve('pg', { paths: ['/work'] }));"
        "(async () => {"
        "  for (let i = 0; i < 30; i++) {"
        "    const c = new Client({ connectionString: process.env.DATABASE_URL });"
        "    try {"
        "      await c.connect();"
        "      await c.query(\"CREATE TABLE IF NOT EXISTS orders (id INT PRIMARY KEY, item TEXT);"
        "        INSERT INTO orders (id, item) VALUES (1, 'book'), (2, 'pen') ON CONFLICT DO NOTHING;\");"
        "      await c.end(); return;"
        "    } catch (e) { try { await c.end(); } catch (_) {} await new Promise(r => setTimeout(r, 500)); }"
        "  }"
        "  throw new Error('postgres seed timed out');"
        "})();"
    ) if case["seed"] == "node" else ""

    prepare = "\n".join([
        "set -u",
        f'mkdir -p {T}/bin "$HOME" {otel_dir} {babel_dir}',
        *preparation.setup(["node"])["lines"],
        f"{{ {preparation.COREPACK_INSTALL}; {preparation.COREPACK};"
        f" corepack enable --install-directory {T}/bin pnpm ; }} >&2",
        "cd /work || exit 70",
        "pnpm --version >&2",
        "pnpm install --no-frozen-lockfile --ignore-scripts >&2",
        f"npm install --prefix {babel_dir} --ignore-scripts --no-audit --no-fund --loglevel=error"
        f" @babel/core@{javascript.BABEL} >&2",
        "t0=$(date +%s)",
        f"npm install --prefix {otel_dir} --ignore-scripts --no-audit --no-fund --loglevel=error"
        " @opentelemetry/sdk-node @opentelemetry/auto-instrumentations-node >&2",
        "t1=$(date +%s)",
        f"kb=$(du -sk {otel_dir} | awk '{{print $1}}')",
        f"ver_sdk=$(node -p \"require('{otel_dir}/node_modules/@opentelemetry/sdk-node/package.json').version\")",
        f"ver_auto=$(node -p \"require('{otel_dir}/node_modules/@opentelemetry/auto-instrumentations-node/package.json').version\")",
        'printf \'{"install_seconds": %s, "disk_kb": %s, "packages": {"sdk": "%s", "auto": "%s"}}\\n\' '
        f'"$((t1 - t0))" "$kb" "$ver_sdk" "$ver_auto" > {T}/otel-meta.json',
        "exit 0",
    ]) + "\n"

    driver_js = f"""
const fs = require('node:fs');
const http = require('node:http');
const net = require('node:net');
const {{ spawn }} = require('node:child_process');

const PORT = {port_arg};
const REQS = {reqs_json};
const PRINTED = /https?:\\/\\/(?:localhost|127\\.0\\.0\\.1|\\[::1\\]):\\d+\\/?/;
const COLOR = /\\x1b\\[[0-9;]*m/g;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const canConnect = async port => {{
  for (const host of ['127.0.0.1', '::1']) {{
    const ok = await new Promise(resolve => {{
      const s = net.connect({{ host, port, timeout: 400 }});
      s.on('connect', () => {{ s.destroy(); resolve(true); }});
      s.on('error', () => resolve(false));
      s.on('timeout', () => {{ s.destroy(); resolve(false); }});
    }});
    if (ok) return host;
  }}
  return null;
}};

const fetchPath = (base, p) => new Promise(resolve => {{
  const req = http.get(new URL(p, base), res => {{
    let body = '';
    res.on('data', c => {{ body += c; }});
    res.on('end', () => resolve({{ path: p, status: res.statusCode, bytes: body.length, sample: body.slice(0, 160) }}));
  }});
  req.on('error', err => resolve({{ path: p, error: err.message }}));
  req.setTimeout(10000, () => {{ req.destroy(); resolve({{ path: p, error: 'timeout' }}); }});
}});

(async () => {{
  const env = {{
    ...process.env,
    FORCE_COLOR: '0', NO_COLOR: '1', CI: '1', BROWSER: 'none',
    NODE_OPTIONS: '--require {IN}/otel_node.cjs --require {IN}/javascript_record.js',
    DAODAN_OTEL_NODE: '{otel_dir}',
    OTEL_SPAN_DIR: '{OUT}/otel',
    OTEL_BSP_SCHEDULE_DELAY: '100',
    DYN_ROOT: '/work',
    DYN_BABEL: '{babel_dir}/node_modules/@babel/core',
    DYN_OUT: '{OUT}/recorder-%p.json',
  }};
  const child = spawn('sh', ['-c', {json.dumps(case["command"])}], {{ cwd: '/work', env, detached: true, stdio: ['ignore', 'pipe', 'pipe'] }});
  let log = '';
  for (const s of [child.stdout, child.stderr]) s.on('data', c => {{ log += c; }});
  let base = null;
  const deadline = Date.now() + 60000;
  while (Date.now() < deadline && child.exitCode === null) {{
    if (PORT) {{
      const h = await canConnect(PORT);
      if (h) {{ base = `http://${{h.includes(':') ? '[' + h + ']' : h}}:${{PORT}}/`; break; }}
    }} else {{
      const m = PRINTED.exec(log.replace(COLOR, ''));
      if (m) {{
        const p = Number(new URL(m[0]).port);
        const h = await canConnect(p);
        if (h) {{ base = `http://${{h.includes(':') ? '[' + h + ']' : h}}:${{p}}/`; break; }}
      }}
    }}
    await sleep(250);
  }}
  const responses = [];
  if (base) {{
    for (const p of REQS) responses.push(await fetchPath(base, p));
    await sleep(1600);
  }}
  try {{ process.kill(-child.pid, 'SIGTERM'); }} catch (e) {{}}
  const stopUntil = Date.now() + 8000;
  while (Date.now() < stopUntil && child.exitCode === null) await sleep(200);
  if (child.exitCode === null) {{ try {{ process.kill(-child.pid, 'SIGKILL'); }} catch (e) {{}} }}
  fs.writeFileSync('{OUT}/run.json', JSON.stringify({{ base, responses, exitCode: child.exitCode, log: log.slice(-2000) }}));
}})();
"""
    execute = "\n".join([
        "set -u",
        f"mkdir -p {OUT}/otel",
        f"cp {T}/otel-meta.json {OUT}/otel-meta.json 2>/dev/null || true",
        preparation.COREPACK,
        *([f"{T}/node/bin/node -e {shlex.quote(seed_code)} >&2"] if seed_code else []),
        f"{T}/node/bin/node -e {shlex.quote(driver_js)} >&2",
        "exit 0",
    ]) + "\n"
    return prepare, execute


def _python_probe_script(case: dict) -> tuple[str, str]:
    """Prepare + execute shell scripts for a Python FastAPI case under opentelemetry-instrument + python_record.py."""
    venv = f"{T}/venv"
    py = f"{venv}/bin/python"
    py_site = f"{T}/py-site"
    reqs_json = json.dumps(case["requests"])
    seed_code = (
        "import os, time, psycopg\n"
        "dsn = os.environ['DATABASE_URL'].replace('postgresql+psycopg://', 'postgresql://')\n"
        "for _ in range(30):\n"
        "    try:\n"
        "        with psycopg.connect(dsn, autocommit=True) as conn:\n"
        "            conn.execute('CREATE TABLE IF NOT EXISTS orders (id INT PRIMARY KEY, item TEXT)')\n"
        "            conn.execute(\"INSERT INTO orders (id, item) VALUES (1, 'book'), (2, 'pen') ON CONFLICT DO NOTHING\")\n"
        "        break\n"
        "    except Exception:\n"
        "        time.sleep(0.5)\n"
        "else:\n"
        "    raise RuntimeError('postgres seed timed out')\n"
    ) if case["seed"] == "python" else ""

    install_exporter = f"""
import pathlib, shutil, sysconfig
sp = pathlib.Path(sysconfig.get_paths()['purelib'])
shutil.copy('{IN}/otel_file_exporter.py', sp / 'otel_file_exporter.py')
di = sp / 'otel_file_exporter-0.1.0.dist-info'
di.mkdir(exist_ok=True)
(di / 'METADATA').write_text('Metadata-Version: 2.1\\nName: otel-file-exporter\\nVersion: 0.1.0\\n', encoding='utf-8')
(di / 'entry_points.txt').write_text('[opentelemetry_traces_exporter]\\nfile = otel_file_exporter:FileSpanExporter\\n', encoding='utf-8')
"""

    prepare = "\n".join([
        "set -u",
        f'mkdir -p {T}/bin "$HOME"',
        *preparation.setup(["uv"])["lines"],
        "cd /work || exit 70",
        f"uv venv {venv} --python python3 >&2",
        f"uv pip install --python {py} -e /work >&2",
        f"kb_before=$(du -sk {venv} | awk '{{print $1}}')",
        "t0=$(date +%s)",
        f"uv pip install --python {py} opentelemetry-distro >&2",
        f"pkgs=$({venv}/bin/opentelemetry-bootstrap -a requirements 2>/dev/null || true)",
        'echo "OTEL-BOOTSTRAP: $pkgs" >&2',
        f'if [ -n "$pkgs" ]; then echo "$pkgs" > {T}/otel-reqs.txt && uv pip install --python {py} -r {T}/otel-reqs.txt >&2; fi',
        "t1=$(date +%s)",
        f"kb_after=$(du -sk {venv} | awk '{{print $1}}')",
        f"{py} -c {shlex.quote(install_exporter)} >&2",
        f"""{py} -c "import importlib.metadata as m, json, sys; pkgs = sorted(f'{{d.metadata[\\\"Name\\\"]}}=={{d.version}}' for d in m.distributions() if (d.metadata['Name'] or '').lower().startswith('opentelemetry')); open('{T}/otel-meta.json', 'w').write(json.dumps({{'install_seconds': int(sys.argv[1]), 'disk_kb': int(sys.argv[2]), 'packages': pkgs}}))" "$((t1 - t0))" "$((kb_after - kb_before))" """,
        "exit 0",
    ]) + "\n"

    runner_py = f"""
import json, os, shlex, signal, socket, subprocess, time, urllib.request
from pathlib import Path

PORT = {case["port"]}
REQS = {reqs_json}
CMD = {json.dumps(case["command"])}

def ready():
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=0.4):
            return True
    except OSError:
        return False

def run_once(use_otel: bool, out_tag: str):
    env = dict(os.environ)
    env["DYN_ROOT"] = "/work"
    env["DYN_OUT"] = f"{OUT}/recorder-{{out_tag}}-%p.json"
    env["PYTHONPATH"] = "{py_site}" + (":" + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["PATH"] = "{venv}/bin:" + env.get("PATH", "")
    if use_otel:
        env["OTEL_SPAN_DIR"] = "{OUT}/otel"
        env["OTEL_TRACES_EXPORTER"] = "file"
        env["OTEL_METRICS_EXPORTER"] = "none"
        env["OTEL_LOGS_EXPORTER"] = "none"
        env["OTEL_BSP_SCHEDULE_DELAY"] = "100"
        argv = ["{venv}/bin/opentelemetry-instrument", "--traces_exporter", "file",
                "--metrics_exporter", "none", "--logs_exporter", "none", *shlex.split(CMD)]
    else:
        argv = shlex.split(CMD)
    proc = subprocess.Popen(argv, cwd="/work", env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            start_new_session=True)
    base = None
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline and proc.poll() is None:
        if ready():
            base = f"http://127.0.0.1:{{PORT}}"
            break
        time.sleep(0.25)
    responses = []
    if base:
        for p in REQS:
            try:
                with urllib.request.urlopen(base + p, timeout=10) as resp:
                    body = resp.read().decode("utf-8", errors="replace")
                    responses.append({{"path": p, "status": resp.status, "bytes": len(body), "sample": body[:160]}})
            except Exception as err:
                responses.append({{"path": p, "error": str(err)}})
        time.sleep(1.0)
    try:
        os.killpg(proc.pid, signal.SIGINT)
    except OSError:
        pass
    try:
        out, _ = proc.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        out, _ = proc.communicate()
    return {{"base": base, "responses": responses, "exitCode": proc.returncode, "log": (out or "")[-2000:]}}

combined = run_once(True, "otel")
rec_files = list(Path("{OUT}").glob("recorder-otel-*.json"))
solo = None
if not rec_files:
    solo = run_once(False, "solo")
Path("{OUT}/run.json").write_text(json.dumps({{"combined": combined, "recorder_shadowed": not rec_files, "solo": solo}}))
"""
    execute = "\n".join([
        "set -u",
        f"mkdir -p {OUT}/otel {py_site}",
        f"cp {T}/otel-meta.json {OUT}/otel-meta.json 2>/dev/null || true",
        f"{py} {IN}/{python_obs.RECORDER.name} site {py_site} >&2",
        *([f"{py} -c {shlex.quote(seed_code)} >&2"] if seed_code else []),
        f"{py} -c {shlex.quote(runner_py)} >&2",
        "exit 0",
    ]) + "\n"
    return prepare, execute


def _classify_span(span: dict, snap_files: set[str]) -> dict | None:
    """Extract frontier classification and any snapshot-linked source site from an OTel span."""
    attrs = span.get("attributes") or {}
    kind = span.get("kind")
    is_server = kind in (1, "SERVER", "SpanKind.SERVER")
    is_client = kind in (2, "CLIENT", "SpanKind.CLIENT")

    # Check code location attributes in the span
    code_attrs = {k: attrs[k] for k in CODE_ATTRS if k in attrs}
    raw_file = code_attrs.get("code.filepath") or code_attrs.get("code.file.path")
    site = None
    if isinstance(raw_file, str):
        norm = raw_file.replace("\\", "/")
        if norm.startswith("/work/"):
            norm = norm[len("/work/"):]
        if norm in snap_files:
            line = code_attrs.get("code.lineno") or code_attrs.get("code.line.number")
            site = f"{norm}:{line}" if line else norm

    db_system = attrs.get("db.system") or attrs.get("db.system.name")
    if db_system:
        statement = attrs.get("db.statement") or attrs.get("db.query.text") or ""
        table = attrs.get("db.sql.table") or attrs.get("db.collection.name")
        return {
            "frontier": "db",
            "db_system": str(db_system),
            "table": table,
            "statement": str(statement)[:200],
            "db_name": attrs.get("db.name") or attrs.get("db.namespace"),
            "scope": span.get("scope"),
            "name": span.get("name"),
            "code_attrs": code_attrs,
            "snapshot_site": site,
        }

    msg_system = attrs.get("messaging.system")
    if msg_system:
        return {
            "frontier": "messaging",
            "messaging_system": str(msg_system),
            "destination": attrs.get("messaging.destination.name") or attrs.get("messaging.destination"),
            "scope": span.get("scope"),
            "name": span.get("name"),
            "code_attrs": code_attrs,
            "snapshot_site": site,
        }

    method = attrs.get("http.request.method") or attrs.get("http.method")
    if is_server and (method or attrs.get("http.route") or attrs.get("url.path") or attrs.get("http.target")):
        return {
            "frontier": "http_server",
            "method": str(method or "").upper(),
            "route": attrs.get("http.route"),
            "target": attrs.get("url.path") or attrs.get("http.target"),
            "status": attrs.get("http.response.status_code") or attrs.get("http.status_code"),
            "scope": span.get("scope"),
            "name": span.get("name"),
            "code_attrs": code_attrs,
            "snapshot_site": site,
        }

    if is_client and (method or attrs.get("url.full") or attrs.get("http.url")):
        url = str(attrs.get("url.full") or attrs.get("http.url") or "")
        return {
            "frontier": "http_client",
            "method": str(method or "").upper(),
            "url": url,
            "path": urlsplit(url).path if url else attrs.get("url.path"),
            "status": attrs.get("http.response.status_code") or attrs.get("http.status_code"),
            "scope": span.get("scope"),
            "name": span.get("name"),
            "code_attrs": code_attrs,
            "snapshot_site": site,
        }

    return None


def _read_recorder(out_dir: Path) -> dict:
    """Read recorder JSON outputs and summarize exact project sites and frontier library callees."""
    back = out_dir / "out"
    files = sorted(back.glob("recorder-*.json"))
    sites = []
    by_tag: dict[str, int] = {}
    frontier_calls = []
    corrupt_files = 0
    for path in files:
        tag = "solo" if "-solo-" in path.name else "combined"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            corrupt_files += 1
            print(f"  WARN corrupt recorder file {path.name}: {err}", flush=True)
            continue
        file_sites = data.get("sites") or []
        by_tag[tag] = by_tag.get(tag, 0) + len(file_sites)
        for site in file_sites:
            sites.append(site)
            for callee in site.get("callees") or ():
                mod = str(callee.get("module") or callee.get("package") or "")
                kind = callee.get("kind")
                if kind in ("package", "runtime") or any(tok in mod for tok in ("pg", "express", "http", "sqlalchemy", "psycopg", "redis", "httpx", "fastapi", "urllib")):
                    frontier_calls.append({
                        "site": f"{site['file']}:{site['line'] + 1}",
                        "name": site.get("name"),
                        "callee_kind": kind,
                        "module": mod,
                        "callee_name": callee.get("name") or callee.get("qualname"),
                    })
    dedup = list({(c["site"], c["name"], c["module"]): c for c in frontier_calls}.values())
    return {
        "files": [p.name for p in files],
        "sites_by_tag": by_tag,
        "total_sites": len(sites),
        "frontier_package_calls": sorted(dedup, key=lambda x: (x["site"], x["module"])),
        **({"corrupt_files": corrupt_files} if corrupt_files else {}),
    }


def _analyze_case(case: dict, engine) -> dict:
    name = case["name"]
    print(f"=== CASE {name} ({case['tier']}, {case['family']}) ===", flush=True)
    work = Path("/runs") / name
    project = work / "project"
    manifest = work / "m" / "manifest.sqlite"
    out_dir = work / "dyn"
    _init_project(case["src"], project)

    t0 = time.monotonic()
    static = _static_baseline(project, manifest)
    static_s = round(time.monotonic() - t0, 1)
    print(f"  static ({static_s}s): routes={static['routes']} stores={list(static['stores'])} external={static['external']}", flush=True)

    prepare, execute = (_node_probe_script(case) if case["family"] == "node" else _python_probe_script(case))

    def inputs() -> dict:
        base = {f"{IN}/{OTEL_NODE_JS.name}": OTEL_NODE_JS, f"{IN}/{OTEL_PY_EXPORTER.name}": OTEL_PY_EXPORTER}
        if case["family"] == "node":
            base[f"{IN}/{javascript.RECORDER.name}"] = javascript.RECORDER
            for url, digest, fname in dict.fromkeys((preparation.NODE,)):
                base[f"{IN}/{fname}"] = preparation.fetched(url, digest, fname)
        else:
            base[f"{IN}/{python_obs.RECORDER.name}"] = python_obs.RECORDER
            for url, digest, fname in dict.fromkeys(preparation.setup(["uv"])["files"]):
                base[f"{IN}/{fname}"] = preparation.fetched(url, digest, fname)
        return base

    registries = tuple(dict.fromkeys([
        *preparation.NODE_REGISTRIES,
        *preparation.RESTORES["pnpm"]["hosts"],
        *preparation.RESTORES["uv"]["hosts"],
        *container.REGISTRIES,
    ]))

    t1 = time.monotonic()
    dyn_rounds = []
    for _ in range(ROUNDS):
        with container.beside(case["services"], case["env"]) as said:
            res = container.run_in_container(
                project, ["sh", "-c", execute], image=typescript.IMAGE, out_dir=out_dir,
                prepare=["sh", "-c", prepare], outputs=[OUT],
                env={**preparation.ENV, "TERM": "dumb", "CI": "true"},
                timeout=600, prepare_timeout=1800, memory=4 * 2**30, engine=engine,
                inputs=inputs, registries=registries,
            )
        asked = egress.pending(egress.name(project))
        if not asked:
            break
        hosts = [row["host"] for row in asked]
        dyn_rounds.append(hosts)
        egress.reply(egress.name(project), hosts, "once")
    dyn_s = round(time.monotonic() - t1, 1)
    print(f"  dynamic ({dyn_s}s): state={res['state']} services={[s.get('outcome') for s in said.services]}", flush=True)

    back = out_dir / "out"
    otel_meta = json.loads((back / "otel-meta.json").read_text(encoding="utf-8")) if (back / "otel-meta.json").is_file() else {}
    run_info = json.loads((back / "run.json").read_text(encoding="utf-8")) if (back / "run.json").is_file() else {}

    raw_spans = []
    corrupt_span_lines = 0
    for sp_file in sorted((back / "otel").glob("*.jsonl")) if (back / "otel").is_dir() else []:
        for line in sp_file.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                raw_spans.append(json.loads(line))
            except ValueError as err:
                corrupt_span_lines += 1
                print(f"  WARN corrupt OTel span line in {sp_file.name}: {err}", flush=True)

    snap_files = set(static["snapshot_files"])
    frontiers = []
    scopes: dict[str, int] = {}
    for sp in raw_spans:
        sc = sp.get("scope") or "unknown"
        scopes[sc] = scopes.get(sc, 0) + 1
        item = _classify_span(sp, snap_files)
        if item is not None:
            frontiers.append(item)

    # Deduplicate frontiers for clean comparison
    offered_set = {(m, p) for m, p in static["offered_routes"]}
    called_set = {(r[1], r[2]) for r in static["called_routes"] if len(r) >= 3}
    store_keys = set(static["stores"].keys())

    new_vs_static = []
    linked_to_snapshot = []
    for f in frontiers:
        is_new = False
        if f["frontier"] == "http_server":
            route = f.get("route")
            if route and (f["method"], route) not in offered_set:
                is_new = True
        elif f["frontier"] == "http_client":
            if (f["method"], f.get("path")) not in called_set:
                is_new = True
        elif f["frontier"] == "db":
            table = f.get("table")
            if not any((table and table in k) for k in store_keys):
                is_new = True
        elif f["frontier"] == "messaging":
            is_new = True
        if is_new:
            new_vs_static.append(f)
            if f.get("snapshot_site"):
                linked_to_snapshot.append(f)

    recorder = _read_recorder(out_dir)
    out = {
        "name": name,
        "tier": case["tier"],
        "family": case["family"],
        "static_seconds": static_s,
        "dynamic_seconds": dyn_s,
        "container_state": res["state"],
        "services": [{k: s.get(k) for k in ("name", "image", "outcome", "cause")} for s in said.services],
        "otel_meta": otel_meta,
        "run_info": run_info,
        "static": static,
        "recorder": recorder,
        "otel": {
            "total_spans": len(raw_spans),
            "scopes": scopes,
            "frontiers_count": len(frontiers),
            "frontiers": frontiers,
            "new_vs_static_count": len(new_vs_static),
            "new_linked_to_snapshot_count": len(linked_to_snapshot),
            "any_code_attr_in_all_spans": sum(1 for sp in raw_spans if any(k in (sp.get("attributes") or {}) for k in CODE_ATTRS)),
            **({"corrupt_span_lines": corrupt_span_lines} if corrupt_span_lines else {}),
        },
        "logs": {
            "prepare_tail": (out_dir / "prepare.log").read_text(encoding="utf-8", errors="replace")[-1200:]
            if (out_dir / "prepare.log").is_file() else "",
            "execute_tail": (out_dir / "execute.log").read_text(encoding="utf-8", errors="replace")[-1200:]
            if (out_dir / "execute.log").is_file() else "",
        },
    }
    print(
        f"  otel: spans={len(raw_spans)} frontiers={len(frontiers)} new_vs_static={len(new_vs_static)} "
        f"new_with_snapshot_site={len(linked_to_snapshot)} code_attrs={out['otel']['any_code_attr_in_all_spans']} "
        f"rec_sites={recorder['total_sites']} meta={otel_meta}",
        flush=True,
    )
    return out


def main() -> None:
    started = time.monotonic()
    engine = container.find_engine()
    print("ENGINE", engine.name, engine.argv, flush=True)
    selected = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    results = []
    try:
        for case in CASES:
            if selected and case["name"] not in selected:
                continue
            results.append(_analyze_case(case, engine))
    finally:
        engine.stop()

    primaries = [r for r in results if r["tier"] == "primary"]
    passed_primary = bool(primaries) and all(
        r["otel"]["new_vs_static_count"] > 0
        and r["otel"]["new_linked_to_snapshot_count"] == r["otel"]["new_vs_static_count"]
        for r in primaries
    )
    summary = {
        "engine": engine.name,
        "seconds": round(time.monotonic() - started, 1),
        "decision": "adopt" if passed_primary else "reject",
        "primary_rule_checks": [
            {
                "name": r["name"],
                "new_vs_static": r["otel"]["new_vs_static_count"],
                "new_linked_to_snapshot": r["otel"]["new_linked_to_snapshot_count"],
                "passed": r["otel"]["new_vs_static_count"] > 0
                and r["otel"]["new_linked_to_snapshot_count"] == r["otel"]["new_vs_static_count"],
            }
            for r in primaries
        ],
        "cases": results,
    }
    print("RESULT " + json.dumps(summary, default=str), flush=True)


if __name__ == "__main__":
    main()
