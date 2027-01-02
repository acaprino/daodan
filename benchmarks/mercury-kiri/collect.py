"""Put the records of a campaign together: the 254 cases of the register, what was measured and what is missing.

    python -B benchmarks/mercury-kiri/collect.py --register corpus-254.csv --out DIR LOGS [LOGS ...]

LOGS are folders, at any depth, with the `logs` artifacts of the workflow or the `--out` of `candidate.py`. The register
is the CSV with the columns `fase`, `caso` and `commit_progetto`. `--historical` reads the records of `capture.py`.

It writes the register filled in, `timing.csv` and `coverage.csv` with the columns of the historical tables,
`differences.csv` with one row per key, or per release of a program, that one side alone has, and `summary.json`. A case
without a valid pair keeps its row and its cause, and every sum says over how many pairs it goes. Exit code 0: every
case has a complete pair. 1: some has not. 2: nothing is written, because the register is another one or a case has two
records and nobody chose.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kiri_evidence import outcome  # noqa: E402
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


# The register is in Italian, and compares with its own historical columns.
WORDS = {
    "missing": "da_eseguire",
    "rejected": "rifiutato",
    "not_started": "non_avviato",
    "running": "interrotto",
    "incomplete": "incompleto",
    "complete": "completo",
    "comparable": "Confrontabile",
    "different_outcomes": "Esiti diversi",
    "source_missing": "Fonte mancante",
    "invalid": "Non valido",
}


class Untrusted(RuntimeError):
    """The register or the records leave a choice that only a person can make."""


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
    """The pair records below `folders` by case, one per content, and how many other logs lie beside them."""
    pairs, others = collections.defaultdict(dict), 0
    for path in sorted({path for folder in folders for path in folder.rglob("*.log")}):
        data = path.read_bytes()
        try:
            record = json.loads(data)
        except ValueError:
            record = None
        schema = record.get("schema") if isinstance(record, dict) else None
        if schema == SCHEMA or (
            isinstance(record, dict) and not schema and {"case", "pins", "before"} <= record.keys()
        ):
            pairs[record["case"]].setdefault(data, (path, record))
        else:
            others += 1
    return {case: list(one.values()) for case, one in pairs.items()}, others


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
    return None


def choose(rows, pairs, expected, main):
    """One record per case at most. Two valid ones need an explicit choice: taking the better would be a selection."""
    commits = {row["caso"]: row["commit_progetto"] for row in rows}
    chosen, rejected, open_choices = {}, [], []
    for case, attempts in sorted(pairs.items()):
        valid = []
        for path, record in attempts:
            why = refusal(record, commits[case], expected) if case in commits else "not in the register"
            if why:
                rejected.append({"case": case, "log": path.as_posix(), "cause": why})
            else:
                valid.append((path, record))
        if case in main:
            valid = [one for one in valid if one[0].as_posix().endswith(Path(main[case]).as_posix())]
        if len(valid) > 1 or (case in main and not valid):
            open_choices.append(f"{case}: {' '.join(path.as_posix() for path, _ in attempts)}")
        elif valid:
            chosen[case] = valid[0]
    if unknown := sorted(main.keys() - pairs.keys()):
        open_choices.append(f"--main names cases without a record: {' '.join(unknown)}")
    if open_choices:
        raise Untrusted("choose one record with --main CASE=PATH for\n  " + "\n  ".join(open_choices))
    return chosen, rejected


def state(record):
    return record.get("state", "complete")  # the historical driver only wrote complete pairs


def kind(record):
    return record["class"] if "class" in record else outcome(record["before"], record["after"])[0]


def states(rows, chosen, rejected):
    """How each case of the register stands, and the first cause that kept it from a complete pair."""
    refused = {one["case"]: one["cause"] for one in reversed(rejected)}
    result = {}
    for case in (row["caso"] for row in rows):
        if case in chosen:
            record = chosen[case][1]
            stopped = f"stopped during {record['phase']}" if record.get("phase") else None
            result[case] = state(record), record.get("cause") or stopped
        else:
            result[case] = ("rejected", refused[case]) if case in refused else ("missing", "no record")
    return result


def timing(rows, chosen):
    """A row per complete pair, as in the historical `timing.csv`. `order` is the case's index in the register."""
    for number, row in enumerate(rows, 1):
        _, record = chosen.get(row["caso"], (None, None))
        if record is None or state(record) != "complete":
            continue
        a, b = record["before"], record["after"]
        first = "old-first" if record["order"] == "ab" else "mercury-first"
        seconds = [one[name] for name in ("s", "stack", "modules") for one in (a, b)]
        values = [number, row["caso"], row["commit_progetto"], first, *seconds]
        yield dict(zip(TIMING, [*values, int(kind(record) == "comparable"), a["mode"], a["slot"]], strict=True))


def figures(measured):
    """Sums, medians and nearest-rank 95th percentiles of some rows of a timing table, and over how many pairs."""
    if not measured:
        return {"pairs": 0}
    old, new = ([float(row[name]) for row in measured] for name in ("old_s", "mercury_s"))

    def p95(values):
        return sorted(values)[math.ceil(0.95 * len(values)) - 1]

    return {
        "pairs": len(measured),
        "reference_s": round(sum(old), 3),
        "candidate_s": round(sum(new), 3),
        "saving_percent": round(100 * (1 - sum(new) / sum(old)), 1),
        "reference_median": round(statistics.median(old), 3),
        "candidate_median": round(statistics.median(new), 3),
        "reference_p95": p95(old),
        "candidate_p95": p95(new),
        "faster": sum(b < a for a, b in zip(old, new, strict=True)),
    }


def summary(rows, chosen, rejected, others, expected, main):
    measured = list(timing(rows, chosen))
    phases = {row["caso"]: row["fase"] for row in rows}
    how = states(rows, chosen, rejected)

    def split(name):
        return {
            value: figures([row for row in measured if name(row) == value]) for value in sorted({*map(name, measured)})
        }

    drivers = [record.get("driver") or {"commit": "capture.py"} for _, record in chosen.values()]
    return {
        "cases": len(rows),
        "complete": len(measured),
        "not_complete": [
            {"case": case, "phase": phases[case], "state": one, "cause": cause}
            for case, (one, cause) in how.items()
            if one != "complete"
        ],
        "rejected": rejected,
        "main_records": main,
        "other_logs": others,
        "pins": expected,
        "drivers": dict(collections.Counter(one["commit"] + " changed" * bool(one.get("changed")) for one in drivers)),
        "classes": dict(collections.Counter(kind(record) for _, record in chosen.values())),
        "all_pairs": figures(measured),
        "comparable_pairs": figures([row for row in measured if row["comparable"]]),
        "by_runner": split(lambda row: row["runner"]),
        "by_phase": split(lambda row: phases[row["case"]]),
        "by_order": split(lambda row: row["order_in_pair"]),
    }


def filled(rows, chosen, rejected):
    """The register with its own columns, those of the candidate filled in from the chosen records."""
    how = states(rows, chosen, rejected)
    for row in rows:
        case = row["caso"]
        one, cause = how[case]
        values = {"stato": WORDS[one], "esito_passi_1_4": "" if one == "missing" else cause}
        if case in chosen:
            path, record = chosen[case]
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
                esito_passi_1_4=WORDS[kind(record)] if one == "complete" else cause,
                esito_passo_9=" ".join(["dati", *collected]) if collected else "",
                evidenza=path.as_posix(),
            )
        yield {**row, **values}


def installed(arm):
    """The releases that the setup of each container installed."""
    return {(analyzer, one) for analyzer, container in arm["containers"].items() for one in container["installed"]}


def differences(rows, chosen):
    """One row per key or installed release that one side alone has, or key that changed its sources, over the finished
    pairs. The last column is the file that still holds a lost package for the candidate (`records.place`)."""
    for row in rows:
        case = row["caso"]
        record = chosen[case][1] if case in chosen else {}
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
            a, b = (installed(record["arms"][key]) for key in "ab")
            for side, only in (("lost", a - b), ("added", b - a)):
                for one in sorted(only):
                    yield case, "installed", side, json.dumps(one), "", 1, ""


def coverage(rows, chosen):
    for row in rows:
        for metric, counts in (chosen[row["caso"]][1].get("totals", {}) if row["caso"] in chosen else {}).items():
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
    parser.add_argument("--historical", action="store_true", help="the records of capture.py, against its own pins")
    parser.add_argument("logs", nargs="+", type=Path)
    given = parser.parse_args(argv)
    expected = HISTORICAL if given.historical else pins()
    main_records = dict(one.partition("=")[::2] for one in given.main)
    try:
        rows = register(given.register)
        pairs, others = found(given.logs)
        chosen, rejected = choose(rows, pairs, expected, main_records)
    except Untrusted as error:
        print(error, file=sys.stderr)
        return 2
    given.out.mkdir(parents=True, exist_ok=True)
    result = summary(rows, chosen, rejected, others, expected, main_records)
    # Written as the register is, byte order mark and line ends included: a diff shows the cells filled in and no more.
    corpus = (row.values() for row in filled(rows, chosen, rejected))
    table(given.out / "corpus.csv", list(rows[0]), corpus, "utf-8-sig", "\r\n")
    table(given.out / "timing.csv", TIMING, (row.values() for row in timing(rows, chosen)))
    header = ("case", "metric", "old", "mercury", "only_old", "only_mercury")
    table(given.out / "coverage.csv", header, coverage(rows, chosen))
    header = ("case", "kind", "change", "key", "sources", "count", "elsewhere")
    table(given.out / "differences.csv", header, differences(rows, chosen))
    (given.out / "summary.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{result['complete']} of {result['cases']} cases have a complete pair, {len(rejected)} records rejected")
    for name in ("all_pairs", "comparable_pairs"):
        print(name, json.dumps(result[name]))
    for name, values in result["by_runner"].items():
        print("runner", name, json.dumps(values))
    for one in result["not_complete"][:20]:
        print("not complete:", one["case"], one["state"], one["cause"])
    return int(result["complete"] != result["cases"])


if __name__ == "__main__":
    sys.exit(main())
