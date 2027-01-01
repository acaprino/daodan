"""Cold step 4 in the historical worker, with step 3 already recorded.

`--phases` adds, for each wrapped function, the highest traced memory above what was allocated when it was entered
(`tracemalloc.reset_peak` around each call, the inner peak folded into the caller's)."""
from __future__ import annotations

from collections import Counter
from contextlib import ExitStack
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


PHASES = [(stack_recognition, "fresh"), (stack_recognition, "_inputs"), (pipeline.FindModules, "ensure_premap"), (premap, "derive"),
          (module_derive, "_read_units"), (modules, "ensure_structure"), (technologies, "ensure"),
          (technologies, "state"), (technologies, "derive"), (technologies, "_inputs")]


def phases():
    """Patches recording each phase's peak above its entry, in KiB; the measure's own peak is kept across resets."""
    found, stack, highest = {}, [], [0]

    def wrap(name, function):
        def wrapper(*args, **kwargs):
            entered, peak = tracemalloc.get_traced_memory()
            highest[0] = max(highest[0], peak)
            if stack:
                stack[-1] = max(stack[-1], peak)
            stack.append(0)
            tracemalloc.reset_peak()
            try:
                return function(*args, **kwargs)
            finally:
                inner = max(stack.pop(), tracemalloc.get_traced_memory()[1])
                highest[0] = max(highest[0], inner)
                found[name] = max(found.get(name, 0), (inner - entered) // 1024)
                if stack:
                    stack[-1] = max(stack[-1], inner)
                tracemalloc.reset_peak()
        return wrapper

    patches = [patch.object(module, name, wrap(f"{module.__name__.rsplit('.', 1)[-1]}.{name}", getattr(module, name)))
               for module, name in PHASES]
    return found, patches, highest


def measure(root, dest, profile=False):
    dest.mkdir()
    manifest = dest / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    stack = stack_recognition.ensure(manifest)
    assert "stack-analyser" in stack["ran"], stack["gaps"]
    context = pipeline.Context(manifest, pipeline.events.Bus(), fast_scan=True)
    found, patches, highest = phases() if profile else ({}, [], [0])
    with ExitStack() as stack_ctx:
        for patcher in patches:
            stack_ctx.enter_context(patcher)
        reads = stack_ctx.enter_context(patch.object(module_derive, "_read_units", wraps=module_derive._read_units))
        tracemalloc.start()
        try:
            start = time.perf_counter()
            pipeline.FindModules.run(context)
            seconds = time.perf_counter() - start
            peak = max(highest[0], tracemalloc.get_traced_memory()[1])
        finally:
            tracemalloc.stop()
        passes = reads.call_count
    graph = modules.load_graph(modules.graph_name(manifest))
    facts = premap.load_record(manifest)
    tech = technologies.recorded(manifest)
    assert tech and not any(g["kind"] == "source_failed" for g in facts["gaps"]), facts["gaps"][:3]
    return dict(passes=passes, ms=round(seconds * 1000), peak_kib=peak // 1024,
                modules=len(graph["modules"]), edges=dict(Counter(e["kind"] for e in graph["edges"])),
                packages=len(facts.get("packages", [])), libraries=sum(len(m["libraries"]) for m in tech["units"]),
                **({"phases_kib": found} if profile else {}))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        profile = "--phases" in sys.argv
        for name in [a for a in sys.argv[1:] if a != "--phases"]:
            root, commit = audit.project(name, folder)
            runs = [measure(root, folder / f"{name}-{i}", profile) for i in range(3)]
            fixed = [{k: v for k, v in r.items() if k not in ("ms", "peak_kib", "phases_kib")} for r in runs]
            assert fixed[0] == fixed[1] == fixed[2], fixed
            print(json.dumps(dict(project=name, commit=commit, **fixed[0],
                                  ms=median(r["ms"] for r in runs),
                                  peak_kib=median(r["peak_kib"] for r in runs),
                                  **({"phases_kib": [r["phases_kib"] for r in runs]} if profile else {}))), flush=True)
