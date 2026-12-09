import json
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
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


HOSTS = {"swiggy.com": "swiggy", "zomato.com": "zomato"}


class FetchReq(BaseModel):
    url: str            # copy from your browser's Network tab (a JSON endpoint you saw load)
    cookie: str = ""    # your own session's Cookie header; used for this one request, never stored
    user_agent: str = ""


@app.post("/fetch")
def fetch(r: FetchReq):
    """One on-demand GET of a URL you give. No crawling, no retries, no evasion: blocked = stop."""
    u = urlparse(r.url)
    host = (u.hostname or "").removeprefix("www.")
    source = next((s for h, s in HOSTS.items() if host == h or host.endswith("." + h)), None)
    if u.scheme != "https" or not source:
        raise HTTPException(400, "only https swiggy.com / zomato.com URLs")
    headers = {"accept": "application/json"}
    if r.cookie: headers["cookie"] = r.cookie
    if r.user_agent: headers["user-agent"] = r.user_agent
    try:
        resp = httpx.get(r.url, headers=headers, timeout=20, follow_redirects=False)
    except httpx.HTTPError as e:
        raise HTTPException(502, f"request failed: {e}")
    if resp.status_code != 200:
        raise HTTPException(502, f"site answered {resp.status_code} (blocked or login/location needed); not retrying")
    try:
        body = resp.json()
    except ValueError:
        raise HTTPException(502, "response was not JSON (likely a challenge/login page); not retrying")
    return ingest(Capture(source=source, url=r.url, body=body))


@app.get("/")
def index():
    return FileResponse(__file__.replace("main.py", "static/index.html"))
