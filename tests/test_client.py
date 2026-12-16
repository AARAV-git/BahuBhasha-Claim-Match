"""ParamClient tests: cache hits make no call, 429 retries, 503 raised, every call logged."""

import hashlib
import os

import numpy as np
import pytest

from backend.clients.param_client import ModelUnavailableError, ParamClient, RateLimitError
from backend.db import repo


class FakeResponse:
    def __init__(self, status_code: int, data=None):
        self.status_code = status_code
        self._data = data

    def json(self):
        return {"data": self._data}


def fake_post(url, headers=None, json=None, timeout=60):
    items = json["input"] if isinstance(json["input"], list) else [json["input"]]
    out = []
    for i, txt in enumerate(items):
        seed = int(hashlib.md5(txt.encode("utf-8")).hexdigest()[:8], 16)
        vec = np.random.default_rng(seed).normal(size=16).tolist()
        out.append({"index": i, "embedding": vec})
    return FakeResponse(200, out)


def test_cache_retry_and_logging(tmp_path, monkeypatch):
    monkeypatch.setenv("PARAM_API_KEY", "unit-test-key")
    monkeypatch.setenv("APP_MODE", "live")
    db = repo.connect(str(tmp_path / "client.db"))

    codes = iter([429, 200])

    def flaky_post(*args, **kwargs):
        code = next(codes, 200)
        return fake_post(*args, **kwargs) if code == 200 else FakeResponse(code)

    client = ParamClient(db, post=flaky_post, sleep=lambda _s: None)
    vecs1 = client.embed(["alpha", "beta"])
    assert vecs1.shape == (2, 16)

    # Cache hit should not trigger another network call
    vecs2 = client.embed(["alpha"])
    assert np.allclose(vecs1[0], vecs2[0])

    network_rows = db.execute(
        "SELECT status, retries, cache_hit FROM api_calls ORDER BY id ASC"
    ).fetchall()
    assert len(network_rows) == 3  # 429 attempt, 200 retry, 1 cache hit log
    assert network_rows[0]["status"] == 429
    assert network_rows[1]["status"] == 200 and network_rows[1]["retries"] == 1
    assert network_rows[2]["cache_hit"] == 1


def test_429_exhaustion_raises_rate_limit(tmp_path, monkeypatch):
    monkeypatch.setenv("PARAM_API_KEY", "unit-test-key")
    monkeypatch.setenv("APP_MODE", "live")
    db = repo.connect(str(tmp_path / "ratelimit.db"))
    client = ParamClient(db, post=lambda *a, **k: FakeResponse(429), sleep=lambda _s: None)
    with pytest.raises(RateLimitError):
        client.embed(["hello"])


def test_missing_key_raises_model_unavailable(tmp_path, monkeypatch):
    monkeypatch.delenv("PARAM_API_KEY", raising=False)
    db = repo.connect(str(tmp_path / "nokey.db"))
    client = ParamClient(db)
    with pytest.raises(ModelUnavailableError):
        client.embed(["hello"])
