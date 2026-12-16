import type { EvalMatrix } from "../api/types";

interface Props {
  matrix: EvalMatrix | null;
}

export function LanguageHeatmap({ matrix }: Props) {
  if (!matrix || !matrix.languages.length) {
    return (
      <div className="card">
        <p className="muted" style={{ margin: 0 }}>
          No matrix data available yet.
        </p>
      </div>
    );
  }

  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Language-Pair Accuracy Matrix ({matrix.metric.toUpperCase()})</h3>
      <p className="small muted">
        Rows = query language, columns = target language. Hover any cell for exact score.
      </p>
      <div className="scroll-x">
        <table>
          <thead>
            <tr>
              <th>Query \ Target</th>
              {matrix.languages.map((l) => (
                <th key={l}>{l}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {matrix.languages.map((rowLang) => (
              <tr key={rowLang}>
                <th>{rowLang}</th>
                {matrix.languages.map((colLang) => {
                  const val = matrix.cells[`${rowLang}:${colLang}`];
                  if (rowLang === colLang) {
                    return (
                      <td key={colLang} className="heatmap-cell muted">
                        —
                      </td>
                    );
                  }
                  if (val === undefined) {
                    return (
                      <td key={colLang} className="heatmap-cell">
                        ·
                      </td>
                    );
                  }
                  const alpha = Math.max(0.08, Math.min(0.95, val));
                  const isWeak = val < 0.7;
                  return (
                    <td
                      key={colLang}
                      className="heatmap-cell"
                      title={`${rowLang} → ${colLang}: ${(val * 100).toFixed(1)}%`}
                      style={{
                        background: isWeak
                          ? `rgba(179, 38, 30, ${0.28})`
                          : `rgba(11, 122, 95, ${alpha})`,
                        color: val > 0.55 && !isWeak ? "#ffffff" : "var(--ink)",
                        fontWeight: isWeak ? 700 : 500,
                      }}
                    >
                      {Math.round(val * 100)}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
