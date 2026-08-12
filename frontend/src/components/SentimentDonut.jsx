import {
  PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer,
} from "recharts";

const COLORS = { Positive: "#10b981", Neutral: "#94a3b8", Negative: "#f43f5e" };

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const { name, value, total } = payload[0].payload;
  return (
    <div className="chart-tooltip">
      <div style={{ fontWeight: 600, color: COLORS[name], marginBottom: 4 }}>{name}</div>
      <div style={{ color: "var(--text)" }}>{value.toLocaleString()} reviews</div>
      {total ? <div style={{ color: "var(--text-muted)" }}>{((value / total) * 100).toFixed(1)}%</div> : null}
    </div>
  );
}

export default function SentimentDonut({ data }) {
  if (!data) return null;
  const total = data.reduce((s, d) => s + d.value, 0);
  const enriched = data.map((d) => ({
    ...d,
    fill: COLORS[d.name] || d.fill,
    total
  }));

  return (
    <div className="chart-card">
      <div className="chart-title">Sentiment Distribution</div>
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={enriched}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="50%"
            innerRadius={70}
            outerRadius={110}
            paddingAngle={3}
            animationBegin={0}
            animationDuration={600}
          >
            {enriched.map((entry) => (
              <Cell key={entry.name} fill={entry.fill} stroke="rgba(0,0,0,0.2)" strokeWidth={1} />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
          <Legend
            formatter={(value) => (
              <span style={{ color: "var(--text)", fontSize: "0.85rem", fontWeight: 500 }}>{value}</span>
            )}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
