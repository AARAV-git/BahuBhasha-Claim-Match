"""The only module allowed to call the Param 2 Embedding API."""

import os
import sqlite3
import time
from typing import Callable

import numpy as np
import requests

from backend.db.repo import norm, thash

URL = "https://api-3cf4b59f.bharatgen.com/v1/embeddings"
MODEL = "param2-embedding"


class RateLimitError(RuntimeError):
    """Raised when the Param 2 API returns HTTP 429 after retries."""


class ModelUnavailableError(RuntimeError):
    """Raised when the Param 2 API is unreachable, unconfigured, or in demo mode."""


class ParamClient:
    """Wrapper around Param 2 Embedding API with caching, batching, retries, and call logging."""

    def __init__(
        self,
        db: sqlite3.Connection,
        post: Callable = requests.post,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.db = db
        self.post = post
        self.sleep = sleep

    def _cached(self, text_hash: str) -> np.ndarray | None:
        row = self.db.execute(
            "SELECT vector FROM embeddings WHERE text_hash = ?", (text_hash,)
        ).fetchone()
        return np.frombuffer(row[0], np.float32) if row else None

    def _log_call(
        self,
        purpose: str,
        n_texts: int,
        latency_ms: int,
        status: int,
        retries: int,
        cache_hit: int = 0,
    ) -> None:
        self.db.execute(
            "INSERT INTO api_calls(purpose, n_texts, latency_ms, status, retries, cache_hit) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (purpose, n_texts, latency_ms, status, retries, cache_hit),
        )
        self.db.commit()

    def is_live_configured(self) -> bool:
        """Return True if live API calls are enabled and an API key is present."""
        if os.getenv("APP_MODE", "live").lower() == "demo":
            return False
        return bool(os.getenv("PARAM_API_KEY", "").strip())

    def _call(self, texts: list[str], purpose: str) -> list[list[float]]:
        if os.getenv("APP_MODE", "live").lower() == "demo":
            raise ModelUnavailableError("Demo mode active: only cached embeddings are available")

        api_key = os.getenv("PARAM_API_KEY", "").strip()
        if not api_key:
            raise ModelUnavailableError("PARAM_API_KEY is not configured; switching to demo mode")

        used = self.db.execute(
            "SELECT COUNT(*) FROM api_calls WHERE purpose = 'live' AND cache_hit = 0 AND date(ts) = date('now')"
        ).fetchone()[0]
        cap = int(os.getenv("DAILY_LIVE_CALL_CAP", "2000"))
        if purpose == "live" and used >= cap:
            raise RateLimitError("Daily live API call cap reached")

        last_status = 503
        for attempt in range(4):
            t0 = time.perf_counter()
            try:
                resp = self.post(
                    URL,
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={"model": MODEL, "input": texts if len(texts) > 1 else texts[0]},
                    timeout=60,
                )
            except OSError as exc:
                latency = int((time.perf_counter() - t0) * 1000)
                self._log_call(purpose, len(texts), latency, 503, attempt, cache_hit=0)
                if attempt < 3:
                    self.sleep(2**attempt)
                    continue
                raise ModelUnavailableError(f"Param API unreachable: {exc}") from exc

            latency = int((time.perf_counter() - t0) * 1000)
            last_status = resp.status_code
            self._log_call(purpose, len(texts), latency, last_status, attempt, cache_hit=0)

            if last_status == 200:
                data = resp.json()["data"]
                return [d["embedding"] for d in sorted(data, key=lambda d: d.get("index", 0))]
            if last_status == 429 or last_status >= 500:
                if attempt < 3:
                    self.sleep(2**attempt)
                    continue
                break
            raise ModelUnavailableError(f"Param API error HTTP {last_status}")

        if last_status == 429:
            raise RateLimitError("Param 2 API rate limit exceeded (HTTP 429). Please retry shortly.")
        raise ModelUnavailableError(f"Param 2 API unavailable (HTTP {last_status})")

    def embed(self, texts: list[str], purpose: str = "live", batch: int = 32) -> np.ndarray:
        """Return (N, D) float32 embeddings, checking SQLite cache before any API call."""
        normalized = [norm(t) for t in texts]
        hashes = [thash(t) for t in normalized]

        missing_pairs: list[tuple[str, str]] = []
        seen_hashes: set[str] = set()
        for text, h in zip(normalized, hashes):
            if h not in seen_hashes and self._cached(h) is None:
                seen_hashes.add(h)
                missing_pairs.append((text, h))

        if not missing_pairs and purpose == "live" and normalized:
            self._log_call("live", len(normalized), 0, 200, 0, cache_hit=1)

        for i in range(0, len(missing_pairs), batch):
            chunk = missing_pairs[i : i + batch]
            chunk_texts = [t for t, _ in chunk]
            vectors = self._call(chunk_texts, purpose)
            for (_, h), vec in zip(chunk, vectors, strict=True):
                arr = np.asarray(vec, np.float32)
                self.db.execute(
                    "INSERT OR REPLACE INTO embeddings(text_hash, model, dim, vector) VALUES (?, ?, ?, ?)",
                    (h, MODEL, int(arr.shape[0]), arr.tobytes()),
                )
            self.db.commit()

        return np.stack([self._cached(h) for h in hashes])
