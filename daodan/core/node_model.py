#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""The model of a node of the map (`docs/concepts/map-model.md`, «Properties of a node»): its species, its natures
and whether it is concrete; and the family of an edge. The nature is never written: it is derived from species and
position.

A node of the envelope (`daodan/visual@1`) has its species from its `type` (`ENVELOPE_SPECIES`); an external one
takes the type of its registry entry or rule (`node_type`) when that is a species. A node of the system map has a
`type` that is already a species (`flows.NODE_TYPES` and the system map's own).
"""
from __future__ import annotations

SPECIES = ("attore", "applicazione", "schermata",
           "funzionalità", "servizio o API", "gateway", "autenticazione", "lavoro a orario", "altro",
           "entità", "store",
           "modulo", "cartella", "file", "simbolo",
           "database", "coda", "filesystem", "dispositivo", "container", "servizio in esecuzione", "rete",
           "tecnologia", "gruppo")
NATURES = ("persone", "logico", "dati", "codice", "fisico")
NATURE_OF = {
    **dict.fromkeys(("attore", "applicazione", "schermata"), "persone"),
    **dict.fromkeys(("funzionalità", "servizio o API", "gateway", "autenticazione", "lavoro a orario", "altro"), "logico"),
    **dict.fromkeys(("entità", "store"), "dati"),
    **dict.fromkeys(("modulo", "cartella", "file", "simbolo", "tecnologia"), "codice"),
    **dict.fromkeys(("database", "coda", "filesystem", "dispositivo", "container", "servizio in esecuzione", "rete"),
                    "fisico"),
}
ENVELOPE_SPECIES = {"module": "modulo", "component": "modulo", "build": "modulo", "virtual": "modulo",
                    "feature": "funzionalità", "directory": "cartella", "file": "file", "symbol": "simbolo",
                    "store": "store", "external": "servizio o API", "technology": "tecnologia", "group": "gruppo",
                    "more": "gruppo"}
ABSTRACT = ("attore", "entità", "funzionalità", "gruppo")
# The family of an edge is never written: it is derived from the edge's kind
# (`map-model.md`, «Edges: families and kinds»). `stessa informazione` is not an action but two copies of one
# datum, so it is a dependency, not a flow.
EDGE_FAMILIES = ("Struttura", "Dipendenza", "Comunicazione", "Flusso")
EDGE_FAMILY = {
    **dict.fromkeys(("contains", "defines", "member", "on", "workspace-member", "realizzato da"), "Struttura"),
    **dict.fromkeys(("imports", "declares", "dependency", "dev-dependency", "build-dependency", "project-reference", "assets",
                     "codegen", "embeds", "config", "docs", "tests", "stessa informazione"), "Dipendenza"),
    **dict.fromkeys(("http", "rpc", "ipc", "message", "database", "shared-storage", "launches", "uses", "route"),
                    "Comunicazione"),
    **dict.fromkeys(("attiva", "calls", "reads", "writes", "chiama", "invia", "riceve", "ascolta", "legge", "scrive",
                     "trasferisce", "trasforma", "usa"), "Flusso"),
}
# The statuses of a relation, weakest first: the one order of certainty of the map (`app_view.GRADES` is this tuple).
# `declared` and `observed` sit under `inferred`: each says less than a proof (a file states the use; a run saw the call
# once), so neither is ever more certain than a node. A node's status outside the list (`incomplete`: the node is there,
# its reading is partial) or absent is as certain as `confirmed`.
STATUSES = ("uncertain", "declared", "observed", "inferred", "confirmed")


def certainty(status: str | None) -> int:
    """The place of a status in `STATUSES`; one the list does not hold, or none, is the most certain."""
    return STATUSES.index(status) if status in STATUSES else len(STATUSES) - 1


def step_status(step: dict) -> str:
    """The certainty status of a flow step from its `confidence` or `origin`."""
    if step.get("confidence") == "uncertain" or step.get("handler_confidence") == "uncertain":
        return "uncertain"
    if step.get("confidence"):
        return step["confidence"]
    origin = step.get("origin")
    if origin == "osservato":
        return "observed"
    if origin == "dichiarato":
        return "declared"
    return "confirmed"


def relation_status(status: str | None, *ends: str | None) -> str:
    """The status a relation asked as `status` has between two nodes of statuses `ends`: its own, or the weaker end's
    where that is weaker. A relation is never more certain than the weaker of its two nodes."""
    limit = min((certainty(end) for end in ends), default=certainty(None))
    return status or "confirmed" if certainty(status) <= limit else STATUSES[limit]


def species_of(node: dict) -> str:
    """The species of a node of the envelope or of the system map, by its `type`."""
    kind = node["type"]
    if kind in SPECIES:
        return kind
    if kind == "external" and node.get("node_type") in SPECIES:
        return node["node_type"]
    if kind not in ENVELOPE_SPECIES:
        raise ValueError(f"no species for the node type {kind!r}")
    return ENVELOPE_SPECIES[kind]


def natures(species: str, position: str = "internal", contained=()) -> list[str]:
    """A node's natures, in the order of NATURES: its species' one; an external service is also physical; a group
    has the natures of what it holds (`contained`, the natures of each node inside)."""
    if species == "gruppo":
        held = {nature for found in contained for nature in found}
        return [nature for nature in NATURES if nature in held]
    home = NATURE_OF[species]
    return [home, "fisico"] if position == "external" and home == "logico" else [home]


def edge_family(kind: str) -> str | None:
    """The family of an edge by its kind; None for a kind the table does not know."""
    return EDGE_FAMILY.get(kind)


def concrete(species: str, realization: str | None = None) -> bool:
    """Whether a node has a thing of its own to point at: actors, entities, features and groups are abstract, and so
    is a module that only names related responsibilities (the module graph's `nature` `logical`)."""
    return species not in ABSTRACT and not (species == "modulo" and realization == "logical")
