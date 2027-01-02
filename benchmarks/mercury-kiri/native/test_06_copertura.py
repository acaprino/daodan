"""What steps 1-4 state in Daodan's container, where the files alone do not settle a difference of the corpus.

By hand only, on `windows-containers.yml`, one item per case so that a lost one runs again alone:

    benchmarks/mercury-kiri/native/test_06_copertura.py::test_real_case[caprine]

`STATED` holds what a case must state after the reading of its containers and runtimes was corrected, as its own files
write it. `INCOMPLETE` names the sources that did not end in both revisions of the recorded pair: their items say why.
`anything-llm` exports each installed package with its folder, because one of them changed between the two revisions and
the record kept only the count. Every item writes `<case>.log`: names, versions, paths and the first line of an error,
without addresses, quoted commands or values.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "benchmarks" / "module-discovery")]
import discovery  # noqa: E402

SMOKE = "DAODAN_COVERAGE_SMOKE"
STATED = {  # case: its images, and its runtimes as (tool, version, file)
    "beszel": ({"alpine", "nvidia/cuda"}, set()),
    "caprine": (set(), {("node", "lts/hydrogen", ".nvmrc")}),
    "elk": (set(), {("node", "lts/*", "docs/.nvmrc")}),
    "full-stack-fastapi": ({"ghcr.io/astral-sh/uv"}, {("python", "3.14", "backend/Dockerfile")}),
    "litestar-fullstack": ({"gcr.io/distroless/cc-debian12", "ghcr.io/astral-sh/uv", "oven/bun"}, set()),
    "opengist": ({"golang", "node"}, set()),
    "pyfa": (set(), {("python", "3.14", ".github/workflows/build.yml")}),
    "sharex": (set(), {("dotnet", "11.0.x", ".github/workflows/build.yml")}),
}
INCOMPLETE = {
    "bootzooka": ("npm-installed", "tsc"), "eshop": ("npm", "npm-installed"),
    "gin-vue-admin": ("buildkit", "compose", "go", "make", "mercury-ci", "npm", "npm-installed"),
    "litestar-fullstack": ("buildkit",), "microbin": ("buildkit",), "navidrome": ("npm-installed", "tsc"),
    "nowinandroid": ("gradle",), "nx-examples": ("npm-installed", "nx", "tsc"),
    "plausible": ("buildkit", "npm-installed", "tsc"), "polar": ("tsc",), "wallabag": ("buildkit",),
}
INSTALLED = ("anything-llm",)
CASES = sorted({*STATED, *INCOMPLETE, *INSTALLED})
ENDED = ("ran", "not_needed")
CAUSES = ("source_failed", "source_unavailable", "model_failed", "model_not_run", "restore_failed", "toolchain_unavailable",
          "manifest_unreadable")
# An error's line is plain text, with no grammar: what can quote an address, a command or a value leaves it.
ADDRESS = re.compile(r"[a-z][a-z0-9+.-]*://[^\s'\"`]+", re.I)
QUOTED = re.compile(r"`[^`]{24,}`|'[^']{24,}'|\"[^\"]{24,}\"|\[[^\]]{24,}\]")
VALUE = re.compile(r"(?<=[=:])\S*[A-Za-z0-9+/_-]{24,}\S*")


def first_line(text) -> str:
    line = next((one.strip() for one in str(text or "").splitlines() if one.strip()), "")
    line = ADDRESS.sub(lambda found: f"<{urlsplit(found[0]).hostname or 'address'}>", line)
    return VALUE.sub("<value>", QUOTED.sub("<quoted>", line))[:240]


def name_of(source) -> str:
    """`buildkit` of `buildkit@v0.35.1`: a revision of the tool does not change which source it is."""
    return str(source or "").partition("@")[0]


def outline(record: dict, installed: bool) -> dict:
    """The part of `premap.json` that the recorded differences are about."""
    sources = {name_of(row["source"]): {key: row[key] for key in ("state", "seconds") if key in row}
               | ({"error": first_line(row["reason"])} if row.get("reason") else {})
               for row in record.get("sources", ()) if row.get("state") != "not_needed"}
    causes = [{"kind": gap["kind"], "source": name_of(gap.get("source")), "path": gap.get("path"),
               "error": first_line(gap.get("detail"))} for gap in record.get("gaps", ()) if gap.get("kind") in CAUSES]
    images = {(row["name"], row.get("version"), row["declared_in"].partition("#")[0], *sorted(map(name_of, row.get("sources", ()))))
              for row in record.get("packages", ()) if row["ecosystem"] == "docker"}
    runtimes = {(row["tool"], str(row.get("version") or ""), str(row.get("declared_in") or "").partition("#")[0])
                for row in record.get("toolchains", ())}
    restores = [{"root": one["root"], "partial": bool(one.get("partial")), "packages": len(one["installed"]),
                 **({"installed": sorted([row.get("name"), row.get("version"), row.get("location")] for row in one["installed"])}
                    if installed else {})} for one in record.get("node_installations", ())]
    return {"sources": sources, "causes": causes[:60], "gaps": dict(Counter(gap["kind"] for gap in record.get("gaps", ()))),
            "images": sorted(images, key=str), "runtimes": sorted(runtimes), "restores": restores}


def differences(case: str, held: dict) -> list[str]:
    images, runtimes = STATED.get(case, (set(), set()))
    found = {row[0] for row in held["images"]}
    said = [f"no image {name}" for name in sorted(images - found)]
    said += [f"no runtime {' '.join(row)}" for row in sorted(runtimes - {tuple(row) for row in held["runtimes"]})]
    for name in INCOMPLETE.get(case, ()):
        source = held["sources"].get(name)
        if source and source["state"] not in ENDED and not (
                source.get("error") or any(row["source"] == name and row["error"] for row in held["causes"])):
            said.append(f"{name} is {source['state']} and says no cause")
    return said


@pytest.mark.skipif(os.environ.get(SMOKE) != "1", reason=f"set {SMOKE}=1 to run a real container")
@pytest.mark.timeout(5400)  # the workflow's own ends pytest on Windows with the later cases; polar once took 52 minutes
@pytest.mark.parametrize("case", CASES)
def test_real_case(tmp_path, case):
    source = json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8"))
    discovery.checkout(tmp_path / "project", source)
    measured = discovery.measure(tmp_path / "project", tmp_path / "map", fast_scan=False)
    record = tmp_path / "map" / "premap.json"
    held = outline(json.loads(record.read_text(encoding="utf-8")), case in INSTALLED) if record.is_file() else None
    wrong = differences(case, held) if held else ["step 4 wrote no record"]
    log = {"case": case, "commit": source["commit"], "state": measured["state"], "seconds": measured["seconds"],
           "incomplete_before": INCOMPLETE.get(case, ()), "differences": wrong, **(held or {})}
    (tmp_path / f"{case}.log").write_text(json.dumps(log, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    assert measured["state"] == "ran" and not wrong, wrong


RECORD = {
    "sources": [
        {"source": "buildkit@v0.35.1", "state": "failed", "seconds": 111.0,
         "reason": "RuntimeError: buildkit: pull https://ci:hunter2hunter2@registry.example.test/shop?sig=abc failed\n  at solve"},
        {"source": "gradle@9.9.1", "state": "not_needed"}, {"source": "npm@bundled with Node", "state": "ran"}],
    "gaps": [
        {"kind": "model_failed", "source": "tsc@6.0.3", "path": "web/tsconfig.json",
         "detail": "'node_modules/.bin/tsc --noEmit -p web/tsconfig.json --pretty false' ended with TS5083, TOKEN=abcdefghijklmnopqrstuvwxyz12"},
        {"kind": "no_analyzer", "detail": "not exported"}],
    "packages": [
        {"ecosystem": "docker", "name": "golang", "version": "1.27", "declared_in": "Dockerfile", "sources": ["buildkit@v0.35.1"]},
        {"ecosystem": "npm", "name": "react", "version": "19", "declared_in": "web/package.json"}],
    "toolchains": [{"tool": "node", "version": "lts/hydrogen", "declared_in": ".nvmrc"},
                   {"tool": "python", "version": "3.14", "declared_in": ".github/workflows/build.yml#jobs.windows.steps.1"}],
    "node_installations": [{"root": "web", "partial": True, "installed": [
        {"name": "react", "version": "19.3.0", "location": "node_modules/react"}]}]}


def test_the_log_keeps_the_cause_without_addresses_commands_or_values():
    held = outline(RECORD, installed=True)
    assert held["sources"]["buildkit"] == {
        "state": "failed", "seconds": 111.0, "error": "RuntimeError: buildkit: pull <registry.example.test> failed"}
    assert set(held["sources"]) == {"buildkit", "npm"}
    assert held["causes"] == [{"kind": "model_failed", "source": "tsc", "path": "web/tsconfig.json",
                               "error": "<quoted> ended with TS5083, TOKEN=<value>"}]
    assert held["images"] == [("golang", "1.27", "Dockerfile", "buildkit")]
    assert ("python", "3.14", ".github/workflows/build.yml") in held["runtimes"]
    assert held["restores"][0]["installed"] == [["react", "19.3.0", "node_modules/react"]]
    assert "installed" not in outline(RECORD, installed=False)["restores"][0]


def test_an_item_fails_for_a_fact_it_does_not_state_and_for_a_failure_without_a_cause():
    held = outline(RECORD, installed=False)
    assert differences("caprine", held) == []
    assert differences("opengist", held) == ["no image node"]
    assert differences("microbin", held) == []
    silent = {**held, "sources": {"buildkit": {"state": "failed"}}}
    assert differences("microbin", silent) == ["buildkit is failed and says no cause"]


def test_every_case_names_a_pinned_source():
    for case in CASES:
        source = json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8"))
        assert source["repo"].startswith("https://github.com/") and len(source["commit"]) == 40
