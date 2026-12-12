"""Compatibility for the former daodan.core.boxes Python API."""
from functools import wraps

from daodan.core import delegated_tasks

Box = delegated_tasks.Task
BOXES = delegated_tasks.TASKS
ENV, ENV_EVERY = "DAODAN_BOX_", "DAODAN_BOX"


def _legacy_keywords(function):
    @wraps(function)
    def call(*args, **kwargs):
        if "box" in kwargs:
            kwargs["task"] = kwargs.pop("box")
        return function(*args, **kwargs)
    return call


run = _legacy_keywords(delegated_tasks.run)
first = _legacy_keywords(delegated_tasks.first)
digest = _legacy_keywords(delegated_tasks.digest)
recorded = _legacy_keywords(delegated_tasks.recorded)
state = _legacy_keywords(delegated_tasks.state)
ensure = _legacy_keywords(delegated_tasks.ensure)


def __getattr__(name):
    return getattr(delegated_tasks, name)
