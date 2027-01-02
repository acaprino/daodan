"""The requirements of a go.mod inside and outside a `go.work`, as the go command resolves them, in the two readers:
`premap/go.py`, over the answers of the go command, and Mercury, over the files alone.

The rules are those of Go's own conformance scripts (`cmd/go/testdata/script/work_replace*.txt`, Go 1.27.5): a go.work
replaces before a go.mod, the `replace` of each member holds for the whole workspace, a member is never replaced.
`answers` prints what the go command prints for these files, in the fields the reader takes;
`benchmarks/mercury-kiri/native/test_go_cargo.py` runs the same files with the real one in Kiri.
"""
from __future__ import annotations

import json
import posixpath
from types import SimpleNamespace

import pytest

from test_codebase_map_stack_recognition import snapshot_of

from daodan.core import modules, stack_recognition
from daodan.core.premap import go, stack_packages


def mod(name, *requires, replace=(), go="1.22"):
    """A go.mod as `go mod edit -json` prints it: each requirement `path version [indirect]`, each replacement
    `old [version] => new [version]`."""
    return {"Module": {"Path": name}, "Go": go,
            "Require": [{"Path": path, "Version": version, **({"Indirect": True} if role else {})}
                        for path, version, *role in map(str.split, requires)], "Replace": _replace(replace)}


def work(*use, replace=(), go="1.22"):
    return {"Go": go, "Use": [{"DiskPath": folder} for folder in use], "Replace": _replace(replace)}


def _replace(lines):
    sides = [[side.split() for side in line.split("=>")] for line in lines]
    return [{key: {"Path": side[0], **({"Version": side[1]} if side[1:] else {})} for key, side in zip(("Old", "New"), pair)}
            for pair in sides]


def text(doc):
    """The file itself."""
    def module(side):
        return " ".join(filter(None, (side["Path"], side.get("Version"))))

    return "\n".join([*([f"module {doc['Module']['Path']}"] if "Module" in doc else ()), f"go {doc['Go']}",
                      *(f"use {use['DiskPath']}" for use in doc.get("Use", ())),
                      *(f"require {module(one)}{' // indirect' if one.get('Indirect') else ''}" for one in doc.get("Require", ())),
                      *(f"replace {module(one['Old'])} => {module(one['New'])}" for one in doc["Replace"]), ""])


def answers(files, commands):
    """What the go command prints for each of `commands`: in workspace mode every member, or the reason it refuses them."""
    def printed(folder):
        name = files[posixpath.normpath(f"{folder}/go.mod")]
        return json.dumps({"Path": name["Module"]["Path"], "Main": True, "Dir": posixpath.normpath(f"/work/{folder}"),
                           "GoMod": posixpath.normpath(f"/work/{folder}/go.mod"), "GoVersion": name["Go"]})

    def run(command):
        folder, asked = command["cwd"], " ".join(command["argv"][1:])
        if asked == "env -json GOPROXY":
            return '{"GOPROXY": "https://proxy.golang.org,direct"}'
        if asked in ("mod edit -json", "work edit -json"):
            return json.dumps(files[posixpath.normpath(f"{folder}/go.{asked.split()[0]}")])
        if asked != "list -m -json":
            return ""
        if command["env"].get("GOWORK") == "off":
            return printed(folder)
        up = folder
        while posixpath.normpath(f"{up}/go.work") not in files:
            up = posixpath.dirname(up) or "."
        members = [posixpath.normpath(f"{up}/{use['DiskPath']}") for use in files[posixpath.normpath(f"{up}/go.work")]["Use"]]
        for member in members:
            if posixpath.normpath(f"{member}/go.mod") not in files:
                raise LookupError(f"go: cannot load module {member} listed in go.work file: open {member}/go.mod: "
                                  "no such file or directory")
        return "\n".join(map(printed, members))

    out = []
    for command in commands:
        try:
            out.append({"returncode": 0, "stdout": run(command), "stderr": "", "root": "/work"})
        except LookupError as refused:
            out.append({"returncode": 1, "stdout": "", "stderr": str(refused), "root": "/work"})
    return out


def read(files):
    context = SimpleNamespace(inventory=SimpleNamespace(files=sorted(files)))
    commands = go.commands(context)
    return go.read(context, commands, answers(files, commands))


LIB, CODEC, WIRE, FORK = (f"example.org/{name}" for name in ("lib", "codec", "wire", "wire-fork"))
# name -> the files, the edges `folder -> folder` of the modules that build from the checkout, and the requirements left to a
# registry, `folder path version [the path go.mod writes]`.
CASES = {
    "a member beside the folder of the go.work is local to the members alone": (
        {"team/go.work": work("./app", "../lib"), "team/app/go.mod": mod("example.org/app", f"{LIB} v1.2.0"),
         "lib/go.mod": mod(LIB), "other/go.mod": mod("example.org/other", f"{LIB} v1.1.0")},
        {("team/app", "lib")}, {f"other {LIB} v1.1.0"}),
    "a replacement of one member holds for the whole workspace, from the folder of its own go.mod": (
        {"go.work": work("./app", "./tools/gen"), "app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", f"{WIRE} v1.1.0"),
         "tools/gen/go.mod": mod("example.org/gen", replace=(f"{CODEC} => ../../codec", f"{WIRE} v1.1.0 => {FORK} v1.1.1")),
         "codec/go.mod": mod(CODEC), "lone/go.mod": mod("example.org/lone", f"{CODEC} v1.0.0", f"{WIRE} v1.1.0")},
        {("app", "codec")}, {f"app {FORK} v1.1.1 {WIRE}", f"lone {CODEC} v1.0.0", f"lone {WIRE} v1.1.0"}),
    "no replacement takes the place of a member": (
        {"go.work": work("./app", "./lib", "./codec", replace=(f"{LIB} v1.0.0 => ./old",)),
         "app/go.mod": mod("example.org/app", f"{LIB} v1.0.0", f"{CODEC} v1.0.0", replace=(f"{CODEC} => {FORK} v1.1.1",)),
         "lib/go.mod": mod(LIB), "codec/go.mod": mod(CODEC), "old/go.mod": mod("example.org/old")},
        {("app", "lib"), ("app", "codec")}, set()),
    "a go.work replaces before a go.mod, and the replacement of another release replaces nothing": (
        {"go.work": work("./app", replace=(f"{CODEC} => ./second",)),
         "app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", f"{WIRE} v1.2.0",
                           replace=(f"{CODEC} v1.0.0 => ../first", f"{WIRE} v1.1.0 => {FORK} v1.1.1")),
         "first/go.mod": mod("example.org/first"), "second/go.mod": mod("example.org/second")},
        {("app", "second")}, {f"app {WIRE} v1.2.0"}),
    "a module the go.work leaves out follows its own go.mod": (
        {"go.work": work("./app", "./lib", replace=(f"{WIRE} => {FORK} v1.1.1",)),
         "app/go.mod": mod("example.org/app", f"{LIB} v1.0.0"), "lib/go.mod": mod(LIB),
         "apart/go.mod": mod("example.org/apart", f"{LIB} v1.0.0", f"{WIRE} v1.1.0", f"{CODEC} v1.0.0",
                             replace=(f"{CODEC} => ../codec",)),
         "codec/go.mod": mod(CODEC)},
        {("app", "lib"), ("apart", "codec")}, {f"apart {LIB} v1.0.0", f"apart {WIRE} v1.1.0"}),
    "two workspaces hold modules of the same name": (
        {f"{side}/{rel}": doc for side in ("east", "west") for rel, doc in {
            "go.work": work("./app", "./lib"), "app/go.mod": mod("example.org/app", f"{LIB} v1.0.0"),
            "lib/go.mod": mod(LIB)}.items()} |
        {"lone/go.mod": mod("example.org/lone", f"{LIB} v1.0.0", replace=(f"{LIB} => ../west/lib",))},
        {("east/app", "east/lib"), ("west/app", "west/lib"), ("lone", "west/lib")}, set()),
    "folders of the same name hold different modules": (
        {"go.work": work("./east/app", "./west/app"),
         "east/app/go.mod": mod("example.org/east", f"{LIB} v1.0.0", replace=(f"{LIB} => ../lib",)),
         "west/app/go.mod": mod("example.org/west", f"{CODEC} v1.0.0", replace=(f"{CODEC} => ../lib",)),
         "east/lib/go.mod": mod(LIB), "west/lib/go.mod": mod(CODEC)},
        {("east/app", "east/lib"), ("west/app", "west/lib")}, set()),
    "a member the copy lacks hides no other module of the workspace": (
        {"go.work": work("./app", "./lib", "./gone"),
         "app/go.mod": mod("example.org/app", f"{LIB} v1.0.0", "example.org/gone v0.3.0"), "lib/go.mod": mod(LIB)},
        {("app", "lib")}, {"app example.org/gone v0.3.0"}),
}


def project(tmp_path, files):
    """The snapshot of `files`, with a package in each module."""
    return snapshot_of(tmp_path, {**{rel: text(doc) for rel, doc in files.items()},
                                  **{f"{posixpath.dirname(rel)}/x.go": "package x\n" for rel in files if rel.endswith("go.mod")}})


def indirect(files):
    """The same files with every requirement marked `// indirect`, the only ones Mercury declares with their role."""
    return {rel: {**doc, **({"Require": [{**one, "Indirect": True} for one in doc["Require"]]} if "Require" in doc else {})}
            for rel, doc in files.items()}


def left(packages):
    return {" ".join(filter(None, (posixpath.dirname(p["declared_in"]) or ".", p["name"], p["version"], p.get("alias"))))
            for p in packages if p["ecosystem"] == "go"}


def check(manifest, facts, files, edges, registry):
    """The facts of the go command's answers against a case, up to the module graph."""
    assert {unit["root"] for unit in facts["units"]} == {posixpath.dirname(rel) for rel in files if rel.endswith("go.mod")}
    graph = modules.sync_with_premap(manifest, facts)
    folder = {module["id"]: module["members"][0]["path"] for module in graph["modules"] if module["members"]}
    assert {(folder[e["source"]], folder[e["target"]]) for e in graph["edges"] if e["kind"] == "declares"} == edges
    assert not [gap for gap in graph["gaps"] if gap["kind"] == "dependency_unresolved"]
    # A direct requirement keeps no alias: Mercury declares the path go.mod writes beside it.
    assert left(facts.get("packages", ())) == {" ".join(line.split()[:3]) for line in registry}
    # Only a module that leaves a requirement to a registry names one.
    assert {unit["root"] for unit in facts["units"] if unit.get("registries")} == {line.split()[0] for line in registry}


@pytest.mark.parametrize("files, edges, registry", CASES.values(), ids=CASES)
def test_the_go_command_s_answers_give_the_edges_and_the_requirements_left_to_a_registry(tmp_path, files, edges, registry):
    check(project(tmp_path, files), read(files)["facts"], files, edges, registry)


@pytest.mark.parametrize("files, edges, registry", CASES.values(), ids=CASES)
def test_mercury_and_the_go_command_leave_the_same_indirect_requirements_to_a_registry(
        real_stack, tmp_path, files, edges, registry):
    files = indirect(files)
    native = read(files)["facts"]
    assert all(unit["depends_on"] == [] for unit in native["units"])  # an indirect requirement is no edge
    assert left(native.get("packages", ())) == registry
    found = stack_packages.declarations(stack_recognition.ensure(project(tmp_path, files)))
    assert left(found) == registry and all(item["group"] == "indirect" for item in found)


def test_a_workspace_the_go_command_refuses_keeps_its_cause_beside_the_modules_it_describes_alone():
    files, _, _ = CASES["a member the copy lacks hides no other module of the workspace"]
    result = read(files)
    assert {gap["path"] for gap in result["gaps"]} == {"app", "lib"}
    assert all(gap["kind"] == "model_failed" and "gone listed in go.work" in gap["detail"] for gap in result["gaps"])
    assert {(t["version"], t["declared_in"]) for t in result["facts"]["toolchains"]} >= {("1.22", "app/go.mod")}
