# Sentiment Analysis · Full-Stack Project

```
Projects/Data/
├── backend/          ← Python NLP pipeline
│   ├── main.py       ← Entry point: run this to analyze reviews
│   ├── requirements.txt
│   ├── src/          ← Pipeline modules (data_loader, sentiment_analyzer, etc.)
│   └── outputs/      ← Generated reports, charts, and CSV
│
└── frontend/         ← React visualization dashboard
    ├── src/          ← Components, utils
    ├── public/data/  ← CSV consumed by the React app (auto-synced by pipeline)
    └── index.html
```

## Quick Start

### 1 · Run the Python pipeline
```powershell
cd backend
python main.py
```
This generates `outputs/reviews_with_sentiment.csv` and also auto-copies it to  
`../frontend/public/data/reviews_with_sentiment.csv` so the React app always shows fresh data.

### 2 · Start the React dashboard
```powershell
cd frontend
npm install   # first time only
npm run dev
```
Open **http://localhost:5173** in your browser.

---

## Backend Modules (`backend/src/`)

| Module | Purpose |
|---|---|
| `data_loader.py` | Load CSV or generate synthetic reviews |
| `text_cleaner.py` | Tokenize, stopword-remove, lemmatize |
| `sentiment_analyzer.py` | VADER + TextBlob ensemble scoring |
| `correlations.py` | Pearson/Spearman, KPIs, confusion matrix |
| `visualizer.py` | Matplotlib/Plotly chart generation |
| `report.py` | Self-contained HTML dashboard builder |

## Frontend Components (`frontend/src/components/`)

| Component | Purpose |
|---|---|
| `KPICards` | 6 animated metric cards |
| `SentimentDonut` | Animated donut chart (pos/neu/neg split) |
| `PolarityHistogram` | Stacked bar histogram by polarity bin |
| `RatingVsPolarity` | Scatter plot: star rating vs. polarity score |
| `SentimentTrend` | Dual-axis monthly time-series line chart |
| `CategoryKPITable` | Sortable business KPI table by category |
| `PlatformKPITable` | Sortable business KPI table by platform |
| `ConfusionMatrix` | Heatmap: predicted vs. rating-derived labels |
| `ReviewsTable` | Paginated browser with search + filters |
