from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from portfolio_backend.analytics import PortfolioAnalytics


def handle_request(request: dict[str, Any], data_root: Path) -> dict[str, Any]:
    analytics = PortfolioAnalytics(data_root)
    command = request.get("command")

    command_map = {
        "healthcheck": lambda: {"status": "ok"},
        "get_dashboard_overview": analytics.get_dashboard_overview,
        "get_holdings": analytics.get_holdings,
        "get_allocation": analytics.get_allocation,
        "get_performance": analytics.get_performance,
        "get_transactions": analytics.get_transactions,
    }

    handler = command_map.get(command)
    if handler is None:
        return {"ok": False, "error": f"Unsupported command: {command}"}

    try:
        return {"ok": True, "data": handler()}
    except Exception as error:  # pragma: no cover - surfaced to the app
        return {"ok": False, "error": str(error)}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Portfolio backend sidecar")
    parser.add_argument("--request", help="Backend request JSON payload")
    parser.add_argument("--data-root", help="Path to demo data directory")
    parser.add_argument("--command", help="Convenience command flag for local testing")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data_root = Path(args.data_root or Path(__file__).resolve().parents[2] / "sample-data")

    if args.request:
        request = json.loads(args.request)
    elif args.command:
        request = {"version": "1", "command": args.command}
    else:
        raw = sys.stdin.read().strip()
        if not raw:
            print(json.dumps({"ok": False, "error": "No request provided"}))
            return 1
        request = json.loads(raw)

    response = handle_request(request, data_root)
    print(json.dumps(response))
    return 0 if response.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
