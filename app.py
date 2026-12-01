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
    page_title="Tech Layoffs Dashboard",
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

# ══════════════════════════════════════════════════════════════════════════════
# EXTRA STYLES for the explanation cards, sector card, timeline and the
# Research Questions switcher (uses the same colours as the theme block above)
# ══════════════════════════════════════════════════════════════════════════════
RQ_COLOURS = {"RQ1": P["accent"], "RQ2": P["accent2"], "RQ3": P["colorway"][2]}

EXTRA_CSS = Template("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700;9..144,800&display=swap');
:root { --fancy: 'Fraunces', Georgia, serif; --rq1: $rq1; --rq2: $rq2; --rq3: $rq3; }
.guide, .guide *, .term, .tl-card, .trail, .trail *, .sector-card .story, .rq-hero .sub, .ann-table { font-family:var(--body) !important; }

/* Chart headline: a small code badge (U1, B2...) followed by the takeaway */
.chart-head { display:flex; align-items:center; gap:10px; margin:6px 0 4px 0; }
.chart-head .code { font-family:var(--head); font-size:0.75rem; font-weight:700; color:var(--accent);
  background:var(--accent-soft); border:1px solid var(--accent); border-radius:999px; padding:2px 10px; }
.chart-head .title { font-family:var(--head); font-size:1.08rem; font-weight:600; color:var(--text); }

/* "How to read this chart" card */
.guide { background:var(--surface2); border:1px solid var(--line); border-radius:12px;
  padding:12px 16px; margin:4px 0 10px 0; font-size:0.86rem; line-height:1.55; }
.guide .g-row { display:grid; grid-template-columns:110px 1fr; gap:10px; padding:3px 0;
  border-bottom:1px dashed var(--line); }
.guide .g-row:last-of-type { border-bottom:none; }
.guide .g-k { font-size:0.7rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase;
  color:var(--muted); padding-top:2px; }
.guide .g-v { color:var(--text); }
.guide .g-why { margin-top:8px; padding-top:8px; border-top:1px solid var(--line); color:var(--text); }
.guide .g-why b { color:var(--accent); }

/* Small "terms used" cards */
.terms { display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:10px; margin:8px 0 16px 0; }
.term { background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:10px 14px;
  font-size:0.84rem; line-height:1.5; transition:transform .25s var(--ease), border-color .25s; }
.term:hover { transform:translateY(-3px); border-color:var(--accent2); }
.term b { display:block; font-family:var(--head); color:var(--accent2); font-size:0.92rem; margin-bottom:2px; }

/* Overview timeline of the four periods */
.tl { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:12px; margin:6px 0 18px 0; }
.tl-card { position:relative; background:var(--surface); border:1px solid var(--line); border-radius:14px;
  padding:14px 16px 14px 18px; font-size:0.85rem; line-height:1.55; overflow:hidden;
  animation: riseIn .7s var(--ease) both; }
.tl-card:nth-child(2) { animation-delay:.12s; } .tl-card:nth-child(3) { animation-delay:.24s; }
.tl-card:nth-child(4) { animation-delay:.36s; }
.tl-card::before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:var(--c); }
.tl-card .when { font-size:0.72rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; color:var(--c); }
.tl-card .name { font-family:var(--head); font-size:1.02rem; font-weight:700; color:var(--text); margin:2px 0 6px 0; }
.tl-card .date { display:inline-block; font-size:0.74rem; font-weight:600; background:var(--surface2);
  border:1px solid var(--line); border-radius:6px; padding:0 6px; margin-right:4px; }

/* Centred summary tables */
.ann-table { width:100%; border-collapse:separate; border-spacing:0; background:var(--surface);
  border:1px solid var(--line); border-radius:12px; overflow:hidden; font-size:0.9rem; margin:6px 0 4px 0; }
.ann-table th { background:var(--surface2); color:var(--muted); font-size:0.72rem; letter-spacing:0.08em;
  text-transform:uppercase; padding:10px 8px; text-align:center; border-bottom:1px solid var(--line); }
.ann-table td { text-align:center; padding:9px 8px; color:var(--text); border-bottom:1px solid var(--line); }
.ann-table tr:last-child td { border-bottom:none; }
.ann-table tr:hover td { background:var(--accent-soft); }
.ann-table .up { color:#E0525E; font-weight:600; } .ann-table .down { color:#3BB273; font-weight:600; }
.ann-table td.left { text-align:left; padding-left:16px; }

/* Sector card that appears when a treemap box is clicked */
.sector-card { position:relative; background:linear-gradient(135deg, var(--surface) 0%, var(--surface2) 100%);
  border:1px solid var(--accent); border-radius:18px; padding:22px 26px; overflow:hidden;
  animation: cardIn .6s var(--ease) both; box-shadow:0 18px 40px -28px var(--accent); }
.sector-card::after { content:""; position:absolute; right:-60px; top:-60px; width:200px; height:200px;
  border-radius:50%; background:radial-gradient(circle, var(--accent-soft), transparent 70%); }
.sector-card .kicker { font-size:0.72rem; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; color:var(--accent); }
.sector-card .name { font-family:var(--fancy) !important; font-size:2.4rem; font-weight:800; line-height:1.1;
  color:var(--text); margin:4px 0 6px 0; letter-spacing:-0.01em; }
.sector-card .blurb { font-family:var(--fancy) !important; font-style:italic; font-size:1.02rem; color:var(--muted);
  margin-bottom:14px; line-height:1.5; }
.sector-card .stats { display:grid; grid-template-columns:repeat(auto-fit, minmax(120px, 1fr)); gap:12px; }
.sector-card .stat { background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:10px 12px;
  animation: riseIn .6s var(--ease) both; }
.sector-card .stat:nth-child(2) { animation-delay:.06s; } .sector-card .stat:nth-child(3) { animation-delay:.12s; }
.sector-card .stat:nth-child(4) { animation-delay:.18s; } .sector-card .stat:nth-child(5) { animation-delay:.24s; }
.sector-card .stat:nth-child(6) { animation-delay:.30s; }
.sector-card .stat .v { font-family:var(--fancy) !important; font-size:1.5rem; font-weight:700; color:var(--accent); }
.sector-card .stat .l { font-size:0.72rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.06em; }
.sector-card .story { margin-top:14px; font-size:0.9rem; line-height:1.6; color:var(--text); }
@keyframes cardIn { from { opacity:0; transform:translateY(18px) scale(.98); } to { opacity:1; transform:none; } }

/* ── Research Questions: the three question cards ── */
/* Each option of the radio is turned into a card. ".rqc" below means "one card". */
.st-key-rq_pick [role="radiogroup"] { display:grid !important; grid-template-columns:repeat(3, 1fr);
  gap:14px; width:100%; }
.st-key-rq_pick, .st-key-rq_pick > div, .st-key-rq_pick [data-testid="stRadio"] { width:100% !important; }
.st-key-rq_pick [role="radiogroup"] > * {
  position:relative; display:block !important; margin:0 !important; padding:18px 18px 16px 18px !important;
  min-height:128px; cursor:pointer; background:var(--surface); border:1px solid var(--line); border-radius:16px;
  opacity:.62; transform:scale(.97); overflow:hidden;
  transition:opacity .35s, transform .35s var(--ease), border-color .35s, box-shadow .35s; }
.st-key-rq_pick [role="radiogroup"] label { width:100%; margin:0 !important; cursor:pointer; }
.st-key-rq_pick [role="radiogroup"] label::after { content:""; position:absolute; inset:0; }   /* whole card is clickable */
/* hide the round radio dot, keep only the text */
.st-key-rq_pick [role="radiogroup"] label div:not([data-testid="stMarkdownContainer"]):not(:has([data-testid="stMarkdownContainer"])) {
  display:none !important; }
.st-key-rq_pick [role="radiogroup"] > *:hover { opacity:.9; transform:translateY(-3px) scale(.99); }
.st-key-rq_pick [role="radiogroup"] > *::before {
  display:block; font-family:var(--fancy); font-size:2.2rem; font-weight:800; line-height:1; margin-bottom:8px; }
.st-key-rq_pick [role="radiogroup"] > *:nth-child(1)::before { content:"01"; color:var(--rq1); }
.st-key-rq_pick [role="radiogroup"] > *:nth-child(2)::before { content:"02"; color:var(--rq2); }
.st-key-rq_pick [role="radiogroup"] > *:nth-child(3)::before { content:"03"; color:var(--rq3); }
.st-key-rq_pick [role="radiogroup"] p { font-family:var(--head) !important; font-weight:600 !important;
  font-size:0.98rem !important; line-height:1.35 !important; color:var(--text) !important; }
.st-key-rq_pick [role="radiogroup"] > *:nth-child(1) { --c:var(--rq1); }
.st-key-rq_pick [role="radiogroup"] > *:nth-child(2) { --c:var(--rq2); }
.st-key-rq_pick [role="radiogroup"] > *:nth-child(3) { --c:var(--rq3); }
.st-key-rq_pick [role="radiogroup"] > *:has(input:checked) {
  opacity:1; transform:translateY(-4px) scale(1); border-color:var(--c); animation: pulseGlow 2.6s ease-in-out infinite; }
.st-key-rq_pick [role="radiogroup"] > *:has(input:checked)::after {   /* light sweeping across the active card */
  content:""; position:absolute; inset:0; pointer-events:none;
  background:linear-gradient(110deg, transparent 30%, color-mix(in srgb, var(--c) 22%, transparent) 50%, transparent 70%);
  background-size:250% 100%; animation: sweep 1.2s var(--ease) both; }
@keyframes pulseGlow { 0%,100% { box-shadow:0 10px 30px -18px var(--c); } 50% { box-shadow:0 14px 44px -12px var(--c); } }
@keyframes sweep { from { background-position:120% 0; } to { background-position:-30% 0; } }

/* Progress bar under the cards */
.rq-progress { height:4px; background:var(--line); border-radius:99px; margin:14px 0 4px 0; overflow:hidden; }
.rq-progress span { display:block; height:100%; width:var(--w); background:var(--c); border-radius:99px;
  animation: grow .9s var(--ease) both; }
.rq-progress-label { font-size:0.75rem; color:var(--muted); letter-spacing:0.06em; text-transform:uppercase; }
@keyframes grow { from { width:0; } to { width:var(--w); } }

/* Big banner at the top of each question */
.rq-hero { position:relative; margin:18px 0 10px 0; padding:26px 28px; border-radius:20px; overflow:hidden;
  background:linear-gradient(120deg, color-mix(in srgb, var(--c) 16%, var(--surface)) 0%, var(--surface) 70%);
  border:1px solid color-mix(in srgb, var(--c) 45%, var(--line)); animation: heroIn .7s var(--ease) both; }
.rq-hero .ghost { position:absolute; right:18px; top:-26px; font-family:var(--fancy); font-weight:800;
  font-size:9rem; line-height:1; color:var(--c); opacity:.13; animation: ghostIn 1s var(--ease) both; }
.rq-hero .tag { font-size:0.74rem; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; color:var(--c); }
.rq-hero .q { font-family:var(--fancy) !important; font-size:2rem; font-weight:700; line-height:1.2; color:var(--text);
  margin:6px 0 10px 0; max-width:80%; animation: reveal .9s var(--ease) .15s both; }
.rq-hero .sub { font-size:0.95rem; line-height:1.6; color:var(--text); max-width:78%; animation: riseIn .7s var(--ease) .35s both; }
.rq-hero .chips { margin-top:12px; animation: riseIn .7s var(--ease) .5s both; }
.rq-hero .chip { display:inline-block; font-size:0.76rem; font-weight:600; border:1px solid var(--c); color:var(--c);
  border-radius:999px; padding:2px 10px; margin:0 6px 6px 0; }
@keyframes heroIn { from { opacity:0; transform:translateX(-30px); } to { opacity:1; transform:none; } }
@keyframes ghostIn { from { opacity:0; transform:translateX(80px) rotate(8deg); } to { opacity:.13; transform:none; } }
@keyframes reveal { from { clip-path:inset(0 100% 0 0); } to { clip-path:inset(0 0 0 0); } }

/* Everything inside a question fades in one after another when you switch */
[class*="st-key-rq_stage_"] > div { animation: riseIn .6s var(--ease) both; }
[class*="st-key-rq_stage_"] > div:nth-child(2) { animation-delay:.08s; }
[class*="st-key-rq_stage_"] > div:nth-child(3) { animation-delay:.16s; }
[class*="st-key-rq_stage_"] > div:nth-child(4) { animation-delay:.24s; }
[class*="st-key-rq_stage_"] > div:nth-child(n+5) { animation-delay:.32s; }

/* "How I got to the answer" steps */
.trail { display:grid; grid-template-columns:repeat(4, 1fr); gap:0; margin:10px 0 16px 0; }
.trail .step { position:relative; background:var(--surface); border:1px solid var(--line); border-radius:14px;
  padding:14px 16px; margin-right:22px; font-size:0.86rem; line-height:1.55; animation: stepIn .55s var(--ease) both; }
.trail .step:nth-child(2) { animation-delay:.25s; } .trail .step:nth-child(3) { animation-delay:.5s; }
.trail .step:nth-child(4) { animation-delay:.75s; margin-right:0; border-color:var(--c);
  background:color-mix(in srgb, var(--c) 12%, var(--surface)); }
.trail .step:not(:last-child)::after { content:"\\2192"; position:absolute; right:-19px; top:50%;
  transform:translateY(-50%); color:var(--c); font-weight:700; font-size:1.1rem; }
.trail .n { font-family:var(--fancy); font-size:1.4rem; font-weight:800; color:var(--c); line-height:1; }
.trail .h { font-size:0.72rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; color:var(--muted); margin:4px 0 6px 0; }
@keyframes stepIn { from { opacity:0; transform:translateY(14px) scale(.96); } to { opacity:1; transform:none; } }
@media (max-width: 900px) {
  .trail, .st-key-rq_pick [role="radiogroup"] { grid-template-columns:1fr; }
  .trail .step { margin:0 0 12px 0; } .trail .step::after { display:none; }
  .rq-hero .q, .rq-hero .sub { max-width:100%; }
}
</style>
""").substitute(rq1=RQ_COLOURS["RQ1"], rq2=RQ_COLOURS["RQ2"], rq3=RQ_COLOURS["RQ3"])
st.markdown(EXTRA_CSS, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS: callout boxes, chart explanations, tables
# ══════════════════════════════════════════════════════════════════════════════
def _filter_note(live):
    """A small italic note under a written explanation when the sidebar filters
    are switched on, because the text was written for the full dataset."""
    filters_on = (tuple(year_range) != (2020, 2025)) or bool(sel_ind) or bool(sel_stages)
    page_uses_filters = page in ("EDA", "Research Questions", "Global View")
    if live or not (filters_on and page_uses_filters):
        return ""
    return ('<div style="margin-top:8px;font-size:0.8rem;font-style:italic;opacity:0.75">'
            'I wrote this for the full dataset. Your sidebar filters are on, '
            'so the chart above may show something a bit different.</div>')

def insight(text, live=False, label="What it shows"):
    # live=True means the text is worked out from the filtered data, so no note is needed
    head = f"<b>{label}:</b> " if label else ""
    st.markdown(f'<div class="insight-box">{head}{text}{_filter_note(live)}</div>', unsafe_allow_html=True)

def conclusion(text, live=False, label="My answer"):
    st.markdown(f'<div class="conclusion-box"><strong>{label}:</strong> {text}{_filter_note(live)}</div>',
                unsafe_allow_html=True)

def chart_head(code, title):
    """Small badge (U1, B2...) plus the main takeaway of the chart as its title."""
    st.markdown(f'<div class="chart-head"><span class="code">{code}</span>'
                f'<span class="title">{title}</span></div>', unsafe_allow_html=True)

def chart_guide(kind, x=None, y=None, colour=None, size=None, extra=None, why=None):
    """'How to read this chart' card: chart type, axes, colours, and why I used it."""
    rows = [("Chart type", kind), ("X axis", x), ("Y axis", y), ("Colour", colour),
            ("Size", size), ("Good to know", extra)]
    body = "".join(f'<div class="g-row"><span class="g-k">{k}</span><span class="g-v">{v}</span></div>'
                   for k, v in rows if v)
    why_html = f'<div class="g-why"><b>Why I included it:</b> {why}</div>' if why else ""
    st.markdown(f'<div class="guide">{body}{why_html}</div>', unsafe_allow_html=True)

def terms_box(items):
    """A grid of small cards, each explaining one term in plain words."""
    cards = "".join(f'<div class="term"><b>{t}</b>{d}</div>' for t, d in items)
    st.markdown(f'<div class="terms">{cards}</div>', unsafe_allow_html=True)

def html_table(frame, left_cols=()):
    """A simple table with every cell centred (Streamlit's own table can't centre text)."""
    head = "".join(f"<th>{c}</th>" for c in frame.columns)
    rows = ""
    for _, r in frame.iterrows():
        cells = "".join(f'<td class="{"left" if c in left_cols else ""}">{r[c]}</td>' for c in frame.columns)
        rows += f"<tr>{cells}</tr>"
    st.markdown(f'<table class="ann-table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>',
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

# Funding stages in the order a company normally goes through them
STAGE_LADDER = ["Seed", "Series A", "Series B", "Series C", "Series D",
                "Series E", "Series F", "Private Equity", "Post-IPO"]

STAGE_TERMS = [
    ("Seed", "The very first money a startup raises, often from the founders' friends or early investors. The company is tiny and still testing its idea."),
    ("Series A, B, C...", "Later funding rounds. Each letter is a bigger round from venture capital (VC) firms as the startup grows. Series A is early, Series F is very late."),
    ("Private Equity", "The company is owned or backed by a private equity firm, which buys established businesses rather than young startups."),
    ("Post-IPO", "IPO means Initial Public Offering. A Post-IPO company has listed its shares on a stock market, like Amazon or Meta."),
]


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
st.sidebar.markdown("## Tech Layoffs\n*2020 to 2025*")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["Overview", "EDA", "Research Questions", "Global View", "Company Profiles"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Global Filters**")
st.sidebar.caption("These apply to the EDA, Research Questions and Global View pages.")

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
# PAGE 1: OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
# One or two lines about each sector, shown on the card when you click a treemap box
SECTOR_NOTES = {
    "Finance": "Fintech apps, digital banks, payments and lending platforms. They grew fast when borrowing was cheap and were hit when interest rates went up.",
    "Retail": "Online shops and the tech side of big retailers. Pandemic shopping went online, then demand cooled once stores reopened.",
    "Healthcare": "Health-tech such as telemedicine, digital pharmacies and health apps. Demand jumped in 2020, and many firms over-hired for it.",
    "Transportation": "Ride-hailing, scooters, car rental and mobility apps. This was the first sector hit in 2020 because nobody was travelling.",
    "Consumer": "Big consumer internet platforms, like social media and apps that ordinary people use every day. Some of the biggest single layoffs are here.",
    "Food": "Food delivery, grocery delivery and restaurant tech. These boomed in lockdowns, then had to cut back.",
    "Other": "Companies the original source could not fit into one category. It is a mixed group, so I don't read too much into it.",
    "Marketing": "Ad-tech and marketing software. Ad budgets are usually the first thing companies cut when the economy slows down.",
    "HR": "Hiring platforms and HR software. When companies stop hiring, these tools are needed less.",
    "Security": "Cybersecurity companies. This is usually seen as a safe sector, but it still had layoffs after 2022.",
    "Education": "Ed-tech such as online courses and tutoring apps. Huge growth in lockdowns, followed by a sharp drop when schools reopened.",
    "Real Estate": "Property-tech, like home-buying platforms and mortgage apps. These are very sensitive to interest rates.",
    "Media": "Digital media, streaming and publishing. Hit by falling ad income.",
    "Data": "Data platforms and analytics software used by other businesses.",
    "Crypto": "Crypto exchanges and blockchain firms. Their layoffs bunch together in 2022, when crypto prices crashed.",
    "Travel": "Booking sites and travel apps. Almost wiped out in 2020 when borders closed.",
    "Logistics": "Delivery, shipping and supply-chain tech.",
    "Software Development": "Developer tools and software companies. This label only shows up from 2023, so it has no early history in the data.",
    "Hardware": "Companies that make physical tech like chips, computers and devices (Intel is in here). This label only appears from 2023.",
    "Infrastructure": "Cloud, networking and the systems other tech companies run on.",
    "E-commerce": "Online marketplaces. In this dataset the label only appears in 2025, when Amazon's 30,000 cut was recorded.",
    "AI": "Companies whose main product is artificial intelligence.",
}

def sector_card(sector, data_all):
    """Fancy card with numbers and a short note about one sector."""
    d   = data_all[data_all["Industry"] == sector]
    lo  = d.dropna(subset=["Laid_Off"])
    tot = lo["Laid_Off"].sum()
    share = tot / data_all["Laid_Off"].sum() * 100
    by_year = lo.groupby("Year")["Laid_Off"].sum()
    peak_y  = int(by_year.idxmax()) if not by_year.empty else None
    top_co  = lo.groupby("Company")["Laid_Off"].sum().sort_values(ascending=False)
    med_pct = d["Percentage"].median()
    shut    = (d["Percentage"] == 100).sum()
    note    = SECTOR_NOTES.get(sector, "One of the industry groups in the dataset.")

    stats_html = "".join(f'<div class="stat"><div class="v">{v}</div><div class="l">{l}</div></div>' for v, l in [
        (f"{tot:,.0f}", "people laid off"),
        (f"{share:.1f}%", "of all layoffs"),
        (f"{len(d):,}", "layoff events"),
        (f"{d['Company'].nunique():,}", "companies"),
        (str(peak_y) if peak_y else "n/a", "worst year"),
        (f"{med_pct:.0f}%" if pd.notna(med_pct) else "n/a", "typical % cut"),
    ])
    if not top_co.empty:
        names = ", ".join(f"{c} ({v:,.0f})" for c, v in top_co.head(3).items())
        story = (f"The biggest names here are <b>{names}</b>. "
                 f"{shut} companies in this sector closed down completely (a 100% cut). ")
        if peak_y:
            story += f"Its worst year was <b>{peak_y}</b>, with {by_year.max():,.0f} people laid off."
    else:
        story = "There are no reported headcounts for this sector."
    st.markdown(
        f'<div class="sector-card"><div class="kicker">Sector close-up</div>'
        f'<div class="name">{sector}</div><div class="blurb">{note}</div>'
        f'<div class="stats">{stats_html}</div><div class="story">{story}</div></div>',
        unsafe_allow_html=True)
    return by_year


def page_overview():
    st.title("Technology Sector Workforce Retrenchment, 2020–2025")
    st.markdown(
        f"This dashboard looks at **{len(df_full):,} layoff announcements** made by tech companies between "
        f"March 2020 and December 2025, across {df_full['Country'].nunique()} countries. "
        "I wanted to find out three things: when the layoffs happened, who was hit the hardest, "
        "and whether things like a company's funding stage or the money it raised made any difference. "
        "This page gives the big picture. The other pages go into the details."
    )
    with st.expander("What's on each page (a quick map of the dashboard)"):
        st.markdown(
            "- **Overview** (this page): the headline numbers, the timeline and which industries were hit.\n"
            "- **EDA**: exploratory data analysis. Every variable looked at on its own, then in pairs, then several together.\n"
            "- **Research Questions**: my three questions, the charts I used to answer each one, and how I got to the answer.\n"
            "- **Global View**: a world map and a page for each country.\n"
            "- **Company Profiles**: search any company and see its full layoff history next to its industry."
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
    st.caption(
        f"An event is one layoff announcement. \"Workers displaced\" only adds up the {len(base):,} events "
        f"where the company said how many people it let go ({len(base)/len(df_full)*100:.0f}% of them), "
        "so the real number is higher."
    )

    st.markdown("---")

    # --- Monthly timeline ---
    chart_head("T1", "Monthly layoffs, and what was happening in the economy")
    monthly = (
        base.groupby("YearMonth")
        .agg(Total=("Laid_Off","sum"), Events=("Company","count"))
        .reset_index().sort_values("YearMonth")
    )

    fig = go.Figure()
    for start, end, color, label in [
        ("2020-03","2020-12","rgba(239,68,68,0.10)",   "COVID shock"),
        ("2021-01","2022-02","rgba(34,197,94,0.10)",   "Cheap money (ZIRP)"),
        ("2022-03","2023-12","rgba(249,115,22,0.15)",  "Rate hikes"),
        ("2024-01","2025-12","rgba(139,92,246,0.10)",  "AI restructuring"),
    ]:
        fig.add_vrect(x0=start, x1=end, fillcolor=color, line_width=0,
                      annotation_text=label, annotation_position="top left",
                      annotation_font_size=11, annotation_font_color=P["muted"])
    fig.add_trace(go.Bar(
        x=monthly["YearMonth"], y=monthly["Total"], marker_color=ACCENT, name="Laid off",
        customdata=monthly["Events"],
        hovertemplate="<b>%{x|%b %Y}</b><br>%{y:,} people laid off<br>%{customdata} announcements<extra></extra>"
    ))
    # Diamonds along the top: hover them to read what happened on that date
    events = [
        ("2020-03-15", "15 Mar 2020: the Fed cuts interest rates to 0 to 0.25%. ZIRP begins."),
        ("2022-03-16", "16 Mar 2022: first rate hike, +0.25 percentage points (25 bps)."),
        ("2022-11-30", "30 Nov 2022: ChatGPT is released."),
        ("2023-07-26", "26 Jul 2023: last hike, rates reach 5.25 to 5.50%. Total rise: 525 bps."),
        ("2024-09-18", "18 Sep 2024: the Fed starts cutting rates again (by 50 bps)."),
    ]
    top_y = monthly["Total"].max() * 1.1
    fig.add_trace(go.Scatter(
        x=[e[0] for e in events], y=[top_y] * len(events), mode="markers+text",
        marker=dict(symbol="diamond", size=13, color=ACCENT2, line=dict(width=1, color=P["bg"])),
        text=["1", "2", "3", "4", "5"], textposition="top center",
        textfont=dict(color=ACCENT2, size=11), name="Key dates",
        hovertext=[e[1] for e in events], hovertemplate="%{hovertext}<extra></extra>",
    ))
    fig.update_layout(template=T, height=460, xaxis_title=None,
                      yaxis_title="People laid off that month", yaxis_range=[0, top_y * 1.22],
                      hovermode="closest", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    chart_guide(
        "Bar chart over time, with shaded periods and markers for key dates",
        x="Month, from March 2020 to December 2025",
        y="Total number of people laid off in that month, adding up every announcement",
        colour="Each shaded band is one of the four periods explained below. "
               "The numbered diamonds are key dates (hover them to read what happened).",
        why="Before looking at any company or country, I wanted to see when layoffs happened and "
            "whether the big waves line up with things that happened in the wider economy.",
    )

    # The four periods, with the dates they started
    st.markdown("##### The four periods, explained")
    st.markdown(
        '<div class="tl">'
        '<div class="tl-card" style="--c:#E0525E"><div class="when">Mar to Dec 2020</div>'
        '<div class="name">COVID shock</div>'
        '<span class="date">11 Mar 2020</span>The WHO declares COVID-19 a pandemic. '
        '<span class="date">15 Mar 2020</span>The US Federal Reserve (the "Fed", the US central bank) '
        'cuts its interest rate to almost zero. Travel, ride-hailing and events companies '
        'cut staff straight away because their customers vanished overnight.</div>'
        '<div class="tl-card" style="--c:#3BB273"><div class="when">2021 to Feb 2022</div>'
        '<div class="name">Cheap money (ZIRP)</div>'
        'ZIRP stands for <b>zero interest-rate policy</b>. With rates near 0%, borrowing was almost free, '
        'so investors poured money into tech and companies hired a lot. Only 14 layoff events were recorded '
        'in the whole of 2021, the quietest year by far.</div>'
        '<div class="tl-card" style="--c:#F08A3E"><div class="when">Mar 2022 to 2023</div>'
        '<div class="name">The rate hikes</div>'
        '<span class="date">16 Mar 2022</span>The Fed raises rates for the first time, by 25 bps. '
        'It raised them 11 times in total, until '
        '<span class="date">26 Jul 2023</span>when they reached 5.25 to 5.50%. '
        'That is a rise of <b>525 bps</b>. A <b>basis point (bp)</b> is one hundredth of a percentage point, '
        'so 25 bps = 0.25% and 525 bps = 5.25%. Money got expensive, investors stopped funding loss-making '
        'companies, and layoffs exploded. January 2023 is the worst month in the data.</div>'
        '<div class="tl-card" style="--c:#8B7CF6"><div class="when">2024 to 2025</div>'
        '<div class="name">AI restructuring</div>'
        '<span class="date">30 Nov 2022</span>ChatGPT is released, and companies start moving money into AI. '
        '<span class="date">18 Sep 2024</span>The Fed starts cutting rates again. You would expect layoffs '
        'to calm down, but 2025 is actually the biggest year in the data. Big firms like Amazon and Intel '
        'cut thousands of jobs while saying they were reorganising around AI and efficiency.</div>'
        '</div>', unsafe_allow_html=True)

    insight(
        "Layoffs follow the economy quite closely. They almost stop in 2021 when money was cheap, "
        "then jump as soon as the Fed starts raising rates in March 2022. What surprised me is that "
        "they don't fall back once rates start coming down in late 2024. That makes me think the "
        "2024 to 2025 layoffs have a different cause, and AI is the most likely one.",
        label="What I take from it",
    )

    # --- Annual summary table ---
    st.markdown("---")
    chart_head("T2", "Annual summary")
    ann = (
        df_full.dropna(subset=["Laid_Off"])
        .groupby("Year")
        .agg(Events=("Company","count"), Displaced=("Laid_Off","sum"),
             Avg=("Laid_Off","mean"), Median=("Laid_Off","median"))
        .reset_index()
    )
    ann["Change"] = ann["Displaced"].pct_change() * 100
    def _arrow(v):
        if pd.isna(v): return "–"
        cls, sym = ("up", "▲") if v > 0 else ("down", "▼")
        return f'<span class="{cls}">{sym} {abs(v):,.0f}%</span>'
    tbl = pd.DataFrame({
        "Year":                 ann["Year"].astype(int),
        "Events":               ann["Events"].map("{:,}".format),
        "Total Displaced":      ann["Displaced"].map("{:,.0f}".format),
        "Change vs Last Year":  ann["Change"].map(_arrow),
        "Average per Event":    ann["Avg"].map("{:,.0f}".format),
        "Median per Event":     ann["Median"].map("{:,.0f}".format),
    })
    html_table(tbl)
    st.caption(
        "Only events with a reported headcount are counted here. The average is pulled up by a few huge "
        "layoffs, so I added the median (the middle value) as well, which is closer to a typical layoff. "
        "A red ▲ means more people were laid off than the year before, a green ▼ means fewer."
    )

    # --- Industry treemap ---
    st.markdown("---")
    chart_head("T3", "Which industries lost the most jobs?")
    d_tree  = clean_industry(df_full.dropna(subset=["Laid_Off"]))
    ind_sum = d_tree.groupby("Industry")["Laid_Off"].sum().reset_index()
    ind_sum.columns = ["Industry","Total"]
    fig = px.treemap(ind_sum, path=["Industry"], values="Total",
                     color="Total", color_continuous_scale=SEQ, template=T)
    fig.update_traces(
        texttemplate="<b>%{label}</b><br>%{value:,}", textfont_size=12,
        hovertemplate="<b>%{label}</b><br>%{value:,} people laid off<br>"
                      "%{percentRoot:.1%} of all layoffs<br><i>Click for details</i><extra></extra>",
        root_color="rgba(0,0,0,0)", marker_line_color=P["surface"], marker_line_width=2,
        pathbar_visible=False, marker_pad=dict(t=0, l=0, r=0, b=0),
    )
    fig.update_layout(height=460, coloraxis_showscale=False, margin=dict(l=0, r=0, t=0, b=0))
    picked = st.plotly_chart(fig, use_container_width=True, on_select="rerun",
                             selection_mode="points", key="treemap_pick")
    chart_guide(
        "Treemap (a rectangle split into boxes)",
        extra="There are no axes. Each box is one industry, and its <b>area</b> is how many people that "
              "industry laid off in total. Darker boxes also mean more people. <b>Click any box</b> to open a "
              "close-up of that sector below.",
        why="A treemap shows the share of the total at a glance, which is hard to read from a long bar chart "
            "with 48 industries.",
    )

    # Which box was clicked? (default: the biggest one)
    pts = (picked or {}).get("selection", {}).get("points", []) if picked else []
    sector = pts[0].get("label") if pts else ind_sum.sort_values("Total", ascending=False)["Industry"].iloc[0]
    if not pts:
        st.caption(f"Showing **{sector}** because it is the biggest box. Click another box to switch.")
    col_card, col_spark = st.columns([3, 2])
    with col_card:
        by_year = sector_card(sector, clean_industry(df_full))
    with col_spark:
        yrs = by_year.reindex(range(2020, 2026), fill_value=0).reset_index()
        yrs.columns = ["Year", "Laid off"]
        fig = px.bar(yrs, x="Year", y="Laid off", template=T, color_discrete_sequence=[ACCENT],
                     text="Laid off")
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False,
                          hovertemplate="%{x}: %{y:,} laid off<extra></extra>")
        fig.update_layout(height=330, title=f"{sector}: layoffs per year", yaxis_title=None,
                          margin=dict(t=50, b=30))
        fig.update_xaxes(dtick=1, tickformat="d")
        st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2: EDA (exploratory data analysis)
# ══════════════════════════════════════════════════════════════════════════════
def page_analysis():
    st.title("Exploratory Data Analysis (EDA)")
    st.markdown(
        "EDA is the step where you look at the data from lots of angles before trying to prove anything. "
        "I split it into three tabs: one variable at a time, two variables together, and three or more together. "
        f"Right now the charts use **{len(df):,}** events (you can change this with the sidebar filters)."
    )
    with st.expander("Terms used on this page"):
        terms_box([
            ("Distribution", "How the values are spread out: where most of them sit, and how far the rest stretch."),
            ("Median", "The middle value when you line everything up from smallest to largest. Unlike the average, one huge layoff doesn't move it much."),
            ("Skewed", "Lopsided. Here it means most values are small, with a long tail of a few very big ones."),
            ("Log scale", "An axis where each step is 10 times the last (10, 100, 1,000...). It lets tiny and huge values fit on one chart."),
            ("Correlation (r)", "A number from -1 to +1 that says how closely two things move together. 0 means no link, +1 a perfect upward line."),
            ("p-value", "How likely you would see a pattern this strong by pure chance. Below 0.05 is usually called significant."),
        ] + STAGE_TERMS)
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["Univariate (one variable)", "Bivariate (two variables)",
                                "Multivariate (three or more)"])

    # ══ UNIVARIATE ════════════════════════════════════════════════════════════
    with tab1:
        st.markdown("#### One variable at a time")
        st.caption("Before comparing anything, I wanted to know what each column looks like on its own: "
                   "its typical value, how spread out it is, and whether there are any odd values.")

        # U1: Layoff size distribution
        chart_head("U1", "Most layoffs are small, but a few huge ones make up most of the total")
        col1, col2 = st.columns(2)
        d_u1 = df.dropna(subset=["Laid_Off"])
        d_u1 = d_u1[d_u1["Laid_Off"] > 0]

        with col1:
            st.caption("Normal scale")
            fig = px.histogram(d_u1, x="Laid_Off", nbins=60, template=T,
                               color_discrete_sequence=[ACCENT],
                               labels={"Laid_Off":"People laid off in one event"})
            fig.update_layout(height=280, showlegend=False, yaxis_title="Number of events")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.caption("Log scale (each step is 10 times bigger)")
            d_log = d_u1.copy()
            d_log["log10_LaidOff"] = np.log10(d_log["Laid_Off"])
            fig = px.histogram(d_log, x="log10_LaidOff", nbins=50, template=T,
                               color_discrete_sequence=[ACCENT2],
                               labels={"log10_LaidOff":"People laid off in one event"})
            fig.update_xaxes(tickvals=[1, 2, 3, 4, 5],
                             ticktext=["10", "100", "1,000", "10,000", "100,000"])
            fig.update_layout(height=280, showlegend=False, yaxis_title="Number of events")
            st.plotly_chart(fig, use_container_width=True)

        chart_guide(
            "Histogram (shown twice, on two different scales)",
            x="How many people were laid off in a single event. Each bar covers a range of sizes.",
            y="How many layoff events fall into that range",
            colour="Only used to tell the two versions apart",
            extra="On the normal scale almost everything is squashed into the first bar, because a few "
                  "events of 10,000+ stretch the axis. The log scale spreads the small events out so you can see them.",
            why="This is the main number in the dataset, so I needed to know what a typical layoff looks like "
                "before using it anywhere else.",
        )
        if not d_u1.empty:
            s = d_u1["Laid_Off"].sort_values(ascending=False)
            top5 = s.head(max(1, int(len(s) * 0.05))).sum() / s.sum() * 100
            insight(
                f"The median layoff is only <b>{s.median():,.0f} people</b>, and "
                f"<b>{(s < 500).mean()*100:.0f}%</b> of events are under 500. But the biggest 5% of events "
                f"account for <b>{top5:.0f}%</b> of everyone laid off. On the log scale the shape looks "
                "like a hill centred around 100, which is called log-normal. So when I say \"layoffs were "
                "big in 2025\", it is really a handful of giant companies driving that.",
                live=True,
            )

        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            # U2: % workforce histogram with severity bands
            chart_head("U2", "How deep were the cuts?")
            d_u2 = df.dropna(subset=["Percentage"])
            med  = d_u2["Percentage"].median() if not d_u2.empty else 0
            fig  = go.Figure()
            bands = [(0,10,BANDS[0],"Under 10%: a trim"),
                     (10,25,BANDS[1],"10 to 25%: moderate"),
                     (25,50,BANDS[2],"25 to 50%: severe"),
                     (50,100.1,BANDS[3],"50 to 100%: near or total shutdown")]
            for lo, hi, clr, lbl in bands:
                sub = d_u2[(d_u2["Percentage"] >= lo) & (d_u2["Percentage"] < hi)]
                fig.add_trace(go.Histogram(
                    x=sub["Percentage"], nbinsx=15, name=lbl,
                    marker_color=clr, marker_line_color=P["bg"], marker_line_width=0.5
                ))
            fig.add_vline(x=med, line_dash="dash", line_color=ACCENT2,
                          annotation_text=f"Median: {med:.0f}%", annotation_position="top right")
            fig.update_layout(barmode="stack", template=T, height=340,
                              xaxis_title="% of the workforce laid off", yaxis_title="Number of events",
                              legend=dict(font_size=10, orientation="h", y=-0.32))
            st.plotly_chart(fig, use_container_width=True)
            chart_guide(
                "Histogram split into coloured bands",
                x="Share of the company's staff that was let go (0 to 100%)",
                y="Number of layoff events",
                colour="Four severity bands I defined myself, from a small trim to a full shutdown. "
                       "The dashed line is the median.",
                why="The number of people laid off depends on how big the company is. The % shows how "
                    "serious the cut was for that company, so it lets me compare a 20-person startup with Google.",
            )

        with col2:
            # U3: Funding stage
            chart_head("U3", "Which funding stages show up most?")
            d_u3    = clean_stage(df)
            s_count = d_u3["Stage"].value_counts().reset_index()
            s_count.columns = ["Stage","Count"]
            s_count = s_count.sort_values("Count")
            fig = px.bar(s_count, x="Count", y="Stage", orientation="h", template=T,
                         color="Count", color_continuous_scale=SEQ,
                         labels={"Count":"Number of events"})
            fig.update_layout(height=max(340, 26 * len(s_count)), showlegend=False,
                              coloraxis_showscale=False, margin=dict(l=140))
            st.plotly_chart(fig, use_container_width=True)
            chart_guide(
                "Horizontal bar chart",
                x="Number of layoff events",
                y="Funding stage of the company at the time (rows marked Unknown are removed)",
                colour="Darker bars just repeat the length, to make the big ones stand out",
                why="Funding stage is the main variable in my first research question, so I needed to check "
                    "how many events each stage has before comparing them. Stages with very few events give "
                    "shaky results.",
            )

        if not d_u2.empty and not s_count.empty:
            shares = [((d_u2["Percentage"] >= lo) & (d_u2["Percentage"] < hi)).mean() * 100 for lo, hi, _, _ in bands]
            top_stage = s_count.iloc[-1]
            insight(
                f"<b>Depth of cuts (left):</b> most layoffs are moderate. {shares[0]:.0f}% are under 10% and "
                f"{shares[1]:.0f}% are between 10 and 25%. But there is a second bump right at 100%: "
                f"<b>{(d_u2['Percentage'] == 100).sum()}</b> companies shut down completely. "
                f"<b>Funding stage (right):</b> <b>{top_stage['Stage']}</b> companies have the most events "
                f"({top_stage['Count']:,}). Listed companies have to announce layoffs publicly, so they are "
                "easier to record than small startups, which is a bias in the data worth remembering.",
                live=True,
            )
        with st.expander("What do the funding stages mean?"):
            terms_box(STAGE_TERMS + [
                ("Acquired / Subsidiary", "The company had been bought by, or is part of, a bigger company."),
            ])

        st.markdown("---")

        # U4: Industry breakdown
        chart_head("U4", "Which industries announce layoffs most often?")
        d_u4   = clean_industry(df)
        max_n  = d_u4["Industry"].nunique()
        if max_n > 5:
            n = st.slider("Number of industries to show:", 5, max_n, min(15, max_n), key="u4")
        else:
            n = max(max_n, 1)   # too few industries in the filter for a slider, so show them all
        ind_df = d_u4["Industry"].value_counts().head(n).reset_index()
        ind_df.columns = ["Industry","Count"]
        ind_df = ind_df.sort_values("Count")

        fig = px.bar(ind_df, x="Count", y="Industry", orientation="h", template=T,
                     color="Count", color_continuous_scale=SEQ,
                     labels={"Count":"Number of events"})
        fig.update_layout(height=max(360, n * 28), showlegend=False,
                          coloraxis_showscale=False, margin=dict(l=160))
        st.plotly_chart(fig, use_container_width=True)
        chart_guide(
            "Horizontal bar chart with a slider",
            x="Number of layoff events (announcements), not people",
            y="Industry, sorted with the most frequent at the top",
            colour="Darker = more events",
            extra="Industries with fewer than 3 events are removed, because some labels in the raw data are "
                  "typos or one-off oddities.",
            why="The treemap on the Overview counts people. This counts announcements. Comparing the two shows "
                "whether an industry has lots of small layoffs or a few big ones.",
        )
        if len(ind_df) >= 3:
            t3 = ind_df.sort_values("Count", ascending=False).head(3)
            insight(
                f"<b>{t3.iloc[0]['Industry']}</b> has the most announcements ({t3.iloc[0]['Count']}), followed by "
                f"{t3.iloc[1]['Industry']} and {t3.iloc[2]['Industry']}. Finance is high because a lot of small "
                "fintech startups were funded during the cheap-money years and later had to cut back. It is "
                "interesting that Finance is near the top here but not in the treemap: it had many layoffs, "
                "but mostly small ones.",
                live=True,
            )

    # ══ BIVARIATE ═════════════════════════════════════════════════════════════
    with tab2:
        st.markdown("#### Two variables together")
        st.caption("Now I put pairs of columns side by side to see how one changes when the other does: "
                   "over time, across groups, or as a correlation.")

        # B1: Timeline by industry
        chart_head("B1", "Every industry went quiet in 2021 and woke up together in 2022")
        d_b1     = clean_industry(df).dropna(subset=["Laid_Off","Date_layoffs"])
        n_top_b1 = st.slider("Number of industries to show:", 3, 10, 7, key="b1")
        top_i    = d_b1.groupby("Industry")["Laid_Off"].sum().nlargest(n_top_b1).index
        d_b1     = d_b1[d_b1["Industry"].isin(top_i)].copy()
        d_b1["YM"] = d_b1["Date_layoffs"].dt.to_period("M").astype(str)
        mi = d_b1.groupby(["YM","Industry"])["Laid_Off"].sum().reset_index().sort_values("YM")
        fig = px.line(mi, x="YM", y="Laid_Off", color="Industry", template=T,
                      color_discrete_sequence=COL,
                      labels={"Laid_Off":"People laid off","YM":"Month"})
        fig.update_layout(height=400, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)
        chart_guide(
            "Multi-line chart (one line per industry)",
            x="Month",
            y="People laid off in that industry in that month",
            colour="One colour per industry. Click a name in the legend to hide it, double-click to show only that one.",
            why="The Overview shows the total. This splits it up, so I can see whether one industry started "
                "the wave or whether they all moved at the same time.",
        )
        insight(
            "All the lines are flat in 2021, so cheap money kept every industry calm, not just a few. From 2022 "
            "almost all of them rise at once, which points to one shared cause (the rate hikes). Also, some lines "
            "like Hardware and Software Development only start in 2023. I think that is because of how the source "
            "labelled companies, not because they had no layoffs before."
        )

        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            # B2: Stage vs % (box plot)
            chart_head("B2", "Younger companies cut a bigger share of staff")
            d_b2 = clean_stage(df).dropna(subset=["Percentage"])
            so   = [s for s in STAGE_LADDER if s in d_b2["Stage"].unique()]
            d_b2 = d_b2[d_b2["Stage"].isin(so)]
            fig  = px.box(d_b2, x="Stage", y="Percentage", template=T,
                          category_orders={"Stage":so},
                          color="Stage", color_discrete_sequence=COL,
                          labels={"Percentage":"% of workforce laid off", "Stage":"Funding stage"})
            fig.update_layout(height=420, showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)
            chart_guide(
                "Box plot",
                x="Funding stage, from youngest (Seed) on the left to most mature (Post-IPO) on the right",
                y="% of workforce laid off in each event",
                colour="Just separates the stages",
                extra="The line inside the box is the <b>median</b>. The box holds the middle half of the events. "
                      "The whiskers show the usual range and dots are unusual events (outliers).",
                why="A box plot lets me compare the whole spread of several groups in one picture, not just their averages.",
            )

        with col2:
            # B3: Funds vs laid off (log-log scatter)
            chart_head("B3", "More money raised, bigger layoffs (but only a weak link)")
            d_b3 = df.dropna(subset=["Money_Raised","Laid_Off"])
            d_b3 = d_b3[(d_b3["Money_Raised"] > 0) & (d_b3["Laid_Off"] > 0)]
            r = np.nan
            if len(d_b3) > 2:
                lx, ly = np.log10(d_b3["Money_Raised"]), np.log10(d_b3["Laid_Off"])
                slope, intercept, r, p_b3, _ = stats.linregress(lx, ly)
                xl = np.linspace(lx.min(), lx.max(), 100)
                fig = px.scatter(d_b3, x="Money_Raised", y="Laid_Off",
                                 color="Industry", hover_name="Company",
                                 log_x=True, log_y=True, template=T,
                                 color_discrete_sequence=COL,
                                 labels={"Money_Raised":"Money raised ($ millions)","Laid_Off":"People laid off"})
                fig.add_trace(go.Scatter(
                    x=10**xl, y=10**(slope*xl+intercept), mode="lines",
                    line=dict(color=P["text"], dash="dash", width=1.5),
                    name=f"Best-fit line, r = {r:.2f}"
                ))
                fig.update_layout(height=420, showlegend=False)
                fig.update_xaxes(dtick=1); fig.update_yaxes(dtick=1)
                st.plotly_chart(fig, use_container_width=True)
                p_txt = "p < 0.001" if p_b3 < 0.001 else f"p = {p_b3:.3f}"
                st.caption(f"Correlation on the log scale: r = {r:.2f}, {p_txt}, based on {len(d_b3):,} events.")
            chart_guide(
                "Scatter plot on log scales, with a best-fit line",
                x="Total money the company had raised from investors, in $ millions (log scale)",
                y="People laid off in the event (log scale)",
                colour="Industry (hover a dot to see the company)",
                extra="The dashed line is the straight line that fits the dots best (OLS, ordinary least squares).",
                why="It tests a common belief: that well-funded companies are safer. It is also the first step of "
                    "my second research question.",
            )

        if not d_b2.empty:
            meds = d_b2.groupby("Stage")["Percentage"].median()
            first, last = so[0], so[-1]
            text = (f"<b>Stage vs % cut (left):</b> the median cut falls from <b>{meds[first]:.0f}%</b> at "
                    f"{first} to <b>{meds[last]:.0f}%</b> at {last}. Most Seed companies that lay people off "
                    "simply close. Series B to D have the tallest boxes, so mid-sized startups vary the most. ")
            if pd.notna(r):
                text += (f"<b>Money vs people laid off (right):</b> the dots drift upwards, r = {r:.2f}. That is a "
                         "weak positive link. Companies that raised more money tend to be bigger, so they have more "
                         "people to lay off. It does not mean money causes layoffs.")
            insight(text, live=True)

        st.markdown("---")

        # B4: Company size before/after
        chart_head("B4", "How much did the typical company shrink?")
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
                              yaxis_title="Median headcount (log scale)", xaxis_tickangle=-30,
                              legend=dict(orientation="h", y=1.08))
            fig.update_yaxes(type="log", dtick=1)
            st.plotly_chart(fig, use_container_width=True)
            chart_guide(
                "Grouped bar chart",
                x="Industry (only those with at least 10 companies reporting both sizes)",
                y="Median number of employees, on a log scale so small and large industries both fit",
                colour="First colour = headcount before the layoff, second colour = after. "
                       "The label on top is the % change.",
                why="It turns layoff numbers into something easy to picture: how much smaller the typical "
                    "company got.",
            )
            big  = paired.iloc[0]
            deep = paired.loc[paired["Change"].idxmin()]
            if len(paired) == 1:
                text = (f"Only <b>{big['Industry']}</b> has enough data in this filter: its median company "
                        f"went from {big['Size_Before']:,.0f} to {big['Size_After']:,.0f} staff "
                        f"({big['Change']:.0f}%).")
            else:
                text = (f"<b>{big['Industry']}</b> firms are the biggest here (median {big['Size_Before']:,.0f} staff) "
                        f"and shrink by {abs(big['Change']):.0f}%. <b>{deep['Industry']}</b> shrinks the most "
                        f"({abs(deep['Change']):.0f}%). The typical industry shrinks by "
                        f"{abs(paired['Change'].median()):.0f}%.")
            insight(text, live=True)

    # ══ MULTIVARIATE ══════════════════════════════════════════════════════════
    with tab3:
        st.markdown("#### Three or more variables together")
        st.caption("Some patterns only show up when you look at several things at once, "
                   "for example industry and year and size together.")

        # M1: Industry x Year heatmap
        chart_head("M1", "Each industry had its own bad year")
        d_m1 = clean_industry(df).dropna(subset=["Laid_Off"])
        piv  = d_m1.groupby(["Industry","Year"])["Laid_Off"].sum().reset_index()
        tbl  = piv.pivot(index="Industry", columns="Year", values="Laid_Off").fillna(0)
        tbl["_tot"] = tbl.sum(axis=1)
        tbl  = tbl.sort_values("_tot", ascending=False).head(15).drop("_tot", axis=1)
        tbl.columns = [str(int(c)) for c in tbl.columns]
        fig  = px.imshow(tbl, color_continuous_scale="YlOrRd",
                         text_auto=",.0f", labels=dict(color="People laid off", x="Year", y="Industry"),
                         aspect="auto", template=T)
        fig.update_layout(height=480)
        st.plotly_chart(fig, use_container_width=True)
        chart_guide(
            "Heatmap (a grid of coloured cells)",
            x="Year",
            y="Industry (the 15 with the most people laid off, biggest at the top)",
            colour="Cell colour = people laid off in that industry that year. Pale yellow is low, dark red is "
                   "high. The number in each cell is the exact count.",
            why="It shows three things at once (industry, year and size) and makes it easy to spot which "
                "industry peaked when.",
        )
        insight(
            "Transportation was hit first, in 2020, when travel stopped. Consumer and Retail peak in 2022 to 2023, "
            "after the online shopping boom ended. Finance stays high from 2022 to 2024 because it depends so "
            "much on interest rates. Hardware, Software Development, E-commerce and IT Services only appear from "
            "2023 or 2025 but they are huge, which matches the AI period. The 2021 column is nearly empty everywhere."
        )

        st.markdown("---")

        # M2: Bubble chart
        chart_head("M2", "Money, layoffs, size and industry on one chart")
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
                          labels={"Money_Raised":"Money raised ($ millions)","Laid_Off":"People laid off"})
        fig.update_layout(height=460)
        fig.update_xaxes(dtick=1); fig.update_yaxes(dtick=1)
        st.plotly_chart(fig, use_container_width=True)
        chart_guide(
            "Bubble chart (a scatter plot where dot size means something)",
            x="Money raised in $ millions (log scale)",
            y="People laid off in the event (log scale)",
            colour="Industry (the 10 biggest)",
            size="How many employees the company had before the layoff",
            why="It adds company size and industry to the B3 scatter, so I can check whether the big layoffs "
                "are just big companies.",
        )
        insight(
            "The big bubbles sit in the top right: large, well-funded companies make the largest layoffs. Small "
            "bubbles sit lower down, even when they raised a lot of money. So company size explains the number "
            "laid off better than money raised does. Hover any bubble to see the company, stage and % cut."
        )

        st.markdown("---")

        # M3: Parallel coordinates
        chart_head("M3", "Following each layoff across five variables")
        stage_map = {s: i + 1 for i, s in enumerate(STAGE_LADDER)}
        d_m3 = clean_stage(clean_industry(df)).dropna(
            subset=["Money_Raised","Laid_Off","Percentage","Size_Before"])
        d_m3 = d_m3[(d_m3["Money_Raised"]>0)&(d_m3["Laid_Off"]>0)&(d_m3["Size_Before"]>0)]
        d_m3 = d_m3[d_m3["Stage"].isin(stage_map)].copy()
        d_m3["Stage_num"] = d_m3["Stage"].map(stage_map)

        fig = go.Figure(go.Parcoords(
            line=dict(color=d_m3["Percentage"], colorscale="RdYlGn_r",
                      showscale=True, cmin=0, cmax=100,
                      colorbar=dict(title="% cut", len=0.7)),
            dimensions=[
                dict(label="Stage", values=d_m3["Stage_num"],
                     tickvals=list(stage_map.values()), ticktext=list(stage_map.keys())),
                dict(label="Money raised ($M)", values=np.log10(d_m3["Money_Raised"]+1),
                     tickvals=[1,2,3,4,5], ticktext=["10","100","1K","10K","100K"]),
                dict(label="Laid off", values=np.log10(d_m3["Laid_Off"]+1),
                     tickvals=[1,2,3,4], ticktext=["10","100","1K","10K"]),
                dict(label="Company size", values=np.log10(d_m3["Size_Before"]+1),
                     tickvals=[1,2,3,4,5], ticktext=["10","100","1K","10K","100K"]),
                dict(label="% cut", values=d_m3["Percentage"], range=[0,100]),
            ]
        ))
        fig.update_layout(height=480, template=T, margin=dict(l=80, r=60, t=70, b=30), font=dict(size=12))
        st.plotly_chart(fig, use_container_width=True)
        chart_guide(
            "Parallel coordinates",
            extra="Each vertical line is one variable, and each coloured line is one layoff event that "
                  "joins up its values on all five. <b>Drag up or down along any axis</b> to keep only the "
                  "events in that range (click the axis again to clear it).",
            colour="% of staff cut: green = small cut, yellow = middle, red = large cut",
            why="It is the only chart here that shows five variables at once, and the dragging makes it a "
                "filter you can play with during the presentation.",
        )
        insight(
            "Most red lines start at the Seed and Series A end of the Stage axis and finish low on the Laid off "
            "axis: small young companies cutting most of their staff. Green lines come from the Post-IPO end and "
            "go high on Laid off and Company size: big firms cutting a small share but a lot of people. "
            "Try dragging on the % cut axis between 80 and 100 to see only the near-shutdowns."
        )

        # Statistical summary
        st.markdown("---")
        chart_head("M4", "Summary statistics")
        d_s = df.dropna(subset=["Laid_Off"])
        d_p = df.dropna(subset=["Percentage"])
        if not d_s.empty:
            rows = [
                ("Layoff events in this view",           f"{len(df):,}"),
                ("Total people laid off",                f"{int(d_s['Laid_Off'].sum()):,}"),
                ("Median people per event",              f"{d_s['Laid_Off'].median():,.0f}"),
                ("Average people per event",             f"{d_s['Laid_Off'].mean():,.0f}"),
                ("Largest single event",
                 f"{int(d_s['Laid_Off'].max()):,} ({d_s.loc[d_s['Laid_Off'].idxmax(),'Company']})"),
                ("Median % of staff cut",                f"{d_p['Percentage'].median():.1f}%" if not d_p.empty else "n/a"),
                ("Average % of staff cut",               f"{d_p['Percentage'].mean():.1f}%" if not d_p.empty else "n/a"),
                ("Complete shutdowns (100% cut)",        f"{(df['Percentage']==100).sum()} events"),
                ("USA share of people laid off",
                 f"{d_s[d_s['Country']=='USA']['Laid_Off'].sum() / d_s['Laid_Off'].sum() * 100:.1f}%"),
            ]
            html_table(pd.DataFrame(rows, columns=["Measure", "Value"]))
            st.caption("The average is much bigger than the median because a few very large layoffs pull it up. "
                       "That is why I mostly use the median on this dashboard.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3: RESEARCH QUESTIONS
# ══════════════════════════════════════════════════════════════════════════════
RQ_INFO = {
    "RQ1": dict(short="Does being a more mature company protect you from deep cuts?",
                tag="Question 1 · Company maturity",
                sub="Startups and big listed companies both lay people off, but do they do it in the same way? "
                    "I look at the <b>share</b> of staff cut and the <b>number</b> of people cut separately, "
                    "because they can tell very different stories.",
                chips=["Funding stage", "% of staff cut", "People laid off"]),
    "RQ2": dict(short="Does raising more money protect a company?",
                tag="Question 2 · Money raised",
                sub="People often assume a company with lots of investor money has a safety net. "
                    "If that's true, companies that raised more should make smaller cuts. I test that here.",
                chips=["Money raised ($M)", "% of staff cut", "People laid off", "Funding stage"]),
    "RQ3": dict(short="Did layoffs hit every part of the world at the same time?",
                tag="Question 3 · Geography and timing",
                sub="If one global cause (like US interest rates) drove the layoffs, every region should speed up "
                    "at the same time. If local problems drove them, each region would have its own timing.",
                chips=["Continent", "Country", "Year", "Industry"]),
}

def _rq_go(step):
    """Previous / Next buttons: move the question picker one step."""
    keys = list(RQ_INFO)
    cur  = st.session_state.get("rq_pick", "RQ1")
    st.session_state["rq_pick"] = keys[(keys.index(cur) + step) % len(keys)]

def rq_hero(key):
    i = RQ_INFO[key]
    num = key[-1]
    chips = "".join(f'<span class="chip">{c}</span>' for c in i["chips"])
    st.markdown(
        f'<div class="rq-hero" style="--c:var(--rq{num})"><div class="ghost">0{num}</div>'
        f'<div class="tag">{i["tag"]}</div><div class="q">{i["short"]}</div>'
        f'<div class="sub">{i["sub"]}</div><div class="chips">Variables used: {chips}</div></div>',
        unsafe_allow_html=True)

def evidence_trail(num, steps):
    """Four boxes in a row: what I asked, what I expected, what I found, my answer."""
    heads = ["The question", "What I expected", "What the charts show", "So the answer is"]
    boxes = "".join(f'<div class="step"><div class="n">{k+1}</div><div class="h">{heads[k]}</div>{s}</div>'
                    for k, s in enumerate(steps))
    st.markdown(f'<div class="trail" style="--c:var(--rq{num})">{boxes}</div>', unsafe_allow_html=True)

def section(title):
    st.markdown(f"##### {title}")


def page_research():
    st.title("Research Questions")
    st.markdown(
        "Before building the charts I wrote down three questions I wanted the data to answer. "
        "Pick one below. For each question I say what I expected, show the charts I used to check it, "
        "and walk through how I got from the charts to the answer."
    )

    if st.session_state.get("rq_pick") not in RQ_INFO:
        st.session_state["rq_pick"] = "RQ1"
    rq = st.radio("Choose a research question", list(RQ_INFO), key="rq_pick", horizontal=True,
                  format_func=lambda k: RQ_INFO[k]["short"], label_visibility="collapsed")
    num = rq[-1]
    st.markdown(
        f'<div class="rq-progress" style="--c:var(--rq{num});--w:{int(num)/3*100:.0f}%"><span></span></div>'
        f'<div class="rq-progress-label">Question {num} of 3</div>', unsafe_allow_html=True)

    # A new key for each question, so everything inside animates in again when you switch
    with st.container(key=f"rq_stage_{num}"):
        rq_hero(rq)
        if rq == "RQ1":
            _rq1()
        elif rq == "RQ2":
            _rq2()
        else:
            _rq3()

    st.markdown("---")
    b1, _, b2 = st.columns([1, 3, 1])
    b1.button("← Previous question", on_click=_rq_go, args=(-1,), use_container_width=True)
    b2.button("Next question →", on_click=_rq_go, args=(1,), use_container_width=True)


def _rq1():
    d_all = clean_stage(df)
    d = d_all[d_all["Stage"].isin(STAGE_LADDER)].dropna(subset=["Percentage"])
    so = [s for s in STAGE_LADDER if s in d["Stage"].unique()]
    if d.empty or len(so) < 2:
        st.info("Not enough funding stages in your current filter. Widen the sidebar filters to see this question.")
        return
    with st.expander("What do the funding stages mean?"):
        terms_box(STAGE_TERMS)

    section("Step 1: How big is the typical cut at each stage?")
    col1, col2 = st.columns(2)
    with col1:
        md = d.groupby("Stage")["Percentage"].median().reindex(so).reset_index()
        fig = px.bar(md, x="Stage", y="Percentage", template=T, text="Percentage",
                     color="Percentage", color_continuous_scale="RdYlGn_r", range_color=[0, 100],
                     labels={"Percentage":"Median % of staff cut", "Stage":"Funding stage"})
        fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=380, coloraxis_showscale=False, xaxis_tickangle=-30,
                          title="Median % cut by stage")
        st.plotly_chart(fig, use_container_width=True)
        chart_guide("Bar chart",
                    x="Funding stage, youngest on the left, most mature on the right",
                    y="Median % of staff cut",
                    colour="Green = small cut, red = big cut")
    with col2:
        fig = px.violin(d, x="Stage", y="Percentage", box=True, points=False,
                        template=T, color="Stage", color_discrete_sequence=COL,
                        category_orders={"Stage":so},
                        labels={"Percentage":"% of staff cut", "Stage":"Funding stage"})
        fig.update_traces(spanmode="hard")   # stop the shapes running past 0% and 100%
        fig.update_layout(height=380, showlegend=False, xaxis_tickangle=-30, title="Full spread of cuts by stage")
        st.plotly_chart(fig, use_container_width=True)
        chart_guide("Violin plot",
                    x="Funding stage", y="% of staff cut in each event",
                    extra="The width of each shape shows how many events have that % cut (wider = more). "
                          "The small box inside works like a box plot.")

    meds = d.groupby("Stage")["Percentage"].median()
    st.caption("Why both? The bar chart gives one number per stage, which is easy to compare. The violin shows "
               "whether that number is typical or hides a mix of very different cuts.")

    section("Step 2: But who laid off the most people?")
    d3    = d_all[d_all["Stage"].isin(so)].dropna(subset=["Laid_Off"])
    abs_s = d3.groupby("Stage")["Laid_Off"].sum().reindex(so).fillna(0).reset_index()
    fig   = px.bar(abs_s, x="Stage", y="Laid_Off", template=T,
                   color="Laid_Off", color_continuous_scale=SEQ,
                   labels={"Laid_Off":"Total people laid off", "Stage":"Funding stage"}, text="Laid_Off")
    fig.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
    fig.update_layout(height=340, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)
    chart_guide("Bar chart", x="Funding stage", y="Total number of people laid off by companies at that stage",
                colour="Darker = more people",
                why="Step 1 only looks at percentages. This checks whether the same stages also lose the most jobs.")

    post_share = abs_s.set_index("Stage")["Laid_Off"].get(so[-1], 0) / max(abs_s["Laid_Off"].sum(), 1) * 100
    section("How I got to the answer")
    evidence_trail(1, [
        "Do more mature companies make smaller cuts when they lay people off?",
        "If maturity protects a company, the median % cut should go down as you move from Seed to Post-IPO.",
        f"It does. The median cut is <b>{meds[so[0]]:.0f}%</b> at {so[0]} and <b>{meds[so[-1]]:.0f}%</b> at "
        f"{so[-1]}, and it falls fairly steadily in between. But {so[-1]} companies made "
        f"<b>{post_share:.0f}%</b> of all the layoffs in people.",
        "Yes for the share of staff, no for the number of people. Maturity protects a company from being "
        "wiped out, but big mature companies still lose the most jobs.",
    ])
    conclusion(
        "A young startup that lays people off often cuts most of its staff or closes, because it has nothing "
        "to fall back on. A listed company usually cuts around 10%, but 10% of 100,000 people is still 10,000 "
        "jobs. So there are really two kinds of layoffs: startup layoffs, which are about survival and are best "
        "measured in %, and big-company layoffs, which are about cost cutting and are best measured in people. "
        "Using only one of the two measures would miss half the story.", live=True)


def _rq2():
    d = clean_stage(df).dropna(subset=["Money_Raised","Percentage"])
    d = d[d["Money_Raised"] > 0].copy()
    if len(d) < 20:
        st.info("Not enough events with funding data in your current filter. Widen the sidebar filters.")
        return

    section("Step 1: Do companies with more money make smaller cuts?")
    col1, col2 = st.columns(2)
    with col1:
        fig = px.scatter(d, x="Money_Raised", y="Percentage", color="Stage",
                         hover_name="Company", log_x=True, template=T, opacity=0.75,
                         color_discrete_sequence=COL,
                         category_orders={"Stage": STAGE_LADDER + ["Acquired", "Subsidiary"]},
                         labels={"Money_Raised":"Money raised ($ millions, log scale)","Percentage":"% of staff cut"})
        fig.update_layout(height=470, legend=dict(orientation="h", y=-0.28, x=0, title_text=""),
                          title="Every event: money raised vs % cut")
        st.plotly_chart(fig, use_container_width=True)
        chart_guide("Scatter plot (one dot per layoff event)",
                    x="Total money raised in $ millions, log scale",
                    y="% of staff cut", colour="Funding stage")
    with col2:
        d["Quartile"], edges = pd.qcut(d["Money_Raised"], q=4, labels=False, retbins=True, duplicates="drop")
        names = [f"Q{k+1}<br>${edges[k]:,.0f}M to ${edges[k+1]:,.0f}M" for k in range(len(edges) - 1)]
        qd = d.groupby("Quartile")["Percentage"].median().reset_index()
        qd["Group"] = qd["Quartile"].map(lambda k: names[int(k)])
        fig = px.bar(qd, x="Group", y="Percentage", template=T, text="Percentage",
                     color="Percentage", color_continuous_scale="RdYlGn_r", range_color=[0, 50],
                     labels={"Percentage":"Median % of staff cut", "Group":"Money raised group"})
        fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(height=470, coloraxis_showscale=False, title="Median % cut by money group")
        st.plotly_chart(fig, use_container_width=True)
        chart_guide("Bar chart of quartiles",
                    x="Companies split into four equal-sized groups by money raised (Q1 = least, Q4 = most)",
                    y="Median % of staff cut in each group", colour="Green = small cut, red = big cut",
                    extra="The scatter on the left is too crowded to read a trend from. Grouping makes the trend clear.")

    r_pct, p_pct = stats.pearsonr(np.log10(d["Money_Raised"]), d["Percentage"])
    d3 = df.dropna(subset=["Money_Raised","Laid_Off"])
    d3 = d3[(d3["Money_Raised"]>0)&(d3["Laid_Off"]>0)]
    r_abs, p_abs = stats.pearsonr(np.log10(d3["Money_Raised"]), np.log10(d3["Laid_Off"])) if len(d3) > 2 else (np.nan, np.nan)
    a, b, c = st.columns(3)
    a.metric("Money vs % cut (r)", f"{r_pct:.2f}", "negative = more money, smaller % cut",
             delta_color="off", delta_arrow="off")
    b.metric("Money vs people laid off (r)", f"{r_abs:.2f}", "positive = more money, more people",
             delta_color="off", delta_arrow="off")
    c.metric("Are these just chance?", "No" if max(p_pct, p_abs if pd.notna(p_abs) else 1) < 0.05 else "Maybe",
             "both p < 0.05" if max(p_pct, p_abs if pd.notna(p_abs) else 1) < 0.05 else "p above 0.05",
             delta_color="off", delta_arrow="off")
    st.caption("r is the correlation (from -1 to +1). Money is on a log scale for both, because it ranges from "
               "$1M to over $100,000M.")

    section("Step 2: Is it the money, or just the stage?")
    rows = []
    for s in STAGE_LADDER:
        g = d[d["Stage"] == s]
        if len(g) >= 30:
            rows.append((s, stats.pearsonr(np.log10(g["Money_Raised"]), g["Percentage"])[0], len(g)))
    within = pd.DataFrame(rows, columns=["Stage", "r", "Events"])
    if not within.empty:
        fig = px.bar(within, x="Stage", y="r", template=T, text="r", custom_data=["Events"],
                     color="r", color_continuous_scale="RdBu", range_color=[-0.5, 0.5],
                     labels={"r": "Correlation, money vs % cut"})
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False,
                          hovertemplate="<b>%{x}</b><br>r = %{y:.2f}<br>%{customdata[0]} events<extra></extra>")
        fig.add_hline(y=r_pct, line_dash="dash", line_color=P["muted"],
                      annotation_text=f"All stages together: r = {r_pct:.2f}", annotation_position="bottom right")
        fig.update_layout(height=340, coloraxis_showscale=False, yaxis_range=[-0.6, 0.6])
        st.plotly_chart(fig, use_container_width=True)
        chart_guide("Bar chart of correlations",
                    x="Funding stage (only stages with at least 30 events)",
                    y="Correlation between money raised and % cut, worked out inside that stage only",
                    colour="Red = more money goes with smaller cuts, blue = more money goes with bigger cuts",
                    why="Companies that raised more are usually at a later stage, and later stages make smaller "
                        "cuts (Question 1). So I check whether money still matters when the stage is the same.")

    q = d.groupby("Quartile")["Percentage"].median()
    weak_inside = within["r"].abs().median() if not within.empty else np.nan
    section("How I got to the answer")
    evidence_trail(2, [
        "Does raising more money protect a company from deep layoffs?",
        "If money is a safety net, the median % cut should go down from Q1 (least money) to Q4 (most money).",
        f"Overall it does: <b>{q.iloc[0]:.0f}%</b> in Q1 down to <b>{q.iloc[-1]:.0f}%</b> in Q4 (r = {r_pct:.2f}). "
        + (f"But inside one stage the link is much weaker (typical r = {weak_inside:.2f}). " if pd.notna(weak_inside) else "")
        + f"And more money goes with <b>more</b> people laid off (r = {r_abs:.2f}).",
        "Only a little. Money seems to protect mostly because well-funded companies are older and bigger. "
        "It does not stop large layoffs.",
    ])
    conclusion(
        "At first the data looks like money helps: well-funded companies cut a smaller share of their staff. "
        "But when I compare companies at the same stage, most of that effect goes away, so the protection really "
        "comes from being mature, not from the money itself. And companies that raised more money actually lay off "
        "more people in total, because they are bigger. So how much money a company has raised is not a good way to "
        "tell how safe its jobs are. How it spends that money probably matters more, but this dataset can't measure that.",
        live=True)


def _rq3():
    d  = df.dropna(subset=["Laid_Off","Year"])
    if d.empty:
        st.info("No events in your current filter. Widen the sidebar filters.")
        return
    cy = d.groupby(["Year","Continent"])["Laid_Off"].sum().reset_index()
    cy["Year"] = cy["Year"].astype(int)

    section("Step 1: How much did each continent lose each year?")
    fig = px.area(cy, x="Year", y="Laid_Off", color="Continent", template=T,
                  color_discrete_sequence=COL, labels={"Laid_Off":"People laid off"})
    fig.update_layout(height=360, legend=dict(orientation="h", y=1.12, title_text=""))
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, use_container_width=True)
    chart_guide("Stacked area chart", x="Year",
                y="People laid off. The coloured layers are stacked, so the top edge is the world total.",
                colour="Continent")
    st.caption("Problem: North America is so big that the other continents are thin strips, and I can't see "
               "their timing. So in Step 2 I put every continent on the same scale.")

    section("Step 2: Did they all rise and peak at the same time?")
    peak = cy.groupby("Continent")["Laid_Off"].transform("max")
    cy["Share of peak"] = cy["Laid_Off"] / peak * 100
    fig = px.line(cy, x="Year", y="Share of peak", color="Continent", markers=True, template=T,
                  color_discrete_sequence=COL, labels={"Share of peak":"% of that continent's worst year"})
    fig.update_layout(height=380, legend=dict(orientation="h", y=1.12, title_text=""))
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[0, 108])
    st.plotly_chart(fig, use_container_width=True)
    chart_guide("Line chart, scaled to each continent's own peak",
                x="Year", y="Layoffs that year as a % of that continent's worst year (so the worst year is always 100%)",
                colour="Continent",
                why="Scaling every line to its own peak means small continents like Africa count as much as North "
                    "America, so I can compare their timing fairly.")

    piv = cy.pivot(index="Continent", columns="Year", values="Share of peak").fillna(0)
    peaks = cy.loc[cy.groupby("Continent")["Laid_Off"].idxmax()].set_index("Continent")["Year"]
    if 2021 in piv.columns and 2022 in piv.columns:
        low21 = piv[2021].max()
        jump  = (piv[2022] > piv[2021]).sum()
        found = (f"In 2021 every continent was at most <b>{low21:.0f}%</b> of its worst year. In 2022 "
                 f"<b>{jump} of {len(piv)}</b> continents jumped up at the same time. After that the peaks spread out: ")
    else:
        found = "Your year filter leaves out 2021 or 2022, so the start can't be checked. Peak years: "
    found += ", ".join(f"{c} in {int(y)}" for c, y in peaks.sort_values().items()) + "."

    section("Step 3: Zoom in on countries and industries")
    col1, col2 = st.columns(2)
    with col1:
        top_c = d.groupby("Country")["Laid_Off"].sum().nlargest(25).index.tolist()
        ca = st.selectbox("Country A:", top_c, index=0)
        cb = st.selectbox("Country B:", top_c, index=min(1, len(top_c) - 1))
        d_ab = d[d["Country"].isin([ca, cb])]
        ann  = d_ab.groupby(["Year","Country"])["Laid_Off"].sum().reset_index()
        fig  = px.line(ann, x="Year", y="Laid_Off", color="Country", markers=True,
                       template=T, color_discrete_sequence=[ACCENT, ACCENT2],
                       labels={"Laid_Off":"People laid off"})
        fig.update_layout(height=320, legend=dict(orientation="h", y=1.15, title_text=""))
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig, use_container_width=True)
        chart_guide("Line chart", x="Year", y="People laid off in that country",
                    colour="The two countries you picked",
                    why="Lets me (or the audience) test any two countries, for example the USA against India.")
    with col2:
        ind_sel = st.selectbox("Industry:", sorted(clean_industry(d)["Industry"].dropna().unique()))
        d_ind  = d[d["Industry"] == ind_sel]
        yr_ind = d_ind.groupby("Year")["Laid_Off"].sum().reset_index()
        fig    = px.bar(yr_ind, x="Year", y="Laid_Off", template=T,
                        color_discrete_sequence=[ACCENT], labels={"Laid_Off":"People laid off"})
        fig.update_layout(height=320 + 76)
        fig.update_xaxes(dtick=1, tickformat="d")
        st.plotly_chart(fig, use_container_width=True)
        chart_guide("Bar chart", x="Year", y="People laid off in the industry you picked",
                    why="Checks whether the timing is the same across industries, not only across places.")

    usa_n = d[d["Country"] == "USA"]["Laid_Off"].sum()
    wld_n = d["Laid_Off"].sum()
    st.metric("USA share of all people laid off", f"{usa_n/wld_n*100:.1f}%",
              f"{usa_n:,.0f} of {wld_n:,.0f} people", delta_color="off", delta_arrow="off")

    section("How I got to the answer")
    evidence_trail(3, [
        "Did layoffs start and peak at the same time everywhere, or did each region follow its own path?",
        "If one global cause was behind it (US interest rates going up from March 2022), every continent "
        "should rise in 2022 together.",
        found,
        "Partly. The start was global: everyone took off together in 2022. The later waves were more local.",
    ])
    conclusion(
        "The way every continent goes from almost nothing in 2021 to a big rise in 2022 fits a global cause. "
        "That is when the US Fed started raising interest rates, and because most tech investment is priced in "
        "dollars, the effect spread everywhere. After 2022 the regions split up: Europe had its worst year in 2023, "
        "while Asia and North America got worse again in 2024 to 2025, the AI period. The USA has about three "
        "quarters of all the layoffs, but that is mostly because that's where the big tech employers are, not "
        "because it was the only place affected.", live=False)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4: GLOBAL VIEW
# ══════════════════════════════════════════════════════════════════════════════
def page_global():
    st.title("Global View")
    st.markdown(
        f"Where in the world did the layoffs happen? The data covers {df_full['Country'].nunique()} countries. "
        "The first tab is a map of every event, and the second lets you pick one country and see its full picture."
    )
    st.markdown("---")

    tab1, tab2 = st.tabs(["World Map", "Country Deep-Dive"])

    with tab1:
        chart_head("G1", "Every layoff on a world map")

        d = clean_industry(df).dropna(subset=["Laid_Off","latitude","longitude"])
        d = d[d["Laid_Off"] > 0].copy()

        years = list(range(year_range[0], year_range[1] + 1))
        if len(years) > 1:
            yr = st.select_slider("Years shown on the map:", options=years, value=(years[0], years[-1]))
        else:
            yr = (years[0], years[0])
        d_map = d[d["Year"].between(yr[0], yr[1])].copy()

        # Colour only the 8 biggest named industries and group the rest, so every colour means one industry
        top8 = (clean_industry(df_full).query("Industry != 'Other'")
                .groupby("Industry")["Laid_Off"].sum().nlargest(8).index.tolist())
        d_map["Industry group"] = d_map["Industry"].where(d_map["Industry"].isin(top8), "Other industries")
        group_order  = top8 + ["Other industries"]
        group_colors = dict(zip(top8, COL[:8]))
        group_colors["Other industries"] = P["muted"]

        d_map = d_map.sort_values("Laid_Off", ascending=False)
        d_map["Stage shown"] = d_map["Stage"].fillna("Unknown")

        fig = px.scatter_geo(
            d_map, lat="latitude", lon="longitude",
            size="Laid_Off", color="Industry group",
            category_orders={"Industry group": group_order},
            color_discrete_map=group_colors,
            custom_data=["Company", "Industry", "Country", "Laid_Off", "Year", "Stage shown"],
            size_max=34, projection="natural earth", template=T,
        )
        fig.update_traces(
            marker=dict(opacity=0.8, line=dict(width=0.7, color=P["bg"])),
            hovertemplate=("<b>%{customdata[0]}</b><br>%{customdata[1]} · %{customdata[2]}<br>"
                           "%{customdata[3]:,} laid off in %{customdata[4]}<br>"
                           "Stage: %{customdata[5]}<extra></extra>"),
        )
        fig.update_layout(
            height=580, margin=dict(l=0, r=0, t=70, b=0),
            legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0.5, xanchor="center",
                        title_text="", itemsizing="constant", font=dict(size=13, color=P["text"]),
                        bgcolor=P["surface2"], bordercolor=P["line"], borderwidth=1,
                        itemclick="toggle", itemdoubleclick="toggleothers"),
            geo=dict(showframe=False, showcoastlines=True, showland=True, showocean=True,
                     showcountries=True, countrywidth=0.4,
                     landcolor=P["surface2"] if P["base"] == "dark" else "#DCE3EC",
                     lonaxis=dict(range=[-170, 180]), lataxis=dict(range=[-50, 78]),
                     projection_scale=1),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Showing {len(d_map):,} events for {yr[0]} to {yr[1]}. Events with no recorded location or "
                   "headcount are left out.")
        chart_guide(
            "Bubble map",
            extra="Each bubble is one layoff, placed on the city where the company has its headquarters. "
                  "<b>Click an industry</b> in the legend above the map to hide it, or <b>double-click</b> to show only "
                  "that industry. Scroll to zoom and drag to move around.",
            colour="The 8 industries that laid off the most people. Everything else is grey (\"Other industries\").",
            size="Number of people laid off",
            why="Numbers by country hide where things are clustered. The map shows straight away that most layoffs "
                "come from a few hubs: the US West Coast, the US East Coast, Western Europe and India.",
        )

        chart_head("G2", "The 10 countries with the most people laid off")
        ctry = d_map.groupby("Country")["Laid_Off"].sum().nlargest(10).reset_index()
        ctry.columns = ["Country","Displaced"]
        ctry = ctry.sort_values("Displaced")
        fig2 = px.bar(ctry, x="Displaced", y="Country", orientation="h", template=T, text="Displaced",
                      color="Displaced", color_continuous_scale=SEQ, labels={"Displaced":"People laid off"})
        fig2.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
        fig2.update_layout(height=380, coloraxis_showscale=False, margin=dict(l=140, r=60))
        st.plotly_chart(fig2, use_container_width=True)
        if not ctry.empty:
            top = ctry.iloc[-1]
            insight(
                f"<b>{top['Country']}</b> is far ahead with {top['Displaced']:,.0f} people, "
                f"{top['Displaced']/max(ctry['Displaced'].sum(),1)*100:.0f}% of the top 10 combined. "
                "Most of the world's biggest tech employers are based there, and the dataset is built from "
                "English-language trackers, so layoffs in other countries are probably under-reported.",
                live=True,
            )

    with tab2:
        chart_head("G3", "Country deep-dive")
        st.caption("Pick a country to see how many people were laid off there, when, in which industries, and by whom.")

        top_countries = (
            df.dropna(subset=["Laid_Off"]).groupby("Country")["Laid_Off"].sum().nlargest(35).index.tolist()
        )
        if not top_countries:
            st.info("No countries match your current filter.")
            return
        country = st.selectbox("Select country:", top_countries)

        d_c      = df[df["Country"] == country]
        d_c_full = df_full[df_full["Country"] == country]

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
            st.markdown("**People laid off each year**")
            yr_c = d_c.dropna(subset=["Laid_Off","Year"]).groupby("Year")["Laid_Off"].sum().reset_index()
            fig  = px.bar(yr_c, x="Year", y="Laid_Off", template=T, text="Laid_Off",
                          color_discrete_sequence=[ACCENT], labels={"Laid_Off":"People laid off"})
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
            fig.update_layout(height=330)
            fig.update_xaxes(dtick=1, tickformat="d")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            st.markdown("**Funding stage of the companies**")
            d_stage = clean_stage(d_c)
            if not d_stage.empty:
                sc = d_stage["Stage"].value_counts().reset_index()
                sc.columns = ["Stage","Events"]
                fig = px.bar(sc, x="Stage", y="Events", template=T,
                             color="Events", color_continuous_scale=SEQ, labels={"Events":"Number of events"})
                fig.update_layout(height=330, coloraxis_showscale=False, xaxis_tickangle=-30)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.caption("No stage data available for this country.")

        st.markdown("**Which industries the layoffs came from**")
        ind_c = clean_industry(d_c).dropna(subset=["Laid_Off"])
        ind_c = ind_c.groupby("Industry")["Laid_Off"].sum().reset_index()
        ind_c.columns = ["Industry","Displaced"]
        ind_c = ind_c.sort_values("Displaced", ascending=False)
        if len(ind_c) > 8:
            rest  = pd.DataFrame({"Industry": ["All others"],
                                  "Displaced": [ind_c["Displaced"].iloc[8:].sum()]})
            ind_c = pd.concat([ind_c.head(8), rest], ignore_index=True)
        if not ind_c.empty:
            fig = px.pie(ind_c, names="Industry", values="Displaced",
                         template=T, color_discrete_sequence=COL, hole=0.45)
            fig.update_traces(textinfo="percent", textposition="inside", textfont_size=14,
                              insidetextorientation="horizontal", sort=False,
                              marker=dict(line=dict(color=P["surface"], width=2)),
                              hovertemplate="<b>%{label}</b><br>%{value:,} people<br>%{percent}<extra></extra>")
            fig.update_layout(
                height=520, margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="v", x=1.0, y=0.5, yanchor="middle", font=dict(size=14), title_text=""),
                annotations=[dict(text=f"<b>{ind_c['Displaced'].sum():,.0f}</b><br>people", x=0.5, y=0.5,
                                  xref="paper", yref="paper", xanchor="center", showarrow=False,
                                  font=dict(size=18, family=P["head_font"], color=P["text"]))],
            )
            st.plotly_chart(fig, use_container_width=True)
        chart_guide(
            "Donut chart (a pie chart with a hole in the middle)",
            extra="Each slice is one industry, and its size is that industry's share of the people laid off in "
                  "this country. The total is in the middle. Industries outside the top 8 are grouped as \"All others\".",
            why="Different countries lost jobs in very different industries, for example in India IT Services, Finance and Education "
                "lead, which is not the same mix as in the USA.",
        )

        st.markdown("**The companies behind the numbers**")
        top_cos = company_totals(d_c_full.dropna(subset=["Laid_Off"])).nlargest(10, "Total_Displaced")
        tc = top_cos[["Company", "Industry", "Total_Displaced"]].rename(columns={"Total_Displaced": "Total Displaced"})
        tc = tc.sort_values("Total Displaced")
        fig = px.bar(tc, x="Total Displaced", y="Company", orientation="h", template=T,
                     color="Industry", color_discrete_sequence=COL)
        fig.update_layout(height=max(300, len(tc)*35), margin=dict(l=160), showlegend=True)
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Top 10 companies in this country by total people laid off over all their rounds "
                   "(uses all years, not just the sidebar filter). Bar colour = industry.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5: COMPANY PROFILES
# ══════════════════════════════════════════════════════════════════════════════
def page_company():
    st.title("Company Profiles")
    st.markdown(
        "Look up any company in the dataset to see each of its layoff rounds and how it compares with the "
        "rest of its industry. If you don't search, you get leaderboards of the companies that stand out."
    )
    st.markdown("---")

    search = st.text_input("Search company name:",
                           placeholder="e.g. Amazon, Meta, Stripe, Byju's, Paytm, Grab...")

    if not search:
        st.markdown("### Leaderboards")
        st.caption("Three different ways to be \"the worst hit\". Search above to open a single company.")
        t1, t2, t3 = st.tabs(["Most people laid off", "Deepest cuts", "Most rounds"])

        with t1:
            lb = company_totals(df_full).nlargest(15, "Total_Displaced")
            lb = lb.rename(columns={"Total_Displaced": "Total Displaced"}).sort_values("Total Displaced")
            fig  = px.bar(lb, x="Total Displaced", y="Company", orientation="h",
                          color="Industry", template=T, color_discrete_sequence=COL)
            fig.update_layout(height=460, margin=dict(l=140))
            fig.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Total people laid off across all of a company's rounds. Colour = industry. "
                       "These are almost all big listed companies.")

        with t2:
            d2  = df_full.dropna(subset=["Percentage"])
            d2  = d2[d2["Percentage"] < 100]
            lb2 = company_totals(d2).nlargest(15, "Avg_Pct")
            lb2 = lb2.rename(columns={"Avg_Pct": "Avg % Cut"}).sort_values("Avg % Cut")
            fig = px.bar(lb2, x="Avg % Cut", y="Company", orientation="h",
                         color="Avg % Cut", color_continuous_scale="Reds", template=T)
            fig.update_layout(height=460, coloraxis_showscale=False, margin=dict(l=140))
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Average % of staff cut per round. Full shutdowns (100%) are left out, otherwise this list "
                       "would just be companies that closed. These are mostly small startups.")

        with t3:
            lb3 = company_totals(df_full).nlargest(15, "Rounds")
            lb3 = lb3.rename(columns={"Rounds": "Layoff Rounds"}).sort_values("Layoff Rounds")
            fig = px.bar(lb3, x="Layoff Rounds", y="Company", orientation="h",
                         color="Layoff Rounds", color_continuous_scale=SEQ, template=T)
            fig.update_layout(height=460, coloraxis_showscale=False, margin=dict(l=140))
            st.plotly_chart(fig, use_container_width=True)
            st.caption("How many separate layoff announcements each company made. Many rounds usually means a "
                       "company cut a little at a time instead of all at once.")
        return

    matches = df_full[df_full["Company"].str.contains(search, case=False, na=False, regex=False)]
    if matches.empty:
        st.warning(f"No company found matching '{search}'. Try a shorter name or check the spelling.")
        return

    companies_found = matches["Company"].unique()
    sel = st.selectbox("Select company:", sorted(companies_found)) if len(companies_found) > 1 else companies_found[0]

    cdata    = df_full[df_full["Company"] == sel].sort_values("Date_layoffs").copy()
    industry = cdata["Industry"].dropna().iloc[0] if not cdata["Industry"].dropna().empty else None
    country  = cdata["Country"].iloc[0]           if "Country" in cdata.columns else None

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
        st.markdown("**People laid off in each round**")
        d_lo = cdata.dropna(subset=["Laid_Off","Date_layoffs"]).copy()
        if not d_lo.empty:
            d_lo["Date_str"] = d_lo["Date_layoffs"].dt.strftime("%b %Y")
            fig = px.bar(d_lo, x="Date_str", y="Laid_Off", template=T,
                         color="Laid_Off", color_continuous_scale="Reds", text="Laid_Off",
                         labels={"Laid_Off":"People laid off","Date_str":"Round"})
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
            fig.update_layout(height=320, coloraxis_showscale=False, xaxis_tickangle=-15)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("This company didn't report how many people it laid off.")

    with col2:
        st.markdown("**% of staff cut in each round**")
        d_p = cdata.dropna(subset=["Percentage","Date_layoffs"]).copy()
        if not d_p.empty:
            d_p["Date_str"] = d_p["Date_layoffs"].dt.strftime("%b %Y")
            fig = px.bar(d_p, x="Date_str", y="Percentage", template=T,
                         color="Percentage", color_continuous_scale="RdYlGn_r", range_color=[0, 100],
                         text="Percentage", labels={"Percentage":"% of staff cut","Date_str":"Round"})
            fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
            fig.update_layout(height=320, coloraxis_showscale=False, xaxis_tickangle=-15)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("This company didn't report what % of staff it laid off.")
    st.caption("Each bar is one layoff announcement, in date order. Left: number of people. "
               "Right: share of the company (green = small, red = large).")

    d_sz = cdata.dropna(subset=["Size_Before","Size_After","Date_layoffs"]).copy()
    if not d_sz.empty:
        st.markdown("**Headcount before and after each round**")
        d_sz["Date_str"] = d_sz["Date_layoffs"].dt.strftime("%b %Y")
        fig = go.Figure([
            go.Bar(name="Before", x=d_sz["Date_str"], y=d_sz["Size_Before"], marker_color=ACCENT),
            go.Bar(name="After",  x=d_sz["Date_str"], y=d_sz["Size_After"],  marker_color=ACCENT2),
        ])
        fig.update_layout(barmode="group", template=T, height=300,
                          xaxis_title="Round", yaxis_title="Employees",
                          legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

    if industry:
        st.markdown("---")
        st.markdown(f"### How {sel} compares with the rest of {industry}")
        st.caption(f"The grey bar is the average layoff event for all {industry} companies in the dataset.")

        ind_data    = df_full[df_full["Industry"] == industry]
        ind_avg_pct = ind_data["Percentage"].mean()
        ind_avg_lo  = ind_data["Laid_Off"].mean()
        co_avg_pct  = cdata["Percentage"].mean()
        co_avg_lo   = cdata["Laid_Off"].mean()

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Average % of staff cut**")
            if not any(pd.isna(v) for v in [co_avg_pct, ind_avg_pct]):
                comp = pd.DataFrame({"Entity": [sel, f"{industry} average"], "Value": [co_avg_pct, ind_avg_pct]})
                fig = px.bar(comp, x="Entity", y="Value", template=T, color="Entity",
                             color_discrete_sequence=[ACCENT, P["muted"]],
                             labels={"Value":"Average % of staff cut", "Entity":""}, text="Value")
                fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
                fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.caption("Not enough data for this comparison.")
        with col2:
            st.markdown("**Average people laid off per event**")
            if not any(pd.isna(v) for v in [co_avg_lo, ind_avg_lo]):
                comp2 = pd.DataFrame({"Entity": [sel, f"{industry} average"], "Value": [co_avg_lo, ind_avg_lo]})
                fig = px.bar(comp2, x="Entity", y="Value", template=T, color="Entity",
                             color_discrete_sequence=[ACCENT2, P["muted"]],
                             labels={"Value":"Average people per event", "Entity":""}, text="Value")
                fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
                fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.caption("Not enough data for this comparison.")

        if not any(pd.isna(v) for v in [co_avg_pct, ind_avg_pct, co_avg_lo, ind_avg_lo]):
            deeper = "deeper" if co_avg_pct > ind_avg_pct else "smaller"
            bigger = "more" if co_avg_lo > ind_avg_lo else "fewer"
            insight(f"{sel} makes {deeper} cuts than the typical {industry} company "
                    f"({co_avg_pct:.0f}% vs {ind_avg_pct:.0f}%) and lays off {bigger} people per event "
                    f"({co_avg_lo:,.0f} vs {ind_avg_lo:,.0f}).", live=True, label="In short")

        st.markdown(f"**Other big names in {industry}**")
        others = (ind_data[ind_data["Company"] != sel].dropna(subset=["Laid_Off"])
                  .groupby("Company")["Laid_Off"].sum().nlargest(8).reset_index())
        others.columns = ["Company","Total Displaced"]
        others = others.sort_values("Total Displaced")
        fig = px.bar(others, x="Total Displaced", y="Company", orientation="h",
                     template=T, color="Total Displaced", color_continuous_scale=SEQ)
        fig.update_layout(height=300, coloraxis_showscale=False, margin=dict(l=140))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("**Every layoff event for this company**")
    show = [c for c in ["Date_layoffs","Laid_Off","Percentage","Stage","Money_Raised",
                        "Size_Before","Size_After","Country"] if c in cdata.columns]
    tbl = cdata[show].copy()
    tbl["Date_layoffs"] = tbl["Date_layoffs"].dt.strftime("%d %b %Y")
    for col in ["Laid_Off", "Money_Raised", "Size_Before", "Size_After"]:
        if col in tbl.columns:
            tbl[col] = tbl[col].map(lambda v: f"{v:,.0f}" if pd.notna(v) else "–")
    if "Percentage" in tbl.columns:
        tbl["Percentage"] = tbl["Percentage"].map(lambda v: f"{v:g}%" if pd.notna(v) else "–")
    tbl = tbl.fillna("–").rename(columns={
        "Date_layoffs":"Date","Laid_Off":"Laid Off", "Percentage":"% Cut","Money_Raised":"Funds ($M)",
        "Size_Before":"Size Before","Size_After":"Size After"})
    html_table(tbl)


# ══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════════════════════════
if   page == "Overview":            page_overview()
elif page == "EDA":                 page_analysis()
elif page == "Research Questions":  page_research()
elif page == "Global View":         page_global()
elif page == "Company Profiles":    page_company()

st.markdown("---")
st.caption(
    "Data: tech_layoffs_til_2025.csv from Kaggle, which was put together from layoffs.fyi and the "
    "peerlist.io layoffs tracker. Dashboard by Srijani Palit."
)
