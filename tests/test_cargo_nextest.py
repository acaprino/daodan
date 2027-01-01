"""cargo-nextest: the profiles of `.config/nextest.toml`, the suites that the CI runs with `cargo nextest run`, and the
`cargo test` command with which the Rust observer runs them.

The rule of decision, written before the cases:

- a suite is a command that a CI step or an expanded task runs, `cargo nextest run` (or its alias `r`). The file of the
  profiles alone, and the commands of nextest that run no test, are none;
- a suite keeps the project's words, its profile, the file that holds it and the packages, steps, services and variables
  of its own job;
- the container has no nextest: the observer runs the `cargo test` command of the same test programs, and a gap says
  what `cargo test` cannot do as nextest does. A suite that no such command runs is a gap, never `0 passed`.

The cases have the forms of the corpus's projects (`examples/`). Those that hold a project's own steps say so. The last one
analyzes two projects in Daodan's own Kiri, only by hand (docs/development.md, «Real proofs»):

    DAODAN_NEXTEST_SMOKE=1 python -B -m pytest -q -s -p no:cacheprovider tests/test_cargo_nextest.py -k "real_suite and shop"
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
from types import SimpleNamespace

import pytest

from daodan.core import commands, dynamic, pipeline, premap, snapshot, test_runners
from daodan.core.dynamic import module_runtime, rust
from daodan.core.premap import compose, nextest, mercury_ci, shell
from daodan.security.coverage import coverage_gaps

CONFIG = ".config/nextest.toml"
WORKFLOW = ".github/workflows/build.yml"
HALLOY = ["cargo", "nextest", "run", "--locked", "--profile", "ci", "--workspace", "--all-targets"]
HALLOY_CONFIG = "[profile.ci]\n# Do not cancel the test run on the first failure.\nfail-fast = false\n"
NEOVIDE = ["cargo", "nextest", "run", "--profile", "ci"]
NEOVIDE_CONFIG = '[profile.ci.junit]\npath = "results.xml"\n'
CRATE = {"Cargo.toml": '[package]\nname = "shop"\nversion = "0.1.0"\n',
         "src/lib.rs": "#[cfg(test)]\nmod t {\n    #[test]\n    fn a() {}\n}\n"}


def job(*steps, **more) -> dict:
    """A job of GitHub Actions on Ubuntu as `workflow_linux.mjs` annotates it; a step is its script or its table."""
    return {"runs-on": "ubuntu-latest", "daodanUbuntu": True, **more,
            "steps": [{"daodanUbuntu": True, **(step if isinstance(step, dict) else {"run": step})} for step in steps]}


def workflow(**jobs) -> dict:
    return {"on": "push", "jobs": jobs}


def read_ci(*documents: tuple[str, dict], files: dict | None = None, tests=()) -> tuple[dict, list[dict]]:
    """The facts and gaps of the CI reader for `documents`, in a checkout that holds `files`."""
    stdout = "".join(f"{rel}\n{json.dumps(document)}\n" for rel, document in documents)
    return mercury_ci._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, (files or {}).get, list(tests))


def suites(facts: dict) -> list[list[str]]:
    return [test["argv"] for test in facts.get("tests", ())]


def pre_map(tmp_path, files: dict, *documents, members=()) -> dict:
    """The pre-map of a checkout with `files`, from the CI reader on `documents`, Cargo's answer for the crates of
    `members` (one at the root without them) and the reader of nextest's profiles, joined and written as in an analysis."""
    root = tmp_path / "shop"
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    stdout = "".join(f"{rel}\n{json.dumps(document)}\n" for rel, document in documents)

    def ci(context):
        facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, compose.Reader(context), [])
        return {"facts": facts, "gaps": gaps}

    units = [{"kind": "cargo-crate", "root": crate, "name": crate, "manifest": f"{crate}/Cargo.toml"}
             for crate in members] or [{"kind": "cargo-crate", "root": ".", "name": "shop", "manifest": "Cargo.toml"}]
    model = {"units": units, "workspace": [{"tool": "cargo", "root": ".", "manifest": "Cargo.toml",
                                            "members": list(members)}] if members else []}
    return premap.write(manifest, sources=(
        SimpleNamespace(NAME=mercury_ci.NAME, VERSION="1", RANK="reader", run=ci),
        SimpleNamespace(NAME="cargo", VERSION="1", RANK="model", run=lambda context: {"facts": model}), nextest))


def planned(record: dict, files: dict) -> tuple[list[dict], dict]:
    """What the Rust observer preselects for `record`, and its plan."""
    options = dynamic.offered(rust, record, sorted(files), lambda rel: files.get(rel, ""))
    picks = dynamic.preselected(options)
    plan = rust.plan(dynamic._planned(record, options, picks), sorted(files), lambda rel: files.get(rel, ""))
    assert not dynamic.unplanned(picks, plan)
    return picks, plan


def record_of(*argvs, **more) -> dict:
    """The record of a crate whose CI runs `argvs`, one step each."""
    return {"units": [{"kind": "cargo-crate", "root": ".", "name": "shop"}], "workspace": [], "toolchains": [],
            "tests": [{"root": ".", "runner": "cargo nextest", "argv": argv, "source": "ci",
                       "declared_in": f"{WORKFLOW}#jobs.test.steps.{number}"} for number, argv in enumerate(argvs)], **more}


# ------------------------------------------------------------------ the corpus: Halloy and Neovide

def test_a_suite_like_halloy_s_keeps_its_profile_packages_and_variables(tmp_path):
    """`examples/halloy` with the names of its packages and its variables written in the workflow: APT packages, the
    action that installs nextest, then the suite of the whole workspace."""
    files = {**CRATE, CONFIG: HALLOY_CONFIG}
    document = {**workflow(**{"build-clippy-test": job(
        {"uses": "actions/checkout@v7"},
        {"name": "Install dependencies", "run": "sudo apt update\nsudo apt-get install -y git mold clang libasound2-dev"},
        {"uses": "taiki-e/install-action@v2", "with": {"tool": "cargo-nextest"}},
        {"name": "Test", "run": " ".join(HALLOY)},
        env={"RUSTFLAGS": "-C linker=clang -C link-arg=-fuse-ld=mold"})}), "env": {"CARGO_TERM_COLOR": "always"}}
    record = pre_map(tmp_path, files, (WORKFLOW, document))
    here = f"{WORKFLOW}#jobs.build-clippy-test"
    [suite] = record["tests"]
    assert suite["argv"] == HALLOY and suite["runner"] == "cargo nextest" and suite["declared_in"] == f"{here}.steps.3"
    assert (suite["nextest_profile"], suite["nextest_config"]) == ("ci", CONFIG)
    assert [one["name"] for one in record["packages"] if one["ecosystem"] == "apt" and not one.get("optional")] == [
        "git", "mold", "clang", "libasound2-dev"]
    assert all(entry.get("tests") is not False for entry in record["ci_jobs"])
    assert not [gap for gap in record["gaps"] if "no command Daodan reads as a test runner" in gap.get("detail", "")]
    profile, = [row for row in record["test_profiles"] if row["profile"] == "ci"]
    assert (profile["declared_in"], profile["line"], profile["settings"]) == (f"{CONFIG}#profile.ci", 1, {"fail-fast": False})

    picks, plan = planned(record, files)
    [run] = plan["runs"]  # not the convention beside it
    assert run == {"root": ".", "runner": "cargo test", "declared_in": f"{here}.steps.3",
                   "argv": ["cargo", "test", "--locked", "--workspace", "--all-targets", "--no-fail-fast"]}
    job_steps = dynamic.ci_steps(record, picks)
    assert [step["packages"] for step in job_steps["steps"]] == [["git", "mold", "clang", "libasound2-dev"]]
    assert job_steps["env"] == {"CARGO_TERM_COLOR": "always", "RUSTFLAGS": "-C linker=clang -C link-arg=-fuse-ld=mold"}


def test_halloy_s_own_job_runs_its_suite_and_says_what_it_does_not_get(tmp_path):
    """The steps of `examples/halloy` as its workflow writes them, annotated as `workflow_linux.mjs` does
    (`test_findings_ci_conditions.py`). The shell reads some packages from a file, so none of that step is prepared, and
    the matrix holds a variable. A gap says each, with the names the step writes, and the suite runs."""
    document = {**workflow(**{"build-clippy-test": job(
        {"uses": "actions/checkout@v7"},
        {"name": "Install dependencies", "if": "matrix.target.target == 'linux'",
         "run": "sudo apt update\nsudo apt install $(cat .github/linux-deps.txt) git mold clang\n"},
        {"uses": "dtolnay/rust-toolchain@master", "with": {"toolchain": "stable minus 3 releases"}},
        {"uses": "Swatinem/rust-cache@v2"}, "cargo version",
        "cargo clippy --locked --profile ci --workspace --all-targets -- -D warnings",
        {"name": "Clippy (x86_64-apple-darwin)", "if": "matrix.target.target == 'macos'", "daodanUbuntu": False,
         "run": "cargo clippy --locked --profile ci --workspace --all-targets --target x86_64-apple-darwin -- -D warnings"},
        {"uses": "taiki-e/install-action@v2", "with": {"tool": "cargo-nextest"}}, {"name": "Test", "run": " ".join(HALLOY)},
        env={"RUSTFLAGS": "${{ matrix.target.rustflags }}"})}), "env": {"CARGO_TERM_COLOR": "always"}}
    files = {**CRATE, CONFIG: HALLOY_CONFIG}
    record = pre_map(tmp_path, files, (WORKFLOW, document))
    here = f"{WORKFLOW}#jobs.build-clippy-test.steps"
    assert suites(record) == [HALLOY] and record["tests"][0]["nextest_config"] == CONFIG
    [said] = [gap["detail"] for gap in record["gaps"] if gap["path"] == f"{here}.1"]
    assert "Cannot prepare APT packages git mold clang" in said
    picks, plan = planned(record, files)
    assert [run["argv"] for run in plan["runs"]] == [
        ["cargo", "test", "--locked", "--workspace", "--all-targets", "--no-fail-fast"]]
    before = dynamic.ci_steps(record, picks)
    assert before["env"] == {"CARGO_TERM_COLOR": "always"}
    [variable] = [gap["detail"] for gap in before["gaps"] if gap["path"] == f"{here}.8"]
    assert "the tests do not get RUSTFLAGS" in variable


def test_neovide_s_own_job_gives_its_suite_the_packages_and_variables(tmp_path):
    """The steps of `examples/neovide` as its workflow writes them: a program asked for its version before APT, nextest
    installed by a command, and a second line of the test step that holds an expression of GitHub."""
    apt = ("sudo apt-get update\nsudo apt-get -qq install -y \\\n  curl gnupg ca-certificates git gcc-multilib g++-multilib "
           "cmake \\\n  libssl-dev pkg-config libfreetype6-dev libasound2-dev \\\n  libexpat1-dev libxcb-composite0-dev "
           "libbz2-dev freeglut3-dev \\\n  libxi-dev libfuse2 appstream libfontconfig1-dev\n")
    document = {**workflow(test=job(
        {"uses": "actions/checkout@v4"},
        {"name": "Setup toolchain", "uses": "dtolnay/rust-toolchain@master", "with": {"toolchain": "${{ matrix.toolchain }}"}},
        {"name": "Show toolchain info", "run": "cargo --version --verbose"},
        {"name": "Install neovim", "uses": "rhysd/action-setup-vim@v1", "with": {"neovim": True, "version": "v0.12.0"}},
        {"name": "Install dependencies (Linux)", "if": "matrix.os == 'ubuntu-latest'", "run": apt},
        {"name": "Install Cargo Binstall", "uses": "cargo-bins/cargo-binstall@main"},
        {"name": "Install cargo-nextest", "run": "cargo binstall -y --locked cargo-nextest"},
        {"uses": "Swatinem/rust-cache@v2"},
        {"name": "Test", "env": {"RUST_BACKTRACE": "full"}, "run": (
            "cargo nextest run --profile ci\n"
            "mv target/nextest/ci/results.xml target/nextest/ci/results-${{ matrix.os }}.xml\n")},
        {"name": "Prepare test results", "run": (
            "mkdir -p test-results-${{ matrix.os }}-${{ matrix.toolchain }}\n"
            "mv target/nextest/ci/results-*.xml test-results-${{ matrix.os }}-${{ matrix.toolchain }}/\n")},
        {"name": "Upload test results", "uses": "actions/upload-artifact@v4"},
        env={"RUSTUP_TOOLCHAIN": "${{ matrix.toolchain }}"})),
        "defaults": {"run": {"shell": "bash"}},
        "env": {"CARGO_TERM_COLOR": "always", "MACOSX_DEPLOYMENT_TARGET": "12.0"}}
    files = {**CRATE, CONFIG: NEOVIDE_CONFIG}
    record = pre_map(tmp_path, files, (WORKFLOW, document))
    [suite] = record["tests"]
    assert suite["argv"] == NEOVIDE and (suite["nextest_profile"], suite["nextest_config"]) == ("ci", CONFIG)
    picks, plan = planned(record, files)
    assert [run["argv"] for run in plan["runs"]] == [["cargo", "test", "--tests", "--no-fail-fast"]]
    before = dynamic.ci_steps(record, picks)
    assert before["env"] == {"CARGO_TERM_COLOR": "always", "MACOSX_DEPLOYMENT_TARGET": "12.0", "RUST_BACKTRACE": "full"}
    [installed] = [step["packages"] for step in before["steps"] if step.get("packages")]
    assert len(installed) == 19 and {"cmake", "g++-multilib", "libfontconfig1-dev"} <= set(installed)
    assert [step["run"] for step in before["steps"] if not step.get("packages")] == ["cargo --version --verbose"]
    [neovim] = [gap for gap in before["gaps"] if gap["path"] == f"{WORKFLOW}#jobs.test.steps.3"]
    assert neovim["kind"] == "ci_step_not_run" and "rhysd/action-setup-vim@v1" in neovim["detail"]
    [variable] = [gap["detail"] for gap in before["gaps"] if gap["path"] == f"{WORKFLOW}#jobs.test.steps.8"]
    assert "the tests do not get RUSTUP_TOOLCHAIN" in variable
    assert not [gap for gap in before["gaps"] if "binstall -y" in gap["detail"] or "APT" in gap["detail"]]


@pytest.mark.parametrize("step, top, found", [
    ({"run": "cargo nextest run", "env": {"NEXTEST_PROFILE": "ci"}}, {}, "ci"),
    ({"run": "cargo nextest run"}, {"NEXTEST_PROFILE": "ci"}, "ci"),
    ({"run": "NEXTEST_PROFILE=ci cargo nextest run"}, {}, "ci"),
    ({"run": "env NEXTEST_PROFILE=ci cargo nextest run"}, {}, "ci"),
    ({"run": "export NEXTEST_PROFILE=ci\ncargo nextest run"}, {}, "ci"),
    ({"run": "cargo nextest run -P slow", "env": {"NEXTEST_PROFILE": "ci"}}, {}, "slow"),  # an option wins
    ({"run": "cargo nextest run"}, {}, "default"),
    ({"run": "cargo nextest run", "env": {"NEXTEST_PROFILE": "${{ matrix.profile }}"}}, {}, None),
    ({"run": 'cargo nextest run --profile "$PROFILE"'}, {}, None),
], ids=["step", "workflow", "inline", "env", "export", "option", "default", "expression", "shell"])
def test_the_profile_is_the_one_nextest_chooses(tmp_path, step, top, found):
    config = "[profile.ci]\nretries = 2\n[profile.slow]\nslow-timeout = '2m'\n"
    record = pre_map(tmp_path, {**CRATE, CONFIG: config}, (WORKFLOW, {**workflow(test=job(step)), "env": top}))
    [suite] = record["tests"]
    assert suite.get("nextest_profile") == found
    assert suite.get("nextest_config") == (CONFIG if found else None)


def test_a_profile_that_no_file_declares_keeps_its_name_without_a_file(tmp_path):
    record = pre_map(tmp_path, {**CRATE, CONFIG: "[profile.slow]\nretries = 1\n"},
                     (WORKFLOW, workflow(test=job("cargo nextest run --profile=ci"))))
    [suite] = record["tests"]
    assert suite["nextest_profile"] == "ci" and "nextest_config" not in suite


def test_a_configuration_the_command_names_is_read_where_it_is_inside_the_checkout(tmp_path):
    files = {**CRATE, "ci/nextest.toml": "[profile.ci]\nretries = 3\n"}
    record = pre_map(tmp_path, files, (WORKFLOW, workflow(
        test=job("cargo nextest run --config-file ci/nextest.toml -P ci"))))
    [suite] = record["tests"]
    assert (suite["nextest_profile"], suite["nextest_config"]) == ("ci", "ci/nextest.toml")
    assert [row["settings"] for row in record["test_profiles"] if row["profile"] == "ci"] == [{"retries": 3}]
    outside = pre_map(tmp_path / "outside", CRATE, (WORKFLOW, workflow(
        test=job("cargo nextest run --config-file ../nextest.toml -P ci"))))
    assert "test_profiles" not in outside and "nextest_config" not in outside["tests"][0]


def test_a_suite_below_its_package_reads_the_configuration_of_its_workspace(tmp_path):
    files = {**CRATE, CONFIG: NEOVIDE_CONFIG, "crates/notes.md": "notes\n"}
    record = pre_map(tmp_path, files, (WORKFLOW, workflow(test=job(
        {"run": "cargo nextest run -P ci", "working-directory": "crates"}))))
    [suite] = record["tests"]
    assert (suite["root"], suite["nextest_config"]) == ("crates", CONFIG)


def test_a_member_s_suite_reads_the_configuration_of_its_workspace(tmp_path):
    files = {"Cargo.toml": '[workspace]\nmembers = ["cart"]\n', "cart/Cargo.toml": '[package]\nname = "cart"\n',
             "cart/src/lib.rs": "#[test]\nfn a() {}\n", CONFIG: "[profile.ci]\n"}
    record = pre_map(tmp_path, files, (WORKFLOW, workflow(
        test=job({"run": "cargo nextest run -P ci", "working-directory": "cart"}))), members=["cart"])
    [suite] = record["tests"]
    assert suite["root"] == "cart" and suite["nextest_config"] == CONFIG


# ------------------------------------------------------------------ the command line

TARGETS = {
    "cargo nextest run -p crate_a": ((("crate_a",), (), None, (), ()), ["-p", "crate_a", "--tests"]),
    "cargo nextest run --package=crate_a": ((("crate_a",), (), None, (), ()), ["--package", "crate_a", "--tests"]),
    "cargo nextest run --workspace --exclude crate_b": (
        ((), ("crate_b",), None, (), ()), ["--workspace", "--exclude", "crate_b", "--tests"]),
    "cargo nextest run -p crate_a --features feat1": (
        (("crate_a",), (), None, (), ("feat1",)), ["-p", "crate_a", "--features", "feat1", "--tests"]),
    "cargo nextest run -p crate_a -Ffeat1": (
        (("crate_a",), (), None, (), ("feat1",)), ["-p", "crate_a", "-F", "feat1", "--tests"]),
    "cargo nextest run --all-features": (None, ["--all-features", "--tests"]),
    "cargo nextest run --no-default-features --lib --bins": (None, ["--no-default-features", "--lib", "--bins"]),
    "cargo nextest run --manifest-path sub/Cargo.toml": (
        ((), (), "sub/Cargo.toml", (), ()), ["--manifest-path", "sub/Cargo.toml", "--tests"]),
    "cargo nextest run --cargo-profile release --test api -j 2": (None, ["--profile", "release", "--test", "api"]),
    "cargo-nextest nextest run --all": (None, ["--all", "--tests"]),
    "cargo --locked nextest --no-pager r --release": (None, ["--release", "--tests"]),
}


@pytest.mark.parametrize("line", TARGETS)
def test_the_target_of_a_suite_is_cargo_s_and_its_command_runs_the_same_programs(line):
    target, words = TARGETS[line]
    argv = line.split()
    assert test_runners.cargo_target(argv) == target
    assert test_runners.as_cargo_test(argv) == (["cargo", "test", *words, "--no-fail-fast"], [])


def test_a_suite_of_a_feature_in_a_member_s_folder_is_that_member_s():
    argv = "cargo nextest run --no-default-features --features wayland".split()
    assert test_runners.cargo_target(argv, "cart") == (
        (), (), "cart/Cargo.toml", ("--no-default-features",), ("wayland",))
    assert test_runners.cargo_target([*argv, "--workspace"], "cart") is None


def test_a_group_of_letters_can_end_with_an_option_that_has_a_value():
    argv = "cargo nextest run -rp cart -vj4".split()
    assert test_runners.as_cargo_test(argv) == (["cargo", "test", "-r", "-p", "cart", "--tests", "--no-fail-fast"], [])


@pytest.mark.parametrize("one, other", [
    ("--workspace", "--workspace --all-features"), ("--no-default-features", "--all-features"), ("--features a", "-F b"),
    ("", "--release"), ("", "--cargo-profile ci"), ("", "--target x86_64-unknown-linux-musl"), ("", "--workspace"),
    ("", "--archive-file a.tar.zst"), ("", "--target-dir $OUT"), ("-E 'test(a)'", "-E 'test(b)'"),
])
def test_suites_with_other_programs_or_tests_are_two(one, other):
    """The second is declared too, and a suite `cargo test` cannot run never takes the place of one it can."""
    facts, _ = read_ci((WORKFLOW, workflow(a=job(f"cargo nextest run {one}"), b=job(f"cargo nextest run {other}"))))
    assert len(suites(facts)) == 2


@pytest.mark.parametrize("one, other", [
    ("--partition hash:1/2", "--partition hash:2/2"), ("--all", "--workspace"), ("-r", "--release"), ("", "--retries 2"),
    ("-E 'test(a)'", "--filter-expr 'test(a)'")])
def test_two_names_or_parts_of_one_suite_are_one(one, other):
    facts, _ = read_ci((WORKFLOW, workflow(a=job(f"cargo nextest run {one}"), b=job(f"cargo nextest run {other}"))))
    assert len(suites(facts)) == 1


@pytest.mark.parametrize("words", ["--test-threads=1", "--test-threads 1", "-j 1", "-j1", "--jobs 1", "--no-capture -j 4"])
@pytest.mark.parametrize("after", ["", " -- --nocapture"])
def test_a_suite_of_one_test_at_a_time_stays_so(words, after):
    """Its tests share something, a database or a port. nextest runs one at a time also to show their output. A number
    above 1 is the CI machine's: the container has its own. The variable is libtest's, so a benchmark with its own harness
    does not see an option it would refuse."""
    argv = f"cargo nextest run {words} parse{after}".split()
    assert test_runners.as_cargo_test(argv) == (
        ["env", "RUST_TEST_THREADS=1", "cargo", "test", "--tests", "--no-fail-fast", "--", "parse"], [])


@pytest.mark.parametrize("line, env, serial", [
    ("cargo nextest run", {}, True), ("cargo nextest run -j 4", {}, False),
    ("cargo nextest run", {"NEXTEST_TEST_THREADS": "4"}, False), ("cargo nextest run -P fast", {}, False),
    ("cargo nextest run -P fast", {"NEXTEST_TEST_THREADS": 1}, True),
    ("env NEXTEST_TEST_THREADS=1 cargo nextest run -P fast", {}, True),
    ("env NEXTEST_TEST_THREADS=4 cargo nextest run", {"NEXTEST_TEST_THREADS": "1"}, False),
])
def test_the_threads_are_the_ones_nextest_chooses(tmp_path, line, env, serial):
    """The command's, else the variable's, else the profile's. The GitLab job writes its number as YAML has it."""
    files = {**CRATE, CONFIG: "[profile.default]\ntest-threads = 1\n[profile.fast]\ntest-threads = 8\n"}
    for name, document in ((WORKFLOW, workflow(test=job({"run": line, "env": env}))),
                           (".gitlab-ci.yml", {"test": {"image": "rust:1.92", "variables": env, "script": [line]}})):
        _, plan = planned(pre_map(tmp_path / name, files, (name, document)), files)
        assert ["RUST_TEST_THREADS=1" in run["argv"] for run in plan["runs"]] == [serial]


@pytest.mark.parametrize("line, more, said", [
    ("cargo nextest run", {"container": "rust:1.92", "daodanUbuntu": None}, "the settings of its profile in"),
    ('cargo nextest run --profile "$PROFILE"', {}, "the settings of its profile in"),
    ("cargo nextest run --config-file $CONFIG", {}, "its configuration `$CONFIG`"),
    ("cargo nextest run -P ci", {"container": "rust:1.92", "daodanUbuntu": None}, None),
])
def test_a_profile_daodan_cannot_tell_is_said(tmp_path, line, more, said):
    """The CI or the shell chooses it, so its threads and filters can miss: silence would blame the project's tests."""
    files = {**CRATE, CONFIG: "[profile.default]\ntest-threads = 1\n[profile.ci]\ntest-threads = 4\n"}
    _, plan = planned(pre_map(tmp_path, files, (WORKFLOW, workflow(test=job(line, **more)))), files)
    assert [run["argv"] for run in plan["runs"]] == [["cargo", "test", "--tests", "--no-fail-fast"]]
    assert [(gap["kind"], said in gap["detail"]) for gap in plan["gaps"]] == ([("test_selection_widened", True)] if said else [])


@pytest.mark.parametrize("argv, words, lost", [
    (["cargo", "nextest", "run", "-E", "test(parse)"], ["--tests"], ["`-E test(parse)`"]),
    (["cargo", "nextest", "run", "--partition", "hash:1/2"], ["--tests"], ["`--partition hash:1/2`"]),
    (["cargo", "+nightly", "nextest", "run"], ["--tests"], ["the toolchain `+nightly`"]),
], ids=["filterset", "partition", "toolchain"])
def test_what_cargo_test_cannot_choose_is_said(argv, words, lost):
    assert test_runners.as_cargo_test(argv) == (["cargo", "test", *words, "--no-fail-fast"], lost)
    plan = rust.plan(record_of(argv), sorted(CRATE), CRATE.get)
    assert [run["argv"] for run in plan["runs"]] == [["cargo", "test", *words, "--no-fail-fast"]]
    [gap] = plan["gaps"]
    assert gap["kind"] == "test_selection_widened" and lost[0] in gap["detail"] and gap["path"].endswith("steps.0")


@pytest.mark.parametrize("line, tail", [
    ("cargo nextest run parse", ["--", "parse"]),
    ("cargo nextest run parse -- --skip slow", ["--", "parse", "--skip", "slow"]),
    ("cargo nextest run --run-ignored all", ["--", "--include-ignored"]),
    ("cargo nextest run --run-ignored only", ["--", "--ignored"]),
    ("cargo nextest run --retries 2 --max-fail=3", []),
])
def test_the_names_and_the_ignored_tests_go_to_the_test_programs(line, tail):
    assert test_runners.as_cargo_test(line.split()) == (["cargo", "test", "--tests", "--no-fail-fast", *tail], [])


def test_the_default_filter_of_a_profile_is_said_and_so_is_the_one_it_inherits():
    profiles = [{"tool": "cargo-nextest", "profile": "default", "declared_in": f"{CONFIG}#profile.default",
                 "settings": {"default-filter": "not test(slow)"}},
                {"tool": "cargo-nextest", "profile": "ci", "declared_in": f"{CONFIG}#profile.ci"}]
    plan = rust.plan(record_of(NEOVIDE, test_profiles=profiles), sorted(CRATE), CRATE.get)
    [gap] = plan["gaps"]
    assert gap["kind"] == "test_selection_widened" and "`not test(slow)`" in gap["detail"]
    whole = rust.plan(record_of([*NEOVIDE, "--ignore-default-filter"], test_profiles=profiles), sorted(CRATE), CRATE.get)
    assert whole["gaps"] == []


def test_a_filter_that_leaves_no_test_out_is_none():
    """`all()`, nextest's own default, in the command or in the profile."""
    profiles = [{"tool": "cargo-nextest", "profile": name, "declared_in": f"{CONFIG}#profile.{name}",
                 "settings": {"default-filter": text}} for name, text in (("default", "not test(slow)"), ("ci", "all()"))]
    for argv in (NEOVIDE, [*NEOVIDE, "-E", "all()"]):
        assert rust.plan(record_of(argv, test_profiles=profiles), sorted(CRATE), CRATE.get)["gaps"] == []


def test_what_a_profile_does_around_the_tests_is_said():
    found = profiles({CONFIG: ('experimental = ["setup-scripts"]\n[scripts.setup.db]\ncommand = "./ci/seed.sh"\n'
                               '[profile.ci]\nrun-extra-args = ["--mute"]\n[[profile.ci.scripts]]\nfilter = "all()"\n'
                               'setup = "db"\n')})
    plan = rust.plan(record_of(NEOVIDE, test_profiles=found["facts"]["test_profiles"]), sorted(CRATE), CRATE.get)
    [gap] = plan["gaps"]
    assert "without the `run-extra-args` of its profile, the `scripts` of its profile" in gap["detail"]


# ------------------------------------------------------------------ what is no suite

NO_SUITE = ["cargo nextest archive --archive-file target/nextest.tar.zst",  # examples/atuin
            "cargo nextest list", "cargo nextest show-config version", "cargo nextest show-config test-groups",
            "cargo nextest self update", "cargo nextest --version", "cargo nextest -V", "cargo nextest --help",
            "cargo nextest run --help", "cargo nextest run --no-run", "cargo nextest run --workspace --no-run --locked",
            "cargo nextest", "cargo run -- nextest run", "cargo install cargo-nextest", "echo cargo nextest run"]


@pytest.mark.parametrize("line", NO_SUITE)
def test_a_command_that_runs_no_test_is_no_suite(line):
    assert test_runners.nextest_run(line.split()) is None
    facts, _ = read_ci((WORKFLOW, workflow(test=job("sudo apt-get install -y cmake", line))))
    assert "tests" not in facts and [entry.get("tests") for entry in facts["ci_jobs"]] == [False]


def test_a_configuration_without_a_command_gives_its_profiles_and_no_suite(tmp_path):
    """`examples/lldap` has the file and no CI command that runs nextest, and in `examples/ratatui-lib` only the settings
    of an editor's tool name it."""
    files = {**CRATE, CONFIG: HALLOY_CONFIG}
    record = pre_map(tmp_path, files, (WORKFLOW, workflow(test=job("cargo xtask test"))))
    assert "tests" not in record
    assert [row["profile"] for row in record["test_profiles"]] == ["default", "ci"]
    _, plan = planned(record, files)
    assert [run["argv"] for run in plan["runs"]] == [rust.ARGV]  # Cargo's own convention, as without the file


def test_a_suite_from_a_build_made_elsewhere_is_said_and_never_run():
    """`examples/atuin`: the job that builds the archive runs no test, the one that takes it has no source to build."""
    argv = ["cargo-nextest", "nextest", "run", "--archive-file", "nextest.tar.zst"]
    facts, _ = read_ci((WORKFLOW, workflow(build=job("cargo nextest archive --archive-file nextest.tar.zst"),
                                           test=job(" ".join(argv)))))
    assert suites(facts) == [argv]
    plan = rust.plan(record_of(argv), sorted(CRATE), CRATE.get)
    assert [run["argv"] for run in plan["runs"]] == [rust.ARGV]
    [gap] = plan["gaps"]
    assert gap["kind"] == "runner_not_observed" and "`--archive-file` takes the tests from a build" in gap["detail"]


@pytest.mark.parametrize("argv, cause", [
    (["cargo", "nextest", "run", "--from-the-future", "3"], "does not know its option `--from-the-future`"),
    (["cargo", "nextest", "run", "-p", "$CRATE"], "the shell decides `$CRATE`"),
    (["cargo", "nextest", "run", "parse", "--", "--exact"], "`--exact` holds for the names after `--` alone"),
], ids=["unknown option", "computed word", "exact"])
def test_a_suite_no_cargo_test_command_runs_the_same_is_a_gap(argv, cause):
    plan = rust.plan(record_of(argv), sorted(CRATE), CRATE.get)
    assert [(gap["kind"], cause in gap["detail"]) for gap in plan["gaps"]] == [("runner_not_observed", True)]
    assert all("nextest" not in run["argv"] for run in plan["runs"])


# ------------------------------------------------------------------ the file of the profiles

def profiles(files: dict[str, str]) -> dict | None:
    return nextest.run(SimpleNamespace(inventory=SimpleNamespace(files=sorted(files), text=files.__getitem__)))


def test_the_profiles_have_their_line_and_settings():
    text = ('nextest-version = { required = "0.9.98" }\n\n[profile.default]\nretries = 2\nthreads-required = 2\n'
            'default-filter = "not test(slow)"\n\n[profile.ci]\ninherits = "default"\nfail-fast = false\n'
            'slow-timeout = { period = "60s", terminate-after = 2 }\ntest-threads = 4\n[profile.ci.junit]\n'
            'path = "junit.xml"\n\n[[profile.ci.overrides]]\nfilter = "test(net)"\nretries = 5\n\n'
            "[test-groups]\nserial = { max-threads = 1 }\n")
    found = profiles({CONFIG: text})
    assert found["gaps"] == []
    default, ci = found["facts"]["test_profiles"]
    requires = {"required": "0.9.98"}
    assert default == {"tool": "cargo-nextest", "profile": "default", "declared_in": f"{CONFIG}#profile.default", "line": 3,
                       "settings": {"default-filter": "not test(slow)", "retries": 2, "threads-required": 2},
                       "requires": requires}
    assert ci["line"] == 8 and ci["requires"] == requires
    assert ci["settings"] == {"inherits": "default", "slow-timeout": {"period": "60s", "terminate-after": 2},
                              "test-threads": 4, "fail-fast": False, "junit": {"path": "junit.xml"}}


def test_a_suite_behind_a_program_daodan_does_not_read_is_a_gap_and_never_starts_nextest():
    for line in ("cross-env RUST_LOG=1 cargo nextest run", "env -u RUST_LOG cargo nextest run"):
        facts, _ = read_ci((WORKFLOW, workflow(test=job(line))))
        assert suites(facts) == [line.split()]
        plan = rust.plan(record_of(*suites(facts)), sorted(CRATE), CRATE.get)
        assert [run["argv"] for run in plan["runs"]] == [rust.ARGV]
        [gap] = plan["gaps"]
        assert gap["kind"] == "runner_not_observed" and "the words before `nextest`" in gap["detail"]
    facts, _ = read_ci((WORKFLOW, workflow(test=job("/usr/bin/env RUST_LOG=info cargo nextest run"))))
    plan = rust.plan(record_of(*suites(facts)), sorted(CRATE), CRATE.get)
    assert [run["argv"] for run in plan["runs"]] == [
        ["env", "RUST_LOG=info", "cargo", "test", "--tests", "--no-fail-fast"]] and plan["gaps"] == []


@pytest.mark.parametrize("text, kind", [
    ("[profile.ci\nretries = 2\n", "manifest_unreadable"),
    ("[profile]\nci = 3\n", "manifest_partial"),
    ("profile = 3\n", "manifest_partial"),
], ids=["syntax", "a profile", "the table"])
def test_a_file_nextest_refuses_is_a_gap_and_no_other_reader_s(tmp_path, text, kind):
    found = profiles({CONFIG: text})
    [gap] = found["gaps"]
    assert (gap["kind"], gap["path"]) == (kind, CONFIG) and gap["remedy"]
    record = pre_map(tmp_path, {**CRATE, CONFIG: text}, (WORKFLOW, workflow(test=job("cargo nextest run -P ci"))))
    [suite] = record["tests"]
    assert suite["nextest_profile"] == "ci" and "nextest_config" not in suite
    [told] = [gap for gap in record["gaps"] if gap["path"] == CONFIG]
    assert told["kind"] == kind and told["source"] == premap.label(nextest)
    # A file that can declare no dependency hides none from the check of step 9.
    assert list(coverage_gaps({}, {"gaps": [told]})) == []
    assert list(coverage_gaps({}, {"gaps": [{**told, "source": "cargo@1", "kind": "manifest_unreadable"}]}))


@pytest.mark.parametrize("text", [
    "nextest-version = { required = 2024-01-01 }\n", "nextest-version = 1\n", '[profile.""]\nretries = 2\n',
    '[profile.ci]\ninherits = ["default"]\n', "[profile.ci]\ndefault-filter = 3\n",
], ids=["a date", "a number", "no name", "inherits", "filter"])
@pytest.mark.parametrize("config", [CONFIG, "ci/nextest.toml"])
def test_a_value_of_another_type_is_a_gap_and_the_suite_still_runs(tmp_path, text, config):
    """Valid TOML that nextest refuses never stops the pre-map or the plan, in either way a file is read."""
    files = {**CRATE, config: text}
    named = [] if config == CONFIG else ["--config-file", config]
    record = pre_map(tmp_path, files, (WORKFLOW, workflow(test=job(" ".join([*NEOVIDE, *named])))))
    assert [gap["kind"] for gap in record["gaps"] if gap["path"] == config] == ["manifest_partial"]
    assert all(row["profile"] for row in record["test_profiles"])
    _, plan = planned(record, files)
    assert [run["argv"] for run in plan["runs"]] == [["cargo", "test", "--tests", "--no-fail-fast"]] and not plan["gaps"]


@pytest.mark.parametrize("config", [CONFIG, "ci/nextest.toml"])
def test_a_file_that_two_suites_name_gives_its_gap_once(tmp_path, config):
    record = pre_map(tmp_path, {**CRATE, config: "[profile.ci\n"}, (WORKFLOW, workflow(
        a=job(f"cargo nextest run --config-file {config} -P a"), b=job(f"cargo nextest run --config-file {config} -P b"))))
    assert len([gap for gap in record["gaps"] if gap["path"] == config]) == 1


def test_only_the_file_of_a_project_is_read():
    files = {"{{cookiecutter.project_slug}}/.config/nextest.toml": "[profile.ci]\n", "nextest.toml": "[profile.ci]\n",
             "docs/nextest.toml": "[profile.ci]\n", "app.config/nextest.toml": "[profile.ci]\n"}
    assert profiles(files) is None
    found = profiles({**files, "tools/.config/nextest.toml": "[profile.ci]\n"})
    assert {row["declared_in"].partition("#")[0] for row in found["facts"]["test_profiles"]} == {
        "tools/.config/nextest.toml"}


def test_an_empty_file_has_the_profile_every_project_has():
    assert profiles({CONFIG: ""})["facts"]["test_profiles"] == [
        {"tool": "cargo-nextest", "profile": "default", "declared_in": CONFIG}]


# ------------------------------------------------------------------ the suites of a CI

def test_two_profiles_of_a_folder_are_two_suites_each_with_its_own_job(tmp_path):
    files = {**CRATE, CONFIG: "[profile.ci]\n[profile.e2e]\n"}
    record = pre_map(tmp_path, files, (WORKFLOW, workflow(
        unit=job("sudo apt-get install -y cmake", "cargo nextest run --profile ci --lib"),
        e2e=job("sudo apt-get install -y xvfb", "cargo nextest run --profile e2e --test ui",
                env={"DISPLAY": ":99"}))))
    assert [suite["nextest_profile"] for suite in record["tests"]] == ["ci", "e2e"]
    picks, plan = planned(record, files)
    assert [run["argv"][2:-1] for run in plan["runs"]] == [["--lib"], ["--test", "ui"]] and plan["gaps"] == []
    for run, name, env in zip(plan["runs"], ("cmake", "xvfb"), ({}, {"DISPLAY": ":99"}), strict=True):
        before = dynamic.ci_steps(record, [run])
        assert [step["packages"] for step in before["steps"]] == [[name]] and before["env"] == env


def test_two_suites_of_the_same_programs_run_once():
    argvs = ["cargo nextest run --profile ci".split(), "cargo nextest run --profile e2e".split()]
    plan = rust.plan(record_of(*argvs), sorted(CRATE), CRATE.get)
    assert [run["declared_in"] for run in plan["runs"]] == [f"{WORKFLOW}#jobs.test.steps.0"]
    [gap] = plan["gaps"]
    assert gap["kind"] == "not_planned" and gap["path"].endswith("steps.1") and "steps.0" in gap["detail"]


def test_two_suites_of_the_same_programs_keep_the_setup_of_each_job(tmp_path):
    """Their filters are lost, so each runs the same tests, but only one job prepares the database."""
    record = pre_map(tmp_path, CRATE, (WORKFLOW, workflow(
        unit=job("cargo nextest run -E 'not test(db)'"),
        db=job("sudo apt-get install -y libpq-dev", "cargo nextest run -E 'test(db)'",
               env={"DATABASE_URL": "postgres://localhost/shop"}))))
    _, plan = planned(record, CRATE)
    unit, db = plan["runs"]
    assert unit["argv"] == db["argv"] and [gap["kind"] for gap in plan["gaps"]] == ["test_selection_widened"] * 2
    assert dynamic.ci_steps(record, [unit]) == {"steps": [], "gaps": [], "env": {}}
    before = dynamic.ci_steps(record, [db])
    assert [step["packages"] for step in before["steps"]] == [["libpq-dev"]]
    assert before["env"] == {"DATABASE_URL": "postgres://localhost/shop"}


def test_a_suite_and_the_doctests_beside_it_both_run(tmp_path):
    """nextest runs no doctest: a project runs them with `cargo test --doc` in the same step."""
    record = pre_map(tmp_path, CRATE, (WORKFLOW, workflow(
        test=job("cargo nextest run --workspace\ncargo test --doc"))))
    assert suites(record) == [["cargo", "nextest", "run", "--workspace"], ["cargo", "test", "--doc"]]
    _, plan = planned(record, CRATE)
    assert sorted(run["argv"] for run in plan["runs"]) == [
        ["cargo", "test", "--doc"], ["cargo", "test", "--workspace", "--tests", "--no-fail-fast"]]


def test_the_packages_of_one_job_never_reach_the_suite_of_another_package():
    facts, _ = read_ci((WORKFLOW, workflow(
        a=job("sudo apt-get install -y cmake", "cargo nextest run -p crate_a"),
        b=job("sudo apt-get install -y protobuf-compiler", "cargo nextest run -p crate_b"))))
    assert suites(facts) == [["cargo", "nextest", "run", "-p", "crate_a"], ["cargo", "nextest", "run", "-p", "crate_b"]]
    bound = {step["tests"]: step["packages"] for step in facts["ci_steps"] if step.get("packages")}
    assert bound == {f"{WORKFLOW}#jobs.a.steps.1": ["cmake"], f"{WORKFLOW}#jobs.b.steps.1": ["protobuf-compiler"]}


def test_a_service_of_the_job_is_the_suite_s(tmp_path):
    record = pre_map(tmp_path, CRATE, (WORKFLOW, workflow(test=job(
        "cargo nextest run", services={"postgres": {"image": "postgres:17", "ports": ["5432:5432"]}},
        env={"DATABASE_URL": "postgres://localhost/shop"}))))
    assert [(one["name"], one["image"]) for one in record["services"]] == [("postgres", "postgres:17")]
    picks, _ = planned(record, CRATE)
    assert dynamic.ci_steps(record, picks)["env"] == {"DATABASE_URL": "postgres://localhost/shop"}


def test_a_task_that_the_ci_runs_gives_the_suite():
    files = {"pyproject.toml": '[tool.poe.tasks]\ntest = { cmd = "cargo nextest run -P ci", env = { RUST_LOG = "info" } }\n'}
    facts, gaps = read_ci((WORKFLOW, workflow(test=job("sudo apt-get install -y cmake", "uv run poe test"))), files=files)
    assert suites(facts) == [["cargo", "nextest", "run", "-P", "ci"]] and gaps == []
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert step["env"] == {"RUST_LOG": "info"}


def test_a_gitlab_job_gives_the_suite_its_packages_and_variables():
    document = {"variables": {"CARGO_TERM_COLOR": "never"},
                "test": {"image": "rust:1.92", "variables": {"NEXTEST_PROFILE": "ci"}, "script": [
                    "apt-get update && apt-get install -y cmake", "cargo install --locked cargo-nextest",
                    "cargo nextest run --workspace"]},
                "archive": {"image": "rust:1.92", "script": ["cargo nextest archive --archive-file a.tar.zst"]}}
    facts, _ = read_ci((".gitlab-ci.yml", document))
    assert suites(facts) == [["cargo", "nextest", "run", "--workspace"]]
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert step["env"]["NEXTEST_PROFILE"] == "ci"
    assert nextest.profile(facts, facts["tests"][0]) == ("ci", None)
    assert "cmake" in json.dumps(facts["ci_steps"])
    assert not [one for one in facts["ci_steps"] if "cargo install" in one.get("run", "")]


def test_a_sourcehut_task_gives_the_suite_its_packages():
    document = {"image": "ubuntu/lts", "packages": ["cmake"], "sources": ["https://git.sr.ht/~owner/shop"],
                "environment": {"NEXTEST_PROFILE": "ci"},
                "tasks": [{"setup": "cargo install --locked cargo-nextest"}, {"test": "cd shop\ncargo nextest run"}]}
    facts, gaps = read_ci((".build.yml", document))
    assert suites(facts) == [["cargo", "nextest", "run"]] and gaps == []
    assert [one["name"] for one in facts["packages"] if not one.get("optional")] == ["cmake"]
    before = dynamic.ci_steps(facts, facts["tests"])
    assert before["env"] == {"NEXTEST_PROFILE": "ci"} and [step.get("packages") for step in before["steps"]] == [["cmake"]]


@pytest.mark.parametrize("line, left", [
    ("cargo install --locked cargo-nextest", ":"), ("cargo binstall -y cargo-nextest@0.9.154", ":"),
    ("cargo +stable install cargo-nextest --version 0.9.154", ":"), ("cargo nextest --version", ":"),
    ("cargo nextest run --no-run", ":"), ("# nextest\nsudo cargo install cargo-nextest && cargo nextest list", "# nextest\n: && :"),
    ("cargo install cargo-nextest cargo-hack", None), ("cargo install --path nextest", None), ("cargo build", None),
    ("cargo nextest run", None), ("", None),
    ("cargo install cargo-nextest && make fixtures", ": && make fixtures"),
    ("export A=1\ncargo install cargo-nextest", "export A=1\n:"),
    ("if ! cargo nextest --version; then\n  cargo install cargo-nextest\nfi", "if ! :; then\n  :\nfi"),
    ("cargo nextest list > a-${{ matrix.os }}\nmake b", ": > a-${{ matrix.os }}\nmake b"),
])
def test_only_what_prepares_nextest_leaves_a_step(line, left):
    assert mercury_ci._without_nextest(line) == (line if left is None else left)


@pytest.mark.parametrize("text, answer", [
    (":", True), ("# nextest\n: && :\n:", True), ("", False), ("# a note", False), (": > made", False),
    (":\nexport A=1", False), ("if :; then :; fi", False), ("make", False)])
def test_a_text_that_does_nothing_is_no_step(text, answer):
    assert shell.nothing(text) is answer


def test_a_suite_whose_output_is_shown_runs_one_test_at_a_time():
    assert test_runners.as_cargo_test("cargo nextest run -- --nocapture".split()) == (
        ["env", "RUST_TEST_THREADS=1", "cargo", "test", "--tests", "--no-fail-fast"], [])


@pytest.mark.parametrize("last", [{}, {"release": {"uses": "./.github/workflows/release.yml"}},
                                  {"release": {"steps": [{"uses": "actions/checkout@v4"}, {"run": "make"}]}}],
                         ids=["one job", "a reusable workflow", "other steps"])
def test_only_a_step_that_starts_compose_is_one_of_compose(last):
    """For a project without nextest too: the steps of the last job are no `compose` fact, and a job without steps loses
    nothing of the jobs before it."""
    for first, started in (({"uses": "actions/checkout@v4"}, []), ("docker compose up -d", [f"{WORKFLOW}#jobs.test.steps.0"])):
        facts, _ = read_ci((WORKFLOW, workflow(test=job(first, "cargo test"), **last)))
        assert suites(facts) == [["cargo", "test"]]
        assert [step["declared_in"] for step in facts.get("compose", ())] == started


def test_the_sites_of_a_job_point_into_the_text_the_project_wrote():
    """The readers take the text without nextest's installation, a site its place in the project's own."""
    lines = ["cargo install --locked cargo-nextest", "cargo fmt --check"]
    script = "\n".join(lines)
    for document in ((WORKFLOW, workflow(test=job(script))),
                     (".gitlab-ci.yml", {"test": {"image": "ubuntu:24.04", "script": [script]}}),
                     (".build.yml", {"image": "ubuntu/lts", "tasks": [{"test": script}]})):
        facts, _ = read_ci(document)
        assert [script[slice(*site["bytes"])] for one in facts["ci_jobs"] for site in one["alternatives"]] == lines


def test_only_the_shell_text_of_a_pipeline_loses_the_commands_of_nextest():
    name = "cargo nextest list"
    document = workflow(run=job({"name": name, "run": name}, env={"SAID": name}))
    [step] = mercury_ci._without_nextest(document, False)["jobs"]["run"]["steps"]
    assert (step["name"], step["run"]) == (name, ":")
    assert mercury_ci._without_nextest(document, False)["jobs"]["run"]["env"] == {"SAID": name}
    assert document["jobs"]["run"]["steps"][0]["run"] == name


def test_the_folder_of_a_suite_is_the_one_after_the_installation_of_nextest():
    """What declares the suite and what binds its job read the same text, in GitHub Actions and in GitLab."""
    lines = ["cargo install cargo-nextest --locked", "cd backend", "cargo nextest run --all-features"]
    for document in ((WORKFLOW, workflow(test=job("sudo apt-get install -y cmake", "\n".join(lines), env={"A": "1"}))),
                     (".gitlab-ci.yml", {"test": {"image": "ubuntu:24.04", "variables": {"A": "1"}, "script": [
                         "apt-get install -y cmake", " && ".join(lines[:2]), lines[2]]}})):
        facts, _ = read_ci(document)
        assert [test["root"] for test in facts["tests"]] == ["backend"]
        assert [step["packages"] for step in facts["ci_steps"] if step.get("packages")] == [["cmake"]]
        assert [step["env"] for step in facts["ci_steps"] if step.get("test")] == [{"A": "1"}]


def test_what_follows_an_expression_in_a_test_step_is_said_for_the_next_suite():
    """Daodan reads the suite before the expression and runs nothing after it: the second suite can miss that."""
    facts, _ = read_ci((WORKFLOW, workflow(test=job(
        "cargo test -p core\n./scripts/seed-db.sh ${{ matrix.region }}", "cargo test -p app"))))
    here = f"{WORKFLOW}#jobs.test.steps"
    assert [(step["declared_in"], "cause" in step) for step in facts["ci_steps"] if step.get("tests") == f"{here}.1"] == [
        (f"{here}.0", True), (f"{here}.1", False)]


def test_a_step_that_holds_more_than_nextest_runs_without_it():
    """The container has no nextest: as written, the step would stop at its second line."""
    facts, _ = read_ci((WORKFLOW, workflow(test=job(
        "cargo build --workspace\ncargo nextest run --no-run --workspace\n./scripts/prepare-db.sh", "cargo nextest run"))))
    [step] = [step for step in facts["ci_steps"] if not step.get("test")]
    assert step["run"] == "cargo build --workspace\n:\n./scripts/prepare-db.sh"


@pytest.mark.parametrize("before", ["cargo install --locked cargo-nextest", "cargo --version --verbose", "rustc --version"])
def test_what_changes_nothing_for_the_packages_leaves_them_to_the_suite(before):
    """Neither the installation of nextest, which does not run, nor a program that prints its version changes the
    archives of APT. Any other command before the packages can."""
    def packages(*steps):
        facts, _ = read_ci((WORKFLOW, workflow(test=job(*steps, "cargo nextest run"))))
        return [step["packages"] for step in facts["ci_steps"] if step.get("packages")]

    install = "sudo apt-get install -y cmake"
    assert packages(before, install) == packages(f"{before}\n{install}") == [["cmake"]]
    assert packages("./add-archive.sh", install) == []


def test_a_gitlab_line_that_exports_and_installs_nextest_keeps_the_variable():
    """GitLab runs the lines of a job in one shell."""
    facts, _ = read_ci((".gitlab-ci.yml", {"test": {"image": "rust:1.92", "script": [
        "export DATABASE_URL=postgres://postgres/shop\ncargo install --locked cargo-nextest", "cargo nextest run"]}}))
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert step["env"] == {"DATABASE_URL": "postgres://postgres/shop"}


@pytest.mark.parametrize("script, read", [
    ("cargo test\nmv a ${{ matrix.os }}\n", "cargo test"),
    ("cargo test --target ${{ matrix.target }}\n", ""),
    ("if true; then\n  cargo test\n  mv a ${{ matrix.os }}\nfi\n", ""),
    ("cd ${{ matrix.folder }}\ncargo test\n", ""),
    ("cargo test\n", "cargo test\n"),
    ("cat <<EOF\n${{ github.sha }}\nEOF\ncargo test\n", ""),
])
def test_only_the_statements_before_an_expression_are_read(script, read):
    assert shell.before_expression(script) == read


# ------------------------------------------------------------------ step 7

def test_the_observer_never_starts_nextest_and_counts_the_tests_cargo_test_reports():
    plan = rust.plan(record_of(HALLOY), sorted(CRATE), CRATE.get)
    prepare, execute, _ = rust.scripts(plan)
    assert "nextest" not in prepare + execute
    assert "cargo test --locked --workspace --all-targets --no-fail-fast" in execute
    entry, gaps = rust._outcome(plan["runs"][0], "0 1", "running 2 tests\ntest result: ok. 2 passed; 0 failed; 0 ignored\n",
                                "ended")
    assert (entry["state"], entry["tests"], gaps) == ("ran", {"passed": 2, "failed": 0}, [])


def test_a_suite_of_a_member_runs_in_its_folder_beside_the_workspace():
    files = {"Cargo.toml": "", "cart/Cargo.toml": "", "cart/src/lib.rs": "#[test]\nfn a() {}\n"}
    record = {"units": [{"kind": "cargo-crate", "root": "cart", "name": "cart"}], "toolchains": [],
              "workspace": [{"tool": "cargo", "root": ".", "members": ["cart"]}],
              "tests": [{"root": "cart", "runner": "cargo nextest", "argv": ["cargo", "nextest", "run"], "source": "ci",
                         "declared_in": f"{WORKFLOW}#jobs.test.steps.0"}]}
    plan = rust.plan(record, sorted(files), files.get)
    assert [(run["root"], run["argv"]) for run in plan["runs"]] == [
        (".", rust.ARGV), ("cart", ["cargo", "test", "--tests", "--no-fail-fast"])]


@pytest.mark.parametrize("root, line", [
    (".", "cargo nextest run --manifest-path src-tauri/Cargo.toml"), ("src-tauri/src", "cargo nextest run"),
    (".", "cargo test --manifest-path src-tauri/Cargo.toml")])
def test_a_suite_outside_the_folder_of_its_package_keeps_its_job(root, line):
    """It runs where the CI runs it, and Cargo fetches where the manifest is."""
    files = {"src-tauri/Cargo.toml": "", "src-tauri/src/lib.rs": "#[test]\nfn a() {}\n"}
    argv, place = line.split(), f"{WORKFLOW}#jobs.test.steps.0"
    record = {**record_of(argv), "units": [{"kind": "cargo-crate", "root": "src-tauri", "name": "app"}]}
    record["tests"][0].update(root=root, runner=" ".join(argv[:2]))
    plan = rust.plan(record, sorted(files), files.get)
    [own] = [run for run in plan["runs"] if run.get("declared_in") == place]
    assert own["root"] == root and own["argv"][:2] == ["cargo", "test"] and plan["gaps"] == []
    prepare, execute, _ = rust.scripts({**plan, "runs": [own]})
    fetched = "src-tauri" if root == "." else root
    assert f"for f in {fetched};" in prepare.replace("'", "") and shlex.join(own["argv"]) in execute


def test_a_suite_in_a_folder_the_project_does_not_hold_is_a_gap():
    """Cargo would look above it, and run the tests of another package in its place."""
    record = record_of(["cargo", "nextest", "run"])
    record["tests"][0]["root"] = "missing"
    plan = rust.plan(record, sorted(CRATE), CRATE.get)
    assert [run["root"] for run in plan["runs"]] == ["."]
    assert [(gap["kind"], "no folder missing" in gap["detail"]) for gap in plan["gaps"]] == [("not_planned", True)]


def test_a_suite_of_no_package_daodan_knows_is_a_gap():
    record = {**record_of("cargo nextest run --manifest-path fuzz/Cargo.toml".split()),
              "units": [{"kind": "cargo-crate", "root": "cart", "name": "cart"}]}
    files = {"cart/Cargo.toml": "", "cart/src/lib.rs": "#[test]\nfn a() {}\n"}
    plan = rust.plan(record, sorted(files), files.get)
    assert [run["root"] for run in plan["runs"]] == ["cart"]
    [gap] = plan["gaps"]
    assert gap["kind"] == "not_planned" and gap["path"].endswith("steps.0") and "holds fuzz" in gap["detail"]


def test_the_plan_a_person_sees_has_the_project_s_own_command():
    """The base plan names the CI's words; the command the observer runs in their place is the alternative's."""
    record = record_of(HALLOY)
    options = dynamic.offered(rust, record, sorted(CRATE), CRATE.get)
    assert [(one["runner"], one["argv"][1]) for one in options] == [("cargo test", "test")] * 2  # the CI's and Cargo's
    [test] = [one for one in dynamic.base(record, {rust.NAME: options})["plan"] if one["type"] == "test"]
    assert test["argv"] == HALLOY


def test_the_checks_before_a_start_run_the_suite_the_person_chose():
    record = record_of(HALLOY)
    module = {"root": ".", "family": "rust"}
    [choice] = dynamic.preselected(dynamic.offered(rust, record, sorted(CRATE), CRATE.get))
    [row] = module_runtime.tests(record, module, choices=[choice])
    assert (row["runner"], row["argv"]) == ("cargo test", choice["argv"])
    assert module_runtime.tests(record_of(["cargo", "nextest", "run", "--archive-file", "a.tar.zst"]), module) == []


def test_the_checks_of_a_module_hold_no_row_without_a_command_beside_the_suite(tmp_path):
    for rel, text in CRATE.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    record = record_of(["cargo", "nextest", "run", "-j", "1"])
    record["tests"].insert(0, {"root": ".", "runner": "cargo test", "declared_in": "Cargo.toml"})
    rows = module_runtime.tests(record, {"root": ".", "family": "cargo"}, tmp_path)
    assert [row["argv"] for row in rows] == [
        ["env", "RUST_TEST_THREADS=1", "cargo", "test", "--tests", "--no-fail-fast"]]


def test_a_proposed_suite_the_person_chose_is_checked_before_a_start(tmp_path):
    """A proposal is named by its words too, which are the project's in the pre-map and Cargo's in the choice."""
    record = {**record_of(), "tests": [{"root": ".", "runner": "cargo test", "argv": ["cargo", "nextest", "run"],
                                        "declared_in": "README.md", "by": "assistant", "grade": commands.GRADES["assistant"]}]}
    choices = dynamic.offered(rust, record, sorted(CRATE), CRATE.get)
    [chosen] = [one for one in choices if one["source"] == "assistant"]
    rows = module_runtime.tests(record, {"root": ".", "family": "cargo"}, tmp_path, [chosen])
    assert [row["argv"] for row in rows] == [["cargo", "test", "--tests", "--no-fail-fast"]]


@pytest.mark.parametrize("line, runner", [
    ("cargo nextest run", "cargo test"), ("cargo +nightly nextest run -P ci", "cargo test"), ("cargo test", "cargo test"),
    ("cargo build", "cargo")])
def test_a_command_a_person_writes_goes_to_the_same_observer(line, runner):
    assert commands._runner(line.split()) == runner


def test_every_observer_leaves_nextest_to_rust_s():
    record = record_of(HALLOY)
    assert dynamic.arbitrary(record) == []
    assert dynamic.slot(record["tests"][0]) == dynamic.slot({"root": "", "runner": "cargo test"})
    assert test_runners.NEXTEST_RUNNER in test_runners.ALL_OBSERVED_RUNNERS


# One test fails without each of these: the variable of the job, the package of the job, the `test-threads` of the profile,
# and the documentation example left out, which nextest does not run.
SHOP = {
    "Cargo.toml": '[workspace]\nmembers = ["stock", "till"]\nresolver = "2"\n',
    "stock/Cargo.toml": '[package]\nname = "stock"\nversion = "0.1.0"\nedition = "2021"\n',
    "stock/src/lib.rs": """/// ```
/// panic!("nextest runs no documentation example");
/// ```
pub fn price(pieces: u32) -> u32 {
    pieces * 3
}

#[cfg(test)]
mod tests {
    #[test]
    fn three_pieces() {
        assert_eq!(super::price(3), 9);
    }
}
""",
    "till/Cargo.toml": '[package]\nname = "till"\nversion = "0.1.0"\nedition = "2021"\n\n'
                       '[dependencies]\nstock = { path = "../stock" }\n',
    "till/src/lib.rs": "pub fn total(pieces: u32) -> u32 {\n    stock::price(pieces) + 1\n}\n",
    "till/tests/sales.rs": """use std::sync::atomic::{AtomicBool, Ordering};

static OPEN: AtomicBool = AtomicBool::new(false);

fn sale(pieces: u32, total: u32) {
    assert!(!OPEN.swap(true, Ordering::SeqCst), "another sale is open");
    std::thread::sleep(std::time::Duration::from_millis(500));
    assert_eq!(till::total(pieces), total);
    OPEN.store(false, Ordering::SeqCst);
}

#[test]
fn the_first_sale_is_alone() {
    sale(1, 4);
}

#[test]
fn the_second_sale_is_alone() {
    sale(2, 7);
}

#[test]
fn the_job_gives_the_currency() {
    assert_eq!(std::env::var("SHOP_CURRENCY").as_deref(), Ok("EUR"));
}

#[test]
fn the_job_installs_the_printer_of_the_receipt() {
    let receipt = std::process::Command::new("qrencode").args(["-t", "UTF8", "-o", "-", "7 EUR"]).output().unwrap();
    assert!(receipt.status.success() && !receipt.stdout.is_empty());
}
""",
    CONFIG: '[profile.ci]\ntest-threads = 1\nretries = 2\nfail-fast = false\n\n[profile.ci.junit]\npath = "results.xml"\n',
    WORKFLOW: """name: Build
on: push
jobs:
  test:
    runs-on: ubuntu-latest
    env:
      SHOP_CURRENCY: EUR
    steps:
      - uses: actions/checkout@v4
      - run: |
          sudo apt-get update
          sudo apt-get install -y qrencode
      - run: cargo install cargo-nextest --locked
      - run: |
          cargo nextest run --profile ci
          mv target/nextest/ci/results.xml results-${{ github.sha }}.xml
""",
}


@pytest.mark.skipif(os.environ.get("DAODAN_NEXTEST_SMOKE") != "1", reason="set DAODAN_NEXTEST_SMOKE=1 to run a real container")
@pytest.mark.timeout(7800)  # Neovide is indexed, then built twice: for its tests and for its window
@pytest.mark.parametrize("case", ["shop", "neovide"])
def test_a_real_suite_of_nextest_runs_in_kiri_and_its_calls_are_observed(tmp_path, case):
    """The whole analysis through step 7, with the commands that Daodan chooses. The rule, written before the run: the
    suite runs once, as `cargo test`, with what its job gives it. Every test of the shop passes. Neovide's programs
    build and run, and a test can fail only for the Neovim that an action of its job installs and Daodan does not."""
    from real_build_tools import checkout_source

    project, manifest, seen = tmp_path / "project", tmp_path / "out" / "manifest.sqlite", []
    if case == "shop":
        for rel, text in SHOP.items():
            (project / rel).parent.mkdir(parents=True, exist_ok=True)
            (project / rel).write_text(text, encoding="utf-8", newline="\n")
    else:
        source = Path(__file__).resolve().parents[1] / "examples" / case / "source.json"
        checkout_source(project, json.loads(source.read_text(encoding="utf-8")))
    snapshot.read_project(project, manifest)
    observed = pipeline.run(manifest, [seen.append], stop="run_and_observe", run_commands="preselected",
                            allow_all_hosts=True)["run_and_observe"]
    said = [event for event in seen if event["step"] == "run_and_observe"]
    gaps = [event["data"]["gap"] for event in said if event["kind"] == "gap"]
    receipts = manifest.parent / dynamic.RUNS / rust.NAME / "execution.json"
    runs = json.loads(receipts.read_text(encoding="utf-8"))["tests"] if receipts.is_file() else []
    print("EVIDENCE", json.dumps({
        "case": case, "run": os.environ.get("GITHUB_RUN_ID"), "commit": os.environ.get("GITHUB_SHA"),
        "suites": premap.current(manifest)["tests"], "runs": runs, "rust": observed.get("languages", {}).get("rust"),
        "gaps": gaps, "failed": [event["message"] for event in seen if event["level"] == "error"],
        "hosts_once": sorted({row["host"] for event in seen for row in event["data"].get("answers") or ()
                              if row["answer"] == "once"})}, default=str), flush=True)
    [run] = runs
    words = ["cargo", "test", "--tests", "--no-fail-fast"]
    assert run["argv"] == (["env", "RUST_TEST_THREADS=1", *words] if case == "shop" else words)
    assert run["state"] == "ran" and run["tests"]["passed"]
    assert observed["languages"]["rust"]["state"] == "observed"
    assert not {"ci_step_failed", "test_selection_widened"} & {gap["kind"] for gap in gaps}
    if case == "shop":
        assert (run["exit_code"], run["tests"]) == (0, {"passed": 5, "failed": 0})
        assert not {"ci_step_not_run", "ci_step_incomplete"} & {gap["kind"] for gap in gaps}
    else:
        neovim = {gap["path"] for gap in gaps  # told for the tests and again for the window
                  if gap["kind"] == "ci_step_not_run" and "action-setup-vim" in gap["detail"]}
        assert neovim == {".github/workflows/build.yml#jobs.test.steps.3"}
