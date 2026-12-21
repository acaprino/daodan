"""Public feed formats, selection and provenance. All parsers produce (key, payload) rows."""
from __future__ import annotations

import csv
import gzip
import json
import zipfile

from daodan.core.ecosystems import REGISTRY, key

ECOSYSTEMS = {name: spec.osv for name, spec in REGISTRY.items() if spec.osv}
FEEDS = {**{key: f"https://osv-vulnerabilities.storage.googleapis.com/{label}/all.zip"
            for key, label in ECOSYSTEMS.items()},
         "kev": "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json",
         "cycles": "https://endoflife.date/api/v1/products/full",
         "epss": "https://epss.empiricalsecurity.com/epss_scores-current.csv.gz"}
SOURCES = {
    "GHSA": ("GitHub Advisory Database", "CC-BY-4.0", "https://github.com/advisories"),
    "MAL": ("OpenSSF Malicious Packages", "Apache-2.0", "https://github.com/ossf/malicious-packages"),
    "PYSEC": ("PyPI Advisory Database", "CC-BY-4.0", "https://github.com/pypa/advisory-database"),
    "RUSTSEC": ("RustSec", "CC0-1.0 / CC-BY-4.0 for GHSA content", "https://github.com/RustSec/advisory-db"),
    "cycles": ("endoflife.date contributors", "MIT", "https://github.com/endoflife-date/endoflife.date"),
    "kev": ("CISA KEV", "CC0-1.0", "https://github.com/cisagov/kev-data"),
    "epss": ("FIRST EPSS / Empirical Security", "FIRST terms", "https://www.first.org/epss/data"),
}

ADVISORIES = {"GHSA", "MAL", "PYSEC", "RUSTSEC"}
HOURLY = {"epss", "cycles"}


_MAX_ARCHIVE_BYTES = 4 << 30
_MAX_ADVISORY_BYTES = 16 << 20


def _advisories(stream, eco):
    with zipfile.ZipFile(stream) as archive:
        if sum(info.file_size for info in archive.infolist()) > _MAX_ARCHIVE_BYTES:
            raise ValueError("archive too large")
        total = 0
        for member in archive.infolist():
            ident = member.filename.removesuffix(".json")
            source = ident.partition("-")[0]
            if source not in ADVISORIES:
                continue
            if member.file_size > _MAX_ADVISORY_BYTES:
                raise ValueError("advisory too large")
            with archive.open(member) as raw:
                payload = raw.read(_MAX_ADVISORY_BYTES + 1)
            if len(payload) > _MAX_ADVISORY_BYTES:
                raise ValueError("advisory too large")
            total += len(payload)
            if total > _MAX_ARCHIVE_BYTES:
                raise ValueError("archive too large")
            record = json.loads(payload)
            if record["id"] != ident:
                raise ValueError("wrong advisory identifier")
            if record.get("withdrawn"):
                continue
            for affected in record.get("affected") or ():
                package = affected.get("package") or {}
                if package.get("ecosystem") != ECOSYSTEMS[eco]:
                    continue
                severity = (record.get("database_specific") or {}).get("severity")
                yield key(eco, package["name"]), {
                    "id": ident, "source": source, "aliases": record.get("aliases", []),
                    "severity": severity, "modified": record["modified"],
                    "versions": affected.get("versions", []),
                    "ranges": [r for r in affected.get("ranges", []) if r["type"] in ("SEMVER", "ECOSYSTEM")]}


def rows(stream, feed):
    if feed in ECOSYSTEMS:
        yield from _advisories(stream, feed)
    elif feed == "kev":
        data = json.load(stream)
        if data["count"] != len(data["vulnerabilities"]):
            raise ValueError("incomplete KEV catalog")
        for item in data["vulnerabilities"]:
            yield item["cveID"], item["dateAdded"]
    elif feed == "cycles":
        data = json.load(stream)
        if data["total"] != len(data["result"]):
            raise ValueError("incomplete release catalog")
        for product in data["result"]:
            for identifier in product.get("identifiers") or ():
                if identifier["type"] == "purl" and identifier["id"].startswith(
                        ("pkg:generic/", "pkg:npm/", "pkg:pypi/", "pkg:cargo/")):
                    yield identifier["id"], {
                        "product": product["name"],
                        "cycles": [{"cycle": r["name"], "eol": r.get("isEol"), "end": r.get("eolFrom"),
                                    "latest": (r.get("latest") or {}).get("name")} for r in product["releases"]]}
    elif feed == "epss":
        with gzip.GzipFile(fileobj=stream) as raw:
            lines = (line.decode("utf-8") for line in bounded_lines(raw, width=4096, total=256 << 20))
            for item in csv.DictReader(line for line in lines if not line.startswith("#")):
                score = float(item["epss"])
                if not 0 <= score <= 1:
                    raise ValueError("invalid EPSS probability")
                yield item["cve"], score


def bounded_lines(raw, *, width=16 << 20, total=4 << 30):
    """Bound decompression as well as transfer. Gzip's header does not give a trustworthy size."""
    while line := raw.readline(width + 1):
        total -= len(line)
        if len(line) > width or total < 0:
            raise ValueError("decompressed feed too large")
        yield line


def _text(value):
    return isinstance(value, str) and bool(value) and value.isprintable()


def _valid_payload(feed, name, data):
    if not _text(name):
        return False
    if feed in ECOSYSTEMS:
        return (isinstance(data, dict) and data.get("source") in ADVISORIES
                and _text(data.get("id")) and data["id"].startswith(data["source"] + "-")
                and _text(data.get("modified"))
                and all(isinstance(data.get(k), list) and all(map(_text, data[k])) for k in ("versions", "aliases"))
                and isinstance(data.get("ranges"), list)
                and all(isinstance(r, dict) and r.get("type") in ("SEMVER", "ECOSYSTEM")
                        and isinstance(r.get("events"), list) and r["events"]
                        and all(isinstance(e, dict) and len(e) == 1 and _text(next(iter(e.values()))) for e in r["events"])
                        for r in data["ranges"]))
    if feed == "cycles":
        return (name.startswith("pkg:") and isinstance(data, dict) and _text(data.get("product"))
                and isinstance(data.get("cycles"), list)
                and all(isinstance(row, dict) and _text(row.get("cycle")) and "latest" in row
                        and row.get("eol") in (True, False, None) for row in data["cycles"]))
    if not name.startswith("CVE-"):
        return False
    if feed == "kev":
        return _text(data)
    return feed == "epss" and type(data) in (float, int) and 0 <= data <= 1


def encode(feed, rows):
    """One validation boundary for upstream data and signed, replicated rows."""
    for name, payload in rows:
        if not _valid_payload(feed, name, payload):
            raise ValueError(f"invalid {feed} record")
        yield feed, name, json.dumps(payload, separators=(",", ":"), allow_nan=False)
