"""How many service hosts are written in configuration files and nowhere in the code (README, «Hosts in configuration»).

    python benchmarks/service-hosts/config_hosts.py <folder outside the repository> [--jobs N]
    pytest --noconftest benchmarks/service-hosts/config_hosts.py

Each project of the sample of `step4-value` is fetched at its pin and read as data: nothing of it runs. A configuration
file is read with the parser of its format (JSON, YAML, TOML, INI by the standard library and PyYAML, Java properties by
`preparation.jvm.parse_properties`, dotenv examples by `container.parse_dotenv`). A host is the host of a value that
`urlsplit` reads as an absolute address. The output holds counts and no value: an address can carry a password.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import configparser
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(REPO / "tests"), str(REPO / "benchmarks" / "step4-value")]

LOCAL = ("localhost", "127.0.0.1", "0.0.0.0", "::1", "host.docker.internal")
PLACEHOLDER = ("example.com", "example.org", "example.net")
# Manifests and CI say where packages and actions come from, not what the program calls.
SKIPPED = {"pyproject.toml", "Cargo.toml", "package.json", "package-lock.json", "composer.json", "tsconfig.json",
           "pnpm-lock.yaml", "pubspec.yaml", "pubspec.lock", "Pipfile", "deno.json", "renovate.json"}
SKIPPED_FOLDERS = {".github", ".gitlab", ".circleci", "node_modules", "vendor", "docs", "doc", "test", "tests",
                   "__tests__", "fixtures", "testdata", "examples", "example", "locales", "i18n"}
CODE = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".java", ".kt", ".cs", ".go", ".rs", ".rb", ".php",
        ".swift", ".dart", ".c", ".cc", ".cpp", ".h", ".hpp", ".vue", ".svelte", ".ex", ".exs", ".scala"}


def kind(rel: str) -> str | None:
    """The configuration format of a file, by its name alone; None for any other file."""
    path = Path(rel)
    name, suffix = path.name.lower(), path.suffix.lower()
    if name in {one.lower() for one in SKIPPED} or SKIPPED_FOLDERS & {part.lower() for part in path.parts[:-1]}:
        return None
    if name.startswith(".env") and name != ".env":  # the examples a project commits; a real `.env` is private
        return "dotenv"
    return {".properties": "properties", ".yml": "yaml", ".yaml": "yaml", ".toml": "toml", ".ini": "ini",
            ".cfg": "ini", ".json": "json"}.get(suffix)


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for one in value.values():
            yield from strings(one)
    elif isinstance(value, list):
        for one in value:
            yield from strings(one)


def values(fmt: str, text: str) -> list[str]:
    """Every string value of a configuration text, by the parser of its format; none where it does not parse."""
    try:
        if fmt == "json":
            return list(strings(json.loads(text)))
        if fmt == "yaml":
            import yaml
            return [one for doc in yaml.safe_load_all(text) for one in strings(doc)]
        if fmt == "toml":
            return list(strings(tomllib.loads(text)))
        if fmt == "ini":
            parser = configparser.RawConfigParser(strict=False, interpolation=None)
            parser.read_string(text)
            return [value for section in parser.values() for value in section.values() if value]
        if fmt == "properties":
            from daodan.core.preparation.jvm import parse_properties
            return list(parse_properties(text)[0].values())
        from daodan.core.container import parse_dotenv
        return list(parse_dotenv(text).values())
    except Exception:  # noqa: BLE001 - a file that is not of its format holds no value here
        return []


def host(value: str) -> str | None:
    """The host of a value that is an absolute address, lowercase; None for anything else, a template included."""
    try:
        parts = urlsplit(value.strip())
        name = parts.hostname
    except ValueError:
        return None
    if not parts.scheme or not name or "." not in name and name not in LOCAL:
        return None
    return None if any(sign in name for sign in "${}<>%") else name.lower()


def where(name: str) -> str:
    if name in LOCAL or name.endswith((".local", ".localhost", ".internal")):
        return "local"
    return "placeholder" if any(name == one or name.endswith("." + one) for one in PLACEHOLDER) else "external"


def counted(project: Path, files: list[str]) -> dict:
    found: dict[str, set[str]] = {}
    for rel in files:
        fmt = kind(rel)
        if fmt:
            try:
                text = (project / rel).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for value in values(fmt, text):
                if (name := host(value)) and where(name) == "external":
                    found.setdefault(name, set()).add(fmt)
    code = ""
    if found:
        for rel in files:
            if Path(rel).suffix.lower() in CODE and not SKIPPED_FOLDERS & {p.lower() for p in Path(rel).parts[:-1]}:
                try:
                    code += (project / rel).read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    pass
    only = {name for name in found if name not in code}  # a host name has no grammar: it is looked for as text
    return {"hosts": len(found), "only_in_configuration": len(only),
            "by_format": dict(sorted(Counter(fmt for name in only for fmt in found[name]).items()))}


def one(case: str, work: str) -> tuple[str, dict | str]:
    from real_build_tools import checkout_source
    import value as step4
    folder = Path(tempfile.mkdtemp(prefix=f"{case}-", dir=work))
    try:
        checkout_source(folder / case, step4.read(step4.EXAMPLES / case / "source.json"))
        files = subprocess.run(["git", "ls-files", "-z"], cwd=folder / case, capture_output=True, text=True,
                               check=True).stdout.split("\0")
        return case, counted(folder / case, [rel for rel in files if rel])
    except Exception as error:  # noqa: BLE001 - told and left out
        return case, f"{type(error).__name__}: {str(error)[:200]}"
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def main(argv: list[str]) -> int:
    import value as step4
    parser = argparse.ArgumentParser()
    parser.add_argument("work")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args(argv)
    work = Path(args.work).resolve()
    if work.is_relative_to(REPO):
        raise SystemExit("the checkouts stay outside the repository")
    work.mkdir(parents=True, exist_ok=True)
    cases = step4.sample()
    with ProcessPoolExecutor(args.jobs) as pool:
        rows = dict(pool.map(one, cases, [str(work)] * len(cases)))
    good = {case: row for case, row in rows.items() if isinstance(row, dict)}
    total = Counter()
    for row in good.values():
        total.update({"hosts": row["hosts"], "only_in_configuration": row["only_in_configuration"],
                      "projects_with_a_host": bool(row["hosts"]), "projects_with_one_only_there": bool(row["only_in_configuration"])})
        total.update({f"format_{k}": v for k, v in row["by_format"].items()})
    print(json.dumps({"projects": len(good), "failed": {c: r for c, r in rows.items() if isinstance(r, str)},
                      "total": dict(sorted(total.items())), "cases": good}, indent=1, sort_keys=True))
    return 0


def test_a_host_is_read_by_the_parser_of_its_format(tmp_path):
    files = {"app/application.properties": "pay.url=https://api.pay.test.io/v1\nname=shop\n",
             "config/settings.yaml": "mail:\n  url: smtp://mail.shop.io:25\n  local: http://localhost:8080\n",
             ".env.example": "DOCS=https://example.com/x\nTEMPLATE=https://${HOST}/x\n",
             "src/pay.py": 'URL = "https://api.pay.test.io/v1"\n', "docs/site.yaml": "u: https://docs.shop.io\n",
             "package.json": '{"homepage": "https://shop.io"}'}
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    got = counted(tmp_path, list(files))
    assert got == {"hosts": 2, "only_in_configuration": 1, "by_format": {"yaml": 1}}  # the pay host is in the code too


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
