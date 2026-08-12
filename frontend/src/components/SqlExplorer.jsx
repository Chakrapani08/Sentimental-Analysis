import { useState, useRef } from "react";
import API_BASE_URL from "../config";

const API_QUERY_URL = `${API_BASE_URL}/api/query`;

const PRESET_QUERIES = [
  {
    label: "Sentiment Breakdown",
    sql: "SELECT sentiment_label, COUNT(*) AS count, ROUND(AVG(polarity_score), 3) AS avg_polarity FROM reviews GROUP BY sentiment_label ORDER BY count DESC",
  },
  {
    label: "Top Positive Reviews",
    sql: "SELECT review_id, sentiment_label, polarity_score, review_text FROM reviews WHERE sentiment_label = 'positive' ORDER BY polarity_score DESC LIMIT 10",
  },
  {
    label: "Top Negative Reviews",
    sql: "SELECT review_id, sentiment_label, polarity_score, review_text FROM reviews WHERE sentiment_label = 'negative' ORDER BY polarity_score ASC LIMIT 10",
  },
  {
    label: "Category Analysis",
    sql: "SELECT category, COUNT(*) AS total, ROUND(AVG(polarity_score), 3) AS avg_polarity FROM reviews GROUP BY category ORDER BY total DESC",
  },
];

const PAGE_SIZE = 15;

// LeetCode-style SQL Syntax Highlighting renderer
function renderSqlMarkup(text) {
  if (!text) return { __html: "" };

  let html = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // 1. Strings: '...'
  html = html.replace(/('([^'\\]|\\.)*')/g, '<span class="sql-str">$1</span>');

  // 2. Numbers
  html = html.replace(/\b(\d+(\.\d+)?)\b/g, '<span class="sql-num">$1</span>');

  // 3. Functions: COUNT, AVG, ROUND, SUM, MIN, MAX
  const fnRegex = /\b(COUNT|AVG|ROUND|SUM|MIN|MAX)\b(?=\s*\()/gi;
  html = html.replace(fnRegex, '<span class="sql-fn">$1</span>');

  // 4. SQL Keywords
  const kwRegex = /\b(SELECT|FROM|WHERE|GROUP BY|ORDER BY|HAVING|LIMIT|AS|AND|OR|JOIN|ON|DESC|ASC|WITH|BY|ALL)\b/gi;
  html = html.replace(kwRegex, (match) => {
    return `<span class="sql-kw">${match}</span>`;
  });

  return { __html: html };
}

export default function SqlExplorer() {
  const [sql, setSql] = useState(PRESET_QUERIES[0].sql);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const backdropRef = useRef(null);

  const handleScroll = (e) => {
    if (backdropRef.current) {
      backdropRef.current.scrollTop = e.target.scrollTop;
      backdropRef.current.scrollLeft = e.target.scrollLeft;
    }
  };

  const runQuery = async (queryToRun = sql) => {
    if (!queryToRun.trim()) return;
    setLoading(true);
    setError(null);
    setPage(1);

    try {
      const res = await fetch(API_QUERY_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sql: queryToRun }),
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.error || `Error ${res.status}`);
      setResult(json);
    } catch (err) {
      setError(err.message || "Failed to execute SQL query.");
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      runQuery();
    }
  };

  const rows = result?.rows || [];
  const columns = result?.columns || [];
  const totalPages = Math.ceil(rows.length / PAGE_SIZE);
  const pageData = rows.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  return (
    <div className="chart-card chart-full">
      <div className="sql-split-layout">
        
        {/* LEFT HALF: Code Editor & Presets */}
        <div className="sql-left-panel">
          <div className="chart-title" style={{ marginBottom: "12px" }}>
            SQL Data Explorer
          </div>

          {/* Preset Chips */}
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginBottom: "14px" }}>
            <span style={{ fontSize: "0.78rem", color: "var(--text-3)", alignSelf: "center", fontWeight: 500 }}>
              Presets:
            </span>
            {PRESET_QUERIES.map((preset) => (
              <button
                key={preset.label}
                type="button"
                className="page-btn"
                style={{ fontSize: "0.74rem", padding: "3px 9px" }}
                onClick={() => {
                  setSql(preset.sql);
                  runQuery(preset.sql);
                }}
              >
                {preset.label}
              </button>
            ))}
          </div>

          {/* LeetCode-style Syntax Highlighting Code Editor */}
          <div className="leetcode-editor-wrap">
            <div className="leetcode-editor-backdrop" ref={backdropRef}>
              <pre dangerouslySetInnerHTML={renderSqlMarkup(sql)} />
            </div>
            <textarea
              className="leetcode-editor-textarea"
              value={sql}
              onChange={(e) => setSql(e.target.value)}
              onScroll={handleScroll}
              onKeyDown={handleKeyDown}
              placeholder="SELECT * FROM reviews WHERE sentiment_label = 'positive'"
              spellCheck={false}
            />
            <span className="leetcode-shortcut-hint">Ctrl + Enter to run</span>
          </div>

          {/* Run Button */}
          <div style={{ marginTop: "14px" }}>
            <button
              type="button"
              className="btn-primary"
              onClick={() => runQuery()}
              disabled={loading || !sql.trim()}
              style={{ width: "100%", padding: "10px 20px" }}
            >
              {loading ? "Executing..." : "Execute Query"}
            </button>
          </div>

          {/* Error display */}
          {error && (
            <div className="upload-error" style={{ marginTop: "14px", textAlign: "left" }}>
              {error}
            </div>
          )}
        </div>

        {/* RIGHT HALF: Query Results Display */}
        <div className="sql-right-panel">
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "14px" }}>
            <div className="chart-title" style={{ marginBottom: 0 }}>
              Query Results
            </div>
            {result && (
              <span className="sql-result-badge">
                {result.row_count} {result.row_count === 1 ? "row" : "rows"}
              </span>
            )}
          </div>

          {result ? (
            <>
              <div className="table-wrap" style={{ maxHeight: "360px", overflowY: "auto" }}>
                <table className="data-table">
                  <thead>
                    <tr>
                      {columns.map((col) => (
                        <th key={col}>{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {pageData.map((row, idx) => (
                      <tr key={idx}>
                        {columns.map((col) => {
                          const val = row[col];
                          return (
                            <td key={col} style={{ whiteSpace: col.includes("text") ? "normal" : "nowrap" }}>
                              {val === null || val === undefined ? "—" : String(val)}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                    {pageData.length === 0 && (
                      <tr>
                        <td colSpan={columns.length || 1} style={{ textAlign: "center", color: "var(--text-3)", padding: "24px" }}>
                          Query executed successfully. 0 rows returned.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              {totalPages > 1 && (
                <div className="pagination" style={{ marginTop: "12px" }}>
                  <button className="page-btn" onClick={() => setPage(1)} disabled={page === 1}>First</button>
                  <button className="page-btn" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>Prev</button>
                  <span className="page-info">Page {page} of {totalPages}</span>
                  <button className="page-btn" onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages}>Next</button>
                  <button className="page-btn" onClick={() => setPage(totalPages)} disabled={page === totalPages}>Last</button>
                </div>
              )}
            </>
          ) : (
            <div className="sql-empty-state">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" style={{ width: 36, height: 36, opacity: 0.4, marginBottom: 8 }}>
                <ellipse cx="12" cy="5" rx="9" ry="3" />
                <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3" />
                <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" />
              </svg>
              <div>Execute a query or pick a preset to display results</div>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
