"""
IndiaAQI-Forecast: GOV_DATA Cleaning Script
=============================================
Cleans government AQI data with:
- Missing value imputation (interpolation + statistical methods)
- Outlier detection and handling
- Normalization (Min-Max and Z-score)
- Data pivoting for ML-ready format
"""

import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import MinMaxScaler, StandardScaler
import warnings
warnings.filterwarnings('ignore')

# ============================================
# CONFIGURATION
# ============================================

INPUT_FILE = 'GOV_DATA/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69.csv'
OUTPUT_DIR = 'GOV_DATA'

# Pollutant thresholds for outlier detection (based on CPCB standards)
POLLUTANT_RANGES = {
    'PM2.5': {'min': 0, 'max': 500},      # µg/m³
    'PM10': {'min': 0, 'max': 600},       # µg/m³
    'NO2': {'min': 0, 'max': 400},        # ppb
    'SO2': {'min': 0, 'max': 800},        # ppb
    'CO': {'min': 0, 'max': 50000},       # ppb (high range for industrial areas)
    'OZONE': {'min': 0, 'max': 200},      # ppb
    'NH3': {'min': 0, 'max': 400},        # µg/m³
}

# ============================================
# DATA LOADING
# ============================================

def load_data(filepath):
    """Load and initial preprocessing of GOV_DATA"""
    print("=" * 70)
    print("📂 LOADING DATA")
    print("=" * 70)
    
    df = pd.read_csv(filepath, na_values=['NA', 'N/A', '', 'None', 'null', '-'])
    
    print(f"✓ Loaded {len(df):,} records")
    print(f"✓ Columns: {list(df.columns)}")
    print(f"✓ Unique states: {df['state'].nunique()}")
    print(f"✓ Unique cities: {df['city'].nunique()}")
    print(f"✓ Unique stations: {df['station'].nunique()}")
    print(f"✓ Pollutants: {df['pollutant_id'].unique().tolist()}")
    
    return df


# ============================================
# DATA CLEANING
# ============================================

def clean_column_names(df):
    """Standardize column names"""
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    return df


def parse_datetime(df):
    """Parse datetime column"""
    print("\n⏰ Parsing datetime...")
    
    df['last_update'] = pd.to_datetime(df['last_update'], format='%d-%m-%Y %H:%M:%S', errors='coerce')
    df['date'] = df['last_update'].dt.date
    df['hour'] = df['last_update'].dt.hour
    df['day_of_week'] = df['last_update'].dt.dayofweek
    df['month'] = df['last_update'].dt.month
    
    print(f"  ✓ Datetime parsed successfully")
    return df


def remove_duplicates(df):
    """Remove duplicate records"""
    print("\n🔄 Removing duplicates...")
    
    initial_count = len(df)
    df = df.drop_duplicates(subset=['state', 'city', 'station', 'last_update', 'pollutant_id'])
    removed = initial_count - len(df)
    
    print(f"  ✓ Removed {removed:,} duplicate records")
    return df


def handle_outliers(df, method='clip'):
    """Handle outliers in pollutant values"""
    print("\n📊 Handling outliers...")
    
    outlier_count = 0
    value_cols = ['pollutant_min', 'pollutant_max', 'pollutant_avg']
    
    for pollutant, ranges in POLLUTANT_RANGES.items():
        mask = df['pollutant_id'] == pollutant
        
        for col in value_cols:
            # Count outliers
            outliers = ((df.loc[mask, col] < ranges['min']) | 
                       (df.loc[mask, col] > ranges['max'])).sum()
            outlier_count += outliers
            
            if method == 'clip':
                # Clip values to valid range
                df.loc[mask, col] = df.loc[mask, col].clip(
                    lower=ranges['min'], 
                    upper=ranges['max']
                )
            elif method == 'nan':
                # Replace outliers with NaN
                df.loc[mask & ((df[col] < ranges['min']) | (df[col] > ranges['max'])), col] = np.nan
    
    print(f"  ✓ Handled {outlier_count:,} outlier values (method: {method})")
    return df


def fill_missing_values(df):
    """Fill missing values using multiple strategies"""
    print("\n🔧 Filling missing values...")
    
    value_cols = ['pollutant_min', 'pollutant_max', 'pollutant_avg']
    
    # Report initial missing
    initial_missing = df[value_cols].isnull().sum().sum()
    print(f"  Initial missing values: {initial_missing:,}")
    
    # Strategy 1: Forward/Backward fill within same station and pollutant
    print("  → Applying forward/backward fill by station...")
    df = df.sort_values(['station', 'pollutant_id', 'last_update'])
    
    for col in value_cols:
        df[col] = df.groupby(['station', 'pollutant_id'])[col].transform(
            lambda x: x.fillna(method='ffill').fillna(method='bfill')
        )
    
    after_ffill = df[value_cols].isnull().sum().sum()
    print(f"    Filled: {initial_missing - after_ffill:,} values")
    
    # Strategy 2: Interpolation within same city and pollutant
    print("  → Applying linear interpolation by city...")
    
    for col in value_cols:
        df[col] = df.groupby(['city', 'pollutant_id'])[col].transform(
            lambda x: x.interpolate(method='linear', limit_direction='both')
        )
    
    after_interp = df[value_cols].isnull().sum().sum()
    print(f"    Filled: {after_ffill - after_interp:,} values")
    
    # Strategy 3: Fill with pollutant median by state
    print("  → Applying state-level median fill...")
    
    for col in value_cols:
        df[col] = df.groupby(['state', 'pollutant_id'])[col].transform(
            lambda x: x.fillna(x.median())
        )
    
    after_median = df[value_cols].isnull().sum().sum()
    print(f"    Filled: {after_interp - after_median:,} values")
    
    # Strategy 4: Fill remaining with national pollutant median
    print("  → Applying national median fill for remaining...")
    
    for col in value_cols:
        df[col] = df.groupby('pollutant_id')[col].transform(
            lambda x: x.fillna(x.median())
        )
    
    final_missing = df[value_cols].isnull().sum().sum()
    print(f"    Filled: {after_median - final_missing:,} values")
    
    # Report final
    print(f"\n  ✓ Final missing values: {final_missing:,}")
    print(f"  ✓ Total filled: {initial_missing - final_missing:,} ({(initial_missing - final_missing)/max(initial_missing, 1)*100:.1f}%)")
    
    return df


# ============================================
# NORMALIZATION
# ============================================

def add_normalized_columns(df):
    """Add normalized versions of pollutant values"""
    print("\n📏 Adding normalized columns...")
    
    value_cols = ['pollutant_min', 'pollutant_max', 'pollutant_avg']
    
    # Min-Max Normalization (0-1 scale) by pollutant type
    print("  → Min-Max normalization by pollutant...")
    
    for col in value_cols:
        norm_col = f'{col}_minmax'
        df[norm_col] = df.groupby('pollutant_id')[col].transform(
            lambda x: (x - x.min()) / (x.max() - x.min() + 1e-10)
        )
    
    # Z-Score Normalization by pollutant type
    print("  → Z-Score normalization by pollutant...")
    
    for col in value_cols:
        zscore_col = f'{col}_zscore'
        df[zscore_col] = df.groupby('pollutant_id')[col].transform(
            lambda x: (x - x.mean()) / (x.std() + 1e-10)
        )
    
    print("  ✓ Added 6 normalized columns")
    return df


# ============================================
# DATA TRANSFORMATION
# ============================================

def pivot_pollutants(df):
    """Pivot data so each pollutant becomes a column"""
    print("\n🔄 Pivoting pollutants to columns...")
    
    # Create pivot for avg values
    pivot_df = df.pivot_table(
        index=['state', 'city', 'station', 'latitude', 'longitude', 'last_update', 'date', 'hour', 'month', 'day_of_week'],
        columns='pollutant_id',
        values='pollutant_avg',
        aggfunc='mean'
    ).reset_index()
    
    # Flatten column names
    pivot_df.columns = [col if col not in POLLUTANT_RANGES.keys() else f'{col}_avg' 
                        for col in pivot_df.columns]
    
    # Add min values
    pivot_min = df.pivot_table(
        index=['state', 'city', 'station', 'last_update'],
        columns='pollutant_id',
        values='pollutant_min',
        aggfunc='mean'
    ).reset_index()
    
    for pollutant in POLLUTANT_RANGES.keys():
        if pollutant in pivot_min.columns:
            col_name = f'{pollutant}_min'
            pivot_df[col_name] = pivot_min[pollutant].values if len(pivot_min) == len(pivot_df) else np.nan
    
    # Add max values
    pivot_max = df.pivot_table(
        index=['state', 'city', 'station', 'last_update'],
        columns='pollutant_id',
        values='pollutant_max',
        aggfunc='mean'
    ).reset_index()
    
    for pollutant in POLLUTANT_RANGES.keys():
        if pollutant in pivot_max.columns:
            col_name = f'{pollutant}_max'
            pivot_df[col_name] = pivot_max[pollutant].values if len(pivot_max) == len(pivot_df) else np.nan
    
    print(f"  ✓ Created pivot table with {len(pivot_df):,} records")
    print(f"  ✓ Columns: {list(pivot_df.columns)}")
    
    return pivot_df


def calculate_aqi(row):
    """Calculate AQI from individual pollutant values (India CPCB standard)"""
    
    # Sub-index breakpoints
    breakpoints = {
        'PM2.5_avg': [(0, 30, 0, 50), (31, 60, 51, 100), (61, 90, 101, 200), 
                      (91, 120, 201, 300), (121, 250, 301, 400), (251, 500, 401, 500)],
        'PM10_avg': [(0, 50, 0, 50), (51, 100, 51, 100), (101, 250, 101, 200),
                     (251, 350, 201, 300), (351, 430, 301, 400), (431, 600, 401, 500)],
        'NO2_avg': [(0, 40, 0, 50), (41, 80, 51, 100), (81, 180, 101, 200),
                    (181, 280, 201, 300), (281, 400, 301, 400), (401, 500, 401, 500)],
        'SO2_avg': [(0, 40, 0, 50), (41, 80, 51, 100), (81, 380, 101, 200),
                    (381, 800, 201, 300), (801, 1600, 301, 400), (1601, 2000, 401, 500)],
        'CO_avg': [(0, 1000, 0, 50), (1001, 2000, 51, 100), (2001, 10000, 101, 200),
                   (10001, 17000, 201, 300), (17001, 34000, 301, 400), (34001, 50000, 401, 500)],
        'OZONE_avg': [(0, 50, 0, 50), (51, 100, 51, 100), (101, 168, 101, 200),
                      (169, 208, 201, 300), (209, 400, 301, 400), (401, 500, 401, 500)],
        'NH3_avg': [(0, 200, 0, 50), (201, 400, 51, 100), (401, 800, 101, 200),
                    (801, 1200, 201, 300), (1201, 1800, 301, 400), (1801, 2400, 401, 500)],
    }
    
    sub_indices = []
    dominant_pollutant = None
    max_sub_index = 0
    
    for pollutant, bps in breakpoints.items():
        if pollutant not in row or pd.isna(row[pollutant]):
            continue
            
        value = row[pollutant]
        
        for bp_lo, bp_hi, i_lo, i_hi in bps:
            if bp_lo <= value <= bp_hi:
                sub_index = ((i_hi - i_lo) / (bp_hi - bp_lo)) * (value - bp_lo) + i_lo
                sub_indices.append(sub_index)
                
                if sub_index > max_sub_index:
                    max_sub_index = sub_index
                    dominant_pollutant = pollutant.replace('_avg', '')
                break
    
    aqi = max(sub_indices) if sub_indices else np.nan
    return pd.Series({'AQI': aqi, 'dominant_pollutant': dominant_pollutant})


def add_aqi_bucket(aqi):
    """Convert AQI to bucket category"""
    if pd.isna(aqi):
        return None
    elif aqi <= 50:
        return 'Good'
    elif aqi <= 100:
        return 'Satisfactory'
    elif aqi <= 200:
        return 'Moderate'
    elif aqi <= 300:
        return 'Poor'
    elif aqi <= 400:
        return 'Very Poor'
    else:
        return 'Severe'


# ============================================
# MAIN PIPELINE
# ============================================

def main():
    print("=" * 70)
    print("🧹 IndiaAQI-Forecast: GOV_DATA Cleaning Pipeline")
    print("=" * 70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # Load data
    df = load_data(INPUT_FILE)
    
    # Clean
    print("\n" + "=" * 70)
    print("🧹 CLEANING DATA")
    print("=" * 70)
    
    df = clean_column_names(df)
    df = parse_datetime(df)
    df = remove_duplicates(df)
    df = handle_outliers(df, method='clip')
    df = fill_missing_values(df)
    df = add_normalized_columns(df)
    
    # Save cleaned long format
    cleaned_file = f'{OUTPUT_DIR}/gov_data_cleaned.csv'
    df.to_csv(cleaned_file, index=False)
    print(f"\n✅ Saved cleaned data (long format): {cleaned_file}")
    
    # Create pivoted version
    print("\n" + "=" * 70)
    print("🔄 CREATING PIVOTED FORMAT")
    print("=" * 70)
    
    pivot_df = pivot_pollutants(df)
    
    # Calculate AQI for pivoted data
    print("\n📊 Calculating AQI...")
    aqi_data = pivot_df.apply(calculate_aqi, axis=1)
    pivot_df['AQI'] = aqi_data['AQI']
    pivot_df['dominant_pollutant'] = aqi_data['dominant_pollutant']
    pivot_df['AQI_bucket'] = pivot_df['AQI'].apply(add_aqi_bucket)
    
    # Fill remaining NaN in pivot
    pollutant_cols = [col for col in pivot_df.columns if any(p in col for p in POLLUTANT_RANGES.keys())]
    for col in pollutant_cols:
        pivot_df[col] = pivot_df[col].fillna(pivot_df[col].median())
    
    # Save pivoted version
    pivot_file = f'{OUTPUT_DIR}/gov_data_pivoted.csv'
    pivot_df.to_csv(pivot_file, index=False)
    print(f"✅ Saved pivoted data: {pivot_file}")
    
    # Create normalized pivoted version
    print("\n📏 Creating fully normalized dataset...")
    
    # Apply global normalization to numeric columns
    scaler_minmax = MinMaxScaler()
    scaler_zscore = StandardScaler()
    
    numeric_cols = pivot_df.select_dtypes(include=[np.number]).columns.tolist()
    numeric_cols = [c for c in numeric_cols if c not in ['latitude', 'longitude', 'hour', 'month', 'day_of_week']]
    
    normalized_df = pivot_df.copy()
    
    if numeric_cols:
        # Min-Max normalized version
        normalized_df[[f'{c}_norm' for c in numeric_cols]] = scaler_minmax.fit_transform(
            pivot_df[numeric_cols].fillna(0)
        )
    
    norm_file = f'{OUTPUT_DIR}/gov_data_normalized.csv'
    normalized_df.to_csv(norm_file, index=False)
    print(f"✅ Saved normalized data: {norm_file}")
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 SUMMARY")
    print("=" * 70)
    
    print(f"\n📁 Output Files:")
    print(f"   1. {cleaned_file} - Cleaned long format ({len(df):,} records)")
    print(f"   2. {pivot_file} - Pivoted wide format ({len(pivot_df):,} records)")
    print(f"   3. {norm_file} - Fully normalized ({len(normalized_df):,} records)")
    
    print(f"\n📈 Data Statistics:")
    print(f"   States: {df['state'].nunique()}")
    print(f"   Cities: {df['city'].nunique()}")
    print(f"   Stations: {df['station'].nunique()}")
    
    if 'AQI' in pivot_df.columns and pivot_df['AQI'].notna().any():
        print(f"\n📊 AQI Statistics:")
        print(f"   Mean: {pivot_df['AQI'].mean():.1f}")
        print(f"   Median: {pivot_df['AQI'].median():.1f}")
        print(f"   Min: {pivot_df['AQI'].min():.1f}")
        print(f"   Max: {pivot_df['AQI'].max():.1f}")
        
        print(f"\n🎯 AQI Distribution:")
        print(pivot_df['AQI_bucket'].value_counts().to_string())
    
    print(f"\n🏙️ Top 10 Cities by Record Count:")
    print(df.groupby('city').size().sort_values(ascending=False).head(10).to_string())
    
    print(f"\n📋 Sample Pivoted Data:")
    print(pivot_df.head(5).to_string())
    
    print(f"\n{'='*70}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
