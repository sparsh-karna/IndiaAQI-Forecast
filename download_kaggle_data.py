"""
IndiaAQI-Forecast: Download Kaggle AQI Dataset
==============================================
Downloads the comprehensive Air Quality Data in India dataset from Kaggle.
Contains 467K+ daily records from 32 states (2015-2020).

Dataset: https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india
"""

import os
import subprocess
import zipfile
import pandas as pd

OUTPUT_DIR = 'data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

KAGGLE_DATASET = 'rohanrao/air-quality-data-in-india'


def download_kaggle_dataset():
    """Download dataset from Kaggle using kaggle CLI"""
    print("=" * 70)
    print("📥 IndiaAQI-Forecast: Kaggle Dataset Downloader")
    print("=" * 70)
    print(f"Dataset: {KAGGLE_DATASET}")
    print("=" * 70)
    
    # Check if kaggle is installed
    try:
        result = subprocess.run(['kaggle', '--version'], capture_output=True, text=True)
        print(f"✓ Kaggle CLI: {result.stdout.strip()}")
    except FileNotFoundError:
        print("❌ Kaggle CLI not found. Installing...")
        subprocess.run(['pip', 'install', 'kaggle'], check=True)
    
    # Download dataset
    print(f"\n📥 Downloading dataset...")
    
    try:
        subprocess.run([
            'kaggle', 'datasets', 'download',
            '-d', KAGGLE_DATASET,
            '-p', OUTPUT_DIR,
            '--unzip'
        ], check=True)
        
        print(f"✅ Dataset downloaded to {OUTPUT_DIR}/")
        
        # List downloaded files
        files = os.listdir(OUTPUT_DIR)
        csv_files = [f for f in files if f.endswith('.csv')]
        
        print(f"\n📁 Downloaded files:")
        for f in csv_files:
            filepath = os.path.join(OUTPUT_DIR, f)
            size = os.path.getsize(filepath) / (1024 * 1024)
            print(f"   - {f} ({size:.2f} MB)")
        
        # Load and preview data
        if csv_files:
            print(f"\n📊 Data preview:")
            for f in csv_files[:3]:  # Preview first 3 files
                filepath = os.path.join(OUTPUT_DIR, f)
                df = pd.read_csv(filepath, nrows=5)
                print(f"\n{f}:")
                print(f"  Columns: {list(df.columns)}")
                print(f"  Shape: {pd.read_csv(filepath).shape}")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error downloading dataset: {e}")
        print("\n⚠️ Make sure you have:")
        print("1. Kaggle account")
        print("2. API token at ~/.kaggle/kaggle.json")
        print("   Get it from: https://www.kaggle.com/settings -> API -> Create New Token")
        

def manual_download_instructions():
    """Print manual download instructions"""
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║           MANUAL DOWNLOAD INSTRUCTIONS                                ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                       ║
║  If automatic download fails, follow these steps:                    ║
║                                                                       ║
║  1. Go to: https://www.kaggle.com/datasets/rohanrao/air-quality-     ║
║            data-in-india                                              ║
║                                                                       ║
║  2. Click "Download" button (requires Kaggle account)                ║
║                                                                       ║
║  3. Extract the ZIP file to: data/                                   ║
║                                                                       ║
║  The dataset contains:                                                ║
║  • city_day.csv - Daily city-wise AQI data                           ║
║  • city_hour.csv - Hourly city-wise AQI data                         ║
║  • station_day.csv - Daily station-wise data                         ║
║  • station_hour.csv - Hourly station-wise data                       ║
║  • stations.csv - Station metadata                                    ║
║                                                                       ║
║  Parameters: PM2.5, PM10, NO, NO2, NOx, NH3, CO, SO2, O3,           ║
║              Benzene, Toluene, Xylene, AQI, AQI_Bucket               ║
║                                                                       ║
╚══════════════════════════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    download_kaggle_dataset()
    manual_download_instructions()
