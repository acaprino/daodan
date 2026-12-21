"""Extract the pinned Renovate manager categories and default path patterns without loading any JS."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from daodan.core.languages import _treesitter  # noqa: E402

DIGEST = "89960f69e39457f132c5991968c8cb493d0a324bcb9b65f12bcc7d7e1c9a4244"


def categories(parser, source):
    tree = parser.parse(source)
    for var in _treesitter.nodes_of_types("javascript", tree.root_node, ("variable_declarator",)):
        if var.child_by_field_name("name").text == b"categories":
            return json.loads(var.child_by_field_name("value").text)
    return []


def managers(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the pinned Renovate npm distribution")
    parser, _ = _treesitter.get_parser("javascript")
    with tarfile.open(archive, "r:gz") as pkg:
        schema = json.load(pkg.extractfile("package/renovate-schema.json"))
        paths = {}
        for member in pkg:
            path = PurePosixPath(member.name)
            if path.parent.parent.as_posix() != "package/dist/modules/manager" or path.name != "index.js":
                continue
            if "ci" in categories(parser, pkg.extractfile(member).read()):
                name = path.parent.name
                paths[name] = schema["definitions"][name]["default"].get("managerFilePatterns", [])
    return {"renovate": schema["x-renovate-version"], "managers": paths}


if __name__ == "__main__":
    print(json.dumps(managers(Path(sys.argv[1])), indent=2, sort_keys=True))
