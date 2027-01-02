"""Compare two Kiri snapshots. Publish counts and package evidence without commands, code or project settings."""

import collections
import hashlib
import json
from pathlib import PurePosixPath

from daodan.core import modules


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=True).encode()).hexdigest()[:16]


def clean(x):
    """Drop URLs, credentials and long or multiline values from the exported identifiers."""
    x = str(x or "")
    if (
        "://" in x
        or any(c in x for c in ("\n", "\r", "?", "\\"))
        or len(x) > 180
        or any(t in x.lower() for t in ("token=", "password=", "secret="))
    ):
        return "hash:" + digest(x)
    return x


def val(d, *names):
    return tuple(clean(d.get(k)) for k in names)


def without_origin(obj):
    if isinstance(obj, dict):
        return {k: without_origin(v) for k, v in obj.items() if k not in ("sources", "observed_at")}
    if isinstance(obj, list):
        return [without_origin(v) for v in obj]
    return obj


def facts(d):
    """One set per kind of evidence. A command only contributes a hash of its arguments."""
    p = d["premap"]
    c = collections.defaultdict(set)
    c["technology"].update((str(i),) for i in d["stack"].get("found", []))
    for k in (
        "units",
        "toolchains",
        "packages",
        "ci_jobs",
        "starts",
        "tests",
        "services",
        "prepares",
        "builds",
        "workspace",
        "workflow_triggers",
        "configured_services",
    ):
        for row in p.get(k, []):
            name = val(row, "ecosystem", "name")
            path = clean(row.get("declared_in")).split("#")[0]
            if k == "packages":
                c["identity"].add(name)
                c["site"].add((*name, path))
                c["request"].add((*name, path, *val(row, "version")))
                c["package_detail"].add(
                    (
                        *name,
                        path,
                        *val(row, "version", "group", "target", "alias", "role", "package_name", "catalog", "digest"),
                    )
                )
                for u in row.get("used_in", []):
                    c["use"].add((*name, clean(u).split("#")[0]))
            elif k == "units":
                c[k].add(val(row, "kind", "name", "root", "manifest"))
            elif k == "workspace":
                c[k].add(val(row, "root", "tool", "manifest") + (digest(sorted(row.get("members", []))),))
            elif k == "toolchains":
                c[k].add(val(row, "tool", "version") + (path,))
            elif k in {"ci_jobs", "services", "configured_services", "workflow_triggers"}:
                c[k].add(val(row, "declared_in", "name", "image", "job", "root", "event", "label"))
                c[k + "_detail"].add((clean(row.get("declared_in")), digest(without_origin(row))))
            else:
                c[k].add(val(row, "root", "runner", "declared_in") + (digest(row.get("argv", [])),))
    for r in p.get("node_installations", []):
        for value in r.get("installed", []):
            c["npm_installed"].add(val(r, "root") + val(value, "name", "version", "location"))
    for r in p.get("package_origins", []):
        c["origin"].add(val(r, "ecosystem", "path") + (digest(r.get("origins")),))
    for k in ("ci_steps", "ci_builds"):
        for r in p.get(k, []):
            c[k].add(
                val(r, "declared_in", "root", "cwd", "site")
                + (digest([r.get("argv"), r.get("packages"), r.get("run")]),)
            )
    for build in p.get("docker_builds", []):
        for i, stage in enumerate(build.get("stages", [])):
            c["docker_stages"].add(
                val(build, "declared_in", "dockerfile", "target") + (i, digest(without_origin(stage)))
            )
    for graph in p.get("package_graphs", []):
        for node in graph.get("nodes", []):
            if not node.get("local") and not node.get("manifest"):
                c["graph_selection"].add(val(graph, "ecosystem", "path") + val(node, "name", "version"))
                c["graph_detail"].add(
                    val(graph, "ecosystem", "path") + val(node, "name", "version") + (digest(without_origin(node)),)
                )
    for r in p.get("node_declarations", []):
        for lock in r.get("locked", []):
            c["npm_slot"].add(val(lock, "path", "name", "version", "location"))
    for g in p.get("node_lockfiles", []):
        for node in g.get("nodes", []):
            c["extra_node_lock"].add((clean(g["path"]), *val(node, "name", "version")))
    for q in d["technologies"].get("units", []):
        unit = val(q, "kind", "name", "id")
        for k in ("libraries", "resolved_libraries", "installed_libraries"):
            for lib in q.get(k, []):
                if not isinstance(lib, dict):
                    continue
                name = val(lib, "ecosystem", "name")
                c[k].add((*unit, *name, *val(lib, "version", "path")))
                c[k + "_detail"].add(
                    (*unit, *name, *val(lib, "version", "path", "direct", "location", "root", "group"))
                )
                c[k + "_id"].add(name)
    for m in d["modules"]["modules"]:
        c["modules"].add(val(m, "kind", "name", "provenance") + (digest(m.get("manifests", [])),))
    return c


def npm(d):
    """What one run says of npm overrides, in the shape `node_overrides.study` gives: the units of the real graph, the
    places of each rule, the releases linked to each unit, and what npm installed at those places."""
    graph, facts = d["modules"], d["premap"]
    units = {m["id"]: m for m in graph["modules"]}
    names = {m["name"] for m in units.values()}
    uses = {k: set(m.get("dependencies") or ()) - set(m.get("external") or ()) for k, m in units.items()}
    for edge in graph.get("edges") or ():
        if edge["kind"] == "declares" and edge["source"] in units and edge["target"] in units:
            uses[edge["source"]].add(units[edge["target"]]["name"])
    uses = {k: sorted(found & names - {units[k]["name"]}) for k, found in uses.items()}
    declarations = facts.get("node_declarations", [])
    selections = sorted({val(r, "path", "location", "name", "version") for q in declarations for r in q.get("locked", ())})
    rules = [
        (rule["lock"], ">".join(s["name"] + ("@" + s["range"] if "range" in s else "") for s in rule["selector"]), place)
        for q in declarations
        for rule in q.get("overrides", ())
        if rule.get("lock")
        for place in rule["locations"]
    ]
    # npm_installed.cjs writes a location from the root of the project, and a lockfile from its own folder.
    places = {(PurePosixPath(lock).parent / place).as_posix() for lock, _, place in rules}
    trees = facts.get("node_installations", [])
    sites = {PurePosixPath(row[0]).with_name("package.json").as_posix() for row in selections}
    return {
        "units": [
            {
                "id": k,
                "unit": m["name"],
                "kind": m["kind"],
                "manifests": m.get("manifests") or [],
                "uses": uses[k],
                "used_by": sorted(o["name"] for o in units.values() if m["name"] in uses[o["id"]]),
            }
            for k, m in units.items()
        ],
        "owners": {path: modules.owners_of(graph, path) for path in sorted(sites)},
        "selections": selections,
        "mercury": sorted(set(rules)),
        "pins": {
            u["id"]: [
                {k: r.get(k) for k in ("path", "location", "name", "version", "role")}
                for r in u.get("resolved_libraries", ())
                if r["ecosystem"] == "npm"
            ]
            for u in d["technologies"]["units"]
        },
        "installed": sorted(
            {val(i, "location", "name", "version") for r in trees for i in r["installed"] if i["location"] in places}
        ),
        "trees": {r["root"]: {"partial": r["partial"], "count": len(r["installed"])} for r in trees},
        "gaps": [
            {k: g.get(k) for k in ("kind", "path")}
            for g in [*d["stack"].get("gaps", ()), *facts.get("gaps", ())]
            if g["kind"].startswith("override_")
        ],
    }


def outline(d):
    """Keep errors by source and the affected Node roots for the comparable subset."""
    m = d["meta"]
    src = m["sources"]
    readerids = ["renovate", "mercury-ci", "mercury-yarn", "mercury-manifests", "mercury-ci-files"]
    gaps = {k: v["state"] for k, v in src.items() if v["state"] in ("failed", "unavailable", "not_run")}
    faults = collections.Counter()
    by_kind = collections.Counter()
    for gap in d["premap"].get("gaps", []):
        by_kind[gap.get("kind", "")] += 1
        if gap.get("kind") in (
            "source_failed",
            "model_failed",
            "source_unavailable",
            "model_not_run",
            "model_partial",
            "manifest_unreadable",
            "lock_format_unsupported",
            "manifest_partial",
            "toolchain_unavailable",
            "restore_failed",
            "dependency_unresolved",
            "compose_not_read",
            "ci_not_read",
        ):
            faults[gap["kind"] + " " + (gap.get("source") or "").partition("@")[0]] += 1
    return {
        "mode": m.get("mode", "serial"),
        "slot": m.get("slot"),
        "started": m["started"],
        "s": m["seconds"],
        "stack": m["steps"]["recognize_stack"],
        "modules": m["steps"]["find_modules"],
        "reader": round(sum((src.get(k, {}).get("seconds") or 0) for k in readerids), 3),
        "errors": gaps,
        "partial": dict(faults),
        "answers": len(m.get("network", [])),
        "gaps": dict(by_kind),
        "partial_installs": sorted(
            clean(r.get("root")) for r in d["premap"].get("node_installations", []) if r.get("partial")
        ),
        "ran": [k for k in readerids if src.get(k, {}).get("state") == "ran"],
        "rss_kib": m.get("rss_kib"),
        "bytes": m.get("bytes"),
    }


def compare(case, a, b):
    """Allow new file types but never changed project content or scope."""
    assert a["meta"]["commit"] == b["meta"]["commit"]
    assert a["stack"]["digest"] and b["stack"]["digest"]
    coverage = {}
    if a["stack"]["digest"] != b["stack"]["digest"]:
        checks = [a["inventory"], b["inventory"]]
        assert checks[0]["header"] == checks[1]["header"], "different scope"
        left, right = [q["files"] for q in checks]
        both = left.keys() & right.keys()
        assert all(left[k][0] == right[k][0] for k in both), "changed contents"
        coverage = {
            "before": len(left),
            "after": len(right),
            "lost": sorted(map(clean, left.keys() - right.keys())),
            "added": sorted(map(clean, right.keys() - left.keys())),
            "language": sorted(clean(k) for k in both if left[k][1] != right[k][1]),
        }
    assert a["meta"]["kiri"] == b["meta"]["kiri"] == "0.3.2"
    assert a["meta"]["analyzer"].endswith(".35") and b["meta"]["analyzer"].endswith(".44")
    old, new = facts(a), facts(b)
    totals = {}
    delta = {}
    for k in sorted(old.keys() | new.keys()):
        l, r = old[k], new[k]
        totals[k] = [len(l), len(r), len(l - r), len(r - l)]
        if l != r:
            delta[k] = {"lost": sorted(l - r), "added": sorted(r - l)}
    trace = {}
    destination = collections.defaultdict(list)
    for p in b["premap"].get("packages", []):
        path = clean(p.get("declared_in")).split("#")[0]
        destination[path].append(val(p, "ecosystem", "name", "version"))
    trace["reclassified"] = []
    for k in ("identity", "toolchains"):
        trace[k] = []
        for row in a["premap"].get("packages" if k == "identity" else "toolchains", []):
            if k == "identity":
                key = val(row, "ecosystem", "name")
                if key not in old[k] - new[k]:
                    continue
                path = clean(row.get("declared_in")).split("#")[0]
                related = [
                    (n, v)
                    for eco, n, v in destination[path]
                    if eco == key[0] and (n.startswith(key[1] + "/") or n.lower() == key[1].split("/")[-1].lower())
                ]
                for eco, n, v in destination[path]:
                    if n == key[1] and eco != key[0]:
                        trace["reclassified"].append([*key, path, clean(row.get("version")), eco, v])
                trace[k].append([*key, path, clean(row.get("version")), related[:5]])
            else:
                key = val(row, "tool", "version") + (clean(row.get("declared_in")).split("#")[0],)
                if key in old[k] - new[k]:
                    trace[k].append(list(key))
    locked = {
        val(x, "name", "version", "path") for g in b["premap"].get("node_declarations", []) for x in g.get("locked", [])
    }
    resolved = [
        [*row, row[-4] == "npm" and tuple(row[-3:]) in locked]
        for row in delta.get("resolved_libraries", {}).get("lost", [])
    ]
    fields = (
        "identity",
        "request",
        "libraries_id",
        "resolved_libraries_id",
        "toolchains",
        "technology",
        "modules",
        "tests",
        "starts",
        "services",
        "builds",
    )
    return {
        "case": case,
        "evidence": trace,
        "resolved_evidence": resolved,
        "commit": a["meta"]["commit"],
        "digest": a["stack"]["digest"],
        "after_digest": b["stack"]["digest"],
        "inventory_changes": coverage,
        "before": outline(a),
        "after": outline(b),
        "totals": totals,
        "changes": {k: v for k, v in delta.items() if k in fields},
        "npm": {"a": npm(a), "b": npm(b)},
    }
