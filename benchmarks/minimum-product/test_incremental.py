"""D02.2. Compare the published SQLite snapshot after every change, including partial reads."""
import pytest

from reading import fixtures, observe
from daodan.core import snapshot, snapshot_store


CASES = [pytest.param(path, text, name, id=f"{path}-{'partial' if error else 'full'}")
         for _, path, text, name, _, error, *_ in fixtures()]
CASES.append(pytest.param("theme.css", ".badge { color: red }\n", None, id="stylesheet"))


@pytest.mark.parametrize("filename,source,name", CASES)
def test_incremental_matches_a_clean_read_after_each_change(tmp_path, filename, source, name):
    root = tmp_path / "source"
    stable = root / "internal/cache/uses.py"
    stable.parent.mkdir(parents=True)
    stable.write_text("import os\n\ndef where():\n    return os.getcwd()\n", encoding="utf-8")
    current = root / "vendor" / filename
    current.parent.mkdir()
    current.write_text("\n", encoding="utf-8")
    updated, clean = tmp_path / "incremental.sqlite", tmp_path / "clean.sqlite"
    snapshot.read_project(root, updated)

    for action in ("edit", "rename", "delete"):
        if action == "edit":
            current.write_text(source, encoding="utf-8")
        elif action == "rename":
            current = current.rename(current.with_name("moved" + current.suffix))
        else:
            current.unlink()
        with snapshot_store.open_snapshot(updated) as previous:
            snapshot.read_project(root, updated, previous=previous)
        snapshot.read_project(root, clean)
        path = current.relative_to(root).as_posix()
        expected = {"internal/cache/uses.py"}
        if action != "delete":
            expected.add(path)
        with snapshot_store.open_snapshot(updated) as left, snapshot_store.open_snapshot(clean) as right:
            assert left["metrics"]["cache_hits"] > 0, action
            assert set(left.iter_paths()) == expected, action
            assert left.get_file("internal/cache/uses.py")["imports"], action
            assert dict(left.iter_files()) == dict(right.iter_files()), action
            assert dict(left.iter_inventory()) == dict(right.iter_inventory()), action
            for key in ("excluded", "scope", "unread", "gaps"):
                assert left.get(key) == right.get(key), (action, key)
        if name and action != "delete":
            assert observe(updated, path, name) == observe(clean, path, name), action


@pytest.mark.parametrize("phase", ["reading", "parsing", "validating"])
def test_interruption_preserves_the_published_snapshot(tmp_path, phase):
    root = tmp_path / "source"
    root.mkdir()
    path = root / "main.js"
    path.write_text("function old() { return 1; }\nold();\n", encoding="utf-8")
    published = tmp_path / "snapshot.sqlite"
    snapshot.read_project(root, published)
    before = published.read_bytes()
    path.write_text("function changed() { return 2; }\nchanged();\n", encoding="utf-8")

    def interrupt(step, count):
        if step == phase and count:
            raise InterruptedError(phase)

    with snapshot_store.open_snapshot(published) as previous, pytest.raises(InterruptedError, match=phase):
        snapshot.read_project(root, published, previous=previous, progress=interrupt)
    assert published.read_bytes() == before
    with snapshot_store.open_snapshot(published) as store:
        assert "old" in store.get_file("main.js")["symbols"]
