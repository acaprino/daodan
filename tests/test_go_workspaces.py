"""The requirements of a go.mod inside and outside a `go.work`, as the go command resolves them, in the two readers:
`premap/go.py`, over the answers of the go command, and Mercury, over the files alone.

The rules are those of Go's own conformance scripts (`cmd/go/testdata/script/work_replace*.txt`, Go 1.27.5): a go.work
replaces before a go.mod, the `replace` of each member holds for the whole workspace, a member is never replaced, and a
workspace whose members replace one module differently is refused: for that module each member follows its own go.mod.
`answers` prints what the go command prints for these files, in the fields the reader takes;
`benchmarks/mercury-kiri/native/test_go_cargo.py` runs the same files with the real one in Kiri.
"""
from __future__ import annotations

import json
import posixpath
from types import SimpleNamespace

import pytest

from test_codebase_map_stack_recognition import snapshot_of

from daodan.core import modules, premap, stack_recognition, technologies
from daodan.core.premap import go, stack_packages


def mod(name, *requires, replace=(), go="1.22"):
    """A go.mod as `go mod edit -json` prints it: each requirement `path version [indirect]`, each replacement
    `old [version] => new [version]`."""
    return {"Module": {"Path": name}, "Go": go,
            "Require": [{"Path": path, "Version": version, **({"Indirect": True} if role else {})}
                        for path, version, *role in map(str.split, requires)], "Replace": _replace(replace)}


UNNAMED = "error reading go.mod: missing module declaration"  # `mod edit -json` reads such a file, and prints an empty path
MODULES, PACKAGES = "list -m -json", "list -e -json ./..."  # what the reader asks of a workspace, in Go's order of refusal


def work(*use, replace=(), go="1.22", refused=None):
    """`refused`: the first of the two commands that fails in this workspace, and a part of the cause Go gives. The second
    loads the modules the members ask for, so it fails whenever the first one does."""
    return {"Go": go, "Use": [{"DiskPath": folder} for folder in use], "Replace": _replace(replace), "Refused": refused}


def _replace(lines):
    sides = [[side.split() for side in line.split("=>")] for line in lines]
    return [{key: {"Path": side[0], **({"Version": side[1]} if side[1:] else {})} for key, side in zip(("Old", "New"), pair)}
            for pair in sides]


def text(doc):
    """The file itself."""
    def module(side):
        return " ".join(filter(None, (side["Path"], side.get("Version"))))

    return "\n".join([*([f"module {doc['Module']['Path']}"] if doc.get("Module", {}).get("Path") else ()), f"go {doc['Go']}",
                      *(f"use {use['DiskPath']}" for use in doc.get("Use", ())),
                      *(f"require {module(one)}{' // indirect' if one.get('Indirect') else ''}" for one in doc.get("Require", ())),
                      *(f"tool {one['Path']}" for one in doc.get("Tool", ())),
                      *(f"replace {module(one['Old'])} => {module(one['New'])}" for one in doc["Replace"]), ""])


def answers(files, commands):
    """What the go command prints for each of `commands`: in workspace mode every member, or the reason it refuses them."""
    def printed(folder):
        name = files[posixpath.normpath(f"{folder}/go.mod")]
        if not name["Module"]["Path"]:
            raise LookupError(f"go: {UNNAMED}")
        return json.dumps({"Path": name["Module"]["Path"], "Main": True, "Dir": posixpath.normpath(f"/work/{folder}"),
                           "GoMod": posixpath.normpath(f"/work/{folder}/go.mod"), "GoVersion": name["Go"]})

    def run(command):
        folder, asked = command["cwd"], " ".join(command["argv"][1:])
        if asked == "env -json GOPROXY":
            return '{"GOPROXY": "https://proxy.golang.org,direct"}'
        if asked in ("mod edit -json", "work edit -json"):
            return json.dumps(files[posixpath.normpath(f"{folder}/go.{asked.split()[0]}")])
        if command["env"].get("GOWORK") == "off":
            return printed(folder) if asked == MODULES else ""
        up = folder
        while posixpath.normpath(f"{up}/go.work") not in files:
            up = posixpath.dirname(up) or "."
        doc = files[posixpath.normpath(f"{up}/go.work")]
        if doc["Refused"] and asked in (doc["Refused"][0], PACKAGES):
            raise LookupError(f"go: {doc['Refused'][1]}")
        return "\n".join(printed(posixpath.normpath(f"{up}/{use['DiskPath']}")) for use in doc["Use"]) if asked == MODULES else ""

    out = []
    for command in commands:
        try:
            out.append({"returncode": 0, "stdout": run(command), "stderr": "", "root": "/work"})
        except LookupError as refused:
            out.append({"returncode": 1, "stdout": "", "stderr": str(refused), "root": "/work"})
    return out


def read(files, cgo=(), unread=()):
    """The reader's answer. `cgo`: the folders of the modules with a package in C too. `unread`: those whose go.mod Go cannot read."""
    context = SimpleNamespace(inventory=SimpleNamespace(files=sorted(files)))
    commands = go.commands(context)
    results = answers(files, commands)
    for command, result in zip(commands, results):
        if command["cwd"] in unread:
            result.update(returncode=1, stdout="", stderr="go: errors parsing go.mod")
        if command["cwd"] in cgo and " ".join(command["argv"][1:]) == PACKAGES:
            result["stdout"] = json.dumps({"ImportPath": files[f"{command['cwd']}/go.mod"]["Module"]["Path"], "Name": "x",
                                           "Dir": f"/work/{command['cwd']}", "CgoFiles": ["x.go"], "CFiles": ["x.c"]})
    return go.read(context, commands, results)


LIB, CODEC, WIRE, FORK = (f"example.org/{name}" for name in ("lib", "codec", "wire", "wire-fork"))
FIRST, SECOND = (f"example.org/fork-{name}" for name in ("a v1.0.1", "b v1.0.2"))
# name -> the files, the edges `folder -> folder` of the modules that build from the checkout, and the requirements left to a
# registry, `folder path version [the path go.mod writes, where a fork takes its place]`.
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
        {"go.work": work("./app", "./lib", "./gone", refused=(MODULES, "gone listed in go.work file")),
         "app/go.mod": mod("example.org/app", f"{LIB} v1.0.0", "example.org/gone v0.3.0"), "lib/go.mod": mod(LIB)},
        {("app", "lib")}, {"app example.org/gone v0.3.0"}),
    "for a module that two members replace on one line each follows its own go.mod, and the others stay": (  # `makeMainModules`
        {"go.work": work("./app", "./gen", "./lib", refused=(MODULES, f"conflicting replacements for {CODEC}")),
         "app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", f"{WIRE} v1.1.0", f"{LIB} v0.0.0",
                           replace=(f"{CODEC} => ../first", f"{WIRE} => {FIRST}")),
         "gen/go.mod": mod("example.org/gen", f"{CODEC} v1.0.0", f"{WIRE} v1.1.0",
                           replace=(f"{CODEC} => ../second", f"{WIRE} => {SECOND}")),
         "lib/go.mod": mod(LIB), "first/go.mod": mod(CODEC), "second/go.mod": mod(CODEC)},
        {("app", "first"), ("gen", "second"), ("app", "lib")}, {f"app {FIRST} {WIRE}", f"gen {SECOND} {WIRE}"}),
    "so it does where the line for the release asked differs from the general one of an earlier member": (  # `replacementFrom`
        {"go.work": work("./app", "./gen", refused=(PACKAGES, f"conflicting replacements found for {CODEC}@v1.0.0")),
         "app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", f"{WIRE} v1.1.0",
                           replace=(f"{CODEC} => ../first", f"{WIRE} => {FIRST}")),
         "gen/go.mod": mod("example.org/gen", replace=(f"{CODEC} v1.0.0 => ../second", f"{WIRE} v1.1.0 => {SECOND}")),
         "first/go.mod": mod(CODEC), "second/go.mod": mod(CODEC)},
        {("app", "first")}, {f"app {FIRST} {WIRE}"}),
    "members that agree, and those the go.work decides for, are no conflict": (
        {"go.work": work("./app", "./tools/gen", "./lib", replace=(f"{CODEC} => ./third",)),
         "app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", f"{WIRE} v1.1.0", f"{LIB} v1.0.0", "example.org/core v1.0.0",
                           replace=(f"{CODEC} => ../first", f"{WIRE} => {FIRST}", "example.org/core => ../core")),
         "tools/gen/go.mod": mod("example.org/gen", replace=(f"{CODEC} => {FORK} v1.1.1", f"{WIRE} v1.1.0 => {FIRST}",
                                                             "example.org/core => ../../core")),
         "lib/go.mod": mod(LIB, "example.org/core v1.0.0"), "third/go.mod": mod(CODEC), "core/go.mod": mod("example.org/core")},
        {("app", "third"), ("app", "lib"), ("app", "core"), ("lib", "core")}, {f"app {FIRST} {WIRE}"}),
    "the line of the last member holds, also for the release an earlier one names": (
        {"go.work": work("./app", "./gen"),
         "app/go.mod": mod("example.org/app", f"{WIRE} v1.1.0", replace=(f"{WIRE} v1.1.0 => {FIRST}",)),
         "gen/go.mod": mod("example.org/gen", replace=(f"{WIRE} => {SECOND}",))},
        set(), {f"app {SECOND} {WIRE}"}),
    "in one go.mod the line for the release asked goes before the general one": (
        {"app/go.mod": mod("example.org/app", f"{WIRE} v1.1.0", f"{CODEC} v1.0.0",
                           replace=(f"{WIRE} => {SECOND}", f"{WIRE} v1.1.0 => {FIRST}"))},
        set(), {f"app {FIRST} {WIRE}", f"app {CODEC} v1.0.0"}),
    "a go.mod without a module line is nothing that a module asks for, and the others keep their edges": (
        {"app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", f"{WIRE} v1.1.0", replace=(f"{CODEC} => ../codec",)),
         "codec/go.mod": mod(CODEC), "codec/testdata/go.mod": mod("")},
        {("app", "codec")}, {f"app {WIRE} v1.1.0"}),
}


def project(tmp_path, files):
    """The snapshot of `files`, with a package in each module."""
    return snapshot_of(tmp_path, {**{rel: text(doc) for rel, doc in files.items()},
                                  **{f"{posixpath.dirname(rel)}/x.go": "package x\n" for rel in files if rel.endswith("go.mod")}})


def indirect(files):
    """The same files with every requirement marked `// indirect`."""
    return {rel: {**doc, **({"Require": [{**one, "Indirect": True} for one in doc["Require"]]} if "Require" in doc else {})}
            for rel, doc in files.items()}


def left(packages):
    rows = [" ".join(filter(None, (posixpath.dirname(p["declared_in"]) or ".", p["name"], p["version"], p.get("alias"))))
            for p in packages if p["ecosystem"] == "go"]
    assert len(rows) == len(set(rows))
    return set(rows)


def unnamed(files):
    """The folders whose go.mod has no `module` line."""
    return {posixpath.dirname(rel) for rel, doc in files.items() if "Module" in doc and not doc["Module"]["Path"]}


def refused(files):
    """The modules of each go.work that Go refuses, with the cause."""
    return {folder: doc["Refused"][1] for doc in files.values() if doc.get("Refused") for use in doc["Use"]
            for folder in [posixpath.normpath(use["DiskPath"])] if f"{folder}/go.mod" in files}


def check(manifest, record, files, edges, registry):
    """A pre-map of the go command's answers against a case, up to the module graph."""
    assert {unit["root"] for unit in record["units"]} == {posixpath.dirname(rel) for rel in files if rel.endswith("go.mod")} - unnamed(files)
    assert {gap["path"] for gap in record["gaps"] if gap["kind"] == "model_failed"} == refused(files).keys() | unnamed(files)
    graph = modules.sync_with_premap(manifest, record)
    folder = {module["id"]: module["members"][0]["path"] for module in graph["modules"] if module["members"]}
    assert {(folder[e["source"]], folder[e["target"]]) for e in graph["edges"] if e["kind"] == "declares"} == edges
    assert not [gap for gap in graph["gaps"] if gap["kind"] == "dependency_unresolved"]
    assert left(record.get("packages", ())) == registry
    # Only a module that leaves a requirement to a registry names one. None of the cases builds a local module that has some.
    assert {unit["root"] for unit in record["units"] if unit.get("registries")} == {line.split()[0] for line in registry}


@pytest.mark.parametrize("files, edges, registry", CASES.values(), ids=CASES)
def test_the_go_command_s_answers_give_the_edges_and_the_requirements_left_to_a_registry(tmp_path, files, edges, registry):
    result = read(files)
    check(project(tmp_path, files), {**result["facts"], "gaps": result["gaps"]}, files, edges, registry)


@pytest.mark.parametrize("files, _, registry", CASES.values(), ids=CASES)
def test_mercury_alone_and_with_the_go_command_leaves_the_same_requirements_to_a_registry(
        real_stack, tmp_path, files, _, registry):
    """The files as they are written, and beside them the same ones with every requirement `// indirect`."""
    files = {f"{role}/{rel}": doc for role, docs in (("direct", files), ("indirect", indirect(files))) for rel, doc in docs.items()}
    manifest = project(tmp_path, files)
    alone = stack_packages.declarations(stack_recognition.ensure(manifest))
    record = premap.write(manifest, sources=(go, stack_packages), runner=lambda commands, **_: answers(files, commands))
    for packages in (alone, record.get("packages", ())):
        assert left(packages) == {f"{role}/{line}" for role in ("direct", "indirect") for line in registry}
        assert all(p["declared_in"].startswith(f"{p.get('group', 'direct')}/") for p in packages)
    assert all(unit["depends_on"] == [] for unit in record["units"] if unit["root"].startswith("indirect/"))  # no edge


def test_the_module_of_a_tool_line_is_asked_for_also_where_its_requirement_is_indirect(real_stack, tmp_path):
    """`go get -tool` marks that requirement so. The module of a program is the one with the longest path that holds the program's."""
    files = {"app/go.mod": {**mod("example.org/app", *(f"{name} v1.0.0 indirect" for name in (LIB, f"{LIB}/cmd/gen", WIRE, CODEC)),
                                  replace=(f"{WIRE} => ../wire",), go="1.24"),
                            "Tool": [{"Path": f"{LIB}/cmd/gen"}, {"Path": f"{WIRE}/cmd/wire"}]}, "wire/go.mod": mod(WIRE)}
    manifest = project(tmp_path, files)
    alone = stack_packages.declarations(stack_recognition.ensure(manifest))
    record = premap.write(manifest, sources=(go, stack_packages), runner=lambda commands, **_: answers(files, commands))
    for packages in (alone, record["packages"]):
        assert {p["name"]: p.get("group") for p in packages} == {f"{LIB}/cmd/gen": None, LIB: "indirect", CODEC: "indirect"}
    assert {unit["root"]: unit["depends_on"] for unit in record["units"]} == {"app": [WIRE], "wire": []}


def test_the_go_command_s_answer_for_a_go_mod_takes_the_place_of_what_mercury_reads_there(real_stack, tmp_path):
    """Mercury opens no folder of examples, so it misses the `replace` lines of a member there, which hold for the others."""
    files = {"go.work": work("./app", "./examples/demo"), "codec/go.mod": mod(CODEC),
             "app/go.mod": mod("example.org/app", f"{WIRE} v1.1.0", f"{CODEC} v1.0.0", f"{LIB} v1.0.0 indirect"),
             "examples/demo/go.mod": mod("example.org/demo", replace=(
                 f"{WIRE} => {FIRST}", f"{CODEC} => ../../codec", f"{LIB} => {SECOND}"))}
    manifest = project(tmp_path, files)
    alone = left(stack_packages.declarations(stack_recognition.ensure(manifest)))

    def joined(runner):
        return left(premap.write(manifest, sources=(go, stack_packages), runner=runner)["packages"])

    def without(*refused):
        return lambda commands, **_: [
            {"returncode": 1, "stdout": "", "stderr": "go: no answer", "root": "/work"} if " ".join(one["argv"][1:]).startswith(refused)
            else said for one, said in zip(commands, answers(files, commands))]

    assert joined(without("nothing")) == {f"app {FIRST} {WIRE}", f"app {SECOND} {LIB}"}
    assert joined(without("")) == alone  # no command answers
    assert joined(without("mod edit")) == alone  # Go names the modules, and did not read their requirements


def test_a_fork_keeps_the_technology_of_the_module_whose_place_it_takes(real_stack, tmp_path):
    """The code imports the path that go.mod requires, and the index names the calls into the fork by the path of the fork."""
    client, fork = "github.com/openai/openai-go", "example.org/openai-go v1.2.1"
    files = {"app/go.mod": mod("example.org/app", f"{client} v1.2.0", f"{WIRE} v1.1.0", replace=(f"{client} => {fork}",))}
    manifest = project(tmp_path, files)
    record = premap.write(manifest, sources=(go, stack_packages), runner=lambda commands, **_: answers(files, commands))
    [module] = technologies.ensure(manifest, facts=record)["modules"]
    assert {" ".join((lib["name"], lib["version"])): lib.get("id") for lib in module["libraries"]} == {fork: "openai", f"{WIRE} v1.1.0": None}


def test_the_edges_stay_open_while_go_cannot_read_a_go_mod():
    """The path of its module is unknown, and may be the one that another go.mod asks for."""
    files = {"app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", replace=(f"{CODEC} => ../codec",)), "codec/go.mod": mod(CODEC),
             "other/go.mod": mod("example.org/other")}

    def edges(**said):
        return {unit["root"]: unit.get("depends_on") for unit in read(files, **said)["facts"]["units"]}

    assert edges() == {"app": [CODEC], "codec": [], "other": []}
    assert edges(unread=("other",)) == {"app": None, "codec": None}


def test_a_module_downloads_what_the_local_modules_it_builds_take_from_a_registry():
    """`go build` of `app` compiles `lib` too, and with it the published module that only `lib` asks for. `plain` takes `bare` alone, which
    asks for nothing."""
    from daodan.core.indexers import clang

    files = {"app/go.mod": mod("example.org/app", f"{CODEC} v1.0.0", replace=(f"{CODEC} => ../codec",)),
             "codec/go.mod": mod(CODEC, f"{LIB} v1.0.0 indirect", replace=(f"{LIB} => ../lib",)), "lib/go.mod": mod(LIB, f"{WIRE} v1.1.0"),
             "plain/go.mod": mod("example.org/plain", "example.org/bare v1.0.0", replace=("example.org/bare => ../bare",)),
             "bare/go.mod": mod("example.org/bare")}
    units = read(files, cgo=("app", "plain"))["facts"]["units"]
    assert {unit["root"] for unit in units if unit.get("registries")} == {"app", "codec", "lib"}
    assert {build["root"]: build.get("download") for build in clang.builds(units, (), None)} == {"app": True, "plain": None}


def test_what_a_module_asks_for_comes_before_what_its_dependencies_need(tmp_path):
    """The models read the first libraries alone, twenty here."""
    from daodan.core.delegated_tasks import module_commands

    files = {"app/go.mod": mod("example.org/app", *(f"example.org/a{n:02} v1.0.0 indirect" for n in range(30)), f"{WIRE} v1.1.0",
                               f"{CODEC} v1.0.0")}
    manifest = project(tmp_path, files)
    record = premap.write(manifest, sources=(go,), runner=lambda commands, **_: answers(files, commands))
    [module] = technologies.ensure(manifest, facts=record)["modules"]
    shown = json.loads(module_commands._meta({}, [], module))["libraries"]
    assert shown == [f"{CODEC} v1.0.0", f"{WIRE} v1.1.0", *(f"example.org/a{n:02} v1.0.0" for n in range(18)), "+12"]


@pytest.mark.parametrize("files", [files for files, _, _ in CASES.values() if refused(files)],
                         ids=[name for name, (files, _, _) in CASES.items() if refused(files)])
def test_a_workspace_the_go_command_refuses_keeps_its_cause_beside_the_modules_it_describes_alone(files):
    result, causes = read(files), refused(files)
    assert [(gap["kind"], gap["path"]) for gap in result["gaps"]] == [("model_failed", folder) for folder in sorted(causes)]
    assert all(causes[gap["path"]] in gap["detail"] for gap in result["gaps"])
    assert {(t["version"], t["declared_in"]) for t in result["facts"]["toolchains"]} >= {
        ("1.22", f"{folder}/go.mod") for folder in causes}
