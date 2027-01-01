// What an indexer on Node is evaluating, from Node's own inspector (the Chrome DevTools protocol) on this machine's
// loopback: its hottest functions over ten seconds, then the parse nodes and types on its stack, three times. The
// indexer runs as published. Only names, files and lines are printed.
const [target] = await (await fetch('http://127.0.0.1:9229/json/list')).json()
const socket = new WebSocket(target.webSocketDebuggerUrl)
await new Promise((open, refused) => { socket.onopen = open; socket.onerror = refused })
setTimeout(() => process.exit(0), 90_000).unref()
let id = 0, paused
const waiting = new Map()
socket.onmessage = ({ data }) => {
  const message = JSON.parse(data)
  if (message.method === 'Debugger.paused') paused?.(message.params.callFrames)
  waiting.get(message.id)?.(message.result ?? message.error)
}
const ask = (method, params = {}) => new Promise(answer => {
  waiting.set(++id, answer)
  socket.send(JSON.stringify({ id, method, params }))
})
const after = time => new Promise(done => setTimeout(done, time))

// Runs in the indexer over the variables of one call: Pyright's or TypeScript's parse nodes among them, by file, line
// and kind, and the named types.
function nodes() {
  const out = []
  const place = value => {
    let top = value
    while (top.parent) top = top.parent
    if (top.fileName && top.getLineAndCharacterOfPosition) {
      return `${top.fileName}:${top.getLineAndCharacterOfPosition(value.pos).line + 1} kind ${value.kind}`
    }
    const lines = top.fileInfo?.lines
    let line = 0
    while (lines && line + 1 < lines.count && lines.getItemAt(line + 1).start <= value.start) line++
    return `${top.fileInfo?.filePath ?? '?'}:${line + 1} kind ${value.nodeType}`
  }
  for (const key in this) {
    let value
    try { value = this[key] } catch { continue }
    if (!value || typeof value !== 'object') continue
    try {
      if (typeof value.start === 'number' && typeof value.nodeType === 'number'
        || typeof value.pos === 'number' && typeof value.kind === 'number' && value.parent) out.push(place(value))
      else if (value.details?.fullName || value.details?.name) out.push(`type ${value.details.fullName || value.details.name}`)
      else if (value.symbol?.escapedName) out.push(`type ${value.symbol.escapedName}`)
    } catch { /* a value of another shape */ }
  }
  return out.join(' | ')
}

await ask('Profiler.enable')
await ask('Profiler.start')
await after(10_000)
const { profile } = await ask('Profiler.stop')
const at = ({ functionName, url, lineNumber, columnNumber }) =>
  `${functionName || '(anonymous)'} ${url.split('/').pop()}:${lineNumber + 1}:${columnNumber + 1}`
const names = new Map(profile.nodes.map(node => [node.id, at(node.callFrame)]))
const self = new Map()
for (const sample of profile.samples) self.set(names.get(sample), (self.get(names.get(sample)) ?? 0) + 1)
for (const [name, count] of [...self].sort((a, b) => b[1] - a[1]).slice(0, 12)) {
  console.log(`hot ${(100 * count / profile.samples.length).toFixed(1)}% ${name}`)
}
const scripts = new Map()
socket.addEventListener('message', ({ data }) => {
  const { method, params } = JSON.parse(data)
  if (method === 'Debugger.scriptParsed') scripts.set(params.scriptId, params.url)
})
await ask('Debugger.enable')
for (let turn = 1; turn <= 3; turn++) {
  const frames = new Promise(done => { paused = done })
  await ask('Debugger.pause')
  const calls = await frames
  console.log(`stack ${turn}: ${calls.length} calls`)
  let last = ''
  for (const call of calls) {
    const scope = call.scopeChain.find(({ type }) => type === 'local')
    const read = scope && await ask('Runtime.callFunctionOn',
      { objectId: scope.object.objectId, functionDeclaration: nodes.toString(), returnByValue: true })
    const words = read?.result?.value || ''
    if (words === last) continue
    last = words
    const { scriptId, lineNumber, columnNumber } = call.location
    console.log(`  ${at({ functionName: call.functionName, url: scripts.get(scriptId) ?? '', lineNumber, columnNumber })} ${words.slice(0, 500)}`)
  }
  await ask('Debugger.resume')
  await after(3_000)
}
process.exit(0)
