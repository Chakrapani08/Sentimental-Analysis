import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  Legend, ResponsiveContainer,
} from "recharts";

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      <div style={{ color: "var(--text)", marginBottom: 4, fontWeight: 500 }}>Polarity ~ {label}</div>
      {payload.map((p) => (
        <div key={p.name} style={{ color: p.fill, fontSize: "0.82rem" }}>
          {p.name}: {p.value}
        </div>
      ))}
    </div>
  );
}

export default function PolarityHistogram({ data }) {
  if (!data) return null;
  return (
    <div className="chart-card">
      <div className="chart-title">Polarity Score Distribution</div>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 4 }} barCategoryGap="2%">
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
          <XAxis dataKey="bin" tick={{ fill: "var(--text-3)", fontSize: 11 }} tickFormatter={(v) => v.toFixed(1)} interval={3} />
          <YAxis tick={{ fill: "var(--text-3)", fontSize: 11 }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend formatter={(v) => <span style={{ fontSize: "0.82rem", color: "var(--text)", fontWeight: 500, textTransform: "capitalize" }}>{v}</span>} />
          <Bar dataKey="positive" stackId="a" fill="#10b981" />
          <Bar dataKey="neutral"  stackId="a" fill="#94a3b8" />
          <Bar dataKey="negative" stackId="a" fill="#f43f5e" radius={[2, 2, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
