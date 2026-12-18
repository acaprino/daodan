"""Which of OpenRouter's providers for the arms' model reads the system message, before the arms run.

    modal run tests/modal_live_llm.py --args "benchmarks/stack-review/providers.py -m live_llm -s -q"

OpenRouter sends each request to one of several providers of the model. In the first logs, five calls of six counted the
same input tokens in B and C, whose system messages differ by the guidance, as if no system message had been read. For
each provider this asks twice, pinned to it (`provider.only`, no fallback), with the response schema the arms use: once
with a system message that holds a code word the user message does not, once without it. A provider reads the system
message when its answer carries the code word and the system message adds input tokens. One line per provider; it sends
nothing of a project. Mukade cannot pin a provider, so the request is made here, with the profile's address and key.
"""
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ask import PROFILE  # noqa: E402

WORD = "ostrich"
SYSTEM = f"The code word is {WORD}. Put the code word in the field word, and nothing else."
USER = "Answer with the JSON object."
SCHEMA = {"type": "object", "properties": {"word": {"type": "string"}}, "required": ["word"], "additionalProperties": False}


def verdict(with_system: dict, without: dict) -> dict:
    """What two answers of one provider say: whether the code word came back and the input tokens the system message
    added. `reads_system` is True when both say it was read, False when both say it was not, None otherwise (an error,
    an empty answer, a missing count, or the two disagree)."""
    def word(answer):
        try:
            found = json.loads(answer["choices"][0]["message"]["content"] or "").get("word")
        except (KeyError, IndexError, TypeError, ValueError, AttributeError):
            return None
        return found if isinstance(found, str) else None

    def tokens(answer):
        usage = answer.get("usage") if isinstance(answer.get("usage"), dict) else {}
        return usage.get("prompt_tokens") if type(usage.get("prompt_tokens")) is int else None

    def failure(answer):
        error = answer.get("error")
        if isinstance(error, dict):  # an error in a 200 body: its code only, never its message
            return f"http_{error['code']}" if type(error.get("code")) is int else "error"
        return error

    added = tokens(with_system) - tokens(without) if None not in (tokens(with_system), tokens(without)) else None
    said = word(with_system)
    echoed = said is not None and WORD in said.lower()
    error = failure(with_system) or failure(without)
    reads = None if error or said is None or added is None else (
        True if echoed and added > 0 else False if not echoed and added <= 0 else None)
    return {"echoed": echoed, "added_tokens": added, "reads_system": reads, "served_by": with_system.get("provider"),
            "finish": (with_system.get("choices") or [{}])[0].get("finish_reason"), "error": error}


def _post(url: str, key: str, body: dict) -> dict:
    request = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        return {"error": f"http_{error.code}"}
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        return {"error": type(error).__name__}


def test_a_provider_that_drops_the_system_message_is_told_apart():
    def answer(word, prompt_tokens, provider="P"):
        return {"provider": provider, "usage": {"prompt_tokens": prompt_tokens},
                "choices": [{"message": {"content": json.dumps({"word": word})}}]}

    assert verdict(answer("Ostrich", 40), answer("hello", 20))["reads_system"] is True
    dropped = verdict(answer("banana", 20), answer("banana", 20))
    assert (dropped["reads_system"], dropped["echoed"], dropped["added_tokens"]) == (False, False, 0)
    assert verdict(answer("ostrich", 20), answer("x", 20))["reads_system"] is None  # the two disagree
    empty = {"provider": "P", "usage": {"prompt_tokens": 20}, "choices": [{"message": {"content": ""},
                                                                          "finish_reason": "length"}]}
    assert (verdict(empty, answer("x", 10))["reads_system"], verdict(empty, answer("x", 10))["finish"]) == (None, "length")
    refused = verdict({"error": "http_401"}, {"error": "http_401"})
    assert (refused["reads_system"], refused["error"]) == (None, "http_401")
    assert verdict({"error": {"code": 400, "message": "quotes the request"}}, answer("x", 10))["error"] == "http_400"


@pytest.mark.live_llm
def test_providers_read_the_system_message():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    import llm_gateway

    config = llm_gateway.profile_config(PROFILE)
    key = os.environ.get(config["key_env"], "")
    if not key or not llm_gateway.live_enabled(key_env=config["key_env"]):
        pytest.skip("requires the isolated live LLM worker")
    base = config["base_url"].rstrip("/")
    with urllib.request.urlopen(f"{base}/models/{config['model']}/endpoints", timeout=60) as response:
        tags = sorted(endpoint["tag"] for endpoint in json.loads(response.read())["data"]["endpoints"])
    found = []
    for tag in tags:
        def ask(messages):
            return _post(f"{base}/chat/completions", key, {
                "model": config["model"], "messages": messages, "max_tokens": 8192,
                "provider": {"only": [tag], "allow_fallbacks": False, "require_parameters": True},
                "response_format": {"type": "json_schema", "json_schema": {"name": "answer", "strict": True,
                                                                           "schema": SCHEMA}}})
        found.append({"provider": tag, **verdict(ask([{"role": "system", "content": SYSTEM},
                                                       {"role": "user", "content": USER}]),
                                                  ask([{"role": "user", "content": USER}]))})
        print("STACK-REVIEW-PROVIDER", json.dumps(found[-1], sort_keys=True), flush=True)
    assert found and not any(row["error"] == "http_401" for row in found), "OpenRouter refused the key"
