// Input data for the Kiri test. Run only inside the container.
const https = require('node:https');
const tls = require('node:tls');
const host = 'registry.npmjs.org';
const options = { host, path: '/-/ping', method: 'HEAD', agent: false };
const timer = setTimeout(() => process.exit(2), 60000);
function done(response) {
  response.resume();
  response.on('end', () => clearTimeout(timer));
}
switch (process.argv[2]) {
  case 'direct':
    https.request(options, done).end();
    break;
  case 'callback':
    setImmediate(() => {
      https.request(options, done).end();
    });
    break;
  case 'library':
    fetch('https://' + host + '/-/ping', { method: 'HEAD' }).then(() => clearTimeout(timer));
    break;
  case 'tls': {
    const socket = tls.connect({ host, servername: host, port: 443 }, () => {
      clearTimeout(timer);
      socket.end();
    });
    break;
  }
}
