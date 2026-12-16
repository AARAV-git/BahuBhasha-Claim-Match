"""Cross-lingual 23x23 language-pair evaluation over IN22-Gen."""

import sqlite3
from typing import Iterator

import numpy as np

from backend.core.index import unit
from backend.core.thresholds import DEFAULT_THRESHOLD
from evaluation.metrics import compute_pair_metrics


def load_split_vectors(db: sqlite3.Connection, split: str) -> dict[str, dict[int, np.ndarray]]:
    """Load unit-normalized vectors grouped by lang_code -> sentence_id."""
    out: dict[str, dict[int, np.ndarray]] = {}
    rows = db.execute(
        """
        SELECT t.lang_code, t.sentence_id, e.vector
        FROM texts t
        JOIN embeddings e USING(text_hash)
        WHERE t.split = ?
        ORDER BY t.sentence_id
        """,
        (split,),
    ).fetchall()
    for lang_code, sid, vec_blob in rows:
        out.setdefault(lang_code, {})[int(sid)] = unit(np.frombuffer(vec_blob, np.float32))
    return out


def iter_language_pairs(
    data: dict[str, dict[int, np.ndarray]]
) -> Iterator[tuple[str, str, list[int], np.ndarray]]:
    """Yield (lang_a, lang_b, shared_ids, similarity_matrix) for all distinct pairs."""
    langs = sorted(data.keys())
    for lang_a in langs:
        for lang_b in langs:
            if lang_a == lang_b:
                continue
            ids = [sid for sid in data[lang_a] if sid in data[lang_b]]
            if len(ids) > 1:
                mat_a = np.stack([data[lang_a][sid] for sid in ids])
                mat_b = np.stack([data[lang_b][sid] for sid in ids])
                yield lang_a, lang_b, ids, mat_a @ mat_b.T


def evaluate_crosslingual(
    db: sqlite3.Connection,
    run_id: str,
    thresholds: dict[tuple[str, str], float],
) -> list[tuple[str, str, str, str, str, float]]:
    """Evaluate all language pairs on the test split."""
    data = load_split_vectors(db, "test")
    rows: list[tuple[str, str, str, str, str, float]] = []
    for lang_a, lang_b, _ids, sim in iter_language_pairs(data):
        cutoff = thresholds.get((lang_a, lang_b), DEFAULT_THRESHOLD)
        metrics = compute_pair_metrics(sim, cutoff)
        for name, val in metrics.items():
            rows.append((run_id, "test", name, lang_a, lang_b, val))
    return rows
