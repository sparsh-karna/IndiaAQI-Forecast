"""
IndiaAQI-Forecast: Weather Data Collection Script
=================================================
Fetches historical weather data to complement AQI data.
Parameters: Temperature, Humidity, Pressure, Wind Speed, Dew Point

Uses Open-Meteo API (Free, no API key required)
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

# ============================================
# CONFIGURATION
# ============================================

# Open-Meteo API (Free historical weather data)
OPEN_METEO_URL = "https://archive-api.open-meteo.com/v1/archive"

OUTPUT_DIR = 'data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Major Indian cities with coordinates
INDIAN_CITIES = {
    # Metro Cities
    'Delhi': (28.6139, 77.2090),
    'Mumbai': (19.0760, 72.8777),
    'Kolkata': (22.5726, 88.3639),
    'Chennai': (13.0827, 80.2707),
    'Bengaluru': (12.9716, 77.5946),
    'Hyderabad': (17.3850, 78.4867),
    
    # Major Cities - North India
    'Lucknow': (26.8467, 80.9462),
    'Jaipur': (26.9124, 75.7873),
    'Kanpur': (26.4499, 80.3319),
    'Agra': (27.1767, 78.0081),
    'Varanasi': (25.3176, 82.9739),
    'Chandigarh': (30.7333, 76.7794),
    'Amritsar': (31.6340, 74.8723),
    'Ludhiana': (30.9010, 75.8573),
    'Faridabad': (28.4089, 77.3178),
    'Ghaziabad': (28.6692, 77.4538),
    'Noida': (28.5355, 77.3910),
    'Gurugram': (28.4595, 77.0266),
    'Meerut': (28.9845, 77.7064),
    'Dehradun': (30.3165, 78.0322),
    
    # Major Cities - West India
    'Ahmedabad': (23.0225, 72.5714),
    'Pune': (18.5204, 73.8567),
    'Surat': (21.1702, 72.8311),
    'Vadodara': (22.3072, 73.1812),
    'Rajkot': (22.3039, 70.8022),
    'Nashik': (19.9975, 73.7898),
    'Nagpur': (21.1458, 79.0882),
    
    # Major Cities - South India
    'Thiruvananthapuram': (8.5241, 76.9366),
    'Kochi': (9.9312, 76.2673),
    'Coimbatore': (11.0168, 76.9558),
    'Madurai': (9.9252, 78.1198),
    'Visakhapatnam': (17.6868, 83.2185),
    'Vijayawada': (16.5062, 80.6480),
    'Mysuru': (12.2958, 76.6394),
    
    # Major Cities - East India  
    'Patna': (25.5941, 85.1376),
    'Ranchi': (23.3441, 85.3096),
    'Bhubaneswar': (20.2961, 85.8245),
    'Guwahati': (26.1445, 91.7362),
    
    # Major Cities - Central India
    'Bhopal': (23.2599, 77.4126),
    'Indore': (22.7196, 75.8577),
    'Jabalpur': (23.1815, 79.9864),
    'Gwalior': (26.2183, 78.1828),
    'Raipur': (21.2514, 81.6296),
    
    # Other Important Cities
    'Jodhpur': (26.2389, 73.0243),
    'Aurangabad': (19.8762, 75.3433),
    'Jalandhar': (31.3260, 75.5762),
    'Jammu': (32.7266, 74.8570),
    'Srinagar': (34.0837, 74.7973),
    'Shimla': (31.1048, 77.1734),
    'Imphal': (24.8170, 93.9368),
    'Shillong': (25.5788, 91.8933),
    'Agartala': (23.8315, 91.2868),
    'Gangtok': (27.3389, 88.6065),
    'Aizawl': (23.7271, 92.7176),
    'Kohima': (25.6751, 94.1086),
}

# Weather parameters to fetch
WEATHER_PARAMS = [
    'temperature_2m',           # Temperature at 2m (°C)
    'relative_humidity_2m',     # Relative Humidity (%)
    'dew_point_2m',            # Dew Point (°C)
    'surface_pressure',         # Atmospheric Pressure (hPa)
    'wind_speed_10m',          # Wind Speed at 10m (km/h)
    'wind_direction_10m',      # Wind Direction (°)
    'precipitation',           # Precipitation (mm)
    'rain',                    # Rain (mm)
    'cloud_cover',             # Cloud Cover (%)
    'visibility',              # Visibility (m) - if available
]


def fetch_weather_data(city, lat, lon, start_date, end_date):
    """Fetch historical weather data for a city"""
    
    params = {
        'latitude': lat,
        'longitude': lon,
        'start_date': start_date,
        'end_date': end_date,
        'daily': [
            'temperature_2m_mean', 'temperature_2m_max', 'temperature_2m_min',
            'relative_humidity_2m_mean',
            'dew_point_2m_mean',
            'precipitation_sum',
            'rain_sum',
            'wind_speed_10m_max', 'wind_speed_10m_mean',
            'wind_direction_10m_dominant',
            'surface_pressure_mean',
        ],
        'timezone': 'Asia/Kolkata'
    }
    
    try:
        response = requests.get(OPEN_METEO_URL, params=params, timeout=60)
        data = response.json()
        
        if 'daily' not in data:
            return None
        
        daily = data['daily']
        
        # Create DataFrame
        df = pd.DataFrame({
            'date': pd.to_datetime(daily['time']),
            'city': city,
            'latitude': lat,
            'longitude': lon,
            'temp_mean': daily.get('temperature_2m_mean'),
            'temp_max': daily.get('temperature_2m_max'),
            'temp_min': daily.get('temperature_2m_min'),
            'humidity': daily.get('relative_humidity_2m_mean'),
            'dew_point': daily.get('dew_point_2m_mean'),
            'precipitation': daily.get('precipitation_sum'),
            'rain': daily.get('rain_sum'),
            'wind_speed_max': daily.get('wind_speed_10m_max'),
            'wind_speed_mean': daily.get('wind_speed_10m_mean'),
            'wind_direction': daily.get('wind_direction_10m_dominant'),
            'pressure': daily.get('surface_pressure_mean'),
        })
        
        return df
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return None


def main():
    print("=" * 70)
    print("🌤️  IndiaAQI-Forecast: Weather Data Collection")
    print("=" * 70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Cities: {len(INDIAN_CITIES)}")
    print("=" * 70)
    
    # Date range (Open-Meteo has data from 1940, but we need 2014+)
    start_date = '2014-01-01'
    end_date = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')  # 5 days lag
    
    print(f"📅 Date range: {start_date} to {end_date}")
    
    all_data = []
    total_cities = len(INDIAN_CITIES)
    
    for i, (city, (lat, lon)) in enumerate(INDIAN_CITIES.items(), 1):
        print(f"\n[{i}/{total_cities}] {city} ({lat:.4f}, {lon:.4f})...", end=" ")
        
        df = fetch_weather_data(city, lat, lon, start_date, end_date)
        
        if df is not None and not df.empty:
            all_data.append(df)
            print(f"✓ {len(df)} days")
        else:
            print("⚠ No data")
        
        time.sleep(0.5)  # Rate limiting
    
    # Combine all data
    print("\n" + "=" * 70)
    print("📊 Processing collected data...")
    print("=" * 70)
    
    if all_data:
        weather_df = pd.concat(all_data, ignore_index=True)
        
        # Save to CSV
        output_file = f'{OUTPUT_DIR}/india_weather_historical.csv'
        weather_df.to_csv(output_file, index=False)
        
        print(f"\n✅ Data saved to: {output_file}")
        print(f"\n📈 SUMMARY:")
        print(f"   Total records: {len(weather_df):,}")
        print(f"   Cities covered: {weather_df['city'].nunique()}")
        print(f"   Date range: {weather_df['date'].min()} to {weather_df['date'].max()}")
        
        # Sample data
        print(f"\n📋 Sample data:")
        print(weather_df.head(10).to_string(index=False))
        
        # Statistics
        print(f"\n📊 Weather Statistics:")
        print(f"   Temperature: {weather_df['temp_mean'].mean():.1f}°C (avg)")
        print(f"   Humidity: {weather_df['humidity'].mean():.1f}% (avg)")
        print(f"   Wind Speed: {weather_df['wind_speed_mean'].mean():.1f} km/h (avg)")
        
    else:
        print("❌ No data collected!")
    
    print(f"\n{'='*70}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
