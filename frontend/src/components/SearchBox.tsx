import { LANGUAGES } from "../data/languages";

interface Props {
  text: string;
  onTextChange: (value: string) => void;
  queryLang: string;
  onLangChange: (lang: string) => void;
  onSubmit: () => void;
  loading: boolean;
  submitLabel?: string;
}

function guessScriptLabel(text: string): string {
  if (!text.trim()) return "Waiting for input";
  for (const ch of text) {
    const cp = ch.codePointAt(0) ?? 0;
    if (cp >= 0x0900 && cp <= 0x097f) return "Devanagari";
    if (cp >= 0x0980 && cp <= 0x09ff) return "Bengali-Assamese";
    if (cp >= 0x0a00 && cp <= 0x0a7f) return "Gurmukhi";
    if (cp >= 0x0a80 && cp <= 0x0aff) return "Gujarati";
    if (cp >= 0x0b00 && cp <= 0x0b7f) return "Odia";
    if (cp >= 0x0b80 && cp <= 0x0bff) return "Tamil";
    if (cp >= 0x0c00 && cp <= 0x0c7f) return "Telugu";
    if (cp >= 0x0c80 && cp <= 0x0cff) return "Kannada";
    if (cp >= 0x0d00 && cp <= 0x0d7f) return "Malayalam";
    if (cp >= 0x0600 && cp <= 0x06ff) return "Arabic / Urdu";
    if (cp >= 0x1c50 && cp <= 0x1c7f) return "Ol Chiki";
    if (cp >= 0xabc0 && cp <= 0xabff) return "Meetei Mayek";
  }
  return "Latin";
}

export function SearchBox({
  text,
  onTextChange,
  queryLang,
  onLangChange,
  onSubmit,
  loading,
  submitLabel = "Find matches",
}: Props) {
  const detectedScript = guessScriptLabel(text);

  return (
    <div className="card">
      <div className="row between" style={{ marginBottom: 8 }}>
        <label htmlFor="claim-input">
          <strong>Paste a message or claim</strong>
        </label>
        <span className="small muted">Translate nothing, match meaning · Script: {detectedScript}</span>
      </div>
      <textarea
        id="claim-input"
        className="textarea"
        dir="auto"
        placeholder="Paste a claim in Hindi, Telugu, Tamil, Bengali, Odia, English, or romanized text..."
        value={text}
        onChange={(e) => onTextChange(e.target.value)}
      />
      <div className="row between" style={{ marginTop: 12 }}>
        <div className="row">
          <label htmlFor="query-lang" className="small muted">
            Message language:
          </label>
          <select
            id="query-lang"
            className="select"
            value={queryLang}
            onChange={(e) => onLangChange(e.target.value)}
          >
            <option value="auto">Auto (script-group threshold)</option>
            {LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>
                {l.name} ({l.native_name})
              </option>
            ))}
          </select>
        </div>
        <button className="btn-primary" type="button" onClick={onSubmit} disabled={loading}>
          {loading ? "Searching..." : submitLabel}
        </button>
      </div>
    </div>
  );
}
