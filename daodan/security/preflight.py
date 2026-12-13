"""Decide whether to schedule a planned npm restore before Kiri starts."""
import json
import sqlite3
from collections import Counter

from daodan.security import catalog, scan


def npm_preflight(path, read):
    """Stop only a public, locked npm release with a matching MAL advisory. No network or report writes."""
    from daodan.core.premap import npm_lock
    try:
        database = catalog.database()
        if not database.is_file():
            return None
        lock = json.loads(read(path))
        if not isinstance(lock, dict) or not isinstance(lock.get("packages"), dict):
            raise ValueError("the npm lock has no packages table")
        entries = npm_lock.locked(lock["packages"], path, public_only=True)
        with catalog.edition(database) as db:
            if catalog.status(db)["npm"]["state"] == "missing":
                raise ValueError("missing npm feed")
            seen = set()
            gaps = Counter()
            for row in entries.get("locked", ()):
                name, release = catalog.key("npm", row["name"]), row["version"]
                if (name, release) in seen:
                    continue
                seen.add((name, release))
                for finding in scan.match_package(db, "npm", name, release, [], gaps):
                    if finding["malware"]:
                        return {"kind": "malicious_dependency_refused", "file": path,
                                "detail": f"Skipped npm restore for {path}. {name}@{release} matches {finding['id']}.",
                                "remedy": "Review the advisory and replace the affected version in the lockfile."}
            if gaps:
                raise ValueError("uncomparable npm advisories")
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, RecursionError) as error:
        return {"kind": "dependency_check_unavailable", "file": path,
                "detail": f"Could not check {path} before npm restore ({type(error).__name__}).",
                "remedy": "Check the npm lockfile and run daodan security verify."}
    return None
