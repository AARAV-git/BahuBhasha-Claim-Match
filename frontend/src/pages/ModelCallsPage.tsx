import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { CallLogRow, CallsSummary } from "../api/types";

export function ModelCallsPage() {
  const [summary, setSummary] = useState<CallsSummary | null>(null);
  const [calls, setCalls] = useState<CallLogRow[]>([]);

  useEffect(() => {
    api.callsSummary().then(setSummary).catch(() => null);
    api.calls(200).then((res) => setCalls(res.calls)).catch(() => null);
  }, []);

  return (
    <div>
      <h1 className="hero-title">Model Call Log</h1>
      <p className="muted">
        <strong>Param 2 Embedding</strong> (<code>param2-embedding</code>) is the only AI model
        used in this application. No LLMs or external translation models are called anywhere.
      </p>

      {summary ? (
        <div className="grid-2" style={{ marginBottom: 16 }}>
          <div className="stat-card">
            <div className="small muted">Network API Calls</div>
            <div className="stat-value">{summary.network_calls}</div>
          </div>
          <div className="stat-card">
            <div className="small muted">SQLite Cache Hits</div>
            <div className="stat-value">{summary.cache_hits}</div>
          </div>
          <div className="stat-card">
            <div className="small muted">Cached Vectors</div>
            <div className="stat-value">{summary.cached_vectors.toLocaleString()}</div>
          </div>
          <div className="stat-card">
            <div className="small muted">Avg Network Latency</div>
            <div className="stat-value">{summary.avg_latency_ms} ms</div>
          </div>
        </div>
      ) : null}

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Recent Calls</h3>
        <div className="scroll-x">
          <table>
            <thead>
              <tr>
                <th>Time (UTC)</th>
                <th>Purpose</th>
                <th>Texts</th>
                <th>Latency (ms)</th>
                <th>Status</th>
                <th>Retries</th>
                <th>Cache Hit</th>
              </tr>
            </thead>
            <tbody>
              {calls.length === 0 ? (
                <tr>
                  <td colSpan={7} className="muted">
                    No API calls logged in this database yet.
                  </td>
                </tr>
              ) : (
                calls.map((c, i) => (
                  <tr key={i}>
                    <td>{c.ts}</td>
                    <td>{c.purpose}</td>
                    <td>{c.n_texts}</td>
                    <td>{c.latency_ms}</td>
                    <td>{c.status}</td>
                    <td>{c.retries}</td>
                    <td>{c.cache_hit ? "Yes" : "No"}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
