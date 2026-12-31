"""Shared 20k-char prompt formatter, file tiering, and manifest trimmers for `daodan.ui`.

Standard library only: zero dependencies on `daodan.core` or `daodan.secrets`.
Used by `daodan.core.ui_context` for runtime inference prompt formatting, file tiering, and budget
rules (training datasets live in the standalone `minicpm-training` repository).
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
import json
from pathlib import PurePosixPath
from typing import Any


from .context import ContextPacket, FileSnippet, ModuleEdge, ModuleNode

PROMPT_MAX_CHARS = 20_000
PROMPT_FILE_CHARS = 2_400
MAX_FILES_PER_CASE = 28
MAX_PATHS_PER_CASE = 50
MAX_PATHS_CHARS = 2_400
MAX_EDGES_PER_CASE = 60
MAX_MODULE_LIBRARIES = 12
MAX_MODULE_LIBRARIES_LARGE = 6
LARGE_MODULE_THRESHOLD = 20
MAX_COMPOSE_FILES = 2
MAX_COMPOSE_CHARS = 1_600
MAX_README_CHARS = PROMPT_FILE_CHARS
MAX_GENERIC_CHARS = PROMPT_FILE_CHARS
MAX_XML_CHARS = 1_400
MAX_PBXPROJ_CHARS = 600

MANIFEST_NAMES = frozenset({
    "package.json", "pyproject.toml", "requirements.txt", "setup.cfg", "cargo.toml", "go.mod",
    "pubspec.yaml", "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle",
    "settings.gradle.kts", "composer.json", "gemfile", "mix.exs", "project.clj", "cmakelists.txt",
    "deno.json", "deno.jsonc", "deps.edn", "build.sbt", "package.swift",
})
ORCHESTRATION_NAMES = frozenset({
    "makefile", "justfile", ".justfile", "taskfile.yml", "taskfile.yaml", "taskfile.dist.yml", "taskfile.dist.yaml",
    "procfile", "solo.yml",
    "skaffold.yaml", "launchsettings.json",
})
PRIMARY_COMPOSE_NAMES = frozenset({
    "compose.yml", "compose.yaml", "docker-compose.yml", "docker-compose.yaml",
})
UI_CONFIG_NAMES = frozenset({
    "tauri.conf.json", "tauri.conf.json5", "tauri.toml", "wails.json", "angular.json", ".angular.json",
    "mkdocs.yml", "mkdocs.yaml", "rxconfig.py", "mint.json", "docs.json", "app.json",
    "hugo.toml", "hugo.yaml", "hugo.json",
})
STRICT_UI_CONFIG_PREFIXES = (
    "vite.config.", "next.config.", "nuxt.config.", "svelte.config.", "astro.config.",
    "capacitor.config.", "docusaurus.config.", "app.config.", "histoire.config.",
)
DOTNET_SUFFIXES = (".csproj", ".fsproj", ".sln", ".slnx")
DOC_NAMES = frozenset({"readme.md", "readme.rst", "contributing.md", "development.md"})
PRIMARY_DOC_NAMES = frozenset({"readme.md", "readme.rst"})
PROJECT_FILES = {
    None: (*MANIFEST_NAMES, *ORCHESTRATION_NAMES, *UI_CONFIG_NAMES, *DOC_NAMES, "procfile*",
           *(f"{prefix}*" for prefix in STRICT_UI_CONFIG_PREFIXES)),
    "dotnet": tuple(f"*{suffix}" for suffix in DOTNET_SUFFIXES),
    "docker": "dockerfile*",
    "docker-compose": (*PRIMARY_COMPOSE_NAMES, "compose.*.yml", "compose.*.yaml", "docker-compose*.yml",
                       "docker-compose*.yaml"),
    "tauri": ("tauri.*.json", "tauri.*.json5", "tauri.*.toml"),
    "storybook": tuple(f".storybook/main.{extension}" for extension in ("js", "cjs", "mjs", "ts", "cts", "mts")),
}
COMMAND_WORDS = (
    "run", "dev", "start", "serve", "build", "up", "make", "gradlew", "mvn", "dotnet",
    "cargo", "flutter", "expo", "tauri", "electron", "yarn", "pnpm", "npm", "bun", "uv",
    "python", "mkdocs", "hugo", "storybook", "docker", "vite", "next", "nuxt", "ng ",
    "deno", "clj", "clojure", "sbt", "reflex", "streamlit", "gradio",
)
RUN_DOC_WORDS = (
    "gradlew", "flutter run", "cargo run", "npm run", "npm start", "pnpm ", "yarn ",
    "uv run", "dotnet run", "go run", "manage.py", "storybook", "tauri dev", "wails dev",
    "docker compose up", "docker-compose up", "make serve", "make dev", "make start",
    "artisan serve", "rails s", "mix phx.server", "vite", "next dev", "nuxt dev",
    "deno task", "reflex run", "streamlit run", "clj -m:", "clojure -m:",
)
START_SCRIPT_HINTS = (
    "dev", "start", "serve", "storybook", "ladle", "histoire", "preview", "docs",
    "tauri", "electron", "wails", "android", "ios", "web", "mobile", "email",
    "playground", "vite", "next", "nuxt", "astro", "expo", "cap", "frontend",
    "backend", "client", "app", "studio", "ui",
)
NOISE_DIR_PARTS = frozenset({
    "test", "tests", "__tests__", "fixtures", "__fixtures__", "e2e", "benchmarks", "benchmark",
    "plop", "templates", "terraform", "infra", "adapters", "sdk",
})
UI_DIR_PARTS = frozenset({
    "apps", "app", "web", "webui", "frontend", "client", "ui", "desktop", "mobile",
    "docs", "site", "website", "studio", "playground", "dashboard", "desktop-client",
    "desktop-electron", "mobile-client", "component-library", "email",
})
UI_TECH_HINTS = frozenset({
    "react", "vue", "vuejs", "angular", "svelte", "sveltejs", "sveltekit", "nextjs", "nuxtjs",
    "astro", "remixrun", "solidjs", "qwik", "vite", "gatsby", "blazor", "tauri", "electron",
    "wails", "pywebview", "capacitorjs", "ionic", "flutter", "react-native", "expojs",
    "dotnet-maui", "avalonia", "compose-multiplatform", "jetpack-compose", "swiftui", "uikit",
    "winui", "wpf", "winforms", "pyside6", "pyqt6", "pyqt5", "qt6", "qt5", "qt", "gtk4", "gtk",
    "slint", "iced", "egui", "fyne", "javafx", "swing", "tkinter", "customtkinter", "wxpython",
    "ratatui", "tui-rs", "textual", "bubbletea", "tview", "gocui", "ink", "urwid", "ncurses",
    "storybook", "ladle", "histoire", "graphiql", "reactemail", "react-email",
    "docusaurus", "mkdocs", "mkdocs-material", "vitepress", "vuepress", "hugo", "mintlify",
    "docsify", "sphinx", "streamlit", "gradio", "nicegui", "reflex", "dash",
    "django", "rails", "laravel", "phoenix", "spring-boot", "quarkus",
})
_XML_MARKERS = (
    "outputtype", "targetframework", "usemaui", "usewinui", "usewpf", "usewindowsforms",
    "sdk=", "packagereference", "projectreference", "artifactid", "groupid", "plugin",
    "mainclass", "spring-boot", "quarkus", "module>", "assemblyname",
)


def ui_module_roots(modules: Iterable[ModuleNode]) -> set[str]:
    """Identify module roots that carry UI technologies or libraries."""
    roots: set[str] = set()
    for mod in modules:
        tokens = {t.lower() for t in (*mod.technologies, *mod.libraries)}
        if tokens & UI_TECH_HINTS:
            roots.add(mod.root)
    return roots


def is_compose_file(rel: str) -> bool:
    name = PurePosixPath(rel.lower()).name
    return name.startswith(("compose.", "docker-compose"))


def _is_ui_config_file(rel: str, name: str) -> bool:
    lower = rel.lower()
    return (
        name in UI_CONFIG_NAMES
        or name.startswith(STRICT_UI_CONFIG_PREFIXES)
        or (name.startswith("tauri.") and name.endswith((".json", ".json5", ".toml")))
        or ".storybook/main." in lower
    )


def path_tier(rel: str, manifests: set[str], ui_roots: set[str] | None = None) -> int | None:
    """Return priority tier 1..4 for a repo path, or None if not relevant for UI start detection."""
    pure = PurePosixPath(rel)
    name = pure.name.lower()
    parts_l = tuple(part.lower() for part in pure.parts[:-1])
    depth = len(parts_l)
    parent = pure.parent.as_posix() or "."
    is_noise = any(part in NOISE_DIR_PARTS for part in parts_l)
    is_ui_cfg = _is_ui_config_file(rel, name)
    is_manifest = (
        rel in manifests
        or name in MANIFEST_NAMES
        or name == "launchsettings.json"
        or name.endswith(DOTNET_SUFFIXES)
    )
    is_primary_orch = name in ORCHESTRATION_NAMES or name.startswith("procfile")
    is_compose = name.startswith(("compose.", "docker-compose"))
    is_docker = name.startswith("dockerfile")
    in_ui_root = bool(ui_roots and parent in ui_roots)
    in_ui_dir = any(part in UI_DIR_PARTS for part in parts_l)

    if name in PRIMARY_DOC_NAMES and depth == 0:
        return 1
    if not is_noise and (
        (is_manifest and depth == 0)
        or name == "launchsettings.json"
        or (depth <= 1 and is_primary_orch)
        or (depth <= 2 and is_ui_cfg)
        or (is_manifest and (in_ui_root or (in_ui_dir and depth <= 2)))
    ):
        return 1
    if not is_noise and (
        (name in DOC_NAMES and depth == 0)
        or (depth <= 1 and name in PRIMARY_COMPOSE_NAMES)
        or (is_manifest and depth <= 2)
    ):
        return 2
    if not is_noise and (
        is_manifest
        or is_ui_cfg
        or is_primary_orch
        or is_docker
        or is_compose
    ):
        return 3
    if (name in DOC_NAMES and depth <= 2 and not is_noise) or is_manifest or is_ui_cfg:
        return 4
    return None


def file_rank_key(rel: str, tier: int, ui_roots: set[str] | None = None) -> tuple[int, int, int, int, int, str]:
    """Deterministic sort key prioritizing root README/manifests/UI modules before secondary files."""
    pure = PurePosixPath(rel)
    name = pure.name.lower()
    parts = pure.parts[:-1]
    depth = len(parts)
    parent = pure.parent.as_posix() or "."
    is_root_readme = 0 if (depth == 0 and name in PRIMARY_DOC_NAMES) else 1
    in_ui = 0 if ((ui_roots and parent in ui_roots) or any(p.lower() in UI_DIR_PARTS for p in parts)) else 1
    is_compose = 1 if is_compose_file(rel) else 0
    return (tier, is_root_readme, 0 if depth == 0 else 1, is_compose, in_ui, f"{depth:02d}:{rel}")


def _prune_scripts_to_fit(slim: dict[str, object], scripts: dict[str, object]) -> str:
    """Keep start/UI scripts first, then remaining scripts, guaranteeing valid JSON <= MAX_GENERIC_CHARS."""
    base = {k: v for k, v in slim.items() if k != "scripts"}
    priority: list[tuple[str, object]] = []
    other: list[tuple[str, object]] = []
    for k, v in scripts.items():
        hay = f"{k} {v}".lower()
        (priority if any(h in hay for h in START_SCRIPT_HINTS) else other).append((k, v))
    used = len(json.dumps({**base, "scripts": {}}, ensure_ascii=False, separators=(",", ":")))
    kept: dict[str, object] = {}
    for k, v in (*priority, *other):
        entry_len = (
            len(json.dumps(k, ensure_ascii=False))
            + 1
            + len(json.dumps(v, ensure_ascii=False, separators=(",", ":")))
        )
        added = entry_len + (1 if kept else 0)
        if used + added <= MAX_GENERIC_CHARS:
            kept[k] = v
            used += added
    result = {**base, "scripts": kept}
    dumped = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    if len(dumped) <= MAX_GENERIC_CHARS:
        return dumped
    minimal = {"name": base.get("name"), "scripts": kept}
    return json.dumps({k: v for k, v in minimal.items() if v is not None}, ensure_ascii=False, separators=(",", ":"))


def _trim_json_manifest(text: str, keep_keys: tuple[str, ...], dep_keys: tuple[str, ...]) -> str:
    try:
        data = json.loads(text)
    except ValueError:
        return text[:MAX_GENERIC_CHARS]
    if not isinstance(data, dict):
        return text[:MAX_GENERIC_CHARS]
    slim: dict[str, object] = {}
    for key in keep_keys:
        if key in data:
            slim[key] = data[key]
    for dep_key in dep_keys:
        deps = data.get(dep_key)
        if isinstance(deps, dict) and deps:
            slim[dep_key] = sorted(deps.keys())[:30]
    dumped = json.dumps(slim, ensure_ascii=False, indent=2)
    if len(dumped) <= MAX_GENERIC_CHARS:
        return dumped
    for dep_key in reversed(dep_keys):
        if dep_key in slim:
            slim.pop(dep_key)
            dumped = json.dumps(slim, ensure_ascii=False, indent=2)
            if len(dumped) <= MAX_GENERIC_CHARS:
                return dumped
    compact = json.dumps(slim, ensure_ascii=False, separators=(",", ":"))
    if len(compact) <= MAX_GENERIC_CHARS:
        return compact
    scripts = slim.get("scripts")
    if isinstance(scripts, dict):
        return _prune_scripts_to_fit(slim, scripts)
    slim.pop("workspaces", None)
    return json.dumps(slim, ensure_ascii=False, separators=(",", ":"))[:MAX_GENERIC_CHARS]


def trim_package_json(text: str) -> str:
    return _trim_json_manifest(
        text,
        ("name", "private", "packageManager", "main", "bin", "workspaces", "scripts"),
        ("dependencies", "devDependencies"),
    )


def trim_composer_json(text: str) -> str:
    return _trim_json_manifest(
        text,
        ("name", "type", "bin", "scripts"),
        ("require", "require-dev"),
    )


def trim_dockerfile(text: str) -> str:
    kept = [
        line for line in text.splitlines()
        if line.strip().upper().startswith(("FROM ", "WORKDIR ", "EXPOSE ", "ENV ", "ENTRYPOINT", "CMD"))
    ]
    return "\n".join(kept)[:MAX_GENERIC_CHARS]


def trim_xml_manifest(text: str) -> str:
    kept = [line.strip() for line in text.splitlines() if any(tok in line.lower() for tok in _XML_MARKERS)]
    return ("\n".join(kept) or text)[:MAX_XML_CHARS]


def trim_pbxproj(text: str) -> str:
    keys = (
        "PRODUCT_NAME =", "PRODUCT_BUNDLE_IDENTIFIER =", "SDKROOT =", "SUPPORTED_PLATFORMS =",
        "IPHONEOS_DEPLOYMENT_TARGET =", "MACOSX_DEPLOYMENT_TARGET =", "SWIFT_VERSION =", "INFOPLIST_FILE =",
    )
    seen: set[str] = set()
    kept: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if any(k in s for k in keys) and s not in seen:
            seen.add(s)
            kept.append(s)
    return ("\n".join(kept) or text)[:MAX_PBXPROJ_CHARS]


def trim_doc(text: str) -> str:
    """Keep headings and command blocks, prioritizing run/start commands within MAX_README_CHARS."""
    run_chunks: list[str] = []
    other_chunks: list[str] = []
    in_fence = False
    fence_buf: list[str] = []
    last_heading: str | None = None

    def emit(chunk: str) -> None:
        nonlocal last_heading
        low = chunk.lower()
        target = run_chunks if any(w in low for w in RUN_DOC_WORDS) else other_chunks
        if last_heading:
            target.append(last_heading)
            last_heading = None
        target.append(chunk)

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
                    emit(block)
                in_fence = False
                fence_buf = []
            continue
        if in_fence:
            fence_buf.append(line)
        elif "`" in line and any(word in line.lower() for word in COMMAND_WORDS):
            emit(line)
    result = "\n".join((*run_chunks, *other_chunks)).strip()
    return (result or text)[:MAX_README_CHARS]


def trim_file(rel: str, text: str) -> str:
    """Trim one repository file to high-signal content <= PROMPT_FILE_CHARS."""
    name = PurePosixPath(rel).name.lower()
    if name == "package.json":
        return trim_package_json(text)
    if name == "composer.json":
        return trim_composer_json(text)
    if name.startswith("dockerfile"):
        return trim_dockerfile(text)
    if name == "pom.xml" or name.endswith((".csproj", ".fsproj")):
        return trim_xml_manifest(text)
    if name.endswith(".pbxproj"):
        return trim_pbxproj(text)
    if name in DOC_NAMES:
        return trim_doc(text)
    if name.startswith(("compose.", "docker-compose")):
        return text[:MAX_COMPOSE_CHARS]
    return text[:MAX_GENERIC_CHARS]


def bound_modules(modules: Sequence[ModuleNode]) -> tuple[ModuleNode, ...]:
    """Keep module libraries compact on large monorepos so the header never starves FILES."""
    lib_cap = MAX_MODULE_LIBRARIES_LARGE if len(modules) > LARGE_MODULE_THRESHOLD else MAX_MODULE_LIBRARIES
    bounded: list[ModuleNode] = []
    for mod in modules:
        if len(mod.libraries) <= lib_cap:
            bounded.append(mod)
        else:
            bounded.append(ModuleNode(
                name=mod.name,
                root=mod.root,
                tool=mod.tool,
                manifest=mod.manifest,
                languages=mod.languages,
                technologies=mod.technologies,
                libraries=mod.libraries[:lib_cap],
            ))
    return tuple(bounded)


def bound_edges(edges: Sequence[ModuleEdge], modules: Sequence[ModuleNode]) -> tuple[ModuleEdge, ...]:
    """Keep at most MAX_EDGES_PER_CASE edges, prioritizing edges touching UI modules."""
    if len(edges) <= MAX_EDGES_PER_CASE:
        return tuple(edges)
    ui_names = {m.name for m in modules if {t.lower() for t in (*m.technologies, *m.libraries)} & UI_TECH_HINTS}
    ranked = sorted(
        edges,
        key=lambda e: (0 if (e.source in ui_names or e.target in ui_names) else 1, e.source, e.target, e.kind),
    )
    return tuple(sorted(ranked[:MAX_EDGES_PER_CASE], key=lambda e: (e.source, e.target, e.kind)))


def select_budgeted_paths(
    tiered_paths: Sequence[str],
    non_tiered_paths: Sequence[str],
    *,
    max_paths: int = MAX_PATHS_PER_CASE,
    max_chars: int = MAX_PATHS_CHARS,
) -> list[str]:
    """Select compact structural paths (tiered first, then shallow) within path and char caps."""
    selected: list[str] = []
    seen: set[str] = set()
    used = 0
    for rel in (*tiered_paths, *non_tiered_paths):
        if rel in seen:
            continue
        cost = len(rel) + (2 if selected else 0)
        if len(selected) >= max_paths or (selected and used + cost > max_chars):
            break
        seen.add(rel)
        selected.append(rel)
        used += cost
    return selected


def compact_prompt(
    packet: ContextPacket,
    *,
    max_chars: int = PROMPT_MAX_CHARS,
    max_file_chars: int = PROMPT_FILE_CHARS,
) -> str:
    """Render `packet` into the exact compact text prompt seen by the small UI model (<= 20,000 chars)."""
    sections: list[str] = []

    stack_items: list[str] = []
    for entry in packet.stack:
        ident = getattr(entry, "id", "")
        if not ident:
            continue
        sign_paths: list[str] = []
        for sign in getattr(entry, "signs", ()) or ():
            spath = getattr(sign, "path", None)
            if spath and spath not in sign_paths:
                sign_paths.append(spath)
            if len(sign_paths) >= 3:
                break
        stack_items.append(f"{ident}({','.join(sign_paths)})" if sign_paths else ident)
    if stack_items:
        sections.append("STACK: " + " | ".join(stack_items))

    if packet.modules:
        mod_lines = ["MODULES:"]
        for mod in packet.modules:
            parts = [f"- {mod.name} @{mod.root}"]
            if mod.tool:
                parts.append(f"tool={mod.tool}")
            if mod.manifest:
                parts.append(f"manifest={mod.manifest}")
            if mod.technologies:
                parts.append(f"tech={','.join(mod.technologies)}")
            if mod.libraries:
                parts.append(f"lib={','.join(mod.libraries[:MAX_MODULE_LIBRARIES])}")
            mod_lines.append(" ".join(parts))
        sections.append("\n".join(mod_lines))

    if packet.edges:
        edge_lines = ["EDGES:", *(f"- {e.source} -> {e.target} ({e.kind})" for e in packet.edges)]
        sections.append("\n".join(edge_lines))

    if packet.paths:
        sections.append("PATHS: " + ", ".join(packet.paths[:100]))

    text = "\n".join(sections)
    non_empty_files = [f for f in packet.files if f.content.strip()]
    if not non_empty_files:
        return text[:max_chars]

    if len(text) + len("\nFILES:") >= max_chars:
        return (text[: max(0, max_chars - 12)] + "\n[truncated]")[:max_chars]

    out = text + "\nFILES:"
    for snippet in non_empty_files:
        content = snippet.content[:max_file_chars]
        header = f"\n=== {snippet.path} ===\n"
        block = header + content
        if len(out) + len(block) <= max_chars:
            out += block
            continue
        remaining = max_chars - len(out)
        if remaining > len(header) + 80:
            out += block[: max(0, remaining - 12)] + "\n[truncated]"
        elif not out.endswith("[truncated]"):
            out = out[: max(0, max_chars - 12)] + "\n[truncated]"
        break
    return out


def masked_prompt(packet: ContextPacket, mask: Callable[..., str]) -> str:
    """`compact_prompt(packet)` as a model reads it, through the secret check `mask`. A rule scoped to a path (a named
    setting of a `.env` or a Compose file) reads a text only under that path, so each file is checked first under its
    own (`mask(text, path)`), then the whole prompt (`mask(text)`)."""
    files = tuple(FileSnippet(path=snippet.path, content=mask(snippet.content, snippet.path))
                  for snippet in packet.files)
    return mask(compact_prompt(ContextPacket(stack=packet.stack, modules=packet.modules, edges=packet.edges,
                                             paths=packet.paths, files=files)))


def select_budgeted_snippets(
    ranked_paths: Sequence[str],
    read_text: Callable[[str], str | None],
    *,
    stack: Sequence[Any],
    modules: Sequence[ModuleNode],
    edges: Sequence[ModuleEdge],
    paths: Sequence[str],
    max_prompt_chars: int = PROMPT_MAX_CHARS,
    max_files: int = MAX_FILES_PER_CASE,
) -> list[FileSnippet]:
    """Select and trim files in priority order so every included file fits inside `max_prompt_chars`."""
    header_packet = ContextPacket(
        stack=tuple(stack),
        modules=tuple(modules),
        edges=tuple(edges),
        paths=tuple(paths),
        files=(),
    )
    header_len = len(compact_prompt(header_packet, max_chars=max_prompt_chars * 4))
    budget = max(0, max_prompt_chars - header_len - len("\nFILES:"))
    snippets: list[FileSnippet] = []
    compose_count = 0

    for rel in ranked_paths:
        if len(snippets) >= max_files or budget <= 120:
            break
        if is_compose_file(rel):
            if compose_count >= MAX_COMPOSE_FILES:
                continue
        text = read_text(rel)
        if not text or not text.strip() or "\x00" in text:
            continue
        trimmed = trim_file(rel, text).strip()
        if not trimmed:
            continue
        frame_cost = len(f"\n=== {rel} ===\n")
        if frame_cost + 80 >= budget:
            continue
        avail = budget - frame_cost
        if len(trimmed) > avail:
            if PurePosixPath(rel.lower()).name in ("package.json", "composer.json"):
                continue
            trimmed = trimmed[:avail].rstrip()
            if not trimmed:
                continue
        snippets.append(FileSnippet(path=rel, content=trimmed))
        budget -= frame_cost + len(trimmed)
        if is_compose_file(rel):
            compose_count += 1
    return snippets


def prompt_command_grounded(argv: Sequence[str], prompt: str) -> bool:
    """Gate rule: at least half of `argv` arguments appear (case-insensitively) in `prompt`."""
    if not argv:
        return False
    low = prompt.lower()
    hits = sum(1 for arg in argv if arg.lower() in low)
    return hits * 2 >= len(argv)
