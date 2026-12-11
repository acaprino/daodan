"""Compatibility import for daodan.core.delegated_tasks.module_commands."""
import sys

from daodan.core.delegated_tasks import module_commands

sys.modules[__name__] = module_commands
