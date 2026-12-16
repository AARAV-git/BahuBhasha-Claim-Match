"""Story clustering over live user items using embedding centroids and rule checks."""

import sqlite3
from typing import Any

import numpy as np

from backend.clients.param_client import ParamClient
from backend.core.checks import check_warnings
from backend.core.index import unit
from backend.core.script_detect import detect_lang, detect_script
from backend.core.thresholds import ThresholdStore
from backend.db.repo import norm


def add_item_to_story(
    db: sqlite3.Connection,
    client: ParamClient,
    thresholds: ThresholdStore,
    text: str,
    query_lang: str | None = None,
) -> dict[str, Any]:
    """Embed a message, compare with existing story centroids, and join or create a story."""
    clean_text = norm(text)
    script = detect_script(clean_text)
    lang = (query_lang if query_lang and query_lang != "auto" else detect_lang(clean_text))[:3]
    vec = unit(client.embed([clean_text], purpose="live")[0])

    rows = db.execute(
        "SELECT id, text, lang, script, cluster_id, ts FROM user_items ORDER BY id ASC"
    ).fetchall()

    clusters: dict[int, list[sqlite3.Row]] = {}
    for row in rows:
        clusters.setdefault(int(row["cluster_id"]), []).append(row)

    best_score = -1.0
    best_cid: int | None = None

    if clusters:
        all_texts = [r["text"] for r in rows]
        all_vecs = unit(client.embed(all_texts, purpose="cluster"))
        text_to_vec = {t: v for t, v in zip(all_texts, all_vecs)}

        for cid, members in clusters.items():
            member_vecs = np.stack([text_to_vec[m["text"]] for m in members])
            centroid = unit(member_vecs.mean(axis=0))
            score = float(vec @ centroid)
            rep = members[0]
            cutoff, _ = thresholds.get(lang, rep["lang"], query_script=script)
            if score >= cutoff and score > best_score:
                if not any(check_warnings(clean_text, m["text"]) for m in members):
                    best_score = score
                    best_cid = cid

    is_new_story = best_cid is None
    if is_new_story:
        best_cid = int(
            db.execute("SELECT COALESCE(MAX(cluster_id), 0) + 1 FROM user_items").fetchone()[0]
        )

    db.execute(
        "INSERT INTO user_items(text, lang, script, cluster_id) VALUES (?, ?, ?, ?)",
        (clean_text, lang, script, best_cid),
    )
    db.commit()

    members = db.execute(
        "SELECT id, text, lang, script, cluster_id, ts FROM user_items WHERE cluster_id = ? ORDER BY id ASC",
        (best_cid,),
    ).fetchall()
    return {
        "cluster_id": best_cid,
        "is_new_story": is_new_story,
        "similarity": round(max(best_score, 0.0), 4) if not is_new_story else 1.0,
        "languages": sorted({m["lang"] for m in members}),
        "items": [dict(m) for m in members],
    }


def list_stories(db: sqlite3.Connection) -> list[dict[str, Any]]:
    """Return all grouped stories sorted by most recent activity."""
    rows = db.execute(
        "SELECT id, text, lang, script, cluster_id, ts FROM user_items ORDER BY id DESC"
    ).fetchall()
    grouped: dict[int, list[dict[str, Any]]] = {}
    for r in rows:
        grouped.setdefault(int(r["cluster_id"]), []).append(dict(r))

    stories = []
    for cid, items in grouped.items():
        langs = sorted({i["lang"] for i in items})
        stories.append(
            {
                "cluster_id": cid,
                "language_count": len(langs),
                "languages": langs,
                "item_count": len(items),
                "items": list(reversed(items)),
            }
        )
    stories.sort(key=lambda s: s["cluster_id"], reverse=True)
    return stories
