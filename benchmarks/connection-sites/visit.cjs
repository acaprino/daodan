// The normal driver invokes this visitor only after the local app is ready.
const { run } = require('./app.cjs');
run(process.argv.slice(2), async () => {
  const response = await fetch('http://127.0.0.1:3210/visit');
  if (response.status !== 204) throw new Error('visit failed');
}).then(() => process.exit(0), () => process.exit(1));
