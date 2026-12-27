"""cargo-nextest: the profiles of `.config/nextest.toml`, the suites that the CI runs with `cargo nextest run`, and the
`cargo test` command with which the Rust observer runs them.

The rule of decision, written before the cases:

- a suite is a command that a CI step or an expanded task runs, `cargo nextest run` (or its alias `r`). The file of the
  profiles alone, and the commands of nextest that run no test, are none;
- a suite keeps the project's words, its profile, the file that holds it and the packages, steps, services and variables
  of its own job;
- the container has no nextest: the observer runs the `cargo test` command of the same test programs, and a gap says
  what `cargo test` cannot do as nextest does. A suite that no such command runs is a gap, never `0 passed`.

The projects of the cases are the corpus's (`examples/`), whose files are written here as they are upstream."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from daodan.core import commands, dynamic, premap, snapshot, test_runners
from daodan.core.dynamic import module_runtime, rust
from daodan.core.premap import compose, nextest, renovate, shell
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
    return renovate._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, (files or {}).get, list(tests))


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
        facts, gaps = renovate._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, compose.Reader(context), [])
        return {"facts": facts, "gaps": gaps}

    units = [{"kind": "cargo-crate", "root": crate, "name": crate, "manifest": f"{crate}/Cargo.toml"}
             for crate in members] or [{"kind": "cargo-crate", "root": ".", "name": "shop", "manifest": "Cargo.toml"}]
    model = {"units": units, "workspace": [{"tool": "cargo", "root": ".", "manifest": "Cargo.toml",
                                            "members": list(members)}] if members else []}
    return premap.write(manifest, sources=(
        SimpleNamespace(NAME=renovate.NAME, VERSION="1", RANK="reader", run=ci),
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

def test_halloy_s_suite_keeps_its_profile_packages_and_variables(tmp_path):
    """`examples/halloy`: APT packages, the action that installs nextest, then the suite of the whole workspace."""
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


def test_neovide_s_suite_is_read_before_the_expression_of_its_step(tmp_path):
    """`examples/neovide`: nextest installed by a command, a variable of the step, and a second line of the script that
    holds an expression of GitHub."""
    document = workflow(test=job(
        {"name": "Install dependencies (Linux)", "run": "sudo apt-get update\nsudo apt-get -qq install -y \\\n"
                                                        "  cmake libssl-dev"},
        {"name": "Install cargo-nextest", "run": "cargo binstall -y --locked cargo-nextest"},
        {"name": "Test", "env": {"RUST_BACKTRACE": "full"}, "run": (
            "cargo nextest run --profile ci\n"
            "mv target/nextest/ci/results.xml target/nextest/ci/results-${{ matrix.os }}.xml\n")}))
    files = {**CRATE, CONFIG: NEOVIDE_CONFIG}
    record = pre_map(tmp_path, files, (WORKFLOW, document))
    [suite] = record["tests"]
    assert suite["argv"] == NEOVIDE and (suite["nextest_profile"], suite["nextest_config"]) == ("ci", CONFIG)
    picks, plan = planned(record, files)
    assert [run["argv"] for run in plan["runs"]] == [["cargo", "test", "--tests", "--no-fail-fast"]]
    before = dynamic.ci_steps(record, picks)
    assert before["env"] == {"RUST_BACKTRACE": "full"}
    assert [step.get("packages") for step in before["steps"]] == [["cmake", "libssl-dev"]]  # and no `cargo binstall`
    assert not [gap for gap in before["gaps"] if "binstall" in gap["detail"]]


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
    ("cargo nextest run parse -- --skip slow --nocapture", ["--", "parse", "--skip", "slow"]),
    ("cargo nextest run --run-ignored all", ["--", "--include-ignored"]),
    ("cargo nextest run --run-ignored only", ["--", "--ignored"]),
    ("cargo nextest run --no-capture --retries 2 --max-fail=3", []),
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
    """`examples/ratatui-lib`: a file that names nextest while no command runs it."""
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
    assert coverage_gaps({}, {"gaps": [{**told, "source": "cargo@1", "kind": "manifest_unreadable"}]})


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


@pytest.mark.parametrize("line, setup", [
    ("cargo install --locked cargo-nextest", True), ("cargo binstall -y cargo-nextest@0.9.154", True),
    ("cargo +stable install cargo-nextest --version 0.9.154", True), ("cargo nextest --version", True),
    ("cargo nextest run --no-run", True),
    ("cargo install cargo-nextest cargo-hack", False), ("cargo install --path .", False), ("cargo build", False),
    ("cargo nextest run", False), ("cargo install cargo-nextest && make fixtures", False), ("", False),
])
def test_only_what_prepares_nextest_alone_is_left_out_of_the_steps(line, setup):
    assert renovate._nextest_setup(line) is setup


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
