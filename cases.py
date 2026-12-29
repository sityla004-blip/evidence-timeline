import os
import sqlite3
from datetime import datetime

from events import extract_events
from motion import extract_motion_events
from detect import find_anomalies, find_gps_jumps

DB_PATH = "evidence.db"
PHOTO_TYPES = (".jpg", ".jpeg")
VIDEO_TYPES = (".mp4", ".mov", ".avi", ".mkv")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # rows behave like dictionaries
    conn.execute("PRAGMA foreign_keys = ON")  # make SQLite enforce links between tables
    return conn


def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS cases (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT,
            created_at  TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id   INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
            filename  TEXT NOT NULL,
            file_type TEXT NOT NULL,
            added_at  TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id     INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
            evidence_id INTEGER NOT NULL REFERENCES evidence(id) ON DELETE CASCADE,
            timestamp   TEXT NOT NULL,
            source      TEXT NOT NULL,
            type        TEXT NOT NULL,
            details     TEXT
        );
        CREATE TABLE IF NOT EXISTS flags (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id INTEGER NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
            source  TEXT NOT NULL,
            rule    TEXT NOT NULL,
            details TEXT
        );
        """)


def now():
    return datetime.now().isoformat(timespec="microseconds")


def create_case(name, description=""):
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO cases (name, description, created_at) VALUES (?, ?, ?)",
            (name, description, now()),
        )
        return cur.lastrowid


def add_evidence(case_id, path):
    """Analyse one file and store it plus its events. Returns the number of events, or None if unsupported."""
    lower = path.lower()
    if lower.endswith(PHOTO_TYPES):
        file_type, events = "photo", extract_events(path)
    elif lower.endswith(VIDEO_TYPES):
        file_type, events = "video", extract_motion_events(path)
    else:
        return None

    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO evidence (case_id, filename, file_type, added_at) VALUES (?, ?, ?, ?)",
            (case_id, os.path.basename(path), file_type, now()),
        )
        evidence_id = cur.lastrowid
        for e in events:
            conn.execute(
                "INSERT INTO events (case_id, evidence_id, timestamp, source, type, details) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (case_id, evidence_id, e["timestamp"].isoformat(timespec="microseconds"),
                 e["source"], e["type"], e["details"]),
            )
    return len(events)


def analyze_case(case_id):
    """Run every detector over the case's stored events and save the flags."""
    with connect() as conn:
        rows = conn.execute("SELECT * FROM events WHERE case_id = ?", (case_id,)).fetchall()
        events = [{
            "timestamp": datetime.fromisoformat(r["timestamp"]),
            "source": r["source"],
            "type": r["type"],
            "details": r["details"],
        } for r in rows]

        flags = find_anomalies(events) + find_gps_jumps(events)

        conn.execute("DELETE FROM flags WHERE case_id = ?", (case_id,))  # replace old results
        for f in flags:
            conn.execute(
                "INSERT INTO flags (case_id, source, rule, details) VALUES (?, ?, ?, ?)",
                (case_id, f["source"], f["rule"], f["details"]),
            )
    return flags


def get_timeline(case_id):
    with connect() as conn:
        events = conn.execute(
            "SELECT timestamp, source, type, details FROM events "
            "WHERE case_id = ? ORDER BY timestamp",
            (case_id,),
        ).fetchall()
        flags = conn.execute(
            "SELECT source, rule, details FROM flags WHERE case_id = ?", (case_id,)
        ).fetchall()
    return [dict(e) for e in events], [dict(f) for f in flags]


def list_cases():
    """One summary row per case: how many files, events and flags it has."""
    with connect() as conn:
        rows = conn.execute("""
            SELECT c.id, c.name, c.description, c.created_at,
                   (SELECT COUNT(*) FROM evidence e WHERE e.case_id = c.id) AS files,
                   (SELECT COUNT(*) FROM events  v WHERE v.case_id = c.id) AS events,
                   (SELECT COUNT(*) FROM flags   f WHERE f.case_id = c.id) AS flags
            FROM cases c ORDER BY c.id
        """).fetchall()
    return [dict(r) for r in rows]


def get_case(case_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    return dict(row) if row else None


def delete_case(case_id):
    with connect() as conn:
        conn.execute("DELETE FROM cases WHERE id = ?", (case_id,))   # cascade removes the rest
