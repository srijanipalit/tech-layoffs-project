# Tech Layoffs 2020–2025: Visual Analysis Dashboard

An interactive Streamlit dashboard analysing corporate layoff events across the global technology sector from March 2020 to early 2025. Built as the interactive component of an academic Data Visualisation project.

---

## About

This project visualises **2,412 layoff events** affecting **746,809 workers** across the technology industry over five years, covering four distinct macroeconomic phases:

- **COVID Shock** (2020) — pandemic-driven uncertainty
- **ZIRP Calm** (2021) — zero-interest-rate suppression of layoffs
- **Rate-Hike Reckoning** (2022–23) — Federal Reserve tightening triggers mass corrections
- **AI Restructuring** (2024–25) — automation-driven workforce realignment

### Research Questions
1. Does funding stage (maturity) insulate firms from severe workforce cuts?
2. Does the amount of capital raised protect companies from large-scale layoffs?
3. Are layoff shockwaves geographically synchronous, or do regional patterns diverge?

---

## Dashboard Pages

| Page | Contents |
|---|---|
| Overview | KPI cards, monthly timeline with phase annotations, industry treemap |
| Data Analysis | Univariate, bivariate, and multivariate interactive charts (12 total) |
| Research Insights | Charts and conclusions for each of the 3 research questions |
| Global View | Interactive world map, country deep-dive with dropdown |
| Company Explorer | Per-company KPIs, charts, industry comparison, and peer leaderboard |

---

## Tech Stack

- **Python 3.x**
- **Streamlit** — dashboard framework
- **Plotly** — interactive charts
- **pandas / numpy / scipy** — data processing and statistics

---

## Running Locally

1. Clone the repository:

       git clone https://github.com/YOUR_USERNAME/tech-layoffs-project.git
       cd tech-layoffs-project

2. Create and activate a virtual environment:

       python3 -m venv venv
       source venv/bin/activate

3. Install dependencies:

       pip install -r requirements.txt

4. Run the dashboard:

       streamlit run app.py

5. Open your browser at `http://localhost:8501`

---

## Dataset

`tech_layoffs_til_2025.csv` — sourced from public layoff tracking data. Contains one row per layoff event with columns for company, location, industry, funding stage, capital raised, workforce size before and after, and number and percentage of employees cut.

---

## Project Structure

    tech-layoffs-project/
    ├── app.py                                   ← Streamlit dashboard
    ├── requirements.txt                         ← Python dependencies
    ├── tech_layoffs_til_2025.csv                ← Main dataset
    ├── layoffs_location_with_coordinates.csv    ← Dataset with lat/lon for maps
    ├── VISU_Component1.pdf                      ← Submitted project proposal
    ├── plots/                                   ← 12 static EDA plots (PNG)
    └── README.md

---

*Academic project — Data Visualisation, Semester 1*
