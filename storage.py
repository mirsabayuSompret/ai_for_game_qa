import sqlite3
import threading
import datetime
from typing import List, Dict, Any, Optional


class Storage:
    def __init__(self, db_path: str = "ai_qa.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.lock = threading.Lock()
        self._init_db()

    def _init_db(self):
        with self.lock:
            c = self.conn.cursor()
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    ts TEXT,
                    scenario TEXT,
                    action TEXT,
                    outcome TEXT,
                    meta TEXT
                )
                """
            )
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS bugs (
                    id TEXT PRIMARY KEY,
                    ts TEXT,
                    title TEXT,
                    description TEXT,
                    severity TEXT,
                    recommendation TEXT,
                    scenario TEXT
                )
                """
            )
            self.conn.commit()

    def add_event(self, event: Dict[str, Any]):
        with self.lock:
            c = self.conn.cursor()
            c.execute(
                "INSERT INTO events (id, ts, scenario, action, outcome, meta) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    event.get("id"),
                    event.get("ts"),
                    event.get("scenario"),
                    event.get("action"),
                    event.get("outcome"),
                    event.get("meta", ""),
                ),
            )
            self.conn.commit()

    def add_bug(self, bug: Dict[str, Any]):
        with self.lock:
            c = self.conn.cursor()
            c.execute(
                "INSERT INTO bugs (id, ts, title, description, severity, recommendation, scenario) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    bug.get("id"),
                    bug.get("ts"),
                    bug.get("title"),
                    bug.get("description"),
                    bug.get("severity"),
                    bug.get("recommendation"),
                    bug.get("scenario"),
                ),
            )
            self.conn.commit()

    def get_events(self, limit: int = 200) -> List[Dict[str, Any]]:
        with self.lock:
            c = self.conn.cursor()
            c.execute("SELECT id, ts, scenario, action, outcome, meta FROM events ORDER BY ts DESC LIMIT ?", (limit,))
            rows = c.fetchall()
        return [
            {"id": r[0], "ts": r[1], "scenario": r[2], "action": r[3], "outcome": r[4], "meta": r[5]}
            for r in rows
        ]

    def get_bugs(self) -> List[Dict[str, Any]]:
        with self.lock:
            c = self.conn.cursor()
            c.execute("SELECT id, ts, title, description, severity, recommendation, scenario FROM bugs ORDER BY ts DESC")
            rows = c.fetchall()
        return [
            {
                "id": r[0],
                "ts": r[1],
                "title": r[2],
                "description": r[3],
                "severity": r[4],
                "recommendation": r[5],
                "scenario": r[6],
            }
            for r in rows
        ]

    def clear(self):
        with self.lock:
            c = self.conn.cursor()
            c.execute("DELETE FROM events")
            c.execute("DELETE FROM bugs")
            self.conn.commit()
