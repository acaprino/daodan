"""A build tool's model, answered without its container, for tests of what reads its units. The tests of a source
replay the tool's recorded output instead."""
from contextlib import contextmanager

import pytest


@contextmanager
def answered(source, units):
    """While open, `source` states `units` as if its commands had run: a fast scan, which defers every
    model command, then holds them. The source keeps its name and version, so the record stays fresh afterwards."""
    with pytest.MonkeyPatch.context() as patch:
        patch.delattr(source, "commands")
        patch.setattr(source, "run", lambda context: {"facts": {"units": list(units), "workspace": []}},
                      raising=False)
        yield


def npm_package(root, name):
    """The unit npm states for the package.json of `root`."""
    return {"name": name, "kind": "npm-package", "root": root,
            "manifest": "package.json" if root == "." else f"{root}/package.json"}


def go_module(root, name):
    """The unit the go command states for the go.mod of `root`."""
    manifest = "go.mod" if root == "." else f"{root}/go.mod"
    return {"name": name, "kind": "go-module", "root": root, "manifest": manifest, "source_roots": [root]}
