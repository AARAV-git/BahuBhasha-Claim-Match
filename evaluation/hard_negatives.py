"""Hard-negative evaluation on hand-written negation, number, same-topic, and romanized pairs."""

import sqlite3

from backend.clients.param_client import ParamClient
from backend.core.checks import check_warnings
from backend.core.index import unit
from backend.core.thresholds import DEFAULT_THRESHOLD


def evaluate_hard_negatives(
    db: sqlite3.Connection,
    client: ParamClient,
    run_id: str,
    thresholds: dict[tuple[str, str], float],
) -> list[tuple[str, str, str, str, str, float]]:
    """Compare model-only vs model + rule checks on custom_pairs."""
    pairs = db.execute(
        "SELECT text_a, text_b, label, type, lang_a, lang_b FROM custom_pairs"
    ).fetchall()
    rows: list[tuple[str, str, str, str, str, float]] = []
    for ta, tb, label, kind, lang_a, lang_b in pairs:
        va, vb = unit(client.embed([ta, tb], purpose="eval"))
        sim = float(va @ vb)
        cutoff = thresholds.get((lang_a, lang_b), DEFAULT_THRESHOLD)
        model_pred = sim >= cutoff
        checked_pred = model_pred and not check_warnings(ta, tb)
        rows.append((run_id, "custom", f"{kind}_model_only", lang_a, lang_b, float(model_pred == bool(label))))
        rows.append((run_id, "custom", f"{kind}_with_checks", lang_a, lang_b, float(checked_pred == bool(label))))
    return rows
