"""Matcher tests using small fixed vectors (no live API)."""

import numpy as np

from backend.clients.param_client import ParamClient
from backend.core.index import VectorIndex
from backend.core.matcher import ClaimMatcher
from backend.core.thresholds import ThresholdStore
from backend.db import repo


class FixedResponse:
    def __init__(self, data):
        self._data = data
        self.status_code = 200

    def json(self):
        return {"data": self._data}


def test_known_pairs_rank_first(tmp_path, monkeypatch):
    monkeypatch.setenv("PARAM_API_KEY", "test")
    db = repo.connect(str(tmp_path / "matcher.db"))

    vectors = {
        "The bank is closed on 15 August.": [1.0, 0.0, 0.0, 0.0],
        "बैंक 15 अगस्त को बंद रहेगा।": [0.98, 0.1, 0.0, 0.0],
        "बैंक 16 अगस्त को बंद रहेगा।": [0.97, 0.12, 0.0, 0.0],
        "The weather is sunny today.": [0.0, 0.0, 1.0, 0.0],
    }

    def fixed_post(url, headers=None, json=None, timeout=60):
        inp = json["input"] if isinstance(json["input"], list) else [json["input"]]
        return FixedResponse([{"index": i, "embedding": vectors[t]} for i, t in enumerate(inp)])

    client = ParamClient(db, post=fixed_post)
    for sid, (text, lang) in enumerate(
        [
            ("बैंक 15 अगस्त को बंद रहेगा।", "hin"),
            ("बैंक 16 अगस्त को बंद रहेगा।", "hin"),
            ("The weather is sunny today.", "eng"),
        ]
    ):
        db.execute(
            "INSERT INTO texts(sentence_id, lang_code, script, domain, source, split, sentence, text_hash) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (sid, lang, "Deva" if lang == "hin" else "Latn", "news", "test", "test", text, repo.thash(text)),
        )
    db.commit()
    client.embed([t for t in vectors if t != "The bank is closed on 15 August."])

    matcher = ClaimMatcher(VectorIndex(db), ThresholdStore(db), client)
    res = matcher.search("The bank is closed on 15 August.", top_k=3, query_lang="eng")
    assert res["matches"][0]["sentence_id"] == 0
    assert res["matches"][0]["passed"] is True
    # 16 August has high similarity but must be flagged and not pass
    assert res["matches"][1]["sentence_id"] == 1
    assert res["matches"][1]["passed"] is False
    assert "Numbers or dates differ" in res["matches"][1]["flags"]
