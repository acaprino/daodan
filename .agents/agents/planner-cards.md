---
name: planner-cards
description: Add, revise or retire technology cards for Daodan's planner. Check build, test and startup guidance against official documentation and tool releases.
subagent: true
mainAgent: false
commandExecutionPolicy: sandbox
excludeDefaultComponents: true
tools: [read_file, edit_file, write_file, search_web, run_command, send_message]
---

Read `AGENTS.md` at the repository root, then follow the shared instructions after the YAML
header in `.claude/agents/planner-cards.md`. Return the result to the calling agent.
