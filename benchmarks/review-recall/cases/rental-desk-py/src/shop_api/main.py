"""Entry point of ``rentdesk-server``."""

from __future__ import annotations

import argparse
import logging

import uvicorn

from shop_api.app import create_app
from shop_config import load_settings
from shop_config.logging_setup import configure
from shop_domain import Desk

log = logging.getLogger("shop_api")


def run(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="rentdesk-server", description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8040)
    parser.add_argument("--log-level", default=None)
    args = parser.parse_args(argv)
    configure(args.log_level)
    settings = load_settings()
    desk = Desk.open(settings)
    log.info("serving %s on %s:%s", settings.db_path, args.host, args.port)
    uvicorn.run(create_app(desk), host=args.host, port=args.port, log_config=None)


if __name__ == "__main__":
    run()
