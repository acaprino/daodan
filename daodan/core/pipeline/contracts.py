"""Contracts for the nine services. Artifact references are local to one analysis.

Each product exposes a small, typed view. Records, source locations, commands, secrets,
and execution capabilities stay on the trusted side of the interface.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from inspect import isabstract
from pathlib import Path
from typing import ClassVar, Generic, TypeVar

VERSION = "daodan/analysis/v1"
T = TypeVar("T")
COUNT = {"type": "integer", "minimum": 0}
FLAG = {"type": "boolean"}
REFERENCE = {"type": "string", "pattern": "^[0-9a-f]{32}$"}


def record(**fields) -> dict:
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


@dataclass(frozen=True)
class Product:
    """The public data of a named artifact. None means the producer supplied no such evidence."""

    fields: dict
    project: Callable[[dict], dict | None]

    def schema(self) -> dict:
        return record(ref=REFERENCE, **self.fields)


@dataclass
class SnapshotContext:
    """The two snapshot writers share a bounded capture while a reading is staged."""

    target: Path
    inventory: Path
    manifest: Path
    format: str = "sqlite"
    previous: object = None
    parse_results: dict | None = None
    extra_metadata: dict | None = None
    progress: Callable | None = None
    capture: Callable | None = None
    captured: dict | None = None


class Step(ABC, Generic[T]):
    """Implement run. Override fresh only when the owner can prove its records are current."""

    NAME: ClassVar[str]
    INPUTS: ClassVar[tuple[str, ...]]
    OPTIONAL: ClassVar[tuple[str, ...]] = ()
    PRODUCTS: ClassVar[dict[str, Product]]
    OUTPUTS: ClassVar[tuple[str, ...]]
    WITHOUT: ClassVar[str | None] = None
    EXECUTES: ClassVar[str] = "no"
    DISCOVERY: ClassVar[bool] = False
    AFTER_FAILURE: ClassVar[tuple[str, ...]] = ()
    TASKS: ClassVar[tuple[str, ...]] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if hasattr(cls, "PRODUCTS"):
            cls.OUTPUTS = tuple(cls.PRODUCTS)

    @staticmethod
    @abstractmethod
    def run(context: T) -> dict:
        """Return the owner's local report after publishing the records."""
        raise NotImplementedError

    @staticmethod
    def components() -> list[dict]:
        """Installed implementations available before selecting a project-specific plan."""
        return []

    @staticmethod
    def fresh(context: T) -> dict | None:
        return None

    @staticmethod
    def prepare(context: T) -> None:
        """Optional work that must precede even a cache hit."""

    @staticmethod
    def state(report: dict) -> str:
        if report.get("skipped"):
            return "skipped"
        if report.get("gaps") or report.get("state") in ("partial", "unavailable"):
            return "partial"
        return "done"

    @classmethod
    def checked(cls, report: dict, *, views: dict | None = None) -> dict:
        """Check the public projection once, before accepting a new or cached report."""
        if not isinstance(report, dict):
            raise TypeError(f"{cls.NAME}: expected a report")
        state = "failed" if "failed" in report else cls.state(report)
        if state not in ("done", "partial", "skipped", "failed"):
            raise ValueError(f"{cls.NAME}: invalid state")
        outputs = {}
        if state != "failed":
            for name, product in cls.PRODUCTS.items():
                value = product.project(report)
                if value is not None:
                    validate(value, record(**product.fields))
                    outputs[name] = value
            if state == "done" and len(outputs) != len(cls.PRODUCTS):
                state = "partial"
        if views is not None:
            views[cls.NAME] = state, outputs
        return report


class Registry:
    """Validate the producer order once. Selection never imports code named by a request."""

    def __init__(self, steps: Iterable[type[Step]]):
        self.steps = tuple(steps)
        self.by_name = {}
        self.products = {"target": Product({}, lambda _: {})}
        discovery = {"target"}
        for step in self.steps:
            if not isinstance(step, type) or not issubclass(step, Step) or isabstract(step):
                raise TypeError("expected a concrete analysis step")
            if not step.NAME or step.NAME in self.by_name:
                raise ValueError(f"duplicate or empty step {step.NAME!r}")
            if step.EXECUTES not in ("container", "no"):
                raise ValueError(f"{step.NAME}: invalid execution policy")
            if (not step.INPUTS or len(set(step.INPUTS)) != len(step.INPUTS)
                    or not set(step.OPTIONAL).issubset(step.INPUTS)):
                raise ValueError(f"{step.NAME}: invalid input declaration")
            missing = set(step.INPUTS) - self.products.keys()
            if missing:
                raise ValueError(f"{step.NAME}: missing producers for {sorted(missing)}")
            if step.DISCOVERY:
                required = set(step.INPUTS) - set(step.OPTIONAL)
                if not required.issubset(discovery):
                    raise ValueError(f"{step.NAME}: missing discovery producers for {sorted(required - discovery)}")
                discovery.update(step.PRODUCTS)
            if not step.PRODUCTS or self.products.keys() & step.PRODUCTS.keys():
                raise ValueError(f"{step.NAME}: empty or duplicate outputs")
            for name, product in step.PRODUCTS.items():
                if (not name or not isinstance(product, Product) or not callable(product.project)
                        or "ref" in product.fields):
                    raise TypeError(f"{step.NAME}: invalid product {name!r}")
            self.by_name[step.NAME] = step
            self.products.update(step.PRODUCTS)
        for i, step in enumerate(self.steps):
            following = tuple(other.NAME for other in self.steps[i + 1:] if other.NAME in step.AFTER_FAILURE)
            if following != step.AFTER_FAILURE:
                raise ValueError(f"{step.NAME}: invalid failure continuation")

    def replacing(self, *services: type[Step]) -> Registry:
        """Trusted composition. An implementation cannot change the callers' data or execution contract."""
        changes = {}
        for service in services:
            if not isinstance(service, type) or not issubclass(service, Step) or isabstract(service):
                raise TypeError("expected a concrete analysis step")
            previous = self.require(service.NAME)
            if service.NAME in changes:
                raise ValueError(f"duplicate replacement {service.NAME}")
            if (previous.WITHOUT, previous.AFTER_FAILURE) != (service.WITHOUT, service.AFTER_FAILURE):
                raise ValueError(f"{service.NAME}: incompatible failure policy")
            changes[service.NAME] = service
        other = Registry(changes.get(step.NAME, step) for step in self.steps)
        for name in changes:
            if other.contract(name) != self.contract(name):
                raise ValueError(f"{name}: incompatible analysis contract")
        return other

    def require(self, name: str) -> type[Step]:
        if name not in self.by_name:
            raise ValueError(f"unknown analysis step {name!r}")
        return self.by_name[name]

    def contract(self, name: str) -> dict:
        """Closed JSON Schema for a call and reply, derived from the same producers as the pipeline."""
        from copy import deepcopy
        step = self.require(name)
        inputs = record(**{key: self.products[key].schema() for key in step.INPUTS})
        inputs["required"] = [key for key in step.INPUTS if key not in step.OPTIONAL]
        outputs = record(**{key: product.schema() for key, product in step.PRODUCTS.items()})
        fixed = {"schema": {"const": VERSION}, "step": {"const": name}}
        success = record(**fixed, state={"const": "done"}, outputs=outputs)
        partial = record(**fixed, state={"enum": ["partial", "skipped"]}, outputs={**outputs, "required": []})
        failed = record(**fixed, state={"const": "failed"}, outputs=record())
        return deepcopy({"input": record(**fixed, inputs=inputs), "output": {"oneOf": [success, partial, failed]},
                         "executes": step.EXECUTES, "discovery": step.DISCOVERY, "tasks": list(step.TASKS),
                         "stops": step.WITHOUT is None,
                         # Keep the first successor for clients reading the original v1 catalog.
                         "after_failure": next(iter(step.AFTER_FAILURE), None),
                         "continuations": list(step.AFTER_FAILURE)})


def validate(message: dict, schema: dict) -> None:
    """Validation errors identify a field, without quoting untrusted data."""
    from jsonschema import Draft202012Validator
    error = next(Draft202012Validator(schema).iter_errors(message), None)
    if error is not None:
        field = ".".join(map(str, error.absolute_path)) or "message"
        raise ValueError(f"analysis contract: invalid {field} ({error.validator})")
