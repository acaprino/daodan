"""The catalogues' own negative examples in Daodan's engine (rule 22 of the README): what the engine masks in a text a
catalogue gives as no secret.

    python -I benchmarks/secret-detection/false_positives.py [--catalogue FILE ...] [--out results/false-positives.json]

The examples, each at the version `daodan.secrets.patterns` pins and checked by its sha256: Kingfisher's and Titus's
`negative_examples` of every rule; Betterleaks's tests that expect no finding (`rulebuilder.NoMatch`,
`NoMatchComponent`, a `config.RuleTest` whose `Expect` is empty), written in Go beside each rule in `rules/` of its
module (read with tree-sitter's Go grammar; a test whose text the Go code builds, a call of another function or a
concatenation, is counted and not read). Each runs alone in the engine with all its rules and placeholders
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

# Betterleaks's module as the Go module proxy keeps it, at the version of its catalogue: its rules' tests.
BETTERLEAKS_MODULE = ("https://proxy.golang.org/github.com/betterleaks/betterleaks/v2/@v/v2.0.3.zip",
                      "f7b73616889d009d57f07b0c1359db4ec9f8384fe4a187f3bc079cadb8028718")
# Betterleaks's builders of a rule's test (`internal/rulebuilder/tests.go`), each with whether it expects a finding.
TEST_BUILDERS = {b"rulebuilder.Match": True, b"rulebuilder.MatchComponent": True, b"rulebuilder.NoMatch": False,
                 b"rulebuilder.NoMatchComponent": False}
RESULT = HERE / "results" / "false-positives.json"
NAME = "example.txt"  # the file an example is read as, when its catalogue names none


def _fetched(url: str, sha256: str, fetched: list[Path]) -> bytes:
    for path in fetched:
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == sha256:
            return data
    from daodan.formats import catalog  # its HTTPS-only, size-capped, sha256-checked download
    with tempfile.TemporaryDirectory() as folder:
        return catalog._download(url, Path(folder) / "file", sha256=sha256, max_bytes=patterns.MAX_BYTES).read_bytes()


def _go_string(node) -> str | None:
    """The value of a Go string literal, `None` for anything else (what the Go code builds)."""
    while node is not None and node.type == "literal_element" and node.named_children:
        node = node.named_children[0]
    if node is not None and node.type == "interpreted_string_literal":
        return ast.literal_eval(node.text.decode("utf-8"))  # Go's escapes are Python's here
    if node is not None and node.type == "raw_string_literal":
        return node.text.decode("utf-8")[1:-1].replace("\r", "")  # Go drops a raw string's carriage returns
    return None


def _fields(literal) -> dict[bytes, object]:
    """The keyed elements of a Go composite literal's body (`literal_value`), by key."""
    fields = {}
    for element in literal.named_children:
        if element.type == "keyed_element" and len(element.named_children) == 2:
            key, value = element.named_children
            wrapped = value.type == "literal_element" and value.named_children
            fields[key.text] = value.named_children[0] if wrapped else value
    return fields


def _expected(test) -> tuple[str, list[str], str | None] | None:
    """`(input, secrets, path)` of a `config.RuleTest` literal's body: no secret when its `Expect` is empty, as
    Betterleaks reads it (`config/rule.go`), and the file's path its `Attributes` give, if any; `None` when the Go code
    builds a part of it."""
    fields = _fields(test)
    text, expect, path = _go_string(fields.get(b"Input")), fields.get(b"Expect"), None
    if text is None or expect is None or expect.type != "composite_literal":
        return None
    attributes = fields.get(b"Attributes")
    if attributes is not None:
        body = attributes.child_by_field_name("body") if attributes.type == "composite_literal" else None
        given = {_go_string(key): _go_string(value) for key, value in (
            element.named_children for element in (body.named_children if body is not None else [None])
            if element is not None and element.type == "keyed_element" and len(element.named_children) == 2)}
        if body is None or None in given or None in given.values():
            return None
        path = given.get("path")
    secrets = []
    for element in expect.child_by_field_name("body").named_children:
        finding = element.named_children[0] if element.type == "literal_element" and element.named_children else element
        body = finding.child_by_field_name("body") if finding.type == "composite_literal" else finding
        secret = _go_string(_fields(body).get(b"Secret")) if body is not None and body.type == "literal_value" else None
        if secret is None:
            return None
        secrets.append(secret)
    return text, secrets, path


def _go_tests(source: bytes) -> tuple[list[tuple[str, list[str], str | None]], int]:
    """The tests of Betterleaks's rules in a Go file, each `(input, secrets, path)`, no secret where the input must
    produce no finding: `rulebuilder.Match` and the other builders (`TEST_BUILDERS`), and `config.RuleTest` literals,
    written out or in a `[]config.RuleTest`, with the file's path their `Attributes` give; and how many tests the Go
    code builds, where it writes them, which are counted and not read."""
    from tree_sitter_language_pack import get_parser
    read, built = [], 0
    stack = [get_parser("go").parse(source).root_node]
    while stack:  # depth-first walk of the syntax tree
        node = stack.pop()
        stack.extend(node.children)
        if node.type == "call_expression" and node.child_by_field_name("function").text in TEST_BUILDERS:
            values = [_go_string(argument) for argument in node.child_by_field_name("arguments").named_children[1:]]
            if not values or None in values:
                built += 1
            else:
                read.append((values[0], values[1:], None))
        elif node.type == "composite_literal" and node.child_by_field_name("type").text in (
                b"config.RuleTest", b"[]config.RuleTest"):
            tests = [node.child_by_field_name("body")]
            if node.child_by_field_name("type").text == b"[]config.RuleTest":  # its elements, their type left out
                tests = [element.named_children[0] for element in tests[0].named_children
                         if element.type == "literal_element" and element.named_children
                         and element.named_children[0].type == "literal_value"]
                built += sum(element.type == "literal_element" and bool(element.named_children)
                             and element.named_children[0].type == "call_expression"
                             and element.named_children[0].child_by_field_name("function").text not in TEST_BUILDERS
                             for element in node.child_by_field_name("body").named_children)
            for test in tests:
                found = _expected(test)
                if found is None:
                    built += 1
                else:
                    read.append(found)
    return read, built


def negatives(fetched: list[Path]) -> tuple[list[tuple[str, str, str, str]], int]:
    """`(catalogue, rule, text, file name)` of every negative example, and how many of Betterleaks's are built by its
    Go code. The file name is the path a Betterleaks test gives, else `example.txt`."""
    import yaml
    found = []
    for text in patterns.files("kingfisher", fetched):
        for rule in yaml.safe_load(text.decode("utf-8"))["rules"]:
            found += [("kingfisher", rule["id"], example, NAME) for example in rule.get("negative_examples") or []]
    with zipfile.ZipFile(io.BytesIO(patterns.files("titus", fetched)[0])) as module:
        for name in sorted(module.namelist()):
            if "/pkg/rule/rules/" in name and name.endswith(".yml"):
                for rule in yaml.safe_load(module.read(name))["rules"]:
                    found += [("titus", rule["id"], example, NAME) for example in rule.get("negative_examples") or []]
    skipped = 0
    with zipfile.ZipFile(io.BytesIO(_fetched(*BETTERLEAKS_MODULE, fetched))) as module:
        for name in sorted(module.namelist()):
            folder, _, rule = name.partition("/rules/")
            if rule and folder.count("/") == 3 and not rule.startswith("gen/") and name.endswith(".go") \
                    and not name.endswith("_test.go"):
                read, built = _go_tests(module.read(name))
                found += [("betterleaks", rule, text, path or NAME) for text, secrets, path in read if not secrets]
                skipped += built
    return found, skipped


def measure(found: list[tuple[str, str, str, str]]) -> list[dict]:
    """Each masked example: its key (`catalogue:rule#n`, n from 1 in the catalogue's order), the rules, the sha256 of
    what they mask and the cause."""
    scanner, numbers, masked = patterns.scanner(by_origin=True), collections.Counter(), []
    for source, rule, text, name in found:
        numbers[(source, rule)] += 1
        findings = scanner.findings(text, name)
        if not findings:
            continue
        by = sorted({finding.rule.partition("#")[0] for finding in findings})
        own = any(name.split(":", 1)[0] == source for name in by)
        masked.append({"example": f"{source}:{rule}#{numbers[(source, rule)]}", "rules": by,
                       "values": sorted({hashlib.sha256(text[f.start:f.end].encode("utf-8")).hexdigest()[:16]
                                         for f in findings}),
                       "cause": "own" if own else "other"})
    return masked


def check_settings(found: list[tuple[str, ...]]) -> None:
    """Replay the same texts (`(catalogue, rule, text, …)`) where the scoped rules actually apply. Keep all raw
    examples private."""
    paths = (".env", "settings.py", "config.py", "build.gradle", "settings.xml", "compose.yaml")
    scoped = {rule.name for rule in patterns.rules(by_origin=True) if rule.check in ("configured_literal", "mnemonic")}
    scanner = patterns.scanner(by_origin=True)
    if not scoped:
        raise ValueError("no scoped credential rules to check")
    for index, (source, rule, text, *_name) in enumerate(found):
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
    return {"examples": dict(collections.Counter(item[0] for item in found)), "built_by_go_code": skipped,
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
