// The cache of protocol answers of Pyright 1.1.317, in the older Pyright inside scip-python 0.6.8.
//
// scip-python remembers that a class fits a protocol only where neither is generic, and never that it does not. numpy's
// `ndarray` and its recursive `_NestedSequence` are both generic, so each overload of `ndarray.__getitem__` asks the
// same question again: with numpy 2.6.0 one `np.mean(x)` never ends, and with scipy 1.18 the stack overflows. Pyright
// repaired it by remembering every answer (microsoft/pyright#5480, MIT licence), and scip-python has the same repair
// open (sourcegraph/scip-python#260). These are its two changes, on the published file `python.VERSION` pins
// (`docs/upstream-gaps.md`, «Register of forks and gaps», says when they go).
//
// node python_protocols.js <scip-python's dist/pyright-internal.js>: a file that is not the one these changes were
// written on stays as it is, with exit code 1.
const fs = require('fs');

// In the file: t the protocol, n the class, c the diagnostics, p the protocol's type variables, u the flags, y whether
// the class itself is compared and not its instance, h whether the types must be the same, f the answer, l the
// questions under way, r Pyright's `types.ts`.
const CHANGES = [
  [
    'if(!h&&!y&&0===t.details.typeParameters.length&&0===n.details.typeParameters.length&&' +
      '(null===(g=n.details.compatibleProtocols)||void 0===g?void 0:g.has(t.details.fullName)))return!0;',
    'if(!h){g=(n.details.protocolCompatibility?.get(t.details.fullName)??[]).find(e=>r.isTypeSame(e.destType,t)&&' +
      'r.isTypeSame(e.srcType,n)&&e.treatSourceAsInstantiable===y&&e.flags===u);' +
      'if(g?.isCompatible&&(!p||0===t.details.typeParameters.length))return!0;' +
      'if(g&&!g.isCompatible&&!c)return!1}',
  ],
  [
    'return l.pop(),f&&!y&&0===t.details.typeParameters.length&&0===n.details.typeParameters.length&&' +
      '(n.details.compatibleProtocols||(n.details.compatibleProtocols=new Set),' +
      'n.details.compatibleProtocols.add(t.details.fullName)),f}',
    'l.pop();const k=n.details.protocolCompatibility??=new Map;let w=k.get(t.details.fullName);' +
      'w||k.set(t.details.fullName,w=[]);' +
      'w.push({destType:t,srcType:n,treatSourceAsInstantiable:y,flags:u,isCompatible:f});' +
      'w.length>32&&w.shift();return f}',
  ],
];

let text = fs.readFileSync(process.argv[2], 'utf8');
for (const [before, after] of CHANGES) {
  const parts = text.split(before);
  if (parts.length !== 2) {
    console.error(`DAODAN scip-python stays as published: ${parts.length - 1} places hold what python_protocols.js changes`);
    process.exit(1);
  }
  text = parts.join(after);
}
fs.writeFileSync(process.argv[2], text);
