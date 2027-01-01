---
name: startup-skills
description: Compare run-this-repo and repo-runner with their upstream revisions and maintain Daodan's startup guidance.
subagent: true
mainAgent: false
commandExecutionPolicy: sandbox
excludeDefaultComponents: true
tools: [read_file, edit_file, write_file, search_web, run_command, send_message]
---

Read `AGENTS.md` at the repository root, then follow the shared instructions after the YAML
header in `.claude/agents/startup-skills.md`. Return the result to the calling agent.
