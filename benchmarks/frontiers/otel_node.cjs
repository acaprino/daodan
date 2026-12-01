'use strict';
// Preload OpenTelemetry Node auto-instrumentation with a local JSONL file exporter (zero network).
// Loaded via NODE_OPTIONS="--require /daodan/in/otel_node.cjs" with DAODAN_OTEL_NODE pointing to
// the directory where @opentelemetry/sdk-node and @opentelemetry/auto-instrumentations-node live.
const fs = require('node:fs');
const path = require('node:path');

const otelRoot = process.env.DAODAN_OTEL_NODE;
const spanDir = process.env.OTEL_SPAN_DIR;
if (otelRoot && spanDir && !globalThis.__daodanOtelStarted) {
  globalThis.__daodanOtelStarted = true;
  const sdkPath = require.resolve('@opentelemetry/sdk-node', { paths: [otelRoot] });
  const sdkMod = require(sdkPath);
  const { NodeSDK } = sdkMod;
  const { getNodeAutoInstrumentations } = require(
    require.resolve('@opentelemetry/auto-instrumentations-node', { paths: [otelRoot] })
  );
  const tryResolve = name => {
    try { return require(require.resolve(name, { paths: [otelRoot, path.dirname(sdkPath)] })); }
    catch (_) { return null; }
  };
  const traceBase = sdkMod.tracing || tryResolve('@opentelemetry/sdk-trace-base') || {};
  const coreMod = sdkMod.core || tryResolve('@opentelemetry/core') || {};
  const apiMod = sdkMod.api || tryResolve('@opentelemetry/api') || {};
  const SUCCESS = (coreMod.ExportResultCode && coreMod.ExportResultCode.SUCCESS) ?? 0;
  const FAILED = (coreMod.ExportResultCode && coreMod.ExportResultCode.FAILED) ?? 1;

  const outFile = path.join(spanDir, `node-${process.pid}.jsonl`);
  fs.mkdirSync(spanDir, { recursive: true });

  let exporting = false;
  const exporter = {
    export(spans, resultCallback) {
      if (exporting) { resultCallback({ code: SUCCESS }); return; }
      exporting = true;
      const run = () => {
        try {
          const lines = spans.map(span => JSON.stringify({
            pid: process.pid,
            argv: process.argv.slice(0, 4),
            name: span.name,
            kind: span.kind,
            trace_id: span.spanContext().traceId,
            span_id: span.spanContext().spanId,
            parent_id: span.parentSpanContext ? span.parentSpanContext.spanId : (span.parentSpanId || null),
            scope: span.instrumentationScope ? span.instrumentationScope.name
              : (span.instrumentationLibrary ? span.instrumentationLibrary.name : null),
            attributes: span.attributes || {},
            status: span.status || null,
            start_time: span.startTime,
            end_time: span.endTime,
          }));
          if (lines.length) fs.appendFileSync(outFile, `${lines.join('\n')}\n`, 'utf8');
          resultCallback({ code: SUCCESS });
        } catch (error) {
          resultCallback({ code: FAILED, error });
        } finally {
          exporting = false;
        }
      };
      if (apiMod.context && coreMod.suppressTracing) {
        apiMod.context.with(coreMod.suppressTracing(apiMod.context.active()), run);
      } else {
        run();
      }
    },
    shutdown() {
      return Promise.resolve();
    },
  };

  const opts = {
    instrumentations: [getNodeAutoInstrumentations({
      '@opentelemetry/instrumentation-fs': { enabled: false },
    })],
  };
  if (traceBase.SimpleSpanProcessor) {
    opts.spanProcessors = [new traceBase.SimpleSpanProcessor(exporter)];
  } else {
    opts.traceExporter = exporter;
  }

  const sdk = new NodeSDK(opts);
  sdk.start();
  let stopping = false;
  const stopAndExit = code => {
    if (stopping) return;
    stopping = true;
    Promise.resolve(sdk.shutdown()).catch(() => {}).finally(() => process.exit(code));
  };
  process.on('beforeExit', () => { Promise.resolve(sdk.shutdown()).catch(() => {}); });
  process.on('SIGTERM', () => stopAndExit(0));
  process.on('SIGINT', () => stopAndExit(0));
}
