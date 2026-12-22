"""The memory a container gets on Windows while Daodan's WSL 2 machine caches files and just after they are removed,
beside what Windows alone reports. Run it in a checkout on a Windows PC with WSL 2:

    python -B benchmarks/module-runtime/windows_memory.py
"""
import subprocess
import sys
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from daodan.core import container, engine_tools, node_preparation  # noqa: E402

GIB = 2**30


def look(what: str) -> tuple[int, int]:
    with mock.patch.object(engine_tools, "_engine_spare", return_value=0):
        windows, before = container.free_memory(), container.granted(container.WORKER)
    started = time.monotonic()
    read = container.free_memory()
    seconds = time.monotonic() - started
    cpus, memory = container.granted(container.WORKER)
    print(f"{what:24} Windows {windows / GIB:5.2f} GB: {before[0]} CPU, {before[1] / GIB:4.1f} GB   "
          f"Daodan {read / GIB:5.2f} GB in {seconds:.2f} s: {cpus} CPU, {memory / GIB:4.1f} GB", flush=True)
    return cpus, memory


def inside(*command: str) -> None:
    subprocess.run([*container.distro_argv(), *command], check=True, capture_output=True, timeout=600)


look("no engine")
with node_preparation.analysis():
    container.find_engine()
    cold = look("engine started")
    inside("dd", "if=/dev/zero", "of=/root/fill", "bs=1M", "count=6000")
    cached = look("6 GB of files written")
    inside("rm", "/root/fill")
    removed = look("the files removed")
    time.sleep(15)
    look("15 s later")
assert cold == cached == removed, (cold, cached, removed)
