"""Database connection, text normalization, and repository helpers."""

import hashlib
import os
import pathlib
import sqlite3
import unicodedata
from typing import Any

from backend.db.models import SCHEMA


def _load_dotenv() -> None:
    env_path = pathlib.Path(".env")
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


_load_dotenv()

DEFAULT_DB_PATH = os.getenv("DB_PATH", "data/store/bahubhasha.db")


def norm(text: str) -> str:
    """Normalize text to Unicode NFC and collapse whitespace."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def thash(text: str) -> str:
    """Return SHA-256 hex digest of normalized text."""
    return hashlib.sha256(norm(text).encode("utf-8")).hexdigest()


def _migrate_legacy_tables(conn: sqlite3.Connection) -> None:
    """Ensure older prototype databases are upgraded to the full schema."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(texts)").fetchall()}
    if cols and "lang" in cols and "lang_code" not in cols:
        conn.execute("ALTER TABLE texts RENAME COLUMN lang TO lang_code")
    if cols and "script" not in cols:
        conn.execute("ALTER TABLE texts ADD COLUMN script TEXT NOT NULL DEFAULT ''")
    if cols and "source" not in cols:
        conn.execute("ALTER TABLE texts ADD COLUMN source TEXT NOT NULL DEFAULT ''")

    call_cols = {r[1] for r in conn.execute("PRAGMA table_info(api_calls)").fetchall()}
    if call_cols and "cache_hit" not in call_cols:
        conn.execute("ALTER TABLE api_calls ADD COLUMN cache_hit INT NOT NULL DEFAULT 0")

    user_cols = {r[1] for r in conn.execute("PRAGMA table_info(user_items)").fetchall()}
    if user_cols and "script" not in user_cols:
        conn.execute("ALTER TABLE user_items ADD COLUMN script TEXT NOT NULL DEFAULT ''")
    conn.commit()


def connect(path: str | None = None) -> sqlite3.Connection:
    """Open a SQLite connection and initialize the schema."""
    db_path = path or os.getenv("DB_PATH", DEFAULT_DB_PATH)
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    _migrate_legacy_tables(conn)
    return conn


def rows_to_dicts(cursor: sqlite3.Cursor) -> list[dict[str, Any]]:
    """Convert cursor rows into plain dictionaries."""
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]


def get_api_calls(db: sqlite3.Connection, limit: int = 200) -> list[dict[str, Any]]:
    cur = db.execute(
        "SELECT ts, purpose, n_texts, latency_ms, status, retries, cache_hit "
        "FROM api_calls ORDER BY ts DESC, rowid DESC LIMIT ?",
        (limit,),
    )
    return rows_to_dicts(cur)


def get_calls_summary(db: sqlite3.Connection) -> dict[str, Any]:
    row = db.execute(
        """
        SELECT
            COUNT(*) AS total_calls,
            COALESCE(SUM(CASE WHEN cache_hit = 0 AND status = 200 THEN 1 ELSE 0 END), 0) AS network_calls,
            COALESCE(SUM(CASE WHEN cache_hit = 1 THEN 1 ELSE 0 END), 0) AS cache_hits,
            COALESCE(SUM(n_texts), 0) AS total_texts,
            COALESCE(AVG(CASE WHEN cache_hit = 0 THEN latency_ms END), 0.0) AS avg_latency_ms
        FROM api_calls
        """
    ).fetchone()
    cached_vectors = db.execute("SELECT COUNT(*) FROM embeddings").fetchone()[0]
    return {
        "total_calls": int(row["total_calls"]),
        "network_calls": int(row["network_calls"]),
        "cache_hits": int(row["cache_hits"]),
        "total_texts": int(row["total_texts"]),
        "avg_latency_ms": round(float(row["avg_latency_ms"]), 1),
        "cached_vectors": int(cached_vectors),
    }


def get_thresholds(db: sqlite3.Connection) -> list[dict[str, Any]]:
    cur = db.execute(
        "SELECT lang_a, lang_b, threshold, dev_metric FROM thresholds ORDER BY lang_a, lang_b"
    )
    return rows_to_dicts(cur)


def get_eval_results(db: sqlite3.Connection, split: str | None = None) -> list[dict[str, Any]]:
    latest = db.execute("SELECT MAX(run_id) FROM eval_results").fetchone()[0]
    if not latest:
        return []
    if split:
        cur = db.execute(
            "SELECT run_id, split, metric, lang_a, lang_b, value "
            "FROM eval_results WHERE run_id = ? AND split = ?",
            (latest, split),
        )
    else:
        cur = db.execute(
            "SELECT run_id, split, metric, lang_a, lang_b, value "
            "FROM eval_results WHERE run_id = ?",
            (latest,),
        )
    return rows_to_dicts(cur)
