import type { TransactionRow } from "../lib/types";

interface TransactionsListProps {
  rows: TransactionRow[];
}

const amountFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0
});

export function TransactionsList({ rows }: TransactionsListProps) {
  return (
    <section className="panel">
      <div className="panel__header">
        <div>
          <p className="eyebrow">Ledger</p>
          <h2>Recent transactions</h2>
        </div>
      </div>
      <div className="transactions-list">
        {rows.slice(0, 6).map((row) => (
          <article className="transaction-card" key={`${row.date}-${row.account}-${row.type}-${row.amount}`}>
            <div>
              <strong>{row.type}</strong>
              <p>
                {row.symbol ?? row.account} · {row.date}
              </p>
            </div>
            <div className={row.amount >= 0 ? "text-positive" : "text-negative"}>
              {amountFormatter.format(row.amount)}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
