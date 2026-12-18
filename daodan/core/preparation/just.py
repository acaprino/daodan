"""`just` task runner in a container run: its pin and unpack onto `PATH`."""
from __future__ import annotations

from .base import IN, T, runs

# Guidance for the experimental planner, keyed by the program its commands start with.
PLANNING = {
    # https://github.com/casey/just/blob/1.59.0/README.md
    "just": "just with no argument runs the recipe marked [default], else the first one, or lists them if "
            "default-list is set. Arguments name recipes to run. just --list shows them. dotenv settings load "
            "a .env file as environment variables: take names from there. Use only recipes the justfile defines.",
}

VERSION = "1.59.0"
ARCHIVE = (
    f"https://github.com/casey/just/releases/download/{VERSION}/just-{VERSION}-x86_64-unknown-linux-musl.tar.gz",
    "409044617b6f06517c1035e55ca38c8c856ff8b650e41bc2aa1ef82d5903a23e",
    "just.tar.gz",
)
NEED = {
    "files": [ARCHIVE],
    "setup": [f"tar -xzf {IN}/{ARCHIVE[2]} -C {T}/bin --no-same-owner just"],
    "version": VERSION,
}
# just runs a recipe's dependencies one after another, or all at once under `[parallel]` (up to `--jobs`, which Daodan
# does not pass); its `num_cpus()` counts the CPUs of the affinity (the num_cpus crate), so the runner's pin
# (`DAODAN_CPUS`, `taskset`) reaches a recipe that asks it. just sizes nothing else by the machine, so no parameter
# needs the container's shape. A recipe the kernel kills for memory is the runner's `memory_limit_reached`.
ENV = None


def used(one: dict) -> bool:
    return runs(one, "just")
