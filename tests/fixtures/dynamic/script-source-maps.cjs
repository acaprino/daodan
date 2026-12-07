// Appended to the recorder only for the container benchmark.
;(() => {
  if (!process.env.DYN_ROOT || !process.env.DYN_OUT) return;
  const { writeSync } = require('node:fs');
  const { Session } = require('node:inspector');
  const { getCallSites } = require('node:util');
  const session = new Session();
  const seen = new Set();

  session.connect();
  session.on('Debugger.scriptParsed', ({ params }) => {
    const { url, sourceMapURL, isModule, scriptLanguage } = params;
    let file;
    try { file = scriptLanguage !== 'WebAssembly' && relative(url); } catch { return; }
    if (!file) return;

    const map = !sourceMapURL ? 'absent' : sourceMapURL.startsWith('data:') ? 'inline' : 'external';
    const stack = getCallSites(24)
      .filter(({ functionName, scriptName }) => functionName === 'AsyncFunction' || scriptName === 'node:vm'
        || scriptName.startsWith('node:internal/modules/') || scriptName.includes('/node_modules/'))
      .slice(0, 5)
      .map(({ functionName, scriptName }) => `${functionName} ${scriptName}`.trim().slice(0, 200));
    const entry = JSON.stringify({ file, map, isModule: Boolean(isModule), stack });
    if (seen.has(entry)) return;
    seen.add(entry);
    writeSync(2, `DAODAN_SOURCE_MAP ${entry}\n`);
  });
  session.post('Debugger.enable');
})();
