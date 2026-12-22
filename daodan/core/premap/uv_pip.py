"""Source: uv's resolution of a unit's requirements files, `uv pip compile`, in Daodan's container.

For each unit the `requirements` source states (its `config.requirements`), `commands` describes, in the unit's
folder, `uv pip compile --universal --no-header --emit-index-annotation` of each `.txt` file no other of them includes
or constrains, one at a time (a project's files may pin apart: a `tests-min.txt` beside a `dev.txt`): uv resolves it as pip would install
it, for every platform, with the registries open, and writes nothing in the project. A local project a file names
(`-e .`) has its metadata built there, in the container, never on the host. `read` gives one `package_graphs` entry
per file (`ecosystem` `pypi`, its path): the file's node (it as `manifest`), a node per resolved package, an edge
to each package from those uv says it is required `via`, and from the file to those it requires. The file's
`package_origins` are uv's answer too: the index it says each package is `from`, or the URL it was taken from. uv asks an
extra index first and stops at the first index that has the package, so one it takes from PyPI is in no other index
(docs.astral.sh/uv/concepts/indexes). A file included has its own packages' alone. A resolution that fails is a
`model_failed` gap with uv's words.

uv's output is a requirements file: its requirement lines are read with pip's parser (`requirements.read`); the
`# via` and `# from` lines under each are uv's annotations, comments pip's grammar does not read, so their words are
taken as uv writes them (`via a`, or `via` and one parent per line; `-r file` and `-c file` are the unit's own files;
`from` and an index's URL).
"""
from __future__ import annotations

import posixpath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.build_units import normalize_pypi_name
from daodan.core.premap import requirements
from daodan.core.premap.origins import source, stated, whole

NAME, VERSION, RANK = "uv-pip", "0.11.28", "model"  # uv at the pre-map's pin (`premap.uv`)
CACHE_KEYS = ("uv-pip-markers-and-requirement-sites-v3", "uv-pip-package-origins-v1")
COMPILE = ["uv", "pip", "compile", "--universal", "--no-header", "--quiet", "--emit-index-annotation"]
ENV = {"UV_NO_PROGRESS": "1", "UV_PYTHON_DOWNLOADS": "never"}


def _roots(members: list[str], text) -> list[str]:
    """The `.txt` files of a unit that no other of its files includes (`-r`) and no other `.txt` constrains (`-c`):
    what pip is given. A `.in` is pip-compile's input: the lock compiled from one that includes a file (`-r docs.txt`)
    holds that file's packages; one it constrains (pip-tools' layered `-c requirements.txt`) is still given to pip."""
    named = set()
    for rel in members:
        found = requirements._parse(text(rel) or "")
        named |= {posixpath.normpath(posixpath.join(posixpath.dirname(rel), name))
                  for name in found["includes"] + (found["constraints"] if rel.endswith(".txt") else [])}
    return [rel for rel in members if rel not in named and rel.endswith(".txt")]


def commands(context: FactContext) -> list[NativeCommand] | None:
    stated = (getattr(context, "stated", None) or {}).get("units") or ()
    # a `.in` the snapshot does not hold is read from disk, as the `requirements` source reads it; it states the gaps
    text = lambda rel: (context.inventory.text(rel) if rel in context.inventory.headers  # noqa: E731
                        else requirements._read_in(context, rel, []))
    return [{"tool": NAME, "argv": [*COMPILE, posixpath.relpath(rel, unit["root"])], "cwd": unit["root"], "env": ENV,
             "phase": "execute"}
            for unit in stated for rel in _roots((unit.get("config") or {}).get("requirements") or [], text)] or None


def _graph(text: str, manifest: str, *, cwd=".", root=None, members=()) -> list[dict]:
    """The nodes of uv's compiled output: the file first, then each named package, with the edges its `via` lines
    give: from the parent to the package (`-r file`: the file); a `-c file` constrains and requires nothing. `origin`
    is where uv took the package from."""
    every = requirements.read(text).requirements  # an unnamed line (`-e .`, a path) bounds the `via` lines too
    found = [req for req in every if req.name]
    lines = text.splitlines()
    index = {}
    for number, req in enumerate(found, start=1):
        index.setdefault(normalize_pypi_name(req.name), []).append(number)
    starts = sorted(req.line_number for req in every)
    nodes = [{"name": posixpath.basename(posixpath.dirname(manifest)) or ".", "version": None, "manifest": manifest,
              "dependencies": []}]
    nodes += [{"name": req.name, "version": next((s.version for s in req.specifier or ()), None), "dependencies": [],
               **({"marker": str(req.marker)} if req.marker else {}),
               **({"origin": source(req.link.url)} if req.link else {})}
              for req in found]
    for number, req in enumerate(found, start=1):
        start = req.line_number  # the `via` comments follow the requirement's line, up to the next requirement
        end = next((line - 1 for line in starts if line > start), len(lines))
        for line in lines[start:end]:
            said = line.strip().removeprefix("#").strip()
            word, _, rest = said.partition(" ")
            if word == "from" and rest:
                nodes[number]["origin"] = source(rest.strip())
                continue
            said = rest.strip() if word == "via" else said  # `via` only as a word: a parent may be `viam-sdk`
            for parent in filter(None, (part.strip() for part in said.split(","))):
                if parent.startswith("-c "):
                    continue
                if parent.startswith("-r "):
                    # The graph belongs to the compiled file. The request can live in an include.
                    site = posixpath.normpath(posixpath.join(cwd, parent[3:].strip()))
                    if root and posixpath.isabs(site):
                        site = posixpath.relpath(site, root)
                    sites = nodes[number].setdefault("requested_in", [])
                    if (site == manifest or site in members) and site not in sites:
                        sites.append(site)
                    parents = [0]
                else:
                    parents = index.get(normalize_pypi_name(parent.split()[0].split("[")[0]), [])
                if len(parents) > 1:
                    # A universal resolution can split a package by platform. The via annotation gives only its
                    # name. Use pip's marker when it identifies a single variant, never the last one by file order.
                    parents = [i for i in parents if found[i - 1].marker == req.marker]
                if len(parents) == 1:
                    nodes[parents[0]]["dependencies"].append({"to": number})
    for node in nodes:
        node["dependencies"] = [{"to": to} for to in sorted({edge["to"] for edge in node["dependencies"]})]
    return nodes


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    graphs, gaps, origins = [], [], []
    members = {}
    for unit in (getattr(context, "stated", None) or {}).get("units", ()):
        members.setdefault(unit["root"], set()).update((unit.get("config") or {}).get("requirements", ()))
    for command, result in zip(commands, results):
        if result["returncode"] != 0:
            gaps.append({"kind": "model_failed", "path": command["cwd"], "detail": "uv pip compile: "
                         + quoted(result.get("stderr"))[-400:]})
            continue
        rel = posixpath.normpath(posixpath.join(command["cwd"], command["argv"][-1]))
        nodes = _graph(result["stdout"], rel, cwd=command["cwd"], root=result.get("root"),
                       members=members.get(command["cwd"], ()))
        graphs.append({"ecosystem": "pypi", "path": rel, "nodes": nodes})
        given = {rel: []}
        for node in nodes[1:]:
            pair = normalize_pypi_name(node["name"]), node.pop("origin", None)
            for site in {rel, *node.get("requested_in", ())}:
                given.setdefault(site, []).append(pair)
        given[rel] = whole("pypi", given[rel])
        origins += [row for site, pairs in sorted(given.items()) for row in stated("pypi", site, pairs)]
    return {"facts": {key: rows for key, rows in (("package_graphs", graphs), ("package_origins", origins)) if rows},
            "gaps": gaps}
