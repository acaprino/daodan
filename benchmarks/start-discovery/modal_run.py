"""Run the benchmark's CI checks or its corpus remotely on Modal."""

from pathlib import Path

import modal


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROOT = Path("/suite")
TARGET = "benchmarks/start-discovery"
image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("git", "ca-certificates")
    .pip_install_from_requirements(HERE / "requirements.txt")
    .pip_install("pytest==9.2.0", "sqlglot>=30", "pip-requirements-parser==32.0.1",
                 "protobuf==7.36.2", "jsonpointer==3.0.0", "jsonschema>=4.20", "tree-sitter-language-pack==1.13.5")
    .add_local_dir(REPO / "daodan", ROOT / "daodan", ignore=["**/__pycache__/**"])
    .add_local_dir(HERE, ROOT / TARGET, ignore=["**/__pycache__/**", "results/**"])
    .add_local_file(REPO / "pyproject.toml", ROOT / "pyproject.toml")
)
app = modal.App("daodan-start-discovery")


@app.function(image=image, timeout=300, block_network=True)
def fixtures() -> None:
    import os
    import subprocess
    import sys

    os.chdir(ROOT)
    subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", TARGET, "-q"], check=True)


@app.local_entrypoint()
def main() -> None:
    fixtures.remote()
