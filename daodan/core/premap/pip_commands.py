"""Which requirements files the commands of a project install, read from its command files and never run.

No file of pip says it: `-r` installs a list and `-c` only limits with it, both are options of a command, and the same
file can be given to each. Read here: the `RUN` of a Dockerfile (grammar `dockerfile`), the shell texts of a pipeline
(YAML), tox's `deps` (pip's own format) and what the other formats of `command_nodes` run. The words of a command are
the shell's (`shell`), its options `argparse`'s, which reads them as pip's `optparse` does. The program is not asked:
it can be a variable (`$(PIP) install -r …`). Evaluated: pip's parser of its command line is no library
(`pip._internal`), that of a requirements file refuses the options that only the command has, and
`pip install --dry-run --report` says what one command installs, not which commands a project has.
"""
from __future__ import annotations

import argparse
import configparser
import json
import posixpath
import shlex

from daodan.core import build_units
from daodan.core.manifest_syntax import tree
from daodan.core.module_inventory import StaleSource
from daodan.core.premap import command_nodes, mercury_ci, mercury_ci_files, mercury_manifests, requirements, shell

_table = build_units._table
OPTIONS = argparse.ArgumentParser(add_help=False, allow_abbrev=False, exit_on_error=False)
OPTIONS.add_argument("-r", "--requirement", "--requirements", action="append", nargs="?", const="", default=[])
OPTIONS.add_argument("-q", "-v", "-U", "-I", action="count")  # pip's flags that `-r` can follow in a word: `-qr x.txt`


def _steps(item, folder: str = ".", command: bool = False):
    """The shell texts of a pipeline's document, each with the folder its step runs in."""
    if isinstance(item, dict):
        given = _table(_table(item.get("defaults")).get("run")).get("working-directory")
        folder = str(item.get("working-directory") or given or folder)
        for key, value in item.items():  # a job called `run` is no text (`mercury_ci._without_nextest`)
            yield from _steps(value, folder, command or key in mercury_ci.COMMANDS and not isinstance(value, dict))
    elif isinstance(item, list):
        for one in item:
            yield from _steps(one, folder, command)
    elif command and isinstance(item, str):
        yield folder, item


def _texts(rel: str, text: str):
    """The shell texts that the command file `rel` holds, each with the folder its relative paths start from."""
    name, folder = posixpath.basename(rel), command_nodes.folder(rel)
    if mercury_manifests.DOCKERFILE.fullmatch(name):
        root, said, picked = tree("dockerfile", text + "\n")
        for run in picked(root, ("run_instruction",)):
            for part in run.named_children:
                if part.type == "json_string_array":
                    yield folder, shlex.join(json.loads(said(part)))
                elif part.type != "mount_param":
                    yield folder, said(part)
    elif mercury_ci_files.ci_file(rel):
        yield from _steps(build_units._yaml(text))
    elif command_nodes.is_script(name):
        yield ".", text
    elif not command_nodes.is_python(name):
        for node in command_nodes.read(rel, text)[0]:
            yield from ((node.get("dir") or node["root"], line.lstrip("@-+ ")) for _, line in node["runs"])


def _lists(rel: str, text: str):
    """The files that the `install` commands of `rel` take with `-r`, each with the folder it is named from: None for a
    folder that a command computes, an empty name for a `-r` whose file is not written. ValueError for a command that
    the grammar refuses."""
    for folder, said in _texts(rel, text):
        for _, words in shell.commands(shell.masked(said), strict=True) or () if "install" in said else ():
            if "install" in words:
                for name in OPTIONS.parse_known_args(words[words.index("install") + 1:])[0].requirement:
                    yield shell.folder(said, folder), name
    if posixpath.basename(rel) == command_nodes.TOX:
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        parser.read_string(text)
        for section in parser.sections():
            deps = requirements.read(parser.get(section, "deps", fallback=""))
            for name in [*(name for line in deps.options for name in line.options.get("requirements") or ()),
                         *("" for _ in deps.invalid_lines)]:  # a line of tox's own (`{[base]deps}`) can be one
                yield command_nodes.folder(rel), name


def installed(context, lists) -> tuple[set[str], bool]:
    """Those of the requirements files `lists` that a command of the project installs, and whether these are all: not
    where a command names a file in a way that its words do not say, such as a variable or a path of an image."""
    found, whole = set(), True
    for rel in context.inventory.files:
        name = posixpath.basename(rel)
        image = mercury_manifests.DOCKERFILE.fullmatch(name)
        if not image and not mercury_ci_files.ci_file(rel) and (
                command_nodes.reader(rel) is None or command_nodes.is_python(name)):
            continue
        try:
            given = list(_lists(rel, context.inventory.text(rel, cache=False)))
        except StaleSource:
            raise
        except (ValueError, LookupError, configparser.Error, argparse.ArgumentError, RecursionError):
            whole = False  # a command that its parser refuses can install any of them
            continue
        for folder, name in given:
            above = () if folder is None else (folder, ".") if image else (folder,)  # a build starts from either folder
            places = [posixpath.normpath(posixpath.join(base, name)) for base in above]
            target = next((place for place in places if place in lists), None)
            whole = whole and target is not None
            found |= {target} - {None}
    return found, whole


def named(context, files, lists) -> set[str]:
    """Those of `files` whose name is in a file of the project that is no requirements file (`lists`): pip could install
    them there too, in a way that no reader here knows. A name is looked for as it is, in any format and in prose."""
    found = set()
    for other in context.inventory.files if files else ():
        if other in lists:
            continue
        try:
            text = context.inventory.text(other, cache=False)
        except StaleSource:
            raise
        except ValueError:
            return set(files)
        found |= {rel for rel in files if posixpath.basename(rel) in text}
    return found
