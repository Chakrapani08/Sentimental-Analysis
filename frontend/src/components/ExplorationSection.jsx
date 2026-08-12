import { useState } from "react";
import SqlExplorer from "./SqlExplorer";
import ReviewsTable from "./ReviewsTable";

export default function ExplorationSection({ rows }) {
  const [activeSlide, setActiveSlide] = useState("browser"); // 'browser' | 'sql'

  return (
    <section className="exploration-section">
      {/* Centered Big Slide Bar Toggle Segmented Control */}
      <div className="slide-toggle-wrapper">
        <div className="slide-toggle-container">
          <button
            type="button"
            className={`slide-toggle-btn ${activeSlide === "sql" ? "is-active" : ""}`}
            onClick={() => setActiveSlide("sql")}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <ellipse cx="12" cy="5" rx="9" ry="3" />
              <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3" />
              <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" />
            </svg>
            <span>SQL Data Explorer</span>
          </button>

          <button
            type="button"
            className={`slide-toggle-btn ${activeSlide === "browser" ? "is-active" : ""}`}
            onClick={() => setActiveSlide("browser")}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <rect x="3" y="3" width="18" height="18" rx="2" />
              <line x1="3" y1="9" x2="21" y2="9" />
              <line x1="9" y1="21" x2="9" y2="9" />
            </svg>
            <span>Review Browser</span>
          </button>
        </div>
      </div>

      {/* Slide Views */}
      <div className="slide-view-container">
        {activeSlide === "sql" ? (
          <SqlExplorer />
        ) : (
          <ReviewsTable rows={rows} />
        )}
      </div>
    </section>
  );
}
