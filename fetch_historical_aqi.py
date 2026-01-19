"""
IndiaAQI-Forecast: Historical AQI Data Collection Script
=========================================================
Fetches historical air quality data for Indian cities from OpenAQ API.
Data range: 2014 to present
Parameters: PM2.5, PM10, O3, CO, NO2, SO2 + Weather data

For the ML backbone of the fullstack AQI prediction web app.
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
import json

# ============================================
# CONFIGURATION
# ============================================

# OpenAQ API v2 (Free, no API key required for basic usage)
OPENAQ_BASE_URL = "https://api.openaq.org/v2"

# AQI Parameters to fetch
PARAMETERS = ['pm25', 'pm10', 'o3', 'co', 'no2', 'so2']

# Major Indian cities with monitoring stations
INDIAN_CITIES = [
    # Metro Cities
    'Delhi', 'Mumbai', 'Kolkata', 'Chennai', 'Bengaluru', 'Hyderabad',
    # State Capitals & Major Cities
    'Lucknow', 'Jaipur', 'Ahmedabad', 'Pune', 'Kanpur', 'Nagpur',
    'Patna', 'Bhopal', 'Indore', 'Vadodara', 'Surat', 'Ludhiana',
    'Agra', 'Varanasi', 'Chandigarh', 'Guwahati', 'Thiruvananthapuram',
    'Kochi', 'Visakhapatnam', 'Coimbatore', 'Madurai', 'Nashik',
    'Aurangabad', 'Jodhpur', 'Raipur', 'Ranchi', 'Gwalior',
    'Jabalpur', 'Amritsar', 'Faridabad', 'Ghaziabad', 'Noida',
    'Gurugram', 'Meerut', 'Rajkot', 'Jalandhar', 'Bhubaneswar',
    'Dehradun', 'Jammu', 'Srinagar', 'Shimla', 'Imphal',
    'Shillong', 'Agartala', 'Gangtok', 'Aizawl', 'Kohima'
]

OUTPUT_DIR = 'data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================
# HELPER FUNCTIONS
# ============================================

def get_locations_in_india():
    """Fetch all monitoring locations in India from OpenAQ"""
    print("🔍 Fetching all monitoring stations in India...")
    
    all_locations = []
    page = 1
    limit = 1000
    
    while True:
        url = f"{OPENAQ_BASE_URL}/locations"
        params = {
            'country': 'IN',
            'limit': limit,
            'page': page
        }
        
        try:
            response = requests.get(url, params=params, timeout=60)
            data = response.json()
            
            if 'results' not in data or not data['results']:
                break
                
            all_locations.extend(data['results'])
            print(f"  📍 Fetched page {page}: {len(data['results'])} locations")
            
            if len(data['results']) < limit:
                break
            page += 1
            time.sleep(0.5)
            
        except Exception as e:
            print(f"  ❌ Error fetching locations: {e}")
            break
    
    print(f"✅ Total locations found: {len(all_locations)}")
    return all_locations


def get_measurements(location_id, parameter, date_from, date_to):
    """Fetch measurements for a specific location and parameter"""
    url = f"{OPENAQ_BASE_URL}/measurements"
    
    all_measurements = []
    page = 1
    limit = 10000
    
    while True:
        params = {
            'location_id': location_id,
            'parameter': parameter,
            'date_from': date_from,
            'date_to': date_to,
            'limit': limit,
            'page': page
        }
        
        try:
            response = requests.get(url, params=params, timeout=120)
            data = response.json()
            
            if 'results' not in data or not data['results']:
                break
                
            all_measurements.extend(data['results'])
            
            if len(data['results']) < limit:
                break
            page += 1
            time.sleep(0.3)
            
        except Exception as e:
            print(f"    Error: {e}")
            break
    
    return all_measurements


def fetch_data_for_location(location, date_from, date_to):
    """Fetch all parameter data for a single location"""
    location_id = location['id']
    location_name = location['name']
    city = location.get('city', 'Unknown')
    
    # Get available parameters for this location
    available_params = [p['parameter'] for p in location.get('parameters', [])]
    
    records = []
    
    for param in PARAMETERS:
        if param not in available_params:
            continue
            
        measurements = get_measurements(location_id, param, date_from, date_to)
        
        for m in measurements:
            records.append({
                'location_id': location_id,
                'location_name': location_name,
                'city': city,
                'latitude': location.get('coordinates', {}).get('latitude'),
                'longitude': location.get('coordinates', {}).get('longitude'),
                'datetime_utc': m.get('date', {}).get('utc'),
                'datetime_local': m.get('date', {}).get('local'),
                'parameter': m.get('parameter'),
                'value': m.get('value'),
                'unit': m.get('unit')
            })
    
    return records


def pivot_measurements(df):
    """Pivot measurements from long to wide format"""
    if df.empty:
        return df
    
    # Create a copy
    df = df.copy()
    
    # Convert datetime
    df['datetime_utc'] = pd.to_datetime(df['datetime_utc'])
    df['date'] = df['datetime_utc'].dt.date
    
    # Aggregate daily averages
    daily = df.groupby(['location_id', 'location_name', 'city', 'latitude', 'longitude', 
                        'date', 'parameter'])['value'].mean().reset_index()
    
    # Pivot to wide format
    pivot_df = daily.pivot_table(
        index=['location_id', 'location_name', 'city', 'latitude', 'longitude', 'date'],
        columns='parameter',
        values='value',
        aggfunc='mean'
    ).reset_index()
    
    # Flatten column names
    pivot_df.columns = [col if col not in PARAMETERS else col.upper() 
                        for col in pivot_df.columns]
    
    return pivot_df


# ============================================
# MAIN DATA COLLECTION
# ============================================

def main():
    print("=" * 70)
    print("🌍 IndiaAQI-Forecast: Historical Data Collection")
    print("=" * 70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Parameters: {', '.join(PARAMETERS)}")
    print("=" * 70)
    
    # Step 1: Get all Indian monitoring locations
    locations = get_locations_in_india()
    
    if not locations:
        print("❌ No locations found. Exiting.")
        return
    
    # Save locations metadata
    locations_df = pd.DataFrame([{
        'id': loc['id'],
        'name': loc['name'],
        'city': loc.get('city', 'Unknown'),
        'latitude': loc.get('coordinates', {}).get('latitude'),
        'longitude': loc.get('coordinates', {}).get('longitude'),
        'parameters': ', '.join([p['parameter'] for p in loc.get('parameters', [])]),
        'first_updated': loc.get('firstUpdated'),
        'last_updated': loc.get('lastUpdated'),
        'measurements': loc.get('measurements', 0)
    } for loc in locations])
    
    locations_df.to_csv(f'{OUTPUT_DIR}/india_aqi_stations.csv', index=False)
    print(f"\n📁 Saved station metadata to {OUTPUT_DIR}/india_aqi_stations.csv")
    
    # Step 2: Define date range
    date_to = datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')
    date_from = '2014-01-01T00:00:00Z'
    
    print(f"\n📅 Date range: {date_from[:10]} to {date_to[:10]}")
    
    # Step 3: Fetch data for each location
    print("\n🔄 Fetching historical measurements...")
    
    all_records = []
    total_locations = len(locations)
    
    for i, location in enumerate(locations, 1):
        location_name = location['name']
        city = location.get('city', 'Unknown')
        
        # Check if location has any of our target parameters
        available_params = [p['parameter'] for p in location.get('parameters', [])]
        matching_params = [p for p in PARAMETERS if p in available_params]
        
        if not matching_params:
            continue
        
        print(f"\n[{i}/{total_locations}] {location_name} ({city})")
        print(f"  Available: {', '.join(matching_params)}")
        
        records = fetch_data_for_location(location, date_from, date_to)
        
        if records:
            all_records.extend(records)
            print(f"  ✓ Fetched {len(records)} measurements")
        else:
            print(f"  ⚠ No data available")
        
        # Rate limiting
        time.sleep(0.5)
        
        # Save intermediate results every 50 locations
        if i % 50 == 0 and all_records:
            temp_df = pd.DataFrame(all_records)
            temp_df.to_csv(f'{OUTPUT_DIR}/india_aqi_raw_temp.csv', index=False)
            print(f"\n💾 Intermediate save: {len(all_records)} records")
    
    # Step 4: Process and save final data
    print("\n" + "=" * 70)
    print("📊 Processing collected data...")
    print("=" * 70)
    
    if all_records:
        # Create raw DataFrame
        raw_df = pd.DataFrame(all_records)
        raw_df.to_csv(f'{OUTPUT_DIR}/india_aqi_raw.csv', index=False)
        print(f"✅ Raw data saved: {len(raw_df)} measurements")
        
        # Create pivoted daily data
        daily_df = pivot_measurements(raw_df)
        daily_df.to_csv(f'{OUTPUT_DIR}/india_aqi_daily.csv', index=False)
        print(f"✅ Daily aggregated data saved: {len(daily_df)} records")
        
        # Summary statistics
        print(f"\n📈 SUMMARY:")
        print(f"   Total measurements: {len(raw_df):,}")
        print(f"   Daily records: {len(daily_df):,}")
        print(f"   Unique locations: {raw_df['location_name'].nunique()}")
        print(f"   Cities covered: {raw_df['city'].nunique()}")
        print(f"   Date range: {raw_df['datetime_utc'].min()} to {raw_df['datetime_utc'].max()}")
        
        # Parameter coverage
        print(f"\n📊 Parameter coverage:")
        for param in PARAMETERS:
            count = len(raw_df[raw_df['parameter'] == param])
            print(f"   {param.upper()}: {count:,} measurements")
        
    else:
        print("❌ No data collected!")
    
    print(f"\n{'='*70}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
