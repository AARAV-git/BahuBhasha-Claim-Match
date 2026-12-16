interface Props {
  flag: string;
}

export function WarningFlag({ flag }: Props) {
  return (
    <span className="warning-flag" role="note">
      ⚠ {flag}
    </span>
  );
}
