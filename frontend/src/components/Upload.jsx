import { useRef, useState } from "react";
import Papa from "papaparse";
import CustomSelect from "./CustomSelect";
import { parseCSV } from "../utils/parseCSV";

import API_BASE_URL from "../config";

const API_URL = `${API_BASE_URL}/api/analyze`;

function UploadIcon() {
  return (
    <svg className="drop-icon" viewBox="0 0 24 24" fill="none"
         stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5" />
      <path d="M16.5 7.5L12 3m0 0L7.5 7.5M12 3v13.5" />
    </svg>
  );
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function autoDetectColumn(columns, type) {
  if (!columns || columns.length === 0) return "";
  const lowerCols = columns.map(c => String(c).toLowerCase().trim());
  
  if (type === "text") {
    const textKeywords = ["review_text", "text", "review", "comment", "description", "content", "body", "message", "feedback", "tweet", "summary", "name", "title", "details", "sentence"];
    for (const kw of textKeywords) {
      const idx = lowerCols.findIndex(c => c === kw || c.includes(kw));
      if (idx !== -1) return columns[idx];
    }
    const nonId = columns.find(c => !String(c).toLowerCase().includes("id") && String(c).toLowerCase() !== "index");
    return nonId || columns[0];
  }
  
  if (type === "rating") {
    const ratingKeywords = ["rating", "score", "stars", "star_rating", "points", "grade"];
    for (const kw of ratingKeywords) {
      const idx = lowerCols.findIndex(c => c.includes(kw));
      if (idx !== -1) return columns[idx];
    }
    return "";
  }

  if (type === "category") {
    const catKeywords = ["category", "type", "group", "department", "genre", "platform", "brand"];
    for (const kw of catKeywords) {
      const idx = lowerCols.findIndex(c => c.includes(kw));
      if (idx !== -1) return columns[idx];
    }
    return "";
  }

  return "";
}

export default function Upload({ onResult }) {
  const inputRef            = useRef(null);
  const [file, setFile]     = useState(null);
  const [columns, setColumns] = useState([]);
  const [selectedTextCol, setSelectedTextCol] = useState("");
  const [selectedRatingCol, setSelectedRatingCol] = useState("");
  const [selectedCatCol, setSelectedCatCol] = useState("");
  
  const [drag, setDrag]     = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError]   = useState(null);

  const parseHeaders = (f) => {
    Papa.parse(f, {
      preview: 5,
      header: true,
      skipEmptyLines: true,
      complete: (results) => {
        if (results.meta && results.meta.fields) {
          const fields = results.meta.fields;
          setColumns(fields);
          setSelectedTextCol(autoDetectColumn(fields, "text"));
          setSelectedRatingCol(autoDetectColumn(fields, "rating"));
          setSelectedCatCol(autoDetectColumn(fields, "category"));
        } else {
          setColumns([]);
        }
      },
      error: () => setColumns([])
    });
  };

  const pickFile = (f) => {
    if (!f) return;
    if (!f.name.toLowerCase().endsWith(".csv")) {
      setError("Only CSV files are supported.");
      return;
    }
    setError(null);
    setFile(f);
    parseHeaders(f);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDrag(false);
    pickFile(e.dataTransfer.files[0]);
  };

  const analyze = async (targetFile, textCol, ratingCol, catCol) => {
    const fileToUpload = targetFile || file;
    if (!fileToUpload) return;
    setLoading(true);
    setError(null);
    try {
      const body = new FormData();
      body.append("file", fileToUpload);
      const text = textCol || selectedTextCol;
      const rating = ratingCol !== undefined ? ratingCol : selectedRatingCol;
      const cat = catCol !== undefined ? catCol : selectedCatCol;

      if (text) body.append("text_column", text);
      if (rating) body.append("rating_column", rating);
      if (cat) body.append("category_column", cat);

      const res  = await fetch(API_URL, { method: "POST", body });
      const json = await res.json();
      if (!res.ok) throw new Error(json.error || `Server error ${res.status}`);
      onResult({ ...json, fileName: fileToUpload.name });
    } catch (err) {
      // Fallback: parse CSV locally if server API is unavailable
      try {
        const rows = await parseCSV(fileToUpload);
        if (rows && rows.length > 0) {
          onResult({ rows, fileName: fileToUpload.name });
          return;
        }
      } catch (parseErr) {
        // ignore fallback error
      }
      setError(
        err.message ||
        "Could not connect to analysis server. Make sure it is running on port 5000."
      );
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="analyzing-overlay">
        <div className="progress-bar-wrap">
          <div className="progress-bar-inner" />
        </div>
        <div className="loader-label">Analysing {file?.name || "dataset"}</div>
        <div style={{ fontSize: "0.82rem", color: "var(--text-3)" }}>
          VADER + TextBlob pipeline running
        </div>
      </div>
    );
  }

  const columnSelectOptions = columns.map(c => ({ label: c, value: c }));
  const optionalOptions = [{ label: "None / Auto", value: "" }, ...columnSelectOptions];

  const handleLoadSample = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("/data/reviews_with_sentiment.csv");
      if (!res.ok) throw new Error("Could not fetch sample dataset file.");
      const blob = await res.blob();
      const sampleFile = new File([blob], "reviews_with_sentiment.csv", { type: "text/csv" });
      
      setFile(sampleFile);
      parseHeaders(sampleFile);

      // Upload and analyze the sample dataset document
      await analyze(sampleFile, "review_text", "rating", "category");
    } catch (err) {
      setError(err?.message || "Could not load sample dataset. Please upload a CSV file.");
      setLoading(false);
    }
  };

  return (
    <div className="upload-page">
      <div className="upload-main">
        <div className="upload-box">
          <div className="upload-heading" style={{ textAlign: "center" }}>
            Analyse Dataset
          </div>
          <div className="upload-sub" style={{ textAlign: "center" }}>
            Upload any CSV file. The NLP pipeline auto-detects text and sentiment indicators,
            performing deep VADER + TextBlob analysis across your dataset.
          </div>

          {/* Drop zone */}
          <div
            className={`drop-zone${drag ? " drag-over" : ""}`}
            style={drag ? { filter: "url(#liquid-distort)" } : undefined}
            onClick={() => inputRef.current?.click()}
            onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
            onDragLeave={() => setDrag(false)}
            onDrop={onDrop}
          >
            <UploadIcon />
            <div className="drop-text">
              <strong>Click to browse</strong> or drag and drop
            </div>
            <div className="drop-hint">Supports any CSV file</div>
            <input
              ref={inputRef}
              type="file"
              accept=".csv"
              style={{ display: "none" }}
              onChange={(e) => pickFile(e.target.files[0])}
            />
          </div>

          {/* Selected file & Column Selector */}
          {file && (
            <>
              <div className="file-selected">
                <span className="file-name">{file.name}</span>
                <span className="file-size">{formatBytes(file.size)}</span>
              </div>

              {columns.length > 0 && (
                <div style={{
                  marginTop: "16px",
                  padding: "18px",
                  background: "var(--glass-surface-2)",
                  border: "1px solid var(--border)",
                  borderRadius: "var(--radius)",
                  display: "flex",
                  flexDirection: "column",
                  gap: "14px"
                }}>
                  <div style={{ fontSize: "0.75rem", fontWeight: 600, color: "var(--text)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
                    Configure Column Mapping
                  </div>

                  <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                    <label style={{ fontSize: "0.82rem", color: "var(--text)", fontWeight: 500 }}>
                      Text / Content Column <span style={{ color: "var(--accent2)" }}>*</span>
                    </label>
                    <CustomSelect
                      options={columnSelectOptions}
                      value={selectedTextCol}
                      onChange={(val) => setSelectedTextCol(val)}
                      placeholder="Select Text Column"
                    />
                  </div>

                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
                    <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                      <label style={{ fontSize: "0.8rem", color: "var(--text-2)" }}>
                        Rating Column (Optional)
                      </label>
                      <CustomSelect
                        options={optionalOptions}
                        value={selectedRatingCol}
                        onChange={(val) => setSelectedRatingCol(val)}
                        placeholder="None / Auto"
                      />
                    </div>

                    <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                      <label style={{ fontSize: "0.8rem", color: "var(--text-2)" }}>
                        Category Column (Optional)
                      </label>
                      <CustomSelect
                        options={optionalOptions}
                        value={selectedCatCol}
                        onChange={(val) => setSelectedCatCol(val)}
                        placeholder="None / Auto"
                      />
                    </div>
                  </div>
                </div>
              )}
            </>
          )}

          {/* Error */}
          {error && <div className="upload-error">{error}</div>}

          {/* Actions */}
          <div className="upload-actions">
            <button
              id="btn-analyze"
              className="btn-primary"
              onClick={() => analyze()}
              disabled={!file || !selectedTextCol}
            >
              <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" stroke="none">
                <path d="M8 5v14l11-7z" />
              </svg>
              <span>Run Analysis</span>
            </button>
            <button
              type="button"
              className="btn-secondary"
              onClick={handleLoadSample}
              title="Upload and analyze the sample dataset file"
            >
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                <polyline points="14 2 14 8 20 8" />
                <line x1="12" y1="18" x2="12" y2="12" />
                <line x1="9" y1="15" x2="15" y2="15" />
              </svg>
              <span>Load Sample Dataset</span>
            </button>
            {file && (
              <button
                className="btn-ghost"
                onClick={() => { setFile(null); setColumns([]); setError(null); }}
              >
                Clear
              </button>
            )}
          </div>

          {/* Features */}
          <div className="upload-info">
            <div className="upload-info-title">Supported CSV Datasets</div>
            <ul>
              <li><strong style={{ color: "var(--text)" }}>Universal Support:</strong>&nbsp; Works with product catalogs, customer reviews, tweets, feedback forms, &amp; survey data</li>
              <li><strong style={{ color: "var(--text-2)" }}>Smart Auto-Detection:</strong>&nbsp; Automatically identifies text fields, ratings, categories, &amp; timestamps</li>
              <li><strong style={{ color: "var(--text-2)" }}>Ensemble NLP:</strong>&nbsp; Combines VADER rule-based scoring + TextBlob lexicon polarity</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
