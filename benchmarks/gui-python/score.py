"""The measures of the Python GUI benchmark, from the shards of a corpus run (`kiri-corpus-*.json` of
`benchmarks/module-runtime/corpus.py` with `KIRI_CATALOGUE="examples benchmarks/gui-python/cases"`) and the references of the cases.

    python benchmarks/gui-python/score.py RUN_FOLDER [--base BASE_FOLDER]

For each case of `corpus.json`: whether the pre-map found a desktop start the reference states (`avvio_locale`) and
gave it the desktop surface (`superficie_locale`), the same for the model's commands when the run had the discovery
(`avvio_modello`, `superficie_modello`; `non_misurato`, with `causa_modello`, where the model did not answer),
whether an app was ready with the window the case names (`finestra`: `sua`, `altra` for a ready app whose window is
not the case's, `no`), the cause when it was not, and the desktop surface given to a start the reference states as no
window, or to any start of a case without one (`falsi_desktop`), and the calls the recorder gave of the start of the
ready windows (`chiamate_avvio`, the apps' `startup`), and what the window reader gave of them where it ran
(`elementi_letti`, `controlli`: the apps' `read` and `controls`), and what the presses of those controls gave
(`premuti`, `con_chiamate`: the `pressed` and `recorded` of the apps' `explored`, the second being the presses whose
interval held calls of the project; `per_azione`, the same two by the action the reader pressed with, and `falliti`,
the failed presses by their reason, from the row's `presses`). With `--base`, the cases ready with their window in the base
run and not in this one, measured in both (`regressioni`). A case blocked before Daodan acted on it (its checkout,
the sandbox, the model) is not measured. It reads JSON only: nothing of a project runs here.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CATALOGUE = "examples benchmarks/gui-python/cases"
sys.path.insert(0, str(ROOT / "benchmarks" / "module-runtime"))
from plan import catalogue  # noqa: E402

NOT_READY = ("app_not_started", "not_ready", "display_failed", "build_failed", "restore_failed",
             "module_environment_failed", "module_test_failed", "no_start_command", "memory_limit_reached",
             "app_port_in_use", "port_not_declared", "module_test_unresolved")
# A case blocked before Daodan acted on it (`modal_corpus`'s phases) is not measured: it leaves both sides of a comparison.
UNMEASURED = ("checkout", "sandbox", "waiting_for_model", "inference")
# The states of a delegated task (`delegated_tasks`) whose model gave no answer to measure.
MODEL_UNANSWERED = ("failed", "missing")


def rows(folder: Path) -> dict[str, dict]:
    """The projects of a run's shards (`kiri-corpus-<shard>.json`, at any depth of `folder`), each once."""
    found = {}
    for path in sorted(Path(folder).rglob("kiri-corpus-*.json")):  # `gh run download` puts each in its folder
        for name, row in json.loads(path.read_text(encoding="utf-8"))["projects"].items():
            if name in found:
                raise ValueError(f"{path.name}: {name} is in two shards")
            found[name] = row
    return found


def _words(one: dict) -> tuple[str, tuple[str, ...]]:
    return (one.get("root") or "."), tuple(one.get("argv") or ())


def _model_starts(row: dict) -> list[dict]:
    return [one for one in ((row.get("discovery") or {}).get("output") or {}).get("commands") or ()
            if one.get("kind") == "starts"]


def handlers(row: dict, recorded: int) -> dict:
    """Only intersection by declaration ID within one shard. Older runs have no IDs to compare."""
    graph = (row.get("link_calls") or {}).get("handlers")
    if not graph or "sites" not in graph:
        return {}
    by_toolkit: dict[str, set[str]] = {}
    for site in graph["sites"]:
        by_toolkit.setdefault(site["tech"], set()).add(site["id"])
    found = set().union(*by_toolkit.values())
    intervals = [set(one.get("joined", ())) for one in row.get("presses", ())
                 if one.get("state") == "pressed" and one.get("recorded")]
    if len(intervals) != recorded:
        raise ValueError("the press records do not account for the recorded intervals")
    seen = found.intersection(set().union(*intervals))
    written = {site["id"] for site in graph["sites"] if site.get("symbol") == site["id"]}  # a lambda is its own declaration
    return {"gestori": {"distinti": len(found), "per_toolkit": {k: len(v) for k, v in by_toolkit.items()},
                        "raggiunti": len(seen), "non_raggiunti": len(found - seen),
                        "pressioni_con_gestore": sum(bool(found & ids) for ids in intervals),
                        "senza_join": intervals.count(set()), "dubbi": graph["doubt"],
                        "scritti": {"distinti": len(written), "raggiunti": len(written & seen)}}}


def case(row: dict | None, references: list[dict], window: str | None, negative: bool = False) -> dict:
    """One case's measures from its row (None: not measured) and the starts of its reference; in a case with no
    window (`negative`) every desktop start is a false one."""
    if row is None:
        return {"esito": "non_misurato"}
    if row.get("state") == "blocked" and row.get("phase") in UNMEASURED:
        return {"esito": "non_misurato", "causa": f"{row['phase']}: {row.get('cause') or ''}"[:300]}
    desktop = {_words(one) for one in references if one.get("surface") == "desktop"}
    other = {_words(one) for one in references if one.get("surface") != "desktop"} - desktop

    def found(starts: list[dict]) -> tuple[str, str]:
        hit = [one for one in starts if _words(one) in desktop]
        if not hit:
            return "no", "-"
        return "si", "si" if any(one.get("surface") == "desktop" for one in hit) else "no"

    local, local_surface = found(row.get("starts") or [])
    model = _model_starts(row)
    asked = row.get("discovery")
    # a model that did not answer (`failed`, `missing`: the gateway down, a timeout) measured nothing of the case
    unanswered = asked is not None and asked.get("state") in MODEL_UNANSWERED
    measured = asked is not None and not unanswered
    model_found, model_surface = found(model) if measured else ("non_misurato" if unanswered else "-", "-")
    false = sorted({" ".join(_words(one)[1]) for one in [*(row.get("starts") or ()), *(model if measured else ())]
                    if one.get("surface") == "desktop" and (negative or _words(one) in other)})
    ready = [app for app in row.get("apps") or () if app.get("state") == "ready" and app.get("window")]
    titles = [str(app["window"].get("title") or "") for app in ready]
    own = bool(window) and any(window.casefold() in title.casefold() for title in titles)
    shown = "sua" if own else "altra" if titles else "no"
    cause = None
    if shown != "sua":
        cause = row.get("cause") or next((f"{gap['kind']}: {gap.get('detail') or ''}".strip(": ")
                                          for gap in row.get("gaps") or () if gap.get("kind") in NOT_READY), None)
        if cause is None and titles:
            cause = f"finestra «{titles[0]}»"
    startup = sum(app.get("startup") or 0 for app in ready)
    read = [app for app in ready if type(app.get("read")) is int]  # the window reader ran (`window_reader.py`)
    pressed = [app["explored"] for app in ready if isinstance(app.get("explored"), dict)]  # `pressWindow`, `app.cjs`
    recorded = sum(one.get("recorded") or 0 for one in pressed)
    by_action, failed = {}, {}
    for one in row.get("presses") or ():  # each press that was tried (`modal_corpus._presses`)
        if one.get("state") == "pressed":
            counted = by_action.setdefault(str(one.get("action")), {"premuti": 0, "con_chiamate": 0})
            counted["premuti"] += 1
            counted["con_chiamate"] += bool(one.get("recorded"))
        else:
            failed[str(one.get("reason"))] = failed.get(str(one.get("reason")), 0) + 1
    return {"esito": row.get("state"), "avvio_locale": local, "superficie_locale": local_surface,
            "avvio_modello": model_found, "superficie_modello": model_surface, "finestra": shown,
            "chiamate_avvio": startup,
            **({"elementi_letti": sum(app["read"] for app in read),
                "controlli": sum(app.get("controls") or 0 for app in read)} if read else {}),
            **({"premuti": sum(one.get("pressed") or 0 for one in pressed), "con_chiamate": recorded} if pressed else {}),
            **(handlers(row, recorded) if own else {}),
            **({"per_azione": by_action} if by_action else {}), **({"falliti": failed} if failed else {}),
            **({"titoli": titles} if titles else {}), **({"causa": cause[:300]} if cause else {}),
            **({"causa_modello": "; ".join(f"{gap['kind']}: {gap.get('detail') or ''}".strip(": ")
                                           for gap in asked.get("gaps") or ())[:300] or asked.get("state")}
               if unanswered else {}),
            **({"falsi_desktop": false} if false else {})}


def score(run: Path, base: Path | None = None, root: Path = ROOT) -> dict:
    corpus = json.loads((root / "benchmarks/gui-python/corpus.json").read_text(encoding="utf-8"))["cases"]
    folders = catalogue(root, CATALOGUE)
    if unknown := set(corpus) - folders.keys():
        raise ValueError(f"cases without a folder: {', '.join(sorted(unknown))}")
    measured = rows(run)
    cases = {}
    for name, about in sorted(corpus.items()):
        commands = json.loads((folders[name] / "commands.json").read_text(encoding="utf-8"))["commands"]
        references = [one for one in commands if one.get("kind") == "starts"]
        cases[name] = {"toolkit": about["toolkit"], "ruolo": about["role"],
                       **case(measured.get(name), references, about.get("window"), about["role"] == "negative")}
    gui = [one for one in cases.values() if one["ruolo"] != "negative" and one["esito"] != "non_misurato"]
    totals = {
        "casi_gui": len(gui),
        "avvio_locale": sum(one["avvio_locale"] == "si" for one in gui),
        "superficie_locale": sum(one["superficie_locale"] == "si" for one in gui),
        "avvio_modello": sum(one["avvio_modello"] == "si" for one in gui),
        "superficie_modello": sum(one["superficie_modello"] == "si" for one in gui),
        "finestra_sua": sum(one["finestra"] == "sua" for one in gui),
        "finestra_altra": sum(one["finestra"] == "altra" for one in gui),
        "falsi_desktop": sum(len(one.get("falsi_desktop", ())) for one in cases.values()),
        "toolkit_con_chiamate": sorted({one["toolkit"] for one in gui if one.get("chiamate_avvio")}),
        "toolkit_con_controlli": sorted({one["toolkit"] for one in gui if one.get("controlli")}),
        "toolkit_con_pressioni": sorted({one["toolkit"] for one in gui if one.get("con_chiamate")}),
        "non_misurati": sorted(name for name, one in cases.items() if one["esito"] == "non_misurato"),
        "modello_non_misurati": sorted(name for name, one in cases.items()
                                       if one.get("avvio_modello") == "non_misurato"),
    }
    if any("gestori" in one for one in gui):
        totals["casi_con_gestori_non_raggiunti"] = [
            name for name, one in cases.items() if one.get("gestori", {}).get("non_raggiunti")]
    result = {"casi": cases, "totali": totals}
    if base is not None:
        before = score(base, root=root)["casi"]
        result["regressioni"] = sorted(name for name, one in cases.items()  # a case measured on both sides only
                                       if before.get(name, {}).get("finestra") == "sua" and one.get("finestra") != "sua"
                                       and one["esito"] != "non_misurato")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run", type=Path)
    parser.add_argument("--base", type=Path)
    args = parser.parse_args()
    print(json.dumps(score(args.run, args.base), indent=1, ensure_ascii=False))
