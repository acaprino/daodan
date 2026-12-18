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
ENV = None


def used(one: dict) -> bool:
    return runs(one, "just")
