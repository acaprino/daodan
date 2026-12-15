"""Discover start scripts from project evidence and the configured command-discovery tool."""


def assist(manifest):
    """Run the optional commands task on the static graph before dynamic observation."""
    from daodan.core import modules
    from daodan.core.delegated_tasks import commands

    modules.ensure_graph(manifest)
    return commands.ensure(manifest)


def proposed(manifest, record, *, ui_record=None):
    """The starts, tests and installations available to the planner, including model proposals."""
    from daodan.core import ui_context
    from daodan.core.delegated_tasks import commands

    if ui_record is None:
        ui_record = ui_context.recorded(manifest)
    from daodan.core.script_discovery import launchers

    record = ui_context.merge_proposed_starts(launchers.surfaces(manifest, record), ui_record)
    return commands.merged(record, commands.recorded(manifest))
