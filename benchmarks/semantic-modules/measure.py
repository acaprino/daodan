"""Which request to a model finds the modules of a project, against lists written from the source.

    python benchmarks/semantic-modules/measure.py take <case> <project folder> <its snapshot> [<repository> <commit>]     what a question can show
    python benchmarks/semantic-modules/measure.py ask <calls at once> <way>,... <case>:<repeat> ...     [PROJECTS=<their folders> for `-docs`]
    python benchmarks/semantic-modules/measure.py files <way>,... <case> ...          the answers against lists/ by their files
    python benchmarks/semantic-modules/measure.py pairs <folder> <way>,... <case> ... the pages for the judges (JUDGE.md)
    python benchmarks/semantic-modules/measure.py keep <folder> [second]              their verdicts, checked, in results/
    python benchmarks/semantic-modules/measure.py meaning <way>,... <case> ...        the answers against lists/ by what the modules do
    python benchmarks/semantic-modules/measure.py rule <case> ...                     what the decision rule of README.md says on them
    python benchmarks/semantic-modules/measure.py agree                               how far the second judge agrees with the first
    pytest --noconftest benchmarks/semantic-modules/test_modules.py

A way is the question that names the modules (`one`, `every`, `fine`), what it shows beside the names of the files (`-uses`, `-groups`,
`-declares`, `-docs`) and whether a picture is drawn over its list (`+picture`): `every`, `every-uses`, `fine+picture`. `folders` asks nothing:
it takes every folder for a module. `ask` goes through Mukade (`DAODAN_MUKADE`) to the endpoint of `.mukade/endpoints.json`, keeps every
answer in results/answers.jsonl and never asks a kept one again: after a stop, the same command goes on from there.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO)]

import judged  # noqa: E402
import modules_by_words as by_words  # noqa: E402
import questions  # noqa: E402
import rule  # noqa: E402
from asked import LIMIT, Asked, rows  # noqa: E402
from judged import f1  # noqa: E402
from rule import REPEATS  # noqa: E402

FOLDERS = "folders"
ANSWERS, VERDICTS, SECOND = (HERE / "results" / name for name in ("answers.jsonl", "verdicts.jsonl", "second-judge.jsonl"))


def case_of(case: str) -> dict:
    return json.loads((HERE / "cases" / f"{case}.json").read_text(encoding="utf-8"))


def written(case: str) -> dict:
    return json.loads((HERE / "lists" / f"{case}.json").read_text(encoding="utf-8"))


def run(asked: Asked, case: str, way: str, repeat: int) -> None:
    """The whole request: which folders are not the software, the first question, and the picture where the way has one."""
    known, (first, _, drawn) = case_of(case), way.partition("+")
    shown = by_words.lines(known["files"])
    scope = asked.ask(case, "scope", repeat, questions.SCOPE, questions.SCHEMAS["scope"], questions.folders(shown))
    folders = questions.named(shown, scope["answer"])
    question, _, what = first.partition("-")
    project = Path(os.environ["PROJECTS"], case) if what == "docs" else None
    system, text = questions.first(question, what, shown, questions.outside(shown, folders), known, project)
    row = asked.ask(case, first, repeat, system, questions.SCHEMAS[question], text, apart=folders)
    listed = by_words.entries((row["answer"] or {}).get("modules") or [])
    if drawn and listed:
        asked.ask(case, way, repeat, questions.PICTURE, questions.SCHEMAS["picture"], questions.fine_list(listed))


def ask(width: int, ways: list[str], jobs: list[tuple[str, int]]) -> None:
    """`width` calls at once at most. The ways of one repetition share its first answers, so they go one after the other."""
    asked = Asked(ANSWERS)

    def one(job: tuple[str, int]) -> None:
        for way in ways:
            run(asked, job[0], way, job[1])

    with ThreadPoolExecutor(width) as pool:
        for _ in pool.map(one, jobs):
            pass


def made(asked: Asked, case: str, way: str, repeat: int) -> list[dict] | None:
    """The modules of a way with their files. A lost list is empty, a lost picture leaves the list as it is, None was never asked."""
    shown = by_words.lines(case_of(case)["files"])
    if way == FOLDERS:
        return [{"name": one["folder"], "does": "", "files": set(one["files"]), "parts": []} for one in shown if "folder" in one] if repeat == 1 else None
    first = asked.kept.get((case, way.partition("+")[0], repeat))
    if first is None:
        return None
    listed = by_words.entries((first["answer"] or {}).get("modules") or [])
    picture = (asked.kept.get((case, way, repeat)) or {}).get("answer") if "+" in way else None
    own = by_words.gather(shown, listed, questions.outside(shown, first["apart"]))
    return by_words.with_files(by_words.picture(listed, (picture or {}).get("boxes") or ()), listed, shown, own)


def cost(asked: Asked, case: str, way: str, repeat: int) -> tuple[int, int]:
    """Seconds and tokens, read and written, of every call of the way. A lost answer counts the whole limit."""
    steps = [] if way == FOLDERS else ["scope", way.partition("+")[0], *([way] if "+" in way else [])]
    spent = [row for step in steps if (row := asked.kept.get((case, step, repeat)))]
    return sum(row["seconds"] for row in spent), sum(row["input"] + row["output"] + LIMIT * len(row["lost"]) for row in spent)


def table(asked: Asked, counts: dict[tuple[str, str, int], dict]) -> None:
    """For each way: every repetition over all its projects, then the mean F1 of the repetitions, whole and project by project."""
    for way in dict.fromkeys(way for _, way, _ in counts):
        mine, whole = {(case, repeat): Counter(count) for (case, other, repeat), count in counts.items() if other == way}, []
        for repeat in sorted({repeat for _, repeat in mine}):
            total = sum((count for (_, other), count in mine.items() if other == repeat), Counter())
            spent = [cost(asked, case, way, repeat) for case, other in mine if other == repeat]
            files = total["placed"] + total["misplaced"] + total["nowhere"]
            whole.append(f1(total))
            print(f"{way:18} {repeat} | {len(spent)} projects | there {total['there']:3} of {total['written']} {total['there'] / total['written']:.0%}"
                  + (f", in parts {total['split']}, in a wider one {total['in_wider']}" if "gone" in total else "") + " | "
                  f"boxes {total['boxes']:3} right {total['right'] / max(1, total['boxes']):.0%} | F1 {100 * f1(total):.1f} | "
                  + (f"files placed {total['placed'] / files:.0%}, misplaced {total['misplaced'] / files:.0%} | " if files else "") +
                  f"{sum(s for s, _ in spent) / len(spent):.0f} s, {sum(t for _, t in spent) / len(spent):.0f} tokens each")
        by_case = defaultdict(list)
        for (case, _), count in mine.items():
            by_case[case].append(f1(count))
        print(f"{way:18} mean F1 {100 * sum(whole) / len(whole):.1f}, by project: " + ", ".join(f"{case} {100 * sum(got) / len(got):.0f}" for case, got in by_case.items()))


def by_files(asked: Asked, ways: list[str], cases: list[str]) -> dict:
    out = {}
    for case, way, repeat in _wanted(ways, cases):
        if (mine := made(asked, case, way, repeat)) is not None:
            got = by_words.by_files(mine, by_words.written(written(case), case_of(case)["files"]))
            out[case, way, repeat] = {"written": got["written"], "there": got["seen"], "boxes": got["boxes"], "right": got["confirmed"]}
    return out


def by_meaning(asked: Asked, ways: list[str], cases: list[str]) -> dict:
    """A lost list has no verdict and shows nothing: its modules are missed, not skipped."""
    said = {(row["case"], row["way"], row["repeat"]): row for row in rows(VERDICTS)}
    out = {}
    for case, way, repeat in _wanted(ways, cases):
        if row := said.get((case, way, repeat)):
            true = by_words.written(written(case), case_of(case)["files"])
            out[case, way, repeat] = {**judged.by_meaning(row["verdicts"], row["written"]),
                                      **by_words.placed(made(asked, case, way, repeat) or [], true, judged.tied(row["verdicts"], row["written"]))}
        elif made(asked, case, way, repeat) == []:
            out[case, way, repeat] = {"written": sum(not module["inside"] for module in written(case)["modules"])}
    return out


def _wanted(ways: list[str], cases: list[str]) -> Iterator[tuple[str, str, int]]:
    return ((case, way, repeat) for way in ways for case in cases for repeat in REPEATS)


def pairs(asked: Asked, folder: Path, ways: list[str], cases: list[str]) -> None:
    """One page for each list with something in it, beside the written one, and which is which in key.json."""
    folder.mkdir(parents=True, exist_ok=True)
    key = {}
    for case, way, repeat in _wanted(ways, cases):
        if mine := made(asked, case, way, repeat):
            page, letter = judged.pair(case, f"{way}/{repeat}", mine, judged.as_tree(written(case)))
            name = f"{case}.{hashlib.sha256(f'{case}/{way}/{repeat}'.encode()).hexdigest()[:6]}"
            (folder / f"{name}.md").write_text(page, encoding="utf-8")
            key[name] = {"case": case, "way": way, "repeat": repeat, "written": letter}
    (folder / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")


def keep(folder: Path, kept: Path) -> None:
    """Every page needs a whole verdict file. A verdict on a list that was judged before is not taken twice."""
    before = {(row["case"], row["way"], row["repeat"]) for row in rows(kept)}
    new = []
    for name, key in json.loads((folder / "key.json").read_text(encoding="utf-8")).items():
        verdicts = json.loads((folder / f"{name}.verdict.json").read_text(encoding="utf-8"))["verdicts"]
        if bad := judged.wrong((folder / f"{name}.md").read_text(encoding="utf-8"), verdicts):
            raise SystemExit(f"{name}: {bad}")
        if (key["case"], key["way"], key["repeat"]) not in before:
            new.append({**key, "verdicts": verdicts})
    with kept.open("a", encoding="utf-8") as stream:
        stream.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in new)


def decide(asked: Asked, cases: list[str]) -> None:
    """The rule of README.md on these projects, with the figures each point rests on."""
    counts = by_meaning(asked, [*rule.REQUESTS, "every+picture"], cases)
    spent = {way: sum(cost(asked, case, way, repeat)[1] for case in cases for repeat in REPEATS) for way in rule.REQUESTS}
    said = rule.decided(counts, spent, cases)
    mean, stands = said["mean"], said["request"]
    print("1. the request, from the cheapest: " + ", ".join(f"{way} {mean[way]['f1']:.1f} ({spent[way] / len(cases) / len(REPEATS):.0f} tokens)" for way in said["order"]))
    print(f"   {stands}; without each project in turn: " + ", ".join(f"{case} {way}" for case, way in said["without"].items()))
    for way, passes in said["show"].items():
        plain = way.partition("-")[0]
        print(f"2. {way}: {mean[way]['f1'] - mean[plain]['f1']:+.1f} points on {plain}, higher in {rule.higher(mean[way], mean[plain])} projects: {'shown' if passes else 'not shown'}")
    print(f"3. the picture: {mean['every+picture']['f1'] - mean['every']['f1']:+.1f} points on every: {'drawn' if said['picture'] else 'not drawn'}")
    print(f"4. {stands} shows {mean[stands]['shown']:.0%} of the written modules, {mean[stands]['right']:.0%} of its boxes are right: "
          + ("the map draws the list" if said["drawn"] else "the list is a proposal"))


def agree() -> None:
    first = {(row["case"], row["way"], row["repeat"]): row for row in rows(VERDICTS)}
    both = [(first[key]["verdicts"], row["verdicts"], row["written"]) for row in rows(SECOND) if (key := (row["case"], row["way"], row["repeat"])) in first]
    said = judged.agreement(both)
    print(f"{len(both)} lists, {said.pop('entries')} entries, Cohen's kappa: " + ", ".join(f"{name} {value:.2f}" for name, value in said.items()))


def software(project: Path, db: sqlite3.Connection, excluded: dict[str, str]) -> list[str]:
    """The files of the project's own code: what the analysis reads and every other name Linguist calls programming or markup, so a language
    no reader knows is shown too. Without binary, generated and documentation files, tests and copied libraries. A label `linguist-vendored`
    of the project itself keeps nothing out: projects also use it to hide a language from their statistics."""
    from daodan.core import file_inventory, semantic_store
    from daodan.core.source_files import iter_walked, relative_to_root
    from daodan.core.tree_scope import Perimeter
    from daodan.formats import linguist_name, linguist_type

    def left_out(file: str) -> bool:
        why = next((excluded[at] for at in (file, *(f"{up}/" for up in PurePosixPath(file).parents)) if at in excluded), None)
        return bool(why) and (why != "vendored" or file_inventory._holds(why, file, None)) or semantic_store._is_test_path(file)

    read = {file for file, in db.execute("select path from files")}
    named = {relative_to_root(path, project) for path in iter_walked(project, Perimeter(project))
             if any(linguist_type(name) in ("programming", "markup") for name in linguist_name(path))}
    return sorted(file for file in read | named if not left_out(file))


def take(case: str, project: Path, analysis: Path, *source: str) -> None:
    """The files of the project's own code, with the ones each uses and the names it declares, from a finished analysis. A project of
    `examples/` says its repository and its commit there."""
    if not source:
        pinned = json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8"))
        source = pinned["repo"], pinned["commit"]
    excluded = {one["path"]: one["why"] for one in json.loads((analysis / "entry-points.json").read_text(encoding="utf-8"))["binding"]["excluded"]}
    db = sqlite3.connect(f"file:{analysis}/manifest.sqlite?mode=ro", uri=True)
    files = software(project.resolve(), db, excluded)
    shown = by_words.lines(files)
    at = {file: number for number, line in enumerate(shown, 1) if "name" in line for file in line["files"]}
    declares, uses = defaultdict(dict), defaultdict(Counter)
    for file, name, kind in db.execute("select file, name, kind from meta_symbols order by file, start"):
        if file in at and "." not in name and kind not in ("rule", "at-rule"):
            declares[at[file]][name] = None
    for a, b, times in db.execute("select source, target, 1 from sem_edges union all select r.file, d.file, count(*) from sem_references r "
                                  "join sem_declarations d on d.id = r.target_id where r.kind = 'call' and r.file <> d.file group by 1, 2"):
        if a in at and b in at and at[a] != at[b]:
            uses[at[a]][at[b]] += times
    used = Counter(other for to in uses.values() for other in to)
    telling = max(12, len(at) // 20)  # a file that more lines than this use says nothing about which ones belong together
    known = {"repository": source[0], "commit": source[1], "files": files,
             "uses": {line: [other for other, _ in to.most_common() if used[other] <= telling][:6] for line, to in uses.items()},
             "declares": {line: list(names)[:6] for line, names in declares.items()}}
    (HERE / "cases" / f"{case}.json").write_text(json.dumps(known, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main(command: str, *given: str) -> None:
    if command == "take":
        return take(given[0], Path(given[1]), Path(given[2]), *given[3:])
    if command == "keep":
        return keep(Path(given[0]), SECOND if given[1:] == ("second",) else VERDICTS)
    if command == "agree":
        return agree()
    if command == "ask":
        return ask(int(given[0]), given[1].split(","), [(case, int(repeat)) for case, repeat in (one.split(":") for one in given[2:])])
    asked = Asked(ANSWERS)
    if command == "pairs":
        return pairs(asked, Path(given[0]), given[1].split(","), list(given[2:]))
    if command == "rule":
        return decide(asked, list(given))
    table(asked, {"files": by_files, "meaning": by_meaning}[command](asked, given[0].split(","), list(given[1:])))


if __name__ == "__main__":
    main(*sys.argv[1:])
