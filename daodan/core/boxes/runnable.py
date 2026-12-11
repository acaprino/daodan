"""Compatibility import for daodan.core.delegated_tasks.runnable."""
import sys

from daodan.core.delegated_tasks import runnable

sys.modules[__name__] = runnable
