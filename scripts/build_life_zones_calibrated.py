#!/usr/bin/env python3
"""Holdridge life zones of Ecuador and Peru, calibrated with the official maps of Colombia and Panama.

For every climate cell (temperature x precipitation) the method takes the life zone that the official
maps of Colombia (IGAC, 2016) and Panama (MiAmbiente) assign most often. Climates that hardly occur
in those two countries fall back to the Holdridge diagram (hexagons). The results are estimates, NOT
official maps.

Usage: python scripts/build_life_zones_calibrated.py <data folder of the Carapa paper>
The folder must hold choco_matrices/{temp,prec,pais}.tif, zonas_de_vida/colombia_igac_2016_full.geojson
and geojson/holdrige_zone_life_panama.geojson.
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import rasterize

import build_life_zones_ecuador as classic

COLOMBIA, ECUADOR, PANAMA, PERU = 1, 2, 3, 4    # values in pais.tif
MIN_SUPPORT = 50          # training pixels (~10 km²) a climate cell needs to be calibrated
SHAPE = (40, 90)          # climate cells: 1 °C x 1/6 of a doubling of precipitation
BLOCK = 480               # pixels (2°) of the blocks used for cross-validation


def climate_cells(temperature, precipitation):
    t = np.clip((temperature + 8).astype(int), 0, SHAPE[0] - 1)
    p = np.clip((np.log2(np.maximum(precipitation, 30)) * 6).astype(int), 0, SHAPE[1] - 1)
    return t, p


def fit(temperature, precipitation, zones, n_codes):
    """Most frequent official zone of each climate cell; -1 where there is not enough data."""
    count = np.zeros(SHAPE + (n_codes,), np.int64)
    np.add.at(count, climate_cells(temperature, precipitation) + (zones,), 1)
    return np.where(count.sum(2) >= MIN_SUPPORT, count.argmax(2), -1)


def predict(table, temperature, precipitation):
    """Calibrated zone, or the classic one where the climate is not covered. Also returns which."""
    result = classic.classify(temperature, precipitation)
    valid = result != 255
    found = table[climate_cells(temperature[valid], precipitation[valid])]
    covered = np.zeros(valid.shape, bool)
    covered[valid] = found >= 0
    result[covered] = found[found >= 0]
    return result, covered


def igac_codes(column):
    """IGAC codes as the diagram writes them; a combined class counts as its first one."""
    return (column.str.split(",").str[0].str.strip()
            .replace({"bp-Mb": "bp-MB", "P-SA": "p-SA"}).str.replace("-ST", "-PM"))


class Data:
    def __init__(self, folder):
        def read(layer):
            with rasterio.open(folder / "choco_matrices" / f"{layer}.tif") as src:
                return src.read(1), src.transform

        self.temperature, self.transform = read("temp")
        self.precipitation, self.country = read("prec")[0], read("pais")[0]

        colombia = gpd.read_file(folder / "zonas_de_vida/colombia_igac_2016_full.geojson")
        colombia["code"] = igac_codes(colombia.CODIGO)
        panama = gpd.read_file(folder / "geojson/holdrige_zone_life_panama.geojson").to_crs(4326)
        by_name = {classic.name(c).lower(): c for c in classic.CODES}
        panama["code"] = panama.Zona_Vida.str.strip().str.lower().map(by_name)
        assert panama.code.notna().all()
        # classes that only the official maps have go after the classic ones
        self.codes = classic.CODES + sorted(set(colombia.code) - set(classic.CODES))

        valid = np.isfinite(self.temperature) & np.isfinite(self.precipitation)
        self.official = np.full(valid.shape, 255, dtype="uint8")
        for frame, country in ((colombia, COLOMBIA), (panama, PANAMA)):
            burned = rasterize(((g, self.codes.index(c)) for g, c in zip(frame.geometry, frame.code)),
                               out_shape=valid.shape, transform=self.transform, fill=255, dtype="uint8")
            here = (self.country == country) & valid & (burned != 255)
            self.official[here] = burned[here]

    def fit(self, selection):
        return fit(self.temperature[selection], self.precipitation[selection],
                   self.official[selection], len(self.codes))


def main(folder):
    data = Data(folder)
    table = data.fit(data.official != 255)
    zones, covered = predict(table, data.temperature, data.precipitation)
    for country, label in ((ECUADOR, "Ecuador"), (PERU, "Peru")):
        here = (data.country == country) & (zones != 255)
        print(f"\n{label}: {covered[here].mean():.1%} calibrated, the rest classic")
        classes = np.where(here, zones, 255).astype("uint8")
        classic.export(classes, data.transform, data.codes,
                       "Estimated from WorldClim climate, calibrated with the official maps of Colombia and "
                       "Panama; not an official map", folder / "zonas_de_vida" / f"life_zones_{label.lower()}_calibrated.geojson")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
