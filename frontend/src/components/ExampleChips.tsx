import type { DemoExample } from "../api/types";

interface Props {
  examples: DemoExample[];
  onSelect: (example: DemoExample) => void;
}

export function ExampleChips({ examples, onSelect }: Props) {
  if (!examples.length) return null;
  return (
    <div style={{ marginBottom: 14 }}>
      <div className="small muted" style={{ marginBottom: 6 }}>
        One-click examples (work in both live &amp; demo mode):
      </div>
      <div className="row">
        {examples.map((ex) => (
          <button
            key={ex.id}
            type="button"
            className="chip"
            title={ex.note}
            onClick={() => onSelect(ex)}
          >
            {ex.label}
          </button>
        ))}
      </div>
    </div>
  );
}
