"""Source: the profiles of cargo-nextest that `.config/nextest.toml` declares, read from the file, never run.

nextest reads the file at the root of the Cargo workspace (nexte.st/docs/configuration), or the one its `--config-file`
names. Each profile is a `test_profiles` fact with the line that declares it, the settings of `SETTINGS` it writes and
the version of nextest the file asks for (`requires`). `default` is one in every file, written or not. A profile is no
suite: what runs `cargo nextest run` is a CI step or a task (`mercury_ci`), and `bind` says on that suite which profile it
runs with (`nextest_profile`) and the file that holds it (`nextest_config`). `observed` is the command that step 7
runs in the suite's place.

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
from daodan.core.paths import folder_of, is_template_path, nearest_first
from daodan.core.premap import command_nodes, compose

NAME, VERSION, RANK = "nextest", "daodan/nextest/v1", "reader"
CONFIG = ".config/nextest.toml"
PROJECT_FILES = {"cargo-nextest": CONFIG}
SETTINGS = ("inherits", "default-filter", "retries", "slow-timeout", "test-threads", "threads-required", "fail-fast",
            "junit", "run-extra-args", "scripts")
TEXTS = ("inherits", "default-filter")  # the settings `_setting` follows and a gap quotes
ADDS = ("test-threads", "default-filter", "run-extra-args", "scripts")  # the settings `observed` keeps or says
THREADS = "NEXTEST_TEST_THREADS"  # the variable that wins over the profile's `test-threads`


def _read(rel: str, text: str) -> tuple[list[dict], list[dict]]:
    """The profiles of the configuration `text` at `rel`, and the gaps of what it does not say as nextest reads it."""
    remedy = "Check the syntax of the file with `cargo nextest show-config version`."
    try:
        data, lines, _ = command_nodes._toml(text)
    except (ValueError, LookupError, RecursionError) as error:
        return [], [{"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                     "detail": parse_error(error), "remedy": remedy}]
    declared = data.get("profile", {})
    tables = {name: table for name, table in declared.items() if name and isinstance(table, dict)} if isinstance(
        declared, dict) else {}
    # What has not the type nextest gives it is left out, never kept for a reader that takes it for a text.
    wrong = ["`profile` holds a value that is no table with a name"] if (
        not isinstance(declared, dict) or len(tables) < len(declared)) else []
    for name, table in tables.items():
        for key in TEXTS:
            if not isinstance(table.get(key, ""), str):
                wrong.append(f"`{key}` of `profile.{name}` is no text")
                del table[key]
    requires = data.get("nextest-version")
    if requires is not None and not all(isinstance(version, str) for version in (
            requires.values() if isinstance(requires, dict) else [requires])):
        wrong.append("`nextest-version` holds a value that is no text")
        requires = None
    gaps = [{"kind": "manifest_partial", "path": rel, "cause": "profile not read",
             "detail": f"{', '.join(wrong)}: Daodan leaves it out.", "remedy": remedy}] if wrong else []
    rows = []
    for name in dict.fromkeys(("default", *tables)):
        # a TOML date is no JSON value: its text stands for it
        settings = json.loads(json.dumps({key: tables[name][key] for key in SETTINGS if key in tables.get(name, {})},
                                         default=str))
        rows.append({"tool": "cargo-nextest", "profile": name,
                     "declared_in": f"{rel}#profile.{name}" if name in tables else rel,
                     **({"line": line} if (line := lines.get(("profile", name))) else {}),
                     **({"settings": settings} if settings else {}),
                     **({"requires": requires} if requires else {})})
    return rows, gaps


def _found(rel: str) -> bool:
    """Whether `run` reads the file without a suite that names it."""
    return (rel == CONFIG or rel.endswith(f"/{CONFIG}")) and not is_template_path(rel)


def run(context: FactContext) -> FactResult | None:
    rows, gaps = [], []
    found = [rel for rel in context.inventory.files if _found(rel)]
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
    package = posixpath.normpath(posixpath.join(root, posixpath.dirname(command.last("--manifest-path") or "")))
    homes = {posixpath.normpath(unit["root"] or "."): unit["root"] for unit in record.get("units") or ()
             if unit["kind"] == "cargo-crate"}
    for item in record.get("workspace") or ():
        if item.get("tool") == "cargo":
            homes |= {posixpath.normpath(folder or "."): item["root"]
                      for folder in (item["root"], *(item.get("members") or ()))}
    near = folder_of(nearest_first(homes), package)  # as Cargo, which looks for a manifest above the folder too
    return posixpath.normpath(posixpath.join(package if near is None else homes[near], CONFIG))


def _given(record: dict, test: dict, variable: str) -> tuple[str | None, bool]:
    """What a suite's command or its CI step gives for `variable`, and whether Daodan can tell: not where the CI or the
    shell computes it, nor where the CI job is one it cannot tell that it runs."""
    command = test_runners.nextest_run(test.get("argv") or ())
    if command and variable in (own := dict(command.variables)):  # `env NAME=value cargo nextest run`
        return own[variable], "$" not in own[variable] and "`" not in own[variable]
    step = next((step for step in record.get("ci_steps") or ()
                 if step.get("test") and step.get("tests") == test.get("declared_in")), None)
    if step is None:
        return None, test.get("source") != "ci"
    value = (step.get("env") or {}).get(variable)
    value = None if value is None else str(value)  # GitLab's keep the type YAML gives them
    return value, variable not in (step.get("computed") or ()) and "${{" not in (value or "")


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
        given, told = _given(record, test, test_runners.NEXTEST_PROFILE)
        if not told:
            return None, None
        name = given or ("default" if held else None)
    if name and ("$" in name or "`" in name):  # the shell decides it
        return None, None
    return name, config if name in held else None


def _setting(record: dict, test: dict, key: str):
    """What the profile of a suite says for `key`, else the profiles it inherits from, down to `default`."""
    name, config = profile(record, test)
    settings = {row["profile"]: row.get("settings") or {} for row in record.get("test_profiles") or ()
                if _file(row) == config}
    seen = set()
    while name in settings and name not in seen:
        seen.add(name)
        if key in settings[name]:
            return settings[name][key]
        name = settings[name].get("inherits", "default")
    return None


def observed(record: dict, test: dict) -> tuple[list[str] | None, list[str]]:
    """The `cargo test` command that runs a suite of cargo-nextest in its place, and what of the suite is lost
    (`test_runners.as_cargo_test`), with what its profile adds (`ADDS`): one test at a time, a filter, arguments of the
    test programs and scripts to run before them. Where Daodan cannot tell the profile, those are lost too."""
    argv = test.get("argv") or ()
    threads = _given(record, test, THREADS)[0] or _setting(record, test, "test-threads")
    words, lost = test_runners.as_cargo_test(argv, serial=str(threads) == "1")
    if words is None:
        return None, lost
    command = test_runners.nextest_run(argv)
    named, config = command.last("--config-file"), _config(record, test, command)
    rows = [row for row in record.get("test_profiles") or () if _file(row) == config]
    if named is not None and not rows:
        lost = [*lost, f"its configuration `{named}`, which Daodan does not read"]
    elif profile(record, test)[0] is None and any(key in ADDS for row in rows for key in row.get("settings") or ()):
        lost = [*lost, f"the settings of its profile in `{config}`, which Daodan cannot tell"]
    chosen = _setting(record, test, "default-filter")
    if chosen and not test_runners.every_test(chosen) and all(
            name != "--ignore-default-filter" for name, _ in command.options):
        lost = [*lost, f"the `default-filter` `{chosen}` of its profile"]
    return words, [*lost, *(f"the `{key}` of its profile" for key in ("run-extra-args", "scripts")
                            if _setting(record, test, key))]


def bind(record: dict, context: FactContext) -> list[dict]:
    """Say on each suite of cargo-nextest in `record` its profile and the file that holds it (`profile`), after reading
    the files the suites name with `--config-file`. The gaps of those files."""
    read, gaps, seen = compose.Reader(context), [], set()
    for test in record.get("tests") or ():
        command = test_runners.nextest_run(test.get("argv") or ())
        if command is None:
            continue
        path = _config(record, test, command)
        if command.last("--config-file") and path and path not in seen and not _found(path):
            seen.add(path)
            if (text := read(path)) is not None:
                rows, unread = _read(path, text)
                record["test_profiles"] = [*(record.get("test_profiles") or ()), *rows]
                gaps += unread
        name, config = profile(record, test)
        test.update({key: value for key, value in (("nextest_profile", name), ("nextest_config", config)) if value})
    return gaps
