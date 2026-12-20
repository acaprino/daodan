"""The commands Daodan gives, scored against the ground truth of `needed/` with the rules of the README («Scoring»).

    python benchmarks/box-context/score.py <work> [--check | --answers DIR] [--out results/score-premap.json] [case ...]
    python benchmarks/box-context/score.py --self-check

Run A, the reference: the starts and tests of the pre-map record, which the dynamic step reads when no model has
answered (`script_discovery.proposed`). Nothing of a project runs and no model is asked: the records are those `cases.py` left
in `<work>/<case>/out`, and the files of `<work>/<case>/project` are read to find the line of a manifest's member.
`--check` reads no command: it tells every entry of `needed/<case>.json` that names a unit the graph does not have, a
`root` that is no folder, or a place that is no line of the project. `--self-check` asserts the rules on made-up
commands, with no file.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402

NEEDED = Path(__file__).resolve().parent / "needed"
NEAR = 3  # the lines around a line a model cites that count as it (`ask.NEAR`); a reader's place is exact
ANSWERS = ("--version", "--help")  # what a label adds to a command line to make it answer and leave (README)
TARGETED = ("--bin", "-p", "--package")  # `cargo run` options that name a target Cargo finds in its whole workspace


def folder(root: str | None) -> str:
    return posixpath.normpath(root or ".")


def cargo_workspaces(record: dict) -> list[set[str]]:
    """The folders of each Cargo workspace the pre-map states (`workspace`, from `cargo metadata`): its root and its
    members."""
    return [{folder(one.get("root")), *map(folder, one.get("members") or ())}
            for one in record.get("workspace") or () if isinstance(one, dict) and one.get("tool") == "cargo"]


def one_workspace(given: dict, wanted: dict, spaces) -> bool:
    """Whether two `cargo run` commands that name their target (`TARGETED`) stand in folders of one Cargo workspace
    (`cargo_workspaces`): Cargo resolves the workspace, and the target in it, from any of its folders. A `cargo test`
    or a `cargo run` with no target is the package of its folder, and is not one of these."""
    targeted = lambda argv: argv[:2] == ("cargo", "run") and any(word in TARGETED for word in argv)  # noqa: E731
    roots = {folder(given.get("root")), folder(wanted.get("root"))}
    return (targeted(tuple(given.get("argv") or ())) and targeted(tuple(wanted.get("argv") or ()))
            and any(roots <= space for space in spaces))


def json_line(source: bytes, pointer: str) -> int | None:
    """The line of the member `pointer` names in the JSON manifest `source` (its keys joined by dots, as the pre-map
    writes a place: `scripts.start:dev`), from tree-sitter's JSON grammar; None where the member is not there."""
    import tree_sitter_language_pack as pack
    node, rest = pack.get_parser("json").parse(source).root_node, pointer
    while rest:
        held = next((child for child in node.named_children if child.type == "object"), node)
        for pair in (child for child in held.named_children if child.type == "pair"):
            key = json.loads(pair.child_by_field_name("key").text.decode())
            if rest == key:
                return pair.start_point.row + 1
            if rest.startswith(key + "."):  # a key may hold a dot itself: the first member that fits is followed
                node, rest = pair.child_by_field_name("value"), rest[len(key) + 1:]
                break
        else:
            return None
        if node.type != "object":
            return None
    return None


def place(declared_in: str | None, project: Path | None = None) -> tuple[str, int | None, bool]:
    """The file, the line and whether the line is a reader's (exact) of a place: `file#member` of a manifest, as the
    pre-map writes it, or `file:line`, as a label and a model do (a text with no grammar)."""
    text = str(declared_in or "")
    if "#" in text:
        file, _, pointer = text.partition("#")
        # shortcut: only a JSON manifest's member is brought to its line, a TOML one matches by words alone; no label
        # of the thirteen cases cites a member the pre-map places in a TOML file. Upgrade when one does.
        try:
            source = (project / file).read_bytes() if project and file.endswith(".json") else None
        except OSError:
            source = None
        return file, json_line(source, pointer) if source else None, True
    file, _, line = text.rpartition(":")
    return (file, int(line), False) if file and line.isdecimal() else (text, None, False)


def answered(words: tuple, plain: bool) -> tuple:
    """`words` without the answering word (`ANSWERS`, and the `--` before it) when `plain`; else as they are."""
    if plain and words and words[-1] in ANSWERS:
        return words[:-2] if words[-2:-1] == ("--",) else words[:-1]
    return words


def same(given: dict, wanted: dict, plain: bool = False, spaces=()) -> bool:
    """`given` is the command `wanted`: the same folder (or one Cargo workspace, `one_workspace`), and the same words
    or the same line. With `plain`, the
    answering word (`ANSWERS`, and the `--` before it) is no part of the words of either: `--help` and `--version`
    make the same command answer and leave. When a label sets `exact_argv`, a citation alone cannot establish that
    the invocation has the required arguments."""
    if folder(given.get("root")) != folder(wanted.get("root")) and not one_workspace(given, wanted, spaces):
        return False
    words = tuple(wanted.get("argv") or ())
    if given.get("argv") and answered(tuple(given["argv"]), plain) in {words, answered(words, plain)}:
        return True
    if wanted.get("exact_argv"):
        return False
    there, at, _ = place(wanted.get("declared_in"))
    places = [given.get("place"), *given.get("confirmed_places", ())]
    return any(file and file == there and line is not None and at is not None
               and abs(line - at) <= (0 if exact or posixpath.basename(file) == "package.json" else NEAR)
               for file, line, exact in filter(None, places))


def covers(command: dict, need: dict, spaces=()) -> bool:
    if command["kind"] != need["kind"]:
        return False
    if not covered_units(command, need):
        return False
    return same(command, need, plain=need["kind"] == "starts" and need["surface"] is None, spaces=spaces)


def _norm_unit(unit: str) -> str:
    return unit.replace(" @", "@")


def covered_units(command: dict, need: dict) -> set[str]:
    """The units this command claims for the requested interface."""
    if "confirmed_surfaces" in command:
        surfaces = command["confirmed_surfaces"]
        if None in surfaces or need["surface"] in surfaces:
            return {_norm_unit(unit) for unit in need["units"]}
    if "modules" in command:
        mod_map = {_norm_unit(k): v for k, v in command["modules"].items()}
        return {_norm_unit(unit) for unit in need["units"]
                if (surfaces := mod_map.get(_norm_unit(unit))) and (None in surfaces or need["surface"] in surfaces)}
    if command.get("surface") and command["surface"] != need["surface"]:
        return set()
    cmd_unit = _norm_unit(command["unit"]) if command.get("unit") else None
    return {_norm_unit(unit) for unit in need["units"] if not cmd_unit or _norm_unit(unit) == cmd_unit}


def scored(truth: dict, commands: list[dict], roots: dict[str, str], spaces=()) -> dict:
    """The counts of a case: `truth` is its `needed/` file, `roots` the folder of each unit, `spaces` the folders of
    each Cargo workspace (`cargo_workspaces`)."""
    found = {index: [one for one in commands if covers(one, need, spaces)] for index, need in enumerate(truth["needs"])}
    brings = lambda index, key: [one for one in found[index]  # noqa: E731
                                 if brings_part(one, truth["needs"][index], key)]
    # a start that asks for a build is covered by a command that brings that build (README, «La misura principale»)
    by = {index: brings(index, "build") if need.get("build") else found[index] for index, need in enumerate(truth["needs"])}
    group = lambda need: {(_norm_unit(unit), need["kind"], need["surface"]) for unit in need["units"]}  # noqa: E731
    groups = set().union(*map(group, truth["needs"]))
    covered = {(unit, need["kind"], need["surface"]) for index, need in enumerate(truth["needs"])
               for one in by[index] for unit in covered_units(one, need)}
    units = lambda kind, of: {unit for unit, one, _ in of if one == kind}  # noqa: E731

    def right(key: str) -> tuple[int, int]:
        """Of the needs a command gives the words or the line of and that ask for a `key` (build, prepare), those a
        command brings it with."""
        asked = [index for index, need in enumerate(truth["needs"]) if need.get(key)]
        return (len({id(one) for index in asked for one in found[index]}),
                len({id(one) for index in asked for one in brings(index, key)}))

    starts = [one for one in commands if one["kind"] == "starts"]
    norm_roots = {_norm_unit(k): v for k, v in roots.items()}
    interest = {folder(norm_roots[_norm_unit(unit)]) for one in truth["needs"] + truth["gaps"]
                for unit in one["units"] if _norm_unit(unit) in norm_roots}
    hit = {id(one) for some in found.values() for one in some}
    builds, prepares = right("build"), right("prepare")
    return {"start_modules": len(units("starts", groups)), "start_modules_covered": len(units("starts", covered)),
            "surfaces": sum(kind == "starts" for _, kind, _ in groups),
            "surfaces_covered": sum(kind == "starts" for _, kind, _ in covered),
            "test_modules": len(units("tests", groups)), "test_modules_covered": len(units("tests", covered)),
            "builds": builds[0], "builds_right": builds[1], "prepares": prepares[0], "prepares_right": prepares[1],
            "start_gap_only": len({unit for gap in truth["gaps"] if gap["kind"] == "starts" for unit in gap["units"]}
                                  - units("starts", groups)),
            "starts_given": len(starts),
            "starts_stray": sum(id(one) not in hit and folder(one["root"]) not in interest for one in starts),
            "tests_given": sum(one["kind"] == "tests" for one in commands)}


def brings_part(command: dict, need: dict, field: str) -> bool:
    return any(same(part, need[field]) for part in command.get(field + "s") or ())


def premap_commands(record: dict, project: Path) -> list[dict]:
    """The invocable starts and tests of a pre-map record as `scored` reads them; a start the record says needs a build
    brings the record's builds, and an image plan with no argv stays out without shifting later pre-map ids."""
    from daodan.core.delegated_tasks.module_commands import premap_id
    from daodan.core.commands import GRADES
    from daodan.core.dynamic import rank

    builds = {}
    for one in sorted((one for one in record.get("builds") or () if one.get("grade") != GRADES["assistant"]), key=rank):
        builds.setdefault(folder(one.get("root")), [located(one, project)])
    return [{**located(one, project), "kind": kind, "surface": one.get("surface"), "id": premap_id(kind, index),
             "builds": builds.get(folder(one.get("root")), []) if one.get("needs_build") else []}
            for kind in ("starts", "tests") for index, one in enumerate(record.get(kind) or ())
            if isinstance(one, dict)
            and not (kind == "starts" and one.get("mode") == "image" and not one.get("argv"))]


def located(one: dict, project: Path) -> dict:
    return {"root": one.get("root"), "argv": one.get("argv"), "place": place(one.get("declared_in"), project)}


PLANNED = {"start": "starts", "test": "tests"}  # the kinds of the v9 plan's items a need is of


def box_commands(record: dict, project: Path) -> list[dict]:
    """Checked commands from v4 or v5, including the build and preparation attached to each one; of the plans of v9,
    `planned`."""
    output = record.get("output") or {}
    if "modules" in output:
        return planned(output, project)
    return [{**one, **located(one, project),
             **{field + "s": [located(part, project)] for field in ("build", "prepare") if (part := one.get(field))}}
            for one in output.get("commands", ())]


def planned(output: dict, project: Path) -> list[dict]:
    """The starts and tests of each unit's plan (`module_commands` v9), with their unit ("" the whole system, as the
    per-unit task's None); the unit's commands, which Daodan runs before them, are the builds and preparations each
    brings. Each is an amendment of the pre-map's (`combined`), as v7's records were: a plan names no fact it settles
    (`premap` empty)."""
    found = []
    for unit, module in output["modules"].items():
        first = [located(one, project) for one in module["plan"] if one["type"] == "command"]
        found += [{**one, **located(one, project), "kind": PLANNED[one["type"]], "unit": unit or None,
                   "builds": first, "prepares": first, "premap": {}}
                  for one in module["plan"] if one["type"] in PLANNED]
    return found


def combined(premap: list[dict], output: list[dict]) -> list[dict]:
    """Score the pre-map with the model's amendments. A confirmation keeps coverage of the original invocation."""
    facts = {one["id"]: one for one in premap}
    superseded = set()
    amendments = []
    for one in output:
        copy = dict(one)
        if "premap" not in copy and any(
            one["kind"] == fact["kind"] and folder(one["root"]) == folder(fact["root"])
            and one["argv"] == fact["argv"] for fact in premap
        ):
            continue  # commands.merged in v4 keeps the pre-map invocation as it is
        for key, status in one.get("premap", {}).items():
            if key not in facts:
                continue
            superseded.add(key)
            if status == "confirmed":
                fact = facts[key]
                copy.setdefault("confirmed_surfaces", []).append(fact.get("surface"))
                copy.setdefault("confirmed_places", []).append(fact["place"])
                if not copy.get("builds"):
                    copy["builds"] = fact["builds"]
        amendments.append(copy)
    return [one for one in premap if one["id"] not in superseded] + amendments


def selection(truth: dict, roots: dict, passed: list[str]) -> dict:
    relevant = {_norm_unit(unit) for group in truth["needs"] + truth["gaps"] for unit in group["units"]}
    selected = {_norm_unit(unit) for unit in passed}
    root_keys = {_norm_unit(unit) for unit in roots}
    return {"relevant": len(relevant), "relevant_passed": len(relevant & selected),
            "irrelevant": len(root_keys - relevant), "irrelevant_passed": len(selected - relevant)}


def selection_gate(before: dict, after: dict) -> dict:
    """Compare B and C for one model, using the thresholds fixed before either run."""
    previous = {row["case"]: row for row in before["cases"]}
    current = {row["case"]: row for row in after["cases"]}
    if previous.keys() != current.keys() or set(current) != set(cases.CASES):
        raise ValueError("the selection gate needs the same thirteen cases in both runs")
    if before["run"]["mode"] != "B" or after["run"]["mode"] != "C" or before["run"]["model"] != after["run"]["model"]:
        raise ValueError("the selection gate compares B and C for the same model")
    lost = [case for case in previous if current[case]["start_modules_covered"] < previous[case]["start_modules_covered"]]
    wanted, passed = after["all"]["relevant"], after["all"]["relevant_passed"]
    stray_before, stray_after = before["all"]["irrelevant_passed"], after["all"]["irrelevant_passed"]
    retained = wanted > 0 and 10 * passed >= 9 * wanted
    reduced = stray_before > 0 and 4 * stray_after <= 3 * stray_before
    complete = all(row["states"]["commands"] == "ran" for row in [*previous.values(), *current.values()]) and all(
        row["states"]["runnable"] == "ran" for row in current.values())
    return {"passed": complete and retained and reduced and not lost, "runs_complete": complete,
            "relevant_retained": retained, "irrelevant_reduced": reduced, "cases_with_start_loss": lost}


def run_state(record: dict | None) -> str | None:
    if record is None:
        return None
    if record["state"] == "ran" and any(gap["kind"] in {"box_engine_failed", "box_prompt_withheld", "box_answer_malformed",
                                                      "box_item_malformed"}
                                        for gap in record["gaps"]):
        return "partial"
    return record["state"]


def problems(truth: dict, roots: dict[str, str], project: Path) -> list[str]:
    """What of a `needed/` file does not hold on its project: a unit, a folder, a line."""
    found = []
    for name, entries in (("need", truth["needs"]), ("gap", truth["gaps"])):
        for index, one in enumerate(entries):
            found += [f"{name}[{index}]: unit {unit!r} is no unit of the graph" for unit in one["units"] if unit not in roots]
            if name == "need" and not (project / one["root"]).is_dir():
                found.append(f"{name}[{index}]: root {one['root']!r} is no folder")
            for cited in [one.get("declared_in") or one.get("at")] + [one[key]["declared_in"] for key in ("build", "prepare") if one.get(key)]:
                file, line, _ = place(cited)
                try:
                    lines = (project / file).read_text(encoding="utf-8", errors="replace").splitlines()
                except OSError:
                    lines = []
                if line is None or not 0 < line <= len(lines):
                    found.append(f"{name}[{index}]: {cited!r} is no line of the project")
    return found


def self_check() -> None:
    need = lambda **more: {"units": ["app"], "kind": "starts", "surface": "web", "root": ".", "argv": ["yarn", "dev"],  # noqa: E731
                           "declared_in": "package.json:24", **more}
    given = lambda **more: {"kind": "starts", "root": ".", "argv": None, "place": ("package.json", 24, True), **more}  # noqa: E731
    assert covers(given(), need()) and not covers(given(place=("package.json", 26, True)), need())  # a reader's line is exact
    assert not covers(given(place=("package.json", 26, False)), need())  # package.json is exact for everyone
    assert covers(given(place=("Makefile", 26, False)), need(declared_in="Makefile:24"))
    assert not covers(given(place=("package.json", 28, False)), need())
    assert covers(given(argv=["yarn", "dev"], place=None), need()) and not covers(given(root="web"), need())
    assert not covers(given(kind="tests"), need()) and not covers(given(surface="webview"), need())
    assert not covers(given(unit="lib"), need()) and covers(given(unit="app"), need())
    overlay = ["docker", "compose", "-f", "compose.yaml", "-f", "compose.extra.yaml"]
    service = need(argv=[*overlay, "up", "worker"], declared_in="compose.extra.yaml:8", exact_argv=True)
    build = {"root": service["root"], "argv": [*overlay, "build", "worker"],
             "declared_in": "compose.extra.yaml:10", "exact_argv": True}
    service["build"] = build
    proposal = given(argv=service["argv"], builds=[dict(build, place=None)])
    assert covers(proposal, service) and brings_part(proposal, service, "build")
    assert not covers(dict(proposal, argv=["docker", "compose", "-f", "compose.extra.yaml", "up", "worker"],
                           place=("compose.extra.yaml", 8, False)), service)
    assert not brings_part(dict(proposal, builds=[dict(build, argv=["docker", "compose", "build", "worker"],
                                                       place=("compose.extra.yaml", 10, False))]), service, "build")
    tool = need(surface=None, argv=["cargo", "run", "--bin", "tool", "--", "--version"], declared_in="Cargo.toml:1")
    assert covers(given(argv=["cargo", "run", "--bin", "tool"], place=None), tool)
    assert not covers(given(argv=["cargo", "run", "--bin", "tool"], place=None), need(argv=tool["argv"]))  # a web start keeps its words
    for answer in (["--help"], ["--", "--help"], ["--", "--version"]):  # either answering word, on either side
        assert covers(given(argv=["cargo", "run", "--bin", "tool", *answer], place=None), tool)
        plain = need(surface=None, argv=["cargo", "run", "--bin", "tool"])
        assert covers(given(argv=[*plain["argv"], *answer], place=None), plain)
    assert not covers(given(argv=["yarn", "dev", "--help"], place=None), need())  # a web start keeps its words
    spaces = cargo_workspaces({"workspace": [{"tool": "cargo", "root": ".", "members": ["tool", "core"]},
                                             {"tool": "gradle", "root": "android", "members": ["android/app"]}]})
    member = given(root="tool", argv=["cargo", "run", "--bin", "tool", "--help"], place=None)
    assert covers(member, tool, spaces) and not covers(member, tool)  # one workspace, as the pre-map states it
    assert not covers(dict(member, root="other"), tool, spaces)  # a folder outside it
    tested = need(kind="tests", surface=None, argv=["cargo", "test"], declared_in="Cargo.toml:1")
    assert not covers(given(kind="tests", root="tool", argv=["cargo", "test"], place=None), tested, spaces)
    assert not covers(given(root="tool", argv=["cargo", "run"], place=None), need(surface=None, argv=["cargo", "run"]),
                      spaces)  # no target: the package of its own folder
    truth = {"needs": [need(), need(argv=["make", "dev"], declared_in="Makefile:3"),  # two ways: one group
                       need(units=["app", "api"], surface=None, argv=["make", "up"], declared_in="Makefile:9",
                            build={"root": ".", "argv": ["make", "gen"], "declared_in": "Makefile:1"}),
                       need(kind="tests", surface=None, argv=["yarn", "test"], declared_in="package.json:30")],
             "gaps": [{"units": ["phone"], "kind": "starts", "why": "", "at": "a:1"}]}
    roots = {"app": "web", "api": "api", "phone": "phone", "docs": "docs"}
    build = {"root": ".", "argv": ["make", "gen"], "place": None}
    row = scored(truth, [given(argv=["make", "dev"], place=None), given(argv=["make", "up"], place=None, builds=[build]),
                         given(root="docs", argv=["x"], place=None), given(root="web", argv=["x"], place=None)], roots)
    assert (row["start_modules"], row["start_modules_covered"], row["surfaces"], row["surfaces_covered"]) == (2, 2, 3, 3), row
    assert (row["test_modules"], row["test_modules_covered"], row["builds"], row["builds_right"]) == (1, 0, 1, 1), row
    assert (row["starts_given"], row["starts_stray"], row["start_gap_only"]) == (4, 1, 1), row
    row = scored(truth, [given(argv=["make", "up"], place=None)], roots)  # the start with no build covers nothing
    assert (row["surfaces_covered"], row["builds"], row["builds_right"], row["starts_stray"]) == (0, 1, 0, 0), row
    row = scored(truth, [given(argv=["make", "up"], place=None, builds=[build], modules={"api": [None]})], roots)
    assert row["start_modules_covered"] == 1
    item = lambda **more: {"type": "start", "root": ".", "argv": None, "declared_in": None, **more}  # noqa: E731
    plan = box_commands({"output": {"modules": {"api": {"root": "api", "plan": [
        item(type="command", argv=["make", "gen"]), item(type="env"), item(argv=["make", "up"]),
        item(type="test", argv=["yarn", "test"], declared_in="package.json:30")]}}}}, Path("."))
    assert [(one["kind"], one["unit"], [part["argv"] for part in one["builds"]]) for one in plan] == [
        ("starts", "api", [build["argv"]]), ("tests", "api", [build["argv"]])], plan
    row = scored(truth, plan, roots)  # a v9 plan's start brings its unit's commands, and covers its unit alone
    assert (row["start_modules_covered"], row["builds_right"], row["test_modules_covered"]) == (1, 1, 0), row
    # the same start found by the pre-map too: the plan's, with the command its need asks to build, is kept beside it
    fact = {**given(argv=["make", "up"], place=None), "id": "starts:0", "surface": None, "builds": []}
    row = scored(truth, combined([fact], plan), roots)
    assert (row["start_modules_covered"], row["builds_right"]) == (1, 1), row
    assert scored(truth, [], roots)["start_modules_covered"] == 0
    manifest = b'{"name": "x",\n "scripts": {\n  "start": "a",\n  "start:dev.all": "b"\n },\n "main": "i.js"}'
    places = [json_line(manifest, one) for one in ("scripts.start", "scripts.start:dev.all", "main", "scripts.no", "name.x")]
    assert places == [3, 4, 6, None, None], places
    premap = premap_commands({
        "starts": [
            {"root": ".", "mode": "image", "runner": "docker", "argv": None,
             "declared_in": "compose.yaml#services.app"},
            {"root": ".", "mode": "dev", "argv": ["make", "dev"], "declared_in": "Makefile:3"},
            {"root": ".", "mode": "image", "runner": "docker", "argv": ["docker", "compose", "up", "app"],
             "declared_in": "compose.yaml#services.app"},
        ],
        "tests": [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml"}],
    }, Path("."))
    assert [one["id"] for one in premap] == ["starts:1", "starts:2", "tests:0"], premap
    assert [one["argv"] for one in premap[:2]] == [["make", "dev"], ["docker", "compose", "up", "app"]], premap
    print("self-check: the rules hold")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path, nargs="?")
    parser.add_argument("names", nargs="*")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="tell what of the ground truth does not hold on its project")
    mode.add_argument("--answers", type=Path, help="directory with the saved box records from ask.py --needed-run")
    parser.add_argument("--against", type=Path, help="score for run B to compare with the current run C")
    parser.add_argument("--self-check", action="store_true", help="assert the rules on made-up commands")
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    if asked.self_check:
        self_check()
        sys.exit(0)
    if asked.work is None:
        parser.error("the work folder of cases.py is needed")
    if asked.against and not asked.answers:
        parser.error("--against needs --answers")
    from daodan.core.delegated_tasks import commands as box
    from daodan.core.delegated_tasks import runnable
    rows, bad, run = [], 0, None
    for case in asked.names or cases.CASES:
        manifest = cases.manifest(case, asked.work)
        if not manifest.is_file():
            sys.exit(f"{case}: not analysed in {asked.work}: run cases.py first")
        truth = json.loads((NEEDED / f"{case}.json").read_text(encoding="utf-8"))
        roots = {row["unit"]: row["root"] for row in runnable.given(manifest)["modules"]}
        project = manifest.parents[1] / "project"
        if asked.check:
            found = problems(truth, roots, project)
            bad += len(found)
            print(f"{case}: {len(truth['needs'])} needs, {len(truth['gaps'])} gaps, {len(found)} problems", *found, sep="\n  ")
            continue
        record = box._premap(manifest)
        premap, spaces = premap_commands(record, project), cargo_workspaces(record)
        row = {"case": case, **scored(truth, premap, roots, spaces)}
        if asked.answers:
            answer = json.loads((asked.answers / f"{case}.json").read_text(encoding="utf-8"))
            identity = {field: answer[field] for field in ("mode", "model")}
            if run is not None and run != identity:
                parser.error("saved answers must belong to the same run and model")
            run = identity
            output = box_commands(answer["commands"], project)
            row.update(scored(truth, combined(premap, output), roots, spaces))
            row.update(selection(truth, roots, answer["units"]))
            row.update(answer["cost"], box_only=scored(truth, output, roots, spaces),
                       premap_only=scored(truth, premap, roots, spaces),
                       states={"commands": run_state(answer["commands"]), "runnable": run_state(answer.get("runnable"))})
        rows.append(row)
        print(json.dumps(rows[-1]))
    if asked.check:
        sys.exit(1 if bad else 0)
    total = {key: sum(row[key] for row in rows) for key in rows[0] if isinstance(rows[0][key], int)} if rows else {}
    if asked.answers and rows:
        for field in ("premap_only", "box_only"):
            total[field] = {key: sum(row[field][key] for row in rows) for key in rows[0][field]}
    print(json.dumps({"case": "all", **total}))
    source = asked.answers.name if asked.answers else "premap"
    result = {"given": source, "near": NEAR, "cases": rows, "all": total, **({"run": run} if run else {})}
    if asked.against:
        result["selection_gate"] = selection_gate(json.loads(asked.against.read_text(encoding="utf-8")), result)
        print(json.dumps(result["selection_gate"]))
    if asked.out:
        asked.out.parent.mkdir(parents=True, exist_ok=True)
        asked.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
