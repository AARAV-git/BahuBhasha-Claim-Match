export function LimitationsBox() {
  return (
    <div className="limitations-box">
      <strong>Honest Limitations</strong>
      <ul style={{ margin: "6px 0 0", paddingLeft: 20 }}>
        <li>
          <strong>IN22-Gen is translated text, not organic social-media forwards.</strong> Real
          WhatsApp/social claims contain slang, abbreviations, and code-mixing that lower accuracy.
        </li>
        <li>
          <strong>Auto language detection uses Unicode script only.</strong> Hindi, Marathi, Nepali,
          Bodo, Dogri, Konkani, Maithili, Sanskrit, and Sindhi all share Devanagari, so &ldquo;Auto&rdquo;
          uses a script-group threshold unless you pick the exact language.
        </li>
        <li>
          <strong>No fact-checking or LLM generation.</strong> This tool never decides whether a
          claim is true or false; it only retrieves and groups matching text across languages.
        </li>
      </ul>
    </div>
  );
}
