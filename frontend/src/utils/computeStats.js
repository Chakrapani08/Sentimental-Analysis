// ---------------------------------------------------------------------------
// computeStats.js
// Pure aggregation helpers that mirror the Python pipeline's correlations.py
// ---------------------------------------------------------------------------

/** Round to N decimal places */
const r = (v, n = 3) => Math.round(v * 10 ** n) / 10 ** n;

/** Mean of an array */
/** Mean of an array safely */
const mean = (arr) => (arr && arr.length > 0 ? arr.reduce((a, b) => a + b, 0) / arr.length : 0);

// ---- KPI Cards ---------------------------------------------------------------
export function computeKPIs(rows) {
  const total = rows.length;
  if (total === 0) {
    return {
      total: 0,
      posPct: 0,
      negPct: 0,
      neuPct: 0,
      avgPolarity: 0,
      avgRating: 0,
      accuracy: null,
    };
  }
  const pos = rows.filter((d) => d.sentiment_label === "positive").length;
  const neg = rows.filter((d) => d.sentiment_label === "negative").length;
  const neu = rows.filter((d) => d.sentiment_label === "neutral").length;
  const polarities = rows.map((d) => d.polarity_score).filter(Number.isFinite);
  const ratings = rows.map((d) => d.rating).filter(Number.isFinite);

  // Simple overall accuracy vs true_label
  const labeled = rows.filter((d) => d.true_label && d.sentiment_label);
  const correct = labeled.filter((d) => d.sentiment_label === d.true_label).length;
  const accuracy = labeled.length > 0 ? r((correct / labeled.length) * 100, 1) : null;

  return {
    total,
    posPct: r((pos / total) * 100, 1),
    negPct: r((neg / total) * 100, 1),
    neuPct: r((neu / total) * 100, 1),
    avgPolarity: polarities.length > 0 ? r(mean(polarities), 3) : 0,
    avgRating: ratings.length > 0 ? r(mean(ratings), 2) : 0,
    accuracy,
  };
}

// ---- Pearson / Spearman (approximate) ----------------------------------------
function pearsonR(xs, ys) {
  const n = xs.length;
  if (n === 0) return 0;
  const mx = mean(xs), my = mean(ys);
  let num = 0, dx2 = 0, dy2 = 0;
  for (let i = 0; i < n; i++) {
    const dx = xs[i] - mx, dy = ys[i] - my;
    num += dx * dy;
    dx2 += dx * dx;
    dy2 += dy * dy;
  }
  const denom = Math.sqrt(dx2 * dy2);
  if (denom === 0) return 0;
  return num / denom;
}

function rank(arr) {
  const sorted = [...arr].sort((a, b) => a - b);
  return arr.map((v) => sorted.indexOf(v) + 1);
}

export function computeCorrelations(rows) {
  const valid = rows.filter(
    (d) => Number.isFinite(d.polarity_score) && Number.isFinite(d.rating)
  );
  const xs = valid.map((d) => d.polarity_score);
  const ys = valid.map((d) => d.rating);
  const pearson = r(pearsonR(xs, ys), 4);
  const spearman = r(pearsonR(rank(xs), rank(ys)), 4);
  return { pearson, spearman, n: valid.length };
}

// ---- Donut (sentiment distribution) -----------------------------------------
export function computeDonut(rows) {
  const counts = { positive: 0, neutral: 0, negative: 0 };
  rows.forEach((d) => { if (counts[d.sentiment_label] !== undefined) counts[d.sentiment_label]++; });
  return [
    { name: "Positive", value: counts.positive, fill: "#2ecc71" },
    { name: "Neutral",  value: counts.neutral,  fill: "#f39c12" },
    { name: "Negative", value: counts.negative, fill: "#e74c3c" },
  ];
}

// ---- Polarity Histogram ------------------------------------------------------
export function computePolarityHistogram(rows, bins = 20) {
  const min = -1, max = 1, step = (max - min) / bins;
  const buckets = Array.from({ length: bins }, (_, i) => ({
    bin: r(min + i * step, 2),
    positive: 0, neutral: 0, negative: 0,
  }));
  rows.forEach((d) => {
    if (!Number.isFinite(d.polarity_score)) return;
    const idx = Math.min(Math.max(0, Math.floor((d.polarity_score - min) / step)), bins - 1);
    const label = d.sentiment_label;
    if (buckets[idx][label] !== undefined) buckets[idx][label]++;
  });
  return buckets;
}

// Deterministic pseudo-random number generator for consistent jitter
function pseudoRandom(seed) {
  const x = Math.sin(seed + 1) * 10000;
  return x - Math.floor(x);
}

// ---- Scatter (Rating vs Polarity) -------------------------------------------
export function computeScatter(rows) {
  const valid = rows.filter(
    (d) => Number.isFinite(d.polarity_score) && Number.isFinite(d.rating)
  );

  const n = valid.length;
  if (n === 0) return { points: [], trendLine: [] };

  const xs = valid.map((d) => d.polarity_score);
  const ys = valid.map((d) => d.rating);
  const mx = mean(xs), my = mean(ys);

  let num = 0, den = 0;
  for (let i = 0; i < n; i++) {
    num += (xs[i] - mx) * (ys[i] - my);
    den += (xs[i] - mx) * (xs[i] - mx);
  }
  const slope = den !== 0 ? num / den : 0;
  const intercept = my - slope * mx;

  const trendLine = [
    { x: -1.0, y: r(Math.min(5, Math.max(1, slope * -1.0 + intercept)), 3) },
    { x: 1.0, y: r(Math.min(5, Math.max(1, slope * 1.0 + intercept)), 3) }
  ];

  const points = valid.map((d, i) => {
    const jitter = (pseudoRandom(i * 17 + Math.abs((d.polarity_score || 0) * 100)) - 0.5) * 0.28;
    return {
      x: d.polarity_score,
      y: d.rating,
      yJitter: r(Math.min(5.35, Math.max(0.65, d.rating + jitter)), 3),
      label: d.sentiment_label,
      category: d.category,
      review: d.review_text?.slice(0, 75),
    };
  });

  return { points, trendLine, slope: r(slope, 3), intercept: r(intercept, 3) };
}

// ---- Sentiment Trend (monthly) ----------------------------------------------
export function computeTrend(rows) {
  const byMonth = {};
  rows.forEach((d) => {
    if (!d.date) return;
    const key = `${d.date.getFullYear()}-${String(d.date.getMonth() + 1).padStart(2, "0")}`;
    if (!byMonth[key]) byMonth[key] = { pos: 0, neg: 0, neu: 0, pol: [], count: 0 };
    const m = byMonth[key];
    m.count++;
    if (d.sentiment_label === "positive") m.pos++;
    else if (d.sentiment_label === "negative") m.neg++;
    else m.neu++;
    if (Number.isFinite(d.polarity_score)) m.pol.push(d.polarity_score);
  });
  return Object.entries(byMonth)
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([month, m]) => ({
      month,
      pctPositive: r((m.pos / m.count) * 100, 1),
      pctNegative: r((m.neg / m.count) * 100, 1),
      avgPolarity: r(mean(m.pol), 3),
      count: m.count,
    }));
}

// ---- Business KPIs ----------------------------------------------------------
function kpiGroup(rows, col) {
  const groups = {};
  rows.forEach((d) => {
    const key = d[col];
    if (!key) return;
    if (!groups[key]) groups[key] = { ratings: [], pol: [], pos: 0, neg: 0, total: 0 };
    const g = groups[key];
    g.total++;
    if (Number.isFinite(d.rating)) g.ratings.push(d.rating);
    if (Number.isFinite(d.polarity_score)) g.pol.push(d.polarity_score);
    if (d.sentiment_label === "positive") g.pos++;
    else if (d.sentiment_label === "negative") g.neg++;
  });
  return Object.entries(groups)
    .map(([name, g]) => ({
      name,
      avgRating:      r(mean(g.ratings), 2),
      totalReviews:   g.total,
      pctPositive:    r((g.pos / g.total) * 100, 1),
      pctNegative:    r((g.neg / g.total) * 100, 1),
      avgPolarity:    r(mean(g.pol), 3),
      sentimentScore: r(((g.pos - g.neg) / g.total) * 100, 1),
    }))
    .sort((a, b) => b.avgRating - a.avgRating);
}

export function computeKPIByCategory(rows) { return kpiGroup(rows, "category"); }
export function computeKPIByPlatform(rows) { return kpiGroup(rows, "platform"); }

// ---- Confusion Matrix -------------------------------------------------------
const ratingToLabel = (r) => r >= 4 ? "positive" : r <= 2 ? "negative" : "neutral";

export function computeConfusionMatrix(rows) {
  const classes = ["positive", "neutral", "negative"];
  const matrix = {};
  classes.forEach((r) => { matrix[r] = {}; classes.forEach((c) => (matrix[r][c] = 0)); });
  rows.forEach((d) => {
    if (!Number.isFinite(d.rating) || !d.sentiment_label) return;
    const actual = ratingToLabel(d.rating);
    const pred = d.sentiment_label;
    if (matrix[actual] && matrix[actual][pred] !== undefined) matrix[actual][pred]++;
  });
  return { matrix, classes };
}
