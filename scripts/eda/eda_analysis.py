#!/usr/bin/env python3
"""
IndiaAQI-Forecast: Comprehensive Exploratory Data Analysis (EDA)
================================================================
Full panel EDA on normalized GOV_DATA with visualizations saved to plots/
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Set style for all plots
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")

# Create output directory
PLOTS_DIR = Path("plots")
PLOTS_DIR.mkdir(exist_ok=True)

print("=" * 70)
print("📊 IndiaAQI-Forecast: Comprehensive EDA Analysis")
print("=" * 70)

# Load data
print("\n📂 Loading normalized data...")
df = pd.read_csv("GOV_DATA/gov_data_normalized.csv")
print(f"✓ Loaded {len(df)} records with {len(df.columns)} columns")

# Basic info
print(f"\n📋 Dataset Overview:")
print(f"   Shape: {df.shape}")
print(f"   States: {df['state'].nunique()}")
print(f"   Cities: {df['city'].nunique()}")
print(f"   Stations: {df['station'].nunique()}")

# Pollutant columns
pollutant_cols = ['CO_avg', 'NH3_avg', 'NO2_avg', 'OZONE_avg', 'PM10_avg', 'PM2.5_avg', 'SO2_avg']
normalized_cols = [col + '_norm' for col in pollutant_cols]

# ============================================================================
# 1. DISTRIBUTION PLOTS
# ============================================================================
print("\n" + "=" * 70)
print("📈 1. DISTRIBUTION ANALYSIS")
print("=" * 70)

# 1.1 Pollutant Distribution Histograms
fig, axes = plt.subplots(2, 4, figsize=(16, 10))
axes = axes.flatten()

for i, col in enumerate(pollutant_cols):
    ax = axes[i]
    df[col].hist(bins=30, ax=ax, color=sns.color_palette("husl", 7)[i], edgecolor='black', alpha=0.7)
    ax.set_title(f'{col.replace("_avg", "")} Distribution', fontsize=12, fontweight='bold')
    ax.set_xlabel('Concentration (µg/m³)')
    ax.set_ylabel('Frequency')
    ax.axvline(df[col].mean(), color='red', linestyle='--', label=f'Mean: {df[col].mean():.1f}')
    ax.axvline(df[col].median(), color='green', linestyle='--', label=f'Median: {df[col].median():.1f}')
    ax.legend(fontsize=8)

# Hide empty subplot
axes[7].axis('off')

plt.suptitle('Distribution of Pollutant Concentrations', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(PLOTS_DIR / '01_pollutant_distributions.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 01_pollutant_distributions.png")

# 1.2 AQI Distribution
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Histogram
axes[0].hist(df['AQI'], bins=30, color='steelblue', edgecolor='black', alpha=0.7)
axes[0].axvline(df['AQI'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["AQI"].mean():.1f}')
axes[0].axvline(df['AQI'].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {df["AQI"].median():.1f}')
axes[0].set_title('AQI Distribution', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Air Quality Index (AQI)')
axes[0].set_ylabel('Frequency')
axes[0].legend()

# AQI bucket distribution
bucket_order = ['Good', 'Satisfactory', 'Moderate', 'Poor', 'Very Poor', 'Severe']
bucket_counts = df['AQI_bucket'].value_counts().reindex(bucket_order, fill_value=0)
colors = ['#00e400', '#ffff00', '#ff7e00', '#ff0000', '#8f3f97', '#7e0023']
axes[1].bar(bucket_counts.index, bucket_counts.values, color=colors, edgecolor='black')
axes[1].set_title('AQI Category Distribution', fontsize=14, fontweight='bold')
axes[1].set_xlabel('AQI Category')
axes[1].set_ylabel('Number of Stations')
axes[1].tick_params(axis='x', rotation=45)

for i, v in enumerate(bucket_counts.values):
    axes[1].text(i, v + 2, str(v), ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig(PLOTS_DIR / '02_aqi_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 02_aqi_distribution.png")

# 1.3 KDE Plots for Pollutants
fig, ax = plt.subplots(figsize=(12, 6))
for i, col in enumerate(pollutant_cols):
    sns.kdeplot(data=df, x=col, label=col.replace('_avg', ''), ax=ax, linewidth=2)
ax.set_title('Kernel Density Estimation of Pollutant Concentrations', fontsize=14, fontweight='bold')
ax.set_xlabel('Concentration (µg/m³)')
ax.set_ylabel('Density')
ax.legend(title='Pollutant')
plt.tight_layout()
plt.savefig(PLOTS_DIR / '03_pollutant_kde.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 03_pollutant_kde.png")

# ============================================================================
# 2. CORRELATION ANALYSIS
# ============================================================================
print("\n" + "=" * 70)
print("🔗 2. CORRELATION ANALYSIS")
print("=" * 70)

# 2.1 Pollutant Correlation Heatmap
fig, ax = plt.subplots(figsize=(10, 8))
corr_matrix = df[pollutant_cols + ['AQI']].corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdYlBu_r', center=0,
            fmt='.2f', linewidths=0.5, ax=ax, vmin=-1, vmax=1,
            annot_kws={'size': 10, 'weight': 'bold'})
ax.set_title('Pollutant Correlation Matrix', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(PLOTS_DIR / '04_correlation_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 04_correlation_heatmap.png")

# 2.2 Full Feature Correlation (including normalized)
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
fig, ax = plt.subplots(figsize=(16, 14))
corr_full = df[numeric_cols].corr()
sns.heatmap(corr_full, cmap='RdYlBu_r', center=0, ax=ax, 
            xticklabels=True, yticklabels=True, linewidths=0.1)
ax.set_title('Full Feature Correlation Matrix', fontsize=14, fontweight='bold')
plt.xticks(rotation=90, fontsize=8)
plt.yticks(fontsize=8)
plt.tight_layout()
plt.savefig(PLOTS_DIR / '05_full_correlation_matrix.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 05_full_correlation_matrix.png")

# 2.3 Pairplot for key pollutants
print("   Creating pairplot (this may take a moment)...")
pairplot_cols = ['PM2.5_avg', 'PM10_avg', 'NO2_avg', 'AQI']
g = sns.pairplot(df[pairplot_cols], diag_kind='kde', 
                 plot_kws={'alpha': 0.6, 's': 30},
                 diag_kws={'linewidth': 2})
g.fig.suptitle('Pairplot: Key Pollutants vs AQI', y=1.02, fontsize=14, fontweight='bold')
plt.savefig(PLOTS_DIR / '06_pairplot_pollutants.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 06_pairplot_pollutants.png")

# ============================================================================
# 3. GEOGRAPHICAL ANALYSIS
# ============================================================================
print("\n" + "=" * 70)
print("🗺️  3. GEOGRAPHICAL ANALYSIS")
print("=" * 70)

# 3.1 State-wise AQI Distribution
state_aqi = df.groupby('state')['AQI'].agg(['mean', 'std', 'count']).sort_values('mean', ascending=True)
fig, ax = plt.subplots(figsize=(14, 10))
colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(state_aqi)))
bars = ax.barh(state_aqi.index, state_aqi['mean'], color=colors, edgecolor='black', alpha=0.8)
ax.errorbar(state_aqi['mean'], state_aqi.index, xerr=state_aqi['std'], fmt='none', color='black', capsize=3)
ax.set_title('State-wise Average AQI (with Standard Deviation)', fontsize=14, fontweight='bold')
ax.set_xlabel('Average AQI')
ax.set_ylabel('State')

# Add value labels
for i, (v, c) in enumerate(zip(state_aqi['mean'], state_aqi['count'])):
    ax.text(v + 5, i, f'{v:.0f} (n={c})', va='center', fontsize=9)

plt.tight_layout()
plt.savefig(PLOTS_DIR / '07_state_aqi_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 07_state_aqi_distribution.png")

# 3.2 Top 15 Cities by AQI
city_aqi = df.groupby('city')['AQI'].mean().sort_values(ascending=False).head(15)
fig, ax = plt.subplots(figsize=(12, 8))
colors = plt.cm.Reds(np.linspace(0.4, 0.9, len(city_aqi)))
bars = ax.barh(city_aqi.index[::-1], city_aqi.values[::-1], color=colors[::-1], edgecolor='black')
ax.set_title('Top 15 Most Polluted Cities (by Average AQI)', fontsize=14, fontweight='bold')
ax.set_xlabel('Average AQI')
ax.set_ylabel('City')

for i, v in enumerate(city_aqi.values[::-1]):
    ax.text(v + 5, i, f'{v:.0f}', va='center', fontweight='bold')

plt.tight_layout()
plt.savefig(PLOTS_DIR / '08_top_polluted_cities.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 08_top_polluted_cities.png")

# 3.3 Geographic Scatter Plot (Lat/Long vs AQI)
fig, ax = plt.subplots(figsize=(14, 10))
scatter = ax.scatter(df['longitude'], df['latitude'], c=df['AQI'], 
                     cmap='RdYlGn_r', s=60, alpha=0.7, edgecolors='black', linewidth=0.5)
cbar = plt.colorbar(scatter, ax=ax, label='AQI')
ax.set_title('Geographical Distribution of AQI Across India', fontsize=14, fontweight='bold')
ax.set_xlabel('Longitude')
ax.set_ylabel('Latitude')

# Annotate major cities
major_cities = df.groupby('city').agg({'latitude': 'first', 'longitude': 'first', 'AQI': 'mean'})
major_cities = major_cities.nlargest(10, 'AQI')
for city, row in major_cities.iterrows():
    ax.annotate(city, (row['longitude'], row['latitude']), fontsize=8, alpha=0.8,
                xytext=(5, 5), textcoords='offset points')

plt.tight_layout()
plt.savefig(PLOTS_DIR / '09_geographic_aqi_scatter.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 09_geographic_aqi_scatter.png")

# ============================================================================
# 4. POLLUTANT ANALYSIS
# ============================================================================
print("\n" + "=" * 70)
print("🏭 4. POLLUTANT ANALYSIS")
print("=" * 70)

# 4.1 Dominant Pollutant Distribution
fig, ax = plt.subplots(figsize=(10, 6))
dominant_counts = df['dominant_pollutant'].value_counts()
colors = sns.color_palette("Set2", len(dominant_counts))
wedges, texts, autotexts = ax.pie(dominant_counts.values, labels=dominant_counts.index, 
                                   autopct='%1.1f%%', colors=colors, explode=[0.05]*len(dominant_counts),
                                   shadow=True, startangle=90)
ax.set_title('Distribution of Dominant Pollutants', fontsize=14, fontweight='bold')
for autotext in autotexts:
    autotext.set_fontweight('bold')
plt.tight_layout()
plt.savefig(PLOTS_DIR / '10_dominant_pollutant_pie.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 10_dominant_pollutant_pie.png")

# 4.2 Boxplots for Pollutants
fig, ax = plt.subplots(figsize=(14, 7))
df_melt = df[pollutant_cols].melt(var_name='Pollutant', value_name='Concentration')
df_melt['Pollutant'] = df_melt['Pollutant'].str.replace('_avg', '')
sns.boxplot(data=df_melt, x='Pollutant', y='Concentration', palette='Set2', ax=ax)
ax.set_title('Pollutant Concentration Boxplots', fontsize=14, fontweight='bold')
ax.set_xlabel('Pollutant')
ax.set_ylabel('Concentration (µg/m³)')
plt.tight_layout()
plt.savefig(PLOTS_DIR / '11_pollutant_boxplots.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 11_pollutant_boxplots.png")

# 4.3 Violin Plots by AQI Category
fig, axes = plt.subplots(2, 2, figsize=(14, 12))
key_pollutants = ['PM2.5_avg', 'PM10_avg', 'NO2_avg', 'CO_avg']

for ax, pollutant in zip(axes.flatten(), key_pollutants):
    order = ['Good', 'Satisfactory', 'Moderate', 'Poor', 'Very Poor', 'Severe']
    available_order = [o for o in order if o in df['AQI_bucket'].values]
    sns.violinplot(data=df, x='AQI_bucket', y=pollutant, order=available_order, 
                   palette='RdYlGn_r', ax=ax)
    ax.set_title(f'{pollutant.replace("_avg", "")} by AQI Category', fontsize=12, fontweight='bold')
    ax.set_xlabel('AQI Category')
    ax.set_ylabel('Concentration (µg/m³)')
    ax.tick_params(axis='x', rotation=45)

plt.suptitle('Pollutant Distribution by AQI Category', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(PLOTS_DIR / '12_violin_by_aqi_category.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 12_violin_by_aqi_category.png")

# ============================================================================
# 5. NORMALIZED DATA ANALYSIS
# ============================================================================
print("\n" + "=" * 70)
print("📏 5. NORMALIZED DATA ANALYSIS")
print("=" * 70)

# 5.1 Normalized Pollutant Distributions
fig, axes = plt.subplots(2, 4, figsize=(16, 10))
axes = axes.flatten()

for i, col in enumerate(normalized_cols):
    ax = axes[i]
    df[col].hist(bins=30, ax=ax, color=sns.color_palette("viridis", 7)[i], edgecolor='black', alpha=0.7)
    ax.set_title(f'{col.replace("_avg_norm", "")} (Normalized)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Normalized Value (0-1)')
    ax.set_ylabel('Frequency')

axes[7].axis('off')
plt.suptitle('Distribution of Normalized Pollutant Values', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(PLOTS_DIR / '13_normalized_distributions.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 13_normalized_distributions.png")

# 5.2 Radar Chart for Top 5 Polluted Cities
fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))

top_cities = df.groupby('city')[normalized_cols].mean().nlargest(5, 'PM2.5_avg_norm')
angles = np.linspace(0, 2 * np.pi, len(normalized_cols), endpoint=False).tolist()
angles += angles[:1]  # Complete the loop

colors = plt.cm.Set1(np.linspace(0, 1, 5))
for i, (city, row) in enumerate(top_cities.iterrows()):
    values = row.values.tolist()
    values += values[:1]
    ax.plot(angles, values, 'o-', linewidth=2, label=city, color=colors[i])
    ax.fill(angles, values, alpha=0.1, color=colors[i])

ax.set_xticks(angles[:-1])
ax.set_xticklabels([col.replace('_avg_norm', '') for col in normalized_cols], fontsize=10)
ax.set_title('Pollutant Profile: Top 5 Polluted Cities', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
plt.tight_layout()
plt.savefig(PLOTS_DIR / '14_radar_top_polluted_cities.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 14_radar_top_polluted_cities.png")

# ============================================================================
# 6. STATISTICAL SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print("📊 6. STATISTICAL SUMMARY")
print("=" * 70)

# 6.1 Summary Statistics Table
fig, ax = plt.subplots(figsize=(14, 8))
ax.axis('off')

stats_df = df[pollutant_cols + ['AQI']].describe().T
stats_df = stats_df.round(2)
stats_df.columns = ['Count', 'Mean', 'Std', 'Min', '25%', '50%', '75%', 'Max']

table = ax.table(cellText=stats_df.values,
                 rowLabels=[col.replace('_avg', '') for col in stats_df.index],
                 colLabels=stats_df.columns,
                 cellLoc='center',
                 loc='center',
                 colColours=['#4472C4']*8,
                 rowColours=['#E7E6E6']*len(stats_df))

table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1.2, 1.8)

# Style header
for i in range(8):
    table[(0, i)].set_text_props(color='white', fontweight='bold')

ax.set_title('Descriptive Statistics Summary', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig(PLOTS_DIR / '15_statistical_summary_table.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 15_statistical_summary_table.png")

# 6.2 Missing Values Heatmap (for original data verification)
fig, ax = plt.subplots(figsize=(12, 6))
missing = df.isnull().sum()
ax.bar(range(len(missing)), missing.values, color='steelblue', edgecolor='black')
ax.set_xticks(range(len(missing)))
ax.set_xticklabels(missing.index, rotation=90, fontsize=8)
ax.set_title('Missing Values per Column (Cleaned Dataset)', fontsize=14, fontweight='bold')
ax.set_xlabel('Column')
ax.set_ylabel('Missing Count')
plt.tight_layout()
plt.savefig(PLOTS_DIR / '16_missing_values.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 16_missing_values.png")

# ============================================================================
# 7. ADVANCED ANALYSIS
# ============================================================================
print("\n" + "=" * 70)
print("🔬 7. ADVANCED ANALYSIS")
print("=" * 70)

# 7.1 Cluster Analysis Preview (using AQI buckets)
fig, ax = plt.subplots(figsize=(12, 8))
for bucket in ['Good', 'Satisfactory', 'Moderate', 'Poor', 'Very Poor', 'Severe']:
    if bucket in df['AQI_bucket'].values:
        subset = df[df['AQI_bucket'] == bucket]
        ax.scatter(subset['PM2.5_avg'], subset['PM10_avg'], label=bucket, alpha=0.7, s=50)

ax.set_title('PM2.5 vs PM10 by AQI Category', fontsize=14, fontweight='bold')
ax.set_xlabel('PM2.5 (µg/m³)')
ax.set_ylabel('PM10 (µg/m³)')
ax.legend(title='AQI Category')
plt.tight_layout()
plt.savefig(PLOTS_DIR / '17_pm_scatter_by_category.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 17_pm_scatter_by_category.png")

# 7.2 Pollutant Ratios Analysis
df['PM_ratio'] = df['PM2.5_avg'] / (df['PM10_avg'] + 1e-6)
df['NOx_O3_ratio'] = df['NO2_avg'] / (df['OZONE_avg'] + 1e-6)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# PM ratio
axes[0].hist(df['PM_ratio'].clip(0, 5), bins=30, color='coral', edgecolor='black', alpha=0.7)
axes[0].axvline(df['PM_ratio'].median(), color='red', linestyle='--', label=f'Median: {df["PM_ratio"].median():.2f}')
axes[0].set_title('PM2.5/PM10 Ratio Distribution', fontsize=14, fontweight='bold')
axes[0].set_xlabel('PM2.5/PM10 Ratio')
axes[0].set_ylabel('Frequency')
axes[0].legend()

# NOx/O3 ratio
axes[1].hist(df['NOx_O3_ratio'].clip(0, 10), bins=30, color='steelblue', edgecolor='black', alpha=0.7)
axes[1].axvline(df['NOx_O3_ratio'].median(), color='red', linestyle='--', label=f'Median: {df["NOx_O3_ratio"].median():.2f}')
axes[1].set_title('NO2/Ozone Ratio Distribution', fontsize=14, fontweight='bold')
axes[1].set_xlabel('NO2/Ozone Ratio')
axes[1].set_ylabel('Frequency')
axes[1].legend()

plt.tight_layout()
plt.savefig(PLOTS_DIR / '18_pollutant_ratios.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 18_pollutant_ratios.png")

# 7.3 Joint Plot: AQI vs PM2.5
g = sns.jointplot(data=df, x='PM2.5_avg', y='AQI', kind='reg', height=8,
                  marginal_kws={'bins': 30}, joint_kws={'scatter_kws': {'alpha': 0.5}})
g.fig.suptitle('Joint Distribution: PM2.5 vs AQI', y=1.02, fontsize=14, fontweight='bold')
plt.savefig(PLOTS_DIR / '19_joint_pm25_aqi.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 19_joint_pm25_aqi.png")

# 7.4 Heatmap of Pollutants by State (Top 15 States)
top_states = df.groupby('state')['AQI'].mean().nlargest(15).index
state_pollutants = df[df['state'].isin(top_states)].groupby('state')[pollutant_cols].mean()
state_pollutants.columns = [col.replace('_avg', '') for col in state_pollutants.columns]

fig, ax = plt.subplots(figsize=(12, 10))
sns.heatmap(state_pollutants, annot=True, fmt='.0f', cmap='YlOrRd', ax=ax,
            linewidths=0.5, cbar_kws={'label': 'Concentration (µg/m³)'})
ax.set_title('Average Pollutant Levels by State (Top 15)', fontsize=14, fontweight='bold')
ax.set_xlabel('Pollutant')
ax.set_ylabel('State')
plt.tight_layout()
plt.savefig(PLOTS_DIR / '20_state_pollutant_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Saved: 20_state_pollutant_heatmap.png")

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print("✅ EDA COMPLETE!")
print("=" * 70)

plots_generated = list(PLOTS_DIR.glob('*.png'))
print(f"\n📁 Output Directory: {PLOTS_DIR.absolute()}")
print(f"📊 Total Plots Generated: {len(plots_generated)}")

print("\n📋 Generated Plots:")
for i, plot in enumerate(sorted(plots_generated), 1):
    print(f"   {i:2}. {plot.name}")

# Key insights
print("\n" + "=" * 70)
print("🔍 KEY INSIGHTS")
print("=" * 70)

print(f"""
📈 Distribution:
   - AQI Range: {df['AQI'].min():.0f} - {df['AQI'].max():.0f}
   - AQI Mean: {df['AQI'].mean():.1f} ± {df['AQI'].std():.1f}
   - Most Common Category: {df['AQI_bucket'].mode()[0]}

🏭 Pollutants:
   - Dominant Pollutant: {df['dominant_pollutant'].mode()[0]} ({(df['dominant_pollutant'] == df['dominant_pollutant'].mode()[0]).mean()*100:.1f}%)
   - Highest PM2.5: {df['PM2.5_avg'].max():.0f} µg/m³
   - Highest PM10: {df['PM10_avg'].max():.0f} µg/m³

🗺️  Geography:
   - Most Polluted State: {df.groupby('state')['AQI'].mean().idxmax()}
   - Least Polluted State: {df.groupby('state')['AQI'].mean().idxmin()}
   - Most Polluted City: {df.groupby('city')['AQI'].mean().idxmax()}

🔗 Correlations:
   - PM2.5-AQI Correlation: {df['PM2.5_avg'].corr(df['AQI']):.3f}
   - PM10-AQI Correlation: {df['PM10_avg'].corr(df['AQI']):.3f}
   - PM2.5-PM10 Correlation: {df['PM2.5_avg'].corr(df['PM10_avg']):.3f}
""")

print("=" * 70)
print("🎉 All plots saved to 'plots/' directory!")
print("=" * 70)
