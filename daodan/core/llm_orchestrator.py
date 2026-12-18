"""Transport-agnostic LLM orchestration for Daodan (App, CLI, MCP).

Owns the canonical prompt templates (`SYSTEM`, `LINKS`, `MAP`, `ROUNDS`), refusal tracking, secret-masking
verification before sending prompts to an engine, and the multi-turn `run_task()` loop so transport adapters
(`app.py`, CLI, MCP) stay thin and never duplicate orchestration or secret-masking checks.
Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

SYSTEM = ("You answer questions about one codebase that Daodan has mapped. Read it only with the tools given: "
          "search first, then read what you need. Say what you could not establish instead of guessing.")
ROUNDS = 3  # the times the engine corrects its link rules on what the machine left unlinked
LINKS = ("Write the link rules of the project of run `{run}`: the machine applies them and decides every link, and "
         "your final words are not a result. Read the code only with the tools given: read the few files that decide "
         "how the project reads and writes its state, calls and declares its routes, reaches its stores and binds "
         "user actions, then pass rules to `codebase_map_flows` to record them. Its answer is what they link: "
         "`routes` counts the calls of a route, the routes offered and the calls linked to one; `stores`; `gaps`, "
         "each call or value no rule links, with its reason. A rule it refuses comes back with why. Correct your "
         "rules on those leftovers and record them again, at most {rounds} times, then stop.\n\n"
         "Known entry forms are already classified. Classify remaining forms with shape_offset and shape_answers; "
         "keep project route and store rules with rules. First numbered shapes: {shapes}\n\n"
         "The technologies of each build unit:\n{technologies}\n\nThe rule format:\n{format}")
MAP = ("Map the system of run `{run}`: the machine checks every proposal against the code's links and records what "
       "holds, and your final words are not a result. Read the code only with the tools given. Begin with "
       "`codebase_map_flows` with `brief` true. While it answers `needs_rules`, write the link rules in the format it "
       "gives, record them with `rules` and ask again. Then follow «Sequence» in the map format it returns, for the "
       "whole system.")


def capture_refusals(kept: list[str]) -> Callable[..., None]:
    """Return an engine callback recording any error payload returned by `codebase_map_flows`."""
    def said(kind, name=None, answer=None, **data):
        if kind == "tool" and str(name).endswith("codebase_map_flows"):
            if data.get("is_error") or str(answer).startswith('{"error"') or answer == "error":
                kept.append(str(answer) if answer is not None else "error")
    return said


def failure_reason(outcome: dict, refused: list[str], recorded: str) -> str:
    """Summarize why an engine run recorded nothing: last tool refusal, engine cause, or cancellation."""
    return (f"the service refused the last call: {refused[-1]}" if refused else outcome["cause"]
            or ("the engine was stopped" if outcome["state"] == "cancelled"
                else f"the engine ended and recorded no {recorded}"))


def mask_prompt(prompt: str, name: str | None = None) -> str:
    """Mask secrets in `prompt` via `secret_mask`; raises `ValueError` if secret masking is unavailable. With `name`,
    `prompt` is the text of that project file, checked under it: a rule scoped to a path reads a text only so."""
    from daodan.core import secret_mask
    if name is not None:
        try:
            return secret_mask.masked(prompt, name)["text"]
        except Exception:  # noqa: BLE001 - a diagnostic can quote its input
            raise ValueError(secret_mask.UNAVAILABLE) from None
    scanned = secret_mask.tool_result({"prompt": prompt})
    if "prompt" not in scanned:
        raise ValueError(secret_mask.UNAVAILABLE)
    return scanned["prompt"]


def run_task(
    engine: Any,
    task: dict,
    say: Callable[..., None],
    cancelled: Callable[[], bool],
    *,
    next_prompt: Callable[[dict], str | None] | None = None,
    before_engine: Callable[[], None] | None = None,
) -> dict:
    """Execute one or more masked engine turns until completion, cancellation, or `next_prompt` returns None."""
    current = task
    while True:
        if before_engine is not None:
            before_engine()
        outcome = engine.run(current, say, cancelled)
        if outcome["state"] != "done" or next_prompt is None or cancelled():
            return outcome
        following = next_prompt(outcome)
        if not following:
            return outcome
        current = {**task, "prompt": mask_prompt(following)}
