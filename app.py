# ==============================================================================
# Tech Layoffs Dashboard 2020–2025  |  Srijani Palit
# Complete rewrite — professional redesign
# ==============================================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from scipy import stats

# ── Page config (must be the very first Streamlit call) ────────────────────────
st.set_page_config(
    page_title="Tech Layoffs 2020–2025",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════════════════════════════
# THEME — fonts, colours, chart template and animations (all in one place)
# Follows Streamlit's own Light/Dark setting (Settings menu, top-right ⋮)
# ══════════════════════════════════════════════════════════════════════════════
import plotly.io as pio
from string import Template

# Which mode is the page in? The hidden "theme_sync" box (filled in by the
# small script further down) is the most up-to-date answer; on the very first
# load it is empty, so we ask Streamlit instead.
_mode = st.session_state.get("theme_sync") or getattr(st.context.theme, "type", None) or "dark"
THEME_NAME = "midnight" if _mode == "dark" else "daylight"

THEMES = {
    "midnight": dict(
        base="dark",
        head_font="Sora", body_font="DM Sans",
        bg="#0B1220", surface="#121B2E", surface2="#1A2540",
        text="#E7ECF5", muted="#8E9BB5", line="#26324D",
        sidebar="#080E1A", sidebar_text="#C9D2E3",
        accent="#FF7A59", accent2="#5EC8D8",
        accent_soft="rgba(255,122,89,0.14)",
        glow="rgba(255,122,89,0.10)",
        colorway=["#FF7A59", "#5EC8D8", "#F5C451", "#9B8CFF",
                  "#5FD3A0", "#F28CB1", "#7FA7FF", "#C9A27E"],
        seq=["#3A3F66", "#6B4A73", "#A04E66", "#E8684F", "#FFB38A"],
        bands=["#3B6E8F", "#C9A64A", "#E8804F", "#E0525E"],
    ),
    "daylight": dict(
        base="light",
        head_font="Manrope", body_font="Inter",
        bg="#F4F6F9", surface="#FFFFFF", surface2="#EDF1F6",
        text="#14213D", muted="#5C6B84", line="#E1E6EE",
        sidebar="#14213D", sidebar_text="#D6DDEA",
        accent="#0E7C86", accent2="#E4572E",
        accent_soft="rgba(14,124,134,0.12)",
        glow="rgba(14,124,134,0.08)",
        colorway=["#0E7C86", "#E4572E", "#F2A541", "#3D5A80",
                  "#7DB9B6", "#B5838D", "#6D597A", "#90A955"],
        seq=["#BFE0E0", "#8CC7C7", "#3FA3A8", "#0E7C86", "#08454B"],
        bands=["#CFE6E8", "#F7E3A6", "#F5B98A", "#EE9188"],
    ),
}
P = THEMES[THEME_NAME]

# Short names used by the charts further down the file
ACCENT  = P["accent"]      # main bar / line colour
ACCENT2 = P["accent2"]     # second series (e.g. "After" bars)
SEQ     = P["seq"]         # light-to-strong scale for "more = darker" charts
COL     = P["colorway"]    # one colour per category (industry, stage, ...)
BANDS   = P["bands"]       # the four severity bands in the U2 histogram

# ── 1. Page CSS: fonts, colours, cards, hover effects, fade-in animation ─────
CSS = Template("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;700;800&family=Inter:wght@400;500;600;700&display=swap');

:root {
  --bg: $bg; --surface: $surface; --surface2: $surface2;
  --text: $text; --muted: $muted; --line: $line;
  --accent: $accent; --accent2: $accent2; --accent-soft: $accent_soft;
  --head: '$head_font', system-ui, sans-serif;
  --body: '$body_font', system-ui, sans-serif;
  --ease: cubic-bezier(.2, .7, .2, 1);
}

/* Fonts everywhere (but leave Streamlit's small icons alone) */
.stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button,
.stApp span:not([data-testid="stIconMaterial"]), .stApp div[data-testid="stCaptionContainer"],
[data-testid="stMetric"] div { font-family: var(--body) !important; }
h1, h2, h3, h4 { font-family: var(--head) !important; color: var(--text) !important;
                 letter-spacing: -0.02em; }
h1 { font-weight: 700 !important; }
h2, h3, h4 { font-weight: 600 !important; }

/* Background with a soft glow in the top-right corner */
.stApp { background: radial-gradient(1100px 520px at 85% -10%, $glow, transparent 70%), var(--bg); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem !important; padding-bottom: 3rem !important; }
hr { border-color: var(--line) !important; }

/* ── Fade-and-rise animation as each block appears ── */
@keyframes riseIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: none; }
}
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > div {
  animation: riseIn .7s var(--ease) both;
}
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > div:nth-child(2) { animation-delay: .05s; }
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > div:nth-child(3) { animation-delay: .10s; }
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > div:nth-child(4) { animation-delay: .15s; }
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > div:nth-child(5) { animation-delay: .20s; }
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > div:nth-child(6) { animation-delay: .25s; }
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > div:nth-child(n+7) { animation-delay: .30s; }

/* ── KPI cards: lift and glow on hover ── */
div[data-testid="stMetric"] {
  background: var(--surface); border: 1px solid var(--line); border-radius: 14px;
  padding: 1.1rem 1.3rem;
  transition: transform .25s var(--ease), box-shadow .25s var(--ease), border-color .25s;
}
div[data-testid="stMetric"]:hover {
  transform: translateY(-4px); border-color: var(--accent);
  box-shadow: 0 12px 28px -12px var(--accent);
}
div[data-testid="stMetricLabel"] * {
  font-size: 0.72rem !important; font-weight: 600 !important; text-transform: uppercase;
  letter-spacing: 0.08em; color: var(--muted) !important;
}
div[data-testid="stMetricValue"] {
  font-family: var(--head) !important; font-size: 1.9rem !important;
  font-weight: 700 !important; color: var(--text) !important;
}

/* ── Chart cards ── */
[data-testid="stPlotlyChart"] {
  background: var(--surface); border: 1px solid var(--line); border-radius: 14px;
  padding: 8px 10px; transition: border-color .3s, box-shadow .3s;
}
[data-testid="stPlotlyChart"]:hover { border-color: var(--accent); box-shadow: 0 10px 30px -18px var(--accent); }
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; border: 1px solid var(--line); }

/* ── Insight and conclusion callouts ── */
.insight-box, .conclusion-box {
  background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--accent2);
  padding: 14px 18px; border-radius: 0 12px 12px 0; margin: 12px 0 20px 0;
  font-family: var(--body); font-size: 0.9rem; line-height: 1.7; color: var(--text);
  transition: transform .25s var(--ease), border-color .25s;
}
.conclusion-box { border-left-color: var(--accent); background: var(--accent-soft); }
.insight-box:hover, .conclusion-box:hover { transform: translateX(4px); }

/* ── Tabs: coloured underline that slides ── */
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] {
  font-weight: 600; font-size: 0.9rem; padding: 8px 14px; border-radius: 8px 8px 0 0;
  color: var(--muted); transition: color .2s, background .2s;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--text); background: var(--accent-soft); }
.stTabs [aria-selected="true"] { color: var(--accent) !important; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--accent) !important; height: 3px; }

/* ── Sidebar: dark panel, navigation as pill buttons ── */
section[data-testid="stSidebar"] { background: $sidebar !important; border-right: 1px solid var(--line); }
section[data-testid="stSidebar"] * { color: $sidebar_text !important; }
section[data-testid="stSidebar"] h2 { font-family: var(--head) !important; color: #FFFFFF !important; }
section[data-testid="stSidebar"] [role="radiogroup"] { gap: 4px; }
section[data-testid="stSidebar"] [role="radiogroup"] label {
  width: 100%; padding: 8px 12px; border-radius: 10px; cursor: pointer;
  transition: background .2s, transform .2s var(--ease);
}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background: rgba(255,255,255,0.06); transform: translateX(4px);
}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background: var(--accent-soft); box-shadow: inset 3px 0 0 var(--accent);
}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {
  color: #FFFFFF !important; font-weight: 600;
}

/* Anyone who has asked their computer for less motion gets none */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
</style>
""").substitute(P)
st.markdown(CSS, unsafe_allow_html=True)

# ── Theme switch watcher ─────────────────────────────────────────────────────
# Streamlit doesn't rerun your code when you flip Light/Dark in the ⋮ menu.
# This hidden text box + small script fix that: the script checks twice a
# second whether the page background is dark or light, and if that no longer
# matches the theme Python picked, it types "dark" or "light" into the hidden
# box. Changing a widget always makes Streamlit rerun, and the line near the
# top of the theme block reads the box to pick Midnight or Daylight.
st.markdown("<style>.st-key-theme_sync{display:none !important}</style>", unsafe_allow_html=True)
st.text_input("theme sync", key="theme_sync", label_visibility="collapsed")
st.html(f"""
<script>
(function () {{
  const expected = "{P['base']}";
  if (window.__themeWatch) clearInterval(window.__themeWatch);
  let lastSent = 0;
  window.__themeWatch = setInterval(function () {{
    const doc = window.parent.document;
    const rgb = getComputedStyle(doc.body).backgroundColor.match(/[0-9]+/g).map(Number);
    const mode = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) < 128 ? "dark" : "light";
    if (mode === expected || Date.now() - lastSent < 1500) return;
    const box = doc.querySelector(".st-key-theme_sync input");
    if (!box) return;
    lastSent = Date.now();
    // Type the new mode into the hidden box the way a person would, then press Enter
    const setValue = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
    setValue.call(box, mode);
    box.dispatchEvent(new Event("input", {{ bubbles: true }}));
    box.dispatchEvent(new KeyboardEvent("keydown", {{ key: "Enter", code: "Enter", keyCode: 13, which: 13, bubbles: true }}));
  }}, 400);
}})();
</script>
""", unsafe_allow_javascript=True)

# ── 2. Plotly chart template so every chart matches the page ─────────────────
pio.templates["layoffs"] = go.layout.Template(layout=dict(
    font=dict(family=P["body_font"], color=P["text"], size=12),
    title=dict(font=dict(family=P["head_font"], size=16)),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    colorway=COL,
    colorscale=dict(sequential=SEQ),
    xaxis=dict(gridcolor=P["line"], linecolor=P["line"], zerolinecolor=P["line"],
               tickfont=dict(color=P["muted"]), title=dict(font=dict(color=P["muted"]))),
    yaxis=dict(gridcolor=P["line"], linecolor=P["line"], zerolinecolor=P["line"],
               tickfont=dict(color=P["muted"]), title=dict(font=dict(color=P["muted"]))),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=P["muted"])),
    hoverlabel=dict(bgcolor=P["surface2"], bordercolor=P["accent"],
                    font=dict(family=P["body_font"], color=P["text"], size=13)),
    geo=dict(bgcolor="rgba(0,0,0,0)", landcolor=P["surface2"], showocean=True,
             oceancolor=P["bg"], lakecolor=P["bg"], countrycolor=P["line"],
             coastlinecolor=P["line"]),
    # Smoothly animate bars/points to their new size when a slider or filter changes
    transition=dict(duration=600, easing="cubic-in-out"),
))
T = ("plotly_dark" if P["base"] == "dark" else "plotly_white") + "+layoffs"
pio.templates.default = T

# ── 3. Make every st.plotly_chart use the theme automatically ────────────────
_original_plotly_chart = st.plotly_chart

def _themed_plotly_chart(fig, *args, **kwargs):
    fig.update_layout(template=T)
    kwargs.setdefault("theme", None)                 # use OUR template, not Streamlit's
    kwargs.setdefault("config", {"displaylogo": False})
    return _original_plotly_chart(fig, *args, **kwargs)

st.plotly_chart = _themed_plotly_chart


# ══════════════════════════════════════════════════════════════════════════════
# DATA LOADING AND CLEANING
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_data
def load_data():
    df = pd.read_csv("tech_layoffs_til_2025.csv")
    df["Date_layoffs"] = pd.to_datetime(df["Date_layoffs"], errors="coerce")
    df["Year"]         = df["Date_layoffs"].dt.year
    df["YearMonth"]    = df["Date_layoffs"].dt.to_period("M").astype(str)
    df.rename(columns={
        "Company_Size_before_Layoffs": "Size_Before",
        "Company_Size_after_layoffs":  "Size_After",
        "Money_Raised_in__mil":        "Money_Raised",
    }, inplace=True)
    return df

df_full = load_data()

# Remove 'Unknown' stage rows for all stage-related charts
def clean_stage(df):
    return df[~df["Stage"].isin(["Unknown","unknown","None","nan"])].dropna(subset=["Stage"])

# Keep industries appearing at least 3 times (removes malformed entries)
@st.cache_data
def get_valid_industries(df):
    counts = df["Industry"].value_counts()
    return counts[counts >= 3].index.tolist()

valid_industries = get_valid_industries(df_full)

def clean_industry(df):
    return df[df["Industry"].isin(valid_industries)].dropna(subset=["Industry"])

# ── Helper: render styled callout boxes ───────────────────────────────────────
def _filter_note(live):
    """A small italic note under a written explanation when the sidebar filters
    are switched on, because the text was written for the full dataset."""
    filters_on = (tuple(year_range) != (2020, 2025)) or bool(sel_ind) or bool(sel_stages)
    page_uses_filters = page in ("Data Analysis", "Research Insights", "Global View")
    if live or not (filters_on and page_uses_filters):
        return ""
    return ('<div style="margin-top:8px;font-size:0.8rem;font-style:italic;opacity:0.75">'
            'This explanation describes the full dataset. Your sidebar filters are on, '
            'so the chart above may show a different pattern.</div>')

def insight(text, live=False):
    # live=True means the text is worked out from the filtered data, so no note is needed
    st.markdown(f'<div class="insight-box">{text}{_filter_note(live)}</div>', unsafe_allow_html=True)

def conclusion(text, live=False):
    st.markdown(f'<div class="conclusion-box"><strong>Conclusion:</strong> {text}{_filter_note(live)}</div>',
                unsafe_allow_html=True)

def company_totals(data):
    """One row per company: total displaced, layoff rounds, avg % cut, main industry."""
    main_ind = (data.dropna(subset=["Industry"])
                .groupby("Company")["Industry"]
                .agg(lambda s: s.value_counts().index[0]))
    out = data.groupby("Company").agg(
        Total_Displaced=("Laid_Off", "sum"),
        Rounds=("Company", "size"),
        Avg_Pct=("Percentage", "mean"),
    )
    out["Industry"] = main_ind
    out["Industry"] = out["Industry"].fillna("Unknown")
    return out.reset_index()


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
st.sidebar.markdown("## Tech Layoffs\n*2020 – 2025*")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Data Analysis", "Research Insights", "Global View", "Company Explorer"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Global Filters**")
st.sidebar.caption("Applied to Data Analysis, Research Insights, and Global View.")

year_range = st.sidebar.slider("Year range", 2020, 2025, (2020, 2025))

all_ind    = sorted(valid_industries)
sel_ind    = st.sidebar.multiselect("Industries (blank = all)", all_ind, default=[])

clean_st   = clean_stage(df_full)
all_stages = sorted(clean_st["Stage"].unique().tolist())
sel_stages = st.sidebar.multiselect("Funding stages (blank = all)", all_stages, default=[])


def apply_filters(df):
    d = df[df["Year"].between(year_range[0], year_range[1])]
    if sel_ind:    d = d[d["Industry"].isin(sel_ind)]
    if sel_stages: d = d[d["Stage"].isin(sel_stages)]
    return d

df = apply_filters(df_full)

st.sidebar.markdown(f"\nShowing **{len(df):,}** of {len(df_full):,} events")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_overview():
    st.title("Technology Sector Workforce Retrenchment, 2020–2025")
    st.markdown(
        f"A data-driven analysis of **{len(df_full):,} corporate layoff events** across {df_full['Country'].nunique()} countries, "
        f"{len(valid_industries)} industries, and all stages of the venture-capital life cycle."
    )
    st.markdown("---")

    # KPI cards
    base  = df_full.dropna(subset=["Laid_Off"])
    yr    = base.groupby("Year")["Laid_Off"].sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Events",        f"{len(df_full):,}")
    c2.metric("Workers Displaced",   f"{int(base['Laid_Off'].sum()):,}")
    c3.metric("Peak Year",           str(int(yr.idxmax())), f"{int(yr.max()):,} displaced",
              delta_color="off", delta_arrow="off")
    c4.metric("Quietest Year",       str(int(yr.idxmin())), f"{int(yr.min()):,} displaced",
              delta_color="off", delta_arrow="off")
    c5.metric("Countries Affected",  f"{df_full['Country'].nunique()}")

    st.markdown("---")

    # --- Monthly timeline ---
    st.markdown("### Monthly Displacement — 2020 to 2025")
    st.caption(
        "Each bar = total employees displaced in that calendar month. "
        "Shaded regions mark the four macroeconomic phases."
    )

    monthly = (
        base.groupby("YearMonth")
        .agg(Total=("Laid_Off","sum"), Events=("Company","count"))
        .reset_index().sort_values("YearMonth")
    )

    fig = go.Figure()
    for start, end, color, label in [
        ("2020-03","2020-12","rgba(239,68,68,0.10)",   "COVID Shock"),
        ("2021-01","2022-01","rgba(34,197,94,0.10)",   "ZIRP Calm"),
        ("2022-02","2023-12","rgba(249,115,22,0.15)",  "Rate-Hike Reckoning"),
        ("2024-01","2025-12","rgba(139,92,246,0.10)",  "AI Restructuring"),
    ]:
        fig.add_vrect(x0=start, x1=end, fillcolor=color, line_width=0,
                      annotation_text=label, annotation_position="top left",
                      annotation_font_size=11, annotation_font_color=P["muted"])
    fig.add_trace(go.Bar(
        x=monthly["YearMonth"], y=monthly["Total"],
        marker_color=ACCENT,
        hovertemplate="<b>%{x}</b><br>Displaced: %{y:,}<extra></extra>"
    ))
    fig.update_layout(template=T, height=420, xaxis_title=None,
                      yaxis_title="Employees Displaced",
                      hovermode="x unified", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    insight(
        "<b>What this chart shows:</b> There are four structurally distinct periods. "
        "The 2021 column is remarkably sparse — near-zero interest rates (ZIRP) suppressed restructuring entirely. "
        "The 2022–2023 surge is the sharpest acceleration in the dataset, coinciding with the Federal Reserve's rate-hiking cycle (525 bps). "
        "The 2024–2025 continuation — despite recovering equity markets — signals that AI-driven role substitution "
        "has become a structural, not cyclical, force."
    )

    # --- Annual summary table ---
    st.markdown("### Annual Summary")
    ann = (
        df_full.dropna(subset=["Laid_Off"])
        .groupby("Year")
        .agg(Events=("Company","count"), Displaced=("Laid_Off","sum"),
             Avg_Per_Event=("Laid_Off","mean"))
        .reset_index()
    )
    ann["Displaced"]     = ann["Displaced"].apply(lambda x: f"{x:,.0f}")
    ann["Avg_Per_Event"] = ann["Avg_Per_Event"].apply(lambda x: f"{x:.0f}")
    ann.columns          = ["Year","Events","Total Displaced","Avg per Event"]
    st.dataframe(ann, use_container_width=True, hide_index=True)

    # --- Industry treemap ---
    st.markdown("---")
    st.markdown("### Industry Overview — Proportional Treemap")
    st.caption("Box size = total employees displaced. Hover any box for exact figures.")
    d_tree  = clean_industry(df_full.dropna(subset=["Laid_Off"]))
    ind_sum = d_tree.groupby("Industry")["Laid_Off"].sum().reset_index()
    ind_sum.columns = ["Industry","Total"]
    fig = px.treemap(ind_sum, path=["Industry"], values="Total",
                     color="Total", color_continuous_scale=SEQ,
                     template=T)
    fig.update_traces(textinfo="label+value", textfont_size=12)
    fig.update_traces(root_color="rgba(0,0,0,0)", marker_line_color=P["surface"], marker_line_width=2,
                      pathbar_visible=False, marker_pad=dict(t=0, l=0, r=0, b=0))
    fig.update_layout(height=460, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — DATA ANALYSIS (all 12 proposal plots, interactive)
# ══════════════════════════════════════════════════════════════════════════════
def page_analysis():
    st.title("Exploratory Data Analysis")
    st.markdown(f"Showing **{len(df):,}** events based on sidebar filters.")
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["Univariate", "Bivariate", "Multivariate"])

    # ══ UNIVARIATE ════════════════════════════════════════════════════════════
    with tab1:
        st.markdown("#### Univariate Analysis")
        st.caption(
            "Each chart examines a single variable — shape, central tendency, spread, "
            "skew, and anomalies — before any relationships are introduced."
        )

        # U1 — Layoff size distribution (log scale FIXED)
        st.markdown("**U1 — Layoff Event Size Distribution**")
        col1, col2 = st.columns(2)
        d_u1 = df.dropna(subset=["Laid_Off"])
        d_u1 = d_u1[d_u1["Laid_Off"] > 0]

        with col1:
            st.caption("Linear scale")
            fig = px.histogram(d_u1, x="Laid_Off", nbins=60, template=T,
                               color_discrete_sequence=[ACCENT],
                               labels={"Laid_Off":"Employees Laid Off"})
            fig.update_layout(height=280, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # FIX: transform to log10 first, then histogram, then relabel axes
            st.caption("Log\u2081\u2080 scale — reveals true distribution shape")
            d_log = d_u1.copy()
            d_log["log10_LaidOff"] = np.log10(d_log["Laid_Off"])
            fig = px.histogram(d_log, x="log10_LaidOff", nbins=50, template=T,
                               color_discrete_sequence=[ACCENT2],
                               labels={"log10_LaidOff":"Employees Laid Off"})
            fig.update_xaxes(
                tickvals=[1, 2, 3, 4, 5],
                ticktext=["10", "100", "1,000", "10,000", "100,000"]
            )
            fig.update_layout(height=280, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        insight(
            "The linear histogram (left) reveals severe right skew — most events involve fewer than 500 employees. "
            "The log-scale view (right) exposes an approximately log-normal distribution with a mode near 100 employees. "
            "The long right tail confirms that aggregate displacement is dominated by a small number of mega-events "
            "at large public enterprises, not a smooth relationship across all firm sizes."
        )

        st.markdown("---")

        # U2 + U3 side by side
        col1, col2 = st.columns(2)

        with col1:
            # U2 — % workforce histogram with severity bands
            st.markdown("**U2 — % Workforce Cut Distribution**")
            d_u2 = df.dropna(subset=["Percentage"])
            med  = d_u2["Percentage"].median()
            fig  = go.Figure()
            bands   = [(0,10,BANDS[0],"< 10% — Calibrated"),
                       (10,25,BANDS[1],"10–25% — Moderate"),
                       (25,50,BANDS[2],"25–50% — Severe"),
                       (50,100,BANDS[3],"50–100% — Existential")]
            for lo, hi, clr, lbl in bands:
                sub = d_u2[(d_u2["Percentage"] >= lo) & (d_u2["Percentage"] < hi)]
                fig.add_trace(go.Histogram(
                    x=sub["Percentage"], nbinsx=15, name=lbl,
                    marker_color=clr, marker_line_color=P["bg"], marker_line_width=0.5
                ))
            fig.add_vline(x=med, line_dash="dash", line_color=ACCENT2,
                          annotation_text=f"Median: {med:.0f}%",
                          annotation_position="top right")
            fig.update_layout(barmode="stack", template=T, height=320,
                              xaxis_title="% Workforce Laid Off",
                              legend=dict(font_size=9, orientation="h", y=-0.35))
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # U3 — Funding stage (y-axis label fix: left margin + clean stage)
            st.markdown("**U3 — Events by Funding Stage**")
            d_u3    = clean_stage(df)
            s_count = d_u3["Stage"].value_counts().reset_index()
            s_count.columns = ["Stage","Count"]
            s_count = s_count.sort_values("Count")
            fig = px.bar(s_count, x="Count", y="Stage", orientation="h", template=T,
                         color="Count", color_continuous_scale=SEQ,
                         labels={"Count":"Number of Events"})
            # FIX: dynamic height + large left margin so every stage label is visible
            fig.update_layout(height=max(320, 26 * len(s_count)), showlegend=False,
                              coloraxis_showscale=False, margin=dict(l=140))
            st.plotly_chart(fig, use_container_width=True)

        insight(
            "<b>% Workforce (left):</b> Bimodal — a large cluster at 5–20% (operational recalibration) "
            "and a secondary peak near 100% (existential startup shutdowns). "
            "<b>Funding Stage (right):</b> Post-IPO companies account for the most events in absolute count, "
            "reflecting public-market accountability and reporting requirements."
        )

        st.markdown("---")

        # U4 — Industry breakdown (slider fix)
        st.markdown("**U4 — Top Industries by Layoff Event Count**")
        d_u4   = clean_industry(df)
        max_n  = d_u4["Industry"].nunique()   # actual count of valid industries
        n      = st.slider("Industries to display:", 5, max_n, min(15, max_n), key="u4")
        ind_df = d_u4["Industry"].value_counts().head(n).reset_index()
        ind_df.columns = ["Industry","Count"]
        ind_df = ind_df.sort_values("Count")  # ascending for horizontal bar

        fig = px.bar(ind_df, x="Count", y="Industry", orientation="h", template=T,
                     color="Count", color_continuous_scale=SEQ,
                     labels={"Count":"Number of Events"})
        # FIX: dynamic height + left margin so labels never disappear
        fig.update_layout(height=max(360, n * 28), showlegend=False,
                          coloraxis_showscale=False, margin=dict(l=160))
        st.plotly_chart(fig, use_container_width=True)

        insight(
            "Finance leads in event frequency, reflecting the breadth of FinTech expansion during ZIRP "
            "and its subsequent correction. Consumer and Transportation reflect pandemic-era volatility. "
            "Crypto is an isolated shock cluster concentrated in 2022–23 — its timing is unique among all sectors."
        )

    # ══ BIVARIATE ═════════════════════════════════════════════════════════════
    with tab2:
        st.markdown("#### Bivariate Analysis")
        st.caption("Pairwise relationships — temporal dynamics, group comparisons, and correlations.")

        # B1 — Timeline by industry
        st.markdown("**B1 — Monthly Layoffs Over Time — by Industry**")
        d_b1    = clean_industry(df).dropna(subset=["Laid_Off","Date_layoffs"])
        n_top_b1 = st.slider("Top industries to show:", 3, 10, 7, key="b1")
        top_i   = d_b1.groupby("Industry")["Laid_Off"].sum().nlargest(n_top_b1).index
        d_b1    = d_b1[d_b1["Industry"].isin(top_i)].copy()
        d_b1["YM"] = d_b1["Date_layoffs"].dt.to_period("M").astype(str)
        mi = d_b1.groupby(["YM","Industry"])["Laid_Off"].sum().reset_index().sort_values("YM")
        fig = px.line(mi, x="YM", y="Laid_Off", color="Industry", template=T,
                      color_discrete_sequence=COL,
                      labels={"Laid_Off":"Employees Displaced","YM":"Month"})
        fig.update_layout(height=380, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)
        insight(
            "The 2021 trough is universal — no major industry shows significant layoffs during this period, "
            "confirming that ZIRP suppressed restructuring sector-wide. "
            "The 2022–2023 surge affects nearly all industries simultaneously, confirming the global macro driver."
        )

        st.markdown("---")

        col1, col2 = st.columns(2)

        with col1:
            # B2 — Stage vs % (boxplot, no Unknown)
            st.markdown("**B2 — Funding Stage vs % Workforce Cut**")
            d_b2 = clean_stage(df).dropna(subset=["Percentage"])
            so   = ["Seed","Series A","Series B","Series C","Series D",
                    "Series E","Series F","Private Equity","Post-IPO"]
            so   = [s for s in so if s in d_b2["Stage"].unique()]
            fig  = px.box(d_b2, x="Stage", y="Percentage", template=T,
                          category_orders={"Stage":so},
                          color="Stage", color_discrete_sequence=COL,
                          labels={"Percentage":"% Workforce Laid Off"})
            fig.update_layout(height=400, showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # B3 — Funds vs laid off (log-log scatter)
            st.markdown("**B3 — Capital Raised vs Employees Laid Off (log-log)**")
            d_b3 = df.dropna(subset=["Money_Raised","Laid_Off"])
            d_b3 = d_b3[(d_b3["Money_Raised"] > 0) & (d_b3["Laid_Off"] > 0)]
            lx,ly = np.log10(d_b3["Money_Raised"]), np.log10(d_b3["Laid_Off"])
            slope,intercept,r,_,_ = stats.linregress(lx, ly)
            xl = np.linspace(lx.min(), lx.max(), 100)
            fig = px.scatter(d_b3, x="Money_Raised", y="Laid_Off",
                             color="Industry", hover_name="Company",
                             log_x=True, log_y=True, template=T,
                             color_discrete_sequence=COL,
                             labels={"Money_Raised":"Capital Raised ($M)","Laid_Off":"Laid Off"})
            fig.add_trace(go.Scatter(
                x=10**xl, y=10**(slope*xl+intercept), mode="lines",
                line=dict(color=P["text"], dash="dash", width=1.5),
                name=f"OLS  r = {r:.2f}"
            ))
            fig.update_layout(height=400)
            fig.update_xaxes(dtick=1); fig.update_yaxes(dtick=1)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Pearson r = {r:.3f} (log-log)  |  p < 0.001")

        insight(
            "<b>Stage vs % (left):</b> Clear monotonic gradient — Seed stage median ≈ 100%, Post-IPO ≈ 10%. "
            "Series B–D shows the widest variance, reflecting diverse business models at growth stage. "
            "<b>Capital vs Magnitude (right):</b> Weak positive correlation (r ≈ 0.28). "
            "Better-funded companies produce larger absolute layoffs because they employ more people, "
            "not because capital causes layoffs. Capital volume is a poor predictor of severity."
        )

        st.markdown("---")

        # B4 — Company size before/after
        st.markdown("**B4 — Median Company Headcount Before vs After Layoffs**")
        d_b4 = clean_industry(df).dropna(subset=["Size_Before", "Size_After"])
        enough = d_b4["Industry"].value_counts()
        d_b4 = d_b4[d_b4["Industry"].isin(enough[enough >= 10].index)]
        paired = d_b4.groupby("Industry")[["Size_Before", "Size_After"]].median().reset_index()
        paired["Change"] = (paired["Size_After"] / paired["Size_Before"] - 1) * 100
        paired = paired.sort_values("Size_Before", ascending=False).head(12)
        if paired.empty:
            st.info("No industry in your current filter has 10 or more companies reporting "
                    "headcount before and after. Widen the sidebar filters to see this chart.")
        else:
            fig = go.Figure([
                go.Bar(name="Before", x=paired["Industry"], y=paired["Size_Before"], marker_color=ACCENT),
                go.Bar(name="After",  x=paired["Industry"], y=paired["Size_After"],  marker_color=ACCENT2,
                       text=[f"{c:.0f}%" for c in paired["Change"]], textposition="outside"),
            ])
            fig.update_layout(barmode="group", template=T, height=420,
                              yaxis_title="Median Headcount (log scale)", xaxis_tickangle=-30,
                              legend=dict(orientation="h", y=1.08))
            fig.update_yaxes(type="log", dtick=1)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Industries with at least 10 companies reporting both sizes. Label = median % change in headcount.")
            # Text worked out from whatever the chart is showing right now
            big  = paired.iloc[0]
            deep = paired.loc[paired["Change"].idxmin()]
            if len(paired) == 1:
                text = (f"Only <b>{big['Industry']}</b> has enough data in this filter: its median company "
                        f"went from {big['Size_Before']:,.0f} to {big['Size_After']:,.0f} staff "
                        f"({big['Change']:.0f}%).")
            else:
                text = (f"<b>{big['Industry']}</b> firms are the largest here (median {big['Size_Before']:,.0f} staff) "
                        f"and change by {big['Change']:.0f}%. <b>{deep['Industry']}</b> shows the deepest "
                        f"proportional contraction ({deep['Change']:.0f}%), and the typical industry "
                        f"changes by {paired['Change'].median():.0f}%.")
            insight(text, live=True)

    # ══ MULTIVARIATE ══════════════════════════════════════════════════════════
    with tab3:
        st.markdown("#### Multivariate Analysis")
        st.caption("Three or more variables encoded simultaneously — reveals interaction effects invisible to pairwise analysis.")

        # M1 — Industry × Year heatmap
        st.markdown("**M1 — Industry × Year Heatmap — Total Employees Displaced**")
        d_m1 = clean_industry(df).dropna(subset=["Laid_Off"])
        piv  = d_m1.groupby(["Industry","Year"])["Laid_Off"].sum().reset_index()
        tbl  = piv.pivot(index="Industry", columns="Year", values="Laid_Off").fillna(0)
        tbl["_tot"] = tbl.sum(axis=1)
        tbl  = tbl.sort_values("_tot", ascending=False).head(15).drop("_tot", axis=1)
        fig  = px.imshow(tbl, color_continuous_scale="YlOrRd",
                         text_auto=".0f", labels=dict(color="Displaced"),
                         aspect="auto", template=T)
        fig.update_layout(height=460)
        st.plotly_chart(fig, use_container_width=True)
        insight(
            "Distinct sector-timing signatures: Transportation spikes earliest in 2020 (COVID mobility shock) "
            "and again in 2022–23; Consumer and Retail peak in 2022–23 (post-pandemic demand correction); "
            "Finance shows sustained elevation across 2022–24; and E-commerce, Software Development, Hardware, "
            "and IT Services surge sharply in 2024–25 (AI and enterprise restructuring). "
            "The 2021 column is universally sparse — the unmistakable footprint of ZIRP suppression."
        )

        st.markdown("---")

        # M2 — Bubble chart (full width)
        st.markdown("**M2 — Bubble Chart — 4 Dimensions Simultaneously**")
        st.caption("X = capital raised | Y = laid off | Bubble size = company size | Colour = industry")
        d_m2 = clean_industry(df).dropna(subset=["Money_Raised","Laid_Off","Size_Before"])
        d_m2 = d_m2[(d_m2["Money_Raised"] > 0) & (d_m2["Laid_Off"] > 0)]
        ti   = d_m2.groupby("Industry")["Laid_Off"].sum().nlargest(10).index
        d_m2 = d_m2[d_m2["Industry"].isin(ti)]
        fig  = px.scatter(d_m2, x="Money_Raised", y="Laid_Off",
                          size="Size_Before", color="Industry",
                          hover_name="Company",
                          hover_data={"Stage":True,"Percentage":True,"Year":True,
                                      "Money_Raised":False,"Laid_Off":False,"Size_Before":False},
                          log_x=True, log_y=True, size_max=35, template=T,
                          color_discrete_sequence=COL,
                          labels={"Money_Raised":"Capital ($M)","Laid_Off":"Laid Off"})
        fig.update_layout(height=440)
        fig.update_xaxes(dtick=1); fig.update_yaxes(dtick=1)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # M3 — Parallel coordinates (full width for readable axis labels)
        st.markdown("**M3 — Parallel Coordinates — 5 Dimensions**")
        st.caption("Each line = one company. Drag on any axis to filter. Colour = % workforce cut.")
        stage_map = {"Seed":1,"Series A":2,"Series B":3,"Series C":4,
                     "Series D":5,"Series E":6,"Series F":7,
                     "Private Equity":8,"Post-IPO":9}
        d_m3 = clean_stage(clean_industry(df)).dropna(
            subset=["Money_Raised","Laid_Off","Percentage","Size_Before"])
        d_m3 = d_m3[(d_m3["Money_Raised"]>0)&(d_m3["Laid_Off"]>0)&(d_m3["Size_Before"]>0)]
        d_m3 = d_m3[d_m3["Stage"].isin(stage_map)].copy()
        d_m3["Stage_num"] = d_m3["Stage"].map(stage_map)

        fig = go.Figure(go.Parcoords(
            line=dict(color=d_m3["Percentage"], colorscale="RdYlGn_r",
                      showscale=True, cmin=0, cmax=100,
                      colorbar=dict(title="% Cut", len=0.7)),
            dimensions=[
                dict(label="Stage", values=d_m3["Stage_num"],
                     tickvals=list(stage_map.values()),
                     ticktext=list(stage_map.keys())),
                dict(label="Funds ($M)", values=np.log10(d_m3["Money_Raised"]+1),
                     tickvals=[1,2,3,4,5], ticktext=["10","100","1K","10K","100K"]),
                dict(label="Laid Off",   values=np.log10(d_m3["Laid_Off"]+1),
                     tickvals=[1,2,3,4],  ticktext=["10","100","1K","10K"]),
                dict(label="Co. Size",   values=np.log10(d_m3["Size_Before"]+1),
                     tickvals=[1,2,3,4,5],ticktext=["10","100","1K","10K","100K"]),
                dict(label="% Cut",      values=d_m3["Percentage"], range=[0,100]),
            ]
        ))
        fig.update_layout(height=460, template=T, margin=dict(l=70, r=60, t=70, b=30),
                          font=dict(size=12))
        st.plotly_chart(fig, use_container_width=True)

        insight(
            "<b>Bubble chart (M2):</b> Consumer and Transportation cluster upper-right (high capital, high absolute layoffs). "
            "Small lower-left bubbles = early-stage, percentage-intense events. Hover any bubble for company details. "
            "<b>Parallel coordinates (M3):</b> Drag on any axis to filter the visible companies. "
            "Red lines (high % cut) originate at Seed/Series A; blue lines (low % cut) extend far on the Laid-Off axis — "
            "the volume-vs-intensity paradox made visible in one chart."
        )

        # Statistical summary
        st.markdown("---")
        st.markdown("**Statistical Summary Table**")
        d_s = df.dropna(subset=["Laid_Off"])
        rows = [
            ("Total layoff events recorded",        f"{len(df_full):,}"),
            ("Total employees displaced",           f"{int(d_s['Laid_Off'].sum()):,}"),
            ("Median employees per event",          f"{d_s['Laid_Off'].median():.0f}"),
            ("Mean employees per event",            f"{d_s['Laid_Off'].mean():.0f}"),
            ("Largest single event",
             f"{int(d_s['Laid_Off'].max()):,}  ({d_s.loc[d_s['Laid_Off'].idxmax(),'Company']})"),
            ("Median % workforce cut",              f"{df.dropna(subset=['Percentage'])['Percentage'].median():.1f}%"),
            ("Mean % workforce cut",                f"{df.dropna(subset=['Percentage'])['Percentage'].mean():.1f}%"),
            ("Complete shutdowns (100%)",           f"{(df['Percentage']==100).sum()} events"),
            ("USA share of total displaced",
             f"{df_full[df_full['Country']=='USA']['Laid_Off'].sum() / df_full['Laid_Off'].sum() * 100:.1f}%"),
        ]
        st.dataframe(pd.DataFrame(rows, columns=["Metric","Value"]),
                     use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — RESEARCH INSIGHTS
# ══════════════════════════════════════════════════════════════════════════════
def page_research():
    st.title("Research Insights")
    st.markdown(
        "Interactive analysis addressing the three core research questions from the proposal, "
        "with empirical evidence and interpreted conclusions."
    )
    st.markdown("---")

    rq = st.radio(
        "Select Research Question:",
        ["RQ1 — Downsizing Intensity & Capital Structure",
         "RQ2 — Capital Cushioning vs Runway Vulnerability",
         "RQ3 — Geographic & Industry Agglomeration"],
        horizontal=True
    )
    st.markdown("---")

    # ── RQ1 ───────────────────────────────────────────────────────────────────
    if "RQ1" in rq:
        st.subheader("Does institutional maturity insulate firms from severe workforce contractions?")
        st.markdown(
            "This question examines whether a company's position in the venture-capital life cycle — "
            "from early-stage startup to publicly listed firm — determines *how* it reduces its workforce. "
            "We compare the **percentage** of workforce cut (intensity) separately from the **absolute** "
            "headcount displaced (scale), because they tell fundamentally different stories."
        )

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Median % Workforce Cut by Funding Stage**")
            d  = clean_stage(df).dropna(subset=["Percentage"])
            md = d.groupby("Stage")["Percentage"].median().reset_index().sort_values("Percentage", ascending=False)
            fig = px.bar(md, x="Stage", y="Percentage", template=T,
                         color="Percentage", color_continuous_scale="RdYlGn_r",
                         labels={"Percentage":"Median % Cut"})
            fig.update_layout(height=360, coloraxis_showscale=False, xaxis_tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**% Cut Distribution — Violin Plot by Stage**")
            st.caption("A violin plot shows the full distribution shape, not just the median.")
            d2 = clean_stage(df).dropna(subset=["Percentage"])
            so = ["Seed","Series A","Series B","Series C","Series D",
                  "Series E","Series F","Private Equity","Post-IPO"]
            so = [s for s in so if s in d2["Stage"].unique()]
            fig = px.violin(d2, x="Stage", y="Percentage", box=True, points=False,
                            template=T, color="Stage", color_discrete_sequence=COL,
                            category_orders={"Stage":so})
            fig.update_layout(height=360, showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)

        insight(
            "The bar chart confirms a clear monotonic gradient from Seed (median ≈ 100%) down to Post-IPO (median ≈ 10%). "
            "The violin plot reveals that mid-stage firms (Series B–D) show the widest spread — "
            "some execute near-total shutdowns while others manage minor trims — "
            "reflecting the diversity of capital positions and business models at growth stage."
        )

        st.markdown("**The Scale Paradox — Absolute Displacement by Stage**")
        d3    = clean_stage(df).dropna(subset=["Laid_Off"])
        abs_s = d3.groupby("Stage")["Laid_Off"].sum().reset_index().sort_values("Laid_Off",ascending=False)
        fig   = px.bar(abs_s, x="Stage", y="Laid_Off", template=T,
                       color="Laid_Off", color_continuous_scale=SEQ,
                       labels={"Laid_Off":"Total Employees Displaced"},
                       text="Laid_Off")
        fig.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig.update_layout(height=320, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

        conclusion(
            "Institutional maturity does insulate firms against existential, high-percentage workforce cuts — "
            "but it does not reduce absolute headcount displacement. Post-IPO firms cut the smallest share of "
            "their workforce (median 10%) yet displace the most workers in absolute terms, because they employ "
            "tens of thousands. This creates a dual-mode structure: startup layoffs are existential events measured "
            "in percentages; enterprise layoffs are industrial events measured in absolute thousands. "
            "Risk models and policy interventions must address both dimensions separately and cannot rely on a single metric."
        )

    # ── RQ2 ───────────────────────────────────────────────────────────────────
    elif "RQ2" in rq:
        st.subheader("Does capital raised mitigate retrenchment or amplify it?")
        st.markdown(
            "If venture capital acts as a protective buffer, highly funded companies should execute smaller "
            "percentage workforce reductions. We test this hypothesis by examining the relationship between "
            "total historical funding and layoff severity, controlling for company scale."
        )

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Capital Raised vs % Workforce Cut**")
            d  = clean_stage(df).dropna(subset=["Money_Raised","Percentage"])
            d  = d[d["Money_Raised"] > 0]
            stage_order = ["Seed", "Series A", "Series B", "Series C", "Series D", "Series E",
                           "Series F", "Series G", "Series H", "Series I", "Series J",
                           "Private Equity", "Post-IPO", "Acquired", "Subsidiary"]
            fig= px.scatter(d, x="Money_Raised", y="Percentage", color="Stage",
                            hover_name="Company", log_x=True, template=T,
                            color_discrete_sequence=COL,
                            category_orders={"Stage": stage_order},
                            labels={"Money_Raised":"Capital Raised ($M, log)","Percentage":"% Workforce Cut"})
            # Legend moved under the chart so all stages fit
            fig.update_layout(height=470, legend=dict(orientation="h", y=-0.28, x=0, title_text=""))
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Capital Quartile Analysis**")
            st.caption("Companies split into 4 equal groups by total funding raised.")
            d2 = df.dropna(subset=["Money_Raised","Percentage"])
            d2 = d2[d2["Money_Raised"] > 0].copy()
            d2["Quartile"] = pd.qcut(d2["Money_Raised"], q=4,
                                     labels=["Q1 — Lowest","Q2","Q3","Q4 — Highest"])
            qd = d2.groupby("Quartile", observed=True)["Percentage"].median().reset_index()
            qd.columns = ["Quartile","Median % Cut"]
            fig = px.bar(qd, x="Quartile", y="Median % Cut", template=T,
                         color="Median % Cut", color_continuous_scale="RdYlGn_r",
                         text="Median % Cut")
            fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig.update_layout(height=380, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

        # Live stats
        d3 = df.dropna(subset=["Money_Raised","Laid_Off"])
        d3 = d3[(d3["Money_Raised"]>0)&(d3["Laid_Off"]>0)]
        lx,ly = np.log10(d3["Money_Raised"]), np.log10(d3["Laid_Off"])
        r,p   = stats.pearsonr(lx, ly)
        a, b, c = st.columns(3)
        a.metric("Log-Log Correlation (r)", f"{r:.3f}")
        b.metric("p-value",                 "< 0.001")
        c.metric("Relationship strength",   "Weak positive")

        conclusion(
            f"The log-log correlation of r = {r:.2f} is statistically significant but weak in magnitude — "
            "capital raised is not a reliable predictor of protection against layoffs. "
            "The quartile analysis shows companies in Q4 (highest capital) do not consistently "
            "execute smaller percentage cuts than those in Q1. "
            "The positive correlation direction is explained by scale: larger firms raise more capital "
            "AND employ more people, so even a 10% cut displaces thousands. "
            "Runway management and cost discipline — not fundraising history — determine workforce resilience. "
            "For VCs: the total capital raised by a portfolio company is a poor indicator of its layoff risk."
        )

    # ── RQ3 ───────────────────────────────────────────────────────────────────
    else:
        st.subheader("Are layoff shockwaves geographically synchronous or locally driven?")
        st.markdown(
            "If layoffs are driven by global macro forces such as Federal Reserve rate decisions, "
            "all regions should accelerate simultaneously. If driven by local ecosystem dynamics, "
            "regional timing would be asynchronous."
        )

        st.markdown("**Continental Displacement Over Time**")
        d  = df.dropna(subset=["Laid_Off","Year"])
        cy = d.groupby(["Year","Continent"])["Laid_Off"].sum().reset_index()
        fig= px.area(cy, x="Year", y="Laid_Off", color="Continent", template=T,
                     color_discrete_sequence=COL,
                     labels={"Laid_Off":"Employees Displaced"})
        fig.update_layout(height=360)
        st.plotly_chart(fig, use_container_width=True)
        insight(
            "All continents show simultaneous acceleration in 2022–23. "
            "There is no region that peaks significantly earlier or later than others, "
            "which would be expected if local ecosystem dynamics were the primary driver."
        )

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Compare Any Two Countries**")
            top_c = df.dropna(subset=["Laid_Off"]).groupby("Country")["Laid_Off"].sum().nlargest(25).index.tolist()
            ca = st.selectbox("Country A:", top_c, index=0)
            cb = st.selectbox("Country B:", top_c, index=1)
            d_ab = df.dropna(subset=["Laid_Off"])[df["Country"].isin([ca,cb])]
            ann  = d_ab.groupby(["Year","Country"])["Laid_Off"].sum().reset_index()
            fig  = px.line(ann, x="Year", y="Laid_Off", color="Country", markers=True,
                           template=T, color_discrete_sequence=[ACCENT,ACCENT2],
                           labels={"Laid_Off":"Employees Displaced"})
            fig.update_layout(height=320)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Industry Shock Timing**")
            ind_sel = st.selectbox("Select industry:",
                                   sorted(clean_industry(df)["Industry"].dropna().unique()))
            d_ind  = df[df["Industry"]==ind_sel].dropna(subset=["Laid_Off","Year"])
            yr_ind = d_ind.groupby("Year")["Laid_Off"].sum().reset_index()
            fig    = px.bar(yr_ind, x="Year", y="Laid_Off", template=T,
                            color_discrete_sequence=[ACCENT],
                            labels={"Laid_Off":"Employees Displaced"})
            fig.update_layout(height=320)
            fig.update_xaxes(dtick=1, tickformat="d")
            st.plotly_chart(fig, use_container_width=True)

        # USA metric
        usa_lo = df_full.dropna(subset=["Laid_Off"])
        usa_n  = usa_lo[usa_lo["Country"]=="USA"]["Laid_Off"].sum()
        wld_n  = usa_lo["Laid_Off"].sum()
        st.metric("USA share of global displaced", f"{usa_n/wld_n*100:.1f}%",
                  f"{usa_n:,.0f} of {wld_n:,.0f} workers",
                  delta_color="off", delta_arrow="off")

        conclusion(
            "The 2022–2023 acceleration is visible across all continents simultaneously — "
            "confirming that layoff shockwaves are globally synchronous, not locally driven. "
            "The timing aligns precisely with US Federal Reserve rate hike announcements, "
            "demonstrating that monetary policy transmitted displacement across all major tech ecosystems at the same time. "
            "No regional hub — including those with strong domestic demand — was insulated. "
            "The USA's 70%+ share of total displacement reflects Silicon Valley's outsized concentration "
            "of global tech employment, not a uniquely American economic problem. "
            "Policy frameworks that treat tech layoffs as a domestic issue misidentify the structural driver."
        )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — GLOBAL VIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_global():
    st.title("Global View")
    st.markdown(f"Geographic distribution of tech layoffs across {df_full['Country'].nunique()} countries.")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Interactive Map", "Country Deep-Dive"])

    with tab1:
        st.markdown("**Global Layoff Event Map**")
        st.caption("Bubble size = employees displaced  |  Colour = industry  |  Hover for company details")

        d = clean_industry(df).dropna(subset=["Laid_Off","latitude","longitude"])
        d = d[d["Laid_Off"] > 0].copy()

        # The map's own year slider only offers years inside the sidebar's year range
        years = list(range(year_range[0], year_range[1] + 1))
        if len(years) > 1:
            yr = st.select_slider("Year range:", options=years, value=(years[0], years[-1]))
        else:
            yr = (years[0], years[0])
        d_map = d[d["Year"].between(yr[0], yr[1])].copy()

        # Colour only the 8 biggest named industries (by total displaced in the whole
        # dataset) and group the rest, including the dataset's own "Other" label, so every colour means one industry and stays the same
        # whatever filters you choose.
        top8 = (clean_industry(df_full).query("Industry != 'Other'")
                .groupby("Industry")["Laid_Off"].sum().nlargest(8).index.tolist())
        d_map["Industry group"] = d_map["Industry"].where(d_map["Industry"].isin(top8), "Other industries")
        group_order  = top8 + ["Other industries"]
        group_colors = dict(zip(top8, COL[:8]))
        group_colors["Other industries"] = P["muted"]

        # Draw big bubbles first so the small ones on top can still be hovered
        d_map = d_map.sort_values("Laid_Off", ascending=False)
        d_map["Stage shown"] = d_map["Stage"].fillna("Unknown")

        fig = px.scatter_geo(
            d_map, lat="latitude", lon="longitude",
            size="Laid_Off", color="Industry group",
            category_orders={"Industry group": group_order},
            color_discrete_map=group_colors,
            custom_data=["Company", "Industry", "Country", "Laid_Off", "Year", "Stage shown"],
            size_max=38, projection="natural earth", template=T,
        )
        fig.update_traces(
            marker=dict(opacity=0.75, line=dict(width=0.6, color=P["bg"])),
            hovertemplate=("<b>%{customdata[0]}</b><br>%{customdata[1]} · %{customdata[2]}<br>"
                           "%{customdata[3]:,} laid off in %{customdata[4]}<br>"
                           "Stage: %{customdata[5]}<extra></extra>"),
        )
        fig.update_layout(
            height=600, margin=dict(l=0, r=0, t=10, b=0),
            legend=dict(orientation="h", y=-0.02, x=0, title_text="", font=dict(size=11)),
            geo=dict(showframe=False, showcoastlines=True, showland=True, showocean=True,
                     showcountries=True, countrywidth=0.4,
                     landcolor=P["surface2"] if P["base"] == "dark" else "#DCE3EC",
                     lataxis=dict(range=[-55, 82])),   # trims Antarctica so the map is bigger
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Showing {len(d_map):,} events for {yr[0]}–{yr[1]}. "
                   "Bubbles sit on each company's headquarters city. "
                   "Events with no recorded location or headcount are left out.")

        # Top 10 countries bar beneath map
        ctry = d_map.groupby("Country")["Laid_Off"].sum().nlargest(10).reset_index()
        ctry.columns = ["Country","Displaced"]
        ctry = ctry.sort_values("Displaced")
        fig2 = px.bar(ctry, x="Displaced", y="Country", orientation="h", template=T,
                      color="Displaced", color_continuous_scale=SEQ,
                      labels={"Displaced":"Total Displaced"})
        fig2.update_layout(height=360, coloraxis_showscale=False, margin=dict(l=140))
        st.plotly_chart(fig2, use_container_width=True)

    with tab2:
        st.markdown("### Country Deep-Dive")
        st.caption("Select a country to see its full layoff profile — companies, industries, trends, and stage mix.")

        top_countries = (
            df.dropna(subset=["Laid_Off"])
            .groupby("Country")["Laid_Off"].sum()
            .nlargest(35).index.tolist()
        )
        country = st.selectbox("Select country:", top_countries)

        d_c      = df[df["Country"] == country]
        d_c_full = df_full[df_full["Country"] == country]

        # Country KPIs
        total  = d_c.dropna(subset=["Laid_Off"])["Laid_Off"].sum()
        events = len(d_c)
        top_co = (d_c.dropna(subset=["Laid_Off"]).groupby("Company")["Laid_Off"].sum().idxmax()
                  if not d_c.dropna(subset=["Laid_Off"]).empty else "N/A")
        n_ind  = d_c["Industry"].nunique()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Displaced",     f"{int(total):,}" if total > 0 else "N/A")
        k2.metric("Layoff Events",       f"{events:,}")
        k3.metric("Hardest Hit Company", top_co)
        k4.metric("Industries Affected", n_ind)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Annual Layoff Trend**")
            yr_c = d_c.dropna(subset=["Laid_Off","Year"]).groupby("Year")["Laid_Off"].sum().reset_index()
            fig  = px.bar(yr_c, x="Year", y="Laid_Off", template=T,
                          color_discrete_sequence=[ACCENT],
                          labels={"Laid_Off":"Employees Displaced"})
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Industry Breakdown**")
            ind_c = clean_industry(d_c).dropna(subset=["Laid_Off"])
            ind_c = ind_c.groupby("Industry")["Laid_Off"].sum().reset_index()
            ind_c.columns = ["Industry","Displaced"]
            ind_c = ind_c.sort_values("Displaced", ascending=False)
            if len(ind_c) > 8:
                rest  = pd.DataFrame({"Industry": ["All others"],
                                      "Displaced": [ind_c["Displaced"].iloc[8:].sum()]})
                ind_c = pd.concat([ind_c.head(8), rest], ignore_index=True)
            fig = px.pie(ind_c, names="Industry", values="Displaced",
                         template=T, color_discrete_sequence=COL, hole=0.3)
            fig.update_traces(textinfo="percent+label", textposition="inside", textfont_size=11)
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("**Top Companies in this Country**")
        top_cos = company_totals(d_c_full.dropna(subset=["Laid_Off"])).nlargest(10, "Total_Displaced")
        top_cos = top_cos[["Company", "Industry", "Total_Displaced"]]
        top_cos.columns = ["Company", "Industry", "Total Displaced"]

        # Visualise top companies as bar chart
        tc = top_cos.copy()
        tc = tc.sort_values("Total Displaced")
        fig = px.bar(tc, x="Total Displaced", y="Company", orientation="h", template=T,
                     color="Industry", color_discrete_sequence=COL)
        fig.update_layout(height=max(300, len(tc)*35), margin=dict(l=160), showlegend=True)
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("**Funding Stage Mix**")
        d_stage = clean_stage(d_c)
        if not d_stage.empty:
            sc = d_stage["Stage"].value_counts().reset_index()
            sc.columns = ["Stage","Events"]
            fig = px.bar(sc, x="Stage", y="Events", template=T,
                         color="Events", color_continuous_scale=SEQ,
                         labels={"Events":"Number of Events"})
            fig.update_layout(height=280, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("No stage data available for this country.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — COMPANY EXPLORER
# ══════════════════════════════════════════════════════════════════════════════
def page_company():
    st.title("Company Explorer")
    st.markdown("Search any company for a full layoff profile with charts and industry comparisons.")
    st.markdown("---")

    search = st.text_input("Search company name:",
                           placeholder="e.g. Amazon, Meta, Stripe, Byju's, Paytm, Grab...")

    if not search:
        # Default leaderboard view
        st.markdown("### Leaderboards")
        st.caption("Search above to explore a specific company's profile and visualisations.")
        t1, t2, t3 = st.tabs(["Most Displaced", "Highest % Cut", "Most Rounds"])

        with t1:
            lb = company_totals(df_full).nlargest(15, "Total_Displaced")
            lb = lb.rename(columns={"Total_Displaced": "Total Displaced"})
            lb_s = lb.sort_values("Total Displaced")
            fig  = px.bar(lb_s, x="Total Displaced", y="Company", orientation="h",
                          color="Industry", template=T, color_discrete_sequence=COL)
            fig.update_layout(height=460, margin=dict(l=140))
            fig.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(fig, use_container_width=True)

        with t2:
            d2  = df_full.dropna(subset=["Percentage"])
            d2  = d2[d2["Percentage"] < 100]  # exclude full shutdowns
            lb2 = company_totals(d2).nlargest(15, "Avg_Pct")
            lb2 = lb2.rename(columns={"Avg_Pct": "Avg % Cut"})
            lb2 = lb2.sort_values("Avg % Cut")
            fig = px.bar(lb2, x="Avg % Cut", y="Company", orientation="h",
                         color="Avg % Cut", color_continuous_scale="Reds", template=T)
            fig.update_layout(height=460, coloraxis_showscale=False, margin=dict(l=140))
            st.plotly_chart(fig, use_container_width=True)

        with t3:
            lb3 = company_totals(df_full).nlargest(15, "Rounds")
            lb3 = lb3.rename(columns={"Rounds": "Layoff Rounds"})
            lb3 = lb3.sort_values("Layoff Rounds")
            fig = px.bar(lb3, x="Layoff Rounds", y="Company", orientation="h",
                         color="Layoff Rounds", color_continuous_scale=SEQ, template=T)
            fig.update_layout(height=460, coloraxis_showscale=False, margin=dict(l=140))
            st.plotly_chart(fig, use_container_width=True)
        return

    # ── Company search result ──────────────────────────────────────────────────
    matches = df_full[df_full["Company"].str.contains(search, case=False, na=False)]

    if matches.empty:
        st.warning(f"No company found matching '{search}'. Try a shorter name or check spelling.")
        return

    companies_found = matches["Company"].unique()
    sel = st.selectbox("Select company:", sorted(companies_found)) if len(companies_found) > 1 else companies_found[0]

    cdata    = df_full[df_full["Company"] == sel].sort_values("Date_layoffs").copy()
    industry = cdata["Industry"].dropna().iloc[0] if not cdata["Industry"].dropna().empty else None
    country  = cdata["Country"].iloc[0]           if "Country" in cdata.columns else None
    stage    = cdata["Stage"].dropna().iloc[-1]   if not cdata["Stage"].dropna().empty else None

    total_lo = cdata.dropna(subset=["Laid_Off"])["Laid_Off"].sum()
    rounds   = len(cdata)
    avg_pct  = cdata["Percentage"].mean()

    st.markdown(f"## {sel}")

    k1,k2,k3,k4,k5 = st.columns(5)
    k1.metric("Total Displaced",   f"{int(total_lo):,}" if not pd.isna(total_lo) else "N/A")
    k2.metric("Layoff Rounds",     rounds)
    k3.metric("Avg % Cut",         f"{avg_pct:.1f}%" if not pd.isna(avg_pct) else "N/A")
    k4.metric("Industry",          industry or "N/A")
    k5.metric("Country",           country  or "N/A")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        # Timeline of absolute laid off
        st.markdown("**Employees Displaced per Round**")
        d_lo = cdata.dropna(subset=["Laid_Off","Date_layoffs"]).copy()
        if not d_lo.empty:
            d_lo["Date_str"] = d_lo["Date_layoffs"].dt.strftime("%b %Y")
            fig = px.bar(d_lo, x="Date_str", y="Laid_Off", template=T,
                         color="Laid_Off", color_continuous_scale="Reds",
                         text="Laid_Off",
                         labels={"Laid_Off":"Employees Laid Off","Date_str":"Round"})
            fig.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig.update_layout(height=320, coloraxis_showscale=False, xaxis_tickangle=-15)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("No absolute layoff data available for this company.")

    with col2:
        # % cut per round
        st.markdown("**% Workforce Cut per Round**")
        d_p = cdata.dropna(subset=["Percentage","Date_layoffs"]).copy()
        if not d_p.empty:
            d_p["Date_str"] = d_p["Date_layoffs"].dt.strftime("%b %Y")
            fig = px.bar(d_p, x="Date_str", y="Percentage", template=T,
                         color="Percentage", color_continuous_scale="RdYlGn_r",
                         text="Percentage",
                         labels={"Percentage":"% Workforce Cut","Date_str":"Round"})
            fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig.update_layout(height=320, coloraxis_showscale=False, xaxis_tickangle=-15)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("No percentage data available for this company.")

    # Company size before/after
    d_sz = cdata.dropna(subset=["Size_Before","Size_After","Date_layoffs"]).copy()
    if not d_sz.empty:
        st.markdown("**Headcount Before vs After Each Round**")
        d_sz["Date_str"] = d_sz["Date_layoffs"].dt.strftime("%b %Y")
        fig = go.Figure([
            go.Bar(name="Before", x=d_sz["Date_str"], y=d_sz["Size_Before"], marker_color=ACCENT),
            go.Bar(name="After",  x=d_sz["Date_str"], y=d_sz["Size_After"],  marker_color=ACCENT2),
        ])
        fig.update_layout(barmode="group", template=T, height=300,
                          xaxis_title="Round", yaxis_title="Headcount",
                          legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

    # ── Industry comparison ────────────────────────────────────────────────────
    if industry:
        st.markdown("---")
        st.markdown(f"### How {sel} Compares to the {industry} Industry")

        ind_data    = df_full[df_full["Industry"] == industry]
        ind_avg_pct = ind_data["Percentage"].mean()
        ind_avg_lo  = ind_data["Laid_Off"].mean()
        co_avg_pct  = cdata["Percentage"].mean()
        co_avg_lo   = cdata["Laid_Off"].mean()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Average % Workforce Cut**")
            if not any(pd.isna(v) for v in [co_avg_pct, ind_avg_pct]):
                comp = pd.DataFrame({
                    "Entity": [sel, f"{industry}\nIndustry Avg"],
                    "Value":  [co_avg_pct, ind_avg_pct]
                })
                fig = px.bar(comp, x="Entity", y="Value", template=T,
                             color="Entity",
                             color_discrete_sequence=[ACCENT,P["muted"]],
                             labels={"Value":"Avg % Workforce Cut"},
                             text="Value")
                fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
                fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.caption("Insufficient data for this comparison.")

        with col2:
            st.markdown("**Average Absolute Displaced per Event**")
            if not any(pd.isna(v) for v in [co_avg_lo, ind_avg_lo]):
                comp2 = pd.DataFrame({
                    "Entity": [sel, f"{industry}\nIndustry Avg"],
                    "Value":  [co_avg_lo, ind_avg_lo]
                })
                fig = px.bar(comp2, x="Entity", y="Value", template=T,
                             color="Entity",
                             color_discrete_sequence=[ACCENT2,P["muted"]],
                             labels={"Value":"Avg Employees per Event"},
                             text="Value")
                fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
                fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.caption("Insufficient data for this comparison.")

        # Other notable companies in the same industry
        st.markdown(f"**Other Notable Companies in {industry}**")
        others = (
            ind_data[ind_data["Company"] != sel]
            .dropna(subset=["Laid_Off"])
            .groupby("Company")["Laid_Off"].sum()
            .nlargest(8).reset_index()
        )
        others.columns = ["Company","Total Displaced"]
        others = others.sort_values("Total Displaced")
        fig = px.bar(others, x="Total Displaced", y="Company", orientation="h",
                     template=T, color="Total Displaced", color_continuous_scale=SEQ)
        fig.update_layout(height=300, coloraxis_showscale=False, margin=dict(l=140))
        st.plotly_chart(fig, use_container_width=True)

    # Raw data table
    st.markdown("---")
    st.markdown("**Full Event History**")
    show = [c for c in ["Date_layoffs","Laid_Off","Percentage","Stage","Money_Raised",
                         "Size_Before","Size_After","Country"] if c in cdata.columns]
    tbl = cdata[show].copy()
    tbl["Date_layoffs"] = tbl["Date_layoffs"].dt.strftime("%d %b %Y")
    # Show tidy numbers, and a dash instead of "None" where a value is missing
    for col in ["Laid_Off", "Money_Raised", "Size_Before", "Size_After"]:
        if col in tbl.columns:
            tbl[col] = tbl[col].map(lambda v: f"{v:,.0f}" if pd.notna(v) else "–")
    if "Percentage" in tbl.columns:
        tbl["Percentage"] = tbl["Percentage"].map(lambda v: f"{v:g}%" if pd.notna(v) else "–")
    st.dataframe(
        tbl.rename(columns={
            "Date_layoffs":"Date","Laid_Off":"Laid Off",
            "Percentage":"% Cut","Money_Raised":"Funds ($M)",
            "Size_Before":"Size Before","Size_After":"Size After"
        }),
        use_container_width=True, hide_index=True
    )


# ══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════════════════════════
if   page == "Overview":           page_overview()
elif page == "Data Analysis":      page_analysis()
elif page == "Research Insights":  page_research()
elif page == "Global View":        page_global()
elif page == "Company Explorer":   page_company()

st.markdown("---")
st.caption(
    "Dataset: tech_layoffs_til_2025.csv (Kaggle) · "
    "Sources: layoffs.fyi · peerlist.io/layoffs-tracker · "
    "Visualisation Project · Srijani Palit"
)
