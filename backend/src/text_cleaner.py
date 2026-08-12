"""
text_cleaner.py
---------------
Full NLP preprocessing pipeline:
  1. Lowercase
  2. Expand contractions
  3. Remove HTML, URLs, mentions, hashtags
  4. Remove special characters & digits
  5. Tokenize
  6. Remove stopwords
  7. Lemmatize
Returns both a cleaned joined string and a token list.
"""

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# ---------------------------------------------------------------------------
# One-time NLTK downloads (silently skipped if already present)
# ---------------------------------------------------------------------------
def _download_nltk_resources():
    resources = [
        ("tokenizers/punkt",           "punkt"),
        ("tokenizers/punkt_tab",       "punkt_tab"),
        ("corpora/stopwords",          "stopwords"),
        ("corpora/wordnet",            "wordnet"),
        ("corpora/omw-1.4",            "omw-1.4"),
    ]
    for path, name in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(name, quiet=True)

_download_nltk_resources()

# ---------------------------------------------------------------------------
# Contraction map (common English contractions)
# ---------------------------------------------------------------------------
CONTRACTIONS = {
    "ain't": "am not", "aren't": "are not", "can't": "cannot",
    "couldn't": "could not", "didn't": "did not", "doesn't": "does not",
    "don't": "do not", "hadn't": "had not", "hasn't": "has not",
    "haven't": "have not", "he'd": "he would", "he'll": "he will",
    "he's": "he is", "i'd": "i would", "i'll": "i will", "i'm": "i am",
    "i've": "i have", "isn't": "is not", "it's": "it is", "let's": "let us",
    "mightn't": "might not", "mustn't": "must not", "shan't": "shall not",
    "she'd": "she would", "she'll": "she will", "she's": "she is",
    "shouldn't": "should not", "that's": "that is", "there's": "there is",
    "they'd": "they would", "they'll": "they will", "they're": "they are",
    "they've": "they have", "wasn't": "was not", "we'd": "we would",
    "we're": "we are", "we've": "we have", "weren't": "were not",
    "what'll": "what will", "what're": "what are", "what's": "what is",
    "what've": "what have", "where's": "where is", "who'd": "who would",
    "who'll": "who will", "who're": "who are", "who's": "who is",
    "who've": "who have", "won't": "will not", "wouldn't": "would not",
    "you'd": "you would", "you'll": "you will", "you're": "you are",
    "you've": "you have",
}

_CONTRACTION_RE = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in CONTRACTIONS.keys()) + r")\b",
    flags=re.IGNORECASE,
)

_STOP_WORDS  = set(stopwords.words("english"))
_LEMMATIZER  = WordNetLemmatizer()


# ---------------------------------------------------------------------------
# Individual cleaning steps
# ---------------------------------------------------------------------------
def _expand_contractions(text: str) -> str:
    def replace(match):
        return CONTRACTIONS.get(match.group(0).lower(), match.group(0))
    return _CONTRACTION_RE.sub(replace, text)


def _remove_html(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", text)


def _remove_urls(text: str) -> str:
    return re.sub(r"https?://\S+|www\.\S+", " ", text)


def _remove_mentions_hashtags(text: str) -> str:
    return re.sub(r"[@#]\w+", " ", text)


def _remove_special_chars(text: str) -> str:
    # Keep letters and spaces only
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _tokenize(text: str) -> list[str]:
    return word_tokenize(text)


def _remove_stopwords(tokens: list[str]) -> list[str]:
    return [t for t in tokens if t not in _STOP_WORDS and len(t) > 1]


def _lemmatize(tokens: list[str]) -> list[str]:
    return [_LEMMATIZER.lemmatize(t) for t in tokens]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def clean_text(text: str) -> dict:
    """
    Full preprocessing pipeline.

    Returns
    -------
    dict with keys:
        'original'   – raw input
        'cleaned'    – joined cleaned string (for sentiment models)
        'tokens'     – list of cleaned tokens (for word clouds etc.)
    """
    if not isinstance(text, str) or not text.strip():
        return {"original": text, "cleaned": "", "tokens": []}

    step = text
    step = step.lower()
    step = _expand_contractions(step)
    step = _remove_html(step)
    step = _remove_urls(step)
    step = _remove_mentions_hashtags(step)
    step = _remove_special_chars(step)

    tokens = _tokenize(step)
    tokens = _remove_stopwords(tokens)
    tokens = _lemmatize(tokens)

    return {
        "original": text,
        "cleaned":  " ".join(tokens),
        "tokens":   tokens,
    }


def clean_dataframe(df, text_col: str = "review_text"):
    """
    Apply clean_text to an entire DataFrame column.
    Adds 'cleaned_text' and 'tokens' columns in place.
    """
    results = df[text_col].apply(clean_text)
    df = df.copy()
    df["cleaned_text"] = results.apply(lambda r: r["cleaned"])
    df["tokens"]       = results.apply(lambda r: r["tokens"])
    return df
