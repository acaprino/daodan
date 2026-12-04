"""The tables of the README from the results kept beside it: `python benchmarks/box-context/report.py`."""
from __future__ import annotations

import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"


def table(head: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    return "\n".join([*lines, *("| " + " | ".join(str(cell) for cell in row) + " |" for row in rows)])


def number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def context() -> str:
    rows, total = [], [0] * 4
    for one in json.loads((RESULTS / "context.json").read_text(encoding="utf-8"))["cases"]:
        single, parts, needed, where = one["single"], one["pieces"], one["needed"], one["where"]
        rows.append([f"`{one['case']}`", one["labels"], where["absent"], f"{single['covered']} in {number(single['chars'])}",
                     f"{parts['covered']} in {number(parts['chars'])} ({number(parts['calls'])} chiamate)",
                     f"{number(needed['chars'])} ({needed['calls']} chiamate) + indice {number(needed['index'])}"])
        total = [total[0] + one["labels"], total[1] + where["absent"], total[2] + single["covered"], total[3] + parts["covered"]]
    rows.append(["**Totale**", *total[:2], total[2], total[3], ""])
    return table(["Caso", "Comandi con riga", "In file fuori dallo snapshot", "Prompt unico: coperti in caratteri",
                  "Tutte le prove a pezzi: coperti in caratteri", "Solo i pezzi che servono"], rows)


def asked(models=("sonnet", "opus")) -> str:
    rows = []
    for model in models:
        ways = {}
        for way in ("single", "index"):
            path = RESULTS / f"ask-{way}-{model}.json"
            if path.is_file():
                ways[way] = {one["case"]: one for one in json.loads(path.read_text(encoding="utf-8"))["rows"]}
        for case in sorted(set().union(*ways.values()) if ways else ()):
            cells = [f"`{case}`", model]
            for way in ("single", "index"):
                one = ways.get(way, {}).get(case)
                cells += (["non misurato"] * 2 if one is None else [f"fallito: {one['failed'][:60]}", ""] if "failed" in one else
                          [f"{one['found']} / {one['labels']} ({one['answered']} dati, "
                           f"{one['gaps'].get('box_commands_dropped', 0)} scarti)",
                           f"{one['calls']} chiamate, {number(one['instruction'])} + {number(one['context'])}"])
            rows.append(cells)
    return table(["Caso", "Modello", "Prompt unico: trovati", "Costo: istruzione + contesto", "Indice: trovati",
                  "Costo: istruzione + contesto"], rows)


def split() -> str:
    rows = []
    for one in json.loads((RESULTS / "split.json").read_text(encoding="utf-8"))["cases"]:
        by_folder, by_community = one["folders"], one["communities"]
        rows.append([f"`{one['case']}`", number(one["files"]), number(one["imports"]),
                     f"{by_folder['groups']} gruppi, {by_folder['crossing']:.0%} tagliati, chiamata fino a "
                     f"{by_folder['largest_call_lines']} righe",
                     f"{by_community['groups']} gruppi, {by_community['crossing']:.0%} tagliati, chiamata fino a "
                     f"{by_community['largest_call_lines']} righe"])
    return table(["Caso", "File", "Import", "Cartelle", "Comunità"], rows)


if __name__ == "__main__":
    print(context(), asked(), split(), sep="\n\n")
