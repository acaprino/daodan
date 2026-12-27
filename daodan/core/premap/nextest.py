"""Source: the profiles of cargo-nextest that `.config/nextest.toml` declares, read from the file, never run.

nextest reads the file at the root of the Cargo workspace (nexte.st/docs/configuration), or the one its `--config-file`
names. Each profile is a `test_profiles` fact with the line that declares it, the settings of `SETTINGS` it writes and
the version of nextest the file asks for (`requires`). `default` is one in every file, written or not. A profile is no
suite: what runs `cargo nextest run` is a CI step or a task (`renovate`), and `bind` says on that suite which profile it
runs with (`nextest_profile`) and the file that holds it (`nextest_config`).

Evaluated: no command of nextest prints the profiles (`show-config version` gives the versions alone, `show-config
test-groups` and `list` build the project), and its JSON schema checks a file without reading it. The format's own parser
reads it (`tomllib`), and its grammar gives the lines.
"""
from __future__ import annotations

import json
import posixpath

from daodan.core import test_runners
from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.build_units import parse_error
from daodan.core.paths import is_template_path
from daodan.core.premap import command_nodes, compose

NAME, VERSION, RANK = "nextest", "daodan/nextest/v1", "reader"
CONFIG = ".config/nextest.toml"
SETTINGS = ("inherits", "default-filter", "retries", "slow-timeout", "test-threads", "threads-required", "fail-fast",
            "junit")


def _read(rel: str, text: str) -> tuple[list[dict], list[dict]]:
    """The profiles of the configuration `text` at `rel`, and the gaps of what it does not say as nextest reads it."""
    remedy = "Check the syntax of the file with `cargo nextest show-config version`."
    try:
        data, lines, _ = command_nodes._toml(text)
    except (ValueError, LookupError, RecursionError) as error:
        return [], [{"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                     "detail": parse_error(error), "remedy": remedy}]
    declared = data.get("profile", {})
    tables = {name: table for name, table in declared.items() if isinstance(table, dict)} if isinstance(
        declared, dict) else {}
    gaps = [{"kind": "manifest_partial", "path": rel, "cause": "profile not read",
             "detail": "`profile` holds a value that is no table: nextest refuses the file.", "remedy": remedy}
            ] if not isinstance(declared, dict) or len(tables) < len(declared) else []
    requires = data.get("nextest-version")
    rows = []
    for name in dict.fromkeys(("default", *tables)):
        # a TOML date is no JSON value: its text stands for it
        settings = json.loads(json.dumps({key: tables[name][key] for key in SETTINGS if key in tables.get(name, {})},
                                         default=str))
        rows.append({"tool": "cargo-nextest", "profile": name,
                     "declared_in": f"{rel}#profile.{name}" if name in tables else rel,
                     **({"line": line} if (line := lines.get(("profile", name))) else {}),
                     **({"settings": settings} if settings else {}),
                     **({"requires": requires} if isinstance(requires, (str, dict)) else {})})
    return rows, gaps


def run(context: FactContext) -> FactResult | None:
    rows, gaps = [], []
    found = [rel for rel in context.inventory.files
             if (rel == CONFIG or rel.endswith(f"/{CONFIG}")) and not is_template_path(rel)]
    for rel in found:
        profiles, unread = _read(rel, context.inventory.text(rel))
        rows += profiles
        gaps += unread
    return {"facts": {"test_profiles": rows}, "gaps": gaps} if found else None


def _file(row: dict) -> str:
    return row["declared_in"].partition("#")[0]


def _config(record: dict, test: dict, command: test_runners.Nextest) -> str | None:
    """The configuration a suite reads: the one its command names, relative to its folder, else that of the Cargo
    workspace of its package, by Cargo's own answer (`cargo`). None for one outside the checkout."""
    root = posixpath.normpath(test.get("root") or ".")
    if (named := command.last("--config-file")) is not None:
        path = posixpath.normpath(posixpath.join(root, named))
        return None if path.startswith(("/", "..")) else path
    folder = posixpath.normpath(posixpath.join(root, posixpath.dirname(command.last("--manifest-path") or "")))
    homes = {member: item["root"] for item in record.get("workspace") or () if item.get("tool") == "cargo"
             for member in item.get("members") or ()}
    return posixpath.normpath(posixpath.join(homes.get(folder, folder), CONFIG))


def profile(record: dict, test: dict) -> tuple[str | None, str | None]:
    """The profile a suite of cargo-nextest runs with, as nextest chooses it (its command, `NEXTEST_PROFILE`, else
    `default`), and the configuration that holds it. The name is None where the shell or the CI computes it, where the
    CI job is one Daodan cannot tell that it runs, and where neither the suite nor a file names one; the file is None
    where it does not hold the profile."""
    command = test_runners.nextest_run(test.get("argv") or ())
    if command is None:
        return None, None
    config, name = _config(record, test, command), command.profile
    held = {row["profile"] for row in record.get("test_profiles") or () if _file(row) == config}
    if name is None:
        step = next((step for step in record.get("ci_steps") or ()
                     if step.get("test") and step.get("tests") == test.get("declared_in")), None)
        given, variable = (step or {}).get("env") or {}, test_runners.NEXTEST_PROFILE
        if step is None and test.get("source") == "ci" or variable in ((step or {}).get("computed") or ()) or (
                "${{" in given.get(variable, "")):
            return None, None
        name = given.get(variable) or ("default" if held else None)
    if name and ("$" in name or "`" in name):  # the shell decides it
        return None, None
    return name, config if name in held else None


def default_filter(record: dict, test: dict) -> str | None:
    """The filter that chooses the tests of a suite where its command does not (`default-filter`): its profile's, else
    that of the profiles it inherits from, down to `default`."""
    name, config = profile(record, test)
    settings = {row["profile"]: row.get("settings") or {} for row in record.get("test_profiles") or ()
                if _file(row) == config}
    seen = set()
    while name in settings and name not in seen:
        seen.add(name)
        if found := settings[name].get("default-filter"):
            return found
        name = settings[name].get("inherits", "default")
    return None


def bind(record: dict, context: FactContext) -> list[dict]:
    """Say on each suite of cargo-nextest in `record` its profile and the file that holds it (`profile`), after reading
    the files the suites name with `--config-file`. The gaps of those files."""
    read, gaps = compose.Reader(context), []
    for test in record.get("tests") or ():
        command = test_runners.nextest_run(test.get("argv") or ())
        if command is None:
            continue
        path = _config(record, test, command)
        if command.last("--config-file") and path and path not in map(_file, record.get("test_profiles") or ()):
            if (text := read(path)) is not None:
                rows, unread = _read(path, text)
                record["test_profiles"] = [*(record.get("test_profiles") or ()), *rows]
                gaps += unread
        name, config = profile(record, test)
        test.update({key: value for key, value in (("nextest_profile", name), ("nextest_config", config)) if value})
    return gaps
