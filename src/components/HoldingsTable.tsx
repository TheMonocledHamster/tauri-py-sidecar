import type { HoldingRow } from "../lib/types";

interface HoldingsTableProps {
  rows: HoldingRow[];
}

const currency = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0
});

export function HoldingsTable({ rows }: HoldingsTableProps) {
  return (
    <section className="panel">
      <div className="panel__header">
        <div>
          <p className="eyebrow">Positions</p>
          <h2>Holdings</h2>
        </div>
      </div>
      <div className="table-shell">
        <table>
          <thead>
            <tr>
              <th>Symbol</th>
              <th>Shares</th>
              <th>Price</th>
              <th>Cost basis</th>
              <th>Market value</th>
              <th>Unrealized</th>
              <th>Weight</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.symbol}>
                <td>
                  <div className="ticker-cell">
                    <strong>{row.symbol}</strong>
                    <span>{row.name}</span>
                  </div>
                </td>
                <td>{row.shares.toFixed(2)}</td>
                <td>{currency.format(row.marketPrice)}</td>
                <td>{currency.format(row.costBasis)}</td>
                <td>{currency.format(row.marketValue)}</td>
                <td className={row.unrealizedPnL >= 0 ? "text-positive" : "text-negative"}>
                  {currency.format(row.unrealizedPnL)}
                </td>
                <td>{row.weightPct.toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
