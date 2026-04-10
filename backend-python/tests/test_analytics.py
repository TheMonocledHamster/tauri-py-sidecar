from pathlib import Path

import pytest

pl = pytest.importorskip("polars")

from portfolio_backend.analytics import PortfolioAnalytics


@pytest.fixture()
def analytics() -> PortfolioAnalytics:
    data_root = Path(__file__).resolve().parents[2] / "sample-data"
    return PortfolioAnalytics(data_root)


def test_overview_metrics_are_positive(analytics: PortfolioAnalytics) -> None:
    overview = analytics.get_dashboard_overview()

    assert overview["portfolioValue"] > 0
    assert overview["cashBalance"] > 0
    assert overview["holdingsCount"] == 5
    assert overview["unrealizedPnL"] > 0


def test_allocation_sums_to_full_portfolio(analytics: PortfolioAnalytics) -> None:
    allocation = analytics.get_allocation()
    weight_sum = sum(slice_["weightPct"] for slice_ in allocation)

    assert pytest.approx(weight_sum, rel=0.01) == 100.0


def test_holdings_include_cost_basis_and_market_value(analytics: PortfolioAnalytics) -> None:
    holdings = analytics.get_holdings()
    nvda = next(row for row in holdings if row["symbol"] == "NVDA")

    assert nvda["shares"] > 0
    assert nvda["marketValue"] > nvda["costBasis"]
    assert nvda["unrealizedPnL"] > 0


def test_performance_series_tracks_net_contributions(analytics: PortfolioAnalytics) -> None:
    performance = analytics.get_performance()

    assert len(performance) >= 6
    assert performance[-1]["portfolioValue"] >= performance[-1]["netContributions"]
