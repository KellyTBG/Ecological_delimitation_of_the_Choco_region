#!/usr/bin/env python3
"""Life zones of Peru: official SENAMHI formations plus an estimated altitudinal belt.

SENAMHI's map (2017) gives the formation (dry forest, humid forest, desert...) but no altitudinal
belt. The belt is the one that the official maps of Colombia and Panama most often give to the same
formation at the same mean temperature; where they hardly have that case, the Holdridge
biotemperature limits are used. It is then restricted to the belts in which the formation exists.

Usage: python scripts/build_life_zones_peru.py <data folder of the Carapa paper>
Besides the files of build_life_zones_calibrated.py it needs zonas_de_vida/peru_senamhi_2017.zip.
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
from rasterio.features import rasterize

import build_life_zones_calibrated as calibrated
import build_life_zones_ecuador as classic

# Holdridge formations (code prefixes) behind each SENAMHI class
FORMATIONS = {
    "Desierto": ["d"], "Matorral": ["md", "ms"], "Monte espinoso": ["me"], "Monte y estepa espinosa": ["me", "e"],
    "Estepa": ["e"], "Bosque muy seco": ["bms"], "Bosque seco": ["bs"], "Bosque húmedo": ["bh"],
    "Bosque muy húmedo": ["bmh"], "Bosque pluvial": ["bp"], "Páramo húmedo": ["p"],
    "Páramo muy lluvioso": ["pmh", "pp"], "Tundra húmeda": ["th", "ts"], "Tundra muy húmeda": ["tmh"],
    "Tundra pluvial": ["tp"], "Nival": ["N"],
}
BELTS = ["N", "A", "SA", "M", "MB", "PM", "T"]          # coldest first
CUTS = [1.5, 3, 6, 12, 18, 24]                          # biotemperature limits between them
TEMPERATURES = 40                                       # 1 °C cells


def belt_of(code):
    return BELTS.index(code.split("-")[-1])


def formation_of(code):
    return code.split("-")[0]


def learn_belts(temperature, formations, belts, n_formations):
    """Most frequent official belt per formation and temperature; -1 where there is not enough data."""
    count = np.zeros((n_formations, TEMPERATURES, len(BELTS)), np.int64)
    cell = np.clip((temperature + 8).astype(int), 0, TEMPERATURES - 1)
    np.add.at(count, (formations, cell, belts), 1)
    return np.where(count.sum(2) >= calibrated.MIN_SUPPORT, count.argmax(2), -1)


def senamhi(data, folder):
    """Index in FORMATIONS of the SENAMHI class of every pixel of Peru; 255 where there is none."""
    peru = gpd.read_file(f"zip://{(folder / 'zonas_de_vida/peru_senamhi_2017.zip').resolve()}", encoding="utf-8")
    names = list(FORMATIONS)
    burned = rasterize(((g, names.index(z.strip())) for g, z in zip(peru.geometry, peru.Zona_Vida)),
                       out_shape=data.country.shape, transform=data.transform, fill=255, dtype="uint8")
    burned[(data.country != calibrated.PERU) | ~np.isfinite(data.temperature)] = 255
    return burned


def classify(data, official_formation):
    """Zone (index in data.codes) of every pixel with a SENAMHI formation."""
    prefixes = sorted({formation_of(c) for c in data.codes})
    known = data.official != 255
    codes = data.official[known].astype(int)
    table = learn_belts(data.temperature[known],
                        np.array([prefixes.index(formation_of(c)) for c in data.codes])[codes],
                        np.array([belt_of(c) for c in data.codes])[codes], len(prefixes))
    result = np.full(official_formation.shape, 255, dtype="uint8")
    for number, name in enumerate(FORMATIONS):
        here = official_formation == number
        if not here.any():
            continue
        temperature, precipitation = data.temperature[here], data.precipitation[here]
        thresholds = np.digitize(np.clip(temperature, 0, 30), CUTS)
        cell = np.clip((temperature + 8).astype(int), 0, TEMPERATURES - 1)
        belt = thresholds.copy()
        for prefix in FORMATIONS[name]:
            if prefix in prefixes:
                learned = table[prefixes.index(prefix)][cell]
                belt = np.where(learned >= 0, learned, belt)
        # closest belt in which the formation exists; precipitation settles formations that share a belt
        candidates = [c for c in classic.CODES if formation_of(c) in FORMATIONS[name]]
        best = np.full(temperature.shape, np.inf)
        zone = np.zeros(temperature.shape, dtype="uint8")
        for code in candidates:
            limits, column = next((b[2], b[3].index(code)) for b in classic.BELTS if code in b[3])
            lower = limits[column - 1] if column else 0
            upper = limits[column] if column < len(limits) else np.inf
            wrong_rain = (precipitation < lower) | (precipitation >= upper)
            distance = np.abs(belt - belt_of(code)) + 0.5 * wrong_rain
            closer = distance < best
            best[closer], zone[closer] = distance[closer], data.codes.index(code)
        result[here] = zone
    return result


def main(folder):
    data = calibrated.Data(folder)
    formation = senamhi(data, folder)
    zones = classify(data, formation)
    peru = (data.country == calibrated.PERU) & np.isfinite(data.temperature)
    print(f"SENAMHI covers {(zones != 255)[peru].mean():.1%} of Peru")
    classic.export(zones, data.transform, data.codes,
                   "Formation: SENAMHI 2017 (official); altitudinal belt: estimated from WorldClim temperature "
                   "and the official maps of Colombia and Panama", folder / "zonas_de_vida" / "life_zones_peru.geojson")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
