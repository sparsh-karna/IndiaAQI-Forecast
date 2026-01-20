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
├── scripts/
│   ├── data_collection/           # Data acquisition scripts
│   │   ├── data_creation.py       # Real-time AQI data (WAQI API)
│   │   ├── fetch_historical_aqi.py # Historical AQI (OpenAQ)
│   │   ├── fetch_weather_data.py  # Weather data (Open-Meteo)
│   │   └── download_kaggle_data.py # Kaggle dataset downloader
│   ├── preprocessing/             # Data cleaning & feature engineering
│   │   ├── clean_gov_data.py      # GOV_DATA cleaning pipeline
│   │   └── combine_data.py        # Data merging & feature engineering
│   └── eda/                       # Exploratory Data Analysis
│       └── eda_analysis.py        # Comprehensive EDA with visualizations
├── data/                          # Kaggle datasets
│   ├── city_day.csv              # Daily city-wise AQI (29,531 records)
│   ├── city_hour.csv             # Hourly city-wise AQI (707,875 records)
│   ├── station_day.csv           # Daily station-wise data
│   ├── station_hour.csv          # Hourly station-wise data
│   ├── stations.csv              # Station metadata
│   └── india_aqi_combined_dataset.csv  # Processed ML-ready dataset (61 features)
├── GOV_DATA/                      # Government real-time data
│   ├── gov_data_cleaned.csv      # Cleaned long format (3,284 records)
│   ├── gov_data_pivoted.csv      # Wide format (494 stations)
│   └── gov_data_normalized.csv   # Normalized ML-ready data
├── plots/                         # EDA visualizations (20 plots)
│   ├── 01_pollutant_distributions.png
│   ├── 02_aqi_distribution.png
│   ├── ...
│   └── 20_state_pollutant_heatmap.png
├── .env                          # Environment variables (API keys)
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore file
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## 📊 Dataset

### Data Sources
| Source | Records | Date Range | Parameters |
|--------|---------|------------|------------|
| Kaggle CPCB | 29,531 daily | 2015-2020 | All pollutants + AQI |
| GOV_DATA (CPCB) | 3,284 records | Real-time | 7 pollutants, 494 stations |
| OpenAQ | Variable | 2014-present | PM2.5, PM10, NO₂, SO₂, CO, O₃ |
| Open-Meteo | Daily | 2014-present | Temperature, Humidity, Wind, Pressure |
| WAQI API | Real-time | Current | Live AQI + Forecasts |

### Key Statistics
| Metric | Value |
|--------|-------|
| States Covered | 31 |
| Cities Covered | 256 |
| Monitoring Stations | 494 |
| AQI Range | 30 - 477 |
| Mean AQI | 263.8 ± 128.8 |
| Dominant Pollutant | PM2.5 (90.5%) |

### AQI Parameters
| Parameter | Description | Unit |
|-----------|-------------|------|
| AQI | Air Quality Index | - |
| PM2.5 | Fine particulate matter (≤2.5µm) | µg/m³ |
| PM10 | Respirable particulate matter (≤10µm) | µg/m³ |
| O₃ | Ground-level ozone | ppb |
| CO | Carbon monoxide | mg/m³ |
| NO₂ | Nitrogen dioxide | µg/m³ |
| SO₂ | Sulfur dioxide | µg/m³ |
| NH₃ | Ammonia | µg/m³ |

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
   git clone https://github.com/sparsh-karna/IndiaAQI-Forecast.git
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

5. **Run data pipeline**
   ```bash
   # Download Kaggle dataset (requires Kaggle API setup)
   python scripts/data_collection/download_kaggle_data.py
   
   # Fetch weather data
   python scripts/data_collection/fetch_weather_data.py
   
   # Clean government data
   python scripts/preprocessing/clean_gov_data.py
   
   # Combine all data sources
   python scripts/preprocessing/combine_data.py
   
   # Run EDA analysis
   python scripts/eda/eda_analysis.py
   ```

## 🔑 API Keys

### WAQI API Token
Get your free token at: https://aqicn.org/data-platform/token/

### Kaggle API
1. Go to https://www.kaggle.com/settings
2. Click "Create New Token"
3. Place `kaggle.json` in `~/.kaggle/`

## 📈 Exploratory Data Analysis (EDA)

A comprehensive EDA was performed on the normalized government AQI data, generating 20 visualizations across 7 analysis categories.

### Key Findings

| Metric | Value |
|--------|-------|
| **AQI Range** | 30 - 477 |
| **Mean AQI** | 263.8 ± 128.8 |
| **Dominant Pollutant** | PM2.5 (90.5% of stations) |
| **Most Polluted State** | Delhi |
| **Least Polluted State** | Meghalaya |
| **Most Polluted City** | Noida |

### Correlation Analysis

| Correlation | Value | Strength |
|-------------|-------|----------|
| PM2.5 ↔ AQI | 0.906 | Very Strong |
| PM10 ↔ AQI | 0.782 | Strong |
| PM2.5 ↔ PM10 | 0.915 | Very Strong |
| NO₂ ↔ AQI | 0.45 | Moderate |
| CO ↔ AQI | 0.38 | Moderate |

### AQI Category Distribution

| Category | Stations | Percentage |
|----------|----------|------------|
| Very Poor | 141 | 28.5% |
| Moderate | 129 | 26.1% |
| Severe | 99 | 20.0% |
| Satisfactory | 63 | 12.8% |
| Poor | 59 | 11.9% |
| Good | 3 | 0.6% |

### 📊 EDA Visualizations

All plots are saved in the `plots/` directory. Here's an overview:

#### 1. Distribution Analysis
| Plot | Description |
|------|-------------|
| ![Pollutant Distributions](plots/01_pollutant_distributions.png) | **Pollutant Distributions** - Histograms showing concentration distributions for all 7 pollutants (PM2.5, PM10, NO₂, SO₂, CO, O₃, NH₃) with mean and median markers |
| ![AQI Distribution](plots/02_aqi_distribution.png) | **AQI Distribution** - Histogram of AQI values and bar chart of AQI categories with color coding |
| ![KDE Plot](plots/03_pollutant_kde.png) | **Kernel Density Estimation** - Overlayed density plots comparing pollutant concentration distributions |

#### 2. Correlation Analysis
| Plot | Description |
|------|-------------|
| ![Correlation Heatmap](plots/04_correlation_heatmap.png) | **Pollutant Correlation Matrix** - Heatmap showing correlations between pollutants and AQI |
| ![Full Correlation](plots/05_full_correlation_matrix.png) | **Full Feature Correlation** - Complete 56-feature correlation matrix |
| ![Pairplot](plots/06_pairplot_pollutants.png) | **Pairplot** - Scatter matrix for PM2.5, PM10, NO₂, and AQI |

#### 3. Geographic Analysis
| Plot | Description |
|------|-------------|
| ![State AQI](plots/07_state_aqi_distribution.png) | **State-wise AQI** - Horizontal bar chart of average AQI by state with standard deviation |
| ![Top Cities](plots/08_top_polluted_cities.png) | **Top 15 Polluted Cities** - Most polluted cities ranked by average AQI |
| ![Geographic Scatter](plots/09_geographic_aqi_scatter.png) | **Geographic Distribution** - Lat/Long scatter plot with AQI color mapping |

#### 4. Pollutant Analysis
| Plot | Description |
|------|-------------|
| ![Dominant Pollutant](plots/10_dominant_pollutant_pie.png) | **Dominant Pollutant Pie Chart** - Distribution of which pollutant dominates AQI |
| ![Boxplots](plots/11_pollutant_boxplots.png) | **Pollutant Boxplots** - Box and whisker plots for all pollutant concentrations |
| ![Violin Plots](plots/12_violin_by_aqi_category.png) | **Violin Plots by AQI Category** - Distribution of key pollutants across AQI buckets |

#### 5. Normalized Data Analysis
| Plot | Description |
|------|-------------|
| ![Normalized Dist](plots/13_normalized_distributions.png) | **Normalized Distributions** - Histograms of Min-Max normalized pollutant values |
| ![Radar Chart](plots/14_radar_top_polluted_cities.png) | **Radar Chart** - Pollutant profile comparison for top 5 most polluted cities |

#### 6. Statistical Summary
| Plot | Description |
|------|-------------|
| ![Stats Table](plots/15_statistical_summary_table.png) | **Descriptive Statistics** - Table with count, mean, std, min, quartiles, max |
| ![Missing Values](plots/16_missing_values.png) | **Missing Values** - Verification that all missing values have been filled |

#### 7. Advanced Analysis
| Plot | Description |
|------|-------------|
| ![PM Scatter](plots/17_pm_scatter_by_category.png) | **PM2.5 vs PM10 by Category** - Scatter plot colored by AQI bucket |
| ![Ratios](plots/18_pollutant_ratios.png) | **Pollutant Ratios** - PM2.5/PM10 and NO₂/O₃ ratio distributions |
| ![Joint Plot](plots/19_joint_pm25_aqi.png) | **Joint Distribution** - PM2.5 vs AQI with marginal distributions and regression |
| ![State Heatmap](plots/20_state_pollutant_heatmap.png) | **State-Pollutant Heatmap** - Average pollutant levels by state (top 15) |

### Running EDA

```bash
# Activate virtual environment
source venv/bin/activate

# Run EDA analysis
python scripts/eda/eda_analysis.py
```

This generates all 20 plots in the `plots/` directory with detailed console output.

## 📊 ML Pipeline

### Models
- **LSTM/GRU**: Captures temporal patterns and seasonality
- **Transformers**: Handles multivariate dependencies
- **Ensemble (Stacking)**: Combines models for 85-95% accuracy

### Features Engineered (61 total)
- **Temporal**: year, month, day_of_week, season, is_diwali_period
- **Lag Features**: AQI_lag_1, AQI_lag_7, AQI_lag_30
- **Rolling Statistics**: rolling_mean_7, rolling_std_14, rolling_mean_30
- **Normalized**: Min-Max and Z-Score normalized pollutant values

## 🏙️ Cities Covered

Delhi, Mumbai, Kolkata, Chennai, Bengaluru, Hyderabad, Ahmedabad, Pune, Jaipur, Lucknow, Kanpur, Nagpur, Patna, Bhopal, Indore, Visakhapatnam, Noida, Gurgaon, Faridabad, Ghaziabad, and 230+ more cities.

## 📊 AQI Categories (India CPCB Standard)

| AQI Range | Category | Color | Health Impact |
|-----------|----------|-------|---------------|
| 0-50 | Good | 🟢 | Minimal |
| 51-100 | Satisfactory | 🟡 | Minor breathing discomfort |
| 101-200 | Moderate | 🟠 | Breathing discomfort for sensitive groups |
| 201-300 | Poor | 🔴 | Breathing discomfort for most people |
| 301-400 | Very Poor | 🟣 | Respiratory illness on prolonged exposure |
| 401-500 | Severe | 🟤 | Health alert, serious risk |

## 🛠️ Tech Stack

- **Backend**: Python 3.11, FastAPI/Flask
- **ML/DL**: TensorFlow/Keras, Scikit-learn, SHAP
- **Data Processing**: Pandas, NumPy, SciPy
- **Visualization**: Matplotlib, Seaborn, Plotly, Folium
- **Frontend**: Streamlit (planned)
- **APIs**: WAQI, OpenAQ, Open-Meteo, Kaggle

## 📚 References

- [World Air Quality Index](https://aqicn.org/)
- [Kaggle AQI India Dataset](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india)
- [CPCB Real-time Data](https://app.cpcbccr.com/ccr/)
- [OpenAQ API](https://openaq.org/)
- [Open-Meteo Weather API](https://open-meteo.com/)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

⭐ Star this repo if you find it helpful!
