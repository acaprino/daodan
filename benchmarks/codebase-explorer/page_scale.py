"""Page speed benchmark: 80,001 entities in the archive, 300 nodes in the first graph (`T2.D.11`).

Serves the committed map assets (`daodan/assets/viewer`) with the real production server (`visual.make_server` and
`visual.export_routes`) over `view_scale.envelope()`, runs headless Chromium via `measure.js` across eight cases, and
reports view preparation, ELK layout, first usable paint, 20-selection latency, JS heap, and DOM nodes separately.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "fixtures" / "benchmarks" / "codebase-explorer")]
MEASURE_TIMEOUT_S = 600


def _write_export(export_dir: Path) -> dict[str, Any]:
    """Generate the 80,001-entity envelope and write compact `visual.json` to `export_dir`."""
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
    completed = subprocess.run(
        ["node", str(HERE / "measure.js"), url],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=MEASURE_TIMEOUT_S,
    )
    return json.loads(completed.stdout)


def run() -> dict[str, Any]:
    """Serve `daodan/assets/viewer` over the 80,001-entity archive and measure all eight cases."""
    from daodan.core import service_registry, visual  # noqa: PLC0415

    with tempfile.TemporaryDirectory(prefix="daodan-page-scale-") as tmp:
        export_dir = Path(tmp)
        archive = _write_export(export_dir)
        routes, view_calls, visual_json_load_ms = _instrumented_routes(export_dir)
        marks = service_registry.Marks()
        server = visual.make_server(export_dir, ROOT / "daodan" / "assets" / "viewer", port=0, routes=routes,
                                    files=visual.mark_files(marks))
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
        "machine": {"python": sys.version.split()[0]},
        "archive": {**archive, "visual_json_load_ms": visual_json_load_ms},
        "browser": measured.get("browser"),
        "agent": measured.get("agent"),
        "cores": measured.get("cores"),
        "viewport": measured.get("viewport"),
        "fps": measured.get("fps"),
        "cases": measured.get("cases"),
        "server_view_calls": view_calls,
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
