# Connection points: a guide to the types

This note founds the links that join two parts of a system with no symbol in common, written to `flow-links.json` in
step 8: the `REST` link type of `daodan/core/link_types.py`, the store nodes `store:<store>/<key>` of
`flows.link_facts` (`daodan/core/flows.py`) and the Tauri command adapter of `daodan/core/link_strategies.py`. The
decision is in the ADR
[Join flow links only on a shared literal key](../adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md).
What the terms mean is in [Flows and links](../concepts/flows-and-links.md), the mechanics in
[08 · Graph assembly](../architecture/steps/08-assemble-graph.md).

**Nature of the document:** a guide, not exhaustive and not a spec. The literature on links without a common symbol
is in [`flow-reconstruction-literature.md`](flow-reconstruction-literature.md). The guide lists the ways two parts of
a system with no symbol in common connect, with the key to read and one example per side. The catalogue is material
for the link rules, not behaviour: section «What the product reads» says which part of it the code implements.

## Rule

- A connection point is a node with a type and a key. The sites of the code attach to it with a role; two
  complementary roles on the same key are joined.
- The roles are three pairs, and the list is closed: **calls / offers** (one addresses an address, the other
  answers), **writes / reads** (one leaves a datum, the other finds it later), **emits / listens** (one sends to a
  name, zero or many listen).
- The types are open: a type is a name, a pair and the shape of its key.
- The key is the resource plus the name (`mongo` + `orders`, `POST` + `/api/tasks/{}`). Only a literal or a constant
  counts: a computed key is a gap, a schema key that meets several candidates is an uncertain link.

## What the product reads

- **Routes.** `link_types.REST` joins a route reached (`rotta`) and a route declared (`offre`) by service, method and
  path schema: parameters are `{}`, and the query, the fragment and the base URL stay out of the key, except the
  literal host of a public machine. Several best candidates are an uncertain link, none a single side
  (`link_types.join`).
- **Stores.** Who writes (`scrive`) and who reads (`legge`) meet on the same node `store:<store>/<key>`. Tables,
  queues and events have no link type of their own; a store rule can declare the node's type (`database`, `coda`
  «queue», and the others of `flows.NODE_TYPES`).
- **Tauri.** `invoke` in the page is joined to its Rust command by name (`link_strategies.IpcCommandAdapter`), and a
  Tauri event to its listeners by name (`flows.link_facts`).
- **Handlers.** A rule names the function a registration belongs to with `handler` only on an `offre` or `attiva` («triggers»)
  rule; a `scrive` or `legge` rule has no such field.
- No other type of the catalogue has a link type in the product.

## Catalogue

### Calls / offers

| Type | Key | Who calls ↔ who offers | Watch out |
| --- | --- | --- | --- |
| REST | method and path schema | `fetch('/api/tasks/' + id)` ↔ `router.get('/tasks/:id', h)` | the mount prefix and the base URL live elsewhere; one handler under two versions |
| GraphQL | operation type and field | `query { order(id: 1) }` ↔ resolver `Query.order` | there is one HTTP endpoint: the route distinguishes nothing |
| gRPC, RPC | service and method | `stub.GetOrder(req)` ↔ `OrderService.GetOrder` | the client is generated: the index sees it as a symbol, the service does not |
| IPC command | name of the command or of the channel | `invoke('save')` ↔ `#[tauri::command] fn save`; `ipcRenderer.invoke('x')` ↔ `ipcMain.handle('x')` | |
| Subprocess, CLI | executable and subcommand | `subprocess.run(['tool', 'sync'])` ↔ entry point `tool sync` | the executable may be someone else's |
| Remote function or job | name of the function | `lambda.invoke(FunctionName='resize')` ↔ handler in the deployment manifest | the name lives in configuration |
| Navigation, deep link | URL schema | `<a href="/checkout">`, `app://plan/{}` ↔ route of the router, intent filter | joins site and app; there is no response |
| Webhook | method and path | external service ↔ `POST /webhooks/payments` | the caller has no code: a declared arrow; the URL is registered in an external console |
| Stored procedure | database and name | `CALL close_month()` ↔ `CREATE PROCEDURE close_month` | |

### Writes / reads

| Type | Key | Who writes ↔ who reads | Watch out |
| --- | --- | --- | --- |
| Table, collection | database and name | `INSERT INTO orders` ↔ `SELECT … FROM orders` | with an ORM the name lives in the model; the same name in two databases |
| App state | store and field | `set({ plan })` ↔ `useStore(s => s.plan)` | |
| Cache, key-value | instance and key or prefix | `redis.set('user:' + id, v)` ↔ `redis.get('user:' + id)` | keys are almost always composite: a schema; the datum expires |
| File | normalized path | `open('out/report.csv', 'w')` ↔ `read_csv('out/report.csv')` | paths relative to the working folder; same machine or same volume |
| Object storage | bucket and key or prefix | `put_object(Bucket=b, Key=k)` ↔ `get_object(Bucket=b, Key=k)` | |
| Browser storage, cookie | origin and name | `localStorage.setItem('token', t)` ↔ `getItem('token')`; `Set-Cookie: sid` ↔ `req.cookies.sid` | a cookie travels between client and server |
| Configuration, variables, flags | name | `API_URL=` in `.env` or compose ↔ `process.env.API_URL` | the writer is a file, not code; it also says which resource stands behind the other keys |
| Request context | name of the field | `req.user = u` ↔ `req.user` | inside the same process, between middleware and handler |

### Emits / listens

| Type | Key | Who emits ↔ who listens | Watch out |
| --- | --- | --- | --- |
| AMQP queue | broker, exchange, routing key | `basic_publish('orders', 'order.created', b)` ↔ `queue_bind(q, 'orders', 'order.*')` | a binding with wildcards is a schema, and may live in configuration |
| Event log | cluster and topic | `producer.send('orders', v)` ↔ `consumer.subscribe(['orders'])` | several consumer groups: each receives everything |
| Job queue | name of the job | `send_email.delay(id)` ↔ `@task def send_email` | often there is a symbol and the index already links it, as a call: it is asynchronous |
| Real-time channel | channel or name of the event | `socket.emit('typing')` ↔ `socket.on('typing', h)` | two directions on the same connection |
| In-process event | emitter and name | `bus.emit('saved')` ↔ `bus.on('saved', h)` | |
| Push notification | topic or message type | `messaging.send({ topic })` ↔ handler in the app | goes through an external service |
| Change of a datum | database and table | write of the table ↔ trigger, change stream, listener | the emitter is a write: the point is the same as the store |
| Schedule | name of the job | cron, scheduler ↔ scheduled function | the emitter is time: it is an entry point |
| Lifecycle hook | name of the hook | framework or tool ↔ `beforeSave`, `postinstall`, `pre-commit` | the emitter has no code in the project |

## Outside the three pairs

- **Build-time contracts:** shared schemas, generated clients, common packages. They are dependencies between units,
  in the module graph.
- **Infrastructure:** service names in compose, DNS, proxies, volumes. It is not a role: it says which resource
  stands behind a key.

## What a link does not prove

1. Same key is not same moment: writes / reads says «same information», not that the copy is up to date.
2. Who emits does not know who listens: zero listeners is legitimate, and a single side is explained, not corrected.
3. A node everyone touches (log, configuration) connects without informing: it is counted apart.

## When a type enters the product

With a real case in `benchmarks/`, expectations written before the code, in which the type joins islands that
otherwise stay apart and explains its single sides.
