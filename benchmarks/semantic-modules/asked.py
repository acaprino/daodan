"""The answers of a benchmark's model, asked with the product's own call and kept, one line each: a kept answer is never asked again.

`Asked(path).ask(case, step, repeat, system, schema, text)` goes through Mukade (`DAODAN_MUKADE`) to the endpoint of
`.mukade/endpoints.json`. After a stop, the same command goes on from the first answer that is not there.
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO), str(REPO / "tests")]

PROFILE, EFFORT, SECONDS, TRIES = "janura-bench", "low", 900, 2
LIMIT = 16384  # tokens of one answer (`max_output` of the endpoint): what a lost one is taken to have cost, because nobody says it
CUT = 290  # seconds: a call is cut off on the way after five minutes, so one that ends later was too long an answer, not a closed gateway
NO_ANSWER = ("unreachable", "withheld")  # the road failed, not the model: the gateway is closed, or the text could not be masked


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.is_file() else []


def digest(system: str, schema: dict, text: str) -> str:
    """The name of a question, which its answer keeps: another instruction, schema or text is another question."""
    return hashlib.sha256(json.dumps([system, schema, text]).encode()).hexdigest()[:16]


class Asked:
    """The kept answers, by project, step and repetition, and the way to a new one."""

    def __init__(self, answers: Path) -> None:
        self.answers = answers
        self.kept = {(row["case"], row["step"], row["repeat"]): row for row in rows(answers)}
        self.lock = threading.Lock()

    def ask(self, case: str, step: str, repeat: int, system: str, schema: dict, text: str, **more: object) -> dict:
        """The answer to this very question. A lost one is asked once more, and what both cost stays in the row."""
        asked = digest(system, schema, text)
        if row := self.kept.get((case, step, repeat)):
            if row["question"] != asked:
                raise SystemExit(f"{case} {step} {repeat}: the kept answer is to another question")
            return row
        row = {"case": case, "step": step, "repeat": repeat, "question": asked, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               **more, "seconds": 0, "input": 0, "output": 0, "lost": []}
        for _ in range(TRIES):
            got = _turn(step, system, schema, text)
            cut = got["ended"] == "unreachable" and got["seconds"] > CUT
            if got["ended"] in NO_ANSWER and not cut:
                raise SystemExit(f"{case} {step} {repeat}: {got['ended']}, nothing kept")
            for name in ("seconds", "input", "output"):
                row[name] += got[name]
            row["answer"] = got["answer"]
            if got["ended"] == "done":
                break
            row["lost"] += [got["ended"]] * (2 if cut else 1)
            if cut:  # the engine asks a cut call again by itself
                break
        with self.lock:
            self.kept[case, step, repeat] = row
            self.answers.parent.mkdir(exist_ok=True)
            with self.answers.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(case, step, repeat, row["seconds"], "s", row["output"], "tokens", *row["lost"], flush=True)
        return row


def _turn(step: str, system: str, schema: dict, text: str) -> dict:
    """One call with the product's own runner: masked, with no tool, the answer checked against its schema."""
    import llm_gateway
    from daodan.core import delegated_tasks, secret_mask

    with tempfile.TemporaryDirectory(prefix="semantic-modules-") as folder:
        engine = llm_gateway.remote_engine(PROFILE, seconds=SECONDS, data_dir=Path(folder))
        engine.effort = EFFORT
        started, log = time.time(), Path(folder) / "calls.jsonl"
        got = delegated_tasks.turn(engine, "".join(c if c.isalnum() else "_" for c in step), system, schema, text, mask=secret_mask.mask_prompt, log=log)
        calls = rows(log)
    answer, ended = got["answer"], got["ended"]
    if ended == "done":
        answer, _ = delegated_tasks.well_formed(answer, schema)
        ended = "done" if answer is not None else "malformed"
    return {"ended": ended, "answer": answer, "seconds": round(time.time() - started),
            "input": sum(call.get("input_tokens") or 0 for call in calls), "output": sum(call.get("output_tokens") or 0 for call in calls)}
