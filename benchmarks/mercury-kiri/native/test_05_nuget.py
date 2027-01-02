"""What MSBuild and NuGet do with the project SDKs and the global package references that Daodan declares.

The real cases run in Daodan's container, by hand on `windows-containers.yml`, one item per case:

    benchmarks/mercury-kiri/native/test_05_nuget.py::test_real_case[zlib]

Each writes `<case>.log`, a JSON with four facts apart: `declared` (step 4), `evaluated` (the SDK files that
`dotnet msbuild -preprocess` names, and the package items of the pre-map's own evaluation, whose versions step 4 has to
have), `selected` (the project.assets.json that `dotnet restore` writes) and `checked` (step 9). It holds names, versions
and paths of the project. Of a diagnostic it keeps the code: its text can quote a command or the URL of a package source. An item fails
with the facts that do not agree (`differences`) or with the commands whose answer is missing (`unproved`), but for
those that `ONLY_ON_WINDOWS` names. A project that Daodan's own list of files leaves out is in `left_out`.
"""
from __future__ import annotations

import json
import os
import posixpath
import re
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tests"))
from real_build_tools import checkout_source  # noqa: E402

from daodan.core import (  # noqa: E402
    container_runner, pipeline, premap, service_registry, snapshot, stack_analyser, stack_recognition, technologies)
from daodan.core.premap import dotnet  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from daodan.security import scan  # noqa: E402

SMOKE = "DAODAN_NUGET_SDKS_SMOKE"
CASES = ("ardalis-cleanarchitecture", "devtoys", "eshop", "files-winui", "ilspy", "jasontaylor-cleanarchitecture",
         "winui-gallery", "zlib")
GROUP = "msbuild-sdks"
SOURCES = (premap.module_graph, premap.mercury_manifests, premap.project_files, premap.stack_packages, dotnet)
# `-preprocess` writes the full path of each imported file on a line of its own (MSBuild's Preprocessor.cs).
IMPORTS = ('o=$(mktemp) && dotnet msbuild "$0" -nologo -preprocess:"$o" >&2 && '
           "{ tr -d '\\r' < \"$o\" | grep -iE '^/.*/sdk/sdk\\.(props|targets)$' | sort -u; }")
# A project for Windows restores on Linux with the property that the .NET SDK documents for it. NuGet's audit is off:
# a project that treats warnings as errors would stop on the advisories of the day (NU1901 to NU1904), and this command
# only asks which packages are selected.
RESTORE = ('dotnet restore "$0" -nologo -p:EnableWindowsTargeting=true -p:NuGetAudit=false >&2 && python3 -c "$1" '
           '"$(dotnet msbuild "$0" -nologo -p:EnableWindowsTargeting=true -getProperty:ProjectAssetsFile)"')
# What a Linux container cannot prove of these programs for Windows, with the codes that MSBuild and NuGet stop with.
ONLY_ON_WINDOWS = {
    "files-winui": {"the restore of src/Files.App.Server/Files.App.Server.csproj": ["NETSDK1083", "NETSDK1203"]},
    "winui-gallery": {"the SDKs of WinUIGallery/WinUIGallery.csproj": ["MSB4019"],
                      "the restore of WinUIGallery/WinUIGallery.csproj": ["NU1301"]},
}
ASSETS = ("import json, sys; held = json.load(open(sys.argv[1])); print(json.dumps({'libraries': list(held['libraries']),"
          " 'direct': sorted({n for f in held['project']['frameworks'].values() for n in f.get('dependencies', {})})}))")


def packaged(path: str) -> tuple[str, str] | None:
    """The NuGet package (`packages/<id>/<version>/Sdk/Sdk.props`) of an imported file; None for an SDK that the .NET SDK
    or one of its workloads carries."""
    held, name, version = path.split("/")[-5:-2]
    return (name.casefold(), version) if held == "packages" else None


def codes(answer: dict) -> list[str]:
    return sorted(set(re.findall(r"\b(?:MSB|NETSDK|NU)\d{4}\b", answer["stderr"] + answer["stdout"])))


def sdk_uses(facts: dict) -> dict[str, dict]:
    """What step 4 says that each project builds with: `{project file: {SDK: its row}}`."""
    found: dict[str, dict] = {}
    for row in facts.get("packages", ()):
        if row["ecosystem"] == "nuget" and row.get("group") == GROUP:
            for place in row.get("used_in") or [row["declared_in"]]:
                if (file := place.partition("#")[0]).endswith(dotnet.PROJECTS):
                    found.setdefault(file, {})[row["name"].casefold()] = row
    return found


def reduce(facts: dict, report: dict, evaluations: dict, imports: dict, restores: dict, left_out: tuple[str, ...] = ()) -> dict:
    """The four facts, and where they do not agree. `evaluations`, `imports` and `restores` have the container's answer by
    project file; `left_out` has the paths that Daodan does not read (`examples/` is documentation)."""
    uses, differences = sdk_uses(facts), []
    declared = [{key: row[key] for key in ("name", "version", "declared_in", "used_in", "group", "target", "sources") if key in row}
                for row in facts.get("packages", ()) if row["ecosystem"] == "nuget" and row.get("group") == GROUP]
    items = {file: json.loads(answer["stdout"].split(dotnet.INNER)[0])["Items"]
             for file, answer in evaluations.items() if answer["returncode"] == 0}
    references = {file: {item["Identity"].casefold() for item in held.get("PackageReference", ())} for file, held in items.items()}
    # A reference defined outside the project is one that the .NET SDK, a project SDK or a package adds by itself.
    added = {file: sorted({item["Identity"] for item in held.get("PackageReference", ())
                           if not item["DefiningProjectFullPath"].startswith(evaluations[file]["root"] + "/")})
             for file, held in items.items()}
    evaluated = {file: {"state": "ran" if file in items else "failed", "codes": codes(evaluations[file]),
                        "references": len(references.get(file, ())), "added": added.get(file, []),
                        "imports": "ran" if answer["returncode"] == 0 else "failed", "import_codes": codes(answer),
                        "sdks": sorted({one for line in answer["stdout"].splitlines() if (one := packaged(line))})}
                 for file, answer in imports.items()}
    outside = [file for file in evaluated if service_registry._is_excluded(file, left_out)]
    for file, said in evaluated.items():
        if said["imports"] != "ran":
            continue
        imported, written = dict(said["sdks"]), uses.get(file, {})
        if file not in outside:
            differences += [f"{file} imports {name}/{version}, not declared" for name, version in imported.items() if name not in written]
        differences += [f"{file} declares {name}/{row.get('version')}, MSBuild imports {imported.get(name)}"
                        for name, row in written.items()
                        if imported.get(name) != row.get("version") and not (name not in imported and row.get("target"))]
    stated = {(row["declared_in"].partition("#")[0], row["name"].casefold(), row.get("version"))
              for row in facts.get("packages", ()) if row["ecosystem"] == "nuget" and row.get("group") != GROUP}
    for file, held in items.items():
        for item in held.get("PackageReference", ()):
            version = item.get("VersionOverride") or item.get("Version")
            if version and item["DefiningProjectFullPath"] == posixpath.join(evaluations[file]["root"], file) and (
                    (file, item["Identity"].casefold(), version) not in stated):
                differences.append(f"{file} references {item['Identity']} {version}, not the version of step 4")
    shared = {}
    for file, held in items.items():
        for item in held.get(dotnet.GLOBAL, ()):
            row = shared.setdefault(item["Identity"], {"versions": set(), "projects": []})
            row["versions"].add(item.get("Version"))
            row["projects"] += [file] * (item["Identity"].casefold() in references[file])
    for name, said in shared.items():
        said["versions"], said["projects"] = sorted(said["versions"]), sorted(said["projects"])
        rows = [row for row in facts.get("packages", ()) if row["name"].casefold() == name.casefold() and row.get("used_in")]
        if [([row.get("version")], sorted(place.partition("#")[0] for place in row["used_in"])) for row in rows] != [
                (said["versions"], said["projects"])]:
            differences.append(f"{name}: step 4 does not say the version and the projects that MSBuild evaluates")
    selected = {}
    for file, answer in restores.items():
        held = json.loads(answer["stdout"]) if answer["returncode"] == 0 else None
        names = {one.partition("/")[0].casefold() for one in held["libraries"]} if held else set()
        selected[file] = {"state": "ran" if held else "failed", "codes": codes(answer), "libraries": len(names),
                          "sdks": sorted(names & set(uses.get(file, ()))),
                          "global": sorted(names & {name.casefold() for name in shared})}
        differences += [f"{file}: the restore selects the SDK {name}" for name in selected[file]["sdks"]
                        if name not in references.get(file, ())]
    checked = [{key: row.get(key) for key in ("name", "requirement", "scope", "state")} for row in report["components"]
               if any(site.get("group") == GROUP for site in row["evidence"])]
    names = {row["name"].casefold() for row in checked}
    differences += [f"step 9 gives {row['name']} the scope {row['scope']}" for row in checked if row["scope"] != ["build"]]
    differences += [f"step 9 has an advisory for {row['name']}" for row in report["findings"] if row["name"].casefold() in names]
    unproved = {f"the SDKs of {file}": evaluated[file]["import_codes"] or evaluated[file]["codes"] if file in evaluated else []
                for file in uses if evaluated.get(file, {}).get("imports") != "ran"}
    unproved |= {f"the restore of {file}": said["codes"] for file, said in selected.items() if said["state"] != "ran"}
    return {"declared": declared, "evaluated": evaluated, "global": shared, "selected": selected, "checked": checked,
            "left_out": outside, "differences": differences, "unproved": unproved}


@pytest.mark.skipif(os.environ.get(SMOKE) != "1", reason=f"set {SMOKE}=1 to run a real container")
@pytest.mark.parametrize("case", CASES)
def test_real_case(tmp_path, case):
    source = json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8"))
    project, manifest, began, seen = tmp_path / "project", tmp_path / "map" / "manifest.sqlite", time.monotonic(), []
    checkout_source(project, source)
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)

    def observed(commands, toolchains=(), refused=()):
        results = run(commands, toolchains=toolchains, refused=refused)
        if commands[0]["tool"] == dotnet.NAME:
            seen.append((commands, results, toolchains))
        return results

    with pipeline.analysis_scope(manifest, allow_all_hosts=True):  # each public host, for this analysis alone
        stack_recognition.ensure(manifest)
        facts = premap.write(manifest, SOURCES, runner=observed)
        assert seen, [(gap["kind"], gap.get("path")) for gap in facts["gaps"]]
        [(commands, results, toolchains)] = seen
        evaluations = {posixpath.normpath(posixpath.join(one["cwd"], one["argv"][3])): answer
                       for one, answer in zip(commands, results) if one["argv"][0] == "sh"}
        # One project for each SDK and for each global package: a restore takes minutes, and adds nothing for the others.
        chosen = {name: file for file, held in sorted(sdk_uses(facts).items(), reverse=True) for name in held}
        chosen |= {row["name"]: row["used_in"][0].partition("#")[0] for row in facts["packages"]
                   if row.get("used_in") and row["declared_in"].startswith(dotnet.CENTRAL) and any(
                       item["Identity"] == row["name"] for answer in evaluations.values() if answer["returncode"] == 0
                       for item in json.loads(answer["stdout"].split(dotnet.INNER)[0])["Items"].get(dotnet.GLOBAL, ()))}
        probes = [(kind, file) for kind, files in (("imports", evaluations), ("restores", sorted(set(chosen.values()))))
                  for file in files]
        script = {"imports": (IMPORTS, []), "restores": (RESTORE, [ASSETS])}
        answers = run([{"tool": dotnet.NAME, "argv": ["sh", "-c", script[kind][0], posixpath.basename(file), *script[kind][1]],
                        "cwd": posixpath.dirname(file) or ".", "env": dotnet.ENV, "phase": "execute"}
                       for kind, file in probes], toolchains=toolchains)
    found = {"imports": {}, "restores": {}}
    for (kind, file), answer in zip(probes, answers):
        found[kind][file] = answer
    report = scan.report(None, technologies.ensure(manifest, facts=facts), facts)
    with open_snapshot(manifest) as store:
        left_out = stack_recognition._left_out(store)
    result = {"case": case, "commit": source["commit"], "analyser": stack_analyser.VERSION, "sdk": dotnet.VERSION,
              "toolchains": [one.get("version") for one in toolchains if one.get("tool") == "dotnet"],
              "seconds": round(time.monotonic() - began), **reduce(facts, report, evaluations, **found, left_out=left_out)}
    (tmp_path / f"{case}.log").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8")
    assert any(one["imports"] == "ran" for one in result["evaluated"].values()), "MSBuild evaluated no project"
    assert not result["differences"] and result["unproved"] == ONLY_ON_WINDOWS.get(case, {}), (
        result["differences"], result["unproved"])


# The reduction on a made-up shop: no container, no network.

HOME = "/tmp/home/.nuget/packages"
APP, TOOL = "src/App/App.csproj", "tools/Tool/Tool.csproj"


def answer(stdout="", returncode=0, stderr=""):
    return {"stdout": stdout, "returncode": returncode, "stderr": stderr, "root": "/work"}


def shop():
    row = {"ecosystem": "nuget", "sources": ["stack-analyser@1"]}
    facts = {"packages": [
        {**row, "name": "Example.Publish", "version": "1.0.0-rc.1", "declared_in": f"{APP}#L2", "group": GROUP},
        {**row, "name": "Example.Testing", "version": "4.0.2", "declared_in": "global.json#L4", "group": GROUP, "used_in": [f"{TOOL}#L1"]},
        {**row, "name": "Example.Unused", "version": "3.0.0", "declared_in": "global.json#L5", "group": GROUP},
        {**row, "name": "Example.Analyzer", "version": "2.0.0", "declared_in": "Directory.Packages.props#L4", "used_in": [APP]},
        {**row, "name": "Example.Library", "version": "1.2.3", "declared_in": f"{APP}#L3"}]}
    evidence = [{"kind": "declared", "group": GROUP}]
    report = {"findings": [], "components": [
        {"name": name, "requirement": version, "scope": ["build"], "state": "unsupported_ecosystem", "evidence": evidence}
        for name, version in (("example.publish", "1.0.0-rc.1"), ("example.testing", "4.0.2"), ("example.unused", "3.0.0"))]}
    added = [{"Identity": "Example.Analyzer", "Version": "", "DefiningProjectFullPath": "/sdk/NuGet.targets"}]
    library = {"Identity": "example.library", "Version": "1.2.3", "DefiningProjectFullPath": f"/work/{APP}"}
    shared = [{"Identity": "Example.Analyzer", "Version": "2.0.0"}]
    evaluations = {APP: answer(json.dumps({"Items": {"PackageReference": [*added, library], dotnet.GLOBAL: shared}})),
                   TOOL: answer(json.dumps({"Items": {"PackageReference": [], dotnet.GLOBAL: shared}}))}
    imports = {APP: answer(f"/sdk/Sdks/Microsoft.NET.Sdk/Sdk/Sdk.props\n{HOME}/example.publish/1.0.0-rc.1/Sdk/Sdk.props\n"
                           f"{HOME}/example.publish/1.0.0-rc.1/Sdk/Sdk.targets\n"),
               TOOL: answer(f"{HOME}/example.testing/4.0.2/sdk/Sdk.props\n")}
    restores = {APP: answer(json.dumps({"libraries": ["Example.Analyzer/2.0.0"], "direct": ["Example.Analyzer"]}))}
    return {"facts": facts, "report": report, "evaluations": evaluations, "imports": imports, "restores": restores}


def test_the_four_facts_of_a_project_that_agree():
    result = reduce(**shop())
    assert not result["differences"] and not result["unproved"]
    assert result["evaluated"][APP]["sdks"] == [("example.publish", "1.0.0-rc.1")]
    assert (result["evaluated"][APP]["references"], result["evaluated"][APP]["added"]) == (2, ["Example.Analyzer"])
    assert result["global"] == {"Example.Analyzer": {"versions": ["2.0.0"], "projects": [APP]}}
    assert result["selected"][APP] == {"state": "ran", "codes": [], "libraries": 1, "sdks": [], "global": ["example.analyzer"]}
    assert len(result["declared"]) == len(result["checked"]) == 3


@pytest.mark.parametrize("change,difference", [
    (lambda s: s["facts"]["packages"].pop(0), "not declared"),
    (lambda s: s["facts"]["packages"][0].update(version="1.0.0"), "MSBuild imports 1.0.0-rc.1"),
    (lambda s: s["imports"].update({TOOL: answer()}), "MSBuild imports None"),
    (lambda s: s["facts"]["packages"][3].update(version="$(Version)"), "does not say the version"),
    (lambda s: s["facts"]["packages"][4].update(version="$(Version)"), "references example.library 1.2.3"),
    (lambda s: s["restores"].update({APP: answer(json.dumps({"libraries": ["Example.Publish/1.0.0-rc.1"], "direct": []}))}),
     "selects the SDK"),
    (lambda s: s["report"]["components"][0].update(scope=None), "the scope None"),
    (lambda s: s["report"]["findings"].append({"name": "Example.Publish"}), "an advisory"),
], ids=["undeclared", "another version", "not imported", "global expression", "expression", "selected", "no scope", "advisory"])
def test_a_fact_that_does_not_agree_is_a_difference(change, difference):
    given = shop()
    change(given)
    assert any(difference in one for one in reduce(**given)["differences"])


def test_an_sdk_of_a_project_that_daodan_does_not_read_is_no_difference():
    given = shop()
    del given["facts"]["packages"][0]
    assert reduce(**given)["differences"] and not reduce(**given)["left_out"]
    result = reduce(**given, left_out=("src",))
    assert not result["differences"] and result["left_out"] == [APP]


def test_a_condition_that_is_false_is_no_difference_and_a_command_that_failed_proves_nothing():
    given = shop()
    given["facts"]["packages"][0]["target"] = "'$(OS)' == 'Windows_NT'"
    given["imports"] = {APP: answer(), TOOL: answer(returncode=1, stderr="Tool.csproj : error MSB4236: not found at https://x")}
    given["restores"] = {APP: answer(returncode=1, stderr="error NU1301: https://x")}
    result = reduce(**given)
    assert not result["differences"] and result["unproved"] == {
        f"the SDKs of {TOOL}": ["MSB4236"], f"the restore of {APP}": ["NU1301"]}
    assert result["evaluated"][TOOL]["import_codes"] == ["MSB4236"] and result["selected"][APP]["codes"] == ["NU1301"]
    assert "https" not in json.dumps(result)
