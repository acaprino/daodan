"""What the command discovery task shows of a module: its import graph facts from the static snapshot, the command nodes
around it (`premap/command_nodes.py`) and the names its files declare. Code orders and cuts; it never says that a
command starts a module."""
from __future__ import annotations

import posixpath
from collections import defaultdict
from fnmatch import fnmatchcase
from collections.abc import Mapping
from pathlib import PurePosixPath

from daodan.core.graph_algorithms import breadth_first_search, reach_counts, reachable
from daodan.core.paths import inside
from daodan.core.premap.command_nodes import declaration, entry_file, ownership_file

NODE_CHARS = 6_000  # the nodes of the folders above shown with their lines; past it one is a name under `also:`
VAR_CHARS = 1_200  # the variable definitions the shown nodes leave open
SKELETON_CHARS = 1_500
SKELETON_ITEMS = 12  # the declarations of a file, then a count of the others
SKELETON_KINDS = ("function", "method", "class")
NEAR_LINES = 4  # the lines of a node that names the unit; of another node of the folders above, one
LINE_CHARS = 160  # of a line of a file above the unit; a node of the unit's own files is whole, within the call
SCRIPT_LINES = 40  # the lines of a launch file of the unit's own (a node that is the file itself); past it a count
LAUNCH_ITEMS = 20  # the launch files named without their lines, by the id an item cites; then a count of the others


def available(connection) -> bool:
    return connection is not None and connection.execute(
        "SELECT count(*) FROM sqlite_schema WHERE type='table' AND name IN ('sem_edges', 'sem_rank')"
    ).fetchone()[0] == 2


def collect(connection, graph: dict, names: Mapping[str, str], entry_rows, units) -> dict:
    """For each of `units`, the units asked (`names` gives each module of the graph its unit): keep the snapshot's
    PageRank order, visit the imports within the module from each entry file and order its import roots (`roots`: an
    unimported file that imports, the one reaching most files first, all counted in one pass, `reach_counts`)."""
    from daodan.core.modules import owners_of

    facts = {name: {"ranked": [], "unimported": [], "roots": [], "entries": {}, "uses": [], "used_by": []}
             for name in units}
    if not facts:
        return facts

    owners: dict[str, set[str]] = {}
    imports: dict[str, set[str]] = defaultdict(set)
    incoming: dict[str, set[str]] = defaultdict(set)
    if connection is not None:
        for (path,) in connection.execute("SELECT node FROM sem_rank ORDER BY score DESC, node"):
            owners[path] = {names[owner] for owner in owners_of(graph, path) if owner in names}
            for owner in owners[path] & facts.keys():
                facts[owner]["ranked"].append(path)
        for source, target in connection.execute("SELECT source, target FROM sem_edges WHERE source <> target"):
            if source in owners and target in owners:
                imports[source].add(target)
                incoming[target].add(source)

    uses: dict[str, set[str]] = defaultdict(set)
    used_by: dict[str, set[str]] = defaultdict(set)
    for edge in graph.get("edges") or ():
        source, target = names.get(edge["source"]), names.get(edge["target"])
        if source and target and source != target and edge["kind"] in {"declares", "imports", "uses"}:
            uses[source].add(target)
            used_by[target].add(source)

    for row in entry_rows:
        if str(row.get("shape") or "").startswith("github.on."):
            continue
        site = str(row.get("site") or "")
        file, _, line = site.rpartition(":")
        path = file if line.isdecimal() else site
        if not path:
            continue
        for owner in {names[ident] for ident in owners_of(graph, path) if ident in names} & facts.keys():
            facts[owner]["entries"].setdefault(path, [])

    for name, fact in facts.items():
        order = {path: index for index, path in enumerate(fact["ranked"])}
        files = set(order)
        fact["unimported"] = [path for path in fact["ranked"] if incoming.get(path, set()).isdisjoint(files)]
        imported = lambda path: imports.get(path, set()) & files  # noqa: E731
        roots = [path for path in fact["unimported"] if imported(path)]
        reach = reach_counts(files, imported) if roots else {}
        fact["roots"] = sorted(roots, key=lambda path: (-reach[path], order[path]))
        for entry in sorted(fact["entries"]):
            reached = reachable([entry], imported)
            fact["entries"][entry] = sorted(reached - {entry}, key=order.__getitem__)
        fact["uses"] = sorted(uses[name])
        fact["used_by"] = sorted(used_by[name])
    return facts


def links(nodes: list[dict]) -> dict[str, tuple[list[str], dict[str, str]]]:
    """Each node's words and strongest evidence per target. A sibling name or glob helps retrieval
    (`npm-run-all 'start:*'`), but says nothing about order (`playwright test` and a script named `test`).
    Only the tool's prerequisites give `needs`. A command prefix can establish a call, never a prerequisite."""
    from daodan.core.premap import npm_tests, shell

    by_call = defaultdict(set)
    of_file = defaultdict(dict)
    for node in nodes:
        of_file[entry_file(node)][node["name"]] = node["id"]
        by_call[node["root"], *node["call"]].add(node["id"])
    found = {}
    for node in nodes:
        # make's recipe prefix has no node in the make grammar: stripped as `compose._made` does
        said = [words for _, line in node["runs"] for _, words in shell.commands(line.lstrip("@-+ ")) or ()]
        words = [word for one in said for word in one]
        siblings = of_file[entry_file(node)]
        targets = {siblings[word]: "mentions" for word in words if word in siblings}
        targets.update({ident: "mentions" for word in words if "*" in word
                        for name, ident in siblings.items() if fnmatchcase(name, word)})
        for command in said:
            if command and posixpath.basename(entry_file(node)) == "package.json":
                script, _ = npm_tests.dispatched(command, siblings)
                if script in siblings:
                    targets[siblings[script]] = "calls"
            for size in range(len(command), 0, -1):
                matches = by_call.get((node["root"], *command[:size]))
                if matches:
                    if len(matches) == 1:
                        targets[next(iter(matches))] = "calls"
                    break
        targets.update({siblings[name]: "needs" for name in node["needs"] if name in siblings})
        targets.pop(node["id"], None)
        found[node["id"]] = (words, targets)
    return found


def _names(node: dict, words: list[str], called: set[str], root: str) -> bool:
    """Whether a word of the node, or the value of an option `--name=value`, is the module's name or a path at or
    inside its folder (`/` marks a path: a word of a command has no grammar)."""
    base = posixpath.join(node["root"], node.get("dir") or "")
    said = (node["name"], *words, *(word.partition("=")[2] for word in words if word.startswith("-") and "=" in word))
    return root != "." and any(
        word in called or ("/" in word or word == root) and inside(posixpath.normpath(posixpath.join(base, word)), root)
        for word in said)


def node_owners(nodes: list[dict], graph: dict, units: Mapping[str, str]) -> dict[str, set[str]]:
    """The units (`units`, by the graph's id) that hold each node's file (`owners_of` its `ownership_file`), by the
    node's id: the same for every unit `subgraph` is asked of."""
    from daodan.core.modules import owners_of

    return {node["id"]: {units[owner] for owner in owners_of(graph, ownership_file(node)) if owner in units}
            for node in nodes}


def subgraph(nodes: list[dict], linked: dict, module: dict, owners: Mapping[str, set[str]],
             units: Mapping[str, str]) -> dict:
    """The nodes a unit is shown, in reading order: its own (`in`: the units `owners` gives a node, `node_owners`; of
    the unit "", a file no module holds), those that name it (`_names`), those of a file directly in a folder above it,
    but a launch file (`script`), which is another unit's unless it names this one. An explicit ownership file limits a
    node to its owners.
    Breadth-first search from the first two over the
    reversed edges of `links` (`limit=2`) puts possible callers next, including mentions for discovery only.
    The rest go nearest folder first, by file and line. `named` includes possible callers within those steps (a
    command of the root that starts several modules); `edges` are `links`' within the pool."""
    unit, root = units[module["id"]], posixpath.normpath((module.get("paths") or ["."])[0])
    above = {root, *(parent.as_posix() for parent in PurePosixPath(root).parents)}
    called = {module.get("name"), *(module.get("aliases") or ())} - {None}
    pool, own, named = {}, set(), set()
    for node in nodes:
        held = owners[node["id"]]
        if unit in (held or {""}):
            own.add(node["id"])
        elif node.get("owner_file") and held:
            continue
        elif _names(node, linked[node["id"]][0], called, root):
            named.add(node["id"])
        elif node.get("script") or node["root"] not in above:
            continue
        pool[node["id"]] = node
    edges = {ident: {target: kind for target, kind in linked[ident][1].items() if target in pool} for ident in pool}
    callers = defaultdict(set)
    for source, targets in edges.items():
        for target in targets:
            callers[target].add(source)
    depth = breadth_first_search(sorted(own | named), lambda ident: sorted(callers[ident]), limit=2)
    named |= set(breadth_first_search(sorted(named), lambda ident: sorted(callers[ident]), limit=2)) - own
    ordered = sorted(pool.values(), key=lambda node: (depth.get(node["id"], (3,))[0], -len(node["root"]),
                                                      node["file"], node["line"] or 0))
    return {"nodes": ordered, "own": own, "named": named, "edges": edges}


def skeleton(store, facts: dict, room: int = SKELETON_CHARS) -> list[str]:
    """The functions, methods and classes (table `symbols`) of the unit's entry files, then of its import roots;
    with neither, of its files in PageRank order. Whole files within `room`, then a count of the others."""
    paths = list(dict.fromkeys([*sorted(facts["entries"]), *facts["roots"]])) or facts["ranked"]
    lines = []
    for index, path in enumerate(paths):
        rows = sorted((row for row in store.iter_symbols(path=path) if row.get("kind") in SKELETON_KINDS),
                      key=lambda row: row.get("start") or 0)
        if not rows:
            continue
        block = [path]
        for row in rows[:SKELETON_ITEMS]:
            signature = (row.get("signatures") or [{}])[0]
            params = "" if row["kind"] == "class" else "(%s)" % ", ".join(
                str(one.get("name") or "") for one in signature.get("params") or ())
            block.append(f"  {row.get('start')}| {'async ' if signature.get('async') else ''}{row['kind']} "
                         f"{row['name']}{params}"[:LINE_CHARS])
        if len(rows) > SKELETON_ITEMS:
            block.append(f"  +{len(rows) - SKELETON_ITEMS}")
        room -= sum(len(line) + 1 for line in block)
        if room < 0:
            lines.append(f"+{len(paths) - index} files")
            break
        lines += block
    return lines


def _variables(shown: list[dict], variables: Mapping[str, dict], room: int) -> list[str]:
    """The definitions, as written, of what the shown nodes leave open, closed over the names they refer to
    (`reachable`), by file in line order."""
    lines = []
    for file in dict.fromkeys(node["file"] for node in shown):
        table = variables.get(file) or {}
        closure = reachable({name for node in shown if node["file"] == file for name in node["open"] if name in table},
                            lambda name: [ref for _, _, refs in table[name] for ref in refs if ref in table])
        rows = sorted((line, text) for name in closure for line, text, _ in table[name])
        for row in [f"== {file}", *(f" {line}| {text[:LINE_CHARS]}" for line, text in rows)] if rows else ():
            room -= len(row) + 1
            if room < 0:
                return [*lines, " …"]
            lines.append(row)
    return lines


def text(name: str, meta: str, evidence: list[str], entries: list[str], found: Mapping[str, dict], pool: dict,
         variables: Mapping[str, dict], declared: list[str], room: int,
         planned: list[str] = ()) -> tuple[str, dict[str, dict], list[str]]:
    """A unit's text for its one call, with what an answer may cite: `{id: {root, call, declared_in}}` for each node
    of the pool (with `open`, its params and the names it leaves open, where it has any) and each pre-map fact of
    `found`, and the ids of the nodes shown with their lines. A fact with a
    node's folder and call is that node (`premap`, and its mark in the node's head); an entry at a node's place is
    the node. A node of the unit's own files has every line, whole, while the text's `room` characters hold it (what
    the other sections take set aside), laid out first; one of a folder above is cut (`NEAR_LINES`, `LINE_CHARS`)
    and has what the own nodes leave, `NODE_CHARS` at most. A launch file (`script`: a node that is the file itself)
    has `SCRIPT_LINES` lines at most and the room the declared commands leave. A node past either is a name under
    `also:`, a launch file's whole id under the last header (no header of its file gives the id's first half),
    `LAUNCH_ITEMS` at most. Sections:
    UNIT, `meta`, `evidence`, ENTRY, FOUND (`base`, a fact the base plan preselects), BASE (`planned`, the lines of
    the base plan's other items), NODES, VARS, SKELETON (`declared`)."""
    nodes, edges = pool["nodes"], pool["edges"]
    citable = {node["id"]: {"root": node["root"], "call": node["call"], "declared_in": declaration(node),
                            **({"open": [*node["params"], *node["open"]]} if node["params"] or node["open"] else {})}
               for node in nodes}
    twins = {(node["root"], *node["call"]): node["id"] for node in reversed(nodes)}
    places = {one["declared_in"] for one in citable.values()}
    lines, marks, facts = [f"UNIT: {name}", meta, *evidence], {}, []
    goals = set()
    lines += [f"ENTRY: {entry}" for entry in entries if entry.partition(" ")[0] not in places]
    for key, fact in found.items():
        root, call = posixpath.normpath(fact.get("root") or "."), fact.get("argv") or []
        flags = (" needs_build" if fact.get("needs_build") else "") + (
            f" port {fact['port']}" if fact.get("port") else "") + (" base" if fact.get("base") else "")
        twin = twins.get((root, *call))
        # A test fact may give a runner rather than the script invocation. The declaration still
        # identifies the script. Keep both citations distinct: they do not have interchangeable argv.
        file, _, script = (fact.get("declared_in") or "").rpartition("#scripts.")
        node_id = f"{file}:{script}"
        origin = node_id if file and node_id in edges and citable[node_id]["root"] == root else twin
        if origin and fact.get("kind") in ("starts", "tests", "builds"):
            goals.add(origin)
        if twin:
            citable[twin]["premap"] = key
            marks[twin] = f" [{key}{flags}]"
        else:
            via = f" via {origin}" if origin else ""
            facts.append(f" {key} | {' '.join(call)} | root {root} | {fact.get('declared_in')}{flags}{via}")
        citable.setdefault(key, {"root": root, "call": call, "declared_in": fact.get("declared_in"), "premap": key})
    lines += ["FOUND:", *facts] if facts else []
    lines += ["BASE:", *planned] if planned else []

    heads = {}
    for node in nodes:
        head = heads.setdefault(entry_file(node), node)
        if head["call"][-1] != head["name"] and node["call"][-1] == node["name"]:
            heads[entry_file(node)] = node
    written = {}
    for node in nodes:
        ident, own = node["id"], node["id"] in pool["own"]
        invocation = entry_file(node)
        head = heads[invocation]
        expected = [*head["call"][:-1], node["name"]] if head["call"][-1] == head["name"] else head["call"]
        kept = (min(len(node["runs"]), SCRIPT_LINES) if node.get("script") else len(node["runs"])) if own else (
            NEAR_LINES if ident in pool["named"] else 1)
        relations = defaultdict(list)
        for target, kind in edges[ident].items():
            relations[kind].append(target.removeprefix(invocation + ":"))
        links_text = "".join(f" {kind} {' '.join(sorted(relations[kind]))}"
                             for kind in ("needs", "calls", "mentions") if kind in relations)
        origin = str(node["line"]) if node["line"] else ""
        if node["file"] != invocation:
            origin = node["file"] + (f":{origin}" if origin else "")
        block = [f" {node['name']}{'(%s)' % ' '.join(node['params']) if node['params'] else ''}"
                 f"{' @' + origin if origin else ''}{' [tool]' if node.get('by') == 'tool' else ''}"
                 f"{links_text}{marks.get(ident, '')}"
                 f"{' *' if ident in pool['named'] else ''}",
                 *([f"   call: {' '.join(node['call'])}"] if node["call"] != expected else []),
                 *([f"   description: {node['description'][:LINE_CHARS]}"] if node.get("description") else []),
                 *(f"   {line}| {said if own else said[:LINE_CHARS]}" for line, said in node["runs"][:kept]),
                 *([f"   +{len(node['runs']) - kept}"] if len(node["runs"]) > kept else []),
                 *([f"   dir: {node['dir']}"] if node.get("dir") else [])]
        written[ident] = block
    room -= VAR_CHARS + sum(len(line) + 1 for line in (*lines, *declared))
    above, fits = NODE_CHARS, set()
    # Keep one shared graph. Spend a tight budget first on goals and their operational closure.
    # Mentions help discover callers above the module, but cannot pull nodes into that closure.
    focus = breadth_first_search(sorted(goals), lambda key: sorted(
        target for target, relation in edges[key].items() if relation in ("needs", "calls")))
    for node in sorted(nodes, key=lambda n: (bool(n.get("script")), n["id"] not in pool["own"],
                                             focus.get(n["id"], (len(nodes),))[0])):
        size, own = sum(len(line) + 1 for line in written[node["id"]]), node["id"] in pool["own"]
        if size <= room and (own or size <= above):
            room -= size
            above -= 0 if own else size
            fits.add(node["id"])
    blocks, shown, launch = {}, [], []
    for node in nodes:
        if node.get("script") and node["id"] not in fits:
            launch.append(node["id"])  # one line for them all: a header each would cost what the cut saves
            continue
        full, also = blocks.setdefault(entry_file(node), ([], []))
        if node["id"] in fits:
            full += written[node["id"]]
            shown.append(node)
        else:
            also.append(node["name"])
    lines += ["NODES:"] if blocks or launch else []
    for file, (full, also) in blocks.items():
        head = heads[file]
        call = " ".join([*head["call"][:-1], "<name>"] if head["call"][-1] == head["name"] else head["call"])
        lines += [f"== {file} | {call} | root {head['root']} | {head['by']}"
                  f"{' | in UNIT' if head['id'] in pool['own'] else ''}",
                  *full, *([" also: " + " ".join(also)] if also else [])]
    more = [f"+{len(launch) - LAUNCH_ITEMS}"] if len(launch) > LAUNCH_ITEMS else []
    lines += ["== launch files", " also: " + " ".join([*launch[:LAUNCH_ITEMS], *more])] if launch else []
    said = _variables(shown, variables, VAR_CHARS)
    lines += ["VARS:", *said] if said else []
    lines += ["SKELETON:", *declared] if declared else []
    return "\n".join(lines), citable, [node["id"] for node in shown]
