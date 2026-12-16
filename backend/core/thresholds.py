"""Per-language-pair threshold lookup with script-group and global fallbacks."""

import sqlite3
from statistics import mean

from backend.core.script_detect import LANGUAGES

DEFAULT_THRESHOLD = 0.75

_SCRIPT_TO_LANGS: dict[str, list[str]] = {}
for _lang in LANGUAGES:
    _SCRIPT_TO_LANGS.setdefault(_lang["script"], []).append(_lang["code"])


class ThresholdStore:
    """Loads calibrated thresholds from SQLite and resolves pair or script-group cutoffs."""

    def __init__(self, db: sqlite3.Connection):
        self.pair_map: dict[tuple[str, str], tuple[float, float]] = {}
        self.reload(db)

    def reload(self, db: sqlite3.Connection) -> None:
        rows = db.execute(
            "SELECT lang_a, lang_b, threshold, dev_metric FROM thresholds"
        ).fetchall()
        self.pair_map = {
            (r[0][:3], r[1][:3]): (float(r[2]), float(r[3])) for r in rows
        }

    @property
    def global_threshold(self) -> float:
        if not self.pair_map:
            return DEFAULT_THRESHOLD
        return float(mean(v[0] for v in self.pair_map.values()))

    def get(
        self,
        query_lang: str | None,
        target_lang: str,
        query_script: str | None = None,
        override: float | None = None,
    ) -> tuple[float, str]:
        """Return (threshold, source_label) for a (query, target) pair."""
        if override is not None:
            return float(override), "slider_override"

        t_code = target_lang[:3]
        if query_lang and query_lang.lower() != "auto":
            q_code = query_lang[:3]
            if q_code == t_code:
                return 0.85, "same_language"
            if (q_code, t_code) in self.pair_map:
                return self.pair_map[(q_code, t_code)][0], f"pair:{q_code}-{t_code}"
            if (t_code, q_code) in self.pair_map:
                return self.pair_map[(t_code, q_code)][0], f"pair:{t_code}-{q_code}"

        if query_script and query_script in _SCRIPT_TO_LANGS:
            candidates = [
                self.pair_map[(ql, t_code)][0]
                for ql in _SCRIPT_TO_LANGS[query_script]
                if (ql, t_code) in self.pair_map
            ]
            if candidates:
                return float(mean(candidates)), f"script:{query_script}-{t_code}"

        if self.pair_map:
            return self.global_threshold, "global_mean"
        return DEFAULT_THRESHOLD, "default"
