"""SQLite persistence for user history and settings."""

from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def _default_db_path() -> Path:
    # Serverless (Vercel) only allows writes under /tmp
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        return Path("/tmp") / "logic_toolkit.db"
    root = Path(__file__).resolve().parents[3]  # project root
    db_dir = root / "database"
    db_dir.mkdir(parents=True, exist_ok=True)
    return db_dir / "logic_toolkit.db"


@dataclass
class HistoryEntry:
    id: int
    module: str
    input_text: str
    output_text: str
    created_at: str
    meta: dict


class HistoryDatabase:
    """Thin SQLite wrapper used by the GUI controller layer."""

    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path else _default_db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    module TEXT NOT NULL,
                    input_text TEXT NOT NULL,
                    output_text TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    meta_json TEXT DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS recent_files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    path TEXT NOT NULL UNIQUE,
                    opened_at TEXT NOT NULL
                );
                """
            )

    def add_history(
        self,
        module: str,
        input_text: str,
        output_text: str,
        meta: dict | None = None,
    ) -> int:
        created = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO history (module, input_text, output_text, created_at, meta_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (module, input_text, output_text, created, json.dumps(meta or {})),
            )
            return int(cur.lastrowid)

    def list_history(self, limit: int = 100, module: str | None = None) -> list[HistoryEntry]:
        with self._connect() as conn:
            if module:
                rows = conn.execute(
                    """
                    SELECT * FROM history WHERE module = ?
                    ORDER BY id DESC LIMIT ?
                    """,
                    (module, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM history ORDER BY id DESC LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
        return [
            HistoryEntry(
                id=row["id"],
                module=row["module"],
                input_text=row["input_text"],
                output_text=row["output_text"],
                created_at=row["created_at"],
                meta=json.loads(row["meta_json"] or "{}"),
            )
            for row in rows
        ]

    def search_history(self, query: str, limit: int = 50) -> list[HistoryEntry]:
        like = f"%{query}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM history
                WHERE input_text LIKE ? OR output_text LIKE ? OR module LIKE ?
                ORDER BY id DESC LIMIT ?
                """,
                (like, like, like, limit),
            ).fetchall()
        return [
            HistoryEntry(
                id=row["id"],
                module=row["module"],
                input_text=row["input_text"],
                output_text=row["output_text"],
                created_at=row["created_at"],
                meta=json.loads(row["meta_json"] or "{}"),
            )
            for row in rows
        ]

    def clear_history(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM history")

    def get_setting(self, key: str, default: str = "") -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT value FROM settings WHERE key = ?", (key,)
            ).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, value),
            )

    def add_recent_file(self, path: str) -> None:
        opened = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO recent_files (path, opened_at) VALUES (?, ?)
                ON CONFLICT(path) DO UPDATE SET opened_at = excluded.opened_at
                """,
                (path, opened),
            )
            # Keep only latest 20
            conn.execute(
                """
                DELETE FROM recent_files WHERE id NOT IN (
                    SELECT id FROM recent_files ORDER BY opened_at DESC LIMIT 20
                )
                """
            )

    def list_recent_files(self, limit: int = 10) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT path FROM recent_files
                ORDER BY opened_at DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [row["path"] for row in rows]
