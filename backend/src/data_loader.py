"""
data_loader.py
--------------
Loads review data from CSV or generates a rich synthetic dataset.
Supports Yelp-style, Netflix-style, and Amazon-style reviews.
"""

import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta


# ---------------------------------------------------------------------------
# Synthetic review corpus
# ---------------------------------------------------------------------------

_POSITIVE_TEMPLATES = [
    "Absolutely loved this! The quality exceeded my expectations and I will definitely be coming back.",
    "Five stars – best experience I've had in a long time. Highly recommend to everyone.",
    "Incredible product. Works exactly as described and arrived quickly. Very satisfied.",
    "The staff was incredibly friendly and helpful. The food was delicious and worth every penny.",
    "Outstanding service! They went above and beyond to make sure I was happy.",
    "Such a great find! The ambiance was perfect, the prices are fair and the food is amazing.",
    "I was blown away by how good this was. Cannot recommend it enough to my friends and family.",
    "Superb quality. Exactly what I needed. The customer support was also very responsive.",
    "Loved every bit of it. Perfect for a family outing. Kids absolutely loved it too!",
    "Top notch experience from start to finish. Will return without a doubt.",
    "Wow, just wow. Everything about this place is fantastic. A must-visit!",
    "Really impressed by the attention to detail. Premium feel at a reasonable price.",
    "This product changed my life. Seriously the best purchase I've made this year.",
    "Friendly staff, clean environment, great food. What more could you ask for?",
    "Delivery was fast, packaging was secure, and the product quality is excellent.",
    "I wasn't expecting much but I was pleasantly surprised. Will definitely order again.",
    "This exceeded all my hopes. Genuinely one of the best things I've tried.",
    "Wonderful experience! The team is knowledgeable and very professional.",
    "Perfect in every way. Tasty, fresh, affordable and served with a smile.",
    "Brilliant service and a great atmosphere. Highly satisfied with everything.",
]

_NEUTRAL_TEMPLATES = [
    "It was okay. Not the best I've had, but not the worst either. Decent for the price.",
    "Pretty average experience. Nothing stood out, but nothing was particularly bad either.",
    "It's fine. Does what it's supposed to do. No complaints, but nothing special.",
    "The product works as expected. Shipping took a bit long but it arrived in good condition.",
    "I've been here a couple of times. It's consistent, which I appreciate.",
    "Nothing to complain about but nothing to rave about either. It's a solid 3 stars.",
    "Decent place. Food was standard. Service could be faster but it wasn't terrible.",
    "The item is okay. Quality is what you'd expect for the price range.",
    "Mediocre but functional. I might try something else next time.",
    "It was an average visit. Probably won't go out of my way to come back but I wouldn't avoid it.",
    "Not bad. Not great. Just meets expectations without going beyond them.",
    "Standard service. The experience was unremarkable but not unpleasant.",
    "Middle of the road. Some things were good, others left something to be desired.",
    "It's acceptable. If you're in the area it's worth a stop but don't go out of your way.",
    "The product is functional and the price is fair. A 3-star rating feels right.",
]

_NEGATIVE_TEMPLATES = [
    "Terrible experience. Will never return or recommend this to anyone.",
    "The product stopped working after two days. Completely useless. Want a refund.",
    "Awful service. The staff was rude and unhelpful. I felt ignored the entire time.",
    "Overpriced for what you get. Seriously disappointing. Save your money.",
    "Food was cold and tasteless. Took forever to arrive and the order was wrong.",
    "One star is too generous. The worst customer experience I've ever had.",
    "Broken on arrival. Packaging was poor and the item was clearly damaged.",
    "Very unhappy with this purchase. The description was misleading and quality is cheap.",
    "Stay away! Long wait times, rude staff, and subpar food. Not worth the visit.",
    "I asked for help and no one could assist. Felt completely ignored as a customer.",
    "Disappointed. Expected much better based on the reviews. This was a letdown.",
    "Complete waste of money. The product fell apart within a week of use.",
    "Horrible! They got the order wrong and refused to fix it without charging me again.",
    "Would not recommend. The experience was stressful and nothing went right.",
    "Extremely poor quality. Looks nothing like the pictures. Returning immediately.",
]

_CATEGORIES = ["Restaurant", "Electronics", "Hotel", "Movie", "App", "Clothing", "Grocery", "Book"]
_PLATFORMS  = ["Yelp", "Amazon", "Netflix", "Google", "TripAdvisor"]


def _rating_from_sentiment(label: str) -> int:
    """Return a star rating (1-5) consistent with the sentiment label, with noise."""
    if label == "positive":
        return random.choices([4, 5], weights=[0.35, 0.65])[0]
    elif label == "negative":
        return random.choices([1, 2], weights=[0.65, 0.35])[0]
    else:
        return random.choices([2, 3, 4], weights=[0.2, 0.6, 0.2])[0]


def generate_synthetic_reviews(n: int = 500, seed: int = 42) -> pd.DataFrame:
    """
    Generate a synthetic review dataset with realistic distribution:
      ~50% positive, ~20% neutral, ~30% negative.
    """
    random.seed(seed)
    np.random.seed(seed)

    sentiments = (
        ["positive"] * int(n * 0.50)
        + ["neutral"] * int(n * 0.20)
        + ["negative"] * int(n * 0.30)
    )
    random.shuffle(sentiments)

    template_map = {
        "positive": _POSITIVE_TEMPLATES,
        "neutral":  _NEUTRAL_TEMPLATES,
        "negative": _NEGATIVE_TEMPLATES,
    }

    start_date = datetime(2023, 1, 1)
    records = []
    for i, label in enumerate(sentiments):
        base_text = random.choice(template_map[label])
        # Add minor noise: random extra phrase sometimes
        if random.random() < 0.3:
            extras = [
                " Overall, I'd say it's worth a try.",
                " Definitely coming back soon!",
                " Not sure I'll return after this.",
                " The location is convenient at least.",
                " Could be much better with a little effort.",
            ]
            base_text += random.choice(extras)

        records.append({
            "review_id":  i + 1,
            "date":       (start_date + timedelta(days=random.randint(0, 548))).strftime("%Y-%m-%d"),
            "platform":   random.choice(_PLATFORMS),
            "category":   random.choice(_CATEGORIES),
            "rating":     _rating_from_sentiment(label),
            "review_text": base_text,
            "true_label": label,           # ground truth for evaluation
        })

    return pd.DataFrame(records)


def load_reviews(csv_path: str | None = None, n_synthetic: int = 500) -> pd.DataFrame:
    """
    Load reviews from a CSV file if it exists, otherwise generate synthetic data.
    Expected CSV columns: review_id, date, platform, category, rating, review_text
    """
    if csv_path and os.path.exists(csv_path):
        df = pd.read_csv(csv_path, parse_dates=["date"])
        df.dropna(subset=["review_text", "rating"], inplace=True)
        df["review_text"] = df["review_text"].astype(str)
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        df.dropna(subset=["rating"], inplace=True)
        print(f"[DataLoader] Loaded {len(df):,} reviews from '{csv_path}'.")
    else:
        if csv_path:
            print(f"[DataLoader] '{csv_path}' not found — generating synthetic data.")
        df = generate_synthetic_reviews(n=n_synthetic)
        print(f"[DataLoader] Generated {len(df):,} synthetic reviews.")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df.sort_values("date", inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df
