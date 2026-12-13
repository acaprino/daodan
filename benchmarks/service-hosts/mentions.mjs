// The pre-projection baseline needs the library API. Its full CLI JSON can contain raw dependency URLs.
import { pathToFileURL } from 'node:url';
import { dirname, join } from 'node:path';

const dist = dirname(process.env.DAODAN_STACK_ANALYSER);
const { analyser, FSProvider, flatten } = await import(pathToFileURL(join(dist, 'index.js')));
await import(pathToFileURL(join(dist, 'autoload.js')));
const provider = new FSProvider({ path: process.argv[2], skipDirs: [] });
const payload = await analyser({ provider });
const sites = flatten(payload, { merge: true }).mentions.map(({ tech, host, path, line }) =>
  [tech, host, path, line]
);
console.log(JSON.stringify({ sites, rss: process.memoryUsage().rss, peakKiB: process.resourceUsage().maxRSS }));
