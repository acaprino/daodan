"""The catalog agents' limits live in their configuration, not only in their briefs.

Claude Code runs the hooks of a subagent's front matter before each of its tool calls
(https://code.claude.com/docs/en/sub-agents.md, "Hooks in subagent frontmatter"): a `PreToolUse` hook whose `if` rule
matches the command answers `deny` (https://code.claude.com/docs/en/hooks.md, "PreToolUse decision control"), and
`onFailure: block` stops the call when the hook cannot run. A `deny` holds in every permission mode, `bypassPermissions`
included (https://code.claude.com/docs/en/hooks-guide.md, "Hooks and permission modes"); a hook's `ask` is not among the
prompts that mode keeps (https://code.claude.com/docs/en/permission-modes.md, "Actions no mode auto-approves"). A Codex
agent file cannot set sandbox or approvals, which are the session's; it can turn capabilities off
(https://learn.chatgpt.com/docs/agent-configuration/subagents.md). Google Antigravity supports a subagent tool list and
command execution policy (https://antigravity.google/docs/subagents/). These tests read only configuration fields.
"""
from __future__ import annotations

import json
import re
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ("secret-catalog", "stack-catalog")
# AGENTS.md, «Git e rilasci»: the owner merges, the release workflow tags and publishes, `release.mjs` changes the
# version. «Agenti locali per i cataloghi»: a catalog agent hands its commits and commands to the owner or the session
# that started it, which pushes, opens the pull request and starts workflows.
DECISIONS = {
    "Bash(gh pr merge *)": "deny",
    "Bash(gh release *)": "deny",
    "Bash(git tag *)": "deny",
    "Bash(node *release.mjs*)": "deny",
    "Bash(git *push*)": "deny",
    "Bash(gh pr create *)": "deny",
    "Bash(gh pr new *)": "deny",  # gh's alias of `gh pr create` (`gh pr create --help`, ALIASES)
    "Bash(gh workflow run *)": "deny",
    "Bash(gh run rerun *)": "deny",
    "Bash(modal *)": "deny",
    "Bash(*modal run*)": "deny",
    "Bash(*modal_pytest.py*)": "deny",
}


def front_matter(name: str, folder: str = ".claude") -> dict:
    """Load only the agent's YAML configuration."""
    first, header, _ = (ROOT / folder / "agents" / f"{name}.md").read_text(encoding="utf-8").split("---\n", 2)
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


def matches(rule: str, command: str) -> bool:
    """Claude Code's documented wildcard for a Bash rule (https://code.claude.com/docs/en/permissions.md, «Wildcard
    patterns»): a `*` matches any text, spaces included, the rest is matched as written, and a trailing ` *` that is the
    rule's only wildcard also matches the bare command. Not Claude Code's code, which no test here can run: the
    documented rule, for one command (compound commands and wrappers aside). Claude Code's validator does not check
    `if` (`claude plugin validate --strict` passes an unbalanced one), so the docs and this reading of them are the
    only evidence of what each `if` matches."""
    pattern = rule.removeprefix("Bash(").removesuffix(")")
    if re.fullmatch(".*".join(re.escape(piece) for piece in pattern.split("*")), command, re.DOTALL):
        return True
    return pattern.endswith(" *") and pattern.count("*") == 1 and command == pattern[:-2]


REFUSED = ("git push", "git push origin develop", "git push --force-with-lease origin develop",
           "git -C . push origin main", "git -c push.default=current push origin main", "gh pr merge 12",
           "gh pr create --base develop --title x --body y", "gh pr new --base develop --title x --body y",
           "gh release create v1.2.3", "gh release new v1.2.3", "git tag v1.2.3", "node .github/scripts/release.mjs bump patch",
           "gh workflow run release.yml --ref develop", "gh run rerun 123", "modal run tests/modal_pytest.py",
           "python tests/modal_pytest.py --args x", "uv run modal run tests/modal_pytest.py")
ALLOWED = ("git fetch https://github.com/specfy/stack-analyser main", "git log --oneline 14b97f27..FETCH_HEAD",
           "git ls-remote --tags https://github.com/specfy/stack-analyser", "git commit -F /tmp/message.txt",
           "git log --oneline -- stack-analyzer/src/rules/saas/", "git add stack-analyzer/src/rules/notification/",
           "gh run view 123 --log-failed", "gh pr view 12")
# The handler on git refuses every git command whose text holds `push` (`git -C . push` has `push` after an option):
# a path to Pusher's, Pushover's or Pushbullet's rules too. Its reason, the briefs and AGENTS.md give the way around.
OVER_MATCHED = ("git log --oneline -- stack-analyzer/src/rules/saas/pusher.ts",
                "git diff FETCH_HEAD -- stack-analyzer/src/rules/notification/pushover.ts",
                "git add stack-analyzer/src/rules/notification/pushbullet.ts", "git commit -m 'push the fix'")


@pytest.mark.parametrize("name", AGENTS)
def test_the_hooks_refuse_each_form_of_a_refused_command_and_no_allowed_one(name):
    rules = [hook["if"] for hook in front_matter(name)["hooks"]["PreToolUse"][0]["hooks"]]
    assert [command for command in REFUSED if not any(matches(rule, command) for rule in rules)] == []
    assert {command: [rule for rule in rules if matches(rule, command)] for command in ALLOWED} == dict.fromkeys(
        ALLOWED, [])
    assert {command: [rule for rule in rules if matches(rule, command)] for command in OVER_MATCHED} == dict.fromkeys(
        OVER_MATCHED, ["Bash(git *push*)"])


@pytest.mark.parametrize("name", AGENTS)
def test_codex_turns_off_the_apps_and_plugins_whose_calls_pass_the_sandbox(name):
    profile = tomllib.loads((ROOT / ".codex" / "agents" / f"{name}.toml").read_text(encoding="utf-8"))
    assert profile["features"] == {"apps": False, "plugins": False}


@pytest.mark.parametrize("name", (*AGENTS, "startup-skills", "planner-cards"))
def test_antigravity_catalog_profiles_are_subagents_with_explicit_tools(name):
    profile = front_matter(name, ".agents")
    assert profile["name"] == name
    assert profile["description"].strip()
    assert profile["subagent"] is True
    assert profile["mainAgent"] is False
    assert profile["commandExecutionPolicy"] == "sandbox"
    assert profile["excludeDefaultComponents"] is True
    assert set(profile["tools"]) == {
        "read_file", "edit_file", "write_file", "search_web", "run_command", "send_message",
    }
    assert not profile.get("mcpServers")
    assert not profile.get("plugins")
