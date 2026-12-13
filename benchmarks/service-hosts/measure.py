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
SOURCES = json.loads((ROOT / "tests/fixtures/host-literals.json").read_bytes())
SOURCES.update({
    "endpoint.json": '{"url": "https://user:canary@api.telegram.org.:443/query?canary"}',
    "endpoint.yaml": "---\nurl: https://api.telegram.org/one\n---\nurl: https://api.telegram.org/two",
    "endpoint.yml": "url: https://api.telegram.org/",
    ".env.example": "URL=https://api.telegram.org/",
    "invalid.json": "url: https://api.telegram.org/",
    "dynamic.py": 'u = f"https://{canary}.telegram.org/"\nv = f"https://{canary}@api.telegram.org/"',
    "dynamic.ts": 'const u = `https://${TELEGRAM_HOST}/bot/${canary}`;\nconst v = `https://${canary}/`;',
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
    fetch_sources(project, repo, source["commit"])


def fetch_sources(project, repo, commit):
    url = f"https://codeload.github.com/{repo}/tar.gz/{commit}"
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
    hints = sorted((h["basis"], h["tech"], h["host"], h["path"], h["line"]) for h in record.get("host_hints", ()))
    print(json.dumps({"version": stack_analyser.VERSION, "ms": round(elapsed * 1000), "hints": hints,
                      "node_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                      "worker_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      "unreadable": [g["path"] for g in record["gaps"] if g["kind"] == "host_values_unreadable"],
                      "gaps": sorted(g["kind"] for g in record["gaps"]), "sites": sites}))


def read_once(manifest, node):
    command = [sys.executable, "-B", __file__, str(manifest), node]
    return json.loads(subprocess.run(command, cwd=ROOT, timeout=360, capture_output=True, check=True).stdout)


@pytest.mark.parametrize("name", ["literals", "atuin", "healthchecks", "caprine"])
def test_measure(tmp_path, name):
    from daodan.core import snapshot
    from daodan.core.indexers import runtime
    from daodan.core.snapshot_store import open_snapshot

    project = tmp_path / "input"
    project.mkdir()
    sample(name, project)
    manifest = tmp_path / "snapshot/manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        files = [rel for rel, _ in store.iter_listed()]

    def profile(node):
        readings = [read_once(manifest, node) for _ in range(3)]
        assert files and all(r["sites"] == readings[0]["sites"] for r in readings)
        assert all(r["hints"] == readings[0]["hints"] for r in readings)
        stats = {k: max(r[k] for r in readings) for k in ("worker_kib", "node_kib")}
        return readings[0], dict(stats, ms=statistics.median(r["ms"] for r in readings))

    record, summary = profile(shutil.which("node"))
    sites = record["sites"]
    summary.update(files=len(files), sites=len(sites), candidates=len(record["hints"]),
                   digest=hashlib.sha256(json.dumps(sites).encode()).hexdigest(), gaps=record["gaps"][:12])
    if name == "literals":
        actual = {(p, line) for ident, host, p, line in sites if ident == "telegram" and host == "api.telegram.org"}
        summary.update(missing=sorted(EXPECTED - actual), extra=sorted(actual - EXPECTED), excluded=sorted(SOURCES.keys() - set(files)))
    else:
        summary["by_file"] = [[ident, p, line] for ident, _, p, line in sites][:60]
    print("HOST-MEASURE", name, record["version"], json.dumps(summary), flush=True)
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
    # The Modal test image and the product pin different Node releases.
    other, pinned = profile(runtime.node(project) / "node")
    assert other["sites"] == sites
    assert other["hints"] == record["hints"]
    print("HOST-PIN", name, runtime.NODE_VERSION, json.dumps(pinned), flush=True)
    if name == "literals":
        assert actual == EXPECTED
        assert len(actual) == len(sites)
        assert record["hints"] == [["domain", "telegram", "api.telegram.org", "dynamic.py", 1],
                                   ["variable", "telegram", "api.telegram.org", "dynamic.ts", 1]]
    else:
        assert summary["digest"] == BASELINE[name]


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    measure(Path(sys.argv[1]), sys.argv[2])
