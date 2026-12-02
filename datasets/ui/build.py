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

DATASET_SCHEMA = "daodan/ui-dataset/v1"
USER_AGENT = "daodan-ui-dataset-builder"
MAX_FILE_BYTES = 512 * 1024
MAX_FILES_CHARS = 24_000
MAX_FILES_PER_CASE = 28
MAX_PATHS_PER_CASE = 100
MAX_README_CHARS = 3_200
MAX_GENERIC_CHARS = 2_400
MAX_COMPOSE_CHARS = 3_600
MAX_PBXPROJ_CHARS = 600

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
    "histoire.config.", "docker-compose", "compose.", "dockerfile",
)
DOC_NAMES = frozenset({"readme.md", "readme.rst", "contributing.md", "development.md"})
ROOT_PROBES = ("README.md", "README.rst", "Makefile", "compose.yml", "docker-compose.yml", "package.json")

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
        "qt", "qt6", "qt5", "gtk", "gtk4", "slint", "iced", "egui", "fyne",
        "javafx", "swing", "swiftui", "appkit", "tkinter", "customtkinter",
        "wxpython", "toga", "wpf", "winui", "winforms",
        "kotlin", "swift", "java", "rust", "cpp", "c++", "csharp", "dotnet",
    ),
    "windows": (
        "winui", "wpf", "winforms", "avalonia", "dotnet-maui", "tauri", "electron",
        "flutter", "qt", "dotnet",
    ),
    "tui": (
        "ratatui", "tui-rs", "textual", "bubbletea", "tview", "gocui", "ink", "urwid",
        "ftxui", "ncurses", "cursive", "cpp", "c++", "c", "rust", "go", "python",
    ),
    "web": (
        "nextjs", "nuxtjs", "sveltekit", "remixrun", "angular", "astro", "blazor", "gatsby",
        "vue", "sveltejs", "react", "expojs", "react-native", "solidjs", "qwik", "vite",
        "compose-multiplatform", "django", "rails", "laravel", "symfony", "phoenix",
        "spring-boot", "spring", "quarkus", "flask", "fastapi", "streamlit", "gradio",
        "nicegui", "reflex", "dash", "dotnet", "aspnet", "csharp", "express", "nestjs",
        "gin", "fiber", "ktor", "ejs", "kotlin", "go", "rust", "php", "ruby", "python",
        "javascript", "html",
    ),
}
_TECH_ALIASES: dict[str, str] = {
    "reactemail": "react-email",
    "qt6": "qt",
    "qt5": "qt",
    "gtk4": "gtk",
    "pyqt6": "pyqt",
    "pyqt5": "pyqt",
    "c++": "cpp",
    "compose-multiplatform": "compose",
}
_LANGUAGE_FALLBACKS = frozenset({
    "kotlin", "swift", "java", "rust", "cpp", "c++", "c", "csharp", "go", "php", "ruby",
    "python", "javascript", "html", "dotnet",
})
_WEBVIEW_SHELL_TECHS = frozenset({"tauri", "electron", "wails", "pywebview"})
COMMAND_WORDS = (
    "run", "dev", "start", "serve", "build", "up", "make", "gradlew", "mvn", "dotnet",
    "cargo", "flutter", "expo", "tauri", "electron", "yarn", "pnpm", "npm", "bun", "uv",
    "python", "mkdocs", "hugo", "storybook", "docker", "vite", "next", "nuxt", "ng ",
)
_RUN_DOC_WORDS = (
    "gradlew", "flutter run", "cargo run", "npm run", "npm start", "pnpm ", "yarn ",
    "uv run", "dotnet run", "go run", "manage.py", "storybook", "tauri dev", "wails dev",
    "docker compose up", "docker-compose up", "make serve", "make dev", "make start",
    "artisan serve", "rails s", "mix phx.server", "vite", "next dev", "nuxt dev",
)
_START_SCRIPT_HINTS = (
    "dev", "start", "serve", "storybook", "ladle", "histoire", "preview", "docs",
    "tauri", "electron", "wails", "android", "ios", "web", "mobile", "email",
    "playground", "vite", "next", "nuxt", "astro", "expo", "cap", "frontend",
    "backend", "client", "app", "studio", "ui",
)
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
    "flutter", "expo", "java",
})
_PLACEHOLDER_RE = re.compile(r"<[a-z0-9 _.-]+>|\$\{|/absolute/path/to/")
_CONTAINER_PATH_PREFIXES = ("/app/", "/opt/", "/root/", "/home/", "/usr/", "/etc/", "/var/", "@/")
_SCRIPT_EXTS = (".sh", ".bat", ".cmd", ".ps1", ".py", ".js", ".mjs", ".cjs")
_JS_RUNNERS = ("yarn", "pnpm", "bun", "npm")
_PRIMARY_IFACE_NAMES = frozenset({
    "web app", "web application", "web ui", "web client", "frontend", "app", "desktop app", "mobile app",
})
_NOISE_DIR_PARTS = frozenset({
    "test", "tests", "__tests__", "fixtures", "__fixtures__", "e2e", "benchmarks", "benchmark",
    "plop", "templates", "terraform", "infra", "adapters", "sdk",
})
_UI_DIR_PARTS = frozenset({
    "apps", "app", "web", "webui", "frontend", "client", "ui", "desktop", "mobile",
    "docs", "site", "website", "studio", "playground", "dashboard",
})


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


def _is_secret_path(rel: str) -> bool:
    name = PurePosixPath(rel.lower()).name
    if name.startswith(".env") and "example" not in name and "sample" not in name:
        return True
    return any(tok in name for tok in (".pem", ".key", "id_rsa", "credentials.json"))


def _path_tier(rel: str, manifests: set[str]) -> int | None:
    """Return fetch priority tier 1..4 for a repo path, or None if not relevant for UI start detection."""
    if _is_secret_path(rel):
        return None
    p = PurePosixPath(rel)
    lower = rel.lower()
    name = p.name.lower()
    parts_l = tuple(part.lower() for part in p.parts[:-1])
    depth = len(parts_l)
    is_noise = any(part in _NOISE_DIR_PARTS for part in parts_l)
    is_ui_cfg = (
        name in UI_CONFIG_NAMES
        or name.startswith(UI_CONFIG_PREFIXES)
        or (name.startswith("tauri.") and name.endswith((".json", ".json5", ".toml")))
        or ".storybook/main." in lower
    )
    is_manifest = (
        rel in manifests
        or name in MANIFEST_NAMES
        or name == "launchsettings.json"
        or name.endswith((".csproj", ".fsproj", ".sln", ".slnx"))
    )
    is_orch = name in ORCHESTRATION_NAMES or name.startswith(("procfile", "dockerfile", "compose.", "docker-compose"))

    if name in DOC_NAMES and depth == 0:
        return 1  # Root README/CONTRIBUTING/development.md always fits first
    if not is_noise and depth <= 1 and (
        name in ORCHESTRATION_NAMES or name.startswith(("procfile", "compose.", "docker-compose")) or is_ui_cfg
    ):
        return 1
    if not is_noise and (
        (is_manifest and depth == 0)
        or rel in manifests
        or name == "launchsettings.json"
        or (is_ui_cfg and depth == 2)
    ):
        return 2
    if not is_noise and (is_manifest or is_ui_cfg or is_orch):
        return 3
    if (name in DOC_NAMES and depth <= 2 and not is_noise) or is_manifest or is_ui_cfg:
        return 4
    return None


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


def _prune_scripts_to_fit(slim: dict[str, object], scripts: dict[str, object]) -> str:
    """Keep start/UI scripts first, then remaining scripts, guaranteeing valid JSON <= MAX_GENERIC_CHARS."""
    base = {k: v for k, v in slim.items() if k != "scripts"}
    priority: list[tuple[str, object]] = []
    other: list[tuple[str, object]] = []
    for k, v in scripts.items():
        hay = f"{k} {v}".lower()
        (priority if any(h in hay for h in _START_SCRIPT_HINTS) else other).append((k, v))
    kept: dict[str, object] = {}
    for k, v in (*priority, *other):
        trial = {**base, "scripts": {**kept, k: v}}
        if len(json.dumps(trial, ensure_ascii=False, separators=(",", ":"))) <= MAX_GENERIC_CHARS:
            kept[k] = v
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


def _trim_package_json(text: str) -> str:
    return _trim_json_manifest(
        text,
        ("name", "private", "packageManager", "main", "bin", "workspaces", "scripts"),
        ("dependencies", "devDependencies"),
    )


def _trim_composer_json(text: str) -> str:
    return _trim_json_manifest(
        text,
        ("name", "type", "bin", "scripts"),
        ("require", "require-dev"),
    )


def _trim_dockerfile(text: str) -> str:
    kept = [
        line for line in text.splitlines()
        if line.strip().upper().startswith(("FROM ", "WORKDIR ", "EXPOSE ", "ENV ", "ENTRYPOINT", "CMD"))
    ]
    return "\n".join(kept)[:MAX_GENERIC_CHARS]


def _trim_xml_manifest(text: str) -> str:
    """Keep compact build/output/plugin/dependency signals from `.csproj` and `pom.xml`."""
    interesting = (
        "outputtype", "targetframework", "usemaui", "usewinui", "usewpf", "usewindowsforms",
        "sdk=", "packagereference", "projectreference", "artifactid", "groupid", "plugin",
        "mainclass", "spring-boot", "quarkus", "module>", "assemblyname",
    )
    kept = [line.strip() for line in text.splitlines() if any(tok in line.lower() for tok in interesting)]
    return ("\n".join(kept) or text)[:1_400]


def _trim_pbxproj(text: str) -> str:
    """Extract only high-signal Xcode platform/product settings instead of raw UUID plist blocks."""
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


def _trim_doc(text: str) -> str:
    """Keep headings and command-bearing lines/code blocks, prioritizing run/dev commands over install blocks."""
    run_chunks: list[str] = []
    other_chunks: list[str] = []
    in_fence = False
    fence_buf: list[str] = []
    last_heading: str | None = None

    def emit(chunk: str) -> None:
        nonlocal last_heading
        low = chunk.lower()
        target = run_chunks if any(w in low for w in _RUN_DOC_WORDS) else other_chunks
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


def _trim_file(rel: str, text: str) -> str:
    name = PurePosixPath(rel).name.lower()
    if name == "package.json":
        return _trim_package_json(text)
    if name == "composer.json":
        return _trim_composer_json(text)
    if name.startswith("dockerfile"):
        return _trim_dockerfile(text)
    if name == "pom.xml" or name.endswith((".csproj", ".fsproj")):
        return _trim_xml_manifest(text)
    if name.endswith(".pbxproj"):
        return _trim_pbxproj(text)
    if name in DOC_NAMES:
        return _trim_doc(text)
    if name.startswith(("compose.", "docker-compose")):
        return text[:MAX_COMPOSE_CHARS]
    return text[:MAX_GENERIC_CHARS]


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
        "documentation", "docs site", "api docs", "api reference", "handbook", "blog site",
        "docusaurus", "mkdocs", "mintlify", "hugo", "docsify", "vitepress", "scalar",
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


def _has_unrunnable_arg(argv: tuple[str, ...]) -> bool:
    for word in argv:
        low = word.lower()
        if _PLACEHOLDER_RE.search(low):
            return True
        if low.startswith(_CONTAINER_PATH_PREFIXES):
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
    return _TECH_ALIASES.get(tech.lower(), tech.lower())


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
    in_files: bool = True,
    decl_in_files: bool = True,
) -> tuple:
    decl_path, decl_line = _parse_decl_location(cand.declared_in)
    has_placeholder = _has_unrunnable_arg(cand.argv)
    is_docker_cli = bool(cand.argv) and cand.argv[0] in ("docker", "kubectl", "nix")
    is_preview = "preview" in cand.argv
    is_workspace_forward = ("workspace" in cand.argv or "--filter" in cand.argv or "-r" in cand.argv) and cand.root == "."
    if any(k in decl_path for k in (
        "package.json", "composer.json", "pyproject.toml", "cargo.toml", "pom.xml", "build.gradle",
        ".desktop", ".csproj", "makefile", "justfile", "taskfile", "tauri.conf", "pubspec.yaml",
        "procfile", "cmakelists.txt", "mix.exs", "gemfile", "go.mod",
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
        0 if in_files else 1,
        0 if decl_in_files else 1,
        0 if cand.grade == "dichiarato" else 1,
        1 if cand.whole_system else 0,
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
    by_root = [m for m in modules if m.node.root == cand.root]
    if len(by_root) == 1:
        return by_root[0]
    if cand.unit:
        by_name = [m for m in modules if m.node.name == cand.unit]
        if len(by_name) == 1:
            return by_name[0]
    return by_root[0] if by_root else None


def _pick_surface_tech(surface: str, pool: set[str], *, allow_language: bool) -> str | None:
    for tech in SURFACE_TECHS.get(surface, ()):
        if not allow_language and tech in _LANGUAGE_FALLBACKS:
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
        local_pool.update(lang.lower() for lang in matched.node.languages)
    repo_pool = {e.id.lower() for e in stack} | {
        t.lower()
        for m in modules
        for t in (*m.node.technologies, *m.catalog_techs, *m.node.libraries, *m.node.languages)
    }
    joined = " ".join(cand.argv).lower()

    for idx, pool in enumerate((local_pool, repo_pool)):
        if kind == "workbench":
            for tech in WORKBENCH_TECHS:
                if tech in pool or tech in joined:
                    return _canonical_tech(tech)
        if kind == "docs":
            for tech in DOCS_TECHS:
                if tech in pool or tech in joined:
                    return _canonical_tech(tech)
        if (hit := _pick_surface_tech(cand.surface, pool, allow_language=False)) is not None:
            return hit
        if idx == 0 and cand.surface == "webview" and local_pool:
            if (web_hit := _pick_surface_tech("web", local_pool, allow_language=False)) is not None:
                return web_hit
    for pool in (local_pool, repo_pool):
        if (hit := _pick_surface_tech(cand.surface, pool, allow_language=True)) is not None:
            return hit
    for tech in (*WORKBENCH_TECHS, *DOCS_TECHS, *SURFACE_TECHS.get(cand.surface, ())):
        if len(tech) >= 4 and tech in joined:
            return _canonical_tech(tech)
    if cand.argv:
        raw_head = cand.argv[0]
        head = PurePosixPath(raw_head).name.lstrip("./").lower()
        is_script_path = ("/" in raw_head or "\\" in raw_head or head.endswith(_SCRIPT_EXTS))
        if head and not is_script_path and head not in RUNNERS_NOT_TECH:
            return _canonical_tech(head)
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
    targets: list[ui.UITarget] = []
    gaps: list[ui.Gap] = []
    seen_targets: set[tuple[str, str, str, object]] = set()
    for (iface_name, raw_surface), cands in sorted(
        grouped.items(),
        key=lambda item: (0 if item[0][0].lower() in _PRIMARY_IFACE_NAMES else 1, item[0][0], item[0][1]),
    ):
        best = min(
            cands,
            key=lambda c: _command_rank(
                c,
                valid=_is_valid_candidate(c, packet),
                in_files=_cmd_in_files(c.argv, files_corpus),
                decl_in_files=(not packet_paths) or (_parse_decl_location(c.declared_in)[0] in packet_paths),
            ),
        )
        matched = _match_module(best, modules)
        kind = _classify_kind(best.interface, "", best.argv)
        tech = _resolve_technology(best, kind, matched, modules, stack)
        kind = _classify_kind(best.interface, tech, best.argv)
        surface = _canonical_surface(raw_surface, tech)
        target_root = matched.node.root if (matched is not None and matched.node.root != ".") else best.root
        if best.argv and not _has_unrunnable_arg(best.argv):
            port = _grounded_port(best.port, surface, best.argv, files_corpus) if packet is not None else best.port
            cmd: ui.StartCommand | None = ui.StartCommand(argv=best.argv, cwd=best.root, port=port)
            if packet is not None and ui.validate_command(cmd, context=packet) is not None:
                cmd = None
        else:
            cmd = None
        dedup_key = _dedup_signature(target_root, surface, kind, cmd)
        if dedup_key in seen_targets:
            continue
        seen_targets.add(dedup_key)
        targets.append(ui.UITarget(
            name=iface_name,
            technology=tech,
            kind=kind,
            surface=surface,
            root=target_root,
            command=cmd,
        ))
        if cmd is None:
            gaps.append(ui.Gap(
                kind="no_start_command",
                detail=f"{iface_name} ({surface}) in {target_root} has no CLI start command declared",
            ))
    return targets, gaps


def _select_and_fetch_files(
    repo: str,
    commit: str,
    paths: list[str],
    modules: list[ModuleRecord],
    cache_dir: Path,
    *,
    allow_fetch: bool,
) -> tuple[list[str], list[ui.FileSnippet]]:
    manifests = {m.node.manifest for m in modules if m.node.manifest}
    all_candidates_set = set(paths) | set(ROOT_PROBES)

    def _rank_key(rel: str, tier: int) -> tuple[int, int, int, int, str]:
        parts = PurePosixPath(rel).parts[:-1]
        depth = len(parts)
        has_ui_dir = any(part.lower() in _UI_DIR_PARTS for part in parts)
        return (tier, 0 if depth == 0 else 1, 0 if has_ui_dir else 1, depth, rel)

    candidates = [
        _rank_key(rel, tier)
        for rel in all_candidates_set
        if (tier := _path_tier(rel, manifests)) is not None
    ]
    candidates.sort()
    path_set = set(paths)
    non_tiered = sorted(
        (len(PurePosixPath(rel).parts) - 1, rel)
        for rel in path_set
        if not _is_secret_path(rel) and _path_tier(rel, manifests) is None
    )
    kept_paths = [rel for *_, rel in candidates if rel in path_set][:MAX_PATHS_PER_CASE]
    if len(kept_paths) < MAX_PATHS_PER_CASE:
        kept_paths.extend(rel for _, rel in non_tiered[: MAX_PATHS_PER_CASE - len(kept_paths)])

    snippets: list[ui.FileSnippet] = []
    budget = MAX_FILES_CHARS
    for *_, rel in candidates:
        if len(snippets) >= MAX_FILES_PER_CASE or budget <= 300:
            break
        text = _fetch_text(repo, commit, rel, cache_dir, allow_fetch=allow_fetch)
        if not text or not text.strip():
            continue
        trimmed = _trim_file(rel, text).strip()
        if not trimmed:
            continue
        if len(trimmed) > budget:
            if PurePosixPath(rel.lower()).name in ("package.json", "composer.json"):
                continue
            trimmed = trimmed[:budget]
        snippets.append(ui.FileSnippet(path=rel, content=trimmed))
        if rel not in kept_paths and len(kept_paths) < MAX_PATHS_PER_CASE:
            kept_paths.append(rel)
        budget -= len(trimmed)
    return sorted(set(kept_paths)), snippets


def _check_grounding(packet: ui.ContextPacket, targets: list[ui.UITarget]) -> dict[str, int]:
    corpus = "\n".join([
        *(f.path + "\n" + f.content for f in packet.files),
        *packet.paths,
        *(m.name + " " + m.root + " " + (m.tool or "") + " " + (m.manifest or "") + " " + " ".join(m.technologies)
          for m in packet.modules),
    ]).lower()
    total = 0
    grounded = 0
    valid = 0
    for t in targets:
        if t.command is None:
            continue
        total += 1
        words = [w.lower() for w in t.command.argv if w not in ("sh", "-c", "run", "--")]
        head = PurePosixPath(words[0]).name.lstrip("./") if words else ""
        tokens = [tok for w in words for tok in re.findall(r"[a-z0-9_.:@-]{3,}", w)]
        aliases = RUNNER_ALIASES.get(head, ())
        if any(tok in corpus for tok in tokens[:4]) or any(alias in corpus for alias in aliases):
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
    kept_paths, snippets = _select_and_fetch_files(
        str(source.get("repo") or ""),
        str(source.get("commit") or ""),
        all_paths,
        modules,
        cache_root / case_dir.name / str(source.get("commit") or "unknown")[:12],
        allow_fetch=allow_fetch,
    )
    packet = ui.ContextPacket(
        stack=tuple(stack),
        modules=tuple(m.node for m in modules),
        edges=tuple(edges),
        paths=tuple(kept_paths),
        files=tuple(snippets),
    )
    targets, gaps = _extract_targets(case_dir.name, commands_doc, modules, stack, packet)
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
            "modules": len(modules),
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
    kept_paths, snippets = _select_and_fetch_files(
        repo,
        commit,
        list(spec.get("paths", ())),
        mod_records,
        cache_root / cid / commit[:12],
        allow_fetch=allow_fetch,
    )
    packet = ui.ContextPacket(
        stack=tuple(stack),
        modules=tuple(mr.node for mr in mod_records),
        edges=tuple(edges),
        paths=tuple(kept_paths),
        files=tuple(snippets),
    )
    files_corpus = _files_corpus(packet)
    targets = []
    for t in spec.get("targets", ()):
        tech = _canonical_tech(str(t["technology"]))
        surface = _canonical_surface(str(t["surface"]), tech)
        raw_cmd = t.get("command")
        cmd = None
        if raw_cmd is not None:
            argv = tuple(raw_cmd["argv"])
            port = _grounded_port(raw_cmd.get("port"), surface, argv, files_corpus)
            cmd = ui.StartCommand(argv=argv, cwd=raw_cmd.get("cwd", "."), port=port)
        targets.append(ui.UITarget(
            name=t.get("name"),
            technology=tech,
            kind=t["kind"],
            surface=surface,
            root=t.get("root", "."),
            command=cmd,
        ))
    gaps = [ui.Gap(kind=g["kind"], detail=g["detail"], remedy=g.get("remedy")) for g in spec.get("gaps", ())]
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
            "modules": len(mod_records),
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


def validate_dataset(out_dir: Path) -> list[str]:
    """Validate schema, anti-leakage, target invariants, and disjoint project splits."""
    problems: list[str] = []
    all_path = out_dir / "all.jsonl"
    if not all_path.is_file():
        return [f"missing {all_path}"]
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
                        if _has_unrunnable_arg(start_cmd.argv):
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
    return problems


def write_jsonl(path: Path, records: list[dict]) -> None:
    lines = [json.dumps(rec, ensure_ascii=False) for rec in records]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build and validate the daodan.ui training dataset.")
    parser.add_argument("--examples", type=Path, default=REPO_ROOT / "examples", help="Path to examples/ corpus.")
    parser.add_argument("--curated", type=Path, default=Path(__file__).resolve().parent / "curated.json", help="Curated repos JSON.")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent, help="Output dataset directory.")
    parser.add_argument("--no-fetch", action="store_true", help="Use local cache only; do not fetch from GitHub.")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent HTTPS fetch workers.")
    parser.add_argument("--check", action="store_true", help="Validate existing JSONL files without rebuilding.")
    args = parser.parse_args(argv)

    if args.check:
        problems = validate_dataset(args.out)
        if problems:
            for item in problems:
                sys.stderr.write(f"{item}\n")
            return 1
        sys.stdout.write("ok\n")
        return 0

    case_dirs = sorted(p for p in args.examples.iterdir() if p.is_dir())
    curated_cases = (
        json.loads(args.curated.read_text(encoding="utf-8")).get("cases", [])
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
    records = [records_by_id[k] for k in sorted(records_by_id)]
    splits = assign_splits(records)
    args.out.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.out / "all.jsonl", records)
    for split_name, split_records in splits.items():
        write_jsonl(args.out / f"{split_name}.jsonl", split_records)

    surfaces = Counter(t["surface"] for r in records for t in r["output"]["targets"])
    kinds = Counter(t["kind"] for r in records for t in r["output"]["targets"])
    tokens = sorted(r["meta"]["est_tokens"] for r in records)
    cmds_total = sum(r["meta"]["commands_total"] for r in records)
    cmds_grounded = sum(r["meta"]["commands_grounded"] for r in records)
    cmds_valid = sum(r["meta"]["commands_valid"] for r in records)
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
