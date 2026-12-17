"""Internal calls to the nine analysis services, in Python or as JSON messages.

The trusted caller binds the checkout, destination and plan. A model can return
the current request. It cannot change the plan, name files, supply code, or
publish results. Real records stay with the owners in pipeline.REGISTRY.
"""
from __future__ import annotations

import argparse
import json
from contextlib import ExitStack
from copy import deepcopy
from pathlib import Path
from secrets import token_hex
from threading import Lock

from daodan.core import pipeline
from daodan.core.pipeline.contracts import VERSION, Registry, Step, validate


def contracts(registry: Registry = pipeline.REGISTRY) -> dict:
    """JSON Schema for each step, independent of the checkout and engine."""
    from daodan.core import delegated_tasks
    return {"schema": VERSION, "steps": {name: registry.contract(name) for name in registry.by_name},
            "tasks": delegated_tasks.contracts()}


def components(registry: Registry = pipeline.REGISTRY) -> dict:
    """Describe installed services without reading a checkout, choosing work or starting a tool."""
    from daodan.core import preparation
    return {step.NAME: {"implementation": step.__name__, "executes": step.EXECUTES,
                        "tasks": list(step.TASKS), "services": step.components(),
                        "preparation": list(preparation.TECHNOLOGIES) if step.EXECUTES == "container" else []}
            for step in registry.steps}


def _reply(step: type[Step], report: dict) -> dict:
    outputs = {}
    state = "failed" if "failed" in report else step.state(report)
    if state != "failed":
        for name, product in step.PRODUCTS.items():
            value = product.project(report)
            if value is not None:
                outputs[name] = {**value, "ref": token_hex(16)}
        if state == "done" and len(outputs) != len(step.PRODUCTS):
            state = "partial"
    return {"schema": VERSION, "step": step.NAME, "state": state, "outputs": outputs}


class Session:
    """One ordered analysis. Pass only request() and invoke() messages across the AI boundary.

    In a with block, use invoke(request()) per step, or run_next() from Python.
    No project-supplied path or invocation option is accepted from a message.
    """

    def __init__(self, target: Path, manifest: Path, *, registry: Registry = pipeline.REGISTRY,
                 discovery_only: bool = False, fast_scan: bool = False, run_commands: str = "none", listeners=()):
        from daodan.core import engine_pass
        self.registry = registry
        self._target = Path(target).resolve()
        self._manifest = Path(manifest).absolute()
        self._options = dict(fast_scan=fast_scan, run_commands=engine_pass.checked_run_commands(run_commands),
                             listeners=tuple(listeners))
        self._steps = [s for s in registry.steps if not discovery_only or s.DISCOVERY]
        self._inputs = {"target": {"ref": token_hex(16)}}
        self._snapshot = None
        self._scope = ExitStack()
        self._context = None
        self._closed = False
        self._lock = Lock()
        self.reports = {}

    def __enter__(self) -> Session:
        from daodan.core import snapshot
        if self._snapshot is not None or self._context is not None or self._closed:
            raise RuntimeError("an analysis session cannot be reused")
        self._snapshot = self._scope.enter_context(snapshot.staged_read(self._target, self._manifest))
        return self

    def __exit__(self, *exc):
        with self._lock:
            self._closed = True
            self._snapshot = None
            self._scope.close()

    def request(self) -> dict | None:
        if self._closed or (self._snapshot is None and self._context is None):
            raise RuntimeError("open the analysis session first")
        if not self._steps:
            return None
        step = self._steps[0]
        inputs = {k: self._inputs[k] for k in step.INPUTS if k in self._inputs}
        request = {"schema": VERSION, "step": step.NAME, "inputs": deepcopy(inputs)}
        validate(request, self.registry.contract(step.NAME)["input"])
        return request

    def invoke(self, request: dict) -> dict:
        """Validate the caller's message before running any code. The receipt is produced only here."""
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("an analysis step is already running")
        try:
            expected = self.request()
            if expected is None:
                raise ValueError("the analysis is complete")
            step = self._steps[0]
            schema = self.registry.contract(step.NAME)
            validate(request, schema["input"])
            if json.dumps(request, sort_keys=True) != json.dumps(expected, sort_keys=True):
                raise ValueError("the inputs are not current for this analysis")
            # Consume before running. A fatal error must never cause a replay of a side effect.
            self._steps.pop(0)
            try:
                if step in self.registry.steps[:2]:
                    report = step.checked(step.run(self._snapshot))
                else:
                    if self._context is None:
                        self._scope.close()
                        self._snapshot = None
                        self._scope.enter_context(pipeline.analysis_scope(self._manifest))
                        self._context = pipeline.execution_context(self._manifest, **self._options)
                    report = pipeline.execute(self._context, (step,))[step.NAME]
                response = _reply(step, report)
                validate(response, schema["output"])
            except Exception as error:
                # The host can inspect the cause. Never send provider diagnostics or local paths to a model.
                report = {"failed": f"{type(error).__name__}: {error}"}
                response = _reply(step, report)
                validate(response, schema["output"])
            except BaseException:
                self._steps.clear()
                raise
            self.reports[step.NAME] = report
            if self._context is not None:
                self._context.results[step.NAME] = report
            if response["state"] == "failed" and (
                    step.WITHOUT is None or self._context is None or self._context.stopped):
                self._steps = [s for s in self._steps if s.NAME == step.AFTER_FAILURE]
            self._inputs.update(deepcopy(response["outputs"]))
            return response
        finally:
            self._lock.release()

    def run_next(self) -> dict:
        request = self.request()
        if request is None:
            raise ValueError("the analysis is complete")
        return self.invoke(request)


def main():
    parser = argparse.ArgumentParser(description="Print the analysis contracts as JSON Schema.")
    parser.add_argument("step", choices=pipeline.IDS, nargs="?")
    parser.add_argument("--components", action="store_true", help="List installed services for the selected steps.")
    args = parser.parse_args()
    if args.components:
        catalog = components()
        result = catalog[args.step] if args.step else catalog
    else:
        result = pipeline.REGISTRY.contract(args.step) if args.step else contracts()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
