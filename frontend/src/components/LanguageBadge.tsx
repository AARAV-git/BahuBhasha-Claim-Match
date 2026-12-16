import { LANG_MAP } from "../data/languages";

interface Props {
  langCode: string;
  script?: string;
}

export function LanguageBadge({ langCode, script }: Props) {
  const info = LANG_MAP[langCode];
  const label = info ? `${info.native_name} · ${info.name}` : langCode;
  const scriptLabel = script || info?.script || "";
  return (
    <span className="badge" title={scriptLabel ? `Script: ${scriptLabel}` : undefined}>
      <span>{label}</span>
      {scriptLabel ? <span className="small muted">({scriptLabel})</span> : null}
    </span>
  );
}
