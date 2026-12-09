"""The applications `measure.py` reads: every real application the earlier measures of Express's and Hono's reader used, at the same
commit. Nothing of an application is in the repository: `measure.py` fetches it at its commit into the work folder of the run (Modal).
The applications of the Python sources (Flask, FastAPI, Django), measured and removed, are in this file at commit c2b1c175.
"""
from __future__ import annotations

EXPRESS, HONO = "express", "hono"

# name -> (framework, repository, commit, licence, folder of the project in the repository)
APPS = {
    # Express (pins of `benchmarks/express-routes/cases.py`)
    "node-express-boilerplate": (EXPRESS, "hagopj13/node-express-boilerplate", "179ae84efec61b14206d0305d941daed6c6d07f9", "MIT", "."),
    "anything-llm": (EXPRESS, "Mintplex-Labs/anything-llm", "593c0943facbe0a5e1cfac2d7616f15707a9317a", "MIT", "."),
    "juice-shop": (EXPRESS, "juice-shop/juice-shop", "c9f99228d9d56afb5f5ca7925376292f7fa44b13", "MIT", "."),
    "tududi": (EXPRESS, "chrisvel/tududi", "71da9d7b34dfd1600657e9c5ddf40420206fd263", "MIT", "."),
    # Hono (pins of `benchmarks/hono-routes/apps.py`; Documenso at the commit of `examples/documenso/source.json`)
    "documenso": (HONO, "documenso/documenso", "209d454491eb30f1b91e01ae6a48316a81716257", "AGPL-3.0", "."),
    "ramen-api": (HONO, "yusukebe/ramen-api", "a2d3f10137fdd8a128b61b09e022fa7421bc3bf3", "MIT", "."),
    "hono-open-api-starter": (HONO, "w3cj/hono-open-api-starter", "0d5f3bf523f525667d58edb38011e377e5898fc4", "MIT", "."),
}
