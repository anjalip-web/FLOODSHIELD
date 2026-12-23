import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

np.random.seed(42)
n_samples = 300

# Bounding box around Kottayam district, Kerala
latitudes = np.random.uniform(9.45, 9.85, n_samples)
longitudes = np.random.uniform(76.35, 76.85, n_samples)

# Environmental & geographical features
rainfall_mm = np.round(np.random.uniform(60, 320, n_samples), 1)
elevation_m = np.round(np.random.uniform(1.0, 90.0, n_samples), 1)
slope_deg = np.round(np.random.uniform(0.5, 25.0, n_samples), 1)
river_distance_m = np.round(np.random.uniform(20, 4500, n_samples), 1)

# Simple domain-grounded risk scoring to label the baseline dataset
risk_score = (
    (rainfall_mm / 320.0) * 0.40
    + (1 - elevation_m / 90.0) * 0.30
    + (1 - slope_deg / 25.0) * 0.15
    + (1 - river_distance_m / 4500.0) * 0.15
)

def assign_risk(score):
    if score >= 0.62:
        return 'HIGH'
    elif score >= 0.45:
        return 'MEDIUM'
    return 'LOW'

risk_level = [assign_risk(s) for s in risk_score]

df = pd.DataFrame({
    'latitude': np.round(latitudes, 5),
    'longitude': np.round(longitudes, 5),
    'rainfall_mm': rainfall_mm,
    'elevation_m': elevation_m,
    'slope_deg': slope_deg,
    'river_distance_m': river_distance_m,
    'risk_level': risk_level,
})

# Save CSV for ML training
csv_path = os.path.join('data', 'kottayam_flood_data.csv')
df.to_csv(csv_path, index=False)

# Convert to GeoDataFrame and save GeoJSON for GIS
geometry = [Point(xy) for xy in zip(df['longitude'], df['latitude'])]
gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
geojson_path = os.path.join('data', 'kottayam_flood_data.geojson')
gdf.to_file(geojson_path, driver='GeoJSON')

print(f"Saved {len(df)} records to {csv_path} and {geojson_path}")
print("\nClass distribution:")
print(df['risk_level'].value_counts())
print("\nSample rows:")
print(df.head())