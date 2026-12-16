interface Props {
  useOverride: boolean;
  onToggleOverride: (enabled: boolean) => void;
  value: number;
  onChange: (val: number) => void;
}

export function ThresholdSlider({ useOverride, onToggleOverride, value, onChange }: Props) {
  return (
    <div className="card">
      <div className="row between">
        <label className="row" style={{ cursor: "pointer" }}>
          <input
            type="checkbox"
            checked={useOverride}
            onChange={(e) => onToggleOverride(e.target.checked)}
          />
          <strong>Custom similarity cutoff</strong>
          <span className="small muted">
            (unchecked = calibrated per-language-pair threshold)
          </span>
        </label>
        {useOverride ? (
          <div className="row">
            <input
              type="range"
              min={0.4}
              max={0.95}
              step={0.01}
              value={value}
              onChange={(e) => onChange(parseFloat(e.target.value))}
            />
            <strong>{value.toFixed(2)}</strong>
          </div>
        ) : null}
      </div>
    </div>
  );
}
