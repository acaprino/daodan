"""Profile-aware flow resolution and divergence extraction (`T2.F.4`).

Reads static deployment/runtime profiles from `premap.json` (`profiles` facet written by `T2.F.3`) and resolves:
- Ambiguous HTTP route calls whose target service depends on profile configuration (`configmaps` / `environment`) or
  active units (`units`), preserving the `declared` grade and anchoring every branch to both code and config `file:line`.
- Edges whose endpoint belongs to a unit exclusive to a strict subset of profiles of a full-stack profile tool
  (`compose`, `skaffold`, `kustomize`, `helm`).
- Flow divergences: points where steps fork across profiles, with code site, config site, condition, and grade.

Zero regular expressions (`tests/test_codebase_map_patterns.py`) and zero project-specific rules (`AGENTS.md`).
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

from daodan.core import node_model, premap

FULL_STACK_TOOLS = frozenset({"compose", "skaffold", "kustomize", "helm"})


def load_profiles(manifest: Path) -> list[dict[str, Any]]:
    """Read declared profiles from `premap.json` beside `manifest`; empty list when `premap.json` is unavailable."""
    try:
        raw = premap.load_record(manifest).get("profiles", ())
    except premap.Unavailable:
        return []
    return [row for row in raw if isinstance(row.get("profile"), str) and row["profile"]]


def summary(manifest: Path, modules: list[dict[str, Any]] | None = None,
            ref_of: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Compact sorted summary of declared profiles for the visual envelope: with the graph's `modules` and their
    envelope refs (`ref_of`, by module id), each profile's deployment too (`deployment`)."""
    rows = load_profiles(manifest)
    out = [
        {
            "profile": row["profile"],
            "tool": row.get("tool") or "",
            "declared_in": row.get("declared_in") or "",
            "units": sorted({str(u) for u in (row.get("units") or ()) if u}),
            **deployment(row, modules or [], ref_of or {}),
        }
        for row in rows
    ]
    return sorted(out, key=lambda item: (item["profile"], item["tool"], item["declared_in"]))


def image_name(image: str) -> str:
    """An image reference's repository name, its registry, path, tag and digest left out: `frontend` of
    `us-docker.pkg.dev/project/repo/frontend:v1@sha256:...` (the name an image is built and rendered under)."""
    bare = image.split("@", 1)[0]
    last = bare.rsplit("/", 1)[-1]
    return last.split(":", 1)[0]


def _module_of(artifact: dict[str, Any], modules: list[dict[str, Any]]) -> str | None:
    """The module an artifact builds: the one holding its Dockerfile, else the one with most files in its context; none
    for a context that is the whole project with no Dockerfile (a Jib or Buildpacks build there names no module)."""
    dockerfile, context = artifact.get("dockerfile"), artifact.get("context") or "."
    holding = [m for m in modules if dockerfile and dockerfile in (m.get("files") or ())]
    if holding:
        return sorted(str(m["id"]) for m in holding)[0]
    if context == ".":
        return None
    inside = lambda rel: rel == context or rel.startswith(context + "/")  # noqa: E731
    counted = sorted(((sum(1 for rel in m.get("files") or () if inside(rel)), str(m["id"])) for m in modules),
                     key=lambda pair: (-pair[0], pair[1]))
    return counted[0][1] if counted and counted[0][0] else None


def deployment(row: dict[str, Any], modules: list[dict[str, Any]], ref_of: dict[str, str]) -> dict[str, Any]:
    """A profile's workloads (images, opened ports), Services (ports, the workloads their selector picks) and built
    artifacts (image, context, Dockerfile), each artifact and each workload running its image tied to the graph's
    module that builds it (`ref_of[module id]`)."""
    config = row.get("config") or {}
    artifacts = []
    for item in config.get("artifacts") or ():
        found = _module_of(item, modules)
        artifacts.append({**item, **({"module": ref_of[found]} if found in ref_of else {})})
    built = {image_name(item["image"]): item.get("module") for item in artifacts if item.get("module")}
    images, ports = config.get("images") or {}, config.get("ports") or {}
    workloads = []
    for name in sorted({*images, *ports}):
        held = [str(image) for image in images.get(name) or ()]
        module = next((built[image_name(image)] for image in held if image_name(image) in built), None)
        workloads.append({"name": name, "images": held, "ports": list(ports.get(name) or ()),
                          **({"module": module} if module else {})})
    exposed, targets = config.get("service_ports") or {}, config.get("service_targets") or {}
    services = [{"name": name, "ports": list(exposed.get(name) or ()), "targets": list(targets.get(name) or ())}
                for name in sorted({*exposed, *targets})]
    return {**({"workloads": workloads} if workloads else {}), **({"services": services} if services else {}),
            **({"artifacts": artifacts} if artifacts else {})}


def host_label(value: str) -> str | None:
    """First DNS label of a URL or `host[:port][/path]` address string without regex or IPv6 bracket crashes."""
    text = value.strip()
    if not text or any(ch.isspace() for ch in text):
        return None
    if "://" in text:
        text = text.split("://", 1)[1]
    authority = text.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    if not authority:
        return None
    hostport = authority.rsplit("@", 1)[-1]
    if not hostport or hostport.startswith("["):
        return None
    host = hostport.rsplit(":", 1)[0] if ":" in hostport else hostport
    label = host.split(".", 1)[0].strip().casefold()
    return label if len(label) >= 2 else None


def _host_matches_unit(label: str, unit: str) -> bool:
    """True when `label` equals `unit` or shares a hyphen/underscore-delimited service prefix."""
    if len(label) < 2 or len(unit) < 2:
        return False
    return (
        label == unit
        or label.startswith(unit + "-")
        or label.startswith(unit + "_")
        or unit.startswith(label + "-")
        or unit.startswith(label + "_")
    )


def _unit_tokens(symbol_or_file: str, modules_of: dict[str, str]) -> tuple[frozenset[str], frozenset[str]]:
    """Return `(primary_module_tokens, directory_tokens)` for a symbol or file path."""
    rel = symbol_or_file.split("::", 1)[0]
    mod = modules_of.get(rel)
    primary = frozenset({mod.casefold()}) if mod else frozenset()
    parts = tuple(p.casefold() for p in PurePosixPath(rel).parent.parts if p and p != ".")
    return primary, frozenset(parts)


def _match_candidate(label: str, candidates: list[dict[str, Any]], modules_of: dict[str, str]) -> dict[str, Any] | None:
    """Return the unique candidate whose module or directory matches `label`, else None."""
    primary_hits = []
    path_hits = []
    for cand in candidates:
        primary, paths = _unit_tokens(cand["symbol"], modules_of)
        if any(_host_matches_unit(label, tok) for tok in primary):
            primary_hits.append(cand)
        elif any(_host_matches_unit(label, tok) for tok in paths):
            path_hits.append(cand)
    if len(primary_hits) == 1:
        return primary_hits[0]
    if not primary_hits and len(path_hits) == 1:
        return path_hits[0]
    return None


def _config_entries(profile_row: dict[str, Any]) -> list[tuple[str, str, str]]:
    """Extract `(key, value, config_site)` triples from `configmaps` and `environment`."""
    cfg = profile_row.get("config") or {}
    if not isinstance(cfg, dict):
        return []
    declared_in = str(profile_row.get("declared_in") or "")
    lines = cfg.get("config_lines") if isinstance(cfg.get("config_lines"), dict) else {}
    entries: list[tuple[str, str, str]] = []
    configmaps = cfg.get("configmaps")
    if isinstance(configmaps, dict):
        for cm_name in sorted(configmaps):
            data = configmaps[cm_name]
            if not isinstance(data, dict):
                continue
            for key in sorted(data):
                val = data[key]
                if isinstance(val, str) and val.strip():
                    site = str(lines.get(f"{cm_name}.{key}") or declared_in)
                    entries.append((str(key), val.strip(), site))
    for field in ("env", "environment"):
        env_map = cfg.get(field)
        if isinstance(env_map, dict):
            for svc_name in sorted(env_map):
                data = env_map[svc_name]
                if not isinstance(data, dict):
                    continue
                for key in sorted(data):
                    val = data[key]
                    if isinstance(val, str) and val.strip():
                        entries.append((str(key), val.strip(), declared_in))
    return entries


def config_constants(profiles: list[dict[str, Any]]) -> dict[str, str]:
    """Return unanimous string or URL-path constants declared across `profiles` (`configmaps` / `environment`)."""
    if not profiles:
        return {}
    by_key: dict[str, set[str]] = defaultdict(set)
    for row in profiles:
        for key, value, _site in _config_entries(row):
            by_key[key].add(value)
    out: dict[str, str] = {}
    for key, values in by_key.items():
        if len(values) == 1:
            out[key] = next(iter(values))
            continue
        paths: set[str] = set()
        schemes: set[str] = set()
        for val in values:
            if "://" not in val:
                paths.clear()
                break
            scheme, rest = val.split("://", 1)
            if scheme.lower() not in ("http", "https") or "/" not in rest:
                paths.clear()
                break
            schemes.add(scheme.lower())
            url_path = "/" + rest.split("/", 1)[1].split("?", 1)[0].split("#", 1)[0]
            paths.add(url_path)
        if len(paths) == 1:
            chosen_scheme = next(iter(schemes)) if len(schemes) == 1 else "http"
            out[key] = f"{chosen_scheme}://${{}}{next(iter(paths))}"
    return out


def file_string_literals(facts, rel: str) -> frozenset[str]:
    """String literal contents in `rel` read from its tree-sitter syntax tree."""
    from daodan.core import entries

    tree = facts.tree(rel)
    if isinstance(tree, str) or tree.grammar not in entries.QUERIES["strings"]:
        return frozenset()
    found: set[str] = set()
    for captures in entries._matches(tree.source, tree.grammar, "strings", tree.root):
        for node in captures.get("text", ()):
            text = entries._text(tree.source, node).strip()
            if text:
                found.add(text)
    return frozenset(found)


def _literal_mentions_key(literals: frozenset[str], key: str) -> bool:
    placeholder = f"${{{key}}}"
    return any(lit == key or placeholder in lit for lit in literals)


def _match_service_deployment(
    label: str,
    profile_row: dict[str, Any],
    candidates: list[dict[str, Any]],
    modules_of: dict[str, str],
) -> dict[str, Any] | None:
    """Resolve a Kubernetes/Compose Service name to a candidate via declared `service_targets -> images -> artifacts`."""
    cfg = profile_row.get("config")
    if not isinstance(cfg, dict):
        return None
    targets_map = cfg.get("service_targets")
    if not isinstance(targets_map, dict):
        return None
    workloads = [
        str(w).casefold()
        for svc, ws in targets_map.items()
        if str(svc).casefold() == label
        for w in (ws or ())
        if w
    ]
    if not workloads:
        return None
    images_map = cfg.get("images") if isinstance(cfg.get("images"), dict) else {}
    img_names = {
        image_name(str(img)).casefold()
        for wk, imgs in images_map.items()
        if str(wk).casefold() in workloads
        for img in (imgs or ())
        if img
    }
    contexts: set[str] = set()
    for art in cfg.get("artifacts") or ():
        if not isinstance(art, dict):
            continue
        art_img = image_name(str(art.get("image") or "")).casefold()
        if art_img and (art_img in img_names or art_img in workloads):
            ctx = str(art.get("context") or "").strip().strip("/")
            if ctx and ctx != ".":
                contexts.add(ctx.casefold())
            df = str(art.get("dockerfile") or "").strip()
            if df and "/" in df:
                contexts.add(df.rsplit("/", 1)[0].casefold())
    if contexts:
        ctx_hits = [
            cand for cand in candidates
            if any(
                cand["symbol"].split("::", 1)[0].casefold().startswith(ctx + "/")
                or cand["symbol"].split("::", 1)[0].casefold() == ctx
                for ctx in contexts
            )
        ]
        if len(ctx_hits) == 1:
            return ctx_hits[0]
    for token in sorted(img_names | set(workloads)):
        if hit := _match_candidate(token, candidates, modules_of):
            return hit
    return None


def _resolve_by_config_keys(
    found: list[dict[str, Any]],
    profiles: list[dict[str, Any]],
    modules_of: dict[str, str],
    caller_literals: frozenset[str],
) -> list[tuple[str, dict[str, Any], str, str]]:
    """Score diverging config keys across profiles and pick the key that disambiguates `found` best."""
    by_key: dict[str, dict[str, tuple[str, str, dict[str, Any]]]] = defaultdict(dict)
    for row in sorted(profiles, key=lambda p: (p["profile"], p.get("tool") or "", p.get("declared_in") or "")):
        prof = row["profile"]
        for key, value, site in _config_entries(row):
            by_key[key].setdefault(prof, (value, site, row))

    best_score: tuple[int, int, int, str] | None = None
    best_picks: list[tuple[str, dict[str, Any], str, str]] = []
    for key, per_profile in sorted(by_key.items()):
        distinct_values = {val for val, _, _ in per_profile.values()}
        if len(distinct_values) < 2:
            continue
        picks: list[tuple[str, dict[str, Any], str, str]] = []
        for prof in sorted(per_profile):
            val, site, row = per_profile[prof]
            label = host_label(val)
            if not label:
                continue
            matched = _match_service_deployment(label, row, found, modules_of) or _match_candidate(label, found, modules_of)
            if matched is not None:
                picks.append((prof, matched, site, f"{key}={val}"))
        if not picks:
            continue
        distinct_targets = len({cand["symbol"] for _, cand, _, _ in picks})
        mentioned = 1 if _literal_mentions_key(caller_literals, key) else 0
        # Prefer keys that distinguish multiple candidate targets across profiles and are read by the caller.
        score = (distinct_targets, len(picks), mentioned, key)
        if best_score is None or score[:3] > best_score[:3]:
            best_score, best_picks = score, picks
    if best_score is not None and (best_score[0] >= 2 or 0 < len(best_picks) < len(profiles)):
        return best_picks
    return []


def _resolve_by_units(
    found: list[dict[str, Any]],
    profiles: list[dict[str, Any]],
    modules_of: dict[str, str],
) -> list[tuple[str, dict[str, Any], str, str]]:
    """Disambiguate `found` by active `units` declared in each profile when config keys did not."""
    picks: list[tuple[str, dict[str, Any], str, str]] = []
    for row in sorted(profiles, key=lambda p: (p["profile"], p.get("tool") or "", p.get("declared_in") or "")):
        units = {str(u).casefold() for u in (row.get("units") or ()) if u}
        if not units:
            continue
        primary_hits, path_hits = [], []
        for cand in found:
            primary, paths = _unit_tokens(cand["symbol"], modules_of)
            if primary & units:
                primary_hits.append(cand)
            elif paths & units:
                path_hits.append(cand)
        matched = primary_hits if primary_hits else path_hits
        if len(matched) == 1:
            prof = row["profile"]
            picks.append((prof, matched[0], str(row.get("declared_in") or ""), f"profile {prof}"))
    if not picks:
        return []
    distinct_targets = {cand["symbol"] for _, cand, _, _ in picks}
    if len(distinct_targets) >= 2 or len(picks) < len(profiles):
        return picks
    return []


def resolve_route_by_profiles(
    call: dict[str, Any],
    found: list[dict[str, Any]],
    profiles: list[dict[str, Any]],
    modules_of: dict[str, str],
    caller_literals: frozenset[str],
) -> list[dict[str, Any]]:
    """Return profile-scoped `declared` route edges when declared profiles disambiguate `found`."""
    if not profiles or len(found) < 2:
        return []
    picks = _resolve_by_config_keys(found, profiles, modules_of, caller_literals)
    if not picks:
        picks = _resolve_by_units(found, profiles, modules_of)
    if not picks:
        return []
    edges: list[dict[str, Any]] = []
    for prof, target, config_site, condition in picks:
        edges.append({
            "from": call["symbol"],
            "to": target["symbol"],
            "type": "chiama",
            "origin": "dichiarato",
            "confidence": "declared",
            "site": call["site"],
            "route": list(target["key"]),
            "offered": target["site"],
            "profile": prof,
            **({"profile_site": config_site} if config_site else {}),
            **({"condition": condition} if condition else {}),
            **({"spec": True} if target.get("spec") else {}),
        })
    return edges


def exclusive_unit_profiles(profiles: list[dict[str, Any]]) -> dict[str, list[tuple[str, str]]]:
    """Map unit tokens active only in specific profiles to `[(profile, declared_in), ...]`.

    Honors explicit `config.only_in_profile` lists (e.g. Docker Compose services carrying `profiles:`), and for
    full-stack profile tools (`compose`, `skaffold`, `kustomize`, `helm`) with 2+ profiles also detects units present
    in a strict non-empty subset of profiles."""
    result: dict[str, list[tuple[str, str]]] = {}
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in sorted(profiles, key=lambda p: (p["profile"], p.get("tool") or "", p.get("declared_in") or "")):
        prof = row["profile"]
        decl = str(row.get("declared_in") or "")
        cfg = row.get("config") or {}
        if isinstance(cfg, dict):
            for unit in sorted({str(u).casefold() for u in (cfg.get("only_in_profile") or ()) if u}):
                bucket = result.setdefault(unit, [])
                if (prof, decl) not in bucket:
                    bucket.append((prof, decl))
        tool = str(row.get("tool") or "")
        if tool in FULL_STACK_TOOLS:
            groups[tool].append(row)
    for _tool, rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        by_profile: dict[str, tuple[set[str], str]] = {}
        for row in rows:
            units = {str(u).casefold() for u in (row.get("units") or ()) if u}
            by_profile[row["profile"]] = (units, str(row.get("declared_in") or ""))
        if len(by_profile) < 2:
            continue
        all_units = {u for units, _ in by_profile.values() for u in units}
        for unit in sorted(all_units):
            active = [(prof, decl) for prof, (units, decl) in sorted(by_profile.items()) if unit in units]
            if 0 < len(active) < len(by_profile):
                result.setdefault(unit, active)
    return result


def edge_exclusive_profiles(
    edge: dict[str, Any],
    exclusive: dict[str, list[tuple[str, str]]],
    modules_of: dict[str, str],
) -> list[tuple[str, str, str]]:
    """If `edge` touches a unit exclusive to a strict subset of profiles, return `[(profile, declared_in, unit)]`."""
    if not exclusive or edge.get("profile"):
        return []
    sets: list[tuple[dict[str, str], str]] = []
    for end in (edge.get("from") or "", edge.get("to") or ""):
        if not end or end.startswith(("store:", "module:")):
            continue
        primary, paths = _unit_tokens(end, modules_of)
        matched_unit = next((tok for tok in sorted(primary) if tok in exclusive), None)
        if matched_unit is None:
            matched_unit = next((tok for tok in sorted(paths) if tok in exclusive), None)
        if matched_unit is not None:
            sets.append(({prof: decl for prof, decl in exclusive[matched_unit]}, matched_unit))
    if not sets:
        return []
    common_profiles = set(sets[0][0])
    for mapping, _ in sets[1:]:
        common_profiles &= set(mapping)
    if not common_profiles:
        return []
    first_map, unit_name = sets[0]
    return [(prof, first_map[prof], unit_name) for prof in sorted(common_profiles)]


def divergences(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Points where flow steps branch to different targets/conditions across profiles."""
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for step in steps:
        if step.get("profile"):
            grouped[(step["source"], step.get("site") or "")].append(step)
    out: list[dict[str, Any]] = []
    for (source, site), items in sorted(grouped.items()):
        profiles_seen = {item["profile"] for item in items}
        if len(profiles_seen) < 2:
            continue
        branches = [
            {
                "profile": item["profile"],
                "target": item["target"],
                "code_site": site,
                **({"config_site": item["profile_site"]} if item.get("profile_site") else {}),
                **({"condition": item["condition"]} if item.get("condition") else {}),
                "grade": node_model.step_status(item),
            }
            for item in sorted(items, key=lambda s: (s["profile"], s["target"]))
        ]
        out.append({"node": source, "site": site, "branches": branches})
    return out
