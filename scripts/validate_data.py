#!/usr/bin/env python3
"""
Data Validation Script
======================
Validates data quality and integrity for all datasets in the project.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys

class DataValidator:
    """Validates data quality across all project datasets."""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        
    def validate_csv(self, filepath, expected_cols=None, min_rows=1):
        """Validate a CSV file."""
        print(f"\n{'='*70}")
        print(f"Validating: {filepath}")
        print(f"{'='*70}")
        
        if not Path(filepath).exists():
            self.errors.append(f"File not found: {filepath}")
            print(f"❌ File not found")
            return False
            
        try:
            df = pd.read_csv(filepath)
            print(f"✓ File loaded successfully")
            print(f"  Shape: {df.shape}")
            
            # Check minimum rows
            if len(df) < min_rows:
                self.errors.append(f"{filepath}: Only {len(df)} rows (expected >= {min_rows})")
                print(f"❌ Insufficient rows")
            else:
                print(f"✓ Row count: {len(df):,}")
            
            # Check expected columns
            if expected_cols:
                missing_cols = set(expected_cols) - set(df.columns)
                if missing_cols:
                    self.errors.append(f"{filepath}: Missing columns: {missing_cols}")
                    print(f"❌ Missing columns: {missing_cols}")
                else:
                    print(f"✓ All expected columns present ({len(expected_cols)})")
            
            # Check for duplicates
            dupes = df.duplicated().sum()
            if dupes > 0:
                self.warnings.append(f"{filepath}: {dupes} duplicate rows")
                print(f"⚠️  Duplicate rows: {dupes}")
            else:
                print(f"✓ No duplicate rows")
            
            # Check missing values
            missing = df.isnull().sum().sum()
            missing_pct = (missing / (df.shape[0] * df.shape[1])) * 100
            print(f"  Missing values: {missing:,} ({missing_pct:.2f}%)")
            
            if missing_pct > 20:
                self.warnings.append(f"{filepath}: High missing values ({missing_pct:.1f}%)")
                print(f"⚠️  High percentage of missing values")
            
            # Check data types
            print(f"  Data types: {dict(df.dtypes.value_counts())}")
            
            return True
            
        except Exception as e:
            self.errors.append(f"{filepath}: Error reading file - {str(e)}")
            print(f"❌ Error: {e}")
            return False
    
    def validate_kaggle_data(self):
        """Validate Kaggle datasets."""
        print("\n" + "="*70)
        print("🔍 VALIDATING KAGGLE DATASETS")
        print("="*70)
        
        self.validate_csv(
            "data/city_day.csv",
            expected_cols=['City', 'Date', 'PM2.5', 'PM10', 'NO2', 'SO2', 'CO', 'O3', 'AQI'],
            min_rows=10000
        )
        
        self.validate_csv(
            "data/stations.csv",
            expected_cols=['StationId', 'StationName'],
            min_rows=100
        )
    
    def validate_gov_data(self):
        """Validate government datasets."""
        print("\n" + "="*70)
        print("🔍 VALIDATING GOVERNMENT DATASETS")
        print("="*70)
        
        self.validate_csv(
            "GOV_DATA/gov_data_normalized.csv",
            expected_cols=['state', 'city', 'AQI', 'PM2.5_avg', 'PM10_avg'],
            min_rows=400
        )
    
    def validate_combined_data(self):
        """Validate combined dataset."""
        print("\n" + "="*70)
        print("🔍 VALIDATING COMBINED DATASET")
        print("="*70)
        
        self.validate_csv(
            "data/india_aqi_combined_dataset.csv",
            min_rows=10000
        )
    
    def print_summary(self):
        """Print validation summary."""
        print("\n" + "="*70)
        print("📋 VALIDATION SUMMARY")
        print("="*70)
        
        print(f"\n✓ Checks passed: {len([1 for e in self.errors if not e])}")
        print(f"❌ Errors: {len(self.errors)}")
        print(f"⚠️  Warnings: {len(self.warnings)}")
        
        if self.errors:
            print("\n❌ ERRORS:")
            for error in self.errors:
                print(f"  - {error}")
        
        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        if not self.errors and not self.warnings:
            print("\n✅ All validation checks passed!")
            return 0
        elif not self.errors:
            print("\n✅ No critical errors found (only warnings)")
            return 0
        else:
            print("\n❌ Validation failed with errors")
            return 1

def main():
    """Main validation function."""
    print("="*70)
    print("🔬 IndiaAQI-Forecast: Data Validation")
    print("="*70)
    
    validator = DataValidator()
    
    # Run all validations
    validator.validate_kaggle_data()
    validator.validate_gov_data()
    validator.validate_combined_data()
    
    # Print summary and exit
    exit_code = validator.print_summary()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
