import json
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

import db

app = FastAPI(title="food-compare (local)")


class Capture(BaseModel):
    source: str
    url: str
    body: Any                      # already-parsed JSON from the page
    captured_at: str | None = None


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ingest")
def ingest(c: Capture):
    ts = c.captured_at or datetime.now(timezone.utc).isoformat()
    con = db.connect()
    with con:
        cur = con.execute(
            "INSERT INTO raw_captures(source,url,captured_at,json) VALUES(?,?,?,?)",
            (c.source, c.url, ts, json.dumps(c.body)),
        )
    return {"id": cur.lastrowid}


@app.get("/stats")
def stats():
    rows = db.connect().execute(
        "SELECT source, COUNT(*) n, MAX(captured_at) last FROM raw_captures GROUP BY source"
    ).fetchall()
    return [dict(r) for r in rows]
