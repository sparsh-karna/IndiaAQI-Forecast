import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

# ============================================
# CONFIGURATION
# ============================================
API_TOKEN = '8afe31d90c67a4178d8a37aeddae06f3a9a309b4'

# Major cities representing all Indian states and UTs with their station IDs
# Using WAQI station search to get accurate data
INDIAN_CITIES = {
    'Andhra Pradesh': ['Visakhapatnam', 'Vijayawada', 'Amaravati'],
    'Arunachal Pradesh': ['Naharlagun'],
    'Assam': ['Guwahati'],
    'Bihar': ['Patna', 'Muzaffarpur', 'Gaya'],
    'Chhattisgarh': ['Raipur'],
    'Goa': ['Panaji', 'Margao'],
    'Gujarat': ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot'],
    'Haryana': ['Gurugram', 'Faridabad', 'Hisar', 'Rohtak'],
    'Himachal Pradesh': ['Shimla', 'Dharamshala'],
    'Jharkhand': ['Ranchi', 'Jamshedpur', 'Dhanbad'],
    'Karnataka': ['Bengaluru', 'Mysuru', 'Hubli'],
    'Kerala': ['Thiruvananthapuram', 'Kochi', 'Kozhikode'],
    'Madhya Pradesh': ['Bhopal', 'Indore', 'Jabalpur', 'Gwalior'],
    'Maharashtra': ['Mumbai', 'Pune', 'Nagpur', 'Nashik', 'Aurangabad'],
    'Manipur': ['Imphal'],
    'Meghalaya': ['Shillong'],
    'Mizoram': ['Aizawl'],
    'Nagaland': ['Kohima', 'Dimapur'],
    'Odisha': ['Bhubaneswar', 'Cuttack'],
    'Punjab': ['Ludhiana', 'Amritsar', 'Jalandhar', 'Patiala'],
    'Rajasthan': ['Jaipur', 'Jodhpur', 'Udaipur', 'Kota'],
    'Sikkim': ['Gangtok'],
    'Tamil Nadu': ['Chennai', 'Coimbatore', 'Madurai', 'Tiruchirappalli'],
    'Telangana': ['Hyderabad'],
    'Tripura': ['Agartala'],
    'Uttar Pradesh': ['Lucknow', 'Kanpur', 'Varanasi', 'Agra', 'Noida', 'Ghaziabad'],
    'Uttarakhand': ['Dehradun', 'Haridwar'],
    'West Bengal': ['Kolkata', 'Howrah', 'Durgapur', 'Asansol'],
    'Delhi': ['Delhi'],
    'Chandigarh': ['Chandigarh'],
    'Puducherry': ['Pondicherry'],
    'Jammu & Kashmir': ['Srinagar', 'Jammu'],
    'Ladakh': ['Leh']
}

OUTPUT_FILE = 'india_aqi_historical_data_2014_current.csv'
BASE_URL = 'https://api.waqi.info'

# ============================================
# HELPER FUNCTIONS
# ============================================

def search_station(city_name):
    """Search for AQI station by city name"""
    url = f"{BASE_URL}/search/?token={API_TOKEN}&keyword={city_name}"
    try:
        response = requests.get(url, timeout=30)
        data = response.json()
        if data['status'] == 'ok' and data['data']:
            # Filter for India stations
            india_stations = [s for s in data['data'] if 'India' in s['station']['name']]
            if india_stations:
                return india_stations[0]['uid'], india_stations[0]['station']['name']
            elif data['data']:
                return data['data'][0]['uid'], data['data'][0]['station']['name']
    except Exception as e:
        print(f"    Search error for {city_name}: {e}")
    return None, None

def get_station_feed(station_id):
    """Get current AQI data for a station"""
    url = f"{BASE_URL}/feed/@{station_id}/?token={API_TOKEN}"
    try:
        response = requests.get(url, timeout=30)
        data = response.json()
        if data['status'] == 'ok':
            return data['data']
    except Exception as e:
        print(f"    Feed error: {e}")
    return None

def get_city_feed(city_name):
    """Get current AQI data for a city"""
    url = f"{BASE_URL}/feed/{city_name}/?token={API_TOKEN}"
    try:
        response = requests.get(url, timeout=30)
        data = response.json()
        if data['status'] == 'ok':
            return data['data']
    except Exception as e:
        print(f"    Feed error for {city_name}: {e}")
    return None

def extract_aqi_params(data, state, city, station_name):
    """Extract all AQI parameters from the feed data"""
    if not data:
        return None
    
    record = {
        'State': state,
        'City': city,
        'Station': station_name,
        'Date': data.get('time', {}).get('s', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        'AQI': data.get('aqi'),
        'Dominant_Pollutant': data.get('dominentpol', None),
    }
    
    # Extract individual pollutant readings from iaqi
    iaqi = data.get('iaqi', {})
    
    # Pollutants
    record['PM2.5'] = iaqi.get('pm25', {}).get('v') if isinstance(iaqi.get('pm25'), dict) else None
    record['PM10'] = iaqi.get('pm10', {}).get('v') if isinstance(iaqi.get('pm10'), dict) else None
    record['O3'] = iaqi.get('o3', {}).get('v') if isinstance(iaqi.get('o3'), dict) else None
    record['CO'] = iaqi.get('co', {}).get('v') if isinstance(iaqi.get('co'), dict) else None
    record['NO2'] = iaqi.get('no2', {}).get('v') if isinstance(iaqi.get('no2'), dict) else None
    record['SO2'] = iaqi.get('so2', {}).get('v') if isinstance(iaqi.get('so2'), dict) else None
    
    # Weather parameters
    record['Temperature'] = iaqi.get('t', {}).get('v') if isinstance(iaqi.get('t'), dict) else None
    record['Humidity'] = iaqi.get('h', {}).get('v') if isinstance(iaqi.get('h'), dict) else None
    record['Pressure'] = iaqi.get('p', {}).get('v') if isinstance(iaqi.get('p'), dict) else None
    record['Wind_Speed'] = iaqi.get('w', {}).get('v') if isinstance(iaqi.get('w'), dict) else None
    record['Dew'] = iaqi.get('dew', {}).get('v') if isinstance(iaqi.get('dew'), dict) else None
    
    # Forecast data (daily averages if available)
    forecast = data.get('forecast', {}).get('daily', {})
    record['Forecast_PM25_Avg'] = None
    record['Forecast_PM10_Avg'] = None
    record['Forecast_O3_Avg'] = None
    
    if forecast:
        if 'pm25' in forecast and forecast['pm25']:
            pm25_vals = [d.get('avg') for d in forecast['pm25'] if d.get('avg')]
            record['Forecast_PM25_Avg'] = sum(pm25_vals) / len(pm25_vals) if pm25_vals else None
        if 'pm10' in forecast and forecast['pm10']:
            pm10_vals = [d.get('avg') for d in forecast['pm10'] if d.get('avg')]
            record['Forecast_PM10_Avg'] = sum(pm10_vals) / len(pm10_vals) if pm10_vals else None
        if 'o3' in forecast and forecast['o3']:
            o3_vals = [d.get('avg') for d in forecast['o3'] if d.get('avg')]
            record['Forecast_O3_Avg'] = sum(o3_vals) / len(o3_vals) if o3_vals else None
    
    # Location data
    city_info = data.get('city', {})
    record['Latitude'] = city_info.get('geo', [None, None])[0] if city_info.get('geo') else None
    record['Longitude'] = city_info.get('geo', [None, None])[1] if city_info.get('geo') else None
    
    return record

# ============================================
# MAIN DATA COLLECTION
# ============================================
print("=" * 70)
print("INDIA AQI DATA COLLECTION SCRIPT")
print("=" * 70)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"API: World Air Quality Index (WAQI)")
print("=" * 70)

all_data = []
total_cities = sum(len(cities) for cities in INDIAN_CITIES.values())
current_count = 0
successful_fetches = 0
failed_fetches = 0

for state, cities in INDIAN_CITIES.items():
    print(f"\n📍 Processing {state}...")
    
    for city in cities:
        current_count += 1
        print(f"  [{current_count}/{total_cities}] {city}...", end=" ")
        
        try:
            # Try direct city feed first
            data = get_city_feed(city)
            station_name = city
            
            # If that fails, search for the station
            if not data:
                station_id, station_name = search_station(f"{city} India")
                if station_id:
                    data = get_station_feed(station_id)
            
            if data:
                record = extract_aqi_params(data, state, city, station_name)
                if record and record['AQI']:
                    all_data.append(record)
                    print(f"✓ AQI: {record['AQI']}")
                    successful_fetches += 1
                else:
                    print("⚠ No AQI data")
                    failed_fetches += 1
            else:
                print("✗ Station not found")
                failed_fetches += 1
                
        except Exception as e:
            print(f"✗ Error: {str(e)[:50]}")
            failed_fetches += 1
        
        # Rate limiting
        time.sleep(0.5)

# ============================================
# SAVE DATA
# ============================================
print("\n" + "=" * 70)
print("DATA COLLECTION COMPLETE")
print("=" * 70)

if all_data:
    df = pd.DataFrame(all_data)
    
    # Reorder columns
    column_order = [
        'State', 'City', 'Station', 'Date', 'AQI', 'Dominant_Pollutant',
        'PM2.5', 'PM10', 'O3', 'CO', 'NO2', 'SO2',
        'Temperature', 'Humidity', 'Pressure', 'Wind_Speed', 'Dew',
        'Forecast_PM25_Avg', 'Forecast_PM10_Avg', 'Forecast_O3_Avg',
        'Latitude', 'Longitude'
    ]
    df = df[column_order]
    
    # Sort by state and city
    df = df.sort_values(by=['State', 'City'])
    
    # Save to CSV
    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
    
    print(f"\n✅ Data saved to: {OUTPUT_FILE}")
    print(f"\n📊 SUMMARY:")
    print(f"   Total cities processed: {current_count}")
    print(f"   Successful fetches: {successful_fetches}")
    print(f"   Failed fetches: {failed_fetches}")
    print(f"   Success rate: {successful_fetches/current_count*100:.1f}%")
    print(f"   States covered: {df['State'].nunique()}")
    print(f"   Total records: {len(df)}")
    
    print(f"\n📈 AQI STATISTICS:")
    print(f"   Mean AQI: {df['AQI'].mean():.1f}")
    print(f"   Min AQI: {df['AQI'].min()}")
    print(f"   Max AQI: {df['AQI'].max()}")
    
    print(f"\n🔝 TOP 5 MOST POLLUTED CITIES:")
    top_polluted = df.nlargest(5, 'AQI')[['City', 'State', 'AQI', 'Dominant_Pollutant']]
    print(top_polluted.to_string(index=False))
    
    print(f"\n🌿 TOP 5 CLEANEST CITIES:")
    cleanest = df.nsmallest(5, 'AQI')[['City', 'State', 'AQI']]
    print(cleanest.to_string(index=False))
    
    print(f"\n📋 SAMPLE DATA:")
    print(df.head(10).to_string(index=False))
    
else:
    print("❌ No data collected. Please check API token and network connection.")

print(f"\n{'='*70}")
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"{'='*70}")

# ============================================
# NOTE ABOUT HISTORICAL DATA
# ============================================
print("""
📝 IMPORTANT NOTE:
The free WAQI API provides CURRENT AQI data only.
For historical data from 2014, you need:
1. WAQI Data Platform access (https://aqicn.org/data-platform/register/)
2. Or use OpenAQ API (https://openaq.org/) - free historical data
3. Or CPCB India Portal (https://app.cpcbccr.com/ccr/#/caaqm-dashboard-all/caaqm-landing)

This script collected current AQI data for all available Indian cities.
Run this script daily via cron job to build your own historical dataset.
""")
