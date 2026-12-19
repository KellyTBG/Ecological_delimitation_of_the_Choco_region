#!/usr/bin/env python3
"""Builds the geoviewer layers from the original GeoJSON files in data/geojson.

- public/data/downloads/  full resolution: whole area and per country
- public/data/map/        simplified copies for drawing in the browser
- src/catalog.json        index used by the application

Country boundaries: Natural Earth 1:10m v5.1.2 (public domain).
Usage: python scripts/prepare_data.py
"""
import json
import urllib.request
from pathlib import Path

import geopandas as gpd
import shapely
from shapely.geometry import MultiPolygon, mapping

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "geojson"
DOWNLOADS = ROOT / "public" / "data" / "downloads"
MAP = ROOT / "public" / "data" / "map"
BOUNDARIES = ROOT / ".cache" / "ne_10m_admin_0_countries.geojson"
BOUNDARIES_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
                  "v5.1.2/geojson/ne_10m_admin_0_countries.geojson")

COUNTRIES = {"colombia": ("COL", "Colombia"), "ecuador": ("ECU", "Ecuador"), "panama": ("PAN", "Panama")}
EQUAL_AREA = 6933        # equal-area projection used to compute km²
SIMPLIFICATION = 0.001   # degrees (~110 m), map copies only
CITATION = ("Bocanegra-González, K.T., Cuevas-González, J.P., Dexter, G.K. and Pennington, R.T. (2024). "
            "The genus Inga in the Chocó region. Sello Editorial Universidad del Tolima. "
            "https://repository.ut.edu.co/handle/001/3862")


def polygons(geom):
    """Keeps only the polygonal parts of a geometry."""
    parts = []
    for g in shapely.get_parts(geom):
        if g.geom_type == "Polygon" and not g.is_empty:
            parts.append(g)
        elif g.geom_type in ("MultiPolygon", "GeometryCollection"):
            parts.extend(polygons(g).geoms)
    return MultiPolygon(parts)


def km2(geom):
    return float(gpd.GeoSeries([geom], crs=4326).to_crs(EQUAL_AREA).area.iloc[0] / 1e6)


def boundaries():
    if not BOUNDARIES.exists():
        BOUNDARIES.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(BOUNDARIES_URL, BOUNDARIES)
    world = gpd.read_file(BOUNDARIES)
    return {k: world.loc[world.ADM0_A3 == a3].union_all() for k, (a3, _) in COUNTRIES.items()}


def split_by_country(geom, countries):
    """Splits a geometry by country without losing area: whatever falls outside the
    Natural Earth borders (shorelines, coast) goes to the nearest country."""
    parts = {k: list(polygons(geom.intersection(c)).geoms) for k, c in countries.items()}
    leftover = polygons(geom.difference(shapely.union_all(list(countries.values()))))
    for piece in leftover.geoms:
        nearest = min(countries, key=lambda k: piece.distance(countries[k]))
        parts[nearest].append(piece)
    return {k: polygons(shapely.union_all(v)) for k, v in parts.items() if v}


def write_geojson(path, features, decimals):
    collection = {"type": "FeatureCollection",
                  "features": [{"type": "Feature", "properties": p,
                                "geometry": mapping(shapely.set_precision(g, 10 ** -decimals))}
                               for p, g in features]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(collection, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def layer_file(layer, country, features):
    download = DOWNLOADS / f"choco_{layer}_{country}.geojson"
    write_geojson(download, features, 6)
    simplified = [(p, polygons(shapely.simplify(g, SIMPLIFICATION, preserve_topology=True)))
                  for p, g in features]
    map_copy = MAP / f"{layer}_{country}.geojson"
    write_geojson(map_copy, simplified, 5)
    bbox = shapely.total_bounds([g for _, g in features])
    return {"country": country,
            "map": str(map_copy.relative_to(ROOT / "public")),
            "download": str(download.relative_to(ROOT / "public")),
            "area_km2": round(sum(p["area_km2"] for p, _ in features)),
            "bytes": download.stat().st_size,
            "bbox": [round(float(x), 4) for x in bbox]}


def main():
    countries = boundaries()

    region = gpd.read_file(SOURCE / "Chocó_region_layer_21032024.geojson").to_crs(4326)
    whole_region = polygons(shapely.make_valid(region.union_all()))
    region_by_country = split_by_country(whole_region, countries)

    zones = gpd.read_file(SOURCE / "Chocó_region_zona_tran.geojson").to_crs(4326)
    transition = {}
    for geom in zones.geometry:
        g = polygons(shapely.make_valid(geom))
        # each original polygon is the zone of one country: assign it as a whole
        k = max(countries, key=lambda k: g.intersection(countries[k]).area)
        share = g.intersection(countries[k]).area / g.area
        print(f"transition zone -> {k}: {100 * share:.1f} % inside its borders")
        transition[k] = g

    layers = [
        ("region", "Chocó ecological region", "#1b7837",
         "Wet forest unit delimited in the book (chapter 1).", region_by_country),
        ("transition", "Transition zones", "#e08a00",
         "Transitional forests of Ecuador and Panama, outside the wet unit.", transition),
    ]
    catalog = {"citation": CITATION,
               "countries": [{"id": k, "name": n} for k, (_, n) in COUNTRIES.items()],
               "layers": []}
    for layer, name, color, description, parts in layers:
        features = {k: ({"zone": name, "country": COUNTRIES[k][1], "area_km2": round(km2(parts[k]), 1),
                         "citation": CITATION}, parts[k]) for k in COUNTRIES if k in parts}
        catalog["layers"].append({
            "id": layer, "name": name, "color": color, "description": description,
            "full": layer_file(layer, "full", list(features.values())),
            "parts": [layer_file(layer, k, [f]) for k, f in features.items()]})

    total = km2(whole_region)
    by_country = sum(km2(g) for g in region_by_country.values())
    print(f"region: original {total:,.1f} km² | sum by country {by_country:,.1f} km²")
    assert abs(total - by_country) / total < 1e-4, "the split by country lost or duplicated area"
    (ROOT / "src").mkdir(exist_ok=True)
    (ROOT / "src" / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    for entry in catalog["layers"]:
        for f in [entry["full"], *entry["parts"]]:
            print(f"  {f['download']:52s} {f['area_km2']:>8,} km²  {f['bytes'] / 1e6:5.2f} MB")


if __name__ == "__main__":
    main()
