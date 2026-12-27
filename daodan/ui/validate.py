"""Shell-safety and anti-hallucination command validator for `daodan.ui`.

Standard library only: zero dependencies on `daodan.core`.
Verifies every `StartCommand` produced by a UI model before it enters `ui.json` or the
App's `proposto` command list:
- rejects shell wrappers, chaining/redirection/substitution operators, control bytes,
  absolute host executables, and parent directory traversal (`..`)
- when a `ContextPacket` is supplied, verifies `cwd`, declared `package.json` scripts,
  referenced local files (when complete path list or `root` is known), and executable
  grounding against the project's stack, modules, and manifest snippets.
"""
from __future__ import annotations

from collections.abc import Sequence
import json
from pathlib import Path, PurePosixPath
import posixpath
import re

from .context import ContextPacket
from .packet import MAX_PATHS_CHARS, MAX_PATHS_PER_CASE

COMMAND_REJECTED_GAP_KIND = "ui_command_rejected"
COMMAND_REJECTED_REMEDY = "verify or enter the start command manually in the App"

_SHELL_WRAPPERS = frozenset({
    "sh", "bash", "zsh", "dash", "fish", "ksh", "csh", "tcsh",
    "cmd", "powershell", "pwsh",
})
_FORBIDDEN_EXECUTABLES = frozenset({
    "rm", "rmdir", "dd", "mkfs", "sudo", "su", "chmod", "chown",
    "curl", "wget", "nc", "ncat", "netcat", "telnet", "ssh", "scp",
    "eval", "exec",
})
_SHELL_OPERATOR_TOKENS = frozenset({
    "&&", "||", ";", "|", "&", ">", ">>", "<", "<<", "2>", "2>&1", "&>",
})
_SHELL_META_SUBSTRINGS = ("$(", "`", "&&", "||", ";", "|", ">", "<")
_DRIVE_PREFIX = re.compile(r"^[A-Za-z]:")
_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9._-]*")

_FILE_EXTENSIONS = frozenset({
    ".py", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs", ".rb", ".php", ".go", ".rs",
    ".sh", ".yml", ".yaml", ".toml", ".json", ".csproj", ".fsproj", ".sln", ".html",
    ".dart", ".kt", ".java",
})

_ECOSYSTEM_RUNNERS: tuple[tuple[frozenset[str], frozenset[str]], ...] = (
    (frozenset({"package.json", "javascript", "typescript", "node", "nodejs", "npm", "pnpm", "yarn", "bun"}),
     frozenset({"node", "npm", "npx", "pnpm", "pnpx", "yarn", "bun", "bunx"})),
    (frozenset({"pyproject.toml", "requirements.txt", "setup.cfg", "setup.py", "python", "uv", "poetry"}),
     frozenset({"python", "python3", "py", "uv", "poetry", "pipenv", "pdm", "hatch"})),
    (frozenset({"cargo.toml", "rust", "cargo"}), frozenset({"cargo"})),
    (frozenset({"go.mod", "go", "golang"}), frozenset({"go"})),
    (frozenset({".csproj", ".fsproj", ".sln", "dotnet", "csharp", "fsharp"}), frozenset({"dotnet"})),
    (frozenset({"pom.xml", "maven"}), frozenset({"mvn", "mvnw", "java"})),
    (frozenset({"build.gradle", "build.gradle.kts", "gradle"}), frozenset({"gradle", "gradlew", "java"})),
    (frozenset({"pubspec.yaml", "flutter", "dart"}), frozenset({"flutter", "dart"})),
    (frozenset({"composer.json", "php"}), frozenset({"php", "composer"})),
    (frozenset({"gemfile", "ruby", "rails"}), frozenset({"ruby", "bundle", "rails"})),
    (frozenset({"mix.exs", "elixir"}), frozenset({"mix", "iex"})),
    (frozenset({"makefile"}), frozenset({"make"})),
    # the names Just and Task read (`premap/command_nodes.py`: JUSTFILES, TASKFILES), lower-cased; this module
    # imports nothing from `daodan.core` (README)
    (frozenset({"justfile", ".justfile"}), frozenset({"just"})),
    (frozenset({"taskfile.yml", "taskfile.yaml", "taskfile.dist.yml", "taskfile.dist.yaml"}), frozenset({"task"})),
    (frozenset({"dockerfile", "compose.yml", "compose.yaml", "docker-compose.yml", "docker-compose.yaml", "docker"}),
     frozenset({"docker", "podman"})),
)


def _exe_name(word: str) -> str:
    base = posixpath.basename(word.replace("\\", "/")).lower()
    return base.removesuffix(".exe")


def _has_control_chars(word: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in word)


def _check_shell_safety(argv: Sequence[str]) -> str | None:
    if not argv:
        return "argv must not be empty"
    first = argv[0]
    if first.startswith(("/", "\\")) or _DRIVE_PREFIX.match(first):
        return f"executable {first!r} must not be an absolute host path"
    exe = _exe_name(first)
    if not exe:
        return f"invalid executable {first!r}"
    if exe in _SHELL_WRAPPERS:
        return f"raw shell wrapper {first!r} is not allowed; pass the target executable directly"
    if exe in _FORBIDDEN_EXECUTABLES:
        return f"executable {first!r} is not permitted for a UI start command"
    for word in argv:
        if not isinstance(word, str) or not word.strip():
            return "argv contains an empty or non-string token"
        if _has_control_chars(word):
            return "command contains ASCII control characters"
        if _DRIVE_PREFIX.match(word):
            return f"argument {word!r} contains an absolute Windows drive path"
        if ".." in word.replace("\\", "/").split("/"):
            return f"argument {word!r} escapes project root via '..'"
        if word in _SHELL_OPERATOR_TOKENS or any(op in word for op in _SHELL_META_SUBSTRINGS):
            return f"argument {word!r} contains shell chaining, redirection, or substitution operators"
    return None


def _context_directories(context: ContextPacket) -> set[str]:
    dirs: set[str] = {"."}
    for mod in context.modules:
        cur = mod.root
        while cur and cur != ".":
            dirs.add(cur)
            cur = posixpath.dirname(cur) or "."
    for rel in (*context.paths, *(f.path for f in context.files)):
        cur = posixpath.dirname(rel) or "."
        while cur and cur != ".":
            dirs.add(cur)
            cur = posixpath.dirname(cur) or "."
    return dirs


def _extract_js_script(argv: Sequence[str], exe: str) -> str | None:
    if exe not in {"npm", "pnpm", "yarn", "bun"} or len(argv) < 2:
        return None
    if argv[1] == "run" and len(argv) >= 3 and not argv[2].startswith("-"):
        return argv[2]
    if exe == "npm" and argv[1] == "start":
        return "start"
    return None


def _check_js_script(argv: Sequence[str], cwd: str, exe: str, context: ContextPacket) -> str | None:
    script = _extract_js_script(argv, exe)
    if not script:
        return None
    pkg_rel = "package.json" if cwd == "." else posixpath.normpath(posixpath.join(cwd, "package.json"))
    snippet = next((f for f in context.files if f.path == pkg_rel), None)
    if snippet is None:
        return None
    try:
        parsed = json.loads(snippet.content)
    except ValueError:
        return None
    scripts = parsed.get("scripts") if isinstance(parsed, dict) else None
    if isinstance(scripts, dict) and script not in scripts:
        return f"script {script!r} is not declared in {pkg_rel}"
    return None


def _looks_like_local_file(arg: str) -> bool:
    if not arg or arg.startswith("-") or "://" in arg or "=" in arg or "*" in arg or "{" in arg:
        return False
    norm = arg.replace("\\", "/")
    if norm.startswith("/"):
        return False
    return PurePosixPath(norm).suffix.lower() in _FILE_EXTENSIONS


def _check_referenced_files(
    argv: Sequence[str],
    cwd: str,
    context: ContextPacket,
    root: Path | None,
) -> str | None:
    known_paths = set(context.paths) | {f.path for f in context.files} | {
        m.manifest for m in context.modules if m.manifest
    }
    can_check_disk = root is not None and root.is_dir()
    can_check_paths = (
        bool(known_paths)
        and len(context.paths) < MAX_PATHS_PER_CASE
        and sum(len(p) + 2 for p in context.paths) < MAX_PATHS_CHARS - 128
    )
    if not can_check_disk and not can_check_paths:
        return None
    for arg in argv[1:]:
        if not _looks_like_local_file(arg):
            continue
        clean = arg.replace("\\", "/").removeprefix("./")
        cand_cwd = posixpath.normpath(posixpath.join(cwd, clean)) if cwd != "." else posixpath.normpath(clean)
        cand_root = posixpath.normpath(clean)
        if cand_cwd in known_paths or cand_root in known_paths:
            continue
        if can_check_disk and root is not None:
            resolved_base = root.resolve()
            found_on_disk = False
            for cand in (cand_cwd, cand_root):
                target = (resolved_base / cand).resolve()
                if target.is_relative_to(resolved_base) and target.is_file():
                    found_on_disk = True
                    break
            if found_on_disk:
                continue
            return f"referenced file {arg!r} does not exist in project"
        if can_check_paths:
            return f"referenced file {arg!r} not found in project paths"
    return None


def _grounding_tokens(context: ContextPacket) -> set[str]:
    tokens: set[str] = set()
    markers: set[str] = set()

    def absorb(text: str) -> None:
        low = text.lower()
        tokens.update(_TOKEN_RE.findall(low))
        markers.add(low)

    for entry in context.stack:
        ident = getattr(entry, "id", None)
        if isinstance(ident, str):
            absorb(ident)
        for sign in getattr(entry, "signs", ()) or ():
            val = getattr(sign, "value", None)
            if isinstance(val, str):
                absorb(val)
    for mod in context.modules:
        absorb(mod.name)
        if mod.tool:
            absorb(mod.tool)
        if mod.manifest:
            name = PurePosixPath(mod.manifest).name.lower()
            absorb(name)
            markers.add(PurePosixPath(mod.manifest).suffix.lower())
        for item in (*mod.languages, *mod.technologies, *mod.libraries):
            absorb(item)
    for rel in context.paths:
        pure = PurePosixPath(rel.lower())
        markers.add(pure.name)
        if pure.suffix:
            markers.add(pure.suffix)
        tokens.update(_TOKEN_RE.findall(pure.name))
    for snippet in context.files:
        pure = PurePosixPath(snippet.path.lower())
        markers.add(pure.name)
        if pure.suffix:
            markers.add(pure.suffix)
        tokens.update(_TOKEN_RE.findall(snippet.content.lower()))

    for trigger, runners in _ECOSYSTEM_RUNNERS:
        if trigger & (markers | tokens):
            tokens.update(runners)
    return tokens


def check_command(
    argv: Sequence[str],
    cwd: str = ".",
    *,
    context: ContextPacket | None = None,
    root: Path | None = None,
) -> str | None:
    """Validate `argv` and `cwd` for shell safety and anti-hallucination grounding.

    Returns `None` when the command passes all checks, or a concise rejection reason string.
    """
    safety_err = _check_shell_safety(argv)
    if safety_err is not None:
        return safety_err
    if context is None:
        return None

    has_structure = bool(context.modules or context.paths or context.files)
    if cwd != "." and has_structure:
        valid_dirs = _context_directories(context)
        if cwd not in valid_dirs:
            return f"working directory {cwd!r} does not exist in project context"

    exe = _exe_name(argv[0])
    script_err = _check_js_script(argv, cwd, exe, context)
    if script_err is not None:
        return script_err

    file_err = _check_referenced_files(argv, cwd, context, root)
    if file_err is not None:
        return file_err

    if context.files or context.stack or context.modules:
        tokens = _grounding_tokens(context)
        if exe not in tokens:
            return f"executable {argv[0]!r} is not grounded in project stack, modules, or manifests"
    return None
