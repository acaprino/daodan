"""Source: how a Node package says its tests run, read from its `package.json`, never run.

The `test` script, the one `npm test` runs, and the runner it names: Jest (`jest`, `react-scripts test`), Vitest,
Mocha, Node's own (`node --test`), Bun's (`bun test`), Turborepo (`turbo run test`: the packages' own `test`
scripts, run by turbo), Playwright (`playwright test`); a script that names none of them is npm's to run (`npm`:
the runner is whatever it starts). A script of the package it runs (`npm run test:unit`, `yarn test:unit`,
`pnpm test:unit`) is read through. npm's placeholder (`echo "Error: no test specified" && exit 1`) declares nothing.

Each is a `tests` entry `{root, runner, declared_in, args}`, `args` empty: the command is `npm run` of the script
`declared_in` names, `npm test` for `test`. A package without the script states nothing: the dynamic step's gap,
never a guessed command.

A runner the package's other scripts start in a folder (a `cd` before it) where `test` starts none, as the
frontend's Jest at the root beside a `test` that runs the backend's (`cd backend && jest`), is declared by those
scripts: one entry, the script with the fewest arguments after the runner's name (those it passes to a script it
runs included) that does not watch (`_endless`). Where every one watches, they are a `tests_not_declared` gap
`{path, runner, scripts}`, and none runs. Arguments are not compared otherwise (`jest --selectProjects e2e` beside
a `test` that runs `jest` adds nothing), and a CI workflow is not read.
"""
from __future__ import annotations

import posixpath

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core.module_inventory import _join
from daodan.core.premap import npm_lock, shell

NAME, VERSION, RANK = "npm-tests", "daodan/premap/v9", "reader"
WATCH = {"jest": {"--watch", "--watchAll"}, "vitest": {"--watch", "-w", "--ui"}, "mocha": {"--watch", "-w"},
         "node:test": {"--watch", "--watch-path"}, "bun": {"--watch"}, "lerna": {"--watch"},
         "playwright": {"--ui", "--ui-host", "--ui-port", "--debug"}}
SUBCOMMANDS = {"react-scripts": "jest", "bun": "bun", "playwright": "playwright"}
WRAPPERS = {"cross-env", "env", "c8", "nyc", "npx", "bunx"}


def dispatched(words: list[str], scripts: dict) -> tuple[str | None, list[str]]:
    """The package script invoked by these shell words and its arguments, shared with the CI reader."""
    tool, rest = posixpath.basename(words[0]), words[1:]
    if tool not in ("npm", "pnpm", "yarn", "bun"):
        return None, []
    while rest and rest[0].startswith("-"):
        rest = rest[1:]
    if rest[:1] in (["run"], ["run-script"]):
        rest = rest[1:]
    elif tool != "bun" and rest and rest[0] in ("t", "tst", "test"):
        rest = ["test", *rest[1:]]
    elif tool not in ("yarn", "pnpm") or not rest or rest[0] not in scripts:
        return None, []
    if not rest:
        return None, []
    return rest[0], rest[2:] if rest[1:2] == ["--"] else rest[1:]


def _program(words: list[str]) -> list[str]:
    """The executable after a launcher, keeping shell arguments whole. Never search arbitrary command arguments."""
    while words and posixpath.basename(words[0]) in WRAPPERS:
        wrapper, words = posixpath.basename(words[0]), words[1:]
        if wrapper in ("cross-env", "env"):
            while words and "=" in words[0]:
                words = words[1:]
        elif wrapper in ("npx", "bunx"):
            while words and words[0] in ("--no", "--yes", "--no-install", "-y", "--"):
                words = words[1:]
    return words


def _runner(words: list[str]) -> tuple[str, int] | None:
    """The runner and the first word after its name or test subcommand."""
    program, tail = posixpath.basename(words[0]), words[1:]
    if program in ("jest", "vitest", "mocha"):
        return program, 1
    if program in SUBCOMMANDS and tail[:1] == ["test"]:
        return SUBCOMMANDS[program], 2
    if program == "node":
        for index, word in enumerate(tail, 1):
            if word == "--test":
                return "node:test", index + 1
            if word in ("--", "-e", "--eval", "-p", "--print"):
                break
            if not word.startswith("-"):
                if posixpath.basename(word) in ("jest", "vitest", "mocha"):
                    return posixpath.basename(word), index + 1
                break
    if program in ("turbo", "lerna") and "test" in tail:
        at = tail.index("test")
        if program == "turbo" or "run" in tail[:at]:
            return program, at + 2
    return None


def _endless(runner: str, words: list[str]) -> bool:
    """A runner's watch or interactive mode, or Node waiting for a debugger, on complete argv tokens. Only an explicit
    flag counts: the observer runs every script with `CI=true` (`dynamic/javascript.py`), where Vitest does not watch
    by default (its `watch` option is `!process.env.CI && process.stdin.isTTY`; `vitest watch` falls back to `vitest
    run`) and `react-scripts test` adds no `--watch` (its `scripts/test.js` does only without `CI`)."""
    flags = {word.partition("=")[0] for word in words if word.startswith("-") and not word.endswith("=false")}
    if flags & {"--inspect-brk", "--inspect-wait"} or flags & WATCH.get(runner, set()):
        return True
    return runner == "turbo" and words[1:2] == ["watch"]


def _runners(steps, scripts, depth=0):
    """The runners started in order, as (folder, runner, argv, argument count). Follow local script dispatches."""
    folder, found = ".", []
    for _, words in steps:
        if words[0] == "cd" and len(words) == 2:
            folder = posixpath.normpath(posixpath.join(folder, words[1]))
            continue
        argv = _program(words)
        if not argv:
            continue
        if hit := _runner(argv):
            runner, offset = hit
            found.append((folder, runner, argv, len(argv) - offset))
        elif depth < 3 and folder == ".":
            name, passed = dispatched(argv, scripts)
            if name != "test" and name in scripts:
                found.extend((where, runner, [*args, *passed], count + len(passed))
                             for where, runner, args, count in _runners(scripts[name], scripts, depth + 1))
    return found


def _starts(script: str, scripts: dict):
    """CI matches a step against the same runners as the package reader, which reports any parsing gaps."""
    parsed = {text: shell.package_script(text, "", []) or [] for text in [script, *scripts.values()]
              if isinstance(text, str)}
    return _runners(parsed[script], {key: parsed[text] for key, text in scripts.items() if isinstance(text, str)})


def _others(rel: str, root: str, scripts: dict, test: bool) -> tuple[list[dict], list[dict]]:
    """Test commands that the package's regular test script does not invoke."""
    declared = [(where, runner) for name in (("pretest", "test", "posttest") if test else ())
                for where, runner, _, _ in _runners(scripts.get(name, ()), scripts)]
    named: dict[tuple[str, str], dict[str, tuple[list[str], int]]] = {}
    for name, script in sorted(scripts.items()):
        if name not in ("pretest", "test", "posttest"):
            for where, runner, command, count in _runners(script, scripts):
                if (where, runner) not in declared:
                    named.setdefault((where, runner), {}).setdefault(name, (command, count))
    started = ", ".join(f"{runner} in {posixpath.normpath(posixpath.join(root, where))}"
                        for where, runner in dict.fromkeys(declared))
    why = (f"its `test` script does not (it starts {started})" if started else
           "its `test` script names no runner" if test else "the package declares no `test` script")
    tests, gaps = [], []
    for (where, runner), found in sorted(named.items()):
        plain = sorted((count, name) for name, (words, count) in found.items() if not _endless(runner, words))
        if plain:
            tests.append({"root": root, "runner": runner, "declared_in": f"{rel}#scripts.{plain[0][1]}", "args": []})
            continue
        where, names = posixpath.normpath(posixpath.join(root, where)), sorted(found)
        shown = ", ".join(names[:6]) + (f" and {len(names) - 6} more" if len(names) > 6 else "")
        gaps.append({"kind": "tests_not_declared", "path": rel, "runner": runner, "scripts": names,
                     "detail": f"{rel}: {shown} start{'s' if len(names) == 1 else ''} {runner} in {where} only in a "
                               f"watch mode or waiting for a debugger, a run that never ends, and {why}. "
                               "Declare a script that runs the suite once."})
    return tests, gaps


def run(context: FactContext) -> FactResult | None:
    tests, gaps = [], []
    for root, manifest in npm_lock.manifests(context).items():
        scripts = manifest.get("scripts")
        if not isinstance(scripts, dict):
            continue
        rel = _join(root, "package.json")
        parsed = {name: steps for name, script in scripts.items() if isinstance(script, str) and script.strip()
                  if (steps := shell.package_script(script, f"{rel}#scripts.{name}", gaps)) is not None}
        script = parsed.get("test") or []
        commands = [words for _, words in script]
        if commands in ([["test"]], [["echo", "Error: no test specified"], ["exit", "1"]]):
            gaps.append({"kind": "test_script_placeholder", "path": f"{rel}#scripts.test",
                         "detail": f"{rel}: the test script runs no suite. Set scripts.test to the suite command."})
            script = []
        if script:
            started = _runners(script, parsed)
            tests.append({"root": root, "runner": started[0][1] if started else "npm",
                          "declared_in": f"{rel}#scripts.test", "args": []})
        others, unrun = _others(rel, root, parsed, bool(script))
        tests.extend(others)
        gaps.extend(unrun)
    if not tests and not gaps:
        return None
    return {"facts": {"tests": sorted(tests, key=lambda test: test["root"])} if tests else {}, "gaps": gaps}
