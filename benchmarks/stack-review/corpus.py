"""The six projects of the stack review benchmark, pinned as the reference corpus pins them, and the frozen files."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CASES = ("actual", "healthchecks", "paperless-ngx", "normcap", "atuin", "alacritty")
ARMS = ("B", "C")  # A is the records themselves: it asks nothing
REPEATS = 3
# janura-bench was offline on 2026-12-18, and the models to test on are Qwen 4 and Sonnet (the owner, 2026-12-18).
# Which provider answers is not Daodan's: score.py refuses a run whose input counts do not show the system message read.
PROFILE = "openrouter-qwen4-35b"
# C's system message minus B's, in tokens of PROFILE's model (Qwen's tokenizer.json; actual-r2 counted it on both
# calls): a provider that reads both whole counts the same call this far apart.
GUIDANCE_TOKENS = 163


def source(case: str) -> dict:
    return json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8"))


def frozen(case: str) -> dict:
    """The case's Step 4 facts and review input, as `discover.py` froze them."""
    return json.loads((HERE / "inputs" / f"{case}.json").read_text(encoding="utf-8"))


def labels() -> dict:
    """The labels read from the pinned sources (`cases.json`): never from Daodan's output."""
    return json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
