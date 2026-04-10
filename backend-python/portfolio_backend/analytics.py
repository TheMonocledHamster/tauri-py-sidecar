from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import polars as pl


TRADE_TYPES = {"BUY", "SELL"}
ASSET_COLORS = {
    "Equity": "#1f7aec",
    "ETF": "#0f9d58",
    "Fixed Income": "#f4b400",
    "Cash": "#db4437",
}
SYMBOL_NAMES = {
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "VOO": "Vanguard S&P 500 ETF",
    "BND": "Vanguard Total Bond Market ETF",
    "NVDA": "NVIDIA",
}


@dataclass
class PositionState:
    shares: float = 0.0
    total_cost: float = 0.0
    realized_pnl: float = 0.0
    asset_class: str = "Equity"

    @property
    def avg_cost(self) -> float:
        return 0.0 if self.shares == 0 else self.total_cost / self.shares


class PortfolioAnalytics:
    def __init__(self, data_root: Path):
        self.data_root = data_root
        self.transactions = self._read_transactions()
        self.prices = self._read_prices()
        self.positions, self.cash_balance, self.net_contributions = self._build_positions()
        self.latest_prices = self._latest_prices()

    def _read_transactions(self) -> pl.DataFrame:
        return (
            pl.read_csv(self.data_root / "transactions.csv", try_parse_dates=True)
            .with_columns(
                pl.col("symbol").cast(pl.Utf8),
                pl.col("asset_class").cast(pl.Utf8),
                pl.col("quantity").cast(pl.Float64),
                pl.col("price").cast(pl.Float64),
                pl.col("amount").cast(pl.Float64),
                pl.col("fee").cast(pl.Float64),
                pl.col("date").cast(pl.Date),
            )
            .sort("date")
        )

    def _read_prices(self) -> pl.DataFrame:
        return (
            pl.read_csv(self.data_root / "prices.csv", try_parse_dates=True)
            .with_columns(
                pl.col("date").cast(pl.Date),
                pl.col("close").cast(pl.Float64),
            )
            .sort(["date", "symbol"])
        )

    def _build_positions(self) -> tuple[dict[str, PositionState], float, float]:
        positions: dict[str, PositionState] = {}
        cash_balance = 0.0
        net_contributions = 0.0

        for row in self.transactions.iter_rows(named=True):
            tx_type = row["type"]
            symbol = row["symbol"]
            fee = row["fee"] or 0.0
            quantity = row["quantity"] or 0.0
            price = row["price"] or 0.0
            amount = row["amount"] or 0.0

            if tx_type == "DEPOSIT":
                cash_balance += amount
                net_contributions += amount
                continue

            if tx_type == "WITHDRAWAL":
                cash_balance += amount
                net_contributions += amount
                continue

            if tx_type == "DIVIDEND":
                cash_balance += amount
                if symbol:
                    state = positions.setdefault(symbol, PositionState(asset_class=row["asset_class"] or "Equity"))
                    state.realized_pnl += amount
                continue

            if tx_type not in TRADE_TYPES or not symbol:
                continue

            state = positions.setdefault(symbol, PositionState(asset_class=row["asset_class"] or "Equity"))
            state.asset_class = row["asset_class"] or state.asset_class

            if tx_type == "BUY":
                trade_cost = quantity * price + fee
                state.shares += quantity
                state.total_cost += trade_cost
                cash_balance -= trade_cost
            else:
                avg_cost = state.avg_cost
                proceeds = quantity * price - fee
                cost_removed = avg_cost * quantity
                state.shares -= quantity
                state.total_cost = max(state.total_cost - cost_removed, 0.0)
                state.realized_pnl += proceeds - cost_removed
                cash_balance += proceeds

        return positions, cash_balance, net_contributions

    def _latest_prices(self) -> dict[str, float]:
        latest = (
            self.prices.group_by("symbol")
            .agg(pl.col("close").sort_by("date").last())
            .iter_rows()
        )
        return {symbol: close for symbol, close in latest}

    def _previous_prices(self) -> dict[str, float]:
        frame = (
            self.prices.group_by("symbol")
            .agg(pl.col("close").sort_by("date").tail(2))
            .explode("close")
            .group_by("symbol")
            .agg(pl.col("close").first().alias("previous_close"))
        )
        return {row["symbol"]: row["previous_close"] for row in frame.iter_rows(named=True)}

    def get_holdings(self) -> list[dict[str, Any]]:
        current_values: list[dict[str, Any]] = []
        total_portfolio_value = self.cash_balance

        for symbol, state in self.positions.items():
            if state.shares <= 0:
                continue
            market_price = self.latest_prices.get(symbol, 0.0)
            market_value = state.shares * market_price
            total_portfolio_value += market_value
            current_values.append(
                {
                    "symbol": symbol,
                    "name": SYMBOL_NAMES.get(symbol, symbol),
                    "assetClass": state.asset_class,
                    "shares": round(state.shares, 4),
                    "avgCost": round(state.avg_cost, 2),
                    "costBasis": round(state.total_cost, 2),
                    "marketPrice": round(market_price, 2),
                    "marketValue": round(market_value, 2),
                    "unrealizedPnL": round(market_value - state.total_cost, 2),
                    "unrealizedPnLPct": round(
                        0.0 if state.total_cost == 0 else ((market_value - state.total_cost) / state.total_cost) * 100,
                        2,
                    ),
                }
            )

        for item in current_values:
            item["weightPct"] = round(
                0.0 if total_portfolio_value == 0 else (item["marketValue"] / total_portfolio_value) * 100,
                2,
            )

        return sorted(current_values, key=lambda row: row["marketValue"], reverse=True)

    def get_allocation(self) -> list[dict[str, Any]]:
        holdings = self.get_holdings()
        allocation_map: dict[str, float] = {}
        portfolio_value = self.cash_balance

        for holding in holdings:
            asset_class = holding["assetClass"]
            value = holding["marketValue"]
            allocation_map[asset_class] = allocation_map.get(asset_class, 0.0) + value
            portfolio_value += value

        allocation_map["Cash"] = allocation_map.get("Cash", 0.0) + self.cash_balance

        result = []
        for label, value in allocation_map.items():
            result.append(
                {
                    "label": label,
                    "value": round(value, 2),
                    "weightPct": round(0.0 if portfolio_value == 0 else (value / portfolio_value) * 100, 2),
                    "color": ASSET_COLORS.get(label, "#7db1ff"),
                }
            )

        return sorted(result, key=lambda row: row["value"], reverse=True)

    def get_dashboard_overview(self) -> dict[str, Any]:
        holdings = self.get_holdings()
        invested_value = sum(item["marketValue"] for item in holdings)
        portfolio_value = invested_value + self.cash_balance
        unrealized_pnl = sum(item["unrealizedPnL"] for item in holdings)
        realized_pnl = sum(state.realized_pnl for state in self.positions.values())
        previous_prices = self._previous_prices()

        previous_value = self.cash_balance
        for symbol, state in self.positions.items():
            if state.shares <= 0:
                continue
            previous_value += state.shares * previous_prices.get(symbol, self.latest_prices.get(symbol, 0.0))

        day_change = portfolio_value - previous_value
        day_change_pct = 0.0 if previous_value == 0 else (day_change / previous_value) * 100

        return {
            "portfolioValue": round(portfolio_value, 2),
            "investedValue": round(invested_value, 2),
            "cashBalance": round(self.cash_balance, 2),
            "dayChange": round(day_change, 2),
            "dayChangePct": round(day_change_pct, 2),
            "unrealizedPnL": round(unrealized_pnl, 2),
            "realizedPnL": round(realized_pnl, 2),
            "netContributions": round(self.net_contributions, 2),
            "holdingsCount": len(holdings),
        }

    def get_transactions(self) -> list[dict[str, Any]]:
        frame = self.transactions.sort("date", descending=True).head(12)
        rows: list[dict[str, Any]] = []
        for row in frame.iter_rows(named=True):
            tx_type = row["type"]
            quantity = row["quantity"]
            price = row["price"]
            amount = row["amount"] or 0.0
            fee = row["fee"] or 0.0

            if tx_type == "BUY":
                display_amount = -(quantity * price + fee)
            elif tx_type == "SELL":
                display_amount = quantity * price - fee
            else:
                display_amount = amount

            rows.append(
                {
                    "date": row["date"].isoformat(),
                    "account": row["account"],
                    "symbol": row["symbol"],
                    "type": tx_type,
                    "quantity": quantity,
                    "price": price,
                    "amount": round(display_amount, 2),
                    "fee": round(fee, 2),
                }
            )
        return rows

    def get_performance(self) -> list[dict[str, Any]]:
        dates = self.prices.select("date").unique().sort("date").to_series().to_list()
        tx_rows = self.transactions.iter_rows(named=True)
        tx_index = 0
        tx_rows_list = list(tx_rows)
        positions: dict[str, PositionState] = {}
        cash_balance = 0.0
        net_contributions = 0.0
        points: list[dict[str, Any]] = []

        for date in dates:
            while tx_index < len(tx_rows_list) and tx_rows_list[tx_index]["date"] <= date:
                row = tx_rows_list[tx_index]
                tx_type = row["type"]
                symbol = row["symbol"]
                quantity = row["quantity"] or 0.0
                price = row["price"] or 0.0
                amount = row["amount"] or 0.0
                fee = row["fee"] or 0.0

                if tx_type == "DEPOSIT":
                    cash_balance += amount
                    net_contributions += amount
                elif tx_type == "WITHDRAWAL":
                    cash_balance += amount
                    net_contributions += amount
                elif tx_type == "DIVIDEND":
                    cash_balance += amount
                else:
                    state = positions.setdefault(symbol, PositionState(asset_class=row["asset_class"] or "Equity"))
                    if tx_type == "BUY":
                        state.shares += quantity
                        state.total_cost += quantity * price + fee
                        cash_balance -= quantity * price + fee
                    elif tx_type == "SELL":
                        cost_removed = state.avg_cost * quantity
                        state.shares -= quantity
                        state.total_cost = max(state.total_cost - cost_removed, 0.0)
                        cash_balance += quantity * price - fee
                tx_index += 1

            prices_for_day = (
                self.prices.filter(pl.col("date") == date)
                .select(["symbol", "close"])
                .iter_rows()
            )
            daily_price_map = {symbol: close for symbol, close in prices_for_day}
            invested_value = sum(
                max(state.shares, 0.0) * daily_price_map.get(symbol, 0.0)
                for symbol, state in positions.items()
            )
            points.append(
                {
                    "date": date.isoformat(),
                    "portfolioValue": round(invested_value + cash_balance, 2),
                    "investedValue": round(invested_value, 2),
                    "cashBalance": round(cash_balance, 2),
                    "netContributions": round(net_contributions, 2),
                }
            )

        return points[-18:]
