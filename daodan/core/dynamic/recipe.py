"""The start recipe: what each selected start needs, said before anything is built or run, and the record that keeps
the prediction beside the outcome (docs/specs/module-preparation-and-start.md, «The start recipe»).

`Needs` gathers what each start gets beside its command, once: `app.plan` gives it to the run and `recipes` describes
it.
`app.explore` writes the prediction (`predict`) before it looks for a kept result and the outcome (`ended`) when the run
returns. The prediction decides nothing: neither it nor its reasons enter `planned`, the key of the kept result or a
command, and a failure to describe or to write is logged and changes no run.

The record holds names, sources and gap kinds: never a value, an argument, a gap's text or the project's output.

Memory and CPU: no process is started here.
"""
from __future__ import annotations

import json
import logging
import posixpath
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from daodan.core.container import LOGIN_PASSWORD, LOGIN_USER
from daodan.core.paths import inside

logger = logging.getLogger(__name__)

# shortcut: the file is never cut; rotate it when a project's record grows past what `benchmarks/start-recipe` reads
FILE = "attempts.jsonl"

READY, TO_VERIFY, INCOMPLETE = "ready", "to_verify", "incomplete"
# What is uncertain, and the observation that settles it. A reason with no observation does not enter.
SETTLED_BY = {
    "image_port": "built_image_ports",
    "process_port": "process_listener",
    "served_address": "listener_exit_or_live_process",
    "variable_sources_disagree": "start_without_it",
    "variable_not_selected": "start_without_it",
    "variable_not_delivered": "start_without_it",
    "deployment_file_missing": "start_without_it",
    "deployment_config_missing": "start_without_it",
    "companion_unresolved": "start_without_it",
}
LOGIN = (LOGIN_USER, LOGIN_PASSWORD)  # what the person gives the exploration to pass a login: no variable of the program
# The gaps of what runs beside a start, without its services', which `_service_gaps` gives.
COMPANIONS = ("ci_step_not_run", "chosen_step_gone", "manifest_unreadable")
# The gaps of a module's tests: a test stops no start (`module_runtime.voices`).
TESTS = ("module_test_failed", "module_test_unresolved", "no_tests", "module_tests_need_image_runner",
         "module_verification_incomplete")
# Where a start stopped, by the kind of its gap. What is not here stopped at its launch, as every image whose container
# did not become ready: the run gives one kind to a program that ended and to a port that never opened.
STOPPED_AT = {
    "module_environment_failed": "preparation",
    "build_failed": "build", "image_build_failed": "build", "image_port_missing": "build",
    "not_ready": "readiness", "port_not_declared": "readiness",
}
# Whether the program was launched, where the stopping point says it.
LAUNCHED = {"plan": False, "preparation": False, "build": False, "readiness": True, "verification": True}


@dataclass
class Attempt:
    """One start in one run: the row as predicted, its entry of the plan (None where the plan refused it) and the
    texts by which the run says it stopped for a reason already in the recipe, each with that reason and where the run
    stops for it (`halts`, never written)."""
    row: dict
    one: dict | None = None
    halts: dict[str, tuple[str, str]] = field(default_factory=dict)


class Needs:
    """What the starts of one analysis get beside their commands: services, variables, files and CI steps, each source
    read once. `app.plan` gives it to the run (`together`) and `recipes` describes it (`of`), so the prediction says
    what the run gets. The runner gathers nothing: it adds what only the work shows, as the port of a built image."""

    def __init__(self, record: dict, project: Path | str | None = None, choices: list[dict] | None = None,
                 held: dict | None = None):
        self.record, self.project, self.choices = record, project, choices
        # What was read of the project, `held` what the caller already has: `tracked`, `user_values`, `start_files`,
        # `carried` and the `examples` already checked (`dynamic.example_store`), without which they are checked now.
        self._held = {} if held is None else held
        self._bundles: dict[str, dict] = {}

    def _read(self, what: str, read: Callable[[Path], dict]) -> dict:
        if what not in self._held:
            self._held[what] = read(Path(self.project).resolve()) if self.project is not None else {}
        return self._held[what]

    @property
    def tracked(self) -> dict:
        from daodan.core import container, dynamic
        try:
            return self._read("tracked", dynamic.tracked_environment)
        except (container.Gap, OSError):
            return {}

    @property
    def _values(self) -> dict:
        from daodan.core import commands
        return self._read("user_values", lambda project: commands.env_values(str(project)))

    def carries(self, path: str) -> bool:
        """Whether the run's copy of the project has the file (`container.carried`). A plain file Git tracks is in it:
        the project is walked, once, only for another."""
        from daodan.core import container
        mode, _ = self.tracked.get(path, (container.LINK, ""))
        file = Path(self.project) / path
        if mode != container.LINK and file.is_file() and not file.is_symlink():
            return True
        return path in self._read("carried", lambda project: {name: mode for name, _, mode in container.carried(project)[1]})

    def values(self, folder: str) -> dict[str, str]:
        """What the person wrote for the start of `folder`, by name. The plan and the record take only the names."""
        from daodan.core import commands
        return self._values.get(commands.env_slot_key("starts", folder)) or {}

    def files(self, one: dict) -> list[tuple[str, bool]]:
        """The paths, of those the manifests of this start name, for which the person supplied a file, each with whether
        it takes a Secret's place. No other path is ever delivered."""
        from daodan.core import commands, dynamic
        from daodan.core.dynamic import deployment
        kept = self._read("start_files", lambda project: commands.start_files(str(project)))
        saved = kept.get(commands.env_slot_key("starts", dynamic.slot(one)[0])) or {}
        named = deployment.manual(self.record, one) if saved else {"files": ()}
        return [(path, path not in named["config_files"]) for path in named["files"] if path in saved]

    def choice(self, folder: str) -> dict | None:
        from daodan.core import dynamic
        return dynamic._slot_choice(self.choices, "starts", folder)

    def services(self, folder: str) -> dict:
        from daodan.core import dynamic
        return dynamic.service_plans(self.record, [folder])[folder]

    def variables(self, folder: str) -> dict:
        """The names found for the start of `folder`, with every source of each (`dynamic.variables_of`)."""
        from daodan.core import dynamic
        if folder not in self._bundles:
            self._bundles[folder] = dynamic.variables_of(
                self.record, self.project, "starts", folder, choice=self.choice(folder),
                user_values=self.values(folder), tracked=self.tracked,
                cached_examples=self._held.get("examples"))
        return self._bundles[folder]

    def deployed(self, one: dict) -> dict:
        """`one` with the values chosen from its Kubernetes manifests, for an image: they are its container's alone, as
        those of its Compose file, and never reach the container in which Daodan's tools run. A process gets them in `of`."""
        from daodan.core import dynamic
        if not one.get("image") or not self.record.get("workload_containers"):
            return one
        folder = dynamic.slot(one)[0]
        chosen = dynamic.resolve_env(self.variables(folder), self.record, self.values(folder)).get("deployed_env")
        return {**one, "image": {**one["image"], "env": {**(one["image"].get("env") or {}), **chosen}}} if chosen else one

    def of(self, one: dict) -> dict:
        """What one start gets: `{services, env, steps, paths, gaps, dotenv_env, file_env, user_vars, user_files}`, or
        `unavailable` with the reason it cannot get its private settings."""
        from daodan.core import dynamic
        record, folder = self.record, dynamic.slot(one)[0]
        restricted = [c for c in self.choices or () if dynamic.slot(c)[0] == folder and dynamic.private_choice(c)]
        checks = {(dynamic.slot(suite), suite["path"]) for suite in one.get("verify") or ()}
        blocked = next((c for c in restricted if c.get("kind") == "tests" and c.get("source")
                        and (dynamic.slot(c), c.get("declared_in") or folder) in checks), None)
        if blocked:
            return {"gaps": [], "unavailable": f"{blocked['root']}: pre-start verification cannot isolate private "
                    f"settings for {blocked.get('declared_in') or blocked['runner']}",
                    "remedy": "run the selected suite separately and start without shared verification"}
        ran = {item.get("tests") for item in record.get("ci_steps") or ()}
        declared, stepped = self.services(folder), dynamic.ci_steps(
            record, [test for test in record.get("tests") or () if test.get("declared_in") in ran
                     and posixpath.normpath(test.get("root") or ".") == folder])
        found = {"services": declared["services"], "env": declared["env"], "steps": stepped["steps"],
                 "paths": declared["paths"], "gaps": [*declared["gaps"], *stepped["gaps"]]}
        if self.project is None and self.choices is None:
            return found
        choice, private = self.choice(folder), [c for c in restricted if c.get("kind") == "starts"]
        if private and (len(private) != 1 or choice != private[0] or not dynamic._same(
                choice, {**one, "root": folder, "kind": "starts", "source": dynamic.source(one)})):
            return {"gaps": [],
                    "unavailable": f"{folder}: the start no longer matches the private environment selection"}
        bundle = self.variables(folder)
        resolved = dynamic.resolve_env(bundle, record, self.values(folder))
        steps, explicit = list(resolved["steps"]), bool(choice) and "ci_steps" in choice
        if not explicit and one.get("verify") and self.choices:
            # A selected suite may require an extra installation before verification in the same container.
            paths = {suite["path"] for suite in one["verify"]}
            selected = {path for c in self.choices if c.get("kind") == "tests" and c.get("source")
                        and c.get("root") == folder and c.get("declared_in") in paths
                        for path in c.get("ci_steps") or ()}
            roots = dynamic._test_roots(record)
            steps += [dynamic._runnable_step(step) for step in record.get("ci_steps") or ()
                      if step.get("optional") and dynamic.offers_step(step, folder, roots)
                      and step["declared_in"] in selected]
        steps = [step for number, step in enumerate(steps) if step not in steps[:number]]
        needed = dynamic.needed_steps(record)
        if not explicit and all(step in needed for step in steps):
            steps += stepped["steps"]  # the packages a configure lacked take the place of no step of the CI
        if one.get("image"):  # its own system: those packages are for Daodan's image
            steps = [step for step in steps if step not in needed]
        # A login the vault does not give stops no start: the app is explored as a visitor (`start_dialogue`).
        written = [(folder, name) for name in sorted(resolved["secret_env"])
                   if name not in LOGIN or name in self.values(folder)]
        return {
            **found, "env": {**resolved["env"], **({} if one.get("image") else resolved.get("deployed_env") or {})}, "steps": steps,
            "gaps": [*found["gaps"], *(gap for gap in bundle.get("gaps", ()) if gap not in stepped["gaps"])],
            "dotenv_env": resolved["dotenv_env"],
            **({"file_env": resolved["file_env"]} if resolved.get("file_env") else {}),
            **({"user_vars": written} if written else {}),
            **({"user_files": [(folder, path, private) for path, private in supplied]} if (supplied := self.files(one)) else {}),
        }

    def together(self, apps: list[dict]) -> dict:
        """What the run of `apps` gets: one setting where all have the same, else one each (`per_app`)."""
        from daodan.core import dynamic
        if not apps:
            return {"services": [], "env": {}, "steps": [], "paths": {}, "gaps": []}
        each = [self.of(one) for one in apps]
        if len(each) == 1:
            return each[0]
        gaps = [gap for config in each for gap in config.pop("gaps")]
        # A shell subscope cannot isolate a file or revoke access from a background process.
        folders = {dynamic.slot(one)[0] for one in apps}
        private = any("unavailable" in config or "user_files" in config for config in each) or any(
            c.get("kind") == "starts" and dynamic.slot(c)[0] in folders and dynamic.private_choice(c)
            for c in self.choices or ())
        if private or any(config != each[0] for config in each):
            return {"per_app": each, "gaps": gaps}
        return {**each[0], "gaps": gaps}


def recipes(record: dict, planned: dict, project: Path | str | None = None, picked: list[dict] | None = None,
            choices: list[dict] | None = None, needs: Needs | None = None) -> list[Attempt]:
    """A recipe per selected start, those the plan refused included, with its state and every reason for it. `needs` is
    what the plan gathered."""
    from daodan.core import container, dynamic
    from daodan.core.dynamic import app, deployment, runner

    starts = app.chosen(record) if picked is None else app._picked(record, picked)
    going = {one["root"]: one for one in planned["apps"]}
    needs = needs or Needs(record, project, choices)
    of_tests = {f"ci:{step['declared_in']}" for step in record.get("ci_steps") or () if step.get("test")}
    found = []
    for root, entry in sorted(starts.items()):
        folder, one = dynamic.slot(entry)[0], going.get(root)
        if one is None and picked is None and choices is None and folder in planned.get("no_ui", ()):
            continue  # an exploration alone asks only for the starts with an interface
        reasons = [] if one else [{"kind": _refusal(entry, planned, record), "state": INCOMPLETE}]
        start = one or entry
        beside, facts = needs.of(start), needs.services(folder)["facts"]
        halts = {}
        if beside.get("unavailable"):
            reasons.append({"kind": "private_settings_unavailable", "state": INCOMPLETE})
            halts[beside["unavailable"]] = ("private_settings_unavailable", "plan")
        for _, name in beside.get("user_vars") or ():
            if name not in needs.values(folder):
                reasons.append({"kind": "value_missing", "state": INCOMPLETE, "about": name})
                halts[runner.missing_value(folder, name)] = ("value_missing", "preparation")
        for text, about in _undeliverable(start, beside, needs) if one else ():
            reasons.append({"kind": "private_settings_unavailable", "state": INCOMPLETE, "about": about})
            halts[text] = ("private_settings_unavailable", "preparation")
        if one and any(container.remote_context(path) or container.outside(posixpath.normpath(path.replace("\\", "/")))
                       for path in _build_paths(start)):
            reasons.append({"kind": "image_outside_project", "state": INCOMPLETE})
        # A desktop start, or an Electron/Tauri pilot, succeeds with its window (under `explore.cjs` or `app.cjs`).
        window = bool(one) and runner.by_window(one)
        if one and not one.get("port") and not window:
            reasons.append(_doubt("image_port" if one.get("image") else "process_port" if _served(one)
                                  else "served_address", "port"))
        choice = needs.choice(folder) or {}
        variables, doubts = _variables(start, needs.variables(folder), choice, of_tests, facts, beside)
        reasons += doubts
        # what the project's manifests put beside the program and the run does not
        left, supplied = deployment.manual(record, start), [path for _, path, _ in beside.get("user_files") or ()]
        reasons += [*(_doubt("deployment_file_missing", path) for path in left["files"] if path not in supplied),
                    *(_doubt("deployment_config_missing", name) for name in left["unread"])]
        reasons += [_doubt("companion_unresolved", "ci_steps" if gap["kind"] == "chosen_step_gone"  # its path is the saved text
                           else gap.get("path") or gap.get("name"), gap=gap["kind"])
                    for gap in (*_service_gaps(start, facts),
                                *(gap for gap in beside["gaps"] if gap["kind"] in COMPANIONS))]
        states = {reason["state"] for reason in reasons}
        found.append(Attempt({
            "root": _place(folder), "declared_in": entry.get("declared_in"), "source": dynamic.source(entry),
            "state": INCOMPLETE if INCOMPLETE in states else TO_VERIFY if states else READY, "reasons": reasons,
            "recipe": {
                "command": _command(start),
                "port": start.get("port"),
                **({"port_declared_in": start["port_declared_in"]} if start.get("port_declared_in") else {}),
                "variables": variables,
                "files": [*_files(start, variables, choice), *({"path": path, "source": dynamic.USER_ENV} for path in supplied)],
                "services": _services(start, beside),
                "success": _success(one, window) if one else None,
            },
        }, one, halts))
    return found


def _doubt(kind: str, about: str | None, **more) -> dict:
    return {"kind": kind, "state": TO_VERIFY, "about": about, "settled_by": SETTLED_BY[kind], **more}


def _refusal(entry: dict, planned: dict, record: dict) -> str:
    """The gap by which the plan left the start out: a runner's names the declaration of the start or of its build, a
    missing build's the start's manifest, a deferred surface's its folder. A build nobody declares can leave no gap."""
    from daodan.core.dynamic import app, slot
    folder = slot(entry)[0]
    commands = {(one.get("declared_in"), one.get("runner")) for one in (entry, *(
        build for build in record.get("builds") or () if entry["needs_build"] and slot(build)[0] == folder))}
    for gap in planned["gaps"]:
        if gap["kind"] == "start_runner_not_supported" and (gap.get("path"), gap.get("runner")) in commands:
            return gap["kind"]
    for gap in planned["gaps"]:
        if gap["kind"].startswith(app.DEFERRED) and gap.get("root") is not None and slot(gap)[0] == folder:
            return gap["kind"]
    return "build_command_missing" if entry["needs_build"] else "not_planned"


def _served(one: dict) -> bool:
    """Whether the start must serve an address: the rule of `runner.outcome`, before the run finds one."""
    return bool(one.get("requires_http") or one.get("port") or one.get("image") or one.get("surface") == "webview")


def _success(one: dict, window: bool) -> str:
    """What the run asks of the start before it calls it started (`runner.outcome`, `app.cjs`)."""
    if window:
        return "window"
    if not _served(one):
        return "listener_exit_or_live_process"
    return "http_answer" if one.get("surface") == "web" and "verify" in one else "port_open"


def _place(path: str | None) -> str | None:
    """A path of the project. A build context can be a folder of the computer, or an address with its credentials that
    Compose's reader keeps as a path: no file of the project has a colon where Daodan runs on Windows too."""
    from daodan.core import container
    return path if not path else "remote" if ":" in path else "outside" if container.outside(path) else path


def _build_paths(start: dict) -> list[str]:
    image = start.get("image") or {}
    return [str(image[key]) for key in ("dockerfile", "context") if image.get(key)]


def _private_image(start: dict, beside: dict) -> bool:
    """Whether an image runs with settings of its own: only then do the environment files the person chose reach it,
    below its own values (`private` in `runner.run_processes`)."""
    from daodan import secrets
    return bool(start.get("image")) and bool(beside.get("file_env") or beside.get("user_vars") or beside.get("user_files") or any(
        not secrets.is_env_example(path) for _, path in beside.get("dotenv_env") or ()))


def _undeliverable(start: dict, beside: dict, needs: Needs) -> list[tuple[str, str | None]]:
    """The private settings the run cannot give the start, `(how the run says it, what it is about)`: a chosen file its
    copy of the project does not carry, an image beside the CI's steps, a chosen file that the image does not mount."""
    from daodan.core import container
    from daodan.core.dynamic import runner
    files, named, found = beside.get("file_env") or {}, [pair for pair in beside.get("dotenv_env") or ()
                                                         if pair[0] != "*"], []
    if needs.project is not None:
        try:
            found = [(container.no_variable(path, name), name) for name, path in named if not needs.carries(path)]
            found += [(container.no_selection(path), path) for path in files if not needs.carries(path)]
        except (container.Gap, OSError):  # the run says it by itself
            return []
    if _private_image(start, beside):
        service = "daodan-app-0"  # a private run has one start (`runner.image_service`)
        if beside.get("steps"):
            found.append((container.not_isolated(service), None))
        mounted = [source for source, _ in runner.bound_files(start["image"])]
        found += [(runner.image_stopped(start, container.no_mount(service, path)), path) for path in files
                  if not any(inside(path, source) for source in mounted)]
    return found


def _command(start: dict) -> dict:
    """What starts, without its arguments and its first word: a person can type a secret there that no detector knows.
    `family` is the technology that prepares the command, one of `runner.FAMILIES`."""
    image = start.get("image") or {}
    return {key: value for key, value in {
        "mode": start.get("mode"), "family": start.get("family"),
        "dockerfile": _place(image.get("dockerfile")), "context": _place(image.get("context")),
        "target": image.get("target")}.items() if value}


def _variables(start: dict, bundle: dict, choice: dict, of_tests: set[str], facts: list[dict],
               beside: dict) -> tuple[list[dict], list[dict]]:
    """The names the start gets, each with its source, and a doubt for each name it may need and does not get: one a
    source of its folder gives and nothing selects, one the person chose from a source that is gone, one the CI computes,
    one an image does not receive, one the manifests give and Daodan leaves to the person (`manual`). A name the person
    left out, or that a file they chose carries, is no doubt.
    `has_value` is None where only the container reads the file."""
    from daodan.core.dynamic import _given, deployment
    image, asked = start.get("image") or {}, choice.get("env") or {}
    found = {name: {"name": name, "source": start["declared_in"], "has_value": bool(value)}
             for name, value in (image.get("env") or {}).items()}
    found.update({name: {"name": name, "source": f"dotenv:{path}", "has_value": None}
                  for name, path in (image.get("dotenv") or {}).items()})
    settled = {*found, *(name for name, source in asked.items() if source is None),
               *(name for names in (choice.get("file_env") or {}).values() for name in names)}
    delivered = not image or _private_image(start, beside)
    doubts = {}
    for item in bundle["items"]:
        name, chosen = item["name"], item["chosen"]
        option = next((one for one in item["options"] if one["id"] == chosen), None)
        if option:
            of_file = option["kind"] in ("example", "dotenv")
            if of_file and image and name in found:
                continue
            if of_file and not delivered:
                doubts[name] = "variable_not_delivered"
                continue
            value = option["value"]
            found[name] = {"name": name, "source": f"dotenv:{_place(option['source'])}"
                           if option["kind"] == "dotenv" else chosen,
                           "has_value": option.get("has_value", None if value is None else bool(value))}
        elif name not in settled:
            near = [one for one in item["options"] if not one["other_folder"] and one["id"] not in of_tests]
            if near or asked.get(name) or item.get("manual"):
                said = {one["value"] for one in near if one["kind"] in ("ci", deployment.KIND)}
                doubts[name] = "variable_sources_disagree" if len(said) > 1 else "variable_not_selected"
    computed = {name for fact in facts for name, value in (fact.get("job_env") or {}).items()
                if name in (fact.get("computed") or ()) or _given(value) is None}
    for name in {*computed, *(name for name, source in asked.items() if source)} - settled - found.keys():
        doubts.setdefault(name, "variable_not_selected")
    found.update({name: {"name": name, "source": None, "has_value": False} for name in doubts})
    manual = {item["name"]: item["manual"] for item in bundle["items"] if item.get("manual")}

    def gap(name: str) -> dict:
        if doubts[name] != "variable_not_selected" or not (asked.get(name) or name in manual):
            return {}
        return {"gap": "chosen_source_gone" if asked.get(name) else f"manual_{manual[name]}"}

    return ([found[name] for name in sorted(found)], [_doubt(doubts[name], name, **gap(name)) for name in sorted(doubts)])


def _service_gaps(start: dict, facts: list[dict]) -> list[dict]:
    """The services that do not run as declared: the CI's of the folder and those of an image's Compose file. What the
    CI's jobs give their steps is left out: `_variables` says it name by name."""
    from daodan.core.dynamic import services
    ci = services({"services": [{key: value for key, value in fact.items() if key != "job_env"} for fact in facts]})
    siblings = (start.get("image") or {}).get("services") or []
    own, paths = services({"services": siblings}), {one["name"]: one["declared_in"] for one in siblings}
    held = {one["name"]: one for one in ci["services"]}  # of two with one name the CI's runs (`runner.merge_services`)
    replaced = [{"kind": "service_unavailable", "path": paths[one["name"]]} for one in own["services"]
                if any(held.get(one["name"], one)[key] != one[key] for key in ("image", "env", "command"))]
    return [*ci["gaps"], *own["gaps"], *replaced]


def _files(start: dict, variables: list[dict], choice: dict) -> list[dict]:
    """The project's files the start gets, each with what asks for it."""
    from daodan.core.dynamic import runner
    found = {path: start["declared_in"] for path, _ in runner.bound_files(start.get("image") or {})}
    for one in variables:
        kind, _, path = (one["source"] or "").partition(":")
        if kind in ("example", "dotenv"):
            found.setdefault(path, "variables")
    found.update(dict.fromkeys(choice.get("file_env") or (), "choice"))
    return [{"path": path, "source": source} for path, source in sorted(found.items())]


def _services(start: dict, beside: dict) -> list[dict]:
    paths = beside.get("paths") or {}
    found = {one["name"]: paths.get(one["name"]) for one in beside.get("services") or ()}
    for one in (start.get("image") or {}).get("services") or ():
        found.setdefault(one["name"], one.get("declared_in"))
    return [{"name": name, "source": source} for name, source in sorted(found.items())]


def _as_approved(one: dict, saved: dict) -> dict:
    """The choice that approves a start in place of the one `saved` in its folder: the same settings, and the port only
    if it was given for this start (`dynamic.given_port`)."""
    from daodan.core import dynamic
    return {**{key: value for key, value in saved.items() if key != "port" or dynamic.given_port(one, [saved])},
            **{key: one.get(key) for key in ("kind", "root", "source", "declared_in", "argv")}}


def foreseen(record: dict, alternatives: list[dict], choices: list[dict] | None, units: list[dict] = (),
             ui_record: dict | None = None, project: Path | str | None = None, held: dict | None = None) -> dict[int, dict]:
    """What the recipe says of each start the person can approve, before anything runs: `{state, reasons}` by the `id`
    of its alternative. Each is described as if it were the one approved in its folder, with the settings saved
    there; `held` is what the caller already read of the project (`Needs`). Empty where it cannot be described: the list
    of the commands does not depend on it."""
    from daodan.core import dynamic
    from daodan.core.dynamic import app
    folders: dict[str, list[dict]] = {}
    for one in alternatives:
        folders.setdefault(one["root"], []).append(one)
    others, found = [one for one in choices or () if one.get("kind") != "starts"], {}
    # Of the suites that run before a start, only these change what it lacks (`Needs.of`): planning a suite reads the project.
    checks = [one for one in others if dynamic.private_choice(one) or one.get("ci_steps")]
    held = {**(held or {})}
    try:
        for turn in range(max(map(len, folders.values()), default=0)):  # one plan holds one start a folder
            picked = [ones[turn] for ones in folders.values() if turn < len(ones)]
            asked = [_as_approved(one, dynamic._slot_choice(choices, "starts", one["root"]) or {}) for one in picked]
            needs = Needs(record, project, [*asked, *others], held)
            planned = app.plan(record, explore=True, units=units, picked=picked, project=project, choices=needs.choices,
                               ui_record=ui_record, verify=True, checks=checks, needs=needs)
            rows = {(attempt.row["root"], attempt.row["declared_in"]): attempt.row
                    for attempt in recipes(record, planned, project, picked, needs.choices, needs)}
            for one in picked:
                if row := rows.get((_place(one["root"]), one["declared_in"])):
                    found[id(one)] = {"state": row["state"], "reasons": row["reasons"]}
    except Exception as error:  # noqa: BLE001 - as in `predict`
        logger.warning("the starts were not described before their approval (%s)", type(error).__name__)
        return {}
    return found


def _write(folder: Path, rows: list[dict]) -> None:
    if not rows:
        return
    folder.mkdir(parents=True, exist_ok=True)
    at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    with (folder / FILE).open("a", encoding="utf-8", newline="\n") as out:
        out.write("".join(json.dumps({**row, "at": at}, sort_keys=True) + "\n" for row in rows))


def read(folder: Path | str) -> list[dict]:
    """The rows of the record in `folder`, none where nothing was written."""
    file = Path(folder) / FILE
    return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()] if file.is_file() else []


def predict(folder: Path | str, record: dict, planned: dict, project: Path | str | None = None,
            picked: list[dict] | None = None, choices: list[dict] | None = None,
            snapshot: str | None = None, needs: Needs | None = None) -> list[Attempt]:
    """Write a `predicted` row per selected start. The attempts are `ended`'s, none where they could not be written."""
    try:
        run, found = uuid.uuid4().hex, recipes(record, planned, project, picked, choices, needs)
        for attempt in found:
            attempt.row = {"event": "predicted", "attempt": uuid.uuid4().hex, "run": run, "snapshot": snapshot,
                           **attempt.row}
        _write(Path(folder), [attempt.row for attempt in found])
        return found
    except Exception as error:  # noqa: BLE001 - a description never stops or changes the run it describes
        logger.warning("the start recipes were not recorded (%s)", type(error).__name__)
        return []


def recorded(folder: Path | str, attempts: list[Attempt], planned: dict, run: Callable[[], dict]) -> dict:
    """What `run` returns, with the outcomes written: a run that raises ends its attempts too, an interruption does not."""
    try:
        seen = run()
    except Exception:
        ended(folder, attempts, planned, {"state": "failed", "apps": [], "gaps": [{"kind": "explore_failed"}]})
        raise
    ended(folder, attempts, planned, seen)
    return seen


def ended(folder: Path | str, attempts: list[Attempt], planned: dict, seen: dict) -> None:
    """Write an `ended` row per attempt, from what the run returned. An attempt without one was interrupted."""
    try:
        _write(Path(folder), [
            {"event": "ended", "attempt": attempt.row["attempt"], "reused": bool(seen.get("reused")),
             "environment": _environment(planned, seen), **_ending(attempt, planned, seen)} for attempt in attempts])
    except Exception as error:  # noqa: BLE001 - as in `predict`
        logger.warning("the outcomes of the starts were not recorded (%s)", type(error).__name__)


def gone(folder: Path | str, choice: dict) -> None:
    """A start the person chose that this analysis no longer offers: refused before any plan holds it. Its saved
    declaration is left out: nothing in the analysis confirms that text."""
    row = {"attempt": uuid.uuid4().hex, "run": uuid.uuid4().hex}
    try:
        _write(Path(folder), [
            {**row, "event": "predicted", "root": _place(choice["root"]), "declared_in": None,
             "source": choice.get("source"), "state": INCOMPLETE, "recipe": None, "snapshot": None,
             "reasons": [{"kind": "chosen_command_gone", "state": INCOMPLETE}]},
            {"event": "ended", "attempt": row["attempt"], "reused": False, "environment": [],
             **_stopped("not_started", "plan", ["chosen_command_gone"])}])
    except Exception as error:  # noqa: BLE001 - as in `predict`
        logger.warning("a start no longer offered was not recorded (%s)", type(error).__name__)


def _stopped(state: str, at: str | None, causes: list[str], launched: bool | None = None) -> dict:
    return {"state": state, "stopped_at": at, "causes": causes, "launched": LAUNCHED.get(at, launched)}


def _own(planned: dict, seen: dict) -> list[dict]:
    """The gaps the run said, without the plan's."""
    return [gap for gap in seen.get("gaps") or () if gap not in planned["gaps"]]


def _environment(planned: dict, seen: dict) -> list[str]:
    """The kinds of the run's gaps that another try can clear: a host, a service, memory (`execution_cache`)."""
    from daodan.core.dynamic import execution_cache
    return sorted({gap["kind"] for gap in _own(planned, seen) if gap["kind"] in execution_cache.RETRIED})


def _ending(attempt: Attempt, planned: dict, seen: dict) -> dict:
    """How one start ended: the state the run returned, where the start stopped (None where the run does not say), the
    kinds of its causes and whether the program was launched (None where the run does not say)."""
    from daodan.core.dynamic import module_runtime, runner
    one, own = attempt.one, _own(planned, seen)
    if one is None:
        return _stopped("not_started", "plan", [attempt.row["reasons"][0]["kind"]])
    entry = next((app for app in seen.get("apps") or () if app.get("root") == one["root"]), None)
    said = {seen.get("cause"), *(gap.get("detail") for gap in own)}
    halted = [why for text, why in attempt.halts.items() if said & {text, runner.stopped_whole(one["root"], text)}]
    if halted:
        return _stopped("not_started", halted[0][1], [kind for kind, _ in halted])
    if entry is None:  # the whole run stopped: its gaps are not about this start
        return _stopped(seen["state"], None, sorted({gap["kind"] for gap in own}))
    if any(gap["kind"] == "app_not_started" and (gap.get("detail") or "").startswith(runner.stopped_whole(one["root"]))
           for gap in own):
        return _stopped(entry["state"], None, ["app_not_started"])
    named = _named(one, planned, own)
    voices = [(voice["voice"].partition(":")[0], voice["gap"]) for voice in entry.get("voices") or () if voice.get("gap")]
    if entry["state"] == "not_verified":
        return _stopped("not_verified", "verification", [kind for voice, kind in voices if voice == "test"]
                        or [kind for kind in named if kind in TESTS])
    if entry["state"] in module_runtime.STARTED:
        return _stopped(entry["state"], None, [], True)
    # a typed test has the declaration of a typed start, so the start's voice can hold the test's gap
    shared = any(test["path"] == one["declared_in"] for test in one.get("verify") or ())
    of_tests = {*TESTS, *(kind for voice, kind in voices if shared and voice == "test")}
    causes = ([(voice, kind) for voice, kind in voices if voice != "test" and (voice, kind in of_tests) != ("start", True)]
              or [("", kind) for kind in named if kind not in of_tests]
              or [("", kind) for kind in named if kind not in TESTS])
    voice, kind = causes[0] if causes else ("", None)
    if kind is None or (kind == "memory_limit_reached" and not voice):  # without a voice, of which step nobody says
        return _stopped(entry["state"], None, [kind for _, kind in causes])
    launched = (True if entry.get("exit") is not None or (voice, kind) == ("start", "memory_limit_reached")
                else False if kind == "app_port_in_use" else None)
    return _stopped(entry["state"], "build" if voice == "build" else STOPPED_AT.get(kind, "launch"),
                    [kind for _, kind in causes], launched)


def _named(one: dict, planned: dict, own: list[dict]) -> list[str]:
    """The kinds of the gaps that name the start's declaration, else its Dockerfile, which `image_build_failed` names.
    A path that several starts have, as the declaration of those a person types, names none: the gap can be of another."""
    def paths(start: dict) -> tuple:
        return start["declared_in"], (start.get("image") or {}).get("dockerfile")

    for path in paths(one):
        if path is None or sum(path in paths(other) for other in planned["apps"]) > 1:
            continue
        if kinds := [gap["kind"] for gap in own if gap.get("path") == path]:
            return list(dict.fromkeys(kinds))
    return []
