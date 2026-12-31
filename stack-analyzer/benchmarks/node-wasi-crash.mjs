// Shows why src/lockfiles.ts gives its WebAssembly module functions of its own and never those of Node.
//
//   node benchmarks/node-wasi-crash.mjs
//
// A small module calls WASI's `poll_oneoff` while V8 is over its limit of external memory. Node's function, given to the
// module as it is, allocates. V8 can then collect the garbage inside that call, from which it cannot walk the stack, and
// the process ends with SIGSEGV. A function that calls Node's in its place has no such problem.
// Prints how a process ends in each of the two ways, and exits with 1 when the second one fails too. When the first one
// ends well, the Node that runs this no longer has the defect.
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const [, script, way] = process.argv;

if (way === undefined) {
  for (const each of ['direct', 'wrapped']) {
    const { status, signal } = spawnSync(process.execPath, ['--no-warnings', fileURLToPath(import.meta.url), each]);
    console.log(`Node ${process.versions.node}, ${each}: ${signal ?? `exit ${status}`}`);
    process.exitCode = Number(signal !== null || status !== 0);
  }
} else {
  const { WASI } = await import('node:wasi');
  const own = new WASI({ version: 'preview1', args: [], env: {} });
  const wrapped = Object.fromEntries(Object.entries(own.wasiImport).map(([name, call]) => [name, (...given) => call(...given)]));
  const { instance } = await WebAssembly.instantiate(pollingModule(), {
    wasi_snapshot_preview1: way === 'direct' ? own.wasiImport : wrapped,
  });
  own.initialize(instance);
  instance.exports.poll(20_000); // V8 then calls the function without going through JavaScript.
  for (let round = 0; round < 60; round++) {
    new ArrayBuffer(70 * 1024 * 1024); // Over the limit of external memory: V8 starts to collect the garbage.
    instance.exports.poll(3000);
  }
}

/** `poll(n)` asks n times for one event of the clock, which is already due. */
function pollingModule() {
  const I32 = 0x7f;
  const text = (value) => list([...Buffer.from(value)].map((byte) => [byte]));
  const list = (items) => [items.length, ...items.flat()]; // Every number here fits in one byte.
  const section = (id, items) => [id, list(items).length, ...list(items)];
  const body = [
    0, // no local variable
    ...[0x03, 0x40], // loop
    ...[0x41, 0xc0, 0x00, 0x41, 0x80, 0x02, 0x41, 1, 0x41, 0x80, 0x04, 0x10, 0, 0x1a], // poll_oneoff(64, 256, 1, 512)
    ...[0x20, 0, 0x41, 1, 0x6b, 0x22, 0, 0x0d, 0], // n -= 1, and again unless it is 0
    ...[0x0b, 0x0b],
  ];
  return new Uint8Array([
    ...[0, 0x61, 0x73, 0x6d, 1, 0, 0, 0],
    ...section(1, [[0x60, ...list([[I32], [I32], [I32], [I32]]), ...list([[I32]])], [0x60, ...list([[I32]]), 0], [0x60, 0, 0]]),
    ...section(2, [[...text('wasi_snapshot_preview1'), ...text('poll_oneoff'), 0, 0]]),
    ...section(3, [[1], [2]]),
    ...section(5, [[0, 1]]),
    ...section(7, [[...text('memory'), 2, 0], [...text('poll'), 0, 1], [...text('_initialize'), 0, 2]]),
    ...section(10, [[body.length, ...body], [2, 0, 0x0b]]),
  ]);
}
