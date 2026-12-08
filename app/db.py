import os, sqlite3
from pathlib import Path

DEFAULT = Path(__file__).parent / "data" / "food.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS raw_captures (
  id INTEGER PRIMARY KEY,
  source TEXT NOT NULL,          -- swiggy | zomato | toing ...
  url TEXT NOT NULL,
  captured_at TEXT NOT NULL,     -- ISO-8601 UTC
  json TEXT NOT NULL,
  parsed_at TEXT                 -- set by parsers; NULL = not parsed yet
);
CREATE TABLE IF NOT EXISTS restaurants (
  id INTEGER PRIMARY KEY,
  platform TEXT NOT NULL, platform_id TEXT NOT NULL,
  name TEXT NOT NULL, locality TEXT, lat REAL, lng REAL, rating REAL,
  last_seen TEXT,
  UNIQUE(platform, platform_id)
);
CREATE TABLE IF NOT EXISTS items (
  id INTEGER PRIMARY KEY,
  restaurant_id INTEGER NOT NULL REFERENCES restaurants(id),
  platform_item_id TEXT,
  name TEXT NOT NULL, description TEXT,
  is_veg INTEGER,                -- 1 veg, 0 non-veg, NULL unknown
  serving TEXT,
  UNIQUE(restaurant_id, name)
);
CREATE TABLE IF NOT EXISTS prices (
  id INTEGER PRIMARY KEY,
  item_id INTEGER NOT NULL REFERENCES items(id),
  price REAL NOT NULL, captured_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bills (
  id INTEGER PRIMARY KEY,
  platform TEXT NOT NULL,
  restaurant_id INTEGER REFERENCES restaurants(id),
  item_subtotal REAL, packaging REAL, platform_fee REAL, delivery_fee REAL,
  gst REAL, discount REAL, final_total REAL,
  captured_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_prices_item ON prices(item_id, captured_at);
"""

def connect() -> sqlite3.Connection:
    path = Path(os.environ.get("FOODDB", DEFAULT))
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con
