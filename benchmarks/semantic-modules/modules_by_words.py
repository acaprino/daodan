"""The list a model wrote, given its files by code: which module each file belongs to, and the picture drawn over the fine list.

Nothing here asks a model. `lines` numbers what a question shows, `gather` ranks every file name against the words of each module with
SQLite's own BM25 (the ranking `daodan/core/retrieval.py` uses), `made` and `picture` are the modules with their files.
"""
from __future__ import annotations

import sqlite3
from collections import defaultdict
from collections.abc import Collection
from pathlib import PurePosixPath

from daodan.core.retrieval import subtokens

NAME, FOLDER, ABOVE = 10, 8, 4  # what a word is worth in the name of a file, of its folder and of the folders above
MOST = 0.75  # a word in more of the files than this marks the whole project and no module: `bookmarks/` holds all of a bookmark manager
SIDES = ("name", "{folder above}")  # how rare a word is, apart in the names and in the folders: the main subject of a project is in most paths


def lines(files: list[str]) -> list[dict]:
    """What a question shows, in order: each folder, then its files. The files of one folder with one stem share a line."""
    here: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for file in files:
        path = PurePosixPath(file)
        here[str(path.parent)][_stem(path)].append(file)
    out = []
    for folder in sorted({str(up) for file in files for up in PurePosixPath(file).parents}):
        out.append({"folder": folder, "files": [f for f in files if folder == "." or f.startswith(folder + "/")]})
        for stem, group in sorted(here.get(folder, {}).items()):
            names = [PurePosixPath(f).name for f in group]
            out.append({"name": names[0] if len(names) == 1 else " ".join([stem, *(name[len(stem):] for name in names)]), "files": group})
    return out


def _stem(path: PurePosixPath) -> str:
    return path.name.split(".")[0] or path.name


def _joined(tokens: list[str], least: int, most: int) -> set[str]:
    """What `least` to `most` words in a row make together, each also without a final s."""
    whole = {"".join(tokens[at:at + n]) for n in range(least, most + 1) for at in range(len(tokens) - n + 1)}
    return whole | {word[:-1] for word in whole if word.endswith("s") and len(word) > 3}


def _index(shown: list[dict], apart: Collection[int]) -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.execute("create virtual table names using fts5(name, folder, above)")
    for number, line in enumerate(shown, 1):
        if "folder" in line or number in apart:
            continue
        path = PurePosixPath(line["files"][0])
        words = [subtokens(part) for part in (_stem(path), path.parent.name, *(up.name for up in list(path.parents)[1:]))]
        name, folder, *above = (_joined(tokens, 1, len(tokens)) for tokens in words)
        across = _joined(subtokens("/".join([*path.parts[:-1], _stem(path)])), 2, 4)  # a word such as `templates/settings`
        db.execute("insert into names(rowid, name, folder, above) values (?, ?, ?, ?)",
                   (number, *(" ".join(sorted(part)) for part in (name, folder, set().union(across, *above)))))
    return db


def entries(modules: list[dict]) -> list[dict]:
    """The modules and their parts in one list, as the picture numbers them: `of` is the position of the module that holds the entry."""
    out: list[dict] = []
    for module in modules:
        at = len(out)
        out.append({**module, "of": at})
        out += [{**part, "of": at} for part in module.get("parts") or ()]
    return out


def gather(shown: list[dict], listed: list[dict], apart: Collection[int] = ()) -> dict[int, int]:
    """{line: entry}: the entry whose words fit the file best. When a module and its parts are even it is the module's, when two modules are
    even it is nobody's."""
    db, points = _index(shown, apart), defaultdict(lambda: defaultdict(float))
    total = db.execute("select count(*) from names").fetchone()[0]
    for at, entry in enumerate(listed):
        worth: dict[str, float] = {}
        for place, word in enumerate(entry["words"], 1):  # the model writes the surest word first
            whole = "".join(subtokens(word))
            for form in {whole, whole[:-1] if whole.endswith("s") and len(whole) > 3 else whole} - {""}:
                worth[form] = max(worth.get(form, 0.0), place ** -0.5)
        for form, value in worth.items():
            for side in SIDES:
                hits = db.execute(f"select rowid, bm25(names, {NAME}, {FOLDER}, {ABOVE}) from names where names match ?",
                                  (f'{side} : "{form}"',)).fetchall()
                if len(hits) <= MOST * total:
                    for line, score in hits:
                        points[line][at] -= score * value
    own = {}
    for line, got in points.items():
        best = max(got.values())
        top = [at for at, value in got.items() if value >= best - 1e-9]
        holders = {listed[at]["of"] for at in top}
        if len(holders) == 1:
            own[line] = top[0] if len(top) == 1 else holders.pop()
    return own


def picture(listed: list[dict], boxes: list[dict] = ()) -> list[dict]:
    """The modules as a person sees them: `holds` are the entries whose files are the module's own, `parts` the entries drawn inside it.
    A box over entries of one module draws nothing new, and without boxes every module of the list stands by itself."""
    drawn, at = [], {}
    for box in boxes:
        mine = [number - 1 for number in dict.fromkeys(box["modules"]) if 1 <= number <= len(listed) and number - 1 not in at]
        if len({listed[entry]["of"] for entry in mine}) > 1:
            at.update(dict.fromkeys(mine, len(drawn)))
            drawn.append({"name": box["name"], "does": box["does"], "holds": [], "parts": []})
    alone = {}
    for entry, one in enumerate(listed):
        box = at.get(entry, at.get(one["of"]))  # the parts of a module follow it, unless the model put them elsewhere
        if box is not None:
            drawn[box]["parts"].append(entry)
        elif one["of"] == entry:
            alone[entry] = {"name": one["name"], "does": one["does"], "holds": [entry], "parts": []}
        else:
            alone[one["of"]]["parts"].append(entry)
    return drawn + list(alone.values())


def with_files(drawn: list[dict], listed: list[dict], shown: list[dict], own: dict[int, int]) -> list[dict]:
    """Each module with the files of everything in it, and its parts with theirs. One with no file is left out."""
    held: dict[int, set[str]] = defaultdict(set)
    for line, entry in own.items():
        held[entry].update(shown[line - 1]["files"])
    out = []
    for module in drawn:
        parts = [{"name": listed[entry]["name"], "does": listed[entry]["does"], "files": held[entry]} for entry in module["parts"] if held[entry]]
        files = set().union(*(held[entry] for entry in [*module["holds"], *module["parts"]]))
        if files:
            out.append({"name": module["name"], "does": module["does"], "files": files, "parts": parts})
    return out


def written(listed: dict, files: list[str]) -> list[dict]:
    """The modules of a written list with their files, those of the modules inside included. The longest path that covers a file decides
    whose it is, and the paths under `shared` and `other` own files too. `may` are the files a careful reader could give either way."""
    claims = {path: module["name"] for module in listed["modules"] for path in module["files"]}
    claims.update({path: "" for path in [*listed["shared"], *listed["other"]]})
    owner = {file: claims[max(over, key=len)] for file in files if (over := [path for path in claims if _covers(path, file)])}
    out = []
    for module in listed["modules"]:
        family = [one for one in listed["modules"] if module["name"] in (one["name"], one["inside"])]
        names = {one["name"] for one in family}
        out.append({"name": module["name"], "does": module["does"], "inside": module["inside"], "files": {file for file in owner if owner[file] in names},
                    "may": {file for file in files if any(_covers(path, file) for one in family for path in one["may"])}})
    return out


def _covers(path: str, file: str) -> bool:
    return file == path or path.endswith("/") and file.startswith(path)


def alike(made: dict, true: dict) -> bool:
    """More than half of the files of the two together are in both (Jaccard). Above one half a module has one counterpart at most."""
    mine = made["files"] - (true["may"] - true["files"])
    return 2 * len(mine & true["files"]) > len(mine | true["files"])


def by_files(made: list[dict], wanted: list[dict]) -> dict[str, int]:
    """The boxes against the written modules: how many written ones are seen, how many boxes are confirmed."""
    top = [module for module in wanted if not module["inside"]]
    return {"written": len(top), "seen": sum(any(alike(one, true) for one in made) for true in top),
            "boxes": len(made), "confirmed": sum(any(alike(one, true) for true in wanted) for one in made)}


def placed(made: list[dict], wanted: list[dict], tied: Collection[tuple[int, int]]) -> dict[str, int]:
    """Where the files of the written modules ended, whatever the grain of the two lists: in a box a judge tied to their module, in
    another one, in none. `tied` holds (box, written module) by position."""
    top = [module for module in wanted if not module["inside"]]
    box = {file: at for at, one in enumerate(made) for file in one["files"]}
    count = {"placed": 0, "misplaced": 0, "nowhere": 0}
    for at, module in enumerate(top):
        for file in module["files"]:
            owners = [at, *(other for other, one in enumerate(top) if file in one["may"])]
            count["nowhere" if file not in box else "placed" if any((box[file], owner) in tied for owner in owners) else "misplaced"] += 1
    return count
