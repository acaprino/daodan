"""scip-typescript, for JavaScript and TypeScript: how it runs, and the aliases its index states its own way.

`index` is one container run over a copy of the project (`container.run_in_container`,
`docs/architecture/services/container-and-egress.md`, «Contract»), never on the host: without a container
the languages are `unavailable`, with the gap's cause and remedy.

- Preparation, on a network that reaches only npm's registry (`preparation.NODE_REGISTRIES`), the hosts a
  manager names and, for a Node the pre-map states at an exact version, mise's: Daodan's Node
  (`preparation.NEEDS`), on it scip-typescript from npm without its install scripts and, with Vue components,
  Daodan's pin of Vue's tool, which a project without its own needs (`components.PIN`), then the stated Node (`mise`,
  `preparation.toolchains`), which may be too old for both, and the project's own restore
  (`preparation.node_prepare`): in each package folder
  the pre-map names that no other holds, and in each with a lockfile of its own, with the manager the lockfile
  names, else the one its manifest names (`packageManager`, through corepack), else npm; a Yarn project on
  Plug'n'Play is laid out in node_modules, which TypeScript's resolver reads (`_prepared`, a `build_edited` gap
  says so). The install runs without
  its lifecycle scripts; the manager's own `rebuild` runs them after (`preparation.rebuild`), as a
  CI's install does: there a framework generates what the compiler reads (SvelteKit's
  `.svelte-kit/tsconfig.json`, Nuxt's `.nuxt`). They are project code, which stays in the container (`docs/specs/pipeline-contract.md`,
  «Principles», 6); a script that fails, or downloads, is a `generation_failed` gap. Last, the type
  packages the project lacks (`typescript_types.py`): `@types/node` at the major of the Node the project runs on,
  and `@types/<package>` for a declared package that ships no types, each installed apart and linked where
  TypeScript looks last, Node's named in a file the generated tsconfig includes (`REFERENCES`); the indexer's
  record lists those added (`types`). Where a tsconfig of the project extends a file a framework generates
  (`GENERATORS`: SvelteKit's `svelte-kit sync` writes `.svelte-kit/tsconfig.json` and the generated types,
  svelte.dev/docs/kit/cli; Nuxt's `nuxt prepare` the same in `.nuxt`, nuxt.com/docs/api/commands/prepare), the
  project's installed command writes it (`generator`), after the restore, whatever its lifecycle scripts run; the
  record lists what it wrote with the version (`generated`).
- Execution, behind the run's proxy: scip-typescript on Daodan's Node (0.6.2 needs Node 22.23.4 or later, whatever the
  project runs on), with a generated tsconfig in place of the project's: it holds every JS/TS file of the
  snapshot (`allowJs`) and extends the project's own, or without a root `tsconfig.json` the one the pre-map
  names. One program has one `paths`: the generated tsconfig carries the aliases every unit's tsconfig states
  and the name of each package another reaches by name (a workspace's member, a unit's dependency) on its
  folder. The program holds the Vue and Svelte components too (`indexers/components.py`): a Svelte one
  scip-typescript turns into TypeScript itself, a Vue one is first turned by Vue's own tool, in a generated file
  beside it whose index `components.rewrite` gives back to it; the record names each tool, its version and whose
  (`frameworks`), `missing` why a component has no document. What TypeScript cannot read of the configuration costs
  that part, not the index (`typescript_config.js`, `_unread`). Then the checker's pass over the same program
  (`typescript_unbound.js`): the members it binds no declaration to, where the index has no occurrence, and why
  (`unanswered`). Both come back as the run's output.

What the run lacks is a gap of its contract (`gaps`): a restore that failed, an install whose lifecycle scripts
failed, a Node the preparation could not install (the preparation's log, `preparation.log_gaps`),
a package folder no restore serves, an alias two units give different targets, what TypeScript could not read of
the configuration (`_unread`).

The container receives the memory and CPU budget `preparation.resources(preparation.node, ...)` grants (at least
`MIN_FREE`, with `DAODAN_CPUS` and taskset affinity); Node's V8 heap is capped at
`preparation.node.heap_mb(budget["memory"])` via `NODE_OPTIONS` for both `scip-typescript` and `typescript_unbound.js`.
Past its heap Node aborts (exit 134, in the run's failure); past the container's cgroup limit the kernel kills it
(`memory_limit_reached`).

`hops` reads the statement that defines a name: `a = b`, `k: b.c`, `exports.f = g` and `{ k: name } = …` lead
to the symbol the index references at the value or the key (CommonJS `module.exports = { f }` needs none: the
index states it as a shared range); a function value leads to the function the snapshot declares there. A
library function whose documented contract returns its argument is a declared hop, tagged
`declared:<package>.<function>`. scip-typescript names a member of an anonymous type, an object literal or an
index signature another file declares with a local of the file that reads it, defined nowhere: no hop or shared
range leads there (`same_range`), and the name bound to it ends at its own definition. A name an import binds to
a module's default export, which the index names so when the export is an expression (a Vue component's), leads to
the module where the index defines it (`_default_import`). `classify` names why such a local is a dead end: a
member (`MEMBER`), or a name an import of a module TypeScript does not read binds (a component it resolves to no
file, or to a module the index defines nowhere); it ends `module`, which the index names with such a local, on
Node's module object. `unanswered` names why a member's site has no occurrence: the checker's pass says it.
"""
from __future__ import annotations

import collections
import json
import os
import posixpath
import re
import shlex
import shutil
from pathlib import Path

from daodan.core.analysis_services import IndexResult

from daodan.core import code_graph
from daodan.core.build_units import _yaml
from daodan.core import preparation
from daodan.core import versions
from daodan.core.indexers import components
from daodan.core.languages._treesitter import descendants
from daodan.formats import register

# @sourcegraph/scip-typescript on npm. From 0.6.1 a package.json without a name no longer ends the search for a
# file's package (sourcegraph/scip-typescript#527): before, a package's files below one (`24/outline/` of
# @heroicons/react, a `dist/cjs/` of `{"type": "commonjs"}`) were the anonymous package's, defined nowhere.
VERSION = "0.6.2"
# The analyzer this adapter is: the pass's entry, the languages it indexes, the unit kinds of the pre-map it takes
# its structure from, and whether its build runs only in a container (`indexers.analyzers`).
NAME, LANGUAGES, UNIT_KINDS, NEEDS_CONTAINER = ("scip-typescript", ("typescript", "javascript", "vue", "svelte"),
                                                 frozenset({"npm-package", "nx-project"}), True)
# The container's memory: on the host the run peaked at 2,264 MB on a real project (https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/inference-audit, 13 November
# 2026)
MIN_FREE = 3 * 2**30
IMAGE = preparation.IMAGE
WORK, OUT = "/work", "/daodan/out"  # the copy (`container.WORKDIR`), and where the index is brought back from
CONFIG = f"{preparation.STATE}/scip-typescript/tsconfig.json"  # the generated tsconfig, carried with the copy
TYPES = f"{preparation.STATE}/scip-typescript/typescript_types.py"  # carried with the copy; installs into `TYPES_DIR`
UNBOUND = f"{preparation.STATE}/scip-typescript/typescript_unbound.js"  # carried with the copy; the checker's pass
CONFIGURE = f"{preparation.STATE}/scip-typescript/typescript_config.js"  # carried with the copy; CONFIG as it reads
TYPES_DIR = f"{preparation.STATE}/types"
REFERENCES = f"{TYPES_DIR}/references.d.ts"  # where it names the type packages the program loads (Node's)
# A folder a framework generates its tsconfig in -> the command that writes it, and the npm package that has it.
GENERATORS = {".svelte-kit": "svelte-kit sync", ".nuxt": "nuxt prepare"}
GENERATOR_PACKAGES = {"svelte-kit": "@sveltejs/kit", "nuxt": "nuxt"}
GENERATED = re.compile(r"DAODAN-GENERATED (\S+) (\S+) (.+)")  # what `generator` prints: folder, version, command
INDEXER = f"{preparation.T}/npm/lib/node_modules/@sourcegraph/scip-typescript"  # the package npm installs
# An error in a configuration as TypeScript prints it, with its place, `web/tsconfig.json(1,31): error TS6053: …`, or
# without one. A log line has no grammar to read it with.
CONFIG_ERROR = re.compile(r"^(?:(.+?)\(\d+,\d+\): )?error (TS\d+: .+)$", re.M)
NO_FILE = re.compile(r"TS5083: Cannot read file '/work/([^']+)'")
NODE_TYPES = "scip-typescript npm @types/node "  # the symbols of the Node types, before their version
# A member name's nodes, and the cause of one the index names with a local it defines nowhere (`classify`).
MEMBERS = ("property_identifier", "private_property_identifier", "shorthand_property_identifier_pattern")
MEMBER = ("a member of an anonymous type, an object literal or an index signature another file declares: the index "
          "names it with a local of this file it defines nowhere")
# Why the checker binds no declaration to a member (`typescript_unbound.js`), by its kind, with the receiver's type.
UNBOUND_CAUSES = {"any": "a member of a value of type any: only execution knows it",
                  "index": "{}'s index signature: only execution knows the value",
                  "mapped": "{}'s member has no declaration, the checker made it: the index names nothing there",
                  "undeclared": "{} declares no such member: only execution knows it"}
T = preparation.T
PEAK = "trap 'echo \"DAODAN_PEAK $(cat /sys/fs/cgroup/memory.peak 2>/dev/null || echo -)\"' EXIT"
# The indexer from npm without its install scripts, into `INDEXER`: its TypeScript is also the stylesheet graph's
# (`css.tailwind_runner`).
INSTALL = f'''{{ npm install -g --prefix {T}/npm --ignore-scripts --no-audit --no-fund --loglevel=error\
 @sourcegraph/scip-typescript@{VERSION} ; }} >&2
[ -e {T}/npm/bin/scip-typescript ] || {{ echo 'DAODAN-MISSING scip-typescript@{VERSION}' >&2; exit 70; }}'''
# The preparation: Daodan's Node, the indexer and the components' tools (`{frameworks}`), both before a stated Node is
# first on the path (`{chains}`), `{restores}`, the framework's `{generators}`, `{types}`.
PREPARE = f'''set -u
{PEAK}
mkdir -p {T}/bin "$HOME"
{{node}}
{{install}}
{{frameworks}}
{{chains}}
cd {WORK} || exit 70
{{restores}}
{{generators}}
{{types}}
exit 0
'''
# Seconds a run may take: its preparation, its execution, and the checker's pass inside that, which comes after the
# index.
PREPARING, EXECUTING, CHECK = 3600, 3 * 3600, 900
# The execution: the generated tsconfig in place of the project's, the Vue components' TypeScript
# (`{components}`, before CONFIGURE, which keeps only TypeScript's options: Vue's own are read through the bases), the
# indexer on Daodan's Node, `{heap}` MB. The index gets its name in OUT only once the indexer ended with 0: a run cut
# after that, in the checker's pass, still gives it, and one cut before gives no half index.
EXECUTE = f'''set -u
{PEAK}
mkdir -p {OUT} {OUT}.part || exit 70
[ -e {T}/npm/bin/scip-typescript ] || {{{{ echo 'the preparation ended before scip-typescript was installed' >&2; exit 70; }}}}
cd {WORK} || exit 70
if [ -f tsconfig.json ]; then mv tsconfig.json tsconfig.project.json || exit 70; fi
cp {CONFIG} tsconfig.json || exit 70
{{components}}
{T}/node/bin/node {CONFIGURE} {WORK} "$(readlink -f {T}/npm/bin/scip-typescript)"
NODE_OPTIONS=--max-old-space-size={{heap}} {T}/node/bin/node "$(readlink -f {T}/npm/bin/scip-typescript)" index\
 --cwd {WORK} --output {OUT}.part/index.scip --no-progress-bar
indexed=$?
[ "$indexed" -ne 0 ] || mv {OUT}.part/index.scip {OUT}/index.scip || indexed=70
if [ "$indexed" -eq 0 ]; then
  NODE_OPTIONS=--max-old-space-size={{heap}} timeout -k 30 {CHECK} {T}/node/bin/node {UNBOUND} {WORK}\
 "$(readlink -f {T}/npm/bin/scip-typescript)" > {OUT}/unbound.jsonl || echo "DAODAN_UNBOUND $?"
fi
exit "$indexed"
'''
SUFFIXES = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
READS = (*SUFFIXES, *components.SUFFIXES)
CONFIG_FILES = ("tsconfig*.json", "jsconfig.json")
# `.yarnrc.yml` (`_plug_n_play`) is left out: it can hold the token of a registry.
PROJECT_FILES = {**components.PROJECT_FILES, "typescript": (*register.sources("typescript"), *CONFIG_FILES),
                 "javascript": register.sources("javascript"), "npm": "package.json"}
ADAPTER_FILES = ("indexers/components.py", "indexers/components.cjs")
MODELS = ("npm", "pnpm", "yarn", "bun")
WORKSPACES = {"npm", "pnpm", "yarn", "lerna", "nx"}  # the pre-map's workspace tools whose members are packages
GRAMMARS = {".ts": "typescript", ".mts": "typescript", ".cts": "typescript", ".tsx": "tsx", ".js": "javascript",
            ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript"}
PATTERNS = {"object_pattern", "array_pattern", "pair_pattern", "shorthand_property_identifier_pattern",
            "assignment_pattern", "object_assignment_pattern", "rest_pattern"}
PARAMETERS = {"formal_parameters", "required_parameter", "optional_parameter", "catch_clause"}
WRAPPERS = {"parenthesized_expression", "as_expression", "satisfies_expression", "non_null_expression",
            "type_assertion"}
FUNCTIONS = {"arrow_function", "function_expression", "function", "generator_function", "class"}
# Library functions whose documented contract returns their argument (`argument`) or what their argument, a
# function without a block body, returns (`result`); matched by the package and descriptors of the index.
DECLARED = {("@types/react", "/React/useCallback()."): "argument",
            ("@types/react", "/React/useMemo()."): "result"}


def _unwrap(node):
    while node is not None and node.type in WRAPPERS:
        node = next((c for c in node.named_children if not c.is_extra and c.type != "type_arguments"), None)
    return node


def _defining_value(node) -> tuple[str, object]:
    """(form, node) of the statement that defines the name at `node`: `pattern-key` with the key, `value` or
    `field` with the value, `parameter`, `destructured` (another element of a pattern) or `none`."""
    child, parent = node, node.parent
    if parent is not None and parent.type == "assignment_pattern" and parent.child_by_field_name("left") == node:
        child, parent = parent, parent.parent
    if parent is not None and parent.type == "pair_pattern" and parent.child_by_field_name("value") == child:
        return "pattern-key", parent.child_by_field_name("key")
    child, parent, destructured = node, node.parent, False
    while parent is not None and parent.type in PATTERNS:
        child, parent, destructured = parent, parent.parent, True
    if parent is None:
        return "none", None
    kind, field = parent.type, parent.child_by_field_name
    if kind in PARAMETERS or (kind == "arrow_function" and field("parameter") == child):
        return "parameter", None
    if kind == "variable_declarator" and field("name") == child:
        return ("destructured" if destructured else "value"), field("value")
    if kind == "pair" and field("key") == child:
        return "value", field("value")
    if kind in ("public_field_definition", "field_definition"):
        return "field", field("value")
    if kind == "member_expression" and field("property") == child and parent.parent is not None \
            and parent.parent.type == "assignment_expression" and parent.parent.child_by_field_name("left") == parent:
        return "value", parent.parent.child_by_field_name("right")
    return "none", None


def _value(index, rel: str, value, tag: str, function_tag: str = "value") -> list:
    """Where a value leads: a function's start, or the symbols the index references at a name."""
    value = _unwrap(value)
    if value is None:
        return []
    if value.type in FUNCTIONS:
        return [((rel, value.start_point[0] + 1, value.start_point[1]), function_tag)]
    if value.type in ("identifier", "member_expression"):
        name = value if value.type == "identifier" else value.child_by_field_name("property")
        return [(key, tag) for key in index.stated(rel, name)] if name is not None else []
    if value.type == "call_expression":
        return _declared(index, rel, value)
    return []


def _declared(index, rel: str, call) -> list:
    callee = _unwrap(call.child_by_field_name("function"))
    if callee is None:
        return []
    name = callee if callee.type == "identifier" else callee.child_by_field_name("property") \
        if callee.type == "member_expression" else None
    arguments = call.child_by_field_name("arguments")
    first = arguments.named_children[0] if arguments is not None and arguments.named_children else None
    if name is None or first is None:
        return []
    for key in index.stated(rel, name):
        parts = code_graph.split_symbol(key)
        for (package, suffix), contract in DECLARED.items():
            if not parts or parts[2] != package or not parts[4].endswith(suffix):
                continue
            tag = f"declared:{package}.{suffix.rsplit('/', 1)[-1][:-3]}"
            if contract == "argument":
                return _value(index, rel, first, tag, tag)
            first = _unwrap(first)
            body = first.child_by_field_name("body") if first is not None and first.type == "arrow_function" else None
            return _value(index, rel, body, tag, tag) if body is not None and body.type != "statement_block" else []
    return []


def _unnamed(index, key) -> bool:
    """Whether a key is a local the index defines nowhere: a member of an anonymous type, an object literal or an
    index signature another file declares, which scip-typescript names with a local of the file that reads it."""
    return isinstance(key, str) and "#local " in key and not index.defs.get(key)


def _default_import(index, rel: str, occurrence, grammar: str) -> list:
    """The module an import binds a name to the default export of, when the index defines it and references the
    name with a local it defines nowhere: scip-typescript names so the import of an expression's export (Vue's
    generated `export default {} as typeof __VLS_export;`)."""
    node = index.node(rel, occurrence, grammar)
    clause = node.parent if node is not None and node.type == "identifier" else None
    statement = clause.parent if clause is not None and clause.type == "import_clause" else None
    source = statement.child_by_field_name("source") if statement is not None \
        and statement.type == "import_statement" else None
    return [] if source is None else [(key, "import") for key in index.stated(rel, source)
                                      if key.endswith("/") and index.defs.get(key)]


def hops(index) -> dict:
    """Alias edges from the statements that define the names of JS/TS documents; none to a local the index
    defines nowhere (`_unnamed`), where an alias leads nowhere: the name ends at its own definition. Such a local
    an import binds to a module's default export leads to the module (`_default_import`)."""
    out = collections.defaultdict(list)
    for rel, occurrences in index.documents.items():
        grammar = GRAMMARS.get(Path(rel).suffix.lower())
        if grammar is None:
            continue
        for occurrence in occurrences:
            if not occurrence.definition and _unnamed(index, occurrence.key):
                out[occurrence.key] += _default_import(index, rel, occurrence, grammar)
            # Types, methods, modules and parameters are declarations, never aliases.
            if not occurrence.definition or occurrence.key.endswith(("#", ").", "/", ")")):
                continue
            node = index.node(rel, occurrence, grammar)
            if node is None:
                continue
            form, value = _defining_value(node)
            if form == "pattern-key" and value is not None:
                found = [(key, "pattern-key") for key in index.stated(rel, value)]
            elif form in ("value", "field") and value is not None:
                found = _value(index, rel, value, "initializer")
            else:
                found = []
            out[occurrence.key] += [item for item in found if item[0] != occurrence.key
                                    and not _unnamed(index, item[0])]
    return {key: list(dict.fromkeys(items)) for key, items in out.items() if items}


def same_range(index) -> dict:
    """A definition that shares its range with a local the index defines nowhere (the key of `{ t } = …`, a member
    of the value's type) is no alias of it: the name ends at its own definition."""
    pairs = {}
    for items in index.at.values():
        for item in items:
            if not item.definition and _unnamed(index, item.key):
                pairs.update({(other.key, item.key): False for other in items if other.definition
                              and (other.end_line, other.end) == (item.end_line, item.end)})
    return pairs


def _imported(root, name: str):
    """The source (a string node) of the import statement of the document that binds `name`, None when none does."""
    for statement in root.named_children:
        source = statement.child_by_field_name("source") if statement.type == "import_statement" else None
        clause = next((child for child in statement.named_children if child.type == "import_clause"), None)
        if source is None or clause is None:
            continue
        for node in descendants(clause, named=True, mirrored=True):
            if node.type == "identifier" and node.text.decode("utf-8", errors="replace") == name and (
                    node.parent.type != "import_specifier" or node == node.parent.named_children[-1]):
                return source
    return None


def classify(index):
    """The cause of a local the index defines nowhere. A member, of an anonymous type, an object literal or an
    index signature another file declares, which the index names with such a local, ends on that (`MEMBER`).
    One bound by an import of a module whose extension TypeScript does not read (a `.vue` or `.svelte`
    component) ends on why, where no hop leads to the module (`_default_import`): TypeScript resolves the import
    to no file (no generated TypeScript of the component, no declaration of such modules), or to a module the
    index defines nowhere. `module`, which TypeScript reads in
    a JavaScript file as the file's own module (`module.exports = …`, `require.main === module`) and the index
    names with such a local, is Node's module object: external, of the Node types that declare it with
    `require`, at the version the index references (`NODE_TYPES`), else a dead end that says none is referenced.
    Any other key keeps the default rule."""
    causes, objects, versions = {}, set(), collections.Counter()
    for rel, occurrences in index.documents.items():
        grammar = GRAMMARS.get(Path(rel).suffix.lower())
        for occurrence in occurrences if grammar else ():
            if occurrence.key.startswith(NODE_TYPES):
                versions[occurrence.key.split(" ")[3]] += 1
            if not occurrence.key.startswith(f"{rel}#local ") or index.defs.get(occurrence.key) \
                    or occurrence.key in causes or occurrence.key in objects:
                continue
            node = index.node(rel, occurrence, grammar)
            if node is not None and node.type in MEMBERS:
                causes[occurrence.key] = MEMBER
                continue
            if node is None or node.type != "identifier":
                continue
            if node.text == b"module":
                objects.add(occurrence.key)
                continue
            root = node
            while root.parent is not None:
                root = root.parent
            source = _imported(root, node.text.decode("utf-8", errors="replace"))
            module = source.text.decode("utf-8", errors="replace").strip("'\"") if source is not None else ""
            suffix = posixpath.splitext(module)[1]
            if suffix and suffix not in (*SUFFIXES, ".json"):
                causes[occurrence.key] = (
                    "the import resolves to a module the index defines nowhere"
                    if any(key.endswith("/") for key in index.stated(rel, source)) else
                    f"TypeScript resolves the import to no file and finds no declaration of *{suffix} modules")
    declared = {"manager": "npm", "package": "@types/node", "version": versions.most_common(1)[0][0]} if versions \
        else "module.exports: the index names `module` with a local it defines nowhere, and references no Node " \
             "types that declare it"
    causes.update(dict.fromkeys(objects, declared))
    return causes.get


def unanswered(index):
    """Why the index has no occurrence at a member's site: the checker's pass in the container binds no
    declaration there, and says why (`UNBOUND_CAUSES`), in the file beside the index (`<index>.unbound.jsonl`)."""
    causes = {}
    for path, prefix in index.sources:
        side = path.with_suffix(".unbound.jsonl")
        for line in side.read_text(encoding="utf-8").splitlines() if side.is_file() else ():
            try:
                rel, row, column, kind, receiver = json.loads(line)
                causes[(posixpath.join(prefix, rel) if prefix else rel, row, column)] = \
                    UNBOUND_CAUSES[kind].format(receiver)
            except (ValueError, KeyError, TypeError):  # a line the pass cut short says nothing
                continue
    return causes.get


def _aliases(paths, members: dict | None) -> tuple[dict, list[dict]]:
    """One program's `paths`, targets from the project's root: each unit's aliases in the units' order, then
    each reachable package's name on its folder. An alias two units give different targets keeps them all (the
    compiler takes the first that holds the file) and is a gap."""
    merged, owners = {}, collections.defaultdict(list)
    for root, stated in paths or ():
        for key, targets in stated.items():
            known = merged.setdefault(key, [])
            if any(target not in known for target in targets):
                owners[key].append(root)
            known += [target for target in targets if target not in known]
    gaps = [{"kind": "alias_ambiguous", "alias": key, "paths": roots,
             "detail": f"`{key}` has other targets in {', '.join(roots)}: one program holds one mapping, so an "
                       "import through it resolves to the first target that holds the file"}
            for key, roots in owners.items() if len(roots) > 1]
    for name, folder in sorted((members or {}).items()):
        for key, target in ((name, folder), (f"{name}/*", f"{folder}/*")):
            if target not in merged.setdefault(key, []):
                merged[key].append(target)
    return merged, gaps


def _tsconfig(project: Path, target: Path, files: list[str], base: str | None = None,
              aliases: dict | None = None) -> str | None:
    """The tsconfig the run puts at the copy's root, written to `target`: every JS/TS file of the snapshot in one
    program with `allowJs`; the project's own options kept (its root `tsconfig.json`, which the run renames);
    `aliases` as its `paths`, absolute in the copy (an inherited `baseUrl` would move a relative target)."""
    options = {"allowJs": True, "checkJs": False, "noEmit": True, "incremental": False, "skipLibCheck": True}
    if aliases:
        options["paths"] = {key: [f"{WORK}/{name}" for name in targets] for key, targets in aliases.items()}
    config = {"compilerOptions": options, "include": [*files, REFERENCES], "exclude": []}
    if (project / "tsconfig.json").is_file():
        config["extends"] = "./tsconfig.project.json"
    elif base and (project / base).is_file():
        config["extends"] = f"./{base}"
    else:
        options.update({"target": "es2022", "module": "esnext", "moduleResolution": "bundler", "jsx": "preserve",
                        "esModuleInterop": True, "allowSyntheticDefaultImports": True, "resolveJsonModule": True})
    target.write_text(json.dumps(config, indent=1), encoding="utf-8")
    return config.get("extends")


def snapshot_options(files) -> dict:
    return {"tsconfigs": sorted(rel for rel in files if Path(rel).match("tsconfig*.json"))}


def _project_files(project_dir: Path):
    """Standalone discovery only. Prune dependency folders before walking them."""
    for folder, dirs, names in project_dir.walk():
        dirs[:] = [name for name in dirs if name not in ("node_modules", ".git")]
        for name in names:
            yield folder / name


def _extending(project_dir: Path, tsconfigs: list[str] | None = None):
    """Each tsconfig of the project outside `node_modules` with each file it extends: `(its path, the folder that
    holds it, the extended file from the project's root, the command that generates that one or None)`."""
    from daodan.core.premap import tsc
    configs = (project_dir / name for name in tsconfigs) if tsconfigs is not None else (
        path for path in _project_files(project_dir) if path.match("tsconfig*.json"))
    for config in sorted(configs):
        here = config.relative_to(project_dir).as_posix()
        extends = tsc.tsconfig_extends(config.read_text(encoding="utf-8", errors="replace"))
        folder = posixpath.dirname(here) or "."
        for target in extends:
            yield (here, folder, posixpath.normpath(posixpath.join(folder, target)),
                   GENERATORS.get(posixpath.normpath(target).split("/")[0]))


def generator(folder: str, command: str) -> str:
    """The preparation's line running the project's own `command` (`svelte-kit sync`) in `folder`, its binary the
    one the restore installed (`npx --no` installs none; after `--` npm reads no flag of the command's), for the time
    a folder's lifecycle scripts have: `DAODAN-GENERATED folder version command` on stderr when it ended well, the
    version its package's as Node resolves it, else its failure as `preparation.generation_gaps` reads one."""
    binary = command.split(" ", 1)[0]
    log, path = preparation.LOG, shlex.quote(posixpath.normpath(f"{WORK}/{folder}"))
    version = f"node -p 'require(\"{GENERATOR_PACKAGES[binary]}/package.json\").version' 2>/dev/null"
    return (f"( cd {path}"
            f" && {{ v=$({version}) || {{ echo 'the project installs no {binary} here' > {log}; false; }}; }}"
            f" && timeout {preparation.LIMIT} npx --no -- {command} > {log} 2>&1"
            f" && echo \"DAODAN-GENERATED {folder} $v {command}\" >&2 )"
            f" || {{ s=$?; printf 'DAODAN-GENERATE-FAILED {binary} %s\\n' {shlex.quote(folder)};"
            # GNU timeout prints nothing when it stops the command: its status, 124, is said as the cause.
            f" [ \"$s\" -ne 124 ] || echo 'stopped after {preparation.LIMIT} s, the time Daodan gives the command';"
            f" {{ grep -Ei 'error' {log} || tail -n 30 {log}; }} | head -n 30; echo DAODAN-GENERATE-END; }} >&2")


def _unread(said: str, extensions) -> list[dict]:
    """A gap for each thing TypeScript could not read of the run's configuration (`said`, the run's output, with what
    `typescript_config.js` prints). A file a tsconfig of the project extends is `config_not_generated`, with the
    framework's command (`GENERATORS`), which the preparation ran and did not write it, or with no step that writes
    it. Anything else, an option this TypeScript does not know or the base of a package, is `manifest_unreadable`
    with TypeScript's words. The index holds every file, without what these parts state: it stays partial."""
    holders = collections.defaultdict(list)
    for here, _folder, extended, command in extensions:
        holders[extended].append((here, command))
    gaps = []
    for stated, message in dict.fromkeys(CONFIG_ERROR.findall(said)):
        absent = NO_FILE.match(message)
        rel = absent[1] if absent else None
        gaps += [{"kind": "config_not_generated", "path": here, "file": rel, "detail": f"{here} extends {rel}, which "
                  + (f"`{command}` did not write in the preparation" if command
                     else "the snapshot does not hold and no install step wrote")}
                 for here, command in holders.get(rel, ())]
        if rel not in holders:
            gaps.append({"kind": "manifest_unreadable",
                         "path": "tsconfig.json" if stated in ("", "tsconfig.project.json") else stated,
                         "detail": f"TypeScript could not read all of the configuration: error {message}"})
    return gaps


def tasks(configs) -> dict:
    """What the run brought back for `missing`: `{"components": {rel: {tool, error}}}`, empty without it."""
    return configs if isinstance(configs, dict) else {}


def missing(index, rels: list[str], configs: dict | None = None) -> dict:
    """Why a file has no document: a component, the tool that could not turn it into TypeScript and its error; a
    `.d.ts` beside a `.ts` or `.tsx` of its name, TypeScript's own rule, which keeps the latter where an `include`
    matches both."""
    reasons = {}
    for rel in rels:
        entry = ((configs or {}).get("components") or {}).get(rel) or {}
        sibling = next((rel[:-len(".d.ts")] + suffix for suffix in (".ts", ".tsx")
                        if rel.endswith(".d.ts") and rel[:-len(".d.ts")] + suffix in index.documents), None)
        if entry.get("error"):
            reasons[rel] = (f"{entry['tool']} could not turn it into TypeScript: {entry['error']}" if entry.get("tool")
                            else entry["error"])
        elif sibling:
            reasons[rel] = (f"TypeScript leaves it out of the program: {sibling.rsplit('/', 1)[-1]} beside it has its "
                            "name, and an `include` that matches both keeps that one")
    return reasons


def structure(record: dict) -> dict:
    """What `index` takes from the pre-map: the folders it runs in (`roots`); the tsconfig a root without one
    extends (`tsconfig`: the root unit's first, else the only unit's that states one, since a program extends
    one); each unit's aliases (`paths`, with its folder, the root's first); the folder of each package
    another reaches by name (`members`): a workspace's member, or one a unit depends on; the Node it states
    (`toolchains`); its local dependencies outside the copy (`refused`, `preparation.refusals`)."""
    from daodan.core import premap
    from daodan.core import preparation
    units = sorted(record.get("units", []), key=lambda unit: (unit["root"] != ".", unit["root"]))
    stated = [unit for unit in units if (unit.get("config") or {}).get("tsconfig")]
    packages = [unit for unit in units if unit["kind"] in UNIT_KINDS and unit.get("name")]
    reached = {member for workspace in record.get("workspace", []) if workspace.get("tool") in WORKSPACES
               for member in workspace.get("members") or ()}
    named = {name for unit in packages for name in unit.get("depends_on") or ()}
    found = {"roots": premap.roots(record, UNIT_KINDS, WORKSPACES),
             "tsconfig": stated[0]["config"]["tsconfig"][0]
             if stated and (stated[0]["root"] == "." or len(stated) == 1) else None,
             "paths": [[unit["root"], unit["config"]["paths"]] for unit in units
                       if (unit.get("config") or {}).get("paths")],
             "members": {unit["name"]: unit["root"] for unit in packages
                         if unit["root"] in reached or unit["name"] in named},
             "toolchains": [item for item in record.get("toolchains", []) if item.get("tool") == "node"],
             "refused": preparation.refusals(record)}
    return {key: value for key, value in found.items() if value or key == "roots"}


def _prepared(project_dir: Path, roots, refused=(), *, runtime_roots=None, toolchains=()) -> dict:
    """The restores of the package folders the pre-map names (`preparation.node_prepare`), from the manifest, the
    lockfile and workspace declarations beside each, less the folders the pre-map `refused` (`preparation.refusals`)."""
    restored = preparation.node.prepared_roots(
        project_dir, roots, refused, runtime_roots=runtime_roots, toolchains=toolchains
    )
    if runtime_roots is not None:
        return restored  # the dynamic runner uses the project's own linker
    return node_modules(project_dir, restored, "TypeScript's resolver reads no .pnp.cjs")


def node_modules(project_dir: Path, restored: dict, why: str) -> dict:
    """`restored` (`preparation.node_prepare`) with each Yarn folder on Plug'n'Play laid out in node_modules. Yarn 2
    and later use Plug'n'Play unless .yarnrc.yml says otherwise, and what reads the packages here reads no
    .pnp.cjs (`why`): the index's restore lays the same lockfile out in node_modules, in the container's copy only,
    and a `build_edited` gap per folder says so. The dynamic step keeps the project's own linker."""
    plug = [folder for folder in restored["restores"].get("yarn", ()) if _plug_n_play(project_dir / folder)]
    if not plug:
        return restored
    linked = [f"export YARN_NODE_LINKER=node-modules; {line}" if "corepack yarn" in line else line
              for line in (*restored["lines"], *restored["generate"])]
    return {**restored, "lines": linked[:len(restored["lines"])], "generate": linked[len(restored["lines"]):],
            "gaps": [*restored["gaps"], *({"kind": "build_edited", "path": folder, "detail": (
                "Yarn's Plug'n'Play (.yarnrc.yml sets no nodeLinker, or pnp): the index's restore lays the same "
                f"lockfile out in node_modules (YARN_NODE_LINKER=node-modules) in the container's copy, as {why}")}
                for folder in plug)]}


def _plug_n_play(folder: Path) -> bool:
    """Whether Yarn lays `folder` out on Plug'n'Play: a .yarnrc.yml with no nodeLinker of node-modules or pnpm, or none
    where the `packageManager` Corepack runs is Yarn 2 or later."""
    rc = folder / ".yarnrc.yml"
    if rc.is_file():
        try:
            linker = _yaml(rc.read_text(encoding="utf-8", errors="replace")).get("nodeLinker")
        except (OSError, ValueError):  # Yarn refuses a file it cannot read, and the restore says so
            return False
        return linker not in ("node-modules", "pnpm")
    # shortcut: the folder's own `packageManager`, as `preparation.node_prepare` names a manager, not Corepack's walk
    # up to a parent's; follow it when a measured project keeps Yarn's version above its lockfile.
    try:
        manifest = json.loads((folder / "package.json").read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return False
    named = manifest.get("packageManager") if isinstance(manifest, dict) else None
    name, _, version = str(named or "").partition("@")
    return name == "yarn" and (versions.npm_major("", locked=version) or 0) >= 2


def _runs(out_dir: Path, cause: str | None) -> list[dict]:
    """A run per phase the container's record holds, with its log's tail, `ERROR` lines and memory peak; the
    operation's `cause` leads the last one's tail."""
    record = out_dir / "container-runs.jsonl"  # `container.RECORD_NAME`
    rows = [json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()
            if line.strip()] if record.is_file() else []
    runs = []
    for row in rows:
        log = out_dir / f"{row.get('phase')}.log"
        text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
        peak = re.findall(r"DAODAN_PEAK (\d+)", text)
        errors = [line[line.find(" ERROR ") + 7:][:200] for line in text.splitlines() if " ERROR " in line]
        runs.append({"prefix": "", "phase": row.get("phase"), "returncode": row.get("exit_code"),
                     "seconds": row.get("duration_seconds", 0), "image": IMAGE,
                     "peak_mb": round(int(peak[-1]) / 2**20) if peak else None, "stdout_tail": "",
                     "stderr_tail": text[-2500:], "stderr_errors": len(errors),
                     "stderr_error_examples": list(dict.fromkeys(errors))[:5]})
    if runs and cause:
        runs[-1]["stderr_tail"] = f"{cause}\n{runs[-1]['stderr_tail']}"
    return runs


def index(project_dir: Path, work_dir: Path, files: list[str] | None = None, tsconfig: str | None = None, *,
          roots: set[str], paths=(), members: dict | None = None, toolchains=(), refused=(), engine=None,
          memory: int = MIN_FREE, declared: dict | None = None, tsconfigs: list[str] | None = None) -> IndexResult:
    """The scip-typescript index of `project_dir` for `files` (default: every JS/TS file outside
    `node_modules`), `tsconfig` the configuration a root without one extends, `roots` the folders of its packages,
    `paths` the aliases of its units, `members` the folders of the packages reached by name and `toolchains` the
    Node it states, all as the pre-map names them (`structure`); `engine` and `memory` are the container's. See
    the module's docstring."""
    from daodan.core import container
    from daodan.core import node_preparation
    from daodan.core.indexers import runtime
    project_dir, work_dir = Path(project_dir).resolve(), Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    runtime.clear(work_dir, "scip-typescript")
    aliases, gaps = _aliases(paths, members)
    restored = node_modules(project_dir, _prepared(project_dir, roots, refused, runtime_roots=(), toolchains=toolchains),
                            "TypeScript's resolver reads no .pnp.cjs")
    plan = restored["restores"]
    # A package another reaches by name (a member, a `file:` dependency) is installed by the restore that reaches it.
    reached = set((members or {}).values())
    gaps += [gap for gap in restored["gaps"] if gap["path"] not in reached]
    stated = [t for t in toolchains if t.get("tool") == "node" and t.get("version")]
    chains = preparation.toolchains(stated, required=("node",))
    runtime_plan = restored.get("runtime", {})
    gaps.extend(runtime_plan.get("gaps", ()))
    chains["files"] = list(dict.fromkeys([*chains["files"], *runtime_plan.get("files", ())]))
    chains["hosts"] = (*chains["hosts"], *runtime_plan.get("hosts", ()))
    # A name such as latest and a range need the interpreter selected inside Kiri.
    pin = next((str(t["version"]) for t in stated if versions.tool_request(str(t["version"])) == "pin"), "")
    known = versions.npm_major(pin)
    major = str(known) if known is not None else """$(node -p 'process.versions.node.split(".")[0]')"""
    # Daodan's npm runs on Daodan's Node: on an older one the project states it stops before it installs.
    types = " ".join([f"PATH={T}/node/bin:$PATH", "python3", TYPES, WORK, major, TYPES_DIR,
                      *(shlex.quote(root or ".") for root in sorted(roots))])
    if files is None:
        files = sorted(path.relative_to(project_dir).as_posix() for path in _project_files(project_dir)
                       if path.suffix.lower() in READS)
    parts = components.listed(project_dir, files)
    plan_file = work_dir / "components.json"
    plan_file.write_text(json.dumps(parts), encoding="utf-8")
    config = work_dir / "tsconfig.generated.json"
    extends = _tsconfig(project_dir, config, [*(rel for rel in files if rel.lower().endswith(SUFFIXES)),
                                              *components.include(parts)], tsconfig, aliases)
    extensions = list(_extending(project_dir, tsconfigs))
    generators = sorted({(folder, command) for _here, folder, _file, command in extensions if command})
    restore_lines, shared = node_preparation.options(
        restored, stated, (declared or {}).get("hosts", ()), install_runtime=True)
    prepare = PREPARE.format(node="\n".join(preparation.setup(["node"])["lines"]), install=INSTALL,
                             chains="\n".join(chains["lines"]),
                             restores="\n".join(restore_lines), types=types,
                             generators="\n".join(generator(folder, command) for folder, command in generators),
                             frameworks="\n".join(components.install(parts)))
    out_dir = work_dir / "container"
    shutil.rmtree(out_dir, ignore_errors=True)
    budget = preparation.resources(preparation.node, project=project_dir, least=memory,
                                   env={**preparation.ENV, "TERM": "dumb"})
    execute = EXECUTE.format(heap=preparation.node.heap_mb(budget["memory"]),
                             components=components.generate(WORK, INDEXER) if parts else "")
    result = container.run_in_container(
        project_dir, ["bash", "-c", execute], image=IMAGE, out_dir=out_dir,
        prepare=["bash", "-c", prepare], outputs=[OUT], scip_output=True, **budget, timeout=EXECUTING,
        prepare_timeout=PREPARING, despite_cut=True, engine=engine, **shared,
        registries=tuple(dict.fromkeys([*preparation.NODE_REGISTRIES, *restored["hosts"], *chains["hosts"],
                                        *(declared or {}).get("hosts", ())])),
        inputs=lambda: {CONFIG: config, TYPES: Path(__file__).with_name("typescript_types.py"),
                        UNBOUND: Path(__file__).with_name("typescript_unbound.js"),
                        CONFIGURE: Path(__file__).with_name("typescript_config.js"),
                        **({components.LIST: plan_file, components.SCRIPT: Path(__file__).with_name("components.cjs")}
                           if parts else {}),
                        **{f"{preparation.IN}/{name}": preparation.fetched(url, digest, name)
                           for url, digest, name in (preparation.NODE, *chains["files"])}})
    if result["state"] == "gap":
        return runtime.refused("scip-typescript", VERSION, runtime.Unavailable(result["cause"], result["remedy"]))
    cut = "cut off at its time limit" if result["state"] == "timeout" else None
    runs = _runs(out_dir, result.get("cause") or cut)
    log = out_dir / "prepare.log"
    prepared = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    said = preparation.log_gaps(prepared)
    if any(gap.get("tool") == "scip-typescript" for gap in said):
        cause = f"scip-typescript {VERSION} could not be installed in the container: {runtime.excerpt(prepared)}"
        return runtime.refused("scip-typescript", VERSION, runtime.Unavailable(
            cause, "check the network: Daodan installs scip-typescript from the npm registry"))
    gaps += result.get("gaps") or []  # what the container run reports itself (a tracked link it did not copy)
    gaps += chains["gaps"] + said
    generated = [{"command": command, "path": folder, "version": version}
                 for folder, version, command in GENERATED.findall(prepared)]
    log = out_dir / "execute.log"
    exec_text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    gaps += _unread(exec_text, extensions)
    output = work_dir / "scip-typescript-0.scip"
    # The index is there only once the indexer ended with 0 (`EXECUTE`): a run cut after that was in the checker's pass.
    if (out_dir / "out/index.scip").is_file() and (
            result["state"] == "timeout" or result["state"] == "done" and result.get("exit_code") == 0):
        os.replace(out_dir / "out/index.scip", output)
        gaps += runtime.checker_gaps("TypeScript's checker", exec_text, result["state"], ".", CHECK)
    if (out_dir / "out/unbound.jsonl").is_file():  # beside its index, where `unanswered` reads it
        os.replace(out_dir / "out/unbound.jsonl", output.with_suffix(".unbound.jsonl"))
    # The Vue components' generated documents become theirs, with the checker's pass beside the index.
    report = components.rewrite(output, out_dir / "out/components.json", project_dir) if parts else {}
    gaps += components.gaps(report, exec_text)
    if runs and runs[-1]["phase"] == "execute":
        runs[-1].update(index=str(output) if output.is_file() else None,
                        index_bytes=output.stat().st_size if output.is_file() else 0)
    out = runtime.outcome("scip-typescript", VERSION, runs, gaps=gaps)
    # On the indexer's record, which the stage's report and each language's store entry carry.
    out["indexer"]["types"] = re.findall(r"DAODAN-TYPES-ADDED (\S+)", prepared)
    if report.get("tools"):
        out["indexer"]["frameworks"] = sorted(report["tools"].values(), key=lambda item: item["tool"])
    if generated:
        out["indexer"]["generated"] = generated
    configs = {"configs": {"components": {rel: {key: entry[key] for key in ("tool", "error") if key in entry}
                                          for rel, entry in report.get("components", {}).items()}}} if report else {}
    return {**out, "restores": plan, "tsconfig_extends": extends, **configs, **({"gaps": gaps} if gaps else {})}
