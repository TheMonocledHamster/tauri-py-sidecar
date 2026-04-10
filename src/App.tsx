import { AllocationChart } from "./components/AllocationChart";
import { HoldingsTable } from "./components/HoldingsTable";
import { PerformanceChart } from "./components/PerformanceChart";
import { SummaryCard } from "./components/SummaryCard";
import { TransactionsList } from "./components/TransactionsList";
import { usePortfolioData } from "./hooks/usePortfolioData";

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0
});

function App() {
  const { data, loading, error } = usePortfolioData();

  if (loading) {
    return (
      <main className="app-shell">
        <section className="hero">
          <p className="eyebrow">Portfolio Desk</p>
          <h1>Loading your bundled analytics workspace...</h1>
        </section>
      </main>
    );
  }

  if (error || !data) {
    return (
      <main className="app-shell">
        <section className="hero">
          <p className="eyebrow">Portfolio Desk</p>
          <h1>Backend unavailable</h1>
          <p className="hero__subtitle">{error ?? "No data returned from the portfolio sidecar."}</p>
        </section>
      </main>
    );
  }

  const { overview, holdings, allocation, performance, transactions } = data;

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Personal Portfolio</p>
          <h1>{money.format(overview.portfolioValue)}</h1>
          <p className="hero__subtitle">
            Sample multi-asset dashboard powered by a bundled Python sidecar and Polars analytics.
          </p>
        </div>
        <div className="hero__meta">
          <span>5 positions</span>
          <span>{money.format(overview.cashBalance)} cash</span>
          <span className={overview.dayChange >= 0 ? "text-positive" : "text-negative"}>
            {overview.dayChangePct.toFixed(2)}% today
          </span>
        </div>
      </section>

      <section className="summary-grid">
        <SummaryCard
          label="Invested value"
          value={money.format(overview.investedValue)}
          note={`${overview.holdingsCount} active positions`}
          icon="◎"
        />
        <SummaryCard
          label="Unrealized P/L"
          value={money.format(overview.unrealizedPnL)}
          note="Across open positions"
          tone={overview.unrealizedPnL >= 0 ? "positive" : "negative"}
          icon="↗"
        />
        <SummaryCard
          label="Realized P/L"
          value={money.format(overview.realizedPnL)}
          note="Closed positions and dividends"
          tone={overview.realizedPnL >= 0 ? "positive" : "negative"}
          icon="◌"
        />
        <SummaryCard
          label="Net contributions"
          value={money.format(overview.netContributions)}
          note={`${money.format(overview.cashBalance)} remains in cash`}
          icon="¤"
        />
      </section>

      <section className="content-grid">
        <PerformanceChart data={performance} />
        <AllocationChart data={allocation} />
      </section>

      <section className="content-grid content-grid--stacked">
        <HoldingsTable rows={holdings} />
        <TransactionsList rows={transactions} />
      </section>
    </main>
  );
}

export default App;
