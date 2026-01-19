# IndiaAQI-Forecast 🌍

A fullstack web application for real-time air quality monitoring, forecasting, and health alerts across major Indian cities.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow.svg)

## 🎯 Project Overview

IndiaAQI-Forecast is a comprehensive air quality prediction system that leverages machine learning (LSTM/GRU + Transformers) to forecast AQI levels for 50+ Indian cities. The project combines historical CPCB data with real-time weather information to provide accurate predictions and health alerts.

### Key Features

- **📊 Interactive Dashboard**: Real-time AQI monitoring with city selector and historical trends
- **🔮 Multi-step Forecasting**: 24-hour to 7-day predictions for PM2.5, PM10, NO₂, SO₂, CO, O₃
- **🗺️ Live AQI Maps**: Folium-based heatmaps showing pollution hotspots across India
- **⚠️ Health Alerts**: Personalized notifications based on AQI thresholds
- **🔍 Explainability**: SHAP-based feature importance visualization
- **📈 Anomaly Detection**: Identify unusual pollution spikes (e.g., stubble burning, Diwali)

## 📁 Project Structure

```
IndiaAQI-Forecast/
├── data/                          # Data directory
│   ├── city_day.csv              # Daily city-wise AQI (Kaggle)
│   ├── city_hour.csv             # Hourly city-wise AQI (Kaggle)
│   ├── station_day.csv           # Daily station-wise data
│   ├── stations.csv              # Station metadata
│   └── india_aqi_combined_dataset.csv  # Processed ML-ready dataset
├── data_creation.py              # Real-time AQI data collection (WAQI API)
├── fetch_historical_aqi.py       # Historical AQI from OpenAQ
├── fetch_weather_data.py         # Weather data from Open-Meteo
├── download_kaggle_data.py       # Kaggle dataset downloader
├── combine_data.py               # Data pipeline & feature engineering
├── .env                          # Environment variables (API keys)
├── .gitignore                    # Git ignore file
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## 📊 Dataset

### Data Sources
| Source | Records | Date Range | Parameters |
|--------|---------|------------|------------|
| Kaggle CPCB | 29,531 daily | 2015-2020 | All pollutants + AQI |
| OpenAQ | Variable | 2014-present | PM2.5, PM10, NO₂, SO₂, CO, O₃ |
| Open-Meteo | Daily | 2014-present | Temperature, Humidity, Wind, Pressure |
| WAQI API | Real-time | Current | Live AQI + Forecasts |

### AQI Parameters
| Parameter | Description | Unit |
|-----------|-------------|------|
| AQI | Air Quality Index | - |
| PM2.5 | Fine particulate matter (≤2.5µm) | µg/m³ |
| PM10 | Respirable particulate matter (≤10µm) | µg/m³ |
| O₃ | Ground-level ozone | ppb |
| CO | Carbon monoxide | ppb |
| NO₂ | Nitrogen dioxide | ppb |
| SO₂ | Sulfur dioxide | ppb |

### Weather Parameters
| Parameter | Description | Unit |
|-----------|-------------|------|
| Temperature | Air temperature | °C |
| Humidity | Relative humidity | % |
| Dew Point | Dew point temperature | °C |
| Pressure | Atmospheric pressure | hPa |
| Wind Speed | Wind velocity | km/h |
| Precipitation | Rainfall | mm |

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/IndiaAQI-Forecast.git
   cd IndiaAQI-Forecast
   ```

2. **Create virtual environment**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. **Download data**
   ```bash
   # Download Kaggle dataset (requires Kaggle API setup)
   python download_kaggle_data.py
   
   # Fetch weather data
   python fetch_weather_data.py
   
   # Combine all data sources
   python combine_data.py
   ```

## 🔑 API Keys

### WAQI API Token
Get your free token at: https://aqicn.org/data-platform/token/

### Kaggle API
1. Go to https://www.kaggle.com/settings
2. Click "Create New Token"
3. Place `kaggle.json` in `~/.kaggle/`

## 📈 ML Pipeline

### Models
- **LSTM/GRU**: Captures temporal patterns and seasonality
- **Transformers**: Handles multivariate dependencies
- **Ensemble (Stacking)**: Combines models for 85-95% accuracy

### Features Engineered (61 total)
- **Temporal**: year, month, day_of_week, season, is_diwali_period
- **Lag Features**: AQI_lag_1, AQI_lag_7, AQI_lag_30
- **Rolling Statistics**: rolling_mean_7, rolling_std_14, rolling_mean_30

## 🏙️ Cities Covered

Delhi, Mumbai, Kolkata, Chennai, Bengaluru, Hyderabad, Ahmedabad, Pune, Jaipur, Lucknow, Kanpur, Nagpur, Patna, Bhopal, Indore, Visakhapatnam, and 30+ more cities.

## 📊 AQI Categories (India CPCB Standard)

| AQI Range | Category | Health Impact |
|-----------|----------|---------------|
| 0-50 | Good | Minimal |
| 51-100 | Satisfactory | Minor breathing discomfort |
| 101-200 | Moderate | Breathing discomfort for sensitive groups |
| 201-300 | Poor | Breathing discomfort for most people |
| 301-400 | Very Poor | Respiratory illness on prolonged exposure |
| 401-500 | Severe | Health alert, serious risk |

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI/Flask, SQLAlchemy
- **ML**: TensorFlow/Keras, Scikit-learn, SHAP
- **Frontend**: Streamlit/Dash, Plotly, Folium
- **Data**: Pandas, NumPy
- **APIs**: WAQI, OpenAQ, Open-Meteo

## 📚 References

- [World Air Quality Index](https://aqicn.org/)
- [Kaggle AQI India Dataset](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india)
- [CPCB Real-time Data](https://app.cpcbccr.com/ccr/)
- [OpenAQ API](https://openaq.org/)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

⭐ Star this repo if you find it helpful!
