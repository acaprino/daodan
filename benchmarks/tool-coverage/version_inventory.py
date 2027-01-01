"""Which technologies need a version review, what Daodan does with each, where its version comes from and which cases have proof.

    python benchmarks/tool-coverage/version_inventory.py --out benchmarks/tool-coverage/results/version-inventory.json

Every ID of the catalogue has one destination: `review`, one row each, or `excluded` with the reason. Every integration this
checkout registers (`catalog.py`: readers, preparation, restores, indexers, observers, launchers) belongs to an ID or stays in
`additional` with the reason. A new one without a destination ends the script with exit 1 and its name. The rules of the bundled
Mercury package describe how an ID is recognized and through which ecosystems. The manifest readers report the range a project
declares in each of them; `resolved_by` names the ones where a reader also gives the release the module uses (`resolving_readers`), and
`toolchains`, the pre-map facet, for a tool Daodan installs. Empty, the range is the most Daodan knows.

**Example.** The shop's `next` is the ID `nextjs`. Its row says that npm's readers resolve it, that `nextjs.py` lists its routes, and
how many cases are written and how many have a proof. `vcpkg` is no ID of the catalogue: it is `additional`, because Daodan reads and restores it.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import catalog  # noqa: E402  (it puts the repository on the path)
from daodan.core import ecosystems, stack_analyser  # noqa: E402

CASES = HERE / "version-cases.json"
# What an integration does for the project, by the stage `catalog.py` finds it in. The two stages left out are no operation of their
# own: the formats of the files, and the container setup of the readers listed beside it.
OPERATIONS = {"build_manifests": "read-manifest", "premap": "read-model", "static_command_nodes": "read-commands",
              "toolchain_preparation": "prepare", "restore": "restore", "semantic_index": "index", "entry_points": "list-entries",
              "start_runner_family": "start", "runtime_observer": "observe"}
SETUP = {"file_inventory", "native_runner_tools"}
# Daodan's own programs, at the versions of docs/reference/languages.md, «Tools»: the project does not choose them.
INTERNAL = {"semantic_index", "runtime_observer"}
LANGUAGES = {"cpp": "cplusplus", "go": "golang", "svelte": "sveltejs", "stylesheet": "css"}
# An integration under another name than its ID's; the others are found by their name or by `build-tools.json`.
IDS = {"angular-workspace": ("angular",), "autotools-model": ("autotools",), "buildkit": ("docker",), "bun": ("bunsh",),
       "compose": ("docker-compose",), "composer-scripts": ("phpcomposer",), "devcontainer": ("devcontainers",), "go": ("golang",), "image": ("docker",),
       "jvm-files": ("gradle", "maven"), "mercury-yarn": ("yarn",), "next": ("nextjs",),
       "node": ("nodejs",), "nuxt": ("nuxtjs",), "nx": ("nxjs",), "poe": ("poethepoet",),
       "procfile": ("foreman-procfile", "honcho", "overmind"), "profiles": ("helm",), "profiles-files": ("helm",),
       "pyproject": ("python", "poetry", "poethepoet", "hatch", "pdm", "taskipy"), "python-build": ("python",), "react-router": ("reactrouterdom", "remixrun"),
       "script": ("nodejs",), "taskfile": ("task",), "turbo": ("turborepo",), "cmdline-tools": ("android",),
       "nextest": ("cargo-nextest",),
       # the ecosystem of a manifest `build_units.py` reads
       "composer": ("phpcomposer",), "pub": ("dart",), "rubygems": ("ruby",)}
# An integration with no ID in the catalogue, and why it is reviewed all the same or needs no review.
ADDITIONAL = {
    "lerna": "a tool Daodan reads and restores, with no ID in the catalogue",
    **{name: "a package manager Daodan restores through CMake, with no ID in the catalogue" for name in ("conan", "vcpkg")},
    **{name: "a program Daodan installs for a build, with no ID in the catalogue" for name in ("arm-none-eabi", "git", "ninja")},
    **{name: "a build tool whose manifest is read, with no ID in the catalogue" for name in
       ("buf", "cabal", "dune", "julia", "melos", "stack")},
    "configure-packages": "the Ubuntu packages a configure lacks, which Daodan installs for CMake and for Meson",
    "noir": "Daodan's own route reader, at its own version",
    "stack-analyser": "Daodan's own recognizer, at its own version",
    "daodan": "Daodan's own plugin manifest",
    **{name: "a reader of several technologies, which are reviewed under their IDs" for name in
       ("documented-setup", "gitmodules", "mercury-ci", "mercury-ci-files", "mercury-manifests", "modules.py", "project-files")}}
IMAGE_OR_RESOURCE = {"docker", "terraform", "terraform-resource", "github-actions"}  # no package a module installs


def _owners(source: dict, ids: set[str]) -> tuple[str, ...]:
    """The IDs an integration belongs to, or the one name of `ADDITIONAL`."""
    if languages := source.get("languages"):
        return tuple(LANGUAGES.get(name, name) for name in languages)
    if routes := source.get("stack_route_ids"):
        return tuple(routes)
    name = source.get("ecosystem") if source["stage"] == "build_manifests" else source["id"].lstrip("_")
    if name in IDS:
        return IDS[name]
    return (name,) if name in ids or name in ADDITIONAL else ()


def inventory(rules: list[dict], cases: dict) -> dict:
    found = catalog.catalog(rules)
    entries, by_rule = {row["id"]: row for row in found["stack_catalogue"]}, {rule["tech"]: rule for rule in rules}
    operations: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    additional, lost = defaultdict(set), []
    installed = [{"stage": "toolchain_preparation", "id": name} for name in catalog.preparation.PROJECT_HOSTS]  # at the declared release
    for source in [*found["sources"], *installed]:
        if source["stage"] in SETUP:
            continue
        owners = _owners(source, entries.keys())
        if not owners or any(owner not in entries and owner not in ADDITIONAL for owner in owners):
            lost.append(f"{source['stage']} {source['id']}")
        for owner in owners:
            if owner in ADDITIONAL:
                additional[owner].add(OPERATIONS[source["stage"]])
            else:
                operations[owner][OPERATIONS[source["stage"]]].add(source["id"])
    if unknown := lost + [f"case {ident}" for ident in cases["technologies"] if ident not in entries]:
        raise ValueError(f"no destination: {', '.join(sorted(unknown))}. Give each its ID in IDS or its reason in ADDITIONAL")

    review, excluded, shared = [], defaultdict(list), defaultdict(set)
    explicit = {row["id"] for row in catalog.service_registry.load()["entries"] if row.get("category") in ("framework", "library", "tool")}
    for ident, entry in entries.items():
        rule = by_rule.get(ident)
        dependencies = rule.get("dependencies", ()) if rule else ()
        packages = {stack_analyser.ECOSYSTEMS[dep["type"]] for dep in dependencies} - IMAGE_OR_RESOURCE
        for dep in dependencies:
            if "name" in dep:
                shared[dep["type"], dep["name"]].add(ident)
        if rule is None:
            excluded["no rule recognizes it: the catalogue holds its name and mark"].append(ident)
        elif rule.get("catalogueOnly"):
            excluded["a name kept to read older maps"].append(ident)
        elif ident not in explicit and not packages and ident not in operations:
            excluded["a service with no package of its own in a module: its version is not in the project"].append(ident)
        else:
            read = sorted(name for name in packages if ecosystems.describe(name).readers)
            planned = [case for operation in cases["technologies"].get(ident, {}).get("operations", ()) for case in operation["cases"]]
            review.append({
                "id": ident, "kind": entry["category"] if ident in explicit else "client",
                "operations": {"recognize": ["stack-analyser"], **({"list-dependencies": sorted(packages)} if packages else {}),
                               **{name: sorted(ran) for name, ran in sorted(operations[ident].items())}},
                "resolved_by": [*read, *(["toolchains"] if {"prepare", "restore"} & operations[ident].keys() else [])],
                **({"dedicated_reader": entry["dedicated_reader"]} if "dedicated_reader" in entry else {}),
                **({"cases": len(planned), "with_proof": sum(bool(case["evidence"]) for case in planned)} if planned else {})})
    named = {name for row in review for name in row["operations"].get("list-dependencies", ())}
    same = sorted({tuple(sorted(idents)) for idents in shared.values() if len(idents) > 1})
    kinds = Counter(row["kind"] for row in review)
    return {"schema": "daodan/version-inventory/v1",
            "inputs": {"stack_analyzer": stack_analyser.VERSION, "cases": cases["reviewed"]},
            "summary": {"ids": len(entries), "review": len(review), "kinds": dict(sorted(kinds.items())),
                        "excluded": {reason: len(idents) for reason, idents in sorted(excluded.items())},
                        "only_recognized": sum(set(row["operations"]) == {"recognize"} for row in review),
                        "without_a_resolved_version": sum(not row["resolved_by"] for row in review),
                        "with_cases": sorted(row["id"] for row in review if "cases" in row),
                        "additional": len(additional), "ids_with_a_package_in_common": len(same)},
            "resolving_readers": {name: sorted(ecosystems.describe(name).readers) for name in sorted(named)},
            "review": sorted(review, key=lambda row: row["id"]),
            "additional": [{"name": name, "why": ADDITIONAL[name], "operations": sorted(ran)} for name, ran in sorted(additional.items())],
            "internal": [{"name": source["id"], "does": OPERATIONS[source["stage"]], "for": _owners(source, entries.keys())}
                         for source in found["sources"] if source["stage"] in INTERNAL],
            "ids_with_a_package_in_common": same,
            "excluded": {reason: sorted(idents) for reason, idents in sorted(excluded.items())}}


def dumped(value: dict) -> str:
    """One line for each row, so that a change of one technology is one line of the diff."""
    rows = {key: "[\n" + ",\n".join(f"  {json.dumps(row, ensure_ascii=False)}" for row in value[key]) + "\n ]"
            for key in ("review", "additional", "internal", "ids_with_a_package_in_common")}
    return "{\n" + ",\n".join(f" {json.dumps(key)}: {rows.get(key) or json.dumps(part, ensure_ascii=False)}"
                              for key, part in value.items()) + "\n}\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rules", type=Path, help="the rules of the bundled Mercury package already exported (`--catalogue`)")
    parser.add_argument("--out", type=Path, help="write the result here instead of stdout")
    args = parser.parse_args()
    try:
        rules = json.loads(args.rules.read_text(encoding="utf-8")) if args.rules else stack_analyser.catalogue()
        text = dumped(inventory(rules, json.loads(CASES.read_text(encoding="utf-8"))))
    except catalog.Gap as exc:
        parser.exit(1, f"{exc.cause}. {exc.remedy}\n")
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    if args.out:
        args.out.write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
