"""The rows of stack.json, premap.json, modules.json and technologies.json under their identity, with who states each.

`kiri_evidence.facts` counts what a project has. These rows add what the counts cannot show: an entry that one side
lost while it gained another, a library no longer given to its module, the source behind a fact that stayed, and what a
module is made of. They are all that stays of the snapshots: what is not here cannot be asked after a campaign.
"""

import collections

from kiri_evidence import clean, digest, val


def _source(name):
    """A source without its version: `mercury-manifests@daodan/premap/v1` and the next release of it are one source."""
    return clean(str(name).partition("@")[0])


def _part(value):
    """One field of an identity. A list is an argument vector or a group of tests: its digest stands for it. The line of
    a declaration is left out, because two readers can point at different lines of one entry."""
    if isinstance(value, (list, dict)):
        return digest(value)
    path, mark, line = str(value or "").rpartition("#L")
    return clean(path if mark and line.isdigit() else value)


ROLES = ("frameworks", "services", "tools")  # the lists that technologies.json sorts a module's technologies into
# Where a pre-map holds a package beside `packages`: what a lockfile records and the graph a package manager states.
TABLES = {"lockfiles": "packages", "node_lockfiles": "nodes", "node_declarations": "locked", "package_graphs": "nodes"}


def rows(stack, premap, modules, technologies, identity):
    """`{kind: {key: sources}}`. `identity` is the pre-map's own table of the fields that make two entries one fact.

    An exclusion adds why, a folder that takes packages from several origins has a row for each, and the files and the
    members of a module are their number and the digest of their paths."""
    identity = {kind: fields for kind, fields in identity.items() if kind != "package_origins"}
    identity["excluded"] = (("path", "why"),)
    found = collections.defaultdict(dict)

    def add(kind, key, sources=()):
        found[kind].setdefault(tuple(key), set()).update(sources)

    for entry in stack.get("found", ()):
        for sign in entry.get("signs", ()):
            key = (entry["id"], *val(sign, "sign", "path", "value", "strength"))
            add("stack.signs", key, [_source(sign.get("source"))])
    for kind, fields in identity.items():
        for row in premap.get(kind, ()):
            add(f"premap.{kind}", [_part(row.get(name)) for name in fields[0]], map(_source, row.get("sources") or ()))
    for row in premap.get("package_origins", ()):
        origins = row["origins"]
        for origin in set(origins.values() if isinstance(origins, dict) else origins):
            key = (*val(row, "ecosystem", "path"), digest(origin))
            add("premap.package_origins", key, map(_source, row.get("sources") or ()))
    for name, record in (("stack", stack), ("premap", premap), ("modules", modules), ("technologies", technologies)):
        for gap in record.get("gaps", ()):
            key = [_part(one) for one in (gap.get("kind"), gap.get("language"), gap.get("path") or gap.get("unit"))]
            add(f"{name}.gaps", key, [_source(gap.get("source") or "")])
    for module in modules.get("modules", ()):
        unit, files = clean(module["id"]), sorted(module.get("files") or ())
        members = sorted(str(one.get("path")) for one in module.get("members") or ())
        add("modules.modules", val(module, "id", "provenance", "kind", "name"))
        add("modules.roles", val(module, "id", "nature", "location", "status"))
        add("modules.files", (unit, len(files), digest(files)))
        add("modules.members", (unit, len(members), digest(members)))
        for language in module.get("languages") or ():
            add("modules.languages", (unit, clean(language)))
        for tool in module.get("toolchains") or ():
            add("modules.toolchains", (unit, *val(tool, "tool", "version")))
        for manifest in module.get("manifests") or ():
            add("modules.manifests", (unit, clean(manifest)))
        for name in module.get("external") or ():  # the packages it asks for, which the inventory alone does not say
            add("modules.external", (unit, clean(name)))
        for gap in module.get("gaps") or ():
            add("modules.gaps", (_part(gap.get("kind")), "", unit))
    for edge in modules.get("edges", ()):
        add("modules.edges", val(edge, "kind", "source", "target"))
    for module in technologies.get("modules", ()):
        unit = clean(module["id"])
        for technology, site in module.get("technology_evidence", {}).items():
            role = next((name for name in ROLES if technology in (module.get(name) or ())), "")
            add("technologies.technologies", (unit, technology, role), [clean(site.get("path"))])
        for library in module.get("libraries", ()):
            key = (unit, *val(library, "ecosystem", "name", "path"))
            add("technologies.libraries", key, map(_source, library.get("sources") or ()))
        for service in module.get("configured_services", ()):
            add("technologies.configured_services", (unit, *val(service, "name", "path")))
    return {kind: {key: sorted(sources) for key, sources in keys.items()} for kind, keys in found.items()}


def traced(old, new):
    """For each kind: the rows of each side, the keys only one side has, with who states them, and what moved.

    `moved` counts the keys both sides have whose sources differ, by the two sets of sources. `unattributed` names the
    keys that had a source and have none."""
    result = {}
    for kind in sorted(old.keys() | new.keys()):
        left, right = old.get(kind, {}), new.get(kind, {})
        both = left.keys() & right.keys()
        moved = collections.Counter(f"{'+'.join(left[k])} > {'+'.join(right[k])}" for k in both if left[k] != right[k])
        result[kind] = {
            "rows": [len(left), len(right)],
            "lost": [[*key, left[key]] for key in sorted(left.keys() - right.keys())],
            "added": [[*key, right[key]] for key in sorted(right.keys() - left.keys())],
            "moved": dict(sorted(moved.items())),
            "unattributed": [list(key) for key in sorted(both) if left[key] and not right[key]],
        }
    return result


def place(lost, premap, same):
    """Add to each row of `lost` packages the file whose lockfile or graph still holds the package for the other side:
    two readers can put one entry in two tables, and then nothing is lost but the declaration. `same` is Daodan's own
    form of a name in an ecosystem."""
    held = collections.defaultdict(lambda: collections.defaultdict(set))
    for kind, entries in TABLES.items():
        for table in premap.get(kind, ()):
            ecosystem = table.get("ecosystem", "npm")  # the two tables of Node name none
            for one in table.get(entries, ()):
                one = one if isinstance(one, dict) else {"name": one[0]}  # a lockfile's package is a list
                if one.get("name"):
                    held[ecosystem][same(ecosystem, one["name"])].add(clean(one.get("path") or table["path"]))
    for row in lost:
        ecosystem, name, declared = row[:3]
        if files := held[ecosystem].get(same(ecosystem, name)):
            row.append(declared if declared in files else min(files))
