"""Install explicitly requested Ubuntu packages before a module's restore in Kiri.

APT resolves names and dependencies against the image's signed indexes. Its simulation still needs those
indexes and cannot read shell source. The pre-map supplies literal command arguments from the Bash grammar.
APT and dpkg have no worker pool to size. They share the preparation's cgroup, timeout and memory reports.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import posixpath
import shlex
import string

from .python import pip_prefix

ALNUM = string.ascii_lowercase + string.digits
FLAGS = {"-y", "--yes", "--assume-yes", "-q", "-qq", "-qy", "-yq", "--no-install-recommends"}


def _package_name(name: str) -> bool:
    """Debian Policy 5.6.1, restricted to plain names before APT runs. dpkg also accepts trailing APT actions."""
    return (isinstance(name, str) and len(name) >= 2 and name[0] in ALNUM and name[-1] in ALNUM
            and not name.strip(ALNUM + "+.-"))


def requested(words: list[str]) -> list[str] | None:
    """The names in one plain install. An update requests no name. Never pass through repository or solver flags."""
    if words[:1] == ["sudo"]:
        words = words[1:]
    if not words or words[0] not in ("apt", "apt-get"):
        return None
    args = [word for word in words[1:] if word not in FLAGS]
    if args == ["update"]:
        return []
    if args[:1] == ["install"] and len(args) > 1 and all(map(_package_name, args[1:])):
        return list(dict.fromkeys(args[1:]))
    return None


def extract(script: str) -> tuple[list[str], str]:
    """Move only a leading sequence of literal APT commands. A preceding command can change the repositories."""
    from daodan.core.premap import shell
    names, ranges = [], []
    for node, words in itertools.chain.from_iterable(shell.direct_commands(script, prefix=True)):
        packages = requested(words)
        if packages is None:
            break
        names.extend(packages)
        ranges.append((node.start_byte, node.end_byte))
    if not ranges:
        return [], script
    text = script.encode()
    for start, end in reversed(ranges):
        text = text[:start] + b":" + text[end:]
    return list(dict.fromkeys(names)), text.decode()


ARCHIVES = ("http://archive.ubuntu.com", "http://security.ubuntu.com", "http://ports.ubuntu.com")
APT = '/usr/bin/apt-get -o Acquire::http::Proxy="$HTTP_PROXY" -o Acquire::Languages=none'
UPDATE = f"{APT} -qq update"


def install(names: list[str]) -> str:
    """Only trusted fixed arguments and package identifiers reach the installer."""
    if not names or not all(map(_package_name, names)):
        raise ValueError("Invalid APT package selection")
    words = shlex.join(list(dict.fromkeys(names)))
    return f"{APT} -o APT::Cmd::Pattern-Only=true -q install -y --no-install-recommends --no-remove {words}"


def checked_install(names: list[str]) -> str:
    """APT can exit zero for a name with no exact match. Check dpkg's state inside this step's subshell."""
    command = install(names)
    return (f"({command} && for pkg in {shlex.join(list(dict.fromkeys(names)))}; do "
            """state=$(/usr/bin/dpkg-query -W -f='${db:Status-Status}' -- "$pkg") && """
            '[ "$state" = installed ] || { echo "Package not installed: $pkg" >&2; exit 1; }; done)')


# Other installers run as literal argument vectors at the usual CI step boundary, only on the person's choice.
# The built-in restorers still own the default installation, including uv in place of pip.
INSTALLERS = (("uv", "sync"), ("uv", "pip", "install"), ("poetry", "install"), ("npm", "ci"),
              ("npm", "install"), ("pnpm", "install"), ("yarn", "install"), ("bun", "install"),
              ("bundle", "install"), ("composer", "install"), ("cargo", "fetch"), ("go", "mod", "download"),
              ("dotnet", "restore"))


def installer(words: list[str]) -> list[str] | None:
    """Translate pip to the installer shipped in Kiri. Arguments always stay arguments."""
    if prefix := pip_prefix(words):
        return ["uv", "pip", "install", *words[len(prefix):]]
    if any(tuple(words[:len(prefix)]) == prefix for prefix in INSTALLERS):
        return words
    return None


def literal_install(words):
    """A literal command, [] for an index refresh or placeholder, None for a different command."""
    packages = requested(words)
    if packages:
        return ["apt-get", "install", *packages]
    if packages == [] or words == [":"]:
        return []
    if installer(words) and not any(c in word for word in words for c in ("$", "`", "://", "\n")):
        return words
    return None


def literal(script: str):
    """Top-level installation commands and their original positions. Never expose shell or environment values."""
    from daodan.core.premap import shell
    for group in shell.direct_commands(script):
        for node, words in group:
            argv = literal_install(words)
            if argv is None:
                break
            if argv:
                yield node, argv


def declared(step: dict):
    if step.get("packages"):
        yield ["apt-get", "install", *step["packages"]]
    if step.get("run"):
        for _, words in literal(step["run"]):
            yield words


def proposal(one: dict) -> dict | None:
    """A proposal is attached to a folder, never to the default list of a CI job."""
    place = one.get("declared_in") or ", ".join(one.get("rests_on") or ())
    return option(one["root"], one["argv"], place, assistant=True) if place else None


def invocation(argv):
    """Canonical spelling for checking a quote and running a selected installation in Kiri."""
    packages = requested(argv)
    return ["apt-get", "install", *packages] if packages else installer(argv)


def installs(words: list[str]) -> bool:
    """Whether a simple command installs, in any form and not only those Daodan runs (`invocation`): APT's `install`,
    whatever its options and names, or an installer of `installer`, as its program, by its file's name
    (`/usr/bin/apt-get`), past the words that run it (`compose.programs`: `sudo -u root`, `env X=1`)."""
    from daodan.core.premap import compose
    for start in compose.programs(words):
        command = [*map(posixpath.basename, words[start:start + 1]), *words[start + 1:]]
        if command[:1] in (["apt"], ["apt-get"]) and "install" in command[1:] or installer(command) is not None:
            return True
    return False


def job_of(site: str) -> str:
    """A CI site without its step's or line's index (`<file>#jobs.<id>`, `<file>#<job>`): where the content of a job
    lives. Any other site is its own."""
    for marker in (".steps.", ".before_script.", ".script."):
        if marker in site:
            return site.split(marker, 1)[0]
    return site


def content_identity(site: str, value) -> tuple[str, str]:
    """The identity of what a CI site holds, not of where it stands (C06.1): its file and job (`job_of`) and a digest
    of `value`, its words, whatever the order of an object's keys (a JSON file written sorted keeps it). A step that
    moves keeps it; one whose words change does not. What names an optional CI offer (`option`)."""
    return job_of(site), hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:20]


def option(root: str, argv: list[str], place: str, *, assistant=False, source="CI") -> dict | None:
    """Bind the person's selection to the cited command, by its content (`content_identity`): a changed proposal
    requires a new selection, a moved one keeps it. `site` keeps the exact place it was read at."""
    words = invocation(argv)
    if not words or any(word in (";", "&&", "||", "|", "&", ">", ">>", "<") for word in words):
        return None
    return _offer(root, words, place, source, assistant)


def script_option(root: str, words: list[str], place: str, digest: str) -> dict:
    """A local script identified by the documentation reader. A changed file needs fresh consent."""
    offer = _offer(root, words, place, "README", False, digest)
    return {**offer, "prepares": [{"argv": words, "declared_in": place, "script_offer": offer["declared_in"]}]}


def _offer(root, words, place, source, assistant, *identity):
    job, key = content_identity(place, [root, words, assistant, *identity])
    title = "Proposta" if assistant else source
    step = {"declared_in": f"{job}#install-{key}", "site": place, "cwd": root,
            "name": f"{title} · {shlex.join(words)} · {place}", "optional": True}
    if words[:2] == ["apt-get", "install"]:
        return {**step, "packages": words[2:]}
    return {**step, "run": shlex.join(words)}


def citation(step: dict) -> str:
    if not step.get("optional"):
        return step["declared_in"]
    return step.get("site") or step["declared_in"].rsplit("#install-", 1)[0]


def installations(steps, tests) -> tuple[list[dict], list[dict]]:
    """Keep ordered CI steps for execution. Report each installation with its suite's root and original site."""
    roots = {test["declared_in"]: test.get("root") or "." for test in tests
             if isinstance(test, dict) and test.get("declared_in")}
    found, owner, redundant = {}, {}, set()
    # Prefer the bound step to a standalone job inheriting the same setup (GitLab default.before_script).
    for step in sorted(steps, key=lambda s: bool(s.get("optional"))):
        if step.get("cause") or step.get("test"):
            continue
        cwd = step.get("cwd") or "."
        root = roots.get(step.get("tests"), cwd)
        entries = step.get("prepares")
        if entries is None:
            entries = ({"argv": words, "declared_in": citation(step)} for words in declared(step))
        for entry in entries:
            identity = key(root, entry["argv"], cwd)
            if identity in found and step.get("optional") and owner[identity] != step["declared_in"] and (
                    found[identity]["declared_in"] != entry["declared_in"]):
                redundant.add(step["declared_in"])
            owner.setdefault(identity, step["declared_in"])
            found.setdefault(identity, {**entry, "root": root, **({"cwd": cwd} if cwd != root else {}),
                                        **({"optional": True} if step.get("optional") else {})})
    # An offer is its content (`option`) for its suite: the same installation twice in a job is one offer of each
    # suite it comes before, at its first place.
    offers = {(step["declared_in"], step.get("tests")): step for step in reversed(steps) if step.get("optional")}
    return [{k: v for k, v in step.items() if k != "prepares"} for step in steps
            if step["declared_in"] not in redundant
            and (not step.get("optional") or offers[step["declared_in"], step.get("tests")] is step)], list(found.values())


def packages(prepares: list[dict]) -> list[dict]:
    """A system package has the same source and scope as the installation that declares it."""
    return [{"ecosystem": "apt", "name": name, "root": one["root"], "declared_in": one["declared_in"],
             **({"optional": True} if one.get("optional") else {})}
            for one in prepares for name in requested(one["argv"]) or ()]


def key(root, words, cwd=None):
    """Match the same installation across inherited setup, standalone jobs and proposals."""
    canonical = invocation(words)
    return root, cwd or root, tuple(canonical if canonical else words)
