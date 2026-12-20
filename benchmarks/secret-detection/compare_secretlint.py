"""Secretlint's rules in Daodan's engine against Secretlint's own executable, on the same texts (rule 21 of the README).

    python -I benchmarks/secret-detection/compare_secretlint.py <work> --snapshots <secretlint checkout at the tag>

Two measures, each with the rules `secret-rules.json` names in `secretlint` and nothing else:
- the snapshot inputs of Secretlint's own tests (`packages/@secretlint/core/test/builtin/rules/*/snapshots/*/input.*`
  in a checkout of the pinned tag): the rule and the range in UTF-16 units of every finding, engine and executable;
- the corpus cases measured into `<work>` by `measure.py`: the file, rule and value of every finding, against the
  `canary` findings `measure.py` kept in each case's `secrets.json` (Secretlint's executable, `canary.secretlintrc.json`),
  and the engine's time over the tracked files.

Nothing of a project runs. The executable is `measure.py`'s pinned release (`TOOLS`), started in a folder of its own.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from daodan.core import secret_mask  # noqa: E402
from daodan.secrets import engine, patterns, secretlint  # noqa: E402

_spec = importlib.util.spec_from_file_location("measure", HERE / "measure.py")
measure = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(measure)


def secretlint_engine() -> engine.Engine:
    """The engine with Secretlint's rules alone, read from the pinned package."""
    return engine.Engine(patterns.rules_of(patterns.entries(patterns.load(), "secretlint", patterns.catalogue("secretlint"))))


def _executable_findings(program: Path, config: Path, name: str, text: str) -> list[tuple[str, int, int]]:
    run = subprocess.run([str(program), f"--secretlintrc={config}", "--format=json", f"--stdinFileName={name}"],
                         input=text.encode("utf-8"), capture_output=True, cwd=program.parent,
                         env=measure._environment(), timeout=120)
    if run.returncode not in (0, 1):
        raise RuntimeError(f"secretlint exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
    return sorted((message["ruleId"].removeprefix(secretlint.PREFIX), *message["range"])
                  for result in json.loads(run.stdout) for message in result["messages"])


def snapshots(scanner: engine.Engine, program: Path, root: Path) -> dict:
    """`{same, different: [...]}` over the snapshot inputs under `root`."""
    register = patterns.load()["secretlint"]
    same, different = 0, []
    with tempfile.TemporaryDirectory() as folder:
        config = Path(folder) / "secretlintrc.json"
        config.write_text(json.dumps({"rules": [{"id": rule} for rule in register]}), encoding="utf-8")
        for case in sorted(root.glob("packages/@secretlint/core/test/builtin/rules/*/snapshots/*")):
            for path in sorted(case.glob("input.*")):
                try:
                    text = path.read_text(encoding="utf-8").removeprefix("﻿")
                except UnicodeDecodeError:
                    continue
                theirs = _executable_findings(program, config, path.name, text)
                found = scanner.findings(text, path.name)
                units = secret_mask._units(text, {offset for item in found for offset in (item.start, item.end)})
                ours = sorted((item.rule.removeprefix("secretlint:"), units[item.start], units[item.end])
                              for item in found)
                if ours == theirs:
                    same += 1
                else:
                    different.append({"input": str(path.relative_to(root)), "secretlint": theirs, "engine": ours})
    return {"same": same, "different": different}


def corpus(scanner: engine.Engine, work: Path) -> dict:
    """`{cases, secretlint_findings, seconds, different: {case: ...}}` over the cases measured into `work`."""
    different, findings, seconds, cases = {}, 0, 0.0, 0
    for case in sorted(path for path in work.iterdir() if (path / "secrets.json").is_file()):
        project = case / "project"
        theirs = collections.Counter(
            (item["file"], item["rule"].split("/")[1].removeprefix("secretlint-rule-"), item["value"])
            for item in json.loads((case / "secrets.json").read_text(encoding="utf-8"))["canary"])
        ours: collections.Counter = collections.Counter()
        start = time.monotonic()
        for name in measure.tracked(project):
            data = (project / name).read_bytes()
            if b"\0" in data[:8192]:
                continue
            text = data.decode("utf-8", "replace").removeprefix("﻿")
            for item in scanner.findings(text, name):
                ours[(name, item.rule.removeprefix("secretlint:"), text[item.start:item.end])] += 1
        seconds += time.monotonic() - start
        cases, findings = cases + 1, findings + sum(theirs.values())
        if ours != theirs:  # values stay in `<work>`: the results hold their count only
            different[case.name] = {"secretlint_only": sum((theirs - ours).values()),
                                    "engine_only": sum((ours - theirs).values())}
    return {"cases": cases, "secretlint_findings": findings, "seconds": round(seconds, 1), "different": different}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("work", type=Path)
    parser.add_argument("--snapshots", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    work = arguments.work.resolve()
    scanner = secretlint_engine()
    result = {"snapshots": snapshots(scanner, measure.tool("secretlint-14.1.0", work), arguments.snapshots.resolve()),
              "corpus": corpus(scanner, work)}
    print(json.dumps({"snapshots": {"same": result["snapshots"]["same"],
                                    "different": len(result["snapshots"]["different"])},
                      "corpus": {**result["corpus"], "different": len(result["corpus"]["different"])}}))
    if arguments.out:
        arguments.out.parent.mkdir(parents=True, exist_ok=True)
        arguments.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
