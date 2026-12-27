# Ecological delimitation of the Chocó region

[![Book](https://img.shields.io/badge/Book-The_genus_Inga_in_the_Choc%C3%B3_region-1b7837)](https://repository.ut.edu.co/handle/001/3862)
[![ISBN](https://img.shields.io/badge/ISBN-978--958--509--002--6-blue)](https://repository.ut.edu.co/handle/001/3862)
[![License](https://img.shields.io/badge/License-BSD_3--Clause-lightgrey)](LICENSE)

| ![Figure 5 of chapter 1](data/images/Chap_1_Fig_5.jpeg) | ![Figure 6 of chapter 1](data/images/Chap_1_Fig_6.jpeg) |
|:-----------------------------:|:-----------------------------:|
| **Figure 5 of chapter 1.** The Chocó region (green) in Panama, Colombia and Ecuador. Grey shades show land above 1,000 m. | **Figure 6 of chapter 1.** Forest still standing in the region (dark green) and the continuous transitional forest next to it (light green). |

We present a new ecological delimitation of the Chocó region using Holdridge's life zone approach and an altitudinal threshold. All data were extracted from Google Earth Engine. This newly defined area includes a continuous wet unit spanning southern Panama, the Colombian Pacific, the humid system of the Magdalena River in northern Colombia, and the northern Pacific region of Ecuador. Additionally, we present a delimitation that encompasses the current standing forest and the continuous forest surrounding the wet unit.

**Contents:** [The layers](#the-layers) · [Download](#download) · [Delimitation criteria](#delimitation-criteria) · [Holdridge life zones](#holdridge-life-zones) · [Data sources](#data-sources) · [Cite](#cite)

## The layers

| Layer | What it is | Countries |
|---|---|---|
| Chocó ecological region | Wet forest unit delimited in the book (chapter 1) | Colombia, Ecuador, Panama |
| Transition zones | Transitional forests outside the wet unit | Ecuador, Panama |
| Holdridge life zones | The land around the Chocó region, with one legend for all countries, listed below | Colombia, Ecuador, Panama, Peru |

## Download

The files are in the [`layers`](layers) folder, in **GeoJSON** format (coordinates in WGS 84). Click a name, then the **Download raw file** button.

| Layer | Files |
|---|---|
| Chocó ecological region | [All](layers/choco_region_full.geojson) · [Colombia](layers/choco_region_colombia.geojson) · [Ecuador](layers/choco_region_ecuador.geojson) · [Panama](layers/choco_region_panama.geojson) |
| Transition zones | [All](layers/choco_transition_full.geojson) · [Ecuador](layers/choco_transition_ecuador.geojson) · [Panama](layers/choco_transition_panama.geojson) |
| Holdridge life zones | [All](layers/choco_life_zones_full.geojson) · [Colombia](layers/choco_life_zones_colombia.geojson) · [Ecuador](layers/choco_life_zones_ecuador.geojson) · [Panama](layers/choco_life_zones_panama.geojson) · [Peru](layers/choco_life_zones_peru.geojson) |

The layers as delimited in the book are in [`data/geojson`](data/geojson), and the forest raster in [`data/tif`](data/tif).

To open a file, drag it onto [QGIS](https://qgis.org) (free) or <https://geojson.io>.

### Connect from QGIS

You can also load the layers straight from GitHub, without downloading them:

1. In QGIS, open **Layer → Add Layer → Add Vector Layer**.
2. Under **Source type**, choose **Protocol: HTTP(S)**.
3. Paste one of these links in **URI** and click **Add**.

```text
https://raw.githubusercontent.com/KellyTBG/Ecological_delimitation_of_the_Choco_region/main/layers/choco_region_full.geojson
https://raw.githubusercontent.com/KellyTBG/Ecological_delimitation_of_the_Choco_region/main/layers/choco_transition_full.geojson
https://raw.githubusercontent.com/KellyTBG/Ecological_delimitation_of_the_Choco_region/main/layers/choco_life_zones_full.geojson
```

For one country only, replace `full` with `colombia`, `ecuador`, `panama` or `peru`. In the life zone layers, the `zone` column holds the name of each life zone and the `department` column the department or province.

### Delimitation criteria

![Delimitation criteria, all four required: mean annual temperature ≥ 24 °C, mean annual precipitation ≥ 2000 mm, potential evapotranspiration ≥ 700 mm per year, and elevation ≤ 1000 m.](data/images/delimitation_criteria.svg)

### Holdridge life zones

Biotemperature and precipitation are the ranges of the [Holdridge life zone system](https://en.wikipedia.org/wiki/Holdridge_life_zones). Each zone is a hexagon of its diagram, so these are guide values: near the edges, neighbouring zones overlap. Premontane and lower montane share a temperature row and are split at about 18 °C (frost line).

Potential evapotranspiration and elevation are **not** ranges of the system: they are the minimum and maximum found inside the areas mapped as each zone, in the Global-ET0 and SRTM rasters. The extremes can come from very few pixels. Elevations below sea level are shown as 0. For comparison, the Chocó region was delimited with a potential evapotranspiration of at least 700 mm per year.

| Life zone | Biotemperature (°C) | Precipitation (mm/yr) | Potential evapotranspiration (mm/yr) | Elevation (m) |
|---|---|---|---|---|
| Tropical desert | > 24 | < 125 | 1,457 – 1,708 | 14 – 169 |
| Tropical desert scrub | > 24 | 125 – 250 | 1,239 – 1,737 | 1 – 449 |
| Tropical thorn woodland | > 24 | 250 – 500 | 1,239 – 1,697 | 0 – 667 |
| Tropical very dry forest | > 24 | 500 – 1,000 | 1,129 – 2,114 | 0 – 1,827 |
| Tropical dry forest | > 24 | 1,000 – 2,000 | 1,083 – 2,209 | 0 – 2,493 |
| Tropical moist forest | > 24 | 2,000 – 4,000 | 1,025 – 2,111 | 0 – 2,463 |
| Tropical wet forest | > 24 | 4,000 – 8,000 | 1,005 – 1,754 | 0 – 2,644 |
| Tropical rain forest | > 24 | ≥ 8,000 | 1,073 – 1,584 | 1 – 1,846 |
| Premontane desert | 18 – 24 | < 125 | 883 – 2,187 | 0 – 2,162 |
| Premontane desert scrub | 18 – 24 | 125 – 250 | 1,246 – 2,584 | 0 – 2,305 |
| Premontane thorn woodland | 18 – 24 | 250 – 500 | 1,224 – 2,475 | 0 – 3,708 |
| Premontane dry forest | 18 – 24 | 500 – 1,000 | 986 – 2,406 | 0 – 3,507 |
| Premontane moist forest | 18 – 24 | 1,000 – 2,000 | 986 – 1,955 | 1 – 3,837 |
| Premontane wet forest | 18 – 24 | 2,000 – 4,000 | 820 – 1,881 | 0 – 4,088 |
| Premontane rain forest | 18 – 24 | ≥ 4,000 | 928 – 1,722 | 0 – 3,747 |
| Lower montane desert | 12 – 18 | < 125 | 1,049 – 2,154 | 110 – 3,976 |
| Lower montane desert scrub | 12 – 18 | 125 – 250 | 1,031 – 2,020 | 668 – 3,760 |
| Lower montane thorn steppe | 12 – 18 | 250 – 500 | 1,030 – 1,912 | 1,079 – 4,031 |
| Lower montane dry forest | 12 – 18 | 500 – 1,000 | 751 – 1,700 | 1,173 – 4,917 |
| Lower montane moist forest | 12 – 18 | 1,000 – 2,000 | 890 – 1,538 | 1,385 – 3,723 |
| Lower montane wet forest | 12 – 18 | 2,000 – 4,000 | 712 – 1,627 | 453 – 4,204 |
| Lower montane rain forest | 12 – 18 | ≥ 4,000 | 890 – 1,637 | 175 – 4,956 |
| Montane desert | 6 – 12 | < 125 | 980 – 1,939 | 2,268 – 4,312 |
| Montane desert scrub | 6 – 12 | 125 – 250 | 878 – 1,935 | 1,847 – 4,731 |
| Montane thorn steppe | 6 – 12 | 250 – 500 | 796 – 1,828 | 2,006 – 5,375 |
| Montane moist forest | 6 – 12 | 500 – 1,000 | 725 – 1,375 | 2,269 – 4,632 |
| Montane wet forest | 6 – 12 | 1,000 – 2,000 | 711 – 1,528 | 906 – 5,400 |
| Montane rain forest | 6 – 12 | ≥ 2,000 | 783 – 1,498 | 315 – 5,287 |
| Subalpine desert | 3 – 6 | < 125 | 927 – 1,694 | 3,573 – 5,091 |
| Subalpine dry scrub | 3 – 6 | 125 – 250 | 832 – 1,702 | 3,380 – 5,136 |
| Subalpine moist paramo | 3 – 6 | 250 – 500 | 744 – 1,718 | 190 – 5,212 |
| Subalpine wet paramo | 3 – 6 | 500 – 1,000 | 706 – 1,620 | 2,111 – 5,519 |
| Subalpine rain paramo | 3 – 6 | ≥ 1,000 | 724 – 1,490 | 1,501 – 5,243 |
| Alpine dry tundra | 1.5 – 3 | < 125 | 1,286 – 1,687 | 3,512 – 5,110 |
| Alpine moist tundra | 1.5 – 3 | 125 – 250 | 1,587 – 1,663 | 3,628 – 3,856 |
| Alpine wet tundra | 1.5 – 3 | 250 – 500 | 1,252 – 1,644 | 3,686 – 5,196 |
| Alpine rain tundra | 1.5 – 3 | ≥ 500 | 721 – 1,517 | 3,736 – 5,733 |
| Nival | < 1.5 | — | 738 – 1,452 | 3,152 – 6,662 |

### Data sources

- Climate: WorldClim version 1 (temperature, precipitation) and Global-ET0 version 3 (potential evapotranspiration).
- Elevation: SRTM, 90 m. Pixel size of the climate and elevation rasters: about 460 m.
- Life zones: [IGAC](https://www.igac.gov.co) 2016 (Colombia), [MiAmbiente](https://geoportal.miambiente.gob.pa) (Panama), [SENAMHI](https://www.senamhi.gob.pe) 2017 (Peru) and WorldClim climate. Borders that come from rasters are smoothed.
- Lakes (shown as *Water*): Natural Earth, and the reservoirs of the Panama map. The Galápagos have no life zones.
- Country boundaries: Natural Earth 1:10m (public domain). Coast falling outside those borders is assigned to the nearest country, so the countries add up to the whole area.
- Departments and provinces: [geoBoundaries](https://www.geoboundaries.org) (gbOpen). Colombia: IGAC, CC BY 4.0. Panama: OpenStreetMap contributors, ODbL. Ecuador: CC0. Peru: public domain.
- The two transition zones have no names in the original file; they were identified as Ecuador and Panama by their location. In the files of the `layers` folder they are extended over the narrow strips that separated them from the Chocó region (Ecuador 17,810 km², Panama 12,182 km²).

## Cite

Bocanegra-González, K.T., Cuevas-González, J.P., Dexter, K.G. and Pennington, R.T. (2024). *The genus Inga in the Chocó region* (1st ed.). Sello Editorial Universidad del Tolima. ISBN 978-958-509-002-6 (e-book 978-958-509-003-3). <https://repository.ut.edu.co/handle/001/3862>
