"""Count HTTP(S) hosts in configuration files cited by registered externals. Output counts only."""
from collections.abc import Callable
import json
from pathlib import Path, PurePosixPath
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "references"))
from reference import parse_place  # noqa: E402


def test_census_counts_a_cited_file_once_and_keeps_project_hosts_separate(tmp_path):
    cases = tmp_path / "benchmarks" / "step4-baseline" / "cases"
    cases.mkdir(parents=True)
    graph = {"externals": [
        {"registry": "a", "declared_in": ["appsettings.Test.json:1", "appsettings.Test.json:3"]},
        {"registry": "a", "declared_in": "client.properties"},
        {"registry": "b", "declared_in": ["client.properties:2"]},
        {"registry": "c", "declared_in": ["other.json"]},
        {"declared_in": ["ignored.properties"]},
    ]}
    for project in ("shop", "cart"):
        folder = tmp_path / "examples" / project
        folder.mkdir(parents=True)
        (folder / "graph.json").write_text(json.dumps(graph))
        stack = {"technologies": ["a"], "mentioned": ["b"] if project == "shop" else []}
        (cases / f"{project}.json").write_text(json.dumps({"stack_baseline": stack}))

    def values(project, path):
        return {"appsettings.Test.json": {"url": "https://API.example/v1", "other": "http://api.example:90"},
                "client.properties": {"url": "http://${host}/", "file": "file://local", "bad": "https://[",
                                      "port": "http://api.example:invalid"}}[path]

    assert census(tmp_path, values) == {
        "projects": 2, "registry_pairs": 6, "missing_pairs": 3, "cited_pairs": 4,
        "missing_cited_pairs": 1, "cited_files": 4, "files_with_urls": 2, "project_hosts": 2, "distinct_hosts": 1,
    }


def config_paths(external: dict) -> set[str]:
    places = external.get("declared_in") or []
    paths = set()
    for at in [places] if isinstance(places, str) else places:
        if place := parse_place(at):
            name = PurePosixPath(place[0]).name.lower()
            if name.endswith(".properties") or (name.startswith("appsettings") and name.endswith(".json")):
                paths.add(place[0])
    return paths


def literal_host(value: str) -> str | None:
    try:
        url = urlsplit(value.strip())
        _ = url.port  # urlsplit validates the port on access.
        host = url.hostname
    except ValueError:
        return None  # Arbitrary settings include strings that are not URLs.
    # urlsplit also accepts unresolved placeholders as hostnames.
    if url.scheme in {"http", "https"} and host and all(c.isalnum() or c in ".-:_" for c in host):
        return host
    return None


def census(root: Path, values: Callable[[str, str], dict[str, str]]) -> dict[str, int]:
    cases = root / "benchmarks" / "step4-baseline" / "cases"
    graphs = {path.parent.name: path for path in (root / "examples").glob("*/graph.json")}
    if not graphs or graphs.keys() != {path.stem for path in cases.glob("*.json")}:
        raise ValueError("reference graphs and baseline cases must match by project")
    pairs, missing, cited, files = set(), set(), set(), set()
    for project, path in sorted(graphs.items()):
        stack = json.loads((cases / f"{project}.json").read_bytes())["stack_baseline"]
        known = set(stack["technologies"]) | set(stack["mentioned"])
        for external in json.loads(path.read_bytes())["externals"]:
            if not (registry := external.get("registry")):
                continue
            pair = project, registry
            pairs.add(pair)
            if registry not in known:
                missing.add(pair)
            if paths := config_paths(external):
                cited.add(pair)
                files.update((project, name) for name in paths)

    hosts = set()
    with_urls = 0
    for project, path in sorted(files):
        found = {host for value in values(project, path).values() if (host := literal_host(value))}
        with_urls += bool(found)
        hosts.update((project, host) for host in found)
    return {"projects": len(graphs), "registry_pairs": len(pairs), "missing_pairs": len(missing),
            "cited_pairs": len(cited), "missing_cited_pairs": len(missing & cited), "cited_files": len(files),
            "files_with_urls": with_urls, "project_hosts": len(hosts), "distinct_hosts": len({h for _, h in hosts})}


if __name__ == "__main__":
    from configuration import parse_config, read_pinned

    def pinned_values(project: str, path: str) -> dict[str, str]:
        try:
            return parse_config(path, read_pinned(project, path))
        except Exception as error:  # Parser diagnostics can quote arbitrary settings.
            raise RuntimeError(f"configuration census failed at {project}/{path} ({type(error).__name__})") from None

    print("CONFIG-CENSUS", json.dumps(census(ROOT, pinned_values)))
