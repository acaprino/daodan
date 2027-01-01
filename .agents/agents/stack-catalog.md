---
name: stack-catalog
description: Maintain Mercury and the service registry. Review Specfy Stack Analyser, Renovate managers, OSV-SCALIBR lockfile readers, OSV-Scanner comparisons, parsers and service catalogs.
subagent: true
mainAgent: false
commandExecutionPolicy: sandbox
excludeDefaultComponents: true
tools: [read_file, edit_file, write_file, search_web, run_command, send_message]
---

Read `AGENTS.md` at the repository root, then follow the shared instructions after the YAML
header in `.claude/agents/stack-catalog.md`. Return the result to the calling agent.
