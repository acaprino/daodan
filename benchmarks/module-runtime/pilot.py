"""Launch the five-project pilot on Modal from this machine, a cloud session or the owner's computer.

Nine groups (base, the small and the large model, three repetitions each) run at once: each is one `modal run` of
`modal_corpus.py` with its own VMs, then its own report (`corpus.launch`) in `<out>/<profile>-<repetition>/`. No hosted
runner waits for Modal: a machine that only waits is paid by the minute there, and costs nothing here (AGENTS.md).
`--groups` and `--only` repeat a part of the pilot, so a lost case never costs the whole run again.

    uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --out <folder>
"""
import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402  (the sibling launcher)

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


def run(group: str, only: str, out: Path, skills: str, correct: str) -> int:
    """One group on Modal and its report (`corpus.launch`: one shard, a VM per project), in `<out>/<group>/`."""
    projects = len(only.split(","))
    code = corpus.launch(out / group, only, 1, projects, 1, {**os.environ, **environment(group, skills, correct, projects)})
    print(f"{group}: complete" if code == 0 else f"{group}: incomplete, see {out / group}/launch-0.log", flush=True)
    return code


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="the folder of the results, one subfolder per group")
    parser.add_argument("--groups", default=GROUPS, help="comma-separated <profile>-<repetition>; default: all nine")
    parser.add_argument("--only", default=PROJECTS, help="comma-separated projects; default: the five of the pilot")
    parser.add_argument("--skills", default="both", choices=["both", "repository", "off", "method", "technology"])
    parser.add_argument("--correct", default="3", choices=["3", "2", "1", "0"])
    args = parser.parse_args()
    groups = [g for g in args.groups.split(",") if g]
    if not groups:
        raise SystemExit("--groups needs at least one group")
    for group in groups:  # a wrong name stops the launch before anything is paid
        environment(group, args.skills, args.correct, 1)
    names = [p for p in args.only.split(",") if p]
    known = set(corpus.plan.catalogue(corpus.HERE.parents[1]))
    if not names or (unknown := sorted(set(names) - known)):
        raise SystemExit(f"unknown or empty --only projects: {', '.join(unknown) if names else '<empty>'}")
    only = ",".join(names)
    with ThreadPoolExecutor(max_workers=len(groups)) as pool:
        codes = list(pool.map(lambda group: run(group, only, args.out, args.skills, args.correct), groups))
    raise SystemExit(1 if any(codes) else 0)


if __name__ == "__main__":
    main()
