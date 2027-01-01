// The same public request in startup and on the visitor's request. Readiness is local.
const http = require('node:http');
async function check() {
  await fetch('https://registry.npmjs.org/-/ping', { method: 'HEAD', headers: { connection: 'close' } });
}
check().then(() => http.createServer(async (req, res) => {
  if (req.url === '/visit') await check();
  res.writeHead(204).end();
}).listen(3210, '127.0.0.1'));
