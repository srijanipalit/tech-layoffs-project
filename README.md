# Technology Sector Workforce Retrenchment, 2020–2025

An interactive Streamlit dashboard analysing **2,412 corporate layoff events** across **49 countries** from March 2020 to December 2025, built for the Data Visualisation course at CMI.

**Live Dashboard:** [<your-streamlit-url>](https://<your-streamlit-url>) *(paste your updated Streamlit URL here)*

---

## Dashboard Pages

| Page | Contents |
|---|---|
| Overview | Headline KPIs, monthly timeline (`T1`) with macro phases and key-date markers, centred annual summary table (`T2`), and clickable industry treemap (`T3`) with a live sector close-up card |
| EDA | Plain-language terms guide plus interactive charts across Univariate (`U1–U4`), Bivariate (`B1–B4`), and Multivariate (`M1–M4`) tabs, each with a "How to read this chart" card and filter-aware takeaways |
| Research Questions | Three interactive question cards (`RQ1` maturity vs cut size, `RQ2` funding raised & within-stage correlation, `RQ3` continent peak-scaled timing) with step-by-step charts, evidence trails, and Next/Previous navigation |
| Global View | Interactive world bubble map (`G1`) grouped by top 8 industries, Top 10 countries bar chart (`G2`), and Country Deep-Dive (`G3`) with donut breakdown and top company rankings |
| Company Profiles | Company search with per-round displacement, % cut, headcount before/after, industry average comparison, formatted event history table, and default multi-metric leaderboards |

*Global sidebar filters (year range, industries, funding stages) apply across **EDA**, **Research Questions**, and **Global View**, and the dashboard automatically adapts between **Midnight** (dark) and **Daylight** (light) themes via Streamlit's Light/Dark setting.*

---

## Tech Stack

- **Python 3**
- **Streamlit** — multi-page dashboard UI, interactive chart selections, and Light/Dark theme sync
- **Plotly** — interactive charts, treemap, parallel coordinates, and geographic bubble map
- **pandas / numpy / scipy** — data cleaning, aggregation, and statistical testing

---

## Running Locally

1. Clone the repository:

       git clone https://github.com/srijanipalit/tech-layoffs-project.git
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

`tech_layoffs_til_2025.csv` — sourced from Kaggle (compiled from `layoffs.fyi` and `peerlist.io/layoffs-tracker`). Covers March 2020 to December 2025 with fields for company, headquarters location (`latitude`/`longitude`), country, continent, industry, funding stage, capital raised (`$M`), headcount before/after layoffs, and number and percentage of employees laid off.

---

*Data Visualisation, Semester 1 · Srijani Palit*
