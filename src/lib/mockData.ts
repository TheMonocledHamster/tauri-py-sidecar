import type { PortfolioSnapshot } from "./types";

export const mockSnapshot: PortfolioSnapshot = {
  overview: {
    portfolioValue: 198734.18,
    investedValue: 185113.64,
    cashBalance: 13620.54,
    dayChange: 1129.44,
    dayChangePct: 0.57,
    unrealizedPnL: 27634.82,
    realizedPnL: 2310.41,
    netContributions: 171100,
    holdingsCount: 5
  },
  holdings: [
    {
      symbol: "AAPL",
      name: "Apple",
      assetClass: "Equity",
      shares: 80,
      avgCost: 173.18,
      costBasis: 13854.4,
      marketPrice: 197.2,
      marketValue: 15776,
      unrealizedPnL: 1921.6,
      unrealizedPnLPct: 13.87,
      weightPct: 7.94
    },
    {
      symbol: "MSFT",
      name: "Microsoft",
      assetClass: "Equity",
      shares: 45,
      avgCost: 324.11,
      costBasis: 14584.95,
      marketPrice: 421.4,
      marketValue: 18963,
      unrealizedPnL: 4378.05,
      unrealizedPnLPct: 30.02,
      weightPct: 9.54
    },
    {
      symbol: "VOO",
      name: "Vanguard S&P 500 ETF",
      assetClass: "ETF",
      shares: 120,
      avgCost: 380.57,
      costBasis: 45668.4,
      marketPrice: 488.7,
      marketValue: 58644,
      unrealizedPnL: 12975.6,
      unrealizedPnLPct: 28.41,
      weightPct: 29.51
    },
    {
      symbol: "BND",
      name: "Vanguard Total Bond Market ETF",
      assetClass: "Fixed Income",
      shares: 150,
      avgCost: 72.16,
      costBasis: 10824,
      marketPrice: 73.9,
      marketValue: 11085,
      unrealizedPnL: 261,
      unrealizedPnLPct: 2.41,
      weightPct: 5.58
    },
    {
      symbol: "NVDA",
      name: "NVIDIA",
      assetClass: "Equity",
      shares: 95,
      avgCost: 297.69,
      costBasis: 28280.55,
      marketPrice: 844.48,
      marketValue: 80225.64,
      unrealizedPnL: 51945.09,
      unrealizedPnLPct: 183.68,
      weightPct: 40.37
    }
  ],
  allocation: [
    { label: "Equity", value: 114964.64, weightPct: 57.85, color: "#1f7aec" },
    { label: "ETF", value: 58644, weightPct: 29.51, color: "#0f9d58" },
    { label: "Fixed Income", value: 11085, weightPct: 5.58, color: "#f4b400" },
    { label: "Cash", value: 13620.54, weightPct: 6.86, color: "#db4437" }
  ],
  performance: [
    { date: "2024-09-01", portfolioValue: 158200, investedValue: 144000, cashBalance: 14200, netContributions: 141000 },
    { date: "2024-10-01", portfolioValue: 163920, investedValue: 149600, cashBalance: 14320, netContributions: 151000 },
    { date: "2024-11-01", portfolioValue: 170740, investedValue: 156120, cashBalance: 14620, netContributions: 156500 },
    { date: "2024-12-01", portfolioValue: 179210, investedValue: 164510, cashBalance: 14700, netContributions: 161700 },
    { date: "2025-01-01", portfolioValue: 186420, investedValue: 171930, cashBalance: 14490, netContributions: 165900 },
    { date: "2025-02-01", portfolioValue: 192880, investedValue: 179030, cashBalance: 13850, netContributions: 169500 },
    { date: "2025-03-01", portfolioValue: 196410, investedValue: 183140, cashBalance: 13270, netContributions: 170200 },
    { date: "2025-04-01", portfolioValue: 198734.18, investedValue: 185113.64, cashBalance: 13620.54, netContributions: 171100 }
  ],
  transactions: [
    { date: "2025-03-12", account: "Brokerage", symbol: "VOO", type: "BUY", quantity: 10, price: 472.4, amount: -4729, fee: 5 },
    { date: "2025-03-28", account: "Brokerage", symbol: "AAPL", type: "DIVIDEND", quantity: null, price: null, amount: 56, fee: 0 },
    { date: "2025-04-02", account: "Brokerage", symbol: "NVDA", type: "BUY", quantity: 12, price: 812.1, amount: -9752.2, fee: 6 },
    { date: "2025-04-04", account: "Brokerage", symbol: "MSFT", type: "BUY", quantity: 5, price: 415.2, amount: -2082, fee: 6 },
    { date: "2025-04-08", account: "Cash Reserve", symbol: null, type: "DEPOSIT", quantity: null, price: null, amount: 1500, fee: 0 }
  ]
};
