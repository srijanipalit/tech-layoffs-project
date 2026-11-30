"""
Tech Layoffs 2020–2025 — EDA Plots (continuation: B2 onwards)
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')
import os

DATA_PATH = '/Users/srijani/Vault/Codes/sem1/VISU/VISU_Project/Version 1/tech_layoffs_til_2025.csv'
OUT_DIR   = '/Users/srijani/Vault/Codes/sem1/VISU/VISU_Project/Version 1/plots'

ACCENT = '#e05c27'
GREY   = '#aaaaaa'
BG     = '#f9f9f9'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.facecolor': BG, 'figure.facecolor': 'white',
    'axes.grid': True, 'grid.color': '#e0e0e0', 'grid.linewidth': 0.6,
})

df = pd.read_csv(DATA_PATH)
df['Date_layoffs'] = pd.to_datetime(df['Date_layoffs'])
df['Year'] = df['Year'].astype(int)
for c in ['Company_Size_before_Layoffs', 'Company_Size_after_layoffs']:
    df[c] = pd.to_numeric(df[c].astype(str).str.strip(), errors='coerce')

# ── B2: Stage vs % Workforce (fixed) ────────────────────────────────────────
def plot_b2_stage_vs_percentage():
    stage_order = ['Seed','Series A','Series B','Series C','Series D',
                   'Series E','Series F','Post-IPO','Private Equity','Acquired']
    d = df[df['Stage'].isin(stage_order)].dropna(subset=['Percentage','Stage'])

    fig, ax = plt.subplots(figsize=(13, 6))
    data_by_stage = [d[d['Stage']==s]['Percentage'].values for s in stage_order]
    colors = plt.cm.RdYlBu_r(np.linspace(0, 1, len(stage_order)))

    bp = ax.boxplot(data_by_stage, patch_artist=True,
                    medianprops=dict(color='black', lw=2),
                    flierprops=dict(marker='o', markerfacecolor=GREY, markersize=3, alpha=0.4),
                    whiskerprops=dict(lw=1.2), capprops=dict(lw=1.2))

    for patch, col in zip(bp['boxes'], colors):
        patch.set_facecolor(col)
        patch.set_alpha(0.75)

    ax.set_xticks(range(1, len(stage_order)+1))
    ax.set_xticklabels(stage_order, rotation=30, ha='right')
    ax.axhline(50, color='red', lw=1.3, ls='--', alpha=0.6, label='50% threshold')
    ax.set_ylabel('% Workforce Laid Off', fontsize=12)
    ax.set_xlabel('Funding Stage (Early → Late)', fontsize=12)
    ax.set_title('Workforce Reduction Intensity by Funding Stage\n(Early-stage startups face higher median % cuts; Post-IPO outliers drive absolute volume)',
                 fontsize=13, fontweight='bold')
    ax.legend(fontsize=9)

    for i, vals in enumerate(data_by_stage):
        if len(vals):
            ax.text(i+1, np.median(vals)+1.5, f'{np.median(vals):.0f}%',
                    ha='center', va='bottom', fontsize=8, fontweight='bold')

    fig.tight_layout()
    path = f'{OUT_DIR}/B2_stage_vs_percentage.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_b2_stage_vs_percentage()


# ── B3: Funds raised vs Laid Off ─────────────────────────────────────────────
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

    x_log = np.log10(d['Money_Raised_in__mil'].clip(lower=1))
    y_log = np.log10(d['Laid_Off'].clip(lower=1))
    slope, intercept, r, p, _ = stats.linregress(x_log, y_log)
    xrange = np.linspace(x_log.min(), x_log.max(), 200)
    ax.plot(10**xrange, 10**(slope*xrange+intercept),
            'k--', lw=1.5, alpha=0.7, label=f'Log-log OLS (r={r:.2f})')

    ax.set_xscale('log'); ax.set_yscale('log')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x,_: f'${x/1e3:.0f}B' if x >= 1e3 else f'${x:.0f}M'))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y,_: f'{int(y):,}'))
    ax.set_xlabel('Total Funding Raised (USD, log scale)', fontsize=12)
    ax.set_ylabel('Employees Laid Off (log scale)', fontsize=12)
    ax.set_title('Capital Raised vs. Layoff Magnitude\n(High capital does not confer immunity; well-funded late-stage firms drive large absolute cuts)',
                 fontsize=13, fontweight='bold')
    ax.legend(fontsize=9)
    fig.tight_layout()
    path = f'{OUT_DIR}/B3_funds_vs_laidoff.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_b3_funds_vs_laidoff()


# ── B4: Company size before vs after (paired horizontal bar) ─────────────────
def plot_b4_size_before_after():
    d = df.dropna(subset=['Company_Size_before_Layoffs','Company_Size_after_layoffs','Industry']).copy()
    top_ind = d['Industry'].value_counts().head(10).index
    d = d[d['Industry'].isin(top_ind)]
    grp = d.groupby('Industry')[['Company_Size_before_Layoffs','Company_Size_after_layoffs']].median()
    grp = grp.sort_values('Company_Size_before_Layoffs', ascending=True)

    fig, ax = plt.subplots(figsize=(12, 6))
    y = np.arange(len(grp))
    h = 0.35
    ax.barh(y + h/2, grp['Company_Size_before_Layoffs'], h, color='#2e75b6', alpha=0.8, label='Before Layoffs')
    ax.barh(y - h/2, grp['Company_Size_after_layoffs'],   h, color=ACCENT,   alpha=0.8, label='After Layoffs')

    for i, (before, after) in enumerate(zip(grp['Company_Size_before_Layoffs'], grp['Company_Size_after_layoffs'])):
        pct = (before - after) / before * 100 if before > 0 else 0
        ax.text(before + 30, y[i]+h/2, f'-{pct:.0f}%',
                va='center', fontsize=8, color='#b2182b', fontweight='bold')

    ax.set_yticks(y)
    ax.set_yticklabels(grp.index, fontsize=10)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x):,}'))
    ax.set_xlabel('Median Company Headcount', fontsize=12)
    ax.set_title('Median Company Size Before vs. After Layoffs by Industry\n(% headcount reduction annotated per industry)',
                 fontsize=13, fontweight='bold')
    ax.legend(fontsize=10)
    fig.tight_layout()
    path = f'{OUT_DIR}/B4_size_before_after.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_b4_size_before_after()


# ── M1: Industry × Year heatmap ──────────────────────────────────────────────
def plot_m1_heatmap():
    d = df.dropna(subset=['Laid_Off'])
    top_ind = d.groupby('Industry')['Laid_Off'].sum().nlargest(12).index
    pivot = d[d['Industry'].isin(top_ind)].groupby(['Industry','Year'])['Laid_Off'].sum().unstack(fill_value=0)

    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(pivot.astype(int), ax=ax, cmap='YlOrRd', annot=True, fmt=',d',
                linewidths=0.5, linecolor='white',
                cbar_kws={'label': 'Total Employees Laid Off'},
                annot_kws={'size': 9})
    ax.set_title('Layoff Intensity Heatmap: Industry x Year\n(Reveals wave timing and sector-specific shock patterns)',
                 fontsize=13, fontweight='bold')
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Industry', fontsize=12)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=10)
    fig.tight_layout()
    path = f'{OUT_DIR}/M1_heatmap_industry_year.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m1_heatmap()


# ── M2: Bubble chart ─────────────────────────────────────────────────────────
def plot_m2_bubble():
    d = df.dropna(subset=['Money_Raised_in__mil','Laid_Off','Company_Size_before_Layoffs','Industry']).copy()
    top_ind = d.groupby('Industry')['Laid_Off'].sum().nlargest(10).index
    d = d[d['Industry'].isin(top_ind)]

    palette = ['#1f4e79','#e05c27','#2e75b6','#b2182b','#1b7837',
               '#762a83','#92c5de','#f4a261','#4d9221','#d6604d']
    color_map = {ind: c for ind, c in zip(top_ind, palette)}

    fig, ax = plt.subplots(figsize=(13, 8))
    for ind, grp in d.groupby('Industry'):
        ax.scatter(
            grp['Money_Raised_in__mil'], grp['Laid_Off'],
            s=np.sqrt(grp['Company_Size_before_Layoffs'].clip(upper=50000)) * 2,
            c=color_map[ind], alpha=0.45, edgecolors='none', label=ind,
        )

    ax.set_xscale('log'); ax.set_yscale('log')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x,_: f'${x/1e3:.0f}B' if x >= 1e3 else f'${x:.0f}M'))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y,_: f'{int(y):,}'))
    ax.set_xlabel('Total Funding Raised (log scale)', fontsize=12)
    ax.set_ylabel('Employees Laid Off (log scale)', fontsize=12)
    ax.set_title('Bubble Chart: Funding vs. Layoffs by Industry\n(Bubble size proportional to pre-layoff company headcount)',
                 fontsize=13, fontweight='bold')
    ax.legend(fontsize=8, loc='lower right', ncol=2, framealpha=0.85)
    fig.tight_layout()
    path = f'{OUT_DIR}/M2_bubble_chart.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m2_bubble()


# ── M3: Parallel coordinates ──────────────────────────────────────────────────
def plot_m3_parallel():
    d = df.dropna(subset=['Laid_Off','Percentage','Money_Raised_in__mil',
                          'Company_Size_before_Layoffs','Stage']).copy()
    stage_order = ['Seed','Series A','Series B','Series C','Series D',
                   'Series E','Series F','Post-IPO','Acquired']
    d = d[d['Stage'].isin(stage_order)].copy()
    d['Stage_num'] = d['Stage'].map({s:i for i,s in enumerate(stage_order)})

    cols = ['Stage_num','Money_Raised_in__mil','Company_Size_before_Layoffs','Laid_Off','Percentage']
    labels = ['Stage','Funds\nRaised','Pre-Layoff\nSize','Laid\nOff','% WF\nReduced']
    norm = d[cols].copy()
    for c in cols:
        cmin, cmax = norm[c].min(), norm[c].max()
        norm[c] = (norm[c] - cmin) / (cmax - cmin + 1e-9)

    sample = norm.sample(min(500, len(norm)), random_state=42)
    pct_vals = d.loc[sample.index, 'Percentage']

    fig, ax = plt.subplots(figsize=(13, 7))
    cmap = plt.cm.RdYlBu_r
    for idx, row in sample.iterrows():
        col = cmap(pct_vals[idx] / 100.0)
        ax.plot(range(len(cols)), row[cols].values, color=col, alpha=0.25, lw=0.8)

    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(labels, fontsize=11, fontweight='bold')
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(['Min', 'P25', 'Median', 'P75', 'Max'])
    ax.set_ylabel('Normalised Value (within column)', fontsize=11)
    ax.set_title('Parallel Coordinates: Stage x Funding x Size x Laid Off x % Cut\n(Line colour: % workforce reduced — Blue=mild, Red=severe)',
                 fontsize=13, fontweight='bold')
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0,100))
    sm.set_array([])
    plt.colorbar(sm, ax=ax, fraction=0.025, pad=0.02, label='% Workforce Reduced')
    fig.tight_layout()
    path = f'{OUT_DIR}/M3_parallel_coords.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m3_parallel()


# ── M4: Geographic ────────────────────────────────────────────────────────────
def plot_m4_geographic():
    d = df.dropna(subset=['Laid_Off'])
    country_total = d.groupby('Country')['Laid_Off'].sum().nlargest(12).reset_index()
    continent_yr  = d.groupby(['Continent','Year'])['Laid_Off'].sum().unstack(fill_value=0)

    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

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

    fig.suptitle('Geographic Distribution of Tech Layoffs 2020-2025', fontsize=14, fontweight='bold')
    fig.tight_layout()
    path = f'{OUT_DIR}/M4_geographic.png'
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'  Saved: {path}')

plot_m4_geographic()

print('\nAll plots generated successfully.')
