#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""Flows of a snapshot: links deduced from the project's link rules, then followed.

A model writes the rules once per project (`daodan/flow-rules/v1`); this module only
applies them, so the same snapshot and rules always give the same links. A rule
says where a construct is and what it means. A link that exists only through a rule of
that file, or through a classification a model supplied, says so (`rule: true`): the file
names no author for a rule, so each of its rules counts as a model's
(`edge_view.generators`).

Where, one of:

- `callee`: `file::name`, a project function the call resolves to, or a value of that
  name declared there and called by its name (a store hook a library creates).
- `written`: the callee as written, dotted, for calls that go through a library
  object (`router.post`, `db.*.find_one|find`); `*` is a whole part, `|` separates
  alternatives of one part, never two dotted callees: `a.save|b.save` is two rules. The part
  of a receiver that is no name is `(expr)`: `items().find()` is `(expr).find`. `in`
  restricts it to directories or single files.
- `attribute`: a markup attribute bound to a handler (`on*`), within `in`.

What (`link`):

- `scrive` / `legge`: a store access. `key` is `argN`, `partN` (a written part),
  `selector` (`s => s.field`), `object` (`{field: ...}`, also returned by a function
  argument), `member` (the property read on the call's result) or `holder` (the
  call is made on a handle assigned in the same file as `handle = store.key` or
  `handle = store[KEY]`: a variable the snapshot's scopes bind to that assignment, or an
  attribute of `self` or `this` that the class assigns so, or on `store[KEY]` itself
  (`db[COLLECTION].find()`, `get_db()[COLLECTION].find()`); KEY is a text or a constant bound
  to one; a receiver with no such assignment is not this store, one the snapshot does not
  resolve is a gap, and so is an index that is no such text, with its own cause: computed,
  imported and linked to no declaration, `module.NAME`, `self.NAME`). With `actions_in`
  a key naming a function declared as a property under those prefixes is a call to
  it, also through the variable that holds it.
- `rotta` / `offre`: a route reached or declared; `route` gives `service`, `method`,
  `path`, each a literal, `argN`, `partN`, `argN.argM` (an argument of the call written
  as argument N: `fetch(apiPath('/x'))`) or `argN.key` (a key of the object written there:
  `{method: 'POST'}`), with `|value` for when that argument or key is absent. `strip`, a field of the rule beside
  `route`, removes a leading text from the path. The path is read as a schema (`REST`): query
  and base URL are cut, each parameter is `{}`, a template counts. With `decorates` the route
  belongs to the decorated function; with `handler` (`argN` or `last`) to the
  function passed there, named or written in place (then named by its route,
  `METHOD path`), as when a route is registered outside any function.
- `attiva`: a user action bound to the handler in `handler` (`argN` or `last`), or to
  the handler an `attribute` names.
- `ingresso`: an entry point of kind `entry`; with `decorates`, the decorated function.

A store rule may name the store's `node_type`, from the closed list of the flow model
(`database`, `coda`, ...): the explorer draws the store with that type's icon.

A call is read from its file's syntax tree (`Tree`), its arguments, the keys of an object
and the assignment of a name from the nodes and the snapshot's own resolution of names, never
from the lines of the file; where the tree cannot be read (the file changed since the snapshot,
a grammar that does not load) the rule yields a gap for that call, with the cause.
A value counts only when it is a literal or a constant bound to one; a computed
one is a gap, never a guess. A store link needs the same store and key, a route
link the same service and method and a path schema that meets: the most literal
route wins, a tie is an uncertain link, a gap with its candidates. A route `find_entry_points` declares (a route
handler, not a page, on a function the snapshot resolves) is offered too, with the service `*`: it meets a call of
any service, and a route of the call's own service, from a rule, comes before it; a catch-all path is a gap. A call the
engine resolves into the HTTP client table (`daodan/data/http-clients.json`) asks for a route with no rule, its URL and method
read where the table says, as a rule reads them (at their place, or passed by name where the engine's occurrence at
the keyword names the parameter of that place, the row's `parameters`), and so does a call of a wrapper
`http_wrappers.py` proves, by the rule it proposes; with no rule naming one service, they ask with none and meet only
the declared routes. The services of others the brief lists (the
stack step's technologies and the external modules of the module graph, by id) are nodes too: a symbol in a file
a service cites as evidence uses it (`dichiarato`), except in a file where an engine resolved a call into a package
the stack step ties to that service: there the function that makes such a call uses it, once per service and at its
first call (`dedotto`, with the engine's resolver); a call in a test file is no use, and is counted in the service's
`in_tests`. Code outside
any named function, a callback passed as an argument included, belongs to its module,
the node `file::<module>`; a route it declares or an entry point needs a named function.
A call whose destination the static analysis leaves open (`edge_view.undecided`) links what is proved, the
declaration of its contract, and goes in `undecided` with its candidates: no candidate is a link, and a run that saw
one of them adds that link and takes none away.
A component written as an element (`<Paywall />`) is called by the function that writes it.

    python flows.py links MANIFEST --rules RULES
    python flows.py trace MANIFEST --rules RULES (--from NODE | --to NODE | --through NODE)
    python flows.py wrappers MANIFEST [--rules RULES]    (the `rotta` rules `http_wrappers.py` proposes, and its gaps)
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
from collections import Counter, defaultdict, deque
from functools import cache, cached_property
from pathlib import Path, PurePosixPath

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import binder  # noqa: E402
from daodan.core import edge_view  # noqa: E402
from daodan.core import graph_algorithms  # noqa: E402
from daodan.core.link_types import ANY_METHOD, ANY_SERVICE, REST, join  # noqa: E402
from daodan.core import semantic_store  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.snapshot_store import _unpack, logical_digest, open_snapshot  # noqa: E402
from daodan.core.languages.semantic import NAMELESS  # noqa: E402

RULES_SCHEMA = "daodan/flow-rules/v1"
LINKS_SCHEMA = "daodan/flow-links/v6"  # address evidence is separate from call edges
FLOW_SCHEMA = "daodan/flow/v1"
INVESTIGATION_SCHEMA = "daodan/investigation/v1"  # not a trace: no `complete`, see `investigate`
LINKS = ("scrive", "legge", "rotta", "offre", "attiva", "ingresso")
MAX_EDGES = 5000
MODULE = "<module>"  # the node of the code a file runs outside any named function
# The ecosystem of the stack step's packages for the manager an engine's symbols name (SCIP's `scheme manager package
# version`): scip-python writes `python`, scip-typescript `npm`, scip-java `maven`, scip-go `gomod`, rust-analyzer
# `cargo`, scip-dotnet `nuget`.
ECOSYSTEMS = {"python": "pypi", "npm": "npm", "maven": "maven", "gomod": "go", "cargo": "crates", "nuget": "nuget"}
_FIELDS = {"callee", "written", "attribute", "in", "link", "store", "key", "actions_in", "route", "strip",
           "decorates", "handler", "entry", "node_type"}
# The `source` of a classified entry that is a rule of the file (`regola`) or a model's answer (`modello`); `registro` is Daodan's own.
RULE_SOURCES = ("regola", "modello")
NODE_TYPES = ("attore", "schermata", "funzionalità", "servizio o API", "gateway", "database", "coda",
              "autenticazione", "dispositivo", "filesystem", "altro")
# A rule's own fields (`arg0`, `part1`, `arg1.method|GET`), not source text.
_ARG = re.compile(r"(arg|part)(\d+)$")
_NESTED = re.compile(r"arg(\d+)\.(arg\d+|[A-Za-z_$][\w$]*)(?:\|(.*))?$")
TREES = 64  # the syntax trees `Facts` keeps at once, the oldest dropped first: a file is read in runs
DYNAMIC = "(expr)"  # the part the snapshot writes for a receiver that is no name: `items().find()`
# The nodes of the grammars the rules read (JavaScript, TypeScript, Python), as `entries.py` names the ones it reads.
NAMES = ("identifier", "shorthand_property_identifier")  # a variable, `{ method }`
OBJECTS = ("object", "dictionary")
SPREADS = ("spread_element", "dictionary_splat")
MEMBERS = ("member_expression", "attribute")
SUBSCRIPTS = ("subscript_expression", "subscript")
LAMBDAS = ("arrow_function", "lambda")  # what a selector is written as
ASSIGNMENTS = ("variable_declarator", "assignment_expression", "assignment")  # where a name is given a value
WRAPPERS = ("parenthesized_expression", "as_expression", "satisfies_expression", "non_null_expression",
            "await_expression", "await")  # what only wraps an expression: its value is the inner one's


def _dotted(node) -> bool:
    """Whether a node is a name, or a dotted name all the way down: `handler`, `module.handler`, `self.rows`."""
    while node is not None and node.type in MEMBERS:
        node = node.child_by_field_name("object")
    return node is not None and node.type in ("identifier", "this")


def _unwrapped(node):
    """The expression inside what only wraps it: parentheses, a type assertion, `await`."""
    while node is not None and node.type in WRAPPERS:
        node = next((child for child in node.named_children if not child.is_extra), None)
    return node



# ---------------------------------------------------------------- rules

def load_rules(path: Path) -> list[dict]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if payload.get("schema") != RULES_SCHEMA or not isinstance(payload.get("rules"), list):
        raise ValueError(f"rules must be {RULES_SCHEMA} with a rules list")
    return recorded_rules(payload)


def recorded_rules(payload: dict) -> list[dict]:
    """Every rule of a rules file: the supplied ones, then those the analysis asked of a model (`model_rules`)."""
    asked = payload.get("model_rules", [])
    if not isinstance(asked, list):
        raise ValueError("model_rules must be a list")
    return validate_rules([*payload["rules"], *asked], recorded=True)


def supplied(stored: dict, rules: list[dict] | None, classified=()) -> dict:
    """The rules file `stored` with what a caller supplies: `rules`, in place of every link rule there (the shapes
    already classified stay, unless classified again), and the shapes `classified` now."""
    kept, asked = stored.get("rules", []), stored.get("model_rules", [])
    made = {"schema": RULES_SCHEMA, "project_rules": bool(stored and stored.get("project_rules", True))}
    if rules is not None:
        replaced = {(r.get("reader"), r.get("shape")) for r in rules}
        kept, asked = ([r for r in part if "shape" in r and (r["reader"], r["shape"]) not in replaced]
                       for part in (kept, asked))
        kept = [*kept, *rules]
        made["project_rules"] = True
    elif "inputs_digest" in stored:
        made["inputs_digest"] = stored["inputs_digest"]
    made |= {"rules": [*kept, *classified], **({"model_rules": asked} if "model_rules" in stored else {})}
    recorded_rules(made)
    return made


def validate_rules(rules: list, *, recorded=False) -> list[dict]:
    decisions = {}
    for index, rule in enumerate(rules):
        where = f"rule {index}"
        if not isinstance(rule, dict) or rule.get("link") not in LINKS:
            raise ValueError(f"{where}: link must be one of {', '.join(LINKS)}")
        if "shape" in rule or "reader" in rule:
            from daodan.core import entries
            from daodan.core import entry_points
            if rule.get("source") != "modello":
                raise ValueError(f"{where}: supplied classifications must have source modello; registry decisions come from Daodan")
            if set(rule) != {"link", "reader", "shape", "entry", "source"} or rule["link"] != "ingresso" or (
                    rule["reader"] not in (entries.ATTRIBUTE, entries.ARGUMENT, entries.DECORATOR, entries.NOIR, entries.MANIFEST,
                                             *(source.NAME for source in (*entry_points.FRAMEWORK_SOURCES, *entry_points.TEMPLATE_SOURCES)))
                    or not isinstance(rule["shape"], str) or not rule["shape"]
                    or rule["entry"] not in (*entries.ENTRY_KINDS, entries.NO_ENTRY)):
                raise ValueError(f"{where}: invalid shape classification or entry kind")
            key = (rule["reader"], rule["shape"])
            if key in decisions and decisions[key] != rule["entry"]:
                raise ValueError(f"{where}: conflicting classifications of {key}")
            decisions[key] = rule["entry"]
            continue
        places = [name for name in ("callee", "written", "attribute") if isinstance(rule.get(name), str)]
        if len(places) != 1:
            raise ValueError(f"{where}: exactly one of callee, written, attribute")
        if places == ["callee"] and "::" not in rule["callee"]:
            raise ValueError(f"{where}: callee must be file::name")
        if places == ["attribute"] and rule["link"] != "attiva":
            raise ValueError(f"{where}: an attribute rule is an attiva link")
        need = {"scrive": ("store", "key"), "legge": ("store", "key"), "rotta": ("route",), "offre": ("route",),
                "attiva": () if places == ["attribute"] else ("handler",), "ingresso": ("entry",)}[rule["link"]]
        missing = [name for name in need if not rule.get(name)]
        if missing:
            raise ValueError(f"{where}: {rule['link']} needs {', '.join(missing)}")
        if rule["link"] == "ingresso" and not recorded:
            from daodan.core import entries
            # These two spellings are stored in maps and v1 rule files predating the ten entry kinds.
            if rule["entry"] not in (*entries.ENTRY_KINDS, "azione", "lavoro pianificato"):
                raise ValueError(f"{where}: unknown entry kind {rule['entry']!r}")
        if rule["link"] in ("rotta", "offre") and set(rule["route"]) != {"service", "method", "path"}:
            raise ValueError(f"{where}: route has exactly service, method and path")
        if rule["link"] in ("rotta", "offre") and rule["route"]["service"] == ANY_SERVICE:
            raise ValueError(f"{where}: the service {ANY_SERVICE} is reserved for the routes find_entry_points declares: "
                             "a rule names the service of its route")
        if "handler" in rule:
            # `handler` is a field of the rule (`arg1`, `last`), not source text.
            if rule["link"] not in ("offre", "attiva") or not re.fullmatch(r"arg\d+|last", str(rule["handler"])):
                raise ValueError(f"{where}: handler is argN or last, on an offre or attiva rule")
            if rule.get("decorates"):
                raise ValueError(f"{where}: handler or decorates, not both")
        unknown = sorted(set(rule) - _FIELDS)
        if unknown:
            raise ValueError(f"{where}: unknown field {', '.join(unknown)}")
        if "node_type" in rule and (rule["link"] not in ("scrive", "legge") or rule["node_type"] not in NODE_TYPES):
            raise ValueError(f"{where}: node_type belongs to a store rule and is one of {', '.join(NODE_TYPES)}")
    return rules


def _under(file: str, prefixes) -> bool:
    # not `paths.inside`, where '' is the root: here an empty prefix (a rule's `in`, `--boundary`) holds no file
    if isinstance(prefixes, str):  # one place written as a text: read letter by letter, a dot in it would be the root
        prefixes = [prefixes]
    return not prefixes or any(p == "." or file == p or file.startswith(p.rstrip("/") + "/") for p in prefixes)


def _written(rule: dict, parts: list[str], file: str) -> bool:
    pattern = rule["written"].split(".")
    return (len(pattern) == len(parts) and _under(file, rule.get("in"))
            and all(want == "*" or part in want.split("|") for want, part in zip(pattern, parts)))


# ---------------------------------------------------------------- source

class Source:
    """Verified text of the snapshot's files: a file edited since the snapshot is a gap."""

    def __init__(self, store):
        self.store = store
        self.root = Path(store["root"])
        self.cache: dict[str, list[str] | None] = {}

    def lines(self, rel: str) -> list[str] | None:
        if rel not in self.cache:
            entry = self.store.get_file(rel, semantic=False) or {}
            try:
                text = (self.root / rel).read_bytes().decode("utf-8", errors="replace")
                text = text.replace("\r\n", "\n").replace("\r", "\n")
            except OSError:
                text = None
            self.cache[rel] = text.split("\n") if text is not None and snapshot.hash_text(text) == entry.get("hash") else None
        return self.cache[rel]


class Tree:
    """A file's verified text with its syntax tree and its grammar: what a rule reads a call, a value or a handle from."""

    def __init__(self, file: str, source: bytes, root, grammar: str):
        self.file, self.source, self.root, self.grammar = file, source, root, grammar

    @cached_property
    def assigned(self) -> list[tuple[str, tuple[int, int], object]]:
        """Where the file gives a name a value, `(name, (line, column), value node)`: `name = value`,
        `const name = value`; not a keyword argument, a default or an operand."""
        from daodan.core import entries
        return [item for item in entries._assignments({}, self.file, self.source, self.root)
                if item[2].parent.type in ASSIGNMENTS]

    @cached_property
    def placed(self) -> dict[tuple[int, int], object]:
        """The value given at each place `assigned` lists."""
        return {at: value for _, at, value in self.assigned}



# ---------------------------------------------------------------- snapshot facts

class Facts:
    def __init__(self, store, db, view: dict | None = None):
        """References are read only through the snapshot's edge view (`view`, loaded when not given)."""
        self.store, self.db = store, db
        view = view if view is not None else edge_view.load_edge_view(store)
        self.source = Source(store)
        self.declarations = {row[0]: {"id": row[0], "file": row[1], "name": row[2], "kind": row[3],
                                      "line": row[4], "column": row[5], "end": row[6], **_unpack(row[7])}
                             for row in db.execute("SELECT id,file,name,kind,l0,c0,l1,payload FROM sem_declarations")}
        self.functions = defaultdict(list)
        self.by_name = defaultdict(list)
        self.bindings_by_file = defaultdict(list)
        for declaration in self.declarations.values():
            if declaration["kind"] in ("function", "method"):
                self.functions[declaration["file"]].append(declaration)
            if declaration.get("scope") == "module":
                self.by_name[declaration["name"]].append(declaration)
                if declaration["kind"] == "binding":
                    self.bindings_by_file[declaration["file"]].append(declaration)
        self.resolver = semantic_store._Resolver(db)
        self._trees: dict[str, Tree | str] = {}  # a file's tree, else why it has none
        self._grammars: dict[str, str | None] = {}
        self.reads = defaultdict(list)
        self.uses = defaultdict(list)  # the reads and the calls of a file
        for ref in view["reads"]:
            span = ref.get("span") or [None, None]
            self.reads[(ref["file"], span[0], span[1])].append(ref)
            self.uses[ref["file"]].append(ref)
        # The symbols the index names where the snapshot lists no reference (a keyword argument's parameter), by place.
        self.occurrences = defaultdict(list)
        for edge in view.get("occurrences") or ():
            if edge.get("c0") is not None:
                self.occurrences[(edge["file"], edge["l0"], edge["c0"])].append(edge["symbol"])
        from daodan.core import link_strategies
        self.called = defaultdict(list)
        self.calls_at = defaultdict(list)  # the calls the snapshot records, by where their callee starts
        self.native_dispatch_callers = link_strategies.native_dispatch_callers(view)
        for ref in view["references"]:
            span = ref.get("span") or [None, None]
            self.calls_at[(ref["file"], span[0], span[1])].append(ref)
            self.uses[ref["file"]].append(ref)
            # Even an unknown second call prevents an inline callback from
            # being identified with its one supposedly unique destination.
            self.called[ref["caller"]].append(
                ref["target_id"] if ref["resolution"] == "resolved" and not edge_view.uncertainty(ref) else None)
        self.imports = defaultdict(set)
        for source, target in db.execute("SELECT source,target FROM sem_edges"):
            self.imports[source].add(target)
        # The names a file imports from a file of the project, and (file, name) -> module for those it imports from
        # outside it: a package's name is the package's, never a function of the project that happens to share it.
        project = set(db.execute("SELECT file,module FROM sem_modules"))
        self.imported, self.outside = defaultdict(set), {}
        for file, name, payload in db.execute("SELECT file,name,payload FROM sem_bindings WHERE kind='import'"):
            module = _unpack(payload).get("module")
            if (file, module) in project:
                self.imported[file].add(name)
            else:
                self.outside[file, name] = module or "another module"
        self._nodes: dict[str, str | None] = {}
        self.route_named: dict[str, str] = {}  # a function written in place as a route handler: its route
        self._held: dict[str, Counter] = {}  # per file: how many functions hold each node as their own (`own_node`)
        self.env_constants: dict[str, str] = {}
        self._map_loaded: set[str] = set()
        self._map_poisoned: set[tuple[str, tuple[str, ...]]] = set()
        self._map_values: dict[tuple[tuple[str, tuple[str, ...]], str], list[tuple[Tree, object]]] = defaultdict(list)

    def targets(self, name: str, file: str, line: int, column: int, kinds: tuple) -> list[str]:
        """Declarations an identifier names: its resolved read, else the one module-level
        declaration of that name in the file or in a file it imports, else the only one
        in the project when the file imports that name."""
        at = self.reads.get((file, line, column), ())
        if any(edge_view.uncertainty(ref) for ref in at):
            return []
        resolved = [ref["target_id"] for ref in at
                    if self.declarations.get(ref.get("target_id") or "", {}).get("kind") in kinds]
        if resolved:
            return resolved
        named = [d for d in self.by_name.get(name, ()) if d["kind"] in kinds]
        near = [d["id"] for d in named if d["file"] == file or d["file"] in self.imports.get(file, ())]
        if len(near) == 1:
            return near
        return [named[0]["id"]] if len(named) == 1 and name in self.imported.get(file, ()) else []

    def file_function(self, name: str, file: str) -> str | None:
        """The one function or method of that name declared at module level in `file` itself; None when there is none
        or several, or when the file's script has a binding of that name (an import, a destructured variable): what a
        template names then is that binding, not a method of some object. A template's expression names what its
        reference resolves to, or what its own script defines (an Options API method), never a function another
        file declares."""
        if self.db.execute("SELECT 1 FROM sem_bindings WHERE file=? AND scope='module' AND name=?", (file, name)).fetchone():
            return None
        found = [d for d in self.by_name.get(name, ()) if d["file"] == file and d["kind"] in ("function", "method")
                 and not d.get("contract")]
        return self.node(found[0]["id"]) if len(found) == 1 else None

    def tree(self, file: str) -> Tree | str:
        """A file's tree, read once and kept while its neighbours are read; else why it has none: `""` when the file
        is not the snapshot's text any more, else that no grammar is known for it or that its grammar did not load."""
        if file not in self._trees:
            from daodan.core import entries
            if len(self._trees) >= TREES:
                del self._trees[next(iter(self._trees))]
            source, grammar = entries._file(self, file, template=False)
            if grammar is None:
                self._trees[file] = "" if self.source.lines(file) is None else f"no grammar is known for {file}"
            elif (root := entries._parse(source, grammar)) is None:
                failure = entries._treesitter.load_failure(grammar)
                self._trees[file] = f"grammar {grammar} not loaded" + (f": {failure}" if failure else "")
            else:
                self._trees[file] = Tree(file, source, root, grammar)
        return self._trees[file]

    def grammar(self, file: str) -> str | None:
        """The grammar the snapshot read a file with."""
        if file not in self._grammars:
            profile = (self.store.get_file_header(file) or {}).get("parser_profile") or {}
            self._grammars[file] = profile.get("grammar")
        return self._grammars[file]

    @cached_property
    def classes(self) -> dict[str, list[dict]]:
        from daodan.core import entries
        return entries._classes(self)

    def bindings(self, file: str, scope: str | None, name: str) -> tuple[list[tuple] | None, str | None]:
        """Every binding of a name in the nearest scope of the snapshot that binds it, seen from `scope`: `(kind, id)` of
        a declaration or `(kind, payload)` of an import; more than one where the scope binds the name again. None and
        why where no scope does, or the snapshot did not resolve a scope (`_Resolver.lexical`, which gives up there)."""
        while scope:
            record = self.resolver.scope_record(file, scope)
            if record is None or record.get("unresolved"):
                return None, "scope-missing" if record is None else "scope-unresolved"
            if found := self.resolver.bindings_named(file, scope, name):
                return found, None
            scope = record.get("parent")
        return None, "unbound-name"

    def bound(self, file: str, scope: str | None, name: str) -> tuple | None:
        """What the snapshot's scopes bind a name to when they bind it once: `("declaration", id)` or `("import", ...)`."""
        found, _ = self.bindings(file, scope, name)
        return found[0] if found and len(found) == 1 else None

    def element(self, file: str, span: list) -> bool:
        """Whether the read at `span` is the name of an element's tag (`<Paywall />`), in a file of JSX."""
        from daodan.core import entries
        tree = self.tree(file) if self.grammar(file) in entries.JSX_GRAMMARS else None
        if not isinstance(tree, Tree):
            return False
        node = tree.root.named_descendant_for_point_range((span[0] - 1, span[1]), (span[2] - 1, span[3]))
        return node.parent is not None and node.parent.type in entries.JSX_TAGS \
            and node.parent.child_by_field_name("name") == node

    def property_label(self, declaration: dict) -> str | None:
        """The property an anonymous function is the value of: `name: (...) => ...`."""
        from daodan.core import entries
        tree = self.tree(declaration["file"])
        if not isinstance(tree, Tree) or not declaration.get("span"):
            return None
        span = declaration["span"]
        node = tree.root.descendant_for_point_range((span[0] - 1, span[1]), (span[2] - 1, span[3]))
        pair = node.parent if node.type in (*entries.FUNCTIONS, "lambda") else None
        if pair is None or pair.type != "pair" or pair.child_by_field_name("value") != node:
            return None
        return _key_name(pair.child_by_field_name("key"), tree)

    def node(self, declaration_id: str | None) -> str | None:
        """The named symbol a declaration belongs to. An anonymous function counts as the
        property it is the value of, inside its owner, or as its owner."""
        if declaration_id not in self._nodes:
            declaration, labels = self.declarations.get(declaration_id or ""), []
            while declaration is not None and self.folds(declaration):
                label = self.property_label(declaration)
                if label:
                    labels.insert(0, label)
                declaration = self.owner(declaration)
            name, file = None, declaration_id.split("::", 1)[0] if declaration_id else None
            if declaration is not None:
                base = self.route_named.get(declaration["id"]) or \
                    (declaration.get("qualified_name") or declaration["name"]).replace(".(anonymous)", "")
                name = f"{file}::{'.'.join([base, *labels])}"
            elif labels:
                # Properties of an object no named function holds: a store created at module level.
                name = f"{file}::{'.'.join(labels)}"
            self._nodes[declaration_id] = name
        return self._nodes[declaration_id]

    def owner(self, declaration: dict) -> dict | None:
        """The declaration whose scope holds this one: the class of a method, the function a closure is written in."""
        scope = str(declaration.get("scope") or "")
        return self.declarations.get(f"{declaration['file']}::{scope.removeprefix('scope-')}")

    def folds(self, declaration: dict) -> bool:
        """Whether a declaration is no node of its own: an anonymous function counts as the function that holds it, unless a
        route names it. So does a function the other readers write with no name (`NAMELESS`: a lambda, a Go func literal) when a
        function that holds it is one a route names (`route_named`): its calls are the handler's. Elsewhere it keeps its node, as in
        the rest of the graph."""
        if declaration["id"] in self.route_named or declaration["name"] not in NAMELESS:
            return False
        if declaration["name"] == "(anonymous)":
            return True
        holder = self.owner(declaration)
        while holder is not None and holder["id"] not in self.route_named:
            holder = self.owner(holder)
        return holder is not None

    def notes(self, file: str) -> list[str]:
        """What the semantic reading of a file says it left unresolved (`semantic.ANONYMOUS_DEFAULT`, ...)."""
        row = self.db.execute("SELECT payload FROM sem_coverage WHERE file=?", (file,)).fetchone()
        return _unpack(row[0]).get("notes", []) if row else []

    def name_routes(self, names: dict[str, str]) -> None:
        """Name functions written in place as route handlers by their route (`route_named`); the nodes read so far are read again."""
        self.route_named.update(names)
        self._nodes.clear()
        self._held.clear()

    def own_node(self, declaration_id: str | None) -> str | None:
        """The node of a function that is its own: a function with a name, an anonymous one a route names or that is the value of a
        property (its node is the property's), and the only one of its file to hold that node (the `(lambda)` of one method are one
        name). None otherwise: a route bound to it would carry the steps of the others, or of the function that holds it."""
        declaration = self.declarations.get(declaration_id or "")
        if declaration is None or not self._holds(declaration):
            return None
        node = self.node(declaration_id)
        file = declaration["file"]
        if file not in self._held:
            self._held[file] = Counter(self.node(d["id"]) for d in self.functions.get(file, ()) if self._holds(d))
        return node if self._held[file][node] == 1 else None

    def _holds(self, declaration: dict) -> bool:
        return not self.folds(declaration) or self.property_label(declaration) is not None

    def named(self, declaration_id: str | None) -> str | None:
        declaration = self.declarations.get(declaration_id or "")
        if declaration is None:
            return None
        return f"{declaration['file']}::{declaration.get('qualified_name') or declaration['name']}"

    def enclosing(self, file: str, line: int, skip: str | None = None, *, column: int | None = None) -> dict | None:
        """The innermost named function whose lines hold `line`."""
        holders = [d for d in self.functions.get(file, ()) if d["name"] != "(anonymous)" and d["id"] != skip
                   and d["line"] <= line <= (d["end"] or d["line"])
                   and (column is None or tuple(d["span"][:2]) <= (line, column) < tuple(d["span"][2:]))]
        return max(holders, key=lambda d: (d["line"], d["column"])) if holders else None

    def decorated(self, file: str, line: int) -> str | None:
        """The function a decorator on this line decorates: the first declaration below it."""
        below = sorted((d for d in self.declarations.values()
                        if d["file"] == file and d["kind"] in ("function", "class", "method") and d["line"] > line),
                       key=lambda d: d["line"])
        return self.node(below[0]["id"]) if below else None

    def constants(self, name: str, file: str, line: int, column: int) -> list[dict]:
        """The declarations of the variable a name written at a place stands for: the one the snapshot's read of
        it names (`binding_id`: a parameter that shares the name of a constant is no constant); where the read is
        an import, or the snapshot records none, the module-level one of that name (`targets`)."""
        reads = self.reads.get((file, line, column), ())
        named = [self.declarations.get(ref["binding_id"]) for ref in reads if ref.get("binding_id")]
        if named:
            return [d for d in named if d and d["kind"] == "binding"]
        if reads and not any(ref.get("imported_name") for ref in reads):
            return []
        return [self.declarations[target] for target in self.targets(name, file, line, column, ("binding",))]

    def _fold_template(self, node, tree: Tree, raw: str, seen: frozenset) -> str:
        from daodan.core import entries
        from tree_sitter import QueryCursor

        if node.type == "template_string":
            subs = [ch for ch in node.named_children if ch.type == "template_substitution"]
            if not subs:
                return raw
            out: list[str] = []
            pos = node.start_byte + 1
            end = node.end_byte - 1
            for sub in subs:
                out.append(tree.source[pos:sub.start_byte].decode("utf-8", errors="replace"))
                inner = next((ch for ch in sub.named_children if not ch.is_extra), None)
                val = self._literal(inner, tree, seen) if inner is not None else None
                out.append(val if val is not None else "${}")
                pos = sub.end_byte
            out.append(tree.source[pos:end].decode("utf-8", errors="replace"))
            return "".join(out)

        query = entries._query(tree.grammar, "strings") if tree.grammar in entries.QUERIES["strings"] else None
        if query is None:
            return raw
        pieces: dict[int, tuple[bool, object]] = {}
        for _, captures in QueryCursor(query).matches(node):
            for kind in ("fragment", "hole"):
                pieces.update({found.start_byte: (kind == "hole", found) for found in captures.get(kind, []) if found.parent == node})
        if not any(is_hole for is_hole, _ in pieces.values()):
            return raw
        parts: list[str] = []
        for _, (is_hole, found) in sorted(pieces.items()):
            if not is_hole:
                parts.append(entries._text(tree.source, found))
                continue
            exprs = [ch for ch in found.named_children if not ch.is_extra]
            val = self._literal(exprs[0], tree, seen) if len(exprs) == 1 else None
            parts.append(val if val is not None else "${}")
        return "".join(parts)

    def _map_holder(self, node, tree: Tree) -> tuple[str, tuple[str, ...]] | None:
        from daodan.core import entries

        cur = _unwrapped(node)
        attrs: list[str] = []
        while cur is not None and cur.type in MEMBERS:
            prop = cur.child_by_field_name("property") or cur.child_by_field_name("attribute")
            if prop is None:
                return None
            attrs.append(entries._text(tree.source, prop))
            cur = _unwrapped(cur.child_by_field_name("object"))
        if cur is None or cur.type not in ("identifier", "this"):
            return None
        attrs.reverse()
        root_name = entries._text(tree.source, cur)
        line, col = entries._at(cur)
        if root_name in entries.RECEIVERS and attrs:
            cls = entries._holder(self.classes, tree.file, line)
            return (cls["id"], tuple(attrs)) if cls is not None else None
        reads = self.reads.get((tree.file, line, col), ())
        if any(edge_view.uncertainty(ref) for ref in reads):
            return None
        for ref in reads:
            if vid := (ref.get("binding_id") or ref.get("value_id")):
                return vid, tuple(attrs)
        scope_id = reads[0].get("scope") if reads and reads[0].get("scope") else None
        if not scope_id:
            enc = self.enclosing(tree.file, line, column=col)
            scope_id = f"scope-{enc['id'].split('::', 1)[1]}" if enc is not None and "::" in enc["id"] else "module"
        bound = self.bound(tree.file, scope_id, root_name)
        if bound and bound[0] == "declaration":
            return bound[1], tuple(attrs)
        targets = self.targets(root_name, tree.file, line, col, ("binding",))
        return (targets[0], tuple(attrs)) if len(targets) == 1 else None

    def _index_map_file(self, decl_file: str) -> None:
        if decl_file in self._map_loaded:
            return
        self._map_loaded.add(decl_file)
        from daodan.core import entries

        related = [decl_file, *(rel for rel, targets in self.imports.items() if decl_file in targets)]
        for rel in related:
            if semantic_store._is_test_path(rel):
                continue
            home = self.tree(rel)
            if isinstance(home, str):
                continue
            for item in self.bindings_by_file.get(rel, ()):
                init = _unwrapped(home.placed.get((item["line"], item["column"])))
                if init is not None and init.type in OBJECTS:
                    members = _members(init, home)
                    holder = (item["id"], ())
                    if members is None or members[1]:
                        self._map_poisoned.add(holder)
                    else:
                        for k_name, v_node in members[0].items():
                            if v_node is not None:
                                self._map_values[(holder, k_name)].append((home, v_node))
            for _target, _at, rhs in entries._assignments({}, rel, home.source, home.root):
                parent = rhs.parent
                lhs = parent.child_by_field_name("left") if parent is not None else None
                lhs = _unwrapped(lhs)
                if lhs is None or lhs.type not in SUBSCRIPTS:
                    continue
                base = lhs.child_by_field_name("object") or lhs.child_by_field_name("value")
                holder = self._map_holder(base, home)
                if holder is None:
                    continue
                idx_node = _unwrapped(lhs.child_by_field_name("index") or lhs.child_by_field_name("subscript"))
                key_lit = entries._string(idx_node, home.source, home.grammar, exact=True) if idx_node is not None else None
                if key_lit is None or "${" in key_lit:
                    self._map_poisoned.add(holder)
                else:
                    self._map_values[(holder, key_lit)].append((home, rhs))

    def env_read(self, node, tree: Tree) -> tuple | None:
        """The indexed standard-library call and its key expression, without reading any value or default."""
        from daodan.core import entries, protocol_stores

        callee = node.child_by_field_name("function") or (
            node if node.type == "method_invocation" else (node.named_children[0] if node.named_children else None)
        )
        if callee is None:
            return None
        refs = self.calls_at.get((tree.file, *entries._at(callee)), ())
        if not refs or any(edge_view.uncertainty(ref) for ref in refs):
            return None
        specs = [protocol_stores.env_reader(ref) for ref in refs]
        if not all(specs) or any(spec != specs[0] for spec in specs[1:]):
            return None
        spec = specs[0]
        args = _positional(node, tree)
        if args is None:
            return None
        call = {"file": tree.file, "line": entries._at(node)[0], "parts": [], "tree": tree, "node": node,
                "args": args, "scope": None, "callees": refs[0].get("external_symbols") or [],
                "parameters": spec.get("parameters")}
        key_node = _argument(call, spec["key"], self)
        if key_node is None or key_node is ABSENT:
            return None
        return key_node, call, spec

    def _env_call_literal(self, node, tree: Tree, seen: frozenset) -> str | None:
        read = self.env_read(node, tree)
        if not read:
            return None
        key_node, call, spec = read
        env_key = self._literal(key_node, tree, seen)
        if env_key is None or "${" in env_key:
            return None
        if env_key in self.env_constants:
            return self.env_constants[env_key]
        if "default" in spec:
            def_node = _argument(call, spec["default"], self)
            if def_node is not None and def_node is not ABSENT:
                return self._literal(def_node, tree, seen)
        return None

    def literal(self, node, tree: Tree) -> str | None:
        """The text of a string literal, or of a constant bound to one; None when computed: a concatenation with a
        non-constant, a parameter, a name the snapshot does not resolve. A template folds constant holes and keeps
        non-constant `${...}` parts for the caller to accept or refuse."""
        return self._literal(node, tree, frozenset())

    def _literal(self, node, tree: Tree, seen: frozenset) -> str | None:
        from daodan.core import entries

        node = _unwrapped(node)
        if node is None or len(seen) > 16:
            return None
        found = entries._string(node, tree.source, tree.grammar, exact=True)
        if found is not None:
            return self._fold_template(node, tree, found, seen) if "${" in found else found
        if node.type in ("binary_expression", "binary_operator") and any(not ch.is_named and ch.type == "+" for ch in node.children):
            left, right = node.child_by_field_name("left"), node.child_by_field_name("right")
            if left is not None and right is not None:
                lhs, rhs = self._literal(left, tree, seen), self._literal(right, tree, seen)
                if lhs is not None and rhs is not None:
                    return lhs + rhs
            return None
        if node.type in NAMES or (node.type in MEMBERS and _dotted(node)):
            for declaration in self.constants(entries._text(tree.source, node), tree.file, *entries._at(node)):
                visit = (declaration["file"], declaration["line"], declaration["column"])
                if visit in seen:
                    continue
                home = self.tree(declaration["file"])
                value = _unwrapped(home.placed.get((declaration["line"], declaration["column"]))) if isinstance(home, Tree) else None
                if value is not None and (resolved := self._literal(value, home, seen | {visit})) is not None:
                    return resolved
            return None
        if node.type in SUBSCRIPTS:
            base = node.child_by_field_name("object") or node.child_by_field_name("value")
            idx_node = node.child_by_field_name("index") or node.child_by_field_name("subscript")
            key_str = self._literal(idx_node, tree, seen) if idx_node is not None else None
            if key_str is None or "${" in key_str:
                return None
            holder = self._map_holder(base, tree)
            if holder is None or "::" not in holder[0]:
                return None
            self._index_map_file(holder[0].split("::", 1)[0])
            if holder in self._map_poisoned:
                return None
            writes = self._map_values.get((holder, key_str))
            if not writes:
                return None
            evaluated: set[str] = set()
            for home, rhs in writes:
                site_visit = (home.file, *entries._at(rhs))
                if site_visit in seen:
                    return None
                val = self._literal(rhs, home, seen | {site_visit})
                if val is None:
                    return None
                evaluated.add(val)
            return next(iter(evaluated)) if len(evaluated) == 1 else None
        if entries._arg_list_node(node) is not None:
            return self._env_call_literal(node, tree, seen)
        return None

    def handler(self, node, source: bytes, file: str) -> str | None:
        """The function an action argument names, directly or as the one call of an arrow."""
        from daodan.core import entries
        line, column = entries._at(node)
        if node.type == "identifier":
            found = self.targets(entries._text(source, node), file, line, column, ("function", "method"))
            return self.node(found[0]) if found else None
        arrow = next((d for d in self.functions.get(file, ()) if d["line"] == line
                      and d["column"] == column and d["name"] == "(anonymous)"), None)
        if arrow is None:
            return None
        if self._nodes.get(arrow["id"]) == arrow["id"]:
            return arrow["id"]
        calls = self.called.get(arrow["id"], [])
        return self.node(calls[0]) if len(calls) == 1 else None

    def written_function(self, file: str, line: int, column: int) -> dict | None:
        """The function written at this place of an argument, named or not."""
        return next((d for d in self.functions.get(file, ()) if d["line"] == line and d["column"] == column), None)

    def passed_function(self, node, source: bytes, file: str) -> str | None:
        """The function an argument passes by name: `handler`, or `module.handler` from a file this one imports."""
        from daodan.core import entries
        if node.type == "identifier":
            found = self.targets(entries._text(source, node), file, *entries._at(node), ("function", "method"))
            return self.node(found[0]) if found else None
        last = node.child_by_field_name("property") or node.child_by_field_name("attribute")
        if node.type not in MEMBERS or last is None or not _dotted(node):
            return None
        read = self.reads.get((file, *entries._at(last)), ())
        last = entries._text(source, last)
        if any(edge_view.uncertainty(ref) for ref in read):
            return None
        found = [ref["target_id"] for ref in read if self.declarations.get(ref.get("target_id"), {}).get("kind")
                 in ("function", "method")] or \
            [d["id"] for f in sorted(self.imports.get(file, ())) for d in self.functions.get(f, ()) if d["name"] == last]
        return self.node(found[0]) if len(found) == 1 else None

    def local_function(self, name: str, file: str, line: int, *, column: int | None = None) -> str | None:
        """A function of that name declared inside a function that holds `line`, else at module level."""
        inside = []
        for declaration in self.functions.get(file, ()):
            if declaration["name"] != name or declaration.get("contract"):
                continue
            holder = self.enclosing(file, declaration["line"], skip=declaration["id"], column=declaration["column"])
            if (holder is not None and holder["line"] <= line <= (holder["end"] or holder["line"])
                    and (column is None or tuple(holder["span"][:2]) <= (line, column) < tuple(holder["span"][2:]))):
                inside.append(declaration)
        if inside:
            return self.node(max(inside, key=lambda d: d["line"])["id"])
        # A method an interface declares is a contract, not the function that handles the action.
        found = [target for target in self.targets(name, file, -1, -1, ("function", "method"))
                 if not self.declarations[target].get("contract")]
        return self.node(found[0]) if found else None

    def property_functions(self, prefixes) -> dict[str, list[str]]:
        """Functions declared as the value of a property, by property name, under the prefixes."""
        out = defaultdict(list)
        for file, declarations in self.functions.items():
            if not _under(file, prefixes):
                continue
            for declaration in declarations:
                if declaration["name"] == "(anonymous)" and (label := self.property_label(declaration)):
                    out[label].append(self.node(declaration["id"]))
        return out


def _key_name(node, tree: Tree) -> str | None:
    """The name an object key writes: an identifier, or a text; None for a computed key or a variable."""
    from daodan.core import entries
    if node is None:
        return None
    if node.type in ("property_identifier", "private_property_identifier"):
        return entries._text(tree.source, node)
    return entries._string(node, tree.source, tree.grammar, exact=True) if node.type == "string" else None


def _members(node, tree: Tree) -> tuple[dict[str, object], bool] | None:
    """The named entries of an object literal, `{name: value node}` (None for a method), and whether other members may
    exist that these do not name: a spread, a computed key (`['method']`) and a prototype (`__proto__: {...}`) may each set
    any member; None when the node is no object literal. A key that is no name (a number) names no member we read."""
    from daodan.core import entries
    node = _unwrapped(node)
    if node is None or node.type not in OBJECTS:
        return None
    found, spread = {}, False
    for child in node.named_children:
        key = child.child_by_field_name("key") if child.type == "pair" else \
            child.child_by_field_name("name") if child.type == "method_definition" else None
        if child.type in SPREADS or key is not None and (
                key.type == "computed_property_name" or child.type == "pair" and _key_name(key, tree) == "__proto__"):
            spread = True
        elif child.type == "pair":
            if (name := _key_name(key, tree)) is not None:
                found[name] = child.child_by_field_name("value")
        elif child.type == "shorthand_property_identifier":
            found[entries._text(tree.source, child)] = child
        elif child.type == "method_definition":
            if (name := _key_name(key, tree)) is not None:
                found[name] = None
    return found, spread


def _positional(node, tree: Tree) -> list | None:
    """The arguments of a call node as `_read_call` lists them: a node each, None where the argument has a keyword
    (`f(a, key=b)`: its place is not the one a rule counts, `_argument` reads it by the engine's binding, `_named`);
    None when the node is no call."""
    from daodan.core import entries
    listed = entries._arg_list_node(node)
    if listed is None or not listed.children or listed.children[0].type != "(":
        return None
    return [None if keyword else value for keyword, value in entries._arguments(node, tree.source)]


def _named(node) -> list[tuple]:
    """The arguments of a call node passed by name, `(keyword node, value node)`, as `entries._arguments` reads them."""
    from daodan.core import entries
    out = []
    listed = entries._arg_list_node(node)
    for child in listed.named_children if listed is not None else ():
        if child.is_extra:
            continue
        name, value = child.child_by_field_name("name"), child.child_by_field_name("value")
        if name is not None and value is not None:
            out.append((name, value))
        elif child.type == "argument":
            colon = next((sub for sub in child.named_children if sub.type == "name_colon"), None)
            expr = next((sub for sub in reversed(child.named_children) if sub is not colon and not sub.is_extra), None)
            if colon is not None and expr is not None:
                kw = colon.child_by_field_name("name") or (colon.named_children[0] if colon.named_children else None)
                if kw is not None:
                    out.append((kw, expr))
        elif child.type == "value_argument":
            named = [sub for sub in child.named_children if not sub.is_extra]
            if len(named) >= 2 and any(tok.type == "=" for tok in child.children):
                out.append((named[0], named[-1]))
    return out


def _read_call(facts: Facts, ref: dict, parts: list[str]) -> dict | str:
    """The call a reference records, read from its file's tree, or why it cannot be read: the node of the call, its
    arguments (`_positional`), the file's tree, and what `_argument` needs to read an argument passed by name: the
    functions the engine ends the call in (`callees`, its `external_symbols`) and the names of their parameters by place
    (`parameters`, the client table's row, `http_wrappers.asked`; None for any other call)."""
    from daodan.core import entries
    from daodan.core import http_wrappers
    span = ref.get("span") or [None] * 4
    tree = facts.tree(ref["file"])
    if isinstance(tree, str):
        return "call arguments not readable" + (f": {tree}" if tree else "")
    node = entries._call(tree.root, span) if None not in span else None
    args = _positional(node, tree) if node is not None else None
    if args is None:
        return "call arguments not readable"
    spec = http_wrappers.asked(ref)
    return {"file": ref["file"], "line": span[0], "parts": parts, "tree": tree, "node": node, "args": args,
            "scope": ref.get("scope"), "callees": ref.get("external_symbols") or [],
            "parameters": spec.get("parameters") if spec else None}


def _parameter(symbol: str, callee: str) -> str | None:
    """The name of the parameter of `callee` that the engine's `symbol` is: in SCIP's grammar the callee's symbol
    followed by one parameter descriptor (scip-python's `request().(method)`); None for any other symbol."""
    from daodan.core import code_graph
    found = code_graph.descriptors(symbol[len(callee):]) if symbol.startswith(callee) else []
    return found[0][0] if len(found) == 1 and found[0][1] == "parameter" else None


ABSENT = object()  # no argument of the call is the one asked for


def _argument(call: dict, index: int, facts) -> object:
    """Argument `index` of a call: the one written at that place, else the one passed by name that the engine binds to
    parameter `index` of the function called. The binding is the engine's: its occurrence at the keyword names the
    parameter's symbol, `callee().(name)`; the name of parameter `index` is the table's row (`call["parameters"]`),
    from the signature the package declares, since the index gives no parameter's place (`_read_call`). `ABSENT` when no
    argument is it; None when an argument passed by name may be it and the engine binds that keyword to no parameter
    of the function called, the cause in `call["unbound"]`. A call with no `parameters` reads its arguments by place
    alone: one passed by name is None."""
    from daodan.core import entries
    args, parameters = call["args"], call.get("parameters")
    if index < len(args) and args[index] is not None:
        return args[index]
    if parameters is None:
        return None if index < len(args) else ABSENT
    unbound = []
    for keyword, value in _named(call["node"]):
        names = {name for symbol in facts.occurrences.get((call["file"], *entries._at(keyword)), ())
                 for callee in call["callees"] if (name := _parameter(symbol, callee)) is not None}
        if index < len(parameters) and parameters[index] in names:
            return value
        if not names:
            unbound.append(entries._text(call["tree"].source, keyword))
    if unbound:
        call["unbound"] = (f"argument {index} may be the one passed by name as {', '.join(unbound)}, which the engine "
                          "binds to no parameter of the function called")
        return None
    return ABSENT


def _not_literal(call: dict) -> str:
    """Why a value is a gap: an argument passed by name the engine binds to no parameter (`_argument`), else it is
    computed, or its grammar has no reader of strings (`QUERIES["strings"]`)."""
    from daodan.core import entries
    if call.get("unbound"):
        return call["unbound"]
    grammar = call["tree"].grammar
    return "not a literal" if grammar in entries.QUERIES["strings"] else f"not a literal ({grammar} strings are not read)"


def _nested(spec: str, call: dict, facts, strip: str, template: bool = False):
    """`argN.argM`, argument M of the call written as argument N; `argN.key`, the literal value of `key`
    in the object written as argument N; after `|`, the value when that argument or key is absent."""
    match = _NESTED.match(spec)
    index, inner, default = int(match.group(1)), match.group(2), match.group(3)
    node, tree = _argument(call, index, facts), call["tree"]
    if node is ABSENT:
        return default
    if node is None:
        return None
    if inner.startswith("arg") and inner[3:].isdigit():
        args = _positional(node, tree)
        if args is None:
            return None
        inside = {**call, "node": node, "args": args, "parameters": None}  # a call no table row names
        return _value(inner, inside, facts, strip, template) if int(inner[3:]) < len(args) else default
    members = _members(node, tree)
    if members is None or members[1]:  # no object literal, or a spread that may hold the key
        return None
    return facts.literal(members[0][inner], tree) if inner in members[0] else default


def _value(spec, call, facts, strip: str = "", template: bool = False):
    """A rule field: a literal string, `argN` read from the call (`_argument`: at its place, else passed by name and
    bound by the engine), `partN` of the written callee, or a value nested in an argument (`_nested`). A template is
    refused unless `template`."""
    if _NESTED.match(str(spec)):
        return _nested(str(spec), call, facts, strip, template)
    match = _ARG.match(str(spec))
    if match is None:
        return spec
    index = int(match.group(2))
    if match.group(1) == "part":
        return call["parts"][index] if index < len(call["parts"]) else None
    node = _argument(call, index, facts)
    if node is None or node is ABSENT:
        return None
    value = facts.literal(node, call["tree"])
    if value is not None and strip and value.startswith(strip):
        value = value[len(strip):]
    return None if value is None or ("${" in value and not template) else value


def _store_index(node):
    """The index of `store[INDEX]`: `store` is a name, a dotted name all the way down, or the result of a call
    (`get_db()[NAME]`); None for any other node."""
    # shortcut: the object indexed is a name or a call, not a longer expression (`a.b()[NAME]`, `x[0][NAME]`), when a measured project holds its store that way
    if node is None or node.type not in SUBSCRIPTS:
        return None
    base = _unwrapped(node.child_by_field_name("object") or node.child_by_field_name("value"))
    if base is not None and (_dotted(base) or base.child_by_field_name("arguments") is not None):
        return node.child_by_field_name("index") or node.child_by_field_name("subscript")
    return None


def _store_key(value, tree: Tree, facts) -> str | None:
    """The key a handle's value names: `store.key`, or `store[KEY]` where KEY is a constant text; None when it is
    neither."""
    from daodan.core import entries
    node = _unwrapped(value)
    if node is None:
        return None
    if node.type in MEMBERS and _dotted(node):
        name = node.child_by_field_name("property") or node.child_by_field_name("attribute")
        return entries._text(tree.source, name) if name is not None else None
    if (index := _store_index(node)) is not None:
        text = facts.literal(index, tree)
        return text if text is not None and "${" not in text else None
    return None


def _unread_index(index, call: dict, facts) -> str:
    """Why the index of a receiver is no text: one cause for each case, so a gap says what is missing. An attribute of
    `self`/`this`, or a dotted name, is read through the engine's declaration of it (`Facts.literal`); it is a gap when
    the engine names none as written once."""
    from daodan.core import entries
    tree, node = call["tree"], _unwrapped(index)
    if node is not None and node.type in MEMBERS and _dotted(node):
        if any(ref.get("binding_id") for ref in facts.reads.get((tree.file, *entries._at(node)), ())):
            return f"receiver index {entries._text(tree.source, node)} names a declaration whose value is no text"
        owner = entries._text(tree.source, node.child_by_field_name("object"))
        if owner in entries.RECEIVERS:
            return (f"receiver index is an attribute of {owner} with no declaration the engine names as written once "
                    "(no engine index, an inherited or outside attribute, or a value written again)")
        return ("receiver index is a dotted name (`module.NAME`, `Class.NAME`) with no declaration the engine names as "
                "written once (no engine index, an outside name, or a value written again)")
    if node is not None and node.type in NAMES and any(
            ref.get("imported_name") for ref in facts.reads.get((tree.file, *entries._at(node)), ())):
        return f"receiver index {entries._text(tree.source, node)} is imported and the snapshot links it to no declaration"
    return f"receiver index {_not_literal(call)}"


def _inline_handle(call: dict, facts) -> tuple[str | None, str | None]:
    """`(key, why)` of a call made on `store[INDEX]` itself, `db[COLLECTION].find()`, a receiver that is no name: the key
    is read as for `handle = store[INDEX]` (`_store_key`); the rule's `callee` or `written` says which calls are the store's.
    An index that is no constant is `why` (`_unread_index`), never a key. No key and no `why`: the receiver is no
    `store[...]` (the result of a call that is not indexed, a text)."""
    callee = call["node"].child_by_field_name("function")
    node = _unwrapped(callee.child_by_field_name("object")) if callee is not None else None
    if (index := _store_index(node)) is None:
        return None, None
    key = _store_key(node, call["tree"], facts)
    return (key, None) if key else (None, _unread_index(index, call, facts))


def _handle(call: dict, facts) -> tuple[str | None, str | None]:
    """`(key, why)` of the store handle a call is made on: `handle = store.key` or `handle = store[KEY]`, assigned where
    the snapshot's scopes bind the receiver (a variable), or in the class that holds it (`self.handle`, `this.handle`);
    or the receiver itself, `store[KEY]` (`_inline_handle`).
    No key and no `why`: the receiver is no handle of the store (a parameter, an import, a value of another shape);
    `why`: the snapshot does not tell what the receiver is, it is assigned from several keys, or its index is no constant."""
    from daodan.core import entries
    tree, receiver = call["tree"], call["parts"][:-1]
    name = ".".join(receiver)
    if receiver[:1] == [DYNAMIC]:
        return _inline_handle(call, facts)
    if not receiver or (len(receiver) == 1 and receiver[0] in entries.RECEIVERS):
        return None, None
    if len(receiver) == 1:
        found, why = facts.bindings(tree.file, call["scope"], name)
        if found is None:
            return None, f"receiver {name} is not resolved ({why})"
        declarations = [facts.declarations.get(identity) for kind, identity in found if kind == "declaration"]
        values = [tree.placed[at] for declaration in declarations if declaration and declaration["kind"] == "binding"
                  and (at := (declaration["line"], declaration["column"])) in tree.placed]
        shaped = [_store_key(value, tree, facts) is not None for value in values]
        if len(found) > 1 and any(shaped) and not all(shaped):  # bound again: `let rows; rows = db.late` has one value
            return None, f"receiver {name} is bound again in its scope, not always to a handle"
    elif len(receiver) == 2 and receiver[0] in entries.RECEIVERS:
        owner = entries._holder(facts.classes, tree.file, call["line"])
        values = [value for target, at, value in tree.assigned if owner and target == name
                  and owner["line"] <= at[0] <= (owner["end"] or owner["line"])]
    else:
        return None, f"receiver {name} is neither a variable nor an attribute of {' or '.join(entries.RECEIVERS)}"
    keys = sorted({key for value in values if (key := _store_key(value, tree, facts))})
    if len(keys) > 1:
        return None, f"receiver {name} is assigned from several keys: {', '.join(keys)}"
    return (keys[0], None) if keys else (None, None)


def _bound(call, tree: Tree):
    """What the value of a call node is bound to, awaited or not: `("name", name node)` for `const name = call()`, or
    `("pattern", [(key, variable)])` for `const { key, other: variable } = call()` (the variable None where the entry
    names none); None when the call is not the whole value of a declaration."""
    from daodan.core import entries
    node = call
    while node.parent is not None and node.parent.type in WRAPPERS:
        node = node.parent
    declarator = node.parent
    if declarator is None or declarator.type != "variable_declarator" or declarator.child_by_field_name("value") != node:
        return None
    target = declarator.child_by_field_name("name")
    if target.type == "identifier":
        return "name", target
    if target.type != "object_pattern":
        return None
    from daodan.core.languages.javascript import object_bindings
    pairs = []
    for prop, variable in object_bindings(target):
        key = entries._text(tree.source, prop) if prop == variable else _key_name(prop, tree)
        if key is not None:
            pairs.append((key, entries._text(tree.source, variable) if variable is not None else None))
    return "pattern", pairs


def _read_on(call: dict, facts, name_node) -> list[str] | None:
    """The properties read on the variable a call's value is held in, in the order written: the reads and the calls of
    the snapshot below its declaration whose first part the snapshot's scopes bind to that variable (a closure counts,
    a variable of the same name in a function inside does not)."""
    from daodan.core import entries
    tree = call["tree"]
    name, at = entries._text(tree.source, name_node), entries._at(name_node)
    declared = facts.bound(tree.file, call["scope"], name)
    declaration = facts.declarations.get(declared[1]) if declared and declared[0] == "declaration" else None
    if declaration is None or (declaration["line"], declaration["column"]) != at:
        return None
    found = sorted((tuple(ref["span"][:2]), ref["parts"][1]) for ref in facts.uses[tree.file]
                   if ref.get("span") and ref["parts"][:1] == [name] and len(ref["parts"]) > 1 and tuple(ref["span"][:2]) > at
                   and facts.bound(tree.file, ref.get("scope"), name) == declared)
    return list(dict.fromkeys(key for _, key in found)) or None


def _selector(node, tree: Tree) -> list[str] | None:
    """The fields a selector reads of its parameter, in the order written: `s => s.field`, `lambda s: s.field`,
    through a wrapper that passes it on (`shallow(s => ...)`); a field read on another variable of the same name inside
    a function in it is not its own. None where the argument is no function of a single named parameter."""
    from daodan.core import entries
    while node is not None and node.type not in LAMBDAS and node.child_by_field_name("arguments") is not None:
        node = next((value for _, value in entries._arguments(node, tree.source)[:1]), None)
    if node is None or node.type not in LAMBDAS or (name := entries._props(node, tree.source)[1]) is None:
        return None
    found, stack = [], [node.child_by_field_name("body")]
    while stack:
        item = stack.pop()
        if item is None or (item.type in (*entries.FUNCTIONS, "lambda") and entries._props(item, tree.source)[1] == name):
            continue
        field = item.child_by_field_name("property") or item.child_by_field_name("attribute")
        owner = item.child_by_field_name("object")
        if item.type in MEMBERS and field is not None and owner is not None and owner.type == "identifier" \
                and entries._text(tree.source, owner) == name:
            found.append((item.start_byte, entries._text(tree.source, field)))
        stack.extend(item.children)
    return list(dict.fromkeys(field for _, field in sorted(found))) or None


def _object_keys(node, tree: Tree) -> list[str] | None:
    """Keys an object literal names, or those of every object a function argument returns (a value in parentheses, or
    the `return` of its own body, not of a function inside it). A spread or a computed key adds nothing; with no named
    key at all the answer is None."""
    from daodan.core import entries
    node = _unwrapped(node)
    if node is None:
        return None
    values = [node]
    if node.type == "arrow_function":
        body = node.child_by_field_name("body")
        values = [body]
        if body is not None and body.type == "statement_block":
            # A nested function is met and not entered: its returns are its own.
            values = [value for item in entries._treesitter.descendants(
                          body, mirrored=True, descend=lambda item: item.type not in entries.FUNCTIONS)
                      if item.type == "return_statement" for value in item.named_children[:1]]
        values.sort(key=lambda value: value.start_byte)
    keys = [key for value in values if (members := _members(value, tree)) for key in members[0]]
    return list(dict.fromkeys(keys)) or None


def _keys(spec: str, call, facts) -> list[str] | None:
    from daodan.core import entries
    tree, call["unread"] = call["tree"], None  # `unread`: why the answer is a gap, where the key is not what is missing
    if spec == "holder":
        key, call["unread"] = _handle(call, facts)
        return None if call["unread"] else [key] if key else []
    if spec == "member":
        node = call["node"]
        parent = node.parent
        if parent is not None and parent.type in MEMBERS and parent.child_by_field_name("object") == node:
            field = parent.child_by_field_name("property") or parent.child_by_field_name("attribute")
            return [entries._text(tree.source, field)] if field is not None else None
        bound = _bound(node, tree)
        if bound is None:
            return None
        if bound[0] == "name":  # the whole value held in a variable
            return _read_on(call, facts, bound[1])
        return [key for key, _ in bound[1]] or None
    if _ARG.match(spec):
        value = _value(spec, call, facts)
        return [value] if value is not None else None
    if not call["args"] or call["args"][0] is None:
        return None
    if spec == "selector":
        return _selector(call["args"][0], tree)
    return _object_keys(call["args"][0], tree) if spec == "object" else None


# ---------------------------------------------------------------- links

def _handler_index(spec: str, args: list) -> int:
    return len(args) - 1 if spec == "last" else int(spec[3:])


def _route_handler(facts: Facts, spec: str, call: dict) -> str | None:
    """The symbol a route registered with a handler argument belongs to."""
    from daodan.core import entries
    args = call["args"]
    index = _handler_index(spec, args)
    if not 0 <= index < len(args) or args[index] is None:
        return None
    written = facts.written_function(call["file"], *entries._at(args[index]))
    return facts.node(written["id"]) if written else facts.passed_function(args[index], call["tree"].source, call["file"])


def _name_written_handlers(facts: Facts, view: dict, rules: list[dict]) -> None:
    """A function written in place as a route handler is named by its route, before any link reads names."""
    if rules:
        facts.name_routes(_written_names(facts, view, rules))


def _written_names(facts: Facts, view: dict, rules: list[dict]) -> dict[str, str]:
    """The functions written in place as route handlers that `rules` name, by their route; nothing is named here."""
    from daodan.core import entries
    names = {}
    for ref in view["references"]:
        parts = [str(part) for part in ref.get("parts") or []]
        for rule in (r for r in rules if _written(r, parts, ref["file"])):
            call = _read_call(facts, ref, parts)
            index = _handler_index(rule["handler"], call["args"]) if isinstance(call, dict) else -1
            if index < 0 or index >= len(call["args"]) or call["args"][index] is None:
                continue
            written = facts.written_function(ref["file"], *entries._at(call["args"][index]))
            method, path = (_value(rule["route"][k], call, facts, rule.get("strip", "") if k == "path" else "")
                            for k in ("method", "path"))
            if written and written["name"] == "(anonymous)" and method and path is not None:
                names[written["id"]] = f"{method.upper()} {path}"
    return names


def bind_declared(declared: list[dict], facts: Facts, view: dict, rules: list[dict], manifest: Path | None = None) -> list[dict]:
    """The declared rows as the links bind them (`binder.bind`), for the links and the candidates alike: a function written in place as a
    handler a rule offers is named by that route first, and then the binder names the closures Noir cites, so that both end on the same nodes.
    Where the rules name no such function, the routes are bound as the step of the entry points of `manifest` binds them, with no rule
    (`entry_points.bound`, the one its record keeps for this reading), and only the manifests' rows here: the same binding."""
    from daodan.core import entries
    written = [r for r in rules if "written" in r and "shape" not in r and r["link"] == "offre" and r.get("handler")]
    names = _written_names(facts, view, written) if written else {}
    if not names and manifest is not None:
        from daodan.core import entry_points
        try:
            record = entry_points.read_record(manifest)
        except (OSError, KeyError, TypeError, ValueError):
            record = None
        if record is not None:
            found = entry_points.bound(manifest, record, facts, [row for row in declared if row["reader"] != entries.MANIFEST])
            facts.name_routes(found["route_named"])
            return [*found["rows"], *binder.bind([row for row in declared if row["reader"] == entries.MANIFEST], facts, facts.resolver)]
    if written:
        facts.name_routes(names)
    return binder.bind(declared, facts, facts.resolver)


def path_schema(path: str) -> str | None:
    """The path of a route as `REST` reads one (`/orders/{}`: `:id` and `[id]` alike), or None when it has none (nothing after
    the base URL, or a computed first segment). The adapter that knows its tool's spelling gives it as the row's `schema`."""
    key = REST.key(ANY_SERVICE, "", path)  # the key wants a method, the schema is the same under any
    return key[2] if key else None


def _by_rule(call: dict, *offers: dict) -> dict:
    """`{rule: True}` for a route link one of whose ends a rule of the file gave: without that rule the join is not there."""
    basis = {"rule": True} if call.get("rule") or any(offer.get("rule") for offer in offers) else {}
    if call.get("generators"):
        basis.update(generators=call["generators"], grade="inferred")
    return basis


def _declared_routes(found: list[dict], offered: list[dict]) -> tuple[list[dict], list[dict]]:
    """`(points, gaps)`: the routes the adapters declare as offered points of `REST`, and those that cannot be one. `found` are
    the entries already classified (an entry of kind `rotta` on a function, no gap: the same classification as the entries
    themselves), `offered` the points the rules gave. A row offers a route when it has a `schema` (the path as `REST` reads it,
    written by the adapter that knows its tool's spelling) and a `method` of its own (a page has none and answers any); a `schema`
    that is None is a path that stands for no single schema, and a gap. A point is dropped when one of the same function, method
    and path schema exists, whatever its service: the rule's comes first, then the first declared."""
    points, gaps = [], []
    taken = {(o["symbol"], *o["key"][1:]) for o in offered}
    for item in found:
        method = item.get("method")
        if item.get("kind") != "rotta" or "schema" not in item or item.get("page") or not item.get("symbol"):
            continue  # a page answers any method: it is no route and no gap
        cause = "it has no method" if not method else None if item["schema"] is not None else (
            "the tool's path is no single path schema (a catch-all, an optional segment, a group, or nothing after the base URL)")
        if cause:
            gaps.append({"site": item["site"], "symbol": item["symbol"], "reason": f"declared route {method} {item.get('path')}: {cause}"})
            continue
        key = REST.key(ANY_SERVICE, method, item["schema"])
        # shortcut: the declared route goes whatever the calling service, so a call of another service than the rule's finds no declared route of that function, when one function is offered under two services
        if key and (item["symbol"], *key[1:]) not in taken:
            taken.add((item["symbol"], *key[1:]))
            points.append({"symbol": item["symbol"], "key": key, "site": item["site"],
                           **({"rule": True} if item.get("source") in RULE_SOURCES else {})})
    return points, gaps


def _spec_routes(rows: list[dict], offered: list[dict]) -> tuple[list[dict], list[dict]]:
    """`(points, gaps)`: the routes a specification file declares and no function holds, offered at the file's own symbol. `rows` are
    the step's rows tagged `spec-only` that the binder could not place on a function (the tool says it is a contract, so nothing is
    guessed from the file's name). A route a point of `offered` already has, by method and path schema and whatever its service, is
    the contract agreeing with the code and adds none; a row with no single method and schema is a gap. A call that meets such a
    point meets the contract: its edge says `spec`.
    shortcut: the symbol is the file's module symbol, which the snapshot may not read (a `.yaml` has no declarations); the
    edge is there for the route, the node is the file; upgrade when a specification's operations are nodes of their own."""
    points, gaps = [], []
    taken = {o["key"][1:] for o in offered}
    for row in rows:
        method = row.get("method")
        key = REST.key(ANY_SERVICE, method, row["schema"]) if method and row.get("schema") else None
        if not key:
            gaps.append({"site": row["site"], "symbol": row["symbol"],
                         "reason": f"declared route {method} {row.get('path')}: the specification gives no single method and path schema"})
        elif key[1:] not in taken:
            taken.add(key[1:])
            points.append({"symbol": row["symbol"], "key": key, "site": row["site"], "spec": True})
    return points, gaps


def link_facts(manifest: Path, rules: list[dict], *, module_graph=None) -> dict:
    """Accesses, deduced links, entry points and gaps of a snapshot under the given rules."""
    from daodan.core import entries as entry_reader
    by_callee, written, attributes = defaultdict(list), [], []
    decisions = validate_rules([rule for rule in rules if "shape" in rule])
    for rule in rules:
        if "shape" in rule:
            continue
        if "callee" in rule:
            by_callee[rule["callee"]].append(rule)
        else:
            (written if "written" in rule else attributes).append(rule)
    wanted = {rule["callee"].rsplit("::", 1)[1].split(".")[-1] for rule in rules if "callee" in rule}
    recorded = {id(rule) for rule in rules}  # the rules of the file: not the ones `http_wrappers` proves, nor the client table's
    met: set[int] = set()  # the rules a call or a markup attribute matched; the others are `unmet_rules`
    accesses, entries, actions, routes_offered, route_calls, gaps, calls = [], [], [], [], [], [], []
    held: dict[tuple[str, str, str], str] = {}
    called: dict[tuple[str, str, str], tuple] = {}  # (caller, ecosystem, package) -> site, resolver, file of 1st call
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        view = edge_view.load_edge_view(store)
        facts = Facts(store, db, view)
        from daodan.core import address_links
        from daodan.core import profile_flows
        declared_profiles = profile_flows.load_profiles(manifest)
        facts.env_constants = profile_flows.config_constants(declared_profiles)
        candidates = entry_reader._cached_rows(manifest, (facts, db, view))
        from daodan.core import entry_points
        from daodan.core.entry_points.flow_entries import evidence
        declared, source_gaps = evidence(manifest)
        resolver = semantic_store._Resolver(db)
        declared = bind_declared(declared, facts, view, rules, manifest)
        addresses = address_links.collect(manifest, facts, view["references"])
        # The HTTP calls the engine resolves into the client table, read with no model: the rule each proved wrapper
        # proposes, and a call of the client outside them, read as a `rotta` rule reads it (`http_wrappers.asked`).
        from daodan.core import http_wrappers
        proposed, proved = http_wrappers.applied(facts, view, rules)
        for rule in proposed:
            by_callee[rule["callee"]].append(rule)
        asking = http_wrappers.service(rules)
        reviewed = address_links.reviewed(manifest, facts, addresses, asking)
        reviewed_by_site = defaultdict(list)
        for request in reviewed:
            reviewed_by_site[request["symbol"], request["site"]].append(request["column"])
        declared = entry_points.one_entry(declared)  # one route, one entry: the step's own rows decide
        # A route only a specification declares has no function to hold it: it is no entry and no gap, a point offered below.
        spec_rows = [item for item in declared if item.get("spec_only") and item.get("gap")]
        declared = [item for item in declared if not (item.get("spec_only") and item.get("gap"))]
        candidates = candidates + declared + _observed_entries(manifest, store, facts, gaps)
        callbacks = {item["symbol"]: item["owner"] for item in candidates
                     if item.get("handler_source") == "inline" and item["symbol"] in facts.declarations
                     and item["symbol"] not in facts.route_named}
        # An event has its own callable scope, including when it has no outgoing call.
        facts._nodes.update((symbol, symbol) for symbol in callbacks)
        members = {id(rule): facts.property_functions(rule["actions_in"]) for rule in rules if rule.get("actions_in")}
        plain, ipc_events = [], []
        undecided: dict[tuple, dict] = {}  # the calls whose destination the static analysis leaves open, once per site
        from daodan.core import link_strategies
        link_router = link_strategies.default_link_router()
        for ref in view["references"]:
            target = facts.named(ref.get("target_id")) if ref["resolution"] == "resolved" else None
            named = facts.node(ref.get("caller"))
            caller = named or f"{ref['file']}::{MODULE}"
            span = ref.get("span") or [None, None, None, None]
            site = f"{ref['file']}:{span[0]}"
            parts = [str(part) for part in ref.get("parts") or []]
            package = ref.get("external")  # the engine resolved the call into a package: its first use, by caller
            if package and package.get("manager") in ECOSYSTEMS:
                called.setdefault((caller, ECOSYSTEMS[package["manager"]], package["package"]),
                                  (site, ref.get("resolver"), ref["file"]))
            # Delegate cross-boundary IPC commands and events to the registered link router.
            native = None
            for ipc_match, ipc_gap in link_router.match_ref(ref, facts, caller, site):
                if ipc_match is not None and ipc_match.kind == "ipc_command":
                    native = ipc_match.attributes["native"]
                    calls.append({"from": ipc_match.source, "to": ipc_match.target, "site": ipc_match.site,
                                  "target_site": ipc_match.attributes["target_site"],
                                  "origin": ipc_match.confidence, "resolver": ipc_match.resolver,
                                  "command": ipc_match.attributes["command"]})
                elif ipc_match is not None and ipc_match.kind == "ipc_event":
                    ipc_events.append(ipc_match)
                elif ipc_gap is not None:
                    gaps.append(ipc_gap)
            for end in edge_view.call_ends(ref):
                if end["target_id"] == native and end["confidence"] != edge_view.OBSERVED:
                    continue
                callee = facts.node(end["target_id"])
                if callee:
                    evidence = {}
                    if end["confidence"] == edge_view.OBSERVED or end.get("conflict"):
                        evidence = {key: end[key] for key in ("resolver", "confidence", "conflict") if key in end}
                        if end["confidence"] == edge_view.OBSERVED:
                            evidence["origin"] = "osservato"
                    calls.append({"from": caller, "to": callee, "site": site, **evidence})
            if found := edge_view.undecided(ref):
                ends = sorted({node for end in found["target_ids"] if (node := facts.node(end))})
                reason = f"call to {parts[-1] if parts else '?'}: undecided destination, {found['reason']}"
                undecided.setdefault((caller, site, reason, *ends), {
                    "site": site, "symbol": caller, "origin": "diretto", "confidence": "uncertain",
                    "resolver": found["resolver"], **({"candidates": ends} if ends else {}), "reason": reason})
            if target is None and len(parts) == 1 and parts[0] in wanted:
                # A callable value: the call names the binding the rule names.
                holders = facts.targets(parts[0], ref["file"], -1, -1, ("binding",))
                target = facts.named(holders[0]) if holders else None
            matched = by_callee.get(target or "", []) + [rule for rule in written if _written(rule, parts, ref["file"])]
            met.update(map(id, matched))
            if (spec := http_wrappers.asked(ref)) and (ref["file"], *span[:2]) not in proved \
                    and not any(rule["link"] == "rotta" for rule in matched):
                matched.append({"link": "rotta", "route": {"service": asking, "method": spec["method"],
                                                           "path": f"arg{spec['url']}"}})
            if not matched:
                if ref["resolution"] != "resolved":
                    if ref.get("last_name") in wanted:
                        gaps.append({"site": site, "symbol": caller, "reason": f"call to {ref.get('last_name')} is unresolved"})
                    if len(parts) == 1 and caller:
                        plain.append((ref["file"], parts[0], caller, site, ref.get("scope")))
                continue
            call = _read_call(facts, ref, parts)
            if isinstance(call, str):
                gaps.append({"site": site, "symbol": caller, "reason": call})
                continue
            args = call["args"]
            for rule in matched:
                basis = {}
                if "callee" in rule:
                    if ref.get("confidence") == edge_view.OBSERVED or ref.get("conflict"):
                        basis = {key: ref[key] for key in ("confidence", "resolver", "conflict") if key in ref}
                    reason = edge_view.uncertainty(basis)
                    if reason and (rule["link"] not in ("scrive", "legge") or rule.get("actions_in")):
                        gaps.append({"site": site, "symbol": caller, "reason": f"{rule['link']} {target}: {reason}", **basis})
                        continue
                if rule["link"] == "offre" and rule.get("handler"):
                    owner = _route_handler(facts, rule["handler"], call)
                    if owner is None:
                        gaps.append({"site": site, "symbol": caller, "reason": "offre: handler not a function"})
                        continue
                else:
                    owner = facts.decorated(ref["file"], span[0]) if rule.get("decorates") else                         named if rule["link"] in ("offre", "ingresso") else caller
                    if owner is None:
                        gaps.append({"site": site, "symbol": caller, "reason": f"{rule['link']} call outside a named symbol"})
                        continue
                link = rule["link"]
                if link in ("scrive", "legge"):
                    keys = _keys(rule["key"], call, facts)
                    if keys == []:
                        continue  # the receiver is no handle of this store
                    if not keys:
                        gaps.append({"site": site, "symbol": owner, "reason": f"{link} {rule['store']}: " + (
                            call.get("unread") or f"key {_not_literal(call)}")})
                    bound = _bound(call["node"], call["tree"])
                    for key in keys or []:
                        found = members.get(id(rule), {}).get(key)
                        if not found:
                            accesses.append({"symbol": owner, "link": link, "store": rule["store"], "key": key,
                                             "site": site, "rule": True, **basis})
                        elif len(found) > 1:
                            gaps.append({"site": site, "symbol": owner, "reason": f"{rule['store']}/{key}: several functions"})
                        elif bound and bound[0] == "name" and len(keys) == 1 and rule["key"] == "selector":
                            held[(ref["file"], owner, entry_reader._text(call["tree"].source, bound[1]))] = found[0]
                        elif bound and bound[0] == "pattern":
                            if variable := dict(bound[1]).get(key):
                                held[(ref["file"], owner, variable)] = found[0]
                        else:
                            calls.append({"from": owner, "to": found[0], "site": site, "origin": "dedotto", "rule": True})
                elif link in REST.pair:
                    route = rule["route"]
                    key = REST.key(_value(route["service"], call, facts), _value(route["method"], call, facts),
                                   _value(route["path"], call, facts, rule.get("strip", ""), template=True))
                    if key is None:
                        if link == "rotta" and any(
                                tuple(call["node"].start_point) <= (span[0] - 1, column) < tuple(call["node"].end_point)
                                for column in reviewed_by_site[owner, site]):
                            continue
                        gaps.append({"site": site, "symbol": owner, "reason": f"{link}: route {_not_literal(call)}"})
                        continue
                    record = {"symbol": owner, "key": key, "site": site, **({"rule": True} if id(rule) in recorded else {})}
                    (routes_offered if link == "offre" else route_calls).append(record)
                    if link == "offre":
                        entries.append({"symbol": owner, "kind": "rotta", "site": site})
                elif link == "attiva":
                    index = _handler_index(rule["handler"], args)
                    handler = (facts.handler(args[index], call["tree"].source, ref["file"])
                               if 0 <= index < len(args) and args[index] is not None else None)
                    if handler is None:
                        gaps.append({"site": site, "symbol": owner, "reason": "attiva: handler not a named function"})
                        continue
                    actions.append({"symbol": owner, "handler": handler, "label": _value("arg0", call, facts), "site": site,
                                    "rule": True})
                    entries.append({"symbol": handler, "kind": "azione", "site": site})
                elif link == "ingresso":
                    entries.append({"symbol": owner, "kind": rule["entry"], "site": site})
        # A component written as an element is rendered: React calls it, so its parent reaches it.
        for read in view["reads"]:
            file, holder, span = read["file"], read.get("caller"), read.get("span") or [None] * 4
            line, column = span[:2]
            parts = read.get("parts") or []
            if len(parts) != 1 or not line or not facts.element(file, span):
                continue
            found = facts.targets(str(parts[0]), file, line, column, ("function", "class"))
            component = facts.node(found[0]) if len(found) == 1 else None
            if component:
                calls.append({"from": facts.node(holder) or f"{file}::{MODULE}", "to": component,
                              "site": f"{file}:{line}"})
        for paired in link_strategies.IpcEventAdapter.pair_endpoints(ipc_events):
            calls.append({"from": paired.source, "to": paired.target, "site": paired.site,
                          "target_site": paired.attributes["target_site"],
                          "origin": paired.confidence, "resolver": paired.resolver,
                          "event": paired.attributes["event"]})
        # A store function held in a variable is called where that variable is called.
        for file, name, caller, site, scope in plain:
            owner = callbacks.get(caller, caller)
            target = held.get((file, owner, name))
            if target is None:
                continue
            if caller in callbacks:
                captured, _ = resolver.lexical(file, scope, name)
                outer, _ = resolver.lexical(file, facts.declarations[caller]["scope"], name)
                if captured is None or captured != outer:
                    continue
            calls.append({"from": caller, "to": target, "site": site, "origin": "dedotto", "rule": True})
        _classify_entries(candidates, attributes, decisions, held, actions, entries, gaps, met)
        entries = _read_once(entries)
        starts = {entry["symbol"] for entry in entries if entry.get("reader") != "observed"}
        entries[:] = [entry for entry in entries if entry.get("reader") != "observed" or entry["symbol"] not in starts]
        actions[:] = [action for action in actions if action.get("reader") != "observed" or action["handler"] not in starts]
        # The routes `find_entry_points` declares are offered too, for a call to meet: they are entries already, and add none.
        declared_points, declared_gaps = _declared_routes(entries, routes_offered)
        spec_points, spec_gaps = _spec_routes(spec_rows, [*routes_offered, *declared_points])
        routes_offered += declared_points + spec_points
        gaps += declared_gaps + spec_gaps
        from daodan.core import observed_entries, passive
        apps = (observed_entries.apps(manifest, logical_digest(store), gaps=source_gaps)
                if Path(manifest).with_name(observed_entries.FILE).is_file() else [])
        reports = passive.bind(apps, entries, gaps)
        observed_asked = _observed_route_calls(apps, store, facts, entries, asking)
        observed_offered = _observed_route_targets(entries, routes_offered)
        external = _external_nodes(manifest, module_graph)
        ties = _package_services(manifest)
        from daodan.core import memory_stores, protocol_stores
        ruled_callees = {rule["callee"] for rule in rules if "callee" in rule and "shape" not in rule
                         and rule.get("link") in ("scrive", "legge", "offre", "ingresso")}
        accesses.extend(memory_stores.collect(facts, view, ruled_callees, ties, ECOSYSTEMS))
        all_modules_of = _file_modules_from(manifest, module_graph)
        modules_of = all_modules_of if declared_profiles else {}
        form_routes, proto_accesses, store_declarations, proto_gaps = protocol_stores.collect(
            facts, store, view, asking, ruled_callees, all_modules_of,
            manifest=manifest, apps=apps, entries_list=entries,
            observed_offered=observed_offered, source_gaps=source_gaps,
        )
        route_calls.extend(form_routes)
        existing = {(call["symbol"], call["site"], tuple(call["key"])) for call in route_calls}
        route_calls.extend(call for call in reviewed
                           if (call["symbol"], call["site"], tuple(call["key"])) not in existing)
        accesses.extend(proto_accesses)
        gaps.extend(proto_gaps)
        caller_literals: dict[str, frozenset[str]] = {}
        if declared_profiles and route_calls:
            for call in route_calls:
                caller_file = call["site"].rsplit(":", 1)[0]
                if caller_file not in caller_literals:
                    caller_literals[caller_file] = profile_flows.file_string_literals(facts, caller_file)
        symbols_by_file = defaultdict(set)
        for declaration in facts.declarations.values():
            if declaration["kind"] in ("function", "method", "class"):
                node = facts.node(declaration["id"])
                if node:
                    symbols_by_file[declaration["file"]].add(node)

    edges = [{"type": "chiama", "origin": "diretto", **call}
             for call in calls]
    static_store_edges: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
    observed_store_seen: set[tuple[str, str, str, str, str]] = set()
    for access in accesses:
        if access.get("origin") == "osservato":
            continue
        store_node = f"store:{access['store']}/{access['key']}"
        ends = (access["symbol"], store_node) if access["link"] == "scrive" else (store_node, access["symbol"])
        edge = {"from": ends[0], "to": ends[1], "type": access["link"], "origin": "dedotto",
                **{k: access[k] for k in ("site", "confidence", "resolver", "conflict", "rule") if k in access}}
        edges.append(edge)
        if not edge_view.uncertainty(edge):
            static_store_edges[(access["symbol"], access["link"], access["store"], access["key"])].append(edge)
    for access in accesses:
        if access.get("origin") != "osservato":
            continue
        match_key = (access["symbol"], access["link"], access["store"], access["key"])
        existing = static_store_edges.get(match_key)
        if existing:
            for edge in existing:
                prior = edge.get("confidence") or "confirmed"
                edge["grades"] = list(dict.fromkeys([*(edge.get("grades") or [prior]), edge_view.OBSERVED]))
                edge["confidence"] = edge_view.OBSERVED
            continue
        obs_key = (*match_key, access.get("site") or "")
        if obs_key in observed_store_seen:
            continue
        observed_store_seen.add(obs_key)
        store_node = f"store:{access['store']}/{access['key']}"
        ends = (access["symbol"], store_node) if access["link"] == "scrive" else (store_node, access["symbol"])
        edges.append({
            "from": ends[0], "to": ends[1], "type": access["link"], "origin": "osservato",
            "confidence": edge_view.OBSERVED, "grades": [edge_view.OBSERVED],
            **{k: access[k] for k in ("site", "resolver") if k in access},
        })
    route_edges: list[dict] = []
    # Count answered requests before expanding profiles and collapsing equivalent presentation edges.
    linked_calls = 0
    for call, found in join(REST, route_calls, routes_offered):
        if len(found) > 1 and declared_profiles:
            caller_file = call["site"].rsplit(":", 1)[0]
            prof_edges = profile_flows.resolve_route_by_profiles(
                call, found, declared_profiles, modules_of, caller_literals.get(caller_file, frozenset())
            )
            if prof_edges:
                linked_calls += 1
                offers = {offer["site"]: offer for offer in found}
                route_edges.extend({**edge, **_by_rule(call, offers[edge["offered"]])} for edge in prof_edges)
                continue
        if len(found) != 1:
            gap = {"site": call["site"], "symbol": call["symbol"], "key": list(call["key"]),
                   "reason": f"route {' '.join(part for part in call['key'] if part)}: "
                             f"{'several handlers' if found else 'no handler'}", **_by_rule(call, *found)}
            if found:
                gap.update(candidates=sorted(o["symbol"] for o in found), offered=sorted(o["site"] for o in found))
            else:
                gap["kind"] = "unmatched_route"
                gap["remedy"] = "Compare the request method and path with the routes exposed by the service."
            gaps.append(gap)
            continue
        linked_calls += 1
        route_edges.append({"from": call["symbol"], "to": found[0]["symbol"], "type": "chiama", "origin": "dedotto",
                            "site": call["site"], "route": list(found[0]["key"]), "offered": found[0]["site"],
                            **({"spec": True} if found[0].get("spec") else {}), **_by_rule(call, found[0])})
    edges += route_edges
    edges += _join_observed_routes(observed_asked, observed_offered, route_edges, gaps)
    for action in actions:
        edges.append({"from": action["symbol"], "to": action["handler"], "type": "attiva", "origin": "dedotto",
                      "site": action["site"], "label": action["label"],
                      **{key: action[key] for key in ("shape", "column", "handler_source", "handler_confidence", "rule")
                         if key in action}})
    added = {item.rpartition("@")[0] for items in view["profile"].get("types_added", {}).values() for item in items}
    uses, in_tests, gave = _service_uses(called, ties, external, added)
    for module in external:
        for file in module["evidence_files"]:
            if (file, module["id"]) in gave:
                continue  # the calls the engine resolved there into the service's packages say which symbols use it
            for symbol in sorted(symbols_by_file.get(file, ())):
                edges.append({"from": symbol, "to": f"module:{module['name']}", "type": "usa", "origin": "dichiarato",
                              "site": file, "status": module["status"]})
    edges += uses
    exclusive = profile_flows.exclusive_unit_profiles(declared_profiles) if declared_profiles else {}
    if exclusive:
        scoped_edges: list[dict] = []
        for edge in edges:
            scoped = profile_flows.edge_exclusive_profiles(edge, exclusive, modules_of)
            if not scoped:
                scoped_edges.append(edge)
                continue
            for prof, decl, unit_name in scoped:
                scoped_edges.append({
                    **edge,
                    "profile": prof,
                    **({"profile_site": decl} if decl else {}),
                    "condition": f"unit {unit_name} active in {prof}",
                })
        edges = scoped_edges
    stores = defaultdict(lambda: {"writes": set(), "reads": set()})
    for access in accesses:
        stores[f"{access['store']}/{access['key']}"]["writes" if access["link"] == "scrive" else "reads"].add(access["symbol"])
    unique = {}
    for edge in edges:
        kept = unique.setdefault((edge["from"], edge["to"], edge["type"], edge["site"], edge["origin"],
                                  edge.get("confidence"), edge.get("resolver"), edge.get("column"),
                                  edge.get("handler_confidence"), bool(edge.get("conflict")),
                                  tuple(edge.get("route") or ()), edge.get("profile")), edge)
        if edge.get("rule"):  # the same link given twice keeps the rule one of the two came from
            kept["rule"] = True
    store_types = {"sql": "database"} if any(name.startswith("sql/") for name in stores) else {}
    if any(name.startswith("files/") for name in stores):
        store_types["files"] = "filesystem"
    store_types.update({rule["store"]: rule["node_type"] for rule in rules if rule.get("node_type")})
    return {"schema": LINKS_SCHEMA, "manifest": str(manifest),
            **({"addresses": addresses} if addresses else {}),
            **({"passive": reports} if reports else {}),
            **({"environments": view["environments"]} if view.get("environments") else {}),
            **({"store_declarations": store_declarations} if store_declarations else {}),
            "symbol_coverage": _symbol_coverage(symbols_by_file, entries, unique.values()),
            "stores": {name: {"writes": sorted(v["writes"]), "reads": sorted(v["reads"])} for name, v in sorted(stores.items())},
            "entries": sorted({(e["symbol"], e["kind"], e["site"], e.get("column"), e.get("shape"),
                                e.get("label") if e.get("declared_in") else None, e.get("declared_in"),
                                e.get("method"), e.get("path")): e  # one function can start several routes
                               for e in entries}.values(),
                              key=lambda e: (e["kind"], e["symbol"], e["site"], e.get("column", 0), e.get("method") or "",
                                             e.get("path") or "")),
            "source_gaps": source_gaps,
            "edges": sorted(unique.values(), key=lambda e: (e["from"], e["to"], e["type"], e["site"], e.get("profile") or "")),
            "unmet_rules": [rule for rule in rules if "shape" not in rule and id(rule) not in met],
            "store_types": store_types,
            "routes": {"offered": len({o["key"] for o in routes_offered}),
                       "called": len(route_calls),
                       "linked": linked_calls,
                       "observed": sum(1 for e in unique.values() if e.get("route") and e.get("observed"))},
            "external": [{"id": m["id"], "name": m["name"], "status": m["status"],
                          **({"in_tests": in_tests[m["id"]]} if m["id"] in in_tests else {})} for m in external],
            "gaps": sorted(gaps, key=lambda g: (g["site"], g["reason"])),
            "undecided": sorted(undecided.values(), key=lambda g: (g["site"], g["reason"]))}


def reached_symbols(entries, edges, *, kinds=("chiama", "attiva")) -> set[str]:
    """All identified entry handlers and their evidenced call/activation targets, visited once."""
    outgoing = defaultdict(set)
    for edge in edges:
        if edge["type"] in kinds and not edge_view.uncertainty(edge):
            outgoing[edge["from"]].add(edge["to"])
    reached = graph_algorithms.reachable(
        (entry["symbol"] for entry in entries if not edge_view.uncertainty(entry)),
        lambda node: outgoing.get(node, ()))
    return reached


def _symbol_coverage(symbols_by_file, entries, edges):
    reached = reached_symbols(entries, edges)
    counts = defaultdict(lambda: {"total": 0, "unreached": 0})
    for file, symbols in symbols_by_file.items():
        folder = counts[PurePosixPath(file).parent.as_posix()]
        folder["total"] += len(symbols)
        folder["unreached"] += len(symbols - reached)
    return dict(sorted(counts.items()))


@cache
def _links_reader_digest() -> str:
    """Installed link readers and rules; one bounded read of Daodan's own code per process."""
    from daodan.core.entry_points import FRAMEWORK_SOURCES, TEMPLATE_SOURCES
    digest = hashlib.sha256()
    for path in (Path(__file__), SCRIPT_DIR / "binder.py", SCRIPT_DIR / "edge_view.py", SCRIPT_DIR / "edge_store.py", SCRIPT_DIR / "entries.py",
                 SCRIPT_DIR / "entry_points" / "__init__.py", SCRIPT_DIR / "entry_points" / "flow_entries.py",
                 SCRIPT_DIR / "entry_points" / "frameworks.py",
                 SCRIPT_DIR / "entry_points" / "desktop.py", SCRIPT_DIR / "script_discovery" / "launchers.py",
                 SCRIPT_DIR / "stack_recognition.py", SCRIPT_DIR.parent / "data" / "service-registry.json",
                 SCRIPT_DIR / "entry_points" / "noir.py", SCRIPT_DIR / "link_types.py", SCRIPT_DIR / "link_strategies.py",
                 *(Path(source.__file__) for source in (*FRAMEWORK_SOURCES, *TEMPLATE_SOURCES)),
                 SCRIPT_DIR / "entry_points" / "angular_templates.mjs",
                 SCRIPT_DIR / "entry_points" / "astro_templates.mjs",
                 SCRIPT_DIR / "entry_points" / "next_routes.mjs",
                 SCRIPT_DIR / "entry_points" / "nuxt_pages.mjs",
                 SCRIPT_DIR / "technologies.py", SCRIPT_DIR / "address_sites.py", SCRIPT_DIR / "address_links.py",
                 SCRIPT_DIR / "address_bindings.py",
                 SCRIPT_DIR / "egress_proxy.py", SCRIPT_DIR / "secret_mask.py", SCRIPT_DIR / "address_settings.py",
                 SCRIPT_DIR / "premap" / "python_build.py", SCRIPT_DIR / "languages" / "rust.py",
                 SCRIPT_DIR / "engine_pass.py", SCRIPT_DIR.parent / "data" / "entry-queries.json",
                 SCRIPT_DIR / "http_wrappers.py", SCRIPT_DIR / "memory_stores.py",
                 SCRIPT_DIR / "protocol_stores.py",
                 SCRIPT_DIR / "languages" / "markup.py", SCRIPT_DIR / "languages" / "sql.py",
                 SCRIPT_DIR / "profile_flows.py", SCRIPT_DIR / "passive.py",
                 SCRIPT_DIR / "observed_entries.py", SCRIPT_DIR / "node_model.py",
                 SCRIPT_DIR / "edge_grading.py", SCRIPT_DIR / "service_registry.py",
                 SCRIPT_DIR.parent / "data" / "http-clients.json",
                 SCRIPT_DIR.parent / "data" / "protocol-stores.json"):
        digest.update(path.name.encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def _links_stamp(manifest: Path, *, premap=True) -> list:
    from daodan.core import address_sites, modules, stack_recognition
    from daodan.core.store_graph import source_stamp
    edges = manifest.with_name("engine-edges.sqlite")
    files = (manifest, manifest.with_name(manifest.name + "-wal"), edges, edges.with_name(edges.name + "-wal"),
             modules.graph_name(manifest), manifest.with_name(modules.LEDGER_FILE))
    addresses = address_sites.path(manifest)
    from daodan.core.delegated_tasks import addresses as review
    answers = review.path(manifest)
    files += (addresses, stack_recognition._receipt(addresses.absolute()), answers,
              stack_recognition._receipt(answers.absolute()))
    if edges.is_file():
        stack = stack_recognition.path(manifest)
        files += (stack, stack_recognition._receipt(stack.absolute()))
    if premap:  # the pre-map's record, the entry points', and the stack step's: its services are the links' external nodes
        from daodan.core import entry_points
        from daodan.core import observed_entries
        from daodan.core import protocol_stores
        from daodan.core import technologies
        from daodan.core.premap import path
        files += (path(manifest), entry_points.path(manifest), technologies.path(manifest),
                  manifest.with_name(observed_entries.FILE),
                  manifest.with_name(protocol_stores.OBSERVED_STORES_FILE))
    stamp = []
    for path in files:
        try:
            item = source_stamp(path)
        except FileNotFoundError:
            stamp.append(None)
        else:
            stamp.append(item)
    return stamp


def _links_key(rules, stamp, languages):
    from daodan.core import engine_pass
    engines = sorted({(spec.name, engine_pass.adapter_fingerprint(spec.indexer))
                      for language in languages if (spec := engine_pass.ENGINE_LANGUAGES.get(language))})
    from daodan.core import delegated_tasks
    from daodan.core.delegated_tasks import addresses as review
    setting = delegated_tasks.digest(review.TASK, "", delegated_tasks.raw_setting(review.NAME))
    payload = [LINKS_SCHEMA, _links_reader_digest(), rules, stamp, engines, setting]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _links_languages(manifest: Path, store=None) -> list[str]:
    """Only a present edge store makes its official indexers inputs to a result."""
    from daodan.core import engine_pass
    if not manifest.with_name("engine-edges.sqlite").is_file():
        return []
    if store is None:
        with open_snapshot(manifest) as store:
            return _links_languages(manifest, store)
    return engine_pass.pass_languages(store.connection) if store.connection is not None else []


def read_cached_links(manifest: Path, rules: list[dict]):
    """Return a current (key, links) pair or None without materializing any missing inputs."""
    destination = manifest.with_name("flow-links.json")
    try:
        kept = json.loads(destination.read_text(encoding="utf-8"))
        languages = kept.get("languages") if isinstance(kept, dict) else None
        stamp = _links_stamp(manifest)
        if (isinstance(languages, list) and all(s is None or s[-1] for s in stamp)
                and kept.get("key") == _links_key(rules, stamp, languages)):
            return kept["key"], kept["links"]
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return None


def cached_links(manifest: Path, rules: list[dict], *, with_key: bool = False):
    """Reuse links only for the same inputs, reader implementation and relevant native analyzers."""
    from daodan.core import modules
    manifest = Path(manifest)
    destination = manifest.with_name("flow-links.json")
    if kept := read_cached_links(manifest, rules):
        return kept if with_key else kept[1]
    # link_facts also reads the module graph. Materialize it before stamping a cache miss so its first publication
    # or a refreshed ledger does not trigger a second full pass over the references.
    for _ in range(2):
        module_graph = modules.ensure_graph(manifest)
        before = _links_stamp(manifest)
        languages = _links_languages(manifest)
        links = link_facts(manifest, rules, module_graph=module_graph)
        if _links_stamp(manifest) == before:
            key = _links_key(rules, before, languages) if all(s is None or s[-1] for s in before) else None
            if key is not None:
                snapshot._write_json_atomic(destination, {"key": key,
                                                          "languages": languages, "links": links})
            return (key, links) if with_key else links
    raise ValueError("the mapping inputs changed while computing flow links; retry")


def _handler_at(facts, at: dict) -> dict | None:
    """The function of the snapshot the browser's handler is. The browser says where the function starts (`start`, from
    `callFrame.functionLocation`): the one function that starts on that line, the nearest by column when several do. Without
    it, the innermost function whose lines hold the place it paused at, when one stands out (a callback on that line
    would be taken for the handler, so two of the same lines and name are none)."""
    functions = facts.functions.get(at["file"], ())
    start = at.get("start")
    if start:
        same = sorted((d for d in functions if d["line"] == start["line"]), key=lambda d: abs(d["column"] - start["column"]))
        return same[0] if same and (len(same) == 1 or abs(same[0]["column"] - start["column"])
                                    < abs(same[1]["column"] - start["column"])) else None
    inside = [d for d in functions if d["line"] <= at["line"] <= (d["end"] or d["line"])]
    deepest = max(inside, key=lambda d: (d["line"], -(d["end"] or d["line"])), default=None)
    same = [d for d in inside if deepest and (d["line"], d["end"]) == (deepest["line"], deepest["end"])]
    same = same if len(same) == 1 else [d for d in same if d["name"] == at["name"]]
    return same[0] if len(same) == 1 else None


def _observed_entries(manifest: Path, store, facts, gaps: list[dict]) -> list[dict]:
    """The controls the browser pressed (`observed_entries`) as candidates at their handler (`_handler_at`). An inline arrow
    is its own node, owned by the function that holds it (as the static reader's `inline` handlers are). A handler the
    browser isolated that no function of the snapshot stands for is a gap at the place it paused; one handler is one entry,
    at the first control that reached it, and `link_facts` leaves it out where a static reader starts there. A static
    candidate of the same name does not leave it out: it may start from another function (a member of a type that the
    handler implements), and the two are told apart by the function."""
    from daodan.core import observed_entries
    found: dict[str, dict] = {}
    if not Path(manifest).with_name(observed_entries.FILE).is_file():  # no exploration: the snapshot's digest is not read
        return []
    for row in observed_entries.rows(manifest, [], set(store.iter_paths()), logical_digest(store)):  # no static row: the function is the identity, not the name
        at = row.get("at")
        if not at:
            continue
        handler = _handler_at(facts, at)
        if handler is None:
            gap = {"site": f"{at['file']}:{at['line']}", "reason": f"observed: the handler {at['name']} the browser isolated "
                   "is no one function of the snapshot"}
            if gap not in gaps:
                gaps.append(gap)
            continue
        anonymous = handler["name"] == "(anonymous)"
        symbol = handler["id"] if anonymous else facts.node(handler["id"])
        if symbol:
            found.setdefault(symbol, {
                **{key: value for key, value in row.items() if key != "declared_in"}, "symbol": symbol,
                "site": f"{at['file']}:{handler['line']}", "handler_source": "inline" if anonymous else "osservato",
                **({"owner": facts.node(handler["id"])} if anonymous else {})})
    return list(found.values())


_HTTP_METHODS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"})


def _observed_route_targets(entries: list[dict], routes_offered: list[dict]) -> list[dict]:
    """The offered routes an observed browser request can meet (`link_types.REST`): every route in `routes_offered`,
    plus method-less declared server routes (`kind == 'rotta'`, `schema` present, not a page) keyed by their HTTP
    method export name when standard (RFC 9110) or `ANY_METHOD` otherwise."""
    targets = list(routes_offered)
    seen = {(o["symbol"], o["key"][1], o["key"][2]) for o in routes_offered}
    for item in entries:
        if (item.get("kind") == "rotta" and item.get("symbol") and not item.get("page")
                and not item.get("method") and isinstance(item.get("schema"), str)):
            export_name = str(item.get("handler") or item["symbol"].rsplit("::", 1)[-1]).upper()
            method = export_name if export_name in _HTTP_METHODS else ANY_METHOD
            if (item["symbol"], method, item["schema"]) not in seen:
                key = REST.key(ANY_SERVICE, method, item["schema"])
                if key:
                    seen.add((item["symbol"], method, item["schema"]))
                    targets.append({"symbol": item["symbol"], "key": key, "site": item["site"],
                                    **({"rule": True} if item.get("source") in RULE_SOURCES else {})})
    return targets


def _observed_route_calls(apps: list[dict], store, facts, entries: list[dict], asking: str) -> list[dict]:
    """HTTP requests captured when the browser pressed a control (`observed-controls.json`, `T3.B.17`), keyed with
    `REST.key` from the control's source node in the snapshot (isolated handler, else first project function run during
    the press, else the declaring manifest file) and carrying control, request and server call tree (`T3.B.20`)."""
    import posixpath
    from urllib.parse import urlsplit, urlunsplit
    from daodan.core import observed_entries
    if not apps:
        return []
    files = set(store.iter_paths())
    screen_entries: list[tuple[bool, tuple, dict]] = []
    for item in entries:
        if isinstance(item.get("schema"), str) and item.get("symbol") and item.get("site"):
            key = REST.key(ANY_SERVICE, "GET", item["schema"])
            if key:
                screen_entries.append((bool(item.get("page")), key, item))

    def screen_entry(path: str) -> dict | None:
        key = REST.key(asking, "GET", path) if path else None
        if key is None:
            return None
        met = [((is_page, grade), item) for is_page, target_key, item in screen_entries
               if (grade := REST.meet(key, target_key)) is not None]
        return max(met, key=lambda pair: pair[0])[1] if met else None

    def clean_url(raw: str) -> str:
        parts = urlsplit(raw)
        if parts.scheme and parts.netloc:
            host = parts.hostname or ""
            netloc = f"{host}:{parts.port}" if parts.port else host
            return urlunsplit((parts.scheme, netloc, parts.path, "", ""))
        return parts.path or raw

    asked: list[dict] = []
    for app_row in apps:
        declared = str(app_row.get("declared_in") or "")
        manifest_file = declared.partition("#")[0]
        folder = posixpath.dirname(manifest_file)
        manifest_fallback = (f"{manifest_file}::{MODULE}", manifest_file) if manifest_file in files else None
        for screen in app_row.get("pages") or ():
            screen_url = str(screen.get("url") or "")
            screen_path = observed_entries._path(screen_url) if screen_url else ""
            page_entry = screen_entry(screen_path)
            fallbacks = [pair for pair in (
                (page_entry["symbol"], page_entry["site"]) if page_entry else None,
                manifest_fallback,
            ) if pair]
            for control in observed_entries._walk(screen.get("controls") or []):
                if control.get("state") != "pressed":
                    continue
                sent = control.get("requests") or ()
                if not sent:
                    continue
                src_symbol, src_site = None, None
                caught = control.get("handler") or {}
                if caught.get("line") and (place := observed_entries._project(
                        caught.get("source") or caught.get("url"), files, folder)):
                    at = {"file": place, "line": caught["line"], "name": caught.get("name"),
                          **({"start": caught["start"]} if caught.get("start") else {})}
                    if (fn := _handler_at(facts, at)) is not None:
                        anonymous = fn["name"] == "(anonymous)"
                        src_symbol = fn["id"] if anonymous else facts.node(fn["id"])
                        src_site = f"{place}:{fn['line']}"
                if src_symbol is None:
                    for ran in control.get("calls") or ():
                        if ran.get("line") and (place := observed_entries._project(ran.get("source"), files, folder)):
                            holder = facts.enclosing(place, ran["line"])
                            src_symbol = (facts.node(holder["id"]) if holder else None) or f"{place}::{MODULE}"
                            src_site = f"{place}:{holder['line'] if holder else ran['line']}"
                            break
                if src_symbol is None and fallbacks:
                    src_symbol, src_site = fallbacks[0]
                if not src_symbol or not src_site:
                    continue
                joined = control.get("joined") or ()
                tree = observed_entries.call_tree(joined, (control["handler_id"],) if control.get("handler_id") else ())
                ctrl_meta = {"name": control.get("name") or "", "role": control.get("role") or "",
                             "page": screen_path,
                             **{key: control[key] for key in ("run_id", "press_id", "effect") if key in control},
                             **({"opened_by": control["opened_by"]} if control.get("opened_by") else {})}
                for item in sent:
                    method = item.get("method")
                    target_url = item.get("path") or item.get("url")
                    key = REST.key(asking, method, target_url)
                    if key is None:
                        continue
                    asked.append({
                        "symbol": src_symbol,
                        "site": src_site,
                        **({"fallbacks": fallbacks} if fallbacks else {}),
                        "key": key,
                        "control": ctrl_meta,
                        "request": {
                            "method": str(method or "").upper(),
                            "url": clean_url(str(item.get("url") or target_url)),
                            "path": str(item.get("path") or observed_entries._path(str(item.get("url") or target_url))),
                            **{key: item[key] for key in ("status", "failed") if key in item},
                        },
                        **({"server_calls": tree} if tree else {}),
                    })
    return asked


def _join_observed_routes(observed_asked: list[dict], observed_offered: list[dict],
                          static_route_edges: list[dict], gaps: list[dict]) -> list[dict]:
    """Join observed browser requests to declared routes with `REST` (`T3.B.20`): a link that is both statically proven
    and observed stays one edge carrying both grades (`confirmed`, `observed`), while an observed link not statically
    proven becomes a new edge with `origin: 'osservato'` and `confidence: 'observed'`."""
    if not observed_asked or not observed_offered:
        return []
    by_static: dict[tuple, list[dict]] = defaultdict(list)
    for edge in static_route_edges:
        route = edge["route"]
        by_static[(edge["from"], edge["to"], route[1], route[2])].append(edge)
    added: dict[tuple, dict] = {}
    for call, found in join(REST, observed_asked, observed_offered):
        if len(found) > 1:
            gaps.append({
                "site": call["site"], "symbol": call["symbol"],
                "reason": f"observed route {' '.join(part for part in call['key'] if part)}: several handlers",
                "key": list(call["key"]), "candidates": sorted(o["symbol"] for o in found),
                "offered": sorted(o["site"] for o in found),
                "origin": "osservato", "confidence": edge_view.OBSERVED,  # only a run saw the request
            })
            continue
        if len(found) != 1:
            continue
        target = found[0]
        src_symbol, src_site = call["symbol"], call["site"]
        if src_symbol == target["symbol"]:
            for fb_symbol, fb_site in call.get("fallbacks") or ():
                if fb_symbol != target["symbol"]:
                    src_symbol, src_site = fb_symbol, fb_site
                    break
        method = call["key"][1] if target["key"][1] == ANY_METHOD else target["key"][1]
        route_key = [target["key"][0], method, target["key"][2]]
        obs_payload = {
            "control": call["control"],
            "request": call["request"],
            **({"server_calls": call["server_calls"]} if call.get("server_calls") else {}),
        }
        def _merge_observed(edge: dict, payload: dict) -> None:
            current = edge.get("observed")
            if current is None:
                edge["observed"] = payload
                return
            sig = lambda p: (
                (p.get("control") or {}).get("name"),
                (p.get("control") or {}).get("page"),
                (p.get("control") or {}).get("press_id"),
                (p.get("request") or {}).get("path"),
                (p.get("request") or {}).get("status"),
            )
            seen_sigs = {sig(current), *(sig(extra) for extra in current.get("additional") or ())}
            if sig(payload) not in seen_sigs:
                extras = list(current.get("additional") or ())
                if len(extras) < 20:
                    extras.append({k: payload[k] for k in ("control", "request") if k in payload})
                    current["additional"] = extras
            if payload.get("server_calls"):
                merged = list(current.get("server_calls") or ())
                seen_calls = {(c.get("caller"), c.get("callee"), c.get("reference_id")) for c in merged}
                for item in payload["server_calls"]:
                    key_call = (item.get("caller"), item.get("callee"), item.get("reference_id"))
                    if key_call not in seen_calls:
                        seen_calls.add(key_call)
                        merged.append(item)
                current["server_calls"] = merged

        match_key = (src_symbol, target["symbol"], route_key[1], route_key[2])
        if existing := by_static.get(match_key):
            profiles_present = {edge.get("profile") for edge in existing if edge.get("profile")}
            # Never smear an un-profiled runtime observation across multiple distinct declared profiles.
            targets_to_upgrade = [e for e in existing if not e.get("profile")] if len(profiles_present) > 1 else existing
            for edge in targets_to_upgrade:
                prior = edge.get("confidence") or ("declared" if edge.get("origin") == "dichiarato" else "confirmed")
                edge["grades"] = list(dict.fromkeys([*(edge.get("grades") or [prior]), edge_view.OBSERVED]))
                edge["confidence"] = edge_view.OBSERVED
                _merge_observed(edge, obs_payload)
            if targets_to_upgrade:
                continue
        if match_key in added:
            _merge_observed(added[match_key], obs_payload)
        else:
            added[match_key] = {
                "from": src_symbol, "to": target["symbol"], "type": "chiama", "origin": "osservato",
                "confidence": edge_view.OBSERVED, "grades": [edge_view.OBSERVED],
                "site": src_site, "route": route_key, "offered": target["site"], "observed": obs_payload,
                **({"spec": True} if target.get("spec") else {}), **_by_rule(call, target),
            }
    return list(added.values())


def _classify_entries(candidates, attributes, decisions, held, actions, found, gaps, met):
    """Apply classifications to snapshot evidence, including the original attribute glob rules."""
    from daodan.core import entries
    registered = entries.registry_rules(candidates)
    by_shape = {(r["reader"], r["shape"]): r for r in [*decisions, *registered]}
    for item in candidates:
        if item.get("forwarded"):
            continue  # Giving a child a prop does not prove that any control binds it.
        site = item["site"]
        file = site.rsplit(":", 1)[0]
        owner = item.get("owner")
        handler = item.get("symbol")
        if item.get("component_gap"):  # an event on a component the reader cannot follow: a gap, whatever its shape is
            gaps.append({"site": site, "symbol": owner or handler, "reason": item["gap"]})
            continue
        if item.get("unbound"):
            handler = held.get((file, owner, item["binding"]))
            if not handler:
                continue
            item = {**item, "handler_source": "regola"}
        shape = item["shape"]
        legacy = [rule for rule in attributes if item["reader"] == entries.ATTRIBUTE
                  and _under(file, rule.get("in")) and fnmatch.fnmatchcase(shape, rule["attribute"])]
        met.update(map(id, legacy))
        rule = by_shape.get((item["reader"], shape))
        if (rule is None and not legacy) or (rule and rule["entry"] == entries.NO_ENTRY):
            continue
        if item.get("gap"):
            gaps.append({"site": site, "symbol": owner or handler, "reason": item["gap"]})
            continue
        evidence = {key: item[key] for key in ("reader", "shape", "column", "event", "label", "label_gap", "handler_source",
                                               "path", "method", "declared_in", "handler_confidence") if item.get(key) is not None}
        if "schema" in item:  # None is a path that stands for no single schema: a gap of the declared routes
            evidence["schema"] = item["schema"]
            if item.get("page"):
                evidence["page"] = True
        source = "regola" if legacy else rule["source"]
        found.append({"symbol": handler, "site": site, "kind": "azione" if legacy else rule["entry"],
                      "source": source, **evidence})
        if owner:
            actions.append({"symbol": owner, "site": site, "handler": handler, **evidence, "label": item.get("label") or shape,
                            **({"rule": True} if source in RULE_SOURCES or item.get("unbound") else {})})


def _read_once(entries: list[dict]) -> list[dict]:
    """One start, one entry across the readers (`entry_points.one_entry` joins the declared rows alone). Two rows say less than
    another and only open the same flow again: a route with no path, on a function a tool declares a route with its path for, and
    the row a rule gives (it has no reader) where a reader has the same function at the same place.
    shortcut: a rule or a syntax reader has no path to compare, so a second route of that function the tool missed adds no entry;
    when their rows carry the path, compare it."""
    routed = {entry["symbol"] for entry in entries if entry["kind"] == "rotta" and "schema" in entry}
    read = {(entry["symbol"], entry["site"]) for entry in entries if entry.get("reader") not in (None, "observed")}
    return [entry for entry in entries
            if not (entry["kind"] == "rotta" and "schema" not in entry and entry["symbol"] in routed)
            and not ("reader" not in entry and (entry["symbol"], entry["site"]) in read)]


def _external_nodes(manifest: Path, graph=None) -> list[dict]:
    """The services of others the links hold as nodes, by id: the stack step's recorded technologies and the external
    modules of the module graph (`technologies.externals`, the list the brief shows), each with the files it cites. A
    service the graph knows is named as the graph names it; one only the stack step recognises, by its id."""
    from daodan.core import modules
    from daodan.core import technologies
    try:
        graph = graph if graph is not None else modules.ensure_graph(manifest)
        payload = json.loads(Path(graph["graph"]).read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError):
        payload = {}
    return [{"id": e["id"], "name": e.get("module") or e["id"], "status": e["status"] if "module" in e else "inferred",
             "evidence_files": e["paths"]}
            for e in technologies.externals({"modules": payload.get("modules", [])}, technologies.recorded(manifest))]


def _package_services(manifest: Path) -> dict[tuple[str, str], str]:
    """The service of others each package belongs to, by (ecosystem, name as `service_registry.package_key` compares
    it): the packages a module declares that the stack step's record ties to a technology of kind service (a framework
    or a tool is no service of others)."""
    from daodan.core import service_registry
    from daodan.core import technologies
    record = technologies.recorded(manifest)
    services = {item["id"] for item in record["technologies"] if item.get("kind") == "service"}
    return {(lib["ecosystem"], service_registry.package_key(lib["ecosystem"], lib["name"])): lib["id"]
            for module in record.get("modules", ()) for lib in module.get("libraries", ()) if lib.get("id") in services}


def _service_uses(called: dict, ties: dict, external: list[dict], added: set[str]) -> tuple[list[dict], dict, set]:
    """The `usa` edges of the calls an engine resolved into a package of a service (`ties`, `_package_services`): one
    per caller and service, at the first call, its resolver the engine's. A call in a test file is no use of the
    service: it makes no edge and is counted, per service, in `in_tests` (the files and the callers). `gave` are the
    (file, service) pairs a call was found for, test files included: the files whose declared edges these replace.
    A call that ends in a type package the indexer added for a library (`added`, `edge_view`'s `types_added`) is a call
    into that library: its name is the one the indexer gives it (`typescript_types.types_package`)."""
    from daodan.core import service_registry
    from daodan.core.indexers import typescript_types
    nodes = {node["id"]: node for node in external}
    ties = {**ties, **{("npm", typescript_types.types_package(name)): service for (ecosystem, name), service in ties.items()
                       if ecosystem == "npm" and typescript_types.types_package(name) in added}}
    edges, in_tests, gave = {}, {}, set()
    for (caller, ecosystem, name), (site, resolver, file) in called.items():
        service = ties.get((ecosystem, service_registry.package_key(ecosystem, name)))
        if service not in nodes:
            continue
        gave.add((file, service))
        if semantic_store._is_test_path(file):
            left = in_tests.setdefault(service, {"files": set(), "callers": set()})
            left["files"].add(file)
            left["callers"].add(caller)
        elif (caller, service) not in edges:
            edges[caller, service] = {"from": caller, "to": f"module:{nodes[service]['name']}", "type": "usa",
                                      "origin": "dedotto", "site": site, "status": nodes[service]["status"],
                                      **({"resolver": resolver} if resolver else {})}
    return list(edges.values()), {service: {key: len(items) for key, items in left.items()}
                                  for service, left in in_tests.items()}, gave


# ---------------------------------------------------------------- flows

def trace_index(links: dict, profile: str | None = None) -> tuple[dict[str, list[dict]], dict[str, list[dict]]]:
    """Precompute `(outgoing, incoming)` adjacency lists for `trace` so multi-entry loops avoid O(|entries|*|E|) rebuilds."""
    outgoing: dict[str, list[dict]] = defaultdict(list)
    incoming: dict[str, list[dict]] = defaultdict(list)
    for edge in links["edges"]:
        if profile is not None and edge.get("profile") not in (None, profile):
            continue
        outgoing[edge["from"]].append(edge)
        incoming[edge["to"]].append(edge)
    return outgoing, incoming


def trace(links: dict, start: str, direction: str, boundary: list[str] | None = None,
          max_edges: int = MAX_EDGES, profile: str | None = None,
          *, index: tuple[dict, dict] | None = None) -> dict:
    """Follow links from a node, each once, until nothing is left, a boundary or the budget stops it.

    `from` follows what the node causes: calls, activations, writes and the readers of
    what was written. `to` follows where the node's data comes from: the stores it
    reads, their writers and what those call. `through` lists the entry points whose
    `from` flow contains the node. With `profile`, only edges active in that profile
    (`profile` None or equal to `profile`) are followed.
    """
    outgoing, incoming = index if index is not None else trace_index(links, profile=profile)
    if direction == "through":
        hits, incomplete = [], []
        proven = {entry["symbol"] for entry in links["entries"] if not edge_view.uncertainty(entry)}
        for symbol in dict.fromkeys(entry["symbol"] for entry in links["entries"]):
            if symbol not in proven:
                incomplete.append({"entry": symbol, "reason": "unproved entry binding"})
                continue
            flow = _bfs_trace(links, symbol, "from", boundary, max_edges, outgoing, incoming)
            if start in flow["nodes"]:
                hits.append(symbol)
            if not flow["complete"]:
                incomplete.append({"entry": symbol, "reason": flow["stopped"] or (
                    "boundary" if flow["outside_boundary"] else "gap")})
        return {"schema": FLOW_SCHEMA, "start": start, "direction": "through",
                "entries": hits, "incomplete_entries": incomplete,
                "stopped": None if links["entries"] else "no_entries",
                "complete": bool(links["entries"]) and not incomplete}
    return _bfs_trace(links, start, direction, boundary, max_edges, outgoing, incoming, profile)


def _trace_steps(direction, outgoing, incoming, node):
    """The links a trace in `direction` follows from `node`, each with the node it leads to."""
    if direction == "from":
        return [(edge, edge["to"]) for edge in outgoing[node] if edge["type"] in ("chiama", "attiva", "scrive", "legge", "usa")]
    out = [(edge, edge["to"]) for edge in outgoing[node] if edge["type"] in ("chiama", "scrive", "usa")]
    out += [(edge, edge["from"]) for edge in incoming[node] if edge["type"] in ("legge", "scrive")]
    return out


def _terminal(direction, edge, nxt):
    """Whether reaching `nxt` by `edge` ends this path: a store reader for `from`, a written store for `to`."""
    return edge["type"] == "legge" if direction == "from" else edge["type"] == "scrive" and nxt == edge["to"]


def _inside(boundary, node):
    return "::" not in node or _under(node.split("::", 1)[0], boundary)


def open_links(links):
    """What a path meets and cannot cross: the gaps of the links, then the calls the static analysis leaves open. The
    calls have a list of their own because a project has one for each call of a contract, too many for its gaps."""
    return [*links["gaps"], *links.get("undecided", ())]


def _reached_gaps(links, seen):
    """The gaps of the reached symbols, and those with no symbol whose site is in a reached file."""
    files = {node.split("::", 1)[0] for node in seen if "::" in node}
    return files, [gap for gap in open_links(links) if gap.get("symbol") in seen or (
        not gap.get("symbol") and gap.get("site", "").rsplit(":", 1)[0] in files)]


def _bfs_trace(links, start, direction, boundary, max_edges, outgoing, incoming, profile=None):
    """Breadth-first search (BFS) from `start` with per-edge pruning and an edge budget.

    An uncertain edge is a barrier, a store read or write ends its path, an edge outside
    the boundary is listed and not followed, and `max_edges` stops the search.
    """
    def steps(node):
        return _trace_steps(direction, outgoing, incoming, node)

    def inside(node):
        return _inside(boundary, node)

    seen, followed, outside, barriers, queue = {start}, [], [], [], deque([start])
    scheduled, emitted = {start}, set()
    stopped_at = None
    while queue:
        node = queue.popleft()
        for edge, nxt in steps(node):
            if not inside(nxt):
                outside.append((node, edge))
                continue
            reason = edge_view.uncertainty(edge)
            if id(edge) not in emitted:
                if len(followed) >= max_edges:
                    stopped_at = edge
                    break
                emitted.add(id(edge))
                followed.append(edge)
                if reason:
                    barriers.append({**edge, "symbol": node, "reason": reason})
            if reason:
                continue
            seen.add(nxt)
            # A store reader or a side-effect store ends this path. A later call to the same
            # node can still expand it, independent of the order in which the paths arrived.
            if not _terminal(direction, edge, nxt) and nxt not in scheduled:
                scheduled.add(nxt)
                queue.append(nxt)
        if stopped_at is not None:
            break
    files, gaps = _reached_gaps(links, seen)
    from daodan.core import address_bindings
    addresses = list(address_bindings.reached(links.get("addresses", ()), seen, followed, profile))
    return {"schema": FLOW_SCHEMA, "start": start, "direction": direction,
            **({"addresses": addresses} if addresses else {}),
            "nodes": sorted(seen), "edges": followed, "outside_boundary": outside, "gaps": gaps + barriers,
            "stopped": "budget" if stopped_at is not None else None,
            **({"stopped_at": stopped_at} if stopped_at is not None else {}),
            "complete": stopped_at is None and not (outside or gaps or barriers),
            "files": sorted(files)}


def investigate(links: dict, start: str, direction: str = "from", boundary: list[str] | None = None,
                max_edges: int = MAX_EDGES, profile: str | None = None) -> dict:
    """The subgraph an investigation reads from `start`, uncertain alternatives included
    (`docs/specs/proposed/uncertain-paths.md`).

    The links are those `trace` follows in `direction`, plus the ones it stops at: a link with a
    conflict (`edge_view.uncertainty`), even when a run saw one destination, and each candidate of a
    gap with `candidates` (a route several handlers meet, a call the static analysis leaves open).
    Crossing either costs 1, any other link 0; a gap with no candidate still ends its branch. Each
    link gets the least total cost of a path from `start` that reaches it (Dijkstra with costs 0 and
    1, `graph_algorithms.least_cost`, the totals of a 0-1 BFS) and `max_edges` keeps the cheapest:
    alternatives that lead to the same node stay. Every returned link carries `uncertain_steps`; an uncertain one also `uncertain`
    (its reason) and a candidate `candidate: true`. `cut` counts the links left out by the budget.
    The count orders the search and proves nothing: the result has its own schema and no `complete`,
    and `trace` is unchanged. Only what `start` reaches is priced; the budget then cuts the result.
    """
    outgoing, incoming = defaultdict(list), defaultdict(list)
    for edge in links["edges"]:
        if profile is not None and edge.get("profile") not in (None, profile):
            continue
        outgoing[edge["from"]].append(edge)
        incoming[edge["to"]].append(edge)
    offered = set()  # a static and an observed gap can name the same candidates of one call
    for gap in open_links(links):
        if not gap.get("symbol") or profile is not None and gap.get("profile") not in (None, profile):
            continue
        for candidate in gap.get("candidates") or ():
            if (key := (gap["symbol"], gap.get("site"), candidate)) not in offered:
                offered.add(key)
                outgoing[gap["symbol"]].append({
                    "from": gap["symbol"], "to": candidate, "type": "chiama", "site": gap.get("site"),
                    **{key: gap[key] for key in ("origin", "confidence", "resolver", "profile") if key in gap},
                    "candidate": True, "uncertain": gap.get("reason") or "several candidates"})

    def doubt(edge):
        return edge["uncertain"] if edge.get("candidate") else edge_view.uncertainty(edge)

    # A state is a node and whether it is expanded: a path that ends at a store reaches the node
    # without its own links, as in `_bfs_trace`.
    def moves(state):
        node, expanded = state
        if not expanded:
            return []
        return [(edge, (nxt, not _terminal(direction, edge, nxt)))
                for edge, nxt in _trace_steps(direction, outgoing, incoming, node) if _inside(boundary, nxt)]

    # Only the part of the graph `start` reaches is priced.
    reached = graph_algorithms.reachable([(start, True)], lambda state: [nxt for _, nxt in moves(state)])
    priced = [(state, nxt, 1 if doubt(edge) else 0) for state in reached for edge, nxt in moves(state)]
    totals = graph_algorithms.least_cost([(start, True)], priced)
    outside = []  # (source node, link), kept only for a node the budget keeps

    ranked, found = {}, 0  # `found` keeps the order of discovery among links of equal cost
    for (node, expanded), total in totals.items():
        if not expanded:
            continue
        for edge, nxt in _trace_steps(direction, outgoing, incoming, node):
            if not _inside(boundary, nxt):
                outside.append((node, edge))
                continue
            cost = total + (1 if doubt(edge) else 0)
            if id(edge) not in ranked or cost < ranked[id(edge)][0]:
                ranked[id(edge)] = (cost, found, node, edge, nxt)
                found += 1
    order = sorted(ranked.values(), key=lambda item: item[:2])
    kept = order[:max_edges]
    seen = {start} | {node for _, _, node, _, _ in kept} | {nxt for *_, nxt in kept}
    edges = []
    for cost, _, node, edge, _ in kept:
        reason = doubt(edge)
        edges.append({**edge, "uncertain_steps": cost, **({"uncertain": reason, "symbol": node} if reason else {})})
    files, gaps = _reached_gaps(links, seen)
    return {"schema": INVESTIGATION_SCHEMA, "start": start, "direction": direction,
            "nodes": sorted(seen), "edges": edges, "outside_boundary": [edge for node, edge in outside if node in seen],
            "gaps": gaps,
            "stopped": "budget" if len(order) > max_edges else None,
            **({"cut": len(order) - max_edges, "stopped_at": order[max_edges][3]} if len(order) > max_edges else {}),
            "files": sorted(files)}


# ---------------------------------------------------------------- levels

LEVELS = ("codice", "moduli", "dati", "persone")
RENAMED = {"fisico": "codice", "logico": "moduli", "ux": "persone"}  # old names, refused with their new names (`T2.D.2`)


def level_name(level: str) -> str:
    """A flow's level as LEVELS names it; an old name (`RENAMED`) is refused, naming its new one."""
    if level in RENAMED:
        raise ValueError(f"{level!r} ora si chiama {RENAMED[level]!r}: level must be one of {', '.join(LEVELS)}")
    if level not in LEVELS:
        raise ValueError(f"level must be one of {', '.join(LEVELS)}")
    return level


def _file_modules_from(manifest: Path, module_graph=None) -> dict[str, str]:
    """The module each file belongs to, reusing `module_graph` when already ensured."""
    from daodan.core import modules
    try:
        ensured = module_graph if module_graph is not None else modules.ensure_graph(manifest)
        graph = json.loads(Path(ensured["graph"]).read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError):
        return {}
    out: dict[str, tuple[int, str]] = {}
    for module in graph.get("modules", []):
        files = [] if module.get("kind") == "source-tree" else module.get("files") or []
        for file in files:
            if file not in out or len(files) < out[file][0]:
                out[file] = (len(files), module["name"])
    return {file: name for file, (_size, name) in out.items()}


def file_modules(manifest: Path) -> dict[str, str]:
    """The module each file belongs to: the smallest module of the module graph that holds it. The implicit
    `source-tree` holds the code no module holds: a file only there belongs to no module."""
    return _file_modules_from(manifest)


def at_level(flow: dict, level: str, modules_of: dict[str, str]) -> dict:
    """One flow seen at a level (`level_name`); the flow itself does not change.

    `codice` is the flow's symbols as they are; `moduli` is the same nature, code, at the depth of a module: it
    contracts the symbols of one module into a node and keeps a symbol with no module as it is; `dati` keeps the
    store accesses; `persone` keeps the user actions and who shows the data. Every contracted link counts the links
    it stands for.
    """
    level = level_name(level)
    if level == "codice":
        return flow
    edges = flow["edges"]
    if level == "dati":
        edges = [edge for edge in edges if edge["type"] in ("scrive", "legge")]
    elif level == "persone":
        edges = [edge for edge in edges if edge["type"] in ("attiva", "legge")]

    def seen_as(node: str) -> str:
        if level != "moduli" or "::" not in node:
            return node
        module = modules_of.get(node.split("::", 1)[0])
        return f"module:{module}" if module else node

    merged: dict[tuple, dict] = {}
    for edge in edges:
        source, target = seen_as(edge["from"]), seen_as(edge["to"])
        if source == target:
            continue
        key = (source, target, edge["type"], edge.get("origin"), edge.get("confidence"),
               edge.get("resolver"), bool(edge.get("conflict")), edge.get("profile"))
        kept = merged.setdefault(key, {**edge, "from": source, "to": target, "links": 0})
        kept["links"] += 1
    reached = {seen_as(node) for node in flow["nodes"]}
    nodes = sorted({seen_as(flow["start"])}
                   | {node for edge in merged.values() for node in (edge["from"], edge["to"]) if node in reached})
    return {**flow, "level": level, "nodes": nodes, "edges": list(merged.values())}


# ---------------------------------------------------------------- flow cards

CARD_TYPES = ("dati", "ux", "servizio", "dispositivo", "misto")
# A card is prose a model writes; its `file:line` citations have no grammar.
_CITATION = re.compile(r"([\w.@-][\w./@\[\]+-]*\.[A-Za-z0-9]+):(\d+)")


def check_card(card, flow: dict) -> dict:
    """A flow card a model wrote, refused unless every line cites a step of the flow.

    `card` is `{name, type, text}`; each nonempty line of `text` cites at least one
    `file:line` that is the site of a link of the flow, so nothing outside the flow's
    list enters the card.
    """
    if not isinstance(card, dict) or set(card) != {"name", "type", "text"}:
        raise ValueError("card is {name, type, text}")
    if not isinstance(card["name"], str) or not 0 < len(card["name"].strip()) <= 200:
        raise ValueError("card name is text of at most 200 characters")
    if card["type"] not in CARD_TYPES:
        raise ValueError("card type is one of " + ", ".join(CARD_TYPES))
    if not isinstance(card["text"], str) or not 0 < len(card["text"]) <= 8000:
        raise ValueError("card text is text of at most 8000 characters")
    sites = {edge["site"] for edge in flow["edges"]}
    for number, line in enumerate(card["text"].splitlines(), 1):
        if not line.strip():
            continue
        cited = {f"{path}:{row}" for path, row in _CITATION.findall(line)}
        if not cited & sites:
            raise ValueError(f"card line {number} cites no step of the flow: {line.strip()[:120]}")
    return card


def card_files(flow: dict) -> list[str]:
    return sorted({node.split("::", 1)[0] for node in flow["nodes"] if "::" in node}
                  | {edge["site"].rsplit(":", 1)[0] for edge in flow["edges"]})


# ---------------------------------------------------------------- units

def units(links: dict, sizes: dict[str, int], perimeter: list[str], limit: int, share: int | None = None) -> dict:
    """The perimeter's files in units of at most `limit` bytes, following the flows.

    Each entry point's flow gives its files in the order the flow meets them. The
    writers and readers of one store key form a block that is never split while it
    fits the limit. A file shared by two flows goes in both units; files no flow
    touches follow by path, as `pack()` does. Every perimeter file is assigned.

    With `share`, a file is a member of at most that many units: in the others it
    is `context`, a file to consult and not to judge.
    """
    named = set(perimeter)
    folders = tuple(p.rstrip("/") + "/" for p in named if p not in sizes)  # an inventoried path is a file, not a folder

    def inside(file):  # a set and one prefix test: a review's perimeter can name every file
        return "." in named or file in named or file.startswith(folders)

    files_of = lambda symbols: [s.split("::", 1)[0] for s in symbols if "::" in s]  # noqa: E731
    blocks_of: dict[str, list[str]] = {}
    for key, store in links["stores"].items():
        block = list(dict.fromkeys(f for f in files_of(store["writes"] + store["reads"]) if inside(f)))
        for file in block:
            blocks_of.setdefault(file, block)
    out, cuts = [], []
    adj = trace_index(links)
    for entry in links["entries"]:
        flow = trace(links, entry["symbol"], "from", index=adj)
        blocks, placed = [], set()
        for node in [flow["start"]] + [edge["to"] for edge in flow["edges"]]:
            for file in files_of([node]):
                block = [item for item in blocks_of.get(file, [file]) if inside(item) and item not in placed]
                if block:
                    blocks.append(block)
                    placed.update(block)
        groups = _pack_blocks(blocks, sizes, limit)
        if len(groups) > 1:
            for edge in flow["edges"]:
                ends = files_of([edge["from"], edge["to"]])
                if len(ends) == 2 and not any(set(ends) <= set(g) for g in groups):
                    cuts.append({"entry": entry["symbol"], "edge": [edge["from"], edge["to"]], "type": edge["type"],
                                 "files": ends})
        out.extend({"files": group, "entries": [entry["symbol"]]} for group in groups)
    out = _merge_units(out, sizes, limit)
    if share:
        # The units that hold most of a shared file's flows keep it; the others consult it.
        members = defaultdict(int)
        for unit in out:
            kept_files = []
            for file in unit["files"]:
                if members[file] < share:
                    members[file] += 1
                    kept_files.append(file)
                else:
                    unit.setdefault("context", []).append(file)
            unit["files"] = kept_files
        out = _merge_units([unit for unit in out if unit["files"]], sizes, limit)
    assigned = {file for unit in out for file in unit["files"]}
    rest = sorted(f for f in sizes if inside(f) and f not in assigned)
    for group in _pack_blocks([[f] for f in rest], sizes, limit):
        out.append({"files": group, "entries": []})
    # A link is cut only when no unit holds both its ends, as members or as context.
    membership = defaultdict(set)
    for index, unit in enumerate(out):
        for file in (*unit["files"], *unit.get("context", ())):
            membership[file].add(index)
    cuts = [{key: value for key, value in cut.items() if key != "files"} for cut in cuts
            if all(file in membership for file in cut["files"])
            and membership[cut["files"][0]].isdisjoint(membership[cut["files"][1]])]
    # A store has no file of its own. Count the split between its writers and readers
    # against the final units, including stores for which no entry point was found.
    for key, store in sorted(links["stores"].items()):
        writers = set(files_of(store["writes"])) & membership.keys()
        readers = set(files_of(store["reads"])) & membership.keys()
        for writer in sorted(writers):
            separate = sorted(reader for reader in readers if membership[writer].isdisjoint(membership[reader]))
            if separate:
                cuts.append({"type": "store", "store": key, "writer_file": writer, "reader_files": separate})
    counts = defaultdict(int)
    for unit in out:
        unit["bytes"] = sum(sizes.get(file, 0) for file in unit["files"])
        if unit.get("context"):
            unit["context_bytes"] = sum(sizes.get(file, 0) for file in unit["context"])
        for file in unit["files"]:
            counts[file] += 1
    distinct = sorted(f for f in sizes if inside(f))
    oversized = [{"file": file, "bytes": sizes[file], "limit": limit} for file in distinct if sizes[file] > limit]
    return {"units": out, "cuts": cuts, "oversized": oversized, "files": len(distinct),
            "assigned": sum(1 for f in distinct if counts[f]), "in_several_units": sum(1 for f in distinct if counts[f] > 1)}


def _merge_units(found: list[dict], sizes: dict[str, int], limit: int) -> list[dict]:
    """Units that share files, or that fit together, become one: fewer units, fewer repeated files."""
    weight = lambda files: sum(sizes.get(file, 0) for file in files)  # noqa: E731
    kept: list[dict] = []
    for unit in sorted(found, key=lambda u: (-weight(u["files"]), u["entries"], u["files"])):
        room = [(weight(set(unit["files"]) & set(k["files"])), weight(k["files"]), -index, k)
                for index, k in enumerate(kept) if weight(set(unit["files"]) | set(k["files"])) <= limit]
        if not room:
            kept.append({key: list(value) for key, value in unit.items()})
            continue
        holder = max(room, key=lambda item: item[:3])[3]
        for key in ("files", "entries", "context"):
            added = [item for item in unit.get(key, []) if item not in holder.get(key, [])]
            if added:
                holder.setdefault(key, []).extend(added)
        if "context" in holder:
            holder["context"] = [file for file in holder["context"] if file not in holder["files"]]
    return kept


def _pack_blocks(blocks: list[list[str]], sizes: dict[str, int], limit: int) -> list[list[str]]:
    """Blocks in order, a new group when the next block would pass the limit; a block larger
    than the limit is split by file, and a file larger than the limit stands alone."""
    groups, size = [], 0
    for block in blocks:
        weight = sum(sizes.get(f, 0) for f in block)
        if weight > limit:
            for file in block:
                if groups and size + sizes.get(file, 0) <= limit:
                    groups[-1].append(file)
                    size += sizes.get(file, 0)
                else:
                    groups.append([file])
                    size = sizes.get(file, 0)
            continue
        if groups and size + weight <= limit:
            groups[-1].extend(block)
            size += weight
        else:
            groups.append(list(block))
            size = weight
    return groups


def file_sizes(manifest: Path) -> dict[str, int]:
    with open_snapshot(manifest) as store:
        return {rel: int(entry.get("size") or 0) for rel, entry in snapshot.file_headers(store).items()}


# ---------------------------------------------------------------- cli

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("links", "trace", "units", "candidates", "shapes", "paths", "wrappers"):
        command = sub.add_parser(name)
        command.add_argument("manifest", type=Path)
        command.add_argument("--rules", type=Path, help="default: the rules recorded beside this snapshot")
        if name in ("candidates", "shapes", "paths"):
            command.add_argument("--offset", type=int, default=0)
            command.add_argument("--limit", type=int, default=20)
    paths = sub.choices["paths"].add_mutually_exclusive_group()
    paths.add_argument("--id", help="read the numbered evidence of this card")
    paths.add_argument("--decision", type=Path, help="record a JSON path decision for this run")
    paths.add_argument("--about", help="reopen a named flow from the saved map")
    paths.add_argument("--next", action="store_true", help="read the next entry to review")
    paths.add_argument("--effects", action="store_true", help="list writes without a proven path from any entry")
    sub.choices["units"].add_argument("--perimeter", action="append", required=True)
    sub.choices["units"].add_argument("--limit", type=int, default=120_000)
    sub.choices["units"].add_argument("--share", type=int, default=None,
                                      help="a file is a member of at most this many units, context in the others")
    trace_parser = sub.choices["trace"]
    group = trace_parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--from", dest="start_from")
    group.add_argument("--to", dest="start_to")
    group.add_argument("--through", dest="start_through")
    trace_parser.add_argument("--boundary", action="append", default=None)
    trace_parser.add_argument("--level", choices=LEVELS, default="codice")
    args = parser.parse_args(argv)
    manifest = args.manifest.resolve()
    from daodan.core.run_store import store_of
    root = store_of(manifest)
    delegated = args.command == "paths" and (args.decision or args.about)
    if root is not None and not delegated:
        from daodan.core import confinement
        from daodan.core import flow_paths
        with confinement.project_lock(snapshot.store_project(root)):
            flow_paths.recover(manifest)
            return _cli_query(args, manifest, parser)
    return _cli_query(args, manifest, parser)


def _cli_query(args, manifest, parser):
    if gate := snapshot.query_gate(manifest):
        print(json.dumps(gate))
        return 1
    if args.command in ("candidates", "shapes", "paths") and (args.offset < 0 or not 1 <= args.limit <= 1000):
        parser.error("offset must be nonnegative and limit between 1 and 1000")
    recorded = manifest.with_name("flow-rules.json")
    rules = load_rules(args.rules) if args.rules else load_rules(recorded) if recorded.is_file() else []
    if args.command == "wrappers":
        from daodan.core import http_wrappers
        print(json.dumps(http_wrappers.wrappers(manifest, rules), indent=2, ensure_ascii=False))
        return 0
    if args.command in ("candidates", "shapes", "paths"):
        from daodan.core import entries
        from daodan.core import flow_questions
        from daodan.core import system_brief
        from daodan.core import flow_paths
        if args.command == "candidates":
            result = system_brief.candidate_page(entries.cached_syntax(manifest), manifest.parent.parent.name,
                                                 args.offset, args.limit)
        elif args.command == "shapes":
            result, _ = flow_questions.page(manifest, rules, args.offset, args.limit)
        elif args.decision or args.about:
            from daodan.core import confinement, system_map, technologies
            from daodan.core.run_store import store_of
            root = store_of(manifest)
            if root is None or manifest.name not in {"manifest.sqlite", "manifest.json"}:
                parser.error("--decision and --about need a manifest from a Daodan run")
            project = snapshot.store_project(root)
            run = manifest.parent.parent.name
            with confinement.project_lock(project):
                if manifest.with_name(flow_paths.PENDING).is_file():
                    flow_paths.recover(manifest)
                stored = json.loads(recorded.read_text(encoding="utf-8")) if recorded.is_file() else {}
                if stored and (stored.get("schema") != RULES_SCHEMA or not isinstance(stored.get("rules"), list)):
                    raise ValueError("unrecognized flow rules schema")
                saved_rules = recorded_rules(stored) if stored else []
                technologies.ensure(manifest)
                if args.decision:
                    decision = json.loads(args.decision.read_text(encoding="utf-8"))
                    rule_update = None
                    if args.rules:
                        proposed = supplied(stored, rules)
                        saved_rules = recorded_rules(proposed)
                        if proposed != stored:
                            rule_update = proposed
                    result = {"status": "ok", "run_id": run,
                              **flow_paths.record(manifest, saved_rules, decision, rule_update=rule_update)}
                else:
                    if args.rules:
                        parser.error("--about uses the rules saved with this run")
                    system = system_map.load(manifest, saved_rules)
                    if system is None:
                        result = {"status": "no_map", "run_id": run,
                                  "reason": "no system map is recorded: propose one with map"}
                    else:
                        result = {"status": "ok", "run_id": run, **system_map.about(system, args.about)}
        elif args.next:
            result = flow_paths.next_question(manifest, rules)
        elif args.effects:
            result = flow_paths.orphan_effects(manifest, rules, args.offset, args.limit)
        else:
            result = flow_paths.page(manifest, rules, args.offset, args.limit, card_id=args.id)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return int(result.get("status") == "refused")
    links = cached_links(manifest, rules)
    if args.command == "links":
        print(json.dumps(links, indent=2, sort_keys=True))
        return 0
    if args.command == "units":
        result = units(links, file_sizes(args.manifest.resolve()), args.perimeter, args.limit, args.share)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    start, direction = next((value, name) for value, name in ((args.start_from, "from"), (args.start_to, "to"),
                                                                (args.start_through, "through")) if value)
    flow = trace(links, start, direction, args.boundary)
    if direction != "through":
        level = level_name(args.level)
        flow = at_level(flow, level, file_modules(args.manifest.resolve()) if level == "moduli" else {})
    print(json.dumps(flow, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
