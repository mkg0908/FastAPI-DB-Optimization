
from fastapi import FastAPI
from pydantic import BaseModel
import asyncpg, os, asyncio, time
from typing import List, Dict, Any, Optional

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/appdb")
POOL: Optional[asyncpg.pool.Pool] = None

class TTLCache:
    def __init__(self, ttl: float = 5.0):
        self.ttl = ttl
        self.store: Dict[str, Any] = {}
        self.exp: Dict[str, float] = {}
        self.lock = asyncio.Lock()
    async def get(self, k: str):
        async with self.lock:
            if k in self.store and self.exp.get(k, 0) > time.time():
                return self.store[k]
            return None
    async def set(self, k: str, v: Any):
        async with self.lock:
            self.store[k] = v
            self.exp[k] = time.time() + self.ttl

cache = TTLCache(ttl=10.0)
app = FastAPI(title="FastAPI DB Optimization Demo")

async def get_pool() -> asyncpg.pool.Pool:
    global POOL
    if POOL is None:
        POOL = await asyncpg.create_pool(DATABASE_URL, min_size=2, max_size=10)
    return POOL

@app.on_event("shutdown")
async def shutdown_event():
    global POOL
    if POOL is not None:
        await POOL.close()
        POOL = None

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/items")
async def items(q: str = "") -> List[Dict[str, Any]]:
    if len(q) < 1:
        return []
    cached = await cache.get(q)
    if cached is not None:
        return cached
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT id, name, price_cents FROM items WHERE name ILIKE $1 ORDER BY id ASC LIMIT 100;",
            f"%{q}%",
        )
        data = [dict(r) for r in rows]
    await cache.set(q, data)
    return data
