# Google Earth Engine NDVI Time Series Extraction

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![GEE](https://img.shields.io/badge/Google_Earth_Engine-API-green.svg)](https://earthengine.google.com/)
[![Sentinel-2](https://img.shields.io/badge/Satellite-Sentinel--2-orange.svg)](https://sentinel.esa.int/)

## Project Context

This repository contains a Python script for extracting NDVI (Normalized Difference Vegetation Index) time series from Sentinel-2 satellite imagery using the **Google Earth Engine (GEE) API**. 

The script processes multiple regions of interest (polygons from a shapefile), computes the mean NDVI over each polygon, and exports the results as CSV files and time-series plots. This is particularly useful for precision agriculture, vegetation monitoring, and land cover analysis.

## Key Features

- **Cloud-Based Processing**: Leverages Google Earth Engine's massive computational power to process Sentinel-2 imagery without downloading it.
- **Automated Workflow**: Filters images by date and cloud cover, calculates NDVI, extracts time series, and visualizes results.
- **Scalable**: Handles multiple polygons in a single run.
- **Reproducible**: The script uses relative paths and requires no hardcoded API keys or passwords.

## How It Works

1. **Authentication**: The script initializes a connection to Google Earth Engine using `ee.Authenticate()` (browser-based OAuth flow). No credentials are stored in the code.
2. **Data Loading**: It loads a shapefile (`data/recintos.shp`) containing the polygons of interest.
3. **Image Collection**: Retrieves Sentinel-2 Surface Reflectance (SR) imagery for the specified date range.
4. **NDVI Calculation**: Computes NDVI using the NIR (Band 8) and Red (Band 4) bands.
5. **Time Series Extraction**: For each polygon, it calculates the mean NDVI per available image and compiles a time series.
6. **Export**: Saves the time series as a CSV file and generates a time-series plot (PNG) in the `output/` folder.

## Requirements

- Python 3.8+
- A valid Google Earth Engine account (sign up at [earthengine.google.com](https://earthengine.google.com/))
- The following Python libraries:
  - `earthengine-api`
  - `geemap`
  - `geopandas`
  - `matplotlib`
  - `pandas`
  - `openpyxl` (for Excel compatibility, optional)

## Installation & Setup

1. **Clone this repository**:
   ```bash
   git clone https://github.com/patitostyle/Google-Earth-Engine-NDVI-Timeseries.git
   cd Google-Earth-Engine-NDVI-Timeseries
