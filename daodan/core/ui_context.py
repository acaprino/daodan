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

from daodan import ui
from daodan.core import confinement
from daodan.core import modules
from daodan.core import source_files
from daodan.core import stack_recognition
from daodan.core import technologies
from daodan.core.module_inventory import StaleSource, _Inventory
from daodan.core.snapshot_store import inventory_digest, open_snapshot

FILE = "ui.json"
SCHEMA = ui.SCHEMA
PROPOSED_BY = "daodan.ui"
PACKET_VERSION = 1

MAX_FILES_CHARS = 24_000
MAX_FILES_PER_CASE = 28
MAX_PATHS_PER_CASE = 100
MAX_README_CHARS = 2_400
MAX_GENERIC_CHARS = 2_400
MAX_COMPOSE_CHARS = 3_600
MAX_XML_CHARS = 1_400
MAX_MODULE_LIBRARIES = 12

MANIFEST_NAMES = frozenset({
    "package.json", "pyproject.toml", "requirements.txt", "setup.cfg", "cargo.toml", "go.mod",
    "pubspec.yaml", "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle",
    "settings.gradle.kts", "composer.json", "gemfile", "mix.exs", "project.clj", "cmakelists.txt",
})
ORCHESTRATION_NAMES = frozenset({
    "makefile", "justfile", "taskfile.yml", "taskfile.yaml", "procfile", "solo.yml",
    "skaffold.yaml", "launchsettings.json",
})
UI_CONFIG_NAMES = frozenset({
    "tauri.conf.json", "tauri.conf.json5", "tauri.toml", "wails.json", "angular.json", ".angular.json",
    "mkdocs.yml", "mkdocs.yaml", "rxconfig.py", "mint.json", "docs.json", "app.json",
    "hugo.toml", "hugo.yaml", "hugo.json",
})
UI_CONFIG_PREFIXES = (
    "vite.config.", "next.config.", "nuxt.config.", "svelte.config.", "astro.config.",
    "capacitor.config.", "docusaurus.config.", "app.config.", "playwright.config.",
    "docker-compose", "compose.", "dockerfile",
)
DOC_NAMES = frozenset({"readme.md", "contributing.md", "development.md"})
COMMAND_WORDS = (
    "run", "dev", "start", "serve", "build", "up", "make", "gradlew", "mvn", "dotnet",
    "cargo", "flutter", "expo", "tauri", "electron", "yarn", "pnpm", "npm", "bun", "uv",
    "python", "mkdocs", "hugo", "storybook", "docker", "vite", "next", "nuxt", "ng ",
)
_XML_MARKERS = (
    "outputtype", "targetframework", "usemaui", "usewinui", "usewpf", "usewindowsforms",
    "sdk=", "packagereference", "projectreference", "artifactid", "groupid", "plugin",
    "mainclass", "spring-boot", "quarkus", "module>", "assemblyname",
)
_SECRET_TOKENS = (".pem", ".key", "id_rsa", "credentials.json")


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


def _is_secret_path(rel: str) -> bool:
    name = PurePosixPath(rel.lower()).name
    if name.startswith(".env") and "example" not in name and "sample" not in name:
        return True
    if any(tok in name for tok in _SECRET_TOKENS):
        return True
    return bool(source_files.is_forbidden(PurePosixPath(rel).name))


def _path_tier(rel: str, manifests: set[str]) -> int | None:
    """Priority tier 1..4 for a snapshot path, or None if not relevant for UI detection."""
    if _is_secret_path(rel):
        return None
    pure = PurePosixPath(rel)
    lower = rel.lower()
    name = pure.name.lower()
    depth = len(pure.parts) - 1
    if name in DOC_NAMES and depth == 0:
        return 1
    if name in ORCHESTRATION_NAMES and depth <= 1:
        return 1
    if name.startswith(("compose.", "docker-compose")) and depth <= 1:
        return 1
    if rel in manifests or name in MANIFEST_NAMES or name.endswith((".csproj", ".fsproj", ".sln", ".slnx")):
        return 2
    if name in UI_CONFIG_NAMES or name.startswith(UI_CONFIG_PREFIXES) or ".storybook/main." in lower:
        return 3
    if name in ORCHESTRATION_NAMES or name.startswith(("dockerfile", "compose.", "docker-compose")):
        return 3
    if name in DOC_NAMES and depth <= 2:
        return 4
    return None


def _trim_package_json(text: str) -> str:
    try:
        data = json.loads(text)
    except ValueError:
        return text[:MAX_GENERIC_CHARS]
    if not isinstance(data, dict):
        return text[:MAX_GENERIC_CHARS]
    slim: dict[str, object] = {}
    for key in ("name", "private", "packageManager", "main", "bin", "workspaces", "scripts"):
        if key in data:
            slim[key] = data[key]
    for dep_key in ("dependencies", "devDependencies"):
        deps = data.get(dep_key)
        if isinstance(deps, dict) and deps:
            slim[dep_key] = sorted(deps.keys())[:30]
    return json.dumps(slim, ensure_ascii=False, indent=2)[:MAX_GENERIC_CHARS]


def _trim_dockerfile(text: str) -> str:
    kept = [
        line for line in text.splitlines()
        if line.strip().upper().startswith(("FROM ", "WORKDIR ", "EXPOSE ", "ENV ", "ENTRYPOINT", "CMD"))
    ]
    return "\n".join(kept)[:MAX_GENERIC_CHARS]


def _trim_xml_manifest(text: str) -> str:
    kept = [line.strip() for line in text.splitlines() if any(tok in line.lower() for tok in _XML_MARKERS)]
    return ("\n".join(kept) or text)[:MAX_XML_CHARS]


def _trim_doc(text: str) -> str:
    out: list[str] = []
    in_fence = False
    fence_buf: list[str] = []
    last_heading: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            last_heading = line
            continue
        if stripped.startswith("```"):
            if not in_fence:
                in_fence = True
                fence_buf = [line]
            else:
                fence_buf.append(line)
                block = "\n".join(fence_buf)
                if any(word in block.lower() for word in COMMAND_WORDS):
                    if last_heading:
                        out.append(last_heading)
                        last_heading = None
                    out.append(block)
                in_fence = False
                fence_buf = []
            continue
        if in_fence:
            fence_buf.append(line)
        elif "`" in line and any(word in line.lower() for word in COMMAND_WORDS):
            if last_heading:
                out.append(last_heading)
                last_heading = None
            out.append(line)
    result = "\n".join(out).strip()
    return (result or text)[:MAX_README_CHARS]


def _trim_file(rel: str, text: str) -> str:
    name = PurePosixPath(rel).name.lower()
    if name == "package.json":
        return _trim_package_json(text)
    if name.startswith("dockerfile"):
        return _trim_dockerfile(text)
    if name == "pom.xml" or name.endswith((".csproj", ".fsproj")):
        return _trim_xml_manifest(text)
    if name in DOC_NAMES:
        return _trim_doc(text)
    if name.startswith(("compose.", "docker-compose")):
        return text[:MAX_COMPOSE_CHARS]
    return text[:MAX_GENERIC_CHARS]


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
            if isinstance(p, str) and p.strip() and not _is_secret_path(p)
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
        signs = tuple(sign for sign in entry.signs if not (sign.path and _is_secret_path(sign.path)))
        cleaned.append(ui.StackEntry(id=entry.id, signs=signs))
    return tuple(cleaned)


def _select_paths_and_snippets(
    inv: _Inventory,
    manifests: set[str],
) -> tuple[tuple[str, ...], tuple[ui.FileSnippet, ...]]:
    safe_files = [rel for rel in inv.files if not _is_secret_path(rel)]
    ranked: list[tuple[int, int, str]] = []
    non_tiered: list[tuple[int, str]] = []
    for rel in safe_files:
        depth = len(PurePosixPath(rel).parts) - 1
        tier = _path_tier(rel, manifests)
        if tier is not None:
            ranked.append((tier, depth, rel))
        else:
            non_tiered.append((depth, rel))
    ranked.sort()
    non_tiered.sort()

    selected_paths = [rel for _, _, rel in ranked[:MAX_PATHS_PER_CASE]]
    if len(selected_paths) < MAX_PATHS_PER_CASE:
        selected_paths.extend(rel for _, rel in non_tiered[: MAX_PATHS_PER_CASE - len(selected_paths)])
    paths = tuple(sorted(set(selected_paths)))

    snippets: list[ui.FileSnippet] = []
    total_chars = 0
    for _tier, _depth, rel in ranked:
        if len(snippets) >= MAX_FILES_PER_CASE or total_chars >= MAX_FILES_CHARS:
            break
        try:
            text = inv.text(rel)
        except (StaleSource, OSError, ValueError):
            continue
        if "\x00" in text:
            continue
        trimmed = _trim_file(rel, text).strip()
        if not trimmed:
            continue
        budget = min(ui.MAX_SNIPPET_CHARS, MAX_FILES_CHARS - total_chars)
        if budget <= 0:
            break
        piece = trimmed[:budget]
        snippets.append(ui.FileSnippet(path=rel, content=piece))
        total_chars += len(piece)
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
        mod_nodes, mod_edges, manifests = _module_nodes_and_edges(graph_data, tech_data, file_set)
        stack_entries = _clean_stack(stack_data)
        paths, snippets = _select_paths_and_snippets(inv, manifests)

    return ui.ContextPacket(
        stack=stack_entries,
        modules=mod_nodes,
        edges=mod_edges,
        paths=paths,
        files=snippets,
    )


def state(
    manifest: Path,
    *,
    graph: Mapping[str, object] | None = None,
    tech_record: Mapping[str, object] | None = None,
    stack_record: Mapping[str, object] | None = None,
) -> str:
    """Return `fresh`, `stale`, or `missing` for `ui.json` without writing anything."""
    manifest = Path(manifest).resolve()
    if not path(manifest).is_file():
        return "missing"
    current = recorded(manifest)
    if current.get("state") not in ui.STATES:
        return "stale"
    graph_data = _load_graph_optional(manifest) if graph is None else graph
    stack_data = stack_recognition.recorded(manifest) if stack_record is None else stack_record
    tech_data = technologies.recorded(manifest) if tech_record is None else tech_record
    try:
        with open_snapshot(manifest) as store:
            digest = _inputs_digest(inventory_digest(store), store["root"], graph_data, stack_data, tech_data)
    except (OSError, ValueError):
        return "stale"
    return "fresh" if current.get("inputs_digest") == digest else "stale"


def ensure(
    manifest: Path,
    *,
    graph: Mapping[str, object] | None = None,
    tech_record: Mapping[str, object] | None = None,
    stack_record: Mapping[str, object] | None = None,
    model: ui.Model | None = None,
) -> dict[str, object]:
    """Derive and atomically cache `ui.json` beside `manifest` when missing, stale, or when `model` is given."""
    manifest = Path(manifest).resolve()
    graph_data = _load_graph_optional(manifest) if graph is None else graph
    stack_data = stack_recognition.recorded(manifest) if stack_record is None else stack_record
    tech_data = technologies.recorded(manifest) if tech_record is None else tech_record

    with open_snapshot(manifest) as store:
        root = store["root"]
        digest = _inputs_digest(inventory_digest(store), root, graph_data, stack_data, tech_data)

    from daodan.core import ui_runtime

    env_model = ui.LlamaServerModel.from_env() if model is None else None
    has_runtime = model is not None or env_model is not None or ui_runtime.configured()
    if model is None:
        cached = recorded(manifest)
        if cached.get("inputs_digest") == digest:
            if not has_runtime and cached.get("state") in ui.STATES:
                return cached
            if has_runtime and cached.get("state") == "ran":
                return cached

    packet = build_packet(manifest, graph=graph_data, tech_record=tech_data, stack_record=stack_data)
    runtime_error: str | None = None
    active_model = model if model is not None else env_model
    if active_model is None and has_runtime:
        try:
            active_model = ui_runtime.model()
        except (OSError, RuntimeError, ValueError) as error:
            runtime_error = str(error)

    if runtime_error is not None:
        gap = ui.Gap(
            kind=ui.RUNTIME_ERROR_GAP_KIND,
            detail=runtime_error,
            remedy="verify DAODAN_UI_LLAMA_BIN/URL and DAODAN_UI_GGUF_PATH/URL with matching SHA-256 digests",
        )
        detected = ui.Detection(state="stub", stack=packet.stack, targets=(), gaps=(gap,))
    else:
        detected = ui.detect(packet, root=root, model=active_model)
    record: dict[str, object] = {**detected.to_dict(), "inputs_digest": digest}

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
