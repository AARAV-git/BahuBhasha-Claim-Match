"""Script-consistency and romanized-text evaluation helpers."""

import sqlite3

from backend.clients.param_client import ParamClient
from backend.core.index import unit
from backend.core.script_detect import detect_script
from backend.core.thresholds import DEFAULT_THRESHOLD


def evaluate_romanized_pairs(
    db: sqlite3.Connection,
    client: ParamClient,
    run_id: str,
    thresholds: dict[tuple[str, str], float],
) -> list[dict]:
    """Inspect romanized pairs in custom_pairs and return detailed scores."""
    pairs = db.execute(
        "SELECT text_a, text_b, label, lang_a, lang_b FROM custom_pairs WHERE type = 'romanized'"
    ).fetchall()
    results = []
    for ta, tb, label, lang_a, lang_b in pairs:
        va, vb = unit(client.embed([ta, tb], purpose="eval"))
        sim = float(va @ vb)
        cutoff = thresholds.get((lang_a, lang_b), DEFAULT_THRESHOLD)
        results.append(
            {
                "text_a": ta,
                "text_b": tb,
                "script_a": detect_script(ta),
                "script_b": detect_script(tb),
                "score": round(sim, 4),
                "threshold": round(cutoff, 4),
                "expected_match": bool(label),
                "predicted_match": sim >= cutoff,
            }
        )
    return results
