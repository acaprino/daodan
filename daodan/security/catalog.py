"""Public data only. Project evidence never enters this database or the updater.

OSV's batch API would disclose dependencies and mixes licenses. Read the allowlisted
sources from each published ecosystem archive instead. One transaction per replacement
also removes withdrawn/deleted records. SQLite WAL keeps the previous edition readable.
"""
from __future__ import annotations

import csv
import gzip
import json
import sqlite3
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from contextlib import contextmanager
from io import TextIOWrapper
from pathlib import Path

from packaging.utils import canonicalize_name

ECOSYSTEMS = {"pypi": "PyPI", "crates": "crates.io", "npm": "npm"}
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
STALE = 86400
MAX_DOWNLOAD = 768 << 20
SCHEMA = """
CREATE TABLE IF NOT EXISTS feeds (
    feed TEXT PRIMARY KEY, etag TEXT, checked INTEGER, updated INTEGER, count INTEGER, error TEXT
);
CREATE TABLE IF NOT EXISTS records (feed TEXT NOT NULL, name TEXT NOT NULL, payload TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS lookup ON records(feed,name);
"""


def database() -> Path:
    from daodan.core.embedding_worker import shared_cache_dir
    return shared_cache_dir() / "security" / "advisories.sqlite3"


@contextmanager
def connect(path: Path, *, write=False):
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=30)
    else:
        db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    try:
        db.row_factory = sqlite3.Row
        if write:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(SCHEMA)
        else:
            db.execute("BEGIN")  # all matches and their timestamps refer to one edition
        yield db
    finally:
        db.close()


def status(db) -> dict:
    by_feed = {row["feed"]: dict(row) for row in db.execute("SELECT * FROM feeds")}
    for feed in FEEDS:
        row = by_feed.setdefault(feed, {"feed": feed})
        row["state"] = ("missing" if not row.get("checked") else "stale" if time.time() - row["checked"] > STALE
                        else "error" if row.get("error") else "ready")
    return by_feed


def key(eco: str, name: str) -> str:
    return canonicalize_name(name) if eco == "pypi" else name


def _advisories(stream, eco):
    with zipfile.ZipFile(stream) as archive:
        if sum(info.file_size for info in archive.infolist()) > 4 << 30:
            raise ValueError("archive too large")
        for member in archive.infolist():
            ident = member.filename.removesuffix(".json")
            source = ident.partition("-")[0]
            if source not in ("GHSA", "MAL", "PYSEC", "RUSTSEC"):
                continue
            if member.file_size > 16 << 20:
                raise ValueError("advisory too large")
            record = json.loads(archive.read(member))
            if record["id"] != ident:
                raise ValueError("wrong advisory identifier")
            if record.get("withdrawn"):
                continue
            for affected in record["affected"]:
                package = affected.get("package", {})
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
        with gzip.GzipFile(fileobj=stream) as raw, TextIOWrapper(raw, encoding="utf-8") as text:
            for item in csv.DictReader(line for line in text if not line.startswith("#")):
                score = float(item["epss"])
                if not 0 <= score <= 1:
                    raise ValueError("invalid EPSS probability")
                yield item["cve"], score


def download(url, output, etag=None):
    headers = {"User-Agent": "Daodan-security/1"}
    if etag:
        headers["If-None-Match"] = etag
    try:
        response = urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=45)
    except urllib.error.HTTPError as error:
        if error.code == 304 and etag:
            error.close()
            return None
        raise
    with response:
        if response.status != 200 or (url.startswith("https:") and not response.url.startswith("https:")):
            raise ValueError("unexpected upstream response")
        started = time.monotonic()
        while chunk := response.read(1 << 20):
            if time.monotonic() - started > 240:
                raise TimeoutError("feed transfer exceeded four minutes")
            if output.tell() + len(chunk) > MAX_DOWNLOAD:
                raise ValueError("download too large")
            output.write(chunk)
        length = response.headers.get("Content-Length")
        if length and output.tell() != int(length):
            raise ValueError("incomplete download")
        output.seek(0)
        return response.headers


def update(path: Path, *, fetch=download):
    """Retry failures independently, keeping the last successful data and its real age."""
    with connect(path, write=True) as db:
        for feed, url in FEEDS.items():
            previous = status(db)[feed]
            if feed in ("epss", "cycles") and previous.get("checked") and not previous.get("error") \
                    and time.time() - previous["checked"] < 3600:
                continue  # daily publication
            try:
                with tempfile.TemporaryFile() as stream:
                    headers = fetch(url, stream, previous.get("etag"))
                    stamp = int(time.time())
                    with db:
                        if headers is None or (previous.get("etag") and previous["etag"] == headers.get("ETag")):
                            db.execute("UPDATE feeds SET checked=?, error=NULL WHERE feed=?", (stamp, feed))
                            continue
                        db.execute("DELETE FROM records WHERE feed=?", (feed,))
                        count = db.executemany("INSERT INTO records VALUES (?,?,?)", (
                            (feed, name, json.dumps(payload, separators=(",", ":"), allow_nan=False))
                            for name, payload in rows(stream, feed))).rowcount
                        if count < 1:
                            raise ValueError("empty feed")
                        db.execute("INSERT OR REPLACE INTO feeds VALUES (?,?,?,?,?,NULL)",
                                   (feed, headers.get("ETag"), stamp, stamp, count))
            except Exception as error:  # each upstream and its parser fail independently
                with db:
                    db.execute("INSERT INTO feeds(feed,error) VALUES (?,?) ON CONFLICT(feed) DO UPDATE SET error=excluded.error",
                               (feed, f"{type(error).__name__}: {error}"[:240]))
        return status(db)
