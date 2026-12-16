import type { FailureCase } from "../api/types";
import { LanguageBadge } from "./LanguageBadge";
import { WarningFlag } from "./WarningFlag";

interface Props {
  failures: FailureCase[];
}

export function FailureList({ failures }: Props) {
  if (!failures.length) {
    return (
      <div className="card">
        <p className="muted" style={{ margin: 0 }}>
          No failure cases recorded yet.
        </p>
      </div>
    );
  }

  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Real Failure Cases &amp; Explanations</h3>
      <p className="small muted">
        Where embedding similarity or rule checks fall short — shown openly for transparency.
      </p>
      {failures.map((f, idx) => (
        <div
          key={idx}
          style={{
            borderTop: "1px solid var(--border)",
            paddingTop: 12,
            marginTop: 12,
          }}
        >
          <div className="row between" style={{ marginBottom: 6 }}>
            <div className="row">
              <span className="status-pill no">{f.category}</span>
              <LanguageBadge langCode={f.lang_a} />
              <span>→</span>
              <LanguageBadge langCode={f.lang_b} />
            </div>
            <span className="small">
              Score <strong>{f.score.toFixed(3)}</strong> · Cutoff{" "}
              <strong>{f.threshold.toFixed(3)}</strong>
            </span>
          </div>
          <div dir="auto" style={{ marginBottom: 4 }}>
            <strong>A:</strong> {f.text_a}
          </div>
          <div dir="auto" style={{ marginBottom: 6 }}>
            <strong>B:</strong> {f.text_b}
          </div>
          {f.flags.length > 0 ? (
            <div className="row" style={{ marginBottom: 6 }}>
              {f.flags.map((flag) => (
                <WarningFlag key={flag} flag={flag} />
              ))}
            </div>
          ) : null}
          <div className="small muted">{f.explanation}</div>
        </div>
      ))}
    </div>
  );
}
