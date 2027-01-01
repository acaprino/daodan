"""Synthetic PID reuse, an in-flight browser visit or a running scanner on a disposable Kiri guest."""
import contextlib
import json
import os
from pathlib import Path
import secrets
import sys

from daodan.core import container


def create(engine, pid):
    token = secrets.token_hex(6)
    path, held = container.running(engine, token)
    name = "daodan-state-" + token
    held.update(pid=pid, names=[name])
    container.record_volumes(path, **held)
    container.checked(container.cli(engine, "volume", "create", name), "volume")
    return token


def trial(step, result):
    disk = Path("/opt/probe/boot-control.json")
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    if os.environ.get("KIRI_SCAN") == "1":  # the scanner runs beside Kiri, in its own namespaces: no engine
        import boot_scan
        return (boot_scan.before if step == "before" else boot_scan.after)(boot, result)
    with container.lease() as engine:
        if os.environ.get("KIRI_VISIT") == "1":
            import boot_visit
            if step == "before":
                boot_visit.before(engine, boot, create)
            else:
                boot_visit.after(engine, boot, create, result)
            return
        def present(token):
            entry = container.running(engine, token)[0]
            volume = container.cli(engine, "volume", "inspect", "daodan-state-" + token).returncode == 0
            return entry.is_file(), volume

        if step == "before":
            tokens = [create(engine, 1) for _ in range(2)]
            disk.write_text(json.dumps([boot, tokens]))
            container.sweep(engine)
            result["live"] = all(present(t) == (True, True) for t in tokens)
            return
        previous, tokens = json.loads(disk.read_text())
        result["new_boot"] = bool(boot and previous and boot != previous)
        result["restored"] = all(present(t) == (True, True) for t in tokens)
        peer = create(engine, os.getpid())
        try:
            container.sweep(engine)
            result["recovered"] = all(present(t) == (False, False) for t in tokens)
            result["peer_live"] = present(peer) == (True, True)
        finally:
            for token in [*tokens, peer]:
                path, held = container.running(engine, token)
                held["names"] = ["daodan-state-" + token]
                container.clean_run(engine, (path, held))
        result["clean"] = all(present(t) == (False, False) for t in [*tokens, peer])


if __name__ == "__main__":
    if os.environ.get("KIRI_BOOT_TRIAL") != "1" or Path(__file__) != Path("/opt/probe/boot.py"):
        raise SystemExit("the boot trial requires the isolated benchmark VM")
    data = {}
    with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet):
        trial(sys.argv[1], data)
    print(json.dumps(data))
