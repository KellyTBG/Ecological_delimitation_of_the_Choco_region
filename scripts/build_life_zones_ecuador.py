#!/usr/bin/env python3
"""Estimates the Holdridge life zones of mainland Ecuador from climate rasters.

This is NOT an official map (Ecuador's one is Cañadas, 1983, which has no digital copy
available to us). Biotemperature is taken as the mean annual temperature limited to
0-30 °C, a good approximation in the tropics.

Each life zone is a hexagon of the Holdridge diagram. The axes (biotemperature, precipitation and
potential evapotranspiration ratio = 58.93 x biotemperature / precipitation) are logarithmic, and a
pixel takes the zone whose hexagon centre is closest. Transition triangles are not mapped apart.
Lower Montane and Premontane share a row of hexagons, split at 18 °C (approximate frost line).

Usage: python scripts/build_life_zones_ecuador.py <folder with temp.tif, prec.tif, pais.tif>
The result goes to the zonas_de_vida folder next to it.
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
import shapely
from rasterio.features import shapes, sieve
from shapely.geometry import mapping, shape

ECUADOR = 2                 # value in pais.tif
MIN_PATCH_PIXELS = 50       # ~10 km², as in the bioclimatic units
SIMPLIFICATION = 0.005      # degrees (~550 m)

# altitudinal belts, by lower limit of biotemperature (°C), warmest first. Each one lists its
# life zones from dry to wet, and the annual precipitation (mm) where one gives way to the next
BELTS = [
    (24, "Tropical", [125, 250, 500, 1000, 2000, 4000, 8000],
     ["d-T", "md-T", "me-T", "bms-T", "bs-T", "bh-T", "bmh-T", "bp-T"]),
    (18, "Premontano", [125, 250, 500, 1000, 2000, 4000],
     ["d-PM", "md-PM", "me-PM", "bs-PM", "bh-PM", "bmh-PM", "bp-PM"]),
    (12, "Montano Bajo", [125, 250, 500, 1000, 2000, 4000],
     ["d-MB", "md-MB", "e-MB", "bs-MB", "bh-MB", "bmh-MB", "bp-MB"]),
    (6, "Montano", [125, 250, 500, 1000, 2000],
     ["d-M", "md-M", "e-M", "bh-M", "bmh-M", "bp-M"]),
    (3, "Subandino", [125, 250, 500, 1000],
     ["d-SA", "ms-SA", "p-SA", "pmh-SA", "pp-SA"]),
    (1.5, "Andino", [125, 250, 500], ["ts-A", "th-A", "tmh-A", "tp-A"]),
    (-np.inf, "Nival", [], ["N"]),
]
FORMATIONS = {"d": "Desierto", "md": "Matorral desértico", "me": "Monte espinoso", "e": "Estepa espinosa",
              "bms": "Bosque muy seco", "bs": "Bosque seco", "bh": "Bosque húmedo",
              "bmh": "Bosque muy húmedo", "bp": "Bosque pluvial", "ms": "Matorral seco",
              "p": "Páramo húmedo", "pmh": "Páramo muy húmedo", "pp": "Páramo pluvial",
              "ts": "Tundra seca", "th": "Tundra húmeda", "tmh": "Tundra muy húmeda", "tp": "Tundra pluvial"}
CODES = [code for belt in BELTS for code in belt[3]]


def name(code):
    if code == "N":
        return "Nival"
    formation, belt = code.split("-")
    belts = {"T": "Tropical", "PM": "Premontano", "MB": "Montano Bajo", "M": "Montano",
             "SA": "Subandino", "A": "Andino"}
    return f"{FORMATIONS[formation]} {belts[belt]}"


def classify_rectangular(temperature, precipitation):
    """Simplification with straight precipitation cuts per belt; kept only for comparison."""
    bio = np.clip(temperature, 0, 30)
    valid = np.isfinite(temperature) & np.isfinite(precipitation)
    result = np.full(temperature.shape, 255, dtype="uint8")
    upper, first = np.inf, 0
    for lower, _, limits, codes in BELTS:
        here = valid & (bio >= lower) & (bio < upper)
        result[here] = first + np.digitize(precipitation[here], limits)
        upper, first = lower, first + len(codes)
    return result


# rows of hexagons by lower biotemperature limit: the belts, with Premontano and Montano Bajo in one
FROST_LINE = 18
ROWS = [(12, "Premontano", "Montano Bajo"), (6, "Montano"), (3, "Subandino"), (1.5, "Andino")]
ROWS = [(24, "Tropical")] + ROWS


def classify(temperature, precipitation):
    """Index in CODES for every pixel; 255 where there is no data."""
    belts = {belt: (limits, codes) for _, belt, limits, codes in BELTS}
    bio = np.clip(temperature, 0, 30)
    valid = np.isfinite(temperature) & np.isfinite(precipitation)
    hexagons = valid & (bio >= 1.5)
    u = np.log2(bio[hexagons]).astype("float32")
    v = np.log2(np.maximum(precipitation[hexagons], 1)).astype("float32")
    warm = bio[hexagons] >= FROST_LINE
    best = np.full(u.shape, np.inf, dtype="float32")
    zone = np.zeros(u.shape, dtype="uint8")
    for lower, *names in ROWS:
        du = u - np.float32(np.log2(lower) + 0.5)
        limits, codes = belts[names[0]]
        for j in range(len(codes)):
            dv = v - np.float32(np.log2(limits[0]) - 0.5 + j)
            # the third term is the evapotranspiration ratio axis; it makes the cells hexagonal
            distance = du * du + dv * dv + (du - dv) ** 2
            closer = distance < best
            best[closer] = distance[closer]
            zone[closer] = CODES.index(codes[j])
            if len(names) == 2:     # same hexagon, colder side of the frost line
                zone[closer & ~warm] = CODES.index(belts[names[1]][1][j])
    result = np.full(temperature.shape, 255, dtype="uint8")
    result[hexagons] = zone
    result[valid & (bio < 1.5)] = CODES.index("N")
    return result


def main(folder):
    def read(layer):
        with rasterio.open(folder / f"{layer}.tif") as src:
            return src.read(1), src.transform

    temperature, transform = read("temp")
    precipitation, country = read("prec")[0], read("pais")[0]
    classes = classify(temperature, precipitation)
    classes[country != ECUADOR] = 255
    valid = classes != 255
    export(classes, transform, CODES, "Estimated from WorldClim climate (Holdridge system), not an official map",
           folder.parent / "zonas_de_vida" / "life_zones_ecuador.geojson")


def export(classes, transform, codes, source, output):
    """Writes the class raster (index in codes, 255 = no data) as a simplified GeoJSON."""
    valid = classes != 255
    smooth = sieve(classes, MIN_PATCH_PIXELS, mask=valid, connectivity=8)
    pieces = {}
    for geom, value in shapes(smooth, mask=valid, transform=transform, connectivity=4):
        pieces.setdefault(int(value), []).append(shape(geom))
    order = sorted(pieces)
    geoms = shapely.coverage_simplify([shapely.multipolygons(pieces[i]) for i in order], SIMPLIFICATION)

    features = []
    for i, geom in zip(order, geoms):
        geom = shapely.make_valid(shapely.set_precision(geom, 1e-5))
        area = float(gpd.GeoSeries([geom], crs=4326).to_crs(6933).area.iloc[0] / 1e6)
        properties = {"code": codes[i], "name": name(codes[i]), "area_km2": round(area, 1), "source": source}
        features.append({"type": "Feature", "properties": properties, "geometry": mapping(geom)})
        print(f"{codes[i]:8s} {properties['name']:32s} {area:>10,.0f} km²")

    output.write_text(json.dumps({"type": "FeatureCollection", "features": features},
                                 ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{output.name}: {output.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
