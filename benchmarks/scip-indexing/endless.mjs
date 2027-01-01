// Where scip-python spends its time on a project it does not finish: what it is evaluating, in which file and line.
//
//     node endless.mjs <scip-python's index.js> <project> <seconds to wait> [<extra argument> ...]
//
// Node's own inspector (the Chrome DevTools protocol) answers, so scip-python runs as published. Past the seconds it is
// profiled for ten more, stopped three times to read the parse nodes on its stack, then killed. Only names, files and
// lines are printed.
import { spawn } from 'node:child_process'
import { rmSync } from 'node:fs'
import { resolve } from 'node:path'

const [scip, project, seconds, ...extra] = process.argv.slice(2)
const index = resolve(project, '..', 'index.scip')
rmSync(index, { force: true })
const started = Date.now()
const said = () => `${((Date.now() - started) / 1000).toFixed(0)}s`
const child = spawn(process.execPath, ['--inspect=127.0.0.1:0', scip, 'index', '.', '--project-name', 'p',
  '--project-version', '_', '--output', index, ...extra], { cwd: project, stdio: ['ignore', 'pipe', 'pipe'] })
let printed = '', address
const ended = new Promise(done => child.on('exit', (code, signal) => done(signal ?? code)))
const listening = new Promise(done => child.stderr.on('data', data => {
  printed += data
  address ??= /ws:\/\/\S+/.exec(printed)?.[0]
  if (address) done(address)
}))
child.stdout.on('data', data => { printed += data })

// Runs in scip-python over the variables of one call: the parse nodes among them, by file, line and kind.
function nodes() {
  const out = []
  for (const key in this) {
    let value
    try { value = this[key] } catch { continue }
    if (!value || typeof value !== 'object') continue
    if (typeof value.nodeType === 'number' && typeof value.start === 'number') {
      let top = value
      while (top.parent) top = top.parent
      const lines = top.fileInfo?.lines
      let line = 0
      while (lines && line + 1 < lines.count && lines.getItemAt(line + 1).start <= value.start) line++
      const name = value.name?.value ?? value.value
      out.push(`${top.fileInfo?.filePath ?? '?'}:${line + 1} node ${value.nodeType}${typeof name === 'string' ? ' ' + name : ''}`)
    } else if (value.details?.fullName || value.details?.name) {
      out.push(`type ${value.details.fullName || value.details.name}`)
    }
  }
  return out.join(' | ')
}

async function look(url) {
  const socket = new WebSocket(url)
  await new Promise((open, refused) => { socket.onopen = open; socket.onerror = refused })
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
  await ask('Profiler.enable')
  await ask('Profiler.start')
  await new Promise(done => setTimeout(done, 10_000))
  const { profile } = await ask('Profiler.stop')
  const self = new Map()
  const names = new Map(profile.nodes.map(node => [node.id, `${node.callFrame.functionName || '(anonymous)'} ${node.callFrame.url.split('/').pop()}:${node.callFrame.lineNumber + 1}:${node.callFrame.columnNumber + 1}`]))
  for (const sample of profile.samples) self.set(names.get(sample), (self.get(names.get(sample)) ?? 0) + 1)
  for (const [name, count] of [...self].sort((a, b) => b[1] - a[1]).slice(0, 12)) {
    console.log(`  HOT ${(100 * count / profile.samples.length).toFixed(1)}% ${name}`)
  }
  await ask('Debugger.enable')
  for (let turn = 0; turn < 3; turn++) {
    const frames = new Promise(done => { paused = done })
    await ask('Debugger.pause')
    const calls = await frames
    console.log(`  STACK ${turn + 1}, ${calls.length} calls`)
    let last = ''
    for (const call of calls) {
      const scope = call.scopeChain.find(({ type }) => type === 'local')
      const read = scope && await ask('Runtime.callFunctionOn',
        { objectId: scope.object.objectId, functionDeclaration: nodes.toString(), returnByValue: true })
      const words = read?.result?.value || ''
      if (words && words !== last) console.log(`    ${call.functionName || '(anonymous)'}: ${words.slice(0, 400)}`)
      last = words || last
    }
    await ask('Debugger.resume')
    await new Promise(done => setTimeout(done, 4_000))
  }
  socket.close()
}

const url = await listening
const outcome = await Promise.race([ended, new Promise(done => setTimeout(() => done('still running'), seconds * 1000))])
console.log(`${project.split('/').pop()} ${outcome === 0 ? 'ended' : outcome} after ${said()}`, extra.join(' '))
if (outcome === 'still running') {
  await Promise.race([look(url).catch(error => console.log('  LOOK', String(error))), new Promise(done => setTimeout(done, 60_000))])
  child.kill('SIGKILL')
}
if (outcome !== 0) console.log(printed.split('\n').slice(-6).map(line => `  SAID ${line.slice(0, 300)}`).join('\n'))
process.exit(0)
