"""
report.py
---------
Generates a self-contained, interactive HTML dashboard embedding all
Plotly charts and key statistics.
"""

import os
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

OUTPUT_PATH = os.path.join("outputs", "sentiment_report.html")


def _fig_to_html(fig: go.Figure, div_id: str) -> str:
    """Render a Plotly figure as an HTML div string (no external CDN)."""
    if fig is None:
        return f'<div id="{div_id}"><p style="color:#888">Chart not available.</p></div>'
    return pio.to_html(
        fig,
        full_html=False,
        include_plotlyjs=False,   # CDN injected once in header
        div_id=div_id,
        config={"displayModeBar": True, "responsive": True},
    )


def _stat_card(title: str, value: str, sub: str = "", color: str = "#6c63ff") -> str:
    return f"""
    <div class="stat-card">
        <div class="stat-icon" style="background:{color}22; color:{color};">
            <span>&#9679;</span>
        </div>
        <div class="stat-body">
            <p class="stat-value" style="color:{color};">{value}</p>
            <p class="stat-title">{title}</p>
            {"<p class='stat-sub'>" + sub + "</p>" if sub else ""}
        </div>
    </div>"""


def _kpi_table(df: pd.DataFrame, group_col: str) -> str:
    if df.empty:
        return "<p>No data.</p>"
    html = f"""
    <table>
      <thead><tr>
        <th>{group_col.capitalize()}</th>
        <th>Avg Rating ⭐</th>
        <th>Reviews</th>
        <th>% Positive</th>
        <th>% Negative</th>
        <th>Sentiment Score</th>
      </tr></thead><tbody>"""
    for _, row in df.iterrows():
        score = row.get("sentiment_score", 0)
        score_color = "#2ecc71" if score > 0 else "#e74c3c"
        html += f"""
      <tr>
        <td><strong>{row[group_col]}</strong></td>
        <td>{row['avg_rating']:.2f}</td>
        <td>{int(row['total_reviews'])}</td>
        <td style="color:#2ecc71">{row['pct_positive']}%</td>
        <td style="color:#e74c3c">{row['pct_negative']}%</td>
        <td style="color:{score_color}; font-weight:600">{score:+.1f}</td>
      </tr>"""
    html += "</tbody></table>"
    return html


CSS = """
:root {
  --bg:      #0a0a14;
  --surface: #13132a;
  --card:    #1a1a35;
  --accent:  #6c63ff;
  --pos:     #2ecc71;
  --neu:     #f39c12;
  --neg:     #e74c3c;
  --text:    #e0e0f0;
  --muted:   #888aaa;
  --border:  #2a2a4a;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
  line-height: 1.6;
}

/* ---- Header ---- */
.hero {
  background: linear-gradient(135deg, #1a1a35 0%, #0d0d22 60%, #12052a 100%);
  padding: 60px 40px 50px;
  text-align: center;
  border-bottom: 1px solid var(--border);
  position: relative;
  overflow: hidden;
}
.hero::before {
  content: '';
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at 50% 0%, #6c63ff22 0%, transparent 70%);
}
.hero h1 {
  font-size: 2.6rem; font-weight: 800;
  background: linear-gradient(90deg, #a78bfa, #6c63ff, #38bdf8);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  margin-bottom: 10px; position: relative;
}
.hero p { color: var(--muted); font-size: 1.05rem; position: relative; }
.badge {
  display: inline-block; padding: 4px 14px;
  border-radius: 999px; font-size: 0.75rem; font-weight: 600;
  margin: 4px;
}
.badge-pos { background: #2ecc7133; color: var(--pos); }
.badge-neu { background: #f39c1233; color: var(--neu); }
.badge-neg { background: #e74c3c33; color: var(--neg); }

/* ---- Layout ---- */
.container { max-width: 1400px; margin: 0 auto; padding: 40px 24px; }
.section-title {
  font-size: 1.3rem; font-weight: 700; margin-bottom: 24px;
  padding-left: 14px;
  border-left: 4px solid var(--accent);
  color: var(--text);
}

/* ---- Stats Row ---- */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px; margin-bottom: 40px;
}
.stat-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 20px;
  display: flex; align-items: center; gap: 14px;
  transition: transform .2s, box-shadow .2s;
}
.stat-card:hover { transform: translateY(-3px); box-shadow: 0 8px 30px #0005; }
.stat-icon { border-radius: 10px; padding: 10px; font-size: 1.2rem; }
.stat-value { font-size: 1.6rem; font-weight: 800; }
.stat-title { font-size: 0.78rem; color: var(--muted); text-transform: uppercase;
              letter-spacing: .05em; margin-top: 2px; }
.stat-sub   { font-size: 0.72rem; color: var(--muted); margin-top: 2px; }

/* ---- Chart Cards ---- */
.chart-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(580px, 1fr));
  gap: 24px; margin-bottom: 32px;
}
.chart-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 24px;
  transition: box-shadow .2s;
}
.chart-card:hover { box-shadow: 0 8px 40px #0007; }
.chart-card.full-width {
  grid-column: 1 / -1;
}
.chart-card h3 {
  font-size: 0.9rem; font-weight: 600;
  color: var(--muted); text-transform: uppercase;
  letter-spacing: .06em; margin-bottom: 16px;
}

/* ---- Tables ---- */
table {
  width: 100%; border-collapse: collapse;
  font-size: 0.88rem; margin-top: 8px;
}
thead tr { background: #ffffff08; }
th { padding: 10px 14px; text-align: left; color: var(--muted);
     font-weight: 600; border-bottom: 1px solid var(--border); }
td { padding: 10px 14px; border-bottom: 1px solid var(--border); }
tr:hover td { background: #ffffff05; }

/* ---- Word Cloud section ---- */
.wc-img { width: 100%; border-radius: 10px; margin-top: 8px; }

/* ---- Footer ---- */
footer {
  text-align: center; padding: 32px;
  color: var(--muted); font-size: 0.8rem;
  border-top: 1px solid var(--border);
}

@media (max-width: 700px) {
  .chart-grid { grid-template-columns: 1fr; }
  .hero h1 { font-size: 1.8rem; }
}
"""


def generate_report(
    df: pd.DataFrame,
    figures: dict,
    corr: dict,
    kpis: dict,
    accuracy: dict,
    wc_path: str | None = None,
) -> str:
    """Build and write the HTML report. Returns the output path."""
    os.makedirs("outputs", exist_ok=True)

    # ---- Key stats ----
    total    = len(df)
    pos_pct  = round((df["sentiment_label"] == "positive").mean() * 100, 1)
    neg_pct  = round((df["sentiment_label"] == "negative").mean() * 100, 1)
    neu_pct  = round((df["sentiment_label"] == "neutral").mean()  * 100, 1)
    avg_pol  = round(df["polarity_score"].mean(), 3)
    avg_rat  = round(df["rating"].mean(), 2)
    acc      = accuracy.get("overall_accuracy", None)
    acc_str  = f"{acc*100:.1f}%" if acc is not None else "N/A"

    # ---- Plotly CDN ----
    plotly_cdn = '<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>'

    # ---- Figure HTML blocks ----
    def _f(key):
        fig = figures.get(key)
        return _fig_to_html(fig, key) if fig else ""

    # ---- KPI tables ----
    cat_table  = _kpi_table(kpis.get("by_category", pd.DataFrame()), "category")
    plat_table = _kpi_table(kpis.get("by_platform",  pd.DataFrame()), "platform")

    # ---- Accuracy table ----
    acc_rows = ""
    for cls in ["positive", "neutral", "negative"]:
        if cls in accuracy:
            m = accuracy[cls]
            acc_rows += f"""
            <tr>
              <td><strong>{cls.capitalize()}</strong></td>
              <td>{m.get('precision',0):.3f}</td>
              <td>{m.get('recall',0):.3f}</td>
              <td>{m.get('f1-score',0):.3f}</td>
              <td>{int(m.get('support',0))}</td>
            </tr>"""

    # ---- Word cloud embed ----
    wc_html = ""
    if wc_path and os.path.exists(wc_path):
        import base64
        with open(wc_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        wc_html = f'<img class="wc-img" src="data:image/png;base64,{b64}" alt="Word Clouds" />'
    else:
        wc_html = "<p style='color:var(--muted)'>Word cloud image not found.</p>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sentiment Analysis Dashboard</title>
  <meta name="description" content="Interactive sentiment analysis dashboard for review and social data." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  {plotly_cdn}
  <style>{CSS}</style>
</head>
<body>

<!-- ======================== HERO ======================== -->
<header class="hero">
  <h1>📊 Sentiment Analysis Dashboard</h1>
  <p>Review &amp; Social Data · VADER + TextBlob · NLP Pipeline</p>
  <div style="margin-top:16px;">
    <span class="badge badge-pos">✅ {pos_pct}% Positive</span>
    <span class="badge badge-neu">➖ {neu_pct}% Neutral</span>
    <span class="badge badge-neg">❌ {neg_pct}% Negative</span>
  </div>
</header>

<!-- ======================== CONTAINER ======================== -->
<main class="container">

  <!-- KPI Stats -->
  <section>
    <h2 class="section-title">Key Metrics</h2>
    <div class="stats-grid">
      {_stat_card("Total Reviews",      f"{total:,}",      "",                           "#6c63ff")}
      {_stat_card("Avg Star Rating",    f"{avg_rat} ⭐",   "out of 5",                   "#f39c12")}
      {_stat_card("Avg Polarity",       f"{avg_pol:+.3f}", "−1 (neg) to +1 (pos)",       "#2ecc71" if avg_pol > 0 else "#e74c3c")}
      {_stat_card("Positive Reviews",   f"{pos_pct}%",     "",                           "#2ecc71")}
      {_stat_card("Negative Reviews",   f"{neg_pct}%",     "",                           "#e74c3c")}
      {_stat_card("Ensemble Accuracy",  acc_str,           "vs. ground-truth labels",    "#38bdf8")}
    </div>
  </section>

  <!-- Correlation Callout -->
  <section style="margin-bottom:40px;">
    <h2 class="section-title">Statistical Correlation</h2>
    <div class="stats-grid">
      {_stat_card("Pearson r",  f"{corr.get('pearson_r', 0):+.4f}", f"p = {corr.get('pearson_p', 1):.6f}",  "#a78bfa")}
      {_stat_card("Spearman ρ", f"{corr.get('spearman_r', 0):+.4f}", f"p = {corr.get('spearman_p', 1):.6f}", "#38bdf8")}
      {_stat_card("Sample Size", f"{corr.get('n_samples', 0):,}", "valid pairs used", "#f9ca24")}
    </div>
  </section>

  <!-- Charts Row 1 -->
  <section>
    <h2 class="section-title">Sentiment Overview</h2>
    <div class="chart-grid">
      <div class="chart-card">
        <h3>Distribution</h3>
        {_f("sentiment_distribution")}
      </div>
      <div class="chart-card">
        <h3>Polarity Histograms</h3>
        {_f("polarity_histogram")}
      </div>
    </div>
  </section>

  <!-- Charts Row 2 -->
  <section>
    <h2 class="section-title">Rating Correlation</h2>
    <div class="chart-grid">
      <div class="chart-card full-width">
        <h3>Rating vs. Polarity</h3>
        {_f("rating_vs_polarity")}
      </div>
    </div>
    <div class="chart-grid">
      <div class="chart-card">
        <h3>Subjectivity vs. Polarity</h3>
        {_f("subjectivity_polarity")}
      </div>
      <div class="chart-card">
        <h3>Correlation Heatmap</h3>
        {_f("correlation_heatmap")}
      </div>
    </div>
  </section>

  <!-- Word Clouds -->
  <section>
    <h2 class="section-title">Word Clouds by Sentiment</h2>
    <div class="chart-card full-width" style="margin-bottom:32px;">
      <h3>Most Frequent Words</h3>
      {wc_html}
    </div>
  </section>

  <!-- Time Series -->
  <section>
    <h2 class="section-title">Sentiment Over Time</h2>
    <div class="chart-card full-width" style="margin-bottom:32px;">
      {_f("sentiment_trend")}
    </div>
  </section>

  <!-- Business KPIs -->
  <section>
    <h2 class="section-title">Business Outcomes</h2>
    <div class="chart-card full-width" style="margin-bottom:24px;">
      <h3>By Category & Platform</h3>
      {_f("business_kpis")}
    </div>
    <div class="chart-grid">
      <div class="chart-card">
        <h3>KPIs by Category</h3>
        {cat_table}
      </div>
      <div class="chart-card">
        <h3>KPIs by Platform</h3>
        {plat_table}
      </div>
    </div>
  </section>

  <!-- Confusion Matrix -->
  <section>
    <h2 class="section-title">Model Evaluation</h2>
    <div class="chart-grid">
      <div class="chart-card">
        <h3>Confusion Matrix</h3>
        {_f("confusion_matrix")}
      </div>
      <div class="chart-card">
        <h3>Classification Report (Ensemble vs. Ground Truth)</h3>
        <table>
          <thead><tr>
            <th>Class</th><th>Precision</th><th>Recall</th><th>F1-Score</th><th>Support</th>
          </tr></thead>
          <tbody>
            {acc_rows if acc_rows else "<tr><td colspan='5' style='color:var(--muted)'>No ground truth available.</td></tr>"}
          </tbody>
        </table>
        {"<p style='margin-top:18px; font-size:0.95rem;'><strong>Overall Accuracy:</strong> <span style='color:#38bdf8; font-size:1.1rem; font-weight:700;'>" + acc_str + "</span></p>" if acc_rows else ""}
      </div>
    </div>
  </section>

</main>

<footer>
  <p>Generated by <strong>Sentiment Analysis Pipeline</strong> · VADER + TextBlob · Python NLP</p>
</footer>

</body>
</html>"""

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[Report] Dashboard saved → {OUTPUT_PATH}")
    return OUTPUT_PATH
