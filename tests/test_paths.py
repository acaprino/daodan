"""`daodan.core.paths`: one test of a path inside a folder, and the outermost of some folders by that same test."""
from daodan.core.paths import holders, inside, outermost


def test_the_outermost_folders_are_those_no_other_holds_in_their_order_by_the_same_test_as_inside():
    folders = ["web", "lib/core", "lib", "application", "app", "lib/core/x", "app/a"]
    assert outermost(folders) == ["web", "lib", "application", "app"]  # `app` does not hold `application`
    assert outermost(folders) == [f for f in folders if not any(o != f and inside(f, o) for o in folders)]
    assert outermost(["lib", ".", "web"]) == ["."]
    assert {folder for folder in ["a", "a/b", ".", "", "b", "a/bc"] if inside("a/b/c.py", folder)} == (
        holders("a/b/c.py") & {"a", "a/b", ".", "", "b", "a/bc"})
