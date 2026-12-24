"""Reproduce the W1 language slice directly from the pinned reference tree."""
import json
from pathlib import Path
import subprocess

BASE = "1f43562d366f26d9aa9a57daf86a8954a7f293fd"
ROOT = Path(__file__).resolve().parents[2]
LANGUAGES = {"python", "javascript", "typescript", "rust", "csharp", "java", "kotlin", "go", "c", "c++"}
ALIASES = {"tsx": "typescript", "jsx": "javascript", "cpp": "c++"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, encoding="utf-8")


def selection():
    for slug in git("ls-tree", "-d", "--name-only", f"{BASE}:examples").splitlines():
        prefix = f"{BASE}:examples/{slug}/"
        modules = json.loads(git("show", prefix + "graph.json"))["modules"]
        source = json.loads(git("show", prefix + "source.json"))
        languages = {
            ALIASES.get(lang.strip().casefold(), lang.strip().casefold())
            for module in modules for lang in module["languages"]
        }
        yield slug, source["commit"], ",".join(sorted(languages & LANGUAGES)) or "-"


if __name__ == "__main__":
    print("case\tcommit\tlanguages")
    for row in selection():
        print(*row, sep="\t")
