"""Canonical test runner names shared by premap (CI workflow detection) and dynamic observers.

Keeping these runner identifiers in a Layer-1 data module avoids an upward import from Step 4 (`premap`)
into Step 7 (`dynamic`) while preserving a single source of truth.
"""
from __future__ import annotations

CLANG_RUNNER = "ctest"
MESON_RUNNER = "meson test"
BAZEL_RUNNER = "bazel test"
CLANG_RUNNERS = (CLANG_RUNNER, MESON_RUNNER, BAZEL_RUNNER)
DOTNET_RUNNER = "dotnet test"
GO_RUNNER = "go test"
JAVASCRIPT_RUNNERS = ("jest", "mocha", "node:test", "npm", "vitest", "turbo", "lerna", "playwright", "bun")
JVM_PROGRAMS = {"gradle": ("gradle", "gradlew"), "maven": ("mvn", "mvnw")}
JVM_RUNNERS = tuple(name for names in JVM_PROGRAMS.values() for name in names)
ANT_RUNNER = "ant"  # an Ant target that runs JUnit, by its name: the JVM observer's too
SBT_RUNNER = "sbt"  # an sbt build's tests under the JVM observer's agent
PYTHON_RUNNERS = ("pytest", "unittest", "tox")
RUST_RUNNER = "cargo test"

ALL_OBSERVED_RUNNERS = (
    *CLANG_RUNNERS,
    DOTNET_RUNNER,
    GO_RUNNER,
    RUST_RUNNER,
    *JAVASCRIPT_RUNNERS,
    *JVM_RUNNERS,
    ANT_RUNNER,
    SBT_RUNNER,
    *PYTHON_RUNNERS,
)
