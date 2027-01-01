// Kiri-only preloader. Read public fields at publication time, before any asynchronous continuation.
const dc = require('node:diagnostics_channel');
const { getCallSites } = require('node:util');
const gateway = require('node:fs').readFileSync('/etc/resolv.conf', 'utf8').split('nameserver ')[1].trim().split(/\s/)[0];
console.log('VERSION', process.versions.node);
for (const name of ['net.client.socket', 'http.client.request.created', 'http.client.request.start', 'undici:request:create']) {
  dc.subscribe(name, ({ socket, request }) => {
    const frame = getCallSites(100).find(site => site.scriptName === '/work/shop.cjs');
    const origin = request?.origin ? new URL(request.origin) : null;
    const host = origin?.hostname ?? request?.host ?? socket?.servername ?? socket?.remoteAddress;
    const kind = !host ? 'absent' : host === 'registry.npmjs.org' ? 'requested' : host === gateway ? 'gateway' : 'other';
    const port = socket ? socket.remotePort : origin?.port ? Number(origin.port) :
      (origin ?? request).protocol === 'https:' ? 443 : null;
    console.log('EVENT', JSON.stringify([name, kind, port, frame?.lineNumber]));
  });
}
