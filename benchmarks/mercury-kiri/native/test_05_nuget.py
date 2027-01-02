"""What MSBuild and NuGet do with the project SDKs and the global package references that Daodan declares.

The real cases run in Daodan's container, by hand on `windows-containers.yml`, one item per case:

    benchmarks/mercury-kiri/native/test_05_nuget.py::test_real_case[zlib]

Each writes `<case>.log`, a JSON with four facts apart: `declared` (step 4), `evaluated` (the SDK files that
`dotnet msbuild -preprocess` names, and the package items of the pre-map's own evaluation, whose versions step 4 has to
have), `selected` (the project.assets.json that `dotnet restore` writes) and `checked` (step 9). Step 4 takes versions from
that evaluation, so only `selected` proves them: the version that step 4 gives a package is the one that NuGet is asked for
in each target framework, and `unstated` names the packages to which step 4 gives none. The log holds names, versions and
paths of the project. Of a diagnostic it keeps the code: its text can quote a command or the URL of a package source. An item fails
with the facts that do not agree (`differences`) or with the commands whose answer is missing (`unproved`), but for
those that `UNPROVED` names. A project that Daodan's own list of files leaves out is in `left_out`.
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
# The commands that stop in this container, with the codes of MSBuild and NuGet. The codes are the fact: the log keeps no
# message, so each cause is a hypothesis, read in the project.
# - MSB4019 is an import that is not found. `WinUIGallery.csproj` imports `Common.props`, its folder holds `common.props`,
#   and the container's file system tells the two apart. No other project of the case has that import or that code.
# - NU1301 is a package source that NuGet cannot read. The project's `nuget.config` leaves two: a folder that exists, and
#   a feed of pkgs.dev.azure.com.
# - NETSDK1083 is a runtime identifier that the .NET SDK does not know, and NETSDK1203 one that it cannot compile ahead of
#   time for. `Files.App.Server.csproj` writes `win-$(Platform)`, and this restore gives no `Platform`.
UNPROVED = {
    "files-winui": {"the restore of src/Files.App.Server/Files.App.Server.csproj": ["NETSDK1083", "NETSDK1203"]},
    "winui-gallery": {"the SDKs of WinUIGallery/WinUIGallery.csproj": ["MSB4019"],
                      "the restore of WinUIGallery/WinUIGallery.csproj": ["NU1301"]},
}
ASSETS = ("import json, sys; held = json.load(open(sys.argv[1])); print(json.dumps({'libraries': list(held['libraries']),"
          " 'frameworks': {name: one.get('dependencies', {}) for name, one in held['project']['frameworks'].items()}}))")


def packaged(path: str) -> tuple[str, str] | None:
    """The NuGet package (`packages/<id>/<version>/Sdk/Sdk.props`) of an imported file; None for an SDK that the .NET SDK
    or one of its workloads carries."""
    held, name, version = path.split("/")[-5:-2]
    return (name.casefold(), version) if held == "packages" else None


def codes(answer: dict) -> list[str]:
    return sorted(set(re.findall(r"\b(?:MSB|NETSDK|NU)\d{4}\b", answer["stderr"] + answer["stdout"])))


def built(answer: dict) -> tuple[dict, list[dict]]:
    """What MSBuild evaluates of a project, then of each of its inner builds where it has several target frameworks."""
    outer, *inner = answer["stdout"].split(dotnet.INNER)
    return json.loads(outer), [json.loads(one.partition("\n")[2]) for one in inner]


def several(evaluations: dict) -> list[str]:
    """The projects that NuGet restores from inner builds, where each of these is for a platform that Linux has."""
    return [file for file, answer in evaluations.items() if answer["returncode"] == 0 and (inner := built(answer)[1])
            and all(one["Properties"]["TargetPlatformIdentifier"].casefold() in dotnet.RUNS for one in inner)]


def asked(dependencies: dict) -> dict[str, str]:
    """The version that NuGet is asked for, by package, in one target framework of a project.assets.json. A package that
    the .NET SDK adds by itself is `autoReferenced`. NuGet writes its normal form, `[1.2.3, )` for 1.2.3 and `[1.0.0, )`
    for 1.0 (PackageSpecWriter.cs): no project of CASES writes a version that it would change."""
    return {name.casefold(): said if isinstance(said, str) else said["version"] for name, said in dependencies.items()
            if isinstance(said, str) or not said.get("autoReferenced")}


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
    answered = {file: built(answer) for file, answer in evaluations.items() if answer["returncode"] == 0}
    items = {file: outer["Items"] for file, (outer, _) in answered.items()}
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
    given: dict[tuple[str, str], set[str]] = {}  # the versions of step 4, by project file and package
    for row in facts.get("packages", ()):
        if row["ecosystem"] == "nuget" and row.get("group") != GROUP and "$(" not in (row.get("version") or "$("):
            for place in (row["declared_in"], *row.get("used_in", ())):
                given.setdefault((place.partition("#")[0], row["name"].casefold()), set()).add(row["version"])
    for file, held in items.items():
        if answered[file][1]:
            continue  # no restored build has the versions of the outer one
        for item in held.get("PackageReference", ()):
            version = item.get("VersionOverride") or item.get("Version")
            if version and item["DefiningProjectFullPath"] == posixpath.join(evaluations[file]["root"], file) and (
                    version not in given.get((file, item["Identity"].casefold()), ())):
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
        frameworks = {framework: asked(said) for framework, said in held["frameworks"].items()} if held else {}
        selected[file] = {"state": "ran" if held else "failed", "codes": codes(answer), "libraries": len(names),
                          "sdks": sorted(names & set(uses.get(file, ()))),
                          "global": sorted(names & {name.casefold() for name in shared}),
                          "asked": {framework: len(packages) for framework, packages in frameworks.items()},
                          "unstated": {framework: sorted(name for name in packages if (file, name) not in given)
                                       for framework, packages in frameworks.items()}}
        differences += [f"{file} asks NuGet for {name} {version} in {framework}, step 4 gives it {sorted(given[file, name])}"
                        for framework, packages in frameworks.items() for name, version in packages.items()
                        if (file, name) in given and version not in {f"[{one}, )" for one in given[file, name]}]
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
        # One project for each SDK and for each global package, and one with several target frameworks: a restore takes
        # minutes, and adds nothing for the others.
        chosen = {name: file for file, held in sorted(sdk_uses(facts).items(), reverse=True) for name in held}
        chosen |= {row["name"]: row["used_in"][0].partition("#")[0] for row in facts["packages"]
                   if row.get("used_in") and row["declared_in"].startswith(dotnet.CENTRAL) and any(
                       item["Identity"] == row["name"] for answer in evaluations.values() if answer["returncode"] == 0
                       for item in built(answer)[0]["Items"].get(dotnet.GLOBAL, ()))}
        restored = sorted({*chosen.values(), *several(evaluations)[:1]})
        probes = [(kind, file) for kind, files in (("imports", evaluations), ("restores", restored)) for file in files]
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
    assert not result["differences"] and result["unproved"] == UNPROVED.get(case, {}), (
        result["differences"], result["unproved"])


# The reduction on a made-up shop: no container, no network.

HOME = "/tmp/home/.nuget/packages"
APP, TOOL = "src/App/App.csproj", "tools/Tool/Tool.csproj"


def answer(stdout="", returncode=0, stderr=""):
    return {"stdout": stdout, "returncode": returncode, "stderr": stderr, "root": "/work"}


def restored(frameworks, *libraries):
    return answer(json.dumps({"libraries": libraries, "frameworks": frameworks}))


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
    restores = {APP: restored({"net10.0": {
        "Example.Analyzer": {"target": "Package", "version": "[2.0.0, )", "versionCentrallyManaged": True},
        "Example.Runtime": {"target": "Package", "version": "[10.0.1, )", "autoReferenced": True},
        "example.library": "[1.2.3, )"}}, "Example.Analyzer/2.0.0", "Example.Library/1.2.3")}
    return {"facts": facts, "report": report, "evaluations": evaluations, "imports": imports, "restores": restores}


def test_the_four_facts_of_a_project_that_agree():
    result = reduce(**shop())
    assert not result["differences"] and not result["unproved"]
    assert result["evaluated"][APP]["sdks"] == [("example.publish", "1.0.0-rc.1")]
    assert (result["evaluated"][APP]["references"], result["evaluated"][APP]["added"]) == (2, ["Example.Analyzer"])
    assert result["global"] == {"Example.Analyzer": {"versions": ["2.0.0"], "projects": [APP]}}
    assert result["selected"][APP] == {"state": "ran", "codes": [], "libraries": 2, "sdks": [], "global": ["example.analyzer"],
                                       "asked": {"net10.0": 2}, "unstated": {"net10.0": []}}
    assert len(result["declared"]) == len(result["checked"]) == 3


@pytest.mark.parametrize("change,difference", [
    (lambda s: s["facts"]["packages"].pop(0), "not declared"),
    (lambda s: s["facts"]["packages"][0].update(version="1.0.0"), "MSBuild imports 1.0.0-rc.1"),
    (lambda s: s["imports"].update({TOOL: answer()}), "MSBuild imports None"),
    (lambda s: s["facts"]["packages"][3].update(version="$(Version)"), "does not say the version"),
    (lambda s: s["facts"]["packages"][4].update(version="$(Version)"), "references example.library 1.2.3"),
    (lambda s: s["restores"].update({APP: restored({}, "Example.Publish/1.0.0-rc.1")}), "selects the SDK"),
    (lambda s: s["restores"].update({APP: restored({"net10.0": {"Example.Library": "[1.2.4, )"}})}),
     "asks NuGet for example.library [1.2.4, ) in net10.0, step 4 gives it ['1.2.3']"),
    (lambda s: s["restores"].update({APP: restored({"net10.0": {"Example.Analyzer": {"version": "[3.0.0, )"}}})}),
     "asks NuGet for example.analyzer [3.0.0, )"),
    (lambda s: s["report"]["components"][0].update(scope=None), "the scope None"),
    (lambda s: s["report"]["findings"].append({"name": "Example.Publish"}), "an advisory"),
], ids=["undeclared", "another version", "not imported", "global expression", "expression", "selected", "asked", "asked centrally",
        "no scope", "advisory"])
def test_a_fact_that_does_not_agree_is_a_difference(change, difference):
    given = shop()
    change(given)
    assert any(difference in one for one in reduce(**given)["differences"])


def in_frameworks(**platforms):
    """The shop, whose app has an inner build for each platform and a version of its own in the outer one."""
    given = shop()
    outer = json.loads(given["evaluations"][APP]["stdout"])
    outer["Items"]["PackageReference"][1]["Version"] = "9.9.9"
    given["evaluations"][APP] = answer(json.dumps(outer) + "".join(
        f"{dotnet.INNER}{name}\n" + json.dumps({"Properties": {"TargetPlatformIdentifier": platform}})
        for name, platform in platforms.items()))
    given["restores"] = {APP: restored({"net8.0": {"Example.Library": "[1.2.3, )"}, "net10.0": {"Example.Library": "[2.0.0, )"}})}
    return given


def test_each_target_framework_has_the_version_that_nuget_is_asked_for_there():
    given = in_frameworks(net8="", net10="")
    assert reduce(**given)["differences"] == [
        f"{APP} asks NuGet for example.library [2.0.0, ) in net10.0, step 4 gives it ['1.2.3']"]
    given["facts"]["packages"].append({**given["facts"]["packages"][4], "version": "2.0.0",
                                       "target": "'$(TargetFramework)' == 'net10.0'"})
    assert not reduce(**given)["differences"]


@pytest.mark.parametrize("version", [None, "$(LibraryVersion)"], ids=["no version", "expression"])
def test_a_package_to_which_step_4_gives_no_version_is_named_and_is_no_difference(version):
    given = in_frameworks(net8="", net10="")
    given["facts"]["packages"][4]["version"] = version
    result = reduce(**given)
    assert not result["differences"]
    assert result["selected"][APP]["unstated"] == {"net8.0": ["example.library"], "net10.0": ["example.library"]}


def test_a_project_with_several_target_frameworks_is_restored_where_linux_has_their_platforms():
    for platforms, found in (({"net8": "", "desktop": "Desktop"}, [APP]), ({"net10": "", "phone": "android"}, []), ({}, [])):
        assert several(in_frameworks(**platforms)["evaluations"]) == found
    assert not several({APP: answer(returncode=1)})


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
