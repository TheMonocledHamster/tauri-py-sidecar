from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from portfolio_backend.analytics import PortfolioAnalytics


def handle_request(request: dict[str, Any], data_root: Path) -> dict[str, Any]:
    try:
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

        return {"ok": True, "data": handler()}
    except Exception as error:  # pragma: no cover - surfaced to the app
        return {"ok": False, "error": str(error)}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Portfolio backend sidecar")
    parser.add_argument("--request", help="Backend request JSON payload")
    parser.add_argument("--data-root", help="Path to demo data directory")
    parser.add_argument("--command", help="Convenience command flag for local testing")
    return parser.parse_args()


def resolve_data_root(data_root_arg: str | None) -> Path:
    if data_root_arg:
        return Path(data_root_arg)

    exe_dir = Path(sys.argv[0]).resolve().parent
    candidates = [
        Path.cwd(),
        Path.cwd() / "_up_" / "sample-data",
        Path.cwd() / "sample-data",
        exe_dir,
        exe_dir / "_up_" / "sample-data",
        exe_dir / "sample-data",
    ]

    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.extend(
            [
                Path(meipass) / "_up_" / "sample-data",
                Path(meipass) / "sample-data",
            ]
        )

    candidates.append(Path(__file__).resolve().parents[2] / "sample-data")

    for candidate in candidates:
        if (candidate / "transactions.csv").exists() and (candidate / "prices.csv").exists():
            return candidate

    searched = ", ".join(str(path) for path in candidates)
    raise FileNotFoundError(f"Could not find sample-data directory. Looked in: {searched}")


def main() -> int:
    try:
        args = parse_args()
        data_root = resolve_data_root(args.data_root)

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
    except Exception as error:
        response = {"ok": False, "error": str(error)}

    print(json.dumps(response))
    return 0 if response.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
