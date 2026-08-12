import { useState } from "react";

const COLS = [
  { key: "name",           label: "Platform" },
  { key: "avgRating",      label: "Avg Rating" },
  { key: "totalReviews",   label: "Reviews" },
  { key: "pctPositive",    label: "% Positive" },
  { key: "pctNegative",    label: "% Negative" },
  { key: "sentimentScore", label: "Score" },
];

function MiniBar({ pct, color }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
      <div style={{ width: 60, height: 4, background: "var(--border)", borderRadius: 2, overflow: "hidden" }}>
        <div style={{ width: `${Math.min(pct, 100)}%`, height: "100%", background: color, borderRadius: 2 }} />
      </div>
      <span style={{ color, fontWeight: 500 }}>{pct}%</span>
    </div>
  );
}

export default function PlatformKPITable({ data }) {
  const [sortKey, setSortKey] = useState("avgRating");
  const [asc, setAsc] = useState(false);
  if (!data?.length) return null;

  const sorted = [...data].sort((a, b) => {
    const valA = a[sortKey];
    const valB = b[sortKey];
    if (typeof valA === "string" && typeof valB === "string") {
      return asc ? valA.localeCompare(valB) : valB.localeCompare(valA);
    }
    return asc ? (valA || 0) - (valB || 0) : (valB || 0) - (valA || 0);
  });

  const toggle = (key) => {
    if (sortKey === key) setAsc(!asc);
    else { setSortKey(key); setAsc(false); }
  };

  return (
    <div className="chart-card">
      <div className="chart-title">KPIs by Platform</div>
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              {COLS.map((c) => (
                <th key={c.key} onClick={() => toggle(c.key)} style={{ cursor: "pointer" }}>
                  {c.label} {sortKey === c.key ? (asc ? "↑" : "↓") : ""}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {sorted.map((row) => {
              const sc = row.sentimentScore;
              return (
                <tr key={row.name}>
                  <td style={{ fontWeight: 600, color: "var(--text)" }}>{row.name}</td>
                  <td style={{ color: "var(--text-2)" }}>{row.avgRating}</td>
                  <td style={{ color: "var(--text-2)" }}>{row.totalReviews}</td>
                  <td><MiniBar pct={row.pctPositive} color="#10b981" /></td>
                  <td><MiniBar pct={row.pctNegative} color="#f43f5e" /></td>
                  <td style={{ color: sc >= 0 ? "#10b981" : "#f43f5e", fontWeight: 600 }}>
                    {sc > 0 ? "+" : ""}{sc}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
