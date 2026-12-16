"""05_evaluate.py: Run cross-lingual and hard-negative evaluation on test split."""

import sqlite3
import time

from backend.clients.param_client import ParamClient
from backend.db import repo
from evaluation.crosslingual import evaluate_crosslingual
from evaluation.hard_negatives import evaluate_hard_negatives


def evaluate(db: sqlite3.Connection, client: ParamClient | None = None) -> str:
    run_id = time.strftime("%Y%m%d-%H%M%S")
    thresholds = {
        (r[0], r[1]): float(r[2])
        for r in db.execute("SELECT lang_a, lang_b, threshold FROM thresholds").fetchall()
    }
    rows = evaluate_crosslingual(db, run_id, thresholds)
    client = client or ParamClient(db)
    try:
        rows.extend(evaluate_hard_negatives(db, client, run_id, thresholds))
    except Exception as exc:
        print(f"Skipping live custom_pairs evaluation: {exc}")

    if rows:
        db.executemany(
            "INSERT INTO eval_results(run_id, split, metric, lang_a, lang_b, value) VALUES (?, ?, ?, ?, ?, ?)",
            rows,
        )
        db.commit()
    return run_id


if __name__ == "__main__":
    conn = repo.connect()
    rid = evaluate(conn)
    print(f"Completed evaluation run_id={rid}")
