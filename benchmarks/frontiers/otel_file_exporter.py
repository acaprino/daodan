"""OpenTelemetry Python SpanExporter that appends spans as JSONL to OTEL_SPAN_DIR (zero network).

Discovered by official `opentelemetry-instrument --traces_exporter file` via the
`opentelemetry_traces_exporter` entry point installed beside this module in the benchmark container.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Sequence

from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult


class FileSpanExporter(SpanExporter):
    def __init__(self) -> None:
        self._dir = Path(os.environ.get("OTEL_SPAN_DIR", "/tmp/otel-spans"))
        self._dir.mkdir(parents=True, exist_ok=True)
        self._path = self._dir / f"py-{os.getpid()}.jsonl"

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        try:
            with self._path.open("a", encoding="utf-8") as handle:
                for span in spans:
                    ctx = span.get_span_context()
                    parent = span.parent
                    scope = getattr(span, "instrumentation_scope", None)
                    row = {
                        "pid": os.getpid(),
                        "name": span.name,
                        "kind": getattr(span.kind, "name", str(span.kind)),
                        "trace_id": f"{ctx.trace_id:032x}" if ctx else None,
                        "span_id": f"{ctx.span_id:016x}" if ctx else None,
                        "parent_id": f"{parent.span_id:016x}" if parent else None,
                        "scope": scope.name if scope else None,
                        "attributes": {k: (list(v) if isinstance(v, tuple) else v)
                                       for k, v in dict(span.attributes or {}).items()},
                        "status": getattr(span.status.status_code, "name", str(span.status.status_code))
                        if span.status else None,
                        "start_time": span.start_time,
                        "end_time": span.end_time,
                    }
                    handle.write(json.dumps(row, default=str) + "\n")
            return SpanExportResult.SUCCESS
        except OSError:
            return SpanExportResult.FAILURE

    def shutdown(self) -> None:
        return None
