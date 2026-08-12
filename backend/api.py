"""
api.py
------
Flask REST API for the Sentiment Analysis pipeline.
Endpoints:
  - POST /api/analyze : Upload CSV & run NLP sentiment analysis.
  - POST /api/query   : Execute arbitrary SQL queries against the dataset using SQLite.
"""

import os
import sys
import json
import time
import sqlite3
import warnings
warnings.filterwarnings("ignore")

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np

# Ensure src/ is importable from backend/
sys.path.insert(0, os.path.dirname(__file__))

from src.text_cleaner      import clean_dataframe
from src.sentiment_analyzer import analyze_dataframe, evaluate_accuracy
from src.correlations import (
    compute_correlations,
    compute_rating_distribution,
    compute_confusion_matrix,
    compute_business_kpis,
    compute_sentiment_trend,
)

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route("/", methods=["GET"])
@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "message": "Sentiment Analysis API is live."}), 200

# Global in-memory reference to the last analyzed DataFrame
CURRENT_DF = None


def _safe_float(v):
    """Convert a value to float, returning None if not possible."""
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _df_to_records(df: pd.DataFrame) -> list:
    """Convert DataFrame to JSON-serialisable list of dicts."""
    records = []
    for _, row in df.iterrows():
        rec = {}
        for col, val in row.items():
            if pd.isna(val) if not isinstance(val, (list, dict)) else False:
                rec[col] = None
            elif hasattr(val, "isoformat"):          # datetime / Timestamp
                rec[col] = val.isoformat()
            elif isinstance(val, float):
                rec[col] = round(val, 6)
            else:
                rec[col] = str(val) if not isinstance(val, (int, float, bool, str)) else val
        records.append(rec)
    return records


def _detect_best_text_column(df: pd.DataFrame) -> str:
    """Find the column most likely to contain analyzeable text."""
    cols_lower = {c: str(c).lower().strip() for c in df.columns}
    
    priority_names = [
        "review_text", "text", "review", "comment", "description", "content",
        "body", "message", "feedback", "tweet", "summary", "notes", "name",
        "title", "details", "sentence", "statement", "caption"
    ]
    
    for pname in priority_names:
        for orig_col, lcol in cols_lower.items():
            if lcol == pname or pname in lcol:
                if not pd.api.types.is_numeric_dtype(df[orig_col]):
                    return orig_col

    text_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    if text_cols:
        avg_lens = {}
        for c in text_cols:
            lengths = df[c].dropna().astype(str).str.len()
            avg_lens[c] = lengths.mean() if not lengths.empty else 0
        best_col = max(avg_lens, key=avg_lens.get)
        if avg_lens[best_col] > 0:
            return best_col

    return df.columns[0]


def _detect_best_rating_column(df: pd.DataFrame) -> str | None:
    """Detect star rating or numeric score column."""
    cols_lower = {c: str(c).lower().strip() for c in df.columns}
    for rname in ["rating", "score", "stars", "star_rating", "points", "grade"]:
        for orig_col, lcol in cols_lower.items():
            if rname in lcol:
                return orig_col
    
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            vals = df[c].dropna()
            if not vals.empty and vals.min() >= 0 and vals.max() <= 10 and c.lower() != "id":
                return c
    return None


def _detect_best_column_by_names(df: pd.DataFrame, candidates: list[str]) -> str | None:
    cols_lower = {c: str(c).lower().strip() for c in df.columns}
    for candidate in candidates:
        for orig_col, lcol in cols_lower.items():
            if candidate in lcol:
                return orig_col
    return None


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "version": "1.2"})


# ---------------------------------------------------------------------------
# Main analysis endpoint
# ---------------------------------------------------------------------------
OUTPUT_DIR        = os.path.join(os.path.dirname(__file__), "outputs")
FRONTEND_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "data")


def _section(title: str):
    width = 60
    print(f"\n{'═' * width}")
    print(f"  {title}")
    print(f"{'═' * width}")


def _print_summary(df, corr, accuracy):
    total    = len(df)
    pos_pct  = round((df["sentiment_label"] == "positive").mean() * 100, 1) if "sentiment_label" in df.columns else 0
    neg_pct  = round((df["sentiment_label"] == "negative").mean() * 100, 1) if "sentiment_label" in df.columns else 0
    neu_pct  = round((df["sentiment_label"] == "neutral").mean()  * 100, 1) if "sentiment_label" in df.columns else 0
    avg_pol  = round(df["polarity_score"].mean(), 3) if "polarity_score" in df.columns else 0

    pearson_r  = corr.get("pearson_r", 0) if isinstance(corr, dict) else 0
    spearman_r = corr.get("spearman_r", 0) if isinstance(corr, dict) else 0
    acc_val    = accuracy.get("overall_accuracy", 0) if isinstance(accuracy, dict) else 0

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
│  Pearson  r      : {pearson_r:<+28.4f} │
│  Spearman ρ      : {spearman_r:<+28.4f} │
├─────────────────────────────────────────────────┤
│  Ensemble Acc.   : {str(round(acc_val * 100, 1)) + '%':<28} │
└─────────────────────────────────────────────────┘""")


# ---------------------------------------------------------------------------
# Main analysis endpoint
# ---------------------------------------------------------------------------
@app.route("/api/analyze", methods=["POST"])
def analyze():
    global CURRENT_DF
    t0 = time.time()

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded. Send a CSV under the key 'file'."}), 400

    uploaded = request.files["file"]
    if not uploaded.filename.lower().endswith(".csv"):
        return jsonify({"error": "Only CSV files are accepted."}), 400

    try:
        df = pd.read_csv(uploaded)
    except Exception as e:
        return jsonify({"error": f"Could not parse CSV: {e}"}), 400

    if df.empty or len(df.columns) == 0:
        return jsonify({"error": "Uploaded CSV file is empty."}), 400

    _section(f"STEP 1 · Load Uploaded CSV File ('{uploaded.filename}')")
    print(f"   Shape: {df.shape}  |  Columns: {list(df.columns)}")

    custom_text_col     = request.form.get("text_column")
    custom_rating_col   = request.form.get("rating_column")
    custom_category_col = request.form.get("category_column")
    custom_platform_col = request.form.get("platform_column")
    custom_date_col     = request.form.get("date_column")

    # Resolve target columns
    if custom_text_col and custom_text_col in df.columns:
        chosen_text_col = custom_text_col
    else:
        chosen_text_col = _detect_best_text_column(df)

    df["review_text"] = df[chosen_text_col].astype(str)

    chosen_rating_col = custom_rating_col if (custom_rating_col and custom_rating_col in df.columns) else _detect_best_rating_column(df)
    if chosen_rating_col and chosen_rating_col != "rating":
        df["rating"] = pd.to_numeric(df[chosen_rating_col], errors="coerce")
    elif "rating" in df.columns:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    else:
        df["rating"] = None

    chosen_cat_col = custom_category_col if (custom_category_col and custom_category_col in df.columns) else _detect_best_column_by_names(df, ["category", "type", "group", "department", "genre"])
    if chosen_cat_col and chosen_cat_col != "category":
        df["category"] = df[chosen_cat_col].astype(str)
    elif "category" not in df.columns:
        df["category"] = "General"

    chosen_plat_col = custom_platform_col if (custom_platform_col and custom_platform_col in df.columns) else _detect_best_column_by_names(df, ["platform", "source", "site", "vendor", "brand"])
    if chosen_plat_col and chosen_plat_col != "platform":
        df["platform"] = df[chosen_plat_col].astype(str)
    elif "platform" not in df.columns:
        df["platform"] = "Uploaded"

    chosen_date_col = custom_date_col if (custom_date_col and custom_date_col in df.columns) else _detect_best_column_by_names(df, ["date", "timestamp", "created_at", "time", "year"])
    if chosen_date_col and chosen_date_col != "date":
        df["date"] = pd.to_datetime(df[chosen_date_col], errors="coerce")
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    else:
        df["date"] = pd.date_range(end=pd.Timestamp.today(), periods=len(df), freq="D")

    if "review_id" not in df.columns:
        df.insert(0, "review_id", range(1, len(df) + 1))

    if "true_label" not in df.columns:
        df["true_label"] = None

    # Run NLP pipeline
    _section("STEP 2 · Preprocess Text")
    try:
        df = clean_dataframe(df, text_col="review_text")
        print(f"   Cleaned {len(df):,} reviews.")
        if "cleaned_text" in df.columns and not df.empty:
            print(f"   Sample cleaned: '{str(df['cleaned_text'].iloc[0])[:80]}...'")
    except Exception as e:
        return jsonify({"error": f"Text cleaning failed: {str(e)}"}), 500

    _section("STEP 3 · Sentiment Analysis (VADER + TextBlob)")
    try:
        print(f"[Analyzer] Running VADER + TextBlob ensemble on {len(df):,} reviews...")
        df = analyze_dataframe(df, text_col="review_text")
        print(f"   Sentiment distribution:\n{df['sentiment_label'].value_counts().to_string()}")
    except Exception as e:
        return jsonify({"error": f"Sentiment analysis failed: {str(e)}"}), 500

    # Save to global reference for SQL querying
    CURRENT_DF = df.copy()

    # Compute stats
    _section("STEP 4 · Correlations & Business KPIs")
    try:
        corr     = compute_correlations(df) if ("rating" in df.columns and df["rating"].notna().any()) else {}
        kpis_raw = compute_business_kpis(df)
        trend    = compute_sentiment_trend(df)
        accuracy = evaluate_accuracy(df)

        if isinstance(corr, dict) and "pearson_r" in corr:
            print(f"   Pearson r  = {corr['pearson_r']:+.4f}  (p={corr.get('pearson_p', 0):.6f})")
            print(f"   Spearman ρ = {corr['spearman_r']:+.4f}  (p={corr.get('spearman_p', 0):.6f})")

        kpis = {
            "by_category": kpis_raw["by_category"].to_dict(orient="records") if kpis_raw.get("by_category") is not None else [],
            "by_platform": kpis_raw["by_platform"].to_dict(orient="records") if kpis_raw.get("by_platform") is not None else [],
        }
        trend_records = trend.to_dict(orient="records") if not trend.empty else []

        for rec in trend_records:
            if hasattr(rec.get("period"), "isoformat"):
                rec["period"] = rec["period"].isoformat()

    except Exception as e:
        corr, kpis, trend_records, accuracy = {}, {}, [], {}

    # Save enriched CSV & sync to frontend
    _section("STEP 5 · Save Enriched CSV & Sync to Frontend")
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        csv_out = os.path.join(OUTPUT_DIR, "reviews_with_sentiment.csv")
        enriched = df.drop(columns=["tokens"], errors="ignore")
        enriched.to_csv(csv_out, index=False)
        print(f"[Main] Enriched CSV saved → {csv_out}")

        os.makedirs(FRONTEND_DATA_DIR, exist_ok=True)
        frontend_csv = os.path.join(FRONTEND_DATA_DIR, "reviews_with_sentiment.csv")
        enriched.to_csv(frontend_csv, index=False)
        print(f"[Main] CSV synced  → {os.path.abspath(frontend_csv)}")
    except Exception as e:
        print(f"[Main] Notice during file save/sync: {e}")

    _section("PIPELINE COMPLETE · Response Sent to Portal")
    _print_summary(df, corr, accuracy)
    elapsed = round(time.time() - t0, 1)
    print(f"\n   ⏱  Total processing time: {elapsed}s\n")

    rows = df.drop(columns=["tokens"], errors="ignore")

    return jsonify({
        "rows":           _df_to_records(rows),
        "correlations":   corr,
        "kpis":           kpis,
        "trend":          trend_records,
        "accuracy":       accuracy,
        "row_count":      len(rows),
        "columns":        list(rows.columns),
        "mapped_columns": {
            "text":     chosen_text_col,
            "rating":   chosen_rating_col,
            "category": chosen_cat_col,
            "platform": chosen_plat_col,
            "date":     chosen_date_col,
        }
    })


# ---------------------------------------------------------------------------
# SQL Query endpoint
# ---------------------------------------------------------------------------
@app.route("/api/query", methods=["POST"])
def query_sql():
    global CURRENT_DF
    data = request.get_json(force=True, silent=True) or {}
    sql_query = data.get("sql", "").strip()

    if not sql_query:
        return jsonify({"error": "No SQL query provided."}), 400

    if CURRENT_DF is None or CURRENT_DF.empty:
        return jsonify({"error": "No dataset currently loaded. Please upload or analyze data first."}), 400

    # Basic safety filter: allow read-only queries
    sql_lower = sql_query.lower()
    if not (sql_lower.startswith("select") or sql_lower.startswith("with")):
        return jsonify({"error": "Only SELECT or WITH queries are permitted."}), 400

    try:
        t0 = time.time()
        conn = sqlite3.connect(":memory:")
        clean_df = CURRENT_DF.drop(columns=["tokens"], errors="ignore")
        
        # Make dataset available under both 'reviews' and 'data' table names
        clean_df.to_sql("reviews", conn, index=False, if_exists="replace")
        clean_df.to_sql("data", conn, index=False, if_exists="replace")

        result_df = pd.read_sql_query(sql_query, conn)
        elapsed_ms = round((time.time() - t0) * 1000, 2)

        columns = list(result_df.columns)
        records = _df_to_records(result_df)

        return jsonify({
            "columns":           columns,
            "rows":              records,
            "row_count":         len(records),
            "execution_time_ms": elapsed_ms
        })
    except Exception as e:
        return jsonify({"error": f"SQL Error: {str(e)}"}), 400


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[API] Starting on http://localhost:{port}")
    app.run(debug=True, port=port, use_reloader=False)
