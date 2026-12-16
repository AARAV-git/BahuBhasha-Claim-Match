"""FastAPI endpoint contract tests with mocked ParamClient."""

import hashlib

import numpy as np
from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.clients.param_client import ParamClient
from backend.db import repo


class FakeResponse:
    def __init__(self, data):
        self.status_code = 200
        self._data = data

    def json(self):
        return {"data": self._data}


def deterministic_post(url, headers=None, json=None, timeout=60):
    items = json["input"] if isinstance(json["input"], list) else [json["input"]]
    out = []
    for i, txt in enumerate(items):
        seed = int(hashlib.md5(txt.encode("utf-8")).hexdigest()[:8], 16)
        vec = np.random.default_rng(seed).normal(size=16).tolist()
        out.append({"index": i, "embedding": vec})
    return FakeResponse(out)


def test_all_endpoints_and_error_contract(tmp_path, monkeypatch):
    monkeypatch.setenv("PARAM_API_KEY", "test-key")
    db = repo.connect(str(tmp_path / "api.db"))
    client = ParamClient(db, post=deterministic_post)

    for sid in range(4):
        for lang in ("eng", "hin"):
            sentence = f"claim {sid}"
            db.execute(
                "INSERT INTO texts(sentence_id, lang_code, script, domain, source, split, sentence, text_hash) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (sid, lang, "Latn", "news", "test", "dev", sentence, repo.thash(sentence)),
            )
    db.commit()
    client.embed([f"claim {i}" for i in range(4)])

    api = TestClient(create_app(db, client))

    assert api.get("/api/health").json()["indexed_vectors"] == 8
    assert len(api.get("/api/languages").json()["languages"]) == 23

    search_res = api.post("/api/search", json={"text": "claim 2", "top_k": 5})
    assert search_res.status_code == 200
    assert search_res.json()["matches"][0]["sentence_id"] == 2

    bad_res = api.post("/api/search", json={"text": "   "})
    assert bad_res.status_code == 400
    assert bad_res.json()["error"]["code"] == "bad_input"

    s1 = api.post("/api/items", json={"text": "claim 1"}).json()
    s2 = api.post("/api/items", json={"text": "claim 1"}).json()
    assert s1["is_new_story"] is True
    assert s2["is_new_story"] is False
    assert len(api.get("/api/stories").json()["stories"]) == 1

    assert "thresholds" in api.get("/api/thresholds").json()
    assert "headline" in api.get("/api/eval/summary").json()
    assert "cells" in api.get("/api/eval/matrix").json()
    assert "categories" in api.get("/api/eval/hard-negatives").json()
    assert "failures" in api.get("/api/eval/failures").json()
    assert "calls" in api.get("/api/calls").json()
    assert "network_calls" in api.get("/api/calls/summary").json()
    assert "examples" in api.get("/api/demo/examples").json()
