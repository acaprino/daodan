"""Refuse a known malicious release before the command that would run its code: a pure check on the local catalog.

The producer that reads the lock passes exact releases from a public origin it verified (the Node preparation,
`daodan/core/preparation/node.py`). This module reads no project file, manifest or lockfile, uses no network and
writes nothing; the comparison is the central matcher's (`matching.affected`, over `daodan/core/versions.py`).
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from daodan.core import versions
from daodan.security import catalog, scan
from daodan.security.matching import affected

UPDATE = "Run daodan security update, check daodan security status, then analyse again."


def _unavailable(reason, detail, remedy=UPDATE, advisory=None):
    return {"kind": "dependency_check_unavailable", "reason_code": reason, "detail": detail, "remedy": remedy,
            **({"advisory": advisory} if advisory else {})}


def refuse(ecosystem, coordinates, *, edition=None):
    """Decide on exact `(name, release)` coordinates before their install; return one gap or None.

    Only a matching MAL record refuses, for any OSV range form, whatever the feed's age: with a feed that is not
    current the refusal carries `feed_stale`. Without a match, a stale or missing feed, a missing catalog, an
    uncomparable MAL record or a coordinate that is no exact release (`not_a_release`: a range, a tag, a URL, never
    compared) is a `dependency_check_unavailable` gap with its `reason_code` (fail-open, never «verified»). An
    ordinary advisory never refuses: the final check reports it.
    """
    given = list(dict.fromkeys((catalog.key(ecosystem, name), version) for name, version in coordinates))
    releases, others = [], []
    for name, version in given:
        try:
            versions.release_key(ecosystem, version)
            releases.append((name, version))
        except (ValueError, TypeError):
            others.append((name, version))
    if not given:
        return None
    try:
        path = Path(edition) if edition else catalog.database()
        if not path.is_file():
            return _unavailable("catalog_missing", f"No local advisory catalog: the {ecosystem} releases were not "
                                                   "checked for known malware before their install.")
        with catalog.edition(path) as db:
            state = catalog.status(db)[ecosystem]["state"]
            if state == "missing":
                return _unavailable("feed_missing", f"The local catalog has no {ecosystem} feed.")
            stale = state != "ready"  # `stale` or `error`: what the final check counts as `stale_feed`
            uncomparable = None
            for name, version in releases:
                for record in scan.lookup(db, ecosystem, name):
                    if record["source"] != "MAL":
                        continue
                    try:
                        hit, _fixes = affected(ecosystem, version, record)
                    except ValueError:
                        uncomparable = uncomparable or (record["id"], name, version)
                        continue
                    if hit:
                        url = "https://osv.dev/vulnerability/" + record["id"]
                        return {"kind": "malicious_dependency_refused", "advisory": url,
                                **({"reason_code": "feed_stale"} if stale else {}),
                                "detail": f"{name}@{version} matches the malicious-package record {record['id']}"
                                          + (f"; the {ecosystem} feed is not current, and the record still holds."
                                             if stale else "."),
                                "remedy": "Review the advisory and replace the affected release in the lockfile."}
            if stale:
                return _unavailable("feed_stale", f"The {ecosystem} feed is not current ({state}): no record "
                                                  "matched, which does not verify the releases.")
            if uncomparable:
                ident, name, version = uncomparable
                return _unavailable("uncomparable_record", f"{ident} cannot be compared with {name}@{version}.",
                                    "Update the catalog; report the record if it stays uncomparable.",
                                    "https://osv.dev/vulnerability/" + ident)
            if others:
                name, version = others[0]
                return _unavailable("not_a_release", f"{len(others)} selection(s), such as {name}, name no exact "
                                                     "release and were not compared.",
                                    "Check that the lockfile selects exact releases.")
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, RecursionError) as error:
        return _unavailable("catalog_unreadable", f"Could not read the local catalog ({type(error).__name__}).",
                            "Run daodan security verify.")
    return None
