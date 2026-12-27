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

from packaging.requirements import InvalidRequirement, Requirement

from .python import pip_prefix

ALNUM = string.ascii_lowercase + string.digits
FLAGS = {"--yes", "--assume-yes", "--no-install-recommends"}
SUDO = {"-E", "-H", "-n"}  # sudo's options that change neither the program nor its arguments
# APT's options whose value is the next word (apt-get(8)): the long ones, and the letter a short one, alone or last
# after others that have none (`-yt bookworm`, not `-tbionic`), ends with.
VALUED, VALUED_SHORT = {"--target-release", "--default-release", "--host-architecture", "--config-file", "--option",
                        "--build-profiles"}, "tacoP"
VALUELESS_SHORT = "yqVdsfmu"
# Programs that print their words or run them on another machine: an APT command among those installs nothing here.
# Any other word before one (a retry function, `timeout 60`, `$SUDO`) is taken to run it, as the only cost is a gap.
ELSEWHERE = {"echo", "printf", "docker", "docker-compose", "podman", "kubectl", "ssh"}


def _package_name(name: str) -> bool:
    """Debian Policy 5.6.1, restricted to plain names before APT runs. A trailing `-` is APT's removal, so it is no
    name here. A trailing `+` is its install, which APT reads only where no package has the whole name (`g++` has)."""
    return (isinstance(name, str) and len(name) >= 2 and name[0] in ALNUM and name[-1] in ALNUM + "+"
            and not name.strip(ALNUM + "+.-"))


def _plain_flag(word: str) -> bool:
    """An option that changes no package: a yes or a quiet, `-qqy` together too."""
    return word in FLAGS or (len(word) > 1 and word[0] == "-" and not word[1:].strip("yq"))


def requested(words: list[str]) -> list[str] | None:
    """The names in one plain install. An update requests no name. Never pass through repository or solver flags."""
    if words[:1] == ["sudo"]:
        words = words[1:]
    while words and (words[0] in SUDO or words[0].startswith("DEBIAN_FRONTEND=")):
        words = words[1:]
    if not words or words[0] not in ("apt", "apt-get"):
        return None
    args = [word for word in words[1:] if not _plain_flag(word)]
    if args == ["update"]:
        return []
    if args[:1] == ["install"] and len(args) > 1 and all(map(_package_name, args[1:])):
        return list(dict.fromkeys(args[1:]))
    return None


def idle(words: list[str]) -> bool:
    """Whether a command changes nothing for those after it: `:`, or a program asked for its version alone
    (`cargo --version --verbose`), which prints it and exits (GNU Coding Standards, 4.8.1). A word after the option can
    be the version to install (`./install.sh --version 3`)."""
    return words == [":"] or (words[1:2] == ["--version"] and all(word.startswith("-") for word in words[2:]))


def extract(script: str) -> tuple[list[str], str]:
    """Move only a leading sequence of literal APT commands. A preceding command can change the repositories, unless it
    is `idle`."""
    from daodan.core.premap import shell
    names, ranges = [], []
    for node, words in itertools.chain.from_iterable(shell.direct_commands(script, prefix=True)):
        if idle(words):
            continue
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
APT = "/usr/bin/apt-get -o Acquire::Languages=none"
UPDATE = f"{APT} -qq update"


def install(names: list[str], *, recommends: bool = True) -> str:
    """Only trusted fixed arguments and package identifiers reach the installer. It takes the recommended packages, as
    APT does by default and as a CI's `apt-get install` does; pass `recommends=False` for minimal system installs."""
    if not names or not all(map(_package_name, names)):
        raise ValueError("Invalid APT package selection")
    words = shlex.join(list(dict.fromkeys(names)))
    extra = "" if recommends else " --no-install-recommends"
    return f"{APT} -o APT::Cmd::Pattern-Only=true -q install -y{extra} --no-remove {words}"


def checked_install(names: list[str], *, recommends: bool = True) -> str:
    """APT can exit zero for a name with no exact match. Check dpkg's state inside this step's subshell: the package
    of that name, or one that provides it (`libssl3t64` for `libssl3`, which Ubuntu 24.04 renamed), as dpkg-dev's own
    check of a dependency answers (dpkg-checkbuilddeps(1); `preparation.IMAGE` has it)."""
    command = install(names, recommends=recommends)
    # Neither knows `curl+`, APT's way to ask for `curl`; both know `g++`, which is tried first.
    return (f"({command} && for pkg in {shlex.join(list(dict.fromkeys(names)))}; do "
            """for name in "$pkg" "${pkg%+}"; do """
            """[ "$(/usr/bin/dpkg-query -W -f='${db:Status-Status}' -- "$name" 2>/dev/null)" = installed ] || """
            """/usr/bin/dpkg-checkbuilddeps -I -d "$name" -c "" /dev/null 2>/dev/null && continue 2; done; """
            'echo "Package not installed: $pkg" >&2; exit 1; done)')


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
    """A literal command, [] for an index refresh or an `idle` one, None for a different command."""
    packages = requested(words)
    if packages:
        return ["apt-get", "install", *packages]
    if packages == [] or idle(words):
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


def leading(script: str):
    """The installations `script` begins with, up to its first other command: that command with None, the last."""
    from daodan.core.premap import shell
    for node, words in itertools.chain.from_iterable(shell.direct_commands(script, prefix=True)):
        argv = literal_install(words)
        yield node, argv
        if argv is None:
            return


def unread(script: str, take=literal) -> list[str] | None:
    """The packages the APT installations of `script` name in a form Daodan does not take (a condition, a
    redirection, a word the shell or the CI computes, a shell's `-c`): their plain names, never another word of them,
    or None where there is none. `take` gives those Daodan takes: `leading` where the tests are in it, None where it
    runs nothing of it."""
    taken = {node.start_byte for node, argv in take(script) if argv} if take else ()
    left = list(_apt_commands(script, taken))
    return list(dict.fromkeys(word for command in left for before, word in itertools.pairwise(command)
                              if _package_name(word) and word != "install" and not _valued(before))) if left else None


def _valued(word: str) -> bool:
    return word in VALUED or (word[:1] == "-" and word[-1] in VALUED_SHORT and not word[1:-1].strip(VALUELESS_SHORT))


def _apt_commands(script: str, taken=(), seen=None):
    """Each APT `install` a shell text runs, from APT's own word on, those that start at `taken` left out: whatever
    word runs it (`ELSEWHERE` aside), and in the text a shell is given (`bash -lc '…'`, `bash -c -e '…'`, `eval '…'`),
    each text once (`seen`), which ends, as a word is shorter than the text it is read from."""
    from daodan.core.premap import shell
    seen = set() if seen is None else seen
    for node, (_, words, _, _) in shell.command_sites(shell.masked(script)) or ():
        names = [posixpath.basename(word) for word in words]
        at = next((n for n, name in enumerate(names) if name in ("apt", "apt-get")), len(words))
        if node.start_byte in taken or ELSEWHERE & set(names[:at]):
            continue
        if "install" in words[at + 1:]:
            yield words[at:]
            continue
        given = False  # a shell reads the words from here on as its text
        for word in words:
            if word == "eval" or (word[:1] == "-" and word[1:].isalpha() and "c" in word):
                given = True
            elif given and word not in seen:
                seen.add(word)
                yield from _apt_commands(word, seen=seen)


def declared(step: dict):
    if step.get("packages"):
        yield ["apt-get", "install", *step["packages"]]
    if step.get("run"):
        for _, words in literal(step["run"]):
            yield words


def proposal(one: dict) -> dict | None:
    """A proposal is attached to a folder, never to the default list of a CI job."""
    cited = bool(one["cited"]) if "cited" in one else bool(one.get("declared_in"))
    place = one.get("declared_in") or ", ".join(one.get("rests_on") or ())
    return option(one["root"], one["argv"], place, assistant=True, cited=cited) if place else None


def invocation(argv):
    """Canonical spelling for checking a quote and running a selected installation in Kiri."""
    packages = requested(argv)
    return ["apt-get", "install", *packages] if packages else installer(argv)


def _programs(words: list[str]) -> list[list[str]]:
    """The command `words` may run, its program by its file's name (`/usr/bin/apt-get`), past the words that run it
    (`compose.programs`: `sudo -u root`, `env X=1`)."""
    from daodan.core.premap import compose
    return [[*map(posixpath.basename, words[start:start + 1]), *words[start + 1:]] for start in compose.programs(words)]


def _apt_install(command: list[str]) -> bool:
    """Whether a program and its arguments are APT's `install`, whatever its options and names."""
    return command[:1] in (["apt"], ["apt-get"]) and "install" in command[1:]


def installs(words: list[str]) -> bool:
    """Whether a simple command installs, in any form and not only those Daodan runs (`invocation`): APT's `install`
    or an installer of `installer`, as its program (`_programs`)."""
    return any(_apt_install(command) or installer(command) is not None for command in _programs(words))


def job_of(site: str) -> str:
    """A CI site without its step's or line's index (`<file>#jobs.<id>`, `<file>#<job>`, `<file>`): where the content
    of a job lives. Any other site is its own."""
    for marker in (".steps.", ".before_script.", ".script.", "#tasks.", "#packages"):
        if marker in site:
            return site.split(marker, 1)[0]
    return site


def content_identity(site: str, value) -> tuple[str, str]:
    """The identity of what a CI site holds, not of where it stands (C06.1): its file and job (`job_of`) and a digest
    of `value`, its words, whatever the order of an object's keys (a JSON file written sorted keeps it). A step that
    moves keeps it; one whose words change does not. What names an optional CI offer (`option`)."""
    return job_of(site), hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:20]


def _quoted(word: str) -> str:
    """`word` for a shell, its `*` left for the shell to expand where it names files (`requirements/*.txt`), as the
    CI's shell does. In a requirement (`django==4.*`, PEP 508, read by `packaging`) it is no glob."""
    try:
        Requirement(word)
    except InvalidRequirement:
        return "*".join(map(shlex.quote, word.split("*"))) if word else shlex.quote(word)
    return shlex.quote(word)


def option(root: str, argv: list[str], place: str, *, assistant=False, source="CI", cited=True) -> dict | None:
    """Bind the person's selection to the cited command, by its content (`content_identity`): a changed proposal
    requires a new selection, a moved one keeps it. `site` keeps the exact place it was read at."""
    words = invocation(argv)
    if not words or any(word in (";", "&&", "||", "|", "&", ">", ">>", "<") for word in words):
        return None
    return _offer(root, words, place, source, assistant, cited=cited)


def script_option(root: str, words: list[str], place: str, digest: str) -> dict:
    """A local script identified by the documentation reader. A changed file needs fresh consent."""
    offer = _offer(root, words, place, "README", False, digest)
    return {**offer, "prepares": [{"argv": words, "declared_in": place, "script_offer": offer["declared_in"]}]}


def _offer(root, words, place, source, assistant, *identity, cited=True):
    job, key = content_identity(place, [root, words, assistant, *identity])
    title = ("Proposta citata" if cited else "Proposta") if assistant else source
    step = {"declared_in": f"{job}#install-{key}", "site": place, "cwd": root,
            "name": f"{title} · {shlex.join(words)} · {place}", "optional": True,
            **({"cited": bool(cited)} if assistant else {})}
    if words[:2] == ["apt-get", "install"]:
        return {**step, "packages": words[2:]}
    return {**step, "run": " ".join(map(_quoted, words))}


def citation(step: dict) -> str:
    if not step.get("optional"):
        return step["declared_in"]
    return step.get("site") or step["declared_in"].rsplit("#install-", 1)[0]


def installations(steps, tests) -> tuple[list[dict], list[dict]]:
    """Keep ordered CI steps for execution. Report each installation with its suite's root and original site."""
    from daodan.core.premap import shell
    roots = {test["declared_in"]: test.get("root") or "." for test in tests
             if isinstance(test, dict) and test.get("declared_in")}
    found, owner, redundant, bound = {}, {}, set(), set()
    # Prefer the bound step to a standalone job inheriting the same setup (GitLab default.before_script), and of two
    # equal offers the one a start takes by itself (`project`).
    for step in sorted(steps, key=lambda s: (bool(s.get("optional")), not s.get("project"))):
        if step.get("cause") or step.get("test"):
            continue
        cwd = step.get("cwd") or "."
        root = roots.get(step.get("tests"), cwd)
        entries = step.get("prepares")
        if entries is None:
            entries = ({"argv": words, "declared_in": citation(step)} for words in declared(step))
        for entry in entries:
            # An offer stands in the folder its shell is in, a step in the one its shell starts in.
            identity = key(root, entry["argv"], shell.folder(step.get("run") or "", cwd) or cwd)
            if not step.get("optional"):
                bound.add((identity, step.get("tests")))
            elif (identity, step.get("tests")) in bound or identity in found and (
                    owner[identity] != step["declared_in"] and found[identity]["declared_in"] != entry["declared_in"]):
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


def lacked(top: str, names: list[str], place: str, tool: str, declared: dict) -> dict:
    """The facts of the packages the configure of `top` lacked (`configure_packages`), or that its build declares
    (`premap.cargo`), at the file `place` of its `tool`: an installation each start and each test the build has `declared`
    takes by itself (`needed`). Its name is its file's and folder's alone: Daodan makes the list, and a longer one asks the
    person nothing new."""
    words = ["apt-get", "install", *names]
    roots = dict.fromkeys((top, *(one["root"] for facet in ("starts", "tests") for one in declared.get(facet, ()))))
    steps, prepares = installations([{**option(root, words, place, source=tool), "needed": True,
                                      "declared_in": "#install-".join(content_identity(place, root))} for root in roots], [])
    prepares = [one for one in prepares if one["root"] == top]
    return {"ci_steps": steps, "prepares": prepares,
            "packages": packages([{**one, "optional": False} for one in prepares])}


def installed(result: dict) -> dict:
    """What a gap of a configure that still fails says of the packages Daodan installed for it."""
    return {"installed": result["packages"]} if result.get("packages") else {}


def packages(prepares: list[dict]) -> list[dict]:
    """A system package has the same source and scope as the installation that declares it."""
    return [{"ecosystem": "apt", "name": name, "root": one["root"], "declared_in": one["declared_in"],
             **({"optional": True} if one.get("optional") else {})}
            for one in prepares for name in requested(one["argv"]) or ()]


def key(root, words, cwd=None):
    """Match the same installation across inherited setup, standalone jobs and proposals. APT's needs no folder."""
    canonical = invocation(words)
    return root, root if requested(words) is not None else cwd or root, tuple(canonical if canonical else words)
