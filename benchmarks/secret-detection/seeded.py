"""The values of Secretlint's own tests, written in the contexts a project uses, and which rule finds them where.

    python -I benchmarks/secret-detection/seeded.py <work> [--out results.json]

The values come from Secretlint's tests at `TAG` (`packages/@secretlint/core/test/builtin/rules/<rule>/snapshots/
ng.*`): for each message a rule reports on one line, the text of its range. Each value is written once per context
in `<work>/seeded/<context>/`, and the scanners of `measure.py` read the folders. The results hold no value: the rule,
the message, the sha256 of the value and, per context, whether each scanner found it.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = "v14.1.0"
SOURCE = "https://github.com/secretlint/secretlint"
RULES = "packages/@secretlint/core/test/builtin/rules"
SKIPPED = ("pattern", "filter-comments")  # need options of their own, or report no secret
# The contexts: a file name and the line that holds the value.
CONTEXTS = {
    "bare": ("notes.txt", "{v}"),
    "env": (".env", "API_KEY={v}"),
    "env_quoted": (".env", 'API_KEY="{v}"'),
    "yaml": ("config.yaml", "credentials:\n  token: {v}"),
    "json": ("settings.json", '{{"token": "{v}"}}'),
    "python": ("settings.py", "TOKEN = '{v}'"),
    "javascript": ("client.js", 'const token = "{v}";'),
    "comment": ("main.go", "// token: {v}"),
    "url_query": ("links.md", "https://api.example.com/v1/items?key={v}&page=2"),
    "bearer": ("request.http", "Authorization: Bearer {v}"),
    "commas": ("data.csv", "name,{v},2026-12-15"),
    "inside": ("app.ts", 'const url = `https://host/?token={v}`;'),
}


def _measure():
    spec = importlib.util.spec_from_file_location("secret_measure", HERE / "measure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source(work: Path) -> Path:
    folder = work / f"secretlint-{TAG}"
    if not folder.is_dir():
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", TAG, SOURCE, str(folder)], check=True,
                       timeout=600)
    return folder


def values(repository: Path) -> list[dict]:
    """One value per message of each rule, from the rule's failing snapshots: the text of the reported range."""
    seen: dict[str, dict] = {}
    for output in sorted((repository / RULES).glob("*/snapshots/ng.*/output.json")):
        rule = output.parts[-4]
        if rule in SKIPPED:
            continue
        inputs = sorted(output.parent.glob("input*"))
        if len(inputs) != 1:
            continue
        units = inputs[0].read_text(encoding="utf-8", errors="replace").encode("utf-16-le", "surrogatepass")
        for message in json.loads(output.read_text())["messages"]:
            start, end = message["range"]
            value = units[2 * start:2 * end].decode("utf-16-le", "replace")
            key = f"{message['ruleId']}/{message.get('messageId', '')}"
            if "\n" in value or "\r" in value or key in seen:
                continue
            seen[key] = {"rule": key, "value": value, "snapshot": f"{rule}/{output.parent.name}"}
    return list(seen.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("work", type=Path)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    work = arguments.work.resolve()
    measure = _measure()
    found = values(source(work))
    seeded = work / "seeded"
    rows = {item["rule"]: {"sha256": hashlib.sha256(item["value"].encode()).hexdigest()[:16],
                           "length": len(item["value"]), "snapshot": item["snapshot"], "contexts": {}}
            for item in found}
    for context, (name, line) in CONTEXTS.items():
        for index, item in enumerate(found):
            folder = seeded / context / f"{index:03d}"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(line.format(v=item["value"]) + "\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(seeded)], check=True)
    subprocess.run(["git", "-C", str(seeded), "add", "-A", "-f"], check=True)
    files = measure.tracked(seeded)
    scans = {
        "daodan": measure.secretlint(measure.tool("secretlint-14.1.0", work), measure.CONFIGS["daodan"], seeded, files),
        "canary": measure.secretlint(measure.tool("secretlint-14.1.0", work), measure.CONFIGS["canary"], seeded, files),
        "betterleaks": measure.betterleaks(measure.tool("betterleaks", work), seeded, work),
        "trufflehog": measure.trufflehog(measure.tool("trufflehog", work), seeded),
    }
    hits = {scanner: {item["file"].rsplit("/", 1)[0] for item in items} for scanner, items in scans.items()}
    for context in CONTEXTS:
        for index, item in enumerate(found):
            folder = f"{context}/{index:03d}"
            rows[item["rule"]]["contexts"][context] = sorted(s for s in scans if folder in hits[s])
    misses = {context: sorted(rule for rule, row in rows.items()
                              if "canary" in row["contexts"]["bare"] and "canary" not in row["contexts"][context])
              for context in CONTEXTS if context != "bare"}
    summary = {"values": len(rows), "found_bare": {s: sum(s in r["contexts"]["bare"] for r in rows.values())
                                                   for s in scans},
               "canary_context_misses": {c: len(m) for c, m in misses.items()}}
    print(json.dumps(summary, indent=1))
    if arguments.out:
        arguments.out.parent.mkdir(parents=True, exist_ok=True)
        arguments.out.write_text(json.dumps({"tag": TAG, "summary": summary, "misses": misses, "values": rows},
                                            indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
