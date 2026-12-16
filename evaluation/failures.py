"""Collects concrete retrieval and hard-negative failure examples with explanations."""

import sqlite3
from typing import Any

import numpy as np

from backend.clients.param_client import ParamClient
from backend.core.checks import check_warnings
from backend.core.index import unit
from backend.core.thresholds import DEFAULT_THRESHOLD
from evaluation.crosslingual import iter_language_pairs, load_split_vectors


def collect_failures(
    db: sqlite3.Connection,
    client: ParamClient | None = None,
    thresholds: dict[tuple[str, str], float] | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Collect representative mistakes from test split and custom pairs."""
    th = thresholds or {}
    failures: list[dict[str, Any]] = []

    if client is not None:
        for ta, tb, label, kind, lang_a, lang_b in db.execute(
            "SELECT text_a, text_b, label, type, lang_a, lang_b FROM custom_pairs"
        ).fetchall():
            try:
                va, vb = unit(client.embed([ta, tb], purpose="eval"))
            except Exception:
                continue
            sim = float(va @ vb)
            cutoff = th.get((lang_a, lang_b), DEFAULT_THRESHOLD)
            flags = check_warnings(ta, tb)
            pred = sim >= cutoff and not flags
            if pred != bool(label):
                failures.append(
                    {
                        "category": kind,
                        "lang_a": lang_a,
                        "lang_b": lang_b,
                        "text_a": ta,
                        "text_b": tb,
                        "score": round(sim, 4),
                        "threshold": round(cutoff, 4),
                        "flags": flags,
                        "explanation": (
                            f"Expected {'match' if label else 'no match'}, "
                            f"but got similarity {sim:.3f} vs threshold {cutoff:.3f}."
                        ),
                    }
                )

    data = load_split_vectors(db, "test")
    for lang_a, lang_b, ids, sim in iter_language_pairs(data):
        if len(failures) >= limit:
            break
        diag = np.diag(sim)
        top_idx = np.argmax(sim, axis=1)
        for row_i, col_i in enumerate(top_idx):
            if col_i != row_i:
                sid_q = ids[row_i]
                sid_p = ids[int(col_i)]
                q_text = db.execute(
                    "SELECT sentence FROM texts WHERE sentence_id=? AND lang_code=?",
                    (sid_q, lang_a),
                ).fetchone()[0]
                p_text = db.execute(
                    "SELECT sentence FROM texts WHERE sentence_id=? AND lang_code=?",
                    (sid_p, lang_b),
                ).fetchone()[0]
                failures.append(
                    {
                        "category": "crosslingual_top1_miss",
                        "lang_a": lang_a,
                        "lang_b": lang_b,
                        "text_a": q_text,
                        "text_b": p_text,
                        "score": round(float(sim[row_i, col_i]), 4),
                        "threshold": round(float(diag[row_i]), 4),
                        "flags": check_warnings(q_text, p_text),
                        "explanation": (
                            f"Top-1 retrieved sentence_id={sid_p} ({sim[row_i, col_i]:.3f}) "
                            f"beat true translation sentence_id={sid_q} ({diag[row_i]:.3f})."
                        ),
                    }
                )
                break
    return failures[:limit]
