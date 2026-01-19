"""
IndiaAQI-Forecast: Combined Data Pipeline
==========================================
Master script that combines all data sources:
1. Kaggle historical AQI data (2015-2020)
2. OpenAQ historical data (2014-present)
3. Weather data from Open-Meteo
4. Real-time data from WAQI API

Creates a unified dataset for ML model training.
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================
# CONFIGURATION
# ============================================

DATA_DIR = 'data'
OUTPUT_FILE = f'{DATA_DIR}/india_aqi_combined_dataset.csv'

# AQI Bucket definitions (India CPCB standard)
AQI_BUCKETS = {
    (0, 50): 'Good',
    (51, 100): 'Satisfactory', 
    (101, 200): 'Moderate',
    (201, 300): 'Poor',
    (301, 400): 'Very Poor',
    (401, 500): 'Severe'
}

# State mapping for cities
CITY_STATE_MAP = {
    'Delhi': 'Delhi',
    'New Delhi': 'Delhi',
    'Mumbai': 'Maharashtra',
    'Kolkata': 'West Bengal',
    'Chennai': 'Tamil Nadu',
    'Bengaluru': 'Karnataka',
    'Bangalore': 'Karnataka',
    'Hyderabad': 'Telangana',
    'Ahmedabad': 'Gujarat',
    'Pune': 'Maharashtra',
    'Jaipur': 'Rajasthan',
    'Lucknow': 'Uttar Pradesh',
    'Kanpur': 'Uttar Pradesh',
    'Nagpur': 'Maharashtra',
    'Patna': 'Bihar',
    'Bhopal': 'Madhya Pradesh',
    'Indore': 'Madhya Pradesh',
    'Vadodara': 'Gujarat',
    'Surat': 'Gujarat',
    'Ludhiana': 'Punjab',
    'Agra': 'Uttar Pradesh',
    'Varanasi': 'Uttar Pradesh',
    'Chandigarh': 'Chandigarh',
    'Guwahati': 'Assam',
    'Thiruvananthapuram': 'Kerala',
    'Kochi': 'Kerala',
    'Visakhapatnam': 'Andhra Pradesh',
    'Coimbatore': 'Tamil Nadu',
    'Madurai': 'Tamil Nadu',
    'Nashik': 'Maharashtra',
    'Aurangabad': 'Maharashtra',
    'Jodhpur': 'Rajasthan',
    'Raipur': 'Chhattisgarh',
    'Ranchi': 'Jharkhand',
    'Gwalior': 'Madhya Pradesh',
    'Jabalpur': 'Madhya Pradesh',
    'Amritsar': 'Punjab',
    'Faridabad': 'Haryana',
    'Ghaziabad': 'Uttar Pradesh',
    'Noida': 'Uttar Pradesh',
    'Gurugram': 'Haryana',
    'Meerut': 'Uttar Pradesh',
    'Rajkot': 'Gujarat',
    'Jalandhar': 'Punjab',
    'Bhubaneswar': 'Odisha',
    'Dehradun': 'Uttarakhand',
    'Jammu': 'Jammu & Kashmir',
    'Srinagar': 'Jammu & Kashmir',
    'Shimla': 'Himachal Pradesh',
    'Imphal': 'Manipur',
    'Shillong': 'Meghalaya',
    'Agartala': 'Tripura',
    'Gangtok': 'Sikkim',
    'Aizawl': 'Mizoram',
    'Kohima': 'Nagaland',
}


def get_aqi_bucket(aqi):
    """Convert AQI value to bucket category"""
    if pd.isna(aqi):
        return None
    for (low, high), bucket in AQI_BUCKETS.items():
        if low <= aqi <= high:
            return bucket
    if aqi > 500:
        return 'Severe'
    return None


def calculate_aqi(row):
    """Calculate AQI from pollutant values using India CPCB formula"""
    # Simplified AQI calculation (dominant pollutant method)
    pollutants = {
        'PM2.5': row.get('PM2.5', np.nan),
        'PM10': row.get('PM10', np.nan),
        'NO2': row.get('NO2', np.nan),
        'SO2': row.get('SO2', np.nan),
        'CO': row.get('CO', np.nan),
        'O3': row.get('O3', np.nan),
    }
    
    # Sub-index breakpoints for each pollutant (India standard)
    breakpoints = {
        'PM2.5': [(0, 30, 0, 50), (31, 60, 51, 100), (61, 90, 101, 200), 
                  (91, 120, 201, 300), (121, 250, 301, 400), (251, 500, 401, 500)],
        'PM10': [(0, 50, 0, 50), (51, 100, 51, 100), (101, 250, 101, 200),
                 (251, 350, 201, 300), (351, 430, 301, 400), (431, 500, 401, 500)],
        'NO2': [(0, 40, 0, 50), (41, 80, 51, 100), (81, 180, 101, 200),
                (181, 280, 201, 300), (281, 400, 301, 400), (401, 500, 401, 500)],
        'SO2': [(0, 40, 0, 50), (41, 80, 51, 100), (81, 380, 101, 200),
                (381, 800, 201, 300), (801, 1600, 301, 400), (1601, 2000, 401, 500)],
        'CO': [(0, 1, 0, 50), (1.1, 2, 51, 100), (2.1, 10, 101, 200),
               (10.1, 17, 201, 300), (17.1, 34, 301, 400), (34.1, 50, 401, 500)],
        'O3': [(0, 50, 0, 50), (51, 100, 51, 100), (101, 168, 101, 200),
               (169, 208, 201, 300), (209, 748, 301, 400), (749, 1000, 401, 500)],
    }
    
    sub_indices = []
    for pollutant, value in pollutants.items():
        if pd.notna(value) and pollutant in breakpoints:
            for bp_lo, bp_hi, i_lo, i_hi in breakpoints[pollutant]:
                if bp_lo <= value <= bp_hi:
                    sub_index = ((i_hi - i_lo) / (bp_hi - bp_lo)) * (value - bp_lo) + i_lo
                    sub_indices.append(sub_index)
                    break
    
    return max(sub_indices) if sub_indices else np.nan


def load_kaggle_data():
    """Load Kaggle AQI dataset"""
    print("📂 Loading Kaggle dataset...")
    
    kaggle_files = {
        'city_day': f'{DATA_DIR}/city_day.csv',
        'city_hour': f'{DATA_DIR}/city_hour.csv',
        'station_day': f'{DATA_DIR}/station_day.csv',
    }
    
    dfs = {}
    for name, path in kaggle_files.items():
        if os.path.exists(path):
            df = pd.read_csv(path)
            dfs[name] = df
            print(f"  ✓ {name}: {len(df):,} records")
    
    return dfs


def load_openaq_data():
    """Load OpenAQ historical data"""
    print("📂 Loading OpenAQ data...")
    
    path = f'{DATA_DIR}/india_aqi_daily.csv'
    if os.path.exists(path):
        df = pd.read_csv(path)
        print(f"  ✓ OpenAQ daily: {len(df):,} records")
        return df
    return None


def load_weather_data():
    """Load weather data"""
    print("📂 Loading weather data...")
    
    path = f'{DATA_DIR}/india_weather_historical.csv'
    if os.path.exists(path):
        df = pd.read_csv(path)
        print(f"  ✓ Weather: {len(df):,} records")
        return df
    return None


def process_kaggle_data(dfs):
    """Process Kaggle city_day data"""
    if 'city_day' not in dfs:
        return None
    
    df = dfs['city_day'].copy()
    
    # Standardize column names
    df.columns = df.columns.str.strip()
    
    # Rename columns
    column_map = {
        'City': 'city',
        'Date': 'date',
        'PM2.5': 'PM2.5',
        'PM10': 'PM10',
        'NO': 'NO',
        'NO2': 'NO2',
        'NOx': 'NOx',
        'NH3': 'NH3',
        'CO': 'CO',
        'SO2': 'SO2',
        'O3': 'O3',
        'Benzene': 'benzene',
        'Toluene': 'toluene',
        'Xylene': 'xylene',
        'AQI': 'AQI',
        'AQI_Bucket': 'AQI_bucket'
    }
    df = df.rename(columns=column_map)
    
    # Convert date
    df['date'] = pd.to_datetime(df['date'])
    
    # Add state
    df['state'] = df['city'].map(CITY_STATE_MAP)
    
    # Add source
    df['source'] = 'kaggle'
    
    return df


def merge_weather_data(aqi_df, weather_df):
    """Merge weather data with AQI data"""
    if weather_df is None or aqi_df is None:
        return aqi_df
    
    print("🔗 Merging weather data...")
    
    # Prepare weather data
    weather_df = weather_df.copy()
    weather_df['date'] = pd.to_datetime(weather_df['date'])
    
    # Standardize city names
    weather_df['city'] = weather_df['city'].str.strip()
    aqi_df['city'] = aqi_df['city'].str.strip()
    
    # Merge
    merged = aqi_df.merge(
        weather_df[['city', 'date', 'temp_mean', 'temp_max', 'temp_min', 
                   'humidity', 'dew_point', 'wind_speed_mean', 'pressure',
                   'precipitation', 'rain']],
        on=['city', 'date'],
        how='left'
    )
    
    return merged


def add_temporal_features(df):
    """Add time-based features for ML"""
    print("⏰ Adding temporal features...")
    
    df = df.copy()
    
    # Basic temporal features
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['day_of_week'] = df['date'].dt.dayofweek
    df['day_of_year'] = df['date'].dt.dayofyear
    df['week_of_year'] = df['date'].dt.isocalendar().week
    df['quarter'] = df['date'].dt.quarter
    df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
    
    # Season (India)
    def get_season(month):
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Summer'
        elif month in [6, 7, 8, 9]:
            return 'Monsoon'
        else:
            return 'Post-Monsoon'
    
    df['season'] = df['month'].apply(get_season)
    
    # Festival periods (approximate)
    df['is_diwali_period'] = ((df['month'] == 10) | 
                              ((df['month'] == 11) & (df['day'] <= 15))).astype(int)
    
    return df


def add_lag_features(df, lags=[1, 3, 7, 14, 30]):
    """Add lagged features for time series"""
    print("📈 Adding lag features...")
    
    df = df.sort_values(['city', 'date'])
    
    for lag in lags:
        for col in ['AQI', 'PM2.5', 'PM10']:
            if col in df.columns:
                df[f'{col}_lag_{lag}'] = df.groupby('city')[col].shift(lag)
    
    # Rolling statistics
    for window in [7, 14, 30]:
        for col in ['AQI', 'PM2.5', 'PM10']:
            if col in df.columns:
                df[f'{col}_rolling_mean_{window}'] = (
                    df.groupby('city')[col]
                    .transform(lambda x: x.rolling(window, min_periods=1).mean())
                )
                df[f'{col}_rolling_std_{window}'] = (
                    df.groupby('city')[col]
                    .transform(lambda x: x.rolling(window, min_periods=1).std())
                )
    
    return df


def main():
    print("=" * 70)
    print("🔄 IndiaAQI-Forecast: Combined Data Pipeline")
    print("=" * 70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # Load all data sources
    print("\n" + "=" * 70)
    print("📥 LOADING DATA SOURCES")
    print("=" * 70)
    
    kaggle_dfs = load_kaggle_data()
    openaq_df = load_openaq_data()
    weather_df = load_weather_data()
    
    # Process Kaggle data
    print("\n" + "=" * 70)
    print("⚙️ PROCESSING DATA")
    print("=" * 70)
    
    combined_df = None
    
    if kaggle_dfs and 'city_day' in kaggle_dfs:
        combined_df = process_kaggle_data(kaggle_dfs)
        print(f"  ✓ Kaggle data processed: {len(combined_df):,} records")
    
    # Merge weather data
    if combined_df is not None and weather_df is not None:
        combined_df = merge_weather_data(combined_df, weather_df)
        print(f"  ✓ Weather data merged")
    
    if combined_df is None:
        print("❌ No data to process. Please run the data collection scripts first:")
        print("   1. python download_kaggle_data.py")
        print("   2. python fetch_weather_data.py")
        print("   3. python fetch_historical_aqi.py")
        return
    
    # Add features
    print("\n" + "=" * 70)
    print("🛠️ FEATURE ENGINEERING")
    print("=" * 70)
    
    combined_df = add_temporal_features(combined_df)
    combined_df = add_lag_features(combined_df)
    
    # Calculate AQI if missing
    if 'AQI' not in combined_df.columns or combined_df['AQI'].isna().all():
        print("  Calculating AQI from pollutants...")
        combined_df['AQI'] = combined_df.apply(calculate_aqi, axis=1)
    
    # Add AQI bucket if missing
    if 'AQI_bucket' not in combined_df.columns:
        combined_df['AQI_bucket'] = combined_df['AQI'].apply(get_aqi_bucket)
    
    # Sort and reset index
    combined_df = combined_df.sort_values(['city', 'date']).reset_index(drop=True)
    
    # Save combined dataset
    print("\n" + "=" * 70)
    print("💾 SAVING COMBINED DATASET")
    print("=" * 70)
    
    combined_df.to_csv(OUTPUT_FILE, index=False)
    print(f"✅ Saved to: {OUTPUT_FILE}")
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 DATASET SUMMARY")
    print("=" * 70)
    print(f"Total records: {len(combined_df):,}")
    print(f"Cities: {combined_df['city'].nunique()}")
    print(f"States: {combined_df['state'].nunique()}")
    print(f"Date range: {combined_df['date'].min()} to {combined_df['date'].max()}")
    print(f"Columns: {len(combined_df.columns)}")
    
    print(f"\n📋 Columns:")
    print(f"   {list(combined_df.columns)}")
    
    print(f"\n📈 AQI Statistics:")
    print(f"   Mean: {combined_df['AQI'].mean():.1f}")
    print(f"   Std: {combined_df['AQI'].std():.1f}")
    print(f"   Min: {combined_df['AQI'].min():.1f}")
    print(f"   Max: {combined_df['AQI'].max():.1f}")
    
    print(f"\n🏙️ Top 10 Cities by Record Count:")
    print(combined_df['city'].value_counts().head(10).to_string())
    
    print(f"\n🎯 AQI Bucket Distribution:")
    print(combined_df['AQI_bucket'].value_counts().to_string())
    
    print(f"\n⚠️ Missing Data:")
    missing = combined_df.isnull().sum()
    missing_pct = (missing / len(combined_df) * 100).round(2)
    for col in ['AQI', 'PM2.5', 'PM10', 'NO2', 'SO2', 'CO', 'O3']:
        if col in missing.index:
            print(f"   {col}: {missing[col]:,} ({missing_pct[col]:.1f}%)")
    
    print(f"\n{'='*70}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
