export interface BackendRequest<T = Record<string, unknown>> {
  version: "1";
  command:
    | "healthcheck"
    | "get_dashboard_overview"
    | "get_holdings"
    | "get_allocation"
    | "get_performance"
    | "get_transactions";
  payload?: T;
}

export interface BackendResponse<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export interface DashboardOverview {
  portfolioValue: number;
  investedValue: number;
  cashBalance: number;
  dayChange: number;
  dayChangePct: number;
  unrealizedPnL: number;
  realizedPnL: number;
  netContributions: number;
  holdingsCount: number;
}

export interface HoldingRow {
  symbol: string;
  name: string;
  assetClass: string;
  shares: number;
  avgCost: number;
  costBasis: number;
  marketPrice: number;
  marketValue: number;
  unrealizedPnL: number;
  unrealizedPnLPct: number;
  weightPct: number;
}

export interface AllocationSlice {
  label: string;
  value: number;
  weightPct: number;
  color: string;
}

export interface PerformancePoint {
  date: string;
  portfolioValue: number;
  investedValue: number;
  cashBalance: number;
  netContributions: number;
}

export interface TransactionRow {
  date: string;
  account: string;
  symbol: string | null;
  type: string;
  quantity: number | null;
  price: number | null;
  amount: number;
  fee: number;
}

export interface PortfolioSnapshot {
  overview: DashboardOverview;
  holdings: HoldingRow[];
  allocation: AllocationSlice[];
  performance: PerformancePoint[];
  transactions: TransactionRow[];
}
