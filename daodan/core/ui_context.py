"""Pre-Step-7 `ContextPacket` builder and cached `ui.json` owner for `daodan.ui`.

Builds a zero-leakage `daodan.ui.ContextPacket` strictly from Step 1..4 artifacts
(`manifest.sqlite` inventory, `stack.json`, `modules.json`, `technologies.json`) using
hash-verified snapshot reads without executing project code or exposing secrets.
Writes atomic `ui.json` beside `manifest.sqlite` so `pipeline.plan.current()`,
`visual.build_envelope()`, and `dynamic/app.py` read it in < 5 ms with zero recomputation.
"""
from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import tempfile
from urllib.parse import urlsplit

from daodan import secrets, ui
from daodan.ui import packet as ui_packet
from daodan.core import confinement
from daodan.core import modules
from daodan.core import secret_mask
from daodan.core import stack_recognition
from daodan.core import technologies
from daodan.core.module_inventory import StaleSource, _Inventory
from daodan.core.snapshot_store import inventory_digest, open_snapshot

FILE = "ui.json"
SCHEMA = ui.SCHEMA
PROPOSED_BY = "daodan.ui"
PACKET_VERSION = 3
ENV_ENGINE = "DAODAN_UI_ENGINE"

MAX_FILES_CHARS = ui_packet.PROMPT_MAX_CHARS
MAX_FILES_PER_CASE = ui_packet.MAX_FILES_PER_CASE
MAX_PATHS_PER_CASE = ui_packet.MAX_PATHS_PER_CASE
MAX_README_CHARS = ui_packet.MAX_README_CHARS
MAX_GENERIC_CHARS = ui_packet.MAX_GENERIC_CHARS
MAX_COMPOSE_CHARS = ui_packet.MAX_COMPOSE_CHARS
MAX_XML_CHARS = ui_packet.MAX_XML_CHARS
MAX_MODULE_LIBRARIES = ui_packet.MAX_MODULE_LIBRARIES

MANIFEST_NAMES = ui_packet.MANIFEST_NAMES
ORCHESTRATION_NAMES = ui_packet.ORCHESTRATION_NAMES
UI_CONFIG_NAMES = ui_packet.UI_CONFIG_NAMES
DOC_NAMES = ui_packet.DOC_NAMES
COMMAND_WORDS = ui_packet.COMMAND_WORDS


def path(manifest: Path) -> Path:
    """Path of the cached UI detection record beside `manifest`."""
    return Path(manifest).with_name(FILE)


def recorded(manifest: Path) -> dict[str, object]:
    """Read cached `ui.json` beside `manifest` without computing anything (< 5 ms)."""
    try:
        raw = json.loads(path(manifest).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"schema": SCHEMA, "state": "missing", "targets": [], "gaps": []}
    ok = (
        isinstance(raw, dict)
        and raw.get("schema") == SCHEMA
        and raw.get("state") in ui.STATES
        and isinstance(raw.get("targets"), list)
        and isinstance(raw.get("gaps"), list)
    )
    return raw if ok else {"schema": SCHEMA, "state": "missing", "targets": [], "gaps": []}


def _path_tier(rel: str, manifests: set[str], ui_roots: set[str] | None = None) -> int | None:
    """Priority tier 1..4 for a snapshot path, or None if not relevant for UI detection."""
    return ui_packet.path_tier(rel, manifests, ui_roots)


_trim_package_json = ui_packet.trim_package_json
_trim_dockerfile = ui_packet.trim_dockerfile
_trim_xml_manifest = ui_packet.trim_xml_manifest
_trim_doc = ui_packet.trim_doc
_trim_file = ui_packet.trim_file


def _safe_rel(raw: str | None) -> str | None:
    if not raw or not isinstance(raw, str):
        return None
    norm = posixpath.normpath(raw.replace("\\", "/").strip().removeprefix("/"))
    if not norm or norm == ".." or norm.startswith("../"):
        return None
    has_drive = len(norm) >= 2 and norm[0].isascii() and norm[0].isalpha() and norm[1] == ":"
    return None if has_drive else norm


def _safe_folder(raw: str | None, files: set[str]) -> str:
    norm = _safe_rel(raw)
    if not norm:
        return "."
    if norm in files:
        parent = posixpath.dirname(norm)
        return parent or "."
    return norm


def _module_nodes_and_edges(
    graph: Mapping[str, object] | None,
    tech_record: Mapping[str, object] | None,
    files: set[str],
) -> tuple[tuple[ui.ModuleNode, ...], tuple[ui.ModuleEdge, ...], set[str]]:
    raw_modules = list((graph or {}).get("modules") or ())  # type: ignore[arg-type]
    internal = [
        m for m in raw_modules
        if isinstance(m, Mapping) and m.get("location", "internal") != "external"
    ]
    physical = [m for m in internal if m.get("provenance") in modules.PHYSICAL]
    selected = physical or internal

    units_by_id: dict[str, Mapping[str, object]] = {}
    for entry in (tech_record or {}).get("modules") or (tech_record or {}).get("units") or ():  # type: ignore[union-attr]
        if isinstance(entry, Mapping) and isinstance(entry.get("id"), str):
            units_by_id[entry["id"]] = entry

    nodes: list[ui.ModuleNode] = []
    id_to_name: dict[str, str] = {}
    manifests: set[str] = set()
    for mod in sorted(selected, key=lambda item: (str(item.get("name") or ""), str(item.get("id") or ""))):
        mod_id = str(mod.get("id") or "")
        name = str(mod.get("name") or mod_id).strip()
        if not name:
            continue
        unit = units_by_id.get(mod_id, {})
        raw_paths = unit.get("paths") if isinstance(unit.get("paths"), list) else ()
        raw_members = mod.get("members") if isinstance(mod.get("members"), list) else ()
        raw_manifests = [
            p for p in (mod.get("manifests") or ())
            if isinstance(p, str) and p.strip()
        ]
        candidate_root = (
            raw_paths[0] if raw_paths else
            (raw_members[0].get("path") if raw_members and isinstance(raw_members[0], Mapping) else None)
            or (raw_manifests[0] if raw_manifests else None)
        )
        root = _safe_folder(candidate_root, files)
        manifest_rel = _safe_rel(raw_manifests[0]) if raw_manifests else None
        if manifest_rel:
            manifests.add(manifest_rel)
        toolchains = [t for t in (mod.get("toolchains") or ()) if isinstance(t, str) and t.strip()]
        ecosystems = [e for e in (mod.get("ecosystems") or ()) if isinstance(e, str) and e.strip()]
        tool = toolchains[0] if toolchains else (ecosystems[0] if ecosystems else None)
        langs = tuple(sorted({str(x).strip() for x in (mod.get("languages") or ()) if isinstance(x, str) and x.strip()}))
        techs = tuple(sorted({str(x).strip() for x in (unit.get("technologies") or ()) if isinstance(x, str) and x.strip()}))
        raw_libs = unit.get("libraries") or ()
        libs_list: list[str] = []
        for lib in raw_libs:
            lib_name = lib.get("name") or lib.get("id") if isinstance(lib, Mapping) else lib
            if isinstance(lib_name, str) and lib_name.strip() and lib_name.strip() not in libs_list:
                libs_list.append(lib_name.strip())
            if len(libs_list) >= MAX_MODULE_LIBRARIES:
                break
        nodes.append(ui.ModuleNode(
            name=name,
            root=root,
            tool=tool,
            manifest=manifest_rel,
            languages=langs,
            technologies=techs,
            libraries=tuple(libs_list),
        ))
        if mod_id:
            id_to_name[mod_id] = name

    seen_edges: set[tuple[str, str, str]] = set()
    edges: list[ui.ModuleEdge] = []
    for edge in (graph or {}).get("edges") or ():  # type: ignore[union-attr]
        if not isinstance(edge, Mapping):
            continue
        src = id_to_name.get(str(edge.get("source") or ""))
        dst = id_to_name.get(str(edge.get("target") or ""))
        kind = str(edge.get("kind") or "").strip()
        if src and dst and src != dst and kind and (src, dst, kind) not in seen_edges:
            seen_edges.add((src, dst, kind))
            edges.append(ui.ModuleEdge(source=src, target=dst, kind=kind))
    edges.sort(key=lambda e: (e.source, e.target, e.kind))
    return tuple(nodes), tuple(edges), manifests


def _clean_stack(stack_record: Mapping[str, object] | None) -> tuple[ui.StackEntry, ...]:
    if not stack_record or not stack_record.get("found"):
        return ()
    entries = ui.normalize_stack(stack_record)
    cleaned: list[ui.StackEntry] = []
    for entry in entries:
        cleaned.append(ui.StackEntry(id=entry.id, signs=tuple(entry.signs)))
    return tuple(cleaned)


def _select_paths_and_snippets(
    inv: _Inventory,
    manifests: set[str],
    stack: tuple[ui.StackEntry, ...],
    mod_nodes: tuple[ui.ModuleNode, ...],
    mod_edges: tuple[ui.ModuleEdge, ...],
) -> tuple[tuple[str, ...], tuple[ui.FileSnippet, ...]]:
    ui_roots = ui_packet.ui_module_roots(mod_nodes)
    safe_files = list(inv.files)
    ranked: list[tuple[tuple[int, int, int, int, int, str], str]] = []
    non_tiered: list[tuple[int, str]] = []
    for rel in safe_files:
        tier = _path_tier(rel, manifests, ui_roots)
        if tier is not None:
            ranked.append((ui_packet.file_rank_key(rel, tier, ui_roots), rel))
        else:
            non_tiered.append((len(PurePosixPath(rel).parts) - 1, rel))
    ranked.sort()
    non_tiered.sort()

    ranked_rels = [rel for _, rel in ranked]
    paths = tuple(sorted(ui_packet.select_budgeted_paths(ranked_rels, [rel for _, rel in non_tiered])))

    def _read_snapshot_text(rel: str) -> str | None:
        if secrets.is_env_file(rel):
            return secret_mask.example_text(inv.root, rel, inv.hash(rel) or "")
        try:
            text = inv.text(rel)
        except (StaleSource, OSError, ValueError):
            return None
        try:  # checked whole under its own name before the packet cuts it: a token cut in two is no longer read
            return secret_mask.masked(text, rel)["text"]
        except Exception:  # noqa: BLE001 - a file the check cannot read is no snippet
            return None

    snippets = ui_packet.select_budgeted_snippets(
        ranked_rels,
        _read_snapshot_text,
        stack=stack,
        modules=mod_nodes,
        edges=mod_edges,
        paths=paths,
    )
    return paths, tuple(snippets)


def _load_graph_optional(manifest: Path) -> dict | None:
    graph_file = modules.graph_name(manifest)
    if not graph_file.is_file():
        return None
    try:
        return modules.load_graph(graph_file)
    except ValueError:
        return None


def _inputs_digest(
    inv_digest: str,
    root: str,
    graph: Mapping[str, object] | None,
    stack_record: Mapping[str, object] | None,
    tech_record: Mapping[str, object] | None,
    environment: Mapping[str, str],
) -> str:
    payload = [
        PACKET_VERSION,
        SCHEMA,
        inv_digest,
        root,
        (graph or {}).get("inputs_digest"),
        (graph or {}).get("premap_digest"),
        (stack_record or {}).get("inputs_digest"),
        (tech_record or {}).get("inputs_digest"),
        _engine_identity(environment),
    ]
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


def build_packet(
    manifest: Path,
    *,
    graph: Mapping[str, object] | None = None,
    tech_record: Mapping[str, object] | None = None,
    stack_record: Mapping[str, object] | None = None,
) -> ui.ContextPacket:
    """Build a pre-Step-7 `daodan.ui.ContextPacket` from Step 1..4 artifacts beside `manifest`."""
    manifest = Path(manifest).resolve()
    graph_data = _load_graph_optional(manifest) if graph is None else graph
    stack_data = stack_recognition.recorded(manifest) if stack_record is None else stack_record
    tech_data = technologies.recorded(manifest) if tech_record is None else tech_record

    with open_snapshot(manifest) as store:
        inv = _Inventory(store)
        file_set = set(inv.files)
        raw_nodes, raw_edges, manifests = _module_nodes_and_edges(graph_data, tech_data, file_set)
        mod_nodes = ui_packet.bound_modules(raw_nodes)
        mod_edges = ui_packet.bound_edges(raw_edges, mod_nodes)
        stack_entries = _clean_stack(stack_data)
        paths, snippets = _select_paths_and_snippets(inv, manifests, stack_entries, mod_nodes, mod_edges)

    return ui.ContextPacket(
        stack=stack_entries,
        modules=mod_nodes,
        edges=mod_edges,
        paths=paths,
        files=snippets,
    )


def packet_digest(
    manifest: Path,
    *,
    graph: Mapping[str, object] | None = None,
    tech_record: Mapping[str, object] | None = None,
    stack_record: Mapping[str, object] | None = None,
    environment: Mapping[str, str] = os.environ,
) -> str:
    """What an answer is reused for: what `build_packet` reads beside `manifest`, and the engine it is asked of."""
    manifest = Path(manifest).resolve()
    graph_data = _load_graph_optional(manifest) if graph is None else graph
    stack_data = stack_recognition.recorded(manifest) if stack_record is None else stack_record
    tech_data = technologies.recorded(manifest) if tech_record is None else tech_record
    with open_snapshot(manifest) as store:
        return _inputs_digest(inventory_digest(store), store["root"], graph_data, stack_data, tech_data, environment)


def _has_runtime(environment=os.environ) -> bool:
    from daodan.core import engines, ui_runtime

    return (
        bool(environment.get(ENV_ENGINE, "").strip())
        or bool(environment.get(ui.ENV_URL, "").strip())
        or bool(environment.get(engines.PROFILE_ENV, "").strip())
        or bool(environment.get("DAODAN_ENGINE", "").strip())
        or (environment is os.environ and ui_runtime.configured())
    )


def state(
    manifest: Path,
    *,
    graph: Mapping[str, object] | None = None,
    tech_record: Mapping[str, object] | None = None,
    stack_record: Mapping[str, object] | None = None,
    environment: Mapping[str, str] = os.environ,
) -> str:
    """Return `fresh`, `stale`, or `missing` for `ui.json` without writing anything."""
    manifest = Path(manifest).resolve()
    if not path(manifest).is_file():
        return "missing"
    current = recorded(manifest)
    if current.get("state") not in ui.STATES:
        return "stale"
    if current.get("state") != "ran" and _has_runtime(environment):
        return "stale"
    try:
        digest = packet_digest(manifest, graph=graph, tech_record=tech_record, stack_record=stack_record,
                               environment=environment)
    except (OSError, ValueError):
        return "stale"
    return "fresh" if current.get("inputs_digest") == digest else "stale"


class _EngineUIModel:
    """`daodan.ui.Model` adapter backed by `daodan.core.engines` (Mukade CLI) and fail-closed secret masking."""

    def __init__(self, engine: object, *, log: Path | None = None, cancelled=lambda: False) -> None:
        self.engine, self.log, self.cancelled = engine, log, cancelled
        self.model_name = getattr(engine, "model", None)

    def __call__(
        self,
        stack: tuple[ui.StackEntry, ...],
        *,
        context: ui.ContextPacket | None = None,
        root: Path | None = None,
    ) -> tuple[tuple[ui.UITarget, ...], tuple[ui.Gap, ...]]:
        from daodan.core import delegated_tasks, llm_orchestrator
        from daodan.ui import remote_model as ui_remote_model

        active_packet = context if context is not None else ui.ContextPacket(stack=tuple(stack))
        made = delegated_tasks.turn(
            self.engine, "daodan_ui_detection", ui_remote_model.SYSTEM_PROMPT, ui.RESPONSE_SCHEMA, active_packet,
            mask=lambda packet: ui_packet.masked_prompt(packet, llm_orchestrator.mask_prompt),
            log=self.log, cancelled=self.cancelled)
        if made["ended"] == "withheld":
            return (), (ui.Gap(
                kind=ui.MODEL_ERROR_GAP_KIND,
                detail=made["cause"],
                remedy="run `daodan secrets check` before sending project context to the UI model",
            ),)
        if made["ended"] not in ("done", "malformed"):  # what is no JSON object, `parse_content` says
            return (), (ui.Gap(
                kind=ui.MODEL_ERROR_GAP_KIND,
                detail=made["cause"],
                remedy="check Mukade CLI and the configured UI model endpoint or harness",
            ),)
        text = made["text"] if made["answer"] is None else json.dumps(made["answer"], ensure_ascii=False)
        return ui_remote_model.parse_content(
            text,
            target_cls=ui.UITarget,
            command_cls=ui.StartCommand,
            gap_cls=ui.Gap,
        )


def _engine_choice(environment=os.environ) -> tuple[str, object] | None:
    """What names the engine of Step 4 UI detection, the first set of DAODAN_UI_ENGINE, DAODAN_UI_MODEL_URL, a GGUF file
    (`ui_runtime`), DAODAN_PROFILE and DAODAN_ENGINE: `setting`, `address` or `gguf` with its value. Nothing is started."""
    from daodan.core import delegated_tasks, engines, ui_runtime

    raw_engine = environment.get(ENV_ENGINE, "").strip()
    if raw_engine:
        chosen = json.loads(raw_engine)
        if not isinstance(chosen, dict) or not isinstance(chosen.get("engine"), str):
            raise ValueError(f"{ENV_ENGINE} must be a JSON object naming an engine")
        return "setting", chosen

    env_model = ui.RemoteModel.from_env() if environment.get(ui.ENV_URL, "").strip() else None
    if env_model is not None:
        return "address", env_model

    if environment is os.environ and ui_runtime.configured():
        return "gguf", None

    if environment.get(engines.PROFILE_ENV, "").strip() or environment.get("DAODAN_ENGINE", "").strip():
        chosen = delegated_tasks.setting("ui", environment)
        if chosen is not None:
            return "setting", chosen
    return None


def _without_credentials(value: object) -> object:
    """An address without its user, password and query, any of which can hold a key; another value as it is."""
    if not isinstance(value, str) or "://" not in value:
        return value
    parts = urlsplit(value)
    return parts._replace(netloc=parts.netloc.rpartition("@")[2], query="", fragment="").geturl()


def _engine_identity(environment) -> object:
    """The engine an answer is reused for, with no secret: a digest made with one could be used to guess it."""
    from daodan.core import ui_runtime
    try:
        choice = _engine_choice(environment)
        if choice is None:
            return None
        kind, value = choice
        if kind == "setting":
            value = {key: _without_credentials(item) for key, item in value.items() if key != "api_key"}
        elif kind == "address":
            value = [_without_credentials(value.endpoint), value.model_name]
        else:
            value = ui_runtime.weights()
        return [kind, value]
    except (OSError, RuntimeError, ValueError):
        return "unreadable"  # `ensure` says the cause, and its stub is never fresh


def _runtime_engine(environment=os.environ) -> object | None:
    """The Mukade-backed engine `_engine_choice` names, or None."""
    from daodan.core import delegated_tasks, engines, ui_runtime

    choice = _engine_choice(environment)
    if choice is None:
        return None
    kind, value = choice
    if kind == "setting":
        return delegated_tasks.engine_of(value, environment)
    client = value if kind == "address" else ui_runtime.model()
    if client is None:
        return None
    return engines.MukadeRemote(
        f"{client.endpoint}/v1",
        client.model_name,
        protocol="openai-chat",
        api_key=client.api_key,
        seconds=max(1, int(round(client.timeout))),
    )


def ensure(
    manifest: Path,
    *,
    graph: Mapping[str, object] | None = None,
    tech_record: Mapping[str, object] | None = None,
    stack_record: Mapping[str, object] | None = None,
    model: ui.Model | None = None,
    environment: Mapping[str, str] = os.environ,
    cancelled=lambda: False,
) -> dict[str, object]:
    """Derive and atomically cache `ui.json` beside `manifest` when missing, stale, or when `model` is given."""
    manifest = Path(manifest).resolve()
    graph_data = _load_graph_optional(manifest) if graph is None else graph
    stack_data = stack_recognition.recorded(manifest) if stack_record is None else stack_record
    tech_data = technologies.recorded(manifest) if tech_record is None else tech_record

    with open_snapshot(manifest) as store:
        root = store["root"]
        digest = _inputs_digest(inventory_digest(store), root, graph_data, stack_data, tech_data, environment)

    has_runtime = model is not None or _has_runtime(environment)
    if model is None:
        cached = recorded(manifest)
        if cached.get("inputs_digest") == digest:
            if not has_runtime and cached.get("state") in ui.STATES:
                return cached
            if has_runtime and cached.get("state") == "ran":
                return cached

    packet = build_packet(manifest, graph=graph_data, tech_record=tech_data, stack_record=stack_data)
    runtime_error: str | None = None
    active_model = model
    if active_model is None and has_runtime:
        from daodan.core import delegated_tasks
        try:
            engine = _runtime_engine(environment)
            if engine is not None:
                active_model = _EngineUIModel(engine, log=path(manifest).with_name(delegated_tasks.CALLS), cancelled=cancelled)
        except (OSError, RuntimeError, ValueError) as error:
            runtime_error = str(error)

    if runtime_error is not None:
        gap = ui.Gap(
            kind=ui.RUNTIME_ERROR_GAP_KIND,
            detail=runtime_error,
            remedy="verify DAODAN_UI_ENGINE, DAODAN_UI_MODEL_URL, or DAODAN_UI_LLAMA_BIN/GGUF settings",
        )
        detected = ui.Detection(state="stub", stack=packet.stack, targets=(), gaps=(gap,))
    else:
        detected = ui.detect(packet, root=root, model=active_model)
    record: dict[str, object] = {**detected.to_dict(), "inputs_digest": digest}
    # Keep only the explicit model id with its own result. A cached run never borrows today's settings.
    name = getattr(active_model, "model_name", None)
    if detected.state == "ran" and stack_recognition._identifier(name) and name and name.isprintable():
        record["model"] = name

    target = path(manifest)
    confinement.reject_link_chain(target)
    descriptor, tmp_name = tempfile.mkstemp(prefix=".ui-", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(json.dumps(record, indent=1, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        os.replace(tmp_name, target)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    return record


def proposed_starts(ui_record: Mapping[str, object] | None) -> list[dict[str, object]]:
    """Convert validated `ui.json` target commands (`state == 'ran'`) into unpreselected `proposto` start entries."""
    if not isinstance(ui_record, Mapping) or ui_record.get("state") != "ran":
        return []
    from daodan.core import commands

    raw_targets = ui_record.get("targets")
    if not isinstance(raw_targets, list):
        return []

    entries: list[dict[str, object]] = []
    used_declared: set[tuple[str, str]] = set()
    for target in raw_targets:
        if not isinstance(target, Mapping):
            continue
        raw_cmd = target.get("command")
        surface = target.get("surface")
        kind = str(target.get("kind") or "app")
        if not isinstance(raw_cmd, Mapping) or surface not in ui.SURFACES:
            continue
        try:
            cmd = ui.StartCommand(
                argv=raw_cmd.get("argv"),  # type: ignore[arg-type]
                cwd=raw_cmd.get("cwd") or target.get("root") or ".",  # type: ignore[arg-type]
                port=raw_cmd.get("port"),  # type: ignore[arg-type]
            )
        except ValueError:
            continue
        if ui.validate_command(cmd) is not None:
            continue
        declared = f"{FILE}#{kind}"
        suffix = 2
        while (cmd.cwd, declared) in used_declared:
            declared = f"{FILE}#{kind}-{suffix}"
            suffix += 1
        used_declared.add((cmd.cwd, declared))
        entries.append({
            "root": cmd.cwd,
            "mode": "start",
            "runner": cmd.argv[0],
            "argv": list(cmd.argv),
            "port": cmd.port,
            "surface": surface,
            "needs_build": False,
            "declared_in": declared,
            "by": "assistant",
            "grade": commands.GRADES["assistant"],
            "proposed_by": PROPOSED_BY,
        })
    return entries


def merge_proposed_starts(record: dict, ui_record: Mapping[str, object] | None) -> dict:
    """Append validated `ui.json` start commands as unpreselected `proposto` alternatives without overriding user starts."""
    proposals = proposed_starts(ui_record)
    if not proposals:
        return record
    from daodan.core import commands

    existing = list(record.get("starts") or ())
    user_confirmed_roots = {
        posixpath.normpath(str(entry.get("root") or "."))
        for entry in existing
        if entry.get("by") == "user" and entry.get("grade") != commands.GRADES["assistant"]
    }
    seen_commands = {
        (posixpath.normpath(str(entry.get("root") or ".")), tuple(entry.get("argv") or ()))
        for entry in existing
    }
    added: list[dict[str, object]] = []
    for entry in proposals:
        root = str(entry["root"])
        key = (root, tuple(entry["argv"]))  # type: ignore[arg-type]
        if root in user_confirmed_roots or key in seen_commands:
            continue
        seen_commands.add(key)
        added.append(entry)
    if not added:
        return record
    return {**record, "starts": [*existing, *added]}
