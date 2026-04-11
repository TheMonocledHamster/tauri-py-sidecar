import { Command } from "@tauri-apps/plugin-shell";
import type {
  AllocationSlice,
  BackendRequest,
  BackendResponse,
  DashboardOverview,
  HoldingRow,
  PerformancePoint,
  PortfolioSnapshot,
  TransactionRow
} from "./types";
import { mockSnapshot } from "./mockData";

const isTauriRuntime = () =>
  typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;

async function invokeSidecar<T>(request: BackendRequest): Promise<T> {
  const command = Command.sidecar("binaries/portfolio-backend", [
    "--request",
    JSON.stringify(request)
  ]);
  const result = await command.execute();
  const stdout = typeof result.stdout === "string" ? result.stdout.trim() : "";
  const stderr = typeof result.stderr === "string" ? result.stderr.trim() : "";

  if (!stdout) {
    throw new Error(stderr || "Backend returned no output");
  }

  let parsed: BackendResponse<T>;

  try {
    parsed = JSON.parse(stdout) as BackendResponse<T>;
  } catch {
    throw new Error(stderr || stdout || "Backend returned invalid JSON");
  }

  if (!parsed.ok || parsed.data === undefined) {
    throw new Error(parsed.error ?? "Backend command failed");
  }

  return parsed.data;
}

export async function fetchPortfolioSnapshot(): Promise<PortfolioSnapshot> {
  if (!isTauriRuntime()) {
    return mockSnapshot;
  }

  const [overview, holdings, allocation, performance, transactions] =
    await Promise.all([
      invokeSidecar<DashboardOverview>({ version: "1", command: "get_dashboard_overview" }),
      invokeSidecar<HoldingRow[]>({ version: "1", command: "get_holdings" }),
      invokeSidecar<AllocationSlice[]>({ version: "1", command: "get_allocation" }),
      invokeSidecar<PerformancePoint[]>({ version: "1", command: "get_performance" }),
      invokeSidecar<TransactionRow[]>({ version: "1", command: "get_transactions" })
    ]);

  return { overview, holdings, allocation, performance, transactions };
}
