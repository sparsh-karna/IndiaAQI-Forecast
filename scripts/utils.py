#!/usr/bin/env python3
"""
Utility functions for AQI calculations and data transformations.
"""

import pandas as pd
import numpy as np


def calculate_aqi_pm25(pm25):
    """
    Calculate AQI for PM2.5 based on India CPCB standards.
    
    Args:
        pm25 (float): PM2.5 concentration in µg/m³
        
    Returns:
        float: Calculated AQI value
    """
    if pd.isna(pm25):
        return np.nan
    
    # India CPCB breakpoints for PM2.5
    breakpoints = [
        (0, 30, 0, 50),      # Good
        (31, 60, 51, 100),   # Satisfactory
        (61, 90, 101, 200),  # Moderate
        (91, 120, 201, 300), # Poor
        (121, 250, 301, 400),# Very Poor
        (251, 500, 401, 500) # Severe
    ]
    
    for bp_lo, bp_hi, aqi_lo, aqi_hi in breakpoints:
        if bp_lo <= pm25 <= bp_hi:
            aqi = ((aqi_hi - aqi_lo) / (bp_hi - bp_lo)) * (pm25 - bp_lo) + aqi_lo
            return round(aqi, 2)
    
    # If PM2.5 exceeds all breakpoints
    return 500.0


def calculate_aqi_pm10(pm10):
    """
    Calculate AQI for PM10 based on India CPCB standards.
    
    Args:
        pm10 (float): PM10 concentration in µg/m³
        
    Returns:
        float: Calculated AQI value
    """
    if pd.isna(pm10):
        return np.nan
    
    breakpoints = [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 250, 101, 200),
        (251, 350, 201, 300),
        (351, 430, 301, 400),
        (431, 500, 401, 500)
    ]
    
    for bp_lo, bp_hi, aqi_lo, aqi_hi in breakpoints:
        if bp_lo <= pm10 <= bp_hi:
            aqi = ((aqi_hi - aqi_lo) / (bp_hi - bp_lo)) * (pm10 - bp_lo) + aqi_lo
            return round(aqi, 2)
    
    return 500.0


def get_aqi_category(aqi):
    """
    Get AQI category name based on AQI value.
    
    Args:
        aqi (float): AQI value
        
    Returns:
        str: AQI category name
    """
    if pd.isna(aqi):
        return "Unknown"
    
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Satisfactory"
    elif aqi <= 200:
        return "Moderate"
    elif aqi <= 300:
        return "Poor"
    elif aqi <= 400:
        return "Very Poor"
    else:
        return "Severe"


def get_health_advisory(aqi):
    """
    Get health advisory message based on AQI.
    
    Args:
        aqi (float): AQI value
        
    Returns:
        str: Health advisory message
    """
    category = get_aqi_category(aqi)
    
    advisories = {
        "Good": "Air quality is satisfactory, air pollution poses little or no risk.",
        "Satisfactory": "Air quality is acceptable. However, sensitive people may experience minor breathing discomfort.",
        "Moderate": "Active people may experience breathing discomfort. People with respiratory disease should limit outdoor exposure.",
        "Poor": "Breathing discomfort for most people on prolonged exposure.",
        "Very Poor": "Respiratory illness on prolonged exposure. Avoid prolonged outdoor activity.",
        "Severe": "Health alert! Everyone may experience serious health effects. Avoid all outdoor activity."
    }
    
    return advisories.get(category, "Unknown air quality")


def normalize_minmax(series, feature_range=(0, 1)):
    """
    Min-Max normalization.
    
    Args:
        series (pd.Series): Data to normalize
        feature_range (tuple): Desired range (min, max)
        
    Returns:
        pd.Series: Normalized data
    """
    min_val, max_val = feature_range
    series_min = series.min()
    series_max = series.max()
    
    if series_max == series_min:
        return pd.Series([min_val] * len(series), index=series.index)
    
    normalized = (series - series_min) / (series_max - series_min)
    normalized = normalized * (max_val - min_val) + min_val
    
    return normalized


def normalize_zscore(series):
    """
    Z-score normalization (standardization).
    
    Args:
        series (pd.Series): Data to normalize
        
    Returns:
        pd.Series: Normalized data
    """
    mean = series.mean()
    std = series.std()
    
    if std == 0:
        return pd.Series([0] * len(series), index=series.index)
    
    return (series - mean) / std


if __name__ == "__main__":
    # Example usage
    print("AQI Utility Functions")
    print("=" * 50)
    
    # Test PM2.5 AQI calculation
    pm25_value = 120
    aqi = calculate_aqi_pm25(pm25_value)
    category = get_aqi_category(aqi)
    advisory = get_health_advisory(aqi)
    
    print(f"\nPM2.5: {pm25_value} µg/m³")
    print(f"AQI: {aqi}")
    print(f"Category: {category}")
    print(f"Advisory: {advisory}")
