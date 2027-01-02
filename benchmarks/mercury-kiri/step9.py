"""Step 9 (`daodan/security`) of a measured side: recorded on the runner, repeated here.

`inputs` runs in the interpreter of the measured revision, after steps 1 to 4 and outside their clock. It calls the
product's own entry and keeps what that entry gives to `scan.report`, so the record is what the revision reads and not
what this file expects it to. `replay` gives a record to the step 9 of any revision with one frozen catalogue: nothing
is collected, installed or resolved again.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from contextlib import contextmanager, nullcontext
from pathlib import Path
from types import SimpleNamespace


def _fields(*names, **nested):
    return dict.fromkeys(names) | nested


# What step 9 reads of each fact, in both revisions of a pair; None is the whole value. What a container runs, the
# settings of a unit and the words of a gap stay out of a public log. `inputs` proves on each project that the report
# does not need them.
GAP = _fields("kind", "source", "path", "file", "language")
IMAGE = _fields("name", "image", "image_line", "declared_in", "source_path")
STACK = _fields("inputs_digest", gaps=GAP, modules=_fields("id", "libraries", "resolved_libraries"))
FACTS = _fields(
    "inputs_digest",
    "packages",
    "package_graphs",
    "package_origins",
    "lockfiles",
    "node_lockfiles",
    "node_declarations",
    "node_installations",
    "workspace",
    excluded=_fields("path", "why"),
    gaps=GAP,
    toolchains=_fields("tool", "version", "declared_in", "root", "sources"),
    services=IMAGE,
    configured_services=IMAGE,
    docker_builds=_fields(
        "dockerfile",
        stages=_fields(
            "name", "base", "base_stage", "line", "unmatched", commands=_fields("from", "line", mounts=_fields("from"))
        ),
    ),
    units=_fields(
        "name",
        "kind",
        "root",
        "manifest",
        "sources",
        "source_roots",
        config=_fields("requirements", "setup_requirements", "wheel_requirements"),
    ),
)
# A URL can stand anywhere in the text of a requirement, which has no grammar common to the ecosystems.
CREDENTIALS = re.compile(r'(?<=://)[^/\s@"]+@')


def _cut(value, fields):
    if fields is None:
        return value
    if isinstance(value, list):
        return [_cut(row, fields) for row in value]
    return {name: _cut(value[name], inner) for name, inner in fields.items() if name in value}


def _plain(value):
    """As JSON gives it back, with no credentials in a URL."""
    return json.loads(CREDENTIALS.sub("", json.dumps(value)))


def inputs(manifest):
    from daodan.security import scan

    product, given, whole = scan.report, {}, []

    def report(path, stack, facts, environment=None, *, references=()):
        given.update(stack=stack, facts=facts, environment=environment, references=list(references))
        answer = product(None, stack, facts, environment, references=references)
        whole.append(_plain(answer))
        return answer

    scan.report = report
    try:
        answer = scan.snapshot(Path(manifest))
    finally:
        scan.report = product
    if not whole:
        raise ValueError(answer["reason"])
    given = _plain({**given, "stack": _cut(given["stack"], STACK), "facts": _cut(given["facts"], FACTS)})
    if (
        _plain(product(None, given["stack"], given["facts"], given["environment"], references=given["references"]))
        != whole[0]
    ):
        raise ValueError("the record does not give the report of the evidence it comes from")
    return {**given, "missing": "installed_evidence_unavailable" in answer["gaps"]}


def replay(record, engine_root, catalogue=None):
    """The report of a record from the step 9 of the checkout `engine_root`, in an interpreter of its own."""
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), str(engine_root)]
    run = subprocess.run(
        [*command, *([str(catalogue)] if catalogue else [])],
        input=json.dumps(record),
        capture_output=True,
        encoding="utf-8",
        timeout=900,
    )
    if run.returncode:
        raise RuntimeError(run.stderr[-2000:])
    return json.loads(run.stdout)


@contextmanager
def _at_its_date(catalogue):
    """A frozen edition answers at its own date. A day later the product would call every source stale, and the two
    sides of a pair repeated on two days would differ for that alone."""
    from daodan.security import catalog

    with catalog.connect(Path(catalogue)) as db:
        [date] = db.execute("SELECT max(checked) FROM feeds").fetchone()
    clock = catalog.time
    catalog.time = SimpleNamespace(time=lambda: date or clock.time())
    try:
        yield
    finally:
        catalog.time = clock


def _again(engine_root, catalogue=None):
    sys.path.insert(0, str(engine_root))
    from daodan.core import engine_pass
    from daodan.security import scan

    record = json.load(sys.stdin)
    engine_pass.indexed_dependencies = lambda manifest: tuple(
        record[k] for k in ("environment", "references", "missing")
    )
    with _at_its_date(catalogue) if catalogue else nullcontext():
        report = scan._analyze(Path(catalogue) if catalogue else None, None, record["stack"], record["facts"])
    if catalogue and "reason" in report:  # the product goes on without a broken edition, and finds no advisory
        raise ValueError(report["reason"])
    json.dump(report, sys.stdout)


if __name__ == "__main__":
    _again(*sys.argv[1:])
