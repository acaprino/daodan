"""Entry points for independent jobs. Only refresh commands load the network stack."""
from __future__ import annotations

import argparse
import signal
import threading
from pathlib import Path

from daodan.security import catalog, runtime, scan


def _watch(manifest):
    """Emit transitions including catalog loss, expiry and recovery. Ignore check timestamps."""
    previous = None

    def check():
        nonlocal previous
        result = scan.snapshot(manifest)
        identity = {k: v for k, v in result.items() if k != "feeds"}
        identity["availability"] = {name: row["state"] for name, row in result.get("feeds", {}).items()}
        if identity != previous:
            previous = identity
            return result

    runtime.repeat(check, 10)


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="daodan security")
    commands = parser.add_subparsers(dest="action", required=True)
    update = commands.add_parser("update", help="refresh from public sources without opening a listening port")
    commands.add_parser("ecosystems", help="list known package namespaces and enabled advisory feeds")
    commands.add_parser("status", help="show the age and availability of each source")
    commands.add_parser("verify", help="check the local database and record counts offline")
    commands.add_parser("backup", help="copy the verified database to a new file").add_argument("--out", type=Path, required=True)
    commands.add_parser("restore", help="restore into a fresh cache").add_argument("--from", dest="backup", type=Path, required=True)
    commands.add_parser("public-key", help="initialize or read the publisher key and print its public half")
    check = commands.add_parser("scan", help="recheck the dependencies of an existing Daodan snapshot offline")
    check.add_argument("manifest", type=Path)
    check.add_argument("--watch", action="store_true", help="emit changed verdicts every ten seconds as JSON lines")
    server = commands.add_parser("serve", help="update continuously and serve a signed catalog on loopback")
    server.add_argument("--port", type=int, default=8765)
    server.add_argument("--access-file", type=Path, help="customer grants keyed by bearer token SHA-256")
    client = commands.add_parser("sync", help="receive a signed catalog without submitting dependencies")
    client.add_argument("--token-file", type=Path, help="file containing the mirror bearer token")
    client.add_argument("--server", required=True)
    client.add_argument("--public-key", required=True, help="trusted Ed25519 public key in hex")
    for command in (client, update):
        command.add_argument("--watch", action="store_true", help="keep checking after the first refresh")
    for command in (server, client, update):
        command.add_argument("--interval", type=int, default=300, help="poll interval in seconds (minimum 60)")
    args = parser.parse_args(argv)
    if getattr(args, "interval", 60) < 60:
        parser.error("minimum interval is 60 seconds")
    if args.action == "serve" and not 0 <= args.port <= 65535:
        parser.error("invalid port")
    return args


def _execute(args):
    if args.action == "ecosystems":
        from daodan.core.ecosystems import REGISTRY
        runtime.emit({name: {"category": spec.category, "aliases": spec.aliases, "advisories": spec.osv}
                      for name, spec in sorted(REGISTRY.items())})
        return 0
    if args.action == "scan":
        manifest = args.manifest.absolute()
        if args.watch:
            _watch(manifest)
        result = scan.snapshot(manifest)
        runtime.emit(result)
        return 1 if result["findings"] else 0 if result["state"] == "ready" else 2

    path = catalog.database()
    if args.action == "public-key":
        from daodan.security.distribution import signing_key
        key = signing_key(path.with_name("signing.key"))
        runtime.emit({"public_key": key.public_key().public_bytes_raw().hex()})
        return 0
    if args.action == "serve":
        from daodan.security.service import serve
        serve(path, args.port, args.interval, access_file=args.access_file)
        return 0
    if args.action == "sync":
        from daodan.security import access, distribution

    def inspect():
        if args.action == "sync":
            feeds = distribution.sync(path, args.server, args.public_key, token=access.bearer(args.token_file))
        elif args.action == "backup":
            return {"catalog": str(args.out), "feeds": catalog.copy_catalog(path, args.out.absolute())}
        elif args.action == "restore":
            feeds = catalog.copy_catalog(args.backup.absolute(), path)
        elif args.action == "update":
            feeds = catalog.update(path)
        elif args.action == "verify":
            feeds = catalog.verify(path)
        else:
            with catalog.edition(path) as db:
                feeds = catalog.status(db)
        return {"catalog": str(path), "feeds": feeds}

    if args.action in ("status", "verify") and not path.is_file():
        runtime.emit({"state": "unavailable", "reason": "run daodan security update or sync first"})
        return 2
    if getattr(args, "watch", False):
        runtime.repeat(inspect, args.interval)
    result = inspect()
    runtime.emit(result)
    return 0 if all(row["state"] == "ready" for row in result["feeds"].values()) else 2


def main(argv=None):
    args = _arguments(argv)
    watching = args.action == "serve" or getattr(args, "watch", False)
    handle_term = watching and threading.current_thread() is threading.main_thread()
    if handle_term:
        previous = signal.signal(signal.SIGTERM, signal.default_int_handler)
    try:
        return _execute(args)
    except KeyboardInterrupt:
        return 0 if watching else 130
    except Exception as error:
        runtime.failure(error)
        return 2
    finally:
        if handle_term:
            signal.signal(signal.SIGTERM, previous)
