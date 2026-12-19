# Ecological_delimitation_of_the_Chocó_region
We present a new ecological delimitation of the Chocó region using Holdridge's life zone approach and an altitudinal threshold. All data were extracted from Google Earth Engine. This newly defined area includes a continuous wet unit spanning southern Panama, the Colombian Pacific, the humid system of the Magdalena River in northern Colombia, and the northern Pacific region of Ecuador. Additionally, we present a delimitation that encompasses the current standing forest and the continuous forest surrounding the wet unit.

## Geoviewer

Web application to explore and download the layers, for the whole area or by country.
Written in Rust with [Leptos](https://leptos.dev) (WebAssembly) and Leaflet; it is deployed as static files.

```bash
docker compose up -d --build     # http://localhost:8080
docker compose down
```

Development without Docker (requires Rust, the `wasm32-unknown-unknown` target and [Trunk](https://trunkrs.dev)):

```bash
trunk serve                      # http://127.0.0.1:8080
cargo test
```

### Data

| Folder | Contents |
|---|---|
| `data/geojson/` | Original layers (never modified) |
| `public/data/downloads/` | Whole area and per country, full resolution |
| `public/data/map/` | Simplified copies (~110 m) used to draw the map |

The last two are generated with `pip install -r scripts/requirements.txt && python scripts/prepare_data.py`.

- Country boundaries: Natural Earth 1:10m (public domain). Coast falling outside those borders is assigned to the nearest country, so the countries add up to the whole area.
- The two transition zones have no names in the original file; they were identified as Ecuador and Panama by their location.

### Delimitation criteria

Mean annual temperature ≥ 24 °C, mean annual precipitation ≥ 2000 mm, potential evapotranspiration ≥ 70 cm per year, elevation ≤ 1000 m, and continuity with the Colombian Chocó.

# Cite 
Bocanegra-González, K.T., Cuevas-González, J.P, Dexter, G.K. and Pennington, R.T.  (2024). The genus Inga in the Chocó region.  (1st ed.). Sello Editorial Universidad del Tolima. https://repository.ut.edu.co/handle/001/3862

| ![Image 1](data/images/Chap_1_Fig_5.jpeg) | ![Image 2](data/images/Chap_1_Fig_6.jpeg) |
|:-----------------------------:|:-----------------------------:|
