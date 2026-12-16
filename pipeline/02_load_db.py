"""02_load_db.py: Load prepared long-format CSV and custom pairs into SQLite."""

import csv
import pathlib
import sqlite3

import pandas as pd

from backend.db import repo

LONG_CSV = pathlib.Path("data/processed/long_format.csv")
CUSTOM_CSV = pathlib.Path("data/custom/pairs.csv")


def load_db(
    db: sqlite3.Connection,
    long_csv: pathlib.Path = LONG_CSV,
    custom_csv: pathlib.Path = CUSTOM_CSV,
) -> int:
    if not long_csv.exists():
        import importlib

        prep = importlib.import_module("pipeline.01_prepare")
        prep.prepare(out_path=long_csv)

    df = pd.read_csv(long_csv)
    db.execute("DELETE FROM texts")
    db.executemany(
        """
        INSERT OR IGNORE INTO texts(sentence_id, lang_code, script, domain, source, split, sentence, text_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        df[
            ["sentence_id", "lang_code", "script", "domain", "source", "split", "sentence", "text_hash"]
        ].itertuples(index=False, name=None),
    )

    db.execute("DELETE FROM custom_pairs")
    if custom_csv.exists():
        with open(custom_csv, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        db.executemany(
            """
            INSERT INTO custom_pairs(text_a, text_b, label, type, lang_a, lang_b)
            VALUES (:text_a, :text_b, :label, :type, :lang_a, :lang_b)
            """,
            rows,
        )
    db.commit()
    return int(db.execute("SELECT COUNT(*) FROM texts").fetchone()[0])


if __name__ == "__main__":
    conn = repo.connect()
    count = load_db(conn)
    print(f"Loaded {count} rows into texts table")
