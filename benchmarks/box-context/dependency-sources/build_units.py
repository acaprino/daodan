"""Cold step 4, with step 3 already recorded. Run only on Modal."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys
import tempfile
import time
import tracemalloc
from unittest.mock import patch

import audit
from daodan.core import module_derive, modules, pipeline, premap, snapshot, stack_recognition, technologies


def measure(root, dest):
    dest.mkdir()
    manifest = dest / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    stack = stack_recognition.ensure(manifest)
    assert "stack-analyser" in stack["ran"], stack["gaps"]
    context = pipeline.Context(manifest, pipeline.events.Bus(), fast_scan=True)
    with patch.object(module_derive, "_read_units", wraps=module_derive._read_units) as reads:
        tracemalloc.start()
        start = time.perf_counter()
        pipeline.FindModules.run(context)
        seconds = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        passes = reads.call_count
    graph = modules.load_graph(modules.graph_name(manifest))
    facts = premap.load_record(manifest)
    tech = technologies.recorded(manifest)
    assert tech and not any(g["kind"] == "source_failed" for g in facts["gaps"]), facts["gaps"][:3]
    return dict(passes=passes, ms=round(seconds * 1000), peak_kib=peak // 1024,
                modules=len(graph["modules"]), edges=dict(Counter(e["kind"] for e in graph["edges"])),
                packages=len(facts.get("packages", [])), libraries=sum(len(m["libraries"]) for m in tech["units"]))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        for name in sys.argv[1:]:
            root, commit = audit.project(name, folder)
            runs = [measure(root, folder / f"{name}-{i}") for i in range(3)]
            fixed = [{k: v for k, v in r.items() if k not in ("ms", "peak_kib")} for r in runs]
            assert fixed[0] == fixed[1] == fixed[2], fixed
            print(json.dumps(dict(project=name, commit=commit, **fixed[0],
                                  ms=median(r["ms"] for r in runs),
                                  peak_kib=median(r["peak_kib"] for r in runs))), flush=True)
