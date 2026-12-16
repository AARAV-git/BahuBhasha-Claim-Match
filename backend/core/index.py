"""In-memory numpy cosine-similarity index over SQLite-stored embeddings."""

import sqlite3
import numpy as np


def unit(matrix: np.ndarray) -> np.ndarray:
    """L2-normalize a 1D vector or 2D matrix along the last axis."""
    norms = np.linalg.norm(matrix, axis=-1, keepdims=True)
    return matrix / np.clip(norms, 1e-9, None)


class VectorIndex:
    """Loads corpus vectors from SQLite into memory for fast cosine search."""

    def __init__(self, db: sqlite3.Connection):
        self.meta: list[tuple[int, str, str, str, str]] = []
        self.matrix: np.ndarray | None = None
        self.reload(db)

    def reload(self, db: sqlite3.Connection) -> None:
        rows = db.execute(
            """
            SELECT t.sentence_id, t.lang_code, t.script, t.domain, t.sentence, e.vector
            FROM texts t
            JOIN embeddings e USING(text_hash)
            """
        ).fetchall()
        if not rows:
            self.meta = []
            self.matrix = None
            return
        self.meta = [(int(r[0]), r[1], r[2], r[3], r[4]) for r in rows]
        self.matrix = unit(
            np.stack([np.frombuffer(r[5], np.float32) for r in rows])
        )

    def search(
        self, query_vec: np.ndarray, top_k: int = 10
    ) -> list[tuple[int, str, str, str, str, float]]:
        """Return top_k (sentence_id, lang_code, script, domain, sentence, score) tuples."""
        if self.matrix is None or len(self.meta) == 0:
            return []
        scores = self.matrix @ unit(query_vec)
        order = np.argsort(-scores)
        results: list[tuple[int, str, str, str, str, float]] = []
        seen: set[tuple[int, str]] = set()
        for idx in order:
            sid, lang_code, script, domain, sentence = self.meta[int(idx)]
            if (sid, lang_code) in seen:
                continue
            seen.add((sid, lang_code))
            results.append((sid, lang_code, script, domain, sentence, float(scores[int(idx)])))
            if len(results) >= top_k:
                break
        return results
