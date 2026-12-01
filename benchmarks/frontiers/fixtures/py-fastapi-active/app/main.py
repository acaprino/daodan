import os

import httpx
import redis
from fastapi import FastAPI
from sqlalchemy import create_engine, text

app = FastAPI()
engine = create_engine(os.environ["DATABASE_URL"])
cache = redis.Redis.from_url(os.environ["REDIS_URL"])


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/orders")
def list_orders():
    with engine.connect() as conn:
        rows = [dict(row._mapping) for row in conn.execute(text("SELECT id, item FROM orders ORDER BY id"))]
        table = "ord" + "ers"
        count = conn.execute(text(f"SELECT count(*) FROM {table}")).scalar()
    cache.set("last_endpoint", "orders")
    cached = cache.get("last_endpoint")
    resp = httpx.get("http://127.0.0.1:8000/health", timeout=5.0)
    return {"rows": rows, "count": count, "cached": cached.decode() if cached else None, "health": resp.json()}


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    with engine.connect() as conn:
        row = conn.execute(text("SELECT id, item FROM orders WHERE id = :id"), {"id": order_id}).fetchone()
    return {"order": dict(row._mapping) if row else None}
