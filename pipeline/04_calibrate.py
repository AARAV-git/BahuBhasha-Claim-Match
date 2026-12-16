"""04_calibrate.py: Calibrate per-language-pair thresholds on the dev split only."""

import sqlite3

import numpy as np

from evaluation.crosslingual import iter_language_pairs, load_split_vectors


def calibrate(db: sqlite3.Connection) -> int:
    data = load_split_vectors(db, "dev")
    count = 0
    for lang_a, lang_b, _ids, sim in iter_language_pairs(data):
        pos = np.diag(sim).copy()
        neg = np.where(np.eye(len(sim), dtype=bool), -2.0, sim).max(axis=1)
        grid = np.unique(np.concatenate([pos, neg]))
        accs = [((pos >= t).mean() + (neg < t).mean()) / 2.0 for t in grid]
        best_idx = int(np.argmax(accs))
        db.execute(
            "INSERT OR REPLACE INTO thresholds(lang_a, lang_b, threshold, dev_metric) VALUES (?, ?, ?, ?)",
            (lang_a, lang_b, float(grid[best_idx]), float(accs[best_idx])),
        )
        count += 1
    db.commit()
    return count


if __name__ == "__main__":
    from backend.db import repo

    conn = repo.connect()
    n = calibrate(conn)
    print(f"Calibrated {n} language-pair thresholds")
