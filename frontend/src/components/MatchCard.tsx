import type { MatchItem } from "../api/types";
import { LanguageBadge } from "./LanguageBadge";
import { WarningFlag } from "./WarningFlag";

interface Props {
  item: MatchItem;
}

export function MatchCard({ item }: Props) {
  return (
    <article className={`match-card ${item.passed ? "passed" : "filtered"}`}>
      <div className="row between">
        <div className="row">
          <span className={`status-pill ${item.passed ? "ok" : "no"}`}>
            {item.passed ? "Same story" : "Below threshold / flagged"}
          </span>
          <LanguageBadge langCode={item.lang_code} script={item.script} />
          {item.domain ? <span className="small muted">Domain: {item.domain}</span> : null}
        </div>
        <div className="small">
          Score <strong>{item.score.toFixed(3)}</strong> · Threshold{" "}
          <strong>{item.threshold_used.toFixed(3)}</strong>{" "}
          <span className="muted">({item.threshold_source})</span>
        </div>
      </div>

      <p className="claim-text" dir="auto">
        {item.text}
      </p>

      {item.flags.length > 0 ? (
        <div className="row">
          {item.flags.map((f) => (
            <WarningFlag key={f} flag={f} />
          ))}
        </div>
      ) : null}
    </article>
  );
}
