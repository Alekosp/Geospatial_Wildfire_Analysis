"""Shared settings for the wildfire notebooks (01-03): data location, files and published values per fire.

Import this module before rasterio: it also clears PROJ_LIB (see below).
"""
import os
from pathlib import Path

# PostGIS sets PROJ_LIB system-wide, which points rasterio to a different PROJ database.
os.environ.pop("PROJ_LIB", None)

# The data folder is set in local_paths.py (not in the repository); otherwise ./data is used.
try:
    from local_paths import DATA_DIR
except ImportError:
    DATA_DIR = "data"
DATA_DIR = Path(DATA_DIR)

OUTPUT_DIR = Path("outputs")
FIG_DIR = Path("figures")

DNBR_THRESHOLD = 0.1
GREEK_GRID = "EPSG:2100"

_STANDARD_BANDS = {
    "pre_b8a": "Bands/Pre Fire 8A.tif",
    "pre_b12": "Bands/Pre Fire 12.tif",
    "post_b8a": "Bands/Post Fire 8A.tif",
    "post_b12": "Bands/Post Fire 12.tif",
}

# "paper": values published in Proc. SPIE 12735 (2023), doi:10.1117/12.2680887
FIRES = {
    "ziria": {
        "name": "Ziria (Achaia)",
        "folder": "Αχαια",
        "aoi": "Area of interest.gpkg",
        "bands": _STANDARD_BANDS,
        "dates": ("2021-07-27", "2021-08-06"),
        "paper": {"burned_km2": 3.35, "buildings_km2": 0.05, "roads_km": 20},
    },
    "attica": {
        "name": "Eastern Attica",
        "folder": "Αττικη",
        "aoi": "AOI.gpkg",
        "bands": _STANDARD_BANDS,
        "dates": ("2021-07-29", "2021-08-18"),
        "paper": {"burned_km2": 76.48, "buildings_km2": 0.36, "roads_km": 1721},
    },
    "evia": {
        "name": "Northern Evia",
        "folder": "Ευβοια",
        "aoi": "AOI/euoia area of interest.shp",
        "bands": {
            "pre_b8a": "Bands/Merged Pre Fire 8A.tif",
            "pre_b12": "Bands/Merged Pre Fire 12.tif",
            "post_b8a": "Bands/Merged Post Fire 8A.tif",
            "post_b12": "Bands/Merged Post Fire 12.tif",
        },
        "dates": ("2021-07-29", "2021-08-18"),
        "paper": {"burned_km2": 510.12, "buildings_km2": 0.77, "roads_km": 2676},
    },
}


def get_fire(key):
    """Settings for one fire, with its data folder ("dir") and output folder ("out")."""
    cfg = dict(FIRES[key])
    cfg["key"] = key
    cfg["dir"] = DATA_DIR / cfg["folder"]
    cfg["out"] = OUTPUT_DIR / key
    cfg["out"].mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(exist_ok=True)
    return cfg
