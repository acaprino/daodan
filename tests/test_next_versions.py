"""The routes of a Next.js project in every measured version, found by Daodan in its own Kiri and compared with a `next build`.

    DAODAN_CONTAINER_SMOKE=1 python -B -m pytest -q -s -p no:cacheprovider tests/test_next_versions.py -k real_versions

The cases are the rows of `benchmarks/tool-coverage/version-cases.json` for Next.js: the version, the project and what is expected,
written before the run. Each case restores its project, runs the commands of `nextjs.py`, then, in the same container and after
them, the project's `next build` and the reading of the manifests it writes: they say, with no part of Daodan, which addresses the
build serves. Every run prints `EVIDENCE` and one JSON line: `benchmarks/tool-coverage/results/next-versions.jsonl` keeps them.

**Example.** The shop on `14.2.3` has `app/account/page.tsx`. Daodan lists `/account` for that file, the manifest of the build
serves `/account`, and the line says that Next.js 14.2.3 ran on that Node.js.
"""
from datetime import date
import json
import os
from pathlib import Path
import subprocess

import pytest
import yaml

from daodan.core import container_runner, egress, entry_points, premap, snapshot, versions
from daodan.core.entry_points import nextjs

ROOT = Path(__file__).resolve().parents[1]
[PLAN] = [operation for operation in json.loads((ROOT / "benchmarks/tool-coverage/version-cases.json").read_text(
    encoding="utf-8"))["technologies"]["nextjs"]["operations"] if operation["id"] == "list-routes"]
CASES = {case["id"]: {**PLAN["projects"].get(case["project"], {}), **case} for case in PLAN["cases"]}
FIXTURES = {"next-shop": ROOT / "tests/fixtures/benchmarks/system-map/real-paths/next-shop",
            "js-nextjs": ROOT / "tests/fixtures/benchmarks/project-model/fixtures/js-nextjs"}
EXAMPLES = ROOT / "examples"
RUNS = ROOT / "benchmarks/tool-coverage/results/next-versions.jsonl"

REACT = {"react": "18.3.1", "react-dom": "18.3.1"}  # the one release Next.js 14, 15 and 16 all accept
TYPED = {"typescript": "5.9.3", "@types/react": "18.3.12", "@types/node": "22.9.0"}
PAGE = "export default function {0}() {{ return <p>{0}</p>; }}\n"
LAYOUT = ("export default function Root({ children }: { children: React.ReactNode }) {\n"
          "  return <html lang=\"en\"><body>{children}</body></html>;\n}\n")
# With the slot `@modal`, Next.js gives the layout one more property.
SLOTTED = ("export default function Root({ children, modal }: { children: React.ReactNode; modal: React.ReactNode }) {\n"
           "  return <html lang=\"en\"><body>{children}{modal}</body></html>;\n}\n")
CONFIG = "export default {{ {0} }};\n"


def manifest(name: str, spec: str, **more) -> str:
    return json.dumps({"name": name, "version": "1.0.0", "private": True, "dependencies": {"next": spec, **REACT},
                       "devDependencies": TYPED, **more}, indent=1)


# Both routers, TypeScript and JavaScript, a route group, a slot that intercepts a route, dynamic segments, and the files that are
# no address: a private folder, a metadata file, a layout, the application of the Pages Router.
ROUTERS = {
    "app/layout.tsx": SLOTTED, "app/default.tsx": PAGE.format("Default"), "app/page.tsx": PAGE.format("Home"),
    "app/(shop)/cart/page.tsx": PAGE.format("Cart"), "app/orders/[id]/page.tsx": PAGE.format("Order"),
    "app/docs/[...slug]/page.jsx": PAGE.format("Docs"), "app/photo/[id]/page.tsx": PAGE.format("Photo"),
    "app/@modal/default.tsx": "export default function None() { return null; }\n",
    "app/@modal/(.)photo/[id]/page.tsx": PAGE.format("PhotoModal"),
    "app/api/pay/route.ts": "export async function POST() { return Response.json({ paid: true }); }\n",
    "app/api/health/route.js": "export function GET() { return Response.json({ ok: true }); }\n",
    "app/_drafts/page.tsx": PAGE.format("Draft"),
    "app/sitemap.ts": "export default function sitemap() { return [{ url: \"https://shop.example/\" }]; }\n",
    "pages/_app.tsx": ("import type { AppProps } from \"next/app\";\n"
                       "export default function App({ Component, pageProps }: AppProps) { return <Component {...pageProps} />; }\n"),
    "pages/about.jsx": PAGE.format("About"), "pages/legacy/[slug].tsx": PAGE.format("Legacy"),
    "pages/api/ping.ts": ("import type { NextApiRequest, NextApiResponse } from \"next\";\n"
                          "export default function handler(_: NextApiRequest, res: NextApiResponse) { res.json({ ok: true }); }\n"),
}
SMALL = {"app/layout.tsx": LAYOUT, "app/page.tsx": PAGE.format("Home")}


def files_of(case: dict) -> dict[str, str]:
    """The files of a project written here, with the versions and the options its case gives."""
    spec, options = case.get("declares", case["next"]), CONFIG.format(case.get("config", ""))
    if case["project"] == "routers":
        return {**ROUTERS, "package.json": manifest("shop", spec, **case.get("manifest", {})), "next.config.mjs": options}
    if case["project"] == "conflict":  # both routers claim /about
        return {**SMALL, "app/about/page.tsx": PAGE.format("About"), "pages/about.tsx": PAGE.format("OldAbout"),
                "package.json": manifest("shop", spec), "next.config.mjs": options}
    if case["project"] == "workspace":  # two versions side by side, and a third folder whose configuration throws
        web = {f"apps/web/{rel}": text for rel, text in SMALL.items()}
        admin = {f"apps/admin/{rel}": text for rel, text in SMALL.items()}
        broken = {f"apps/broken/{rel}": text for rel, text in SMALL.items()}
        return {**web, **admin, **broken,
                "package.json": json.dumps({"name": "shops", "private": True, "workspaces": ["apps/*"]}),
                "apps/web/package.json": manifest("web", case["also"]["declares"]), "apps/web/next.config.mjs": options,
                "apps/web/app/orders/page.tsx": PAGE.format("Orders"),
                "apps/admin/package.json": manifest("admin", spec), "apps/admin/next.config.mjs": options,
                "apps/admin/app/users/page.tsx": PAGE.format("Users"),
                "apps/broken/package.json": manifest("broken", spec),
                "apps/broken/next.config.mjs": "throw new Error(\"no DATABASE_URL\");\n"}
    raise AssertionError(case["project"])


def project_of(case: dict, folder: Path) -> Path:
    name = case["project"]
    if name in FIXTURES:
        root = FIXTURES[name]
        files = {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8") for path in root.rglob("*")
                 if path.is_file() and path.name != "expected.json"}
    elif (EXAMPLES / name).is_dir():  # a public repository, taken as data at the commit of its reference
        source = json.loads((EXAMPLES / name / "source.json").read_text(encoding="utf-8"))
        for argv in (["init", "-q"], ["fetch", "-q", "--depth", "1", source["repo"], source["commit"]],
                     ["checkout", "-q", "FETCH_HEAD"]):
            folder.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "-c", "core.autocrlf=false", *argv], cwd=folder, check=True, timeout=300)
        return folder
    else:
        files = files_of(case)
    for rel, text in files.items():
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text(text, encoding="utf-8", newline="\n")
    return folder


def expected_of(case: dict) -> set[tuple[str, str]]:
    """`(address, file)` of every page, API route and route handler. An example's are its reference's, written from its source."""
    if "expected" in case:
        return {tuple(row) for row in case["expected"]}
    reference = json.loads((EXAMPLES / case["project"] / "graph.json").read_text(encoding="utf-8"))
    return {(row["path"], row["at"].rpartition(":")[0]) for row in reference["entry_points"]["route"]
            if row["kind"] in ("page", "route handler")}


# After Daodan's commands: the project's own build, then what it wrote. A manifest the build did not write is `null`.
BUILD = ["timeout", "--kill-after=10", "900", "npx", "--no-install", "next", "build"]
WRITTEN = """
const fs = require('node:fs'), path = require('node:path');
const { createRequire } = require('node:module');
const own = createRequire(process.cwd() + '/');
const read = (rel) => { try { return JSON.parse(fs.readFileSync(path.join(process.argv[1], rel), 'utf8')); } catch { return null; } };
const version = (name) => { try { return own(name + '/package.json').version; } catch { return null; } };
process.stdout.write(JSON.stringify({
  pages: read('server/pages-manifest.json'), app: read('server/app-paths-manifest.json'), addresses: read('app-path-routes-manifest.json'),
  typescript: version('typescript'), react: version('react') }));
"""
# pnpm says which release installed the packages, in the file it leaves beside them: another `pnpm --version`, outside the Corepack home
# of the restore, answers for the latest release.
MANAGERS = {"npm": ["npm", "--version"], "pnpm": ["cat", "node_modules/.modules.yaml"], "yarn": ["corepack", "yarn", "--version"],
            "bun": ["true"]}  # it is on no common PATH: the restore itself stops when `bun --version` is not the declared one
FRAMEWORK = {"/_app", "/_document", "/_error", "/404", "/500", "/_not-found", "/_global-error"}  # Next.js's own, in its manifests


def served(manifests: dict) -> set[str]:
    """The addresses the build's manifests serve from the project's files, without Next.js's own, the metadata files (a route with an
    extension) and the intercepted form of an address (`/(.)photo/[id]`)."""
    found = {*(manifests["pages"] or {}), *(manifests["addresses"] or {}).values()}
    return {address for address in found - FRAMEWORK if "(" not in address and "." not in address.rpartition("/")[2].replace("...", "")}


def listed(found, folder: str) -> set[str]:
    """The addresses of the `(address, file)` rows in the folder that was built."""
    return {path for path, file in found if folder == "." or file.startswith(f"{folder}/")}


def test_the_manifests_of_the_retained_runs_serve_the_listed_addresses():
    lines = [json.loads(line) for line in RUNS.read_text(encoding="utf-8").splitlines()]
    compared = [line for line in lines if (line["manifests"] or {}).get("addresses") is not None]
    assert {line["case"] for line in compared if line["build"]["exit"]} == {"js-nextjs", "next-subscriptions"}
    assert {line["case"] for line in lines if line not in compared and not line["build"]["exit"]} == set()
    for line in compared:
        found = [(path, site) for _, path, site in line["found"]]
        assert served(line["manifests"]) == listed(found, CASES[line["case"]].get("folder", ".")), line["case"]


@pytest.mark.skipif(os.environ.get("DAODAN_CONTAINER_SMOKE") != "1", reason="set DAODAN_CONTAINER_SMOKE=1 to run a real container")
@pytest.mark.parametrize("name", CASES)
def test_real_versions_list_the_routes_the_build_serves(tmp_path, name):
    case = CASES[name]
    project, target = project_of(case, tmp_path / "shop"), tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, target)
    folder, extra = case.get("folder", "."), []

    def runner(commands, toolchains=(), refused=()):
        """Daodan's commands, then those that say what the build serves, in one container: the packages are restored once."""
        dist = case.get("dist", ".next")
        added = [{"tool": "next", "argv": argv, "cwd": folder, "phase": "execute",
                  "env": {"NEXT_TELEMETRY_DISABLED": "1", "CI": "1"}}
                 for argv in (BUILD, ["node", "-e", WRITTEN, dist], MANAGERS[case.get("manager", "npm")])]
        results = real(commands + added, toolchains, refused)
        extra.extend(results[len(commands):])
        return results[:len(commands)]

    with egress.analysis(asked := egress.name(project), allow_all_hosts=True):
        real = container_runner.runner(target)
        # The Node.js the project asks for, where it does, is read as in an analysis.
        stated = premap.write(target, sources=(premap.mercury_manifests,), runner=real) if case.get("toolchain") else premap.write(target)
        record = entry_points.write(target, sources=(nextjs,), runner=runner, stated=stated)
        hosts = sorted({row["host"] for row in egress.answered(asked) if row["answer"] == "once"})
    rows = [row for row in record.get("framework_entries", []) if row["shape"] != "LayoutConfig"]
    gaps = [gap for gap in record["gaps"] if gap["kind"] in ("model_failed", "model_partial", "outside_snapshot")]
    built, written, asked_manager = extra or [None] * 3
    manager = asked_manager and asked_manager["returncode"] == 0 and asked_manager["stdout"].strip() or None
    if manager and case.get("manager") == "pnpm":
        manager = yaml.safe_load(manager)["packageManager"].removeprefix("pnpm@")
    manifests = json.loads(written["stdout"]) if written and written["returncode"] == 0 else None
    found = {(row["path"], row["site"]) for row in rows}
    print("EVIDENCE", json.dumps({
        "case": name, "date": date.today().isoformat(), "run": os.environ.get("GITHUB_RUN_ID"),
        "daodan": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
        "reader": f"{nextjs.NAME}@{nextjs.VERSION}", "sources": record["sources"], "versions": record.get("tool_versions", []),
        "manager": {"name": case.get("manager", "npm"), "version": manager},
        "found": sorted((row["shape"], row["path"], row["site"]) for row in rows),
        "bound": sorted((row["path"], row.get("symbol") or f"gap: {row.get('gap')}") for row in record.get("bound", {}).get("rows", [])),
        "gaps": [{key: gap[key] for key in ("kind", "path", "stage", "exit", "detail") if key in gap} for gap in record["gaps"]],
        "toolchains": [{key: row.get(key) for key in ("tool", "version", "declared_in")} for row in stated.get("toolchains", [])],
        "build": built and {"exit": built["returncode"], "said": (built["stderr"] or built["stdout"])[-300:] if built["returncode"] else ""},
        "manifests": manifests, "hosts_once": hosts}, ensure_ascii=False, default=str), flush=True)

    assert found == expected_of(case), "the addresses and files are not the expected ones"
    assert len(rows) == len(found), "an address is listed twice"
    assert {(gap["kind"], gap.get("stage"), gap.get("path")) for gap in gaps} == {tuple(gap) for gap in case.get("gaps", [])}
    tools = {row["root"]: row for row in record.get("tool_versions", [])}
    row = tools[folder]
    assert row["declared"]["version"] == case.get("declares", case["next"])
    if "routes" in {gap.get("stage") for gap in gaps if gap["path"] == folder}:
        assert "executed" not in row  # nothing listed the routes, and no version is said to have
        return
    assert row["installed"]["version"] == row["executed"]["version"]
    assert versions.admits("npm", case["next"], row["executed"]["version"])
    if "installer" in case:  # the project declares none: the release Daodan chose is the one that installed
        assert versions.admits("npm", case["installer"], manager)
    if also := case.get("also"):  # the folder beside it, with a version of its own
        assert versions.admits("npm", also["next"], tools[also["folder"]]["executed"]["version"])
    if case.get("build", 0) is not None:  # a build that asks for a service or a key is not expected to end well
        assert min(built["returncode"], 1) == case.get("build", 0), "the build of the project ended otherwise than expected"
    assert built["returncode"] or manifests["addresses"] is not None
    if manifests and manifests["addresses"] is not None:  # a build that stops for a missing key has already written them
        assert served(manifests) == listed(found, folder)
