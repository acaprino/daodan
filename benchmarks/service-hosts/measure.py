"""On Modal only. Compare a fixed sample at two pins without retaining source or CLI output."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tarfile
import time
import urllib.request

import pytest

ROOT = Path(__file__).resolve().parents[2]
# Sites from b972a8222. Review a diff before accepting new ground truth for a pinned project.
BASELINE = {
    "atuin": "68434716e2a15d0d7db638a3e2638099ab5ce330d306e5867ecbfff4e6a8db58",
    "healthchecks": "d52542ed4750133c3f3483e710e6e735338e4f8455dee91b7a61b638b5f737b5",
    "caprine": "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945",
}
SOURCES = {
    "client.py": "# \"https://api.telegram.org\"\nu = f\"https://api.telegram.org/{token}\"",
    "client.js": "// \"https://api.telegram.org\"\nconst u = `https://api.telegram.org/${token}`;",
    "client.ts": "// \"https://api.telegram.org\"\nconst u: string = `https://api.telegram.org/${token}`;",
    "client.tsx": "// \"https://api.telegram.org\"\nconst u = <X url=\"https://api.telegram.org/\" />;",
    "client.cs": "// \"https://api.telegram.org\"\nvar u = $\"https://api.telegram.org/{token}\";",
    "client.ex": "# \"https://api.telegram.org\"\nu = \"https://api.telegram.org/#{token}\"",
    "client.go": "package main // \"https://api.telegram.org\"\nconst u = `https://api.telegram.org/`",
    "client.java": "// \"https://api.telegram.org\"\nclass A { String u = \"https://api.telegram.org/\"; }",
    "client.kt": "// \"https://api.telegram.org\"\nval u = \"https://api.telegram.org/$token\"",
    "client.php": "<?php // \"https://api.telegram.org\"\n$u = \"https://api.telegram.org/$token\";",
    "client.rs": "// \"https://api.telegram.org\"\nconst U: &str = r#\"https://api.telegram.org/\"#;",
    "client.rb": "# \"https://api.telegram.org\"\nu = \"https://api.telegram.org/#{token}\"",
    "client.swift": "// \"https://api.telegram.org\"\nlet u = \"https://api.telegram.org/\\(token)\"",
    "client.dart": "// \"https://api.telegram.org\"\nconst u = \"https://api.telegram.org/$token\";",
    "client.vue": "<!-- \"https://api.telegram.org\" -->\n<script lang=\"ts\">const u = \"https://api.telegram.org/\"</script>\n<template><a href=\"https://api.telegram.org/path\"></a></template>"
}
SOURCES.update({
    "endpoint.json": '{"url": "https://user:canary@api.telegram.org.:443/query?canary"}',
    "endpoint.yaml": "---\nurl: https://api.telegram.org/one\n---\nurl: https://api.telegram.org/two",
    "endpoint.yml": "url: https://api.telegram.org/",
    ".env.example": "URL=https://api.telegram.org/",
    "invalid.json": "url: https://api.telegram.org/",
    "negative.js": 'const u = `https://api.telegram.org${suffix}`;\nconst v = "https://api.telegram.org.evil/";',
    "nested/test_valid.py": 'u = "https://api.telegram.org"\nv = "https://api.telegram.org/path"',
    "package-lock.json": '{"url":"https://api.telegram.org/"}',
})
EXPECTED = {(name, 2) for name in SOURCES if name.startswith("client.")} | {
    ("client.vue", 3), ("endpoint.json", 1), ("endpoint.yaml", 2), ("endpoint.yaml", 4), ("endpoint.yml", 1),
    (".env.example", 1), ("nested/test_valid.py", 1), ("nested/test_valid.py", 2)}


def sample(name, project):
    if name == "literals":
        for path, text in SOURCES.items():
            (project / path).parent.mkdir(exist_ok=True)
            (project / path).write_text(text, encoding="utf-8")
        return
    source = json.loads((ROOT / "examples" / name / "source.json").read_bytes())
    repo = source["repo"].removeprefix("https://github.com/")
    url = f"https://codeload.github.com/{repo}/tar.gz/{source['commit']}"
    extensions = {Path(p).suffix for p in SOURCES} | {".jsx", ".exs", ".kts", ".cts", ".mts", ".mjs", ".cjs"}
    with urllib.request.urlopen(url, timeout=90) as stream, tarfile.open(fileobj=stream, mode="r|gz") as archive:
        for member in archive:
            path = Path(member.name)
            if (member.isfile() and path.suffix in extensions and member.size <= 2_000_000
                    and not path.is_absolute() and ".." not in path.parts):
                target = project.joinpath(*path.parts[1:])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.extractfile(member).read())


def measure(manifest, node):
    import resource
    from unittest.mock import patch
    from daodan.core import stack_analyser, stack_recognition

    cli = Path(os.environ["DAODAN_STACK_ANALYSER"])
    with patch.object(stack_analyser, "_installed", return_value=(cli, Path(node))):
        started = time.perf_counter()
        record = stack_recognition.run(manifest)
        elapsed = time.perf_counter() - started
    assert "stack-analyser" in record["ran"] and "canary" not in json.dumps(record)
    sites = sorted((entry["id"], s["value"], s["path"], s["line"]) for entry in record["found"]
                   for s in entry["signs"] if s["sign"] == "host")
    print(json.dumps({"version": stack_analyser.VERSION, "ms": round(elapsed * 1000),
                      "node_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                      "worker_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      "gaps": sorted(g["kind"] for g in record["gaps"]), "sites": sites}))


@pytest.mark.parametrize("name", ["literals", "atuin", "healthchecks", "caprine"])
def test_measure(tmp_path, name):
    from daodan.core import snapshot
    from daodan.core.snapshot_store import open_snapshot

    project = tmp_path / "input"
    project.mkdir()
    sample(name, project)
    manifest = tmp_path / "snapshot/manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        files = [rel for rel, _ in store.iter_listed()]
    readings = []
    for _ in range(3):
        command = [sys.executable, "-B", __file__, str(manifest), shutil.which("node")]
        result = subprocess.run(command, cwd=ROOT, timeout=360, capture_output=True, check=True)
        readings.append(json.loads(result.stdout))
    sites = readings[0]["sites"]
    assert files and all(r["sites"] == sites for r in readings)
    summary = {k: max(r[k] for r in readings) for k in ("worker_kib", "node_kib")}
    summary.update(ms=statistics.median(r["ms"] for r in readings), files=len(files), sites=len(sites),
                   digest=hashlib.sha256(json.dumps(sites).encode()).hexdigest(), gaps=readings[0]["gaps"][:12])
    if name == "literals":
        actual = {(p, line) for ident, host, p, line in sites if ident == "telegram" and host == "api.telegram.org"}
        summary.update(missing=sorted(EXPECTED - actual), extra=sorted(actual - EXPECTED), excluded=sorted(SOURCES.keys() - set(files)))
    else:
        summary["by_file"] = [[ident, p, line] for ident, _, p, line in sites][:60]
    print("HOST-MEASURE", name, readings[0]["version"], json.dumps(summary), flush=True)
    verified = tmp_path / "verified"
    for rel in files:
        (verified / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(project / rel, verified / rel)
    result = subprocess.run(["node", Path(__file__).with_name("mentions.mjs"), verified],
                            cwd=tmp_path, timeout=300, capture_output=True, check=True)
    probe = json.loads(result.stdout.splitlines()[-1])
    api = sorted(probe["sites"])
    print("HOST-RSS", name, "api_kib", probe["rss"] // 1024, "peak_kib", probe["peakKiB"], flush=True)
    print("HOST-API", name, len(api), "only API", [s for s in api if s not in sites][:30],
          "only Daodan", [s for s in sites if s not in api][:30], flush=True)
    assert api == sites
    if name == "literals":
        from daodan.core.indexers import runtime

        # The Modal test image and the product pin different Node releases.
        pinned = runtime.node(project) / "node"
        result = subprocess.run([*command[:-1], pinned], cwd=ROOT, timeout=360, capture_output=True, check=True)
        other = json.loads(result.stdout)
        assert other["sites"] == sites
        print("HOST-PIN", runtime.NODE_VERSION, "node_kib", other["node_kib"], "ms", other["ms"], flush=True)
        assert actual == EXPECTED
        assert len(actual) == len(sites)
    else:
        assert summary["digest"] == BASELINE[name]


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    measure(Path(sys.argv[1]), sys.argv[2])
