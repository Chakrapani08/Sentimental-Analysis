"""
main.py
-------
Orchestrates the full sentiment analysis pipeline:
  1. Load / generate review data
  2. Clean & preprocess text
  3. Analyze sentiment (VADER + TextBlob ensemble)
  4. Compute correlations & business KPIs
  5. Generate all visualizations
  6. Build & save the HTML dashboard
"""

import os
import sys
import time
import warnings
warnings.filterwarnings("ignore")

# Force UTF-8 output on Windows (avoids cp1252 UnicodeEncodeError)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Ensure src/ is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.data_loader      import load_reviews
from src.text_cleaner     import clean_dataframe
from src.sentiment_analyzer import analyze_dataframe, evaluate_accuracy
from src.correlations     import (
    compute_correlations,
    compute_rating_distribution,
    compute_confusion_matrix,
    compute_business_kpis,
    compute_sentiment_trend,
)
from src.visualizer       import generate_all_charts, plot_wordclouds, CHART_DIR
from src.report           import generate_report


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
CSV_PATH          = "data/sample_reviews.csv"   # set to None to use synthetic data
N_SYNTHETIC       = 500
OUTPUT_DIR        = "outputs"
# Auto-sync enriched CSV → React frontend public folder
FRONTEND_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "data")


def _section(title: str):
    width = 60
    print(f"\n{'═' * width}")
    print(f"  {title}")
    print(f"{'═' * width}")


def _print_summary(df, corr, accuracy):
    total    = len(df)
    pos_pct  = round((df["sentiment_label"] == "positive").mean() * 100, 1)
    neg_pct  = round((df["sentiment_label"] == "negative").mean() * 100, 1)
    neu_pct  = round((df["sentiment_label"] == "neutral").mean()  * 100, 1)
    avg_pol  = round(df["polarity_score"].mean(), 3)

    print(f"""
┌─────────────────────────────────────────────────┐
│            SENTIMENT ANALYSIS RESULTS            │
├─────────────────────────────────────────────────┤
│  Total Reviews   : {total:<28,} │
│  Positive        : {pos_pct:<27}% │
│  Neutral         : {neu_pct:<27}% │
│  Negative        : {neg_pct:<27}% │
│  Avg Polarity    : {avg_pol:<+28.3f} │
├─────────────────────────────────────────────────┤
│  Pearson  r      : {corr['pearson_r']:<+28.4f} │
│  Spearman ρ      : {corr['spearman_r']:<+28.4f} │
├─────────────────────────────────────────────────┤
│  Ensemble Acc.   : {str(round(accuracy.get("overall_accuracy", 0)*100, 1)) + '%':<28} │
└─────────────────────────────────────────────────┘""")


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ---- 1. Load Data ----
    _section("STEP 1 · Load Data")
    df = load_reviews(csv_path=CSV_PATH, n_synthetic=N_SYNTHETIC)
    print(f"   Shape: {df.shape}  |  Columns: {list(df.columns)}")

    # ---- 2. Clean Text ----
    _section("STEP 2 · Preprocess Text")
    df = clean_dataframe(df, text_col="review_text")
    print(f"   Cleaned {len(df):,} reviews.")
    print(f"   Sample cleaned: '{df['cleaned_text'].iloc[0][:80]}...'")

    # ---- 3. Sentiment Analysis ----
    _section("STEP 3 · Sentiment Analysis")
    df = analyze_dataframe(df, text_col="review_text")
    print(f"   Sentiment distribution:\n{df['sentiment_label'].value_counts().to_string()}")

    # ---- 4. Correlations & KPIs ----
    _section("STEP 4 · Correlations & Business KPIs")
    corr      = compute_correlations(df)
    rat_dist  = compute_rating_distribution(df)
    cm_df     = compute_confusion_matrix(df)
    kpis      = compute_business_kpis(df)
    trend_df  = compute_sentiment_trend(df)
    accuracy  = evaluate_accuracy(df)

    print(f"   Pearson r  = {corr['pearson_r']:+.4f}  (p={corr['pearson_p']:.6f})")
    print(f"   Spearman ρ = {corr['spearman_r']:+.4f}  (p={corr['spearman_p']:.6f})")
    print(f"\n   Rating Distribution by Sentiment:\n{rat_dist.to_string(index=False)}")

    if kpis["by_category"] is not None and not kpis["by_category"].empty:
        print(f"\n   Business KPIs by Category:\n{kpis['by_category'].to_string(index=False)}")

    # ---- 5. Visualisations ----
    _section("STEP 5 · Generate Visualizations")
    figures  = generate_all_charts(df, corr, kpis, trend_df, cm_df)
    wc_paths = plot_wordclouds(df)
    wc_path  = wc_paths.get("all")
    print(f"   PNG charts saved to → {CHART_DIR}")

    # ---- 6. HTML Report ----
    _section("STEP 6 · Build HTML Report")
    report_path = generate_report(df, figures, corr, kpis, accuracy, wc_path)

    # ---- 7. Save enriched CSV ----
    csv_out = os.path.join(OUTPUT_DIR, "reviews_with_sentiment.csv")
    enriched = df.drop(columns=["tokens"], errors="ignore")
    enriched.to_csv(csv_out, index=False)
    print(f"[Main] Enriched CSV saved → {csv_out}")

    # ---- 8. Sync CSV to React frontend ----
    try:
        os.makedirs(FRONTEND_DATA_DIR, exist_ok=True)
        frontend_csv = os.path.join(FRONTEND_DATA_DIR, "reviews_with_sentiment.csv")
        enriched.to_csv(frontend_csv, index=False)
        print(f"[Main] CSV synced  → {os.path.abspath(frontend_csv)}")
    except Exception as e:
        print(f"[Main] Could not sync to frontend: {e}")

    # ---- Summary ----
    _section("PIPELINE COMPLETE")
    _print_summary(df, corr, accuracy)
    elapsed = round(time.time() - t0, 1)
    print(f"\n   ⏱  Total time: {elapsed}s")
    print(f"   📊 Dashboard : {os.path.abspath(report_path)}")
    print(f"   📁 Charts    : {os.path.abspath(CHART_DIR)}")
    print(f"   📄 CSV       : {os.path.abspath(csv_out)}\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        main()
    else:
        print("\n════════════════════════════════════════════════════════════")
        print("  SENTIMENT ANALYSIS BACKEND API SERVER")
        print("════════════════════════════════════════════════════════════")
        print("[API] Starting Flask server on http://localhost:5000")
        print("[API] Ready to receive CSV uploads from React Web Portal...\n")
        from api import app
        port = int(os.environ.get("PORT", 5000))
        app.run(debug=True, port=port, use_reloader=False)
