const CLASSES = ["positive", "neutral", "negative"];
const LABEL_COLOR = { positive: "#10b981", neutral: "#94a3b8", negative: "#f43f5e" };

export default function ConfusionMatrix({ data }) {
  if (!data) return null;
  const { matrix, classes } = data;
  const allVals = classes.flatMap((r) => classes.map((c) => matrix[r][c]));
  const maxVal  = Math.max(...allVals, 1);

  return (
    <div className="chart-card chart-full">
      <div className="chart-title">Confusion Matrix · Rating-derived vs. Predicted</div>
      <div style={{ overflowX: "auto" }}>
        <table className="data-table" style={{ textAlign: "center" }}>
          <thead>
            <tr>
              <th style={{ textAlign: "left", color: "var(--text)" }}>Actual / Predicted</th>
              {CLASSES.map((c) => (
                <th key={c} style={{ color: LABEL_COLOR[c], fontWeight: 600 }}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {CLASSES.map((row) => (
              <tr key={row}>
                <td style={{ color: LABEL_COLOR[row], fontWeight: 600, textAlign: "left" }}>{row}</td>
                {CLASSES.map((col) => {
                  const val      = matrix[row]?.[col] ?? 0;
                  const alpha    = (val / maxVal) * 0.5;
                  const isDiag   = row === col;
                  return (
                    <td key={col} style={{
                      background: isDiag
                        ? `${LABEL_COLOR[row]}${Math.round(alpha * 255).toString(16).padStart(2, "0")}`
                        : `rgba(99,102,241,${alpha * 0.15})`,
                      fontWeight: isDiag ? 700 : 400,
                      color: isDiag ? LABEL_COLOR[row] : "var(--text-2)",
                    }}>
                      {val}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="cm-note">
        Diagonal cells show correct predictions. Actual labels are derived from star ratings: ≥4 → positive, ≤2 → negative, otherwise neutral.
      </p>
    </div>
  );
}
