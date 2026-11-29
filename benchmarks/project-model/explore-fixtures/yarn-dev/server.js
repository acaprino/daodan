const http = require('node:http');

const PORT = 3000;
const PAGES = {
  '/': '<h1>Notes</h1><a href="/about">About</a>',
  '/about': '<h1>About</h1><p>Two pages, no dependency.</p><a href="/">Back</a>',
};

http.createServer((request, response) => {
  const body = PAGES[request.url];
  if (!body) return response.writeHead(404).end();
  response.writeHead(200, { 'content-type': 'text/html; charset=utf-8' })
    .end(`<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Notes</title></head><body><main>${body}</main></body></html>`);
}).listen(PORT, () => console.log(`Notes on http://localhost:${PORT}/`));
