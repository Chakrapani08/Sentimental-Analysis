import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer,
} from "recharts";

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      <div style={{ fontWeight: 600, color: "var(--text)", marginBottom: 6 }}>{label}</div>
      {payload.map((p) => (
        <div key={p.name} style={{ color: p.color, fontSize: "0.82rem" }}>
          {p.name}: {typeof p.value === "number" ? p.value.toFixed(p.name.includes("Polarity") ? 3 : 1) : p.value}
          {p.name.includes("%") ? "%" : ""}
        </div>
      ))}
    </div>
  );
}

export default function SentimentTrend({ data }) {
  if (!data?.length) return null;
  return (
    <div className="chart-card chart-full">
      <div className="chart-title">Sentiment Over Time</div>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data} margin={{ top: 8, right: 40, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
          <XAxis dataKey="month" tick={{ fill: "var(--text-3)", fontSize: 11 }} />
          <YAxis yAxisId="pct" domain={[0, 100]} tick={{ fill: "var(--text-3)", fontSize: 11 }} tickFormatter={(v) => `${v}%`} />
          <YAxis yAxisId="pol" orientation="right" domain={[-1, 1]} tick={{ fill: "var(--text-3)", fontSize: 11 }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend formatter={(v) => <span style={{ fontSize: "0.82rem", color: "var(--text)", fontWeight: 500 }}>{v}</span>} />
          <Line yAxisId="pct" type="monotone" dataKey="pctPositive" name="% Positive" stroke="#10b981" strokeWidth={2} dot={false} />
          <Line yAxisId="pct" type="monotone" dataKey="pctNegative" name="% Negative" stroke="#f43f5e" strokeWidth={2} dot={false} />
          <Line yAxisId="pol" type="monotone" dataKey="avgPolarity"  name="Avg Polarity" stroke="#38bdf8" strokeWidth={2} dot={false} strokeDasharray="4 3" />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
