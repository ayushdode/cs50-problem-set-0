import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["FOODDB"] = os.path.join(tempfile.mkdtemp(), "t.db")

from fastapi.testclient import TestClient
import db
from main import app

client = TestClient(app)


def test_ingest_stores_raw_json():
    r = client.post("/ingest", json={"source": "swiggy", "url": "https://x/menu", "body": {"a": [1, 2]}})
    assert r.status_code == 200
    row = db.connect().execute("SELECT source,url,json FROM raw_captures WHERE id=?", (r.json()["id"],)).fetchone()
    assert (row["source"], row["url"]) == ("swiggy", "https://x/menu")
    assert row["json"] == '{"a": [1, 2]}'
    assert client.get("/stats").json()[0]["n"] >= 1


def test_ingest_rejects_missing_fields():
    assert client.post("/ingest", json={"source": "zomato"}).status_code == 422


def test_fetch_rejects_other_hosts_and_http():
    for u in ("https://evil.com/x", "http://www.swiggy.com/x", "https://swiggy.com.evil.com/x"):
        assert client.post("/fetch", json={"url": u}).status_code == 400


def test_fetch_stores_json_and_stops_on_block(monkeypatch):
    import httpx, main
    ok = httpx.Response(200, json={"menu": 1})
    monkeypatch.setattr(main.httpx, "get", lambda *a, **k: ok)
    r = client.post("/fetch", json={"url": "https://www.zomato.com/api/x", "cookie": "a=b"})
    assert r.status_code == 200
    monkeypatch.setattr(main.httpx, "get", lambda *a, **k: httpx.Response(403))
    assert client.post("/fetch", json={"url": "https://www.zomato.com/api/x"}).status_code == 502
