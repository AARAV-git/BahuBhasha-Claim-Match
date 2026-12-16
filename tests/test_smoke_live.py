"""Manual live API smoke test (skipped unless PARAM_API_KEY is set and -m live is passed)."""

import os

import pytest

from backend.clients.param_client import ParamClient
from backend.db import repo


@pytest.mark.live
def test_smoke_live(tmp_path):
    if not os.getenv("PARAM_API_KEY", "").strip():
        pytest.skip("PARAM_API_KEY not set")
    db = repo.connect(str(tmp_path / "live_smoke.db"))
    client = ParamClient(db)
    vec = client.embed(["नमस्ते भारत"])
    assert vec.shape[0] == 1 and vec.shape[1] > 0
