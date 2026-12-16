import { useState } from "react";
import { api, ApiClientError } from "../api/client";
import type { DemoExample, SearchResponse } from "../api/types";

export function useSearch(
  examples: DemoExample[],
  onSwitchToDemo: () => void
) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isDemoResult, setIsDemoResult] = useState(false);
  const [result, setResult] = useState<SearchResponse | null>(null);

  async function runSearch(text: string, queryLang = "auto", threshold?: number) {
    const trimmed = text.trim();
    if (!trimmed) {
      setError("Please paste or select a message first.");
      return;
    }
    setLoading(true);
    setError(null);
    setIsDemoResult(false);

    try {
      const data = await api.search(trimmed, 12, queryLang, threshold);
      setResult(data);
    } catch (err) {
      const saved = examples.find(
        (ex) => ex.query.trim().toLowerCase() === trimmed.toLowerCase()
      );
      if (err instanceof ApiClientError && err.code === "rate_limited") {
        setError("Model is busy (429). Please retry in a few seconds.");
      } else if (err instanceof ApiClientError && (err.code === "model_unavailable" || err.status === 503)) {
        onSwitchToDemo();
        if (saved) {
          setResult(saved.response);
          setIsDemoResult(true);
          setError("Live API unavailable — showing saved demo results.");
        } else {
          setError(
            "Live Param 2 API key is unavailable or expired. Try one of the saved example chips above."
          );
        }
      } else {
        setError(err instanceof Error ? err.message : "Search failed.");
      }
    } finally {
      setLoading(false);
    }
  }

  function showDemoExample(ex: DemoExample) {
    setError(null);
    setIsDemoResult(true);
    setResult(ex.response);
  }

  return { loading, error, isDemoResult, result, runSearch, showDemoExample };
}
