"""The catalog agents' limits live in their configuration, not only in their briefs.

Claude Code runs the hooks of a subagent's front matter before each of its tool calls
(https://code.claude.com/docs/en/sub-agents.md, "Hooks in subagent frontmatter"): a `PreToolUse` hook whose `if` rule
matches the command answers `deny` (https://code.claude.com/docs/en/hooks.md, "PreToolUse decision control"), and
`onFailure: block` stops the call when the hook cannot run. A `deny` holds in every permission mode, `bypassPermissions`
included (https://code.claude.com/docs/en/hooks-guide.md, "Hooks and permission modes"); a hook's `ask` is not among the
prompts that mode keeps (https://code.claude.com/docs/en/permission-modes.md, "Actions no mode auto-approves"). A Codex
agent file cannot set sandbox or approvals, which are the session's; it can turn capabilities off
(https://learn.chatgpt.com/docs/agent-configuration/subagents.md). Only these configuration fields are read here, never
a brief.
"""
from __future__ import annotations

import json
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ("secret-catalog", "stack-catalog")
# AGENTS.md, «Git e rilasci»: the owner merges, the release workflow tags and publishes, `release.mjs` changes the
# version. «Agenti locali per i cataloghi»: a catalog agent hands its commits and commands to the owner or the session
# that started it, which pushes, opens the pull request and starts workflows and Modal runs.
DECISIONS = {
    "Bash(gh pr merge *)": "deny",
    "Bash(gh release *)": "deny",
    "Bash(git tag *)": "deny",
    "Bash(node *release.mjs*)": "deny",
    "Bash(git *push*)": "deny",
    "Bash(gh pr create *)": "deny",
    "Bash(gh workflow run *)": "deny",
    "Bash(gh run rerun *)": "deny",
    "Bash(modal *)": "deny",
    "Bash(*modal run*)": "deny",
    "Bash(*modal_pytest.py*)": "deny",
}


def front_matter(name: str) -> dict:
    # The YAML between the file's first two `---` lines, as Claude Code reads it: a fixed delimiter, then PyYAML.
    first, header, _ = (ROOT / ".claude" / "agents" / f"{name}.md").read_text(encoding="utf-8").split("---\n", 2)
    assert first == "", f"{name}.md does not start with its front matter"
    return yaml.safe_load(header)


def answer(command: str) -> dict:
    """What a shell-form hook gives Claude Code: its command run by `sh -c`, as on Linux and macOS, with the event on
    its standard input."""
    event = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "gh pr merge 1"}}
    done = subprocess.run(["sh", "-c", command], input=json.dumps(event), capture_output=True, text=True, timeout=30,
                          check=True)
    return json.loads(done.stdout)["hookSpecificOutput"]


@pytest.mark.parametrize("name", AGENTS)
def test_claude_refuses_a_push_a_pull_request_a_workflow_modal_a_merge_a_tag_a_release_or_a_version(name):
    groups = front_matter(name)["hooks"]["PreToolUse"]
    assert [group["matcher"] for group in groups] == ["Bash"]
    decisions = {}
    for hook in groups[0]["hooks"]:
        assert (hook["type"], hook["onFailure"]) == ("command", "block"), hook["if"]
        output = answer(hook["command"])
        assert output["hookEventName"] == "PreToolUse" and output["permissionDecisionReason"], hook["if"]
        decisions[hook["if"]] = output["permissionDecision"]
    assert len(groups[0]["hooks"]) == len(decisions)
    assert decisions == DECISIONS


@pytest.mark.parametrize("name", AGENTS)
def test_codex_turns_off_the_apps_and_plugins_whose_calls_pass_the_sandbox(name):
    profile = tomllib.loads((ROOT / ".codex" / "agents" / f"{name}.toml").read_text(encoding="utf-8"))
    assert profile["features"] == {"apps": False, "plugins": False}
