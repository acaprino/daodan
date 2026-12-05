"""The commands Daodan gives, scored against the ground truth of `needed/` with the rules of the README («Il punteggio»).

    python benchmarks/box-context/score.py <work> [--check] [--out results/score-premap.json] [case ...]
    python benchmarks/box-context/score.py --self-check

Run A, the reference: the starts and tests of the pre-map record, which the dynamic step reads when no model has
answered (`dynamic._proposed`). Nothing of a project runs and no model is asked: the records are those `cases.py` left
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
from measure_context import squeezed  # noqa: E402

NEEDED = Path(__file__).resolve().parent / "needed"
NEAR = 3  # the lines around a line a model cites that count as it (`ask.NEAR`); a reader's place is exact
ANSWERS = ("--version", "--help")  # what a label adds to a command line to make it answer and leave (README)


def folder(root: str | None) -> str:
    return posixpath.normpath(root or ".")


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


def same(given: dict, wanted: dict, plain: bool = False) -> bool:
    """`given` is the command `wanted`: the same folder, and the same words or the same line. With `plain`, the
    answering word of `wanted` (`ANSWERS`, and the `--` before it) is no part of its words."""
    if folder(given.get("root")) != folder(wanted.get("root")):
        return False
    words = list(wanted.get("argv") or ())
    forms = {squeezed(" ".join(words))}
    if plain and words and words[-1] in ANSWERS:
        forms.add(squeezed(" ".join(words[:-2] if words[-2:-1] == ["--"] else words[:-1])))
    if given.get("argv") and squeezed(" ".join(given["argv"])) in forms:
        return True
    file, line, exact = given.get("place") or ("", None, False)
    there, at, _ = place(wanted.get("declared_in"))
    return bool(file) and file == there and line is not None and at is not None and abs(line - at) <= (0 if exact else NEAR)


def covers(command: dict, need: dict) -> bool:
    if command["kind"] != need["kind"]:
        return False
    if command.get("surface") and command["surface"] != need["surface"]:
        return False  # one with no surface covers a need of any
    if command.get("unit") and command["unit"] not in need["units"]:
        return False  # one with no unit stands for the units of the need it covers
    return same(command, need, plain=need["kind"] == "starts" and need["surface"] is None)


def scored(truth: dict, commands: list[dict], roots: dict[str, str]) -> dict:
    """The counts of a case: `truth` is its `needed/` file, `roots` the folder of each unit."""
    found = {index: [one for one in commands if covers(one, need)] for index, need in enumerate(truth["needs"])}
    brings = lambda index, key: [one for one in found[index]  # noqa: E731
                                 if any(same(part, truth["needs"][index][key]) for part in one.get(key + "s") or ())]
    # a start that asks for a build is covered by a command that brings that build (README, «La misura principale»)
    by = {index: brings(index, "build") if need.get("build") else found[index] for index, need in enumerate(truth["needs"])}
    group = lambda need: {(unit, need["kind"], need["surface"]) for unit in need["units"]}  # noqa: E731
    groups = set().union(*map(group, truth["needs"]))
    covered = set().union(*(group(need) for index, need in enumerate(truth["needs"]) if by[index]))
    units = lambda kind, of: {unit for unit, one, _ in of if one == kind}  # noqa: E731

    def right(key: str) -> tuple[int, int]:
        """Of the needs a command gives the words or the line of and that ask for a `key` (build, prepare), those a
        command brings it with."""
        asked = [index for index, need in enumerate(truth["needs"]) if need.get(key) and found[index]]
        return len(asked), sum(bool(brings(index, key)) for index in asked)

    starts = [one for one in commands if one["kind"] == "starts"]
    interest = {folder(roots[unit]) for one in truth["needs"] + truth["gaps"] for unit in one["units"] if unit in roots}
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


def premap_commands(record: dict, project: Path) -> list[dict]:
    """The starts and tests of a pre-map record as `scored` reads them; a start the record says needs a build brings
    the record's builds."""
    builds = [{"root": one.get("root"), "argv": one.get("argv"), "place": place(one.get("declared_in"), project)}
              for one in record.get("builds") or ()]
    return [{"kind": kind, "root": one.get("root"), "argv": one.get("argv"), "surface": one.get("surface"),
             "place": place(one.get("declared_in"), project), "builds": builds if one.get("needs_build") else []}
            for kind in ("starts", "tests") for one in record.get(kind) or ()]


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
    assert covers(given(place=("package.json", 26, False)), need())  # a model's is near
    assert not covers(given(place=("package.json", 28, False)), need())
    assert covers(given(argv=["yarn", "dev"], place=None), need()) and not covers(given(root="web"), need())
    assert not covers(given(kind="tests"), need()) and not covers(given(surface="webview"), need())
    assert not covers(given(unit="lib"), need()) and covers(given(unit="app"), need())
    tool = need(surface=None, argv=["cargo", "run", "--bin", "tool", "--", "--version"], declared_in="Cargo.toml:1")
    assert covers(given(argv=["cargo", "run", "--bin", "tool"], place=None), tool)
    assert not covers(given(argv=["cargo", "run", "--bin", "tool"], place=None), need(argv=tool["argv"]))  # a web start keeps its words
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
    assert scored(truth, [], roots)["start_modules_covered"] == 0
    manifest = b'{"name": "x",\n "scripts": {\n  "start": "a",\n  "start:dev.all": "b"\n },\n "main": "i.js"}'
    places = [json_line(manifest, one) for one in ("scripts.start", "scripts.start:dev.all", "main", "scripts.no", "name.x")]
    assert places == [3, 4, 6, None, None], places
    print("self-check: the rules hold")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path, nargs="?")
    parser.add_argument("names", nargs="*")
    parser.add_argument("--check", action="store_true", help="tell what of the ground truth does not hold on its project")
    parser.add_argument("--self-check", action="store_true", help="assert the rules on made-up commands")
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    if asked.self_check:
        self_check()
        sys.exit(0)
    if asked.work is None:
        parser.error("the work folder of cases.py is needed")
    from daodan.core.boxes import commands as box
    from daodan.core.boxes import runnable
    rows, bad = [], 0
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
        rows.append({"case": case, **scored(truth, premap_commands(box._premap(manifest), project), roots)})
        print(json.dumps(rows[-1]))
    if asked.check:
        sys.exit(1 if bad else 0)
    total = {key: sum(row[key] for row in rows) for key in rows[0] if key != "case"} if rows else {}
    print(json.dumps({"case": "all", **total}))
    if asked.out:
        asked.out.write_text(json.dumps({"given": "premap", "near": NEAR, "cases": rows, "all": total}, indent=1) + "\n",
                             encoding="utf-8")
