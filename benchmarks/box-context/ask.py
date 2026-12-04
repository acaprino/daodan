"""The box `commands` asked of a real model in two ways, its answer scored against the corpus' labels.

    python benchmarks/box-context/ask.py <work> --model sonnet --way single|index [--piece N] [--read N]
                                         [--out results/x.json] [--rescore] [case ...]

- `single`: today's box, one call on one prompt (`boxes.run` on `boxes.commands`).
- `index`: Daodan builds the context a unit at a time and the model chooses what to read. For each unit (a module of
  the graph, or the system for what no module holds) that has evidence (the files no code analyzer reads): a `pick`
  call on the unit's header (its line of the graph, its edges, entries and declared facts) and the index of its files
  (path and size, no text); then `read` calls on the files picked, each line after its number, as many files a call
  as `--piece` characters hold (a longer file in pieces), at most `--read` characters a unit. The answers are joined
  and checked as the box checks one (`boxes.commands.check`).

The engine is the box's `command` engine on `claude -p --model <model>` with no tool: the prompt on its input, in an
empty folder, masked by Secretlint first (`boxes.run`). What is counted is engine-neutral: the calls, the characters
sent (the instruction with its schema, and the context) and received. A label command the project writes is found
when the answer holds its words (`argv`, runs of white space as one), `strict` when in the same folder too, and
`placed` when a command of the answer cites its file within `NEAR` lines of its line: a label gives a script's body
where an answer may give the words that call it, and both are the same line. `--rescore` scores the answers kept in
`<work>` again, asking nothing.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402
from measure_context import PIECE, pieces, place, squeezed  # noqa: E402

NEAR = 3  # the lines around a cited line that count as it, as the box's check has it (`boxes.commands.NEAR`)

READ = 24_000  # the least characters of a unit's files the model may read: today's prompt holds at most 28,000
PICK = ("You help find every command of one software project: how it starts, tests, builds, prepares (installs, "
        "migrates, seeds, generates) and debugs, in every environment. You see one unit of the project (UNIT, a module "
        "of its graph, or the whole system) and FILES, the index of its files that may write such commands: each a "
        "path and its size in characters, no text. Choose the files to read, the most telling first: manifests, task "
        "runners, CI workflows, container and orchestration files, launch configurations, the documents that say "
        "how to run. You may read at most {read} characters in all.")
PICKED = {"type": "object", "additionalProperties": False, "required": ["files"],
          "properties": {"files": {"type": "array", "items": {"type": "string"}}}}
READS = ("\n- You read files of the unit, or pieces of them, each under `=== path ===` and each line after its number: "
         "declared_in is that path and the number of the line, has the text of that line. Give only what these lines "
         "write; propose nothing here.")


class Counted:
    """An engine with what it was sent and what it answered counted."""

    def __init__(self, engine):
        self.engine, self.NAME, self.lock = engine, engine.NAME, threading.Lock()
        self.calls = self.instruction = self.context = self.received = 0

    def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
        outcome = self.engine.run(task, say, cancelled)
        with self.lock:
            self.calls += 1
            self.instruction += len(task.get("system") or "")  # with the schema: an engine that decodes reads less
            self.context += len(task["prompt"])
            self.received += len(outcome.get("text") or "")
        return outcome


def engine_of(model: str) -> Counted:
    from daodan.core import boxes
    return Counted(boxes.engine_of({"engine": "command", "argv": ["claude", "-p", "--model", model, "--tools=",
                                                                  "--strict-mcp-config"]}, {}))


@contextlib.contextmanager
def snapshot(manifest: Path):
    """The snapshot's files as the box checks an answer against them, and the texts of its evidence by unit."""
    from daodan.core import modules
    from daodan.core.boxes import commands as box
    from daodan.core.module_inventory import _Inventory
    from daodan.core.snapshot_store import open_snapshot
    from daodan.ui import packet
    graph = box._graph(manifest)
    names = {module["id"]: module["name"] for module in graph.get("modules") or ()}
    with open_snapshot(manifest) as store:
        inventory, texts = _Inventory(store), {}

        def text(rel: str) -> str | None:
            try:
                return inventory.text(rel)
            except Exception:  # noqa: BLE001 - a file that is not text shows nothing
                return None
        for rel in inventory.files:
            unread = (store.get_file(rel) or {}).get("language") is None  # no code analyzer reads it
            if unread and not packet.is_secret_path(rel) and (text(rel) or "").strip():
                owners = modules.owners_of(graph, rel)
                texts.setdefault(names.get(owners[0], "") if owners else "", {})[rel] = text(rel)
        yield box.Project(frozenset(inventory.files), frozenset(inventory.directories), text), texts


def header(given: dict, unit: str) -> str:
    """The unit's part of the box's input: its module, edges, entries and the facts declared in its folder."""
    context = given["context"]
    module = next((one for one in context["modules"] if one["name"] == unit), None)
    lines = [f"UNIT: {unit or 'the whole system'}"]
    if module is None:
        lines += ["MODULES: " + ", ".join(f"{one['name']} @{one['root']}" for one in context["modules"])]
    else:
        lines += [" ".join(f"{key}={','.join(value) if isinstance(value, list) else value}"
                           for key, value in module.items() if value and key != "name")]
    lines += [f"EDGE: {edge['source']} -> {edge['target']} ({edge['kind']})" for edge in context["edges"]
              if module is None or unit in (edge["source"], edge["target"])][:20]
    lines += [f"ENTRY: {entry}" for entry in given["entries"].get(unit, ())]
    root = module["root"] if module else None
    lines += [f"DECLARED {fact}: {json.dumps(entry, separators=(',', ':'))}" for fact, entries in given["declared"].items()
              for entry in entries if module is None or entry.get("root") == root][:20]
    return "\n".join(lines)


def numbered(text: str, size: int) -> list[str]:
    """`text` in pieces of at most `size` characters, each line after its number in the file."""
    lines = "".join(f"{number}| {line}" for number, line in enumerate(text.splitlines(keepends=True), 1))
    return pieces(lines, size)


def asked(box, given: dict, engine) -> tuple[dict | None, list[dict]]:
    from daodan.core import boxes
    record = boxes.run(box, given, engine)
    return record["output"], record["gaps"] if record["state"] != "ran" else []


def packed(blocks: list[str], size: int) -> list[str]:
    """`blocks` joined in order into texts of at most `size` characters: as many files a call as it holds."""
    out, text = [], ""
    for block in blocks:
        if text and len(text) + len(block) > size:
            out, text = [*out, text], ""
        text += block
    return [*out, *([text] if text else [])]


def by_index(given: dict, engine, texts: dict, workers: int, piece: int, limit: int) -> tuple[dict, list[dict]]:
    from daodan.core import boxes
    from daodan.core.boxes import commands as box
    words = lambda one: one["text"]  # noqa: E731
    plain = lambda _given, output, _project: (output, [])  # noqa: E731
    pick = boxes.Box("commands-pick", 1, PICK.format(read=limit), PICKED, words, plain)
    read = boxes.Box("commands-read", 1, box.SYSTEM + READS, box.OUTPUT, words, plain)
    failed: list[dict] = []

    def unit(name: str) -> list[dict]:
        files, head = texts[name], header(given, name)
        index = [f"{rel} {len(text)}" for rel, text in sorted(files.items())]
        chosen: list[str] = []
        for part in pieces("\n".join(index) + "\n", piece - len(head)):
            output, gaps = asked(pick, {"text": f"{head}\nFILES:\n{part}"}, engine)
            failed.extend(gaps)
            chosen += [rel for rel in (output or {}).get("files", ()) if rel in files and rel not in chosen]
        answers, blocks, left = [], [], limit
        for rel in chosen:
            if len(files[rel]) > left:
                continue
            left -= len(files[rel])
            blocks += [f"=== {rel} ===\n{part}" for part in numbered(files[rel], piece - len(head) - len(rel) - 12)]
        for text in packed(blocks, piece - len(head) - 1):
            output, gaps = asked(read, {"text": f"{head}\n{text}"}, engine)
            failed.extend(gaps)
            answers += [output] if output else []
        return answers

    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        answers = [answer for found in pool.map(unit, sorted(texts)) for answer in found]
    joined, seen = {"commands": [], "environment": [], "gaps": []}, set()
    for answer in answers:
        for key, identity in (("commands", lambda one: (one["root"], *one["argv"], one["profile"])),
                              ("environment", lambda one: one["name"]), ("gaps", lambda one: json.dumps(one))):
            for one in answer[key]:
                if (key, identity(one)) not in seen:
                    seen.add((key, identity(one)))
                    joined[key].append(one)
    return joined, failed


def line_of(declared_in: str) -> int | None:
    line = declared_in.rpartition(":")[2]  # `path:line` or `path`: a text with no grammar
    return int(line) if line.isdecimal() and ":" in declared_in else None


def scored(case: str, output: dict | None) -> dict:
    labels = [one for one in json.loads((cases.EXAMPLES / case / "commands.json").read_text(encoding="utf-8"))["commands"]
              if one.get("declared_in")]
    answered = [one for one in (output or {}).get("commands", ()) if one["source"] != "proposal"]
    said = {squeezed(" ".join(one["argv"])) for one in answered}
    strict = {(one["root"].strip("./") or ".", squeezed(" ".join(one["argv"]))) for one in answered}
    wanted = {squeezed(" ".join(one["argv"])) for one in labels}
    cited = {(place(one["declared_in"]), line_of(one["declared_in"]) or 0) for one in answered if one["declared_in"]}
    return {"labels": len(labels), "found": sum(squeezed(" ".join(one["argv"])) in said for one in labels),
            "strict": sum(((one.get("root") or ".").strip("./") or ".", squeezed(" ".join(one["argv"]))) in strict
                          for one in labels),
            "placed": sum(any(file == place(one["declared_in"]) and abs(line - (line_of(one["declared_in"]) or line)) <= NEAR
                              for file, line in cited) for one in labels),
            "answered": len(answered), "right": sum(words in wanted for words in said),
            "proposed": len((output or {}).get("commands", ())) - len(answered)}


def kept_at(case: str, work: Path, model: str, way: str, piece: int) -> Path:
    return work / case / f"answer-{way}-{f'{piece}-' if way == 'index' else ''}{model}.json"


def run(case: str, work: Path, model: str, way: str, workers: int, piece: int, limit: int) -> dict:
    from daodan.core import boxes
    from daodan.core.boxes import commands as box
    manifest = cases.analysed(case, work)
    given, engine, began = box.given(manifest), engine_of(model), time.time()
    with snapshot(manifest) as (project, texts):
        if way == "single":
            record = boxes.run(box.BOX, given, engine, project)
            output, gaps = record["output"], record["gaps"]
        else:
            joined, failed = by_index(given, engine, texts, workers, piece, limit)
            output, dropped = box.check(given, joined, project)
            gaps = [*failed, *dropped]
    kept_at(case, work, model, way, piece).write_text(json.dumps({"output": output, "gaps": gaps}, indent=1), encoding="utf-8")
    kinds: dict = {}
    for gap in gaps:
        kinds[gap["kind"]] = kinds.get(gap["kind"], 0) + 1
    return {"case": case, "way": way, "model": model, **scored(case, output), "calls": engine.calls,
            "instruction": engine.instruction, "context": engine.context,
            "received": engine.received, "seconds": round(time.time() - began), "gaps": kinds}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--way", choices=("single", "index"), required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--piece", type=int, default=PIECE, help="the characters of a call's context")
    parser.add_argument("--read", type=int, help="the characters of a unit's files the model may read")
    parser.add_argument("--rescore", action="store_true", help="score the kept answers again, asking nothing")
    parser.add_argument("--out", type=Path)
    said = parser.parse_args()
    limit, work = said.read or max(READ, said.piece), said.work.resolve()
    rows = json.loads(said.out.read_text(encoding="utf-8"))["rows"] if said.rescore else []
    for row in rows:
        if "failed" not in row:
            answer = json.loads(kept_at(row["case"], work, said.model, said.way, said.piece).read_text(encoding="utf-8"))
            row.update(scored(row["case"], answer["output"]))
    for name in () if said.rescore else said.names or cases.CASES:
        try:
            rows.append(run(name, work, said.model, said.way, said.workers, said.piece, limit))
        except Exception as error:  # noqa: BLE001 - one case that fails stops no other, and is said
            rows.append({"case": name, "way": said.way, "model": said.model, "failed": f"{type(error).__name__}: {error}"})
        print(json.dumps(rows[-1]), flush=True)
        if said.out:
            said.out.write_text(json.dumps({"piece": said.piece, "read": limit, "rows": rows}, indent=1) + "\n", encoding="utf-8")
    if said.rescore:
        said.out.write_text(json.dumps({"piece": said.piece, "read": limit, "rows": rows}, indent=1) + "\n", encoding="utf-8")
