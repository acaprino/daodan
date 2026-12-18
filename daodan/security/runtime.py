"""Shared scheduling and JSON lines for unattended security jobs."""
from __future__ import annotations

import json
import sys
import time


def emit(value):
    print(json.dumps(value), flush=True)


def failure(error):
    print(json.dumps({"state": "error", "error": type(error).__name__, "reason": str(error)[:512]}),
          file=sys.stderr, flush=True)


def repeat(operation, interval):
    """No overlap or catch-up storms. An unsuccessful cycle is retried at the next tick."""
    while True:
        started = time.monotonic()
        try:
            result = operation()
            if result is not None:
                emit(result)
        except Exception as error:
            failure(error)
        time.sleep(max(1, interval - (time.monotonic() - started)))
