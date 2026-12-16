import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { DemoExample, HealthStatus } from "../api/types";

export function useDemoMode() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [demoMode, setDemoMode] = useState(false);
  const [examples, setExamples] = useState<DemoExample[]>([]);

  useEffect(() => {
    api
      .health()
      .then((h) => {
        setHealth(h);
        if (h.mode === "demo" || !h.model_reachable) {
          setDemoMode(true);
        }
      })
      .catch(() => setDemoMode(true));

    api
      .demoExamples()
      .then((res) => setExamples(res.examples))
      .catch(() => {
        fetch("/demo/examples.json")
          .then((r) => r.json())
          .then((d) => setExamples(d.examples ?? []))
          .catch(() => setExamples([]));
      });
  }, []);

  return { health, demoMode, setDemoMode, examples };
}
