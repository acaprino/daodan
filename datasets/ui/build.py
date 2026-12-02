"""Build the `daodan.ui` fine-tuning dataset (JSONL) from Daodan's `examples/` corpus.

Reads `examples/<case>/<case>.daodan` (read-only SQLite URI), `commands.json`, and `source.json`.
Strictly excludes post-analysis reference nodes (`applicazione`, `schermata`, `dispositivo`, `flows`,
and `modulo.start`) from every input `ContextPacket` to prevent label leakage, while fetching only
structural manifests, orchestration files, UI configs, and command sections of READMEs at the exact
pinned GitHub commit from `source.json` (plain HTTPS text fetch; zero project code executed).

Usage:
    python datasets/ui/build.py [--examples DIR] [--out DIR] [--no-fetch] [--workers 8]
    python datasets/ui/build.py --check [--out DIR]
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import hashlib
import http.client
import json
from pathlib import Path, PurePosixPath
import re
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from daodan import ui  # noqa: E402
from daodan.ui import packet as ui_packet  # noqa: E402

DATASET_SCHEMA = "daodan/ui-dataset/v1"
USER_AGENT = "daodan-ui-dataset-builder"
MAX_FILE_BYTES = 512 * 1024
MAX_FILES_CHARS = ui_packet.PROMPT_MAX_CHARS
MAX_FILES_PER_CASE = ui_packet.MAX_FILES_PER_CASE
MAX_PATHS_PER_CASE = ui_packet.MAX_PATHS_PER_CASE
MAX_README_CHARS = ui_packet.MAX_README_CHARS
MAX_GENERIC_CHARS = ui_packet.MAX_GENERIC_CHARS
MAX_COMPOSE_CHARS = ui_packet.MAX_COMPOSE_CHARS
MAX_PBXPROJ_CHARS = ui_packet.MAX_PBXPROJ_CHARS

MANIFEST_NAMES = ui_packet.MANIFEST_NAMES
ORCHESTRATION_NAMES = ui_packet.ORCHESTRATION_NAMES
UI_CONFIG_NAMES = ui_packet.UI_CONFIG_NAMES
UI_CONFIG_PREFIXES = ui_packet.UI_CONFIG_PREFIXES
DOC_NAMES = ui_packet.DOC_NAMES
ROOT_PROBES = ("README.md", "README.rst", "Makefile", "compose.yml", "docker-compose.yml", "package.json")

# Closed vocabulary for canonical target names (derived strictly from kind, surface, technology).
WORKBENCH_NAMES: dict[str, str] = {
    "storybook": "Storybook",
    "ladle": "Ladle",
    "histoire": "Histoire",
    "graphiql": "GraphiQL",
    "react-email": "React Email",
    "reactemail": "React Email",
}
APP_SURFACE_NAMES: dict[str, str] = {
    "web": "Web app",
    "webview": "Webview app",
    "desktop": "Desktop app",
    "tui": "TUI app",
    "android": "Android app",
    "ios": "iOS app",
    "windows": "Windows app",
}
CLOSED_TARGET_NAMES: frozenset[str] = frozenset({
    "Documentation site",
    "Workbench",
    *WORKBENCH_NAMES.values(),
    *APP_SURFACE_NAMES.values(),
})

# Technology preference order per (kind, surface) when resolving a module's primary UI technology.
WORKBENCH_TECHS = ("storybook", "ladle", "histoire", "graphiql", "react-email", "reactemail")
DOCS_TECHS = (
    "docusaurus", "mintlify", "mkdocs", "mkdocs-material", "vitepress", "vuepress",
    "hugo", "docsify", "astro", "sphinx",
)
SURFACE_TECHS: dict[str, tuple[str, ...]] = {
    "webview": ("tauri", "electron", "wails", "pywebview", "capacitorjs", "ionic"),
    "android": (
        "dotnet-maui", "flutter", "react-native", "expojs", "tauri", "capacitorjs",
        "ionic", "slint", "jetpack-compose", "android", "kotlin",
    ),
    "ios": (
        "dotnet-maui", "flutter", "react-native", "expojs", "tauri", "capacitorjs",
        "ionic", "swiftui", "uikit", "swift", "kotlin",
    ),
    "desktop": (
        "tauri", "electron", "wails", "flutter", "dotnet-maui", "avalonia",
        "compose-multiplatform", "compose", "pyside6", "pyqt6", "pyqt5", "pyqt",
        "qt6", "qt5", "qt", "gtk4", "gtk", "slint", "iced", "egui", "fyne",
        "javafx", "swing", "swiftui", "appkit", "tkinter", "customtkinter",
        "wxpython", "toga", "wpf", "winui", "winforms",
        "kotlin", "swift", "java", "rust", "cplusplus", "cpp", "c++", "csharp", "dotnet",
    ),
    "windows": (
        "winui", "wpf", "winforms", "avalonia", "dotnet-maui", "tauri", "electron",
        "flutter", "qt6", "qt5", "qt", "dotnet",
    ),
    "tui": (
        "ratatui", "tui-rs", "textual", "bubbletea", "tview", "gocui", "ink", "urwid",
        "ftxui", "ncurses", "cursive", "ansi-tui", "cplusplus", "cpp", "c++", "c",
        "rust", "golang", "go", "python",
    ),
    "web": (
        "nextjs", "nuxtjs", "sveltekit", "remixrun", "angular", "astro", "blazor", "gatsby",
        "reflex", "streamlit", "gradio", "nicegui", "dash", "flutter", "compose-multiplatform",
        "vue", "vuejs", "sveltejs", "svelte", "react", "expojs", "react-native", "solidjs",
        "qwik", "vite", "htmx", "django", "rails", "laravel", "symfony", "phoenix-liveview",
        "phoenix", "spring-boot", "spring", "quarkus", "flask", "fastapi", "aspnetcore",
        "dotnet", "aspnet", "csharp", "express", "nestjs", "gin", "fiber", "ktor", "ejs",
        "deno", "clojure", "elixir", "scala", "kotlin", "golang", "go", "rust", "php",
        "ruby", "python", "javascript", "html",
    ),
}
_LANGUAGE_FALLBACKS = frozenset({
    "kotlin", "swift", "java", "rust", "cplusplus", "cpp", "c++", "c", "csharp",
    "golang", "go", "php", "ruby", "python", "javascript", "html", "dotnet",
    "clojure", "elixir", "scala",
})
_WEBVIEW_SHELL_TECHS = frozenset({"tauri", "electron", "wails", "pywebview"})
COMMAND_WORDS = ui_packet.COMMAND_WORDS
_RUN_DOC_WORDS = ui_packet.RUN_DOC_WORDS
_START_SCRIPT_HINTS = ui_packet.START_SCRIPT_HINTS
RUNNER_ALIASES: dict[str, tuple[str, ...]] = {
    "mvn": ("maven", "pom.xml", "spring-boot"),
    "gradlew": ("gradle", "build.gradle"),
    "go": ("go.mod", "golang"),
    "dotnet": (".csproj", "dotnet", "msbuild"),
    "cargo": ("cargo.toml", "rust"),
    "manage.py": ("django", "manage.py"),
    "xcrun": ("swift", "xcode", "ios", "podfile"),
}
RUNNERS_NOT_TECH = frozenset({"sh", "bash", "npm", "pnpm", "yarn", "bun", "npx", "uv", "make", "docker", "gradlew", "mvn", "cargo"})
_MULTI_CMD_RUNNERS = frozenset({
    "npm", "pnpm", "yarn", "bun", "npx", "pnpx", "cargo", "dotnet", "gradlew", "gradle",
    "mvn", "mvnw", "go", "python", "python3", "uv", "poetry", "make", "just", "task",
    "mix", "php", "bundle", "ruby", "node", "docker", "docker-compose", "podman",
    "flutter", "expo", "java", "deno", "clj", "clojure", "sbt",
})
_PLACEHOLDER_CI_RE = re.compile(r"<[a-z0-9 _.-]+>|\$\{|/absolute/path/to/|/path/to/", re.I)
_SHELL_VAR_RE = re.compile(r"%[A-Z0-9_*]+%|\$[A-Z0-9_@*]+")
_TEST_PLACEHOLDER_RE = re.compile(r"<[a-z0-9 _.-]+>|\$\{|/absolute/path/to/", re.I)
_CONTAINER_PATH_PREFIXES = (
    "/app/", "/opt/", "/root/", "/home/", "/usr/", "/etc/", "/var/", "/data/", "/code/",
    "/entrypoint", "/docker-entrypoint", "@/",
)
_CONTAINER_ONLY_TOKENS = frozenset({
    "tini",
    "org.springframework.boot.loader.launch.jarlauncher",
    "/init",
})
_PROD_WSGI_RUNNERS = frozenset({"uwsgi", "gunicorn"})
_SCRIPT_EXTS = (".sh", ".bat", ".cmd", ".ps1", ".py", ".js", ".mjs", ".cjs")
_JS_RUNNERS = ("yarn", "pnpm", "bun", "npm")
_PRIMARY_IFACE_NAMES = frozenset({
    "web app", "web application", "web ui", "web client", "frontend", "app", "desktop app", "mobile app",
})
_NOISE_DIR_PARTS = ui_packet.NOISE_DIR_PARTS
_UI_DIR_PARTS = ui_packet.UI_DIR_PARTS


@dataclass(frozen=True, slots=True)
class CandidateStart:
    interface: str | None
    surface: str
    unit: str | None
    root: str
    argv: tuple[str, ...]
    port: int | None
    declared_in: str | None
    grade: str
    whole_system: bool
    shell: bool


@dataclass(frozen=True, slots=True)
class ModuleRecord:
    node: ui.ModuleNode
    catalog_techs: frozenset[str]


def canonical_target_name(kind: str, surface: str, technology: str) -> str:
    """Return the deterministic closed-vocabulary name for a target."""
    if kind == "docs":
        return "Documentation site"
    if kind == "workbench":
        return WORKBENCH_NAMES.get(technology.lower(), "Workbench")
    return APP_SURFACE_NAMES[surface]


_is_secret_path = ui_packet.is_secret_path
_path_tier = ui_packet.path_tier


def _github_raw_url(repo: str, commit: str, rel: str) -> str | None:
    parsed = urllib.parse.urlparse(repo)
    if parsed.scheme != "https" or parsed.netloc not in ("github.com", "www.github.com"):
        return None
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) < 2:
        return None
    owner, name = parts[0], parts[1].removesuffix(".git")
    encoded_path = "/".join(urllib.parse.quote(seg, safe="") for seg in rel.split("/"))
    return f"https://raw.githubusercontent.com/{owner}/{name}/{commit}/{encoded_path}"


def _fetch_text(repo: str, commit: str, rel: str, cache_dir: Path, *, allow_fetch: bool) -> str | None:
    safe_key = hashlib.sha256(rel.encode("utf-8")).hexdigest()[:16]
    cache_file = cache_dir / f"{safe_key}.txt"
    miss_file = cache_dir / f"{safe_key}.miss"
    if cache_file.is_file():
        return cache_file.read_text(encoding="utf-8", errors="replace")
    if miss_file.is_file() or not allow_fetch:
        return None
    url = _github_raw_url(repo, commit, rel)
    if url is None:
        return None
    cache_dir.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read(MAX_FILE_BYTES + 1)
    except (urllib.error.HTTPError, urllib.error.URLError, OSError, http.client.HTTPException):
        miss_file.write_text("", encoding="utf-8")
        return None
    if len(raw) > MAX_FILE_BYTES or b"\x00" in raw:
        miss_file.write_text("", encoding="utf-8")
        return None
    text = raw.decode("utf-8", errors="replace")
    cache_file.write_text(text, encoding="utf-8", newline="\n")
    return text


_trim_package_json = ui_packet.trim_package_json
_trim_composer_json = ui_packet.trim_composer_json
_trim_dockerfile = ui_packet.trim_dockerfile
_trim_xml_manifest = ui_packet.trim_xml_manifest
_trim_pbxproj = ui_packet.trim_pbxproj
_trim_doc = ui_packet.trim_doc
_trim_file = ui_packet.trim_file


def _read_daodan_graph(
    daodan_path: Path,
) -> tuple[list[ModuleRecord], list[ui.ModuleEdge], list[ui.StackEntry], list[str]]:
    """Read ONLY pre-Step-7 graph facts (modules without start/test, tech uses, module edges, file paths)."""
    uri = f"file:{daodan_path.resolve().as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        mod_nodes: list[ui.ModuleNode] = []
        catalog_by_key: dict[tuple[str, str], set[str]] = {}
        by_name_nodes: dict[str, list[ui.ModuleNode]] = {}
        tech_signs: dict[str, list[ui.StackSign]] = {}

        for name, attr_text in con.execute("SELECT name, attributes_json FROM nodes WHERE species='modulo' ORDER BY name"):
            attr = json.loads(attr_text) if attr_text else {}
            root = str(attr.get("root") or ".").strip() or "."
            manifest = attr.get("manifest")
            if isinstance(manifest, str) and manifest.startswith("/"):
                manifest = manifest.lstrip("/")
            mod = ui.ModuleNode(
                name=name,
                root=root,
                tool=attr.get("tool") if isinstance(attr.get("tool"), str) and attr.get("tool") else None,
                manifest=manifest if isinstance(manifest, str) and manifest.strip() else None,
                languages=tuple(str(x) for x in (attr.get("languages") or ()) if isinstance(x, str) and x.strip()),
                technologies=tuple(str(x) for x in (attr.get("technologies") or ()) if isinstance(x, str) and x.strip()),
                libraries=tuple(str(x) for x in (attr.get("libraries") or ())[:12] if isinstance(x, str) and x.strip()),
            )
            mod_nodes.append(mod)
            catalog_by_key[(mod.name, mod.root)] = set()
            by_name_nodes.setdefault(mod.name, []).append(mod)

        for mod_name, mod_attr_text, tech_name, catalog_id in con.execute("""
            SELECT n1.name, n1.attributes_json, n2.name, n2.catalog_id
            FROM edges e
            JOIN versions v1 ON e.source_id = v1.object_id
            JOIN nodes n1 ON n1.version_id = v1.version_id
            JOIN versions v2 ON e.target_id = v2.object_id
            JOIN nodes n2 ON n2.version_id = v2.version_id
            WHERE n1.species='modulo' AND n2.species='tecnologia' AND e.kind='uses'
        """):
            ident = (catalog_id or tech_name or "").strip().lower()
            if not ident:
                continue
            mod_attr = json.loads(mod_attr_text) if mod_attr_text else {}
            mod_root = str(mod_attr.get("root") or ".").strip() or "."
            key = (mod_name, mod_root)
            if key in catalog_by_key:
                catalog_by_key[key].add(ident)
            manifest = mod_attr.get("manifest")
            manifest_path = manifest.lstrip("/") if isinstance(manifest, str) and manifest.strip() else None
            tech_signs.setdefault(ident, []).append(
                ui.StackSign(sign="package", value=ident, path=manifest_path)
            )

        for tech_name, catalog_id in con.execute("SELECT name, catalog_id FROM nodes WHERE species='tecnologia'"):
            ident = (catalog_id or tech_name or "").strip().lower()
            if ident:
                tech_signs.setdefault(ident, [])

        edges_seen: set[tuple[str, str, str]] = set()
        edges: list[ui.ModuleEdge] = []
        for src, dst, kind in con.execute("""
            SELECT n1.name, n2.name, e.kind
            FROM edges e
            JOIN versions v1 ON e.source_id = v1.object_id
            JOIN nodes n1 ON n1.version_id = v1.version_id
            JOIN versions v2 ON e.target_id = v2.object_id
            JOIN nodes n2 ON n2.version_id = v2.version_id
            WHERE n1.species='modulo' AND n2.species='modulo'
            ORDER BY n1.name, n2.name, e.kind
        """):
            key = (src, dst, kind)
            if key not in edges_seen:
                edges_seen.add(key)
                edges.append(ui.ModuleEdge(source=src, target=dst, kind=kind))

        raw_paths: set[str] = set()
        for (attr_text,) in con.execute("SELECT attributes_json FROM nodes WHERE species='file'"):
            attr = json.loads(attr_text) if attr_text else {}
            path = (attr.get("identity") or {}).get("path")
            if isinstance(path, str) and path.strip():
                raw_paths.add(path.strip().lstrip("/"))
        for (locator,) in con.execute("SELECT DISTINCT locator FROM evidence WHERE locator IS NOT NULL"):
            if isinstance(locator, str) and locator.strip():
                raw_paths.add(locator.strip().lstrip("/"))
        for mod in mod_nodes:
            if mod.manifest:
                raw_paths.add(mod.manifest)

        records = [
            ModuleRecord(node=mod, catalog_techs=frozenset(catalog_by_key.get((mod.name, mod.root), ())))
            for mod in mod_nodes
        ]
        stack = list(ui.normalize_stack([
            ui.StackEntry(id=ident, signs=tuple(signs))
            for ident, signs in sorted(tech_signs.items())
        ]))
        return records, edges, stack, sorted(raw_paths)
    finally:
        con.close()


def _infer_missing_surface(case_name: str, entry: dict) -> str | None:
    """Resolve surfaces omitted in pre-ios/pre-tui `commands.json` records, and drop non-UI CLI mistakes."""
    iface = (entry.get("interface") or "").strip()
    surf = entry.get("surface")
    argv = [str(w) for w in (entry.get("argv") or ())]
    joined = " ".join(argv).lower()
    iface_l = iface.lower()

    if case_name == "polar" and iface == "CLI" and surf == "desktop":
        return None
    if surf in ui.SURFACES:
        return str(surf)
    if case_name == "atuin" and iface == "Search" and ("-i" in argv or "search" in argv):
        return "tui"
    if "ios" in iface_l or "net10.0-ios" in joined or "run-ios" in joined or "run:ios" in joined or "simctl" in joined:
        return "ios"
    if case_name == "jellyfin-ios" and iface == "Mobile app":
        return "ios"
    if case_name == "kotlinconf" and entry.get("unit") == "iosApp":
        return "ios"
    if case_name == "localsend" and iface == "App" and surf is None and "flutter" in joined:
        return "ios"
    if case_name == "otel-demo" and iface == "Mobile app" and surf is None and "expo" in joined:
        return "ios"
    if case_name == "peopleinspace" and iface == "Wear OS app":
        return "android"
    if "android" in iface_l:
        return "android"
    if "windows" in iface_l:
        return "windows"
    if "desktop" in iface_l or "macos" in iface_l:
        return "desktop"
    if "tui" in iface_l or "terminal ui" in iface_l:
        return "tui"
    return None


def _classify_kind(iface: str | None, tech: str, argv: tuple[str, ...]) -> str:
    text = f"{iface or ''} {tech} {' '.join(argv)}".lower()
    if any(tok in text for tok in (
        "storybook", "ladle", "histoire", "component catalogue", "design system", "graphiql",
        "graphql playground", "e-mail preview", "email preview", "react-email", "playground",
    )):
        return "workbench"
    if any(tok in text for tok in (
        "documentation", "docs site", "docs website", "api docs", "api reference", "handbook",
        "blog site", "docusaurus", "mkdocs", "mintlify", "hugo", "docsify", "vitepress",
        "scalar", "swagger", "openapi",
    )):
        return "docs"
    return "app"


def _normalize_argv(entry: dict) -> tuple[str, ...]:
    raw = [str(w) for w in (entry.get("argv") or ()) if isinstance(w, str) and w.strip()]
    if not raw:
        return ()
    if entry.get("shell") and len(raw) == 1 and any(op in raw[0] for op in ("&&", "||", ";", "|", "=")):
        return ("sh", "-c", raw[0])
    return tuple(raw)


def _is_relative_checkout_root(raw_root: object) -> bool:
    if not isinstance(raw_root, str) or not raw_root.strip():
        return True
    s = raw_root.strip()
    if s.startswith(("/", "\\")):
        return False
    return not (len(s) >= 2 and s[1] == ":")


def _parse_decl_location(declared_in: str | None) -> tuple[str, int]:
    if not declared_in:
        return "", 0
    if ":" in declared_in:
        path_part, _, line_part = declared_in.rpartition(":")
        if line_part.isdigit():
            return path_part.lower(), int(line_part)
    return declared_in.lower(), 0


def _has_unrunnable_arg(argv: tuple[str, ...], *, strict: bool = True) -> bool:
    for word in argv:
        low = word.lower()
        if _PLACEHOLDER_CI_RE.search(low) if strict else _TEST_PLACEHOLDER_RE.search(low):
            return True
        if strict and _SHELL_VAR_RE.search(word):
            return True
        if strict and (low in _CONTAINER_ONLY_TOKENS or low.startswith(_CONTAINER_PATH_PREFIXES)):
            return True
        if not strict and low.startswith(("/app/", "/opt/", "/root/", "/home/", "/usr/", "/etc/", "/var/", "@/")):
            return True
    return False


def _files_corpus(packet: ui.ContextPacket | None) -> str:
    if packet is None:
        return ""
    return "\n".join(f"{f.path}\n{f.content}" for f in packet.files).lower()


def _cmd_in_files(argv: tuple[str, ...], files_corpus: str) -> bool:
    if not argv or not files_corpus:
        return True
    sig = [
        w.lower() for w in argv
        if w.lower() not in _MULTI_CMD_RUNNERS and w.lower() not in ("run", "start", "dev", "up", ".", "--")
        and not w.startswith("-")
    ]
    return not sig or any(tok in files_corpus for tok in sig)


def _grounded_port(port: int | None, surface: str, argv: tuple[str, ...], files_corpus: str) -> int | None:
    if port is None:
        return None
    port_s = str(port)
    if port_s in " ".join(argv):
        return port
    if surface in ("web", "webview") and port_s in files_corpus:
        return port
    return None


def _canonical_tech(tech: str) -> str:
    return tech.strip().lower()


def _canonical_surface(surface: str, tech: str) -> str:
    if surface == "desktop" and tech in _WEBVIEW_SHELL_TECHS:
        return "webview"
    return surface


def _is_valid_candidate(cand: CandidateStart, packet: ui.ContextPacket | None) -> bool:
    if not cand.argv or _has_unrunnable_arg(cand.argv):
        return False
    try:
        cmd = ui.StartCommand(argv=cand.argv, cwd=cand.root, port=cand.port)
    except ValueError:
        return False
    return ui.validate_command(cmd, context=packet) is None


def _detect_js_runner(
    pkg_data: dict[str, object],
    root_pkg: dict[str, object] | None,
    matched: ModuleRecord | None,
) -> str:
    for data in (pkg_data, root_pkg):
        pm = data.get("packageManager") if isinstance(data, dict) else None
        if isinstance(pm, str):
            name = pm.split("@", 1)[0].strip().lower()
            if name in _JS_RUNNERS:
                return name
    if matched is not None and matched.node.tool and matched.node.tool.lower() in _JS_RUNNERS:
        return matched.node.tool.lower()
    return "npm"


def _parse_json_object(raw: str | None) -> dict[str, object] | None:
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
    except ValueError:
        return None
    return parsed if isinstance(parsed, dict) else None


def _resolve_package_script(
    cand: CandidateStart,
    packet: ui.ContextPacket | None,
    modules: list[ModuleRecord],
) -> CandidateStart:
    """Replace a shell-unsafe package.json script body with its clean `[pm, run, <script>]` call."""
    if packet is None or not cand.argv or not cand.declared_in or _is_valid_candidate(cand, packet):
        return cand
    decl_path = cand.declared_in.rpartition(":")[0] if ":" in cand.declared_in else cand.declared_in
    if PurePosixPath(decl_path.lower()).name != "package.json":
        return cand
    snippets_by_path = {f.path: f.content for f in packet.files}
    pkg_data = _parse_json_object(snippets_by_path.get(decl_path))
    scripts = pkg_data.get("scripts") if pkg_data is not None else None
    if pkg_data is None or not isinstance(scripts, dict):
        return cand
    raw_body = (
        cand.argv[2].strip()
        if cand.argv[:2] == ("sh", "-c") and len(cand.argv) == 3
        else " ".join(cand.argv).strip()
    )
    script_name = next((k for k, v in scripts.items() if isinstance(v, str) and v.strip() == raw_body), None)
    if not script_name:
        return cand
    root_pkg = _parse_json_object(snippets_by_path.get("package.json"))
    runner = _detect_js_runner(pkg_data, root_pkg, _match_module(cand, modules))
    if runner == "yarn":
        new_argv: tuple[str, ...] = ("yarn", script_name)
    elif runner == "npm" and script_name == "start":
        new_argv = ("npm", "start")
    else:
        new_argv = (runner, "run", script_name)
    pkg_dir = PurePosixPath(decl_path).parent.as_posix() or "."
    rewritten = CandidateStart(
        interface=cand.interface, surface=cand.surface, unit=cand.unit, root=pkg_dir, argv=new_argv,
        port=cand.port, declared_in=cand.declared_in, grade=cand.grade, whole_system=cand.whole_system, shell=False,
    )
    return rewritten if _is_valid_candidate(rewritten, packet) else cand


def _command_rank(
    cand: CandidateStart,
    *,
    valid: bool = True,
    prompt_grounded: bool = True,
    in_files: bool = True,
    decl_in_files: bool = True,
) -> tuple:
    decl_path, decl_line = _parse_decl_location(cand.declared_in)
    has_placeholder = _has_unrunnable_arg(cand.argv)
    is_docker_cli = bool(cand.argv) and cand.argv[0] in ("docker", "kubectl", "nix")
    is_prod_wsgi = bool(cand.argv) and PurePosixPath(cand.argv[0]).name.lower() in _PROD_WSGI_RUNNERS
    is_preview = "preview" in cand.argv
    is_workspace_forward = ("workspace" in cand.argv or "--filter" in cand.argv or "-r" in cand.argv) and cand.root == "."
    if any(k in decl_path for k in (
        "package.json", "composer.json", "pyproject.toml", "cargo.toml", "pom.xml", "build.gradle",
        ".desktop", ".csproj", "makefile", "justfile", "taskfile", "tauri.conf", "pubspec.yaml",
        "procfile", "cmakelists.txt", "mix.exs", "gemfile", "go.mod",
        "deno.json", "deno.jsonc", "deps.edn", "build.sbt", "package.swift",
    )):
        source_tier = 0
    elif any(k in decl_path for k in ("readme", "contributing", "development.md", "solo.yml")):
        source_tier = 1
    elif any(k in decl_path for k in ("dockerfile", "compose")):
        source_tier = 2
    elif any(k in decl_path for k in (".github/workflows", ".gitlab-ci", "circleci")):
        source_tier = 4
    else:
        source_tier = 3
    return (
        0 if cand.argv else 1,
        0 if valid else 1,
        1 if has_placeholder else 0,
        1 if is_docker_cli else 0,
        0 if prompt_grounded else 1,
        0 if in_files else 1,
        0 if decl_in_files else 1,
        0 if cand.grade == "dichiarato" else 1,
        1 if cand.whole_system else 0,
        1 if is_prod_wsgi else 0,
        source_tier,
        1 if is_preview else 0,
        1 if is_workspace_forward else 0,
        0 if cand.root != "." else 1,
        1 if cand.shell else 0,
        0 if cand.port is not None else 1,
        cand.root,
        decl_path,
        decl_line,
        cand.argv,
    )


def _match_module(cand: CandidateStart, modules: list[ModuleRecord]) -> ModuleRecord | None:
    if cand.unit:
        exact = [m for m in modules if m.node.name == cand.unit and m.node.root == cand.root]
        if exact:
            return exact[0]
        by_name = [m for m in modules if m.node.name == cand.unit]
        if len(by_name) == 1:
            return by_name[0]
    if cand.root != ".":
        by_root = [m for m in modules if m.node.root == cand.root]
        if by_root:
            return by_root[0]
        cur = PurePosixPath(cand.root)
        while cur.as_posix() != ".":
            cur = cur.parent
            parent_str = cur.as_posix() or "."
            ancestors = [m for m in modules if m.node.root == parent_str]
            if len(ancestors) == 1:
                return ancestors[0]
            if ancestors and cand.unit:
                named = [m for m in ancestors if m.node.name == cand.unit]
                if named:
                    return named[0]
    if cand.root == "." and cand.argv:
        if "--project" in cand.argv:
            idx = cand.argv.index("--project")
            if idx + 1 < len(cand.argv):
                proj_norm = cand.argv[idx + 1].replace("\\", "/").strip("/")
                proj_dir = (
                    PurePosixPath(proj_norm).parent.as_posix()
                    if proj_norm.lower().endswith((".csproj", ".fsproj"))
                    else proj_norm
                ) or "."
                for mod in modules:
                    if mod.node.root == proj_dir:
                        return mod
        for arg in cand.argv[1:]:
            if arg.startswith(":") and ":" in arg[1:]:
                sub_mod = arg.rpartition(":")[0]
                exact_sub = [m for m in modules if m.node.name == sub_mod]
                if len(exact_sub) == 1:
                    return exact_sub[0]
                top_sub = ":" + arg.split(":")[1]
                exact_top = [m for m in modules if m.node.name == top_sub]
                if len(exact_top) == 1:
                    return exact_top[0]
    by_root = [m for m in modules if m.node.root == cand.root]
    return by_root[0] if by_root else None


def _pick_surface_tech(
    surface: str,
    pool: set[str],
    *,
    allow_language: bool,
    context_pool: set[str] | None = None,
) -> str | None:
    ctx = pool if context_pool is None else context_pool
    for tech in SURFACE_TECHS.get(surface, ()):
        if not allow_language and tech in _LANGUAGE_FALLBACKS:
            continue
        if tech == "dash" and "python" not in ctx:
            continue
        if tech in pool:
            return _canonical_tech(tech)
    return None


def _resolve_technology(
    cand: CandidateStart,
    kind: str,
    matched: ModuleRecord | None,
    modules: list[ModuleRecord],
    stack: list[ui.StackEntry],
) -> str:
    local_pool: set[str] = set()
    if matched is not None:
        local_pool.update(t.lower() for t in matched.node.technologies)
        local_pool.update(matched.catalog_techs)
        local_pool.update(lib.lower() for lib in matched.node.libraries)
    repo_pool = {e.id.lower() for e in stack} | {
        t.lower()
        for m in modules
        for t in (*m.node.technologies, *m.catalog_techs, *m.node.libraries)
    }
    joined = " ".join(cand.argv).lower()
    known_surface_techs = frozenset((*WORKBENCH_TECHS, *DOCS_TECHS, *SURFACE_TECHS.get(cand.surface, ())))

    if cand.argv:
        head = PurePosixPath(cand.argv[0]).name.lstrip("./").lower().removesuffix(".exe")
        if head in local_pool and head in known_surface_techs and head not in RUNNERS_NOT_TECH:
            return _canonical_tech(head)

    if local_pool:
        if kind == "workbench":
            for tech in WORKBENCH_TECHS:
                if tech in local_pool or tech in joined:
                    return _canonical_tech(tech)
        if kind == "docs":
            for tech in DOCS_TECHS:
                if tech in local_pool or tech in joined:
                    return _canonical_tech(tech)
        if (hit := _pick_surface_tech(cand.surface, local_pool, allow_language=False, context_pool=repo_pool)) is not None:
            return hit
        if cand.surface == "webview":
            if (web_hit := _pick_surface_tech("web", local_pool, allow_language=False, context_pool=repo_pool)) is not None:
                return web_hit

    if repo_pool:
        if kind == "workbench":
            for tech in WORKBENCH_TECHS:
                if tech in repo_pool or (tech in joined and tech in repo_pool):
                    return _canonical_tech(tech)
        if kind == "docs":
            for tech in DOCS_TECHS:
                if (not local_pool or tech in joined) and tech in repo_pool:
                    return _canonical_tech(tech)
        if (hit := _pick_surface_tech(cand.surface, repo_pool, allow_language=False, context_pool=repo_pool)) is not None:
            return hit
        if cand.surface == "webview" and not local_pool:
            if (web_hit := _pick_surface_tech("web", repo_pool, allow_language=False, context_pool=repo_pool)) is not None:
                return web_hit

    for pool in (local_pool, repo_pool):
        if (hit := _pick_surface_tech(cand.surface, pool, allow_language=True, context_pool=repo_pool)) is not None:
            return hit

    for pool in (local_pool, repo_pool):
        non_runners = sorted(tok for tok in pool if tok not in RUNNERS_NOT_TECH)
        if non_runners:
            return _canonical_tech(non_runners[0])
        if pool:
            return _canonical_tech(sorted(pool)[0])
    return cand.surface


def _dedup_signature(target_root: str, surface: str, kind: str, cmd: ui.StartCommand | None) -> tuple[str, str, str, object]:
    if cmd is None:
        return (target_root, surface, kind, None)
    exe = PurePosixPath(cmd.argv[0].lower()).name.removesuffix(".exe")
    if exe and exe not in _MULTI_CMD_RUNNERS:
        return (target_root, surface, kind, exe)
    return (target_root, surface, kind, cmd.argv)


def _extract_targets(
    case_name: str,
    commands_doc: dict,
    modules: list[ModuleRecord],
    stack: list[ui.StackEntry],
    packet: ui.ContextPacket | None = None,
) -> tuple[list[ui.UITarget], list[ui.Gap]]:
    grouped: dict[tuple[str, str], list[CandidateStart]] = {}
    for entry in commands_doc.get("commands", ()):
        if entry.get("kind") != "starts":
            continue
        surface = _infer_missing_surface(case_name, entry)
        if surface is None or not _is_relative_checkout_root(entry.get("root")):
            continue
        iface = (entry.get("interface") or "").strip() or None
        if case_name == "chi" and str(entry.get("root") or ".").startswith("_examples"):
            continue
        if iface is None and case_name != "chi":
            continue
        root = str(entry.get("root") or ".").strip() or "."
        port = entry.get("port")
        valid_port = port if (isinstance(port, int) and not isinstance(port, bool) and 1 <= port <= 65535) else None
        cand = CandidateStart(
            interface=iface or ("Documentation site" if case_name == "chi" else None),
            surface=surface,
            unit=entry.get("unit") if isinstance(entry.get("unit"), str) else None,
            root=root,
            argv=_normalize_argv(entry),
            port=valid_port,
            declared_in=entry.get("declared_in") if isinstance(entry.get("declared_in"), str) else None,
            grade=str(entry.get("grade") or "dichiarato"),
            whole_system=bool(entry.get("whole_system")),
            shell=bool(entry.get("shell")),
        )
        cand = _resolve_package_script(cand, packet, modules)
        grouped.setdefault((cand.interface or cand.root, cand.surface), []).append(cand)

    files_corpus = _files_corpus(packet)
    packet_paths = {f.path.lower() for f in packet.files} if packet is not None else set()
    prompt_text = ui.compact_prompt(packet) if packet is not None else ""
    prompt_low = prompt_text.lower()

    def _cand_prompt_grounded(c: CandidateStart) -> bool:
        if not prompt_text:
            return True
        if c.grade == "proposto" and "http.server" in c.argv and "http.server" not in prompt_low:
            return False
        return ui.prompt_command_grounded(c.argv, prompt_text)

    def _cand_sort_key(c: CandidateStart) -> tuple:
        return _command_rank(
            c,
            valid=_is_valid_candidate(c, packet),
            prompt_grounded=_cand_prompt_grounded(c),
            in_files=_cmd_in_files(c.argv, files_corpus),
            decl_in_files=(not packet_paths) or (_parse_decl_location(c.declared_in)[0] in packet_paths),
        )

    by_full_key: dict[tuple[str, str, str, str], tuple[tuple[int, tuple], ui.UITarget]] = {}
    for (iface_name, raw_surface), cands in sorted(
        grouped.items(),
        key=lambda item: (0 if item[0][0].lower() in _PRIMARY_IFACE_NAMES else 1, item[0][0], item[0][1]),
    ):
        best = min(cands, key=_cand_sort_key)
        matched = _match_module(best, modules)
        kind = _classify_kind(best.interface, "", best.argv)
        tech = _resolve_technology(best, kind, matched, modules, stack)
        kind = _classify_kind(best.interface, tech, best.argv)
        surface = _canonical_surface(raw_surface, tech)
        target_root = matched.node.root if (matched is not None and matched.node.root != ".") else best.root
        if best.argv and not _has_unrunnable_arg(best.argv):
            port = _grounded_port(best.port, surface, best.argv, files_corpus) if packet is not None else best.port
            cmd: ui.StartCommand | None = ui.StartCommand(argv=best.argv, cwd=best.root, port=port)
            if packet is not None and (
                ui.validate_command(cmd, context=packet) is not None
                or not _cand_prompt_grounded(best)
            ):
                cmd = None
        else:
            cmd = None
        target = ui.UITarget(
            name=canonical_target_name(kind, surface, tech),
            technology=tech,
            kind=kind,
            surface=surface,
            root=target_root,
            command=cmd,
        )
        rank_tuple = (0 if cmd is not None else 1, _cand_sort_key(best))
        full_key = (target_root, surface, kind, tech)
        prev = by_full_key.get(full_key)
        if prev is None or rank_tuple < prev[0]:
            by_full_key[full_key] = (rank_tuple, target)

    resolved_targets = [pair[1] for pair in by_full_key.values()]
    keys_with_cmd = {(t.root, t.surface, t.kind) for t in resolved_targets if t.command is not None}
    targets = [
        t for t in resolved_targets
        if t.command is not None or (t.root, t.surface, t.kind) not in keys_with_cmd
    ]
    targets.sort(key=lambda t: (t.root, t.surface, t.kind, t.technology, t.name or ""))
    gaps = [
        ui.Gap(
            kind="no_start_command",
            detail=f"{t.name} ({t.surface}) in {t.root} has no CLI start command declared",
        )
        for t in targets
        if t.command is None
    ]
    gaps.sort(key=lambda g: (g.kind, g.detail))
    return targets, gaps


def _select_and_fetch_files(
    repo: str,
    commit: str,
    paths: list[str],
    modules: list[ModuleRecord],
    edges: list[ui.ModuleEdge],
    stack: list[ui.StackEntry],
    cache_dir: Path,
    *,
    allow_fetch: bool,
) -> tuple[tuple[ui.ModuleNode, ...], tuple[ui.ModuleEdge, ...], list[str], list[ui.FileSnippet]]:
    mod_nodes = ui_packet.bound_modules([m.node for m in modules])
    bounded_edges = ui_packet.bound_edges(edges, mod_nodes)
    ui_roots = ui_packet.ui_module_roots(mod_nodes)
    manifests = {m.manifest for m in mod_nodes if m.manifest}
    all_candidates_set = set(paths) | set(ROOT_PROBES)

    candidates = [
        (ui_packet.file_rank_key(rel, tier, ui_roots), rel)
        for rel in all_candidates_set
        if (tier := ui_packet.path_tier(rel, manifests, ui_roots)) is not None
    ]
    candidates.sort()
    path_set = set(paths)
    non_tiered = sorted(
        (len(PurePosixPath(rel).parts) - 1, rel)
        for rel in path_set
        if not _is_secret_path(rel) and ui_packet.path_tier(rel, manifests, ui_roots) is None
    )
    kept_paths = sorted(ui_packet.select_budgeted_paths(
        [rel for _, rel in candidates if rel in path_set],
        [rel for _, rel in non_tiered],
    ))

    def _read_remote(rel: str) -> str | None:
        return _fetch_text(repo, commit, rel, cache_dir, allow_fetch=allow_fetch)

    snippets = ui_packet.select_budgeted_snippets(
        [rel for _, rel in candidates],
        _read_remote,
        stack=stack,
        modules=mod_nodes,
        edges=bounded_edges,
        paths=kept_paths,
    )
    return mod_nodes, bounded_edges, kept_paths, snippets


def _check_grounding(packet: ui.ContextPacket, targets: list[ui.UITarget]) -> dict[str, int]:
    prompt = ui.compact_prompt(packet)
    total = 0
    grounded = 0
    valid = 0
    for t in targets:
        if t.command is None:
            continue
        total += 1
        if ui.prompt_command_grounded(t.command.argv, prompt):
            grounded += 1
        if ui.validate_command(t.command, context=packet) is None:
            valid += 1
    return {"commands_total": total, "commands_grounded": grounded, "commands_valid": valid}


def build_case(case_dir: Path, cache_root: Path, *, allow_fetch: bool) -> dict | None:
    daodan_files = sorted(case_dir.glob("*.daodan"))
    commands_file = case_dir / "commands.json"
    source_file = case_dir / "source.json"
    if not daodan_files or not commands_file.is_file() or not source_file.is_file():
        return None
    source = json.loads(source_file.read_text(encoding="utf-8"))
    commands_doc = json.loads(commands_file.read_text(encoding="utf-8"))
    modules, edges, stack, all_paths = _read_daodan_graph(daodan_files[0])
    mod_nodes, bounded_edges, kept_paths, snippets = _select_and_fetch_files(
        str(source.get("repo") or ""),
        str(source.get("commit") or ""),
        all_paths,
        modules,
        edges,
        stack,
        cache_root / case_dir.name / str(source.get("commit") or "unknown")[:12],
        allow_fetch=allow_fetch,
    )
    catalog_by_key = {(m.node.name, m.node.root): m.catalog_techs for m in modules}
    bounded_records = [
        ModuleRecord(node=node, catalog_techs=catalog_by_key.get((node.name, node.root), frozenset()))
        for node in mod_nodes
    ]
    packet = ui.ContextPacket(
        stack=tuple(stack),
        modules=mod_nodes,
        edges=bounded_edges,
        paths=tuple(kept_paths),
        files=tuple(snippets),
    )
    targets, gaps = _extract_targets(case_dir.name, commands_doc, bounded_records, stack, packet)
    expected = {
        "schema": ui.SCHEMA,
        "targets": [t.to_dict() for t in targets],
        "gaps": [g.to_dict() for g in gaps],
    }
    grounding = _check_grounding(packet, targets)
    packet_dict = packet.to_dict()
    chars = len(json.dumps(packet_dict, ensure_ascii=False))
    return {
        "schema": DATASET_SCHEMA,
        "id": case_dir.name,
        "repo": source.get("repo"),
        "commit": source.get("commit"),
        "input": packet_dict,
        "output": expected,
        "meta": {
            "source": "examples",
            "modules": len(mod_nodes),
            "files_included": len(snippets),
            "targets": len(targets),
            "surfaces": sorted({t.surface for t in targets}),
            "input_chars": chars,
            "est_tokens": chars // 4,
            **grounding,
        },
    }


def build_curated_case(spec: dict, cache_root: Path, *, allow_fetch: bool) -> dict:
    """Build one dataset record from a verified `curated.json` entry by fetching its pinned manifests."""
    cid = str(spec["id"])
    repo = str(spec["repo"])
    commit = str(spec["commit"])
    mod_records = [
        ModuleRecord(
            node=ui.ModuleNode.from_dict(m),
            catalog_techs=frozenset(t.lower() for t in (m.get("technologies") or ())),
        )
        for m in spec.get("modules", ())
    ]
    edges = [ui.ModuleEdge.from_dict(e) for e in spec.get("edges", ())]
    signs_by_tech: dict[str, list[ui.StackSign]] = {str(t).lower(): [] for t in spec.get("stack", ())}
    for mr in mod_records:
        for tech in mr.node.technologies:
            signs_by_tech.setdefault(tech.lower(), []).append(
                ui.StackSign(sign="package", value=tech.lower(), path=mr.node.manifest)
            )
    stack = list(ui.normalize_stack([
        ui.StackEntry(id=ident, signs=tuple(signs)) for ident, signs in sorted(signs_by_tech.items())
    ]))
    mod_nodes, bounded_edges, kept_paths, snippets = _select_and_fetch_files(
        repo,
        commit,
        list(spec.get("paths", ())),
        mod_records,
        edges,
        stack,
        cache_root / cid / commit[:12],
        allow_fetch=allow_fetch,
    )
    packet = ui.ContextPacket(
        stack=tuple(stack),
        modules=mod_nodes,
        edges=bounded_edges,
        paths=tuple(kept_paths),
        files=tuple(snippets),
    )
    files_corpus = _files_corpus(packet)
    prompt_text = ui.compact_prompt(packet)
    by_full_key: dict[tuple[str, str, str, str], ui.UITarget] = {}
    for t in spec.get("targets", ()):
        tech = _canonical_tech(str(t["technology"]))
        kind = str(t["kind"])
        surface = _canonical_surface(str(t["surface"]), tech)
        root = str(t.get("root", "."))
        raw_cmd = t.get("command")
        cmd = None
        if raw_cmd is not None:
            argv = tuple(raw_cmd["argv"])
            port = _grounded_port(raw_cmd.get("port"), surface, argv, files_corpus)
            cmd = ui.StartCommand(argv=argv, cwd=raw_cmd.get("cwd", "."), port=port)
            if ui.validate_command(cmd, context=packet) is not None or not ui.prompt_command_grounded(cmd.argv, prompt_text):
                cmd = None
        target = ui.UITarget(
            name=canonical_target_name(kind, surface, tech),
            technology=tech,
            kind=kind,
            surface=surface,
            root=root,
            command=cmd,
        )
        full_key = (root, surface, kind, tech)
        if full_key not in by_full_key or (by_full_key[full_key].command is None and cmd is not None):
            by_full_key[full_key] = target

    targets = sorted(by_full_key.values(), key=lambda t: (t.root, t.surface, t.kind, t.technology, t.name or ""))
    gaps = sorted(
        [
            ui.Gap(
                kind="no_start_command",
                detail=f"{t.name} ({t.surface}) in {t.root} has no CLI start command declared",
            )
            for t in targets
            if t.command is None
        ],
        key=lambda g: (g.kind, g.detail),
    )
    grounding = _check_grounding(packet, targets)
    packet_dict = packet.to_dict()
    chars = len(json.dumps(packet_dict, ensure_ascii=False))
    return {
        "schema": DATASET_SCHEMA,
        "id": cid,
        "repo": repo,
        "commit": commit,
        "input": packet_dict,
        "output": {
            "schema": ui.SCHEMA,
            "targets": [t.to_dict() for t in targets],
            "gaps": [g.to_dict() for g in gaps],
        },
        "meta": {
            "source": "curated",
            "modules": len(mod_nodes),
            "files_included": len(snippets),
            "targets": len(targets),
            "surfaces": sorted({t.surface for t in targets}),
            "input_chars": chars,
            "est_tokens": chars // 4,
            **grounding,
        },
    }


_STRATUM_PRIORITY = ("tui", "webview", "windows", "desktop", "ios", "android", "no-ui", "web")


def _primary_stratum(record: dict) -> str:
    surfaces = record["meta"]["surfaces"]
    if not surfaces:
        return "no-ui"
    for rare in ("tui", "webview", "windows", "desktop", "ios", "android"):
        if rare in surfaces:
            return rare
    return "web"


def _repo_owner(record: dict) -> str | None:
    repo = record.get("repo")
    if not isinstance(repo, str) or not repo.strip():
        return None
    parsed = urllib.parse.urlparse(repo)
    if parsed.scheme != "https" or parsed.netloc not in ("github.com", "www.github.com"):
        return None
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    return parts[0].lower() if len(parts) >= 2 else None


def assign_splits(records: list[dict]) -> dict[str, list[dict]]:
    """Deterministic org-grouped stratified split (~70% train / 15% val / 15% test)."""
    by_owner: dict[str, list[dict]] = {}
    for rec in sorted(records, key=lambda r: r["id"]):
        owner_key = _repo_owner(rec) or f"id:{rec['id']}"
        by_owner.setdefault(owner_key, []).append(rec)

    by_stratum: dict[str, list[tuple[str, list[dict]]]] = {}
    for owner_key, owner_recs in sorted(by_owner.items()):
        strata = {_primary_stratum(r) for r in owner_recs}
        stratum = next(s for s in _STRATUM_PRIORITY if s in strata)
        by_stratum.setdefault(stratum, []).append((owner_key, owner_recs))

    splits: dict[str, list[dict]] = {"train": [], "val": [], "test": []}
    for stratum in sorted(by_stratum):
        groups = sorted(by_stratum[stratum], key=lambda item: hashlib.sha256(item[0].encode()).hexdigest())
        n = len(groups)
        if n == 1:
            splits["train"].extend(groups[0][1])
        elif n == 2:
            splits["train"].extend(groups[0][1])
            splits["test"].extend(groups[1][1])
        else:
            n_val = max(1, round(n * 0.15))
            n_test = max(1, round(n * 0.15))
            n_train = max(1, n - n_val - n_test)
            for _, recs in groups[:n_train]:
                splits["train"].extend(recs)
            for _, recs in groups[n_train : n_train + n_val]:
                splits["val"].extend(recs)
            for _, recs in groups[n_train + n_val :]:
                splits["test"].extend(recs)
    for split_name in splits:
        splits[split_name].sort(key=lambda r: r["id"])
    return splits


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def assign_train_val_with_frozen_test(
    non_test_records: list[dict],
    frozen_test: list[dict],
    existing_train_val: dict[str, set[str]] | None = None,
) -> tuple[dict[str, list[dict]], list[str]]:
    """Keep frozen test records untouched, drop test-org collisions, and split remaining into train/val."""
    frozen_orgs = {owner for r in frozen_test if (owner := _repo_owner(r)) is not None}
    skipped_collisions: list[str] = []
    eligible: list[dict] = []
    for rec in sorted(non_test_records, key=lambda r: r["id"]):
        owner = _repo_owner(rec)
        if owner is not None and owner in frozen_orgs:
            skipped_collisions.append(str(rec["id"]))
            continue
        eligible.append(rec)

    by_owner: dict[str, list[dict]] = {}
    for rec in eligible:
        owner_key = _repo_owner(rec) or f"id:{rec['id']}"
        by_owner.setdefault(owner_key, []).append(rec)

    existing_train = (existing_train_val or {}).get("train", set())
    existing_val = (existing_train_val or {}).get("val", set())
    splits: dict[str, list[dict]] = {"train": [], "val": [], "test": list(frozen_test)}
    unassigned_by_stratum: dict[str, list[tuple[str, list[dict]]]] = {}

    for owner_key, owner_recs in sorted(by_owner.items()):
        in_train = owner_key in existing_train
        in_val = owner_key in existing_val
        if in_train and not in_val:
            splits["train"].extend(owner_recs)
            continue
        if in_val and not in_train:
            splits["val"].extend(owner_recs)
            continue
        strata = {_primary_stratum(r) for r in owner_recs}
        stratum = next(s for s in _STRATUM_PRIORITY if s in strata)
        unassigned_by_stratum.setdefault(stratum, []).append((owner_key, owner_recs))

    for stratum in sorted(unassigned_by_stratum):
        groups = sorted(unassigned_by_stratum[stratum], key=lambda item: hashlib.sha256(item[0].encode()).hexdigest())
        n = len(groups)
        if n <= 2:
            for _, recs in groups:
                splits["train"].extend(recs)
        else:
            n_val = max(1, round(n * 0.18))
            n_train = max(1, n - n_val)
            for _, recs in groups[:n_train]:
                splits["train"].extend(recs)
            for _, recs in groups[n_train:]:
                splits["val"].extend(recs)

    for split_name in ("train", "val"):
        splits[split_name].sort(key=lambda r: r["id"])
    return splits, sorted(skipped_collisions)


def _allowed_tech_pool(packet: ui.ContextPacket) -> set[str]:
    pool = {e.id.lower() for e in packet.stack}
    for mod in packet.modules:
        pool.update(t.lower() for t in mod.technologies)
        pool.update(lib.lower() for lib in mod.libraries)
    return pool


def _lint_train_val_record(
    rec: dict,
    packet: ui.ContextPacket,
    split_name: str,
    lineno: int,
) -> list[str]:
    problems: list[str] = []
    cid = rec.get("id")
    prompt = ui.compact_prompt(packet)
    if len(prompt) > ui.PROMPT_MAX_CHARS:
        problems.append(f"{split_name}:{lineno} ({cid}): compact prompt exceeds {ui.PROMPT_MAX_CHARS} chars ({len(prompt)})")
    if "[truncated]" in prompt:
        problems.append(f"{split_name}:{lineno} ({cid}): compact prompt ends truncated")
    for snippet in packet.files:
        if not snippet.content.strip():
            continue
        if len(snippet.content) > ui.PROMPT_FILE_CHARS:
            problems.append(f"{split_name}:{lineno} ({cid}): snippet {snippet.path} exceeds {ui.PROMPT_FILE_CHARS} chars")
        if f"=== {snippet.path} ===" not in prompt:
            problems.append(f"{split_name}:{lineno} ({cid}): file {snippet.path} dropped from 20k prompt")

    allowed_techs = _allowed_tech_pool(packet)
    raw_targets = rec["output"].get("targets", ())
    raw_gaps = rec["output"].get("gaps", ())
    seen_full_keys: Counter[tuple[str, str, str, str]] = Counter()
    by_gate_key: dict[tuple[str, str, str], list[object]] = {}
    null_cmds = 0

    for tgt in raw_targets:
        for forbidden in ("origin", "script", "remedy"):
            if forbidden in tgt:
                problems.append(f"{split_name}:{lineno} ({cid}): forbidden target key {forbidden!r}")
        if tgt.get("name") not in CLOSED_TARGET_NAMES:
            problems.append(f"{split_name}:{lineno} ({cid}): non-canonical target name {tgt.get('name')!r}")
        tech = str(tgt.get("technology", "")).lower()
        if tech not in allowed_techs:
            problems.append(f"{split_name}:{lineno} ({cid}): technology {tech!r} outside STACK/MODULES")
        cmd = tgt.get("command")
        if cmd is None:
            null_cmds += 1
        elif not ui.prompt_command_grounded(cmd["argv"], prompt):
            problems.append(f"{split_name}:{lineno} ({cid}): command {cmd['argv']!r} not grounded in 20k prompt")
        full_key = (tgt["root"], tgt["surface"], tgt["kind"], tech)
        seen_full_keys[full_key] += 1
        by_gate_key.setdefault((tgt["root"], tgt["surface"], tgt["kind"]), []).append(cmd)

    for full_key, count in seen_full_keys.items():
        if count > 1:
            problems.append(f"{split_name}:{lineno} ({cid}): duplicate target key {full_key}")
    for gate_key, cmds in by_gate_key.items():
        if len(cmds) > 1 and any(c is None for c in cmds):
            problems.append(f"{split_name}:{lineno} ({cid}): duplicate gate key {gate_key} includes command=null")

    target_sort_keys = [
        (t["root"], t["surface"], t["kind"], t["technology"], t.get("name") or "")
        for t in raw_targets
    ]
    if target_sort_keys != sorted(target_sort_keys):
        problems.append(f"{split_name}:{lineno} ({cid}): targets not canonically sorted")

    no_start_gaps = [g for g in raw_gaps if g.get("kind") == "no_start_command"]
    if null_cmds != len(no_start_gaps) or len(raw_gaps) != len(no_start_gaps):
        problems.append(f"{split_name}:{lineno} ({cid}): null commands ({null_cmds}) != no_start_command gaps ({len(no_start_gaps)})")
    for gap in raw_gaps:
        if "remedy" in gap:
            problems.append(f"{split_name}:{lineno} ({cid}): forbidden gap key 'remedy'")
    gap_sort_keys = [(g["kind"], g["detail"]) for g in raw_gaps]
    if gap_sort_keys != sorted(gap_sort_keys):
        problems.append(f"{split_name}:{lineno} ({cid}): gaps not canonically sorted")
    return problems


def validate_dataset(out_dir: Path) -> list[str]:
    """Validate schema, encoding, anti-leakage, target invariants, train/val lint rules, and disjoint splits."""
    problems: list[str] = []
    all_path = out_dir / "all.jsonl"
    if not all_path.is_file():
        return [f"missing {all_path}"]
    for fname in ("all.jsonl", "train.jsonl", "val.jsonl", "test.jsonl"):
        fpath = out_dir / fname
        if fpath.is_file():
            raw = fpath.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                problems.append(f"{fname}: UTF-8 BOM is not allowed")
            if b"\r\n" in raw:
                problems.append(f"{fname}: CRLF line endings are not allowed")

    seen_ids: dict[str, str] = {}
    seen_owners: dict[str, tuple[str, str]] = {}
    for split_name in ("train", "val", "test"):
        split_file = out_dir / f"{split_name}.jsonl"
        if not split_file.is_file():
            problems.append(f"missing {split_file}")
            continue
        for lineno, line in enumerate(split_file.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            cid = rec.get("id")
            if cid in seen_ids:
                problems.append(f"leakage: {cid} appears in both {seen_ids[cid]} and {split_name}")
            seen_ids[cid] = split_name
            owner = _repo_owner(rec)
            if owner is not None:
                prev = seen_owners.get(owner)
                if prev is not None and prev[0] != split_name:
                    problems.append(
                        f"org-split-leakage: owner {owner} appears in {prev[0]} ({prev[1]}) and {split_name} ({cid})"
                    )
                seen_owners.setdefault(owner, (split_name, str(cid)))
            try:
                packet = ui.normalize_context(rec["input"])
            except ValueError as err:
                problems.append(f"{split_name}:{lineno} ({cid}): invalid input ContextPacket: {err}")
                packet = None
            for mod in rec["input"].get("modules", ()):
                if "start" in mod or "test" in mod:
                    problems.append(f"{split_name}:{lineno} ({cid}): leakage field start/test in module {mod.get('name')}")
            files_corpus = _files_corpus(packet)
            for snippet in (packet.files if packet is not None else ()):
                if PurePosixPath(snippet.path.lower()).name in ("package.json", "composer.json"):
                    if _parse_json_object(snippet.content) is None:
                        problems.append(f"{split_name}:{lineno} ({cid}): truncated/invalid JSON in {snippet.path}")
            for tgt in rec["output"].get("targets", ()):
                try:
                    cmd = tgt.get("command")
                    start_cmd = None if cmd is None else ui.StartCommand(
                        argv=tuple(cmd["argv"]), cwd=cmd["cwd"], port=cmd.get("port")
                    )
                    ui.UITarget(
                        name=tgt.get("name"),
                        technology=tgt["technology"],
                        kind=tgt["kind"],
                        surface=tgt["surface"],
                        root=tgt["root"],
                        command=start_cmd,
                    )
                    if start_cmd is not None and packet is not None:
                        reason = ui.validate_command(start_cmd, context=packet)
                        if reason is not None:
                            problems.append(
                                f"{split_name}:{lineno} ({cid}): invalid start command {list(start_cmd.argv)!r}: {reason}"
                            )
                        if _has_unrunnable_arg(start_cmd.argv, strict=(split_name in ("train", "val"))):
                            problems.append(
                                f"{split_name}:{lineno} ({cid}): placeholder/container arg in {list(start_cmd.argv)!r}"
                            )
                        if start_cmd.port is not None and _grounded_port(
                            start_cmd.port, tgt["surface"], start_cmd.argv, files_corpus
                        ) is None:
                            problems.append(
                                f"{split_name}:{lineno} ({cid}): ungrounded port {start_cmd.port} in {tgt.get('name')}"
                            )
                except (KeyError, ValueError) as err:
                    problems.append(f"{split_name}:{lineno} ({cid}): invalid UITarget: {err}")
            if split_name in ("train", "val") and packet is not None:
                problems.extend(_lint_train_val_record(rec, packet, split_name, lineno))
    return problems


def write_jsonl(path: Path, records: list[dict]) -> None:
    lines = [json.dumps(rec, ensure_ascii=False) for rec in records]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8", newline="\n")


def _compute_train_val_lint_stats(train_val: list[dict]) -> dict[str, int]:
    truncated = 0
    tech_outside = 0
    ungrounded = 0
    dup_keys = 0
    for rec in train_val:
        packet = ui.normalize_context(rec["input"])
        prompt = ui.compact_prompt(packet)
        if "[truncated]" in prompt or len(prompt) > ui.PROMPT_MAX_CHARS or any(
            f.content.strip() and f"=== {f.path} ===" not in prompt for f in packet.files
        ):
            truncated += 1
        allowed_techs = _allowed_tech_pool(packet)
        seen: Counter[tuple[str, str, str, str]] = Counter()
        for tgt in rec["output"].get("targets", ()):
            tech = str(tgt["technology"]).lower()
            if tech not in allowed_techs:
                tech_outside += 1
            cmd = tgt.get("command")
            if cmd is not None and not ui.prompt_command_grounded(cmd["argv"], prompt):
                ungrounded += 1
            seen[(tgt["root"], tgt["surface"], tgt["kind"], tech)] += 1
        dup_keys += sum(cnt - 1 for cnt in seen.values() if cnt > 1)
    return {
        "prompt_truncated_train_val": truncated,
        "tech_outside_train_val": tech_outside,
        "prompt_ungrounded_train_val": ungrounded,
        "dup_keys_train_val": dup_keys,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build and validate the daodan.ui training dataset.")
    parser.add_argument("--examples", type=Path, default=REPO_ROOT / "examples", help="Path to examples/ corpus.")
    parser.add_argument("--curated", type=Path, default=Path(__file__).resolve().parent / "curated.json", help="Curated repos JSON.")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent, help="Output dataset directory.")
    parser.add_argument("--no-fetch", action="store_true", help="Use local cache only; do not fetch from GitHub.")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent HTTPS fetch workers.")
    parser.add_argument("--check", action="store_true", help="Validate existing JSONL files without rebuilding.")
    parser.add_argument("--rebuild-test", action="store_true", help="Rebuild all splits including test.jsonl (default keeps test.jsonl frozen).")
    args = parser.parse_args(argv)

    if args.check:
        problems = validate_dataset(args.out)
        if problems:
            for item in problems:
                sys.stderr.write(f"{item}\n")
            return 1
        sys.stdout.write("ok\n")
        return 0

    test_path = args.out / "test.jsonl"
    freeze_test = (not args.rebuild_test) and test_path.is_file()
    frozen_test_bytes = test_path.read_bytes() if freeze_test else b""
    frozen_test_records = _read_jsonl(test_path) if freeze_test else []
    frozen_test_ids = {str(r["id"]) for r in frozen_test_records}
    existing_train_val: dict[str, set[str]] = {"train": set(), "val": set()}
    if freeze_test:
        for sp in ("train", "val"):
            sp_path = args.out / f"{sp}.jsonl"
            if sp_path.is_file():
                for rec in _read_jsonl(sp_path):
                    owner_key = _repo_owner(rec) or f"id:{rec['id']}"
                    existing_train_val[sp].add(owner_key)

    case_dirs = [
        p for p in sorted(args.examples.iterdir())
        if p.is_dir() and p.name not in frozen_test_ids
    ]
    curated_cases = (
        [
            spec for spec in json.loads(args.curated.read_text(encoding="utf-8")).get("cases", [])
            if str(spec.get("id")) not in frozen_test_ids
        ]
        if args.curated and args.curated.is_file()
        else []
    )
    cache_root = args.out / ".cache"
    records_by_id: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(build_case, d, cache_root, allow_fetch=not args.no_fetch) for d in case_dirs]
        futures += [pool.submit(build_curated_case, spec, cache_root, allow_fetch=not args.no_fetch) for spec in curated_cases]
        for fut in as_completed(futures):
            rec = fut.result()
            if rec is not None:
                cid = rec["id"]
                if cid not in records_by_id or rec["meta"]["source"] == "examples":
                    records_by_id[cid] = rec

    built_records = [records_by_id[k] for k in sorted(records_by_id)]
    args.out.mkdir(parents=True, exist_ok=True)
    skipped_collisions: list[str] = []
    if freeze_test:
        splits, skipped_collisions = assign_train_val_with_frozen_test(
            built_records, frozen_test_records, existing_train_val=existing_train_val
        )
        for split_name in ("train", "val"):
            write_jsonl(args.out / f"{split_name}.jsonl", splits[split_name])
        if test_path.read_bytes() != frozen_test_bytes:
            raise RuntimeError("frozen test.jsonl was unexpectedly modified")
        records = sorted([*splits["train"], *splits["val"], *splits["test"]], key=lambda r: r["id"])
        write_jsonl(args.out / "all.jsonl", records)
    else:
        records = built_records
        splits = assign_splits(records)
        write_jsonl(args.out / "all.jsonl", records)
        for split_name, split_records in splits.items():
            write_jsonl(args.out / f"{split_name}.jsonl", split_records)

    surfaces = Counter(t["surface"] for r in records for t in r["output"]["targets"])
    kinds = Counter(t["kind"] for r in records for t in r["output"]["targets"])
    tokens = sorted(r["meta"]["est_tokens"] for r in records)
    cmds_total = sum(r["meta"]["commands_total"] for r in records)
    cmds_grounded = sum(r["meta"]["commands_grounded"] for r in records)
    cmds_valid = sum(r["meta"]["commands_valid"] for r in records)
    test_sha256 = hashlib.sha256(test_path.read_bytes()).hexdigest() if test_path.is_file() else ""
    lint_stats = _compute_train_val_lint_stats([*splits["train"], *splits["val"]])
    report = {
        "schema": DATASET_SCHEMA,
        "projects": len(records),
        "no_ui_projects": sum(1 for r in records if not r["output"]["targets"]),
        "targets": sum(r["meta"]["targets"] for r in records),
        "targets_without_command": sum(1 for r in records for t in r["output"]["targets"] if t["command"] is None),
        "surfaces": dict(surfaces.most_common()),
        "kinds": dict(kinds.most_common()),
        "splits": {k: len(v) for k, v in splits.items()},
        "files_fetched_total": sum(r["meta"]["files_included"] for r in records),
        "commands_total": cmds_total,
        "commands_grounded": cmds_grounded,
        "grounding_pct": round(100.0 * cmds_grounded / cmds_total, 1) if cmds_total else 100.0,
        "commands_valid": cmds_valid,
        "valid_pct": round(100.0 * cmds_valid / cmds_total, 1) if cmds_total else 100.0,
        "est_tokens_p50": tokens[len(tokens) // 2] if tokens else 0,
        "est_tokens_p90": tokens[int(len(tokens) * 0.9)] if tokens else 0,
        "est_tokens_max": tokens[-1] if tokens else 0,
        "test_sha256": test_sha256,
        "skipped_test_org_collisions": skipped_collisions,
        **lint_stats,
    }
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    problems = validate_dataset(args.out)
    if problems:
        for item in problems:
            sys.stderr.write(f"{item}\n")
        return 1
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
