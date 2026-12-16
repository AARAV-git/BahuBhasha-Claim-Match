"""Core matching pipeline: detect script -> embed -> search -> threshold -> rule checks."""

from typing import Any

from backend.clients.param_client import ParamClient
from backend.core.checks import check_warnings
from backend.core.index import VectorIndex, unit
from backend.core.script_detect import LANG_BY_CODE, detect_lang, detect_script
from backend.core.thresholds import ThresholdStore
from backend.db.repo import norm

# Re-export helpers for convenience and backwards compatibility
warnings = check_warnings


class ClaimMatcher:
    """Orchestrates cross-lingual claim matching."""

    def __init__(self, index: VectorIndex, thresholds: ThresholdStore, client: ParamClient):
        self.index = index
        self.thresholds = thresholds
        self.client = client

    def search(
        self,
        text: str,
        top_k: int = 10,
        query_lang: str | None = None,
        threshold_override: float | None = None,
    ) -> dict[str, Any]:
        clean_text = norm(text)
        script = detect_script(clean_text)
        explicit_lang = query_lang if query_lang and query_lang.lower() != "auto" else None
        detected_lang = explicit_lang or detect_lang(clean_text)

        calls_before = self.client.db.execute(
            "SELECT COUNT(*) FROM api_calls WHERE cache_hit = 0 AND status = 200"
        ).fetchone()[0]
        vec = self.client.embed([clean_text], purpose="live")[0]
        calls_after = self.client.db.execute(
            "SELECT COUNT(*) FROM api_calls WHERE cache_hit = 0 AND status = 200"
        ).fetchone()[0]

        raw_hits = self.index.search(vec, top_k=top_k)
        matches: list[dict[str, Any]] = []
        for sid, lang_code, target_script, domain, sentence, score in raw_hits:
            cutoff, source = self.thresholds.get(
                explicit_lang,
                lang_code,
                query_script=script,
                override=threshold_override,
            )
            flags = check_warnings(clean_text, sentence)
            passed = bool(score >= cutoff and not flags)
            lang_info = LANG_BY_CODE.get(lang_code[:3])
            matches.append(
                {
                    "sentence_id": sid,
                    "lang_code": lang_code,
                    "lang_name": lang_info["name"] if lang_info else lang_code,
                    "native_name": lang_info["native_name"] if lang_info else lang_code,
                    "script": target_script or (lang_info["script"] if lang_info else ""),
                    "domain": domain,
                    "text": sentence,
                    "score": round(score, 4),
                    "threshold_used": round(cutoff, 4),
                    "threshold_source": source,
                    "passed": passed,
                    "flags": flags,
                }
            )

        return {
            "query": clean_text,
            "detected_script": script,
            "query_lang": explicit_lang or "auto",
            "guessed_lang": detected_lang,
            "model_calls_made": int(calls_after - calls_before),
            "matches": matches,
        }
