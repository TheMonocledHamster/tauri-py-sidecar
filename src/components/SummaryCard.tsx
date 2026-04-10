import type { ReactNode } from "react";

interface SummaryCardProps {
  label: string;
  value: string;
  tone?: "default" | "positive" | "negative";
  note?: string;
  icon: ReactNode;
}

export function SummaryCard({
  label,
  value,
  tone = "default",
  note,
  icon
}: SummaryCardProps) {
  return (
    <article className={`summary-card summary-card--${tone}`}>
      <div className="summary-card__header">
        <span className="summary-card__icon">{icon}</span>
        <span className="summary-card__label">{label}</span>
      </div>
      <h3 className="summary-card__value">{value}</h3>
      {note ? <p className="summary-card__note">{note}</p> : null}
    </article>
  );
}
