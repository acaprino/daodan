"""Discover start scripts from project evidence and the configured command-discovery tool."""
from daodan.core.script_discovery import python_gui


def assist(manifest):
    """Run the optional commands task on the static graph before dynamic observation."""
    from daodan.core import modules
    from daodan.core.delegated_tasks import commands

    modules.ensure_graph(manifest)
    return commands.ensure(manifest)


def proposed(manifest, record, *, ui_record=None):
    """The starts and tests available to the planner, including native and delegated proposals."""
    from daodan.core import ui_context
    from daodan.core.delegated_tasks import commands

    record, _ = python_gui.inputs(manifest, record)
    if ui_record is None:
        ui_record = ui_context.recorded(manifest)
    record = ui_context.merge_proposed_starts(record, ui_record)
    return commands.merged(record, commands.recorded(manifest))
