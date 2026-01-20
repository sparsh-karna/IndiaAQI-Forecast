# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Comprehensive EDA analysis with 20 visualizations
- Government AQI data cleaning pipeline
- Data collection scripts for multiple sources
- Support for 494 monitoring stations across 31 states
- Correlation analysis and geographic visualizations

### Changed
- Reorganized project structure into scripts/ directory
- Updated README with detailed EDA section

### Fixed
- Missing values in GOV_DATA (100% filled using multi-level imputation)
- Outlier handling using IQR-based clipping

## [0.1.0] - 2026-01-20

### Added
- Initial project setup
- Kaggle dataset integration (29,531 records)
- WAQI API integration for real-time data
- OpenAQ historical data fetcher
- Open-Meteo weather data integration
- Feature engineering pipeline (61 features)
- Data normalization and scaling
- AQI calculation module
- Project documentation

### Infrastructure
- Virtual environment setup (Python 3.11)
- Git repository initialization
- Environment variable management (.env)
- Comprehensive .gitignore

[Unreleased]: https://github.com/sparsh-karna/IndiaAQI-Forecast/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/sparsh-karna/IndiaAQI-Forecast/releases/tag/v0.1.0
