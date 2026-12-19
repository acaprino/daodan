---
name: defect-taxonomy
description: >
  Domain defect taxonomy references with CWE/OWASP mappings and fix patterns, loaded on demand by specialist reviewer roles in `daodan/review/roles/`.
  TRIGGER WHEN: a reviewer role needs structured defect patterns or severity calibration for its assigned domain.
---

# Defect Taxonomy Knowledge Base

Unified classification of source code defects synthesizing MITRE CWE, OWASP Top 10, NASA Power of 10, IBM ODC, IEEE 1044, and Beizer's taxonomy into actionable detection references.

## Reference Files

Load relevant references based on the code domain under review. Do NOT load all files -- select only what applies.

### Taxonomy References (defect patterns)

| Reference | When to load |
|-----------|-------------|
| `references/concurrency-state.md` | Concurrent/parallel code, shared state, async patterns, closures, variable scoping |
| `references/logic-integrity.md` | Cross-component contracts, invariants, assumptions, domain rules, ordering, idempotency, state machines, serialization boundaries |
| `references/logic-types.md` | Comparisons, boolean logic, type conversions, units and scale, generics, serialization |
| `references/memory-resources.md` | Memory management (C/C++/Rust), resource lifecycle, error handling, performance bottlenecks |
| `references/security.md` | Security review -- injection, auth, crypto, secrets, CORS, SSRF, input validation, credential churn, mass assignment, amplification, exposure through artifacts |
| `references/trust-boundaries.md` | A control that exists and does not hold: parity between paths, defaults and failure direction, abuse of value, check and use that disagree, missing binding, authority that outlives its reason or comes from position, agent harnesses, containment of untrusted code. Load only the categories the role names |
| `references/distributed-integration.md` | Microservices, APIs, distributed state, message queues, service mesh, migrations |
| `references/data-design-ops.md` | Database/ORM, design patterns, build/deploy, testing, observability |
| `references/ui-state-intent.md` | UI/frontend views, view models, status labels, tooltips, and user-facing actions/commands (`ui-coherence-auditor`) |

## Language-Weighted Category Focus

- **C/C++**: concurrency-state.md + memory-resources.md (categories 1, 5)
- **JVM (Java/Kotlin/Scala)**: concurrency-state.md + logic-types.md + memory-resources.md (categories 2, 7, 8)
- **JavaScript/TypeScript**: concurrency-state.md + logic-types.md + security.md + ui-state-intent.md
- **Python**: logic-types.md + security.md + memory-resources.md (categories 4, 6, 7)
- **Go/Rust**: concurrency-state.md + memory-resources.md (categories 1, 5, 7)
- **Microservices (any)**: distributed-integration.md + data-design-ops.md (categories 8-12)

## Usage Instructions

1. Load only the reference file named by the active reviewer role's mandate.
2. Treat taxonomy patterns and fix directions as leads under `reviewer-common.md` evidence rules (every finding still requires `file:line` evidence and a falsifiable premise).
3. Map findings to CWE identifiers where applicable.
