"""Evaluation metrics, language matrix, hard negatives, and failure cases endpoints."""

import json
import pathlib
from statistics import mean
from typing import Any

from fastapi import APIRouter, Request

from backend.db.repo import get_eval_results

router = APIRouter(prefix="/api/eval", tags=["evaluation"])

RESULTS_DIR = pathlib.Path("results")
DEMO_DIR = pathlib.Path("frontend/public/demo")


def _load_json_fallback(filename: str, default: Any) -> Any:
    for folder in (RESULTS_DIR, DEMO_DIR):
        path = folder / filename
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    return default


@router.get("/summary")
def eval_summary(request: Request):
    state = request.app.state.ctx
    rows = get_eval_results(state.db, split="test")
    if rows:
        by_metric: dict[str, list[float]] = {}
        per_lang: dict[str, dict[str, list[float]]] = {}
        for r in rows:
            by_metric.setdefault(r["metric"], []).append(float(r["value"]))
            per_lang.setdefault(r["lang_a"], {}).setdefault(r["metric"], []).append(
                float(r["value"])
            )
        headline = {k: round(mean(v), 4) for k, v in by_metric.items()}
        languages = [
            {
                "lang_code": lang,
                **{m: round(mean(vals), 4) for m, vals in metrics.items()},
            }
            for lang, metrics in sorted(per_lang.items())
        ]
        return {"run_id": rows[0]["run_id"], "headline": headline, "per_language": languages}
    return _load_json_fallback(
        "eval_summary.json",
        {"run_id": "none", "headline": {}, "per_language": []},
    )


@router.get("/matrix")
def eval_matrix(request: Request, metric: str = "top1"):
    state = request.app.state.ctx
    rows = [r for r in get_eval_results(state.db, split="test") if r["metric"] == metric]
    if rows:
        langs = sorted({r["lang_a"] for r in rows} | {r["lang_b"] for r in rows})
        cells = {f"{r['lang_a']}:{r['lang_b']}": round(float(r["value"]), 4) for r in rows}
        return {"metric": metric, "languages": langs, "cells": cells}
    return _load_json_fallback(
        "eval_matrix.json",
        {"metric": metric, "languages": [], "cells": {}},
    )


@router.get("/hard-negatives")
def eval_hard_negatives(request: Request):
    state = request.app.state.ctx
    rows = get_eval_results(state.db, split="custom")
    if rows:
        grouped: dict[str, dict[str, list[float]]] = {}
        for r in rows:
            m = r["metric"]
            if m.endswith("_model_only"):
                kind = m[: -len("_model_only")]
                grouped.setdefault(kind, {}).setdefault("model_only", []).append(float(r["value"]))
            elif m.endswith("_with_checks"):
                kind = m[: -len("_with_checks")]
                grouped.setdefault(kind, {}).setdefault("with_checks", []).append(float(r["value"]))
        items = [
            {
                "type": kind,
                "count": len(vals.get("model_only", [])),
                "model_only_accuracy": round(mean(vals.get("model_only", [0.0])), 4),
                "with_checks_accuracy": round(mean(vals.get("with_checks", [0.0])), 4),
            }
            for kind, vals in sorted(grouped.items())
        ]
        return {"categories": items}
    return _load_json_fallback("eval_hard_negatives.json", {"categories": []})


@router.get("/failures")
def eval_failures():
    return _load_json_fallback("eval_failures.json", {"failures": []})
