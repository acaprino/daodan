// The server of the tests in a browser: the built pages and the layout's worker as they are packaged, and what the routes answer. `mode`
// is what it does next, so that a test can make a route fail or wait.
import { readFile } from 'node:fs/promises';

const assets = new URL('../../daodan/assets/', import.meta.url);
export const envelope = JSON.parse(await readFile(new URL('./fixture.json', import.meta.url)));
// The plan of the run, as the server gives it (`plan.json`, under way), and the same plan once every step is done.
export const plan = JSON.parse(await readFile(new URL('./plan.json', import.meta.url)));
export const planDone = { ...plan, steps: plan.steps.map(step => ({ ...step, state: 'done',
    ...(step.id === 'check_dependencies' ? { security: { state: 'partial', checked: 12, findings: 1, possible: 0, releases: 1,
      alerts: [{ ecosystem: 'npm', name: 'lib-ciao', version: '20.1.7', id: 'MAL-test', malware: true }] } } : {}) })),
  actions: plan.actions.map(action => ({ ...action, state: 'done', hosts: undefined, cause: undefined, remedy: undefined })) };
// What the fixture lacks for the details: evidence as the server writes it, and lists longer than what is in sight at first.
const parts = Array.from({ length: 9 }, (_, n) => `web/part${n}.tsx`);
const REACT_PROJECT = {
  mark: 'react', name: 'React', category: 'framework',
  evidence: [{ path: 'web/checkout.tsx' }, ...parts.map(path => ({ path }))],
};
const LOGO = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><circle cx="8" cy="8" r="8" fill="#38a"/></svg>';
export const marksAsked = [];
export const viewRequests = [];
export const graphRequests = [];
export const visualJsonRequests = [];
export const sourceRequests = [];
envelope.flows.push({ ...envelope.flows[1], ref: 'flow:lungo', label: 'Flusso lungo', complete: true, gaps: [], steps: Array(43).fill(envelope.flows[1].steps[0]) });

// What the fixture server does next, so that a test can make a route fail or wait.
export const engineRequests = [], askRequests = [], stopAskRequests = [], checkRequests = [], selectRequests = [], markRequests = [], commandRequests = [], hostRequests = [], releaseRequests = [];
export const mode = { graphStatus: 200, premapStatus: 200, premapDelay: 0, linkStatus: 200, checkDelay: 0, selectRefused: '', exportBroken: false, exportDelay: 0, exportBusy: 0, layoutLost: false, pathsBroken: false, pathsClassified: false, marks: false, bigGroup: false, appFlows: false, profiles: false, renamedNode: null, mapRenamed: null, egress: [], findings: { findings: [], gaps: [] }, changesCause: null };
// What a review keeps, and two commits compared, as `ui_findings` and `commit_changes.py` answer them.
export const REVIEW = { findings: [
  { file: 'src/main.ts', line: 3, severity: 'Critical', title: 'Il pagamento si ripete se la risposta si perde', premise: 'charge() non porta una chiave di idempotenza.',
    trigger: 'La rete cade dopo che il servizio ha incassato.', evidence: 'store.save riceve l’ordine senza chiave.', example: 'Il cliente preme due volte e paga due volte.',
    fix: 'Passa l’id dell’ordine come chiave di idempotenza.', confidence: 'alta', request: 1 },
  { file: 'src/lib/util.ts', line: 8, severity: 'Medium', title: 'Il totale arrotonda ogni riga', premise: 'La somma perde i centesimi.', request: 1 },
  { severity: 'Low', title: 'Manca una prova del rimborso parziale', request: 1 }], gaps: ['server/orders.ts non letto'] };
const patch = (from, to) => `@@ -1,4 +1,5 @@\n export function charge(order: Order) {\n-  ${from}\n+  ${to}\n+  audit(order.id);\n }\n `;
const bases = [{ commit: '0'.repeat(40), kind: 'parent', committed_at: null }, { commit: 'b'.repeat(40), kind: 'analysed', committed_at: '2026-12-01T10:00:00+00:00' }];
const changesOf = base => ({ commit: '1'.repeat(40), base: base ?? bases[0].commit, bases, total: 5, cause: mode.changesCause, files: mode.changesCause ? [] : [
  { path: 'src/main.ts', status: 'modified', patch: patch('return store.save(order);', 'await store.save(order);') },
  { path: 'src/lib/util.ts', status: 'renamed', old_path: 'src/util.ts', patch: patch('return total;', 'return round(total);') },
  { path: 'src/new.ts', status: 'added', patch: '@@ -0,0 +1,2 @@\n+export const VAT = 0.22;\n+export const CURRENCY = \'EUR\';' },
  { path: 'src/old.ts', status: 'deleted', patch: '@@ -1 +0,0 @@\n-export const VAT = 0.2;' },
  { path: 'package-lock.json', status: 'modified', patch: '', omitted: 'size' }] });
export const run = { repository: { owner: 'demo', name: 'shop' }, branch: 'main', commit: '1'.repeat(40), run_id: 'demo' };
const passive = { coverage: 'complete', counts: { Medium: 1 }, alert_without_entry: 0 };
const alerts = [{ name: 'Anti-clickjacking Header', rule: '10020-1', method: 'GET', risk: 'Medium', url: '/' }];
export const groups = ['Client', 'Server'].map(name => ({
  ...(name === 'Server' && { passive, alerts }),
  id: name, name, mark: null, kind: 'directory', files: Array.from({ length: name === 'Server' ? 6 : 1 }, (_, n) => `${name}/file${n}.ts`), location: 'internal', status: 'confirmed', group: null, evidence: [],
  ...(name === 'Client' && { projects: [{ mark: 'react', name: 'React', category: 'framework', evidence: [{ path: 'package.json', line: 12 }] }], other_dependencies: 3 }),
}));
export const graph = { grouping: 'directories', nodes: groups, open: [], edges: ['confirmed', 'observed', 'uncertain'].map(status => ({
    source: 'Client', target: 'Server', counts: { calls: 1 }, status,
    evidence: status === 'observed' ? [{ path: 'Client/file0.ts', line: 3, target: 'Server/file1.ts', kind: 'calls', key: 'save' }] : [],
  })).concat({source: 'Client', target: 'Server', counts: { calls: 1 }, status: 'observed', conflict: true, evidence: []}),
  gaps: [], files: 2, levels: ['codice'], meta: {}, unassigned: { count: 0 } };
export const errors = [];  // what the pages threw

// Server view fixture for `/api/view` and `/api/flow` matching `app_view.view` / `app_view.flow`.
const MAP_TOP_NODES = [
  {
    id: 'component:web', name: 'web', kind: 'component', species: 'modulo', responsibility: 'Schermate del negozio',
    files: ['web/checkout.tsx', 'web/api.ts', 'shared/money.ts'], location: 'internal', status: 'confirmed', provenance: 'declared',
    group: null, projects: [REACT_PROJECT], evidence: parts.map((path, n) => ({ path, line: n + 1 })),
  },
  {
    id: 'component:server', name: 'server', kind: 'component', species: 'modulo', responsibility: 'Servizio shop',
    passive, alerts,
    files: ['server/routes.ts', 'server/auth.ts', 'server/payments.ts', 'server/jobs.ts', 'shared/money.ts'], location: 'internal',
    status: 'confirmed', provenance: 'declared', group: null, evidence: [{ path: 'codebase-modules.json' }],
  },
  {
    id: 'store:db/orders', name: 'db/orders', kind: 'store', species: 'database', node_type: 'database',
    files: [], location: 'internal', status: 'confirmed', group: null, evidence: [{ path: 'server/payments.ts', line: 20 }],
  },
  {
    id: 'store:queue/receipts', name: 'queue/receipts', kind: 'store', species: 'coda', node_type: 'coda',
    files: [], location: 'internal', status: 'confirmed', group: null, evidence: [{ path: 'server/payments.ts', line: 34 }],
  },
  {
    id: 'external:card payment provider', name: 'card payment provider', kind: 'external', species: 'servizio o API',
    node_type: 'servizio o API', mark: 'stripe', files: [], location: 'external', status: 'confirmed', group: null,
    evidence: [{ path: 'server/payments.ts' }],
  },
  {
    id: 'external:api gateway', name: 'API gateway', kind: 'external', species: 'gateway', node_type: 'gateway',
    mark: 'gone', files: [], location: 'external', status: 'incomplete', group: null, evidence: [],
  },
  {
    id: 'external:customer', name: 'Cliente', kind: 'external', species: 'attore', node_type: 'attore',
    files: [], location: 'external', status: 'confirmed', group: null, evidence: [{ path: 'codebase-modules.json' }],
  },
  {
    id: 'external:pos terminal', name: 'Terminale POS', kind: 'external', species: 'dispositivo', node_type: 'dispositivo',
    files: [], location: 'external', status: 'confirmed', group: null, evidence: [{ path: 'codebase-modules.json' }],
  },
];

const MAP_GAPS = [
  { refs: ['file:shared/money.ts', 'component:web', 'component:server'], reason: 'shared_member' },
  { refs: ['external:api gateway'], reason: 'esterno senza evidenza risolta' },
];

const SPECIES_NATURES = {
  attore: ['persone'], applicazione: ['persone'], schermata: ['persone'],
  'servizio o API': ['logico'], gateway: ['logico'], funzionalità: ['logico'], autenticazione: ['logico'], altro: ['logico'],
  entità: ['dati'], store: ['dati'],
  modulo: ['codice'], cartella: ['codice'], file: ['codice'], simbolo: ['codice'], tecnologia: ['codice'],
  database: ['fisico'], coda: ['fisico'], filesystem: ['fisico'], dispositivo: ['fisico'], container: ['fisico'], rete: ['fisico'],
};
function nodeNatures(node) {
  const base = SPECIES_NATURES[node.species] ?? (node.location === 'external' ? ['logico'] : ['codice']);
  const set = new Set(base);
  if (node.location === 'external' && (node.species === 'servizio o API' || node.species === 'gateway')) set.add('fisico');
  return [...set];
}
function applyNatureFilter(nodes, open, edges, natures, mode) {
  if (!natures || !natures.length) return { nodes, open, edges };
  const asked = new Set(natures);
  const own = new Map(nodes.map(n => [n.id, new Set(nodeNatures(n))]));
  const heldCount = node => (node.kind === 'file' ? 0 : (node.files ?? []).length);
  const lit = new Map(nodes.map(n => [n.id, asked.has('codice') ? heldCount(n) : 0]));
  const absent = natures.filter(nature => !nodes.some(n => own.get(n.id).has(nature) || (nature === 'codice' && heldCount(n) > 0)));
  const admitted = new Set(nodes.filter(n => [...own.get(n.id)].some(it => asked.has(it)) || lit.get(n.id) > 0).map(n => n.id));
  const nextNodes = nodes
    .filter(n => mode === 'highlight' || admitted.has(n.id))
    .map(n => ({ ...n, ...(lit.get(n.id) > 0 ? { lit: lit.get(n.id) } : {}), ...(admitted.has(n.id) ? {} : { dim: true }) }));
  if (mode === 'highlight') return { nodes: nextNodes, open, edges, natures, mode, absent };
  const visible = new Set([...admitted, ...open.map(g => g.id)]);
  const kept = edges.filter(e => visible.has(e.source) && visible.has(e.target));
  const out = new Map();
  for (const edge of edges) {
    if (visible.has(edge.source) && visible.has(edge.target)) continue;
    const list = out.get(edge.source) ?? [];
    list.push(edge);
    out.set(edge.source, list);
  }
  const seenVia = new Set();
  for (const start of visible) {
    const queue = (out.get(start) ?? []).filter(e => !visible.has(e.target)).map(e => ({ at: e.target, through: [e.target], steps: [e] }));
    while (queue.length) {
      const { at, through, steps } = queue.shift();
      for (const next of out.get(at) ?? []) {
        if (next.target === start || through.includes(next.target)) continue;
        if (visible.has(next.target)) {
          const id = `${start}->${next.target} via`;
          if (seenVia.has(id)) continue;
          seenVia.add(id);
          const parts = [...steps, next];
          const counts = {};
          for (const part of parts) for (const [k, v] of Object.entries(part.counts)) counts[k] = (counts[k] ?? 0) + v;
          kept.push({
            id, source: start, target: next.target, counts, status: parts.some(p => p.status === 'incomplete') ? 'incomplete' : 'confirmed',
            evidence: parts.flatMap(p => p.evidence ?? []), through, steps: parts,
          });
        } else {
          queue.push({ at: next.target, through: [...through, next.target], steps: [...steps, next] });
        }
      }
    }
  }
  return { nodes: nextNodes, open, edges: kept, natures, mode, absent };
}

const BLOCK = 300;
const bigFiles = (prefix, count = 432) =>
  Array.from({ length: count }, (_, n) => `${prefix}/file${String(n + 1).padStart(3, '0')}.ts`);

function orphanBlock(open) {
  const opened = new Set(open);
  return open.find(id => id.startsWith('more:') && !opened.has(id.slice(5, id.lastIndexOf('#')))) ?? null;
}

function blockChildren(groupId, files, openSet) {
  const all = files.map(path => ({
    id: `file:${path}`, name: path.split('/').at(-1), kind: 'file', species: 'file',
    files: [path], location: 'internal', status: 'confirmed', group: groupId, evidence: [],
  }));
  if (all.length <= BLOCK || openSet.has(`more:${groupId}#1`)) return all;
  const left = all.slice(BLOCK);
  return [
    ...all.slice(0, BLOCK),
    {
      id: `more:${groupId}#1`, name: `altri ${left.length}`, kind: 'more', species: 'gruppo',
      files: left.map(item => item.files[0]), location: 'internal', status: 'confirmed', group: groupId, evidence: [],
    },
  ];
}

const FIXTURE_PROFILES = ['kubernetes-manifests', 'ledgermonolith'];

function mapView(openIds, runParam, natures = null, filterMode = 'highlight', profile = null) {
  const opened = new Set(openIds);
  const open = [];
  let nodes = [...MAP_TOP_NODES];
  const edges = [
    { id: 'e:web->server', source: 'component:web', target: 'component:server', counts: { imports: 1 }, status: 'confirmed', evidence: [{ path: 'web/api.ts', line: 15 }] },
    { id: 'e:web->gw', source: 'component:web', target: 'external:api gateway', counts: { uses: 1 }, status: 'incomplete', evidence: [{ path: 'web/api.ts', line: 8 }] },
    { id: 'e:server->stripe', source: 'component:server', target: 'external:card payment provider', counts: { uses: 1 }, status: 'confirmed', evidence: [{ path: 'server/payments.ts', line: 22 }] },
    { id: 'e:customer->web', source: 'external:customer', target: 'component:web', counts: { uses: 1 }, status: 'confirmed', evidence: [{ path: 'web/checkout.tsx', line: 12 }] },
    { id: 'e:pos->server', source: 'external:pos terminal', target: 'component:server', counts: { uses: 1 }, status: 'confirmed', evidence: [] },
    { id: 'e:server->orders', source: 'component:server', target: 'store:db/orders', counts: { reads: 1 }, status: 'observed', evidence: [] },
    { id: 'e:server->receipts', source: 'component:server', target: 'store:queue/receipts', counts: { writes: 1 }, status: 'confirmed', evidence: [] },
    ...(mode.profiles ? [
      { id: 'e:server->stripe @kubernetes-manifests', source: 'component:server', target: 'external:card payment provider', counts: { calls: 1 }, status: 'declared', profile: 'kubernetes-manifests', condition: 'BALANCES_API_ADDR=balancereader:8080', evidence: [{ path: 'server/payments.ts', line: 22 }, { path: 'kubernetes-manifests/config.yaml', line: 28 }] },
      { id: 'e:server->orders @ledgermonolith', source: 'component:server', target: 'store:db/orders', counts: { reads: 1 }, status: 'declared', profile: 'ledgermonolith', condition: 'BALANCES_API_ADDR=ledgermonolith:8080', evidence: [{ path: 'server/payments.ts', line: 22 }, { path: 'src/ledgermonolith/config.yaml', line: 31 }] },
    ] : []),
  ];
  if (opened.has('component:web')) {
    nodes = nodes.filter(n => n.id !== 'component:web');
    open.push({ id: 'component:web', name: 'web', kind: 'component', species: 'modulo', parent: null, projects: [REACT_PROJECT] });
    const webFiles = [
      { id: 'file:web/checkout.tsx', name: 'checkout.tsx', kind: 'file', species: 'file', files: ['web/checkout.tsx'], location: 'internal', status: 'confirmed', group: 'component:web', evidence: [] },
      { id: 'file:web/api.ts', name: 'api.ts', kind: 'file', species: 'file', files: ['web/api.ts'], location: 'internal', status: 'confirmed', group: 'component:web', evidence: [] },
      { id: 'file:shared/money.ts', name: 'money.ts', kind: 'file', species: 'file', files: ['shared/money.ts'], location: 'internal', status: 'confirmed', group: 'component:web', evidence: [] },
    ];
    if (opened.has('file:web/checkout.tsx')) {
      open.push({ id: 'file:web/checkout.tsx', name: 'checkout.tsx', kind: 'file', species: 'file', parent: 'component:web' });
      nodes.push(
        { id: 'symbol:web/checkout.tsx::pay', name: 'pay', kind: 'symbol', species: 'simbolo', files: ['web/checkout.tsx'], lines: [11, 15], location: 'internal', status: 'confirmed', group: 'file:web/checkout.tsx', evidence: [] },
        ...webFiles.filter(f => f.id !== 'file:web/checkout.tsx'),
      );
    } else {
      nodes.push(...webFiles);
    }
    edges.push(
      { id: 'e:checkout->api', source: opened.has('file:web/checkout.tsx') ? 'symbol:web/checkout.tsx::pay' : 'file:web/checkout.tsx', target: 'file:web/api.ts', counts: { calls: 1 }, status: 'confirmed', evidence: [] },
      { id: 'e:api->server', source: 'file:web/api.ts', target: 'component:server', counts: { calls: 1 }, status: 'confirmed', evidence: [] },
    );
  }
  if (opened.has('component:server')) {
    nodes = nodes.filter(n => n.id !== 'component:server');
    open.push({ id: 'component:server', name: 'server', kind: 'component', species: 'modulo', parent: null });
    if (mode.bigGroup) {
      nodes.push(...blockChildren('component:server', bigFiles('server'), opened));
    } else {
      nodes.push(
        { id: 'file:server/routes.ts', name: 'routes.ts', kind: 'file', species: 'file', files: ['server/routes.ts'], location: 'internal', status: 'confirmed', group: 'component:server', evidence: [] },
        { id: 'file:server/auth.ts', name: 'auth.ts', kind: 'file', species: 'file', files: ['server/auth.ts'], location: 'internal', status: 'confirmed', group: 'component:server', evidence: [] },
        { id: 'file:server/payments.ts', name: 'payments.ts', kind: 'file', species: 'file', files: ['server/payments.ts'], location: 'internal', status: 'confirmed', group: 'component:server', evidence: [] },
        { id: 'file:server/jobs.ts', name: 'jobs.ts', kind: 'file', species: 'file', files: ['server/jobs.ts'], location: 'internal', status: 'confirmed', group: 'component:server', evidence: [] },
      );
    }
  }
  if (mode.mapRenamed) {
    nodes = nodes.map(n => (n.id === 'component:server'
      ? { ...n, name: mode.mapRenamed.manual, analysis_name: mode.mapRenamed.original, manual: true }
      : n));
    for (let i = 0; i < open.length; i++) {
      if (open[i].id === 'component:server') {
        open[i] = { ...open[i], name: mode.mapRenamed.manual, analysis_name: mode.mapRenamed.original };
      }
    }
  }
  const activeEdges = profile ? edges.filter(edge => !edge.profile || edge.profile === profile) : edges;
  const filtered = applyNatureFilter(nodes, open, activeEdges, natures, filterMode);
  return {
    levels: ['codice', 'fisico'],
    grouping: 'modules',
    ...(mode.profiles ? { profiles: FIXTURE_PROFILES, ...(profile ? { profile } : {}) } : {}),
    ...filtered,
    files: 7,
    unassigned: { count: 0 },
    gaps: MAP_GAPS,
    meta: { project_root: 'shop', run_id: runParam || 'fixture', target: '.' },
  };
}

function mapFlowsList(profile = null) {
  return {
    ...(mode.profiles ? { profiles: FIXTURE_PROFILES, ...(profile ? { profile } : {}) } : {}),
    flows: envelope.flows.map((flow, idx) => ({
      ref: flow.ref,
      name: flow.label || flow.entry.split('::').at(-1) || flow.entry,
      entry: flow.entry,
      entry_kind: flow.entry_kind,
      complete: flow.complete,
      steps: mode.profiles && idx === 0 ? flow.steps.length + (profile ? 1 : 2) : flow.steps.length,
      ...(mode.profiles && idx === 0 ? {
        divergences: 1,
        variants: FIXTURE_PROFILES.map(name => ({ name, profile: name })),
      } : {}),
    })),
  };
}

function mapFlowDetail(id, openIds, profile = null) {
  const found = envelope.flows.find(item => item.ref === id);
  if (!found) return null;
  const opened = new Set(openIds);
  const view = mapView(openIds, '', null, 'highlight', profile);
  const seen = ref => {
    if (ref.startsWith('symbol:web/checkout.tsx::')) {
      return opened.has('file:web/checkout.tsx') ? ref : opened.has('component:web') ? 'file:web/checkout.tsx' : 'component:web';
    }
    if (ref.startsWith('symbol:web/')) {
      return opened.has('component:web') ? `file:${ref.slice('symbol:'.length).split('::')[0]}` : 'component:web';
    }
    if (ref.startsWith('symbol:server/')) {
      return opened.has('component:server') ? `file:${ref.slice('symbol:'.length).split('::')[0]}` : 'component:server';
    }
    return ref;
  };
  const edgeOf = (src, tgt) => {
    if (src === tgt) return { edge: null, edge_reason: 'interno al gruppo chiuso' };
    const matched = view.edges.find(item => item.source === src && item.target === tgt);
    return matched ? { edge: matched.id } : { edge: null, edge_reason: 'nessuna freccia nella vista tra questi estremi' };
  };
  const reconcile = found.ref === 'flow:symbol:server/jobs.ts::nightlyReconcile';
  const withProfiles = mode.profiles && found === envelope.flows[0];
  const baseSteps = found.steps.map((step, index) => {
    const source = seen(step.source);
    const target = seen(step.target);
    return {
      n: index + 1,
      parent: index === 0 ? null : index,
      source,
      target,
      ...edgeOf(source, target),
      relation: step,
      proof: step.site ? [{ path: step.site.split(':')[0], line: Number(step.site.split(':')[1]) || undefined }] : [],
    };
  });
  const profileSteps = withProfiles ? [
    {
      n: baseSteps.length + 1, parent: baseSteps.length, source: seen('symbol:server/payments.ts::charge'), target: 'external:card payment provider',
      edge: 'e:server->stripe @kubernetes-manifests', profile: 'kubernetes-manifests', condition: 'BALANCES_API_ADDR=balancereader:8080',
      relation: { source: 'symbol:server/payments.ts::charge', target: 'external:card payment provider', type: 'chiama', origin: 'dichiarato', confidence: 'declared', site: 'server/payments.ts:22', profile: 'kubernetes-manifests', condition: 'BALANCES_API_ADDR=balancereader:8080' },
      proof: [{ path: 'server/payments.ts', line: 22 }, { path: 'kubernetes-manifests/config.yaml', line: 28 }],
    },
    {
      n: baseSteps.length + 2, parent: baseSteps.length, source: seen('symbol:server/payments.ts::charge'), target: 'store:db/orders',
      edge: 'e:server->orders @ledgermonolith', profile: 'ledgermonolith', condition: 'BALANCES_API_ADDR=ledgermonolith:8080',
      relation: { source: 'symbol:server/payments.ts::charge', target: 'store:db/orders', type: 'legge', origin: 'dichiarato', confidence: 'declared', site: 'server/payments.ts:22', profile: 'ledgermonolith', condition: 'BALANCES_API_ADDR=ledgermonolith:8080' },
      proof: [{ path: 'server/payments.ts', line: 22 }, { path: 'src/ledgermonolith/config.yaml', line: 31 }],
    },
  ].filter(step => !profile || step.profile === profile) : [];
  const steps = [...baseSteps, ...profileSteps].map((step, index) => ({ ...step, n: index + 1 }));
  // One flow whose succession was read: its first step leads to the second only when an order is unpaid.
  if (reconcile) {
    steps[0].next = [{ to: 2, when: 'the order is unpaid', site: 'server/jobs.ts:7' }];
    steps[1].next = [];
  }
  return {
    flow: found.ref,
    entry: seen(found.entry),
    complete: found.complete,
    ...(withProfiles ? {
      ...(profile ? { profile } : {}),
      variants: FIXTURE_PROFILES.map(name => ({ name, profile: name })),
      divergences: [{
        node: 'symbol:server/payments.ts::charge',
        shown_node: seen('symbol:server/payments.ts::charge'),
        site: 'server/payments.ts:22',
        branches: [
          { profile: 'kubernetes-manifests', target: 'external:card payment provider', shown_target: 'external:card payment provider', code_site: 'server/payments.ts:22', config_site: 'kubernetes-manifests/config.yaml:28', condition: 'BALANCES_API_ADDR=balancereader:8080', grade: 'declared' },
          { profile: 'ledgermonolith', target: 'store:db/orders', shown_target: 'store:db/orders', code_site: 'server/payments.ts:22', config_site: 'src/ledgermonolith/config.yaml:31', condition: 'BALANCES_API_ADDR=ledgermonolith:8080', grade: 'declared' },
        ],
      }],
    } : {}),
    steps,
    groups: reconcile ? [{
      id: 'component:server', name: 'Pagamenti',
      entries: [{ step: 1, end: 'symbol:pay/a.py::charge' }],
      exits: [{ step: 2, end: 'symbol:pay/b.py::record' }],
    }] : [],
    to_prove: reconcile ? [{
      group: 'component:server', from: 'component:server', to: 'store:db/orders',
      enters: ['symbol:pay/a.py::charge'], leaves: ['symbol:pay/b.py::record'],
      reason: 'nessun arco interno collega entrata e uscita',
    }] : [],
    gaps: found.gaps ?? [],
  };
}

export const respond = async route => {
  const url = new URL(route.request().url()), path = url.pathname;
  if (path === '/api/app/paths') {
    if (mode.pathsBroken) return route.fulfill({ status: 500, json: { error: 'percorsi non letti' } });
    const offset = Number(url.searchParams.get('offset'));
    const card = { card_id: 'save', handler: 'ui.ts::save', kind: 'azione', site: 'ui.ts:4',
      event: 'onClick', label: 'Salva ordine' };
    if (url.searchParams.get('effects') === '1') return route.fulfill({ json: {
      offset, count: 2, writes: 3, reached: 1, without_entry: 2, next_offset: offset ? null : 1,
      effects: [{ n: offset + 1, writer: 'store.py::write', site: 'store.py:5',
        effect: offset ? 'store:audit' : 'store:registro', reason: 'Nessun ingresso raggiunge il gestore',
        stopped_at: 'ui.ts:8' }] } });
    if (!mode.pathsClassified) return route.fulfill({ json: { cards: [], count: 0, offset, next_offset: null } });
    if (!url.searchParams.has('id')) return route.fulfill({ json: { offset, count: 2, next_offset: offset ? null : 1,
      cards: [offset ? { ...card, card_id: 'cancel', label: 'Annulla ordine' } : card] } });
    const steps = [{ n: 1, type: 'scrive', from: card.handler, to: 'store:ordini', site: 'ui.ts:6',
      end: 'effetto', origin: 'dedotto' }, { n: 2, type: 'chiama', from: card.handler, to: 'ui.ts::notify',
      site: 'ui.ts:8', end: 'lacuna', conflict: true, reason: 'Destinazione non provata' }];
    return route.fulfill({ json: { card, steps: [steps[offset]], offset, count: 2, next_offset: offset ? null : 1 } });
  }
  if (path === '/api/app/engine') {
    engineRequests.push(JSON.parse(route.request().postData() ?? '{}'));
    return route.fulfill({ json: { engine: 'remote', engines: ['remote', 'claude_code', 'codex'], protocol: 'openai-chat', protocols: ['openai-chat', 'openai-responses', 'anthropic'], api_key: 'unset', base_url: 'https://api.test/v1', model: 'm' } });
  }
  if (path === '/api/app/engine/harnesses') {
    return route.fulfill({ json: { available: true, vago: '/tools/vago', installations: [], error: null } });
  }
  if (path === '/api/app/engine/models') {
    return route.fulfill({ json: { ok: true, harness: 'remote', source: 'endpoint', note: null, models: [], error: null } });
  }
  if (path === '/api/app/mark') {
    markRequests.push(url.search);
    return route.fulfill(mode.marks ? { contentType: 'image/svg+xml', body: LOGO }
      : { status: 404, json: { error: 'nessun logo' } });
  }
  // A command set is kept as the person's; the answer is the whole state, as the server's is.
  if (path === '/api/app/command') {
    const body = route.request().postDataJSON();
    commandRequests.push(body);
    const kept = body.action === 'set' ? [{ ...body.command, by: 'user', grade: 'confermato' }] : [];
    return route.fulfill({ json: { ...fresh, commands: kept } });
  }
  // A file of a start is kept, or forgotten: the plan that comes back says which files the person supplied.
  if (path.startsWith('/api/app/start-file')) {
    const saved = !path.endsWith('/remove'), held = JSON.parse(JSON.stringify(fresh));
    for (const { alternatives = [] } of held.run.plan.actions) for (const { files = [] } of alternatives) for (const file of files) file.saved = saved;
    return route.fulfill({ json: held });
  }
  if (path === '/api/app/foresee') {  // a start whose port nobody says is the one doubt
    const doubt = { kind: 'process_port', state: 'to_verify', about: 'port', settled_by: 'process_listener' };
    const starts = route.request().postDataJSON().choices.filter(({ kind }) => kind === 'starts');
    return route.fulfill({ json: { starts: starts.map(({ root, port, declared_in }) => (port || declared_in.endsWith('.start')
      ? { root, state: 'ready', reasons: [] } : { root, state: 'to_verify', reasons: [doubt] })) } });
  }
  if (path === '/api/app/security') {
    const findings = Array.from({ length: 20 }, (_, index) => ({
      ecosystem: 'npm', name: 'lib-ciao', version: '20.1.7', id: 'MAL-test-' + index, malware: true,
      sources: {}, kev: {}, epss: {}, evidence: [{ kind: 'locked', path: 'web/package-lock.json' }],
    }));
    return route.fulfill({ json: { run_id: 'demo', state: 'partial', checked: 1, findings, unresolved: [], releases: [],
      coverage: { total: 2, checked: 1, uncertain: 0, unsupported: 1, incomplete: 0, affected: 1, malware: 1 },
      components: [{ ecosystem: 'vcpkg', category: 'native', name: 'fmt', version: '10.1.1#2', state: 'unsupported_ecosystem',
        evidence: [{ kind: 'resolved', path: 'cpp/vcpkg.json', direct: false }] },
        { ecosystem: 'npm', category: 'package', name: 'lib-ciao', version: '20.1.7', state: 'checked', affected: true,
          malware: true, evidence: [{ kind: 'locked', path: 'web/package-lock.json' }] }],
      gaps: { unsupported_ecosystem: 1 }, tags: [{ name: 'lib-ciao', tag: 'latest', installed_version: '20.1.7',
        version: '20.1.8', root: 'web', findings: [] }] } });
  }
  if (path === '/api/app/entries') return route.fulfill({ json: { entries: [
    { kind: 'rotta', name: '/orders', method: 'POST', site: 'server/orders.ts:12', handler: 'save' }, { kind: 'comando', name: 'build', method: '', site: 'package.json', handler: '' }] } });
  if (path === '/api/app/unlinked') return route.fulfill({ json: { count: 1, gaps: [{ site: 'web/api.ts:8', symbol: 'web/api.ts::load', reason: 'nessun modulo offre questa rotta' }] } });
  // An answer to a group of hosts: the state that comes back no longer has it.
  if (path === '/api/app/egress') {
    hostRequests.push(route.request().postDataJSON());
    return route.fulfill({ json: { ...fresh, egress: mode.egress } });
  }
  if (path === '/api/app/symbols') {
    const file = url.searchParams.get('file') ?? 'child';
    return route.fulfill({ json: file.startsWith('file:')
      ? { file, symbols: [{ id: `${file}::charge`, name: 'charge', lines: [3, 6] }, { id: `${file}::refund`, name: 'refund', lines: [8, 9] }],
          calls: [{ source: `${file}::charge`, target: 'file:server/store.ts', status: 'observed', evidence: [{ path: file.slice(5), line: 5 }] }] }
      : { file: 'child', symbols: [{ id: 'child::save', name: 'save', lines: [1, 5] }], calls: [] } });
  }
  if (path === '/api/findings') return route.fulfill({ json: mode.findings });
  if (path === '/api/app/changes') return route.fulfill({ json: changesOf(url.searchParams.get('base')) });
  if (path === '/api/app/source') {
    const file = url.searchParams.get('file');
    sourceRequests.push(file);
    if (file === 'Server/file5.ts') return route.fulfill({ status: 400, json: { error: 'source changed; refresh the manifest' } });
    const text = Array.from({ length: 40 }, (_, n) => (n === 2 ? `export function charge(order: Order) {  // ${file}` : n === 4 ? '  return store.save(order);' : `// riga ${n + 1}`)).join('\n');
    return route.fulfill({ json: { file, text, lines: 40 } });
  }
  if (path === '/api/app/ask') {
    askRequests.push(1);
    return route.fulfill({ json: {} });
  }
  if (path === '/api/app/ask/stop') {
    stopAskRequests.push(1);
    return route.fulfill({ json: { stopping: true } });
  }
  if (path === '/api/app/answer') return route.fulfill({ json: { events: [{ kind: 'tool', name: 'cerca', arguments: 'token' }], next: 1, state: 'done', text: 'Lo firma auth.ts', cause: null } });
  if (path === '/api/app/link') return route.fulfill(mode.linkStatus === 200 ? { json: {} } : { status: mode.linkStatus, json: { error: 'collegamento non riuscito' } });
  if (path === '/api/app/check') {
    checkRequests.push(route.request().postDataJSON());
    await new Promise(resolve => setTimeout(resolve, mode.checkDelay));
    return route.fulfill({ json: { state: 'accessible', repository: { owner: 'demo', name: 'shop' }, default: 'main',
      branches: [{ name: 'main', commit: '1'.repeat(40) }, { name: 'dev', commit: '2'.repeat(40) }] } }).catch(() => {});  // who asked may have gone
  }
  if (path === '/api/app/select') {
    selectRequests.push(route.request().postDataJSON());
    return route.fulfill(mode.selectRefused ? { status: 400, json: { error: mode.selectRefused } }
      : { json: { context: null, job: { state: 'preparing', step: 'checkout', detail: 'dev' }, engine: { engine: 'claude_code', engines: ['claude_code'] } } });
  }
  if (path === '/api/app/graph') {
    if (mode.graphStatus !== 200) return route.fulfill({ status: mode.graphStatus, json: { error: 'grafo non letto' } });
    const open = JSON.parse(url.searchParams.get('open') || '[]');
    graphRequests.push({ open });
    const bad = orphanBlock(open);
    if (bad) return route.fulfill({ status: 400, json: { error: `the graph shows no group to open: ${JSON.stringify(bad)}` } });
    const natures = url.searchParams.has('natures') ? JSON.parse(url.searchParams.get('natures')) : null;
    const filterMode = url.searchParams.get('mode') || 'highlight';
    const profile = url.searchParams.get('profile') || null;
    const openSet = new Set(open);
    let base = graph;
    if (mode.bigGroup && openSet.has('Server')) {
      const files = bigFiles('Server');
      base = { ...graph, open: [{ ...groups[1], files, parent: null }], nodes: [groups[0], ...blockChildren('Server', files, openSet)] };
    } else if (openSet.has('Client')) {
      base = { ...graph, open: [{ ...groups[0], parent: null }],
        nodes: [{ ...groups[0], id: 'child', name: 'main.ts', kind: 'file', files: [], group: 'Client' }, groups[1]] };
    }
    if (mode.profiles) {
      const profEdges = [
        { id: 'Client->Server declared @kubernetes-manifests', source: 'Client', target: 'Server', counts: { calls: 1 }, status: 'declared', profile: 'kubernetes-manifests', condition: 'BALANCES_API_ADDR=balancereader:8080', evidence: [{ path: 'kubernetes-manifests/config.yaml', line: 28 }] },
        { id: 'Client->Server declared @ledgermonolith', source: 'Client', target: 'Server', counts: { calls: 1 }, status: 'declared', profile: 'ledgermonolith', condition: 'BALANCES_API_ADDR=ledgermonolith:8080', evidence: [{ path: 'src/ledgermonolith/config.yaml', line: 31 }] },
      ].filter(edge => !profile || edge.profile === profile);
      base = {
        ...base,
        profiles: FIXTURE_PROFILES,
        ...(profile ? { profile } : {}),
        edges: [...base.edges, ...profEdges],
      };
    }
    if (mode.renamedNode) {
      const { manual, original, released } = mode.renamedNode;
      base = {
        ...base,
        nodes: base.nodes.map(n => (n.id === 'Server'
          ? (released ? { ...n, name: original } : { ...n, name: manual, analysis_name: original, manual: true })
          : n)),
      };
    }
    return route.fulfill({ json: { ...base, ...applyNatureFilter(base.nodes, base.open, base.edges, natures, filterMode) } });
  }
  if (mode.renamedNode && path === '/api/app/project/object') {
    const { released } = mode.renamedNode;
    const base = { created_at: '2026-12-02T09:00:00+00:00', summary: '', producers: [], evidence: false, origin: false };
    const manual = { ...base, kind: 'manual', author: 'ada', change: 'changed', fields: ['name'] };
    return route.fulfill({ json: { head: released ? 3 : 2, fields: ['/name'], steps: [], history: [
      { ...base, rev: 1, kind: 'analysis', author: 'daodan', change: 'added', fields: [], edits: [] },
      { ...manual, rev: 2, edits: [{ field_path: '/name', action: 'set' }] },
      ...(released ? [{ ...manual, rev: 3, edits: [{ field_path: '/name', action: 'release' }] }] : []),
    ] } });
  }
  if (mode.renamedNode && path === '/api/app/project/history') {
    const { manual, original, released } = mode.renamedNode;
    const baseRev = { rev: 1, kind: 'analysis', author: 'daodan', created_at: '2026-12-02T09:00:00+00:00', summary: 'analisi', opened: 2, closed: 0, edits: [] };
    const setEdit = { object_id: 'o1', key: 'Server', field_path: '/name', action: 'set', base_rev: 1, base: { present: true, value: original }, value: { present: true, value: manual } };
    const revisions = [
      baseRev,
      { rev: 2, kind: 'manual', author: 'ada', created_at: '2026-12-02T09:05:00+00:00', summary: 'modifica di /name', opened: 1, closed: 1, edits: [setEdit] },
      ...(released ? [{ rev: 3, kind: 'manual', author: 'ada', created_at: '2026-12-02T09:06:00+00:00', summary: "/name torna all'analisi", opened: 1, closed: 1,
        edits: [{ ...setEdit, action: 'release', base_rev: 2, value: { present: false } }] }] : []),
    ];
    return route.fulfill({ json: { head: released ? 3 : 2, revisions } });
  }
  if (mode.renamedNode && path === '/api/app/project/conflicts') {
    return route.fulfill({ json: { head: mode.renamedNode.released ? 3 : 2, conflicts: [], proposals: [] } });
  }
  if (mode.renamedNode && path === '/api/app/project/network') {
    return route.fulfill({ json: { answers: [] } });
  }
  if (mode.renamedNode && path === '/api/app/project/release') {
    releaseRequests.push(route.request().postDataJSON());
    mode.renamedNode.released = true;
    return route.fulfill({ json: { rev: 3 } });
  }
  if (path === '/api/app/flow') {
    if (!mode.appFlows) return route.fulfill({ json: { flows: [] } });
    const id = url.searchParams.get('id');
    const profile = url.searchParams.get('profile') || null;
    if (!id) {
      return route.fulfill({
        json: {
          ...(mode.profiles ? { profiles: FIXTURE_PROFILES, ...(profile ? { profile } : {}) } : {}),
          flows: [{
            ref: 'flow:checkout', name: 'Pagamento', entry: 'Client', entry_kind: 'azione', site: 'Client/file0.ts:3', complete: true,
            steps: mode.profiles ? (profile ? 2 : 3) : 3,
            ...(mode.profiles ? { divergences: 1, variants: FIXTURE_PROFILES.map(name => ({ name, profile: name })) } : {}),
          }],
        },
      });
    }
    if (id !== 'flow:checkout') return route.fulfill({ status: 400, json: { error: `unknown flow ${id}` } });
    const openSet = new Set(JSON.parse(url.searchParams.get('open') || '[]'));
    const clientEnd = openSet.has('Client') ? 'child' : 'Client';
    return route.fulfill({
      json: {
        flow: 'flow:checkout',
        entry: clientEnd,
        complete: true,
        ...(mode.profiles ? {
          ...(profile ? { profile } : {}),
          variants: FIXTURE_PROFILES.map(name => ({ name, profile: name })),
          divergences: [{
            node: 'symbol:Client/file0.ts::buy',
            shown_node: clientEnd,
            site: 'Client/file0.ts:10',
            branches: [
              { profile: 'kubernetes-manifests', target: 'Server', shown_target: 'Server', code_site: 'Client/file0.ts:10', config_site: 'kubernetes-manifests/config.yaml:28', condition: 'BALANCES_API_ADDR=balancereader:8080', grade: 'declared' },
              { profile: 'ledgermonolith', target: 'Server', shown_target: 'Server', code_site: 'Client/file0.ts:10', config_site: 'src/ledgermonolith/config.yaml:31', condition: 'BALANCES_API_ADDR=ledgermonolith:8080', grade: 'declared' },
            ],
          }],
        } : {}),
        steps: [
          {
            n: 1, parent: null, source: clientEnd, target: 'Server',
            edge: openSet.has('Client') ? null : '0',
            ...(openSet.has('Client') ? { edge_reason: 'estremo fuori dalla vista' } : {}),
            relation: { source: 'symbol:Client/file0.ts::buy', target: 'symbol:pay/a.py::charge', type: 'chiama', origin: 'diretto', site: 'Client/file0.ts:10' },
            proof: [{ path: 'Client/file0.ts', line: 10 }],
          },
          {
            n: 2, parent: 1, source: clientEnd, target: 'Server',
            edge: openSet.has('Client') ? null : '1',
            ...(openSet.has('Client') ? { edge_reason: 'estremo fuori dalla vista' } : {}),
            condition: 'CARD_ENABLED',
            relation: { source: 'symbol:Client/file0.ts::buy', target: 'symbol:pay/a.py::charge', type: 'chiama', origin: 'osservato', site: 'Client/file0.ts:3' },
            proof: [{ path: 'Client/file0.ts', line: 3 }],
          },
          {
            n: 3, parent: 2, source: 'Server', target: 'Server',
            edge: null, edge_reason: 'interno al gruppo chiuso',
            relation: { source: 'symbol:pay/a.py::charge', target: 'symbol:pay/b.py::record', type: 'chiama', origin: 'diretto', site: 'Server/file1.ts:22' },
            proof: [{ path: 'Server/file1.ts', line: 22 }],
          },
        ],
        groups: [{
          id: 'Server', name: 'Pagamenti',
          entries: [{ step: 1, end: 'symbol:pay/a.py::charge' }],
          exits: [{ step: 3, end: 'symbol:pay/b.py::record' }],
        }],
        to_prove: [{
          group: 'Server', from: 'Client', to: 'Server',
          enters: ['symbol:pay/a.py::charge'], leaves: ['symbol:pay/b.py::record'],
          reason: 'nessun arco interno collega entrata e uscita',
        }],
        gaps: [],
      },
    });
  }
  if (path === '/api/app/flow') {
    if (!mode.appFlows) return route.fulfill({ json: { flows: [] } });
    const id = url.searchParams.get('id');
    if (!id) {
      return route.fulfill({
        json: {
          flows: [{
            ref: 'flow:checkout', name: 'Pagamento', entry: 'Client', entry_kind: 'azione',
            site: 'Client/file0.ts:3', complete: true, steps: 3,
          }],
        },
      });
    }
    if (id !== 'flow:checkout') return route.fulfill({ status: 400, json: { error: `unknown flow ${id}` } });
    return route.fulfill({
      json: {
        flow: 'flow:checkout',
        entry: 'Client',
        complete: true,
        steps: [
          {
            n: 1, parent: null, source: 'Client', target: 'Server', edge: '0',
            relation: { source: 'symbol:Client/file0.ts::submit', target: 'symbol:pay/a.py::charge', type: 'chiama', origin: 'diretto', site: 'Client/file0.ts:10' },
            proof: [{ path: 'Client/file0.ts', line: 10 }],
          },
          {
            n: 2, parent: 1, source: 'Client', target: 'Server', edge: '1', condition: 'CARD_ENABLED',
            relation: { source: 'symbol:Client/file0.ts::pay', target: 'symbol:pay/a.py::charge', type: 'chiama', origin: 'osservato', site: 'Client/file0.ts:3' },
            proof: [{ path: 'Client/file0.ts', line: 3 }],
          },
          {
            n: 3, parent: 2, source: 'Server', target: 'Server', edge: null, edge_reason: 'interno al gruppo chiuso',
            relation: { source: 'symbol:pay/a.py::charge', target: 'symbol:pay/b.py::record', type: 'chiama', origin: 'diretto', site: 'Server/file1.ts:22' },
            proof: [{ path: 'Server/file1.ts', line: 22 }],
          },
        ],
        groups: [{
          id: 'Server', name: 'Pagamenti',
          entries: [{ step: 1, end: 'symbol:pay/a.py::charge' }],
          exits: [{ step: 3, end: 'symbol:pay/b.py::record' }],
        }],
        to_prove: [{
          group: 'Server', from: 'Client', to: 'Server',
          enters: ['symbol:pay/a.py::charge'], leaves: ['symbol:pay/b.py::record'],
          reason: 'nessun arco interno collega entrata e uscita',
        }],
        gaps: [],
      },
    });
  }
  if (path === '/api/app/premap') {
    await new Promise(resolve => setTimeout(resolve, mode.premapDelay));
    if (mode.premapStatus !== 200) return route.fulfill({ status: mode.premapStatus, json: { error: 'snapshot non leggibile' } });
    return route.fulfill({ json: {
    files: [{ path: 'README.md', language: '', lines: 3, status: 'file-level', symbols: 0, imports: 0 },
      { path: 'src/lib/util.ts', language: 'TypeScript', lines: 12, status: 'parsed', symbols: 2, imports: 1, mark: 'typescript' },
      { path: 'src/main.ts', language: 'TypeScript', lines: 40, status: 'parsed', symbols: 0, imports: 0, mark: 'typescript' }],
    excluded: [{ path: 'dist/', why: 'vendored' }, { path: '.env', why: 'forbidden' }], languages: [{ name: 'TypeScript', files: 2 }],
    technologies: [{ name: 'React', category: 'framework', state: 'recognized', source: 'package.json:12', unit: '.', mark: 'react' },
      { name: 'node', category: 'toolchain', state: 'declared', version: '24', source: '.nvmrc', unit: '.' }],
    units: [{ id: 'web', name: 'web', kind: 'npm', root: '.', manifest: 'package.json', status: 'confirmed', parent: null,
      dependencies: [{ name: 'left-pad', scope: 'runtime', state: 'declared', source: 'package.json', version: '^1.3.0', direct: true },
        { name: 'tiny', scope: 'npm', state: 'resolved', source: 'package-lock.json', resolved_version: '2.0.1', direct: false }] },
    { id: 'api', name: 'api', kind: 'npm', root: 'server', manifest: null, status: 'inferred', parent: 'web', dependencies: [] }],
    } });
  }
  if (path === '/api/view') {
    const open = JSON.parse(url.searchParams.get('open') || '[]');
    const natures = url.searchParams.has('natures') ? JSON.parse(url.searchParams.get('natures')) : null;
    const filterMode = url.searchParams.get('mode') || 'highlight';
    const profile = url.searchParams.get('profile') || null;
    viewRequests.push({ run: url.searchParams.get('run') ?? '', open, natures, mode: filterMode, profile });
    const bad = orphanBlock(open);
    if (bad) return route.fulfill({ status: 400, json: { error: `the graph shows no group to open: ${JSON.stringify(bad)}` } });
    await new Promise(resolve => setTimeout(resolve, mode.exportDelay));
    if (mode.exportBusy > 0) {
      mode.exportBusy -= 1;
      return route.fulfill({ status: 503, json: { error: 'project lock is held by another helper' } });
    }
    return route.fulfill(mode.exportBroken ? { json: {} } : { json: mapView(open, url.searchParams.get('run') ?? '', natures, filterMode, profile) });
  }
  if (path === '/api/flow') {
    const id = url.searchParams.get('id');
    const profile = url.searchParams.get('profile') || null;
    if (!id) return route.fulfill({ json: mapFlowsList(profile) });
    const open = JSON.parse(url.searchParams.get('open') || '[]');
    const detail = mapFlowDetail(id, open, profile);
    return route.fulfill(detail ? { json: detail } : { status: 400, json: { error: `unknown flow ${id}` } });
  }
  if (path === '/data/visual.json') {
    visualJsonRequests.push(url.search);
    return route.fulfill({ json: envelope });
  }
  if (path === '/api/mark') {
    marksAsked.push(url.search);
    return route.fulfill(['react', 'stripe'].includes(url.searchParams.get('id')) ? { body: LOGO, contentType: 'image/svg+xml' } : { status: 404, json: {} });
  }
  if (path.startsWith('/api/')) return route.fulfill({ status: 404, json: {} });
  if (mode.layoutLost && path.includes('layout.worker')) return route.fulfill({ body: '', contentType: 'text/javascript' });  // it never answers
  const app = path.startsWith('/app/');
  const part = path.slice(app ? 5 : 1) || 'index.html';
  const mime = { html: 'text/html', css: 'text/css', js: 'text/javascript' }[part.split('.').at(-1)];
  await route.fulfill({ body: await readFile(new URL((app ? 'app/' : 'viewer/') + part, assets)), contentType: mime });
};

// The stream of the App, which a test sends frames on.
export const stream = state => {
  window.EventSource = class extends EventTarget {
    constructor() {
      super();
      const send = (name, frame) => this.dispatchEvent(new MessageEvent(name, { data: JSON.stringify(frame) }));
      const publish = frame => send('app', frame);
      window.setMapState = mapped => publish({ ...state, mapped });
      // A run patched keeps the plan of the state, unless it brings its own.
      window.setServerState = patch => publish({ ...state, ...patch, ...(patch.run && { run: { plan: state.run?.plan, ...patch.run } }) });
      window.failServer = error => send('failure', { error });
      window.sendEvents = events => send('update', { run_events: { run_id: 'demo', next_cursor: 0, events: [], pipeline: { next_cursor: 0, events } }, pulse: { next_cursor: 0 } });
      setTimeout(() => publish(state), 0);
    }
    close() {}
  };
};
export const fresh = { context: run, job: { state: 'ready' }, run: { pass: { state: 'fresh' }, plan: planDone }, engine: { engine: 'claude_code', engines: ['claude_code'] }, links: { state: 'idle' } };

// The window of Tauri as the page finds it: it answers every call, and writes it down.
const fakeWindow = () => {
  window.calls = [];
  window.__TAURI_INTERNALS__ = {
    metadata: { currentWindow: { label: 'main' }, currentWebview: { label: 'main', windowLabel: 'main' } },
    transformCallback: () => 1, unregisterCallback: () => {},
    invoke: async (command, args) => {
      window.calls.push([command, args]);
      return command === 'plugin:window|is_maximized' ? false : command === 'plugin:event|listen' ? 1 : null;
    },
  };
  window.__TAURI_EVENT_PLUGIN_INTERNALS__ = { unregisterListener: () => {} };
};

// Nothing fails or waits.
export const quiet = () => Object.assign(mode, { graphStatus: 200, premapStatus: 200, premapDelay: 0, exportBroken: false, exportDelay: 0, exportBusy: 0, layoutLost: false, pathsBroken: false, marks: true, bigGroup: false, appFlows: false, profiles: false, renamedNode: null, mapRenamed: null });

// A page of its own, with the choices it starts from.
export const opened = async (browser, { width, scheme = 'dark', own = false }) => {
  const other = await browser.newContext({ viewport: { width, height: 850 }, colorScheme: 'light' });
  await other.route('http://daodan.test/**', respond);
  await other.route('**/api/runs', route => route.fulfill({ json: { runs: [{ run_id: 'demo', readable: true }] } }));
  await other.route('**/api/events?*', route => route.fulfill({ json: { events: [{ cursor: 1, timestamp: '10:00', event: 'phase_completed', message: '', phase: 2 }], next_cursor: 1, has_more: false } }));
  const tabPage = await other.newPage();
  tabPage.setDefaultTimeout(8000);
  tabPage.on('pageerror', error => { errors.push(error.message); console.error(error); });
  await tabPage.addInitScript(stream, fresh);
  await tabPage.addInitScript(choice => { if (!localStorage.getItem('daodan.theme')) localStorage.setItem('daodan.theme', choice); }, scheme);
  if (own) await tabPage.addInitScript(fakeWindow);
  return tabPage;
};
