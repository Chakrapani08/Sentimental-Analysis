"""
correlations.py
---------------
Computes statistical relationships between sentiment scores and business KPIs:
  - Pearson & Spearman correlation: polarity_score vs. star rating
  - Rating distribution per sentiment class
  - Confusion matrix: ensemble label vs. rating-derived label
  - Business KPIs: avg rating, review volume, sentiment share per category/platform
"""

import pandas as pd
import numpy as np
from scipy import stats


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _rating_to_label(rating: float) -> str:
    """Convert a 1-5 star rating to a sentiment class."""
    if rating >= 4:
        return "positive"
    elif rating <= 2:
        return "negative"
    return "neutral"


# ---------------------------------------------------------------------------
# Core computations
# ---------------------------------------------------------------------------
def compute_correlations(df: pd.DataFrame) -> dict:
    """
    Pearson and Spearman correlations between polarity_score and rating.
    """
    valid = df[["polarity_score", "rating"]].dropna()
    pearson_r,  pearson_p  = stats.pearsonr(valid["polarity_score"], valid["rating"])
    spearman_r, spearman_p = stats.spearmanr(valid["polarity_score"], valid["rating"])

    return {
        "pearson_r":   round(pearson_r, 4),
        "pearson_p":   round(pearson_p, 6),
        "spearman_r":  round(spearman_r, 4),
        "spearman_p":  round(spearman_p, 6),
        "n_samples":   len(valid),
    }


def compute_rating_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Average rating and count per sentiment label."""
    return (
        df.groupby("sentiment_label")["rating"]
        .agg(["mean", "median", "std", "count"])
        .rename(columns={"mean": "avg_rating", "median": "median_rating",
                         "std": "std_rating", "count": "review_count"})
        .reset_index()
        .round(3)
    )


def compute_confusion_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Crosstab of predicted sentiment_label vs. rating-derived label.
    Useful for assessing business alignment.
    """
    df = df.copy()
    df["rating_label"] = df["rating"].apply(_rating_to_label)
    ct = pd.crosstab(
        df["rating_label"],
        df["sentiment_label"],
        rownames=["Rating-derived"],
        colnames=["Predicted"],
    )
    # Ensure all columns present
    for col in ["negative", "neutral", "positive"]:
        if col not in ct.columns:
            ct[col] = 0
    return ct[["negative", "neutral", "positive"]]


def compute_business_kpis(df: pd.DataFrame) -> dict:
    """
    Business outcome metrics grouped by category and platform.

    Returns
    -------
    dict with keys 'by_category' and 'by_platform' (both DataFrames).
    """
    def _kpi(group_col: str) -> pd.DataFrame:
        if group_col not in df.columns:
            return pd.DataFrame()
        g = df.groupby(group_col).agg(
            avg_rating     = ("rating",          "mean"),
            total_reviews  = ("review_id",       "count"),
            pct_positive   = ("sentiment_label", lambda s: round((s == "positive").mean() * 100, 1)),
            pct_negative   = ("sentiment_label", lambda s: round((s == "negative").mean() * 100, 1)),
            avg_polarity   = ("polarity_score",  "mean"),
        ).reset_index().round(3)
        g["sentiment_score"] = (g["pct_positive"] - g["pct_negative"]).round(1)
        return g.sort_values("avg_rating", ascending=False)

    return {
        "by_category": _kpi("category"),
        "by_platform": _kpi("platform"),
    }


def compute_sentiment_trend(df: pd.DataFrame, freq: str = "M") -> pd.DataFrame:
    """
    Monthly (or custom frequency) sentiment trend.

    Returns
    -------
    DataFrame with columns: date, avg_polarity, pct_positive, pct_negative,
                            pct_neutral, review_count
    """
    if "date" not in df.columns:
        return pd.DataFrame()

    df = df.copy()
    df["period"] = df["date"].dt.to_period(freq)
    trend = df.groupby("period").agg(
        avg_polarity  = ("polarity_score",  "mean"),
        pct_positive  = ("sentiment_label", lambda s: round((s == "positive").mean() * 100, 1)),
        pct_negative  = ("sentiment_label", lambda s: round((s == "negative").mean() * 100, 1)),
        pct_neutral   = ("sentiment_label", lambda s: round((s == "neutral").mean() * 100, 1)),
        review_count  = ("review_id",       "count"),
    ).reset_index()
    trend["period"] = trend["period"].dt.to_timestamp()
    return trend.round(3)
