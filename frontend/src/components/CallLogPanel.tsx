import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { CallsSummary } from "../api/types";

interface Props {
  refreshToken?: number;
}

export function CallLogPanel({ refreshToken = 0 }: Props) {
  const [summary, setSummary] = useState<CallsSummary | null>(null);

  useEffect(() => {
    api
      .callsSummary()
      .then(setSummary)
      .catch(() => {
        fetch("/demo/calls_summary.json")
          .then((r) => r.json())
          .then(setSummary)
          .catch(() => null);
      });
  }, [refreshToken]);

  if (!summary) return null;

  return (
    <div className="card">
      <div className="row between">
        <strong>Param 2 Embedding Usage</strong>
        <span className="small muted">Only AI model in the system · No LLMs</span>
      </div>
      <div className="row" style={{ marginTop: 8 }}>
        <span className="badge">Network calls: {summary.network_calls}</span>
        <span className="badge">Cache hits: {summary.cache_hits}</span>
        <span className="badge">Cached vectors: {summary.cached_vectors.toLocaleString()}</span>
        <span className="badge">Avg latency: {summary.avg_latency_ms} ms</span>
      </div>
    </div>
  );
}
