"""Publish the shipped registry and the UI driver's target list as Markdown, without running a project."""
from __future__ import annotations

from collections import Counter
from html import escape
from itertools import groupby

from daodan.core import registry_build, service_registry
from daodan.core.dynamic import app

DESTINATION = service_registry.REGISTRY.parents[2] / "docs" / "reference" / "stack-catalog.md"


def _label(name: str) -> str:
    # Catalog names come from upstream. Keep them literal inside Markdown table cells.
    return escape(" ".join(name.split())).translate({ord(c): f"&#{ord(c)};" for c in r"\|`*_[]~"})


def catalog() -> str:
    registry = service_registry.load()
    surfaces = service_registry.surfaces()
    entries = sorted(registry["entries"], key=lambda e: (e["name"].casefold(), e["id"]))
    names = Counter(e["name"].casefold() for e in entries)
    missing = [e for e in entries if e["support"] == "none"]
    lines = [
        "# Stack Analyzer and UI catalog", "",
        "[← Supported technologies](../technology-support.md) · [Interfaces](#interfaces) · "
        "[Frameworks](#frameworks) · [Libraries](#libraries) · [Tools](#tools) · "
        "[Services](#services) · [Without detection](#without-detection)", "",
        f"Stack Analyzer `{registry['versions']['stack-analyser']}` has [rules](../../stack-analyzer/src/rules/) "
        f"for **{len(entries) - len(missing):,}** "
        f"of the **{len(entries):,}** entries in the [registry](../../daodan/data/service-registry.json). "
        "See [how this page is updated](service-registry.md#publishing-the-catalog).", "",
        "## Interfaces", "",
        f"**{len(surfaces)} technologies** declare one or more interface types. An active type means the "
        "[driver](../../daodan/core/dynamic/app.py) can launch a compatible project. "
        "See the [UI reader registry](../architecture/services/ui-agent/lettori.md#copertura-per-interfaccia) "
        "for tested controls and limitations by toolkit.", "",
        "| Interface | Launch support | Count | Technologies with an explicit UI tag |", "| --- | --- | ---: | --- |",
    ]
    for surface in registry_build.SURFACES:
        tagged = [_label(e["name"]) for e in entries if surface in surfaces.get(e["id"], ())]
        status = "Active" if surface in app.ACTIVE else "Deferred"
        lines.append(f"| `{surface}` | {status} | {len(tagged)} | {', '.join(tagged) or '—'} |")
    lines.extend([
        "", "Most web frameworks need no explicit tag. A start command or a [detected UI target](../../daodan/ui/README.md) "
        "can also identify the interface. With a model configured, the detector reports project targets in `ui.json`. "
        "See [what runs and what remains untested](../technology-support.md#interfaces-and-devices).",
        "", "## Reading the scores", "",
        "For frameworks and libraries, [registry support](service-registry.md#fields-daodans-code-decides) "
        "maps to 0% without a detection rule, 50% for detection alone and 100% with a dedicated reader. "
        "Follow the reader link to see which routes, events or styles it handles. A [planner card](planner-cards.md) "
        "gives launch guidance and adds no points. Tools and services are listed by detection only.", "",
    ])
    for category, title in (("framework", "Frameworks"), ("library", "Libraries")):
        group = [e for e in entries if e.get("category") == category]
        lines.extend([f"## {title}", "", f"{len(group)} entries. A dash means no dedicated entry in that column.", "",
                      "| Technology | Registry ID | Coverage | Reader | UI tags | Planner |",
                      "| --- | --- | ---: | --- | --- | --- |"])
        for entry in group:
            ident = entry["id"]
            score = {"full": "100%", "partial": "50%", "none": "0%"}[entry["support"]]
            reader = registry_build.READERS.get(ident)
            source = f"[{reader.split('/')[-1]}](../../daodan/core/{reader})" if reader else "—"
            tags = ", ".join(surfaces.get(ident, ())) or "—"
            card = f"[Card](../../daodan/core/{entry['card']})" if entry.get("card") else "—"
            lines.append(f"| {_label(entry['name'])} | `{ident}` | {score} | {source} | {tags} | {card} |")
        lines.append("")

    def directory(title: str, group: list[dict], description: str) -> None:
        lines.extend([f"## {title}", "", f"**{len(group):,} entries.** {description}", ""])
        for letter, items in groupby(group, key=lambda e: e["name"][0].upper() if e["name"][0].isalpha() else "0–9 / symbols"):
            labels = [_label(e["name"]) + (f" (`{e['id']}`)" if names[e["name"].casefold()] > 1 else "")
                      for e in items]
            lines.extend([f"**{letter}** · " + ", ".join(labels), ""])

    for category in ("tool", "service"):
        directory(category.title() + "s", [e for e in entries if e.get("category") == category and e["support"] != "none"],
                  "Stack Analyzer can recognize these. See [build support](build-tools/README.md) for execution.")
    directory("Without detection", missing, "These entries lack a detector, including names kept for older maps. "
              "See [open work](../technology-support.md#open-work) for proposed integrations.")
    return "\n".join(lines)


def publish() -> None:
    DESTINATION.write_text(catalog(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    publish()
