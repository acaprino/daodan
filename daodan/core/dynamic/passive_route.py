"""Which local destinations the browser behind ZAP may reach in one run, from what Daodan and Kiri already decided.

The inputs are the run's own service specs (names, the pod's host and aliases) and the rows Kiri wrote for them
(`container.start_services`: `outcome`, and `ports`, the ports Kiri checked accepted a connection). Nothing the
browser, a page, a `Location` header, an open port or an earlier run says enters: a redirect cannot authorise a
destination, it can only reach one already admitted here. The pod's services share its localhost, so each admitted
port answers under `localhost`, `127.0.0.1` and the names the pod gives the service (`--add-host`).
"""
from __future__ import annotations

from daodan.core.egress_proxy import _parse_host_entry


def _port(text) -> int | None:
    """A port Kiri checked, as an integer; a range, a protocol suffix or `published:target` is none."""
    text = str(text)
    return int(text) if text.isascii() and text.isdecimal() and 0 < int(text) < 65536 else None


def _named(name) -> bool:
    """A host name the router may match as data: a valid host (`_parse_host_entry`) of letters, digits, `-`, `.` and
    `_` only, so no character a configuration or a shell reads otherwise ever reaches one."""
    return (isinstance(name, str) and _parse_host_entry(name)[2]
            and all(c.isascii() and (c.isalnum() or c in "-._") for c in name))


def admitted(origin: str, services: list[dict], rows: list[dict]) -> dict:
    """The visited app's `port` (its service `origin`, ready with one checked port), its `authorities`, the private
    `links` (`[authority, port]`) to the other ready services of the run, and the `limits` of what is left out."""
    ready = {row["name"]: row for row in rows if row.get("outcome") == "ready"}
    found = {"port": None, "authorities": [], "links": [], "limits": []}

    def authorities(service: dict, port: int) -> list[str]:
        names = {"localhost", "127.0.0.1", service.get("host"), *(service.get("aliases") or ())}
        return sorted(f"{name}:{port}" for name in names if _named(name))

    for service in services:
        name = service["name"]
        row = ready.get(name)
        if row is None:
            if name == origin:
                found["limits"].append(f"{name}: not ready in this run")
            continue
        ports = [_port(text) for text in row.get("ports") or ()]
        if not ports:
            found["limits"].append(f"{name}: ready without a port Kiri checked")
            continue
        if None in ports:
            found["limits"].append(f"{name}: a port Kiri checked is not one TCP port")
            continue
        if name == origin:
            if len(ports) != 1:
                found["limits"].append(f"{name}: the app has {len(ports)} checked ports, not one")
                continue
            found["port"], found["authorities"] = ports[0], authorities(service, ports[0])
            continue
        found["links"] += [[authority, port] for port in ports for authority in authorities(service, port)]
    if found["port"] is not None:  # the origin's own authorities go to ZAP, never through a link
        own = set(found["authorities"])
        found["links"] = [link for link in found["links"] if link[0] not in own]
    found["links"].sort()
    return found
