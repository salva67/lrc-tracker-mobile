from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "lrc_tracker.db"


def _get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn



def init_db() -> None:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            division TEXT,
            rival TEXT,
            fecha TEXT,
            cancha TEXT,
            torneo TEXT,
            condicion TEXT,
            clima TEXT,
            arbitro TEXT,
            observador TEXT,
            observaciones TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER NOT NULL,
            minute INTEGER,
            half TEXT,
            zone TEXT,
            code TEXT,
            label TEXT,
            block_name TEXT,
            category TEXT,
            subcategory TEXT,
            observation TEXT,
            points_for INTEGER DEFAULT 0,
            points_against INTEGER DEFAULT 0,
            created_at TEXT,
            FOREIGN KEY(match_id) REFERENCES matches(id)
        )
        """
    )
    conn.commit()
    conn.close()



def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")



def create_match(payload: Dict[str, Any]) -> int:
    conn = _get_connection()
    cur = conn.cursor()
    now = _now_iso()
    cur.execute(
        """
        INSERT INTO matches (
            division, rival, fecha, cancha, torneo, condicion, clima,
            arbitro, observador, observaciones, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.get("division"),
            payload.get("rival"),
            payload.get("fecha"),
            payload.get("cancha"),
            payload.get("torneo"),
            payload.get("condicion"),
            payload.get("clima"),
            payload.get("arbitro"),
            payload.get("observador"),
            payload.get("observaciones"),
            now,
            now,
        ),
    )
    match_id = int(cur.lastrowid)
    conn.commit()
    conn.close()
    return match_id



def update_match(match_id: int, payload: Dict[str, Any]) -> None:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE matches
        SET division=?, rival=?, fecha=?, cancha=?, torneo=?, condicion=?, clima=?,
            arbitro=?, observador=?, observaciones=?, updated_at=?
        WHERE id=?
        """,
        (
            payload.get("division"),
            payload.get("rival"),
            payload.get("fecha"),
            payload.get("cancha"),
            payload.get("torneo"),
            payload.get("condicion"),
            payload.get("clima"),
            payload.get("arbitro"),
            payload.get("observador"),
            payload.get("observaciones"),
            _now_iso(),
            match_id,
        ),
    )
    conn.commit()
    conn.close()



def get_match(match_id: int) -> Optional[Dict[str, Any]]:
    conn = _get_connection()
    cur = conn.cursor()
    row = cur.execute("SELECT * FROM matches WHERE id = ?", (match_id,)).fetchone()
    conn.close()
    return dict(row) if row else None



def list_matches() -> List[Dict[str, Any]]:
    conn = _get_connection()
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT m.*, COUNT(e.id) AS n_events
        FROM matches m
        LEFT JOIN events e ON m.id = e.match_id
        GROUP BY m.id
        ORDER BY date(COALESCE(m.fecha, '1900-01-01')) DESC, m.id DESC
        """
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]



def delete_match(match_id: int) -> None:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM events WHERE match_id = ?", (match_id,))
    cur.execute("DELETE FROM matches WHERE id = ?", (match_id,))
    conn.commit()
    conn.close()



def add_event(match_id: int, payload: Dict[str, Any]) -> int:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO events (
            match_id, minute, half, zone, code, label, block_name,
            category, subcategory, observation, points_for, points_against, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            match_id,
            payload.get("minute"),
            payload.get("half"),
            payload.get("zone"),
            payload.get("code"),
            payload.get("label"),
            payload.get("block_name"),
            payload.get("category"),
            payload.get("subcategory"),
            payload.get("observation"),
            int(payload.get("points_for", 0) or 0),
            int(payload.get("points_against", 0) or 0),
            _now_iso(),
        ),
    )
    event_id = int(cur.lastrowid)
    cur.execute("UPDATE matches SET updated_at = ? WHERE id = ?", (_now_iso(), match_id))
    conn.commit()
    conn.close()
    return event_id



def list_events(match_id: int) -> List[Dict[str, Any]]:
    conn = _get_connection()
    cur = conn.cursor()
    rows = cur.execute(
        "SELECT * FROM events WHERE match_id = ? ORDER BY id DESC",
        (match_id,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]



def delete_event(event_id: int) -> None:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM events WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()
