"""
sentiment_analyzer.py
---------------------
Multi-method sentiment analysis:
  1. VADER  – rule-based, best for social/short text (returns compound -1..1)
  2. TextBlob – pattern-based (polarity -1..1, subjectivity 0..1)
  3. Ensemble – majority vote across both methods for a final label

Labels: 'positive' | 'neutral' | 'negative'
"""

import pandas as pd
import numpy as np
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
from tqdm import tqdm

tqdm.pandas()

# ---------------------------------------------------------------------------
# Initialise analysers once (module-level singletons)
# ---------------------------------------------------------------------------
_VADER = SentimentIntensityAnalyzer()


# ---------------------------------------------------------------------------
# Thresholds
# ---------------------------------------------------------------------------
VADER_POS_THRESHOLD  =  0.05
VADER_NEG_THRESHOLD  = -0.05
TEXTBLOB_POS_THRESHOLD =  0.10
TEXTBLOB_NEG_THRESHOLD = -0.10


def _vader_label(compound: float) -> str:
    if compound >= VADER_POS_THRESHOLD:
        return "positive"
    elif compound <= VADER_NEG_THRESHOLD:
        return "negative"
    return "neutral"


def _textblob_label(polarity: float) -> str:
    if polarity >= TEXTBLOB_POS_THRESHOLD:
        return "positive"
    elif polarity <= TEXTBLOB_NEG_THRESHOLD:
        return "negative"
    return "neutral"


def _ensemble_label(vader_label: str, tb_label: str) -> str:
    """Majority vote (2 methods). Ties favour VADER."""
    votes = [vader_label, tb_label]
    pos = votes.count("positive")
    neg = votes.count("negative")
    if pos > neg:
        return "positive"
    if neg > pos:
        return "negative"
    # Tie → use VADER
    return vader_label


# ---------------------------------------------------------------------------
# Per-row analysis
# ---------------------------------------------------------------------------
def analyze_text(text: str) -> dict:
    """
    Run VADER + TextBlob on a single string.

    Parameters
    ----------
    text : str
        Original (or cleaned) review text.

    Returns
    -------
    dict with all scores and labels.
    """
    # VADER (works better on original text with punctuation)
    vader_scores  = _VADER.polarity_scores(text)
    vader_compound = vader_scores["compound"]
    v_label        = _vader_label(vader_compound)

    # TextBlob
    blob       = TextBlob(text)
    tb_polarity    = blob.sentiment.polarity
    tb_subjectivity = blob.sentiment.subjectivity
    tb_label   = _textblob_label(tb_polarity)

    # Ensemble
    ensemble = _ensemble_label(v_label, tb_label)

    return {
        # VADER
        "vader_compound":  round(vader_compound, 4),
        "vader_pos":       round(vader_scores["pos"], 4),
        "vader_neu":       round(vader_scores["neu"], 4),
        "vader_neg":       round(vader_scores["neg"], 4),
        "vader_label":     v_label,
        # TextBlob
        "tb_polarity":     round(tb_polarity, 4),
        "tb_subjectivity": round(tb_subjectivity, 4),
        "tb_label":        tb_label,
        # Ensemble
        "sentiment_label": ensemble,
        # Unified polarity score (average of two normalised scores)
        "polarity_score":  round((vader_compound + tb_polarity) / 2, 4),
    }


# ---------------------------------------------------------------------------
# DataFrame-level analysis
# ---------------------------------------------------------------------------
def analyze_dataframe(df: pd.DataFrame, text_col: str = "review_text") -> pd.DataFrame:
    """
    Apply sentiment analysis to every row and merge results back into df.

    Parameters
    ----------
    df       : DataFrame with at least `text_col`
    text_col : Column containing raw review text

    Returns
    -------
    Enriched DataFrame with sentiment columns added.
    """
    print("[Analyzer] Running VADER + TextBlob on all reviews …")
    results = df[text_col].progress_apply(analyze_text)
    sentiment_df = pd.DataFrame(results.tolist())
    return pd.concat([df.reset_index(drop=True), sentiment_df], axis=1)


# ---------------------------------------------------------------------------
# Accuracy evaluation (when ground-truth labels exist)
# ---------------------------------------------------------------------------
def evaluate_accuracy(df: pd.DataFrame,
                      pred_col: str  = "sentiment_label",
                      truth_col: str = "true_label") -> dict:
    """
    Compare predicted labels against ground-truth if available.
    Returns a dict with per-class and overall accuracy.
    """
    if truth_col not in df.columns:
        return {}

    from sklearn.metrics import classification_report, accuracy_score

    y_true = df[truth_col]
    y_pred = df[pred_col]

    report = classification_report(y_true, y_pred,
                                   target_names=["negative", "neutral", "positive"],
                                   output_dict=True,
                                   zero_division=0)
    overall = accuracy_score(y_true, y_pred)
    report["overall_accuracy"] = round(overall, 4)
    return report
