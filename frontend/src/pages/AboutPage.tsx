import { LimitationsBox } from "../components/LimitationsBox";
import { LANGUAGES } from "../data/languages";

export function AboutPage() {
  return (
    <div>
      <h1 className="hero-title">How BahuBhasha Claim Match Works</h1>
      <p className="muted">
        Plain-language overview of the problem, architecture, datasets, and honest limits.
      </p>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>The Problem</h3>
        <p>
          In India, the same rumor, public notice, or claim spreads across WhatsApp and social
          media in many languages at once. Keyword search misses a Hindi or English fact-check
          when someone reads the claim in Telugu, Odia, Tamil, or Santali.
        </p>
        <h3>Our Approach (No LLMs)</h3>
        <ol>
          <li>
            <strong>Convert text into numbers:</strong> Param 2 Embedding turns every sentence into
            a meaning vector, regardless of language or script.
          </li>
          <li>
            <strong>Search by meaning:</strong> We compare the query vector against cached IN22-Gen
            vectors using cosine similarity in memory.
          </li>
          <li>
            <strong>Avoid false matches:</strong> Per-language-pair calibrated thresholds plus
            deterministic checks for numbers, dates, and negation words catch opposite claims.
          </li>
          <li>
            <strong>Group the same story:</strong> Incoming messages are clustered into stories
            across languages.
          </li>
        </ol>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Datasets &amp; Supported Languages ({LANGUAGES.length})</h3>
        <p className="small muted">
          Evaluated on <strong>IN22-Gen</strong> (AI4Bharat, CC-BY-4.0) covering 22 scheduled Indian
          languages plus English, and a hand-written hard-negative test set for negation, changed
          numbers, and romanized text.
        </p>
        <div className="row">
          {LANGUAGES.map((l) => (
            <span key={l.code} className="badge">
              {l.native_name} · {l.name}
            </span>
          ))}
        </div>
      </div>

      <LimitationsBox />
    </div>
  );
}
