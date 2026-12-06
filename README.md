# Geospatial Wildfire Analysis

Burned-area mapping of three 2021 Greek wildfires from Sentinel-2, and the roads and buildings exposed to each fire.

The wildfire part is a Python version of the QGIS workflow from my Master's thesis, published in Proc. SPIE in 2023. I rebuilt it with `rasterio` and `geopandas` and checked every step against my original QGIS outputs and the published numbers.

![Burn severity of the three fires](figures/04_severity_three_fires.png)

## Results

| | Ziria (Achaia) | Eastern Attica | Northern Evia |
|---|---|---|---|
| Burned area, dNBR ≥ 0.1 (km²) | 3.35 | 91.09 | 593.33 |
| Main fire (km²) | 3.28 | 84.73 | 496.96 |
| Paper: burned area (km²) | 3.35 | 76.48 | 510.12 |
| High severity (% of burned) | 21 | 45 | 44 |
| Exposed buildings | 292 | 4,824 | 5,797 |
| Exposed building footprints (km²) | 0.03 | 0.88 | 0.56 |
| Paper: building footprints (km²) | 0.05 | 0.36 | 0.77 |
| OSM lines touching the fire, full length (km) | 94 | 1,310 | 2,857 |
| Paper: road network (km) | ~20 | 1,721 | 2,676 |
| Roads inside the fire, clipped (km) | 12.8 | 541.6 | 2,168.8 |

The table is produced by `04_Fire_Summary.ipynb` and saved in `results/summary.csv`.

## What the comparison with the paper showed

- **The dNBR matches my QGIS rasters.** Burned/unburned agrees on 99.2% (Ziria), 97.9% (Attica) and 98.2% (Evia) of pixels. For Ziria the burned area is exactly the published 3.35 km².
- **Differences in burned area come from how the burn scar was cleaned, not from the index.** For Evia, the Python main fire overlaps my QGIS burn scar polygon with an IoU of 0.94. For Attica, the high-severity area is the same as in the paper (41 km²); the extra area in Python is low-severity edges that my QGIS polygons left out.
- **Road length depends on how it is measured.** For Attica and Evia the paper added up the full length of every OSM line (roads, rivers, railway, coastline) touching the burn scar. Checking my Attica QGIS layer showed that some roads were counted once for every burn-scar polygon they touched, up to 9 times; counted once each, the same layer gives 1,083 km instead of 1,721 km. The notebooks report the full-length number for comparison, but the clipped road length inside the fire is the better measure for comparing fires.
- **Building numbers depend on the footprint release.** The paper used Microsoft Global ML Building Footprints; my Ziria QGIS layer came from a different release than the 2022-11-15 files used here, so the count is close (292 vs 299) but the footprint area is not.

Each notebook ends with short notes on its own results.

## Method

1. **Burned area (`01`).** NBR = (B8A − B12) / (B8A + B12) from Sentinel-2 Level-2A surface reflectance before and after each fire; dNBR = NBR before − NBR after. Pixels with dNBR ≥ 0.1 count as burned, and burned pixels are split into the four USGS severity classes (low 0.10–0.27, medium-low 0.27–0.44, medium-high 0.44–0.66, high ≥ 0.66). The result is compared pixel by pixel with my QGIS dNBR raster.
2. **Burn scar polygons (`02`).** Burned pixels are traced into polygons, patches under 2,000 m² are removed, and the largest patch plus every patch within 1 km of it is kept as the main fire. This leaves out changes elsewhere in the area of interest that are not the fire (harvested fields, small burns), which matters most for Evia, where the area of interest is the whole island.
3. **Exposure (`03`).** Buildings (Microsoft Global ML Building Footprints) that touch the main fire are counted once each with their full footprint area. Roads come from an OpenStreetMap extract for Greece (Geofabrik, March 2023), read with GDAL's OSM driver.

All layers are reprojected to Greek Grid (EPSG:2100) for lengths and areas.

| Fire | Pre-fire image | Post-fire image | Sentinel-2 tile(s) |
|---|---|---|---|
| Ziria (Achaia) | 2021-07-27 | 2021-08-06 | T34SEH (20 m) |
| Eastern Attica | 2021-07-29 | 2021-08-18 | T35SKC (10 m) |
| Northern Evia | 2021-07-29 | 2021-08-18 | six tiles, merged (10 m) |

## Data

The data is not included in this repository (about 18 GB). All of it is openly available:

- **Sentinel-2 Level-2A** bands B8A and B12 for the dates above (Copernicus), plus the area-of-interest polygons
- **Microsoft Global ML Building Footprints**, release 2022-11-15 (github.com/microsoft/GlobalMLBuildingFootprints)
- **OpenStreetMap** extract for Greece (download.geofabrik.de)

The expected folder layout and file names for each fire are listed in `fires.py`. Put the data in a `data/` folder next to the notebooks, or create a file `local_paths.py` with one line, `DATA_DIR = r"path\to\your\data"`. That file is git-ignored.

## How to run

Tested with Python 3.13 on Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Open the notebooks in VS Code or Jupyter with the `.venv` kernel and run them in order. Notebooks 01–03 run Ziria by default. To run them for another fire and keep a copy with all outputs in `runs/<fire>/`:

```powershell
.\run_fire.ps1 evia      # or: attica, ziria
```

Run `04_Fire_Summary.ipynb` after all three fires have been processed.

## Repository structure

```
01_Sentinel2_NBR_Extraction.ipynb            dNBR, burned area, burn severity (Ziria)
02_Burn_Area_Vectorization.ipynb             burn scar polygons and main fire (Ziria)
03_Infrastructure_Damage_Assessment.ipynb    exposed buildings and roads (Ziria)
04_Fire_Summary.ipynb                        all three fires compared with the paper
runs/attica/, runs/evia/                     notebooks 01-03 executed for the other two fires
fires.py                                     settings per fire, shared colours
run_fire.ps1                                 runs notebooks 01-03 for one fire
figures/                                     figures saved by the notebooks
results/summary.csv                          the results table above
requirements.txt
```

## Related project

[Building Footprint Segmentation](https://github.com/Alekosp/Building_Footprint_Segmentation): a U-Net that segments building footprints in aerial images, the kind of layer this analysis needs. I first built it at Gaia Lab, University of Patras, as a step towards detecting fire-damaged buildings automatically.

## Publications

Co-authored papers that this work is based on:

- "Harvesting remote sensing observations for quantifying burned area and built-up losses from the 2021 wildfires in Greece," *Proc. SPIE* 12735, 127350P (2023). https://doi.org/10.1117/12.2680887
- "Mapping recent wildfires in Greece and the associated built-up losses," *Proc. SPIE* (2024). https://doi.org/10.1117/12.3031800
