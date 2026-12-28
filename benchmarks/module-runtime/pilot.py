"""The five projects and nine profile/repetition groups of the historical pilot.

Replay and offline tests use these settings. The original CLI is archived at c3f116eca.
"""

PROJECTS = "normcap,healthchecks,paperless-ngx,alacritty,lldap"
PROFILES = {"base": "base", "9b": "openrouter-qwen-9b", "27b": "openrouter-qwen-27b"}
GROUPS = ",".join(f"{profile}-{repetition}" for repetition in (1, 2, 3) for profile in PROFILES)


def environment(group: str, skills: str, correct: str, projects: int) -> dict[str, str]:
    """What `modal_corpus.py` reads for one group, `<profile>-<repetition>`. The base plan asks no model: no planner,
    no guidance, no correction. A model group has one reader per project, a hosted endpoint having no single slot."""
    profile, _, repetition = group.rpartition("-")
    if profile not in PROFILES or repetition not in ("1", "2", "3"):
        raise ValueError(f"{group}: a group is one of {GROUPS}")
    model = profile != "base"
    return {"KIRI_PILOT_REPEAT": repetition, "KIRI_CORPUS_ENDPOINT": PROFILES[profile],
            "KIRI_CORPUS_LLM": "1" if model else "0", "KIRI_PLANNER": "1" if model else "0",
            "KIRI_SKILLS": skills if model else "off", "KIRI_CORRECT": correct if model else "0",
            "KIRI_READERS": str(projects) if model else "1", "KIRI_VERIFY": "1", "KIRI_AUTO_APPROVE": "1"}
