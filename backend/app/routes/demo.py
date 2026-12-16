"""Pre-saved demo examples endpoint for offline / post-deadline judging."""

import json
import pathlib

from fastapi import APIRouter

router = APIRouter(prefix="/api/demo", tags=["demo"])

DEMO_PATHS = [
    pathlib.Path("frontend/public/demo/examples.json"),
    pathlib.Path("results/demo_examples.json"),
]


@router.get("/examples")
def demo_examples():
    for path in DEMO_PATHS:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    return {"examples": []}
