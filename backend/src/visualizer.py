"""
visualizer.py
-------------
Generates all charts as both Plotly (interactive) and Matplotlib/Seaborn (PNG).

Charts produced:
  1.  Sentiment distribution bar + pie
  2.  Polarity score histogram (VADER & TextBlob)
  3.  Rating vs. polarity scatter with regression
  4.  WordCloud per sentiment class
  5.  Correlation heatmap
  6.  Monthly sentiment trend (line)
  7.  Business KPI bar charts (by category, by platform)
  8.  Subjectivity vs. polarity scatter
  9.  Confusion matrix heatmap
  10. Accuracy model comparison bar

All PNGs are saved to outputs/charts/.
All Plotly figures are returned as dicts for HTML embedding.
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from wordcloud import WordCloud

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Style config
# ---------------------------------------------------------------------------
PALETTE = {
    "positive": "#2ecc71",
    "neutral":  "#f39c12",
    "negative": "#e74c3c",
    "bg":       "#0f0f1a",
    "card":     "#1a1a2e",
    "accent":   "#6c63ff",
    "text":     "#e0e0e0",
}

PLOTLY_TEMPLATE = "plotly_dark"
CHART_DIR = os.path.join("outputs", "charts")


def _ensure_dirs():
    os.makedirs(CHART_DIR, exist_ok=True)
    os.makedirs("outputs", exist_ok=True)


def _save_fig(fig, name: str):
    path = os.path.join(CHART_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight",
                facecolor=PALETTE["bg"], edgecolor="none")
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 1. Sentiment Distribution
# ---------------------------------------------------------------------------
def plot_sentiment_distribution(df: pd.DataFrame) -> go.Figure:
    counts = df["sentiment_label"].value_counts().reindex(
        ["positive", "neutral", "negative"]).fillna(0)
    colors = [PALETTE[l] for l in counts.index]

    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=("Sentiment Count", "Sentiment Share"),
                        specs=[[{"type": "bar"}, {"type": "pie"}]])

    fig.add_trace(go.Bar(x=counts.index.tolist(), y=counts.values.tolist(),
                         marker_color=colors, name="Count",
                         text=counts.values.tolist(), textposition="outside"),
                  row=1, col=1)

    fig.add_trace(go.Pie(labels=counts.index.tolist(),
                         values=counts.values.tolist(),
                         marker=dict(colors=colors),
                         hole=0.4, name="Share"),
                  row=1, col=2)

    fig.update_layout(template=PLOTLY_TEMPLATE, title="Sentiment Distribution",
                      showlegend=False, height=420)

    # PNG
    _ensure_dirs()
    mfig, axes = plt.subplots(1, 2, figsize=(12, 5), facecolor=PALETTE["bg"])
    for ax in axes:
        ax.set_facecolor(PALETTE["card"])

    axes[0].bar(counts.index, counts.values, color=colors, edgecolor="none")
    axes[0].set_title("Sentiment Count", color=PALETTE["text"])
    axes[0].tick_params(colors=PALETTE["text"])
    for spine in axes[0].spines.values():
        spine.set_edgecolor("#333")

    wedges, texts, autotexts = axes[1].pie(
        counts.values, labels=counts.index, colors=colors,
        autopct="%1.1f%%", wedgeprops=dict(width=0.5))
    for t in texts + autotexts:
        t.set_color(PALETTE["text"])
    axes[1].set_title("Sentiment Share", color=PALETTE["text"])

    mfig.suptitle("Sentiment Distribution", color=PALETTE["text"], fontsize=14, y=1.01)
    _save_fig(mfig, "01_sentiment_distribution.png")
    return fig


# ---------------------------------------------------------------------------
# 2. Polarity Histogram
# ---------------------------------------------------------------------------
def plot_polarity_histogram(df: pd.DataFrame) -> go.Figure:
    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=("VADER Compound Score", "TextBlob Polarity"))

    for col, label, color, col_idx in [
        ("vader_compound", "VADER",    PALETTE["accent"], 1),
        ("tb_polarity",    "TextBlob", "#e056fd",         2),
    ]:
        vals = df[col].dropna()
        fig.add_trace(go.Histogram(x=vals, name=label, marker_color=color,
                                   nbinsx=40, opacity=0.85), row=1, col=col_idx)

    fig.add_vline(x=0, line_dash="dash", line_color="white", opacity=0.5)
    fig.update_layout(template=PLOTLY_TEMPLATE, title="Polarity Score Distributions",
                      showlegend=True, height=420, bargap=0.05)

    # PNG
    mfig, axes = plt.subplots(1, 2, figsize=(12, 5), facecolor=PALETTE["bg"])
    for ax, col, title, color in zip(
        axes,
        ["vader_compound", "tb_polarity"],
        ["VADER Compound", "TextBlob Polarity"],
        [PALETTE["accent"], "#e056fd"],
    ):
        ax.set_facecolor(PALETTE["card"])
        ax.hist(df[col].dropna(), bins=40, color=color, alpha=0.85, edgecolor="none")
        ax.axvline(0, color="white", linestyle="--", alpha=0.5)
        ax.set_title(title, color=PALETTE["text"])
        ax.tick_params(colors=PALETTE["text"])
        for spine in ax.spines.values():
            spine.set_edgecolor("#333")

    mfig.suptitle("Polarity Distributions", color=PALETTE["text"], fontsize=14)
    _save_fig(mfig, "02_polarity_histogram.png")
    return fig


# ---------------------------------------------------------------------------
# 3. Rating vs. Polarity Scatter
# ---------------------------------------------------------------------------
def plot_rating_vs_polarity(df: pd.DataFrame, corr: dict) -> go.Figure:
    color_map = {lbl: PALETTE[lbl] for lbl in ["positive", "neutral", "negative"]}
    colors = df["sentiment_label"].map(color_map).fillna("#aaaaaa")

    fig = go.Figure()
    for label in ["positive", "neutral", "negative"]:
        mask = df["sentiment_label"] == label
        fig.add_trace(go.Scatter(
            x=df.loc[mask, "polarity_score"],
            y=df.loc[mask, "rating"],
            mode="markers",
            name=label.capitalize(),
            marker=dict(color=PALETTE[label], size=7, opacity=0.7),
        ))

    # Regression line
    valid = df[["polarity_score", "rating"]].dropna()
    m, b = np.polyfit(valid["polarity_score"], valid["rating"], 1)
    xs = np.linspace(valid["polarity_score"].min(), valid["polarity_score"].max(), 200)
    fig.add_trace(go.Scatter(x=xs, y=m * xs + b, mode="lines",
                             name="Trend", line=dict(color="white", width=2, dash="dash")))

    r = corr.get("pearson_r", 0)
    p = corr.get("pearson_p", 1)
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        title=f"Rating vs. Sentiment Polarity  (Pearson r = {r:.3f}, p = {p:.4f})",
        xaxis_title="Polarity Score", yaxis_title="Star Rating",
        height=480,
    )

    # PNG
    mfig, ax = plt.subplots(figsize=(10, 6), facecolor=PALETTE["bg"])
    ax.set_facecolor(PALETTE["card"])
    for label in ["positive", "neutral", "negative"]:
        mask = df["sentiment_label"] == label
        ax.scatter(df.loc[mask, "polarity_score"], df.loc[mask, "rating"],
                   c=PALETTE[label], label=label.capitalize(), alpha=0.7, s=35, edgecolors="none")
    ax.plot(xs, m * xs + b, color="white", linewidth=2, linestyle="--", label="Trend")
    ax.set_xlabel("Polarity Score", color=PALETTE["text"])
    ax.set_ylabel("Star Rating",    color=PALETTE["text"])
    ax.set_title(f"Rating vs. Polarity  (r = {r:.3f})", color=PALETTE["text"])
    ax.tick_params(colors=PALETTE["text"])
    ax.legend(facecolor=PALETTE["card"], labelcolor=PALETTE["text"])
    for spine in ax.spines.values():
        spine.set_edgecolor("#333")
    _save_fig(mfig, "03_rating_vs_polarity.png")
    return fig


# ---------------------------------------------------------------------------
# 4. Word Clouds
# ---------------------------------------------------------------------------
def plot_wordclouds(df: pd.DataFrame) -> dict:
    """Returns a dict of {label: PNG path}."""
    _ensure_dirs()
    paths = {}
    wc_bg = PALETTE["bg"].lstrip("#")
    wc_bg = tuple(int(wc_bg[i:i+2], 16) for i in (0, 2, 4))

    colormap_map = {
        "positive": "Greens",
        "neutral":  "Oranges",
        "negative": "Reds",
    }

    mfig, axes = plt.subplots(1, 3, figsize=(18, 5), facecolor=PALETTE["bg"])
    for ax, label in zip(axes, ["positive", "neutral", "negative"]):
        ax.set_facecolor(PALETTE["bg"])
        subset = df[df["sentiment_label"] == label]["tokens"].explode()
        if subset.empty:
            ax.axis("off")
            ax.set_title(label.capitalize(), color=PALETTE["text"])
            continue
        text = " ".join(subset.dropna().astype(str))
        wc = WordCloud(
            width=500, height=300,
            background_color=PALETTE["bg"],
            colormap=colormap_map[label],
            max_words=80,
            prefer_horizontal=0.85,
        ).generate(text)
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        ax.set_title(f"{label.capitalize()} Reviews", color=PALETTE["text"], fontsize=13)

    mfig.suptitle("Most Frequent Words by Sentiment", color=PALETTE["text"], fontsize=15)
    path = _save_fig(mfig, "04_wordclouds.png")
    return {"all": os.path.join(CHART_DIR, "04_wordclouds.png")}


# ---------------------------------------------------------------------------
# 5. Correlation Heatmap
# ---------------------------------------------------------------------------
def plot_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    num_cols = ["rating", "vader_compound", "tb_polarity", "tb_subjectivity",
                "polarity_score", "vader_pos", "vader_neg", "vader_neu"]
    num_cols = [c for c in num_cols if c in df.columns]
    corr_matrix = df[num_cols].corr().round(3)

    fig = px.imshow(
        corr_matrix,
        text_auto=".2f",
        color_continuous_scale="RdBu",
        zmin=-1, zmax=1,
        title="Correlation Heatmap – Sentiment Scores & Ratings",
        template=PLOTLY_TEMPLATE,
    )
    fig.update_layout(height=500)

    # PNG
    mfig, ax = plt.subplots(figsize=(10, 8), facecolor=PALETTE["bg"])
    ax.set_facecolor(PALETTE["card"])
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="RdBu",
                center=0, ax=ax, linewidths=0.5,
                annot_kws={"size": 9},
                cbar_kws={"shrink": 0.8})
    ax.set_title("Correlation Heatmap", color=PALETTE["text"], fontsize=13)
    ax.tick_params(colors=PALETTE["text"], labelsize=8)
    mfig.patch.set_facecolor(PALETTE["bg"])
    _save_fig(mfig, "05_correlation_heatmap.png")
    return fig


# ---------------------------------------------------------------------------
# 6. Monthly Trend
# ---------------------------------------------------------------------------
def plot_sentiment_trend(trend_df: pd.DataFrame) -> go.Figure:
    if trend_df.empty:
        return go.Figure()

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        subplot_titles=("Avg Polarity Over Time",
                                        "Sentiment Share (%) Over Time"),
                        row_heights=[0.45, 0.55])

    fig.add_trace(go.Scatter(x=trend_df["period"], y=trend_df["avg_polarity"],
                             mode="lines+markers", name="Avg Polarity",
                             line=dict(color=PALETTE["accent"], width=2)),
                  row=1, col=1)

    for label, color in [("pct_positive", PALETTE["positive"]),
                         ("pct_neutral",  PALETTE["neutral"]),
                         ("pct_negative", PALETTE["negative"])]:
        fig.add_trace(go.Scatter(
            x=trend_df["period"], y=trend_df[label],
            mode="lines+markers",
            name=label.replace("pct_", "").capitalize() + " %",
            line=dict(color=color, width=2)),
            row=2, col=1)

    fig.update_layout(template=PLOTLY_TEMPLATE,
                      title="Sentiment Trend Over Time",
                      height=560)
    fig.update_yaxes(title_text="Polarity", row=1, col=1)
    fig.update_yaxes(title_text="Share (%)", row=2, col=1)

    # PNG
    mfig, axes = plt.subplots(2, 1, figsize=(12, 8), facecolor=PALETTE["bg"],
                               sharex=True)
    for ax in axes:
        ax.set_facecolor(PALETTE["card"])
        for spine in ax.spines.values():
            spine.set_edgecolor("#333")

    axes[0].plot(trend_df["period"], trend_df["avg_polarity"],
                 color=PALETTE["accent"], marker="o", linewidth=2)
    axes[0].set_title("Avg Polarity Over Time", color=PALETTE["text"])
    axes[0].tick_params(colors=PALETTE["text"])
    axes[0].axhline(0, color="white", linestyle="--", alpha=0.3)

    for col, color, name in [
        ("pct_positive", PALETTE["positive"], "Positive %"),
        ("pct_neutral",  PALETTE["neutral"],  "Neutral %"),
        ("pct_negative", PALETTE["negative"], "Negative %"),
    ]:
        axes[1].plot(trend_df["period"], trend_df[col],
                     color=color, marker="o", linewidth=2, label=name)
    axes[1].set_title("Sentiment Share Over Time", color=PALETTE["text"])
    axes[1].tick_params(colors=PALETTE["text"])
    axes[1].legend(facecolor=PALETTE["card"], labelcolor=PALETTE["text"])

    mfig.suptitle("Sentiment Trend", color=PALETTE["text"], fontsize=14)
    _save_fig(mfig, "06_sentiment_trend.png")
    return fig


# ---------------------------------------------------------------------------
# 7. Business KPI Charts
# ---------------------------------------------------------------------------
def plot_business_kpis(kpis: dict) -> go.Figure:
    cat_df  = kpis.get("by_category", pd.DataFrame())
    plat_df = kpis.get("by_platform",  pd.DataFrame())

    if cat_df.empty and plat_df.empty:
        return go.Figure()

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Avg Rating & Sentiment Score by Category",
                         "Avg Rating by Platform"),
    )

    if not cat_df.empty:
        fig.add_trace(go.Bar(x=cat_df["category"], y=cat_df["avg_rating"],
                             name="Avg Rating", marker_color=PALETTE["accent"]),
                      row=1, col=1)
        fig.add_trace(go.Bar(x=cat_df["category"], y=cat_df["sentiment_score"],
                             name="Sentiment Score", marker_color=PALETTE["positive"],
                             opacity=0.75),
                      row=1, col=1)

    if not plat_df.empty:
        fig.add_trace(go.Bar(x=plat_df["platform"], y=plat_df["avg_rating"],
                             name="Avg Rating", marker_color="#e056fd",
                             showlegend=False),
                      row=1, col=2)

    fig.update_layout(template=PLOTLY_TEMPLATE,
                      title="Business KPIs by Category & Platform",
                      barmode="group", height=460)

    # PNG
    if not cat_df.empty:
        mfig, ax = plt.subplots(figsize=(12, 5), facecolor=PALETTE["bg"])
        ax.set_facecolor(PALETTE["card"])
        x = np.arange(len(cat_df))
        w = 0.4
        ax.bar(x - w/2, cat_df["avg_rating"],      width=w, color=PALETTE["accent"],
               label="Avg Rating", edgecolor="none")
        ax.bar(x + w/2, cat_df["sentiment_score"], width=w, color=PALETTE["positive"],
               label="Sentiment Score", edgecolor="none", alpha=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(cat_df["category"], rotation=30, ha="right", color=PALETTE["text"])
        ax.tick_params(colors=PALETTE["text"])
        ax.set_title("Business KPIs by Category", color=PALETTE["text"])
        ax.legend(facecolor=PALETTE["card"], labelcolor=PALETTE["text"])
        for spine in ax.spines.values():
            spine.set_edgecolor("#333")
        _save_fig(mfig, "07_business_kpis.png")

    return fig


# ---------------------------------------------------------------------------
# 8. Subjectivity vs. Polarity
# ---------------------------------------------------------------------------
def plot_subjectivity_vs_polarity(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for label in ["positive", "neutral", "negative"]:
        mask = df["sentiment_label"] == label
        fig.add_trace(go.Scatter(
            x=df.loc[mask, "tb_polarity"],
            y=df.loc[mask, "tb_subjectivity"],
            mode="markers",
            name=label.capitalize(),
            marker=dict(color=PALETTE[label], size=7, opacity=0.65),
        ))

    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        title="TextBlob – Subjectivity vs. Polarity",
        xaxis_title="Polarity", yaxis_title="Subjectivity",
        height=440,
    )

    # PNG
    mfig, ax = plt.subplots(figsize=(10, 6), facecolor=PALETTE["bg"])
    ax.set_facecolor(PALETTE["card"])
    for label in ["positive", "neutral", "negative"]:
        mask = df["sentiment_label"] == label
        ax.scatter(df.loc[mask, "tb_polarity"], df.loc[mask, "tb_subjectivity"],
                   c=PALETTE[label], label=label.capitalize(), alpha=0.65,
                   s=30, edgecolors="none")
    ax.set_xlabel("Polarity",      color=PALETTE["text"])
    ax.set_ylabel("Subjectivity",  color=PALETTE["text"])
    ax.set_title("Subjectivity vs. Polarity", color=PALETTE["text"])
    ax.tick_params(colors=PALETTE["text"])
    ax.legend(facecolor=PALETTE["card"], labelcolor=PALETTE["text"])
    for spine in ax.spines.values():
        spine.set_edgecolor("#333")
    _save_fig(mfig, "08_subjectivity_polarity.png")
    return fig


# ---------------------------------------------------------------------------
# 9. Confusion Matrix Heatmap
# ---------------------------------------------------------------------------
def plot_confusion_matrix(cm_df: pd.DataFrame) -> go.Figure:
    fig = px.imshow(
        cm_df.values,
        x=cm_df.columns.tolist(),
        y=cm_df.index.tolist(),
        text_auto=True,
        color_continuous_scale="Purples",
        title="Confusion Matrix – Rating-Derived vs. Predicted Label",
        template=PLOTLY_TEMPLATE,
        labels=dict(x="Predicted", y="Rating-Derived", color="Count"),
    )
    fig.update_layout(height=420)

    # PNG
    mfig, ax = plt.subplots(figsize=(7, 5), facecolor=PALETTE["bg"])
    ax.set_facecolor(PALETTE["card"])
    sns.heatmap(cm_df, annot=True, fmt="d", cmap="Purples", ax=ax,
                linewidths=0.5, cbar_kws={"shrink": 0.8})
    ax.set_xlabel("Predicted",      color=PALETTE["text"])
    ax.set_ylabel("Rating-Derived", color=PALETTE["text"])
    ax.set_title("Confusion Matrix", color=PALETTE["text"])
    ax.tick_params(colors=PALETTE["text"])
    mfig.patch.set_facecolor(PALETTE["bg"])
    _save_fig(mfig, "09_confusion_matrix.png")
    return fig


# ---------------------------------------------------------------------------
# Master runner
# ---------------------------------------------------------------------------
def generate_all_charts(df, corr, kpis, trend_df, cm_df) -> dict:
    """
    Generate all Plotly figures and PNG files.

    Returns
    -------
    dict of {name: plotly.Figure}
    """
    _ensure_dirs()
    print("[Visualizer] Generating charts …")
    return {
        "sentiment_distribution": plot_sentiment_distribution(df),
        "polarity_histogram":     plot_polarity_histogram(df),
        "rating_vs_polarity":     plot_rating_vs_polarity(df, corr),
        "wordclouds":             None,   # PNG only (handled separately)
        "correlation_heatmap":   plot_correlation_heatmap(df),
        "sentiment_trend":        plot_sentiment_trend(trend_df),
        "business_kpis":          plot_business_kpis(kpis),
        "subjectivity_polarity":  plot_subjectivity_vs_polarity(df),
        "confusion_matrix":       plot_confusion_matrix(cm_df),
    }
