"""Modal benchmark driver for tranche T2.F: corpus profile mechanisms (T2.F.1) and real-container tool probes (T2.F.2).

    modal run benchmarks/project-model/modal_profiles.py --mode corpus \\
        --out benchmarks/project-model/results/profile-mechanisms.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
import tomllib
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from typing import Any

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1] if modal.is_local() else Path("/daodan")
FIXTURES_DIR = REPO / "tests/fixtures/benchmarks/project-model/fixtures"
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"

tools_image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
    .pip_install("PyYAML>=6")
    .run_commands(
        f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
        "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1 && rm -f /tmp/d.tgz",
    )
    .add_local_file(HERE / "profile_tools_driver.py", "/daodan/profile_tools_driver.py", copy=True)
)

corpus_image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("git", "ca-certificates")
    .pip_install(
        "PyYAML>=6",
        "tree-sitter==0.26.0",
        "tree-sitter-language-pack==1.13.5",
        "sqlglot>=30",
        "protobuf==7.36.2",
        "pip-requirements-parser==32.0.1",
        "jsonpointer==3.0.0",
    )
    .add_local_file(REPO / "daodan/__init__.py", "/daodan/daodan/__init__.py", copy=True)
    .add_local_dir(REPO / "daodan/core", "/daodan/daodan/core", copy=True, ignore=["**/__pycache__/**"])
    .add_local_dir(REPO / "daodan/formats", "/daodan/daodan/formats", copy=True, ignore=["**/__pycache__/**"])
    .add_local_dir(REPO / "daodan/data", "/daodan/daodan/data", copy=True)
    .add_local_dir(FIXTURES_DIR, "/fixtures", copy=True)
)

app = modal.App("daodan-t2f-profiles", image=corpus_image)

K8S_WORKLOAD_KINDS = frozenset({"Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob", "ConfigMap", "Service"})
KUSTOMIZE_NAMES = frozenset({"kustomization.yaml", "kustomization.yml", "Kustomization"})


def _safe_yaml_docs(text: str) -> list[dict[str, Any]]:
    import yaml

    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    try:
        return [doc for doc in yaml.load_all(text, Loader=loader) if isinstance(doc, dict)]
    except (yaml.YAMLError, RecursionError, ValueError):
        return []


def _scan_directory(root: Path, rel_files: list[str]) -> dict[str, Any]:
    """Classify all profile mechanisms present in a repository tree using data parsers (no regex on YAML/XML/TOML)."""
    sys.path.insert(0, "/daodan")
    from daodan.core.premap import compose

    compose_files: list[str] = []
    compose_profiles: dict[str, list[str]] = {}
    kustomize_files: list[dict[str, Any]] = []
    skaffold_files: list[dict[str, Any]] = []
    helm_charts: list[str] = []
    helm_values: list[str] = []
    k8s_dirs: dict[str, set[str]] = defaultdict(set)
    spring_profiles: list[str] = []
    maven_profiles: list[dict[str, Any]] = []
    cargo_features: list[str] = []
    cmake_presets: list[str] = []
    tfvars_files: list[str] = []

    for rel in sorted(rel_files):
        full = root / rel
        if not full.is_file() or full.is_symlink():
            continue
        name = Path(rel).name
        low = name.lower()
        suffix = Path(rel).suffix.lower()
        folder = Path(rel).parent.as_posix()

        if compose.is_compose_file(name):
            compose_files.append(rel)
            text = full.read_text(encoding="utf-8", errors="replace")
            services, _gaps = compose.file_services(rel, text)
            profs = sorted({p for svc in services for p in (svc.get("profiles") or ())})
            if profs:
                compose_profiles[rel] = profs
            continue

        if name in KUSTOMIZE_NAMES:
            text = full.read_text(encoding="utf-8", errors="replace")
            docs = _safe_yaml_docs(text)
            doc = docs[0] if docs else {}
            kustomize_files.append({
                "path": rel,
                "kind": doc.get("kind") or "Kustomization",
                "resources": len(doc.get("resources") or doc.get("bases") or ()),
                "patches": len(doc.get("patches") or doc.get("patchesStrategicMerge") or doc.get("patchesJson6902") or ()),
                "components": len(doc.get("components") or ()),
            })
            continue

        if (low.startswith("skaffold") and suffix in (".yaml", ".yml")):
            text = full.read_text(encoding="utf-8", errors="replace")
            docs = _safe_yaml_docs(text)
            if any(str(d.get("apiVersion", "")).startswith("skaffold/") for d in docs):
                names = sorted({
                    str(p.get("name"))
                    for d in docs
                    for p in (d.get("profiles") or ())
                    if isinstance(p, dict) and p.get("name")
                })
                requires = sum(len(d.get("requires") or ()) for d in docs if isinstance(d.get("requires"), list))
                skaffold_files.append({"path": rel, "profiles": names, "requires": requires})
            continue

        if name == "Chart.yaml":
            helm_charts.append(rel)
            continue

        if low.startswith("values") and suffix in (".yaml", ".yml"):
            helm_values.append(rel)
            continue

        if low.startswith("application-") and suffix in (".yml", ".yaml", ".properties"):
            stem = Path(rel).stem
            prof = stem[len("application-"):]
            if prof and prof not in spring_profiles:
                spring_profiles.append(prof)
            continue

        if name == "pom.xml":
            try:
                tree = ET.fromstring(full.read_text(encoding="utf-8", errors="replace"))
            except ET.ParseError:
                tree = None
            if tree is not None:
                ns = tree.tag.split("}")[0] + "}" if tree.tag.startswith("{") else ""
                profs_el = tree.find(ns + "profiles")
                if profs_el is not None:
                    ids = [
                        (p.findtext(ns + "id") or "").strip()
                        for p in profs_el.findall(ns + "profile")
                        if (p.findtext(ns + "id") or "").strip()
                    ]
                    if ids:
                        maven_profiles.append({"path": rel, "profiles": sorted(set(ids))})
            continue

        if name == "Cargo.toml":
            try:
                data = tomllib.loads(full.read_text(encoding="utf-8", errors="replace"))
            except (tomllib.TOMLDecodeError, ValueError):
                data = {}
            feats = data.get("features")
            if isinstance(feats, dict) and feats:
                cargo_features.append(rel)
            continue

        if name == "CMakePresets.json":
            cmake_presets.append(rel)
            continue

        if suffix == ".tfvars":
            tfvars_files.append(rel)
            continue

        if suffix in (".yaml", ".yml") and full.stat().st_size <= 512_000:
            text = full.read_text(encoding="utf-8", errors="replace")
            if "apiVersion:" in text and "kind:" in text:
                for doc in _safe_yaml_docs(text):
                    kind = doc.get("kind")
                    if isinstance(doc.get("apiVersion"), str) and kind in K8S_WORKLOAD_KINDS:
                        k8s_dirs[folder].add(str(kind))

    # Filter Helm values files to ones living inside/under a folder that has a Chart.yaml
    chart_dirs = {Path(c).parent.as_posix() for c in helm_charts}
    helm_overlay_values = [
        v for v in helm_values
        if any(v == d or v.startswith(("" if d == "." else d + "/")) for d in chart_dirs)
        and Path(v).name.lower() not in ("values.yaml", "values.yml")
    ]
    compose_multi_file_dirs = [
        folder for folder, files in _group_by_dir(compose_files).items() if len(files) >= 2
    ]

    mechanisms = {
        "compose_profiles": bool(compose_profiles),
        "compose_multi_files": bool(compose_multi_file_dirs),
        "kustomize": bool(kustomize_files),
        "skaffold": bool(skaffold_files),
        "skaffold_profiles": any(item["profiles"] for item in skaffold_files),
        "helm_chart": bool(helm_charts),
        "helm_overlay_values": bool(helm_overlay_values),
        "k8s_multi_dir_manifests": len(k8s_dirs) >= 2,
        "k8s_any_manifests": bool(k8s_dirs),
        "spring_profiles": bool(spring_profiles),
        "maven_profiles": bool(maven_profiles),
        "cargo_features": bool(cargo_features),
        "cmake_presets": bool(cmake_presets),
        "terraform_tfvars": bool(tfvars_files),
    }

    return {
        "files_count": len(rel_files),
        "mechanisms": mechanisms,
        "details": {
            "compose_files": compose_files,
            "compose_profiles": compose_profiles,
            "compose_multi_file_dirs": compose_multi_file_dirs,
            "kustomize": kustomize_files,
            "skaffold": skaffold_files,
            "helm_charts": helm_charts,
            "helm_overlay_values": helm_overlay_values,
            "k8s_dirs": {k: sorted(v) for k, v in sorted(k8s_dirs.items())},
            "spring_profiles": sorted(spring_profiles),
            "maven_profiles": maven_profiles,
            "cargo_features": cargo_features,
            "cmake_presets": cmake_presets,
            "terraform_tfvars": tfvars_files,
        },
    }


def _group_by_dir(paths: list[str]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for rel in paths:
        grouped[Path(rel).parent.as_posix()].append(rel)
    return dict(grouped)


@app.function(cpu=1, memory=2048, timeout=300)
def scan_example(item: dict[str, str]) -> dict[str, Any]:
    name, repo, commit = item["name"], item["repo"], item["commit"]
    with tempfile.TemporaryDirectory(prefix=f"daodan-{name}-") as tmp:
        project = Path(tmp) / "repo"
        project.mkdir()
        try:
            for cmd in (
                ["git", "init", "-q"],
                ["git", "config", "core.autocrlf", "false"],
                ["git", "remote", "add", "origin", repo],
                ["git", "fetch", "-q", "--depth", "1", "origin", commit],
                ["git", "checkout", "-q", "FETCH_HEAD"],
            ):
                subprocess.run(cmd, cwd=project, check=True, capture_output=True, text=True, timeout=180)
            listed = subprocess.run(["git", "ls-files"], cwd=project, check=True, capture_output=True, text=True)
            rel_files = [line.strip() for line in listed.stdout.splitlines() if line.strip()]
            scanned = _scan_directory(project, rel_files)
            return {"name": name, "repo": repo, "commit": commit, "status": "ok", **scanned}
        except (subprocess.SubprocessError, OSError, ValueError) as err:
            return {"name": name, "repo": repo, "commit": commit, "status": "error", "error": str(err)[:400]}


@app.function(cpu=1, memory=2048, timeout=180)
def scan_fixtures() -> list[dict[str, Any]]:
    fixtures_root = Path("/fixtures")
    if not fixtures_root.is_dir():
        return []
    out = []
    for folder in sorted(p for p in fixtures_root.iterdir() if p.is_dir()):
        rel_files = [
            p.relative_to(folder).as_posix()
            for p in folder.rglob("*")
            if p.is_file() and not p.is_symlink()
        ]
        scanned = _scan_directory(folder, rel_files)
        out.append({"name": folder.name, "status": "ok", **scanned})
    return out


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    ok_rows = [r for r in rows if r.get("status") == "ok"]
    by_mech: dict[str, list[str]] = defaultdict(list)
    for row in ok_rows:
        for mech, present in (row.get("mechanisms") or {}).items():
            if present:
                by_mech[mech].append(row["name"])
    return {
        "total": len(rows),
        "ok": len(ok_rows),
        "errors": [{"name": r["name"], "error": r.get("error")} for r in rows if r.get("status") != "ok"],
        "counts": {k: {"count": len(v), "projects": sorted(v)} for k, v in sorted(by_mech.items(), key=lambda kv: (-len(kv[1]), kv[0]))},
    }


def _run_tools_probe(out: str) -> None:
    targets = ("bank-of-anthos", "voting-app", "umami", "hoppscotch", "kuvasz", "quarkus-super-heroes")
    sources = {
        name: json.loads((REPO / "examples" / name / "source.json").read_text(encoding="utf-8"))
        for name in targets
    }
    with tempfile.TemporaryDirectory(prefix="daodan-t2f2-") as tmp:
        src_file = Path(tmp) / "sources.json"
        src_file.write_text(json.dumps(sources), encoding="utf-8")
        sb_image = tools_image.add_local_file(src_file, "/work/sources.json", copy=True)
        boxes = modal.App.lookup("daodan-t2f-tools-boxes", create_if_missing=True)
        # A measurement stand-in, not Daodan's engine: the driver calls this Docker directly, never `find_engine`.
        box = modal.Sandbox.create(
            image=sb_image,
            app=boxes,
            cpu=4,
            memory=8192,
            timeout=1800,
            experimental_options={"vm_runtime": True},
        )
        raw_output = None
        try:
            box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
            for _ in range(90):
                if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                    break
                time.sleep(1)
            proc = box.exec("python3", "/daodan/profile_tools_driver.py", timeout=1500)
            for line in proc.stdout:
                print(line.rstrip()[:500], flush=True)
            code = proc.wait()
            stderr_tail = proc.stderr.read()[-2000:]
            if stderr_tail:
                print("driver stderr:", stderr_tail, flush=True)
            print(f"driver exit={code}", flush=True)
            reader = box.exec("cat", "/work/profile-tools-probe.json", timeout=60)
            text = reader.stdout.read()
            if reader.wait() == 0 and text.strip():
                raw_output = json.loads(text)
        finally:
            box.terminate()
    if raw_output is None:
        raise SystemExit(1)
    if out:
        out_path = Path(out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(raw_output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"WROTE {out_path}", flush=True)


@app.local_entrypoint()
def main(mode: str = "corpus", out: str = "") -> None:
    if mode == "tools":
        _run_tools_probe(out)
        return
    if mode != "corpus":
        raise SystemExit(f"Unsupported mode: {mode!r} (expected 'corpus' or 'tools')")

    examples_dir = REPO / "examples"
    cases = []
    for folder in sorted(p for p in examples_dir.iterdir() if p.is_dir() and (p / "source.json").is_file()):
        src = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        cases.append({"name": folder.name, "repo": src["repo"], "commit": src["commit"]})

    print(f"Scanning {len(cases)} real repositories from examples/ + fixtures in parallel on Modal...", flush=True)
    fix_call = scan_fixtures.spawn()
    example_rows = list(scan_example.map(cases, return_exceptions=False))
    fixture_rows = fix_call.get()

    report = {
        "corpus_examples": _summarize(example_rows),
        "corpus_fixtures": _summarize(fixture_rows),
        "examples": example_rows,
        "fixtures": fixture_rows,
    }

    if out:
        out_path = Path(out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"WROTE {out_path}", flush=True)

    print("\n=== REAL CORPUS (examples/) COUNTS ===", flush=True)
    for mech, info in report["corpus_examples"]["counts"].items():
        print(f"  {mech:26s}: {info['count']:2d}/{report['corpus_examples']['ok']}  {info['projects'][:8]}", flush=True)
    if report["corpus_examples"]["errors"]:
        print("ERRORS:", report["corpus_examples"]["errors"], flush=True)
    print("\n=== SYNTHETIC FIXTURES COUNTS ===", flush=True)
    for mech, info in report["corpus_fixtures"]["counts"].items():
        print(f"  {mech:26s}: {info['count']:2d}/{report['corpus_fixtures']['ok']}  {info['projects'][:8]}", flush=True)
