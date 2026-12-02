"""Runs INSIDE the Modal VM Sandbox of `modal_profiles.py --mode tools` against a real Docker daemon.

Downloads the 4 official static Linux amd64 binaries once on the VM host with SHA-256 verification,
then executes each tool inside an unprivileged Docker container (`--network none`, `--cap-drop ALL`,
`--security-opt no-new-privileges`, `--user 65534:65534`, read-only project mount) on real corpus
repositories from `examples/` to measure exit code, latency, binary size, network needs, and
extracted workloads/images/config for T2.F.2.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tarfile
import time
import urllib.request
from pathlib import Path
from typing import Any

import yaml

os.environ["PATH"] = "/opt/docker:" + os.environ["PATH"]

IMAGE = "buildpack-deps:noble@sha256:890e8b5c0040e1deff5cc7dc7b4414e67069f79e3301afc4ec5bd49d64ef13e5"
TOOLS_DIR = Path("/opt/profile-tools")
WORK_DIR = Path("/work/repos")
OUTPUT_FILE = Path("/work/profile-tools-probe.json")

PINNED = {
    "docker-compose": {
        "version": "5.6.1",
        "url": "https://github.com/docker/compose/releases/download/v5.6.1/docker-compose-linux-x86_64",
        "sha256": "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0",
        "kind": "bin",
    },
    "kustomize": {
        "version": "5.8.3",
        "url": "https://github.com/kubernetes-sigs/kustomize/releases/download/kustomize/v5.8.3/kustomize_v5.8.3_linux_amd64.tar.gz",
        "sha256": "cb9e31198d3f63b44848bd0afc4c8efc56e6cfef9c93a4a39a211940e6decd61",
        "kind": "tar.gz",
        "member": "kustomize",
    },
    "skaffold": {
        "version": "2.25.0",
        "url": "https://github.com/GoogleContainerTools/skaffold/releases/download/v2.25.0/skaffold-linux-amd64",
        "sha256": "42b9e2e3246c19b78fcc53dd60cc7ded1da8704293886b909a2a02b9bef34d20",
        "kind": "bin",
    },
    "helm": {
        "version": "4.3.2",
        "url": "https://get.helm.sh/helm-v4.3.2-linux-amd64.tar.gz",
        "sha256": "d1c0278d46beab79582d7e50f5b3dc206944ba8e577cde618513fd07daa53983",
        "kind": "tar.gz",
        "member": "linux-amd64/helm",
    },
}


def _download_verified(name: str, spec: dict[str, str]) -> dict[str, Any]:
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = TOOLS_DIR / f"{name}.dl"
    started = time.monotonic()
    urllib.request.urlretrieve(spec["url"], raw_path)
    digest = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    if digest != spec["sha256"]:
        raise RuntimeError(f"{name}: sha256 mismatch {digest} != {spec['sha256']}")
    dl_mb = round(raw_path.stat().st_size / (1024 * 1024), 2)
    bin_path = TOOLS_DIR / name
    if spec["kind"] == "bin":
        raw_path.replace(bin_path)
    else:
        with tarfile.open(raw_path, "r:gz") as tf:
            member = tf.getmember(spec["member"])
            extracted = tf.extractfile(member)
            if extracted is None:
                raise RuntimeError(f"{name}: missing member {spec['member']}")
            bin_path.write_bytes(extracted.read())
        raw_path.unlink(missing_ok=True)
    bin_path.chmod(0o755)
    bin_mb = round(bin_path.stat().st_size / (1024 * 1024), 2)
    return {
        "version": spec["version"],
        "sha256": digest,
        "download_mb": dl_mb,
        "binary_mb": bin_mb,
        "download_seconds": round(time.monotonic() - started, 2),
    }


def _clone(name: str, repo: str, commit: str) -> Path:
    dest = WORK_DIR / name
    dest.mkdir(parents=True, exist_ok=True)
    for cmd in (
        ["git", "init", "-q"],
        ["git", "config", "core.autocrlf", "false"],
        ["git", "remote", "add", "origin", repo],
        ["git", "fetch", "-q", "--depth", "1", "origin", commit],
        ["git", "checkout", "-q", "FETCH_HEAD"],
    ):
        subprocess.run(cmd, cwd=dest, check=True, capture_output=True, text=True, timeout=180)
    return dest


def _run_in_docker(repo_dir: Path, cwd_rel: str, argv: list[str], timeout_s: int = 90) -> dict[str, Any]:
    """Run one official CLI inside an unprivileged, offline (`--network none`) Docker container."""
    workdir = "/work" if cwd_rel in ("", ".") else f"/work/{cwd_rel}"
    docker_cmd = [
        "/opt/docker/docker",
        "run",
        "--rm",
        "--network",
        "none",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--user",
        "65534:65534",
        "--memory",
        "1g",
        "-e",
        "HOME=/tmp",
        "-e",
        "XDG_CACHE_HOME=/tmp/cache",
        "-e",
        "XDG_CONFIG_HOME=/tmp/config",
        "-e",
        "PATH=/tools:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "-e",
        "SKAFFOLD_UPDATE_CHECK=false",
        "-e",
        "SKAFFOLD_COLLECT_METRICS=false",
        "-v",
        f"{repo_dir}:/work:ro",
        "-v",
        f"{TOOLS_DIR}:/tools:ro",
        "-w",
        workdir,
        IMAGE,
        *argv,
    ]
    started = time.monotonic()
    try:
        proc = subprocess.run(docker_cmd, capture_output=True, text=True, timeout=timeout_s)
        return {
            "argv": argv,
            "cwd": cwd_rel,
            "returncode": proc.returncode,
            "seconds": round(time.monotonic() - started, 2),
            "stdout": proc.stdout,
            "stderr": proc.stderr[-1500:],
        }
    except subprocess.TimeoutExpired:
        return {
            "argv": argv,
            "cwd": cwd_rel,
            "returncode": -1,
            "seconds": round(time.monotonic() - started, 2),
            "stdout": "",
            "stderr": f"timeout after {timeout_s}s",
        }


def _summarize_k8s_yaml(text: str) -> dict[str, Any]:
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    workloads: list[dict[str, Any]] = []
    configmaps: dict[str, dict[str, str]] = {}
    services: list[str] = []
    doc_count = 0
    try:
        for doc in yaml.load_all(text, Loader=loader):
            if not isinstance(doc, dict):
                continue
            doc_count += 1
            kind = str(doc.get("kind") or "")
            name = str((doc.get("metadata") or {}).get("name") or "")
            if kind in ("Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob"):
                pod_spec = (
                    (doc.get("spec") or {}).get("template", {}).get("spec")
                    or (doc.get("spec") or {}).get("jobTemplate", {}).get("spec", {}).get("template", {}).get("spec")
                    or {}
                )
                containers = pod_spec.get("containers") or []
                images = [str(c.get("image") or "") for c in containers if isinstance(c, dict)]
                env_keys = sorted({
                    str(e.get("name"))
                    for c in containers
                    if isinstance(c, dict)
                    for e in (c.get("env") or ())
                    if isinstance(e, dict) and e.get("name")
                })
                env_from = sorted({
                    str((ef.get("configMapRef") or {}).get("name") or (ef.get("secretRef") or {}).get("name") or "")
                    for c in containers
                    if isinstance(c, dict)
                    for ef in (c.get("envFrom") or ())
                    if isinstance(ef, dict)
                } - {""})
                workloads.append({"kind": kind, "name": name, "images": images, "env_keys": env_keys[:12], "env_from": env_from})
            elif kind == "ConfigMap":
                data = doc.get("data") or {}
                if isinstance(data, dict):
                    configmaps[name] = {str(k): str(v) for k, v in data.items()}
            elif kind == "Service":
                services.append(name)
    except (yaml.YAMLError, ValueError) as err:
        return {"parse_error": str(err)[:300]}
    return {
        "docs": doc_count,
        "workloads": workloads,
        "services": sorted(services),
        "configmaps": configmaps,
    }


def _summarize_compose_json(text: str) -> dict[str, Any]:
    try:
        data = json.loads(text)
    except ValueError as err:
        return {"parse_error": str(err)[:300]}
    svcs = {}
    for name, spec in sorted((data.get("services") or {}).items()):
        if not isinstance(spec, dict):
            continue
        svcs[name] = {
            "image": spec.get("image") or "",
            "build": bool(spec.get("build")),
            "profiles": spec.get("profiles") or [],
            "env_keys": sorted((spec.get("environment") or {}).keys())[:12] if isinstance(spec.get("environment"), dict) else [],
        }
    return {"services_count": len(svcs), "services": svcs}


def _record(label: str, raw: dict[str, Any], kind: str) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    if raw["returncode"] == 0:
        if kind == "k8s":
            summary = _summarize_k8s_yaml(raw["stdout"])
        elif kind == "compose":
            summary = _summarize_compose_json(raw["stdout"])
        elif kind == "skaffold_diagnose":
            loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
            docs = [d for d in yaml.load_all(raw["stdout"], Loader=loader) if isinstance(d, dict)]
            artifacts = [
                {"image": a.get("image"), "context": a.get("context")}
                for d in docs
                for a in ((d.get("build") or {}).get("artifacts") or ())
                if isinstance(a, dict)
            ]
            manifests = [
                d.get("manifests") for d in docs if d.get("manifests")
            ]
            summary = {"docs": len(docs), "artifacts": artifacts, "manifests_count": len(manifests)}
    out = {
        "label": label,
        "argv": raw["argv"],
        "cwd": raw["cwd"],
        "returncode": raw["returncode"],
        "seconds": raw["seconds"],
        "stdout_bytes": len(raw["stdout"]),
        "stderr": raw["stderr"],
        "summary": summary,
    }
    print(f"PROBE {label}: rc={raw['returncode']} {raw['seconds']}s bytes={out['stdout_bytes']}", flush=True)
    return out


def main() -> int:
    sources = json.loads(Path("/work/sources.json").read_text(encoding="utf-8"))
    print("Pulling base container image...", flush=True)
    subprocess.run(["/opt/docker/docker", "pull", "-q", IMAGE], check=True)

    tool_info = {name: _download_verified(name, spec) for name, spec in PINNED.items()}
    print("TOOLS", json.dumps(tool_info), flush=True)

    repos = {name: _clone(name, spec["repo"], spec["commit"]) for name, spec in sources.items()}
    probes: list[dict[str, Any]] = []

    # 1. Bank of Anthos: Skaffold + Kustomize + ConfigMap comparison
    boa = repos["bank-of-anthos"]
    probes.append(_record("boa:skaffold:diagnose:default", _run_in_docker(boa, ".", ["/tools/skaffold", "diagnose", "--yaml-only"]), "skaffold_diagnose"))
    probes.append(_record("boa:skaffold:diagnose:development", _run_in_docker(boa, ".", ["/tools/skaffold", "diagnose", "--yaml-only", "-p", "development"]), "skaffold_diagnose"))
    probes.append(_record("boa:skaffold:diagnose:production", _run_in_docker(boa, ".", ["/tools/skaffold", "diagnose", "--yaml-only", "-p", "production"]), "skaffold_diagnose"))
    probes.append(_record("boa:skaffold:render:default", _run_in_docker(boa, ".", ["sh", "-c", "/tools/skaffold render --verbosity=error --offline=true --digest-source=none --output=/tmp/r.yaml >/dev/null && cat /tmp/r.yaml"]), "k8s"))
    probes.append(_record("boa:skaffold:render:development", _run_in_docker(boa, ".", ["sh", "-c", "/tools/skaffold render --verbosity=error --offline=true --digest-source=none -p development --output=/tmp/r.yaml >/dev/null && cat /tmp/r.yaml"]), "k8s"))
    probes.append(_record("boa:skaffold:render:production", _run_in_docker(boa, ".", ["sh", "-c", "/tools/skaffold render --verbosity=error --offline=true --digest-source=none -p production --output=/tmp/r.yaml >/dev/null && cat /tmp/r.yaml"]), "k8s"))
    probes.append(_record("boa:kustomize:frontend:development", _run_in_docker(boa, ".", ["/tools/kustomize", "build", "src/frontend/k8s/overlays/development"]), "k8s"))
    probes.append(_record("boa:kustomize:frontend:production", _run_in_docker(boa, ".", ["/tools/kustomize", "build", "src/frontend/k8s/overlays/production"]), "k8s"))
    probes.append(_record("boa:kustomize:accounts-db:development", _run_in_docker(boa, ".", ["/tools/kustomize", "build", "src/accounts/accounts-db/k8s/overlays/development"]), "k8s"))
    probes.append(_record("boa:kustomize:ledgerwriter:base", _run_in_docker(boa, ".", ["/tools/kustomize", "build", "src/ledger/ledgerwriter/k8s/base"]), "k8s"))
    probes.append(_record("boa:kustomize:iac:production", _run_in_docker(boa, ".", ["/tools/kustomize", "build", "iac/acm-multienv-cicd-anthos-autopilot/overlays/production"]), "k8s"))

    # Inspect Bank of Anthos standard vs monolith Kubernetes ConfigMaps directly (data YAML)
    boa_configs = {}
    for rel in ("kubernetes-manifests/config.yaml", "src/ledgermonolith/config.yaml"):
        path = boa / rel
        if path.is_file():
            boa_configs[rel] = _summarize_k8s_yaml(path.read_text(encoding="utf-8", errors="replace"))

    # 2. Docker Compose profiles on voting-app, umami, hoppscotch
    va = repos["voting-app"]
    probes.append(_record("voting-app:compose:base", _run_in_docker(va, ".", ["/tools/docker-compose", "-f", "docker-compose.yml", "config", "--format", "json"]), "compose"))
    probes.append(_record("voting-app:compose:seed", _run_in_docker(va, ".", ["/tools/docker-compose", "-f", "docker-compose.yml", "--profile", "seed", "config", "--format", "json"]), "compose"))

    um = repos["umami"]
    probes.append(_record("umami:compose:base", _run_in_docker(um, ".", ["/tools/docker-compose", "-f", "docker-compose.test.yml", "config", "--format", "json"]), "compose"))
    probes.append(_record("umami:compose:clickhouse", _run_in_docker(um, ".", ["/tools/docker-compose", "-f", "docker-compose.test.yml", "--profile", "clickhouse", "config", "--format", "json"]), "compose"))
    probes.append(_record("umami:compose:postgres", _run_in_docker(um, ".", ["/tools/docker-compose", "-f", "docker-compose.test.yml", "--profile", "postgres", "config", "--format", "json"]), "compose"))

    hs = repos["hoppscotch"]
    probes.append(_record("hoppscotch:compose:base", _run_in_docker(hs, ".", ["/tools/docker-compose", "-f", "docker-compose.yml", "config", "--format", "json"]), "compose"))
    probes.append(_record("hoppscotch:compose:default", _run_in_docker(hs, ".", ["/tools/docker-compose", "-f", "docker-compose.yml", "--profile", "default", "config", "--format", "json"]), "compose"))
    probes.append(_record("hoppscotch:compose:default-no-db", _run_in_docker(hs, ".", ["/tools/docker-compose", "-f", "docker-compose.yml", "--profile", "default-no-db", "config", "--format", "json"]), "compose"))

    # 3. Helm template on kuvasz & quarkus-super-heroes
    kv = repos["kuvasz"]
    probes.append(_record("kuvasz:helm:base", _run_in_docker(kv, ".", ["/tools/helm", "template", "daodan", "helm/kuvasz-uptime"]), "k8s"))

    qs = repos["quarkus-super-heroes"]
    probes.append(_record("quarkus:helm:umbrella:base", _run_in_docker(qs, ".", ["/tools/helm", "template", "daodan", "deploy/helm/kubernetes"]), "k8s"))
    probes.append(_record("quarkus:helm:rest-heroes:base", _run_in_docker(qs, ".", ["/tools/helm", "template", "daodan", "rest-heroes/deploy/helm/kubernetes"]), "k8s"))
    probes.append(_record("quarkus:helm:rest-heroes:native", _run_in_docker(qs, ".", ["/tools/helm", "template", "daodan", "rest-heroes/deploy/helm/kubernetes", "-f", "rest-heroes/deploy/helm/kubernetes/values-native.yaml"]), "k8s"))
    probes.append(_record("quarkus:helm:rest-heroes:java25", _run_in_docker(qs, ".", ["/tools/helm", "template", "daodan", "rest-heroes/deploy/helm/kubernetes", "-f", "rest-heroes/deploy/helm/kubernetes/values-java25.yaml"]), "k8s"))

    result = {"tools": tool_info, "boa_configs": boa_configs, "probes": probes}
    OUTPUT_FILE.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE {OUTPUT_FILE} bytes={OUTPUT_FILE.stat().st_size}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
