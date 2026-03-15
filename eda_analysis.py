"""
=============================================================
  TASK 2 — EDA & BUSINESS INTELLIGENCE
  Exploratory Data Analysis Script
  Dataset : cleaned_customer_data.csv
  Author  : Data Analytics Intern
  Date    : 2026-03-15
=============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings('ignore')

# ── Style ──────────────────────────────────────────────────
plt.rcParams.update({
    'figure.facecolor': '#0F1923',
    'axes.facecolor':   '#1A2535',
    'axes.edgecolor':   '#2E4057',
    'axes.labelcolor':  '#C8D6E5',
    'xtick.color':      '#8899AA',
    'ytick.color':      '#8899AA',
    'text.color':       '#E8F0F7',
    'grid.color':       '#2E4057',
    'grid.linestyle':   '--',
    'grid.alpha':       0.5,
    'font.family':      'DejaVu Sans',
})
PALETTE = ['#00B4D8','#0077B6','#48CAE4','#90E0EF','#ADE8F4',
           '#023E8A','#03045E','#CAF0F8','#0096C7','#00B4D8']
ACCENT  = '#00B4D8'
WARN    = '#FF6B6B'
GOLD    = '#FFD166'

# ── Load Data ──────────────────────────────────────────────
print("=" * 60)
print("TASK 2 — EDA & BUSINESS INTELLIGENCE")
print("=" * 60)

df = pd.read_csv("cleaned_customer_data.csv", parse_dates=[
    'date_of_birth','registration_date','last_purchase_date'])

print(f"\n[INFO] Loaded {df.shape[0]} rows × {df.shape[1]} columns")


# ══════════════════════════════════════════════════════════
# SECTION 1 — DESCRIPTIVE STATISTICS
# ══════════════════════════════════════════════════════════

print("\n" + "=" * 60)
print("SECTION 1 — DESCRIPTIVE STATISTICS")
print("=" * 60)

num_cols = ['customer_age','total_purchases','tenure_days',
            'days_since_last_purchase','avg_purchase_value']
cat_cols = ['gender','city','membership_tier','is_active']

print("\n[Numerical Summary]")
print(df[num_cols].describe().round(2).to_string())

print("\n[Categorical Summary]")
for c in cat_cols:
    vc = df[c].value_counts()
    print(f"\n  {c}:\n{vc.to_string()}")


# ── Figure 1: Univariate Distributions ────────────────────
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.patch.set_facecolor('#0F1923')
fig.suptitle('Univariate Distributions — Numerical Variables',
             fontsize=18, fontweight='bold', color='white', y=1.01)

plot_cols = num_cols[:5]
for i, (ax, col) in enumerate(zip(axes.flatten(), plot_cols)):
    data = df[col].dropna()
    ax.hist(data, bins=20, color=PALETTE[i], edgecolor='none', alpha=0.85)
    ax.axvline(data.mean(),   color=GOLD, linestyle='--', linewidth=1.5, label=f'Mean: {data.mean():.1f}')
    ax.axvline(data.median(), color=WARN, linestyle=':',  linewidth=1.5, label=f'Median: {data.median():.1f}')
    ax.set_title(col.replace('_',' ').title(), fontsize=12, fontweight='bold', color='white', pad=8)
    ax.legend(fontsize=8, framealpha=0.3)
    ax.grid(True, alpha=0.3)
    ax.set_facecolor('#1A2535')

axes[1, 2].set_visible(False)  # hide extra subplot
plt.tight_layout()
plt.savefig('fig1_univariate.png', dpi=150, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("\n[SAVED] fig1_univariate.png")


# ── Figure 2: Categorical Bar Charts ──────────────────────
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.patch.set_facecolor('#0F1923')
fig.suptitle('Categorical Variable Distributions',
             fontsize=16, fontweight='bold', color='white')

for ax, col in zip(axes, ['gender','membership_tier','city']):
    vc = df[col].value_counts()
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(vc))]
    bars = ax.barh(vc.index, vc.values, color=colors, height=0.6)
    for bar, val in zip(bars, vc.values):
        ax.text(val + 0.3, bar.get_y() + bar.get_height()/2,
                str(val), va='center', fontsize=10, color='white')
    ax.set_title(col.replace('_',' ').title(), fontsize=13, fontweight='bold', color='white')
    ax.set_facecolor('#1A2535')
    ax.grid(axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig('fig2_categorical.png', dpi=150, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("[SAVED] fig2_categorical.png")


# ══════════════════════════════════════════════════════════
# SECTION 2 — MULTIVARIATE ANALYSIS
# ══════════════════════════════════════════════════════════

print("\n" + "=" * 60)
print("SECTION 2 — MULTIVARIATE ANALYSIS & CORRELATIONS")
print("=" * 60)

# ── Figure 3: Correlation Heatmap ─────────────────────────
corr = df[num_cols].corr().round(2)
print("\n[Correlation Matrix]")
print(corr.to_string())

fig, ax = plt.subplots(figsize=(9, 7))
fig.patch.set_facecolor('#0F1923')
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, ax=ax, annot=True, fmt='.2f', mask=mask,
            cmap='coolwarm', center=0, vmin=-1, vmax=1,
            linewidths=0.5, linecolor='#0F1923',
            annot_kws={'size': 11, 'weight': 'bold'})
ax.set_title('Correlation Heatmap — Numerical Variables',
             fontsize=14, fontweight='bold', color='white', pad=12)
ax.set_facecolor('#1A2535')
plt.tight_layout()
plt.savefig('fig3_heatmap.png', dpi=150, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("[SAVED] fig3_heatmap.png")


# ── Figure 4: Scatter — Age vs Total Purchases ────────────
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.patch.set_facecolor('#0F1923')

# Age vs Purchases coloured by Tier
tier_colors = {'Silver': '#90E0EF', 'Gold': GOLD, 'Platinum': '#FF6B6B'}
for tier, grp in df.groupby('membership_tier'):
    axes[0].scatter(grp['customer_age'], grp['total_purchases'],
                    c=tier_colors.get(tier, ACCENT), label=tier, alpha=0.7, s=60, edgecolors='none')
axes[0].set_xlabel('Customer Age', fontsize=11)
axes[0].set_ylabel('Total Purchases (INR)', fontsize=11)
axes[0].set_title('Age vs Total Purchases\n(colour = Membership Tier)',
                  fontsize=12, fontweight='bold', color='white')
axes[0].legend(fontsize=9, framealpha=0.3)
axes[0].set_facecolor('#1A2535')
axes[0].grid(True, alpha=0.3)

# Tenure vs Avg Purchase Value
axes[1].scatter(df['tenure_days'], df['avg_purchase_value'],
                c=ACCENT, alpha=0.6, s=60, edgecolors='none')
z = np.polyfit(df['tenure_days'].dropna(), df['avg_purchase_value'].dropna(), 1)
p = np.poly1d(z)
x_line = np.linspace(df['tenure_days'].min(), df['tenure_days'].max(), 100)
axes[1].plot(x_line, p(x_line), color=GOLD, linewidth=2, linestyle='--', label='Trend')
axes[1].set_xlabel('Tenure (Days)', fontsize=11)
axes[1].set_ylabel('Avg Monthly Purchase (INR)', fontsize=11)
axes[1].set_title('Tenure vs Avg Purchase Value\n(trend line added)',
                  fontsize=12, fontweight='bold', color='white')
axes[1].legend(fontsize=9, framealpha=0.3)
axes[1].set_facecolor('#1A2535')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('fig4_scatter.png', dpi=150, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("[SAVED] fig4_scatter.png")


# ── Figure 5: Box Plots — Purchases by Tier & Gender ──────
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.patch.set_facecolor('#0F1923')

order = ['Silver', 'Gold', 'Platinum']
tier_pal = {'Silver': '#90E0EF', 'Gold': GOLD, 'Platinum': '#FF6B6B'}
sns.boxplot(data=df, x='membership_tier', y='total_purchases', order=order,
            palette=tier_pal, ax=axes[0], linewidth=1.5)
axes[0].set_title('Total Purchases by Membership Tier',
                  fontsize=12, fontweight='bold', color='white')
axes[0].set_facecolor('#1A2535')
axes[0].set_xlabel('Membership Tier', fontsize=11)
axes[0].set_ylabel('Total Purchases (INR)', fontsize=11)
axes[0].grid(True, alpha=0.3)

sns.boxplot(data=df, x='gender', y='total_purchases',
            palette={'Male': ACCENT, 'Female': '#FF6B6B'},
            ax=axes[1], linewidth=1.5)
axes[1].set_title('Total Purchases by Gender',
                  fontsize=12, fontweight='bold', color='white')
axes[1].set_facecolor('#1A2535')
axes[1].set_xlabel('Gender', fontsize=11)
axes[1].set_ylabel('Total Purchases (INR)', fontsize=11)
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('fig5_boxplots.png', dpi=150, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("[SAVED] fig5_boxplots.png")


# ── Figure 6: Pair Plot ────────────────────────────────────
pair_cols = ['customer_age','total_purchases','tenure_days','avg_purchase_value']
pair_df = df[pair_cols + ['membership_tier']].dropna()

g = sns.pairplot(pair_df, hue='membership_tier',
                 palette={'Silver': '#90E0EF', 'Gold': GOLD, 'Platinum': '#FF6B6B'},
                 plot_kws={'alpha': 0.6, 's': 30},
                 diag_kind='kde')
g.figure.patch.set_facecolor('#0F1923')
for ax in g.axes.flatten():
    ax.set_facecolor('#1A2535')
    for spine in ax.spines.values():
        spine.set_edgecolor('#2E4057')
g.figure.suptitle('Pair Plot — Key Numerical Variables (coloured by Tier)',
                  y=1.02, fontsize=13, fontweight='bold', color='white')
plt.savefig('fig6_pairplot.png', dpi=120, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("[SAVED] fig6_pairplot.png")


# ── Figure 7: Registration Trend ──────────────────────────
df['reg_month'] = df['registration_date'].dt.to_period('M')
monthly = df.groupby('reg_month').size().reset_index(name='new_customers')
monthly['reg_month_str'] = monthly['reg_month'].astype(str)

fig, ax = plt.subplots(figsize=(16, 5))
fig.patch.set_facecolor('#0F1923')
ax.fill_between(range(len(monthly)), monthly['new_customers'],
                alpha=0.3, color=ACCENT)
ax.plot(range(len(monthly)), monthly['new_customers'],
        color=ACCENT, linewidth=2.5, marker='o', markersize=5)
ax.set_xticks(range(0, len(monthly), max(1, len(monthly)//12)))
ax.set_xticklabels(monthly['reg_month_str'].iloc[::max(1, len(monthly)//12)],
                   rotation=45, ha='right', fontsize=9)
ax.set_title('Monthly User Acquisition Trend',
             fontsize=14, fontweight='bold', color='white', pad=10)
ax.set_ylabel('New Customers', fontsize=11)
ax.set_facecolor('#1A2535')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('fig7_acquisition_trend.png', dpi=150, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("[SAVED] fig7_acquisition_trend.png")


# ── Figure 8: City Revenue & Active vs Inactive ───────────
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.patch.set_facecolor('#0F1923')

city_rev = df.groupby('city')['total_purchases'].sum().sort_values(ascending=True)
colors_city = [PALETTE[i % len(PALETTE)] for i in range(len(city_rev))]
axes[0].barh(city_rev.index, city_rev.values, color=colors_city, height=0.6)
for i, (city, val) in enumerate(city_rev.items()):
    axes[0].text(val + 200, i, f'₹{val:,.0f}', va='center', fontsize=9, color='white')
axes[0].set_title('Total Revenue by City', fontsize=12, fontweight='bold', color='white')
axes[0].set_facecolor('#1A2535')
axes[0].grid(axis='x', alpha=0.3)
axes[0].set_xlabel('Total Purchases (INR)', fontsize=11)

active_counts = df['is_active'].value_counts()
wedge_colors = [ACCENT, WARN]
wedges, texts, autotexts = axes[1].pie(
    active_counts.values, labels=['Active', 'Inactive'],
    colors=wedge_colors, autopct='%1.1f%%', startangle=90,
    textprops={'color': 'white', 'fontsize': 12},
    wedgeprops={'edgecolor': '#0F1923', 'linewidth': 2})
for at in autotexts:
    at.set_fontsize(11); at.set_fontweight('bold')
axes[1].set_title('Active vs Inactive Customers', fontsize=12, fontweight='bold', color='white')
axes[1].set_facecolor('#0F1923')

plt.tight_layout()
plt.savefig('fig8_city_active.png', dpi=150, bbox_inches='tight', facecolor='#0F1923')
plt.close()
print("[SAVED] fig8_city_active.png")


# ── Summary Statistics ─────────────────────────────────────
print("\n" + "=" * 60)
print("KEY INSIGHTS SUMMARY")
print("=" * 60)
top_city    = df.groupby('city')['total_purchases'].sum().idxmax()
top_tier    = df.groupby('membership_tier')['total_purchases'].mean().idxmax()
avg_age     = df['customer_age'].mean()
churn_rate  = (df['is_active'] == False).mean() * 100
avg_tenure  = df['tenure_days'].mean()
total_rev   = df['total_purchases'].sum()

print(f"  Total Revenue         : ₹{total_rev:,.2f}")
print(f"  Average Customer Age  : {avg_age:.1f} years")
print(f"  Average Tenure        : {avg_tenure:.0f} days")
print(f"  Churn Rate (inactive) : {churn_rate:.1f}%")
print(f"  Top Revenue City      : {top_city}")
print(f"  Highest Avg Spend Tier: {top_tier}")
print("\n[COMPLETE] All figures saved. Run to generate SQL queries next.")
print("=" * 60)
