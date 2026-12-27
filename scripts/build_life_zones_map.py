#!/usr/bin/env python3
"""Joins the life zones of the four countries into data/geojson/life_zones.geojson, with one legend.

Colombia: IGAC (2016). Panama: MiAmbiente. Ecuador: calibrated estimate (build_life_zones_calibrated.py).
Peru: SENAMHI formations with an estimated altitudinal belt (build_life_zones_peru.py).

The result is a single coverage. Frontiers, departments, zones and lakes are drawn as lines over the
same plane and every face gets one label, so zones cannot overlap; faces that no map covers take the
neighbouring zone. Borders that come from the climate rasters are smoothed (geoagro-smooth), official
lines are kept.

Usage: python scripts/build_life_zones_map.py <data folder of the Carapa paper>
"""
import colorsys
import json
import sys
import urllib.request
from pathlib import Path

import geoagro_smooth
import geopandas as gpd
import numpy as np
import shapely
from rasterio.features import shapes, sieve
from scipy.ndimage import distance_transform_edt
from shapely.geometry import mapping, shape

import build_life_zones_calibrated as calibrated
import build_life_zones_ecuador as classic
import build_life_zones_peru as peru_method
from prepare_data import COUNTRIES, ROOT, boundaries, departments, km2, polygons

OUTPUT = ROOT / "data" / "geojson" / "life_zones.geojson"
LAKES = ROOT / ".cache" / "ne_10m_lakes.geojson"
LAKES_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
             "v5.1.2/geojson/ne_10m_lakes.geojson")
SMOOTHING_M = 1400          # scale of the smoothing: three raster pixels
NODE = 1e-6                 # degrees: grid on which all the lines are joined
INPUT_TOLERANCE = 0.0005    # degrees (~55 m), official maps before joining
OUTPUT_TOLERANCE = 0.001    # degrees (~110 m), final coverage
WATER = ("W", "Water", "#a6cee3")
ISLAND_REACH = 1.0          # degrees: islands farther than this from any mapped zone stay empty

BELTS = {"T": "Tropical", "PM": "Premontane", "MB": "Lower montane", "M": "Montane", "SA": "Subalpine", "A": "Alpine"}
# formation: name and hue of its colour, from dry to wet
FORMATIONS = {
    "d": ("desert", 48), "md": ("desert scrub", 36), "me": ("thorn woodland", 22), "e": ("thorn steppe", 56),
    "ms": ("dry scrub", 42), "bms": ("very dry forest", 12), "bs": ("dry forest", 66), "bh": ("moist forest", 100),
    "bmh": ("wet forest", 146), "bp": ("rain forest", 178), "p": ("moist paramo", 332), "pmh": ("wet paramo", 318),
    "pp": ("rain paramo", 302), "ts": ("dry tundra", 10), "th": ("moist tundra", 2), "tmh": ("wet tundra", 354),
    "tp": ("rain tundra", 346),
}
LIGHTNESS = {"T": 0.36, "PM": 0.48, "MB": 0.60, "M": 0.72, "SA": 0.62, "A": 0.76}


def legend():
    """{code: (name, colour)} in the order of the Holdridge diagram, warmest and driest first."""
    result = {}
    for code in classic.CODES:
        if code == "N":
            result[code] = ("Nival", "#f4f4f8")
            continue
        formation, belt = code.split("-")
        name, hue = FORMATIONS[formation]
        r, g, b = colorsys.hls_to_rgb(hue / 360, LIGHTNESS[belt], 0.6)
        result[code] = (f"{BELTS[belt]} {name}", "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255)))
    result[WATER[0]] = WATER[1:]
    return result


def parts(geom):
    return [g for g in shapely.get_parts(polygons(shapely.make_valid(geom))) if not g.is_empty]


def official(frame):
    """(code, polygon) of an official map, lightly simplified without breaking shared borders."""
    table = frame[["code"]].copy()
    table["geometry"] = [polygons(shapely.make_valid(g)) for g in frame.geometry]
    simple = shapely.coverage_simplify(table.geometry.values, INPUT_TOLERANCE)
    return [(c, p) for c, g in zip(table.code, simple) for p in parts(g)]


def smoothed(classes, domain, reach, data):
    """(code, polygon) from a class raster: extended `reach` pixels around its domain, then smoothed."""
    valid = domain & (classes != 255)
    distance, (row, col) = distance_transform_edt(~valid, return_indices=True)
    near = distance <= reach
    grown = np.where(near, classes[row, col], 255).astype("uint8")
    grown = sieve(grown, classic.MIN_PATCH_PIXELS, mask=near, connectivity=8)
    pieces = {}
    for geom, value in shapes(grown, mask=near & (grown != 255), transform=data.transform, connectivity=4):
        pieces.setdefault(int(value), []).append(shape(geom))
    codes = sorted(pieces)
    smooth = geoagro_smooth.smooth([shapely.multipolygons(pieces[c]) for c in codes], scale=SMOOTHING_M)
    return [(data.codes[c], shapely.make_valid(g)) for c, g in zip(codes, smooth)]


def zone_maps(folder):
    """{country id: [(code, polygon)]}, each from its own source."""
    colombia = gpd.read_file(folder / "zonas_de_vida/colombia_igac_2016_full.geojson").to_crs(4326)
    colombia["code"] = calibrated.igac_codes(colombia.CODIGO)     # Subtropical counts as Premontane
    panama = gpd.read_file(folder / "geojson/holdrige_zone_life_panama.geojson").to_crs(4326)
    by_name = {classic.name(c).lower(): c for c in classic.CODES}
    panama["code"] = panama.Zona_Vida.str.strip().str.lower().map(by_name)
    for frame in (colombia, panama):
        assert frame.code.isin(classic.CODES).all(), sorted(set(frame.code[~frame.code.isin(classic.CODES)]))
    result = {"colombia": official(colombia), "panama": official(panama)}
    print("official maps read", flush=True)

    data = calibrated.Data(folder)
    zones, _ = calibrated.predict(data.fit(data.official != 255), data.temperature, data.precipitation)
    result["ecuador"] = [(c, p) for c, g in smoothed(zones, data.country == calibrated.ECUADOR, 12, data)
                         for p in parts(g)]
    print("Ecuador smoothed", flush=True)

    formation = peru_method.senamhi(data, folder)
    belts = peru_method.classify(data, formation)
    senamhi = gpd.read_file(f"zip://{(folder / 'zonas_de_vida/peru_senamhi_2017.zip').resolve()}",
                            encoding="utf-8").to_crs(4326)
    result["peru"] = []
    for number, name in enumerate(peru_method.FORMATIONS):
        lines = senamhi.geometry[senamhi.Zona_Vida.str.strip() == name]
        if lines.empty or not (formation == number).any():
            continue
        limit = shapely.union_all(shapely.make_valid(lines.values))     # the official lines
        for code, geom in smoothed(belts, formation == number, 6, data):
            result["peru"] += [(code, p) for p in parts(shapely.intersection(geom, limit))]
    print("Peru built", flush=True)
    return result


def lakes(folder, panama_zones):
    """Water bodies: Natural Earth lakes plus the large holes of the Panama map (its reservoirs)."""
    if not LAKES.exists():
        LAKES.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(LAKES_URL, LAKES)
    world = gpd.read_file(LAKES)
    water = [p for g in world[world.intersects(shapely.box(-83, -19, -66, 14))].geometry for p in parts(g)]
    mapped = shapely.union_all([p for _, p in panama_zones])
    for body in shapely.get_parts(mapped):
        water += [shapely.Polygon(r) for r in body.interiors if km2(shapely.Polygon(r)) > 10]
    return water


def frontiers(water):
    """(country id, department, polygon), with the slivers between departments and countries closed."""
    result = [(k, n, p) for k, v in departments().items() for n, g in v.items() for p in parts(g)]
    # the departments leave Lake Titicaca out: Peru's share of it goes to Puno
    lake = max(water, key=km2)
    share = shapely.difference(shapely.intersection(lake, boundaries()["peru"]),
                               shapely.union_all([p for k, _, p in result if k == "peru"]))
    result += [("peru", "Puno", p) for p in parts(share) if km2(p) > 1]
    land = shapely.union_all([p for *_, p in result])
    for body in shapely.get_parts(land):
        for ring in body.interiors:
            hole = shapely.Polygon(ring)
            if km2(hole) < 50:
                k, n, _ = min(result, key=lambda r: r[2].distance(hole))
                result.append((k, n, hole))
    return result


def locate(points, geoms):
    """Index of the first geometry that holds each point; -1 where there is none."""
    found = np.full(len(points), -1)
    point, geom = shapely.STRtree(geoms).query(points, predicate="within")
    order = np.argsort(-geom, kind="stable")
    found[point[order]] = geom[order]
    return found


def assemble(maps, water, borders):
    """One coverage: {(country id, department, code): polygon}."""
    everything = [p for *_, p in borders] + water + [p for v in maps.values() for _, p in v]
    lines = shapely.union_all(shapely.boundary(np.array(everything)), grid_size=NODE)
    faces = np.array(shapely.get_parts(shapely.polygonize(shapely.get_parts(lines))))
    points = shapely.point_on_surface(faces)
    where = locate(points, [p for *_, p in borders])
    faces, points, where = faces[where >= 0], points[where >= 0], where[where >= 0]
    print(f"{len(faces):,} faces", flush=True)
    country = np.array([borders[i][0] for i in where])
    code = np.full(len(faces), None, dtype=object)
    for k, pieces in maps.items():
        here = np.flatnonzero(country == k)
        hit = locate(points[here], [p for _, p in pieces])
        code[here[hit >= 0]] = [pieces[i][0] for i in hit[hit >= 0]]
    code[locate(points, water) >= 0] = WATER[0]

    # faces that no map covers take the zone of the neighbour they share the longest border with
    gaps = np.flatnonzero(code == None)     # noqa: E711 (element-wise)
    area = shapely.area(faces[gaps]) * 111.32 ** 2
    print(f"not covered by the sources: {len(gaps):,} faces, {area.sum():,.0f} km2 (largest {area.max():,.0f})")
    tree = shapely.STRtree(faces)
    pairs = tree.query(faces[gaps], predicate="intersects")
    neighbours = {}
    for i, j in zip(gaps[pairs[0]], pairs[1]):
        if i != j and country[i] == country[j]:
            neighbours.setdefault(i, []).append(j)
    border = shapely.boundary(faces)
    pending = set(gaps)
    while pending:
        done = {}
        for i in pending:
            options = [j for j in neighbours.get(i, []) if code[j] not in (None, WATER[0])]
            if options:
                shared = shapely.length(shapely.intersection(border[i], border[options]))
                if shared.max() > 0:
                    done[i] = code[options[int(shared.argmax())]]
        if not done:
            break
        for i, value in done.items():
            code[i] = value
        pending -= set(done)
    for i in pending:       # islands: the closest zone of the same country
        options = np.flatnonzero((country == country[i]) & (code != None) & (code != WATER[0]))  # noqa: E711
        distance = shapely.distance(faces[i], faces[options])
        if distance.min() < ISLAND_REACH:
            code[i] = code[options[distance.argmin()]]

    groups = {}
    for face, w, value in zip(faces, where, code):
        if value is None:       # far islands (Galápagos): no map and no neighbour
            continue
        groups.setdefault((borders[w][0], borders[w][1], value), []).append(face)
    return {key: shapely.coverage_union_all(v) for key, v in groups.items()}


def check(geoms, label):
    """Fails if the zones overlap or leave holes inside the frontiers."""
    union = shapely.union_all(geoms)
    overlap = sum(km2(g) for g in geoms) - km2(union)
    holes = sum(km2(shapely.Polygon(r)) for p in shapely.get_parts(union) for r in p.interiors
                if km2(shapely.Polygon(r)) < 50)    # larger ones are foreign land or lakes
    print(f"{label}: overlap {overlap:,.2f} km2, holes {holes:,.2f} km2")
    assert overlap < 5 and holes < 5, f"{label}: the zones do not fit together"


def main(folder):
    maps = zone_maps(folder)
    water = lakes(folder, maps["panama"])
    borders = frontiers(water)
    groups = assemble(maps, water, borders)
    keys = sorted(groups)
    simple = shapely.coverage_simplify([groups[k] for k in keys], OUTPUT_TOLERANCE)
    zones = legend()
    order = list(zones)
    features = []
    for (country, department, code), geom in zip(keys, simple):
        geom = polygons(shapely.make_valid(shapely.set_precision(geom, 1e-6)))
        if geom.is_empty:
            continue
        name, color = zones[code]
        features.append(({"code": code, "zone": name, "country": COUNTRIES[country][1], "department": department,
                          "color": color, "order": order.index(code), "area_km2": round(km2(geom), 1)}, geom))
    check([g for _, g in features], "coverage")
    OUTPUT.write_text(json.dumps({"type": "FeatureCollection",
                                  "features": [{"type": "Feature", "properties": p, "geometry": mapping(g)}
                                               for p, g in features]},
                                 ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{OUTPUT.name}: {len(features)} features, {OUTPUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
