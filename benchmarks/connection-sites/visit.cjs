// The normal driver invokes this visitor only after the local app is ready.
const { run } = require('./app.cjs');
const http = require('node:http');
const fs = require('node:fs');
run(process.argv.slice(2), async (_, out) => {
  await new Promise((resolve, reject) => {
    http.get('http://127.0.0.1:3210/visit', res => {
      res.resume();
      if (res.statusCode !== 204) return reject(new Error('visit failed'));
      fs.writeFileSync(out + '/visited.json', 'true');
      resolve();
    }).once('error', reject);
  });
}).then(() => process.exit(0), () => process.exit(1));
