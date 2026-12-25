#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""Build the registry of external services and projects from public catalogs. A development tool.

Sources, at fixed versions: the catalogue of rules of the stack-analyser release Daodan runs (`stack_analyser.catalogue`:
id, name, type and hosts of each rule; derived from Specfy's stack-analyser (MIT)), which makes the register of names and
leaves the recognizing to the release; the marks of Simple Icons (CC0), joined by name and written, clean, as one SVG
per entry in `data/marks/ID.svg` (the entry's `mark`), and the official marks of the services Simple Icons lacks
(`add-mark`: the owner's file, its URL, the day and its terms, or with `--own` a drawing of Daodan's, kept in the
additions and in REGISTRY-NOTICES.md);
the entries of the CNCF Landscape (CC BY 4.0) with name, category and site;
the brands of Rune Icons Brands, joined by name like Simple Icons: the site an entry lacks, and the mark it still lacks
after the two above (each mark under the licence the package lists for it; the owner's decision of 29 November 2026:
taken as they are, to be drawn again by Daodan); and
`registry-additions.json`, what the catalogs lack: a name, a site, a category, the surface of a framework or toolkit that
decides it (`surface`, one of `SURFACES`, or a list of them for one that targets several), a mark, the name of the
CNCF item that is the entry when the two write it otherwise (`cncf`), the Rune brand that is the entry when the names
differ (`rune`, its slug, or false for none). Every new mark is drawn in Daodan's tile (`tile`). An entry has no signs:
what a project shows is the release's, and the additions may not hold any. Daodan's own code decides two fields
(`apply_own_fields`): how far it supports the entry (`support`) and, for a technology with a planner card, the
expert that holds it (`card`).

    python registry_build.py build --out FILE [--cache DIR]
    python registry_build.py check FILE        # also the marks beside FILE: each file named, clean, none left over
    python registry_build.py marks [--registry FILE] [--additions FILE] [--cache DIR]
    python registry_build.py add-mark ID SVG (--url URL [--terms URL] | --own)
    python registry_build.py add-package-mark ID ZIP --url URL --member PATH --terms URL
"""
from __future__ import annotations

import argparse
import io
import json
import mimetypes
import os
import re
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

SCHEMA = "daodan/service-registry/v1"
ADDITIONS_SCHEMA = "daodan/registry-additions/v1"
DATA = SCRIPT_DIR.parent / "data"
SOURCES = ("stack-analyser", "simple-icons", "cncf-landscape", "rune-brands", "additions")
KINDS = ("service", "project")
CATEGORIES = ("framework", "library", "tool", "service")
# What `run_and_observe` runs an app on (`07-run-and-observe.md`, «Active surfaces»): an entry's `surface`, from
# the additions, only on the frameworks and toolkits that decide it, a list on one that targets several by nature (a
# Capacitor app is a page wrapped for Android); an app none of them decides, started at an HTTP address, is `web`.
# `ios` stays deferred-only (macOS/iOS are outside Linux containers) so a declared iOS target emits a gap instead of silence.
SURFACES = ("web", "webview", "desktop", "tui", "android", "ios", "windows")
SUPPORT = ("full", "partial", "none")  # an entry's `support`, written by `support`
# A framework or library Daodan reads beyond recognizing it, and the module of the reader, from `core/`: the framework's own tool
# for its routes or the events of its templates (`entry_points.FRAMEWORK_SOURCES`, `entry_points.TEMPLATE_SOURCES`), its compiler
# for the styles of its components, the project's Tailwind for its utilities. A source of `entry_points.SOURCES` named here runs only
# for an id of it the stack found (`entry_points._chosen`).
READERS = {"angular": "entry_points/angular.py", "astro": "entry_points/astro.py", "nextjs": "entry_points/nextjs.py",
           "nuxtjs": "entry_points/nuxt.py", "reactrouterdom": "entry_points/react_router.py", "remixrun": "entry_points/react_router.py",
           "sveltejs": "indexers/css_svelte.py", "sveltekit": "entry_points/sveltekit.py",
           "tailwind": "indexers/css_tailwind.py", "vue": "indexers/css_vue.py"}

# Defined above so modules importing `SURFACES` or `READERS` never cycle through `container` -> `entry_points`.
from daodan.core import preparation, service_registry  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from daodan.core.container import Gap  # noqa: E402
from daodan.core.languages._treesitter import get_parser, load_failure, node_text, query_captures  # noqa: E402
from daodan.core.mark_svg import SVG, clean_svg, safe_member  # noqa: E402
MIN_ENTRIES = 1000
MARKS = "marks"  # the folder of the marks, beside the registry: one SVG per entry, named by the entry's id
MARK_PATH = re.compile(rf"{MARKS}/[a-z0-9][a-z0-9._-]*\.svg")
SIMPLE_ICONS = ("simple-icons", "16.37.0")
RUNE_BRANDS = ("runeicons-brands", "0.1.0")
_MARK_VERSIONS = {"simple-icons": SIMPLE_ICONS[1], "rune-brands": RUNE_BRANDS[1]}
CNCF_COMMIT = "75b47639d132b3a7afa31ecc84a90f61b8072dd6"
AGENT = "daodan-registry-build"
ECOSYSTEMS = stack_analyser.ECOSYSTEMS
# stack-analyser technology types, as node types; the ones not here are projects of type `altro`.
SERVICE_TYPES = {"db": "database", "storage": "database", "queue": "coda", "messaging": "coda",
                 "auth": "autenticazione", "payment": "gateway"}
SERVICES = {"ai", "analytics", "api", "app", "automation", "ci", "cloud", "cms", "collaboration", "communication",
            "crm", "etl", "hosting", "maps", "monitoring", "network", "notification", "saas", "security"}
CNCF_TYPES = {"Database": "database", "Vector Database": "database", "Cloud Native Storage": "database",
              "Streaming & Messaging": "coda", "API Gateway": "gateway", "Gateway": "gateway",
              "Key Management": "autenticazione"}
CNCF_HOSTED = {"Certified Kubernetes - Hosted", "PaaS/Container Service", "Hosted Platform", "Hosted Platforms"}
CNCF_SKIPPED = {"CNCF Members", "Special"}  # companies and certified vendors, not services or projects


# ---------------------------------------------------------------- support

def support(entry: dict) -> str:
    """Support is `none` without a detector, including compatibility names kept for reading older maps.
    A service or a tool asks only to be recognized, and is `full` with a rule: the graph has its node and the arrows
    to it. A framework or a library is `full` when a reader of `READERS` reads how the project uses it (its routes,
    its templates, its styles), `partial` when it is recognized and nothing more."""
    if "stack-analyser" not in entry["from"] or entry.get("catalogue_only"):
        return "none"
    return "partial" if entry.get("category") in ("framework", "library") and entry["id"] not in READERS else "full"


def cards() -> dict[str, str]:
    """The planner card of each technology that has one: the expert whose `PLANNING` holds it, from `core/`
    (`docs/reference/planner-cards.md`). An entry's `card` links it."""
    return {key: f"preparation/{Path(expert.__file__).name}"
            for expert in preparation.TECHNOLOGIES.values() for key in getattr(expert, "PLANNING", {})}


def apply_own_fields(entries: dict[str, dict]) -> None:
    """The fields Daodan's own code decides, in place: `support` (`support`) and, where one exists, `card` (`cards`)."""
    planned = cards()
    for entry in entries.values():
        entry["support"] = support(entry)
        if entry["id"] in planned:
            entry["card"] = planned[entry["id"]]
        else:
            entry.pop("card", None)


# ---------------------------------------------------------------- check

def check(value: object, data: Path | None = None, additions: list[dict] | None = None) -> list[str]:
    """What breaks the registry's rules, one line each; empty when it holds.

    With `data`, the folder that holds the registry, the marks it names must be there, clean, and no other. With
    `additions`, their records: none may hold signs, which are the release's."""
    from daodan.core import flows

    if not isinstance(value, dict) or value.get("schema") != SCHEMA or not isinstance(value.get("entries"), list):
        return [f"the registry is {SCHEMA} with a list of entries"]
    problems, seen, planned = [], set(), cards()
    if len(value["entries"]) < MIN_ENTRIES:
        problems.append(f"{len(value['entries'])} entries, at least {MIN_ENTRIES} wanted")
    for entry in value["entries"]:
        ident = entry.get("id")
        if ident in seen:
            problems.append(f"{ident}: the id repeats")
        seen.add(ident)
        if not isinstance(entry.get("name"), str) or not entry["name"].strip():
            problems.append(f"{ident}: no name")
        if entry.get("kind") not in KINDS:
            problems.append(f"{ident}: kind is one of {', '.join(KINDS)}")
        if entry.get("category") is not None and entry.get("category") not in CATEGORIES:
            problems.append(f"{ident}: category is one of {', '.join(CATEGORIES)}")
        given = entry.get("surface")
        listed = given if isinstance(given, list) else [given]  # one surface, or the several a technology targets
        if "surface" in entry and not (listed and len(set(map(str, listed))) == len(listed)
                                       and all(isinstance(one, str) and one in SURFACES for one in listed)):
            problems.append(f"{ident}: surface is one of {', '.join(SURFACES)}, or a list of them")
        if entry.get("type") not in flows.NODE_TYPES:
            problems.append(f"{ident}: type is one of {', '.join(flows.NODE_TYPES)}")
        if "signs" in entry:
            problems.append(f"{ident}: no signs, the rules are Stack Analyzer's")
        if "support" in entry and entry.get("from") and entry["support"] != support(entry):
            problems.append(f"{ident}: support is {support(entry)}, what its rule, its category and READERS give")
        if entry.get("card") != planned.get(ident):
            problems.append(f"{ident}: card is {planned[ident]}, the expert whose PLANNING holds it" if ident in planned
                            else f"{ident}: no card, no expert's PLANNING holds one")
        hosts = entry.get("hosts")
        if "hosts" in entry and not (isinstance(hosts, list) and hosts and all(isinstance(h, str) and h for h in hosts)):
            problems.append(f"{ident}: hosts are a list of at least one host")
        if not entry.get("from") or not set(entry["from"]) <= set(SOURCES):
            problems.append(f"{ident}: from names one or more of {', '.join(SOURCES)}")
        mark, package = entry.get("mark"), entry.get("mark_source")
        if mark is not None and not (isinstance(mark, str) and MARK_PATH.fullmatch(mark)):
            problems.append(f"{ident}: mark is null or a file like {MARKS}/NAME.svg")
        elif mark and data is not None:
            problems += _mark_problems(ident, mark, data)
        if mark and package:
            problems.append(f"{ident}: mark and mark_source are two cases, an entry has one")
        if package is not None and not _package_ok(package):
            problems.append(f"{ident}: mark_source is {', '.join(PACKAGE_KEYS)}: https URLs, the sha256 and a safe member")
    problems += [f"additions: {record.get('id')} has {field}, the rules are Stack Analyzer's"
                 for record in additions or () for field in ("signs", "wrong_signs") if field in record]
    problems += [f"additions: {record.get('id')}: {field} is the slug of a brand, or false for none"
                 for record in additions or () for field in ("rune", "simple_icon") if field in record
                 and not (record[field] is False or isinstance(record[field], str) and record[field])]
    if data is not None:
        named = {e.get("mark") for e in value["entries"]}
        problems += [f"{MARKS}/{f.name}: no entry names this file" for f in sorted((data / MARKS).glob("*"))
                     if f"{MARKS}/{f.name}" not in named]
    return problems


PACKAGE_KEYS = ("url", "sha256", "member", "terms")  # the official package a mark is downloaded from


def _package_ok(package: object) -> bool:
    return (isinstance(package, dict) and set(package) == set(PACKAGE_KEYS)
            and all(isinstance(package[k], str) and package[k].startswith("https://") for k in ("url", "terms"))
            and isinstance(package["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", package["sha256"]) is not None
            and safe_member(package["member"]))


def _mark_problems(ident: str, mark: str, data: Path) -> list[str]:
    path = data / mark
    if not path.is_file():
        return [f"{ident}: {mark} is missing"]
    try:
        text = path.read_text(encoding="utf-8")
        if clean_svg(text.encode("utf-8")) == text:
            return []
    except (ValueError, UnicodeDecodeError):
        pass
    return [f"{ident}: {mark} is not what the sanitiser makes of it"]


# ---------------------------------------------------------------- names

def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).casefold())


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(name).casefold()).strip("-")


# ---------------------------------------------------------------- marks

_COMPANY = {"inc", "ltd", "llc", "corp", "corporation", "gmbh", "co", "company", "limited"}


def mark_index(icons: list[dict]) -> dict[str, dict]:
    """Simple Icons by every name the collection gives an icon: title, slug, `aka`, `dup` and `loc`."""
    index = {}
    for icon in icons:
        aliases = icon.get("aliases", {})
        names = [icon["title"], icon["slug"], *aliases.get("aka", []), *(d["title"] for d in aliases.get("dup", [])),
                 *aliases.get("loc", {}).values()]
        for name in names:
            index.setdefault(_norm(name), icon)
    return index


def simple_icon(entry: dict, index: dict[str, dict]) -> dict | None:
    """The icon that has the entry's name (or its id) up to case, punctuation and a closing company word."""
    words = re.findall(r"[a-z0-9]+", entry["name"].casefold())
    if len(words) > 1 and words[-1] in _COMPANY:
        words = words[:-1]
    return index.get("".join(words)) or index.get(_norm(entry["name"])) or index.get(_norm(entry["id"]))


_ACCENT = "#ba2379"  # Daodan's magenta
_TILE_GROUND = {False: {"fill": "#fff", "stroke": "#e1e1e1"}, True: {"fill": "#242426", "stroke": "#57575b"}}
_TILE_BOX = (2.875, 2.125, 18.25)  # the square the mark is centred in, above the accent: left, top, side
_TILE_CLIP = "daodan-tile-clip"


def tile(svg: str, dark: bool = False, clip: bool = True) -> str:
    """A clean mark (`clean_svg`) in Daodan's tile (REGISTRY-NOTICES.md, «Daodan's tiles»): the rounded panel, white or,
    with `dark`, the dark one a light mark needs, its border and the magenta accent; the mark whole, centred in the
    square above the accent, with its root's drawing attributes on a group and without its title. With `clip` the
    drawing stays inside the mark's viewBox, as its own `svg` element kept it: a file of Rune or of an owner may draw
    beyond it (Rune's crossplane does). Simple Icons draws inside its 24 units, and its tiles have no clip: the ones
    shipped before this function were made outside the code by this rule (`tests`: it remakes them)."""
    root = ET.fromstring(svg)
    try:
        left, top, width, height = (float(value) for value in root.get("viewBox", "").replace(",", " ").split())
    except ValueError:
        raise ValueError("the viewBox is not four numbers") from None
    if width <= 0 or height <= 0:
        raise ValueError("the viewBox is empty")
    x, y, side = _TILE_BOX
    scale = side / max(width, height)
    shift = (x + (side - width * scale) / 2 - left * scale, y + (side - height * scale) / 2 - top * scale)
    frame = ET.Element(f"{{{SVG}}}svg", {"viewBox": "0 0 24 24"})
    ET.SubElement(frame, f"{{{SVG}}}rect", {"x": ".5", "y": ".5", "width": "23", "height": "23", "rx": "5", **_TILE_GROUND[dark]})
    ET.SubElement(frame, f"{{{SVG}}}path", {"d": "M9.5 22h5", "fill": "none", "stroke": _ACCENT, "stroke-width": ".75",
                                             "stroke-linecap": "round"})
    place = ET.SubElement(frame, f"{{{SVG}}}g", {"transform": f"translate({shift[0]:.8g} {shift[1]:.8g}) scale({scale:.9g})"})
    if clip:
        box = ET.SubElement(ET.SubElement(place, f"{{{SVG}}}defs"), f"{{{SVG}}}clipPath", {"id": _TILE_CLIP})
        ET.SubElement(box, f"{{{SVG}}}rect", {"x": f"{left:g}", "y": f"{top:g}", "width": f"{width:g}", "height": f"{height:g}"})
        place = ET.SubElement(place, f"{{{SVG}}}g", {"clip-path": f"url(#{_TILE_CLIP})"})
    mark = ET.SubElement(place, f"{{{SVG}}}g", {k: v for k, v in root.attrib.items() if k != "viewBox"})
    mark.extend(child for child in root if child.tag != f"{{{SVG}}}title")
    if len(mark) == 0:
        raise ValueError("nothing is drawn")
    return clean_svg(ET.tostring(frame))


def _is_tile(svg: str) -> bool:
    """Whether a clean SVG is one of Daodan's tiles, read from its tree: the panel and the magenta accent come first."""
    try:
        shapes = list(ET.fromstring(svg))
    except ET.ParseError:
        return False
    return (len(shapes) >= 3 and shapes[0].tag == f"{{{SVG}}}rect" and shapes[1].tag == f"{{{SVG}}}path"
            and shapes[0].get("fill") in {ground["fill"] for ground in _TILE_GROUND.values()} and shapes[1].get("stroke") == _ACCENT)


def _low_contrast(colour: str) -> bool:
    """Whether a brand colour (`RRGGBB`) is under 3:1 against white, the WCAG ratio for graphics: such a mark gets
    the dark tile. The relative luminance is WCAG 2's formula; the standard library has no function for it."""
    channels = [int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05) < 3


def _mark_records(records: list[dict]) -> dict[str, dict]:
    """Per-entry mark metadata from `registry-additions.json` (`mark`, `mark_source`, `simple_icon`, which may be
    false)."""
    merged: dict[str, dict] = {}
    for record in records:
        fields = {k: record[k] for k in ("mark", "mark_source", "simple_icon")
                  if record.get(k) or k == "simple_icon" and record.get(k) is False}
        if fields:
            merged.setdefault(record["id"], {}).update(fields)
    return merged


def apply_marks(entries: dict[str, dict], icons: list[dict], read_svg, data: Path, official: dict[str, dict]) -> list[str]:
    """Give each entry its mark: the Simple Icons one, written clean into `data/marks` in Daodan's tile (dark under 3:1
    on white), else its official one (`official`: id to a record with `mark`, a file kept as it is,
    `mark_source`, a package it is downloaded from, or `simple_icon`, an explicit Simple Icons slug when the curated
    name differs, or false when the icon of the entry's name or id is another brand's). Files nobody names are removed.
    Returns what it refused, one line each."""
    index, by_slug, refused, keep = mark_index(icons), {icon["slug"]: icon for icon in icons}, [], set()
    folder = data / MARKS
    folder.mkdir(parents=True, exist_ok=True)
    for ident, entry in entries.items():
        record = official.get(ident) or {}
        sources, mark, package = set(entry["from"]) - {"simple-icons"}, record.get("mark"), record.get("mark_source")
        slug = record.get("simple_icon")
        icon = None if slug is False else by_slug.get(slug) if slug else simple_icon(entry, index)
        if slug and icon is None:
            refused.append(f"{ident}: unknown simple_icon slug {slug}")
        if icon:
            target_rel = f"{MARKS}/{ident.lower()}.svg"
            try:
                svg = tile(clean_svg(read_svg(icon["slug"]), "#" + icon["hex"]), _low_contrast(icon["hex"]), clip=False)
            except (ValueError, OSError) as error:
                refused.append(f"{ident}: {icon['slug']}: {error}")
            else:
                mark, package = target_rel, None
                (data / target_rel).write_text(svg, encoding="utf-8", newline="\n")
                sources.add("simple-icons")
        entry["mark"], entry["from"] = mark, sorted(sources)
        entry.pop("mark_source", None)
        if package and not mark:
            entry["mark_source"] = package
        if mark:
            keep.add(Path(mark).name)
    for stale in folder.glob("*"):
        if stale.name not in keep:
            stale.unlink()
    return refused


def _homepage(site: str | None) -> str | None:
    """Rune's site of a brand when it is a page: on 0.1.0, 15 brands give instead the URL of their logo's source (a
    GitHub blob, a Wikimedia file), which is no site of the technology. The URL is split by `urllib.parse` and the
    type of what its path names guessed by `mimetypes`; an image is refused."""
    parts = urllib.parse.urlsplit(site or "")
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return None
    kind = mimetypes.guess_type(urllib.parse.unquote(parts.path))[0] or ""
    return None if kind.startswith("image/") else site


def apply_rune(entries: dict[str, dict], brands: list[dict], read_svg, data: Path, chosen: dict[str, str | bool]) -> list[str]:
    """Give each entry what its Rune brand has and the entry lacks: the site, when it is a page (`_homepage`), and,
    after `apply_marks`, the mark, clean, in Daodan's tile (the dark one for a brand whose `tone` says it is drawn for
    a dark ground). The brand is the one of the entry's name (`simple_icon`), or the one `chosen` names (a record's
    `rune`; false: none). `from` has `rune-brands` when Rune gave the entry its site or its mark. On a registry that
    an earlier run filled (`set_marks`), a site that run took from Rune stays only while the brand still gives it.
    Returns what it refused, one line each."""
    index, by_slug, refused = mark_index([{"title": b["name"], "slug": b["slug"]} for b in brands]), {b["slug"]: b for b in brands}, []
    for ident, entry in entries.items():
        earlier = "rune-brands" in entry["from"]
        entry["from"] = sorted(set(entry["from"]) - {"rune-brands"})
        named = by_slug.get((simple_icon(entry, index) or {}).get("slug"))
        pick = chosen.get(ident)
        brand = named if pick is None else by_slug.get(pick) if pick else None
        if pick and brand is None:
            refused.append(f"{ident}: unknown rune slug {pick}")
        site, used = _homepage(brand.get("site")) if brand else None, False
        if site and not entry.get("site"):
            entry["site"], used = site, True
        elif earlier and entry.get("site") and entry["site"] == site:
            used = True  # the site an earlier run took from the brand
        elif earlier and entry.get("site") in {b.get("site") for b in (named, brand) if b}:
            entry["site"] = None  # an earlier run's site that the brand no longer gives the entry
        if brand is None:
            continue
        if not entry.get("mark") and not entry.get("mark_source"):
            mark = f"{MARKS}/{ident.lower()}.svg"
            try:
                svg = tile(clean_svg(read_svg(brand["slug"])), brand.get("tone") == "dark")
            except (ValueError, OSError) as error:
                refused.append(f"{ident}: rune {brand['slug']}: {error}")
            else:
                (data / mark).write_text(svg, encoding="utf-8", newline="\n")
                entry["mark"], used = mark, True
        if used:
            entry["from"] = sorted(set(entry["from"]) | {"rune-brands"})
    return refused


def _rune_choices(records: list[dict]) -> dict[str, str | bool]:
    """The Rune brand each record names for its entry (`rune`): a slug, or false for none."""
    return {record["id"]: record["rune"] for record in records if "rune" in record}


# ---------------------------------------------------------------- network

def _get(url: str, timeout: int = 30) -> bytes | None:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                return None
            if error.code != 429 and error.code < 500:
                return None
        except (urllib.error.URLError, TimeoutError, OSError):
            pass
        time.sleep(2 ** attempt)
    return None


def _tarball(name: str, version: str, cache: Path) -> Path:
    """An npm package's files, unpacked once into the cache; no install scripts run."""
    target = cache / f"{name.replace('/', '__')}-{version}"
    if not (target / "package.json").is_file():
        base = name.rsplit("/", 1)[-1]
        data = _get(f"https://registry.npmjs.org/{name}/-/{base}-{version}.tgz", timeout=120)
        if data is None:
            raise RuntimeError(f"cannot download {name}@{version}")
        target.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            for member in archive.getmembers():
                member.name = member.name.split("/", 1)[1] if "/" in member.name else member.name
            archive.extractall(target, filter="data")
    return target


# ---------------------------------------------------------------- sources

def simple_icons(cache: Path) -> list[dict]:
    root = _tarball(*SIMPLE_ICONS, cache)
    return json.loads((root / "data" / "simple-icons.json").read_text(encoding="utf-8"))


def rune_brands(cache: Path) -> list[dict]:
    """The brands of the pinned Rune Icons Brands, beside the folder of its SVGs (`svg/SLUG.svg`)."""
    return read_brands((_tarball(*RUNE_BRANDS, cache) / "dist" / "brands.generated.js").read_bytes())


_BRANDS = "(export_statement (lexical_declaration (variable_declarator name: (identifier) @name value: (array) @list)))"


def read_brands(source: bytes) -> list[dict]:
    """The records of the `BRANDS` array of Rune's data module, read from its syntax tree (tree-sitter, JavaScript) and
    never run: the package ships no JSON of them. Each record is an object of string keys and string or null values;
    a string is a JSON one, decoded by `json`. Anything else is a RuntimeError: the pinned module changed shape."""
    loaded = get_parser("javascript")
    if loaded is None:
        raise RuntimeError(f"no JavaScript grammar to read Rune's brands: {load_failure('javascript') or 'tree-sitter is missing'}")
    found = query_captures("javascript", _BRANDS, loaded[0].parse(source).root_node)
    lists = [node for name, node in zip(found.get("name", []), found.get("list", [])) if node_text(name, source) == "BRANDS"]
    if len(lists) != 1:
        raise RuntimeError("Rune's data module has no single `export const BRANDS = [...]`")
    brands = []
    for item in lists[0].named_children:
        pairs = [(pair.child_by_field_name("key"), pair.child_by_field_name("value")) for pair in item.named_children]
        if item.type != "object" or any(key is None or key.type != "string" or value is None
                                        or value.type not in ("string", "null") for key, value in pairs):
            raise RuntimeError(f"Rune's brand at byte {item.start_byte} is not an object of strings")
        try:
            brands.append({json.loads(node_text(key, source)): None if value.type == "null" else json.loads(node_text(value, source))
                           for key, value in pairs})
        except ValueError as error:
            raise RuntimeError(f"Rune's brand at byte {item.start_byte}: {error}") from None
    if not all(isinstance(b.get("slug"), str) and isinstance(b.get("name"), str) for b in brands):
        raise RuntimeError("a Rune brand has no slug or no name")
    return brands


def cncf_items(cache: Path) -> list[dict]:
    """Items of landscape.yml with their category and subcategory; read line by line, its layout is fixed."""
    path = cache / f"cncf-landscape-{CNCF_COMMIT}.yml"
    if not path.is_file():
        data = _get(f"https://raw.githubusercontent.com/cncf/landscape/{CNCF_COMMIT}/landscape.yml", timeout=120)
        if data is None:
            raise RuntimeError("cannot download the CNCF landscape")
        path.write_bytes(data)
    items, marker, category, subcategory, item = [], None, None, None, None
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if text in ("- category:", "- subcategory:", "- item:"):
            marker = text[2:-1]
            if marker == "item":
                item = {"category": category, "subcategory": subcategory}
                items.append(item)
            continue
        match = re.match(r"(name|homepage_url|repo_url):\s*(.*)$", text)
        if not match:
            continue
        value = match.group(2).strip().strip("'\"")
        if marker == "category" and match.group(1) == "name":
            category, marker = value, None
        elif marker == "subcategory" and match.group(1) == "name":
            subcategory, marker = value, None
        elif marker == "item" and item is not None and match.group(1) not in item:
            item[match.group(1)] = value
    return items


# ---------------------------------------------------------------- build

# stack-analyser technology types, as the category of an entry the additions give none: the majority of the
# categories curated for the types, which this table does not replace. A release with a type not here stops the build.
CATEGORY_OF_TYPE = {
    "ai": "service", "analytics": "service", "api": "service", "app": "service", "auth": "service",
    "automation": "service", "ci": "service", "cloud": "service", "cms": "service", "collaboration": "service",
    "communication": "service", "crm": "service", "db": "service", "etl": "service", "hosting": "service",
    "maps": "service", "messaging": "service", "monitoring": "service", "network": "service",
    "notification": "service", "payment": "service", "queue": "service", "saas": "service", "security": "service",
    "storage": "service",
    "builder": "tool", "iac": "tool", "language": "tool", "linter": "tool", "package_manager": "tool",
    "runtime": "tool", "test": "tool",
    "framework": "framework", "ssg": "framework", "ui_framework": "framework",
    "iconset": "library", "orm": "library", "tool": "library", "ui": "library", "validation": "library",
}


def _from_rule(rule: dict) -> dict:
    """The entry of a rule of the catalogue: what it names, no sign. `hosts` only when the rule has some."""
    if rule["type"] not in CATEGORY_OF_TYPE:
        raise ValueError(f"{rule['tech']}: no category for the type {rule['type']}; add it to CATEGORY_OF_TYPE")
    kind = "service" if rule["type"] in SERVICES or rule["type"] in SERVICE_TYPES else "project"
    default_type = "servizio o API" if kind == "service" else ("schermata" if rule["type"] in ("ui_framework", "ui") else "altro")
    node_type = SERVICE_TYPES.get(rule["type"], default_type)
    entry = {"id": rule["tech"], "name": rule["name"], "kind": kind, "type": node_type, "site": None, "mark": None,
             "from": ["stack-analyser"], "category": CATEGORY_OF_TYPE[rule["type"]]}
    if rule.get("catalogueOnly"):
        entry["catalogue_only"] = True
    if rule.get("hosts"):
        entry["hosts"] = list(rule["hosts"])
    return entry


def apply_additions(entries: dict[str, dict], records: list[dict]) -> None:
    """Merge curated `additions` records into `entries` in place. The records that make an entry (they have its
    `name`) come first, whatever their order: another may only add to it."""
    for record in sorted(records, key=lambda record: "name" not in record):
        entry = entries.get(record["id"])
        if entry is None:
            entry = entries[record["id"]] = {"id": record["id"], "name": record["name"], "kind": record["kind"],
                                             "type": record["type"], "site": None, "mark": None, "from": []}
        for name in ("name", "kind", "type", "site", "category", "surface", "mark", "mark_source"):
            if record.get(name):
                entry[name] = record[name]
        if record.get("mark"):
            entry.pop("mark_source", None)  # a file and a package are two cases: the record's file stays
        entry["from"] = sorted(set(entry["from"]) | {"additions"})


def build(cache: Path, additions: Path, data: Path) -> dict:
    entries, by_name = {}, {}
    records = json.loads(additions.read_text(encoding="utf-8"))["entries"] if additions.is_file() else []
    for rule in stack_analyser.catalogue():
        entry = _from_rule(rule)
        entries[entry["id"]] = entry
        by_name.setdefault(_norm(entry["name"]), entry["id"])
    # A CNCF item whose name the rule writes otherwise (`Kafka`, `Apache Kafka`) joins the entry whose record names it.
    by_name |= {_norm(r["cncf"]): r["id"] for r in records if r.get("cncf") and r["id"] in entries}
    for item in cncf_items(cache):
        if item["category"] in CNCF_SKIPPED or not item.get("name"):
            continue
        found = by_name.get(_norm(item["name"]))
        if found:
            entry = entries[found]
            entry["site"] = entry["site"] or item.get("homepage_url")
            entry["from"] = sorted(set(entry["from"]) | {"cncf-landscape"})
            continue
        hosted = item["subcategory"] in CNCF_HOSTED
        ident = _slug(item["name"])
        while ident in entries:
            ident += "-cncf"
        entries[ident] = {"id": ident, "name": item["name"], "kind": "service" if hosted else "project",
                          "type": CNCF_TYPES.get(item["subcategory"], "servizio o API" if hosted else "altro"),
                          "site": item.get("homepage_url"), "mark": None, "from": ["cncf-landscape"]}
        by_name[_norm(item["name"])] = ident
    apply_additions(entries, records)
    refused = _marks(entries, records, cache, data)
    if refused:
        print("\n".join(refused), file=sys.stderr)
    apply_own_fields(entries)
    return {"schema": SCHEMA, "versions": {"stack-analyser": stack_analyser.VERSION, **_MARK_VERSIONS,
                                           "cncf-landscape": CNCF_COMMIT},
            "entries": [entries[i] for i in sorted(entries)]}


def _marks(entries: dict[str, dict], records: list[dict], cache: Path, data: Path) -> list[str]:
    """The marks of Simple Icons and the official ones (`apply_marks`), then Rune's sites and marks (`apply_rune`)."""
    icons, rune = _tarball(*SIMPLE_ICONS, cache), _tarball(*RUNE_BRANDS, cache)
    found, brands = simple_icons(cache), rune_brands(cache)  # both read before a file of `marks/` is touched
    refused = apply_marks(entries, found, lambda slug: (icons / "icons" / f"{slug}.svg").read_bytes(), data,
                          _mark_records(records))
    return refused + apply_rune(entries, brands, lambda slug: (rune / "svg" / f"{slug}.svg").read_bytes(), data,
                                _rune_choices(records))


def _write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    # Only the checkout's shipped registry owns the public catalog. Leave exports and fixtures alone.
    if path.resolve() == service_registry.REGISTRY:
        from daodan.core import registry_catalog
        if registry_catalog.DESTINATION.parent.is_dir():
            registry_catalog.publish()


def sync_additions(incoming: list[dict], registry: Path, additions: Path) -> int:
    """Merge records into the additions and into the registry the way `build` does; refuse what breaks `check`."""
    add_doc = json.loads(additions.read_text(encoding="utf-8"))
    by_key = {(e["id"], e.get("by")): e for e in add_doc["entries"]}
    for item in incoming:
        if item.get("mark") or item.get("mark_source"):  # one record gives an entry its mark: the new one
            for key in [k for k, e in by_key.items() if k[0] == item["id"] and (e.get("mark") or e.get("mark_source"))]:
                del by_key[key]
        by_key[(item["id"], item.get("by"))] = item
    add_doc["entries"] = sorted(by_key.values(), key=lambda e: (e["id"], e.get("by") or ""))
    reg_doc = json.loads(registry.read_text(encoding="utf-8"))
    entries = {e["id"]: e for e in reg_doc["entries"]}
    apply_additions(entries, incoming)
    apply_own_fields(entries)
    reg_doc["entries"] = [entries[k] for k in sorted(entries)]
    problems = check(reg_doc, registry.parent, add_doc["entries"])
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    _write(additions, add_doc)
    _write(registry, reg_doc)
    print(f"{len(reg_doc['entries'])} entries -> {registry}")
    return 0


def add_mark(ident: str, source: Path, url: str | None, terms: str | None, registry: Path, additions: Path,
             own: bool = False) -> int:
    """Take an SVG into `marks/` (clean) and record where it came from: the owner's file at `url`, or with `own` a
    drawing of Daodan's, which takes the place of a package's. One that Simple Icons has is refused."""
    entry = next((e for e in json.loads(registry.read_text(encoding="utf-8"))["entries"] if e["id"] == ident), None)
    if entry is None or "simple-icons" in entry["from"]:
        print(f"{ident}: no such entry, or its mark is the one of Simple Icons", file=sys.stderr)
        return 1
    try:
        svg = clean_svg(source.read_bytes())
        svg = svg if _is_tile(svg) else tile(svg)  # a drawing of Daodan's is a tile already
    except ValueError as error:
        print(f"{ident}: {source.name}: {error}", file=sys.stderr)
        return 1
    mark = f"{MARKS}/{ident.lower()}.svg"
    (registry.parent / MARKS).mkdir(exist_ok=True)
    (registry.parent / mark).write_text(svg, encoding="utf-8", newline="\n")
    today = date.today().isoformat()
    source_record = {"drawn_by": "Daodan", "date": today} if own else {
        "url": url, **({"terms": terms} if terms else {}), "date": today}
    return sync_additions([{"id": ident, "mark": mark, "mark_origin": source_record,
                            "by": "daodan" if own else "official"}], registry, additions)


def add_package_mark(ident: str, url: str, archive: Path, member: str, terms: str, registry: Path, additions: Path) -> int:
    """Record that an entry's mark is `member` of the owner's package at `url`, which `archive` is a copy of: its
    sha256 is taken, and the member must come out of `clean_svg`. Nothing of the package is kept in the repository."""
    import hashlib
    import zipfile
    entry = next((e for e in json.loads(registry.read_text(encoding="utf-8"))["entries"] if e["id"] == ident), None)
    if entry is None or "simple-icons" in entry["from"] or not safe_member(member):
        print(f"{ident}: no such entry, its mark is the one of Simple Icons, or the member is not safe", file=sys.stderr)
        return 1
    try:
        with zipfile.ZipFile(archive) as package:
            clean_svg(package.read(member))
    except (OSError, KeyError, ValueError, zipfile.BadZipFile) as error:
        print(f"{ident}: {member}: {error}", file=sys.stderr)
        return 1
    source = {"url": url, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(), "member": member, "terms": terms}
    return sync_additions([{"id": ident, "mark_source": source, "by": "official"}], registry, additions)


def set_marks(registry: Path, additions: Path, cache: Path) -> int:
    """Give every entry of the registry its mark and Rune's site where it has none (`apply_marks`, `apply_rune`), and
    write the registry and the files."""
    cache.mkdir(parents=True, exist_ok=True)
    reg_doc = json.loads(registry.read_text(encoding="utf-8"))
    entries = {e["id"]: {("mark" if k == "icon" else k): (None if k == "icon" else v) for k, v in e.items()}
               for e in reg_doc["entries"]}
    records = json.loads(additions.read_text(encoding="utf-8"))["entries"] if additions.is_file() else []
    refused = _marks(entries, records, cache, registry.parent)
    reg_doc["entries"] = [entries[k] for k in sorted(entries)]
    reg_doc["versions"] = {**reg_doc.get("versions", {}), **_MARK_VERSIONS}
    problems = check(reg_doc, registry.parent, records)
    print("\n".join(refused + problems), file=sys.stderr)
    if problems:
        return 1
    _write(registry, reg_doc)
    marked = [e for e in reg_doc["entries"] if e["mark"] or e.get("mark_source")]
    print(json.dumps({"entries with a mark file": sum(1 for e in marked if e["mark"]),
                      "entries with a package": sum(1 for e in marked if e.get("mark_source")),
                      "services with a rule and either": sum(1 for e in marked if e["kind"] == "service" and "stack-analyser" in e["from"])}))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="command", required=True)
    build_parser = sub.add_parser("build")
    build_parser.add_argument("--out", type=Path, required=True)
    build_parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/daodan/registry-build")
    build_parser.add_argument("--additions", type=Path, default=DATA / "registry-additions.json")
    check_parser = sub.add_parser("check")
    check_parser.add_argument("file", type=Path)
    check_parser.add_argument("--additions", type=Path, default=DATA / "registry-additions.json")
    package_parser = sub.add_parser("add-package-mark")
    package_parser.add_argument("id")
    package_parser.add_argument("archive", type=Path, help="a copy of the owner's package, downloaded into a folder of its own")
    package_parser.add_argument("--url", required=True, help="where the package is, at a fixed version")
    package_parser.add_argument("--member", required=True, help="the SVG inside the package")
    package_parser.add_argument("--terms", required=True, help="the owner's page of terms for the mark")
    package_parser.add_argument("--registry", type=Path, default=DATA / "service-registry.json")
    package_parser.add_argument("--additions", type=Path, default=DATA / "registry-additions.json")
    marks_parser = sub.add_parser("marks")
    marks_parser.add_argument("--registry", type=Path, default=DATA / "service-registry.json")
    marks_parser.add_argument("--additions", type=Path, default=DATA / "registry-additions.json")
    marks_parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/daodan/registry-build")
    mark_parser = sub.add_parser("add-mark")
    mark_parser.add_argument("id")
    mark_parser.add_argument("file", type=Path, help="the owner's SVG, downloaded into a folder of its own")
    origin = mark_parser.add_mutually_exclusive_group(required=True)
    origin.add_argument("--url", help="where the owner's file came from")
    origin.add_argument("--own", action="store_true", help="the file is a drawing of Daodan's")
    mark_parser.add_argument("--terms", help="the owner's page of terms for the mark, when there is one")
    mark_parser.add_argument("--registry", type=Path, default=DATA / "service-registry.json")
    mark_parser.add_argument("--additions", type=Path, default=DATA / "registry-additions.json")
    sync_parser = sub.add_parser("sync-additions")
    sync_parser.add_argument("source", type=Path)
    sync_parser.add_argument("--registry", type=Path, default=DATA / "service-registry.json")
    sync_parser.add_argument("--additions", type=Path, default=DATA / "registry-additions.json")
    args = parser.parse_args(argv)
    if args.command == "sync-additions":
        return sync_additions(json.loads(args.source.read_text(encoding="utf-8")), args.registry, args.additions)
    if args.command == "add-mark":
        return add_mark(args.id, args.file, args.url, args.terms, args.registry, args.additions, args.own)
    if args.command == "add-package-mark":
        return add_package_mark(args.id, args.url, args.archive, args.member, args.terms, args.registry, args.additions)
    if args.command == "marks":
        return set_marks(args.registry, args.additions, args.cache)
    if args.command == "build":
        args.cache.mkdir(parents=True, exist_ok=True)
        try:
            value = build(args.cache, args.additions, args.out.parent)
        except Gap as gap:
            print(f"{gap}: {gap.remedy}", file=sys.stderr)
            return 1
        _write(args.out, value)
        print(f"{len(value['entries'])} entries -> {args.out}")
        return 0
    additions = json.loads(args.additions.read_text(encoding="utf-8"))["entries"] if args.additions.is_file() else []
    problems = check(json.loads(args.file.read_text(encoding="utf-8")), args.file.parent, additions)
    print("\n".join(problems) or "ok")
    return 1 if problems else 0


if __name__ == "__main__":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    raise SystemExit(main())
