import { useState, useMemo } from "react";
import CustomSelect from "./CustomSelect";

const PAGE_SIZE   = 20;

export default function ReviewsTable({ rows }) {
  const [search,    setSearch]    = useState("");
  const [sentiment, setSentiment] = useState("all");
  const [platform,  setPlatform]  = useState("all");
  const [page,      setPage]      = useState(1);

  const platforms = useMemo(() => {
    if (!rows) return [];
    return ["all", ...new Set(rows.map((r) => r.platform).filter(Boolean))];
  }, [rows]);

  const filtered = useMemo(() => {
    if (!rows) return [];
    const q = search.toLowerCase();
    return rows.filter((r) => {
      if (sentiment !== "all" && r.sentiment_label !== sentiment) return false;
      if (platform  !== "all" && r.platform  !== platform)  return false;
      if (q && !r.review_text?.toLowerCase().includes(q))   return false;
      return true;
    });
  }, [rows, search, sentiment, platform]);

  const totalPages = Math.ceil(filtered.length / PAGE_SIZE);
  const pageData   = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  const onSearch = (e) => { setSearch(e.target.value); setPage(1); };

  const sentimentOptions = [
    { label: "All Sentiments", value: "all" },
    { label: "Positive", value: "positive" },
    { label: "Neutral", value: "neutral" },
    { label: "Negative", value: "negative" },
  ];

  const platformOptions = platforms.map((p) => ({
    label: p === "all" ? "All Platforms" : p,
    value: p,
  }));

  return (
    <div className="chart-card chart-full">
      <div className="chart-title">Review Browser</div>

      <div className="filter-row">
        <input
          id="review-search"
          className="filter-input"
          type="text"
          placeholder="Search text..."
          value={search}
          onChange={onSearch}
        />
        
        <CustomSelect
          id="sentiment-filter"
          options={sentimentOptions}
          value={sentiment}
          onChange={(val) => { setSentiment(val); setPage(1); }}
        />

        <CustomSelect
          id="platform-filter"
          options={platformOptions}
          value={platform}
          onChange={(val) => { setPlatform(val); setPage(1); }}
        />

        <span className="filter-count">{filtered.length.toLocaleString()} results</span>
      </div>

      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Date</th>
              <th>Platform</th>
              <th>Category</th>
              <th>Rating</th>
              <th>Sentiment</th>
              <th>Polarity</th>
              <th style={{ minWidth: 280 }}>Text Content</th>
            </tr>
          </thead>
          <tbody>
            {pageData.map((row, i) => {
              const dateStr = row.date
                ? (typeof row.date === "string" ? row.date.slice(0, 10) : row.date.toISOString?.().slice(0, 10))
                : "—";
              return (
                <tr key={row.review_id ?? i}>
                  <td style={{ color: "var(--text-3)" }}>{(page - 1) * PAGE_SIZE + i + 1}</td>
                  <td style={{ color: "var(--text-3)", whiteSpace: "nowrap" }}>{dateStr}</td>
                  <td style={{ color: "var(--text)" }}>{row.platform ?? "—"}</td>
                  <td style={{ color: "var(--text)" }}>{row.category ?? "—"}</td>
                  <td style={{ color: "var(--text)", fontWeight: 500 }}>{row.rating ?? "—"}</td>
                  <td>
                    <span className={`sent-badge sent-${(row.sentiment_label || "neutral").toLowerCase()}`}>
                      {row.sentiment_label}
                    </span>
                  </td>
                  <td style={{ color: row.polarity_score >= 0 ? "var(--pos)" : "var(--neg)", fontWeight: 500 }}>
                    {row.polarity_score != null ? `${row.polarity_score >= 0 ? "+" : ""}${row.polarity_score.toFixed(3)}` : "—"}
                  </td>
                  <td style={{ fontSize: "0.85rem", color: "var(--text-2)" }}>{row.review_text}</td>
                </tr>
              );
            })}
            {pageData.length === 0 && (
              <tr>
                <td colSpan={8} style={{ textAlign: "center", color: "var(--text-3)", padding: "28px" }}>
                  No records match the current filters.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div className="pagination">
          <button className="page-btn" onClick={() => setPage(1)} disabled={page === 1}>First</button>
          <button className="page-btn" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>Prev</button>
          <span className="page-info">Page {page} of {totalPages}</span>
          <button className="page-btn" onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages}>Next</button>
          <button className="page-btn" onClick={() => setPage(totalPages)} disabled={page === totalPages}>Last</button>
        </div>
      )}
    </div>
  );
}
