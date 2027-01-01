"""scip-java for Kotlin: how it runs, and what its index leaves to the reader.

`index` runs scip-java's Gradle build in a container (`indexers.jvm`; see "How it runs" below). The indexer
writes `is_implementation` on the overriding member, pointing to the member it overrides; the aggregator adds
the reverse one on the overridden member (`is_implementation` and `is_reference`, ScipAggregator.java), which
`forward_only` drops so the shared reader sees one direction.

- a property reference is written as the property plus its getter (and setter) at the same range, a
  companion member through its class symbol, an extension function as its own symbol: no hop is needed;
- the overload number `(+N)` follows source order for a declaration with source and compiled member order
  for one on another task's classpath, so a reference across compile tasks to an overloaded project function,
  and an override relation across tasks, can name the wrong overload: `refine` marks those edges uncertain
  with every overload of the name in the target class as candidates. After scip-java, in the same container,
  one standalone session of the Kotlin Analysis API (`KotlinAsk.kt`, one module per compile task) answers in
  one batch the references and overrides of those names across modules (`ASK`); `refine` settles each marked
  edge the answer at its site names one candidate of (`code_graph.build`, `settled`); another answer, or
  none, leaves it uncertain;
- calls the index never writes (`x[k]`, `x[k] = v`, the `for` iterator, `by` delegates, `componentN`) are
  found with tree-sitter and become holes of class `implicit-operator`;
- the package placeholder `. .` names both project symbols (the test tasks) and every Kotlin builtin or stdlib
  symbol: `classify` keeps it a project symbol only under a package path where the index defines `. .`
  symbols, else an external with manager `unknown` and the Kotlin package path; a namespace symbol (`package`
  and `import` lines, never defined) is a namespace.

Container runs receive the memory and CPU budget `preparation.resources(preparation.jvm, ...)` grants (`jvm.run`,
with HotSpot `-XX:MaxRAMPercentage=80.0 -XX:+UseContainerSupport`, `-XX:ActiveProcessorCount=$DAODAN_CPUS` and
`-Dorg.gradle.workers.max=$DAODAN_CPUS`); `KotlinAsk` scales its compiler and session `-Xmx` from that container
memory budget (`_ask_run`). Past its heap a JVM exits with `OutOfMemoryError` (`analysis_failed` / `failed`); past
the container's cgroup limit the kernel kills it (`memory_limit_reached`).
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

from daodan.core.analysis_services import IndexResult

from daodan.core import code_graph
from daodan.core.languages._treesitter import nodes_of_types
from daodan.core.engine_tools import KOTLIN_ANALYSIS, KOTLIN_COMPILER, KOTLIN_OPT_INS, KOTLIN_RUNTIME
from daodan.core.indexers.jvm import VERSION as INDEX_VERSION
from daodan.core.preparation.jvm import RESTORES

OVERLOAD = re.compile(r"^(.*[#/])([^#/().]+|`[^`]+`)\((?:\+\d+)?\)\.$")  # owner, name of a method symbol
OPERATORS = {"indexed read": "get", "indexed assignment": "set", "for loop": "iterator",
             "property delegate": "getValue", "destructuring entry": "componentN"}


def hops(index) -> dict:
    """None: the index states its aliases at the reference itself (see the module docstring)."""
    return {}


def _package_path(descriptors: str) -> str:
    return "/".join(name for name, kind in code_graph.descriptors(descriptors) if kind == "namespace")


def classify(index):
    """The classification of a symbol key for the shared traversal (see the module docstring)."""
    own = {_package_path(parts[4]) for parts in map(code_graph.split_symbol, map(code_graph._global, index.defs))
           if parts and parts[2] == "."}

    def classified(key: str):
        if key.endswith("/"):
            return "namespace"
        parts = code_graph.split_symbol(code_graph._global(key))
        if parts is None or parts[2] != "." or key in index.defs:
            return None
        path = _package_path(parts[4])
        return "project" if path in own else {"manager": "unknown", "package": path, "version": "unknown"}
    return classified


# Compile tasks, from the sources each KotlinCompile task listed for the indexer.

def tasks(configs) -> dict[str, str]:
    """Checkout-relative path -> the compile task whose dump lists it; `configs` the dumps' folders, each with
    the folder of the build it came from. Two builds are two compilations: a task is named with its build."""
    out = {}
    for folder, build in configs or ():
        for config in sorted(Path(folder).glob("*.txt")) if Path(folder).is_dir() else ():
            rows = config.read_text(encoding="utf-8").splitlines()
            root = next((row.split(" ", 1)[1] for row in rows if row.startswith("sourceroot ")), "")
            task = f"{build}/{config.stem}" if build else config.stem
            for row in rows:
                if row.startswith("source ") and root and row.split(" ", 1)[1].startswith(root):
                    rel = Path(row.split(" ", 1)[1]).relative_to(root).as_posix()
                    out[f"{build}/{rel}" if build else rel] = task
    return out


def missing(index, rels: list[str], compiled: dict[str, str] | None = None) -> dict:
    """Why a Kotlin file has no document: no compile task the indexer reads lists it."""
    reasons = {}
    for rel in rels:
        if compiled and rel in compiled:
            continue
        if rel.endswith(".kts"):
            reasons[rel] = "Gradle script: no KotlinCompile task compiles it"
        elif build_logic(rel):
            reasons[rel] = "buildSrc: compiled by its own build, where scip-java's tasks do not run"
        else:
            reasons[rel] = "no Kotlin compile task of the build lists it"
    return reasons


# Edges and holes only this engine's reader can judge.

def _overloads(index) -> dict[tuple[str, str], list[str]]:
    groups = collections.defaultdict(list)
    for key in index.defs:
        match = OVERLOAD.match(key) if "#local " not in key and not key.startswith("local ") else None
        if match:
            groups[match.groups()].append(key)
    return {name: sorted(keys) for name, keys in groups.items() if len(keys) > 1}


def _compiled_by(compiled: dict, rel: str) -> str | None:
    """The compile task of a file. A Kotlin file no dump lists is a task of its own: scip-java indexes the files of
    its dumps, so its dump did not come back (`finish`), and nothing shows that another file is compiled with it."""
    return compiled.get(rel) or (rel if rel.endswith(".kt") else None)


def _task(index, compiled: dict, key: str) -> str | None:
    places = index.defs.get(key)
    return _compiled_by(compiled, places[0][0]) if places else None


# The nodes an implicit call is written at.
IMPLICIT = ("indexing_suffix", "for_statement", "property_delegate", "multi_variable_declaration")


def _implicit(index) -> list[dict]:
    """Implicit calls the index holds no occurrence for where they are written."""
    holes = []
    for rel in sorted(index.documents):
        if not rel.endswith(".kt"):
            continue
        tree = index.tree(rel, "kotlin")
        if tree is None:
            continue
        for node in nodes_of_types("kotlin", tree.root_node, IMPLICIT):
            places = []
            if node.type == "indexing_suffix":
                parent = node.parent
                role = ("indexed assignment" if parent is not None and parent.type == "directly_assignable_expression"
                        else "indexed read")
                places.append((role, node, OPERATORS[role]))
            elif node.type == "for_statement":
                token = next((child for child in node.children if child.type == "in"), None)
                if token is not None:
                    places.append(("for loop", token, "iterator"))
            elif node.type == "property_delegate":
                places.append(("property delegate", node, "getValue"))
            elif node.type == "multi_variable_declaration":
                entries = [child for child in node.children if child.type == "variable_declaration"]
                places += [("destructuring entry", entry, f"component{number}")
                           for number, entry in enumerate(entries, 1)]
            for role, place, name in places:
                line = place.start_point[0] + 1
                native = index.from_bytes(rel, line, place.start_point[1])
                written = [item for item in index.at.get((rel, line, native), ())
                           if not item.definition and "#local " not in item.key]
                if not written:
                    holes.append({"site": f"{rel}:{line}", "name": name, "kind": "call", "class": "implicit-operator",
                                  "reason": role})
    return holes


def answers(found) -> dict:
    """The Analysis API's answers each build's run brought back (`[[file, build]]`, `ASK`), checkout-relative:
    `refs` `(file, line) -> {column: {(file, line)}}`, the declarations a reference reaches; `overridden`
    `(file, line) -> {(file, line)}`, the declarations an override overrides."""
    refs, overridden = collections.defaultdict(lambda: collections.defaultdict(set)), collections.defaultdict(set)
    for path, build in found or ():
        prefix = f"{build}/" if build else ""
        for row in Path(path).read_text(encoding="utf-8").splitlines():
            item = json.loads(row)
            places = {(prefix + target["file"], target["line"]) for target in item["targets"]}
            if item["kind"] == "ref":
                refs[(prefix + item["file"], item["line"])][item["column"]] |= places
            elif item["kind"] == "overridden":
                overridden[(prefix + item["file"], item["line"])] |= places
    return {"refs": refs, "overridden": overridden}


def _place(index, key: str):
    places = index.defs.get(key)
    return (places[0][0], places[0][1].line) if places else None


def _settle(index, graph: dict, asked: dict) -> None:
    """Each edge `refine` marked that the answer at its site settles on one candidate: `settled` names it. The
    answer at the occurrence's column, else the line's only one; through an implementation, the candidate that
    overrides the declaration the reference reaches."""
    for edge in graph["edges"]:
        doubt = edge.get("uncertain")
        if not doubt or doubt["reason"] not in ("overload-across-tasks", "override-across-tasks"):
            continue
        rel, line = edge["site"].rsplit(":", 1)
        at = asked["refs"].get((rel, int(line)), {})
        columns = {item.start for item in index.documents.get(rel, ())
                   if item.line == int(line) and item.key == edge["symbol"] and not item.definition}
        chosen = set().union(*(at[column] for column in columns if column in at)) or (
            next(iter(at.values())) if len(at) == 1 else set())
        if "implementation" in edge["chain"]:
            right = [key for key in doubt["candidates"] if chosen & asked["overridden"].get(_place(index, key), set())]
        else:
            right = [key for key in doubt["candidates"] if _place(index, key) in chosen]
        if len(right) == 1:
            edge["settled"] = right[0]


def refine(index, graph: dict, compiled: dict[str, str], asked: dict | None = None) -> None:
    """Mark the edges an overload number can make wrong, settle those the Analysis API's answers (`answers`)
    decide, and add the implicit-call holes."""
    overloads = _overloads(index)

    def candidates(key: str) -> list[str] | None:
        match = OVERLOAD.match(key)
        return overloads.get(match.groups()) if match else None

    for edge in graph["edges"]:
        symbol, target = edge["symbol"], edge["to"]
        site = _compiled_by(compiled, edge["site"].rsplit(":", 1)[0])
        if candidates(symbol) and site and _task(index, compiled, symbol) not in (None, site):
            edge["uncertain"] = {"reason": "overload-across-tasks", "candidates": candidates(target) or [target]}
        elif ("implementation" in edge["chain"] and (candidates(symbol) or candidates(target))
              and None not in (_task(index, compiled, target), _task(index, compiled, symbol))
              and _task(index, compiled, target) != _task(index, compiled, symbol)):
            edge["uncertain"] = {"reason": "override-across-tasks", "candidates": candidates(target) or [target]}
    if asked:
        _settle(index, graph, asked)
    graph["holes"] += _implicit(index)


# How it runs: `indexers.jvm`. scip-java's Gradle build in the preparation writes the index and, per KotlinCompile
# task, the sources and classpath its Kotlin Analysis API indexer read (`kotlin-configs/`); the execution copies
# those out. The index is read even when the build exits with an error, as long as scip-java wrote it.

# The analyzer this adapter is: the pass's entry, the languages it indexes, the unit kinds of the pre-map it takes
# its structure from, and whether its build runs only in a container (`indexers.analyzers`).
NAME, LANGUAGES, UNIT_KINDS, NEEDS_CONTAINER = "scip-kotlin", ("kotlin",), frozenset({"gradle-project", "maven-module"}), True
ADAPTER_FILES = ("indexers/jvm.py", "indexers/KotlinAsk.kt")
MODELS = ("gradle", "maven")  # the pre-map sources of UNIT_KINDS
MIN_FREE = 5 * 2**30  # the container's memory: 4,688 MB for all its processes on klaxon (13 November 2026)
# Under Maven scip-java indexes Java only: `jvm.MAVEN_KOTLIN` indexes the modules' Kotlin after its build, and the
# targetroot is aggregated again into the index. scip-java runs the build tool it is told (`jvm.tool_line`), else
# the folder's. A Gradle build that gives no index and states a Java under 17 is built once more with
# `jvm.RAISE_LEVELS`: its Java compile task loads scip-java's compiler plugin on JDK 17 or newer only.
PREPARE = r'''if [ "${DAODAN_TOOL:-}" = maven ] || { [ -z "${DAODAN_TOOL:-}" ] && [ -f pom.xml ] \
    && ! ls build.gradle build.gradle.kts settings.gradle settings.gradle.kts >/dev/null 2>&1; }; then
  scip_index
  maven_kotlin "$OUT/kotlin-configs" \
    && step aggregate "$SCIP_JAVA" aggregate --output "$OUT/index.scip" "$MAVEN_TARGETROOT"
else
  scip_index
  if [ ! -f "$OUT/index.scip" ] && [ -n "${DAODAN_RAISE:-}" ]; then  # `jvm.RAISE_LEVELS`
    raise_levels
    scip_index
  fi
fi
[ -f "$OUT/index.scip" ]
'''
# The Analysis API's session (see the module docstring), in the execution, behind the run's proxy: `KotlinAsk.kt` and the
# jars of the Analysis API and of the compiler come as inputs (`ask_inputs`), each pinned by sha256; the source is
# compiled there, never on the host, and run on the image's JDK 17 over the compile tasks the build dumped and the
# dependency caches the preparation filled. Its answers come back as `kotlin-answers.jsonl` (`answers`).
ASK = "/daodan/state/kotlin-ask"
SOURCE = Path(__file__).with_name("KotlinAsk.kt")
ASK_HEAP_MB = 3072  # 1,043 MB resident on klaxon with a 3 GB heap (https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/inference-audit, 14 November 2026)


def _ask_run(memory: int) -> str:
    """Scale KotlinAsk's compiler and session JVM heaps from the container's memory budget."""
    avail_mb = max(512, memory // 2**20)
    compile_mb = max(512, min(2048, avail_mb // 2))
    ask_mb = max(512, avail_mb * 3 // 4)
    return rf'''ask={ASK}
if [ -d "$OUT/kotlin-configs" ] && [ -f "$ask/KotlinAsk.kt" ]; then
  jar="${{TMPDIR:-/tmp}}/daodan-kotlin-ask.jar"
  step ask-compile /daodan/state/jdk/bin/java -Xmx{compile_mb}m -cp "$ask/compiler/*" \
    org.jetbrains.kotlin.cli.jvm.K2JVMCompiler "$ask/KotlinAsk.kt" \
    -classpath "$(ls -d "$ask"/runtime/*.jar | paste -sd: -)" -d "$jar" -jvm-target 17 -no-stdlib -no-reflect \
    -Xskip-prerelease-check {" ".join(f"-opt-in=org.jetbrains.kotlin.analysis.api.{name}" for name in KOTLIN_OPT_INS)} \
    < /dev/null \
  && step ask /daodan/state/jdk/bin/java -Xmx{ask_mb}m -Djava.awt.headless=true -cp "$jar:$ask/runtime/*" \
    daodan.KotlinAskKt "$OUT/kotlin-configs" --across "$OUT/kotlin-answers.jsonl" < /dev/null
fi
'''


def _execute(memory: int) -> str:
    return r'''if [ -d build/scip-targetroot/kotlin-configs ]; then
  step configs cp -r build/scip-targetroot/kotlin-configs "$OUT/kotlin-configs"
fi
''' + _ask_run(memory) + "exit 0\n"


ASK_RUN = _ask_run(MIN_FREE)
EXECUTE = _execute(MIN_FREE)


def ask_inputs() -> dict[str, Path]:
    """What the session needs in the container: its source, the compiler's jars and the Analysis API's, each
    downloaded once on the host and checked with its pinned sha256 (`jvm.maven_jars`)."""
    from daodan.core.indexers import jvm
    return {f"{ASK}/KotlinAsk.kt": SOURCE, **jvm.maven_jars(f"{ASK}/compiler", KOTLIN_COMPILER),
            **jvm.maven_jars(f"{ASK}/runtime", (KOTLIN_ANALYSIS, *KOTLIN_RUNTIME))}


def structure(record: dict) -> dict:
    """What `index` takes from the pre-map: the folder of each build with its tools, the JDKs it states and, for
    Maven, each module with the source folders Maven's own model gives it."""
    from daodan.core.indexers import jvm
    return {"roots": jvm.build_roots(record), "tools": jvm.build_tools(record), "toolchains": jvm.toolchains(record),
            "modules": jvm.modules(record), "other_builds": jvm.other_builds(record)}


READS = (".kt", ".kts")  # the stage hands `index` the checkout's Kotlin files
PROJECT_FILES = {"kotlin": tuple(f"*{suffix}" for suffix in READS),
                 **{tool: RESTORES[tool]["marks"] for tool in MODELS}}


def build_logic(rel: str) -> bool:
    """A file of the build's own Kotlin: a Gradle script, or buildSrc, the build of the build's logic."""
    return rel.endswith(".kts") or "buildSrc" in rel.split("/")[:-1]


def index(project_dir: Path, work_dir: Path, files: list[str] | None = None, *, roots, tools=None, toolchains=(),
          modules=(), other_builds=(), engine=None, memory: int = MIN_FREE, declared=None) -> IndexResult:
    """The forward-only index of each build in `roots` (the pre-map's build folders, built by their `tools`), each
    in a container of its own, its runs, the indexer's time and memory, `configs` (the compile tasks `refine`
    reads, with the build each came from) and `written` (the index as scip-java wrote it). The preparation also
    reaches the hosts the project declares (`declared`, `preparation.declared`). Without a container,
    `unavailable`; without an index, `failed`. When the Kotlin `files` are all the build's own (`build_logic`),
    which the pre-map reads through Gradle and no Kotlin compile task compiles, nothing is built: `unavailable`."""
    from daodan.core import preparation
    from daodan.core.indexers import jvm
    if files is not None and all(build_logic(rel) for rel in files):
        return jvm.unavailable(f"the build's own Kotlin only ({len(files)} Gradle scripts and buildSrc files): the "
                               "pre-map reads them through Gradle, and no Kotlin compile task compiles them",
                               "nothing to do: they are the build's definition, not the program's code")
    project_dir, work_dir = Path(project_dir).resolve(), Path(work_dir).resolve()
    work_dir.mkdir(parents=True, exist_ok=True)
    budget = preparation.resources(preparation.jvm, project=project_dir, least=memory)
    execute_script = _execute(budget["memory"])

    def one(folder: Path, work: Path, tool: str | None) -> dict:
        root = jvm.build_root(project_dir, folder)
        prepare = (jvm.modules_line(modules, root) + jvm.tool_line(tool)
                   + jvm.raise_line(toolchains, root, jvm.JDK, "all") + PREPARE)
        result, runs, out = jvm.run(folder, work, prepare, execute_script, memory=memory, engine=engine,
                                    toolchains=jvm.for_tool(toolchains, tool), hosts=(declared or {}).get("hosts", ()),
                                    checkout=project_dir, inputs=ask_inputs)
        part = finish(work, result, runs, out)
        for gap in part.get("gaps", ()):  # of this build, where the project has several
            gap["path"] = root or "."
        said = jvm.edited(runs, root) if part.get("indexes") else []
        return jvm.with_gaps(jvm.with_gaps(part, result), {"gaps": said})

    parts = jvm.builds(project_dir, work_dir, roots, one, tools)
    done = [(root, part) for root, part in parts if part.get("indexes")]
    return jvm.combined(parts, other_builds,
                        configs=[[part["configs"], root] for root, part in done if part.get("configs")],
                        written=[[part["written"], root] for root, part in done],
                        answers=[[part["answers"], root] for root, part in done if part.get("answers")])


# The execution's steps after the index came back, in their order, as a gap names them.
SESSION = {"configs": "the copy of the build's compile tasks", "ask-compile": "the Kotlin Analysis API's ask-compile",
           "ask": "the Kotlin Analysis API's ask"}


def finish(work_dir: Path, result: dict, runs: list[dict], out: Path) -> dict:
    """The contract from what came back into `out`: the index as scip-java wrote it (`scip-java-0.scip`), its
    forward-only copy (`index-forward.scip`), `kotlin-configs/` and the Analysis API's `kotlin-answers.jsonl`,
    placed in `work_dir`. The index is the preparation's: an execution cut at its time limit leaves it whole
    (`jvm.came_back`). A session that failed or did not end is a gap, and what its step did not finish is not read:
    the edges it would settle stay uncertain."""
    from daodan.core.indexers import jvm
    if result["state"] == "gap":
        return jvm.unavailable(result["cause"], result["remedy"])
    own = jvm.attempt(runs)
    written = jvm.place(out / "index.scip", Path(work_dir) / "scip-java-0.scip") if jvm.came_back(result, own) else None
    if written is None:
        return jvm.failed(result, runs)
    ended = {item["step"]: item.get("returncode") for item in own}  # None: begun and cut; absent: never begun
    # Maven's compile tasks come back with the index, Gradle's by a step that may be cut.
    configs = jvm.place(out / "kotlin-configs", Path(work_dir) / "kotlin-configs") \
        if ended.get("configs", 0) == 0 else None
    forward = Path(work_dir) / "index-forward.scip"
    run = next((run for run in reversed(own) if run["step"] == "index"), {})
    run.update(prefix="", index=str(forward), index_bytes=written.stat().st_size,
               reverse_relationships_dropped=forward_only(written, forward))
    # An index a failed step left is read, and the failure is said: what it did not compile is not in it.
    gaps = [{"kind": "build_failed", "detail": f"{item['step']} exited with code {item['returncode']}: "
             + " ".join((item.get("stderr_tail") or "").split())[-400:]}
            for item in own if item["step"] in ("index", "kotlin", "aggregate") and item.get("returncode")
            and (item["step"] != "index" or item is run)]  # the build as declared: `jvm.edited` says it
    session = [item for item in own if item["step"] in SESSION]
    lost = [{"kind": "analysis_failed", "detail": f"{SESSION[item['step']]} exited with code "
             f"{item['returncode']}, the edges across compile tasks stay uncertain: "
             + " ".join((item.get("stderr_tail") or "").split())[-400:]}
            for item in session if item.get("returncode")]
    stopped = jvm.cut(result)
    if not lost and (None in [item.get("returncode") for item in session] or stopped and "ask" not in ended):
        lost = [{"kind": "analysis_failed", "detail": "the Kotlin Analysis API's session did not end "
                 f"({stopped or 'the log does not say how'}; its last step: "
                 f"{session[-1]['step'] if session else 'none'}), the edges across compile tasks stay uncertain"}]
    gaps += lost
    asked = jvm.place(out / "kotlin-answers.jsonl", Path(work_dir) / "kotlin-answers.jsonl") \
        if ended.get("ask") == 0 else None
    return {"indexes": [[str(forward), ""]], "runs": runs,
            "indexer": jvm.indexer(runs),
            "configs": str(configs) if configs else None, "written": str(written),
            "answers": str(asked) if asked else None, **({"gaps": gaps} if gaps else {})}


# The aggregator's reverse relationships, dropped from a copy of the index.

def _drop_reverse_relationships(symbol_info, scip_pb2) -> int:
    """Drop relationships marking both reference and implementation; returns how many were dropped."""
    kept, dropped = [], 0
    for rel in symbol_info.relationships:
        if rel.is_reference and rel.is_implementation:
            dropped += 1
        else:
            copy = scip_pb2.Relationship()
            copy.CopyFrom(rel)
            kept.append(copy)
    if dropped:
        del symbol_info.relationships[:]
        for copy in kept:
            symbol_info.relationships.add().CopyFrom(copy)
    return dropped


def forward_only(source: Path, out: Path) -> int:
    """Write `source` without the aggregator's reverse relationships; returns how many were dropped."""
    from daodan.core import scip_pb2
    parsed = scip_pb2.Index.FromString(Path(source).read_bytes())
    total = 0
    for document in parsed.documents:
        for info in document.symbols:
            total += _drop_reverse_relationships(info, scip_pb2)
    for info in parsed.external_symbols:
        total += _drop_reverse_relationships(info, scip_pb2)
    Path(out).write_bytes(parsed.SerializeToString())
    return total
