"""Daodan's engine, Secretlint's canary preset, gitleaks and TruffleHog on the tracked files of corpus projects.

    python -I benchmarks/secret-detection/measure.py <work> [--out results.json] [case ...]

Nothing of a project runs: each scanner reads its files. Daodan's is its engine with `daodan/data/secret-patterns.json`
(Secretlint 14.1.0 with `daodan/data/secretlintrc.json` until 16 December 2026). The others are pinned releases, downloaded once into
`<work>/tools` and checked by sha256. Raw findings, with the line they sit on, stay in `<work>/<case>/secrets.json`
for labelling; the results written with `--out` hold no value, only its sha256, its length, the file, the line and
the rule. Without names, the cases are `CASES`.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))  # `daodan`, for `daodan()`, also when another script loads this one
EXAMPLES = ROOT / "examples"
# Every third project of examples/ in alphabetical order (238 on 15 December 2026), chosen before any measure.
CASES = tuple(sorted(p.parent.name for p in EXAMPLES.glob("*/source.json"))[::3])
RELEASES = "https://github.com"
TOOLS = {
    "secretlint-14.1.0": (f"{RELEASES}/secretlint/secretlint/releases/download/v14.1.0/secretlint-14.1.0-linux-x64",
                          "4437b0efc90f0078210a8310b17e4fa415cb240064a93994d368c43a1f1f24e3"),
    "gitleaks": (f"{RELEASES}/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz",
                 "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"),
    # the reference of `measure_rules.py`, whose rules Daodan takes; it continues gitleaks, since 2.0 with a command
    # line and a report of its own (`measure_rules._betterleaks`)
    "betterleaks": (f"{RELEASES}/betterleaks/betterleaks/releases/download/v2.0.3/betterleaks_2.0.3_linux_x64.tar.gz",
                    "08300905d9c526a19712779ba05084a734ed9fdcc633da72a8ec4a708a6ba2ac"),
    # the reference of `measure_rules.py --source kingfisher`
    "kingfisher": (f"{RELEASES}/mongodb/kingfisher/releases/download/v2.22.0/kingfisher-linux-x64.tgz",
                   "a2cbdddbff5d5e779ede609af477ddc517632f7cbc8dd9269b4bb4475f60e0f0"),
    # the reference of `measure_rules.py --source titus`
    "titus": (f"{RELEASES}/praetorian-inc/titus/releases/download/v1.3.1/titus-linux-amd64",
              "7c4a99b11cd94a02cf730711e82d69af3e6028a1a6fe3cc165ec7c93bf170792"),
    "trufflehog": (f"{RELEASES}/trufflesecurity/trufflehog/releases/download/v3.100.1/"
                   "trufflehog_3.100.1_linux_amd64.tar.gz",
                   "b2460688116f29ce33f1afe16d14fef3fa3db928e74ba55a6c9fed392c60ad69"),
}
CONFIGS = {"canary": HERE / "canary.secretlintrc.json"}
CHUNK = 400  # paths per Secretlint process: the command line stays far below the kernel's limit
TIMEOUT = 1800


def _cases_module():
    spec = importlib.util.spec_from_file_location("box_cases", ROOT / "benchmarks" / "box-context" / "cases.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tool(name: str, work: Path) -> Path:
    """The pinned scanner `name`, downloaded once and checked by its release's sha256. Each pin has its folder: a pin
    that moves downloads its release, never runs the one before."""
    url, digest = TOOLS[name]
    folder = work / "tools" / name / digest[:16]
    binary = folder / ("secretlint" if name.startswith("secretlint") else name)
    if binary.is_file():
        return binary
    folder.mkdir(parents=True, exist_ok=True)
    download = folder / Path(url).name
    with urllib.request.urlopen(url, timeout=300) as answer:
        download.write_bytes(answer.read())
    if hashlib.sha256(download.read_bytes()).hexdigest() != digest:
        download.unlink()
        raise RuntimeError(f"{name}: sha256 differs from the release's")
    if url.endswith((".tar.gz", ".tgz")):
        with tarfile.open(download) as archive:
            archive.extract(binary.name, folder, filter="data")
        download.unlink()
    else:
        download.rename(binary)
    binary.chmod(0o755)
    return binary


def _environment() -> dict:
    """The caller's environment without what Secretlint's Bun or Node would read as options (as `secret_mask`)."""
    return {key: value for key, value in os.environ.items()
            if not key.upper().startswith(("BUN_", "NODE_")) and key.upper() != "DEBUG"}


def tracked(project: Path) -> list[str]:
    listed = subprocess.run(["git", "-C", str(project), "ls-files", "-z"], capture_output=True, check=True).stdout
    return [name for name in listed.decode("utf-8", "surrogateescape").split("\0")
            if name and (project / name).is_file() and not (project / name).is_symlink()]


def _finding(project: Path, file: str, line: int, rule: str, value: str) -> dict:
    return {"file": file, "line": line, "rule": rule, "sha256": hashlib.sha256(value.encode()).hexdigest()[:16],
            "length": len(value), "value": value}


def readable(project: Path, name: str) -> str | None:
    """The file `name` as `secret_mask` reads a text: UTF-8 without its BOM; None for a binary file, which is not read
    (as `measure_rules.engine_scan`)."""
    data = (project / name).read_bytes()
    if b"\0" in data[:8192]:
        return None
    return data.decode("utf-8", "replace").removeprefix("\ufeff")


def daodan(project: Path, files: list[str]) -> list[dict]:
    """Daodan's engine on `files`, each read as `readable` reads it, under its path, and the key stores it withholds
    whole (`secret_mask.key_store`), as gitleaks writes a finding on a file: line 0 and no value."""
    from daodan.core import secret_mask
    out: list[dict] = []
    for name in files:
        if secret_mask.key_store((project / name).read_bytes()):
            out.append(_finding(project, name, 0, secret_mask.KEY_STORE, ""))
            continue
        text = readable(project, name)
        if text is None:
            continue
        for finding in secret_mask._engine().findings(text, name):
            out.append(_finding(project, name, text.count("\n", 0, finding.start) + 1, finding.rule,
                                text[finding.start:finding.end]))
    return out


def secretlint(binary: Path, config: Path, project: Path, files: list[str], options: tuple[str, ...] = ()) -> list[dict]:
    """Secretlint run from its own folder on the absolute paths of `files`. An existing path is taken as it is
    (measured: `sub/[id].ts` is read, `sub/\\[id\\].ts` is "Not found target files"); every file must come back."""
    out: list[dict] = []
    for start in range(0, len(files), CHUNK):
        chunk = files[start:start + CHUNK]
        paths = [str(project / name) for name in chunk]
        run = subprocess.run([str(binary), f"--secretlintrc={config}", "--format=json", "--no-color", *options, *paths],
                             capture_output=True, cwd=binary.parent, env=_environment(), timeout=TIMEOUT)
        if run.returncode not in (0, 1):
            raise RuntimeError(f"secretlint exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
        results = json.loads(run.stdout or b"[]")
        missing = set(paths) - {result["filePath"] for result in results}
        if missing:
            raise RuntimeError(f"secretlint did not read {len(missing)} files, among them {sorted(missing)[:3]}")
        for result in results:
            file = os.path.relpath(result["filePath"], project)
            text = (project / file).read_text(encoding="utf-8", errors="replace").removeprefix("\ufeff")  # its ranges skip a BOM
            for message in result["messages"]:
                start_unit, end_unit = message["range"]
                value = text.encode("utf-16-le", "surrogatepass")[2 * start_unit:2 * end_unit].decode(
                    "utf-16-le", "replace")
                rule = f"{message['ruleId']}/{message.get('messageId', '')}"
                if message.get("messageId") == "PATTERN":  # the pattern's name; masked unless `--no-maskSecrets`
                    rule += "/" + message["data"]["PATTERN_NAME"]
                out.append(_finding(project, file, message["loc"]["start"]["line"], rule, value))
    return out


def leaks(binary: Path, project: Path, work: Path, options: tuple[str, ...] = ()) -> list[dict]:
    """`dir` of gitleaks (which validates nothing)."""
    report = work / "leaks.json"
    try:
        run = subprocess.run([str(binary), "dir", str(project), "--no-banner", "--report-format", "json",
                              "--report-path", str(report), "--exit-code", "0", "--log-level", "error", *options],
                             capture_output=True, timeout=TIMEOUT)
        if run.returncode:
            raise RuntimeError(f"{binary.name} exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
        found = json.loads(report.read_text(encoding="utf-8") or "[]")
    finally:
        report.unlink(missing_ok=True)
    return [_finding(project, os.path.relpath(item["File"], project), item["StartLine"], item["RuleID"],
                     item["Secret"]) for item in found if not os.path.relpath(item["File"], project).startswith(".git/")]


def trufflehog(binary: Path, project: Path) -> list[dict]:
    run = subprocess.run([str(binary), "filesystem", str(project), "--no-verification", "--json", "--no-update",
                          "--exclude-paths", str(HERE / "trufflehog-exclude.txt")], capture_output=True,
                         timeout=TIMEOUT)
    if run.returncode:
        raise RuntimeError(f"trufflehog exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
    out = []
    for line in run.stdout.decode("utf-8", "replace").splitlines():
        item = json.loads(line)
        where = item["SourceMetadata"]["Data"]["Filesystem"]
        out.append(_finding(project, os.path.relpath(where["file"], project), where.get("line", 0),
                            item["DetectorName"], item.get("Raw") or item.get("RawV2") or ""))
    return out


def measured(case: str, work: Path) -> dict:
    project = _cases_module().fetched(case, work)
    files = tracked(project)
    raw = {
        "daodan": daodan(project, files),
        "canary": secretlint(tool("secretlint-14.1.0", work), CONFIGS["canary"], project, files),
        "gitleaks": leaks(tool("gitleaks", work), project, work / case),
        "trufflehog": trufflehog(tool("trufflehog", work), project),
    }
    tracked_set = set(files)
    for scanner in ("gitleaks", "trufflehog"):  # the files Daodan reads are the tracked ones
        raw[scanner] = [item for item in raw[scanner] if item["file"] in tracked_set]
    (work / case / "secrets.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return {"files": len(files),
            "findings": {scanner: [{k: v for k, v in item.items() if k != "value"} for item in items]
                         for scanner, items in raw.items()}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("work", type=Path)
    parser.add_argument("cases", nargs="*")
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    work = arguments.work.resolve()
    results: dict = {}
    for case in arguments.cases or CASES:
        try:
            results[case] = measured(case, work)
        except Exception as error:  # one project that cannot be read is a row with its cause, not the end of the run
            results[case] = {"error": f"{type(error).__name__}: {error}"[:400]}
        counts = {k: len(v) for k, v in results[case].get("findings", {}).items()}
        print(case, results[case].get("files"), counts or results[case].get("error"), flush=True)
    if arguments.out:
        arguments.out.parent.mkdir(parents=True, exist_ok=True)
        arguments.out.write_text(json.dumps({"cases": results}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
