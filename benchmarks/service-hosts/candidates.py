"""Count candidate call sites under the rule sets of candidates.md. Run through Modal, never run a project."""
import json
from pathlib import Path, PurePosixPath
import resource
import time

import pytest

CASES = json.loads(Path(__file__).with_name("cases.json").read_bytes())
# String nodes and their literal parts by grammar, as the retired `registry_hosts.py` listed them.
GRAMMARS = {".py": "python", ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript",
            ".ts": "typescript", ".tsx": "tsx", ".mts": "typescript", ".cts": "typescript", ".cs": "csharp",
            ".ex": "elixir", ".exs": "elixir", ".go": "go", ".java": "java", ".kt": "kotlin", ".kts": "kotlin",
            ".php": "php", ".rs": "rust"}
STRING_NODES = {"python": ("string",), "javascript": ("string", "template_string"),
                "typescript": ("string", "template_string"), "tsx": ("string", "template_string"),
                "csharp": ("string_literal", "interpolated_string_expression"), "elixir": ("string",),
                "go": ("interpreted_string_literal", "raw_string_literal"), "java": ("string_literal",),
                "kotlin": ("string_literal",), "php": ("string", "encapsed_string"),
                "rust": ("string_literal", "raw_string_literal")}
CONTENT = {"quoted_content", "string_content", "string_fragment", "string_literal_content",
           "interpreted_string_literal_content", "raw_string_literal_content"}
QUIET = {"string_start", "string_end", "escape_sequence"}
SETS = ("A", "AB", "ABC")
CONTEXT = 3  # lines on each side of a site in the rows a model would receive
LABEL = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-")


def _hostname(token: str) -> bool:
    # A name of dot-separated labels with an alphabetic last label: the shape of a hostname, no list of suffixes.
    labels = token.split(".")
    return (len(labels) > 1 and labels[-1].isalpha() and len(labels[-1]) > 1
            and all(label and len(label) < 64 and set(label) <= LABEL and label[0] != "-" and label[-1] != "-"
                    for label in labels))


def rules(fixed: str, interpolated: bool) -> str:
    """The letters of the rules of candidates.md that `fixed`, a string's literal text, satisfies."""
    found = "A" if "://" in fixed else ""
    if not any(c.isspace() for c in fixed):
        token = []
        for char in fixed + "/":
            if char in LABEL or char == ".":
                token.append(char)
            else:
                if _hostname("".join(token).strip(".")):
                    found += "B"
                    break
                token = []
    if fixed.startswith("/") and (interpolated or "/" in fixed[1:]):
        found += "C"
    return found


def sites(grammar: str, source: bytes):
    """`(first line, last line, rule letters)` of each string node of `source` that satisfies a rule."""
    from daodan.core.languages import _treesitter as ts

    pair = ts.get_parser(grammar)
    if pair is None:
        raise LookupError(ts.load_failure(grammar) or f"{grammar} grammar unavailable")
    root = pair[0].parse(source).root_node
    for node in ts.nodes_of_types(grammar, root, STRING_NODES[grammar]):
        parts = [child for child in node.named_children if child.type not in QUIET]
        fixed = "".join(child.text.decode("utf-8", "replace") for child in parts if child.type in CONTENT)
        if letters := rules(fixed, any(child.type not in CONTENT for child in parts)):
            yield node.start_point[0] + 1, node.end_point[0] + 1, letters


@pytest.mark.parametrize("case", CASES, ids=[c["repo"] for c in CASES])
def test_candidates(tmp_path, case):
    from measure import fetch_sources

    project = tmp_path / "input"
    project.mkdir()
    fetch_sources(project, case["repo"], case["commit"])
    started = time.perf_counter()
    count = dict.fromkeys(SETS, 0)
    size = dict.fromkeys(SETS, 0)
    hit = {name: {"site": False, "proof": False} for name in SETS}
    files = unreadable = 0
    proofs = case["proof"] if isinstance(case["proof"], list) else [case["proof"]]  # a mixed site has several
    for path in sorted(project.rglob("*")):
        grammar = GRAMMARS.get(path.suffix.lower())
        if grammar is None or not path.is_file():
            continue
        files += 1
        source = path.read_bytes()
        lines = source.split(b"\n")
        labelled = PurePosixPath(path.relative_to(project).as_posix()) == PurePosixPath(case["path"])
        try:
            found = list(sites(grammar, source))
        except (LookupError, ValueError, RecursionError):
            unreadable += 1
            continue
        for first, last, letters in found:
            for name in SETS:
                if not set(letters) & set(name):
                    continue
                count[name] += 1
                size[name] += sum(len(line) + 1 for line in lines[max(first - 1 - CONTEXT, 0):last + CONTEXT])
                if labelled:
                    hit[name]["site"] |= first <= case["line"] <= last
                    hit[name]["proof"] |= any(first <= line <= last for line in proofs)
    assert (project / case["path"]).is_file()
    print("CAND-CASE", json.dumps({
        "case": CASES.index(case) + 1, "repo": case["repo"], "files": files, "unreadable": unreadable,
        "count": count, "bytes": size, "hit": hit, "ms": round((time.perf_counter() - started) * 1000),
        "kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}), flush=True)


def test_rules():
    assert rules("https://example.org/a", False) == "AB"
    assert rules("api.github.com", False) == "B"
    assert rules("https://", True) == "A"
    assert rules("/repos/", True) == "C"
    assert rules("/v1/chat", False) == "C"
    assert rules("/health", False) == ""
    assert rules("see api.github.com now", False) == ""
    assert rules("1.2.3", False) == ""
    assert rules("plain", False) == ""
