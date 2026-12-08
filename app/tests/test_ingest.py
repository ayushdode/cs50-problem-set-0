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
