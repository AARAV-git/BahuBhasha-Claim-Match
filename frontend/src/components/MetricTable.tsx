import type { EvalSummary } from "../api/types";
import { LANG_MAP } from "../data/languages";

interface Props {
  summary: EvalSummary | null;
}

export function MetricTable({ summary }: Props) {
  if (!summary || !summary.per_language.length) {
    return null;
  }

  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Per-Language Retrieval Metrics (IN22-Gen Test Split)</h3>
      <div className="scroll-x">
        <table>
          <thead>
            <tr>
              <th>Language</th>
              <th>Top-1</th>
              <th>Top-5</th>
              <th>MRR</th>
              <th>Recall @ Threshold</th>
              <th>False-Match Rate</th>
            </tr>
          </thead>
          <tbody>
            {summary.per_language.map((row) => {
              const info = LANG_MAP[row.lang_code];
              const fmt = (k: string) =>
                typeof row[k] === "number" ? `${((row[k] as number) * 100).toFixed(1)}%` : "—";
              return (
                <tr key={row.lang_code}>
                  <td>
                    <strong>{info ? `${info.name} (${info.native_name})` : row.lang_code}</strong>
                  </td>
                  <td>{fmt("top1")}</td>
                  <td>{fmt("top5")}</td>
                  <td>{fmt("mrr")}</td>
                  <td>{fmt("recall_at_threshold")}</td>
                  <td>{fmt("false_match_rate")}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
