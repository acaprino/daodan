"""Python desktop toolkit imports available as evidence to the delegated commands task."""
from pathlib import PurePosixPath


def imports(manifest, record):
    """The toolkit, import and source line per file, from Stack Analyser on this inventory."""
    from daodan.core import premap, service_registry, stack_recognition
    from daodan.core.snapshot_store import inventory_digest, open_snapshot

    stack = stack_recognition.recorded(manifest)
    digest = stack.get("inventory_digest")
    binding = record.get("binding")
    if not digest or binding and binding.get("inventory_digest") != digest:
        return {}

    signs = [(entry["id"], sign) for entry in stack.get("found", ()) for sign in entry.get("signs", ())
             if sign.get("sign") == "source" and sign.get("source") == "stack-analyser"
             and PurePosixPath(sign.get("path") or "").suffix in (".py", ".pyw")]
    if not signs:
        return {}
    if binding:
        if not premap.binding_matches(manifest, binding):
            return {}
    else:
        with open_snapshot(manifest) as store:
            if inventory_digest(store) != digest:
                return {}

    desktop = {entry["id"] for entry in service_registry.load()["entries"] if entry.get("surface") == "desktop"}
    found = {}
    for tech, sign in signs:
        if tech in desktop:
            found.setdefault(sign["path"], []).append({"tech": tech, "import": sign["value"], "line": sign.get("line")})
    return found
