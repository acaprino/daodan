"""Run the benchmark's CI checks or its corpus remotely on Modal."""

from pathlib import Path
import tempfile

import modal


HERE = Path(__file__).resolve().parent
ROOT = "/suite"
TARGET = "benchmarks/start-discovery"
image = modal.Image.debian_slim(python_version="3.13")
corpus_image = image
if modal.is_local():
    repo = HERE.parents[1]
    image = (
        image.apt_install("git", "ca-certificates")
        .pip_install_from_requirements(HERE / "requirements.txt")
        .pip_install("pytest==9.2.0", "sqlglot>=30", "pip-requirements-parser==32.0.1",
                     "protobuf==7.36.2", "jsonpointer==3.0.0", "jsonschema>=4.20",
                     "tree-sitter-language-pack==1.13.5")
        .add_local_dir(repo / "daodan", f"{ROOT}/daodan", ignore=["**/__pycache__/**"])
        .add_local_dir(HERE, f"{ROOT}/{TARGET}", ignore=["**/__pycache__/**", "results/**"])
        .add_local_file(repo / "pyproject.toml", f"{ROOT}/pyproject.toml")
    )
    corpus_image = (
        image.add_local_file(repo / "benchmarks/box-context/cases.py", f"{ROOT}/benchmarks/box-context/cases.py")
        .add_local_dir(repo / "examples", f"{ROOT}/examples",
                       ignore=lambda path: bool(path.suffix) and path.name != "source.json")
    )
app = modal.App("daodan-start-discovery")


@app.function(image=image, timeout=300, block_network=True)
def fixtures() -> None:
    import subprocess
    import sys

    subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", TARGET, "-q"],
                   cwd=ROOT, check=True)


@app.function(image=corpus_image, timeout=1800, cpu=2, memory=8192)
def corpus(selected: str) -> tuple[int, dict[str, bytes]]:
    import subprocess
    import sys

    with tempfile.TemporaryDirectory() as work:
        result = Path(work) / "results"
        command = [sys.executable, "-B", "-X", "faulthandler", f"{TARGET}/benchmark.py",
                   "--work", work, "--results", str(result)]
        done = subprocess.run([*command, *selected.split()], cwd=ROOT, check=False)
        return done.returncode, {path.name: path.read_bytes() for path in result.glob("*.json")}


@app.local_entrypoint()
def main(measure: bool = False, cases: str = "") -> None:
    if not measure:
        fixtures.remote()
        return
    code, files = corpus.remote(cases)
    target = HERE / "results"
    target.mkdir(exist_ok=True)
    for name, body in files.items():
        (target / name).write_bytes(body)
    if code:
        raise SystemExit(code)
