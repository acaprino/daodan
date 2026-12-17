"""Discover start scripts from project evidence and the configured command-discovery tool."""


def assist(manifest):
    """Run the optional commands task on the static graph before dynamic observation."""
    from daodan.core import modules
    from daodan.core.delegated_tasks import commands, module_commands

    modules.ensure_graph(manifest)
    if module_commands.enabled():
        return module_commands.ensure(manifest)
    return commands.ensure(manifest)


def proposed(manifest, record, *, ui_record=None):
    """The starts, tests and installations available to the planner, including model proposals."""
    from daodan.core import dynamic, ui_context
    from daodan.core.delegated_tasks import commands, module_commands

    if ui_record is None:
        ui_record = ui_context.recorded(manifest)
    from daodan.core.script_discovery import launchers

    record = ui_context.merge_proposed_starts(launchers.surfaces(manifest, record), ui_record)
    planned = module_commands.recorded(manifest)
    if planned["state"] == "ran":
        base = dynamic.base_of(manifest)
        if base is None or base.get("revision") != (planned.get("output") or {}).get("base"):
            try:
                base = dynamic.base_for(manifest, record)
            except (OSError, ValueError, KeyError):
                base = None
        return module_commands.merged(record, planned, base)
    return commands.merged(record, commands.recorded(manifest))
