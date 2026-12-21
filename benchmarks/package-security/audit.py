"""Read-only security inventory of the example files in a Daodan snapshot."""
import argparse
import csv
import hashlib
import json
import ntpath
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import uuid
from collections import defaultdict
from contextlib import closing
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_json(path, duplicates=None):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            if duplicates is None:
                raise ValueError(f"duplicate JSON key in {path.name}")
            duplicates.extend([path.name] * (len(pairs) - len(result)))
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def unsafe_path(value):
    path = PureWindowsPath(value)
    return (not value or bool(path.anchor) or ".." in path.parts or ":" in value
            or any(ord(char) < 32 for char in value)
            or any(ntpath.isreserved(part) for part in path.parts))


def comparable(row, fmt):
    fields = {k: row["fields"].get(k, {} if k == "attributes" else None) for k in fmt.COLUMNS[row["kind"]]}
    endpoints = sorted(row.get("endpoints", ()), key=lambda ep: ep["role"])
    return fmt._content({**row, "fields": fields, "endpoints": endpoints})


def json_strings(value, pointer=""):
    if isinstance(value, dict):
        for key, child in value.items():
            token = key.replace("~", "~0").replace("/", "~1")
            yield from json_strings(child, f"{pointer}/{token}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from json_strings(child, f"{pointer}/{index}")
    elif isinstance(value, str):
        yield pointer, value


def has_password_uri(value):
    # References include free-text descriptions. Identify URL-shaped words, then let urllib parse credentials.
    if "://" in value and "@" in value:
        for token in re.finditer(r"""\b[a-zA-Z][\w+.-]*://[^\s"'<>]+""", value):
            try:
                password = urlsplit(token[0]).password
            except ValueError:
                continue
            if password and not any(marker in password for marker in ("$", "{", "}", "%(")):
                return True
    return False


def password_locations(documents):
    locations = []
    for name, document in documents.items():
        for pointer, value in json_strings(document):
            if has_password_uri(value):
                locations.append(f"{name}.json#{pointer}")
    return sorted(set(locations))


def compare_graph(case, documents, db, builder):
    fmt = builder.project_file
    live = fmt.state(db)
    folders = {fmt.key_of(row).removeprefix("directory:") for row in live.values()
               if row["kind"] == "node" and (fmt.key_of(row) or "").startswith("directory:")}
    expected = builder.rows_of(*(documents[k] for k in ("source", "system", "graph", "commands")), folders)
    # ce48c03ff removed these four prefixes from case names, retaining existing object IDs.
    sample = next((row for row in live.values() if row["kind"] == "node" and fmt.key_of(row)), None)
    if sample is None:
        namespace = case
    else:
        sample_key = fmt.key_of(sample)
        names = [case, *(prefix + case for prefix in ("app-", "stack-", "svc-", "tauri-"))]
        namespace = next((name for name in names if str(uuid.uuid5(builder.NAMESPACE,
                          f"{name}:{sample_key}")) == sample["id"]), case)
    ids = {row["key"]: str(uuid.uuid5(builder.NAMESPACE, f"{namespace}:{row['key']}")) for row in expected}
    assigned = builder.project_rows.assign(expected, ids)
    want = {row["id"]: comparable(row, fmt) for row in assigned}
    have = {key: comparable(row, fmt) for key, row in live.items()}
    return namespace, len(want.keys() - have.keys()), len(have.keys() - want.keys()), sum(
        want[k] != have[k] for k in want.keys() & have.keys())


def export_text(db, target):
    password_uris = []
    # Identifiers here come from the schema after exact equality with the trusted DDL.
    for (table,) in db.execute("SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name"):
        cursor = db.execute(f'SELECT * FROM "{table}" ORDER BY rowid')
        names = [entry[0] for entry in cursor.description]
        with (target / f"db-{table}.txt").open("w", encoding="utf-8", newline="\n") as out:
            for number, record in enumerate(cursor, 1):
                row = {k: json.loads(v) if k.endswith("_json") and isinstance(v, str) else v
                       for k, v in zip(names, record)}
                line = json.dumps(row, ensure_ascii=False)
                out.write(line + "\n")
                if "://" in line and "@" in line:
                    password_uris.extend(f"{table}:{number}#{pointer}" for pointer, value in json_strings(row)
                                         if has_password_uri(value))
    return password_uris


def inspect(package, export, builder):
    case = package.parent.name
    fmt = builder.project_file
    files = sorted(package.parent.glob("*.json"))
    duplicates = []
    documents = {p.stem: load_json(p, duplicates) for p in files}
    for p in files:
        shutil.copyfile(p, export / p.name)
    # Printable byte runs also cover unallocated space and any bytes beyond the last SQLite page.
    with (export / "sqlite-bytes.txt").open("wb") as stream:
        for item in re.finditer(rb"[ -~]{6,}", package.read_bytes()):
            stream.write(item.group() + b"\n")
    sidecar_hash = hashlib.sha256()
    for p in files:
        sidecar_hash.update((p.name + "\0" + digest(p) + "\n").encode())
    row = dict(case=case, sha256=digest(package), sidecars_sha256=sidecar_hash.hexdigest(),
               bytes=package.stat().st_size, json_files=len(files), duplicate_keys=len(duplicates))
    row["password_uris"] = " | ".join(password_locations(documents))
    with closing(fmt.open_project(package)) as db:
        db.execute("PRAGMA query_only=ON")
        src = fmt.source_of(db)
        ref = documents["source"]
        row["upstream_commit"] = src["git_commit"]
        url = urlsplit(src["repository_uri"])
        row["pin_ok"] = int(bool(re.fullmatch("[0-9a-f]{40}", src["git_commit"] or ""))
                            and src["git_commit"] == ref["commit"] and src["repository_uri"] == ref["repo"]
                            and url.scheme == "https" and url.netloc == "github.com" and not url.query and not url.fragment
                            and all(d.get("commit", ref["commit"]) == ref["commit"] and d.get("case", case) == case
                                    for d in documents.values() if isinstance(d, dict)))
        row["integrity_ok"] = int(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
        row["foreign_key_errors"] = len(db.execute("PRAGMA foreign_key_check").fetchall())
        revs = db.execute("SELECT rev, kind, author FROM revisions ORDER BY rev").fetchall()
        for number, _, _ in revs:
            fmt.check(db, number)
        row["revisions"] = len(revs)
        row["reference_only"] = int(revs == [(1, "analysis", "reference")] and
            db.execute("SELECT count(*) FROM source_snapshots").fetchone()[0] == 1 and
            db.execute("SELECT daodan_version,json_extract(config_json,'$.reference'),"
                       "json_extract(config_json,'$.case'),json_extract(config_json,'$.state') FROM analyses").fetchall()
            == [("reference", 1, case, "draft, not confirmed by the owner")] and
            db.execute("SELECT DISTINCT provenance FROM versions").fetchall() == [("reference",)])
        size = db.execute("PRAGMA page_size").fetchone()[0]
        pages = db.execute("PRAGMA page_count").fetchone()[0]
        row["extra_bytes"] = row["bytes"] - size * pages
        row["free_pages"] = db.execute("PRAGMA freelist_count").fetchone()[0]
        for table in ("commands", "command_choice", "network_answers", "technical_records", "manual_edits", "conflicts"):
            row[table] = db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        row["unsafe_evidence"] = sum(unsafe_path(path) for (path,) in db.execute("SELECT DISTINCT locator FROM evidence"))
        row["unsafe_files"] = sum(unsafe_path(path) for (path,) in db.execute(
            "SELECT DISTINCT json_extract(attributes_json,'$.identity.path') FROM nodes "
            "WHERE json_type(attributes_json,'$.identity.path')='text'"))
        row["unusual_evidence"] = db.execute(
            "SELECT count(*) FROM evidence WHERE kind<>'source' OR blob_ref IS NOT NULL").fetchone()[0]
        row["reference_commands"] = len(documents["commands"]["commands"])
        row["unsafe_command_roots"] = sum(unsafe_path(c["root"]) for c in documents["commands"]["commands"])
        row["id_namespace"], row["missing_objects"], row["extra_objects"], row["changed_objects"] = compare_graph(
            case, documents, db, builder)
        row["db_password_uris"] = " | ".join(export_text(db, export))
    return row


def scan_secrets(folder):
    # Use the built-in rules in an isolated folder. Do not retain matched values or excerpts.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GITLEAKS_")}
    cmd = ["gitleaks", "dir", "--redact=100", "--ignore-gitleaks-allow", "--no-banner", "--no-color",
           "--log-level", "error", "--exit-code", "0", "--report-format", "json", "--report-path", "-", "."]
    run = subprocess.run(cmd, cwd=folder, env=env, capture_output=True, check=True)
    hits = defaultdict(list)
    for item in json.loads(run.stdout):
        path = Path(item["File"])
        hits[path.parent.name].append(f"{path.name}:{item['StartLine']}:{item['RuleID']}")
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("cases", nargs="*")
    args = parser.parse_args()
    root = args.snapshot.resolve()
    sys.path[:0] = [str(root), str(root / "tests/references")]
    import project_files as builder
    info_path = root / "audit-snapshot.json"
    local = set(load_json(info_path)["local"]) if info_path.exists() else set()
    packages = sorted((root / "examples").rglob("*.daodan"))
    if args.cases:
        packages = [p for p in packages if p.parent.name in args.cases]
    if not packages or len({p.parent.name for p in packages}) != len(packages):
        raise ValueError("empty inventory or duplicate case name")
    out_parent = args.output.resolve().parent
    out_parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for package in packages:
        with tempfile.TemporaryDirectory(prefix="daodan-security-scan-", dir=out_parent) as directory:
            folder = Path(directory)
            target = folder / package.parent.name
            target.mkdir()
            result = inspect(package, target, builder)
            result["scope"] = "worktree" if result["case"] in local else "snapshot"
            hits = sorted(scan_secrets(folder).get(result["case"], []))
            result["secret_signals"] = len(hits)
            result["signal_locations"] = " | ".join(hits)
            flags = []
            if result["password_uris"] or result["db_password_uris"]:
                flags.append("URI_PASSWORD")
            if result["duplicate_keys"]:
                flags.append("DUPLICATE_KEY")
            if any(result[key] for key in ("missing_objects", "extra_objects", "changed_objects")):
                flags.append("GRAPH_DRIFT")
            if result["unsafe_command_roots"]:
                flags.append("COMMAND_ROOT")
            if not all(result[key] for key in ("pin_ok", "integrity_ok", "reference_only")) or any(
                result[key] for key in ("foreign_key_errors", "extra_bytes", "free_pages", "commands", "command_choice",
                                         "network_answers", "technical_records", "manual_edits", "conflicts",
                                         "unsafe_evidence", "unsafe_files", "unusual_evidence")
            ):
                flags.append("PACKAGE_STATE")
            result["checks_to_review"] = " | ".join(flags)
            rows.append(result)
    with args.output.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} packages; SQLite {sqlite3.sqlite_version}; {sum(r['secret_signals'] for r in rows)} scanner signals")


if __name__ == "__main__":
    main()
