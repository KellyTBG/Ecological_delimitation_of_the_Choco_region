#!/usr/bin/env python3
"""Builds data/geojson/bioclimatic_units.geojson from the rasters exported by the
Earth Engine notebook (temp.tif, prec.tif, etp_anual.tif, elev.tif, pais.tif).

Each pixel is classified by three thresholds of the book (chapter 1): temperature
>= 24 °C, precipitation >= 2000 mm and elevation <= 1000 m. Potential
evapotranspiration is not used to separate classes: practically every pixel meets it.
The vegetation names are an interpretation of each combination, not observed cover.

Usage: python scripts/build_bioclimatic_units.py <folder with the GeoTIFF files>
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

OUTPUT = Path(__file__).resolve().parent.parent / "data" / "geojson" / "bioclimatic_units.geojson"
MIN_PATCH_PIXELS = 50       # ~10 km²: smaller patches are merged into their neighbour
SIMPLIFICATION = 0.005      # degrees (~550 m), keeps shared borders between units
# (temperature >= 24, precipitation >= 2000, elevation <= 1000) -> unit name
UNITS = [((True, True, True), "Lowland tropical humid forest"),
         ((True, False, True), "Tropical dry forest and savannas"),
         ((False, True, True), "Foothill humid forest"),
         ((False, True, False), "Montane humid forest and cloud forest"),
         ((False, False, False), "Andean forest and high-mountain vegetation"),
         ((False, False, True), "Desert vegetation and coastal arid scrub")]
NO_DATA = 255
UNNAMED = len(UNITS)        # warm above 1000 m: about 0.02 % of the area, left out


def main(folder):
    def read(name):
        with rasterio.open(folder / f"{name}.tif") as src:
            return src.read(1), src.transform

    temp, transform = read("temp")
    prec, pet, elev, country = (read(n)[0] for n in ("prec", "etp_anual", "elev", "pais"))
    valid = (country >= 1) & (country <= 4)      # Colombia, Ecuador, Panama, Peru
    for layer in (temp, prec, pet, elev):
        valid &= np.isfinite(layer)

    classes = np.full(temp.shape, NO_DATA, dtype="uint8")
    classes[valid] = UNNAMED
    for i, ((warm, wet, low), _) in enumerate(UNITS):
        classes[valid & ((temp >= 24) == warm) & ((prec >= 2000) == wet) & ((elev <= 1000) == low)] = i

    smooth = sieve(classes, MIN_PATCH_PIXELS, mask=valid, connectivity=8)
    pieces = {}
    for geom, value in shapes(smooth, mask=valid & (smooth < len(UNITS)), transform=transform, connectivity=4):
        pieces.setdefault(int(value), []).append(shape(geom))
    geoms = shapely.coverage_simplify([shapely.multipolygons(pieces[i]) for i in range(len(UNITS))], SIMPLIFICATION)

    features = []
    for i, (_, name) in enumerate(UNITS):
        pixels = classes == i                    # ranges come from the unsmoothed pixels
        limits = lambda layer: [int(round(float(v))) for v in (layer[pixels].min(), layer[pixels].max())]
        geom = shapely.make_valid(shapely.set_precision(geoms[i], 1e-5))
        area = float(gpd.GeoSeries([geom], crs=4326).to_crs(6933).area.iloc[0] / 1e6)
        props = {"unit": i + 1, "name": name, "area_km2": round(area, 1),
                 "elevation_m": [max(0, v) for v in limits(elev)], "temperature_c": limits(temp),
                 "precipitation_mm": limits(prec), "pet_mm": limits(pet)}
        features.append({"type": "Feature", "properties": props, "geometry": mapping(geom)})
        print(props)

    OUTPUT.write_text(json.dumps({"type": "FeatureCollection", "features": features},
                                 separators=(",", ":")), encoding="utf-8")
    print(f"{OUTPUT.name}: {OUTPUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
