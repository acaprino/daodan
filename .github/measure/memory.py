"""How much memory Windows says is free while Daodan's WSL 2 machine holds a page cache, and what gives it back."""
import re, sys, time
sys.path.insert(0, '.')
from daodan.core import container
from daodan.core.engine_tools import free_memory

began = time.monotonic()


def look(what, vm=True):
    line = f"{time.monotonic() - began:6.0f} s  host free {free_memory() / 2**30:5.2f} GB"
    if vm:
        said = container.wsl("-d", container.DISTRO, "--cd", "/", "--exec", "cat", "/proc/meminfo").stdout.decode()
        kb = {k: int(v) for k, v in re.findall(r"(\w+):\s+(\d+) kB", said)}
        line += "  VM " + "  ".join(f"{k} {kb[k] / 2**20:.2f}" for k in ("MemTotal", "MemFree", "MemAvailable", "Cached"))
    print(line, " ", what, flush=True)


def inside(script):
    done = container.wsl("-d", container.DISTRO, "--cd", "/", "--exec", "/bin/sh", "-c", script, timeout=600)
    print("        ", script, "->", done.returncode, (done.stdout + done.stderr).decode()[-200:].strip(), flush=True)


look("before", vm=False)
engine = container.own_engine()
look("engine started")
inside("dd if=/dev/zero of=/root/fill bs=1M count=6000 2>&1 | tail -1")
look("a file of 6 GB written")
engine.stop()
for wait in (3, 10, 20, 40, 30):
    time.sleep(wait)
    look(f"engine stopped, {wait} s later", vm=False)
engine = container.own_engine()
look("engine started again")
inside("dd if=/dev/zero of=/root/fill bs=1M count=6000 2>&1 | tail -1")
look("a file of 6 GB written")
engine.stop()
time.sleep(5)
look("engine stopped", vm=False)
engine = container.own_engine()
look("engine started at once")
inside("sync; echo 3 > /proc/sys/vm/drop_caches")
for wait in (1, 3, 5, 10, 20):
    time.sleep(wait)
    look(f"caches dropped, {wait} s later")
inside("dd if=/dev/zero of=/root/fill bs=1M count=6000 2>&1 | tail -1")
look("a file of 6 GB written")
# What the machine really gives while the cache is full: a process that takes 5 GB and touches it.
inside("mkdir -p /tmp/t && mount -t tmpfs -o size=7g none /tmp/t && dd if=/dev/zero of=/tmp/t/x bs=1M count=5000 2>&1 | tail -1")
look("5 GB taken over a full cache")
inside("umount /tmp/t")
engine.stop()
