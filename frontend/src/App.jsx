import { useMemo, useState, useEffect } from "react";
import {
  computeKPIs,
  computeCorrelations,
  computeDonut,
  computePolarityHistogram,
  computeScatter,
  computeTrend,
  computeKPIByCategory,
  computeKPIByPlatform,
  computeConfusionMatrix,
} from "./utils/computeStats";

import Upload           from "./components/Upload";
import KPICards         from "./components/KPICards";
import CorrelationCards from "./components/CorrelationCards";
import SentimentDonut   from "./components/SentimentDonut";
import PolarityHistogram from "./components/PolarityHistogram";
import RatingVsPolarity from "./components/RatingVsPolarity";
import SentimentTrend   from "./components/SentimentTrend";
import CategoryKPITable from "./components/CategoryKPITable";
import PlatformKPITable from "./components/PlatformKPITable";
import ConfusionMatrix  from "./components/ConfusionMatrix";
import ExplorationSection from "./components/ExplorationSection";
import FloatingControls from "./components/FloatingControls";
import DatasetTabs      from "./components/DatasetTabs";

// ---------------------------------------------------------------------------
// Helpers to normalise API rows
// ---------------------------------------------------------------------------
function normaliseRows(rows) {
  return rows.map((r) => ({
    ...r,
    date: r.date ? new Date(r.date) : null,
    polarity_score: typeof r.polarity_score === "number" ? r.polarity_score : parseFloat(r.polarity_score) || null,
    rating: typeof r.rating === "number" ? r.rating : parseFloat(r.rating) || null,
  }));
}

// ---------------------------------------------------------------------------
// Dashboard view
// ---------------------------------------------------------------------------
function Dashboard({ result }) {
  const rows = useMemo(() => normaliseRows(result.rows), [result.rows]);

  const kpis       = useMemo(() => computeKPIs(rows),              [rows]);
  const corr       = useMemo(() => computeCorrelations(rows),      [rows]);
  const donut      = useMemo(() => computeDonut(rows),             [rows]);
  const histogram  = useMemo(() => computePolarityHistogram(rows), [rows]);
  const scatter    = useMemo(() => computeScatter(rows),           [rows]);
  const trend      = useMemo(() => computeTrend(rows),             [rows]);
  const byCategory = useMemo(() => computeKPIByCategory(rows),     [rows]);
  const byPlatform = useMemo(() => computeKPIByPlatform(rows),     [rows]);
  const confMatrix = useMemo(() => computeConfusionMatrix(rows),   [rows]);

  const hasRatings = rows.some((r) => r.rating != null && !isNaN(r.rating));

  return (
    <main className="container">

      {/* Key Metrics */}
      <section>
        <div className="section-title">Key Metrics</div>
        <KPICards kpis={kpis} />
      </section>

      {/* Correlation — only if ratings exist */}
      {hasRatings && corr.n > 0 && (
        <section>
          <div className="section-title">Statistical Correlation · Polarity vs. Rating</div>
          <CorrelationCards corr={corr} />
        </section>
      )}

      {/* Sentiment Overview */}
      <section>
        <div className="section-title">Sentiment Overview</div>
        <div className="chart-grid">
          <SentimentDonut   data={donut} />
          <PolarityHistogram data={histogram} />
        </div>
      </section>

      {/* Rating correlation charts */}
      {hasRatings && (
        <section>
          <div className="section-title">Rating Correlation</div>
          <RatingVsPolarity data={scatter} />
        </section>
      )}

      {/* Sentiment Over Time */}
      {trend.length > 1 && (
        <section>
          <div className="section-title">Sentiment Over Time</div>
          <SentimentTrend data={trend} />
        </section>
      )}

      {/* Business KPIs */}
      {(byCategory.length > 0 || byPlatform.length > 0) && (
        <section>
          <div className="section-title">Business Outcomes</div>
          <div className="chart-grid">
            {byCategory.length > 0 && <CategoryKPITable data={byCategory} />}
            {byPlatform.length > 0 && <PlatformKPITable data={byPlatform} />}
          </div>
        </section>
      )}

      {/* Confusion Matrix */}
      {hasRatings && (
        <section>
          <div className="section-title">Model Evaluation</div>
          <ConfusionMatrix data={confMatrix} />
        </section>
      )}

      {/* Data Exploration & Querying Section with Slide Bar Toggle */}
      <ExplorationSection rows={rows} />

    </main>
  );
}

// ---------------------------------------------------------------------------
// Root
// ---------------------------------------------------------------------------
export default function App() {
  const [tabs, setTabs] = useState([]);
  const [activeTabId, setActiveTabId] = useState(null);
  const [showUploadView, setShowUploadView] = useState(true);

  const [theme, setTheme] = useState(() => localStorage.getItem("theme") || "dark");

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === "dark" ? "light" : "dark"));
  };

  const handleUploadResult = (resultData) => {
    const newTab = {
      id: "tab_" + Date.now(),
      fileName: resultData.fileName || "Dataset",
      result: resultData,
    };
    setTabs((prev) => [...prev, newTab]);
    setActiveTabId(newTab.id);
    setShowUploadView(false);
  };

  const handleSelectTab = (tabId) => {
    setActiveTabId(tabId);
    setShowUploadView(false);
  };

  const handleCloseTab = (tabId) => {
    setTabs((prev) => {
      const updated = prev.filter((t) => t.id !== tabId);
      if (updated.length === 0) {
        setActiveTabId(null);
        setShowUploadView(true);
      } else if (tabId === activeTabId) {
        setActiveTabId(updated[updated.length - 1].id);
      }
      return updated;
    });
  };

  const handleNewUploadClick = () => {
    setShowUploadView(true);
  };

  const activeTab = tabs.find((t) => t.id === activeTabId);

  return (
    <>
      <FloatingControls
        theme={theme}
        onToggleTheme={toggleTheme}
        onNewUpload={handleNewUploadClick}
      />

      {tabs.length > 0 && (
        <DatasetTabs
          tabs={tabs}
          activeTabId={showUploadView ? null : activeTabId}
          onSelectTab={handleSelectTab}
          onCloseTab={handleCloseTab}
          onNewUpload={handleNewUploadClick}
        />
      )}

      {showUploadView || !activeTab ? (
        <Upload onResult={handleUploadResult} />
      ) : (
        <Dashboard result={activeTab.result} />
      )}
    </>
  );
}
