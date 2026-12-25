"""Shared edge-store answer builders and interface/implementation sources for tests and benchmarks."""
from __future__ import annotations

from daodan.core import resolve_edges

IMPLEMENTATION_SOURCES = {
    "app/contracts.ts": "export interface Checkout {\n  start(plan: string): void;\n}\n",
    "app/web.ts": (
        'import type { Checkout } from "./contracts";\n'
        "export class WebCheckout implements Checkout {\n  start(plan: string): void {\n    return;\n  }\n}\n"
    ),
    "app/mobile.ts": (
        'import type { Checkout } from "./contracts";\n'
        "export class MobileCheckout implements Checkout {\n  start(plan: string): void {\n    return;\n  }\n}\n"
    ),
    "app/use.ts": (
        'import type { Checkout } from "./contracts";\n\n'
        "export function buy(checkout: Checkout, other: Checkout, third: Checkout): void {\n"
        '  checkout.start("pro");\n'
        '  other.start("base");\n'
        '  third.start("team");\n'
        "}\n"
    ),
}


def end(rel, name, line, *chain, uncertain=None):
    """A call's end at the project's declaration `name` of `rel` (the one nearest `line`), through `chain`
    (`"implementation"`: an implementation of the method a contract declares); `uncertain` is the reason a `refine`
    gives an end it cannot decide."""
    return {"verdict": "project-callable", "at": (rel, name, line), "chain": list(chain), "uncertain": uncertain}


def outside(package):
    """A call's end outside the project, in `package`."""
    return {"verdict": "external", "symbol": f"stub npm {package} 1 `index.ts`/start().",
            "external": {"manager": "npm", "package": package, "version": "1"}, "chain": []}


def write_answers(manifest, out, answers, resolver="stub@1.0", languages=None, *, options_digest=None, files=None):
    """The edge store of an indexer's stage (`code_graph.write_store`), with ends written by hand: `answers` maps a
    call's `(file, line)`, or `(file, line, callee)` where a line holds several, to its ends (`end`, `outside`); a
    call or read without ends that the lexical resolver left unresolved is a `no-occurrence` hole. One entry per
    language of `languages` (default: each one with calls or reads)."""
    from daodan.core import code_graph
    with code_graph.Snapshot(manifest) as snap:
        declarations = snap.connection.execute("SELECT id, file, name, l0 FROM sem_declarations").fetchall()
        places = {identity: (caller, l0, c0) for identity, caller, l0, c0 in snap.connection.execute(
            "SELECT id, caller, l0, c0 FROM sem_references")}

        def target(rel, name, line):
            found = [(abs(l0 - line), identity) for identity, file, named, l0 in declarations
                     if file == rel and named == name]
            assert found, f"no declaration {name} in {rel}"
            return min(found)[1]

        rows = {}
        for language in languages or sorted({language for language in snap.languages.values()
                                             if any(True for _ in snap.references(language))}):
            edges, holes = [], []
            for identity, rel, kind, resolution, _lexical, span, parts, _reason in snap.references(language):
                caller, l0, c0 = places[identity]
                place = {"reference_id": identity, "file": snap.checkout.get(rel, rel), "kind": kind,
                         "caller": caller, "l0": l0, "c0": c0, "language": language}
                ends = answers.get((rel, span[0], parts[-1] if parts else ""), answers.get((rel, span[0]))) \
                    if kind == "call" else None
                for found in ends or ():
                    doubt = found.get("uncertain")
                    at = target(*found["at"]) if "at" in found else None
                    edges.append({**place, "verdict": found["verdict"], "target_id": at,
                                  "symbol": found.get("symbol") or f"stub {at}", "resolver": resolver,
                                  "confidence": "uncertain" if doubt else "confirmed",
                                  "external": found.get("external"),
                                  "payload": {"chain": found["chain"], "detail": "",
                                              **({"uncertain": {"reason": doubt}} if doubt else {})}})
                if not ends and resolution != "resolved":
                    holes.append({**place, "class": "no-occurrence", "reason": "-", "resolver": resolver})
            lang_files = files
            if lang_files is None:
                count = sum(1 for lang in snap.languages.values() if lang == language)
                lang_files = {"snapshot": count, "indexed": count, "missing": []}
            coverage = resolve_edges.language_coverage(code_graph._sites(snap, language), edges, holes, files=lang_files)
            rows[language] = (edges, holes, coverage, {"name": "stub", "version": "1.0"})
        return code_graph.write_store(snap, out, {}, resolver, rows, options_digest=options_digest)
