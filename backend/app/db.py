"""SQLite connection and schema."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE,
  password_hash BLOB NOT NULL, salt BLOB NOT NULL, is_admin INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE COLLATE NOCASE, name TEXT NOT NULL,
  venue TEXT NOT NULL, category TEXT NOT NULL, starts_at TEXT NOT NULL,
  price INTEGER NOT NULL CHECK (price >= 0), seats INTEGER NOT NULL CHECK (seats >= 0),
  deleted INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS bookings (
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users,
  event_id INTEGER NOT NULL REFERENCES events, tickets INTEGER NOT NULL,
  unit_price INTEGER NOT NULL, total INTEGER NOT NULL, booked_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'confirmed', refund INTEGER);
"""


def connect(path: str) -> sqlite3.Connection:
    db = sqlite3.connect(path, timeout=10, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db
