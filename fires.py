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

# Colours shared by all notebooks and fires, as in the SPIE 2023 paper figures
BURN_SCAR_COLOUR = "#a8182a"
BURN_SCAR_EDGE = "#5c0d17"
SEVERITY_NAMES = ["Low", "Medium-Low", "Medium-High", "High"]
SEVERITY_COLOURS = ["#def62f", "#ff9833", "#ca0000", "#8f0390"]
UNBURNED_COLOUR = "#e6e6e6"

# Burned patches within this distance of the largest patch count as the main fire
MAIN_FIRE_DISTANCE_M = 1_000

# Maps of large areas are drawn at reduced resolution (numbers always use full resolution)
MAX_PLOT_PIXELS = 3000

# OpenStreetMap extract for Greece (Geofabrik, March 2023), used for roads
OSM_PBF = "greece-latest.osm.pbf"

# Microsoft Global ML Building Footprints (release 2022-11-15), one file per quadkey tile
_MS = "Building Footprints/Files/"
_MS_SUFFIX = "-2cb4a5ad-6652-48b0-a336-f09518f4c9e5"


def _ms_part(number, folder_note):
    return f"{_MS}part-{number}{_MS_SUFFIX} {folder_note}/part-{number}{_MS_SUFFIX}.c000.json"


_STANDARD_BANDS = {
    "pre_b8a": "Bands/Pre Fire 8A.tif",
    "pre_b12": "Bands/Pre Fire 12.tif",
    "post_b8a": "Bands/Post Fire 8A.tif",
    "post_b12": "Bands/Post Fire 12.tif",
}

# "paper": values published in Proc. SPIE 12735 (2023), doi:10.1117/12.2680887
# "qgis_buildings" / "qgis_burn_scar": my QGIS layers for the paper, where available
FIRES = {
    "ziria": {
        "name": "Ziria (Achaia)",
        "folder": "Αχαια",
        "aoi": "Area of interest.gpkg",
        "bands": _STANDARD_BANDS,
        "dates": ("2021-07-27", "2021-08-06"),
        "buildings": [_ms_part("00102", "achaia aigio"), _ms_part("00179", "aigio")],
        "paper": {"burned_km2": 3.35, "buildings_km2": 0.05, "roads_km": 20},
        "qgis_buildings": {"count": 299, "area_m2": 52_134},
        "qgis_burn_scar": None,
    },
    "attica": {
        "name": "Eastern Attica",
        "folder": "Αττικη",
        "aoi": "AOI.gpkg",
        "bands": _STANDARD_BANDS,
        "dates": ("2021-07-29", "2021-08-18"),
        "buildings": [
            _ms_part("00033", "athina"),
            _ms_part("00035", "marathonas"),
            _ms_part("00038", "evia xalkida"),
            _ms_part("00059", "evia katw meros"),
        ],
        "paper": {"burned_km2": 76.48, "buildings_km2": 0.36, "roads_km": 1721},
        "qgis_buildings": {"count": 2422, "area_m2": 363_630},
        "qgis_burn_scar": None,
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
        "buildings": ["Ευβοια/Building Footprint Evia.gpkg"],   # the five Evia tiles, merged in QGIS
        "paper": {"burned_km2": 510.12, "buildings_km2": 0.77, "roads_km": 2676},
        "qgis_buildings": None,
        "qgis_burn_scar": "Burnt Area Final.gpkg",   # my cleaned burn scar polygon used in the paper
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


def current_fire(default="ziria"):
    """Fire to process: the FIRE environment variable if set (run_fire.ps1 sets it), otherwise the default."""
    return os.environ.get("FIRE", default).strip().lower()


def plot_step(shape, max_pixels=MAX_PLOT_PIXELS):
    """Step for drawing every n-th pixel, so the longest side of a map stays under max_pixels."""
    return max(1, -(-max(shape) // max_pixels))
