"""Node.js, npm, pnpm, Yarn, Bun and Lerna in a container run: workspace restores, Corepack scopes, and probes."""
from __future__ import annotations

from collections.abc import Sequence
import json
from pathlib import Path, PurePosixPath
import posixpath
import shlex

from daodan.core import versions as versioning
from daodan.core.paths import inside
from daodan.core.tree_scope import workspace_glob

from .base import (
    PreparationPlan,
    HOME,
    IN,
    T,
    TAR,
    failure_marker,
    folder,
    folder_of,
    local_refusals,
    nearest_toolchains,
    rebuild_line,
    refused,
    restore_line,
    restores_for,
)

# Guidance for the experimental planner. The keys are technology IDs or names of the unit's own tools.
PLANNING = {
    # https://playwright.dev/docs/test-webserver and https://playwright.dev/docs/ci
    "playwright": "E2E: read the runner config before adding servers. webServer can launch several commands "
                  "and wait on a URL or port. Check CI conditions, reuseExistingServer and browser setup. "
                  "Keep those launches inside the test. A unit suite cannot replace it.",
    # https://pnpm.io/cli/run and https://pnpm.io/settings
    "pnpm": "Restore and run the declared script with the project's manager in its package. If installation "
            "fails before the script runs, diagnose the restore first. A permission failure is no evidence "
            "against the test. Never escalate privileges or drop the lockfile.",
    # https://angular.dev/guide/testing and https://angular.dev/cli/test
    "angular": "Tests: check the workspace project, target and builder. Use the project's single-run CI "
               "invocation. A dev server is not a test. Keep named serve configurations distinct.",
    # https://docs.npmjs.com/cli/commands/npm-ci
    "npm": "Restore: npm ci installs exactly the lockfile and fails when package.json and the lock disagree. "
           "It never updates the lock. Run a declared script with npm run in its own package or workspace.",
    # https://yarnpkg.com/cli/install
    "yarn": "Restore: Yarn 2+ aborts with --immutable when the lockfile would change, its default in CI. "
            "Yarn 1 uses --frozen-lockfile. The packageManager field and .yarnrc.yml tell which line it is.",
    # https://bun.sh/docs/cli/install and https://bun.sh/docs/cli/test
    "bunsh": "Restore: bun install --frozen-lockfile installs bun.lock without updating it. bun test is Bun's "
             "own runner. bun run test runs the package's test script. Use the one the project declares.",
    # https://nextjs.org/docs/app/api-reference/cli/next and
    # https://nextjs.org/docs/app/api-reference/config/next-config-js/output
    "nextjs": "Start: next dev serves development on port 3000. next start serves only after next build. With "
              "output standalone the server is node .next/standalone/server.js. A build that fetches data "
              "needs its services.",
    # https://nuxt.com/docs/api/commands/dev and https://nuxt.com/docs/getting-started/deployment
    "nuxtjs": "Start: nuxt dev serves development on localhost:3000. A production build starts with "
              "node .output/server/index.mjs, port 3000 by default. Never start a build that was not made.",
    # https://svelte.dev/docs/kit/adapter-node
    "sveltekit": "Start: development is the Vite dev server. What starts a build depends on the adapter in "
                 "svelte.config.js. With adapter-node it is node on the adapter's out folder, build by default.",
    # https://docs.astro.build/en/reference/cli-reference/
    "astro": "Start: astro dev serves on port 4321. astro preview serves an existing build only. Check output "
             "and the adapter in the Astro config before choosing a server start.",
    # https://docs.nestjs.com/cli/scripts
    "nestjs": "Start: nest start builds, then runs the compiled application with node. A script that runs "
              "node dist/main needs nest build first. The port is set in the bootstrap source.",
    # https://www.electronjs.org/docs/latest/tutorial/testing-on-headless-ci and
    # https://www.electronjs.org/docs/latest/tutorial/sandbox
    "electron": "Start: Electron opens a window and needs a display server, a virtual one where none exists. "
                "Chromium's sandbox can refuse to start as root. Report that cause. Never hide it.",
    # https://vite.dev/config/server-options and https://vite.dev/guide/cli
    "vite": "Start: vite serves development on localhost:5173 and takes the next free port when that is busy, "
            "so read the port it prints. vite preview serves an existing build only. A build is no start.",
    # https://vitest.dev/guide/cli
    "vitest": "Tests: vitest watches in an interactive terminal and runs once in CI or without a TTY. "
              "vitest run always runs once. A process waiting for changes is not a finished suite.",
    # https://jestjs.io/docs/cli
    "jest": "Tests: jest runs once unless --watch or --watchAll is set, in a script too. --ci stops it "
            "writing new snapshots. Keep the configured projects and paths.",
    # https://docs.cypress.io/app/continuous-integration/overview
    "cypressci": "E2E: cypress run is the single headless run, cypress open is interactive. Cypress does not "
                 "start the application. Check which script or CI step starts the server and waits for it.",
    # https://turborepo.dev/docs/reference/run and https://turborepo.dev/docs/reference/configuration
    "turborepo": "turbo run executes a task in each package that declares it, after its dependsOn tasks. "
                 "A persistent task such as dev never exits: it is a start, not a build.",
    # https://nx.dev/docs/reference/nx-commands
    "nxjs": "nx run <project>:<target> runs one target, nx run-many several. Use the project and target names "
            "the workspace declares. A serve target never exits.",
    # https://storybook.js.org/docs/api/cli-options
    "storybook": "storybook dev is a development server for components, never the application's start. "
                 "storybook build writes a static site. Neither is a test.",
}

VERSION = "24.22.3"
NODE = (
    f"https://nodejs.org/dist/v{VERSION}/node-v{VERSION}-linux-x64.tar.gz",
    "061ec3e3062115705b56b51fa9cc330ab50d34b6969387d4e4b1a50c6809acc2",
    "node.tar.gz",
)
NEED = {
    "files": [NODE],
    "setup": [f"tar -xzf {IN}/node.tar.gz -C {T} && mv {T}/node-v{VERSION}-linux-x64 {T}/node"],
    "version": VERSION,
    "caps": TAR,
}
ENV = None
# npm's own semver, which the npm of Daodan's Node carries: the judge of the ranges `engines` states.
SEMVER = f"{T}/node/lib/node_modules/npm/node_modules/semver"
SATISFIES = shlex.quote(f"process.exit(require('{SEMVER}').satisfies(process.argv[1], process.argv[2]) ? 0 : 1)")
SATISFIES_RULE = shlex.quote(
    f"process.exit(require('{SEMVER}').satisfies(process.argv[1], process.argv[2], {{includePrerelease: true}}) ? 0 : 1)"
)
UNPACK = (f"[ -x {T}/node/bin/node ] || {{ tar --no-same-owner -xzf {IN}/node.tar.gz -C {T}"
          f" && mv {T}/node-v{VERSION}-linux-x64 {T}/node; }}")  # `NEED`'s recipe, where no line ran it yet
# The newest of the releases on stdin (`mise ls-remote <tool>`) that satisfies every range; none is said as
# `DAODAN-MISSING` with its cause.
NEWEST = (
    "const [, semver, said, ...ranges] = process.argv, s = require(semver);"
    " const listed = require('fs').readFileSync(0, 'utf8').split('\\n').filter((v) => s.valid(v));"
    " const fit = listed.filter((v) => ranges.every((r) => s.satisfies(v, r)));"
    " if (fit.length) console.log(s.rsort(fit)[0]); else { console.error('DAODAN-MISSING ' + said + ' '"
    " + (listed.length ? 'none of the releases mise lists satisfies ' + ranges.join(' and ')"
    " : 'mise listed no release'));"
    " process.exit(1); }"
)
# nvm's names mise does not take as a version request, as mise's (nvm v0.40.4 README, «Usage»: `node` is the newest
# release, `stable` an alias of it, `lts/*` the newest LTS line). mise turns `lts/*` into `lts` only in an `.nvmrc` it
# reads itself (mise v2026.11.8, `src/plugins/core/node.rs:737`, `_parse_idiomatic_file`) and takes `lts` and
# `lts/<line>` as aliases (`get_aliases`, node.rs:695); it has no `node` alias. `current` is actions/setup-node's name for
# the newest release (its README, «Supported version syntax»).
NVM = {"node": "latest", "stable": "latest", "current": "latest", "lts/*": "lts"}

TOOLCHAINS = ("node", "bun", "npm")
NODE_PROGRAMS = ("node", "npm", "npx")
MISE_RUNNERS = ("bun",)
NX_ENV = "export NX_DAEMON=false NX_NO_CLOUD=true"
# Turborepo's strict mode, its default, gives a task only its own list of variables: `loose` (its documented
# TURBO_ENV_MODE) gives it the run's as they are (HOME, the PATH of the tools the preparation installed, the recorder's
# in the test run, `dynamic/javascript.py`). What strict alone would keep from a task here is not measured.
TURBO_ENV = "export TURBO_TELEMETRY_DISABLED=1 TURBO_ENV_MODE=loose"

COREPACK = "export COREPACK_ENABLE_DOWNLOAD_PROMPT=0"
COREPACK_INSTALL = (
    f"export PATH={T}/corepack/bin:$PATH; [ -x {T}/corepack/bin/corepack ] || {{ npm install -g"
    f" --prefix {T}/corepack --engine-strict --no-audit --no-fund --loglevel=error"
    f' "corepack@>=0.31.0 <=0.36.0" >&2 || echo \'DAODAN-MISSING corepack@>=0.31.0\' >&2; }}'
)
BUN = "latest"
BUN_INSTALL = (
    f"export PATH=$PATH:{T}/bun/bin; command -v bun > /dev/null || npm install -g --prefix {T}/bun"
    f" --no-audit --no-fund --loglevel=error bun@{BUN} >&2 || echo 'DAODAN-MISSING bun@{BUN}' >&2"
)
NPM_LOCKS = ("package-lock.json", "npm-shrinkwrap.json")
NODE_REGISTRIES = ("registry.npmjs.org", "registry.yarnpkg.com")
YARN_LINE = "case $(corepack yarn --version) in"  # Classic (1.x) or Berry: what Corepack runs here says
DECLARED = ("dependencies", "devDependencies", "optionalDependencies")
LERNA_PACKAGES = ["packages/*"]
NODE_LOCAL = ("file:", "link:", "portal:")
NODE_PATHS = ("./", "../", "/", "~/")
LOCAL_FILES = ("package.json", *NPM_LOCKS, "pnpm-lock.yaml")

RESTORES = {
    "npm": {
        "marks": ("package.json",),
        "family": "node",
        "locks": NPM_LOCKS,
        "default": True,
        "error": "^npm (error|ERR!)",
        "hosts": (),
        "rebuild": "npm rebuild",
        "line": (
            f"if {' || '.join(f'[ -f {lock} ]' for lock in NPM_LOCKS)};"
            " then npm ci --ignore-scripts --no-audit --no-fund;"
            " else npm install --ignore-scripts --no-audit --no-fund; fi"
        ),
    },
    "lerna": {
        "marks": ("lerna.json",),
        "family": "lerna",
        "error": "lerna (ERR!|error)",
        "hosts": (),
        "line": "node_modules/.bin/lerna bootstrap --ignore-scripts",
    },
    "pnpm": {
        "marks": ("package.json",),
        "family": "node",
        "locks": ("pnpm-lock.yaml",),
        "error": "ERR_PNPM|ERROR",
        "before": COREPACK,
        "hosts": (),
        "rebuild": "corepack pnpm rebuild --config.strict-dep-builds=false",
        # CI=true as in the runs that follow: pnpm 11.5.3 to 11.28.0 takes a different `CI` for a changed setting and
        # installs again before `pnpm run`, where a file cannot get its owner back: EPERM (docs/upstream-gaps.md).
        "line": "CI=true corepack pnpm install --frozen-lockfile --ignore-scripts --config.strict-dep-builds=false",
        "unlocked": "CI=true corepack pnpm install --no-frozen-lockfile --ignore-scripts --config.strict-dep-builds=false",
    },
    "yarn": {
        "marks": ("package.json",),
        "family": "node",
        "locks": ("yarn.lock",),
        "before": COREPACK,
        "error": "^error|YN0[0-9]+: .*Error",
        "hosts": ("repo.yarnpkg.com",),
        # The line of the Yarn Corepack runs in the folder, as `packageManager` or a `yarnPath` names it: Yarn 1 has no
        # `rebuild`, and npm's walks the node_modules it lays out.
        "rebuild": f"{YARN_LINE} 1.*) npm rebuild ;; *) corepack yarn rebuild ;; esac",
        "line": (
            f"{YARN_LINE} 1.*) corepack yarn install --frozen-lockfile --ignore-scripts ;;"
            " *) corepack yarn install --immutable --mode=skip-build ;; esac"
        ),
        "unlocked": (
            f"{YARN_LINE} 1.*) corepack yarn install --ignore-scripts ;;"
            " *) corepack yarn install --mode=skip-build ;; esac"
        ),
    },
    "bun": {
        "marks": ("package.json",),
        "family": "node",
        "locks": ("bun.lock", "bun.lockb"),
        "before": BUN_INSTALL,
        "error": "error:",
        "hosts": (),
        "rebuild": "true",
        "line": "bun install --frozen-lockfile --ignore-scripts",
        "unlocked": "bun install --ignore-scripts",
    },
}
COREPACK_MANAGERS = tuple(manager for manager, spec in RESTORES.items() if spec.get("before") == COREPACK)
PROJECT_FILES = {
    "npm": ("package.json", *NPM_LOCKS), "pnpm": (*RESTORES["pnpm"]["locks"], "pnpm-workspace.yaml"),
    "yarn": (*RESTORES["yarn"]["locks"], ".yarnrc.yml"), "bunsh": RESTORES["bun"]["locks"],
    None: RESTORES["lerna"]["marks"],
}


def _process_entries(one: dict) -> tuple[dict, ...]:
    return tuple(run for run in (one, one.get("build"), *one.get("verify", ())) if run)


def _monorepo_tools(apps: Sequence[dict]) -> set[str]:
    return {
        tool
        for one in apps
        for run in _process_entries(one)
        for tool in ("nx", "turbo")
        if tool in (run.get("argv") or ())
    }


def is_node_app(one: dict) -> bool:
    return one.get("family", "node") == "node" or (
        (one.get("build") or {}).get("runner") in (*NODE_PROGRAMS, *COREPACK_MANAGERS, *MISE_RUNNERS)
    )


def used(one: dict) -> bool:
    return is_node_app(one) or bool(_monorepo_tools((one,)))


def family(entry: dict, _record: dict) -> str | None:
    runner = entry["runner"]
    if runner in NODE_PROGRAMS or runner in MISE_RUNNERS:
        return "node"
    if runner in RESTORES:
        return RESTORES[runner].get("family", runner)
    return None


def newest(tool: str, ranges: list[str], said: str, mise: str, *, named=None) -> tuple[list, str]:
    """`(files, command)`: the command prints the newest release of `tool` mise lists that satisfies every one of the
    npm `ranges`, judged by npm's own semver on Daodan's Node (`SEMVER`)."""
    query = "latest " + shlex.quote(f"{tool}@{named}") if named else f"ls-remote {tool}"
    return [NODE], (f"{{ {UNPACK}; }} >&2 && {mise} {query} | {T}/node/bin/node -e {shlex.quote(NEWEST)} --"
                    f" {SEMVER} {shlex.quote(said)} {shlex.join(ranges)}")


def plan(project: Path, planned: dict, **_kwargs) -> PreparationPlan:
    """Node's binary and seed-volume restore run via `prepared_roots` and `build_scripts`."""
    return {}


def corepack_managers(planned: dict) -> list[tuple[str, str]]:
    """`(root, manager)` pairs for starts, builds, and verified suites managed by Corepack (`pnpm`, `yarn`)."""
    return list(dict.fromkeys(
        (one["root"], run["runner"])
        for one in planned["apps"]
        for run in _process_entries(one)
        if run.get("runner") in COREPACK_MANAGERS
    ))


def corepack_prepare(planned: dict, scopes: dict) -> tuple[list[tuple[str, str]], list[str]]:
    """Active `(root, manager)` Corepack pairs and preparation lines enabling and probing them."""
    mgrs = list(dict.fromkeys([
        *corepack_managers(planned),
        *(
            (root, scopes[root]["manager"])
            for one in planned["apps"]
            if is_node_app(one)
            for root in [posixpath.normpath(one["root"] or ".")]
            if root in scopes and scopes[root]["manager"] in COREPACK_MANAGERS
        ),
    ]))
    if not mgrs:
        return [], []
    lines = [
        f"{{ {COREPACK_INSTALL}; {COREPACK};"
        f" corepack enable --install-directory {T}/bin {' '.join(sorted({m for _, m in mgrs}))} ; }} >&2",
        *(
            f"( cd {folder(root)} && {prefix(scopes.get(posixpath.normpath(root or '.'), {}))}"
            f"{manager} --version ) >&2"
            for root, manager in mgrs
        ),
    ]
    return mgrs, lines


def execute_lines(apps: Sequence[dict]) -> list[str]:
    """Export `NX_ENV` and `TURBO_ENV` when any planned start, build, or verified suite invokes `nx` or `turbo`."""
    tools = _monorepo_tools(apps)
    return [*([NX_ENV] if "nx" in tools else []), *([TURBO_ENV] if "turbo" in tools else [])]


# Node counts CPUs by affinity (`os.availableParallelism()`), so the runner's pin (`DAODAN_CPUS`, `taskset`) reaches
# the npm, pnpm, Yarn and Bun scripts and the tools that size from it; a tool that counts `os.cpus()`, the machine's,
# gets a row of `VERSION_RULES`. A script's default heap follows the container's memory limit where it is below the
# machine's (`uv_get_constrained_memory` in `src/api/environment.cc` of Node 24.22.3), so it needs no parameter; only
# the indexers' heap, which Daodan sets, receives the container's memory (`heap_mb`). A
# process the kernel kills for memory is the runner's `memory_limit_reached` in a build, test or start, `tests_killed`
# under the recorder; a restore or `rebuild` that fails is `restore_failed` or `generation_failed` with its log's tail.
# The version rules of the tools the Node specialist knows (the owner's rule, 11 December 2026, AGENTS.md «Regole per
# versione degli esperti»): `(package, range, variable, value)`. A module whose `package`, as Node resolves it from
# the module's folder, is in `range`, as npm's own semver judges it, runs with `variable` set to the shell word
# `value`. Each row has its line in the register (`docs/upstream-gaps.md`), with the release that makes it useless.
VERSION_RULES = (
    # Next.js before 16.5.0 sizes its build's workers by `os.cpus()`, the machine's CPUs, not those the step is given
    # (19 workers at 10 GB for chakra-ui's site, killed: `benchmarks/module-runtime`). Its `config-shared.js` reads
    # CIRCLE_NODE_TOTAL before `os.cpus()` and takes one off: the CPUs given, plus one. From 16.5.0 it counts
    # `os.availableParallelism()`, which follows the pin.
    ("next", "<16.5.0", "CIRCLE_NODE_TOTAL", "$(( DAODAN_CPUS + 1 ))"),
)


def heap_mb(memory: int) -> int:
    """Reserve one fifth for native allocations and other processes in the Node indexers' cgroup."""
    return memory * 4 // 5 // 2**20


def module_lines(one: dict) -> list[str]:
    """The lines that set, before `one`'s build, tests and start, what `VERSION_RULES` gives the versions it has."""
    if not is_node_app(one):
        return []
    node, cwd = f"{T}/node/bin/node", folder(one["root"])
    lines = []
    for package, versions, variable, value in VERSION_RULES:
        found = shlex.quote(f"require(require.resolve('{package}/package.json', {{paths: [process.cwd()]}})).version")
        lines += [f"v=$(cd {cwd} && {node} -p {found} 2>/dev/null) || v=",
                  f'if [ -n "$v" ] && {node} -e {SATISFIES_RULE} -- "$v" {shlex.quote(versions)}; then export {variable}={value}; fi']
    return lines


def checks(one: dict, own: dict | None = None) -> list[str]:
    """Verify Node/Bun runtime scopes and package restore markers for `one`."""
    if not is_node_app(one):
        return []
    scopes = (((own or {}).get("node") or {}).get("scopes")) or {}
    scope = scopes.get(posixpath.normpath(one["root"] or "."), {})
    return [verify(scope)]


def version_lines(one: dict, number: int, own: dict) -> list[str]:
    """Emit `DAODAN-VERSION` probes for `node`, `npm`, declared runtimes, and the active package manager."""
    scopes = ((own.get("node") or {}).get("scopes")) or {}
    scope = scopes.get(posixpath.normpath(one["root"] or "."), {})
    node_app = is_node_app(one)
    tools = list(dict.fromkeys(
        (["node", "npm", *(item["tool"] for item in scope.get("declared", ()))] if node_app else [])
        + ([scope["manager"]] if scope.get("manager") in (*COREPACK_MANAGERS, *MISE_RUNNERS) else [])
    ))
    if not tools:
        return []
    cwd = folder(one["root"])
    node_env = prefix(scope) if node_app else ""
    return [
        f"( cd {cwd} && v=$({node_env}{tool} --version 2>/dev/null)"
        f' && printf "DAODAN-VERSION {number} {tool} %s\\n" "$v" )'
        for tool in tools
    ]


def pnpm_lock_version(text: str) -> str | None:
    """`lockfileVersion` of a `pnpm-lock.yaml` read from YAML parser events without constructing package trees."""
    import yaml

    depth, key, found = 0, None, None
    try:
        for event in yaml.parse(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
            if isinstance(event, yaml.DocumentStartEvent):
                found = None
            elif isinstance(event, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
                depth += 1
            elif isinstance(event, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
                depth -= 1
                key = None if depth == 1 else key
            elif depth == 1 and key is None:
                key = getattr(event, "value", "")
            elif depth == 1:
                found, key = (
                    event.value if key == "lockfileVersion" and isinstance(event, yaml.ScalarEvent) else found
                ), None
    except yaml.YAMLError:
        return None
    return found


def node_restores(files, named=None) -> list[tuple[str, list[str], bool]]:
    """Node restores among `files`, each `(manager, folders, unlocked)`."""
    file_set, out = set(files), {}
    for manager, folders in restores_for(RESTORES, file_set).items():
        for target_folder in folders if RESTORES[manager].get("family") == "node" else ():
            other = (named or {}).get(target_folder)
            locked = any(posixpath.normpath(f"{target_folder}/{lock}") in file_set for lock in RESTORES[manager]["locks"])
            free = not locked and "unlocked" in RESTORES.get(other, {})
            out.setdefault((other, True) if free else (manager, False), []).append(target_folder)
    return [(manager, folders, unlocked) for (manager, unlocked), folders in out.items()]


def _load_yaml(text: str):
    import yaml

    try:
        return yaml.load(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    except yaml.YAMLError:
        return None


def _workspaces(manifest: dict, yaml_text: str, manager: str) -> list[str]:
    """Workspace member patterns read by `manager`: `pnpm-workspace.yaml` for pnpm, `workspaces` for npm/Yarn."""
    if manager != "pnpm":
        declared = manifest.get("workspaces")
        patterns = declared.get("packages") if isinstance(declared, dict) else declared
        return [str(p) for p in patterns if isinstance(p, str)] if isinstance(patterns, list) else []
    if not yaml_text:
        return []
    data = _load_yaml(yaml_text)
    packages = data.get("packages") if isinstance(data, dict) else None
    if not isinstance(packages, list):
        return []
    return [item for raw in packages if isinstance(raw, str) for item in [raw.strip()] if item]


def _json_object(text: str) -> dict | None:
    """The npm reader records unreadable sites. Preparation can still plan other roots."""
    try:
        data = json.loads(text.removeprefix("\ufeff"))
    except (ValueError, RecursionError, TypeError, AttributeError):
        return None
    return data if isinstance(data, dict) else None


def _lerna(text: str) -> dict:
    data = _json_object(text)
    if data is None:
        return {"packages": []}
    commands = data.get("command")
    overrides = commands.get("bootstrap") if isinstance(commands, dict) else None
    options = {**data, **(overrides if isinstance(overrides, dict) else {})}
    patterns = data.get("packages", LERNA_PACKAGES)
    return {
        "packages": [p for p in patterns if isinstance(p, str)] if isinstance(patterns, list) else [],
        "client": options.get("npmClient", "npm"),
        "workspaces": options.get("useWorkspaces", False),
        "ignore": options.get("ignore"),
        "scope": options.get("scope"),
    }


def lock_document(lock: str, lock_name: str) -> dict:
    """An npm or pnpm lockfile as a mapping; `{}` for one that is not."""
    if lock_name.endswith(".json"):
        return _json_object(lock) or {}
    from daodan.core.premap import npm_lock

    try:
        return npm_lock.pnpm_lock(lock)
    except ValueError:
        return {}


def locked_direct(name: str, data: dict, lock_name: str, importer: str = ".") -> str:
    """The version of the direct dependency `name` that the npm or pnpm lockfile `data` (`lock_document`) selects for the package
    in the folder `importer`, relative to the lockfile's; "" where the lockfile says none for that package. In npm's `packages`
    it is the nearest `node_modules/<name>` at or above the folder, as Node resolves it."""
    if lock_name.endswith(".json"):
        packages = data.get("packages")
        if not isinstance(packages, dict):  # lockfile v1: the root's own, in a table with no folders
            table = data.get("dependencies")
            packages = {f"node_modules/{name}": table.get(name)} if importer == "." and isinstance(table, dict) else {}
        if importer != "." and importer not in packages:
            return ""
        folder = PurePosixPath(importer)
        places = ((above / "node_modules" / name).as_posix() for above in (folder, *folder.parents))
        entry = next((packages[place] for place in places if isinstance(packages.get(place), dict)), {})
        return str(entry.get("version") or "")
    importers = data.get("importers")
    package = importers.get(importer) if isinstance(importers, dict) else data if importer == "." else None
    for field in ("devDependencies", "dependencies", "optionalDependencies"):
        table = package.get(field) if isinstance(package, dict) else None
        entry = table.get(name) if isinstance(table, dict) else None
        entry = entry.get("version") if isinstance(entry, dict) else entry
        if isinstance(entry, str):
            return versioning.pnpm_release(entry)
    return ""


def _locked_lerna_version(lock: str, lock_name: str = "package-lock.json", declared: str = "") -> str:
    """Lerna's version in the root's lockfile. In a `yarn.lock`, where the root declares a range, the entry whose
    descriptor is that range (`lerna@<range>`, Berry's `lerna@npm:<range>`), as Yarn resolves it; else the first."""
    if not lock:
        return ""
    if lock_name.endswith(".json"):
        return locked_direct("lerna", lock_document(lock, lock_name), lock_name)
    if lock_name == "pnpm-lock.yaml":
        data = lock_document(lock, lock_name)
        if found := locked_direct("lerna", data, lock_name):
            return found
        packages = data.get("packages")
        if isinstance(packages, dict):
            for key in packages:
                if isinstance(key, str) and (key.startswith("lerna@") or key.startswith("/lerna@")):
                    return key.split("@", 1)[1].split("(")[0]
        return ""
    if lock_name == "yarn.lock":
        data = _load_yaml(lock)
        if isinstance(data, dict) and "__metadata" in data:  # Berry's lockfile, which is YAML
            for key, entry in data.items():
                keys = {part.strip() for part in str(key).split(",")}
                if isinstance(entry, dict) and (f"lerna@npm:{declared}" in keys if declared else
                                                any(key.startswith("lerna@") for key in keys)):
                    return str(entry.get("version") or "")
            return ""
        # Yarn 1's lockfile is no YAML. Evaluated: Yarn's own reader, `@yarnpkg/parsers`, which the pre-map runs in its
        # container (`premap/mercury_yarn.py`); this plan is made on the host, where no container answers.
        # shortcut: the entries' keys and `version` lines, not Yarn's grammar; take the version from the pre-map when
        # it carries one.
        in_lerna = False
        for line in lock.splitlines():
            if line and not line[0].isspace():
                keys = {part.strip().strip('"') for part in line.strip().rstrip(":").split(",")}
                in_lerna = f"lerna@{declared}" in keys if declared else any(key.startswith("lerna@") for key in keys)
            elif in_lerna and line.strip().startswith("version "):
                return line.strip()[len("version ") :].strip().strip('"')
    return ""


def lerna_major(manifest: dict, lock: str, lock_name: str = "package-lock.json") -> int | None:
    declared = next(
        (str(manifest[field]["lerna"]) for field in DECLARED if isinstance(manifest.get(field), dict) and "lerna" in manifest[field]),
        "",
    )
    return versioning.npm_major(declared, locked=_locked_lerna_version(lock, lock_name, declared))


def _names(patterns: list[str], rel: str) -> bool:
    def match(pattern: str) -> bool:
        return workspace_glob(pattern.strip().strip("/").removeprefix("./")).fullmatch(rel) is not None

    return any(match(p) for p in patterns if not p.startswith("!")) and not any(
        match(p[1:]) for p in patterns if p.startswith("!")
    )


def _lerna_bootstraps(options: dict, name: str, manager: str | None) -> bool:
    if options["workspaces"] or (manager and manager != options["client"]):
        return False
    for field, should_match in (("scope", True), ("ignore", False)):
        patterns = options[field]
        if not patterns:
            continue
        patterns = [patterns] if isinstance(patterns, str) else patterns
        if not isinstance(patterns, list) or not isinstance(name, str) or not name or any(
            not isinstance(p, str) or any(c in p for c in "[]{}!\\()") for p in patterns
        ):
            return False
        if _names(patterns, name) != should_match:
            return False
    return True


def local_entries(rel: str, text: str) -> list[tuple[str, str, str]]:
    """`(entry, base_folder, path)` tuples of local filesystem dependencies in a Node manifest or lockfile."""
    name, base_folder = posixpath.basename(rel), folder_of(rel)
    found = []
    if name == "pnpm-lock.yaml":
        data = _load_yaml(text)
    else:
        data = _json_object(text)
    if not isinstance(data, dict):
        return []
    if name == "package.json":
        for field in DECLARED:
            for key, spec in (data.get(field) or {}).items() if isinstance(data.get(field), dict) else ():
                if isinstance(spec, str) and (spec.startswith((*NODE_LOCAL, *NODE_PATHS)) or spec in (".", "..")):
                    path = spec.split(":", 1)[1] if spec.startswith(NODE_LOCAL) else spec
                    found.append((f"{field}.{key}: {spec}", base_folder, path.removeprefix("//")))
    elif name in NPM_LOCKS:
        for key, entry in (data.get("packages") or {}).items() if isinstance(data.get("packages"), dict) else ():
            resolved = entry.get("resolved") if isinstance(entry, dict) else None
            if isinstance(resolved, str) and (entry.get("link") or resolved.startswith("file:")):
                found.append((f"packages.{key}: {resolved}", base_folder, resolved.removeprefix("file:")))
    elif name == "pnpm-lock.yaml":
        importers = data.get("importers") if isinstance(data.get("importers"), dict) else {".": data}
        for importer, deps in importers.items():
            for field in DECLARED:
                table = deps.get(field) if isinstance(deps, dict) else None
                for key, value in table.items() if isinstance(table, dict) else ():
                    version = value.get("version") if isinstance(value, dict) else value
                    if isinstance(version, str) and version.startswith(("link:", "file:")):
                        found.append((
                            f"importers.{importer}.{field}.{key}: {version}",
                            posixpath.normpath(posixpath.join(base_folder, str(importer))),
                            version.split(":", 1)[1],
                        ))
        for key, entry in (data.get("packages") or {}).items() if isinstance(data.get("packages"), dict) else ():
            resolution = entry.get("resolution") if isinstance(entry, dict) else None
            if isinstance(resolution, dict) and isinstance(resolution.get("directory"), str):
                found.append((f"packages.{key}", base_folder, resolution["directory"]))
    return found


def local_dependencies(files, read) -> list[dict]:
    return local_refusals(files, read, lambda rel: posixpath.basename(rel) in LOCAL_FILES, local_entries)


def _restore(manager: str, folders: list[str], unlocked: bool = False, *, scoped: bool = False) -> str:
    return restore_line(RESTORES, manager, folders, unlocked, scoped=scoped)


def _rebuild(manager: str, folders: list[str], *, scoped: bool = False) -> str:
    """Shell line running `manager`'s package lifecycle scripts (`rebuild`) across `folders`."""
    return rebuild_line(RESTORES, manager, folders, scoped=scoped, corepack=(COREPACK, COREPACK_INSTALL))


def toolchains_at(stated, root: str) -> list[dict]:
    return nearest_toolchains(stated, root, TOOLCHAINS)


def _parents(target_folder: str, manifests: dict) -> list[str]:
    return [root for root in sorted(manifests, key=len, reverse=True) if inside(target_folder, root)]


def _corepack_manager_in(manifest: dict) -> str | None:
    """Package manager name Corepack reads from one `package.json`, or None when undeclared."""
    declared = manifest.get("packageManager")
    if isinstance(declared, str) and declared.strip():
        return declared.strip().split("@", 1)[0]
    dev = manifest.get("devEngines")
    if isinstance(dev, dict) and dev.get("packageManager"):
        pm = dev["packageManager"]
        if isinstance(pm, dict) and isinstance(pm.get("name"), str) and pm["name"].strip():
            return pm["name"].strip()
        if isinstance(pm, list):
            for entry in pm:
                if isinstance(entry, dict) and isinstance(entry.get("name"), str) and entry["name"].strip():
                    return entry["name"].strip()
        return ""
    return None


def corepack_manager(target_folder: str, manifests: dict) -> str | None:
    """Nearest Corepack package manager name at `target_folder` or above, or None when absent."""
    for root in _parents(target_folder, manifests):
        if (found := _corepack_manager_in(manifests[root])) is not None:
            return found
    return None


def corepack_names(target_folder: str, manifests: dict, manager: str | None = None) -> bool:
    """Whether the nearest Corepack `packageManager` at `target_folder` or above declares `manager` (or any manager)."""
    found = corepack_manager(target_folder, manifests)
    return found is not None if manager is None else found == manager


def _corepack_mismatch(target_folder: str, manifests: dict, manager: str) -> bool:
    """Whether an ancestor's Corepack `packageManager` names a different manager than `manager`."""
    found = corepack_manager(target_folder, manifests)
    return found is not None and found != manager


def yarn_lock_classic(text: str) -> bool:
    """Whether `text` carries Yarn Classic's v1 header (`# yarn lockfile v1`, never Berry's `__metadata:`)."""
    # Official header written by yarnpkg/yarn `src/lockfile/stringify.js` (`LOCKFILE_VERSION = 1`).
    # Plain magic-header check: Yarn v1 lockfiles are custom non-YAML text with no tree-sitter grammar.
    lines = text.splitlines()
    return "# yarn lockfile v1" in (line.strip() for line in lines[:5]) and not any(
        line.startswith("__metadata:") for line in lines[:20]
    )


# The lockfile formats the latest pnpm refuses, each with the newest line that installs it frozen, so without writing it: the owner's
# rule for a tool's versions (AGENTS.md, «Regole per versione degli esperti»), one line of the register each. pnpm 10 «Removed conversion
# from lockfile v6 to v9. If you need v6-to-v9 conversion, use pnpm CLI v9» (pnpm/CHANGELOG.md at v10.0.0); pnpm 9 takes a format "6.0"
# under --frozen-lockfile (`needsFullResolution` in dist/pnpm.cjs of 9.15.9). pnpm has no command that names the formats it reads.
PNPM_LINES = {"6.0": "9"}


def pnpm(target_folder: str, manifests: dict, read) -> dict | None:
    """The pnpm of a folder where Corepack finds no declaration: an exact `engines.pnpm`, else the newest that reads its lockfile."""
    if corepack_names(target_folder, manifests, "pnpm"):
        return None
    for root in _parents(target_folder, manifests):
        engines = manifests[root].get("engines")
        version = engines.get("pnpm") if isinstance(engines, dict) else None
        if version:
            if isinstance(version, str) and versioning.tool_request(version) == "pin":
                return {"version": version, "declared_in": posixpath.join(root, "package.json#engines.pnpm")}
            break
    try:
        text = read(posixpath.normpath(f"{target_folder}/pnpm-lock.yaml"))
    except (OSError, KeyError):
        text = ""
    return {"version": PNPM_LINES.get(pnpm_lock_version(text or "") or "", "latest")}


def yarn(target_folder: str, manifests: dict, read, files=()) -> dict | None:
    """Yarn version for Corepack when no nearest `packageManager` names Yarn.

    Yarn Classic (1.x) and Berry (2+) have incompatible lockfiles: running `yarn@latest` (Berry) on a Classic v1
    lockfile always triggers migration (`YN0087`) and aborts under `--immutable` (`YN0028`).
    """
    if corepack_names(target_folder, manifests, "yarn"):
        return None
    for root in _parents(target_folder, manifests):
        engines = manifests[root].get("engines")
        version = engines.get("yarn") if isinstance(engines, dict) else None
        if version:
            if isinstance(version, str) and versioning.tool_request(version) == "pin":
                return {"version": version, "declared_in": posixpath.join(root, "package.json#engines.yarn")}
            break
    lock_rel = posixpath.normpath(f"{target_folder}/yarn.lock")
    yarnrc_rel = posixpath.normpath(f"{target_folder}/.yarnrc.yml")
    files_set = set(files)
    if read is not None and (not files_set or (lock_rel in files_set and yarnrc_rel not in files_set)):
        try:
            text = read(lock_rel)
            has_yarnrc = False if files_set else bool(read(yarnrc_rel))
        except (OSError, KeyError):
            text, has_yarnrc = "", False
        if text and not has_yarnrc and yarn_lock_classic(text):
            return {"version": "1"}
    return {"version": "latest"}


def npm_request(root: str, manifests: dict) -> dict | None:
    """The nearest npm constraint, including Corepack's optional integrity suffix."""
    for parent in _parents(root, manifests):
        manifest = manifests[parent]
        manager = manifest.get("packageManager")
        if isinstance(manager, str) and manager.startswith("npm@"):
            version, field = manager[4:].partition("+sha")[0], "packageManager"
        elif isinstance(engines := manifest.get("engines"), dict) and isinstance(engines.get("npm"), str):
            version, field = engines["npm"], "engines.npm"
        else:
            continue
        return {"tool": "npm", "version": version, "declared_in": posixpath.join(parent, "package.json#" + field)}
    return None


# The same for npm: «As of npm v12, `npm-shrinkwrap.json` is no longer read or written by npm» (package-lock-json.md of 12.2.3), and
# its `npm ci` stops where no package-lock.json stands beside the file. 11.21.3 installs what the file holds.
NPM_LINES = {"npm-shrinkwrap.json": "<12"}


def npm(root: str, restored: str, manifests: dict, files, *, bundled: bool) -> list[dict]:
    """The npm of a folder: what its manifest asks for, and the line that reads the lockfile of the folder it is `restored` from,
    when that leaves the choice open. `bundled`: a declared Node brings its own npm, older than 12 in every release up to Node 26."""
    from daodan.core.premap import npm_lock

    request = npm_request(root, manifests)
    asked = [request] if request else []
    open_choice = (versioning.tool_request(request["version"]) == "range"
                   and not npm_lock.excludes(request, upper=npm_lock.NO_SHRINKWRAP_FROM)) if request else not bundled
    if open_choice:
        locks = [posixpath.normpath(f"{restored}/{name}") for name in NPM_LINES]
        asked += [{"tool": "npm", "version": NPM_LINES[posixpath.basename(lock)], "declared_in": lock}
                  for lock in npm_lock.effective_locks([lock for lock in locks if lock in files], manifests).values()]
    return asked


def plan_runtime(roots, restores: dict, manifests: dict, read, stated, *, files=()) -> dict:
    """Resolve per-directory Node/Bun/pnpm/Yarn scopes for dependency restores, lifecycle scripts, and app commands."""
    from daodan.core import preparation as _prep

    pnpms = {target_folder: pnpm(target_folder, manifests, read) for target_folder in restores.get("pnpm", ())}
    yarns = {target_folder: yarn(target_folder, manifests, read, files) for target_folder in restores.get("yarn", ())}
    owners = {target_folder: manager for manager, folders in restores.items()
              if manager != "lerna" for target_folder in folders}
    for target_folder in restores.get("lerna", ()):
        owners.setdefault(target_folder, "lerna")
    scopes, chains = {}, {}
    runners = roots if isinstance(roots, dict) else {}
    for root in sorted({*(posixpath.normpath(root or ".") for root in roots), *owners}):
        declarations = toolchains_at(stated, root)
        owner = max(
            (target_folder for target_folder in owners if inside(root, target_folder)),
            key=lambda target_folder: (target_folder != ".", len(target_folder)),
            default=None,
        )
        required = {"node", *runners.get(root, ())}
        if owners.get(owner) in {"bun", "npm"}:
            required.add(owners[owner])
        if "npm" in required:
            bundled = any(item["tool"] == "node" and str(item.get("version") or "").strip() for item in declarations)
            declarations += npm(root, owner if owners.get(owner) == "npm" else root, manifests, files, bundled=bundled)
        valid = [item for item in declarations if item["tool"] in _prep.mised_tools([item])]
        # Never turn a rejected declaration into permission to select another version.
        defaults = required.difference(item["tool"] for item in declarations)
        # Keep the npm bundled with a project-declared Node release unless npm itself is declared:
        # npm@latest drops older Node lines (e.g. npm 12 requires Node ^22.22.2 || ^24.15.0 || >=26).
        if any(item["tool"] == "node" and str(item.get("version") or "").strip() for item in declarations):
            defaults.discard("npm")
        versions = tuple(sorted({(item["tool"], str(item.get("version") or "").lstrip("v")) for item in valid}
                                | {(tool, "") for tool in defaults}))
        if versions and versions not in chains:
            bin_dir = f"{T}/node-env/{len(chains)}/bin"
            chains[versions] = (bin_dir, _prep.toolchains(valid, required=defaults, bin_dir=bin_dir))
        owner_mgr = owners.get(owner)
        manager = pnpms.get(owner) if owner_mgr == "pnpm" else None
        yarn_pin = yarns.get(owner) if owner_mgr == "yarn" else None
        mismatch = owner is not None and owner_mgr in COREPACK_MANAGERS and _corepack_mismatch(owner, manifests, owner_mgr)
        scopes[root] = {
            "bin": chains[versions][0] if versions else "",
            "pnpm": manager,
            **({"yarn": yarn_pin} if yarn_pin else {}),
            **({"corepack_strict": False} if mismatch else {}),
            "manager": owner_mgr,
            "folder": owner,
            "declared": declarations,
            "failure": failure_marker(owner_mgr, owner) if owner else "",
            "required": sorted({tool for tool, _ in versions}),
            # a second version or name of a tool, which mise does not install beside the first
            "conflict": bool(versions and chains[versions][1]["gaps"]),
        }
    return {
        "scopes": scopes,
        "lines": [line for _, chain in chains.values() for line in chain["lines"]],
        "files": list(dict.fromkeys(file for _, chain in chains.values() for file in chain["files"])),
        "hosts": tuple(dict.fromkeys(host for _, chain in chains.values() for host in chain["hosts"])),
        "gaps": [gap for _, chain in chains.values() for gap in chain["gaps"]],
    }


def _yarn_version(pin) -> str | None:
    if isinstance(pin, dict):
        return pin.get("version")
    return pin if isinstance(pin, str) and pin else None


def prefix(scope: dict) -> str:
    """Environment prefix for a command run under `scope`'s isolated Node/Corepack tools."""
    parts = [f'PATH={T}/corepack/bin:{scope["bin"]}:"$PATH"'] if scope.get("bin") else []
    if pin := scope.get("pnpm"):
        cache = shlex.quote(f"{HOME}/corepack/pnpm-{pin['version']}")
        parts.append(f"COREPACK_HOME={cache} COREPACK_DEFAULT_TO_LATEST=0")
    elif yarn_ver := _yarn_version(scope.get("yarn")):
        cache = shlex.quote(f"{HOME}/corepack/yarn-{yarn_ver}")
        parts.append(f"COREPACK_HOME={cache} COREPACK_DEFAULT_TO_LATEST=0")
    if scope.get("corepack_strict") is False:
        parts.append("COREPACK_ENABLE_STRICT=0")
    return (" ".join(parts) + " ") if parts else ""


def scoped_steps(steps: list[dict], scopes: dict) -> list[dict]:
    """Expose the same tools in each selected CI shell as in its folder's restore and start."""
    if not scopes:
        return steps
    bound = []
    for step in steps:
        scope = scopes.get(posixpath.normpath(step.get("cwd") or "."), {})
        explicit = {
            "PATH", "COREPACK_HOME", "COREPACK_DEFAULT_TO_LATEST", "COREPACK_ENABLE_STRICT",
        }.intersection(step.get("env") or {})
        if not step.get("run") or explicit or scope.get("conflict"):
            bound.append(step)
            continue
        if env := prefix(scope):
            # Each step has its own shell. The restore's exports do not survive into it.
            step = {**step, "run": f"export {env.rstrip()}\n{step['run']}"}
        bound.append(step)
    return bound


def restore_scoped(scope: dict, line: str, *, install: bool = True) -> str:
    """Wrap `line` in `scope`'s isolated Node/Corepack environment and failure marker."""
    if scope.get("conflict"):
        return ":"  # the toolchain gap already records why this scope cannot restore or run scripts
    env = prefix(scope)
    if scope.get("failure"):
        env += f'DAODAN_RESTORE_FAILURE={scope["failure"]} '
    if not env:
        return line
    pin = scope.get("pnpm")
    yarn_ver = _yarn_version(scope.get("yarn"))
    activate = ""
    if (pin or yarn_ver) and install:
        spec = f"pnpm@{pin['version']}" if pin else f"yarn@{yarn_ver}"
        activate = (
            f"{COREPACK_INSTALL}; {COREPACK}; "
            f"corepack install -g {shlex.quote(spec)} >&2 || {{ echo {shlex.quote(f'DAODAN-MISSING {spec}')} >&2;"
            ' touch "$DAODAN_RESTORE_FAILURE"; exit 1; }; '
        )
    # Refuse the image's fallback binary when installation failed or a declared range is unmet.
    # This runs inside Kiri, before dependency installation and before any lifecycle script.
    if scope.get("required"):
        check = verify({**scope, "failure": ""})
        marker = 'touch "$DAODAN_RESTORE_FAILURE"; ' if scope.get("failure") else ""
        failed = shlex.quote(f"DAODAN-RESTORE-FAILED {scope.get('manager') or 'node'} {scope.get('folder') or '.'}")
        report = f"printf '%s\\n' {failed} \"$unmet\" DAODAN-RESTORE-END >&2; "
        activate = f"unmet=$({{ {check}; }} 2>&1) || {{ {report}{marker}exit 1; }}; " + activate
    return f"{env}sh -c {shlex.quote(activate + line)} || true"


def _asked(declared) -> dict[tuple[str, str], str]:
    """What the files ask of the installed tools, each request with the files that state it. The choice passes over a
    channel's name for a version of its tool (`lts/hydrogen` in an `.nvmrc`, 20 in the CI): the version it installed is
    not asked to be of that channel."""
    from daodan.core import preparation as _prep

    chosen, files = _prep._requests(declared)[0], {}
    for item in declared:
        tool, version = item["tool"], str(item.get("version") or "").strip()
        if version and (versioning.tool_request(version) != "name"
                        or _prep._requests([item])[0].get(tool) == chosen.get(tool)):
            file = str(item.get("declared_in") or "the project").partition("#")[0]
            files.setdefault((tool, version), set()).add(file)
    return {request: f"{request[1]} of {' and '.join(sorted(where))}" for request, where in files.items()}


def verify(scope: dict) -> str:
    """Shell predicate verifying that `scope`'s restore succeeded and that its tools meet what the files ask of them. A
    check that fails says on stderr what is not met and which files ask it."""
    if scope.get("conflict"):
        return "false"

    def told(check: str, said: str) -> str:
        return f"{{ {check} || {{ printf '%s\\n' {said} >&2; false; }}; }}"

    asked = _asked(scope.get("declared", ()))
    checks = [f'test ! -f {scope["failure"]}'] if scope.get("failure") else []
    for tool in scope.get("required", ()):
        said = ": ".join([f"{tool} is not installed", *(text for (of, _), text in asked.items() if of == tool)])
        checks.append(told(f'test -x {scope["bin"]}/{tool}', shlex.quote(said)))
    for (tool, version), text in asked.items():
        alias = version.lower()
        if tool == "node" and (alias == "lts" or alias.startswith("lts/")):
            name = "*" if alias == "lts" else alias.removeprefix("lts/")
            lts = shlex.quote(
                "const lts = process.release.lts; process.exit(typeof lts === 'string' && "
                "(process.argv[1] === '*' || lts.toLowerCase() === process.argv[1]) ? 0 : 1)"
            )
            check = f"{prefix(scope)}node -e {lts} -- {shlex.quote(name)}"
        elif versioning.tool_request(version) != "name":
            check = f'{T}/node/bin/node -e {SATISFIES} -- "$v" {shlex.quote(version)}'
        else:
            continue
        said = f'"{tool} $v"' + shlex.quote(f" does not meet {text}")
        checks.append(told(f"v=$({prefix(scope)}{tool} --version) && {check}", said))
    return " && ".join(checks) or ":"


def npm_refusal(rel: str, read) -> dict | None:
    """The preventive check of one npm root, before `npm ci` and the rebuild run any script: this producer reads the
    effective lock and passes its exact releases from the public registry (`npm_lock.locked(public_only=True)`) to
    `security.preflight.refuse`, which reads no file. A refusal removes the root; any other gap keeps it planned."""
    from daodan.core.premap import npm_lock
    from daodan.security import preflight
    try:
        lock = json.loads(read(rel).removeprefix("\ufeff"))
        if not isinstance(lock, dict):
            raise ValueError("the npm lock is not an object")
    except (OSError, ValueError, TypeError, AttributeError, RecursionError) as error:
        return {"kind": "dependency_check_unavailable", "reason_code": "lock_unreadable",
                "detail": f"Could not read the releases of {rel} before the npm restore ({type(error).__name__}).",
                "remedy": "Check the npm lockfile and refresh the snapshot."}
    if not isinstance(lock.get("packages"), dict):  # lockfile v1 and older: no packages table to read releases from
        return {"kind": "dependency_check_unavailable", "reason_code": "lock_format_unsupported",
                "detail": f"{rel} has no packages table (npm lockfile v1): its releases were not checked before the"
                          " npm restore.", "remedy": "Regenerate the lockfile with npm 7 or later."}
    rows = npm_lock.locked(lock["packages"], rel, public_only=True).get("locked", ())
    gap = preflight.refuse("npm", [(row["name"], row["version"]) for row in rows])
    if gap is None:
        return None
    said = "Skipped npm restore for" if gap["kind"] == "malicious_dependency_refused" else (
        "Planned the npm restore without a malware check for")
    return {**gap, "detail": f"{said} {rel}. {gap['detail']}"}


def _corepack_groups(
    manager: str, folders: list[str], manifests: dict, read, files_set: set[str],
) -> tuple[dict[tuple[str | None, bool], list[str]], set[str | None], bool]:
    """Group Corepack restore/rebuild folders by `(default_version, parent_mismatch)`."""
    by_key: dict[tuple[str | None, bool], list[str]] = {}
    non_named: set[str | None] = set()
    has_mismatch = False
    for target_folder in folders:
        named_here = corepack_names(target_folder, manifests, manager)
        if named_here:
            ver = None
        elif manager == "pnpm":
            ver = (pnpm(target_folder, manifests, read) or {}).get("version")
        else:
            ver = (yarn(target_folder, manifests, read, files_set) or {}).get("version")
        mismatch = _corepack_mismatch(target_folder, manifests, manager)
        has_mismatch = has_mismatch or mismatch
        by_key.setdefault((ver, mismatch), []).append(target_folder)
        if not named_here:
            non_named.add(ver)
    return by_key, non_named, has_mismatch


def _corepack_env(manager: str, ver: str | None, mismatch: bool) -> str:
    parts = []
    if ver is not None:
        cache = shlex.quote(f"{HOME}/corepack/{manager}-{ver}")
        parts.append(f"COREPACK_HOME={cache} COREPACK_DEFAULT_TO_LATEST=0")
    if mismatch:
        parts.append("COREPACK_ENABLE_STRICT=0")
    return " ".join(parts)


def node_prepare(files, read, stated=(), *, runtime_roots=None, toolchains=()) -> dict:
    """`{restores, lines, generate, hosts, gaps}` (plus `runtime` when `runtime_roots` is given) for Node packages."""
    files, named, manifests = list(files), {}, {}
    files_set = set(files)
    for rel in files:
        if posixpath.basename(rel) == "package.json":
            try:
                manifest = _json_object(read(rel)) or {}
            except (OSError, ValueError):
                manifest = {}
            manifests[folder_of(rel)] = manifest
            manager = str(manifest.get("packageManager") or "").split("@")[0]
            if manager:
                named[folder_of(rel)] = manager

    workspace_cache: dict[tuple[str, str], tuple[str, ...]] = {}

    def covered(target_folder: str, roots_map: dict[str, str]) -> bool:
        def names(root: str, manager: str) -> bool:
            key = (root, manager)
            if key not in workspace_cache:
                yaml_rel = posixpath.normpath(f"{root}/pnpm-workspace.yaml")
                workspace_cache[key] = _workspaces(
                    manifests.get(root, {}), read(yaml_rel) if yaml_rel in files_set else "", manager
                )
            return _names(
                workspace_cache[key],
                target_folder if root == "." else target_folder[len(root) + 1 :],
            )

        return any(
            root != target_folder and inside(target_folder, root) and names(root, manager)
            for root, manager in roots_map.items()
        )

    lerna = {folder_of(rel): _lerna(read(rel)) for rel in files if posixpath.basename(rel) == "lerna.json"}

    def lerna_root(target_folder: str, owners: dict[str, str]) -> str | None:
        return next(
            (
                root
                for root in sorted(lerna, key=len, reverse=True)
                if root in owners
                and root != target_folder
                and inside(target_folder, root)
                and _names(lerna[root]["packages"], target_folder if root == "." else target_folder[len(root) + 1 :])
            ),
            None,
        )

    found = node_restores(files, named)
    roots: dict[str, str] = {}
    for manager, target_folder in sorted(
        ((m, f) for m, folders, _unlocked in found for f in folders),
        key=lambda item: (0 if item[1] == "." else item[1].count("/") + 1, item[1]),
    ):
        if not covered(target_folder, roots):
            roots[target_folder] = manager
    found = [(manager, [f for f in folders if f in roots], unlocked) for manager, folders, unlocked in found]
    found = [row for row in found if row[1]]
    local = local_dependencies(files, read)
    blocked = refused({f for _manager, folders, _unlocked in found for f in folders}, [*local, *stated])
    # Apply before both the install and the later lifecycle commands, including scoped restores.
    from daodan.core.premap import npm_lock
    for root, rel in sorted(npm_lock.effective_locks(files, manifests).items()):
        if roots.get(root) != "npm" or root in blocked:
            continue
        if gap := npm_refusal(rel, read):
            local.append({**gap, "file": rel, "path": root})
            if gap["kind"] == "malicious_dependency_refused":
                blocked.add(root)
    found = [
        (manager, kept, unlocked)
        for manager, folders, unlocked in found
        for kept in [[f for f in folders if f not in blocked]]
        if kept
    ]
    generation = found
    lerna_versions = {}
    for root in (lerna.keys() & roots.keys()) - blocked:
        lock = next(
            (
                posixpath.normpath(f"{root}/{name}")
                for name in (*NPM_LOCKS, "pnpm-lock.yaml", "yarn.lock")
                if posixpath.normpath(f"{root}/{name}") in files_set
            ),
            None,
        )
        lerna_versions[root] = lerna_major(
            manifests.get(root, {}),
            read(lock) if lock else "",
            posixpath.basename(lock) if lock else "package-lock.json",
        )
    owner: dict[str, str] = {}
    bootstrap: set[str] = set()
    for target_folder, manager in roots.items():
        if target_folder in blocked:
            continue
        root = lerna_root(target_folder, owner)
        major = lerna_versions.get(root)
        if (
            root is not None
            and major is not None
            and major < 7
            and _lerna_bootstraps(lerna[root], manifests.get(target_folder, {}).get("name") or "", manager)
        ):
            bootstrap.add(root)
        else:
            owner[target_folder] = manager
    found = [
        (manager, kept, unlocked)
        for manager, folders, unlocked in found
        for kept in [[f for f in folders if f in owner]]
        if kept
    ]
    plan_map: dict[str, list[str]] = {}
    for manager, folders, _unlocked in found:
        plan_map[manager] = sorted(plan_map.get(manager, []) + folders)

    gaps = list(local)
    gaps += [
        {
            "kind": "lifecycle_scripts_not_run",
            "manager": "bun",
            "path": target_folder,
            "detail": "Bun has no rebuild: the packages' lifecycle scripts were not run",
        }
        for target_folder in plan_map.get("bun", ())
        if any(
            (other == target_folder or covered(other, {target_folder: "bun"}))
            and any(manifest.get(f) for f in DECLARED)
            for other, manifest in manifests.items()
        )
    ]
    for target_folder, manifest in sorted(manifests.items()):
        if target_folder in owner or not any(manifest.get(field) for field in DECLARED) or any(
            inside(target_folder, b) for b in blocked
        ):
            continue
        if covered(target_folder, owner):
            continue
        root = lerna_root(target_folder, owner)
        major = lerna_versions.get(root)
        detail = "no workspace above names this folder"
        if root is not None:
            if major is None or major < 7:
                if _lerna_bootstraps(lerna[root], manifest.get("name") or "", named.get(target_folder)):
                    bootstrap.add(root)
                    continue
                detail = f"the Lerna bootstrap at {root} does not cover this folder"
            else:
                detail = (
                    f"Lerna {major} at {root} has no bootstrap (removed in Lerna 7), and the workspaces of its"
                    " package manager do not name this folder"
                )
        root = max((o for o in owner if inside(target_folder, o)), key=len, default=None)
        gaps.append({
            "kind": "restore_failed",
            "manager": owner.get(root),
            "path": target_folder,
            "detail": f"its packages are not installed: {detail}",
        })
    if bootstrap:
        plan_map["lerna"] = sorted(bootstrap)
    runtime = {}
    if runtime_roots is not None:
        environs = {manager: set(folders) for manager, folders in plan_map.items()}
        for manager, folders, _unlocked in generation:
            environs.setdefault(manager, set()).update(folders)
        runtime = plan_runtime(runtime_roots, environs, manifests, read, toolchains, files=files_set)
        scopes = runtime["scopes"]
        lines = [
            restore_scoped(
                scopes[target_folder],
                (
                    (f"{COREPACK_INSTALL}; " if RESTORES[manager].get("before") == COREPACK else "")
                    + _restore(manager, [target_folder], unlocked, scoped=True)
                ),
            )
            for manager, folders, unlocked in found
            for target_folder in folders
        ]
        if bootstrap:
            lines += [
                restore_scoped(scopes[target_folder], _restore("lerna", [target_folder], scoped=True))
                for target_folder in sorted(bootstrap)
            ]
        generate = [
            restore_scoped(scopes[target_folder], _rebuild(manager, [target_folder], scoped=True), install=False)
            for manager, folders, _unlocked in generation
            for target_folder in folders
        ]
    else:
        lines, generate = [], []
        for manager, folders, unlocked in found:
            head = f"{COREPACK_INSTALL}; " if RESTORES[manager].get("before") == COREPACK else ""
            if manager not in COREPACK_MANAGERS:
                lines.append(head + _restore(manager, folders, unlocked))
                continue
            by_key, non_named, has_mismatch = _corepack_groups(manager, folders, manifests, read, files_set)
            if len(non_named) <= 1 and not has_mismatch:
                default_ver = next(iter(non_named), None)
                default_line = (
                    f"{COREPACK}; corepack install -g {shlex.quote(f'{manager}@{default_ver}')} >&2"
                    f" || echo {shlex.quote(f'DAODAN-MISSING {manager}@{default_ver}')} >&2; "
                    if default_ver
                    else ""
                )
                lines.append(head + default_line + _restore(manager, folders, unlocked))
                continue
            for (ver, mismatch), group in by_key.items():
                env_str = _corepack_env(manager, ver, mismatch)
                install_line = (
                    f"{COREPACK}; corepack install -g {shlex.quote(f'{manager}@{ver}')} >&2"
                    f" || echo {shlex.quote(f'DAODAN-MISSING {manager}@{ver}')} >&2; "
                    if ver is not None
                    else ""
                )
                body = install_line + _restore(manager, group, unlocked)
                lines.append(f"{head}{env_str} sh -c {shlex.quote(body)}" if env_str else head + body)
        if bootstrap:
            lines.append(_restore("lerna", sorted(bootstrap)))
        for manager, folders, _unlocked in generation:
            if manager not in COREPACK_MANAGERS:
                generate.append(_rebuild(manager, folders))
                continue
            by_key, non_named, has_mismatch = _corepack_groups(manager, folders, manifests, read, files_set)
            if len(non_named) <= 1 and not has_mismatch:
                generate.append(_rebuild(manager, folders))
                continue
            for (ver, mismatch), group in by_key.items():
                env_str = _corepack_env(manager, ver, mismatch)
                body = _rebuild(manager, group)
                generate.append(f"{env_str} sh -c {shlex.quote(body)}" if env_str else body)
    return {
        "restores": plan_map,
        "lines": lines,
        "generate": generate,
        "gaps": gaps,
        "hosts": tuple(dict.fromkeys(host for manager in plan_map for host in RESTORES[manager]["hosts"])),
        **({"runtime": runtime} if runtime else {}),
    }


def prepared_roots(project_dir: Path, roots, refused_gaps=(), *, runtime_roots=None, toolchains=()) -> dict:
    """Plan Node restores for package folders `roots` in `project_dir`, keeping the project's native linker."""
    from daodan.core import confinement, source_files

    project_root = Path(project_dir).resolve()
    names = (
        "package.json",
        "pnpm-workspace.yaml",
        "lerna.json",
        ".yarnrc.yml",
        *(lock for spec in RESTORES.values() if spec.get("family") == "node" for lock in spec.get("locks", ())),
    )
    files: list[str] = []
    for root in sorted(roots):
        for name in names:
            rel = posixpath.join(root, name)
            try:
                path = confinement.safe_subpath(project_root, rel)
            except confinement.ConfinementError:
                continue
            if path.is_file():
                files.append(rel)

    def _read(rel: str) -> str:
        try:
            path = confinement.safe_subpath(project_root, rel)
            loaded = confinement.read_source(project_root, path, source_files.MAX_FILE_BYTES)  # a lockfile can pass 2 MB
        except (OSError, confinement.ConfinementError):
            return ""
        return loaded[1].decode("utf-8", errors="replace") if loaded is not None else ""

    return node_prepare(
        files,
        _read,
        refused_gaps,
        runtime_roots=runtime_roots,
        toolchains=toolchains,
    )
