import { useEffect, useState } from "react";
import { fetchPortfolioSnapshot } from "../lib/backend";
import type { PortfolioSnapshot } from "../lib/types";

interface PortfolioState {
  data: PortfolioSnapshot | null;
  loading: boolean;
  error: string | null;
}

export function usePortfolioData() {
  const [state, setState] = useState<PortfolioState>({
    data: null,
    loading: true,
    error: null
  });

  useEffect(() => {
    let active = true;

    void (async () => {
      try {
        const data = await fetchPortfolioSnapshot();
        if (active) {
          setState({ data, loading: false, error: null });
        }
      } catch (error) {
        if (active) {
          const message =
            error instanceof Error
              ? error.message
              : typeof error === "string"
                ? error
                : JSON.stringify(error);

          setState({
            data: null,
            loading: false,
            error: message || "Unknown backend error"
          });
        }
      }
    })();

    return () => {
      active = false;
    };
  }, []);

  return state;
}
