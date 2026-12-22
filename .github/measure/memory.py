"""The memory `free_memory` gives a container on Windows, before and after Daodan's WSL 2 machine has filled its cache,
beside what Windows alone reports: the proof of the corrected reading."""
import subprocess, sys, time
from unittest import mock
sys.path.insert(0, '.')
from daodan.core import container, engine_tools, node_preparation

began = time.monotonic()


def look(what):
    with mock.patch.object(engine_tools, "_engine_spare", return_value=0):
        windows = engine_tools.free_memory()
        before = container.granted(container.WORKER)
    started = time.monotonic()
    read = container.free_memory()
    took = time.monotonic() - started
    cpus, memory = container.granted(container.WORKER)
    print(f"{time.monotonic() - began:6.0f} s  Windows says {windows / 2**30:5.2f} GB: {before[0]} CPU, {before[1] / 2**30:4.1f} GB"
          f"   Daodan reads {read / 2**30:5.2f} GB in {took:.2f} s: {cpus} CPU, {memory / 2**30:4.1f} GB   {what}", flush=True)
    return cpus, memory


def inside(script):
    done = container.wsl(*container.distro_argv()[1:], "/bin/sh", "-c", script, timeout=600)
    print("        ", script, "->", done.returncode, (done.stdout + done.stderr).decode()[-200:].strip(), flush=True)


def machine(what):
    """What Windows gives the WSL 2 machine, beside what the machine uses: its free pages go back only after a while."""
    import re
    print(f"{time.monotonic() - began:6.0f} s  {what}")
    for argv in (["tasklist.exe", "/fi", "imagename eq vmmem*", "/fo", "csv", "/nh"],
                 ["powershell.exe", "-NoProfile", "-Command", "Get-Process vmmem* | Select-Object Name,WorkingSet64,PrivateMemorySize64 | ConvertTo-Json -Compress"]):
        done = subprocess.run(argv, capture_output=True)
        print("        ", done.returncode, done.stdout.decode("utf-8", "replace").strip()[:300], done.stderr.decode("utf-8", "replace").strip()[:200])
    said = container.wsl(*container.distro_argv()[1:], "cat", "/proc/meminfo").stdout.decode()
    kb = {k: int(v) for k, v in re.findall(r"(\w+):\s+(\d+) kB", said)}
    print("         VM", "  ".join(f"{k} {kb[k] / 2**20:.2f}" for k in ("MemTotal", "MemFree", "MemAvailable")), flush=True)


look("no engine")
with node_preparation.analysis():
    container.find_engine()
    cold = look("engine started")
    machine("engine started")
    inside("dd if=/dev/zero of=/root/fill bs=1M count=6000 2>&1 | tail -1")
    full = look("a file of 6 GB written")
    machine("a file of 6 GB written")
    inside("rm /root/fill")
    removed = look("the file removed")
    machine("the file removed")
    for _ in range(4):
        time.sleep(3)
        look("the file removed, 3 s more")
    machine("later")
look("engine stopped")
assert full == removed == cold, (cold, full, removed)
