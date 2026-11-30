# CLAUDE.md — Project Instructions
# Tech Layoffs 2020–2025: Visualisation & Analysis Project
# Author: Srijani Palit

---

## 1. WHO I AM AND MY BACKGROUND

I am a student doing a Data Visualisation course. I know basic Python syntax but nothing advanced. I have never used Streamlit, deployed any app, done machine learning, or used Shiny. When you help me, always:
- Write full, complete, copy-paste-ready code
- Explain what every new concept means in plain English before using it
- Tell me exactly what commands to run in the terminal, step by step
- Tell me exactly which files to create, where to put them, and what to name them
- Never assume I know what a library, framework, or tool does — always explain it

---

## 2. PROJECT CONTEXT

This is a two-component academic Data Visualisation project.

**Component 1 (SUBMITTED):** A LaTeX project proposal (PDF) covering:
- Abstract, Introduction & Problem Statement, Data Description, EDA, Results, Conclusion, Future Approach
- 12 static matplotlib/seaborn visualisation plots
- Three research questions analysed empirically

**Component 2 (IN PROGRESS):** A Streamlit dashboard — interactive, deployable version of the proposal analysis.

---

## 3. THE DATASET

**File:** `tech_layoffs_til_2025.csv`

**What it contains:** 2,412 rows, one row per corporate layoff event in the technology sector, March 2020 – early 2025.

**Columns:**
- `Company` — company name
- `Location_HQ` — city of headquarters
- `Country`, `Continent` — geography
- `Laid_Off` — absolute number of employees laid off (missing in ~15% of rows)
- `Date_layoffs` — date of announcement
- `Percentage` — % of total workforce laid off (missing in ~19% of rows)
- `Company_Size_before_Layoffs`, `Company_Size_after_layoffs` — headcount (missing ~27% and ~23%)
- `Industry` — sector vertical
- `Stage` — funding stage (Seed, Series A–F, Private Equity, Post-IPO, Unknown)
- `Money_Raised_in__mil` — total historical funding raised in USD millions (missing ~15%)
- `Year`, `latitude`, `longitude` — derived/location fields

**Missing value rule:** Exclude rows with missing values only for the specific columns needed in each analysis. Do not drop rows globally.

**Data quality note:** Some `Industry` values are malformed (e.g. "ai.made in india.for the world"). Filter these out by keeping only industries appearing 3+ times. Remove rows where `Stage == 'Unknown'` from any stage-related analysis.

---

## 4. THE CURRENT STREAMLIT DASHBOARD (app.py)

**IMPORTANT — read this before touching anything:**
This is the first version of the dashboard, built as a starting point. It is NOT a blueprint to follow or preserve. I will ask you to change, replace, redesign, or remove parts of it freely. Your job is to understand the current structure thoroughly so that when I say "change the company explorer page" or "fix the chart in the bivariate tab" you know exactly where that lives in the code and what surrounds it, and you can make surgical edits without breaking everything else.

When I ask for a change, always:
1. Read the relevant section of app.py first to understand what is currently there
2. Tell me what you are replacing and why, before writing new code
3. Write only what changes — do not rewrite the entire file unless I explicitly ask for a full rewrite
4. Tell me exactly where to paste or what to replace (e.g. "replace the page_overview() function" or "add this block after the B2 chart section")

The dashboard is a single file: `app.py`. Run it locally with these two terminal commands (run them in order):

    source venv/bin/activate
    streamlit run app.py

**Tech stack:** Python, Streamlit, Plotly (px + go), pandas, numpy, scipy

**Current structure — 5 pages via sidebar navigation (subject to change):**

### Page 1: Overview
- 5 KPI metric cards (total events, workers displaced, peak year, quietest year, countries)
- Interactive monthly bar chart with 4 shaded macroeconomic phases:
  - COVID Shock (2020), ZIRP Calm (2021), Rate-Hike Reckoning (2022–23), AI Restructuring (2024–25)
- Annual summary table
- Industry treemap (box size = total displaced)

### Page 2: Data Analysis
Three tabs — Univariate, Bivariate, Multivariate — containing all 12 proposal EDA plots:
- **Univariate:** U1 (layoff size distribution linear+log), U2 (% cut histogram with severity bands), U3 (events by funding stage), U4 (top industries slider)
- **Bivariate:** B1 (timeline by industry), B2 (stage vs % boxplot), B3 (funds vs laid off log-log scatter with OLS), B4 (company size before/after grouped bars)
- **Multivariate:** M1 (industry × year heatmap), M2 (4D bubble chart), M3 (parallel coordinates — 5 axes, colour = % cut), statistical summary table

### Page 3: Research Insights
Three sub-views selectable by radio button:
- **RQ1:** Does maturity insulate firms? (stage gradient bar + violin + absolute paradox bar + written conclusion)
- **RQ2:** Does capital cushion firms? (scatter + quartile bar + live Pearson r + conclusion)
- **RQ3:** Are shockwaves synchronous? (continental stacked area + country comparison lines + industry timing + USA metric + conclusion)

### Page 4: Global View
- Interactive scatter_geo world map (bubble = event, size = displaced, colour = industry)
- Year range slider to filter map
- Top 10 countries bar chart
- **Country Deep-Dive tab:** Dropdown of top 35 countries → shows KPIs, annual trend bar, industry pie, top companies bar chart, funding stage bar

### Page 5: Company Explorer
- Text search box → fuzzy match on company name
- When selected: 5 KPI cards, employees-per-round bar chart, % cut per round bar chart, headcount before/after grouped bar, % vs industry avg comparison bar, absolute vs industry avg comparison bar, peers bar chart, full raw event table
- Default state (no search): leaderboard tabs (Most Displaced, Highest % Cut, Most Rounds) all as bar charts

**Helper functions in the code:**
- `load_data()` — loads CSV, parses dates, renames columns, cached with @st.cache_data
- `clean_stage(df)` — removes Unknown/NaN stage rows
- `clean_industry(df)` — keeps only industries with 3+ events
- `apply_filters(df)` — applies sidebar year/industry/stage filters
- `insight(text)` — renders a blue left-border callout box
- `conclusion(text)` — renders a green left-border callout box

**CSS:** Google Fonts Inter injected via st.markdown. Dark navy sidebar. Styled KPI cards. Blue insight boxes, green conclusion boxes.

**requirements.txt contains:** streamlit, pandas, plotly, numpy, scipy

---

## 5. WHAT I WANT TO ADD IN THE FUTURE

### 5A. Visualisation Enhancements
I want Claude to give me creative, visually impressive ideas and write full code for:
- **Animated choropleth map** — world map coloured by layoffs per country, animated year by year using Plotly `animation_frame`
- **Bar chart race** — top 10 companies by cumulative displaced, animating month by month
- **Ridgeline plot** — layoff distribution by year stacked as overlapping density curves (shows distribution shift 2020→2025)
- **Sankey/flow diagram** — flow from Country → Industry → Funding Stage → Severity tier
- **Radar chart** — comparing multiple companies on 5 dimensions simultaneously
- **Sunburst chart** — Continent → Country → Industry hierarchy with size = displaced
- Any other creative visualisations that would impress in a visualisation course

### 5B. Machine Learning Models I Want to Explore

I know nothing about ML. Claude must explain each model in plain English and write all the code.

**Classification:**
- Predict whether a layoff event will be "severe" (>25% workforce cut) using: Stage, Money_Raised, Industry, Year, company size
- Models to try: Logistic Regression, Random Forest, XGBoost
- Output: accuracy, ROC curve, feature importance chart
- Dashboard integration: a form where user enters company details → model predicts probability of severe cut

**Regression:**
- Predict total employees laid off given: Stage, Money_Raised, Industry, Year, Percentage
- Models: Linear Regression, Random Forest Regressor
- Output: RMSE, R², predicted vs actual scatter plot
- Dashboard integration: slider inputs → model outputs predicted headcount

**Clustering:**
- Group companies by layoff behaviour patterns using: Percentage, Laid_Off, Money_Raised, Stage (encoded numerically)
- Algorithm: K-Means (try k=3 to 6, use elbow method) + maybe UMAP for 2D visualisation of clusters
- Output: cluster scatter plot coloured by cluster, cluster profile summary table
- Dashboard integration: scatter plot showing which cluster each company falls into

**Survival Analysis:**
- Model "time to layoff" from company founding/last funding round to layoff date
- By funding stage — does earlier-stage mean faster time to layoff?
- Use Kaplan-Meier curves (lifelines library)
- Dashboard integration: interactive survival curve chart with stage selector

**Anomaly Detection:**
- Isolation Forest to flag companies that raised a lot of capital but cut a very high % of workforce (outliers)
- Output: scatter plot with outliers highlighted and labelled
- Dashboard integration: table of flagged anomalies with explanation

**Time Series Forecasting:**
- Forecast monthly layoff totals for 2025–2026
- Use: Prophet (Facebook) or ARIMA
- Output: forecast line with confidence interval band
- Dashboard integration: extend the Overview timeline chart into the future with a dashed forecast line

**How ML models sync to the dashboard:**
1. Train models in a separate script (`train_models.py`) and save them as `.pkl` files using `joblib`
2. Load `.pkl` files in `app.py` using `joblib.load()`
3. Use Streamlit widgets (sliders, dropdowns) to let users input values
4. Pass inputs to the loaded model and display prediction
5. Claude will write all of this — I will not write any ML code myself

### 5C. Additional Dashboard Features
- **Download button** — export current filtered data as CSV
- **Statistical test results** — show p-values and confidence intervals on relevant charts
- **Comparison mode** — select 2 industries side by side for direct comparison
- **Trend indicator** — show whether each metric is increasing or decreasing vs prior year
- **Search across the whole dataset** — a global search that finds any company, country, or industry

---

## 6. DEPLOYMENT

I do not know how to deploy anything. Claude must give me full step-by-step instructions for:

**Streamlit Community Cloud (free, simplest):**
- I need to create a GitHub account, create a repository, upload files, connect to share.streamlit.io
- My requirements.txt is already set up
- The CSV file is large (~several MB) — if it exceeds GitHub limits, Claude should tell me what to do

**If Streamlit Cloud doesn't work or I need something more robust:**
- Explain Render, Railway, or Hugging Face Spaces as alternatives
- Write all config files needed (Procfile, etc.)
- Tell me step by step what to click

**I do not want to use Shiny.** I want to stay in Python + Streamlit.

---

## 7. PROJECT FILE STRUCTURE

```
Version 1/
├── app.py                        ← main Streamlit dashboard (DO NOT DELETE)
├── requirements.txt              ← package list for deployment
├── tech_layoffs_til_2025.csv     ← original dataset (DO NOT CLEAN THIS FILE)
├── Cleaned_tech_layoffs.csv      ← cleaned version (exists, can use)
├── layoffs_location_with_coordinates.csv  ← has lat/lon (can use for maps)
├── VISU_Component1.pdf           ← SUBMITTED Component 1 proposal (use this as the reference)
├── plots/                        ← 12 static PNG plots from proposal
│   ├── U1_layoff_distribution.png
│   ├── U2_percentage_distribution.png
│   ├── U3_funding_stage.png
│   ├── U4_industry_breakdown.png
│   ├── B1_layoffs_timeline.png
│   ├── B2_stage_vs_percentage.png
│   ├── B3_funds_vs_laidoff.png
│   ├── B4_size_before_after.png
│   ├── M1_heatmap_industry_year.png
│   ├── M2_bubble_chart.png
│   ├── M3_parallel_coords.png
│   └── M4_geographic.png
└── venv/                         ← Python virtual environment (do not upload to GitHub)
```

---

## 8. KEY EMPIRICAL FINDINGS (for context)

- **Total displaced:** 746,809 workers across 2,412 events
- **Peak year:** 2025 (200,445 displaced) — not 2022/23 as expected, confirming AI restructuring is new driver
- **Quietest year:** 2021 (6,790 displaced) — ZIRP suppression confirmed empirically
- **USA dominance:** 72.6% of all documented displacement
- **Stage gradient:** Seed median % cut = 100%; Post-IPO = 10% — monotonic, confirms maturity = protection against % intensity
- **Capital paradox:** Log-log correlation funding vs laid off r = 0.28 — positive but weak; capital does NOT protect
- **Synchrony:** All continents accelerate 2022–23 simultaneously → global macro driver (Fed rate hikes), not local

---

## 9. WHAT CLAUDE SHOULD ALWAYS DO

1. Write **complete, working, copy-paste-ready Python code** — never partial snippets unless explicitly asked
2. Tell me **exactly which file to put code in** and **where in the file** (e.g. "add this after line X" or "replace the page_overview() function")
3. When adding ML models: write both the **training script** (separate file) and the **dashboard integration code** (addition to app.py)
4. When I say "add this to the dashboard" — give me the exact function/block to add to app.py and tell me where it goes in the navigation
5. Explain all new concepts, libraries, or tools before using them
6. If something requires terminal commands, write them out exactly as I should type them
7. When deploying: give me a full step-by-step walkthrough with screenshots described in text
8. Never tell me to "refer to documentation" — either explain it yourself or write the code for it
