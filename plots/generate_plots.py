"""
Tech Layoffs 2020–2025 — EDA Plot Generation
All plots saved to the plots/ directory
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')
import os

# ── paths ──────────────────────────────────────────────────────────────────
DATA_PATH = '/Users/srijani/Vault/Codes/sem1/VISU/VISU_Project/Version 1/tech_layoffs_til_2025.csv'
OUT_DIR   = '/Users/srijani/Vault/Codes/sem1/VISU/VISU_Project/Version 1/plots'
os.makedirs(OUT_DIR, exist_ok=True)

# ── colour palette ─────────────────────────────────────────────────────────
PALETTE   = ['#1f4e79', '#2e75b6', '#5ba3d0', '#a8d1f0', '#d6e9f7']
ACCENT    = '#e05c27'
GREY      = '#aaaaaa'
BG        = '#f9f9f9'

YEAR_COLORS = {
    2020: '#4393c3',
    2021: '#92c5de',
    2022: '#d6604d',
    2023: '#b2182b',
    2024: '#762a83',
    2025: '#1b7837',
}

plt.rcParams.update({
    'font.family'     : 'DejaVu Sans',
    'font.size'       : 11,
    'axes.spines.top' : False,
    'axes.spines.right': False,
    'axes.facecolor'  : BG,
    'figure.facecolor': 'white',
    'axes.grid'       : True,
    'grid.color'      : '#e0e0e0',
    'grid.linewidth'  : 0.6,
})

# ── load data ──────────────────────────────────────────────────────────────
df = pd.read_csv(DATA_PATH)
df['Date_layoffs'] = pd.to_datetime(df['Date_layoffs'])
df['Year']         = df['Year'].astype(int)

# Strip whitespace in numeric-string columns
for c in ['Company_Size_before_Layoffs', 'Company_Size_after_layoffs']:
    df[c] = pd.to_numeric(df[c].astype(str).str.strip(), errors='coerce')

print(f"Loaded {len(df)} records | {df['Year'].min()}–{df['Year'].max()}")

# =============================================================================
# ─────────────────────────────────────────────────────────────────────────────
#  UNIVARIATE PLOTS
# =============================================================================

# ── U1: Layoff counts distribution (log scale) ──────────────────────────────
def plot_u1_layoff_distribution():
    data = df['Laid_Off'].dropna()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle('Distribution of Layoff Events per Company', fontsize=14, fontweight='bold', y=1.01)

    # Linear
    axes[0].hist(data, bins=60, color='#2e75b6', edgecolor='white', linewidth=0.4, alpha=0.85)
    axes[0].set_title('Linear Scale', fontweight='bold')
    axes[0].set_xlabel('Employees Laid Off')
    axes[0].set_ylabel('Number of Events')
    axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))

    # Log
    axes[1].hist(np.log10(data.clip(lower=1)), bins=50, color=ACCENT, edgecolor='white', linewidth=0.4, alpha=0.85)
    axes[1].set_title('Log₁₀ Scale (reveals long tail)', fontweight='bold')
    axes[1].set_xlabel('log₁₀(Employees Laid Off)')
    axes[1].set_ylabel('Number of Events')
    xticks = [0, 1, 2, 3, 4, 5]
    axes[1].set_xticks(xticks)
    axes[1].set_xticklabels([f'10^{t}' for t in xticks])

    # Stats annotation
    p25, p50, p75 = data.quantile([.25,.5,.75])
    axes[1].axvline(np.log10(p50), color='#1f4e79', lw=1.8, ls='--', label=f'Median: {int(p50):,}')
    axes[1].axvline(np.log10(p75), color='#762a83', lw=1.8, ls=':', label=f'P75: {int(p75):,}')
    axes[1].legend(fontsize=9)

    fig.tight_layout()
    path = f'{OUT_DIR}/U1_layoff_distribution.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_u1_layoff_distribution()


# ── U2: % workforce laid off histogram ──────────────────────────────────────
def plot_u2_percentage_distribution():
    data = df['Percentage'].dropna()
    fig, ax = plt.subplots(figsize=(10, 5))
    n, bins, patches = ax.hist(data, bins=40, color='#2e75b6', edgecolor='white', linewidth=0.4, alpha=0.85)

    # Colour bins by severity
    thresholds = [(10,'#a8d1f0'),(25,'#2e75b6'),(50,'#e05c27'),(101,'#b2182b')]
    for patch, left, right in zip(patches, bins[:-1], bins[1:]):
        for thr, col in thresholds:
            if left < thr:
                patch.set_facecolor(col)
                break

    ax.set_xlabel('Workforce Percentage Laid Off (%)', fontsize=12)
    ax.set_ylabel('Number of Layoff Events', fontsize=12)
    ax.set_title('Distribution of Workforce Percentage Laid Off\n(colour gradient: mild → severe)', fontsize=13, fontweight='bold')

    legend_patches = [
        mpatches.Patch(facecolor='#a8d1f0', label='< 10%  (mild)'),
        mpatches.Patch(facecolor='#2e75b6', label='10–25% (moderate)'),
        mpatches.Patch(facecolor='#e05c27', label='25–50% (severe)'),
        mpatches.Patch(facecolor='#b2182b', label='> 50%  (critical / shutdown)'),
    ]
    ax.legend(handles=legend_patches, fontsize=9)
    ax.axvline(data.median(), color='black', lw=1.5, ls='--', label=f'Median {data.median():.1f}%')

    stats_text = (f'n={len(data):,}   Mean={data.mean():.1f}%\n'
                  f'Median={data.median():.1f}%   Skew={data.skew():.2f}')
    ax.text(0.72, 0.93, stats_text, transform=ax.transAxes, fontsize=9,
            va='top', bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor='grey', alpha=0.8))

    fig.tight_layout()
    path = f'{OUT_DIR}/U2_percentage_distribution.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_u2_percentage_distribution()


# ── U3: Funding stage breakdown ─────────────────────────────────────────────
def plot_u3_funding_stage():
    stage_order = ['Seed','Series A','Series B','Series C','Series D',
                   'Series E','Series F','Series G','Series H','Series I',
                   'Series J','Post-IPO','Private Equity','Acquired','Subsidiary','Unknown']
    counts = df['Stage'].value_counts().reindex(stage_order).dropna()

    fig, ax = plt.subplots(figsize=(12, 5))
    colors = plt.cm.Blues_r(np.linspace(0.2, 0.9, len(counts)))
    bars = ax.bar(counts.index, counts.values, color=colors, edgecolor='white', linewidth=0.4)

    # Highlight Post-IPO
    for i, (stage, bar) in enumerate(zip(counts.index, bars)):
        if stage == 'Post-IPO':
            bar.set_facecolor(ACCENT)
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
                str(int(bar.get_height())), ha='center', va='bottom', fontsize=8, fontweight='bold')

    ax.set_xlabel('Funding Stage', fontsize=12)
    ax.set_ylabel('Number of Layoff Events', fontsize=12)
    ax.set_title('Layoff Events by Company Funding Stage\n(Post-IPO firms dominate in event count)', fontsize=13, fontweight='bold')
    plt.xticks(rotation=35, ha='right')
    fig.tight_layout()
    path = f'{OUT_DIR}/U3_funding_stage.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_u3_funding_stage()


# ── U4: Industry breakdown ───────────────────────────────────────────────────
def plot_u4_industry():
    ind = df['Industry'].value_counts().head(15)
    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.barh(ind.index[::-1], ind.values[::-1],
                   color=plt.cm.Blues_r(np.linspace(0.25, 0.85, len(ind))),
                   edgecolor='white')
    for bar in bars:
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                str(int(bar.get_width())), va='center', fontsize=9, fontweight='bold')

    ax.set_xlabel('Number of Layoff Events', fontsize=12)
    ax.set_title('Top 15 Industries by Layoff Event Frequency', fontsize=13, fontweight='bold')
    fig.tight_layout()
    path = f'{OUT_DIR}/U4_industry_breakdown.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_u4_industry()


# =============================================================================
# ─────────────────────────────────────────────────────────────────────────────
#  BIVARIATE PLOTS
# =============================================================================

# ── B1: Total layoffs over time (monthly) ───────────────────────────────────
def plot_b1_layoffs_timeline():
    ts = df.dropna(subset=['Laid_Off']).copy()
    ts['Month'] = ts['Date_layoffs'].dt.to_period('M')
    monthly = ts.groupby('Month')['Laid_Off'].sum().reset_index()
    monthly['Date'] = monthly['Month'].dt.to_timestamp()
    monthly['Year'] = monthly['Date'].dt.year

    fig, ax = plt.subplots(figsize=(14, 6))

    for yr, grp in monthly.groupby('Year'):
        ax.fill_between(grp['Date'], grp['Laid_Off'], alpha=0.25, color=YEAR_COLORS.get(yr, GREY))
        ax.plot(grp['Date'], grp['Laid_Off'], lw=2, color=YEAR_COLORS.get(yr, GREY), label=str(yr))

    # Phase annotations
    phases = [
        ('2020-03-01', '2021-06-30', '#4393c3', 'COVID-19\nShock'),
        ('2021-07-01', '2022-01-31', '#92c5de', 'ZIRP\nOverhire'),
        ('2022-02-01', '2023-12-31', '#d6604d', 'Rate Hike\nBust'),
        ('2024-01-01', '2025-12-31', '#762a83', 'AI-Driven\nRestructuring'),
    ]
    ymax = monthly['Laid_Off'].max()
    for (start, end, col, label) in phases:
        ax.axvspan(pd.Timestamp(start), pd.Timestamp(end),
                   alpha=0.07, color=col, zorder=0)
        mid = pd.Timestamp(start) + (pd.Timestamp(end) - pd.Timestamp(start))/2
        ax.text(mid, ymax * 1.05, label, ha='center', fontsize=8, color=col,
                fontweight='bold', style='italic')

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Total Employees Laid Off (Monthly)', fontsize=12)
    ax.set_title('Monthly Tech Layoffs 2020–2025\nFour Macro Phases: COVID Shock → Overhire → Rate-Hike Bust → AI Restructuring',
                 fontsize=13, fontweight='bold')
    ax.legend(title='Year', fontsize=9, loc='upper left')
    fig.tight_layout()
    path = f'{OUT_DIR}/B1_layoffs_timeline.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_b1_layoffs_timeline()


# ── B2: Funding stage vs % workforce laid off (box plot) ────────────────────
def plot_b2_stage_vs_percentage():
    stage_order = ['Seed','Series A','Series B','Series C','Series D',
                   'Series E','Series F','Post-IPO','Private Equity','Acquired']
    d = df[df['Stage'].isin(stage_order)].dropna(subset=['Percentage','Stage'])

    fig, ax = plt.subplots(figsize=(13, 6))
    palette = {s: c for s, c in zip(stage_order, plt.cm.RdYlBu_r(np.linspace(0,1,len(stage_order))))}
    data_by_stage = [d[d['Stage']==s]['Percentage'].values for s in stage_order]

    bp = ax.boxplot(data_by_stage, labels=stage_order, patch_artist=True,
                    medianprops=dict(color='black', lw=2),
                    flierprops=dict(marker='o', markerfacecolor=GREY, markersize=3, alpha=0.4),
                    whiskerprops=dict(lw=1.2), capprops=dict(lw=1.2))

    colors = plt.cm.RdYlBu_r(np.linspace(0, 1, len(stage_order)))
    for patch, col in zip(bp['boxes'], colors):
        patch.set_facecolor(col)
        patch.set_alpha(0.75)

    ax.axhline(50, color='red', lw=1.3, ls='--', alpha=0.6, label='50% threshold')
    ax.set_ylabel('% Workforce Laid Off', fontsize=12)
    ax.set_xlabel('Funding Stage (Early → Late)', fontsize=12)
    ax.set_title('Workforce Reduction Intensity by Funding Stage\n(Early-stage startups show higher median % cuts; Post-IPO outliers drive volume)',
                 fontsize=13, fontweight='bold')
    plt.xticks(rotation=30, ha='right')
    ax.legend(fontsize=9)

    # Median annotations
    for i, vals in enumerate(data_by_stage):
        if len(vals):
            ax.text(i+1, np.median(vals)+1.2, f'{np.median(vals):.0f}%',
                    ha='center', va='bottom', fontsize=8, fontweight='bold')

    fig.tight_layout()
    path = f'{OUT_DIR}/B2_stage_vs_percentage.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_b2_stage_vs_percentage()


# ── B3: Funds raised vs total laid off (scatter) ─────────────────────────────
def plot_b3_funds_vs_laidoff():
    d = df.dropna(subset=['Money_Raised_in__mil','Laid_Off','Stage']).copy()
    stage_groups = {
        'Early (Seed–B)' : ['Seed','Series A','Series B'],
        'Growth (C–F)'   : ['Series C','Series D','Series E','Series F'],
        'Late / Public'  : ['Post-IPO','Private Equity','Acquired','Series G','Series H','Series I','Series J'],
    }
    col_map = {'Early (Seed–B)':'#4393c3','Growth (C–F)':'#e05c27','Late / Public':'#1b7837'}

    fig, ax = plt.subplots(figsize=(11, 7))
    for label, stages in stage_groups.items():
        sub = d[d['Stage'].isin(stages)]
        ax.scatter(sub['Money_Raised_in__mil'], sub['Laid_Off'],
                   c=col_map[label], alpha=0.45, s=30, label=label, edgecolors='none')

    # Log-log regression line
    x = np.log10(d['Money_Raised_in__mil'].clip(lower=1))
    y = np.log10(d['Laid_Off'].clip(lower=1))
    slope, intercept, r, p, _ = stats.linregress(x, y)
    xrange = np.linspace(x.min(), x.max(), 200)
    ax.plot(10**xrange, 10**(slope*xrange+intercept),
            'k--', lw=1.5, alpha=0.7, label=f'Log-log OLS (r={r:.2f})')

    ax.set_xscale('log'); ax.set_yscale('log')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'\${x/1e3:.0f}B' if x>=1e3 else f'\${x:.0f}M'))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y,_: f'{int(y):,}'))
    ax.set_xlabel('Total Funding Raised (USD, log scale)', fontsize=12)
    ax.set_ylabel('Employees Laid Off (log scale)', fontsize=12)
    ax.set_title('Capital Raised vs. Layoff Magnitude\n(High capital ≠ immunity; well-funded late-stage firms drive large absolute cuts)',
                 fontsize=13, fontweight='bold')
    ax.legend(fontsize=9)
    fig.tight_layout()
    path = f'{OUT_DIR}/B3_funds_vs_laidoff.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_b3_funds_vs_laidoff()


# ── B4: Company size before vs after (paired bar) ────────────────────────────
def plot_b4_size_before_after():
    d = df.dropna(subset=['Company_Size_before_Layoffs','Company_Size_after_layoffs','Industry']).copy()
    top_ind = d['Industry'].value_counts().head(10).index
    d = d[d['Industry'].isin(top_ind)]
    grp = d.groupby('Industry')[['Company_Size_before_Layoffs','Company_Size_after_layoffs']].median()
    grp = grp.sort_values('Company_Size_before_Layoffs', ascending=True)

    fig, ax = plt.subplots(figsize=(12, 6))
    y = np.arange(len(grp))
    h = 0.35
    bars_b = ax.barh(y + h/2, grp['Company_Size_before_Layoffs'], h, color='#2e75b6', alpha=0.8, label='Before Layoffs')
    bars_a = ax.barh(y - h/2, grp['Company_Size_after_layoffs'],   h, color=ACCENT,   alpha=0.8, label='After Layoffs')

    # Delta arrows
    for i, (before, after) in enumerate(zip(grp['Company_Size_before_Layoffs'], grp['Company_Size_after_layoffs'])):
        delta = before - after
        pct   = delta / before * 100 if before > 0 else 0
        ax.annotate(f'−{pct:.0f}%', xy=(before + 30, y[i]+h/2),
                    va='center', fontsize=8, color='#b2182b', fontweight='bold')

    ax.set_yticks(y)
    ax.set_yticklabels(grp.index, fontsize=10)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x):,}'))
    ax.set_xlabel('Median Company Headcount', fontsize=12)
    ax.set_title('Median Company Size Before vs. After Layoffs by Industry\n(% reduction annotated on each bar pair)',
                 fontsize=13, fontweight='bold')
    ax.legend(fontsize=10)
    fig.tight_layout()
    path = f'{OUT_DIR}/B4_size_before_after.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_b4_size_before_after()


# =============================================================================
# ─────────────────────────────────────────────────────────────────────────────
#  MULTIVARIATE PLOTS
# =============================================================================

# ── M1: Heatmap — Industry × Year (total layoffs) ───────────────────────────
def plot_m1_heatmap_industry_year():
    d = df.dropna(subset=['Laid_Off'])
    top_ind = d.groupby('Industry')['Laid_Off'].sum().nlargest(12).index
    pivot = d[d['Industry'].isin(top_ind)].groupby(['Industry','Year'])['Laid_Off'].sum().unstack(fill_value=0)

    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(pivot.astype(int), ax=ax, cmap='YlOrRd', annot=True, fmt=',d',
                linewidths=0.5, linecolor='white',
                cbar_kws={'label': 'Total Employees Laid Off'},
                annot_kws={'size': 9})

    ax.set_title('Layoff Intensity Heatmap: Industry × Year\n(Reveals wave timing & sector-specific shocks)',
                 fontsize=13, fontweight='bold')
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Industry', fontsize=12)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=10)
    fig.tight_layout()
    path = f'{OUT_DIR}/M1_heatmap_industry_year.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m1_heatmap_industry_year()


# ── M2: Bubble chart — Funds × Laid Off × Industry × Company Size ────────────
def plot_m2_bubble_chart():
    d = df.dropna(subset=['Money_Raised_in__mil','Laid_Off','Company_Size_before_Layoffs','Industry']).copy()
    top_ind = d.groupby('Industry')['Laid_Off'].sum().nlargest(10).index
    d = d[d['Industry'].isin(top_ind)]

    color_map = {ind: c for ind, c in zip(top_ind,
        ['#1f4e79','#e05c27','#2e75b6','#b2182b','#1b7837',
         '#762a83','#92c5de','#f4a261','#4d9221','#d6604d'])}

    fig, ax = plt.subplots(figsize=(13, 8))
    for ind, grp in d.groupby('Industry'):
        sc = ax.scatter(
            grp['Money_Raised_in__mil'],
            grp['Laid_Off'],
            s=np.sqrt(grp['Company_Size_before_Layoffs'].clip(upper=50000)) * 2,
            c=color_map[ind],
            alpha=0.45,
            edgecolors='none',
            label=ind,
        )

    ax.set_xscale('log'); ax.set_yscale('log')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'\${x/1e3:.0f}B' if x>=1e3 else f'\${x:.0f}M'))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y,_: f'{int(y):,}'))
    ax.set_xlabel('Total Funding Raised (log scale)', fontsize=12)
    ax.set_ylabel('Employees Laid Off (log scale)', fontsize=12)
    ax.set_title('Bubble Chart: Funding vs. Layoffs\n(Bubble size ∝ Pre-layoff Company Size | Colour = Industry)',
                 fontsize=13, fontweight='bold')
    ax.legend(fontsize=8, loc='lower right', ncol=2, framealpha=0.85)

    # Bubble size legend
    for size, label in [(200,'500 emp'),(1000,'2.5K emp'),(3000,'22K emp')]:
        ax.scatter([], [], s=np.sqrt(size)*2, c='grey', alpha=0.5, label=label, edgecolors='none')
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[-3:]+handles[:-3], labels[-3:]+labels[:-3],
              fontsize=8, loc='lower right', ncol=2, framealpha=0.85)

    fig.tight_layout()
    path = f'{OUT_DIR}/M2_bubble_chart.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m2_bubble_chart()


# ── M3: Parallel Coordinates (sampled) ─────────────────────────────────────
def plot_m3_parallel_coords():
    d = df.dropna(subset=['Laid_Off','Percentage','Money_Raised_in__mil',
                          'Company_Size_before_Layoffs','Stage']).copy()

    stage_order = ['Seed','Series A','Series B','Series C','Series D',
                   'Series E','Series F','Post-IPO','Acquired']
    d = d[d['Stage'].isin(stage_order)].copy()
    d['Stage_num'] = d['Stage'].map({s:i for i,s in enumerate(stage_order)})

    # Normalise to [0,1] for parallel coords
    cols = ['Stage_num','Money_Raised_in__mil','Company_Size_before_Layoffs','Laid_Off','Percentage']
    labels = ['Stage', 'Funds\nRaised', 'Pre-Layoff\nSize', 'Laid\nOff', '% WF\nReduced']
    norm = d[cols].copy()
    for c in cols:
        cmin, cmax = norm[c].min(), norm[c].max()
        norm[c] = (norm[c] - cmin) / (cmax - cmin + 1e-9)

    # Sample for readability
    sample = norm.sample(min(500, len(norm)), random_state=42)
    pct_vals = d.loc[sample.index, 'Percentage']

    fig, ax = plt.subplots(figsize=(13, 7))
    cmap = plt.cm.RdYlBu_r
    for _, row in sample.iterrows():
        col = cmap(pct_vals[_] / 100.0)
        ax.plot(range(len(cols)), row[cols].values, color=col, alpha=0.25, lw=0.8)

    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(labels, fontsize=11, fontweight='bold')
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(['Min', 'P25', 'Median', 'P75', 'Max'])
    ax.set_ylabel('Normalised Value (within column)', fontsize=11)
    ax.set_title('Parallel Coordinates: Stage × Funding × Size × Laid Off × % Cut\n(Colour: % workforce reduced — Blue=mild, Red=severe)',
                 fontsize=13, fontweight='bold')

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0,100))
    sm.set_array([])
    plt.colorbar(sm, ax=ax, fraction=0.025, pad=0.02, label='% Workforce Reduced')

    fig.tight_layout()
    path = f'{OUT_DIR}/M3_parallel_coords.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m3_parallel_coords()


# ── M4: Geographic Layoff concentration — Top Countries + Regions ─────────────
def plot_m4_geographic():
    d = df.dropna(subset=['Laid_Off'])
    country_total = d.groupby('Country')['Laid_Off'].sum().nlargest(12).reset_index()
    continent_yr  = d.groupby(['Continent','Year'])['Laid_Off'].sum().unstack(fill_value=0)

    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

    # Left: country bar
    bars = axes[0].bar(country_total['Country'], country_total['Laid_Off'] / 1e3,
                       color=plt.cm.Blues_r(np.linspace(0.2,0.85,len(country_total))),
                       edgecolor='white')
    for bar in bars:
        axes[0].text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
                     f'{bar.get_height():.0f}K', ha='center', fontsize=8, fontweight='bold')
    axes[0].set_ylabel('Total Laid Off (thousands)', fontsize=11)
    axes[0].set_title('Top 12 Countries by Total Layoffs', fontsize=12, fontweight='bold')
    axes[0].tick_params(axis='x', rotation=40)
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x:.0f}K'))

    # Right: stacked bar by continent × year
    continent_order = ['North America','Asia','Europe','South America','Oceana','Africa']
    cont_yr_filt = continent_yr.reindex(continent_order).fillna(0)
    colors_c = ['#1f4e79','#e05c27','#4d9221','#d6604d','#762a83','#92c5de']
    bottom = np.zeros(len(cont_yr_filt.columns))
    for i, cont in enumerate(cont_yr_filt.index):
        vals = cont_yr_filt.loc[cont].values / 1e3
        axes[1].bar(cont_yr_filt.columns, vals, bottom=bottom,
                    color=colors_c[i], label=cont, alpha=0.85, edgecolor='white')
        bottom += vals

    axes[1].set_ylabel('Total Laid Off (thousands)', fontsize=11)
    axes[1].set_title('Layoffs by Continent and Year\n(North America dominates across all phases)', fontsize=12, fontweight='bold')
    axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{x:.0f}K'))
    axes[1].legend(fontsize=8, loc='upper left')

    fig.suptitle('Geographic Distribution of Tech Layoffs 2020–2025', fontsize=14, fontweight='bold')
    fig.tight_layout()
    path = f'{OUT_DIR}/M4_geographic.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m4_geographic()

print('\n✅ All plots generated successfully in:', OUT_DIR)
