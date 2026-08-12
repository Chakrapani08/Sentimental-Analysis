function CorrCard({ label, value, sub }) {
  return (
    <div className="kpi-card">
      <div className="kpi-label">{label}</div>
      <div className="kpi-value" style={{ color: "var(--accent)" }}>
        {value > 0 ? "+" : ""}{value}
      </div>
      <div className="kpi-sub">{sub}</div>
    </div>
  );
}

export default function CorrelationCards({ corr }) {
  if (!corr) return null;
  const strength = (v) =>
    Math.abs(v) >= 0.7 ? "Strong" : Math.abs(v) >= 0.4 ? "Moderate" : "Weak";

  return (
    <div className="kpi-grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))" }}>
      <CorrCard label="Pearson r"         value={corr.pearson}  sub={`${strength(corr.pearson)} correlation`} />
      <CorrCard label="Spearman rho"      value={corr.spearman} sub={`${strength(corr.spearman)} correlation`} />
      <div className="kpi-card">
        <div className="kpi-label">Sample Size</div>
        <div className="kpi-value">{corr.n?.toLocaleString() ?? "—"}</div>
        <div className="kpi-sub">Valid polarity–rating pairs</div>
      </div>
    </div>
  );
}
