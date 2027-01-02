"""Who starts the person's WSL distribution: nothing at all, another distribution that starts, or Daodan. See README.md.
Only on a hosted Windows: it prints the command line of every program that starts meanwhile."""
import os
import subprocess
import threading
import time

import pytest

from daodan.core import container, machine

pytestmark = pytest.mark.skipif(os.environ.get("GITHUB_ACTIONS") != "true" or os.name != "nt",
                                reason="a hosted Windows with WSL 2")
SECONDS = 75
STARTS = """Register-CimIndicationEvent -ClassName Win32_ProcessStartTrace -SourceIdentifier p
while ($true) { $e = Wait-Event -SourceIdentifier p; $n = $e.SourceEventArgs.NewEvent
$c = (Get-CimInstance Win32_Process -Filter "ProcessId=$($n.ProcessID)").CommandLine
[Console]::Out.WriteLine("START $($n.ProcessID) of $($n.ParentProcessID) $($n.ProcessName) $c")
Remove-Event -EventIdentifier $e.EventIdentifier }"""


def say(*words) -> None:
    print(time.strftime("%H:%M:%S"), *words, flush=True)


def bare(tmp_path) -> None:
    """Another distribution by WSL's own command line, with no Kiri and none of Daodan's names."""
    url, digest = container.ALPINE[container.architecture()]
    container.download(url, tmp_path / "alpine.tar.gz", sha256=digest)
    for args in (("--import", "other", str(tmp_path / "other"), str(tmp_path / "alpine.tar.gz"), "--version", "2"),
                 ("-d", "other", "--exec", "/bin/sleep", "40")):
        say("RUN", *args)
        say("CODE", container.wsl(*args).returncode)


CASES = {"idle": lambda _: None, "bare": bare, "daodan": lambda _: machine.Machine().start()}


@pytest.mark.parametrize("case", CASES)
def test_who_starts_the_neighbour(case, tmp_path):
    def running() -> set[str]:
        return set(container.wsl("--list", "--running", "--quiet").stdout.decode("utf-8", "replace").split())
    trace = subprocess.Popen(["powershell", "-NoProfile", "-Command", STARTS], stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    threading.Thread(target=lambda: [say(line.rstrip()) for line in trace.stdout], daemon=True).start()
    time.sleep(5)
    seen = running()
    say("RUNNING", seen)
    work = threading.Thread(target=CASES[case], args=(tmp_path,), daemon=True)
    work.start()
    end = time.monotonic() + SECONDS
    try:
        while time.monotonic() < end:
            time.sleep(1)
            if (now := running()) != seen:
                say("RUNNING", now)
                if "Debian" in now - seen:
                    told = container.wsl("-d", "Debian", "--exec", "/bin/sh", "-c",
                                         "for p in /proc/[0-9]*; do tr '\\0' ' ' < $p/cmdline; echo; done")
                    say("DEBIAN", told.stdout.decode("utf-8", "replace"))
                seen = now
    finally:
        trace.kill()
        container.wsl("--terminate", container.DISTRO)
