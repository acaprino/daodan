"""An independent updater, local scan and signed catalog client."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from daodan.security import catalog, scan


def _watch(manifest):
    """Emit one JSON line per changed verdict, including catalog loss, expiry and recovery."""
    previous = None
    while True:
        result = scan.snapshot(manifest)
        identity = {k: v for k, v in result.items() if k != "feeds"}
        identity["availability"] = {name: row["state"] for name, row in result.get("feeds", {}).items()}
        if identity != previous:
            print(json.dumps(result), flush=True)
            previous = identity
        time.sleep(10)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="daodan security")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("update", help="refresh the local catalog from the public sources once")
    commands.add_parser("status", help="show the age and availability of each source")
    check = commands.add_parser("scan", help="recheck the dependencies of an existing Daodan snapshot offline")
    check.add_argument("manifest", type=Path)
    check.add_argument("--watch", action="store_true", help="emit changed verdicts every ten seconds as JSON lines")
    server = commands.add_parser("serve", help="update continuously and serve a signed catalog on loopback")
    server.add_argument("--port", type=int, default=8765)
    client = commands.add_parser("sync", help="receive a signed catalog without submitting dependencies")
    client.add_argument("--server", required=True)
    client.add_argument("--public-key", required=True, help="trusted Ed25519 public key in hex")
    client.add_argument("--watch", action="store_true")
    for command in (server, client):
        command.add_argument("--interval", type=int, default=300, help="poll interval in seconds (minimum 60)")
    args = parser.parse_args(argv)
    if getattr(args, "interval", 60) < 60:
        parser.error("minimum interval is 60 seconds")
    while True:
        try:
            path = catalog.database()
            if args.action == "serve":
                from daodan.security.distribution import serve
                serve(path, args.port, args.interval)
                return 0
            if args.action == "scan":
                if args.watch:
                    _watch(args.manifest.resolve())
                result = scan.snapshot(args.manifest.resolve())
                print(json.dumps(result, indent=2))
                return 1 if result["findings"] else 0 if result["state"] == "ready" else 2
            if args.action == "sync":
                from daodan.security.distribution import sync
                feeds = sync(path, args.server, args.public_key)
            elif args.action == "update":
                feeds = catalog.update(path)
            elif not path.is_file():
                print(json.dumps({"state": "unavailable", "reason": "run daodan security update or sync first"}))
                return 2
            else:
                with catalog.connect(path) as db:
                    feeds = catalog.status(db)
            print(json.dumps({"catalog": str(path), "feeds": feeds}, indent=2), flush=True)
            if not getattr(args, "watch", False):
                return 0 if all(row["state"] == "ready" for row in feeds.values()) else 2
        except KeyboardInterrupt:
            return 0
        except Exception as error:
            print(f"security: {type(error).__name__}: {error}", file=sys.stderr)
            if not getattr(args, "watch", False):
                return 2
        try:
            time.sleep(getattr(args, "interval", 10))
        except KeyboardInterrupt:
            return 0
