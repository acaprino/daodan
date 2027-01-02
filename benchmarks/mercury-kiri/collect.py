"""Put the records of a campaign together: the 254 cases of the register, what was measured and what is missing.

    python -B benchmarks/mercury-kiri/collect.py --register corpus-254.csv --out DIR LOGS [LOGS ...]

LOGS are folders, at any depth, with the `logs` artifacts of the workflow or the `--out` of `candidate.py`. The register
is the CSV with the columns `fase`, `caso` and `commit_progetto`. `--historical` reads the published pairs of `.35` and
`.37`, as `capture.py` wrote them at `c0cb83a0`.

It writes the register filled in, `timing.csv`, `coverage.csv` and `outcomes.csv` with the columns of the historical
tables, `work.csv` with who took the seconds of each pair and whether its two sides did the same work, `totals.csv` with
the sums by part and runner, `differences.csv` with what one side alone has, and `summary.json`. A case without a valid
pair keeps its row and its cause, every other attempt is named with its own, and every sum says over how many pairs it
goes. A path is written below the folder it was found in. Exit code 0: every case has a complete pair. 1: some has not.
2: nothing is written, because the register is another one or a case has two records and nobody chose.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import statistics
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kiri_evidence import MAJOR, READERS, other_work, outcome, releases, said_twice, tools  # noqa: E402
from revisions import HISTORICAL, SCHEMA, pins  # noqa: E402

PHASES = {"A": 18, "B": 96, "C": 140}
TIMING = (
    "order",
    "case",
    "commit",
    "order_in_pair",
    "old_s",
    "mercury_s",
    "old_step3_s",
    "mercury_step3_s",
    "old_step4_s",
    "mercury_step4_s",
    "comparable",
    "runner",
    "slot_or_run",
)


NOISE = 0.15  # how far the same tools can be from one side to the other before the pair is worth measuring again
UNDECIDED = "not decidable from the counts"  # a record without the rows of its gaps, as the historical ones

# The register is in Italian, and compares with its own historical columns.
WORDS = {
    "missing": "da_eseguire",
    "unreadable": "illeggibile",
    "rejected": "rifiutato",
    "not_started": "non_avviato",
    "running": "interrotto",
    "incomplete": "incompleto",
    "complete": "completo",
    "comparable": "Confrontabile",
    "different_outcomes": "Esiti diversi",
    "source_missing": "Fonte mancante",
}


class Untrusted(RuntimeError):
    """The register or the records leave a choice that only a person can make."""


class Log(NamedTuple):
    path: Path
    name: str  # below the folder it was found in: the only path that is written
    record: dict


def register(path, phases=PHASES):
    """The rows of the register. A case twice, or a phase with another size, is another register."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    twice = [case for case, count in collections.Counter(row["caso"] for row in rows).items() if count > 1]
    sizes = dict(sorted(collections.Counter(row["fase"] for row in rows).items()))
    if twice or sizes != phases:
        raise Untrusted(f"{path}: cases named twice {twice}, phases {sizes} instead of {phases}")
    return rows


def found(folders):
    """The pair records below `folders` by case, one per content, the logs that should hold a record and do not, and
    how many other logs lie beside them."""
    pairs, unreadable, others = collections.defaultdict(dict), [], 0
    names = {path: path.relative_to(folder).as_posix() for folder in folders for path in folder.rglob("*.log")}
    for path, name in sorted(names.items()):
        data = path.read_bytes()
        try:
            record = json.loads(data)
        except ValueError:
            if data.lstrip()[:1] in (b"{", b""):  # the log of another program is text
                unreadable.append({"log": name, "cause": "cut before its end"})
            else:
                others += 1
            continue
        if not isinstance(record, dict) or record.get("schema") not in (SCHEMA, None):
            others += 1
        elif {"case", "order", "pins"} <= record.keys():
            pairs[record["case"]].setdefault(data, Log(path, name, record))
        elif "schema" in record:
            unreadable.append({"log": name, "cause": "without its case, its order or its revisions"})
        else:
            others += 1
    return {case: list(one.values()) for case, one in pairs.items()}, unreadable, others


def refusal(record, commit, expected):
    """Why a record says nothing about this case of the register, or None."""
    if record["pins"] and record["pins"] != expected:
        return "other revisions of Daodan"
    measured = (record.get("project") or record).get("commit")
    if measured and measured != commit:
        return f"project at {measured}"
    clocks = [arm.get("monotonic") for arm in record.get("arms", {}).values()]
    if len(clocks) == 2 and all(clocks) and clocks[0][1] > clocks[1][0]:
        return "the two sides overlap"
    if record.get("arms") and "".join(record["arms"]) != record["order"][: len(record["arms"])]:
        return "the sides did not follow the order"
    if record.get("class") == "invalid":
        return "; ".join(["invalid", *record["reasons"]])
    if state(record) == "complete" and not all((record[side]["s"] or 0) > 0 for side in ("before", "after")):
        return "a side without a time"
    return None


def choose(rows, pairs, expected, main):
    """One record per case at most. Two valid ones need an explicit choice: taking the better would be a selection."""
    commits = {row["caso"]: row["commit_progetto"] for row in rows}
    chosen, rejected, open_choices = {}, [], []
    for case, logs in sorted(pairs.items()):
        valid = []
        for log in logs:
            why = refusal(log.record, commits[case], expected) if case in commits else "not in the register"
            if why:
                rejected.append({"case": case, "log": log.name, "cause": why})
            else:
                valid.append(log)
        if case in main:
            valid = [log for log in valid if log.path.as_posix().endswith(Path(main[case]).as_posix())]
        if len(valid) > 1 or (case in main and not valid):
            open_choices.append(f"{case}: {' '.join(log.path.as_posix() for log in logs)}")
        elif valid:
            chosen[case] = valid[0]
    if unknown := sorted(main.keys() - pairs.keys()):
        open_choices.append(f"--main names cases without a record: {' '.join(unknown)}")
    if open_choices:
        raise Untrusted("choose one record with --main CASE=PATH for\n  " + "\n  ".join(open_choices))
    return chosen, rejected


def attempts(pairs, chosen):
    """Every record that no sum has, with its times: a pair that failed, one measured twice, one that was rejected and
    what a list started again keeps of its first start."""
    for case, logs in sorted(pairs.items()):
        for log in logs:
            left = [(f"{log.name} earlier {n}", one) for n, one in enumerate(log.record.get("earlier", ()), 1)]
            if log is not chosen.get(case):
                left.append((log.name, log.record))
            for name, one in left:
                yield {
                    **{"case": case, "log": name, "state": state(one)},
                    **{key: one.get(key) for key in ("class", "cause", "order", "started")},
                    "seconds": {key: arm.get("seconds") for key, arm in one.get("arms", {}).items()},
                }


def state(record):
    return record.get("state", "complete")  # the historical driver only wrote complete pairs


def verdict(record):
    """The class of a complete pair, and why it is no other."""
    return (record["class"], record["reasons"]) if "class" in record else outcome(record["before"], record["after"])


def states(rows, chosen, rejected, unreadable):
    """How each case of the register stands, and the first cause that kept it from a complete pair."""
    refused = {one["case"]: one["cause"] for one in reversed(rejected)}
    cut = {Path(one["log"]).stem: f"{one['log']}: {one['cause']}" for one in unreadable}
    result = {}
    for case in (row["caso"] for row in rows):
        if case in chosen:
            record = chosen[case].record
            stopped = f"stopped during {record['phase']}" if record.get("phase") else None
            result[case] = state(record), record.get("cause") or stopped
        elif case in refused:
            result[case] = "rejected", refused[case]
        else:
            result[case] = ("unreadable", cut[case]) if case in cut else ("missing", "no record")
    return result


def complete(rows, chosen):
    """The register's number, row and log of each case with a complete pair."""
    for number, row in enumerate(rows, 1):
        log = chosen.get(row["caso"])
        if log and state(log.record) == "complete":
            yield number, row, log


def timing(rows, chosen):
    """A row per complete pair, as in the historical `timing.csv`. `order` is the case's index in the register."""
    for number, row, log in complete(rows, chosen):
        a, b = log.record["before"], log.record["after"]
        first = "old-first" if log.record["order"] == "ab" else "mercury-first"
        seconds = [one[name] for name in ("s", "stack", "modules") for one in (a, b)]
        values = [number, row["caso"], row["commit_progetto"], first, *seconds]
        comparable = int(verdict(log.record)[0] == "comparable")
        yield dict(zip(TIMING, [*values, comparable, a["mode"], a["slot"]], strict=True))


def gaps(log):
    """The rows of `premap.gaps` of each side, which lie beside the record. None when a file is missing or cut."""
    beside = [log.path.with_name(f"{log.record['case']}.rows-{key}.log") for key in "ab"]
    try:
        return [json.loads(path.read_bytes())["rows"].get("premap.gaps", []) for path in beside]
    except (OSError, ValueError, KeyError):
        return None


PARTS = {  # what `work.csv` gives of each side, and `totals.csv` sums
    "readers": "the dependency readers: Renovate, or those of Mercury",
    "fast": "the readers that need no container",
    "same_tools": "the tools that ended the same way on both sides, with the same releases",
    "step9": "the input of step 9, outside the clock of the pair",
}


WORK = (
    *("case", "class", "same_work", "repeat"),
    *(f"{side}_{part}_s" for part in PARTS for side in ("old", "mercury")),
    *("why", "first_downloaded"),
)
TOTALS = (
    *("subset", "runner", "part", "pairs", "reference_s", "candidate_s", "saving_percent"),
    *("reference_median", "candidate_median", "reference_p95", "candidate_p95", "faster"),
)


def seconds(record):
    """`PARTS` of each side, in seconds. None for what a record does not hold."""
    arms = record.get("arms")
    if not arms:
        return [{"readers": record[side].get("reader")} for side in ("before", "after")]
    took = {key: tools(arms[key]) for key in "ab"}

    def ended(key, name):
        return arms[key]["sources"][name][0], releases(arms[key], name)

    same = [name for name in took["a"].keys() & took["b"].keys() if ended("a", name) == ended("b", name)]

    def total(arm, counts):
        return sum(one[1] or 0 for name, one in arm["sources"].items() if counts(name))

    return [
        {
            "readers": total(arm, READERS.__contains__),
            "fast": total(arm, lambda name: name not in arm["programs"]) if "programs" in arm else None,
            "same_tools": sum(took[key][name] for name in same),
            "step9": (arm.get("step9") or {}).get("seconds"),
        }
        for key, arm in (("a", arms["a"]), ("b", arms["b"]))
    ]


def first_downloaded(record):
    """The shared programs that the first side of a pair downloaded and the second found: the first paid for them."""
    if "arms" not in record:
        return []
    first, second = (set(record["arms"][key]["engines_before"]) for key in record["order"])
    return sorted(second - first)


def work(rows, chosen):
    """Who took the seconds of each complete pair, and whether its two sides did the same work."""
    for _, row, log in complete(rows, chosen):
        sides = seconds(log.record)
        why = other_work(log.record, gaps(log))
        old, new = (side.get("same_tools") or 0 for side in sides)
        took = [None if side.get(part) is None else round(side[part], 3) for part in PARTS for side in sides]
        same = "" if why is None else int(not why)
        repeat = int(max(old, new) > (1 + NOISE) * min(old, new))
        told = [UNDECIDED if why is None else "; ".join(why), " ".join(first_downloaded(log.record))]
        yield dict(zip(WORK, [row["caso"], verdict(log.record)[0], same, repeat, *took, *told], strict=True))


def figures(measured, part="s"):
    """Sums, medians and nearest-rank 95th percentiles of some rows of a timing table, and over how many pairs."""
    pairs = [(row[f"old_{part}"], row[f"mercury_{part}"]) for row in measured]
    pairs = [(float(old), float(new)) for old, new in pairs if None not in (old, new)]
    if not pairs:
        return {"pairs": 0}
    old, new = zip(*pairs, strict=True)

    def p95(values):
        return sorted(values)[math.ceil(0.95 * len(values)) - 1]

    return {
        "pairs": len(pairs),
        "reference_s": round(sum(old), 3),
        "candidate_s": round(sum(new), 3),
        "saving_percent": round(100 * (1 - sum(new) / sum(old)), 1) if sum(old) else None,
        "reference_median": round(statistics.median(old), 3),
        "candidate_median": round(statistics.median(new), 3),
        "reference_p95": p95(old),
        "candidate_p95": p95(new),
        "faster": sum(b < a for a, b in pairs),
    }


def subsets(measured):
    """The pairs that count for each of the three questions: every one, those of the published rule, and those whose two
    sides did the same work."""
    return {
        "all": measured,
        "comparable": [row for row in measured if row["comparable"]],
        "same_work": [row for row in measured if row["same_work"] == 1],
    }


def totals(measured):
    """One row per subset, runner and part of the time. The empty runner is all of them together."""
    runners = sorted({row["runner"] for row in measured})
    for subset, pairs in subsets(measured).items():
        for runner in ["", *runners]:
            for part in ("s", "step3_s", "step4_s", *(f"{part}_s" for part in PARTS)):
                one = figures([row for row in pairs if runner in ("", row["runner"])], part)
                yield {"subset": subset, "runner": runner, "part": {"s": "steps_1_4"}.get(part, part[:-2]), **one}


def summary(rows, chosen, how, measured):
    """`measured` has a row for each complete pair, the one of `timing` and the one of `work` together."""
    phases = {row["caso"]: row["fase"] for row in rows}
    verdicts = {row["case"]: verdict(chosen[row["case"]].record) for row in measured}
    left_out = [case for case, (one, _) in verdicts.items() if one != "comparable"]
    drivers = [log.record.get("driver") or {"commit": "capture.py"} for log in chosen.values()]

    def split(name, values=()):
        return {
            value: figures([row for row in measured if name(row) == value])
            for value in sorted({*values, *map(name, measured)})
        }

    return {
        "cases": len(rows),
        "complete": len(measured),
        "not_complete": [
            {"case": case, "phase": phases[case], "state": one, "cause": cause}
            for case, (one, cause) in how.items()
            if one != "complete"
        ],
        "drivers": dict(collections.Counter(one["commit"] + " changed" * bool(one.get("changed")) for one in drivers)),
        "classes": dict(collections.Counter(verdict(log.record)[0] for log in chosen.values())),
        "not_comparable": [
            {"case": case, "class": verdicts[case][0], "reasons": verdicts[case][1]} for case in left_out
        ],
        # By the counts alone, as the class is. `same_work` reads the rows, where a record has them.
        "said_twice": [case for case in left_out if said_twice(*map(chosen[case].record.get, ("before", "after")))],
        "other_work": [
            {key: row[key] for key in ("case", "class", "why")} for row in measured if row["same_work"] == 0
        ],
        "work_undecided": sum(row["same_work"] == "" for row in measured),
        "repeat": [row["case"] for row in measured if row["repeat"]],
        "first_downloaded": [row["case"] for row in measured if row["first_downloaded"]],
        **{f"{name}_pairs": figures(pairs) for name, pairs in subsets(measured).items()},
        "by_runner": split(lambda row: row["runner"]),
        "by_phase": split(lambda row: phases[row["case"]], phases.values()),
        "by_order": split(lambda row: row["order_in_pair"]),
        "by_class": split(lambda row: row["class"]),
    }


FILLED = (
    *("stato", "sha_candidata", "runner_effettivo", "id_prova"),
    *("esito_passi_1_4", "esito_passo_9", "evidenza"),
)


def filled(rows, chosen, how):
    """The register with its own columns, those of the candidate filled in from the chosen records. They start empty:
    a register that an earlier collection filled in has what those records said."""
    for row in rows:
        case = row["caso"]
        one, cause = how[case]
        values = {**dict.fromkeys(FILLED, ""), "stato": WORDS[one]}
        if one != "missing":
            values["esito_passi_1_4"] = cause
        if case in chosen:
            path, name, record = chosen[case]
            runner = record.get("runner") or {"name": record["before"]["mode"], "slot": record["before"]["slot"]}
            pin = record["pins"].get("b") or {}
            arms = record.get("arms", {})
            collected = [
                f"{key}:{(arms[key].get('step9') or {}).get('state', 'not_run')}"
                for key in sorted(arms)
                if path.with_name(f"{case}.step9-{key}.log").is_file()
            ]
            values.update(
                sha_candidata=pin if isinstance(pin, str) else pin.get("commit", ""),
                runner_effettivo=runner["name"],
                id_prova=runner["slot"],
                esito_passi_1_4=WORDS[verdict(record)[0]] if one == "complete" else cause,
                esito_passo_9=" ".join(["dati", *collected]) if collected else "",
                evidenza=name,
            )
        yield {**row, **values}


def installed(arm):
    """The releases that the setup of each container installed."""
    return {(analyzer, one) for analyzer, container in arm["containers"].items() for one in container["installed"]}


def differences(rows, chosen):
    """One row per key, listed file, installed release or tool that one side alone has, or key that changed its sources,
    over the finished pairs. A tool has its seconds. The last column is the file that still holds a lost package for the
    candidate (`records.place`)."""
    for row in rows:
        case = row["caso"]
        record = chosen[case].record if case in chosen else {}
        for side, paths in record.get("inventory_changes", {}).items():
            if side not in ("before", "after"):  # the number of files of each side
                for path in paths:
                    yield case, "inventory", side, json.dumps([path], ensure_ascii=False), "", 1, ""
        for name, change in record.get("changes", {}).items():
            for side in ("lost", "added"):
                for key in change[side]:
                    yield case, f"facts.{name}", side, json.dumps(key, ensure_ascii=False), "", 1, ""
        for name, change in record.get("traced", {}).items():
            for side in ("lost", "added"):
                for entry in change[side]:
                    *key, sources, place = entry if isinstance(entry[-1], str) else [*entry, ""]
                    yield case, name, side, json.dumps(key, ensure_ascii=False), " ".join(sources), 1, place
            for key in change["unattributed"]:
                yield case, name, "unattributed", json.dumps(key, ensure_ascii=False), "", 1, ""
            for move, count in change["moved"].items():
                yield case, name, "moved", "", move, count, ""
        if record.get("state") == "complete":
            old, new = (record["arms"][key] for key in "ab")
            for side, only in (("lost", installed(old) - installed(new)), ("added", installed(new) - installed(old))):
                for one in sorted(only):
                    yield case, "installed", side, json.dumps(one), "", 1, ""
            for side, took, other in (("lost", tools(old), tools(new)), ("added", tools(new), tools(old))):
                for name in sorted(took.keys() - other.keys()):
                    yield case, "tool", side, json.dumps([name, took[name]]), "", 1, ""


def outcomes(rows, chosen):
    """What each complete pair failed on, as in the historical `outcomes.csv`: a source without a result, a major gap
    and a partial installation, with the count on both sides."""
    for _, row, log in complete(rows, chosen):
        a, b = log.record["before"], log.record["after"]
        for source in sorted({*a["errors"], *b["errors"]}):
            for one in sorted({x["errors"][source] for x in (a, b) if source in x["errors"]}):
                yield row["caso"], one, source, *(int(x["errors"].get(source) == one) for x in (a, b))
        for name in sorted({*a["partial"], *b["partial"]}):
            what, _, source = name.partition(" ")
            if what in MAJOR:
                yield row["caso"], what, source, *(x["partial"].get(name, 0) for x in (a, b))
        for root in sorted({*a["partial_installs"], *b["partial_installs"]}):
            yield row["caso"], "partial_install", root, *(x["partial_installs"].count(root) for x in (a, b))


def coverage(rows, chosen):
    for row in rows:
        for metric, counts in (chosen[row["caso"]].record.get("totals", {}) if row["caso"] in chosen else {}).items():
            yield row["caso"], metric, *counts


def table(path, header, rows, encoding="utf-8", end="\n"):
    with path.open("w", encoding=encoding, newline="") as handle:
        writer = csv.writer(handle, lineterminator=end)
        writer.writerow(header)
        writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("--register", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--main",
        action="append",
        default=[],
        metavar="CASE=PATH",
        help="the record that counts, by the end of its path",
    )
    parser.add_argument("--historical", action="store_true", help="the published pairs of .35 and .37, against their pins")
    parser.add_argument("logs", nargs="+", type=Path)
    given = parser.parse_args(argv)
    expected = HISTORICAL if given.historical else pins()
    main_records = dict(one.partition("=")[::2] for one in given.main)
    try:
        rows = register(given.register)
        pairs, unreadable, others = found(given.logs)
        chosen, rejected = choose(rows, pairs, expected, main_records)
    except Untrusted as error:
        print(error, file=sys.stderr)
        return 2
    given.out.mkdir(parents=True, exist_ok=True)
    how = states(rows, chosen, rejected, unreadable)
    times, parts = list(timing(rows, chosen)), list(work(rows, chosen))
    measured = [{**one, **two} for one, two in zip(times, parts, strict=True)]
    result = {
        **summary(rows, chosen, how, measured),
        "pins": expected,
        "main_records": main_records,
        "rejected": rejected,
        "attempts": list(attempts(pairs, chosen)),
        "unreadable_logs": unreadable,
        "other_logs": others,
    }
    (given.out / "summary.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    # Written as the register is, byte order mark and line ends included: a diff shows the cells filled in and no more.
    corpus = (row.values() for row in filled(rows, chosen, how))
    table(given.out / "corpus.csv", list(rows[0]), corpus, "utf-8-sig", "\r\n")
    table(given.out / "timing.csv", TIMING, (row.values() for row in times))
    table(given.out / "work.csv", WORK, (row.values() for row in parts))
    table(given.out / "totals.csv", TOTALS, ([row.get(name) for name in TOTALS] for row in totals(measured)))
    header = ("case", "metric", "old", "mercury", "only_old", "only_mercury")
    table(given.out / "coverage.csv", header, coverage(rows, chosen))
    table(given.out / "outcomes.csv", ("case", "kind", "source", "old", "mercury"), outcomes(rows, chosen))
    header = ("case", "kind", "change", "key", "sources", "count", "elsewhere")
    table(given.out / "differences.csv", header, differences(rows, chosen))
    print(f"{result['complete']} of {result['cases']} cases have a complete pair, {len(rejected)} records rejected")
    for name in ("all_pairs", "comparable_pairs", "same_work_pairs"):
        print(name, json.dumps(result[name]))
    for name, values in result["by_runner"].items():
        print("runner", name, json.dumps(values))
    for one in result["not_complete"][:20]:
        print("not complete:", one["case"], one["state"], one["cause"])
    return int(result["complete"] != result["cases"])


if __name__ == "__main__":
    sys.exit(main())
