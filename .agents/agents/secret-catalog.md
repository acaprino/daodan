---
name: secret-catalog
description: Review upstream secret detectors and maintain Daodan's secret catalog, credential formats, masking and coverage.
subagent: true
mainAgent: false
commandExecutionPolicy: sandbox
excludeDefaultComponents: true
tools: [read_file, edit_file, write_file, search_web, run_command, send_message]
---

Read `AGENTS.md` at the repository root, then follow the shared instructions after the YAML
header in `.claude/agents/secret-catalog.md`. Return the result to the calling agent.
