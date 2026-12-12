"""Compatibility import for daodan.core.delegated_tasks.commands."""
import sys

from daodan.core.delegated_tasks import commands

sys.modules[__name__] = commands
