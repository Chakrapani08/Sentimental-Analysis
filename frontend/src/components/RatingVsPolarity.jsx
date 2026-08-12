import {
  ComposedChart, Scatter, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Cell,
} from "recharts";

const COLORS = {
  positive: "#10b981",
  neutral: "#94a3b8",
  negative: "#f43f5e"
};

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const d = payload[0]?.payload;
  if (!d || d.y === undefined) return null;
  
  const sentimentColor = COLORS[d.label] || "var(--accent2)";
  const starCount = Math.round(d.y);
  
  return (
    <div className="chart-tooltip" style={{ maxWidth: 240, padding: "12px 14px" }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 6 }}>
        <span style={{ fontWeight: 700, color: sentimentColor, textTransform: "capitalize" }}>
          {d.label} Sentiment
        </span>
        <span style={{ fontSize: "0.85rem", color: "#fbbf24", fontWeight: 600 }}>
          {"★".repeat(starCount)} ({d.y}/5)
        </span>
      </div>
      <div style={{ fontSize: "0.82rem", color: "var(--text)", marginBottom: 4 }}>
        <strong>Polarity Score:</strong> {d.x > 0 ? `+${d.x?.toFixed(3)}` : d.x?.toFixed(3)}
      </div>
      {d.category && (
        <div style={{ fontSize: "0.78rem", color: "var(--text-3)", marginBottom: 4 }}>
          <strong>Category:</strong> {d.category}
        </div>
      )}
      {d.review && (
        <div style={{ color: "var(--text-muted)", marginTop: 6, fontSize: "0.78rem", fontStyle: "italic", borderTop: "1px solid var(--border)", paddingTop: 6 }}>
          "{d.review}..."
        </div>
      )}
    </div>
  );
}

export default function RatingVsPolarity({ data }) {
  if (!data) return null;

  // Support both legacy array format and object format { points, trendLine }
  const points = Array.isArray(data) ? data : (data.points || []);
  const trendLine = data.trendLine || [];

  return (
    <div className="chart-card chart-full">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16, flexWrap: "wrap", gap: 12 }}>
        <div className="chart-title" style={{ margin: 0 }}>Rating vs. Polarity Score Scatter Plot</div>
        <div style={{ display: "flex", gap: 16, fontSize: "0.78rem", fontWeight: 600 }}>
          <span style={{ color: "#10b981", display: "flex", alignItems: "center", gap: 4 }}>
            <span style={{ width: 8, height: 8, borderRadius: "50%", background: "#10b981" }} /> Positive
          </span>
          <span style={{ color: "#94a3b8", display: "flex", alignItems: "center", gap: 4 }}>
            <span style={{ width: 8, height: 8, borderRadius: "50%", background: "#94a3b8" }} /> Neutral
          </span>
          <span style={{ color: "#f43f5e", display: "flex", alignItems: "center", gap: 4 }}>
            <span style={{ width: 8, height: 8, borderRadius: "50%", background: "#f43f5e" }} /> Negative
          </span>
          <span style={{ color: "var(--accent2)", display: "flex", alignItems: "center", gap: 4 }}>
            <span style={{ width: 14, height: 2, background: "var(--accent2)" }} /> Linear Trend
          </span>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={380}>
        <ComposedChart margin={{ top: 12, right: 24, bottom: 28, left: 10 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" opacity={0.6} />
          <XAxis
            dataKey="x"
            type="number"
            domain={[-1, 1]}
            ticks={[-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]}
            label={{ value: "Polarity Score (-1.0 to +1.0)", position: "insideBottom", offset: -16, fill: "var(--text)", fontSize: 12, fontWeight: 600 }}
            tick={{ fill: "var(--text-3)", fontSize: 11 }}
            tickFormatter={(val) => val > 0 ? `+${val}` : `${val}`}
          />
          <YAxis
            dataKey="yJitter"
            type="number"
            domain={[0.4, 5.6]}
            ticks={[1, 2, 3, 4, 5]}
            tickFormatter={(val) => `${val} ★`}
            label={{ value: "Star Rating", angle: -90, position: "insideLeft", offset: 0, fill: "var(--text)", fontSize: 12, fontWeight: 600 }}
            tick={{ fill: "var(--text-3)", fontSize: 12, fontWeight: 600 }}
          />
          <Tooltip content={<CustomTooltip />} cursor={{ strokeDasharray: "3 3", stroke: "var(--accent)" }} />
          
          <Scatter name="Reviews" data={points} fillOpacity={0.75}>
            {points.map((entry, i) => (
              <Cell key={`cell-${i}`} fill={COLORS[entry.label] || "#818cf8"} r={4.5} stroke="rgba(0,0,0,0.3)" strokeWidth={0.5} />
            ))}
          </Scatter>

          {trendLine.length > 0 && (
            <Line
              type="linear"
              data={trendLine}
              dataKey="y"
              stroke="var(--accent2)"
              strokeWidth={2.5}
              strokeDasharray="6 4"
              dot={false}
              activeDot={false}
              isAnimationActive={false}
              name="Linear Trend"
            />
          )}
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
