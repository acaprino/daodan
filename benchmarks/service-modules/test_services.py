"""What the services question shows and what counts as right, on the example shop. No model.

    pytest --noconftest benchmarks/service-modules/test_services.py
"""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("service_modules", Path(__file__).resolve().parent / "measure.py")  # semantic-modules has a `measure` too
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)

SHOP = {"case": "shop", "set": "development", "repository": "https://github.com/example/shop.git", "modules": [
    {"at": 1, "name": "shop-web", "kind": "npm-package", "folder": "web", "manifest": "web/package.json", "files": 40, "starts": True}], "services": [
    {"at": 2, "name": "web", "file": "compose.yaml", "image": "example/shop:latest", "build": None, "command": None, "after": [3], "rule": ["others", 0],
     "wanted": {"whose": ["project"], "module": [1]}},
    {"at": 3, "name": "db", "file": "compose.yaml", "image": "postgres:16", "build": None, "command": None, "after": [], "rule": ["others", 0],
     "wanted": {"whose": ["others"], "module": [0]}},
    {"at": 4, "name": "jobs", "file": "compose.yaml", "image": None, "build": {"folder": "web", "dockerfile": "web/Dockerfile"}, "command": "node jobs.js",
     "after": [3], "rule": ["runs", 1], "wanted": {"whose": ["project"], "module": [1]}}]}


def test_the_question_names_the_project_its_modules_and_what_each_service_uses() -> None:
    assert measure.text(SHOP).splitlines() == [
        "Project: example/shop", "", "## Modules", "[1] shop-web: npm-package, folder web, web/package.json, 40 source files, starts a program", "", "## Services",
        "[2] web: image example/shop:latest, in compose.yaml, waits for [3]", "[3] db: image postgres:16, in compose.yaml",
        "[4] jobs: built from web with web/Dockerfile, command node jobs.js, in compose.yaml, waits for [3]"]


def test_the_rule_takes_the_image_the_project_publishes_for_somebody_elses() -> None:
    assert [measure.by_rule(service) for service in SHOP["services"]] == [False, True, True]


def test_the_rule_with_the_names_knows_the_image_the_project_publishes() -> None:
    assert [measure.by_names(SHOP, service) for service in SHOP["services"]] == [True, True, True]


def test_the_owner_and_the_module_must_both_be_right() -> None:
    web, db, _ = SHOP["services"]
    assert measure.right(web, "project", 1) and not measure.right(web, "project", 0) and not measure.right(web, "others", 1)
    assert measure.right(db, "others", 0) and not measure.right(db, "others", 1)
