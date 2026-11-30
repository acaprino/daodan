"""Runs INSIDE the VM Sandbox of `modal_restore.py --mode load`: how many connections the run's proxy (`container.start_proxy`)
holds at once, by its `--pids-limit` (argv[1:]), inside the memory it has. Every connection asks a host nobody answered for
(`DAODAN_ASK`), so the proxy holds it in a thread of its own and opens nothing: no traffic leaves. Prints `RESULT <json>`."""
import json
import os
import socket
import sys
import time

sys.path[:0] = ["/daodan/map/core"]
os.environ["PATH"] = "/opt/docker:" + os.environ["PATH"]
os.environ.pop("DAODAN_CONTAINER", None)

from daodan.core import container  # noqa: E402

engine = container.find_engine()
own_cli = container.cli
found = []
for pids in sys.argv[1:]:
    def cli(engine, *args, limit=pids, **more):
        words = list(args)
        if words[:1] == ["create"] and "--pids-limit" in words:
            words[words.index("--pids-limit") + 1] = limit
        return own_cli(engine, *words, **more)
    container.cli = cli
    box, network = f"load-proxy-{pids}", f"load-{pids}"
    own_cli(engine, "network", "create", "--internal", network)
    container.start_proxy(engine, box, network, ("registry.npmjs.org",), "/load", ask=True)
    address = own_cli(engine, "inspect", "--format", "{{.NetworkSettings.Networks.bridge.IPAddress}}", box).stdout.decode().strip()
    held, closed, wanted = [], 0, int(pids) + 40
    for number in range(wanted):
        client = socket.create_connection((address, container.PROXY_PORT), timeout=10)
        client.sendall(b"CONNECT host%d.example:443 HTTP/1.1\r\n\r\n" % number)
        held.append(client)
    time.sleep(5)
    for client in held:
        client.settimeout(0.05)
        try:
            if not client.recv(1):
                closed += 1
        except TimeoutError:
            pass  # held, as asked
        except OSError:
            closed += 1
    state = own_cli(engine, "inspect", "--format", "{{.State.Running}} {{.State.OOMKilled}}", box).stdout.decode().strip()
    memory = own_cli(engine, "exec", box, "cat", "/sys/fs/cgroup/memory.peak").stdout.decode().strip()
    found.append({"pids": int(pids), "connections": wanted, "closed": closed, "held": wanted - closed, "state": state,
                  "memory_peak": int(memory) if memory.isdigit() else memory,
                  "memory_limit": own_cli(engine, "inspect", "--format", "{{.HostConfig.Memory}}", box).stdout.decode().strip()})
    print("LOAD", json.dumps(found[-1]), flush=True)
    for client in held:
        client.close()
    own_cli(engine, "rm", "-f", box)
    own_cli(engine, "network", "rm", network)
print("RESULT " + json.dumps({"load": found, "failed": {}, "code": ""}), flush=True)
