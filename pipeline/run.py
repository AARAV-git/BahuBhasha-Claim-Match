"""Unified pipeline entrypoint: python -m pipeline.run [load|embed|calibrate|eval|report|all]."""

import importlib
import sys

from backend.db import repo


def main() -> None:
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    db = repo.connect()

    p01 = importlib.import_module("pipeline.01_prepare")
    p02 = importlib.import_module("pipeline.02_load_db")
    p03 = importlib.import_module("pipeline.03_embed")
    p04 = importlib.import_module("pipeline.04_calibrate")
    p05 = importlib.import_module("pipeline.05_evaluate")
    p06 = importlib.import_module("pipeline.06_report")

    if step in ("all", "load"):
        p01.prepare()
        p02.load_db(db)
    if step in ("all", "embed"):
        p03.embed_corpus(db)
    if step in ("all", "calibrate"):
        p04.calibrate(db)
    if step in ("all", "eval"):
        p05.evaluate(db)
    if step in ("all", "eval", "report"):
        p06.export_reports(db)


if __name__ == "__main__":
    main()
