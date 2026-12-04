"""The tables of the README from the results kept beside it: `python benchmarks/box-context/report.py`."""
from __future__ import annotations

import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
PIECES = (6_000, 24_000, 60_000)  # the characters of a call
GROUPS = (60, 240, 600)  # the files of a group: a line a file, 100 characters a line


def table(head: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    return "\n".join([*lines, *("| " + " | ".join(str(cell) for cell in row) + " |" for row in rows)])


def number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def kept(name: str, key: str) -> dict:
    path = RESULTS / name
    return {one["case"]: one for one in json.loads(path.read_text(encoding="utf-8"))[key]} if path.is_file() else {}


def context() -> str:
    by_piece = {piece: kept(f"context-{piece}.json", "cases") for piece in PIECES}
    rows, total = [], {}
    for case, first in by_piece[PIECES[0]].items():
        cells = [f"`{case}`", first["labels"], first["where"]["absent"],
                 f"{first['single']['covered']} in {number(first['single']['chars'])}"]
        for key, value in (("labels", first["labels"]), ("absent", first["where"]["absent"]), ("single", first["single"]["covered"])):
            total[key] = total.get(key, 0) + value
        for piece, cases in by_piece.items():
            one = cases.get(case)
            if one is None:
                cells.append("non misurato")
                continue
            total[piece] = total.get(piece, 0) + one["pieces"]["covered"]
            cells.append(f"{one['pieces']['covered']}; tutte {number(one['pieces']['calls'])} chiamate; servono "
                         f"{one['needed']['calls']} ({number(one['needed']['chars'])})")
        rows.append(cells)
    rows.append(["**Totale**", total["labels"], total["absent"], total["single"], *(total.get(piece, "") for piece in PIECES)])
    return table(["Caso", "Comandi con riga", "In file fuori dallo snapshot", "Prompt unico: coperti in caratteri",
                  *(f"Pezzi da {number(piece)}: coperti; chiamate" for piece in PIECES)], rows)


def asked(model: str = "sonnet") -> str:
    ways = {"Prompt unico": kept(f"ask-single-{model}.json", "rows"),
            **{f"Indice, {number(piece)}": kept(f"ask-index-{piece}-{model}.json", "rows") for piece in PIECES}}
    ways = {name: rows for name, rows in ways.items() if rows}
    cases = sorted(set().union(*ways.values())) if ways else []
    rows, total = [], {name: [0, 0, 0, 0, 0, 0] for name in ways}
    for case in cases:
        cells = [f"`{case}`"]
        for name, found in ways.items():
            one = found.get(case)
            if one is None or "failed" in one:
                cells.append("non misurato" if one is None else f"fallito: {one['failed'][:50]}")
                continue
            sent = one["instruction"] + one["context"]
            cells.append(f"{one.get('placed', '?')} / {one['labels']} ({one['found']} a parole); {one['calls']} chiamate, "
                         f"{number(sent)}")
            total[name] = [left + right for left, right in zip(total[name], (
                one.get("placed", 0), one["labels"], one["found"], one["calls"], sent, 1))]
        rows.append(cells)
    rows.append(["**Totale**", *(f"{placed} / {labels} ({found} a parole); {calls} chiamate, {number(sent)} ({count} casi)"
                                 for placed, labels, found, calls, sent, count in total.values())])
    return table(["Caso", *(f"{name}: trovati per riga; costo in caratteri" for name in ways)], rows)


def split() -> str:
    by_group = {group: kept(f"split-{group}.json", "cases") for group in GROUPS}
    rows = []
    for case, first in by_group[GROUPS[0]].items():
        cells = [f"`{case}`", number(first["files"]), number(first["imports"])]
        for cases in by_group.values():
            one = cases.get(case)
            cells.append("non misurato" if one is None else
                         f"{one['folders']['crossing']:.0%} / {one['communities']['crossing']:.0%}; "
                         f"{one['communities']['groups']} gruppi, fino a {one['communities']['largest_call_lines']} righe")
        rows.append(cells)
    return table(["Caso", "File", "Import", *(f"Gruppi da {group}: tagliati cartelle / comunità; comunità" for group in GROUPS)],
                 rows)


if __name__ == "__main__":
    print(context(), asked(), split(), sep="\n\n")
