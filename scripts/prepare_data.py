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
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, mapping

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "geojson"
DOWNLOADS = ROOT / "public" / "data" / "downloads"
MAP = ROOT / "public" / "data" / "map"
BOUNDARIES = ROOT / ".cache" / "ne_10m_admin_0_countries.geojson"
BOUNDARIES_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
                  "v5.1.2/geojson/ne_10m_admin_0_countries.geojson")

COUNTRIES = {"colombia": ("COL", "Colombia"), "ecuador": ("ECU", "Ecuador"), "panama": ("PAN", "Panama"), "peru": ("PER", "Peru")}
# departments (Colombia, Peru) and provinces (Ecuador, Panama): geoBoundaries gbOpen, pinned snapshot
ADMIN1_URL = ("https://www.geoboundaries.org/data/snapshots/"
              "1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/"
              "gbOpen/{0}/ADM1/geoBoundaries-{0}-ADM1.geojson")
ADMIN1_NAMES = {"Distrito Capital de Bogotá": "Bogotá D.C.", "Manabi": "Manabí", "Sucumbios": "Sucumbíos",
                "Colón Province": "Colón", "Ancash": "Áncash", "El Callao": "Callao",
                "Municipalidad Metropolitana de Lima": "Lima Metropolitana"}
EQUAL_AREA = 6933        # equal-area projection used to compute km²
UNIT_NOTES = {2: ("Includes transitional areas: about half of this unit in Panama and Peru receives "
                  "1800–2000 mm per year, close to the humid forest threshold. Holdridge-based definitions "
                  "of tropical dry forest use 700–2000 mm (Espinal 1985); the driest parts fall below that range.")}
UNIT_COLORS = ["#d7301f", "#fd8d3c", "#8fd19e", "#1b7837", "#8c6d4f", "#f3df7a"]
SIMPLIFICATION = 0.001   # degrees (~110 m), map copies only
CITATION = ("Bocanegra-González, K.T., Cuevas-González, J.P., Dexter, K.G. and Pennington, R.T. (2024). "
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


def departments():
    """First-level divisions of each country: {country: {name: geometry}}."""
    result = {}
    for k, (a3, _) in COUNTRIES.items():
        path = BOUNDARIES.parent / f"geoBoundaries-{a3}-ADM1.geojson"
        if not path.exists():
            urllib.request.urlretrieve(ADMIN1_URL.format(a3), path)
        table = gpd.read_file(path).to_crs(4326)
        geoms = shapely.coverage_simplify(shapely.make_valid(table.geometry.values), 0.002)
        names = [ADMIN1_NAMES.get(n, n.removeprefix("Provincia de ")) for n in table.shapeName]
        result[k] = {n: polygons(shapely.make_valid(g)) for n, g in zip(names, geoms)}
    return result


def split_by_country(geom, countries):
    """Splits a geometry by country without losing area: whatever falls outside the
    Natural Earth borders (shorelines, coast) goes to the nearest country."""
    parts = {k: list(polygons(geom.intersection(c)).geoms) for k, c in countries.items()}
    leftover = polygons(geom.difference(shapely.union_all(list(countries.values()))))
    pieces = list(leftover.geoms)
    if pieces:
        names = list(countries)
        distances = np.stack([shapely.distance(pieces, countries[k]) for k in names])
        for piece, nearest in zip(pieces, distances.argmin(axis=0)):
            parts[names[nearest]].append(piece)
    merged = {k: polygons(shapely.union_all(v)) for k, v in parts.items() if v}
    return {k: v for k, v in merged.items() if km2(v) >= 1}


def write_geojson(path, features, decimals):
    collection = {"type": "FeatureCollection",
                  "features": [{"type": "Feature", "properties": p,
                                "geometry": mapping(shapely.set_precision(g, 10 ** -decimals))}
                               for p, g in features]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(collection, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def layer_file(layer, country, features, with_map=True):
    download = DOWNLOADS / f"choco_{layer}_{country}.geojson"
    write_geojson(download, features, 6)
    map_copy = MAP / f"{layer}_{country}.geojson"
    if with_map:
        tolerance = SIMPLIFICATION if layer in ("region", "transition") else 5 * SIMPLIFICATION
        # simplified together, so neighbouring departments keep a shared border
        geoms = shapely.coverage_simplify([g for _, g in features], tolerance)
        simplified = [(p, polygons(shapely.make_valid(g))) for (p, _), g in zip(features, geoms)]
        write_geojson(map_copy, simplified, 5)
    bbox = shapely.total_bounds([g for _, g in features])
    return {"country": country,
            "map": str(map_copy.relative_to(ROOT / "public")) if with_map else "",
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
        ("region", "Chocó ecological region", "#6a3d9a",
         "Wet forest unit delimited in the book (chapter 1).", region_by_country),
        ("transition", "Transition zones", "#1f78b4",
         "Transitional forests of Ecuador and Panama, outside the wet unit.", transition),
    ]
    catalog = {"citation": CITATION,
               "countries": [{"id": k, "name": n} for k, (_, n) in COUNTRIES.items()],
               "layers": []}
    for layer, name, color, description, parts in layers:
        features = {k: ({"zone": name, "country": COUNTRIES[k][1], "area_km2": round(km2(parts[k]), 1),
                         "citation": CITATION}, parts[k]) for k in COUNTRIES if k in parts}
        catalog["layers"].append({
            "id": layer, "group": "delimitation", "name": name, "color": color,
            "description": description, "ranges": None,
            "full": layer_file(layer, "full", list(features.values())),
            "parts": [layer_file(layer, k, [f]) for k, f in features.items()]})

    # bioclimatic units: one layer per unit, plus one download with all of them
    units = gpd.read_file(SOURCE / "bioclimatic_units.geojson")
    with open(SOURCE / "bioclimatic_units.geojson", encoding="utf-8") as f:
        source = [feature["properties"] for feature in json.load(f)["features"]]
    by_country = {k: [] for k in COUNTRIES}
    admin1 = departments()
    found = {k: {} for k in COUNTRIES}     # departments that hold some unit, with their bounds
    for props, geom in zip(source, units.geometry):
        whole = polygons(shapely.make_valid(geom))
        split = split_by_country(whole, countries)
        covered = sum(km2(g) for g in split.values())
        assert abs(km2(whole) - covered) / km2(whole) < 1e-3, f"{props['name']}: area lost in the split"
        ranges = {k: props[k] for k in ("elevation_m", "temperature_c", "precipitation_mm", "pet_mm")}
        note = UNIT_NOTES.get(props["unit"])
        features = {}
        for k in (k for k in COUNTRIES if k in split):
            pieces = split_by_country(split[k], admin1[k])
            covered = sum(km2(g) for g in pieces.values())
            assert abs(km2(split[k]) - covered) / km2(split[k]) < 5e-3, f"{props['name']}, {k}: area lost by department"
            features[k] = [({"unit": props["unit"], "zone": props["name"], "country": COUNTRIES[k][1],
                             "department": name, "area_km2": round(km2(pieces[name]), 1),
                             "color": UNIT_COLORS[props["unit"] - 1], **ranges,
                             **({"note": note} if note else {}), "citation": CITATION}, pieces[name])
                           for name in sorted(pieces)]
            by_country[k].extend(features[k])
            for p, g in features[k]:
                box = shapely.total_bounds(g)
                old = found[k].get(p["department"], box)
                found[k][p["department"]] = [*np.minimum(old[:2], box[:2]), *np.maximum(old[2:], box[2:])]
        slug = f"unit{props['unit']}"
        catalog["layers"].append({
            "id": slug, "group": "units", "name": props["name"], "color": UNIT_COLORS[props["unit"] - 1],
            "description": "", "ranges": ranges, "note": note,
            "full": layer_file(slug, "full", [f for v in features.values() for f in v]),
            "parts": [layer_file(slug, k, v) for k, v in features.items()]})
    catalog["departments"] = {k: [{"name": n, "bbox": [round(float(x), 4) for x in box]}
                                  for n, box in sorted(v.items())] for k, v in found.items()}
    catalog["all_units"] = {
        "full": layer_file("units", "full", [f for v in by_country.values() for f in v], with_map=False),
        "parts": [layer_file("units", k, v, with_map=False) for k, v in by_country.items()]}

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
