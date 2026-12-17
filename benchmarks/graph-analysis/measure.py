"""Measure four graph operations on synthetic inputs. No build, subprocess or source execution."""
from __future__ import annotations

import gc
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time

from daodan.core import code_graph, link_types
from daodan.core.indexers import components, python


def measure(label, size, operation, repeats=5):
    operation()
    samples = []
    for _ in range(repeats):
        gc.collect()
        start = time.process_time_ns()
        result = operation()
        samples.append((time.process_time_ns() - start) / 1e6)
        del result
    print(label, size, round(statistics.median(samples), 2), flush=True)


def routes(n):
    requests = [{"key": link_types.REST.key("api", "GET", f"/items/{i}")} for i in range(n)]
    offers = [dict(r) for r in requests]

    def join():
        return link_types.join(link_types.REST, requests, offers)

    assert join() == [(request, [offer]) for request, offer in zip(requests, offers)]
    measure("REST", n, join)


def vue(root, n):
    rel = "test.vue.ts"
    sources = {"test.vue": "abcd\n" * n}
    starts = list(range(0, 5 * n, 5))
    mapping = {rel: ("test.vue", {"starts": starts, "spans": [[i, i, 4] for i in starts]})}
    body = "".join(json.dumps([rel, i + 1, 0, "any", ""]) + "\n" for i in range(n))
    path = root / "map.jsonl"

    def rewrite():
        path.write_text(body, encoding="utf-8")
        components._unbound(path, mapping, sources)

    measure("Vue", n, rewrite)
    assert path.read_text(encoding="utf-8") == body.replace(rel, "test.vue")


def methods(root, n):
    index = code_graph.Index(root)
    rel = "a.py"
    index._lines[rel] = ["class A:"] + [f"    def m{i}(self): pass" for i in range(n)]
    index.documents[rel] = [code_graph.Occurrence(i + 2, 8, i + 2, 9 + len(str(i)),
                            f"scip-python python app _ a/A#m{i}().", True, (i + 2, 4, i + 2, 23)) for i in range(n)]
    assert not python.hops(index)
    measure("Python", n, lambda: python.hops(index))


def ranges(n):
    definitions = [code_graph.Occurrence(i, 1, i, 2, str(i), True, (i, 0, i, 10)) for i in range(1, n + 1)]
    refs = [code_graph.Occurrence(i, 4, i, 5, "foo", False, None) for i in range(1, n + 1)]
    assert code_graph._enclosing(definitions + refs) == {n + i: str(i + 1) for i in range(n)}
    measure("Enclosing", n, lambda: code_graph._enclosing(definitions + refs))


if __name__ == "__main__":
    print(sys.version, code_graph.__file__, flush=True)
    with tempfile.TemporaryDirectory() as work:
        for size in (250, 500, 1000):
            routes(size)
            vue(Path(work), size)
            methods(Path(work), 2 * size)
            ranges(4 * size)
