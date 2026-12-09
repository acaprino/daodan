"""The applications `measure.py` reads: every real application the earlier measures of the route sources used, at the same commit, and
the fixtures of the Python sources' tests as controls. Nothing of a real application is in the repository: `measure.py` fetches it at its
commit into the work folder of the run (Modal), and only Daodan's container runs its code.

`values` are the variables a person writes for the start command of the folder in the App (`commands.set_env_values`, slot `starts`): only
what the application itself documents as needed to start, with a test value. They reach the dynamic condition alone, as they reach the
dynamic step; the static condition never has them.
"""
from __future__ import annotations

FLASK, FASTAPI, DJANGO, EXPRESS, HONO = "flask", "fastapi", "django", "express", "hono"
PYTHON = (FLASK, FASTAPI, DJANGO)
FIXTURES = "tests/fixtures/benchmarks"

# name -> (framework, repository, commit, licence, folder of the project in the repository, values for `starts` at that folder)
APPS = {
    # Flask (pins of `benchmarks/flask-routes/apps.py`, removed with 831bf18b)
    "ctfd": (FLASK, "CTFd/CTFd", "f9fa28b2f17b22ec6c631a5b745f47573966f7f2", "Apache-2.0", ".", {}),
    "redash": (FLASK, "getredash/redash", "f561a53dc55eeb3f20615be951560dc78bb23f4c", "BSD-2-Clause", ".",
               {"FLASK_APP": "redash.wsgi", "REDASH_COOKIE_SECRET": "daodan-measure"}),  # its README's `.env` and `manage.py`
    "microblog-api": (FLASK, "miguelgrinberg/microblog-api", "e250d7115b47010ff0e7051d5868485fff4e32fb", "MIT", ".", {}),
    "shhh": (FLASK, "smallwat3r/shhh", "448acf4bed058d27a28a939b1ff5fba1601e2273", "MIT", ".", {"FLASK_ENV": "testing"}),
    # FastAPI (pins of `benchmarks/fastapi-routes/apps.py`)
    "fastapi-template": (FASTAPI, "fastapi/full-stack-fastapi-template", "77e550a73bb49dd2967622c5ed11bf7a49603c93", "MIT", ".", {}),
    "fastapi-users": (FASTAPI, "fastapi-users/fastapi-users", "e9c57ff7ff2fd385bb0f6f795b524e9736b64290", "MIT", "examples/sqlalchemy", {}),
    # Django (pins of `benchmarks/django-routes/real_probe.py`)
    "healthchecks": (DJANGO, "healthchecks/healthchecks", "c1039ad23395162c5e2f17d324d8ccdaa60a1d14", "BSD-3-Clause", ".", {}),
    "defectdojo": (DJANGO, "DefectDojo/django-DefectDojo", "cd0a4483a224707f72a0fc3112359089c1446b55", "BSD-3-Clause", ".", {}),
    "bakerydemo": (DJANGO, "wagtail/bakerydemo", "890285b95dcf980215ab9e9942d64ed2b47c48c3", "BSD-3-Clause", ".", {}),
    # Express (pins of `benchmarks/express-routes/cases.py`)
    "node-express-boilerplate": (EXPRESS, "hagopj13/node-express-boilerplate", "179ae84efec61b14206d0305d941daed6c6d07f9", "MIT", ".", {}),
    "anything-llm": (EXPRESS, "Mintplex-Labs/anything-llm", "593c0943facbe0a5e1cfac2d7616f15707a9317a", "MIT", ".", {}),
    "juice-shop": (EXPRESS, "juice-shop/juice-shop", "c9f99228d9d56afb5f5ca7925376292f7fa44b13", "MIT", ".", {}),
    "tududi": (EXPRESS, "chrisvel/tududi", "71da9d7b34dfd1600657e9c5ddf40420206fd263", "MIT", ".", {}),
    # Hono (pins of `benchmarks/hono-routes/apps.py`; Documenso at the commit of `examples/documenso/source.json`)
    "documenso": (HONO, "documenso/documenso", "209d454491eb30f1b91e01ae6a48316a81716257", "AGPL-3.0", ".", {}),
    "ramen-api": (HONO, "yusukebe/ramen-api", "a2d3f10137fdd8a128b61b09e022fa7421bc3bf3", "MIT", ".", {}),
    "hono-open-api-starter": (HONO, "w3cj/hono-open-api-starter", "0d5f3bf523f525667d58edb38011e377e5898fc4", "MIT", ".", {}),
    # controls: the fixtures the sources' tests read, written to break a static reader (no commit: this repository)
    "flask-fixture": (FLASK, None, None, "this repository", f"{FIXTURES}/flask-routes/fixture", {}),
    "fastapi-fixture": (FASTAPI, None, None, "this repository", f"{FIXTURES}/fastapi-routes/fixture", {}),
    "django-fixture": (DJANGO, None, None, "this repository", f"{FIXTURES}/django-routes/fixture", {}),
}
REAL = tuple(name for name, app in APPS.items() if app[1])
