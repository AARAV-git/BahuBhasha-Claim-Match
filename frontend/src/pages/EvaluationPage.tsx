import { useEffect, useState } from "react";
import { api } from "../api/client";
import type {
  EvalMatrix,
  EvalSummary,
  FailureCase,
  HardNegativeCategory,
} from "../api/types";
import { FailureList } from "../components/FailureList";
import { LanguageHeatmap } from "../components/LanguageHeatmap";
import { MetricTable } from "../components/MetricTable";

export function EvaluationPage() {
  const [summary, setSummary] = useState<EvalSummary | null>(null);
  const [matrix, setMatrix] = useState<EvalMatrix | null>(null);
  const [hardNeg, setHardNeg] = useState<HardNegativeCategory[]>([]);
  const [failures, setFailures] = useState<FailureCase[]>([]);

  useEffect(() => {
    api
      .evalSummary()
      .then((d) => {
        if (d.per_language.length) setSummary(d);
        else return fetch("/demo/eval_summary.json").then((r) => r.json()).then(setSummary);
      })
      .catch(() => fetch("/demo/eval_summary.json").then((r) => r.json()).then(setSummary).catch(() => null));

    api
      .evalMatrix("top1")
      .then((d) => {
        if (d.languages.length) setMatrix(d);
        else return fetch("/demo/eval_matrix.json").then((r) => r.json()).then(setMatrix);
      })
      .catch(() => fetch("/demo/eval_matrix.json").then((r) => r.json()).then(setMatrix).catch(() => null));

    api
      .evalHardNegatives()
      .then((d) => {
        if (d.categories.length) setHardNeg(d.categories);
        else
          return fetch("/demo/eval_hard_negatives.json")
            .then((r) => r.json())
            .then((x) => setHardNeg(x.categories ?? []));
      })
      .catch(() =>
        fetch("/demo/eval_hard_negatives.json")
          .then((r) => r.json())
          .then((x) => setHardNeg(x.categories ?? []))
          .catch(() => null)
      );

    api
      .evalFailures()
      .then((d) => {
        if (d.failures.length) setFailures(d.failures);
        else
          return fetch("/demo/eval_failures.json")
            .then((r) => r.json())
            .then((x) => setFailures(x.failures ?? []));
      })
      .catch(() =>
        fetch("/demo/eval_failures.json")
          .then((r) => r.json())
          .then((x) => setFailures(x.failures ?? []))
          .catch(() => null)
      );
  }, []);

  const headline = summary?.headline ?? {};

  return (
    <div>
      <h1 className="hero-title">Evaluation &amp; Error Analysis</h1>
      <p className="muted">
        Measured on the IN22-Gen test split (all 23 languages) and hand-written hard-negative
        checks.
      </p>

      <div className="grid-2" style={{ marginBottom: 16 }}>
        <div className="stat-card">
          <div className="small muted">Mean Top-1 Accuracy</div>
          <div className="stat-value">
            {headline.top1 !== undefined ? `${(headline.top1 * 100).toFixed(1)}%` : "—"}
          </div>
        </div>
        <div className="stat-card">
          <div className="small muted">Mean Top-5 Accuracy</div>
          <div className="stat-value">
            {headline.top5 !== undefined ? `${(headline.top5 * 100).toFixed(1)}%` : "—"}
          </div>
        </div>
        <div className="stat-card">
          <div className="small muted">Mean Reciprocal Rank (MRR)</div>
          <div className="stat-value">
            {headline.mrr !== undefined ? headline.mrr.toFixed(3) : "—"}
          </div>
        </div>
        <div className="stat-card">
          <div className="small muted">False-Match Rate</div>
          <div className="stat-value">
            {headline.false_match_rate !== undefined
              ? `${(headline.false_match_rate * 100).toFixed(1)}%`
              : "—"}
          </div>
        </div>
      </div>

      {hardNeg.length > 0 ? (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Hard-Negative Traps: Model Only vs. With Rule Checks</h3>
          <div className="scroll-x">
            <table>
              <thead>
                <tr>
                  <th>Trap Type</th>
                  <th>Pairs</th>
                  <th>Model Only</th>
                  <th>Model + Number/Negation Checks</th>
                </tr>
              </thead>
              <tbody>
                {hardNeg.map((c) => (
                  <tr key={c.type}>
                    <td>
                      <strong>{c.type}</strong>
                    </td>
                    <td>{c.count}</td>
                    <td>{(c.model_only_accuracy * 100).toFixed(1)}%</td>
                    <td>
                      <strong>{(c.with_checks_accuracy * 100).toFixed(1)}%</strong>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : null}

      <LanguageHeatmap matrix={matrix} />
      <MetricTable summary={summary} />
      <FailureList failures={failures} />
    </div>
  );
}
