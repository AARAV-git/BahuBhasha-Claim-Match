import type { HealthStatus } from "../api/types";

interface Props {
  health: HealthStatus | null;
  demoMode: boolean;
  error: string | null;
}

export function StatusBanner({ health, demoMode, error }: Props) {
  if (error) {
    return (
      <div className="banner error" role="status">
        <span>{error}</span>
      </div>
    );
  }
  return (
    <div className={`banner ${demoMode ? "demo" : "live"}`} role="status">
      <div>
        <strong>{demoMode ? "Demo mode (saved results)" : "Live mode"}</strong>
        {" · "}
        <span>
          {demoMode
            ? "Precomputed Param 2 vectors & saved example queries active."
            : "Connected to Param 2 Embedding API."}
        </span>
      </div>
      <span className="small muted">
        {health ? `${health.indexed_vectors.toLocaleString()} indexed sentences` : "Checking backend..."}
      </span>
    </div>
  );
}
