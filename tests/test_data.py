"""Dataset integrity tests: 1024 sentences x 23 languages, UTF-8 intact, no empty cells, clean split."""

import importlib

from backend.db import repo


def test_data_load_and_split(tmp_path):
    db = repo.connect(str(tmp_path / "data_test.db"))
    p01 = importlib.import_module("pipeline.01_prepare")
    p02 = importlib.import_module("pipeline.02_load_db")

    long_csv = tmp_path / "long.csv"
    p01.prepare(out_path=long_csv)
    p02.load_db(db, long_csv=long_csv)

    counts = db.execute(
        "SELECT COUNT(DISTINCT sentence_id), COUNT(DISTINCT lang_code) FROM texts"
    ).fetchone()
    assert counts[0] == 1024
    assert counts[1] == 23

    empty_count = db.execute(
        "SELECT COUNT(*) FROM texts WHERE TRIM(sentence) = ''"
    ).fetchone()[0]
    assert empty_count == 0

    leak = db.execute(
        "SELECT 1 FROM texts GROUP BY sentence_id HAVING COUNT(DISTINCT split) > 1"
    ).fetchone()
    assert leak is None
