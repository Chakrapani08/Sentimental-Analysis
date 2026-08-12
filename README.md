# Sentiment Analysis · Full-Stack Project

```
Projects/Data/
├── backend/          ← Python Flask NLP API
│   ├── api.py        ← Flask REST API (Render ready)
│   ├── main.py       ← CLI script for offline analysis
│   ├── requirements.txt
│   └── src/          ← Pipeline modules (data_loader, sentiment_analyzer, etc.)
│
├── frontend/         ← React visualization dashboard (Vercel ready)
│   ├── src/          ← Components, utils, dynamic API config
│   ├── vercel.json   ← Vercel SPA routing configuration
│   └── index.html
│
└── render.yaml       ← Render Blueprint deployment config
```

---

## Quick Start (Local Development)

### 1 · Start Backend API
```powershell
cd backend
pip install -r requirements.txt
python api.py
```
Backend runs at `http://localhost:5000`.

### 2 · Start React Dashboard
```powershell
cd frontend
npm install
npm run dev
```
Dashboard runs at `http://localhost:5173`.

---

## Production Deployment Guide

### Step 1: Push Code to GitHub

1. Create a new repository on [GitHub](https://github.com/new).
2. Connect and push your repository:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

---

### Step 2: Deploy Backend to Render

1. Log in to [Render](https://dashboard.render.com/).
2. Click **New +** → **Web Service** (or **Blueprint**).
3. Connect your GitHub repository.
4. Configure service details:
   - **Name**: `sentiment-analysis-backend`
   - **Root Directory**: `backend`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn api:app --bind 0.0.0.0:$PORT --timeout 120`
5. Click **Create Web Service**.
6. Copy your live backend URL (e.g. `https://sentiment-analysis-backend.onrender.com`).

---

### Step 3: Deploy Frontend to Vercel

1. Log in to [Vercel](https://vercel.com/dashboard).
2. Click **Add New...** → **Project**.
3. Import your GitHub repository.
4. Configure project settings:
   - **Framework Preset**: `Vite`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
5. Expand **Environment Variables** and add:
   - **Key**: `VITE_API_BASE_URL`
   - **Value**: `https://sentiment-analysis-backend.onrender.com` (replace with your actual Render URL)
6. Click **Deploy**.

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
| `Upload` | Drag-and-drop CSV parser & live analysis runner |
| `SqlExplorer` | In-memory SQLite SQL query terminal |
| `KPICards` | Animated metric cards |
| `SentimentDonut` | Animated donut chart (pos/neu/neg split) |
| `PolarityHistogram` | Stacked bar histogram by polarity bin |
| `RatingVsPolarity` | Scatter plot: star rating vs. polarity score |
| `SentimentTrend` | Dual-axis monthly time-series line chart |
| `CategoryKPITable` | Sortable business KPI table by category |
| `PlatformKPITable` | Sortable business KPI table by platform |
| `ConfusionMatrix` | Heatmap: predicted vs. rating-derived labels |
| `ReviewsTable` | Paginated browser with search + filters |
