"""What the app's page draws, composed from a run: the pre-map's inventory and the graph's groups.

Composition only: the stack, the modules and the envelope are the service's; the files and their languages are the
run's snapshot headers. Nothing of the project runs. The graph groups files by module when the run has two or more,
otherwise by the directory that holds them (its `grouping`), and counts the relations between groups; an external node
holds no file and is drawn beside the groups at either grouping (a service, say); frameworks, libraries and tools are
nodes under «Tecnologie», which opens into them, and each group keeps those its files declare (`projects`). These are the natures `codice` and `fisico`
(`node_model.NATURES`; the only ones the app builds): a group opens in place into its directories
and files, a directory in turn, a file into its outermost symbols and a symbol into those its lines hold (`view`); a
file's symbols and their calls are also the inspector's, open or not (`symbols`).
"""
from __future__ import annotations

import json
import posixpath
from collections import Counter, defaultdict
from itertools import chain, islice
from pathlib import PurePosixPath

from daodan.core import edge_view, flow_evidence, graph_algorithms, versions
from daodan.core import node_model
from daodan.core.paths import inside
from daodan.core.premap.module_graph import DOCKER_HUB_HOSTS
from daodan.formats import STACK_SOURCES, unambiguous_formats
from daodan.core.premap.suffix_table import NAMES
from daodan.core.service_registry import load as load_registry, marked
from daodan.core.snapshot_store import open_snapshot, resolve_run_snapshot
from daodan.core.system_levels import NATURES, _contract, natures_asked
from daodan.core.technologies import REVIEW_FIELDS, module_declaration

STRUCTURE = ("file", "directory", "symbol")
EVIDENCE = 20  # sites kept per relation, as the envelope keeps
BUILT = ("codice", "fisico")  # default natures when none are asked and the envelope has no UI nodes
SUPPORTED_LEVELS = ("persone", "codice", "fisico")  # natures the app builds (`logico` and `dati` wait for the system map)
MODES = ("highlight", "hide")  # what the filter by nature does to the other nodes: dims them, or hides them
GRADES = node_model.STATUSES  # a relation's statuses, weakest first
BLOCK = 300  # the children a view shows of an open group at once, the view of the spec's measure


def _manifest(run_dir):
    return resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))


def reading(run_dir) -> tuple[dict, dict, list]:
    """Of the snapshot of the run in `run_dir`: its file headers by path, how many symbols each file holds, and what its
    inventory left out, with why."""
    with open_snapshot(_manifest(run_dir)) as store:
        return dict(store.iter_file_headers_only()), store.symbol_counts(), store.get("excluded") or []


def entries(run_dir) -> dict:
    """The rows of the step that finds the entry points, as soon as it has written them: what starts each, where, and the
    function that answers."""
    from daodan.core.entry_points import flow_entries
    from daodan.core.link_types import ANY_METHOD
    rows, _gaps = flow_entries.evidence(_manifest(run_dir))
    return {"entries": [{"kind": row.get("kind") or "", "name": row.get("label") or row.get("path") or row["shape"],
                         "method": "" if row.get("method") == ANY_METHOD else row.get("method") or "", "site": row["site"],
                         "handler": row.get("handler") or ""}
                        for row in rows]}


def unlinked(found: dict) -> dict:
    """The calls the link rules of the run join to nothing, each with where it is and why, from the summary of its links;
    none while no rule is recorded."""
    if found.get("status") != "ok" or "gap_count" not in found:
        return {"gaps": [], "count": 0, "available": False}
    return {"gaps": [{**flow_evidence.gap(gap, "link"), "symbol": gap.get("symbol") or ""}
                     for gap in found["gaps"]], "count": found["gap_count"], "available": True,
            "source_gap_count": found.get("source_gap_count", len(found.get("source_gaps", ())))}


def _dependencies(module: dict) -> list[dict]:
    """Keep a declaration beside its resolved direct version when the package identity gives a unique pairing."""
    libraries = module.get("libraries", [])
    rows = [{"name": item["name"], "scope": item["ecosystem"], "state": "declared",
             "source": item["path"] + (f":{item['line']}" if item.get("line") else ""),
             **{k: item[k] for k in ("marker", "group", "target", "alias", "package_name", "role",
                                     "catalog", "version_from", "conflicts", "optional") if item.get(k)},
             **({"declaration_sources": item["sources"]} if item.get("sources") else {}),
             **({"version": item["version"]} if item.get("version") else {})}
            for item in libraries]
    declarations = {}
    for item, row in zip(libraries, rows):
        key = versions.library_key(item)
        declarations[key] = (item, row) if key not in declarations else None

    def paired(item, counts):
        key = versions.library_key(item)
        match = declarations.get(key)
        if match and counts[key] == 1 and versions.library_match(match[0], item) is not False:
            return match[1]
        return None

    def resolved_key(item):
        try:
            eco, name, _, target = versions.library_key(item)
            return eco, name, target, versions.release_key(eco, item["version"])
        except (ValueError, TypeError):
            return None

    resolved = versions.library_resolutions(module)
    installed = module.get("installed_libraries", ())
    by_resolution = defaultdict(list)
    direct = Counter(versions.library_key(item) for item in resolved if item["direct"])
    for item in resolved:
        row = paired(item, direct)
        if row is not None:
            row.update(state="declared_resolved", resolution_source=item["path"])
            if item.get("alias"):
                row["resolved_name"] = item["name"]
        else:
            row = {"name": item["name"], "scope": item["ecosystem"], "source": item["path"], "state": "resolved"}
            rows.append(row)
        row.update(resolved_version=item["version"], direct=item["direct"])
        row.update({field: item[field] for field in ("marker", "target", "sources", "location", "alias") if field in item})
        if installed and item["ecosystem"] == "pypi" and (key := resolved_key(item)):
            by_resolution[key].append((row, item.get("declared_in") or row["source"], item.get("environment_root")))
    if not installed:
        return rows
    # Match direct requests within the owning manifest. Distinct transitive installations
    # retain their location even when a direct request has the very same name.
    direct_counts = Counter(versions.library_key(item) for item in installed if item.get("direct", True))
    for item in installed:
        row = paired(item, direct_counts)
        if row is None and item["ecosystem"] == "pypi":
            matches = by_resolution[resolved_key(item)]
            if len(matches) == 1:
                candidate, path, environment_root = matches[0]
                if ("installed_version" not in candidate and versions.same_environment(path, item, environment_root)
                        and (not item.get("marker") or item["marker"] == candidate.get("marker"))):
                    row = candidate
        source = item.get("location") or item["source"]
        if row is None:
            row = {"name": item["name"], "scope": item["ecosystem"], "state": "installed", "source": source}
            rows.append(row)
        row.update(installed_version=item["version"], installation_source=source)
        row.update({field: item[field] for field in ("direct", "tag", "observed_at", "marker", "target") if field in item})
        if "alias" in item:
            row["package_name"] = item["name"]
            row["alias"] = item["alias"]
        if "available" in item:
            row["available_version"] = item["available"]
    return rows


_CATEGORY_RANK = {"framework": 0, "service": 1, "library": 2, "tool": 3}
_LANGUAGE_ALIASES = {"go": "golang", "sass": "scss", "shell": "bash"}


def _mark_by_name(logos: set[str]) -> dict[str, str]:
    """Marked registry entries by lower-cased name and id, frameworks before tools when two share a name."""
    entries = sorted((entry for entry in load_registry()["entries"] if entry["id"] in logos),
                     key=lambda entry: (_CATEGORY_RANK.get(entry.get("category"), 4), entry["id"]))
    names: dict[str, str] = {}
    for entry in entries:
        names.setdefault(entry["name"].casefold(), entry["id"])
        names.setdefault(entry["id"].casefold(), entry["id"])
    return names


def _file_signs(technologies: list[dict], logos: set[str]) -> dict[str, str]:
    """The mark of each file that declares a technology by its own name (`sign == 'file'`), preferring a framework
    over a service, library or tool when several technologies claim the same file."""
    claimed: dict[str, list[tuple[int, str]]] = {}
    for item in technologies:
        ident = item.get("id")
        if ident not in logos:
            continue
        rank = _CATEGORY_RANK.get(item.get("category"), 4)
        for sign in item.get("signs") or ():
            if sign.get("sign") == "file" and sign.get("path"):
                claimed.setdefault(sign["path"], []).append((rank, ident))
    return {path: min(items)[1] for path, items in claimed.items()}


def _file_mark(path: str, language: str | None, by_file: dict[str, str], by_name: dict[str, str]) -> str | None:
    """The registry mark of a file: the technology its own file declares (`sign == 'file'`), else an unambiguous
    dialect/format from Daodan Formats (more specific than `css`/`markup` and covering non-parsed files), else its detected
    language (`NAMES`) or stack source (`STACK_SOURCES`); none for an excluded folder (`/`)."""
    if path.endswith("/"):
        return None
    if path in by_file:
        return by_file[path]
    pure = PurePosixPath(path)
    for candidate in (*unambiguous_formats(pure), NAMES.get(language or "", language or ""),
                      STACK_SOURCES.get(pure.suffix.casefold())):
        if candidate:
            key = candidate.casefold()
            if found := by_name.get(_LANGUAGE_ALIASES.get(key, key)):
                return found
    return None


def premap(stack: dict, modules: dict, files: dict, symbols: dict = {}, excluded=()) -> dict:
    """Files with how each was read, what was left out with why, languages, technologies and the units of the stack with
    their declared and resolved libraries. A technology or file whose registry entry has a logo carries the entry's id in
    `mark`, as in the envelope; the others have none."""
    if "modules" not in stack:  # the snapshot's gate answered in place of the stack
        raise ValueError(stack.get("reason") or "the stack of the run is not available")
    described = {module["id"]: module for module in modules.get("modules", [])}
    known, logos = {item["id"]: item for item in stack["technologies"]}, marked()
    units, technologies = [], []
    service_roots = {}
    for module in stack["modules"]:
        paths = module.get("paths") or ["."]
        root = paths[0]
        for service in module.get("configured_services", []):
            service_roots.setdefault((service["name"], service["declared_in"]), set()).add(root)
        declared = [tool["declared_in"] for tool in module.get("toolchains", [])]
        mod_info = described.get(module["id"], {})
        unit_desc = mod_info.get("description") or module.get("ai_description") or ""
        desc_prov = mod_info.get("description_provenance") or ("model" if not mod_info.get("description") and module.get("ai_description") else None)
        unit_row = {
            "id": module["id"], "name": module["name"], "root": root, "kind": module.get("kind"),
            "status": mod_info.get("status"),
            "description": unit_desc,
            **({"description_provenance": desc_prov} if desc_prov else {}),
            **{k: module[k] for k in REVIEW_FIELDS if k in module},
            "manifest": next(iter(declared + [item["path"] for item in module.get("libraries", [])]), None),
            "dependencies": _dependencies(module),
        }
        units.append(unit_row)
        library_sources = {item["id"]: item for item in module.get("libraries", []) if item.get("id")}
        installed_versions = defaultdict(set)
        for lib, row in zip(module.get("libraries", []), units[-1]["dependencies"]):
            if lib.get("id") and row.get("installed_version"):
                installed_versions[lib["id"]].add(row["installed_version"])
        scopes = module.get("technology_scopes") or {}
        challenged = {item["id"]: item for item in module.get("challenged_technologies") or () if isinstance(item, dict) and item.get("id")}
        for ident in module.get("technologies", []):
            found = known.get(ident)
            if found is None:
                continue
            sign = module.get("technology_evidence", {}).get(ident)
            if sign is None:  # older records did not retain the module's declaring site
                signs = (s for s in found.get("signs", []) if module_declaration(s))
                sign = library_sources.get(ident) or next((s for s in signs if any(inside(s["path"], path) for path in paths)), {})
            review_meta = {}
            if ident in scopes:
                review_meta = {"scope": scopes[ident], "review": "supported", "review_provenance": "model"}
            elif ident in challenged:
                review_meta = {"scope": challenged[ident].get("scope") or "unknown", "review": "challenged", "review_provenance": "model"}
            technologies.append({"name": found["name"], "category": found.get("category") or "tecnologia",
                                 "source": (sign.get("path") or "") + (f":{sign['line']}" if sign.get("line") else ""),
                                 **({"version": next(iter(installed_versions[ident]))} if len(installed_versions[ident]) == 1 else {}),
                                 "unit": root, "state": "recognized", **review_meta,
                                 **({"mark": ident} if ident in logos else {})})
        for sug in module.get("suggested_technologies") or ():
            cited = (sug.get("cited") or [{}])[0]
            cite_src = (cited.get("path") or "") + (f":{cited['line']}" if cited.get("line") else "")
            technologies.append({
                "name": sug["name"],
                "category": sug.get("category") or "tecnologia",
                "source": cite_src,
                "unit": root,
                "state": "inferred",
                "provenance": "model",
                "scope": sug.get("scope") or "unknown",
                **({"mark": sug["id"]} if sug.get("id") in logos else {}),
            })
        technologies.extend({"name": tool["tool"], "category": "toolchain", "version": tool.get("version") or "",
                             "source": tool["declared_in"], "unit": root, "state": "declared"}
                            for tool in module.get("toolchains", []))
    for service in stack.get("configured_services", []):
        for root in sorted(service_roots.get((service["name"], service["declared_in"]), {""})):
            technologies.append({"name": service["name"], "category": "servizio configurato",
                                 "source": service["declared_in"], "unit": root, "state": "configured",
                                 **({"image": service["image"]} if service.get("image") else {})})
    for registry in stack.get("image_registries", []):
        host = registry["host"]
        label = "Docker Hub" if host in DOCKER_HUB_HOSTS else "GitHub Container Registry" if host == "ghcr.io" else host
        basis = "predefinito" if registry["basis"] == "default" else "esplicito"
        site = registry["path"] + (f":{registry['line']}" if registry.get("line") else "")
        owners = service_roots.get((registry.get("service"), registry.get("declared_in")), {""})
        for root in sorted(owners):
            technologies.append({"name": label, "category": "service", "state": "configured", "unit": root,
                                 "source": f"{site} · registro immagini {basis} ({host})"})
    for unit in units:
        parents = [other for other in units if other is not unit and other["root"] != unit["root"]
                   and inside(unit["root"], other["root"])]
        unit["parent"] = max(parents, key=lambda other: len(other["root"]))["id"] if parents else None
    by_file, by_name = _file_signs(stack["technologies"], logos), _mark_by_name(logos)

    def file_row(path: str, header: dict) -> dict:
        name = header.get("language")
        mark = _file_mark(path, name, by_file, by_name)
        return {"path": path, "language": NAMES.get(name, name.capitalize()) if name else "",
                "lines": header.get("lines"), "status": header.get("status") or "", "symbols": symbols.get(path, 0),
                "imports": len(header.get("imports") or ()), **({"mark": mark} if mark else {})}

    def excluded_row(item: dict) -> dict:
        mark = _file_mark(item["path"], None, by_file, by_name)
        return {"path": item["path"], "why": item["why"], **({"mark": mark} if mark else {})}

    languages = Counter(header["language"] for header in files.values() if header.get("language"))
    return {"files": [file_row(path, header) for path, header in sorted(files.items())],
            "excluded": [excluded_row(item) for item in excluded], "units": units, "technologies": technologies,
            "languages": [{"name": NAMES.get(name, name.capitalize()), "files": count}
                          for name, count in sorted(languages.items(), key=lambda item: (-item[1], item[0]))]}


def graph(envelope: dict) -> dict:
    """The envelope's files grouped into nodes, and the relations between groups with their counts and sites."""
    grouping, entities, files, nodes, owner = _top(envelope)
    _lift_system_nodes(envelope, entities, nodes, owner)
    return {"grouping": grouping, "nodes": sorted(nodes.values(), key=lambda node: node["name"]),
            "edges": _edges(envelope["relations"], nodes, owner), "files": len(files),
            "symbols": sum(item["type"] == "symbol" for item in entities.values()),
            "unassigned": _unassigned(entities, files, owner), "gaps": envelope.get("gaps", []),
            "meta": envelope.get("meta", {})}


def _has_persone(envelope: dict) -> bool:
    """Whether `envelope` carries UI nodes of nature `persone` (`applicazione` or `schermata`)."""
    # An unseen host application is an external entity. Its species still puts it on the people level
    # in _node_level, so view() must include that level when flow() addresses its edges.
    return any(item.get("type") in ("applicazione", "schermata") or item.get("species") in ("applicazione", "schermata")
               for item in envelope.get("entities", ()))


def _node_level(item: dict) -> str:
    if item["kind"] in ("applicazione", "schermata") or item.get("species") in ("applicazione", "schermata", "attore"):
        return "persone"
    if item["location"] == "external" and item["kind"] != "technology":
        return "fisico"
    return "codice"


def levels(names: list | None) -> tuple:
    """The natures a request names (`system_levels.natures_asked`), in their order,
    both of BUILT when it names none: another one of the list is not built in the app yet, and is refused rather than
    served as the code's; `fisico` (the external nodes and their uses) is built only beside `codice`, which gives it
    the groups that use them."""
    if names is None:
        return BUILT
    if not isinstance(names, list) or not names or not all(isinstance(name, str) for name in names):
        raise ValueError("levels is a JSON list of levels")
    asked = natures_asked(names)
    for name in asked:
        if name not in SUPPORTED_LEVELS:
            raise ValueError(f"the level {name!r} is not built in the app yet: it builds {', '.join(SUPPORTED_LEVELS)}")
    if "fisico" in asked and "codice" not in asked:
        raise ValueError("the level 'fisico' is built in the app only beside 'codice'")
    return tuple(name for name in NATURES if name in asked)


def _envelope_profiles(envelope: dict) -> list[str]:
    """Sorted distinct profile names declared or referenced in `envelope`."""
    names = {item["profile"] for item in (envelope.get("profiles") or ()) if isinstance(item, dict) and item.get("profile")}
    names.update(item["profile"] for item in (envelope.get("relations") or ()) if item.get("profile"))
    for fl in envelope.get("flows") or ():
        names.update(v["profile"] for v in (fl.get("variants") or ()) if v.get("profile"))
        names.update(s["profile"] for s in (fl.get("steps") or ()) if s.get("profile"))
    return sorted(names)


def _deployments(envelope: dict, profile: str) -> list[dict]:
    """What `profile` deploys, per tool that declares it (`profile_flows.deployment`): its workloads, Services and
    built artifacts, each tied to the module that builds its image; a declaration with none of them is left out."""
    keys = ("workloads", "services", "artifacts")
    return [{key: item[key] for key in ("tool", "declared_in", *keys) if key in item}
            for item in envelope.get("profiles") or ()
            if isinstance(item, dict) and item.get("profile") == profile and any(key in item for key in keys)]


def _check_profile(profile: str | None) -> str | None:
    if profile is None:
        return None
    if not isinstance(profile, str) or not profile.strip():
        raise ValueError("profile is a non-empty name")
    return profile


def view(envelope: dict, groups: tuple = (), shown: tuple | None = None, symbols_of=None, natures: list | None = None,
         mode: str = "highlight", profile: str | None = None) -> dict:
    """The graph at the levels `shown` (`levels`) with `groups` open in place: the first grouping's nodes, each open
    group replaced by what it holds (a module or a directory its directories and files, `_contents`; a file its
    outermost symbols, read for that file only by `symbols_of(path)`, and a symbol those its lines hold, `_nested`),
    each node with its `level` and the open `group` that holds it, a first-level group, and its frame when open, with
    its stack (`_stack`); without `fisico` no external node nor its arrows. The edges are the envelope's
    relations lifted to the node that shows each end now (`_edges`), and an open file's calls between its symbols
    (`_calls`) in place of its file-to-file
    calls; a relation with no finer end (a module's own, a file's import) stays on its open group, which `open` lists
    with its parent so that it is drawn around what it holds. So a summary arrow becomes the arrows that make it up,
    with their counts, status and evidence, and the gaps stay. An asked id the graph does not show, or that holds
    nothing to open (an external node, a symbol holding no other), is refused, ending with the id. Each node and open
    group carries its `natures` (`_natures`) and each edge the `families` of the kinds it counts (`_families`), so that
    a page colours them without a table of its own.

    `natures` (`system_levels.natures_asked`) filters the same view, computed with the opening and never opening a
    group (`_filter`). `highlight` dims other nodes. `hide` contracts paths through them, retaining dense
    junctions as dim nodes. A nature no node has is `absent`.

    With `profile`, only relations common to all profiles (`profile` absent/None) or matching `profile` enter the view;
    without `profile`, every profile's relations remain visible, kept distinct per profile. With `profile`, what it
    deploys (`_deployments`) comes too."""
    if mode not in MODES:
        raise ValueError(f"mode is one of {', '.join(MODES)}")
    profile = _check_profile(profile)
    asked = None if natures is None else natures_asked(natures)
    effective_shown = (("persone", "codice", "fisico") if _has_persone(envelope) else BUILT) if shown is None else shown
    include_ui = "persone" in effective_shown
    grouping, entities, files, nodes, owner, holder, opened, read = _open(
        envelope, groups, symbols_of, include_ui=include_ui
    )
    unassigned = _unassigned(entities, files, owner)
    nodes = {ref: {**item, "level": _node_level(item), "group": holder[ref], "natures": _natures(item, entities)}
             for ref, item in nodes.items()}
    nodes = {ref: item for ref, item in nodes.items() if item["level"] in effective_shown}
    if envelope.get("passive"):
        from daodan.core import passive
        passive.present(envelope, nodes)
    ends = {**nodes, **{group["id"]: group for group in opened}}
    relations = _view_relations(envelope, read, profile)
    edges = _edges(relations, ends, owner)
    gaps = [*envelope.get("gaps", []), *(gap for found in read.values() for gap in found["gaps"])]
    filtered = {}
    if asked is not None:
        frame_parents = {group["id"]: group["parent"] for group in opened}
        nodes, edges, absent, lost = _filter(nodes, edges, set(frame_parents), entities, asked, mode,
                                             frame_parents=frame_parents)
        gaps += lost
        filtered = {"natures": asked, "mode": mode, "absent": absent}
    profs = _envelope_profiles(envelope)
    deployed = _deployments(envelope, profile) if profile is not None else []
    return {"levels": list(effective_shown), **filtered,
            **({"profile": profile} if profile is not None else {}),
            **({"deployments": deployed} if deployed else {}),
            **({"profiles": profs} if profs else {}),
            "grouping": grouping, "open": opened,
            "nodes": sorted(nodes.values(), key=lambda item: item["name"]),
            "edges": edges, "files": len(files), "unassigned": unassigned, "gaps": gaps,
            "meta": envelope.get("meta", {})}


def _natures(node: dict, entities: dict) -> list[str]:
    """A node's natures (`node_model.natures`): «Tecnologie» and a block of a large group (`more`) have those of
    what they hold (`_held`)."""
    species = node.get("species") or node_model.species_of({"type": node["kind"], "node_type": node.get("node_type")})
    if species == "gruppo":
        return node_model.natures("gruppo", contained=_held(node, entities))
    return node_model.natures(species, node["location"])


def _families(counts: dict) -> list[str]:
    """Only classify an arrow when every kind it counts has a known family."""
    found = {node_model.edge_family(kind) for kind in counts}
    if None in found:
        return []
    return [family for family in node_model.EDGE_FAMILIES if family in found]


def _held(node: dict, entities: dict) -> list[list[str]]:
    """The natures of each thing a closed node holds that the graph knows without reading: its files, unless it is
    one, and its members (a symbol's outline is read only when its file opens)."""
    files = [] if node["kind"] == "file" else node["files"]
    members = [_natures(_node(entities[ref], entities[ref]["name"]), entities) if ref in entities else ["codice"]
               for ref in node.get("members", ())]
    return [["codice"]] * len(files) + members


def _junctions(edges, visible):
    """Keep the original connector when its visible ancestors and descendants would expand into a dense bipartite graph.

    Uses condensation-DAG reachability (`graph_algorithms.condensation_reachability`) so multi-hop hidden adapter layers
    around a central hub cannot bypass bipartite fan-in × fan-out detection.
    """
    profiles = defaultdict(list)
    for edge in edges:
        if edge["source"] not in visible or edge["target"] not in visible:
            profiles[edge.get("profile")].append(edge)
    common = profiles.pop(None, [])
    for specific in profiles.values() or [()]:
        incoming, outgoing = defaultdict(set), defaultdict(set)
        hidden_out, hidden_in = defaultdict(set), defaultdict(set)
        hidden_nodes: set[str] = set()
        hidden_edges: list[tuple[str, str]] = []
        for edge in chain(common, specific):
            source, target = edge["source"], edge["target"]
            if source in visible and target in visible:
                continue
            if source in visible:
                incoming[target].add(source)
                hidden_nodes.add(target)
            elif target in visible:
                outgoing[source].add(target)
                hidden_nodes.add(source)
            else:
                hidden_nodes.add(source)
                hidden_nodes.add(target)
                hidden_out[source].add(target)
                hidden_in[target].add(source)
                hidden_edges.append((source, target))
        if not hidden_nodes:
            continue
        vis_in, vis_out = graph_algorithms.condensation_reachability(
            hidden_nodes, hidden_edges, incoming, outgoing
        )
        for node in hidden_nodes:
            left = vis_in.get(node, set())
            right = vis_out.get(node, set())
            if len(left) < 2 or len(right) < 2:
                continue
            pairs = len(left) * len(right) - len(left & right)
            if pairs <= max(BLOCK, len(left) + len(right)):
                continue
            in_branches = len(incoming[node]) + sum(1 for pred in hidden_in[node] if vis_in.get(pred))
            out_branches = len(outgoing[node]) + sum(1 for succ in hidden_out[node] if vis_out.get(succ))
            if in_branches >= 2 or out_branches >= 2:
                yield node


def _enclosing_frame(ref: str, nodes: dict, frames: set, frame_parents: dict) -> str | None:
    cur = nodes.get(ref, {}).get("group")
    while cur is not None:
        if cur in frames:
            return cur
        cur = frame_parents.get(cur)
    return None


def _anchor_steps(steps: list[dict], holder: dict) -> list[dict]:
    """Anchor the first and last components of each open frame, including internal cycles."""
    internal = defaultdict(set)
    for step in steps:
        src, dst = step["from"], step["to"]
        if holder.get(src) and holder[src] == holder.get(dst):
            internal[src].add(dst)
    members = set(internal).union(*internal.values())
    components = graph_algorithms.strongly_connected_components(members, internal.__getitem__)
    component = {ref: group[0] for group in components for ref in group}
    incoming, outgoing = set(), set()
    for src, targets in internal.items():
        for dst in targets:
            if component[src] != component[dst]:
                outgoing.add(component[src])
                incoming.add(component[dst])

    anchored = []
    for step in steps:
        src, dst = step["from"], step["to"]
        through = list(step["through"])
        if holder.get(src) and component.get(src) not in incoming:
            through.append(src)
            src = holder[src]
        if holder.get(dst) and component.get(dst) not in outgoing:
            through.append(dst)
            dst = holder[dst]
        if src != dst:
            anchored.append({**step, "from": src, "to": dst, "through": through})
    return anchored


def _projected_edge(arrow: dict, by_id: dict) -> dict:
    parts = [by_id[item["edge"]] for item in arrow["proof"]]
    status, profile, conflict = arrow["status"], arrow.get("profile"), arrow.get("conflict")
    condition = arrow.get("condition")
    suffix = (f" {status}" if status != "confirmed" or conflict else "") + (" conflict" if conflict else "")
    counts: Counter = Counter()
    for part in parts:
        counts.update(part["counts"])
    gens = {g for part in parts for g in part.get("generators", ())}
    provs = {part["provenance"] for part in parts if part.get("provenance")}
    return {"id": f"{arrow['from']}->{arrow['to']} via{suffix}" + (f" @{profile}" if profile else ""),
            "source": arrow["from"], "target": arrow["to"], "counts": dict(counts), "families": _families(counts),
            "status": status,
            **({"profile": profile} if profile else {}),
            **({"condition": condition} if condition else {}),
            **({"generators": [g for g in edge_view.GENERATORS if g in gens]} if gens else {}),
            **({"provenance": next(iter(provs))} if len(provs) == 1 else {}),
            "evidence": list(islice((site for part in parts for site in part["evidence"]), EVIDENCE)),
            "relations": list(dict.fromkeys(ref for part in parts for ref in part["relations"])),
            "through": arrow["through"], "steps": parts, **({"conflict": True} if conflict else {})}


def _merge_grades(arrows: list[dict]) -> list[dict]:
    """Projected arrows grouped as `_edge_key` groups relations: `confirmed` and `inferred` share one arrow with the
    weaker status; `uncertain`, `observed`, `declared` and each status in conflict stay apart."""
    merged: dict[tuple, dict] = {}
    for arrow in arrows:
        status, conflict = arrow["status"], bool(arrow.get("conflict"))
        family = status if conflict or status in ("uncertain", "observed", "declared") else ""
        key = (arrow["from"], arrow["to"], family, arrow.get("profile"), conflict)
        found = merged.get(key)
        if found is None:
            merged[key] = {**arrow, "proof": list(arrow["proof"]), "through": list(arrow["through"])}
            continue
        found["status"] = min(found["status"], status, key=node_model.certainty)
        found["proof"] = list({item["edge"]: item for item in found["proof"] + arrow["proof"]}.values())
        found["through"] = list(dict.fromkeys(found["through"] + arrow["through"]))
        if found.get("condition") != arrow.get("condition"):
            found.pop("condition", None)
    return list(merged.values())


def _filter(nodes: dict, edges: list, frames: set, entities: dict, asked: list, mode: str,
            *, frame_parents: dict | None = None) -> tuple:
    """The view filtered by the natures `asked`, never opening a group: a node is admitted when it has one of them,
    and a closed node holding admitted ones says how many (`lit`). `highlight` keeps every node and dims (`dim`)
    those neither admitted nor lit. `hide` keeps admitted or lit nodes and draws an arrow between two of them
    (or an open group's frame) through hidden nodes as `system_levels._contract` does (`through`, and the arrows it
    passes in `steps`, with their sites), its grade the weakest (`GRADES`). Dense junctions stay dim. The natures
    no node has nor holds are `absent`."""
    own = {ref: set(_natures(item, entities)) for ref, item in nodes.items()}
    held = {ref: _held(item, entities) for ref, item in nodes.items()}
    lit = {ref: sum(bool(set(found) & set(asked)) for found in held[ref]) for ref in nodes}
    absent = [nature for nature in asked
              if not any(nature in own[ref] or any(nature in found for found in held[ref]) for ref in nodes)]
    admitted = {ref for ref in nodes if own[ref] & set(asked) or lit[ref]}
    shown = {ref: {**item, **({"lit": lit[ref]} if lit[ref] else {}), **({} if ref in admitted else {"dim": True})}
             for ref, item in nodes.items() if mode == "highlight" or ref in admitted}
    if mode == "highlight":
        return shown, edges, absent, []
    visible = admitted | frames
    junctions = set(_junctions(edges, visible))
    for ref in sorted(junctions):
        if ref in nodes:
            shown[ref] = {**nodes[ref], "dim": True}
    visible.update(junctions)
    kept = [edge for edge in edges if edge["source"] in visible and edge["target"] in visible]
    by_id = {edge["id"]: edge for edge in edges}
    steps = [{"from": edge["source"], "to": edge["target"], "data": "", "asserts": [], "via": [], "through": [],
              "status": edge["status"], "conflict": edge.get("conflict"), "profile": edge.get("profile"),
              "condition": edge.get("condition"), "proof": [{"edge": edge["id"]}]}
             for edge in edges if edge["source"] not in visible or edge["target"] not in visible]
    arrows, gaps = _contract(visible, steps, set(), GRADES)
    if frames:
        holder_of = {ref: _enclosing_frame(ref, nodes, frames, frame_parents or {})
                     for ref in nodes if ref not in visible}
        certified = {item["edge"] for arrow in arrows for item in arrow["proof"]}
        residual = [step for step in steps if step["proof"][0]["edge"] not in certified]
        if residual and any(holder_of.values()):
            frame_arrows, frame_gaps = _contract(visible, _anchor_steps(residual, holder_of), set(), GRADES)
            arrows.extend(frame_arrows)
            gaps.extend(frame_gaps)
    seen_ids = {edge["id"] for edge in kept}
    for arrow in _merge_grades(arrows):
        proj = _projected_edge(arrow, by_id)
        if proj["id"] not in seen_ids:
            seen_ids.add(proj["id"])
            kept.append(proj)
    lost = [{"refs": [end for end in (gap["from"], gap["to"]) if end], "reason": gap["reason"]} for gap in gaps]
    return shown, sorted(kept, key=lambda edge: edge["id"]), absent, lost


def _flow_display(item: dict, entities: dict) -> tuple[str, str, str | None]:
    entry = item.get("entry") or ""
    entry_name = entities.get(entry, {}).get("name") or entry
    site = f"{item['site']}:{item['column']}" if item.get("site") and item.get("column") is not None else item.get("site")
    head = item.get("event") or item.get("shape") or entry_name
    name = item.get("label") or " · ".join(part for part in (head, site) if part)
    return entry, name, site


def _flow_slice(flow, profile):
    """The same profile and stopping conditions for the list and the detail, including older saved maps."""
    variant = next((v for v in flow.get("variants") or () if v.get("profile") == profile), None) if profile else None
    selected = variant or flow
    steps = selected["steps"]
    if profile and not variant:
        steps = [step for step in steps if step.get("profile") in (None, profile)]
    gaps = selected.get("gaps", flow.get("gaps", []))
    complete = selected.get("complete", flow.get("complete")) is True and not gaps
    return steps, gaps, complete and not any(edge_view.uncertainty(step) for step in steps)


def flows_list(envelope: dict, profile: str | None = None) -> dict:
    """Summary list of the envelope's flows (for `/api/flow` and `/api/app/flow` without `id`): ref, display name,
    entry ref, entry_kind, complete flag, step count, plus optional site, variants and divergence count."""
    profile = _check_profile(profile)
    entities = {item["ref"]: item for item in envelope.get("entities", [])}
    rows = []
    for item in envelope.get("flows", []):
        entry, name, site = _flow_display(item, entities)
        variants = item.get("variants") or []
        steps, _, complete = _flow_slice(item, profile)
        rows.append({
            "ref": item["ref"],
            "name": name,
            "entry": entry,
            "entry_kind": item["entry_kind"],
            "complete": complete,
            "steps": len(steps),
            **({"site": site} if site else {}),
            **({"variants": [{"name": v["name"], "profile": v.get("profile"), "condition": v.get("condition")}
                             for v in variants]} if variants else {}),
            **({"divergences": len(item["divergences"])} if item.get("divergences") else {}),
        })
    profs = _envelope_profiles(envelope)
    return {"flows": rows,
            **({"profile": profile} if profile is not None else {}),
            **({"profiles": profs} if profs else {})}


def _flow_context(
    envelope: dict,
    groups: tuple = (),
    symbols_of=None,
    profile: str | None = None,
    natures: list | None = None,
    mode: str = "highlight",
) -> dict:
    """Precompute shared graph opening, edge indexes and flow step pool once across flows of one envelope."""
    profile = _check_profile(profile)
    if mode not in MODES:
        raise ValueError(f"mode is one of {', '.join(MODES)}")
    asked = None if natures is None else natures_asked(natures)
    include_ui = _has_persone(envelope)
    _, entities, _, nodes, owner, holder, opened, read = _open(
        envelope, groups, symbols_of, include_ui=include_ui
    )
    ends = {**nodes, **{group["id"]: group for group in opened}}
    relations = _view_relations(envelope, read, profile)
    by_ends = _index_step_edges(relations, ends, owner)
    projected_map: dict[str, list[dict]] = defaultdict(list)
    visible_edge_ids: set[str] | None = None
    if asked is not None and mode == "hide":
        effective_shown = ("persone", "codice", "fisico") if include_ui else BUILT
        view_nodes = {r: {**item, "level": _node_level(item), "group": holder[r]} for r, item in nodes.items()}
        view_nodes = {r: item for r, item in view_nodes.items() if item["level"] in effective_shown}
        view_ends = {**view_nodes, **{group["id"]: group for group in opened}}
        pre_edges = _edges(relations, view_ends, owner)
        frame_parents = {group["id"]: group["parent"] for group in opened}
        _, hide_edges, _, _ = _filter(
            view_nodes, pre_edges, set(frame_parents), entities, asked, "hide", frame_parents=frame_parents
        )
        visible_edge_ids = {e["id"] for e in hide_edges}
        for h_edge in hide_edges:
            for part in h_edge.get("steps") or ():
                projected_map[part["id"]].append(h_edge)
    pool = list({
        (item["source"], item["target"], item["type"], item["site"], item.get("profile")): item
        for other in envelope.get("flows", []) for item in other["steps"]
        if (profile is None or item.get("profile") in (None, profile)) and not edge_view.uncertainty(item)
    }.values())
    flows_by_ref = {item["ref"]: item for item in envelope.get("flows", [])}
    return {
        "profile": profile, "nodes": nodes, "owner": owner, "ends": ends, "by_ends": by_ends,
        "projected_map": projected_map, "visible_edge_ids": visible_edge_ids,
        "pool": pool, "flows_by_ref": flows_by_ref,
    }


def flows_all(
    envelope: dict,
    groups: tuple = (),
    symbols_of=None,
    profile: str | None = None,
    natures: list | None = None,
    mode: str = "highlight",
) -> list[dict]:
    """Project every flow in `envelope`, computing `_open`, edge indexes and the shared step pool once."""
    ctx = _flow_context(envelope, groups, symbols_of, profile, natures, mode)
    return [flow(envelope, item["ref"], groups, symbols_of, profile, natures, mode, _context=ctx)
            for item in envelope.get("flows", [])]


def flow(
    envelope: dict,
    ref: str,
    groups: tuple = (),
    symbols_of=None,
    profile: str | None = None,
    natures: list | None = None,
    mode: str = "highlight",
    *,
    _context: dict | None = None,
) -> dict:
    """The envelope's flow `ref` step by step with `groups` open in place (`_open`, as `view` opens them).

    Each step, in the order the flow was followed (`n`), goes from `source` to `target` as the graph shows its ends
    now (a symbol's file, a file's closed group; the same node at both ends is a step inside it), names the step that
    reached its source (`parent`, none from the entry), and keeps the arc it was (`relation`: ends, type, origin,
    site) and its site (`proof`, plus any profile configuration site). A step carries `profile` only where a
    profile source establishes it, and `condition` where that source or a reference gives one; common steps omit both
    keys. In a flow whose succession was read in the
    source, `next` lists what follows a step (`to`, `site`, and `when`, `else` or the `gap` of an unknown condition),
    is empty where the flow ends and absent where nobody verified it, and `parent` is the first step that leads to it.
    With `profile`, selects the matching profile variant (or filters steps to common + `profile`); without `profile`, returns all profiles' steps together with any
    `variants` and `divergences`. With `natures` and `mode="hide"`, `step["edge"]` resolves onto the projected `via`
    arrow of the hidden-node view. Each closed node the flow crosses (`groups`) lists where it enters (`entries`) and
    leaves (`exits`): the step and its end inside. A closed group summarises its arrows, and reads as a path from what
    enters it to what it reaches: `to_prove` lists each such path (a step of the flow into the group, then an arc of
    the envelope's flows out of it) where no arc inside the group joins the end entered to the end that leaves, the
    rule of `system_levels._contract`; with one such arc the flow follows it and the path is its steps."""
    from daodan.core.visual import _site
    if _context is None:
        profile = _check_profile(profile)
        if mode not in MODES:
            raise ValueError(f"mode is one of {', '.join(MODES)}")
        if not any(item["ref"] == ref for item in envelope.get("flows", [])):
            raise ValueError(f"the run has no flow {json.dumps(ref, ensure_ascii=False)}")
        ctx = _flow_context(envelope, groups, symbols_of, profile, natures, mode)
    else:
        ctx = _context
        profile = ctx["profile"]
    found = ctx["flows_by_ref"].get(ref)
    if found is None:
        raise ValueError(f"the run has no flow {json.dumps(ref, ensure_ascii=False)}")
    nodes = ctx["nodes"]
    owner = ctx["owner"]
    ends = ctx["ends"]
    by_ends = ctx["by_ends"]
    projected_map = ctx["projected_map"]
    visible_edge_ids = ctx["visible_edge_ids"]

    def seen(end: str) -> str:
        if end in owner or not end.startswith("symbol:"):
            return owner.get(end, end)
        file = "file:" + end[len("symbol:"):].split("::", 1)[0]
        return owner.get(file, file)

    variants = found.get("variants") or []
    raw_steps, flow_gaps, complete = _flow_slice(found, profile)
    steps, reached, crossed = [], {}, {}
    for n, step in enumerate(raw_steps, 1):
        source, target = seen(step["source"]), seen(step["target"])
        proof = [_site(step["site"])]
        if step.get("profile_site"):
            cfg_site = _site(step["profile_site"])
            if cfg_site not in proof:
                proof.append(cfg_site)
        edge_id, edge_reason = _match_step_edge(step, source, target, proof, ends, by_ends)
        if edge_id is not None and visible_edge_ids is not None and edge_id not in visible_edge_ids:
            cands = projected_map.get(edge_id, ())
            if step.get("profile"):
                cands = [c for c in cands if c.get("profile") == step["profile"]] or cands
            if len(cands) > 1:
                cands = [c for c in cands if bool(c.get("conflict")) == bool(step.get("conflict"))] or cands
            if len(cands) == 1:
                edge_id, edge_reason = cands[0]["id"], None
            elif cands:
                edge_id, edge_reason = None, "più frecce proiettate portano lo stesso passo"
            else:
                edge_id, edge_reason = None, "nascosto dal filtro per natura"
        steps.append({"n": n, "parent": reached.get(step["source"]), "source": source, "target": target,
                      "edge": edge_id,
                      **({"edge_reason": edge_reason} if edge_id is None and edge_reason else {}),
                      "relation": step, "proof": proof,
                      **({"profile": step["profile"]} if step.get("profile") else {}),
                      **({"condition": step["condition"]} if step.get("condition") else {})})
        if edge_view.uncertainty(step):
            continue  # shown as a barrier, never a parent or proof of crossing a group
        reached.setdefault(step["target"], n)
        if source != target:
            for end, side, held in ((target, "entries", step["target"]), (source, "exits", step["source"])):
                if end in nodes and end != held:
                    crossed.setdefault(end, {"id": end, "name": nodes[end]["name"], "entries": [], "exits": []})[side].append(
                        {"step": n, "end": held})
    # A profile that leaves steps out renumbers them: the declared succession holds only for the whole flow.
    if found.get("succession") and len(raw_steps) == len(found["steps"]):
        first: dict[int, int] = {}
        for item in found["succession"]:
            if "next" in item:
                steps[item["step"] - 1]["next"] = item["next"]
            for follower in item.get("next", ()):
                first.setdefault(follower["to"], item["step"])
        for step in steps:
            step["parent"] = first.get(step["n"])
    pool = ctx["pool"]
    to_prove = []
    for group in sorted(crossed):
        inner = {end for item in pool for end in (item["source"], item["target"]) if seen(end) == group}
        arcs = defaultdict(set)
        for item in pool:
            if item["source"] in inner and item["target"] in inner:
                arcs[item["source"]].add(item["target"])

        paths: dict[tuple, dict] = {}
        for entry in crossed[group]["entries"]:
            first = steps[entry["step"] - 1]
            for item in pool:
                if item["source"] in inner and seen(item["target"]) != group:
                    path = paths.setdefault((first["source"], seen(item["target"])), {"enters": set(), "leaves": set(), "joined": False})
                    path["enters"].add(entry["end"])
                    path["leaves"].add(item["source"])
                    path["joined"] = path["joined"] or _joined(arcs, entry["end"], item["source"])
        to_prove += [{"group": group, "from": start, "to": stop, "enters": sorted(path["enters"]),
                      "leaves": sorted(path["leaves"]),
                      "reason": f"no arc inside {group} joins what enters it to what leaves it"}
                     for (start, stop), path in sorted(paths.items()) if not path["joined"]]
    shown_divergences = [
        {
            "node": div["node"],
            "shown_node": seen(div["node"]),
            "site": div["site"],
            "branches": [
                {**branch, "shown_target": seen(branch["target"])}
                for branch in div["branches"]
            ],
        }
        for div in (found.get("divergences") or ())
    ]
    return {"flow": ref, "entry": seen(found["entry"]), "complete": complete, "steps": steps,
            "evidence_summary": flow_evidence.summary(raw_steps, flow_gaps),
            **({"profile": profile} if profile is not None else {}),
            **({"variants": [{"name": v["name"], "profile": v.get("profile"), "condition": v.get("condition")}
                             for v in variants]} if variants else {}),
            **({"divergences": shown_divergences} if shown_divergences else {}),
            "groups": [crossed[group] for group in sorted(crossed)], "to_prove": to_prove, "gaps": flow_gaps}


def _block(group: str, block: int, children: dict, rest: dict) -> dict:
    """The `children` of `group` a view shows at once: all of them up to BLOCK, else the first BLOCK by name and a
    node `more:<group>#<block>` «altri N» holding the others (their files, and the members of those without files),
    which `rest` keeps until it opens. No child is lost: the blocks add up to the children."""
    if len(children) <= BLOCK:
        return children
    order = sorted(children, key=lambda ref: (children[ref]["name"], ref))
    shown, left = {ref: children[ref] for ref in order[:BLOCK]}, {ref: children[ref] for ref in order[BLOCK:]}
    ref = f"more:{group}#{block}"
    rest[ref] = (group, block, left)
    members = [member for child, item in left.items() if not item["files"]
               for member in (child, *item.get("members", ()))]
    shown[ref] = {**_node({"ref": ref, "type": "more"}, f"altri {len(left)}", "confirmed"),
                  "files": [path for item in left.values() for path in item["files"]],
                  **({"members": members} if members else {})}
    return shown


def _joined(arcs: dict, start: str, stop: str) -> bool:
    """Whether the `arcs` (end to the ends it reaches) lead from `start` to `stop`."""
    return stop in graph_algorithms.reachable([start], arcs.__getitem__)


def _screen_flows(item: dict, flows_by_ref: dict[str, dict], entities: dict) -> list[dict]:
    """Summary rows of the flows attached to a `schermata` entity, for the side inspector."""
    rows: list[dict] = []
    for ref in item.get("flows") or ():
        fl = flows_by_ref.get(ref)
        if fl is None:
            rows.append({"ref": ref, "name": ref, "entry": "", "entry_kind": "", "complete": False, "steps": 0})
            continue
        entry, name, site = _flow_display(fl, entities)
        rows.append({
            "ref": ref,
            "name": name,
            "entry": entry,
            "entry_kind": fl.get("entry_kind") or "",
            "complete": bool(fl.get("complete")),
            "steps": len(fl.get("steps") or ()),
            **({"event": fl["event"]} if fl.get("event") else {}),
            **({"site": site} if site else {}),
        })
    return rows


def _open(envelope: dict, groups, symbols_of, *, include_ui: bool = False) -> tuple:
    """The first grouping's nodes with `groups` open in place (`view`): grouping, entities, files, the nodes in view,
    the node that shows each end (`owner`), the open group holding each node (`holder`), the open groups in the
    order they opened, and the files read by `symbols_of`. A group holding more than BLOCK opens on a block of them
    and a node «altri N» (`_block`), which opens on the next block in its place; its children are the group's. An
    asked id the graph does not show, or that holds nothing to open, is refused, ending with the id."""
    grouping, entities, files, nodes, owner = _top(envelope, include_ui=include_ui)
    flows_by_ref = {fl["ref"]: fl for fl in envelope.get("flows", ())} if include_ui else {}
    holder, top, opened, read, under, rest = dict.fromkeys(nodes), {ref: ref for ref in nodes}, [], {}, {}, {}
    pending = sorted(set(groups))
    while pending:
        ref = next((item for item in pending if item in nodes), pending[0])
        node = nodes.pop(ref, None)
        if node is None or not (node["files"] or node.get("members")):
            raise ValueError(f"the graph shows no group to open: {json.dumps(ref, ensure_ascii=False)}")
        pending.remove(ref)
        if node["kind"] == "more":
            group, block, children = rest.pop(ref)
            children, parent = _block(group, block + 1, children, rest), holder[ref]
        else:
            if node["kind"] == "file":
                path = node["files"][0]
                read[path] = symbols_of(path)
                under.update(_nested(ref, read[path], entities))
            if node["kind"] in ("file", "symbol"):
                children = under.get(ref, {})
            elif node["kind"] in ("group", "applicazione"):  # «Tecnologie» or a UI application's screens
                children = {}
                for member in node.get("members", ()):
                    child = _node(entities[member], entities[member]["name"])
                    if entities[member].get("type") == "schermata":
                        child["flows"] = _screen_flows(entities[member], flows_by_ref, entities)
                    children[member] = child
            else:
                children = _contents(top[ref], node["files"], entities)
            children, parent = _block(ref, 1, children, rest), ref
            opened.append({"id": ref, "name": node["name"], "kind": node["kind"], "species": node["species"],
                           "parent": holder[ref], "natures": _natures(node, entities),
                           # a module its stack, an application its UI metadata
                           **{key: node[key] for key in ("projects", "other_dependencies", "surface", "ui_kind",
                                                         "technology", "root", "analysis_name", "provenance",
                                                         "generators", "field_provenance",
                                                         "module_category", "module_kind", "surfaces", "runnable")
                              if key in node}})
        for child, item in children.items():
            nodes[child], holder[child], top[child] = item, parent, top[ref]
            owner.update((f"file:{path}", child) for path in item["files"])
            owner.update((member, child) for member in (child, *item.get("members", ())))
    _lift_system_nodes(envelope, entities, nodes, owner)
    return grouping, entities, files, nodes, owner, holder, opened, read


def _lift_system_nodes(envelope: dict, entities: dict, nodes: dict, owner: dict) -> None:
    """Lift hidden system-map nodes (`node:*`) to the visible node owning their realizing files/members.

    Leaves `store:*`, `external:*`, and non-code nodes (`attore`, `non visto`) untouched when they hold no code members.
    """
    hidden = {ref for ref in entities if ref.startswith("node:") and ref not in nodes and ref not in owner}
    if not hidden:
        return
    # Local store -> visible owner votes (never writes `store:*` into `owner`, preserving store flow endpoints).
    store_votes: dict[str, Counter] = defaultdict(Counter)
    for rel in envelope.get("relations", ()):
        kind = rel.get("kind")
        src, dst = rel.get("source"), rel.get("target")
        if kind == "writes" and isinstance(dst, str) and dst.startswith("store:") and src in owner:
            store_votes[dst][owner[src]] += 1
        elif kind == "reads" and isinstance(src, str) and src.startswith("store:") and dst in owner:
            store_votes[src][owner[dst]] += 1

    votes: dict[str, Counter] = defaultdict(Counter)
    children_of: dict[str, list[str]] = defaultdict(list)
    for item in envelope.get("memberships", ()):
        member, group = item.get("member"), item.get("group")
        if group not in hidden:
            continue
        if member in owner:
            votes[group][owner[member]] += 1
        elif member in nodes:
            votes[group][member] += 1
        elif isinstance(member, str) and member in store_votes:
            votes[group].update(store_votes[member])
        elif member in hidden:
            children_of[group].append(member)

    lifted: dict[str, str] = {}
    for component in graph_algorithms.strongly_connected_components(hidden, lambda ref: children_of.get(ref, ())):
        while True:
            changed = False
            for ref in component:
                counts = Counter(votes.get(ref, ()))
                for child in children_of.get(ref, ()):
                    if child in lifted:
                        counts[lifted[child]] += 1
                if counts:
                    chosen_owner = min(counts, key=lambda target: (-counts[target], target))
                    if lifted.get(ref) != chosen_owner:
                        lifted[ref] = chosen_owner
                        changed = True
            if not changed or len(component) == 1:
                break

    # Fallback for internal system nodes with root `.` membership (no direct file member edge): lift via proof files.
    for ref in sorted(hidden):
        if ref in lifted or entities[ref].get("location") != "internal":
            continue
        ev_counts: Counter = Counter()
        for site in entities[ref].get("evidence") or ():
            path = site.get("path") if isinstance(site, dict) else None
            if path and f"file:{path}" in owner:
                ev_counts[owner[f"file:{path}"]] += 1
        if ev_counts:
            lifted[ref] = min(ev_counts, key=lambda target: (-ev_counts[target], target))
    owner.update(lifted)


def symbols(envelope: dict, ref: str, symbols_of) -> dict:
    """The inspector's data of the file `ref`, open or not: its symbols with their lines, card freshness and purpose
    (and the type its flows give one), and the calls that start or end at one of them with their sites
    (`_calls`), read for that file only by `symbols_of(path)` (`visual.file_symbols`)."""
    entities = {item["ref"]: item for item in envelope["entities"]}
    if entities.get(ref, {}).get("type") != "file":
        raise ValueError(f"the run has no file {ref!r}")
    found = symbols_of(entities[ref]["path"])
    shown = [{"id": item["ref"], "name": item["name"], "lines": item.get("lines"), "freshness": item.get("freshness"),
              "responsibility": item.get("description") or "", "node_type": entities.get(item["ref"], {}).get("node_type")}
             for item in found["entities"] if item["type"] == "symbol"]
    calls = _calls({entities[ref]["path"]: found})
    return {"file": ref, "symbols": sorted(shown, key=lambda item: ((item["lines"] or [0])[0] or 0, item["name"])),
            "calls": _edges(calls, {end for item in calls for end in (item["source"], item["target"])}, {}),
            "gaps": found["gaps"]}


def _calls(read: dict) -> list:
    """The resolved calls read for some files (`read`, path to `visual.file_symbols`), each once, as relations between
    the innermost symbol whose lines hold each end (the call's site, the callee's first line) or, at a file's top level
    or in a file not read, that file; a call with no symbol at either end is the files' own and left out."""
    spans = {path: [(item["lines"], item["ref"]) for item in found["entities"]
                    if item["type"] == "symbol" and None not in item["lines"]] for path, found in read.items()}
    starts = {key: line for found in read.values() for key, line in found["declarations"].items()}

    def end(path: str, line: int | None) -> str:
        held = [(stop - start, ref) for (start, stop), ref in spans.get(path, []) if line is not None and start <= line <= stop]
        return min(held)[1] if held else f"file:{path}"

    out = []
    calls = {(call["id"], call["target_id"], call.get("confidence"), call.get("resolver")): call
             for found in read.values() for call in found["calls"]}
    for call in calls.values():
        source, target = end(call["file"], call["line"]), end(call["target_id"].split("::")[0], starts.get(call["target_id"]))
        if source != target and (source.startswith("symbol:") or target.startswith("symbol:")):
            status = call.get("confidence") or "confirmed"
            evidence = {"path": call["file"], "line": call["line"]}
            if call.get("conflict") or status == "observed":
                evidence.update({key: call[key] for key in ("resolver", "conflict") if key in call})
            out.append({"ref": f"calls:{source}->{target}", "kind": "calls", "source": source, "target": target, "status": status,
                        "counts": {"calls": 1}, "evidence": [evidence], **({"conflict": True} if call.get("conflict") else {})})
    return out


def _nested(ref: str, found: dict, entities: dict) -> dict:
    """The symbols of the file `ref` (`visual.file_symbols`) as nodes, under what holds each: the innermost other
    symbol whose lines hold its own (not the same lines), else the file; each with its lines, freshness and every
    symbol it holds (`members`). The lines are the outline's, whatever the language."""
    items = {item["ref"]: item for item in found["entities"] if item["type"] == "symbol"}
    spans = {key: tuple(item["lines"]) for key, item in items.items() if None not in (item.get("lines") or [None])}

    def holds(outer: str, inner: str) -> bool:
        return outer in spans and inner in spans and spans[outer] != spans[inner] \
            and spans[outer][0] <= spans[inner][0] and spans[inner][1] <= spans[outer][1]

    under: dict[str, dict] = {}
    for key, item in items.items():
        held = [other for other in spans if holds(key, other)]
        holders = [other for other in spans if holds(other, key)]
        parent = min(holders, key=lambda other: (spans[other][1] - spans[other][0], other)) if holders else ref
        under.setdefault(parent, {})[key] = {**_node({**entities.get(key, {}), **item}, item["name"]),
                                             "lines": item.get("lines"), "freshness": item.get("freshness"),
                                             **({"members": held} if held else {})}
    return under


def _node(item: dict, name: str, status: str | None = None) -> dict:
    species = item.get("species") or node_model.species_of(item)
    return {"id": item["ref"], "name": name, "kind": item["type"], "species": species,
            "location": item.get("location", "internal"),
            "node_type": item.get("node_type"), "mark": item.get("mark"), "status": item.get("status") or status,
            "provenance": item.get("provenance"), "responsibility": item.get("description") or "",
            "evidence": item.get("evidence", []), "files": [],
            **{key: item[key] for key in ("surface", "ui_kind", "technology", "root", "analysis_name",
                                          "module_category", "module_kind", "surfaces", "runnable",
                                          "generators", "field_provenance", "http_error")
               if item.get(key) is not None},
            # a name or a description chosen by hand (`project_file.applied`), and an open conflict on it
            **{key: True for key in ("manual", "conflict") if item.get(key)}}


CODE_GROUPS = ("component", "build", "module", "group")  # code modules and «Tecnologie»; system-map nodes stay out of the code graph
UI_TOP_KINDS = ("applicazione", "dispositivo")  # UI applications (persone) and end-user devices (fisico) shown in `view`
NON_SERVICE_EXTERNALS = ("attore", "dispositivo")  # actors and end-user devices belong to the system map, not external services


def _top(envelope: dict, *, include_ui: bool = False) -> tuple[str, dict, list, dict, dict]:
    """How the graph groups files when it opens (`modules` or `directories`), the entities (with the directories it
    groups by), the files, the groups as nodes with their files, and the group of each file. A framework or a tool
    is a node under «Tecnologie» (`group:technologies`), a group beside the others that does not choose the grouping
    and opens into them; each group also carries the frameworks and libraries its files declare (`projects`), with
    the declaring sites: the closed form of its arrows to them."""
    entities = {item["ref"]: item for item in envelope["entities"]}
    files = sorted(ref for ref, item in entities.items() if item["type"] == "file")
    # Only code modules, «Tecnologie», and external services/infra appear in the code graph; UI nodes (`applicazione`
    # and `dispositivo`) enter `view` only when `include_ui` is true so `graph(envelope)` stays code-only.
    groups = [ref for ref, item in entities.items()
              if item["type"] in CODE_GROUPS
              or (include_ui and item["type"] in UI_TOP_KINDS)
              or (item["type"] == "external" and item.get("node_type") not in NON_SERVICE_EXTERNALS)]
    # an external node holds no file, nor do «Tecnologie» and UI nodes: none chooses the grouping, and all are drawn
    # beside the code groups at either one
    outside = [ref for ref in groups if entities[ref].get("location") == "external" or entities[ref]["type"] in ("group", *UI_TOP_KINDS)]
    owner: dict[str, str] = {}
    if len(groups) - len(outside) >= 2:
        grouping = "modules"
        code_groups = set(groups) - set(outside)
        sizes = Counter(item["group"] for item in envelope["memberships"] if item["group"] in code_groups)
        for item in envelope["memberships"]:  # a file in nested modules belongs to the smallest
            if item["group"] in sizes and item["member"] in entities and entities[item["member"]]["type"] == "file":
                current = owner.get(item["member"])
                if current is None or sizes[item["group"]] < sizes[current]:
                    owner[item["member"]] = item["group"]
    else:
        grouping = "directories"
        sole_modules = [ref for ref in groups if ref not in outside]
        for ref in files:
            parent = PurePosixPath(entities[ref]["path"]).parent.as_posix()
            owner[ref] = f"directory:{parent}"
            if owner[ref] not in entities:
                entities[owner[ref]] = {"ref": owner[ref], "type": "directory", "name": parent, "path": parent}
        dirs = sorted(set(owner.values()))
        # Keep a sole module's `uses` edges (to «Tecnologie» and externals) and stack attached to its directory.
        if len(sole_modules) == 1 and dirs:
            sole = sole_modules[0]
            target_dir = next((owner[f"file:{site['path']}"] for site in (entities[sole].get("evidence") or ())
                               if site.get("path") and f"file:{site['path']}" in owner),
                              "directory:." if "directory:." in dirs else min(dirs, key=lambda d: (d.count("/"), d)))
            owner[sole] = target_dir
        groups = dirs + outside
    nodes = {ref: _node(entities[ref], entities[ref]["name"] if ref in outside or grouping == "modules" else entities[ref]["path"],
                        "confirmed" if grouping == "directories" else None) for ref in groups}
    for ref in files:
        if ref in owner:
            nodes[owner[ref]]["files"].append(entities[ref]["path"])
    member_kinds = ("technology", "schermata") if include_ui else ("technology",)
    for item in envelope["memberships"]:  # «Tecnologie» holds technologies; an application holds its screens until open
        if item["group"] in nodes and entities.get(item["member"], {}).get("type") in member_kinds:
            nodes[item["group"]].setdefault("members", []).append(item["member"])
            owner[item["member"]] = item["group"]
    _stack(envelope["technologies"], entities, nodes, owner)
    return grouping, entities, files, nodes, owner


TILES = ("framework", "library")  # the registry's categories a module shows; a service is a node, a tool neither


def _stack(technologies: list, entities: dict, nodes: dict, owner: dict) -> None:
    """Each group's stack, as the stack step has it (the envelope's `technologies`): the frameworks and libraries of
    the registry one of its files declares, by a package's line or by a file's name (`projects`: the registry id,
    which the mark route takes, name, kind `project`, its `category` and the declaring sites), and the count of its
    other declared packages, known to the registry or not, neither a tile nor a service, which has its node
    (`other_dependencies`). One a line only mentions is not listed."""
    projects: dict[str, dict] = {ref: {} for ref, node in nodes.items()
                                 if node["location"] != "external" and node["kind"] not in ("group", *UI_TOP_KINDS)}
    others: dict[str, set] = {ref: set() for ref in projects}
    shown = {item["id"] for item in technologies if item["category"] in (*TILES, "service")}
    for item in technologies:
        for site in item["evidence"] if item["category"] in TILES else ():
            ref = owner.get(f"file:{site['path']}")
            if ref in projects:
                found = projects[ref].setdefault(item["id"], {"id": item["id"], "name": item["name"], "kind": "project",
                                                              "category": item["category"], "mark": item["id"],
                                                              "evidence": []})
                if site not in found["evidence"]:
                    found["evidence"].append(site)
    by_tile = {item["id"]: item for item in technologies if item["category"] in TILES}
    for entity in entities.values():
        ref = entity["ref"] if entity["ref"] in projects else owner.get(entity["ref"])
        if ref not in projects:
            continue
        for ident in entity.get("technologies") or ():
            if ident in by_tile and ident not in projects[ref]:
                item = by_tile[ident]
                projects[ref][ident] = {"id": item["id"], "name": item["name"], "kind": "project",
                                        "category": item["category"], "mark": item["id"],
                                        "evidence": list(entity.get("evidence") or ())}
    for entity in entities.values():
        for item in entity.get("libraries") or ():
            if isinstance(item, str):
                ref = entity["ref"] if entity["ref"] in projects else (
                    owner.get(f"file:{entity['evidence'][0]['path']}") if entity.get("evidence") else None) or owner.get(entity["ref"])
                if ref in projects and item not in shown:
                    others[ref].add(("package", item.casefold()))
            elif isinstance(item, dict):
                ref = owner.get(f"file:{item['path']}") if item.get("path") else None
                if ref is None:
                    ref = entity["ref"] if entity["ref"] in projects else owner.get(entity["ref"])
                if ref in projects and item.get("id") not in shown:
                    others[ref].add((item.get("ecosystem", "package"), item["name"].casefold()))
    for ref, found in projects.items():
        for item in found.values():
            item["evidence"].sort(key=lambda site: (site["path"], site.get("line") or 0))
        nodes[ref]["projects"] = sorted(found.values(), key=lambda item: (item["name"].casefold(), item["id"]))
        nodes[ref]["other_dependencies"] = len(others[ref])


def _unassigned(entities: dict, files: list, owner: dict) -> dict:
    alone = [entities[ref]["path"] for ref in files if ref not in owner]
    return {"count": len(alone), "areas": Counter(PurePosixPath(path).parent.as_posix() for path in alone).most_common(8)}


def _lift(end: str, nodes, owner: dict) -> str:
    if end in owner:
        return owner[end]
    if end in nodes or not end.startswith("symbol:"):
        return end
    file_ref = "file:" + end[len("symbol:"):].split("::", 1)[0]
    return owner.get(file_ref, file_ref)


STEP_KINDS: dict[str, tuple[str, ...]] = {
    "chiama": ("calls", "chiama"),
    "scrive": ("writes", "scrive"),
    "legge": ("reads", "legge"),
    "usa": ("uses", "usa"),
    "attiva": ("calls", "attiva", "triggers"),
    "trasferisce": ("uses", "calls", "trasferisce"),
    "importa": ("imports", "importa"),
}


def _view_relations(envelope: dict, read: dict, profile: str | None) -> list[dict]:
    """The envelope's relations active for a view or flow with `read` files expanded and optional `profile`."""
    files_read = {f"file:{path}" for path in read}  # their calls between files are read again by symbol
    relations = [item for item in envelope["relations"] if not (item["kind"] == "calls" and "origin" not in item and (
        item["source"] in files_read or item["target"] in files_read))] + _calls(read)
    if profile is not None:
        return [item for item in relations if item.get("profile") in (None, profile)]
    return relations


def _edge_key(relation: dict, source: str, target: str) -> tuple[str, str | None, bool, str]:
    """Stable view edge discriminator and id shared by `_edges` and flow step-to-edge matching."""
    status = relation["status"]
    # Older envelopes kept the marker only on individual sites.
    conflict = bool(relation.get("conflict") or any(site.get("conflict") for site in relation.get("evidence", [])))
    separate = status if status in ("uncertain", "observed", "declared") else ""
    if conflict:
        separate = status + " conflict"
    rel_profile = relation.get("profile")
    edge_id = (f"{source}->{target}"
               + (f" {separate}" if separate else "")
               + (f" @{rel_profile}" if rel_profile else ""))
    return separate, rel_profile, conflict, edge_id


def _index_step_edges(relations: list[dict], ends: dict, owner: dict) -> dict[tuple[str, str], list[dict]]:
    """Index view relations by lifted `(source, target)` with the exact edge id `_edges` assigns to each."""
    by_ends: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for relation in relations:
        if relation["kind"] in ("contains", "defines"):
            continue
        source, target = (_lift(relation[end], ends, owner) for end in ("source", "target"))
        if source not in ends or target not in ends or source == target:
            continue
        _, rel_profile, conflict, edge_id = _edge_key(relation, source, target)
        by_ends[(source, target)].append({
            "edge_id": edge_id,
            "kind": relation["kind"],
            "status": relation["status"],
            "conflict": conflict,
            "profile": rel_profile,
            "evidence": relation.get("evidence", []),
        })
    return by_ends


_step_status = node_model.step_status


def _site_matches(evidence: list[dict], site: dict | None, exact_line: bool) -> bool:
    if not site or not site.get("path"):
        return False
    path, line = site["path"], site.get("line")
    for item in evidence:
        if item.get("path") != path:
            continue
        if exact_line:
            if item.get("line") == line:
                return True
        elif item.get("line") is None or line is None:
            return True
    return False


def _match_step_edge(
    step: dict,
    source: str,
    target: str,
    proof: list[dict],
    ends: dict,
    by_ends: dict[tuple[str, str], list[dict]],
) -> tuple[str | None, str | None]:
    """Match a flow step to the exact view edge id carrying it (same visible ends, kind and proof site), or a reason."""
    if source == target:
        return None, "interno al gruppo chiuso"
    if source not in ends or target not in ends:
        return None, "estremo fuori dalla vista"
    candidates = by_ends.get((source, target), ())
    if not candidates:
        return None, "nessuna freccia nella vista tra questi estremi"
    kinds = set(STEP_KINDS.get(step.get("type", ""), (step.get("type", ""),)))
    by_kind = [item for item in candidates if item["kind"] in kinds]
    if not by_kind:
        return None, "nessuna freccia del tipo del passo tra questi estremi"
    step_profile = step.get("profile")
    if step_profile:
        scoped = [item for item in by_kind if item["profile"] == step_profile] or [
            item for item in by_kind if item["profile"] is None
        ]
    else:
        scoped = [item for item in by_kind if item["profile"] is None]
    pool = scoped or by_kind
    step_site = proof[0] if proof else None
    matched = [item for item in pool if _site_matches(item["evidence"], step_site, exact_line=True)]
    if not matched:
        matched = [item for item in pool if _site_matches(item["evidence"], step_site, exact_line=False)]
    if not matched:
        return None, "nessuna freccia nella vista con la prova del passo"
    if len({item["edge_id"] for item in matched}) > 1:
        step_conflict = bool(step.get("conflict"))
        by_conflict = [item for item in matched if item["conflict"] == step_conflict]
        if by_conflict:
            matched = by_conflict
    if len({item["edge_id"] for item in matched}) > 1:
        expected_status = _step_status(step)
        # A relation is no more certain than its nodes (`visual._finish_relations`): a proven step's arrow towards
        # an inferred node is `inferred`.
        wanted = {expected_status, "inferred"} if expected_status == "confirmed" else {expected_status}
        by_status = [item for item in matched if item["status"] in wanted]
        if by_status:
            matched = by_status
    ids = sorted({item["edge_id"] for item in matched})
    if len(ids) == 1:
        return ids[0], None
    return None, "più frecce parallele portano lo stesso sito"


def _edges(relations: list, nodes: dict, owner: dict) -> list:
    """The relations between `nodes`, each end lifted to the node that shows it now (`owner`: a file's group, a
    symbol's outermost shown holder): one between two files counts once, with the pair as its site; any
    other keeps its counts and sites (a module's, a use, a symbol's call), a deduced link its key too; an uncertain one
    is its own edge. A summary takes the weakest status and only a condition shared by all its relations.
    It lists every relation ref even when the displayed sites reach EVIDENCE, and the families of its kinds
    (`_families`)."""
    def relation_order(item):
        # Match the envelope's ref order before taking the first EVIDENCE sites. Calls read on
        # demand can share a ref across sites in the same symbol.
        site = (item.get("evidence") or [{}])[0]
        return (item.get("ref") or "", site.get("path") or "", site.get("line") or 0, site.get("resolver") or "")

    edges: dict[tuple, dict] = {}
    for relation in sorted(relations, key=relation_order):
        if relation["kind"] in ("contains", "defines"):
            continue
        source, target = (_lift(relation[end], nodes, owner) for end in ("source", "target"))
        if source not in nodes or target not in nodes or source == target:
            continue
        key = {"key": relation["key"]} if "key" in relation else {}  # a deduced link keeps its count, sites and key
        separate, rel_profile, conflict, edge_id = _edge_key(relation, source, target)
        pair = (not key and not conflict and relation["status"] != "observed" and
                relation["source"].startswith("file:") and relation["target"].startswith("file:"))
        counts = {relation["kind"]: 1} if pair else relation.get("counts") or {relation["kind"]: 1}
        site = {"path": relation["source"].removeprefix("file:"), "line": None,
                "target": relation["target"].removeprefix("file:")} if pair else None
        edge = edges.setdefault((source, target, separate, rel_profile), {
            "id": edge_id, "source": source, "target": target,
            "counts": {}, "status": relation["status"], "evidence": [], "relations": [],
            "_seen": False, "_gens": set(), "_provs": set(),
            **({"profile": rel_profile} if rel_profile else {}),
            **({"condition": relation["condition"]} if relation.get("condition") else {}),
            **({"conflict": True} if conflict else {})})
        edge["status"] = min(edge["status"], relation["status"], key=node_model.certainty)
        if edge["_seen"] and edge.get("condition") != relation.get("condition"):
            edge.pop("condition", None)
        edge["_seen"] = True
        if relation.get("generators"):
            edge["_gens"].update(relation["generators"])
        if relation.get("provenance"):
            edge["_provs"].add(relation["provenance"])
        # Equal refs are adjacent, even when several call sites share the same ref.
        ref = relation.get("ref")
        if ref and (not edge["relations"] or edge["relations"][-1] != ref):
            edge["relations"].append(ref)
        for kind, count in counts.items():
            edge["counts"][kind] = edge["counts"].get(kind, 0) + count
        sites = relation.get("evidence", []) if site is None else [site]
        edge["evidence"].extend([{"kind": relation["kind"], **item, **key} for item in sites][:EVIDENCE - len(edge["evidence"])])
    out = []
    for edge in edges.values():
        edge.pop("_seen", None)
        gens = edge.pop("_gens", set())
        provs = edge.pop("_provs", set())
        if gens:
            edge["generators"] = [g for g in edge_view.GENERATORS if g in gens]
        if len(provs) == 1:
            edge["provenance"] = next(iter(provs))
        edge["families"] = _families(edge["counts"])
        out.append(edge)
    return sorted(out, key=lambda edge: edge["id"])


def _base(files: list) -> str:
    """The deepest directory that holds all `files`; '' is the root of the checkout."""
    return posixpath.commonpath([posixpath.dirname(path) for path in files])


def _contents(top: str, files: list, entities: dict) -> dict:
    """What a node holding `files` opens into: each file in the deepest directory holding them all, and each
    directory below that one, named down to the deepest directory holding its own files. A directory's id carries the
    first group `top` it belongs to, since a directory can hold the files of several modules."""
    base = _base(files)
    held: dict[str, list] = {}
    for path in files:
        head, below, _ = (path[len(base) + 1:] if base else path).partition("/")
        held.setdefault((f"{base}/{head}" if base else head) if below else path, []).append(path)
    children = {}
    for key, paths in held.items():
        if paths == [key]:  # a file: a directory never has the path of one
            children[f"file:{key}"] = {**_node(entities[f"file:{key}"], entities[f"file:{key}"]["name"], "confirmed"),
                                       "files": paths}
        else:
            directory = _base(paths)
            children[f"{top}#{directory}"] = {**_node({"ref": f"{top}#{directory}", "type": "directory"},
                                                      directory[len(base) + 1:] if base else directory, "confirmed"),
                                              "files": paths}
    return children
