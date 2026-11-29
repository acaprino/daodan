'use strict';
// Which process of a run asks which host: a proxy that refuses every CONNECT and prints `ASKED <host> <agent> <command line>`, the
// process found by its socket in /proc (plan step T3.B.16.4: who asks github.com beside a Tauri development window).
const fs = require('node:fs');
const http = require('node:http');
const holder = port => {
  const line = fs.readFileSync('/proc/net/tcp', 'utf8').split('\n').map(row => row.trim().split(/\s+/)).find(row => row[1] && parseInt(row[1].split(':')[1], 16) === port);
  if (!line) return '?';
  for (const pid of fs.readdirSync('/proc').filter(name => Number(name))) {
    try { for (const fd of fs.readdirSync(`/proc/${pid}/fd`)) if (fs.readlinkSync(`/proc/${pid}/fd/${fd}`) === `socket:[${line[9]}]`) return fs.readFileSync(`/proc/${pid}/cmdline`, 'utf8').split('\u0000').join(' ').slice(0, 200); } catch (error) { /* gone */ }
  }
  return '?';
};
const server = http.createServer((request, response) => { console.log(`ASKED ${request.url.slice(0, 120)} ${request.headers['user-agent'] || '-'} ${holder(request.socket.remotePort)}`); response.writeHead(403); response.end(); });
server.on('connect', (request, socket) => { console.log(`ASKED ${request.url} ${request.headers['user-agent'] || '-'} ${holder(socket.remotePort)}`); socket.end('HTTP/1.1 403 Forbidden\r\n\r\n'); });
server.listen(3128, '127.0.0.1');
