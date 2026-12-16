"""06_report.py: Export evaluation tables, JSON artifacts, failures, and call logs to results/."""

import json
import pathlib
import sqlite3
from statistics import mean

import pandas as pd

from backend.clients.param_client import ParamClient
from backend.db import repo
from evaluation.failures import collect_failures

RESULTS_DIR = pathlib.Path("results")


def export_reports(db: sqlite3.Connection, results_dir: pathlib.Path = RESULTS_DIR) -> None:
    results_dir.mkdir(parents=True, exist_ok=True)
    latest = db.execute("SELECT MAX(run_id) FROM eval_results").fetchone()[0]

    if latest:
        df = pd.read_sql(
            "SELECT * FROM eval_results WHERE run_id = ?", db, params=(latest,)
        )
        df.to_csv(results_dir / "eval.csv", index=False)

        test_df = df[df["split"] == "test"]
        if not test_df.empty:
            headline = (
                test_df.groupby("metric")["value"].mean().round(4).to_dict()
            )
            per_lang = []
            for lang, grp in test_df.groupby("lang_a"):
                row = {"lang_code": lang}
                row.update(grp.groupby("metric")["value"].mean().round(4).to_dict())
                per_lang.append(row)
            (results_dir / "eval_summary.json").write_text(
                json.dumps(
                    {"run_id": latest, "headline": headline, "per_language": per_lang},
                    indent=2,
                ),
                encoding="utf-8",
            )

            top1 = test_df[test_df["metric"] == "top1"]
            langs = sorted(set(top1["lang_a"]) | set(top1["lang_b"]))
            cells = {
                f"{r.lang_a}:{r.lang_b}": round(float(r.value), 4)
                for r in top1.itertuples(index=False)
            }
            (results_dir / "eval_matrix.json").write_text(
                json.dumps({"metric": "top1", "languages": langs, "cells": cells}, indent=2),
                encoding="utf-8",
            )

        custom_df = df[df["split"] == "custom"]
        if not custom_df.empty:
            cats = {}
            for r in custom_df.itertuples(index=False):
                if r.metric.endswith("_model_only"):
                    k = r.metric[: -len("_model_only")]
                    cats.setdefault(k, {}).setdefault("model_only", []).append(float(r.value))
                elif r.metric.endswith("_with_checks"):
                    k = r.metric[: -len("_with_checks")]
                    cats.setdefault(k, {}).setdefault("with_checks", []).append(float(r.value))
            items = [
                {
                    "type": k,
                    "count": len(v.get("model_only", [])),
                    "model_only_accuracy": round(mean(v.get("model_only", [0.0])), 4),
                    "with_checks_accuracy": round(mean(v.get("with_checks", [0.0])), 4),
                }
                for k, v in sorted(cats.items())
            ]
            (results_dir / "eval_hard_negatives.json").write_text(
                json.dumps({"categories": items}, indent=2),
                encoding="utf-8",
            )

    thresholds = {
        (r[0], r[1]): float(r[2])
        for r in db.execute("SELECT lang_a, lang_b, threshold FROM thresholds").fetchall()
    }
    failures = collect_failures(db, client=ParamClient(db), thresholds=thresholds)
    if failures:
        (results_dir / "eval_failures.json").write_text(
            json.dumps({"failures": failures}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    pd.read_sql("SELECT * FROM api_calls ORDER BY ts DESC", db).to_csv(
        results_dir / "api_calls.csv", index=False
    )


if __name__ == "__main__":
    conn = repo.connect()
    export_reports(conn)
    print(f"Exported reports to {RESULTS_DIR}")
