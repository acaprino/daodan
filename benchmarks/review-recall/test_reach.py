"""The count of `reach.py` on a small repository whose answer is known.

    python -m pytest benchmarks/review-recall/test_reach.py -q
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("review_recall_reach", Path(__file__).with_name("reach.py"))
reach = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reach)


def test_a_style_and_a_view_are_read_and_a_plain_script_is_not(tmp_path, capsys):
    def git(*args):
        return subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                              capture_output=True, text=True, check=True).stdout.strip()

    git("init", "-q")
    commits = {}
    for name, kind in (("menu.css", "layer"), ("layers.ts", "layer"), ("Orders.tsx", "extent")):
        (tmp_path / name).write_text("x\n", encoding="utf-8")
        git("add", name)
        git("commit", "-qm", name)
        commits[git("rev-parse", "HEAD")] = kind
    listed = tmp_path / "commits.json"
    listed.write_text(json.dumps(commits), encoding="utf-8")
    reach.main(str(tmp_path), str(listed), "senior-review:ui-layering-auditor")
    assert capsys.readouterr().out.splitlines() == ["extent: 1/1", "layer: 1/2", "all: 2/3"]
