"""Step 9 (`daodan/security`) of a measured side: recorded on the runner, repeated here, compared with the other side.

`inputs` runs in the interpreter of the measured revision, after steps 1 to 4 and outside their clock. It calls the
product's own entry and keeps what that entry gives to `scan.report`, so the record is what the revision reads and not
what this file expects it to. `replay` gives a record to the step 9 of any revision with one frozen catalogue: nothing
is collected, installed or resolved again. `compare` says what the person would see change between two reports, and
`doubts` which of those changes speak against the second one until someone explains them.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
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
    return timed(record, engine_root, catalogue)["report"]


def timed(record, engine_root, catalogue=None):
    """`replay` with the seconds that step 9 alone took, its catalogue check included."""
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
        began = time.monotonic()
        report = scan._analyze(Path(catalogue) if catalogue else None, None, record["stack"], record["facts"])
        seconds = round(time.monotonic() - began, 3)
    if catalogue and "reason" in report:  # the product goes on without a broken edition, and finds no advisory
        raise ValueError(report["reason"])
    json.dump({"report": report, "seconds": seconds}, sys.stdout)


def edition(path):
    """What identifies a frozen catalogue, whoever copies or reorders it: of each source the state, the date, the count
    and the digest of its sorted rows. With the licence of each advisory source that its rows come from."""
    from daodan.security import catalog, sources

    found = {}
    with _at_its_date(path), catalog.edition(Path(path)) as db:
        for feed, row in sorted(catalog.status(db).items()):
            digest, came_from = hashlib.sha256(), defaultdict(int)
            query = "SELECT name, payload FROM records WHERE feed=? ORDER BY name, payload"
            for name, payload in db.execute(query, (feed,)):
                digest.update(json.dumps([name, payload]).encode() + b"\n")
                came_from[json.loads(payload)["source"] if feed in catalog.ECOSYSTEMS else feed] += 1
            kept = {k: row.get(k) for k in ("state", "etag", "checked", "updated", "count", "error")}
            rows = [{"source": k, "rows": n, **_licence(sources.SOURCES[k])} for k, n in sorted(came_from.items())]
            found[feed] = {"url": sources.FEEDS[feed], **kept, "rows_sha256": digest.hexdigest(), "from": rows}
    with Path(path).open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {
        "file_sha256": digest,
        "options": {"advisories": sorted(sources.ADVISORIES), "stale_after_seconds": catalog.STALE},
        "feeds": found,
    }


def _licence(source):
    return dict(zip(("title", "licence", "address"), source, strict=True))


ASKED = ("checked", "stale_feed", "uncomparable_advisories")  # the releases that the public advisories were asked about


def _site(site):
    """Where a package is in the project, and as what: asked for (`declared`), selected (`resolved`, `locked`),
    `installed` or `referenced` by the code."""
    position = next((site[k] for k in ("location", "key", "declared_in", "line") if site.get(k)), None)
    return {
        "role": site["kind"],
        "file": site.get("path") or site.get("root") or site.get("declared_in"),
        "position": position,
        "unit": site.get("module"),
        **{k: site[k] for k in ("direct", "group", "alias", "requirement") if k in site},
    }


def _key(row):
    """One release, or one request, of a package."""
    from daodan.core import versions

    release = row.get("version")
    try:  # one release of PyPI has many spellings
        release = release and versions.release_key(row["ecosystem"], release)
    except ValueError:
        pass
    return row["ecosystem"], row["name"], release, None if release else row.get("requirement")


def _side(report):
    """A report under keys that hold on both sides of a pair."""
    if "components" not in report:
        raise ValueError(report["reason"])
    side = {name: {} for name in ("asked", "advisories", "possible", "undecided", "cycles", "answers")}
    side["known"], side["files"] = defaultdict(list), set()
    for row in report["components"]:
        said = {k: row[k] for k in ("version", "requirement", "origin", "state") if k in row}
        kept = {**{k: row[k] for k in ("ecosystem", "name", "scope") if k in row}, **said}
        kept["sites"] = [_site(site) for site in row["evidence"]]
        side["files"].update(str(site["file"]) for site in kept["sites"])
        key = _key(row)
        side["known"][key[:2]].append((key, said))
        if row["state"] in ASKED:
            side["asked"][key] = kept
            places = [(one["file"], one["requirement"]) for one in kept["sites"] if "requirement" in one]
            if key[0] == "npm":  # a request with no operator is for that release alone (node-semver, "Ranges")
                places.append((None, row["version"]))
            side["answers"].update(dict.fromkeys(((*key[:2], *place) for place in places), row["version"]))
        if row["state"] not in ASKED[:2]:
            side["undecided"][*key, row.get("origin"), row["state"]] = kept
    for row in report["findings"]:
        records = {ident: {k: one[k] for k in ("severity", "fixed")} for ident, one in row["sources"].items()}
        found = {**side["asked"][_key(row)], "id": row["id"], "malware": row["malware"], "records": records}
        side["advisories"][*_key(row), row["id"]] = found
    for row in report["unresolved"]:
        for one in row["candidates"]:
            kept = {k: row[k] for k in ("ecosystem", "name", "requirement") if k in row}
            found = side["possible"].setdefault((*_key(row), one["id"]), {**kept, **one, "sites": []})
            found["sites"].append(_site(row["evidence"]))
    for row in report["releases"]:
        kept = {k: row[k] for k in ("purl", "version", "cycle", "eol", "newer")}
        found = side["cycles"].setdefault((row["purl"], row["version"]), {**kept, "sites": []})  # one row for each file
        found["sites"] += [_site(site) for site in row["evidence"]]
    return side


def compare(a, b):
    """The differences between two reports of one project.

    `asked`: the releases that the public advisories were asked about, so the components that can be verified.
    `advisories`: the confirmed ones, one per release once their aliases are joined. `records` counts them before.
    `possible`: those of a request that no known release answers. `undecided`: what no advisory can speak of.
    `cycles`: the releases whose series ended or has a newer one. `reclassified`: an advisory of both sides with another
    scope, other records or other places, and a possible one that the second side no longer gives to a file. `gone` has
    the files that lost it, without those where a release now answers the request.

    A row that one side alone has comes with what the other one knows of its package (`there`), with the sources other
    than the public registry that the other one gives to any release or request of it (`elsewhere`), and with the
    release that answers each of its requests there, by file (`answered`).
    What an npm tag points to is left out: each side asked the registry at another time."""
    sides = _side(a), _side(b)

    def answered(row, other):
        found = {}
        for file in {site["file"] for site in row["sites"]} if "requirement" in row else ():
            read = (None, file) if str(file) in other["files"] else ()  # no answer to a file that this side does not read
            places = [(row["ecosystem"], row["name"], place, row["requirement"]) for place in read]
            found |= {str(file): other["answers"][place] for place in places if place in other["answers"]}
        return dict(sorted(found.items()))

    def only(kind, one, other):
        for key in sorted(one[kind].keys() - other[kind].keys(), key=str):
            row, known = one[kind][key], other["known"].get(key[:2], ())
            yield {
                **row,
                "there": [said for _, said in known],
                "elsewhere": sorted({said["origin"] for _, said in known if "origin" in said}),
                "answered": answered(row, other),
            }

    def both(kind, one, other):
        for key in sorted(one[kind].keys() & other[kind].keys(), key=str):
            row, now = one[kind][key], other[kind][key]
            files = [{str(site["file"]) for site in found["sites"]} for found in (row, now)]
            gone = sorted(files[0] - files[1] - answered(row, other).keys())
            if (changed := _changed(row, now)) and (gone or kind == "advisories"):
                names = ("ecosystem", "name", "purl", "version", "requirement", "id")
                yield {**{k: now[k] for k in names if k in now}, **changed, "gone": gone}

    found = {"records": [sum(len(row["records"]) for row in side["advisories"].values()) for side in sides]}
    for kind in ("asked", "advisories", "possible", "undecided", "cycles"):
        lost, added = list(only(kind, *sides)), list(only(kind, *sides[::-1]))
        found[kind] = {"sides": [len(side[kind]) for side in sides], "lost": lost, "added": added}
    for kind in ("advisories", "possible", "cycles"):
        found[kind]["reclassified"] = list(both(kind, *sides))
    gaps = [report["gaps"] for report in (a, b)]
    kinds = sorted({*gaps[0], *gaps[1]})
    found["gaps"] = {k: two for k in kinds if (two := [one.get(k, 0) for one in gaps])[0] != two[1]}
    return found


def _changed(old, new):
    places = [{(one["role"], one["file"], one["unit"]): one for one in row["sites"]} for row in (old, new)]
    found = {
        "scope": [row.get("scope") for row in (old, new)],
        "records": [row.get("records", {}) for row in (old, new)],
        "sites": [[one[key] for key in one if key not in other] for one, other in (places, places[::-1])],
    }
    same = found["scope"][0] == found["scope"][1] and found["records"][0] == found["records"][1]
    return None if same and not any(found["sites"]) else found


def doubts(delta):
    """The rows of `compare` that speak against the second side until a person shows, on the published ranges and on the
    release that the project really selects, that the first side was wrong: the possible false negatives, then the
    packages of another source that are now compared with the public advisories."""
    for row in delta["advisories"]["lost"]:
        yield "advisory lost", row
    for row in delta["asked"]["lost"]:
        yield "release no longer asked about", row
    for row in delta["possible"]["lost"]:
        if any(str(site["file"]) not in row["answered"] for site in row["sites"]):
            yield "possible advisory lost and its request not answered", row
    stay = (("advisories", "advisory"), ("possible", "possible advisory"), ("cycles", "ended or outdated release"))
    for kind, what in stay:
        for row in delta[kind]["reclassified"]:  # fixed in the other files, it would still be in this one
            if row["gone"]:
                yield f"{what} no longer given to a file", row
    for row in delta["advisories"]["reclassified"]:
        if row["records"][0] != row["records"][1]:
            yield "advisory with another severity, fixed release or record", row
    for row in delta["cycles"]["lost"]:  # those of Node and Python come from the toolchains, and are in no other list
        yield "ended or outdated release lost", row
    for kind in ("asked", "possible"):
        for row in delta[kind]["added"]:
            if row["elsewhere"]:
                yield "package of another source taken for the public one", row


if __name__ == "__main__":
    _again(*sys.argv[1:])
