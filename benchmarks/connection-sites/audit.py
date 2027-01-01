"""Kiri-only preloader, outside the project root. Retain no headers, URLs or other frames."""
import json
import runpy
import sys

gateway = open("/etc/resolv.conf").read().split("nameserver ", 1)[1].split()[0]


def audit(event, args):
    if event == "socket.getaddrinfo":
        host, port = args[:2]
    elif event == "socket.connect" and isinstance(args[1], tuple):
        host, port = args[1][:2]
    elif event == "http.client.connect":
        host, port = args[1:3]
    else:
        return
    frame = sys._getframe(1)
    while frame and frame.f_code.co_filename != "/work/shop.py":
        frame = frame.f_back
    kind = {"registry.npmjs.org": "requested", gateway: "gateway", None: "absent"}.get(host, "other")
    print("EVENT", json.dumps([event, kind, port, frame.f_lineno if frame else None]))


print("VERSION", sys.version.split()[0])
sys.addaudithook(audit)
runpy.run_path("/work/shop.py", run_name="__main__")
