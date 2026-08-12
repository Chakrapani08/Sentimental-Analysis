function KPICard({ label, value, sub, color }) {
  return (
    <div className="kpi-card">
      <div className="kpi-label">{label}</div>
      <div className="kpi-value" style={{ color: color || "var(--text)" }}>{value}</div>
      {sub && <div className="kpi-sub">{sub}</div>}
    </div>
  );
}

export default function KPICards({ kpis }) {
  if (!kpis) return null;
  const { total, avgRating, avgPolarity, posPct, negPct, accuracy } = kpis;
  
  const hasRating = avgRating !== null && !isNaN(avgRating);
  const hasPolarity = avgPolarity !== null && !isNaN(avgPolarity);
  const polColor = hasPolarity ? (avgPolarity >= 0 ? "var(--pos)" : "var(--neg)") : "var(--text)";

  return (
    <div className="kpi-grid">
      <KPICard label="Total Reviews"     value={total ? total.toLocaleString() : "0"} />
      <KPICard label="Avg Star Rating"   value={hasRating ? `${avgRating} / 5` : "N/A"} sub="Star rating" />
      <KPICard label="Avg Polarity"      value={hasPolarity ? `${avgPolarity > 0 ? "+" : ""}${avgPolarity}` : "N/A"} sub="-1 negative · +1 positive" color={polColor} />
      <KPICard label="Positive"          value={`${posPct}%`}  color="var(--pos)" />
      <KPICard label="Negative"          value={`${negPct}%`}  color="var(--neg)" />
      <KPICard label="Ensemble Accuracy" value={accuracy ? `${accuracy}%` : "N/A"} sub="vs ground-truth labels" color={accuracy ? "var(--accent2)" : "var(--text-muted)"} />
    </div>
  );
}
