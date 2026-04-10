import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip
} from "recharts";
import type { AllocationSlice } from "../lib/types";

interface AllocationChartProps {
  data: AllocationSlice[];
}

export function AllocationChart({ data }: AllocationChartProps) {
  return (
    <section className="panel">
      <div className="panel__header">
        <div>
          <p className="eyebrow">Mix</p>
          <h2>Allocation</h2>
        </div>
      </div>
      <div className="allocation">
        <div className="allocation__chart">
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie
                data={data}
                dataKey="value"
                innerRadius={72}
                outerRadius={108}
                paddingAngle={4}
              >
                {data.map((entry) => (
                  <Cell key={entry.label} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                formatter={(value: number) =>
                  new Intl.NumberFormat("en-US", {
                    style: "currency",
                    currency: "USD",
                    maximumFractionDigits: 0
                  }).format(value)
                }
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="allocation__legend">
          {data.map((slice) => (
            <div className="legend-row" key={slice.label}>
              <span className="legend-row__label">
                <span
                  className="legend-row__swatch"
                  style={{ backgroundColor: slice.color }}
                />
                {slice.label}
              </span>
              <span className="legend-row__value">{slice.weightPct.toFixed(1)}%</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
