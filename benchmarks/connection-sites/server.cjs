// The same public request in startup and on the visitor's request. Readiness is local.
// Disable pooling explicitly. A second request on the first socket would not be a new contact.
const http = require('node:http');
const https = require('node:https');
function check() {
  return new Promise((resolve, reject) => {
    https.request({ host: 'registry.npmjs.org', path: '/-/ping', method: 'HEAD', agent: false }, res => {
      res.once('end', resolve);
      res.resume();
    }).once('error', reject).end();
  });
}
check().then(() => http.createServer(async (req, res) => {
  if (req.url === '/visit') await check();
  res.writeHead(204).end();
}).listen(3210, '127.0.0.1'));
