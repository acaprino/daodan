"""Factory and RAII Session abstractions over Daodan's container isolation layer (`container.py`).

Provides `ContainerRuntimeFactory` (leasing Daodan's own Kiri, the only engine, through `container.find_engine`) and
`SandboxSession`, guaranteeing deterministic lifecycle cleanup (`__enter__`/`__exit__`), preflight-before-acquire
ordering (eliminating Kiri daemon / `engine.lock` leaks), and uniform container hardening (`--cap-drop ALL`, explicit
entrypoint override).
Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

import contextlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from daodan.core import container
from daodan.core import egress


@dataclass(frozen=True)
class SandboxConfig:
    """Policy and resource limits for a sandboxed execution session."""

    image: str
    memory: int = 2 * 2**30
    pids: int = 1024
    cpus: float | None = None
    timeout: float = 600
    prepare_timeout: float = 1800
    entrypoint: str | None = None
    registries: tuple[str, ...] = container.REGISTRIES


class ContainerRuntimeFactory:
    """Factory that acquires and leases a container runtime engine with RAII cleanup."""

    @staticmethod
    @contextlib.contextmanager
    def acquire(engine: container.Engine | str | None = None):
        """Yield a live `container.Engine`; stops it on exit if and only if acquired by this factory."""
        with container.lease(engine) as leased:
            yield leased


class SandboxSession:
    """RAII context manager coordinating egress preflight and one or more container runs on a shared engine lease.

    Preflight executes BEFORE acquiring the container daemon so an unapproved host never leaks Kiri or `engine.lock`.
    When multiple container runs execute inside the same session (e.g. JVM multi-build or JDK retry), the leased engine
    stays alive across runs (`keep_engine=True`) and is stopped exactly once on `__exit__`.
    """

    def __init__(self, project: Path, *, tool: str = "", engine: container.Engine | str | None = None):
        self.project = Path(project).resolve()
        self.tool = tool
        self._requested_engine = engine
        self._engine: container.Engine | None = None
        self._owned: bool = False
        self._stack = contextlib.ExitStack()

    def preflight(self, hosts: tuple[str, ...] = ()) -> tuple[list[dict], list[dict]]:
        """Check declared hosts against egress policy before acquiring any container runtime."""
        if not hosts:
            return [], []
        with egress.asking(self.tool):
            return egress.preflight(egress.name(self.project), hosts)

    def ensure_engine(self) -> container.Engine:
        """Lazily acquire the container engine once per session."""
        if self._engine is None:
            requested = self._requested_engine
            self._owned = requested is None or isinstance(requested, str)
            # None or "daodan": the default, Daodan's Kiri
            self._engine = container.find_engine() if self._owned else requested
        return self._engine

    def run(self, command: list[str], *, config: SandboxConfig, out_dir: Path, **options: Any) -> dict:
        """Execute one command inside the sandbox session, reusing the session's engine without stopping it early."""
        try:
            engine = self.ensure_engine()
        except container.Gap as gap:
            return {"state": "gap", "cause": gap.cause, "remedy": gap.remedy, "outputs": []}
        merged = {**options, "keep_engine": True}
        return container.run_in_container(
            self.project,
            command,
            image=config.image,
            out_dir=out_dir,
            memory=config.memory,
            pids=config.pids,
            cpus=config.cpus,
            timeout=config.timeout,
            prepare_timeout=config.prepare_timeout,
            registries=config.registries,
            entrypoint=config.entrypoint,
            engine=engine,
            **merged,
        )

    def __enter__(self) -> SandboxSession:
        if self.tool:
            self._stack.enter_context(egress.asking(self.tool))
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            self._stack.close()
        finally:
            if self._owned and self._engine is not None:
                if hasattr(self._engine, "stop"):
                    self._engine.stop()
                self._engine = None
