import { useState } from "react";
import type { DemoExample } from "../api/types";
import { CallLogPanel } from "../components/CallLogPanel";
import { ExampleChips } from "../components/ExampleChips";
import { LimitationsBox } from "../components/LimitationsBox";
import { MatchCard } from "../components/MatchCard";
import { SearchBox } from "../components/SearchBox";
import { ThresholdSlider } from "../components/ThresholdSlider";
import { useSearch } from "../hooks/useSearch";

interface Props {
  examples: DemoExample[];
  onSwitchToDemo: () => void;
  onNavigateEval: () => void;
}

export function MatchPage({ examples, onSwitchToDemo, onNavigateEval }: Props) {
  const [text, setText] = useState("");
  const [queryLang, setQueryLang] = useState("auto");
  const [useOverride, setUseOverride] = useState(false);
  const [thresholdVal, setThresholdVal] = useState(0.75);
  const [callRefresh, setCallRefresh] = useState(0);

  const { loading, error, isDemoResult, result, runSearch, showDemoExample } = useSearch(
    examples,
    onSwitchToDemo
  );

  const handleSubmit = async () => {
    await runSearch(text, queryLang, useOverride ? thresholdVal : undefined);
    setCallRefresh((c) => c + 1);
  };

  const handleChip = (ex: DemoExample) => {
    setText(ex.query);
    setQueryLang(ex.lang || "auto");
    showDemoExample(ex);
  };

  const matchedCount = result
    ? new Set(result.matches.filter((m) => m.passed).map((m) => m.lang_code)).size
    : 0;

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <h1 className="hero-title">Same story, many languages</h1>
        <p className="muted" style={{ margin: 0 }}>
          Paste any claim in any Indian language. We match its meaning across 23 languages using
          Param 2 Embedding — no LLMs, no translation, no truth judgment.
        </p>
      </div>

      <ExampleChips examples={examples} onSelect={handleChip} />

      <SearchBox
        text={text}
        onTextChange={setText}
        queryLang={queryLang}
        onLangChange={setQueryLang}
        onSubmit={handleSubmit}
        loading={loading}
      />

      <ThresholdSlider
        useOverride={useOverride}
        onToggleOverride={setUseOverride}
        value={thresholdVal}
        onChange={setThresholdVal}
      />

      {error ? (
        <div className="banner error" role="alert">
          <span>{error}</span>
        </div>
      ) : null}

      {result ? (
        <section aria-label="Search results">
          <div className="card">
            <div className="row between">
              <div>
                <strong>
                  {matchedCount > 0
                    ? `Same story found in ${matchedCount} language${matchedCount === 1 ? "" : "s"}`
                    : `No exact story above cutoff — showing ${result.matches.length} closest semantic matches below`}
                </strong>
                <div className="small muted">
                  Detected script: {result.detected_script} · Query language:{" "}
                  {result.query_lang === "auto"
                    ? `Auto (${result.guessed_lang} group)`
                    : result.query_lang}
                  {isDemoResult ? " · Saved demo result" : ""}
                </div>
              </div>
              <span className="badge">Model calls made: {result.model_calls_made}</span>
            </div>
          </div>

          {result.matches.map((m) => (
            <MatchCard key={`${m.sentence_id}-${m.lang_code}`} item={m} />
          ))}
        </section>
      ) : null}

      <CallLogPanel refreshToken={callRefresh} />

      <LimitationsBox />
      <div style={{ marginTop: 10 }}>
        <button type="button" className="chip" onClick={onNavigateEval}>
          View full 23×23 evaluation &amp; failure cases →
        </button>
      </div>
    </div>
  );
}
