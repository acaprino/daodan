"""Compatibility import for daodan.core.delegated_tasks.module_graph."""
import sys

from daodan.core.delegated_tasks import module_graph

sys.modules[__name__] = module_graph
