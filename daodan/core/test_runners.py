"""Canonical test runner names shared by premap (CI workflow detection) and dynamic observers.

Keeping these runner identifiers in a Layer-1 data module avoids an upward import from Step 4 (`premap`)
into Step 7 (`dynamic`) while preserving a single source of truth.
"""
from __future__ import annotations

from collections.abc import Sequence
import posixpath
from typing import NamedTuple

CLANG_RUNNER = "ctest"
MESON_RUNNER = "meson test"
BAZEL_RUNNER = "bazel test"
CLANG_RUNNERS = (CLANG_RUNNER, MESON_RUNNER, BAZEL_RUNNER)
DOTNET_RUNNER = "dotnet test"
GO_RUNNER = "go test"
JAVASCRIPT_RUNNERS = ("jest", "mocha", "node:test", "npm", "vitest", "turbo", "lerna", "playwright", "bun")
JVM_PROGRAMS = {"gradle": ("gradle", "gradlew"), "maven": ("mvn", "mvnw")}
JVM_RUNNERS = tuple(name for names in JVM_PROGRAMS.values() for name in names)
JVM_WRAPPERS = {wrapper: program for program, wrapper in JVM_PROGRAMS.values()}
ANT_RUNNER = "ant"  # an Ant target that runs JUnit, by its name: the JVM observer's too
SBT_RUNNER = "sbt"  # an sbt build's tests under the JVM observer's agent
DJANGO_RUNNER = "django test"
PYTHON_RUNNERS = ("pytest", "unittest", "tox", DJANGO_RUNNER)
RUST_RUNNER = "cargo test"
NEXTEST_RUNNER = "cargo nextest"  # the Rust observer runs its suites with `cargo test` (`as_cargo_test`)
NEXTEST_PROFILE = "NEXTEST_PROFILE"  # the variable that names nextest's profile where no option does
PHPUNIT_RUNNER = "phpunit"
PEST_RUNNER = "pest"
PHP_RUNNERS = (PHPUNIT_RUNNER, PEST_RUNNER)
# Known runners with no dynamic call observer yet: never hijack into another language's observer via `dynamic.scripted`.
UNOBSERVED_RUNNERS = PHP_RUNNERS

ALL_OBSERVED_RUNNERS = (
    *CLANG_RUNNERS,
    DOTNET_RUNNER,
    GO_RUNNER,
    RUST_RUNNER,
    NEXTEST_RUNNER,
    *JAVASCRIPT_RUNNERS,
    *JVM_RUNNERS,
    ANT_RUNNER,
    SBT_RUNNER,
    *PYTHON_RUNNERS,
)

# Official `cargo test` options taking a separate value argument (`cargo test --help`).
CARGO_TEST_VALUED = frozenset({
    "-p", "--package", "--exclude", "--manifest-path", "-F", "--features",
    "--bin", "--example", "--test", "--bench", "-j", "--jobs", "--profile",
    "--target", "--target-dir", "--color", "--config", "-Z", "--timings",
    "--lockfile-path", "--message-format",
})

# The command line of cargo-nextest 0.9.154 (`cargo-nextest/src/dispatch` of nextest-rs/nextest). A valued option takes one
# value, and a release only adds options. Evaluated: no command of nextest prints the command line it read, and
# `cargo nextest list` builds the project.
_NEXTEST_CARGO = {  # the options `cargo test` has too, by the name it gives them
    **{name: name for name in (
        "-p", "--package", "--exclude", "--bin", "--example", "--test", "--bench", "-F", "--features", "--target",
        "--target-dir", "--config", "-Z", "--manifest-path", "--color")},
    "--cargo-profile": "--profile", "--build-jobs": "--jobs",
}
_NEXTEST_CARGO_FLAGS = frozenset({
    "--workspace", "--all", "--lib", "--bins", "--examples", "--tests", "--benches", "--all-targets", "--all-features",
    "--no-default-features", "-r", "--release", "--frozen", "--locked", "--offline", "--ignore-rust-version",
})
_NEXTEST_PROFILE = frozenset({"-P", "--profile"})
# What `cargo test` has not: a choice among the tests (it runs them all), a build made elsewhere (it runs none).
_NEXTEST_CHOICES = frozenset({"-E", "--filterset", "--filter-expr", "--partition", "--platform-filter", "-R", "--rerun",
                              "--run-id"})
_NEXTEST_BUILDS = frozenset({"--archive-file", "--archive-format", "--extract-to", "--cargo-metadata",
                             "--workspace-remap", "--binaries-metadata", "--target-dir-remap", "--build-dir-remap"})
_NEXTEST_THREADS = frozenset({"-j", "--jobs", "--test-threads"})
_NEXTEST_LOUD = frozenset({"--no-capture", "--nocapture"})
_NEXTEST_IGNORED = {"only": "--ignored", "ignored-only": "--ignored", "all": "--include-ignored"}  # `--run-ignored`
# The others say how the tests run and what is printed: the observer has its own container, CPUs and log.
_NEXTEST_VALUED = frozenset({
    *_NEXTEST_CARGO, *_NEXTEST_PROFILE, *_NEXTEST_CHOICES, *_NEXTEST_BUILDS, "--run-ignored", "--cargo-message-format",
    *_NEXTEST_THREADS, "--config-file", "--tool-config-file", "--user-config-file", "--retries",
    "--flaky-result", "--max-fail", "--no-tests", "--debugger", "--tracer", "--stress-count", "--stress-duration",
    "--failure-output", "--success-output", "--status-level", "--final-status-level", "--show-progress",
    "--max-progress-running", "--message-format", "--message-format-version",
})
_NEXTEST_NO_RUN = frozenset({"--no-run", "-h", "--help", "-V", "--version"})  # it builds or prints, and runs no test
_NEXTEST_FLAGS = frozenset({
    *_NEXTEST_CARGO_FLAGS, *_NEXTEST_NO_RUN, "--ignore-default-filter", "--unit-graph", "--timings", "--cargo-quiet",
    "--cargo-verbose", "--future-incompat-report", "--fail-fast", "--ff", "--no-fail-fast", "--nff", "--no-capture",
    "--nocapture", "--no-output-indent", "--hide-progress-bar", "--no-input-handler", "--extract-overwrite",
    "--persist-extract-tempdir", "-v", "--verbose", "--no-pager", "--override-version-check",
})
_CARGO_TARGETS = frozenset({"--lib", "--bin", "--bins", "--example", "--examples", "--test", "--tests", "--bench",
                            "--benches", "--all-targets"})
# What tells two suites of a folder apart beside their packages: the tests they choose, how their programs are built and
# where those come from. A partition is a part of the same suite.
_NEXTEST_SUITE = (_CARGO_TARGETS | _NEXTEST_CHOICES | _NEXTEST_BUILDS | {
    "--run-ignored", "--ignore-default-filter", "--workspace", "--features", "--all-features", "--no-default-features",
    "--release", "--cargo-profile", "--target"}) - {"--partition"}
_NEXTEST_ALIASES = {"--all": "--workspace", "-F": "--features", "-r": "--release", "-E": "--filterset",
                    "--filter-expr": "--filterset"}
# Cargo's own options before a subcommand (`cargo --help`), which it does not hand to the subcommand's program
_CARGO_VALUED = frozenset({"--config", "-Z", "--color"})
_CARGO_FLAGS = frozenset({"--frozen", "--locked", "--offline", "-q", "--quiet", "-v", "--verbose"})


# `cargo install` and `cargo binstall`: the options with a value (their `--help`)
_INSTALL_VALUED = frozenset({
    "--version", "--vers", "--git", "--branch", "--tag", "--rev", "--root", "--index", "--registry", "-F", "--features",
    "--profile", "--target", "--targets", "--target-dir", "-j", "--jobs", "--config", "-Z", "--color",
})


class Nextest(NamedTuple):
    """A `cargo nextest run` command line as nextest reads it."""
    variables: tuple[tuple[str, str], ...]  # those `env` sets before it
    toolchain: str | None  # rustup's `+nightly`
    options: tuple[tuple[str, str | None], ...]  # in their order, by the name written; None for one with no value
    names: tuple[str, ...]  # the names of tests before `--`
    arguments: tuple[str, ...]  # the words after it, for the test programs
    unknown: tuple[str, ...]  # options no table here has: the word after one can be its value

    def last(self, *names: str) -> str | None:
        """The value of the last of the options `names`, the one nextest keeps."""
        return next((value for name, value in reversed(self.options) if name in names), None)

    @property
    def profile(self) -> str | None:
        """The nextest profile the command names, never one of Cargo's build profiles; an option wins over the variable."""
        return self.last(*_NEXTEST_PROFILE) or dict(self.variables).get(NEXTEST_PROFILE)


def _options(words: Sequence[str], valued, flags) -> tuple[list[tuple[str, str | None]], list[str], list[str], int]:
    """The options of `words`, its other words and the options in neither table, and where the reading ended: at `--`
    or at the end. An option has clap's forms: `--name value`, `--name=value`, `-n value`, `-nvalue`, `-n=value`, and
    letters together, the last with a value too (`-rp cart`)."""
    options, others, unknown, i = [], [], [], 0
    while i < len(words) and words[i] != "--":
        word, i = words[i], i + 1
        if not word.startswith("-") or word == "-":
            others.append(word)
            continue
        if word.startswith("--"):
            name, given, value = word.partition("=")
            found = [(name, value if given else None)]
        else:
            found, letters = [], word[1:]
            while letters:
                name, letters = f"-{letters[0]}", letters[1:]
                if name not in flags:  # the rest is its value
                    found.append((name, letters.removeprefix("=") if letters else None))
                    break
                found.append((name, None))
        for name, value in found:
            if name in flags:
                options.append((name, None))
            elif name in valued and value is None and i < len(words):
                options.append((name, words[i]))
                i += 1
            elif name in valued and value is not None:
                options.append((name, value))
            else:
                unknown.append(name)
    return options, others, unknown, i


def _past_env(argv: Sequence[str]) -> tuple[dict[str, str], list[str]]:
    """The variables `env` sets at the start of a command, and the words after them."""
    words, variables = list(argv), {}
    if words and posixpath.basename(words[0]) == "env":
        words = words[1:]
        while words and "=" in words[0] and not words[0].startswith("-"):
            name, _, value = words.pop(0).partition("=")
            variables[name] = value
    return variables, words


def _nextest(argv: Sequence[str]) -> tuple[dict[str, str], str | None, list[str]] | None:
    """The variables `env` sets, the toolchain (`+nightly`) and the words after `nextest` of a command that starts
    cargo-nextest, as Cargo's subcommand (`cargo nextest`) or as the program Cargo starts for it (`cargo-nextest
    nextest`); None for any other."""
    variables, words = _past_env(argv)
    program = posixpath.basename(words.pop(0)) if words else None
    if program not in ("cargo", "cargo-nextest") or "nextest" not in words:
        return None
    toolchain = words.pop(0) if program == "cargo" and words[0].startswith("+") else None
    at = words.index("nextest")
    _, others, unknown, _ = _options(words[:at], _CARGO_VALUED, _CARGO_FLAGS)
    return None if others or unknown or "--" in words[:at] else (variables, toolchain, words[at + 1:])


def starts_nextest(argv: Sequence[str]) -> bool:
    """Whether a command starts cargo-nextest, with any of its subcommands."""
    return _nextest(argv) is not None


def nextest_run(argv: Sequence[str]) -> Nextest | None:
    """The command line of `argv` where it runs a suite with cargo-nextest (`run`, or its alias `r`); None for another
    program and for a command of nextest that runs no test: `archive`, `list`, `show-config`, `self`, `--version`,
    `run --no-run`."""
    variables, toolchain, words = _nextest(argv) or ({}, None, [])
    options, others, unknown, end = _options(words, _NEXTEST_VALUED, _NEXTEST_FLAGS)
    if others[:1] not in (["run"], ["r"]) or any(name in _NEXTEST_NO_RUN for name, _ in options):
        return None
    return Nextest(tuple(variables.items()), toolchain, tuple(options), tuple(others[1:]), tuple(words[end + 1:]),
                   tuple(unknown))


def nextest_setup(argv: Sequence[str]) -> bool:
    """Whether a command only installs cargo-nextest (`cargo install`, `cargo binstall`) or starts it without running a
    test: it prepares nothing for the tests that `cargo test` runs in its place."""
    if starts_nextest(argv):
        return nextest_run(argv) is None
    words = [word for word in argv[1:] if not word.startswith("+")] if (
        argv and posixpath.basename(argv[0]) == "cargo") else []
    if words[:1] not in (["install"], ["binstall"]):
        return False
    # An option missing from the table leaves its value among the crates, and the step runs as written.
    _, crates, _, _ = _options(words[1:], _INSTALL_VALUED, ())
    return bool(crates) and all(crate.partition("@")[0] == "cargo-nextest" for crate in crates)


def _cargo_words(run: Nextest) -> list[str]:
    """The options of a nextest command line that `cargo test` has, as it takes them."""
    return [word for name, value in run.options if name in _NEXTEST_CARGO or name in _NEXTEST_CARGO_FLAGS
            for word in (_NEXTEST_CARGO.get(name, name), value) if word is not None]


def as_cargo_test(argv: Sequence[str], *, serial: bool = False) -> tuple[list[str] | None, list[str]]:
    """The `cargo test` command that runs the tests of the `cargo nextest run` command `argv`, and what of it is lost, as
    a gap says it: a choice of tests `cargo test` has not, so more tests run, or the toolchain. None in place of the
    command where none runs them (a build made elsewhere, an option no table here has, a word the shell computes): what
    is lost says why. `serial`: its profile runs one test at a time, unless the command says how many.

    `--profile` and `--jobs` are nextest's profile and test threads here, never Cargo's. Of the threads only 1 stays, as
    those tests share something: any other number is the CI machine's. libtest reads it from RUST_TEST_THREADS, and a
    program with a harness of its own, which would refuse `--test-threads`, does not. `--tests` stands for the targets of
    a command that names none: nextest runs no doctest, and `cargo test` adds them to such a command."""
    run = nextest_run(argv)
    if run is None:
        return None, ["it runs no test" if starts_nextest(argv) else "Daodan does not read the words before `nextest`"]
    refused = [f"`{name}` takes the tests from a build made elsewhere" for name, _ in run.options
               if name in _NEXTEST_BUILDS] + [f"Daodan does not know its option `{name}`" for name in run.unknown]
    if run.names and "--exact" in run.arguments:
        refused.append("`--exact` holds for the names after `--` alone")
    if refused:
        return None, refused
    lost = [f"`{name} {value}`" for name, value in run.options if name in _NEXTEST_CHOICES and not every_test(value)]
    if run.toolchain:
        lost.append(f"the toolchain `{run.toolchain}`")
    targets = [] if _CARGO_TARGETS.intersection(name for name, _ in run.options) else ["--tests"]
    ignored = _NEXTEST_IGNORED.get(run.last("--run-ignored") or "")
    tail = [*([ignored] if ignored else ()), *run.names, *(word for word in run.arguments if word not in _NEXTEST_LOUD)]
    # nextest shows the output of one test at a time, whatever the threads (runner/imp.rs, `CaptureStrategy::None`)
    loud = not _NEXTEST_LOUD.isdisjoint([*run.arguments, *(name for name, _ in run.options)])
    one = loud or (run.last(*_NEXTEST_THREADS) or str(int(serial))) == "1"
    variables = [*run.variables, *([("RUST_TEST_THREADS", "1")] if one else ())]
    prefix = ["env", *(f"{name}={value}" for name, value in variables)] if variables else []
    command = [*prefix, "cargo", "test", *_cargo_words(run), *targets, "--no-fail-fast", *(["--", *tail] if tail else ())]
    if computed := [word for word in command if "$" in word or "`" in word]:
        return None, [f"the shell decides `{word}`" for word in computed]  # as written, it would choose no test
    return command, lost


def every_test(filterset: str | None) -> bool:
    """Whether a filter of nextest is the one that leaves no test out, `all()`, its default."""
    return (filterset or "").strip() == "all()"


def nextest_suite(argv: Sequence[str], cwd: str = ".") -> tuple | None:
    """What tells a suite of cargo-nextest from another of its folder: its target, its nextest profile, the tests it
    chooses and how its programs are built (`_NEXTEST_SUITE`), and whether `cargo test` can run it, so that one it
    cannot run never stands for one it can. None for a command that runs no suite."""
    run = nextest_run(argv)
    if run is None:
        return None
    options = {(_NEXTEST_ALIASES.get(name, name), value) for name, value in run.options}
    return (cargo_target(argv, cwd), run.profile, frozenset(one for one in options if one[0] in _NEXTEST_SUITE),
            frozenset(run.names), run.arguments, run.unknown, as_cargo_test(argv)[0] is None)


def cargo_target(words: Sequence[str], cwd: str = ".") -> tuple | None:
    """Normalized package/manifest/exclusion target of a `cargo test` or `cargo nextest run` invocation, or None for
    workspace scope."""
    if (run := nextest_run(words)) is not None:
        words = ["cargo", "test", *_cargo_words(run)]
    _, words = _past_env(words)
    if len(words) < 2 or posixpath.basename(words[0]) != "cargo" or words[1] != "test":
        return None
    packages: list[str] = []
    excludes: list[str] = []
    manifest: str | None = None
    feature_modes: set[str] = set()
    features: list[str] = []
    i = 2
    while i < len(words):
        word = words[i]
        if word == "--":
            break
        if word.startswith("--") and "=" in word:
            flag, _, value = word.partition("=")
            i += 1
        elif word.startswith(("-p", "-F", "-j", "-Z")) and len(word) > 2 and not word.startswith("--"):
            flag, value = word[:2], word[2:]
            i += 1
        elif word in CARGO_TEST_VALUED:
            flag = word
            value = words[i + 1] if i + 1 < len(words) else ""
            i += 2
        else:
            flag, value = word, None
            i += 1
        if flag in ("-p", "--package") and value:
            packages.append(value)
        elif flag == "--exclude" and value:
            excludes.append(value)
        elif flag == "--manifest-path" and value:
            manifest = posixpath.normpath(posixpath.join(cwd or ".", value))
        elif flag in ("-F", "--features") and value:
            features.extend(part for part in value.replace(",", " ").split() if part)
        elif flag in ("--all-features", "--no-default-features"):
            feature_modes.add(flag)
    norm_cwd = posixpath.normpath(cwd or ".")
    if (not (packages or excludes or manifest) and norm_cwd != "."
            and (feature_modes or features) and "--workspace" not in words and "--all" not in words):
        manifest = f"{norm_cwd}/Cargo.toml"
    if not (packages or excludes or manifest):
        return None
    return (
        tuple(sorted(set(packages))),
        tuple(sorted(set(excludes))),
        manifest,
        tuple(sorted(feature_modes)),
        tuple(sorted(set(features))),
    )
