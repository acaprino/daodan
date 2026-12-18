"""The catalogues' own negative examples in Daodan's engine (rule 22 of the README): what the engine masks in a text a
catalogue gives as no secret.

    python -I benchmarks/secret-detection/false_positives.py [--catalogue FILE ...] [--out results/false-positives.json]

The examples, each at the version `daodan.secrets.patterns` pins and checked by its sha256: Kingfisher's and Titus's
`negative_examples` of every rule; Betterleaks's `fps` of every rule, written in Go beside the rule in
`cmd/generate/config/rules/*.go` of its module (read with tree-sitter's Go grammar; an example the Go code builds, a
call or a concatenation, is counted and not read). Each runs alone in the engine with all its rules and placeholders
(`patterns.scanner`). The result names each masked example by catalogue, rule (Betterleaks: its Go file) and number,
with the rules that mask it, the sha256 of what they mask, and the cause: `own` (a rule of the same catalogue, which
drops the value with a filter of its own the engine does not run) or `other` (only other catalogues' rules: each
catalogue gives the text as no secret of its own rules). No text of an example is written. `--catalogue`: files
already fetched, each taken by its sha256. Nothing of any catalogue runs.
"""
from __future__ import annotations

import argparse
import ast
import collections
import hashlib
import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from daodan.secrets import patterns  # noqa: E402

# Betterleaks's module as the Go module proxy keeps it, at the version of its catalogue: its rules' examples.
BETTERLEAKS_MODULE = ("https://proxy.golang.org/github.com/betterleaks/betterleaks/@v/v1.10.1.zip",
                      "0c59df039f31bbb51e4eea186572896467d0983b32f0fabd3f7dbd07eceeef35")
RESULT = HERE / "results" / "false-positives.json"


def _fetched(url: str, sha256: str, fetched: list[Path]) -> bytes:
    for path in fetched:
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == sha256:
            return data
    from daodan.formats import catalog  # its HTTPS-only, size-capped, sha256-checked download
    with tempfile.TemporaryDirectory() as folder:
        return catalog._download(url, Path(folder) / "file", sha256=sha256, max_bytes=patterns.MAX_BYTES).read_bytes()


def _go_strings(source: bytes, name: bytes) -> tuple[list[str], int]:
    """The string literals of every `<name> := []string{...}` in a Go file, and how many elements are no literal."""
    from tree_sitter_language_pack import get_parser
    read, skipped = [], 0
    stack = [get_parser("go").parse(source).root_node]
    while stack:  # depth-first walk of the syntax tree
        node = stack.pop()
        stack.extend(node.children)
        if node.type != "short_var_declaration" or node.child_by_field_name("left").text != name:
            continue
        for literal in node.child_by_field_name("right").named_children:
            body = literal.child_by_field_name("body") if literal.type == "composite_literal" else None
            for element in body.named_children if body is not None else ():
                value = element.named_children[0] if element.named_children else element
                if value.type == "interpreted_string_literal":
                    read.append(ast.literal_eval(value.text.decode("utf-8")))  # Go's escapes are Python's here
                elif value.type == "raw_string_literal":
                    read.append(value.text.decode("utf-8")[1:-1])
                else:
                    skipped += 1
    return read, skipped


def negatives(fetched: list[Path]) -> tuple[list[tuple[str, str, str]], int]:
    """`(catalogue, rule, text)` of every negative example, and how many of Betterleaks's are built by its Go code."""
    import yaml
    found = []
    for text in patterns.files("kingfisher", fetched):
        for rule in yaml.safe_load(text.decode("utf-8"))["rules"]:
            found += [("kingfisher", rule["id"], example) for example in rule.get("negative_examples") or []]
    with zipfile.ZipFile(io.BytesIO(patterns.files("titus", fetched)[0])) as module:
        for name in sorted(module.namelist()):
            if "/pkg/rule/rules/" in name and name.endswith(".yml"):
                for rule in yaml.safe_load(module.read(name))["rules"]:
                    found += [("titus", rule["id"], example) for example in rule.get("negative_examples") or []]
    skipped = 0
    with zipfile.ZipFile(io.BytesIO(_fetched(*BETTERLEAKS_MODULE, fetched))) as module:
        for name in sorted(module.namelist()):
            if "/cmd/generate/config/rules/" in name and name.endswith(".go") and not name.endswith("_test.go"):
                read, built = _go_strings(module.read(name), b"fps")
                found += [("betterleaks", name.rsplit("/", 1)[1], example) for example in read]
                skipped += built
    return found, skipped


def measure(found: list[tuple[str, str, str]]) -> list[dict]:
    """Each masked example: its key (`catalogue:rule#n`, n from 1 in the catalogue's order), the rules, the sha256 of
    what they mask and the cause."""
    scanner, numbers, masked = patterns.scanner(by_origin=True), collections.Counter(), []
    for source, rule, text in found:
        numbers[(source, rule)] += 1
        findings = scanner.findings(text, "example.txt")
        if not findings:
            continue
        by = sorted({finding.rule.partition("#")[0] for finding in findings})
        own = any(name.split(":", 1)[0] == source for name in by)
        masked.append({"example": f"{source}:{rule}#{numbers[(source, rule)]}", "rules": by,
                       "values": sorted({hashlib.sha256(text[f.start:f.end].encode("utf-8")).hexdigest()[:16]
                                         for f in findings}),
                       "cause": "own" if own else "other"})
    return masked


def check_settings(found: list[tuple[str, str, str]]) -> None:
    """Replay the same texts where the scoped rules actually apply. Keep all raw examples private."""
    paths = (".env", "settings.py", "config.py", "build.gradle", "settings.xml", "compose.yaml")
    scoped = {rule.name for rule in patterns.rules(by_origin=True) if rule.check in ("configured_literal", "mnemonic")}
    scanner = patterns.scanner(by_origin=True)
    if not scoped:
        raise ValueError("no scoped credential rules to check")
    for index, (source, rule, text) in enumerate(found):
        for path in paths:
            hits = {hit.rule for hit in scanner.findings(text, path)} & scoped
            if hits:
                raise ValueError(f"review negative #{index} {source}:{rule} under {path} with {sorted(hits)}")
    print(f"Scoped credential negatives passed {len(found) * len(paths)} checks across {len(paths)} paths")


def result(fetched: list[Path], *, settings: bool = False) -> dict:
    found, skipped = negatives(fetched)
    if settings:
        check_settings(found)
    masked = measure(found)
    return {"examples": dict(collections.Counter(source for source, _, _ in found)), "built_by_go_code": skipped,
            "masked": dict(collections.Counter(item["example"].split(":", 1)[0] for item in masked)),
            "causes": dict(collections.Counter(item["cause"] for item in masked)), "found": masked}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalogue", action="append", type=Path, default=[])
    parser.add_argument("--out", type=Path, default=RESULT)
    parser.add_argument("--check-settings", action="store_true", help="also replay negatives under configuration paths")
    arguments = parser.parse_args(argv)
    measured = result(arguments.catalogue, settings=arguments.check_settings)
    arguments.out.write_text(json.dumps(measured, indent=1) + "\n", encoding="utf-8")
    print({key: measured[key] for key in ("examples", "built_by_go_code", "masked", "causes")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
