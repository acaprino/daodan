// The run's tsconfig as TypeScript could read it, in the container before scip-typescript (`typescript.py`), which
// takes a configuration with any error for none and indexes no file (0.6.2, `loadConfigFile` in its dist/src/main.js).
// TypeScript reads on: an `extends` it cannot read costs that base, an option it does not know or take costs the
// option. Each error is printed as `tsc` prints it, and the configuration without them is written in place, by the
// function behind `tsc --showConfig`, which itself stops at an error. One with no error is left as it is.
//
//     node typescript_config.js /work "$(readlink -f <scip-typescript's bin>)"
'use strict';
const fs = require('fs');
const path = require('path');

const [work, indexer] = process.argv.slice(2);
// The TypeScript scip-typescript runs on: the errors are the ones it would stop at.
const ts = require(require.resolve('typescript', { paths: [path.dirname(fs.realpathSync(indexer))] }));
const file = path.join(work, 'tsconfig.json');
const read = ts.getParsedCommandLineOfConfigFile(file, {}, { ...ts.sys, onUnRecoverableConfigFileDiagnostic() {} });
const errors = read.errors.filter(({ code }) => code !== 18003);  // no file to read: scip-typescript says it itself
if (errors.length) {
  process.stdout.write(ts.formatDiagnostics(errors, ts.createCompilerHost({})));
  const { options } = read;  // changed in place: a copy would lose `configFile`, which holds the file list
  for (const name of Object.keys(options)) if (options[name] === undefined) delete options[name];
  if (options.paths && !options.baseUrl) {  // relative to the file that states them, which is no longer extended
    for (const [name, targets] of Object.entries(options.paths)) {
      options.paths[name] = targets.map((target) => path.resolve(options.pathsBasePath, target));
    }
  }
  fs.writeFileSync(file, JSON.stringify(ts.convertToTSConfig(read, file, ts.sys)));
}
