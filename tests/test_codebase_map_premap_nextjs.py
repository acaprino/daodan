"""The routes a Next.js project's own `next` lists, read from its answers and bound to the snapshot.

The container is a fake: each folder's answers are recorded. The list is what Daodan's script (`next_routes.mjs`) prints, and the
validator.ts is the one the real `next typegen` wrote for `tests/fixtures/benchmarks/system-map/real-paths/next-shop`
(`tests/fixtures/premap/next/validator.ts`). The tests of its blocks give a script that failed (`NO_LIST`): what typegen names is
then the whole answer. The real runs, with every version measured, are in `tests/test_next_versions.py`.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch

import pytest

from test_codebase_map_container_runner import container, container_runner, manifest_of, entry_points, premap, recorder

SHOP_DIR = Path(__file__).resolve().parents[1] / "tests/fixtures/benchmarks/system-map/real-paths/next-shop"
SHOP = {path.relative_to(SHOP_DIR).as_posix(): path.read_text(encoding="utf-8")
        for path in SHOP_DIR.rglob("*") if path.is_file() and path.name != "package-lock.json"}
VALIDATOR = (Path(__file__).parent / "fixtures/premap/next/validator.ts").read_text(encoding="utf-8")
SOURCE = "next@daodan/premap/v5"
CANDIDATES = {  # the five blocks of the validator: file -> (shape, route, kind)
    "app/checkout/page.tsx": ("AppPageConfig", "/checkout", "rotta"),
    "app/orders/[id]/page.tsx": ("AppPageConfig", "/orders/[id]", "rotta"),
    "app/page.tsx": ("AppPageConfig", "/", "rotta"),
    "app/api/pay/route.ts": ("RouteHandlerConfig", "/api/pay", "rotta"),
    "app/layout.tsx": ("LayoutConfig", "/", "nessun ingresso"),
}


NO_LIST = {"returncode": 4, "stdout": '{"node":"24.1.0","version":"17.0.0","package":"node_modules/next/package.json"}\n',
           "stderr": "daodan-next: next 17.0.0 has no createPagesMapping in build/route-discovery or build/entries\n"}


def listed(*routes, version="16.4.6", before="", **more):
    """What the script answers: each route is `(shape, path, file)`, or with a fourth `True` for a page shown beside another."""
    answer = {"node": "24.1.0", "version": version, "package": "node_modules/next/package.json", **more,
              "routes": [{"shape": r[0], "path": r[1], "file": r[2], "beside": len(r) > 3} for r in routes]}
    return {"returncode": 0, "stdout": before + json.dumps(answer) + "\n", "stderr": ""}


SHOP_LIST = listed(*((shape, path, file) for file, (shape, path, _) in CANDIDATES.items() if shape != "LayoutConfig"))


def done(text=VALIDATOR, script=NO_LIST):
    """What the container answers for a folder: the script, `next typegen`, then the `cat` of its validator.ts."""
    return (script, {"returncode": 0, "stdout": "Generating route types...\n", "stderr": ""},
            {"returncode": 0, "stdout": text, "stderr": ""})


def failed(error, script=NO_LIST):
    return (script, {"returncode": 1, "stdout": "", "stderr": error},
            {"returncode": 1, "stdout": "", "stderr": "cat: .next/types/validator.ts: No such file or directory"})


def runner_for(answers):
    """A runner that answers each command from `answers`, folder -> (script, typegen and cat answer)."""
    asked = []
    index = {"timeout": 0, "npx": 1, "cat": 2}

    def run(commands):
        asked.extend(commands)
        return [{"root": "/work", **answers[c["cwd"]][index[c["argv"][0]]]} for c in commands]
    return asked, run


def read(tmp_path, files, answers):
    _, manifest = manifest_of(tmp_path, files)
    asked, run = runner_for(answers)
    premap.write(manifest)
    record = entry_points.write(manifest, sources=(entry_points.nextjs,), runner=run)
    missing = NO_LIST["stderr"].strip()  # `NO_LIST` is the setting of the typegen tests, and has a test of its own
    return record, [g for g in record["gaps"] if g.get("source") == SOURCE and missing not in g["detail"]], asked


def found(record):
    return {c["site"]: (c["shape"], c["path"], c.get("kind")) for c in record.get("framework_entries", [])}


def test_the_pages_the_route_handler_and_the_layout_of_typegen_become_candidates_with_their_files(tmp_path):
    record, gaps, asked = read(tmp_path, SHOP, {".": done()})
    assert found(record) == CANDIDATES and gaps == []
    page = next(c for c in record["framework_entries"] if c["site"] == "app/page.tsx")
    assert (page["reader"], page["symbol"], page["sources"]) == ("next", "app/page.tsx::<module>", [SOURCE])
    assert all(":" not in c["site"] for c in record["framework_entries"])  # the tool gives no line
    assert [c["argv"] for c in asked] == [["timeout", "--kill-after=10", "600", "daodan-next"],
                                          ["npx", "--no-install", "next", "typegen"], ["cat", ".next/types/validator.ts"]]


def test_each_row_carries_the_exports_or_the_methods_its_table_says_and_binds_nothing(tmp_path):
    """No source binds a row (`docs/architecture/steps/06-find-entry-points.md`, «Mechanics»): a page has its `exports`, a route handler its `methods`, a layout neither; the
    links' binder ties them to the functions."""
    record, _, _ = read(tmp_path, SHOP, {".": done()})
    by_file = {c["site"]: c for c in record["framework_entries"]}
    assert by_file["app/page.tsx"]["exports"] == ["default"] and "methods" not in by_file["app/page.tsx"]
    assert by_file["app/api/pay/route.ts"]["methods"][:2] == ["GET", "HEAD"] and "exports" not in by_file["app/api/pay/route.ts"]
    assert "exports" not in by_file["app/layout.tsx"] and "methods" not in by_file["app/layout.tsx"]
    assert not [c for c in record["framework_entries"] if "handler" in c or "handler_source" in c]


def test_the_comment_above_a_block_is_not_read(tmp_path):
    misleading = VALIDATOR.replace("// Validate ../../app/", "// Validate ../../nowhere/")
    record, gaps, _ = read(tmp_path, SHOP, {".": done(misleading)})
    assert found(record) == CANDIDATES and gaps == []


# The two blocks Next.js 16.4.6 wrote for `pages/about.tsx` and `pages/api/hello.ts` in a real run (Modal, 22 November
# 2026): the config types of the Pages Router are not generic, so no route is written in them. Their words are the
# gap text of that run, whitespace folded; the line breaks here are the template of the App Router's blocks.
PAGES_BLOCKS = """
// Validate ../../pages/about.tsx
{
  type __IsExpected<Specific extends PagesPageConfig> = Specific
  const handler = {} as typeof import("../../pages/about.js")
  type __Check = __IsExpected<typeof handler>
  // @ts-ignore
  type __Unused = __Check
}

// Validate ../../pages/api/hello.ts
{
  type __IsExpected<Specific extends ApiRouteConfig> = Specific
  const handler = {} as typeof import("../../pages/api/hello.js")
  type __Check = __IsExpected<typeof handler>
  // @ts-ignore
  type __Unused = __Check
}
"""


def test_a_block_with_no_route_in_its_config_type_is_a_gap_naming_its_file_and_the_others_are_read(tmp_path):
    files = {**SHOP, "pages/about.tsx": "export default function About() { return null; }\n",
             "pages/api/hello.ts": "export default function handler() {}\n"}
    record, gaps, _ = read(tmp_path, files, {".": done(VALIDATOR + PAGES_BLOCKS)})
    assert found(record) == CANDIDATES
    assert [(g["kind"], g["path"]) for g in gaps] == [("model_partial", "pages/about.tsx"),
                                                      ("model_partial", "pages/api/hello.ts")]
    for gap, config in zip(gaps, ("PagesPageConfig", "ApiRouteConfig")):
        assert "no route" in gap["detail"] and config in gap["detail"]


def test_a_config_type_the_table_does_not_know_gives_a_candidate_without_a_kind(tmp_path):
    unknown = VALIDATOR.replace('AppPageConfig<"/checkout">', 'ParallelSlotConfig<"/checkout">')
    record, _, _ = read(tmp_path, SHOP, {".": done(unknown)})
    assert found(record)["app/checkout/page.tsx"] == ("ParallelSlotConfig", "/checkout", None)
    assert found(record)["app/page.tsx"] == CANDIDATES["app/page.tsx"]


def test_an_import_that_matches_no_snapshot_file_is_a_gap_and_no_candidate(tmp_path):
    files = {rel: text for rel, text in SHOP.items() if rel != "app/orders/[id]/page.tsx"}
    record, [gap], _ = read(tmp_path, files, {".": done()})
    assert gap["kind"] == "outside_snapshot" and gap["path"] == "app/orders/[id]/page.js"
    assert "no file" in gap["detail"] and "stem" in gap["detail"]
    assert found(record) == {site: row for site, row in CANDIDATES.items() if site != "app/orders/[id]/page.tsx"}


def test_a_page_in_a_file_that_is_no_script_is_a_gap_naming_that_file_and_no_candidate(tmp_path):
    """`app/orders/[id]/page.md` and `page.mdx` are in the snapshot: what typegen writes for them is not guessed, so
    neither is a candidate, and the gap does not say that the snapshot lacks the file. For a page the snapshot does not
    hold it says exactly that."""
    files = {rel: text for rel, text in SHOP.items() if rel != "app/orders/[id]/page.tsx"}
    files["app/orders/[id]/page.md"] = "# An order\n"
    record, [gap], _ = read(tmp_path, files, {".": done()})
    assert (gap["kind"], gap["path"]) == ("model_partial", "app/orders/[id]/page.md")
    assert "page.md" in gap["detail"] and "no file" not in gap["detail"]
    assert found(record) == {site: row for site, row in CANDIDATES.items() if site != "app/orders/[id]/page.tsx"}
    files["app/orders/[id]/page.mdx"] = files.pop("app/orders/[id]/page.md")
    _, [gap], _ = read(tmp_path / "mdx", files, {".": done()})
    assert (gap["kind"], gap["path"]) == ("model_partial", "app/orders/[id]/page.mdx")
    files.pop("app/orders/[id]/page.mdx")
    _, [gap], _ = read(tmp_path / "none", files, {".": done()})
    assert gap["kind"] == "outside_snapshot" and "no file" in gap["detail"]


def test_a_page_beside_a_stylesheet_of_the_same_name_is_still_one_candidate(tmp_path):
    """The import ends in `.js`: it names a script, never `page.css` or `page.scss`."""
    files = {**SHOP, "app/checkout/page.css": "form { margin: 0; }\n", "app/page.scss": "h1 { color: red; }\n"}
    record, gaps, _ = read(tmp_path, files, {".": done()})
    assert found(record) == CANDIDATES and gaps == []


def test_an_import_that_matches_two_snapshot_files_is_a_gap_and_no_candidate(tmp_path):
    files = {**SHOP, "app/checkout/page.jsx": "export default function Page() { return null; }\n"}
    record, [gap], _ = read(tmp_path, files, {".": done()})
    assert gap["kind"] == "model_partial" and gap["path"] == "app/checkout/page.js"
    assert "app/checkout/page.jsx" in gap["detail"] and "app/checkout/page.tsx" in gap["detail"]
    assert found(record) == {site: row for site, row in CANDIDATES.items() if site != "app/checkout/page.tsx"}


def test_typegen_failing_in_one_folder_is_that_folder_s_gap_and_the_other_is_still_read(tmp_path):
    files = {f"apps/{name}/{rel}": text for name in "ab" for rel, text in SHOP.items()}
    answers = {"apps/a": failed("Error: Cannot find module 'next/dist/bin/next'"), "apps/b": done()}
    record, [gap], _ = read(tmp_path, files, answers)
    assert gap["kind"] == "model_failed" and gap["path"] == "apps/a"
    assert (gap["stage"], gap["exit"]) == ("typegen", 1)
    assert "exited with 1" in gap["detail"] and "Cannot find module" in gap["detail"]
    assert found(record) == {f"apps/b/{site}": row for site, row in CANDIDATES.items()}


def test_a_validator_that_typegen_did_not_write_is_a_gap_naming_the_likely_causes(tmp_path):
    record, [gap], _ = read(tmp_path, SHOP, {".": (*done()[:2], failed("")[2])})
    assert gap["kind"] == "model_failed" and gap["path"] == "."
    assert (gap["stage"], gap["exit"]) == ("validator", 1)
    assert "distDir" in gap["detail"] and "typegen" in gap["detail"] and ".next/types/validator.ts" in gap["detail"]
    assert "framework_entries" not in record


def test_the_validator_of_an_earlier_run_is_not_read_when_typegen_failed(tmp_path):
    """`.next/types/validator.ts` committed with the project: `cat` prints it although this run wrote nothing."""
    record, [gap], _ = read(tmp_path, SHOP, {".": (*failed("Error: the configuration throws")[:2], done()[2])})
    assert (gap["kind"], gap["stage"]) == ("model_failed", "typegen")
    assert "framework_entries" not in record


def test_a_validator_cut_in_the_middle_of_a_block_is_a_gap_and_no_candidate_from_that_file(tmp_path):
    cut = VALIDATOR[:VALIDATOR.index('typeof import("../../app/orders') + 20]  # the first block is whole
    record, [gap], _ = read(tmp_path, SHOP, {".": done(cut)})
    assert gap["kind"] == "model_partial" and gap["path"] == "."
    assert "did not parse whole" in gap["detail"] and "line" in gap["detail"]
    assert "framework_entries" not in record


def test_a_validator_that_parses_clean_and_holds_no_block_is_a_gap_saying_none_was_found(tmp_path):
    header = VALIDATOR[:VALIDATOR.index("// Validate")]  # the type declarations above the first block
    record, [gap], _ = read(tmp_path, SHOP, {".": done(header)})
    assert gap["kind"] == "model_partial" and gap["path"] == "."
    assert "no block of the known layout" in gap["detail"] and "no page" in gap["detail"]
    assert "framework_entries" not in record


def test_a_snapshot_with_no_package_json_declaring_next_runs_nothing(tmp_path):
    from daodan.core.snapshot_store import open_snapshot
    files = {"web/package.json": '{"dependencies": {"react": "19.3.1"}}\n', "docs/package.json": "{",
             "tools/package.json": '["next"]\n', "app/page.tsx": "export default function Page() { return null; }\n"}
    _, manifest = manifest_of(tmp_path, files)
    with open_snapshot(manifest) as store:
        assert entry_points.nextjs.commands(premap.Context(manifest, store)) is None
    premap.write(manifest)
    record = entry_points.write(manifest, sources=(entry_points.nextjs,), runner=lambda commands: 1 / 0)
    assert record["sources"][0]["state"] == "not_needed" and "framework_entries" not in record


def test_each_package_json_declaring_next_among_its_dependencies_or_dev_dependencies_is_one_run(tmp_path):
    from daodan.core.snapshot_store import open_snapshot
    files = {"apps/a/package.json": '{"dependencies": {"next": "16.4.6"}}\n',
             "apps/b/package.json": '{"devDependencies": {"next": "16.4.6"}}\n',
             "apps/c/package.json": '{"dependencies": {"react": "19.3.1"}}\n'}
    _, manifest = manifest_of(tmp_path, files)
    with open_snapshot(manifest) as store:
        asked = entry_points.nextjs.commands(premap.Context(manifest, store))
    assert [(c["cwd"], c["argv"][0]) for c in asked] == [
        (folder, program) for folder in ("apps/a", "apps/b") for program in ("timeout", "npx", "cat")]
    assert asked[0]["argv"][2] == "300"  # the folders share the time of the script


def test_the_commands_use_the_projects_own_next_without_network_and_the_setup_installs_no_package(tmp_path, node_registry):
    from daodan.core import preparation
    from daodan.core.snapshot_store import open_snapshot
    project, manifest = manifest_of(tmp_path, {"package.json": '{"dependencies": {"next": "16.4.6"}}\n'})
    with open_snapshot(manifest) as store:
        asked = entry_points.nextjs.commands(premap.Context(manifest, store))
    # `npm_config_offline`: without `next` installed `npx --no-install` still asks the registry and fails after 70 seconds with a network
    # error (measured for `react-router` and `remix`, `https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/react-router-routes/`); offline it fails at once, saying what is missing
    assert asked == [
        {"tool": "next", "argv": ["timeout", "--kill-after=10", "600", "daodan-next"], "cwd": ".",
         "env": {"NEXT_TELEMETRY_DISABLED": "1", "NODE_ENV": "production"}, "phase": "execute"},
        {"tool": "next", "argv": ["npx", "--no-install", "next", "typegen"], "cwd": ".",
         "env": {"NEXT_TELEMETRY_DISABLED": "1", "npm_config_offline": "true"}, "phase": "execute"},
        {"tool": "next", "argv": ["cat", ".next/types/validator.ts"], "cwd": ".", "env": {}, "phase": "execute"}]
    spec = container_runner.TOOLS["next"]
    assert spec["setup"][0] == container_runner.UNPACK["node"] and len(spec["setup"]) == 2  # Node, and Daodan's script
    assert not any("npm install" in line for line in spec["setup"])  # `next` is the project's own
    assert (spec["restores"], spec["runs_on"], spec["memory"]) == ("node", ("node",), entry_points.nextjs.MEMORY_GB)
    calls, fake = recorder()
    with patch.object(container, "run_commands", fake):
        container_runner.runner(manifest)(asked)
    first, *rest = calls[0]["commands"]
    plan = preparation.node_prepare(["package.json"], lambda rel: (project / rel).read_text(encoding="utf-8"), runtime_roots=())
    assert f"( {plan['lines'][0]} )" in first["argv"][-1] and "install -g" not in first["argv"][-1]
    assert [c["phase"] for c in rest] == ["execute"] * 3


def test_in_an_analysis_the_source_has_a_preparation_that_takes_the_shared_restore_before_its_commands(tmp_path, node_registry):
    from daodan.core import node_preparation
    from daodan.core.snapshot_store import open_snapshot
    _, manifest = manifest_of(tmp_path, {"package.json": '{"dependencies": {"next": "16.4.6"}}\n'})
    with open_snapshot(manifest) as store:
        asked = entry_points.nextjs.commands(premap.Context(manifest, store))
    calls, fake = recorder()
    with node_preparation.analysis(), patch.object(container, "run_commands", fake):  # as the pipeline runs it
        container_runner.runner(manifest)(asked)
    [call] = calls
    assert call["commands"][0]["phase"] == "prepare" and call["node_restore"]["script"]  # the restore runs there
    assert [c["phase"] for c in call["commands"][1:]] == ["execute"] * 3


def test_no_engine_carries_the_reason_and_never_runs_typegen_on_the_host(tmp_path, node_registry):
    _, manifest = manifest_of(tmp_path, SHOP)
    _, run = recorder(state="gap")
    premap.write(manifest)
    with patch.object(container, "run_commands", run):
        record = entry_points.write(manifest, sources=(entry_points.nextjs,), runner=container_runner.runner(manifest))
    [gap] = [g for g in record["gaps"] if g.get("source") == SOURCE]
    assert gap["kind"] == "model_not_run" and "no engine" in gap["detail"] and gap["remedy"] == "start one"
    assert "framework_entries" not in record


def test_the_source_is_registered_with_a_facet_that_joins_nothing():
    assert entry_points.nextjs in entry_points.SOURCES and entry_points.IDENTITY["framework_entries"] == ()


def test_a_premap_made_before_the_source_is_stale(tmp_path):
    _, manifest = manifest_of(tmp_path, SHOP)
    premap.write(manifest)
    before = tuple(source for source in entry_points.SOURCES if source is not entry_points.nextjs)
    entry_points.write(manifest, sources=before)
    assert entry_points.state(manifest, sources=before)["state"] == "fresh"
    assert entry_points.state(manifest)["state"] == "stale"


def test_the_framework_entries_and_the_gaps_of_the_source_reach_the_flow_evidence(tmp_path):
    from daodan.core.entry_points.flow_entries import evidence
    files = {rel: text for rel, text in SHOP.items() if rel != "app/orders/[id]/page.tsx"}  # its import has no file
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    entry_points.write(manifest, sources=(entry_points.nextjs,), runner=runner_for({".": done()})[1])
    rows, gaps = evidence(manifest)
    assert {(r["site"], r["path"]) for r in rows if r["reader"] == "next"} == {
        ("app/page.tsx", "/"), ("app/checkout/page.tsx", "/checkout"), ("app/api/pay/route.ts", "/api/pay"),
        ("app/layout.tsx", "/")}
    assert [(g["kind"], g["path"]) for g in gaps if g.get("source") == SOURCE] == [
        ("model_partial", "."), ("outside_snapshot", "app/orders/[id]/page.js")]


def test_a_premap_where_the_source_was_not_needed_gives_the_evidence_no_framework_entry_and_no_gap(tmp_path):
    from daodan.core.entry_points.flow_entries import evidence
    _, manifest = manifest_of(tmp_path, {"package.json": '{"dependencies": {"react": "19.3.1"}}\n'})
    premap.write(manifest)
    entry_points.write(manifest, sources=(entry_points.nextjs,), runner=lambda commands: 1 / 0)
    rows, gaps = evidence(manifest)
    assert [r for r in rows if r["reader"] == "next"] == [] and [g for g in gaps if g.get("source") == SOURCE] == []


def test_a_classification_of_a_next_shape_is_a_valid_rule():
    from daodan.core import flows
    rule = {"link": "ingresso", "reader": "next", "shape": "ParallelSlotConfig", "entry": "rotta", "source": "modello"}
    assert flows.validate_rules([rule]) == [rule]


def test_the_source_file_of_the_next_reader_is_part_of_the_key_of_the_cached_links():
    from daodan.core import flows
    from pathlib import Path as Reader
    seen = []
    with patch.object(Reader, "read_bytes", autospec=True, side_effect=lambda self: seen.append(self.name) or b""):
        flows._links_reader_digest.__wrapped__()
    assert {"nextjs.py", "next_routes.mjs"} <= set(seen)


def test_each_row_carries_the_path_schema_as_rest_reads_it_and_the_page_mark_from_its_table(tmp_path):
    """`schema`: `[id]` is a parameter, a catch-all has none (None); `page` is the table's mark, on `AppPageConfig` alone."""
    record, _, _ = read(tmp_path, SHOP, {".": done()})
    by_file = {c["site"]: c for c in record["framework_entries"]}
    assert by_file["app/orders/[id]/page.tsx"]["schema"] == "/orders/{}" and by_file["app/checkout/page.tsx"]["schema"] == "/checkout"
    assert by_file["app/orders/[id]/page.tsx"]["page"] is True and "page" not in by_file["app/api/pay/route.ts"]
    assert "page" not in by_file["app/layout.tsx"]
    from daodan.core.entry_points import nextjs
    assert nextjs._next_path("/docs/[...slug]") is None and nextjs._next_path("/a/[[...x]]") is None


def test_next_14_without_typegen_records_version_command_unavailable_and_masked_diagnostic(tmp_path):
    from secret_formats import BY_NAME

    token = BY_NAME["github-classic-pat"].value("nextjs/typegen")
    files = {
        **SHOP,
        "package.json": '{"name": "old-next", "dependencies": {"next": "14.2.3", "react": "18.3.1"}}\n',
    }
    raw_error = f"⨯ Invalid project directory provided, no such directory: /work/typegen (token {token})"
    record, [gap], _ = read(tmp_path, files, {".": failed(raw_error)})
    assert gap["kind"] == "model_failed" and gap["path"] == "."
    assert (gap["stage"], gap["exit"]) == ("typegen", 1)
    assert gap["version"] == "14.2.3"
    assert gap["command_available"] is False
    assert "unavailable" in gap["detail"] and "14.2.3" in gap["detail"] and "15.5.0" in gap["detail"]
    assert "no such directory: /work/typegen" in gap["detail"]
    assert token not in gap["detail"]
    assert "framework_entries" not in record


# ------------------------------------------------------------------ the list of `next build`

PAGE = "export default function Page() { return null; }\n"
OLD = '{"name": "old", "dependencies": {"next": "14.2.3", "react": "18.3.1"}}\n'
NO_TYPEGEN = "\u2a2f Invalid project directory provided, no such directory: /work/typegen"


def test_a_next_without_typegen_gives_every_page_and_says_which_version_listed_them(tmp_path):
    files = {"package.json": OLD, "app/page.tsx": PAGE, "app/account/page.tsx": PAGE, "app/signin/page.jsx": PAGE}
    record, gaps, _ = read(tmp_path, files, {".": failed(NO_TYPEGEN, listed(
        ("AppPageConfig", "/", "app/page.tsx"), ("AppPageConfig", "/account", "app/account/page.tsx"),
        ("AppPageConfig", "/signin", "app/signin/page.jsx"), version="14.2.3"))})
    assert found(record) == {"app/page.tsx": ("AppPageConfig", "/", "rotta"), "app/account/page.tsx": ("AppPageConfig", "/account", "rotta"),
                             "app/signin/page.jsx": ("AppPageConfig", "/signin", "rotta")}
    assert gaps == []  # the list is whole: that typegen does not exist there takes nothing from it
    assert [{k: v for k, v in row.items() if k != "sources"} for row in record["tool_versions"]] == [{
        "tool": "next", "root": ".", "declared": {"version": "14.2.3", "from": "package.json"},
        "installed": {"version": "14.2.3", "from": "node_modules/next/package.json"},
        "executed": {"version": "14.2.3", "from": "daodan-next"}, "runtime": {"node": "24.1.0"}}]


def test_the_list_and_typegen_together_give_each_file_once_and_the_layout(tmp_path):
    record, gaps, _ = read(tmp_path, SHOP, {".": done(script=SHOP_LIST)})
    assert found(record) == CANDIDATES and len(record["framework_entries"]) == len(CANDIDATES) and gaps == []


def test_a_page_and_an_api_route_of_the_pages_router_have_their_path_and_start_from_the_default_export(tmp_path):
    files = {**SHOP, "pages/about.tsx": PAGE, "pages/api/hello.js": "export default function handler() {}\n"}
    routes = json.loads(SHOP_LIST["stdout"])["routes"]
    script = listed(*((r["shape"], r["path"], r["file"]) for r in routes),
                    ("PagesPageConfig", "/about", "pages/about.tsx"), ("ApiRouteConfig", "/api/hello", "pages/api/hello.js"))
    record, gaps, _ = read(tmp_path, files, {".": done(VALIDATOR + PAGES_BLOCKS, script)})
    rows = {r["site"]: r for r in record["framework_entries"]}
    assert (rows["pages/about.tsx"]["path"], rows["pages/about.tsx"]["page"], rows["pages/about.tsx"]["exports"]) == ("/about", True, ["default"])
    assert (rows["pages/api/hello.js"]["path"], rows["pages/api/hello.js"]["exports"]) == ("/api/hello", ["default"])
    assert rows["pages/api/hello.js"]["method"] == "*" and "method" not in rows["pages/about.tsx"]  # the function answers every method
    assert "page" not in rows["pages/api/hello.js"] and gaps == []


def test_two_folders_with_different_versions_keep_each_its_own(tmp_path):
    files = {f"apps/{name}/{rel}": text for name in "ab" for rel, text in
             {"app/page.tsx": PAGE, "package.json": OLD.replace("14.2.3", "14.2.3" if name == "a" else "^16.0.0")}.items()}
    page = ("AppPageConfig", "/", "app/page.tsx")
    record, gaps, _ = read(tmp_path, files, {"apps/a": failed(NO_TYPEGEN, listed(page, version="14.2.3")),
                                             "apps/b": failed("", listed(page, version="16.5.3", package="../../node_modules/next/package.json"))})
    assert {r["root"]: (r["declared"]["version"], r["executed"]["version"], r["installed"]["from"]) for r in record["tool_versions"]} == {
        "apps/a": ("14.2.3", "14.2.3", "apps/a/node_modules/next/package.json"),
        "apps/b": ("^16.0.0", "16.5.3", "node_modules/next/package.json")}
    assert set(found(record)) == {"apps/a/app/page.tsx", "apps/b/app/page.tsx"} and gaps == []


def test_a_script_that_fails_leaves_what_typegen_names_and_says_what_is_missing(tmp_path):
    record, _, _ = read(tmp_path, SHOP, {".": done()})
    [gap] = [g for g in record["gaps"] if g.get("source") == SOURCE]
    assert found(record) == CANDIDATES
    assert (gap["kind"], gap["stage"], gap["exit"]) == ("model_partial", "routes", 4)
    assert "has no createPagesMapping" in gap["detail"] and "JavaScript" in gap["detail"]
    [row] = record["tool_versions"]
    assert row["installed"]["version"] == "17.0.0" and "executed" not in row  # what is installed answered nothing


@pytest.mark.parametrize("script, cause", [
    ({"returncode": 5, "stdout": '{"node":"24.1.0","version":"14.2.3"}\n', "stderr": "daodan-next: loadConfig failed: no DATABASE_URL"}, "no DATABASE_URL"),
    ({"returncode": 124, "stdout": "", "stderr": ""}, "did not end in 600 seconds"),
    ({"returncode": 137, "stdout": "", "stderr": ""}, "ran out of memory"),
    ({"returncode": 0, "stdout": '{"node":"24.1.0","version":"14.2.3","routes":[{"shape":"AppPageCo', "stderr": ""}, "no list of the known layout"),
    ({"returncode": 0, "stdout": "", "stderr": ""}, "no list of the known layout"),
    ({"returncode": 0, "stdout": '{"version":"14.2.3","routes":[{"path":"/"}]}\n', "stderr": ""}, "no list of the known layout"),
])
def test_a_list_that_failed_or_was_cut_short_gives_no_row_and_its_cause_beside_that_of_typegen(tmp_path, script, cause):
    """**Example.** The config of the shop throws without `DATABASE_URL`: no page is a row, and the gap says so. A healthy folder
    beside it keeps its page."""
    page = listed(("AppPageConfig", "/", "app/page.tsx"), version="16.5.3")
    files = {f"apps/{name}/{rel}": text for name in "ab" for rel, text in {"app/page.tsx": PAGE, "package.json": OLD}.items()}
    record, gaps, _ = read(tmp_path, files, {"apps/a": failed(NO_TYPEGEN, script), "apps/b": failed(NO_TYPEGEN, page)})
    assert set(found(record)) == {"apps/b/app/page.tsx"}
    assert [(g["kind"], g["path"], g["stage"]) for g in gaps] == [("model_failed", "apps/a", "routes"), ("model_failed", "apps/a", "typegen")]
    assert cause.replace("600", "300") in gaps[0]["detail"]
    assert [r["root"] for r in record["tool_versions"] if "executed" in r] == ["apps/b"]


def test_what_the_config_prints_before_the_list_is_not_read(tmp_path):
    files = {"package.json": OLD, "app/page.tsx": PAGE}
    noise = '{"routes": [{"shape": "AppPageConfig", "path": "/fake", "file": "app/page.tsx", "beside": false}]}\n'
    record, gaps, _ = read(tmp_path, files, {".": failed("", listed(("AppPageConfig", "/", "app/page.tsx"), before=noise))})
    assert found(record) == {"app/page.tsx": ("AppPageConfig", "/", "rotta")} and gaps == []


def test_two_files_for_one_address_are_a_gap_and_a_slot_is_not_one_of_them(tmp_path):
    files = {"package.json": OLD, **{rel: PAGE for rel in (
        "app/(a)/page.tsx", "pages/index.tsx", "app/@team/page.tsx", "app/ok/page.tsx", "app/@team/ok/page.tsx")}}
    record, [gap], _ = read(tmp_path, files, {".": failed("", listed(
        ("PagesPageConfig", "/", "pages/index.tsx"), ("AppPageConfig", "/", "app/(a)/page.tsx"),
        ("AppPageConfig", "/", "app/@team/page.tsx", True), ("AppPageConfig", "/ok", "app/ok/page.tsx"),
        ("AppPageConfig", "/ok", "app/@team/ok/page.tsx", True)))})
    assert set(found(record)) == {"app/@team/page.tsx", "app/ok/page.tsx", "app/@team/ok/page.tsx"}
    assert gap["kind"] == "model_partial" and "app/(a)/page.tsx" in gap["detail"] and "pages/index.tsx" in gap["detail"]


def test_a_listed_file_the_snapshot_lacks_or_that_is_no_script_is_a_gap_naming_it(tmp_path):
    files = {"package.json": OLD, "app/page.tsx": PAGE, "app/guide/page.md": "# A guide\n"}
    record, gaps, _ = read(tmp_path, files, {".": failed("", listed(
        ("AppPageConfig", "/", "app/page.tsx"), ("AppPageConfig", "/guide", "app/guide/page.md"),
        ("AppPageConfig", "/generated", "app/generated/page.tsx")))})
    assert set(found(record)) == {"app/page.tsx"}
    assert [(g["kind"], g["path"]) for g in gaps] == [("model_partial", "app/guide/page.md"), ("outside_snapshot", "app/generated/page.tsx")]


def test_a_base_path_is_told_and_not_added(tmp_path):
    files = {"package.json": OLD, "app/page.tsx": PAGE}
    record, [gap], _ = read(tmp_path, files, {".": failed("", listed(("AppPageConfig", "/", "app/page.tsx"), basePath="/docs"))})
    assert found(record)["app/page.tsx"][1] == "/" and gap["kind"] == "model_partial" and "/docs" in gap["detail"]


@pytest.mark.parametrize("lock, text", [
    ("package-lock.json", json.dumps({"lockfileVersion": 3, "packages": {"": {}, "node_modules/next": {"version": "14.2.3"}}})),
    ("pnpm-lock.yaml", "lockfileVersion: '6.0'\ndependencies:\n  next:\n    specifier: ^14.2.0\n    version: 14.2.3(react@18.3.1)\n"),
    ("pnpm-lock.yaml", "---\nimporters:\n  .:\n    configDependencies: {}\n---\nimporters:\n  .:\n    dependencies:\n      next:\n"  # pnpm's
                       "        specifier: ^14.2.0\n        version: 14.2.3\n"),  # own document first
])
def test_an_installed_version_the_lockfile_does_not_select_is_told(tmp_path, lock, text):
    files = {"package.json": OLD.replace('"14.2.3"', '"^14.2.0"'), "app/page.tsx": PAGE, lock: text}
    page = ("AppPageConfig", "/", "app/page.tsx")
    record, gaps, _ = read(tmp_path / "same", files, {".": failed("", listed(page, version="14.2.3"))})
    [row] = record["tool_versions"]
    assert (row["declared"]["version"], row["resolved"]) == ("^14.2.0", {"version": "14.2.3", "from": lock}) and gaps == []
    _, [gap], _ = read(tmp_path / "other", files, {".": failed("", listed(page, version="14.2.35"))})
    assert gap["stage"] == "versions" and "14.2.3 " in gap["detail"] and "14.2.35" in gap["detail"]


def test_the_setup_installs_the_script_that_is_beside_the_source():
    [_, line] = container_runner.TOOLS["next"]["setup"]
    assert "daodan-next" in line and "next_routes.mjs" in line and entry_points.nextjs.SCRIPT == "daodan-next"
    assert container_runner.fetched(None, None, "next_routes.mjs") == Path(entry_points.nextjs.__file__).with_name("next_routes.mjs")


# ------------------------------------------------------------------ the script, on a `next` of these tests

NEXT = {  # the least of `next/dist` the script calls, with the shapes read in the published packages; no code of Next.js is here
    "package.json": '{"name": "next", "version": "%s"}',
    "dist/shared/lib/constants.js": "exports.PHASE_PRODUCTION_BUILD = 'phase-production-build'; exports.BLOCKED_PAGES = ['/_document', '/_app', '/_error'];",
    "dist/lib/constants.js": "exports.PAGES_DIR_ALIAS = 'private-next-pages'; exports.APP_DIR_ALIAS = 'private-next-app-dir';",
    "dist/server/config.js": """exports.default = async (phase, dir) => {
      const config = { pageExtensions: ['tsx', 'ts', 'jsx', 'js'], ...require(dir + '/next.config.js') };
      console.log('phase', phase, process.env.NODE_ENV); return config; };""",
    "dist/lib/find-pages-dir.js": """const fs = require('fs'), path = require('path');
      exports.findPagesDir = (dir) => { const at = (n) => fs.existsSync(path.join(dir, n)) ? path.join(dir, n) : undefined;
      const found = { pagesDir: at('pages'), appDir: at('app') };
      if (!found.pagesDir && !found.appDir) throw new Error("Couldn't find any `pages` or `app` directory"); return found; };""",
    "dist/server/lib/find-page-file.js": """exports.createValidFileMatcher = (extensions) => { const ends = extensions.join('|'); return {
      isPageFile: (f) => new RegExp(`\\.(${ends})$`).test(f), isMetadataFile: (f) => /sitemap/.test(f),
      isAppRouterPage: (f) => /sitemap/.test(f) || new RegExp(`/(page|route)\\.(${ends})$`).test(f) }; };""",
    "dist/lib/recursive-readdir.js": """const fs = require('fs'), path = require('path');
      exports.recursiveReadDir = async (root, { pathnameFilter, ignorePartFilter = () => false }) => {
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => ignorePartFilter(e.name) ? []
          : e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]);
        return walk(root).filter(pathnameFilter).map((f) => f.slice(root.length)).sort(); };""",
    "dist/shared/lib/router/utils/app-paths.js": """exports.normalizeAppPath = (page) => '/' + page.split('/')
      .filter((p, i, all) => p && !/^\\(.*\\)$/.test(p) && p[0] !== '@' && !(i === all.length - 1 && /^(page|route)$/.test(p))).join('/');""",
    "dist/lib/is-app-route-route.js": "exports.isAppRouteRoute = (page) => page.endsWith('/route');",
    "dist/lib/is-api-route.js": "exports.isAPIRoute = (page) => page === '/api' || page.startsWith('/api/');",
}
MAPPING = """exports.createPagesMapping = %s({ pagePaths, pagesType }) => { const app = pagesType === 'app';
  const pages = Object.fromEntries(pagePaths.map((f) => { const key = f.replace(/\\.[a-z]+$/, '').replace(/\\/index$/, '');
    return [key || '/', (app ? 'private-next-app-dir' : 'private-next-pages') + f]; }));
  return app ? { '/_not-found/page': 'next/dist/client/components/not-found-error', ...pages }
             : { '/_app': 'next/dist/pages/_app', '/_error': 'next/dist/pages/_error', ...pages }; };"""
INTERCEPTION = """exports.isInterceptionRouteAppPath = (p) => p.includes('(.)');
  exports.extractInterceptionRouteInformation = (p) => ({ interceptedRoute: p.replace('(.)', '') });"""
PLACES = {  # version -> where these functions are, and whether the mapping answers at once: read in the packages of those versions
    "14.2.3": ("dist/build/entries.js", "", "dist/server/future/helpers/interception-routes.js"),
    "15.0.8": ("dist/build/entries.js", "async ", "dist/server/lib/interception-routes.js"),
    "16.0.11": ("dist/build/entries.js", "async ", "dist/shared/lib/router/utils/interception-routes.js"),
    "16.5.3": ("dist/build/route-discovery.js", "async ", "dist/shared/lib/router/utils/interception-routes.js"),
}


def script_on(folder, version="16.5.3", files=None, drop=()):
    """The script on a project of `files` whose `next` is `NEXT` with the places of `version`: `(exit, answer, standard error)`."""
    mapping, wait, interception = PLACES[version]
    package = {**NEXT, "package.json": NEXT["package.json"] % version, interception: INTERCEPTION, mapping: MAPPING % wait}
    tree = {f"node_modules/next/{rel}": text for rel, text in package.items() if rel not in drop}
    for rel, text in {"next.config.js": "module.exports = {};", **tree, **(files or {})}.items():
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text(text, encoding="utf-8")
    script = Path(entry_points.nextjs.__file__).with_name("next_routes.mjs")
    done = subprocess.run([shutil.which("node"), str(script)], cwd=folder, capture_output=True, text=True, timeout=60,
                          env={**os.environ, "NODE_ENV": "production"})
    return done.returncode, json.loads(done.stdout.splitlines()[-1]), done.stderr


needs_node = pytest.mark.skipif(not shutil.which("node"), reason="needs node")
APP = {rel: PAGE for rel in ("app/page.tsx", "app/(shop)/orders/[id]/page.js", "app/@modal/(.)orders/page.tsx", "app/_lib/page.tsx",
                             "app/sitemap.ts", "app/layout.tsx", "app/api/pay/route.ts", "pages/_app.tsx", "pages/about.tsx",
                             "pages/api/hello.js", "pages/styles.css")}
ROUTES = {("PagesPageConfig", "/about", "pages/about.tsx", False), ("ApiRouteConfig", "/api/hello", "pages/api/hello.js", False),
          ("AppPageConfig", "/", "app/page.tsx", False), ("AppPageConfig", "/orders/[id]", "app/(shop)/orders/[id]/page.js", False),
          ("AppPageConfig", "/orders", "app/@modal/(.)orders/page.tsx", True), ("RouteHandlerConfig", "/api/pay", "app/api/pay/route.ts", False)}


@needs_node
@pytest.mark.parametrize("version", PLACES)
def test_the_script_finds_the_functions_where_each_version_keeps_them(tmp_path, version):
    code, answer, error = script_on(tmp_path, version, APP)
    assert (code, error) == (0, "")
    assert {(r["shape"], r["path"], r["file"], r["beside"]) for r in answer["routes"]} == ROUTES
    assert (answer["version"], answer["package"]) == (version, "node_modules/next/package.json")
    assert answer["node"] == subprocess.run([shutil.which("node"), "-p", "process.versions.node"], capture_output=True, text=True).stdout.strip()
    assert "basePath" not in answer


@needs_node
def test_the_script_reads_the_config_of_the_project(tmp_path):
    files = {"next.config.js": "console.log('hello'); module.exports = { pageExtensions: ['page.tsx'], basePath: '/docs' };",
             "pages/about.page.tsx": PAGE, "pages/helper.tsx": PAGE}
    code, answer, _ = script_on(tmp_path, files=files)
    assert code == 0 and answer["basePath"] == "/docs"
    assert [r["file"] for r in answer["routes"]] == ["pages/about.page.tsx"]


@needs_node
@pytest.mark.parametrize("change, code, cause", [
    ({"drop": ("dist/build/route-discovery.js",)}, 4, "no createPagesMapping in build/route-discovery or build/entries"),
    ({"files": {"next.config.js": "throw new Error('no DATABASE_URL');", "app/page.tsx": PAGE}}, 5, "loadConfig failed: no DATABASE_URL"),
    ({}, 6, "Couldn't find any `pages` or `app` directory"),
    ({"files": {"node_modules/next/dist/lib/find-pages-dir.js": "exports.findPagesDir = (dir, isAppDirEnabled) => ({});"}}, 4,
     "next 16.5.3 has a findPagesDir with other arguments"),  # as up to 13.4
])
def test_the_script_that_stops_says_why_and_the_version_it_found(tmp_path, change, code, cause):
    ended, answer, error = script_on(tmp_path, **change)
    assert ended == code and cause in error and "routes" not in answer and answer["version"] == "16.5.3"


@needs_node
def test_a_secret_in_the_message_of_the_config_is_masked_wherever_a_gap_would_cut_it(tmp_path):
    token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
    message = f"{'x' * 240} {token} {'y' * 400}"
    code, _, error = script_on(tmp_path, files={"next.config.js": f"throw new Error('{message}');", "app/page.tsx": PAGE})
    assert code == 5 and message in error  # the script cuts nothing: the check on the host reads the token whole
    said = entry_points.frameworks.stopped({"returncode": code, "stdout": "", "stderr": error}, "daodan-next", "60", 3)
    assert "ghp_" not in said and len(said) < 700


@needs_node
def test_the_script_with_no_next_installed_says_so(tmp_path):
    script = Path(entry_points.nextjs.__file__).with_name("next_routes.mjs")
    ended = subprocess.run([shutil.which("node"), str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=60)
    assert ended.returncode == 3 and "next is not installed" in ended.stderr and "version" not in json.loads(ended.stdout)
