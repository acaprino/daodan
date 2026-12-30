"""Source: the routes of a Next.js project, as its own `next` lists them, run in Daodan's container.

`commands` describes, in each folder whose `package.json` declares `next`, three commands of the `next` the project installed
(the runner's setup restores the project's packages first, `container_runner.TOOLS`, and installs nothing else):

- Daodan's script (`next_routes.mjs`, run as `daodan-next` under `timeout`), which calls the functions `next build` lists the pages
  with, before it compiles: every page, API route and route handler of both routers, in TypeScript or JavaScript, with its public
  path and its file, and the versions of Next.js and Node.js that answered. It is the only source up to Next.js 15.4, which has no
  command for this, and the only one that gives a page of the Pages Router its path.
- `next typegen` (`npx --no-install`, offline: without `next` installed `npx` would still ask the registry and fail after 70
  seconds) and the print of the `.next/types/validator.ts` it writes, the documented command, since 15.5: its blocks add the
  layouts, and stand for the list where the script cannot give it. `typegen` reads them from the syntax tree, each a route, a kind of
  config and the import of a file, which `read` ties to the one file of the snapshot with that path and stem.

`read` gives a candidate per file with its route and no line, since neither gives one. A file in another language (`page.mdx`) is
no candidate: what it starts is not guessed, and the gap names it. Two files the list gives for one address are none
either: which one Next.js serves, if `next build` accepts them, is not read. A folder where both fail is a gap for each, and the
other folders are still read. `tool_versions` keeps, per folder, the version the project declares, the one its lockfile selects, the one installed and the one that listed the routes.

**Example.** The shop declares `next` `14.2.3`: `next typegen` does not exist there, the script lists `/`, `/account` and `/signin`
with their three files, and the record says that Next.js 14.2.3 listed them.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

from daodan.core import versions
from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.entry_points import frameworks
from daodan.formats import register

NAME, VERSION, RANK = "next", "daodan/premap/v5", "scanner"  # v5: the list of `next build`, and `tool_versions`
ENTRY_KIND = "route"
PACKAGES = ("next",)  # the package a folder's `package.json` declares: the source runs there
SCRIPTS = ("typescript", "javascript")  # the snapshot's languages of the files a `.js` import names: `.ts`, `.tsx`, `.js`, `.jsx`
TYPES = ".next/types"
VALIDATOR = f"{TYPES}/validator.ts"
# With the pages written in Markdown, which Next.js lists and no row stands for (`_listed`).
PROJECT_FILES = {**{language: register.sources(language) for language in SCRIPTS},
                 "nextjs": r"/(?:^|/)(?:page|pages/.+)\.mdx?$/"}
TYPEGEN_SINCE = "15.5.0"  # `packages/next/src/bin/next.ts` added `typegen` in Next.js 15.5.0


SCRIPT = "daodan-next"  # what `container_runner.TOOLS` installs: `next_routes.mjs` run by the container's Node
SCRIPT_TOTAL = 600  # seconds the script may take in all the folders together: a run lasts 1800, the restore of the packages in it
MEMORY_GB = 3  # `container_runner.TOOLS`, a test keeps the two equal
OFFLINE = {"NEXT_TELEMETRY_DISABLED": "1", "npm_config_offline": "true"}


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = frameworks.folders(context, PACKAGES)
    seconds = str(max(10, SCRIPT_TOTAL // max(1, len(folders))))
    return [{"tool": NAME, "argv": argv, "cwd": folder, "env": env, "phase": "execute"}
            for folder in folders
            for argv, env in ((["timeout", "--kill-after=10", seconds, SCRIPT],  # `NODE_ENV`: what `next build` gives the config
                               {"NEXT_TELEMETRY_DISABLED": "1", "NODE_ENV": "production"}),
                              (["npx", "--no-install", "next", "typegen"], OFFLINE),
                              (["cat", VALIDATOR], {}))] or None


def _next_path(path: str) -> str | None:
    """A Next.js route as `REST` reads a path: each dynamic segment (`[id]`) is a parameter, `{}`; None for a catch-all
    (`[...x]`, `[[...x]]`), which stands for several path schemas. Next.js's own table of a route's parameters is
    `ParamMap` in `.next/types/routes.d.ts` (the file `validator.ts` imports): the pre-map does not carry it (the
    Next.js source prints only `validator.ts`), so the segments of the route text are read, as the framework writes
    them: a whole segment between brackets. A text with no grammar, read with string operations."""
    # shortcut: the route text, not ParamMap of routes.d.ts (not read, not checked), and a segment like `a-[id]` stays literal, when the Next.js source also prints routes.d.ts
    segments = path.split("/")
    if any(segment.startswith(("[...", "[[...")) for segment in segments):
        return None
    return "/".join("{}" if segment.startswith("[") and segment.endswith("]") else segment for segment in segments)


def typegen(text: str) -> tuple[list[dict], int | None, list[dict]]:
    """The blocks of `.next/types/validator.ts` (`next typegen`, run in Daodan's container), read from its syntax tree
    (`QUERIES["typegen"]`), the line of the first error the tree holds (None when it parses whole), and the blocks it
    checks a file in that this reader does not read (`QUERIES["typegen_blocks"]`: a config type with no route). Each
    block is a checked file: the type of config the tool checks it against (`shape`), the route that type is written
    for (`path`) and the file it imports (`import`, relative to `.next/types`); an unread one gives its `import` and
    its `block`. The comment above a block is not read. A tree that holds an error gives no block: a file cut short
    must not pass as a short list."""
    from daodan.core import entries
    source = text.encode("utf-8")
    root = entries._parse(source, "typescript")
    if root is not None and root.has_error:
        return [], entries._error_line(root), []
    matches = entries._matches(source, "typescript", "typegen", root)
    read = {found["import"][0].start_byte for found in matches}
    unread = [{"import": entries._text(source, found["import"][0]), "block": " ".join(entries._text(source, found["block"][0]).split())}
              for found in entries._matches(source, "typescript", "typegen_blocks", root) if found["import"][0].start_byte not in read]
    return ([{"shape": entries._text(source, found["shape"][0]), "path": entries._text(source, found["route"][0]),
              "import": entries._text(source, found["import"][0])} for found in matches], None, unread)


def _tail(result: dict) -> str:
    return quoted(result["stderr"] or result["stdout"])[-400:]


def _supports_typegen(version_spec: str | None) -> bool | None:
    """Whether `version_spec` permits any Next.js release >= `TYPEGEN_SINCE` (None when unparseable)."""
    if not version_spec:
        return None
    try:
        return versions.requirement("npm", version_spec).intersects(
            lower=versions.parse_version("npm", TYPEGEN_SINCE))
    except (ValueError, TypeError, OverflowError):
        return None


def _missing_typegen_output(output: str) -> bool:
    """Next.js < 15.5 treats `next typegen` as `next dev ./typegen` and reports `no such directory: .../typegen`."""
    lowered = output.lower()
    idx = lowered.find("no such directory:")
    if idx < 0:
        return False
    rest = lowered[idx + len("no such directory:"):].strip()
    token = rest.split()[0].rstrip(".,;:'\"") if rest else ""
    return token == "typegen" or token.endswith(("/typegen", "\\typegen"))


def _answer(result: dict) -> dict:
    """The last line of the script's standard output (the config may print before it), `{}` when it is not the known layout. A
    script that failed says there the versions it had found."""
    lines = [line for line in result["stdout"].splitlines() if line.strip()]
    try:
        answer = json.loads(lines[-1])
    except (IndexError, ValueError):
        return {}
    texts = {"node", "version", "package"}
    routes = answer.get("routes", []) if isinstance(answer, dict) else None
    known = (isinstance(routes, list) and all(isinstance(answer.get(key, ""), str) for key in texts)
             and all(isinstance(route, dict) and isinstance(route.get("beside"), bool)
                     and all(isinstance(route.get(key), str) for key in ("shape", "path", "file")) for route in routes))
    return answer if known else {}


def _candidate(shape: str, path: str, file: str) -> dict:
    from daodan.core import entries
    from daodan.core import flows
    spec = entries.QUERIES["next"].get(shape, {})
    route = _next_path(path)
    return {"reader": entries.NEXT, "shape": shape, "site": file, "symbol": f"{file}::{flows.MODULE}", "path": path,
            **({"kind": spec["kind"]} if spec.get("kind") else {}),
            "schema": flows.path_schema(route) if route is not None else None,
            **{key: spec[key] for key in ("exports", "methods", "method") if spec.get(key)},
            **({"page": True} if spec.get("page") else {})}


def _listed(folder: str, answer: dict, headers: dict) -> tuple[list[dict], list[dict]]:
    """The candidates of the routes the script listed, and the gaps of those that are none."""
    candidates, gaps, claims = [], [], {}
    routes = [{**route, "file": posixpath.normpath(posixpath.join(folder, route["file"]))} for route in answer["routes"]]
    for route in routes:
        if not route["beside"]:  # a slot or an intercepted route is shown beside, or instead of, the page of the address
            claims.setdefault(route["path"], []).append(route["file"])
    for route in routes:
        said = f"Next.js {answer.get('version')} lists {route['file']} for {route['path']}"
        rivals = [] if route["beside"] else claims[route["path"]]
        if len(rivals) > 1:
            if route["file"] == rivals[0]:
                gaps.append({"kind": "model_partial", "path": rivals[0],
                             "detail": f"{said} and {', '.join(rivals[1:])} for the same address: which one Next.js serves, if its "
                                       "build accepts them, is not read, and none is a row"})
        elif route["file"] not in headers:
            gaps.append({"kind": "outside_snapshot", "path": route["file"],
                         "detail": f"{said}, and the snapshot holds no file with that path"})
        elif headers[route["file"]].get("language") not in SCRIPTS:
            gaps.append({"kind": "model_partial", "path": route["file"],
                         "detail": f"{said}, and it is no TypeScript or JavaScript file: what it starts is not read"})
        else:
            candidates.append(_candidate(route["shape"], route["path"], route["file"]))
    if answer.get("basePath"):
        gaps.append({"kind": "model_partial", "path": folder,
                     "detail": f"the app serves its routes under the basePath {quoted(str(answer['basePath']))[:100]}, which their paths "
                               "do not carry"})
    return candidates, gaps


def _typegen(context: FactContext, folder: str, generated: dict, printed: dict, scripts: dict, elsewhere: dict) -> tuple[list[dict], list[dict]]:
    """The candidates of the blocks `next typegen` wrote for a folder, and its gaps. `scripts` and `elsewhere` are the files of the
    snapshot by folder and stem: the ones an import that ends in `.js` can name, and those of another language."""
    if generated["returncode"] != 0:
        tail = _tail(generated)
        declared = frameworks.package_version(context, folder, PACKAGES)
        if declared and "://" in declared:
            declared = quoted(declared)
        missing_command = _missing_typegen_output(tail) or _supports_typegen(declared) is False
        if missing_command:
            version_note = (f" (declared next {declared}; requires >= {TYPEGEN_SINCE})"
                            if declared else f" (requires next >= {TYPEGEN_SINCE})")
            detail = (f"next typegen command is unavailable{version_note}; "
                      f"next typegen exited with {generated['returncode']}: {tail}")
        else:
            detail = f"next typegen exited with {generated['returncode']}: {tail}"
        return [], [{"kind": "model_failed", "path": folder, "stage": "typegen", "exit": generated["returncode"],
                     **({"version": declared} if declared else {}),
                     **({"command_available": False} if missing_command else {}),
                     "detail": detail}]
    if printed["returncode"] != 0:
        return [], [{"kind": "model_failed", "path": folder, "stage": "validator", "exit": printed["returncode"],
                     "detail": f"next typegen exited with 0 and wrote no {VALIDATOR}: its distDir is not .next, "
                               "or this Next.js has no typegen command"}]
    candidates, gaps = [], []
    blocks, error, unread = typegen(printed["stdout"])
    if error:
        gaps.append({"kind": "model_partial", "path": folder,
                     "detail": f"{VALIDATOR} did not parse whole (an error at line {error}): it was printed cut "
                               "short, or written as this reader does not know"})
    elif not blocks:
        gaps.append({"kind": "model_partial", "path": folder,
                     "detail": f"no block of the known layout was found in {VALIDATOR}: this reader does not "
                               "know this Next.js's layout, or the app has no page"})
    for block in unread:
        imported = posixpath.normpath(posixpath.join(folder, TYPES, block["import"]))
        path = PurePosixPath(imported)
        files = scripts.get((path.parent.as_posix(), path.stem), [])
        gaps.append({"kind": "model_partial", "path": files[0] if len(files) == 1 else imported,
                     "detail": f"next typegen checks {imported} in a block with no route in its config type, which this "
                               f"reader does not read: {quoted(block['block'])[:300]}"})
    for block in blocks:
        imported = posixpath.normpath(posixpath.join(folder, TYPES, block["import"]))
        path = PurePosixPath(imported)
        files = scripts.get((path.parent.as_posix(), path.stem), [])
        checks = f"next typegen checks {imported} for {block['path']}"
        if not files and elsewhere.get((path.parent.as_posix(), path.stem)):
            other = elsewhere[path.parent.as_posix(), path.stem]
            gaps.append({"kind": "model_partial", "path": other[0] if len(other) == 1 else imported,
                         "detail": f"{checks}, and the snapshot holds no TypeScript or JavaScript file with that "
                                   f"path and stem, only {', '.join(other)}: what the tool writes for it is not read"})
        elif not files:
            gaps.append({"kind": "outside_snapshot", "path": imported,
                         "detail": f"{checks}, and the snapshot holds no file with that path and stem"})
        elif len(files) > 1:
            gaps.append({"kind": "model_partial", "path": imported,
                         "detail": f"{checks}, and {len(files)} files of the snapshot have that path and stem: "
                                   f"{', '.join(files)}"})
        else:
            candidates.append(_candidate(block["shape"], block["path"], files[0]))
    return candidates, gaps


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    headers = context.inventory.headers
    scripts: dict[tuple[str, str], list[str]] = {}  # the import ends in `.js`: it names a script, not `page.css`
    elsewhere: dict[tuple[str, str], list[str]] = {}  # the files of that stem in another language (`page.mdx`)
    for rel, header in headers.items():
        path = PurePosixPath(rel)
        (scripts if header.get("language") in SCRIPTS else elsewhere).setdefault(
            (path.parent.as_posix(), path.stem), []).append(rel)
    candidates, gaps, tools = [], [], []
    stated = frameworks.stated_versions(context, [command["cwd"] for command in commands[::3]], NAME)
    for command, listed, generated, printed in zip(commands[::3], results[::3], results[1::3], results[2::3]):
        folder = command["cwd"]
        answer = _answer(listed)
        well = listed["returncode"] == 0 and {"routes", "version"} <= answer.keys()
        compiled, said = _typegen(context, folder, generated, printed, scripts, elsewhere)
        if well:
            # The list is whole: typegen adds the files it does not name (the layouts), and its gaps say nothing the list lacks.
            found, missing = _listed(folder, answer, headers)
            named = {posixpath.normpath(posixpath.join(folder, route["file"])) for route in answer["routes"]}
            candidates += found + [row for row in compiled if row["site"] not in named]
            gaps += missing
        else:
            why = (frameworks.stopped(listed, SCRIPT, command["argv"][2], MEMORY_GB) if listed["returncode"] != 0
                   else f"{SCRIPT} printed no list of the known layout: {frameworks.excerpt(listed)}")
            gaps.append({"kind": "model_partial" if compiled else "model_failed", "path": folder, "stage": "routes",
                         "exit": listed["returncode"], "detail": why + (
                             "; only what next typegen names is read, without the JavaScript files" if compiled else "")})
            candidates += compiled
            gaps += said
        row = {"tool": NAME, "root": folder, **stated[folder]}
        if answer.get("version"):
            row["installed"] = {"version": answer["version"],
                                "from": posixpath.normpath(posixpath.join(folder, answer.get("package") or "node_modules/next/package.json"))}
        if well:
            row["executed"] = {"version": answer["version"], "from": SCRIPT}
        if answer.get("node"):
            row["runtime"] = {"node": answer["node"]}
        tools.append(row)
        resolved = row.get("resolved", {}).get("version")
        if resolved and answer.get("version") and resolved != answer["version"]:
            gaps.append({"kind": "model_partial", "path": folder, "stage": "versions",
                         "detail": f"{row['resolved']['from']} selects next {resolved} and next {answer['version']} is installed: these "
                                   f"routes are the ones of {answer['version']}"})
    facts = {"framework_entries": candidates, "tool_versions": tools}
    return {"facts": {name: rows for name, rows in facts.items() if rows}, "gaps": gaps}


def from_record(report):
    """The candidates this source persisted in the record of the entry points and its gaps there; a record made without the source, or
    where it was not needed, has none."""
    return frameworks.from_record(report, NAME, VERSION)

