# -*- coding: utf-8 -*-
"""
Google Earth Engine NDVI Time Series Extraction

This script extracts NDVI (Normalized Difference Vegetation Index) time series
from Sentinel-2 imagery for multiple regions of interest (polygons).
It saves the results as CSV files and generates time-series plots.

Author: Patricio Hernandez
"""

import ee
import geemap
import geopandas as gpd
import matplotlib.pyplot as plt
import os

# -------------------------------
# CONFIGURATION
# -------------------------------
# Path to your shapefile (place it in the 'data' folder)
SHP_PATH = "data/recintos.shp"
OUTPUT_DIR = "output"
START_DATE = "2024-01-01"
END_DATE = "2025-12-31"
MAX_CLOUD = 30  # Percentage

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------
# 1) AUTHENTICATION & INITIALIZATION
# -------------------------------
def initialize_gee():
    """
    Authenticate and initialize Google Earth Engine.
    NOTE: No API keys are stored in this script. 
    Authentication is handled interactively via Google's OAuth flow.
    """
    try:
        # Uncomment the line below ONLY if running for the first time 
        # or if the token has expired. It opens a browser for login.
        # ee.Authenticate() 
        
        ee.Initialize()
        print("Google Earth Engine initialized successfully.")
    except Exception as e:
        print(f"Error initializing GEE: {e}")
        print("Please ensure you have run 'ee.Authenticate()' in an interactive session before.")
        raise

# -------------------------------
# 2) NDVI FUNCTION
# -------------------------------
def add_ndvi(img):
    """Add an NDVI band to a Sentinel-2 image (Band 8 = NIR, Band 4 = Red)."""
    ndvi = img.normalizedDifference(["B8", "B4"]).rename("NDVI")
    return img.addBands(ndvi)

# -------------------------------
# 3) EXTRACT TIME SERIES
# -------------------------------
def get_ndvi_timeseries(geom, start, end):
    """
    Extract NDVI time series for a given geometry.

    Args:
        geom (ee.Geometry): Region of interest.
        start (str): Start date (YYYY-MM-DD).
        end (str): End date (YYYY-MM-DD).

    Returns:
        ee.FeatureCollection: Collection with date and NDVI values.
    """
    # Load Sentinel-2 Surface Reflectance collection
    collection = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterDate(start, end)
        .filterBounds(geom)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", MAX_CLOUD))
        .map(add_ndvi)
    )

    def extract_ndvi(img):
        """Reduce NDVI band over the geometry."""
        mean_ndvi = img.select("NDVI").reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=geom,
            scale=10,  # Sentinel-2 resolution
            bestEffort=True
        ).get("NDVI")

        return ee.Feature(None, {
            "NDVI": mean_ndvi,
            "date": img.date().format("YYYY-MM-dd")
        })

    return collection.map(extract_ndvi)

# -------------------------------
# 4) MAIN EXECUTION
# -------------------------------
def main():
    # Initialize GEE
    initialize_gee()

    # Load shapefile
    if not os.path.exists(SHP_PATH):
        print(f"Error: Shapefile not found at {SHP_PATH}")
        print("Please place your shapefile in the 'data' folder.")
        return

    gdf = gpd.read_file(SHP_PATH)
    print(f"Number of polygons loaded: {len(gdf)}")

    # Define custom names for polygons (adjust according to your data)
    # In a production script, you might read these from a column in the shapefile
    nombres = {
        1: "Tierra_Agraria",
        2: "Olivar",
        3: "Prado_arbustivo"
    }

    # Iterate through polygons
    for i, row in gdf.iterrows():
        # Get geometry
        geom = ee.Geometry(row['geometry'].__geo_interface__)

        # Get name from dictionary, or fallback to 'Polygon_<index>'
        index_key = i + 1
        nombre = nombres.get(index_key, f"Polygon_{i}")

        print(f"\nProcessing {nombre} ...")

        # Get time series
        fc = get_ndvi_timeseries(geom, START_DATE, END_DATE)

        # Convert to pandas DataFrame
        try:
            df = geemap.ee_to_df(fc)
            if df.empty:
                print(f"Warning: No NDVI data found for {nombre}. Skipping.")
                continue
        except Exception as e:
            print(f"Error converting to DataFrame: {e}")
            continue

        # Save CSV
        csv_filename = os.path.join(OUTPUT_DIR, f"NDVI_{nombre}.csv")
        df.to_csv(csv_filename, index=False)
        print(f"  -> Saved CSV: {csv_filename}")

        # Generate Plot
        plt.figure(figsize=(12, 5))
        plt.plot(df["date"], df["NDVI"], marker='o', linestyle='-', color='green')
        plt.title(f"Mean NDVI Time Series — {nombre} ({START_DATE} to {END_DATE})")
        plt.xlabel("Date")
        plt.ylabel("NDVI")
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        # Save PNG
        png_filename = os.path.join(OUTPUT_DIR, f"NDVI_{nombre}.png")
        plt.savefig(png_filename, dpi=300)
        plt.close()  # Close to free memory
        print(f"  -> Saved plot: {png_filename}")

    print("\n=== Process completed successfully. ===")

if __name__ == "__main__":
    main()
