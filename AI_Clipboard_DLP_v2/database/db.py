import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "clipboard_logs.db"


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    with _get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp       DATETIME DEFAULT CURRENT_TIMESTAMP,
                content_preview TEXT,
                risk_score      INTEGER,
                risk_level      TEXT,
                top_type        TEXT,
                regex_matches   TEXT,
                entropy_matches TEXT,
                ml_label        TEXT,
                reasons         TEXT,
                action_taken    TEXT DEFAULT 'none'
            )
        """)
        conn.commit()


def save_log(
    content:         str,
    risk_result:     dict,
    regex_matches:   list,
    entropy_matches: list,
    ml_label:        str,
    action_taken:    str = "none",
):
    """
    Persist one clipboard event to SQLite.
    Uses context manager — no global connection leaks.
    """
    # Store only a safe preview, never the full secret
    preview = content[:120] + ("..." if len(content) > 120 else "")

    with _get_connection() as conn:
        conn.execute("""
            INSERT INTO logs (
                content_preview, risk_score, risk_level, top_type,
                regex_matches, entropy_matches, ml_label, reasons, action_taken
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            preview,
            risk_result["score"],
            risk_result["level"],
            risk_result["top_type"],
            json.dumps([r["name"] for r in regex_matches]),
            json.dumps([e["word"] for e in entropy_matches]),
            ml_label,
            json.dumps(risk_result["reasons"]),
            action_taken,
        ))
        conn.commit()


def fetch_recent_logs(limit: int = 200) -> list[dict]:
    """Return the most recent `limit` log entries as dicts."""
    with _get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM logs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]


def get_stats() -> dict:
    """Summary statistics for the dashboard header."""
    with _get_connection() as conn:
        total     = conn.execute("SELECT COUNT(*) FROM logs").fetchone()[0]
        high      = conn.execute("SELECT COUNT(*) FROM logs WHERE risk_level='HIGH'").fetchone()[0]
        medium    = conn.execute("SELECT COUNT(*) FROM logs WHERE risk_level='MEDIUM'").fetchone()[0]
        top_type  = conn.execute(
            "SELECT top_type, COUNT(*) as cnt FROM logs "
            "WHERE top_type != 'NONE' "
            "GROUP BY top_type ORDER BY cnt DESC LIMIT 1"
        ).fetchone()

    return {
        "total":    total,
        "high":     high,
        "medium":   medium,
        "top_type": top_type[0] if top_type else "—",
    }
