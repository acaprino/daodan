"""Page speed benchmark on Modal: 80,001 entities in the archive, 300 nodes in the first graph (`T2.D.11`).

    modal run benchmarks/codebase-explorer/modal_page_scale.py [--out benchmarks/codebase-explorer/results/page-scale.json]

Serves the committed map assets (`daodan/assets/viewer`) with the real production server (`visual.make_server` and
`visual.export_routes`) over `view_scale.envelope()`, runs headless Chromium via `measure.js` across the seven cases
(primo grafo, gruppo aperto, gruppo a blocchi, blocco «altri N», filtro hide, filtro highlight, vista compatta), and
reports view preparation, ELK layout, first usable paint, 20-selection latency, JS heap, and DOM nodes separately.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

import modal

HERE = Path(__file__).resolve().parent
CPU, MEMORY = 2.0, 4096  # fixed machine matching `modal_view_scale.py` (request = limit)
REMOTE_ROOT = "/daodan"  # POSIX container path regardless of host OS
REMOTE_BENCH = f"{REMOTE_ROOT}/benchmarks/codebase-explorer"
REMOTE_FIXTURES = f"{REMOTE_ROOT}/tests/fixtures/benchmarks/codebase-explorer"
ASSETS_DIR = f"{REMOTE_ROOT}/daodan/assets/viewer"
PLAYWRIGHT_NODE_PATH = "/opt/playwright/node_modules"
MEASURE_TIMEOUT_S = 600

# Same pinned Node and Playwright versions as `tests/modal_pytest.py`.
NODE = (
    "https://nodejs.org/dist/v24.22.3/node-v24.22.3-linux-x64.tar.gz",
    "061ec3e3062115705b56b51fa9cc330ab50d34b6969387d4e4b1a50c6809acc2",
)
FETCH_NODE = (
    "python -c \"import hashlib, urllib.request; data = urllib.request.urlopen('%s').read(); "
    "assert hashlib.sha256(data).hexdigest() == '%s'; open('/tmp/node.tar.gz', 'wb').write(data)\"" % NODE
)

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("ca-certificates", "xz-utils")
    .run_commands(
        FETCH_NODE,
        "tar -xzf /tmp/node.tar.gz -C /opt && rm /tmp/node.tar.gz",
        "ln -s /opt/node-v24.22.3-linux-x64/bin/node /usr/local/bin/node",
        "ln -s /opt/node-v24.22.3-linux-x64/bin/npm /usr/local/bin/npm",
        "npm install --prefix /opt/playwright --no-audit --no-fund --ignore-scripts playwright-core@1.64.1",
        "node /opt/playwright/node_modules/playwright-core/cli.js install --with-deps --only-shell chromium",
    )
)
if modal.is_local():
    ROOT = HERE.parents[1]
    FIXTURES = ROOT / "tests" / "fixtures" / "benchmarks" / "codebase-explorer"
    image = (
        image.pip_install_from_pyproject(str(ROOT / "pyproject.toml"))
        .add_local_dir(ROOT / "daodan", f"{REMOTE_ROOT}/daodan", ignore=["**/__pycache__/**"])
        .add_local_file(FIXTURES / "scale.py", f"{REMOTE_FIXTURES}/scale.py")
        .add_local_file(FIXTURES / "view_scale.py", f"{REMOTE_FIXTURES}/view_scale.py")
        .add_local_file(HERE / "measure.js", f"{REMOTE_BENCH}/measure.js")
    )

app = modal.App("daodan-page-scale", image=image)


def _write_export(export_dir: Path) -> dict[str, Any]:
    """Generate the 80,001-entity envelope and write compact `visual.json` to `export_dir`."""
    sys.path.insert(0, REMOTE_FIXTURES)
    sys.path.insert(0, REMOTE_ROOT)
    import view_scale  # noqa: PLC0415

    started = time.perf_counter()
    data = view_scale.envelope()
    envelope_ms = round((time.perf_counter() - started) * 1000)
    raw = view_scale.served(data)
    (export_dir / "visual.json").write_bytes(raw)
    return {
        "entities": len(data["entities"]),
        "relations": len(data["relations"]),
        "flows": len(data["flows"]),
        "envelope_bytes": len(raw),
        "envelope_ms": envelope_ms,
    }


def _instrumented_routes(export_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]], int]:
    """Wrap `visual.export_routes` to time server-side `/api/view` calls and warm up JSON parsing once."""
    from daodan.core import visual  # noqa: PLC0415

    base = visual.export_routes(export_dir)
    view_calls: list[dict[str, Any]] = []
    warmup_start = time.perf_counter()
    base["/api/view"]({})
    visual_json_load_ms = round((time.perf_counter() - warmup_start) * 1000)

    def timed_view(query: dict[str, str]) -> dict[str, Any]:
        t0 = time.perf_counter()
        result = base["/api/view"](query)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        payload_bytes = len(json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        view_calls.append({
            "query": dict(query),
            "server_ms": ms,
            "bytes": payload_bytes,
            "nodes": len(result.get("nodes", [])),
            "edges": len(result.get("edges", [])),
        })
        return result

    return {**base, "/api/view": timed_view}, view_calls, visual_json_load_ms


def _run_measure(url: str) -> dict[str, Any]:
    """Execute `measure.js` against the local map server and return parsed JSON metrics."""
    env = {**os.environ, "NODE_PATH": PLAYWRIGHT_NODE_PATH}
    completed = subprocess.run(
        ["node", f"{REMOTE_BENCH}/measure.js", url],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=MEASURE_TIMEOUT_S,
        env=env,
    )
    return json.loads(completed.stdout)


@app.function(cpu=(CPU, CPU), memory=(MEMORY, MEMORY), timeout=1800)
def run() -> dict[str, Any]:
    """Serve `daodan/assets/viewer` over the 80,001-entity archive and measure all seven cases."""
    sys.path.insert(0, REMOTE_ROOT)
    from daodan.core import service_registry, visual  # noqa: PLC0415

    with tempfile.TemporaryDirectory(prefix="daodan-page-scale-") as tmp:
        export_dir = Path(tmp)
        archive = _write_export(export_dir)
        routes, view_calls, visual_json_load_ms = _instrumented_routes(export_dir)
        marks = service_registry.Marks()
        server = visual.make_server(export_dir, Path(ASSETS_DIR), port=0, routes=routes, files=visual.mark_files(marks))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_address[1]}/"
            measured = _run_measure(url)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
            marks.close()

    return {
        "machine": {"cpu": CPU, "memory_mb": MEMORY, "python": sys.version.split()[0]},
        "archive": {**archive, "visual_json_load_ms": visual_json_load_ms},
        "browser": measured.get("browser"),
        "agent": measured.get("agent"),
        "cores": measured.get("cores"),
        "viewport": measured.get("viewport"),
        "fps": measured.get("fps"),
        "cases": measured.get("cases"),
        "server_view_calls": view_calls,
    }


@app.local_entrypoint()
def main(out: str = "") -> None:
    """Run the Modal benchmark, print JSON to stdout, and optionally save to `--out`."""
    result = run.remote()
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if out:
        target = Path(out)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"{rendered}\n", encoding="utf-8")
    print(rendered)
