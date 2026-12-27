# Ecological delimitation of the Chocó region

[![Book](https://img.shields.io/badge/Book-The_genus_Inga_in_the_Choc%C3%B3_region-1b7837)](https://repository.ut.edu.co/handle/001/3862)
[![ISBN](https://img.shields.io/badge/ISBN-978--958--509--002--6-blue)](https://repository.ut.edu.co/handle/001/3862)
[![License](https://img.shields.io/badge/License-BSD_3--Clause-lightgrey)](LICENSE)

| ![Figure 5 of chapter 1](data/images/Chap_1_Fig_5.jpeg) | ![Figure 6 of chapter 1](data/images/Chap_1_Fig_6.jpeg) |
|:-----------------------------:|:-----------------------------:|
| **Figure 5 of chapter 1.** The Chocó region (green) in Panama, Colombia and Ecuador. Grey shades show land above 1,000 m. | **Figure 6 of chapter 1.** Forest still standing in the region (dark green) and the continuous transitional forest next to it (light green). |

We present a new ecological delimitation of the Chocó region using Holdridge's life zone approach and an altitudinal threshold. All data were extracted from Google Earth Engine. This newly defined area includes a continuous wet unit spanning southern Panama, the Colombian Pacific, the humid system of the Magdalena River in northern Colombia, and the northern Pacific region of Ecuador. Additionally, we present a delimitation that encompasses the current standing forest and the continuous forest surrounding the wet unit.

<p align="center">This repository includes a <b>geoviewer</b>: a web page where you can see the layers on a map and download them.</p>

<p align="center">
  <a href="https://legut00.github.io/Ecological_delimitation_of_the_Choco_region/">
    <img src="data/images/open_geoviewer.svg" alt="Open the geoviewer" width="700">
  </a>
</p>

<p align="center"><b>Nothing to install:</b> click the green button and it opens in your web browser.</p>

**Contents:** [The layers](#the-layers) · [Install it](#install-it) · [Use it](#use-it) · [Problems](#if-something-does-not-work) · [For developers](#for-developers) · [What the geoviewer looks like](#what-the-geoviewer-looks-like) · [How the selection works](#how-the-selection-works) · [Cite](#cite)

## The layers

| Layer | What it is | Countries |
|---|---|---|
| Chocó ecological region | Wet forest unit delimited in the book (chapter 1) | Colombia, Ecuador, Panama |
| Transition zones | Transitional forests outside the wet unit | Ecuador, Panama |
| Holdridge life zones | The land around the Chocó region, with one legend for all countries, listed below | Colombia, Ecuador, Panama, Peru |

### Connect from QGIS

You can load the layers straight from GitHub, without downloading this project:

1. In QGIS, open **Layer → Add Layer → Add Vector Layer**.
2. Under **Source type**, choose **Protocol: HTTP(S)**.
3. Paste one of these links in **URI** and click **Add**.

**Chocó ecological region**

```text
https://raw.githubusercontent.com/KellyTBG/Ecological_delimitation_of_the_Choco_region/main/public/data/downloads/choco_region_full.geojson
```

**Transition zones**

```text
https://raw.githubusercontent.com/KellyTBG/Ecological_delimitation_of_the_Choco_region/main/public/data/downloads/choco_transition_full.geojson
```

**Holdridge life zones, one link per country**

```text
https://raw.githubusercontent.com/legut00/Ecological_delimitation_of_the_Choco_region/main/public/data/downloads/choco_life_zones_colombia.geojson
https://raw.githubusercontent.com/legut00/Ecological_delimitation_of_the_Choco_region/main/public/data/downloads/choco_life_zones_ecuador.geojson
https://raw.githubusercontent.com/legut00/Ecological_delimitation_of_the_Choco_region/main/public/data/downloads/choco_life_zones_panama.geojson
https://raw.githubusercontent.com/legut00/Ecological_delimitation_of_the_Choco_region/main/public/data/downloads/choco_life_zones_peru.geojson
```

In the attribute table of the life zone layers, the `zone` column holds the name of each life zone and the `department` column the department or province.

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
- Life zones: [IGAC](https://www.igac.gov.co) 2016 (Colombia), [MiAmbiente](https://geoportal.miambiente.gob.pa) (Panama), [SENAMHI](https://www.senamhi.gob.pe) 2017 (Peru) and WorldClim climate. Borders that come from rasters are smoothed with [geoagro-smooth](https://github.com/GeoagrobyTEK/geoagro-smooth).
- Lakes (shown as *Water*): Natural Earth, and the reservoirs of the Panama map. The Galápagos have no life zones.
- Country boundaries: Natural Earth 1:10m (public domain). Coast falling outside those borders is assigned to the nearest country, so the countries add up to the whole area.
- Departments and provinces: [geoBoundaries](https://www.geoboundaries.org) (gbOpen). Colombia: IGAC, CC BY 4.0. Panama: OpenStreetMap contributors, ODbL. Ecuador: CC0. Peru: public domain.
- The two transition zones have no names in the original file; they were identified as Ecuador and Panama by their location. In the geoviewer and its downloads they are extended over the narrow strips that separated them from the Chocó region (Ecuador 17,810 km², Panama 12,182 km²).

## Install it

**You only need this to run the geoviewer on your own computer.** To just use it, [open it online](https://legut00.github.io/Ecological_delimitation_of_the_Choco_region/).

You do not need to know how to program. You install one free program, Docker, and type one command. Before you start, make sure you have an internet connection and at least 5 GB of free disk space.

### Step 1. Install Docker

- **Windows or Mac:** download [Docker Desktop](https://www.docker.com/products/docker-desktop/), install it and **open it**. It may ask you to restart the computer. Wait until it says it is running.
- **Linux:** install [Docker Engine](https://docs.docker.com/engine/install/) (it includes `docker compose`).

### Step 2. Download this project

On this page, press the green **Code** button and then **Download ZIP**. Unzip the file (on Windows: right click → *Extract all*).

If you use Git, you can do this instead:

```bash
git clone https://github.com/KellyTBG/Ecological_delimitation_of_the_Choco_region.git
```

### Step 3. Open a terminal inside the project folder

Open the folder that contains the file `compose.yaml`.

- **Windows 11:** right click on an empty space of the folder → *Open in Terminal*.
- **Windows 10:** hold `Shift`, right click on an empty space of the folder → *Open PowerShell window here*.
- **Mac:** open the *Terminal* application, type `cd ` (with a space), drag the folder onto the window and press Enter.
- **Linux:** right click on an empty space of the folder → *Open in Terminal*.

### Step 4. Start the geoviewer

Copy this line, paste it in the terminal and press Enter:

```bash
docker compose up -d --build
```

The first time takes several minutes and needs an internet connection. It is ready when the terminal lets you type again, shows no error and the last lines end with `Started` or `Running`.

### Step 5. Open it

Type this address in your web browser: **<http://localhost:8080>**

### Stop it or start it again

Run these in the same folder:

```bash
docker compose down     # stop
docker compose up -d    # start again
```

## Use it

| You want to… | Do this (left panel) |
|---|---|
| Choose countries | Under **Countries**, press one or several. *Whole region* goes back to everything. |
| Hide or show the delimitation | Tick or untick the boxes under **Delimitation**. |
| See life zones | Open **Choose life zones** and tick the ones you want, or press *Show all*. |
| See only some departments (provinces in Ecuador and Panama) | Choose a country, open **Whole countries** under **Departments and provinces** and tick them. |
| Know what is at a point | Click on the map: it names the delimitation and the life zone there. |
| Change the background map | Press *Satellite* or *Streets*. |
| Zoom | Use the mouse wheel or the **+** and **−** buttons. Once you have moved the map, it stays where you left it; press **⤢** to frame the selection again. |
| Download data | Go to **Download**. The files follow what you have chosen. |

Peru has no delimitation layers, so choosing only Peru shows its life zones.

### Open the downloaded files

The files are **GeoJSON** (coordinates in WGS 84). In [QGIS](https://qgis.org) (free), drag the file onto the window. You can also drop it on <https://geojson.io>.

## If something does not work

| What you see | What to do |
|---|---|
| `docker: command not found`, or `docker` is not recognized | Docker is not installed. Go back to step 1, then close and open the terminal. |
| `Cannot connect to the Docker daemon` or a similar message | Docker is not running. Open Docker Desktop and wait. |
| `permission denied` while connecting to Docker (Linux) | Your user is not allowed to use Docker yet. Put `sudo ` before the command, or run `sudo usermod -aG docker $USER` once, then log out and back in. |
| `no configuration file provided` | The terminal is in the wrong folder. It must be the one with `compose.yaml`. |
| `port is already allocated` | Another program uses port 8080. In `compose.yaml` change `8080:80` to `8081:80`, run step 4 again and open <http://localhost:8081>. |
| The page looks old after an update | Reload with `Ctrl` + `Shift` + `R` (Mac: `Cmd` + `Shift` + `R`). |
| The background map is blank | The background comes from the internet. Check your connection. |

## For developers

Written in Rust with [Leptos](https://leptos.dev) (WebAssembly) and Leaflet; it is deployed as static files. The container listens on the local machine only: on a server, put an HTTPS proxy in front.

Development without Docker requires Rust, the `wasm32-unknown-unknown` target and [Trunk](https://trunkrs.dev):

```bash
trunk serve      # http://127.0.0.1:8080
cargo test
```

| Folder | Contents |
|---|---|
| `data/geojson/` | Source layers (the original ones are never modified) |
| `scripts/` | Scripts that build the life zones and prepare the data |
| `public/data/downloads/` | Whole area and per country, for download |
| `public/data/map/` | Simplified copies used to draw the map |

To regenerate the data:

```bash
pip install -r scripts/requirements.txt
python scripts/build_life_zones_map.py <data folder with the rasters and official maps>   # only if they change
python scripts/prepare_data.py
```

## What the geoviewer looks like

This repository includes a **geoviewer**, an interactive map that opens in your web browser, just like any web page. You do not need to know anything about maps or programming to explore it. Each *layer* is a coloured shape drawn on top of the map, like a transparent sheet that you can switch on or off. You can zoom in from the whole region down to a particular place, and choose a satellite image or a street map as the background. Click on a coloured area to read what it is and its size. You can choose one or several countries (Colombia, Ecuador, Panama, Peru), pick the life zones you care about and narrow them to some departments or provinces. Everything you see can be downloaded as GeoJSON files, ready for mapping programs such as QGIS. It helps students, researchers, teachers and planners see where each environment is, without learning specialised mapping software or processing any data. You can [open it online](https://legut00.github.io/Ecological_delimitation_of_the_Choco_region/) or run it on your own computer with Docker (the steps are above); either way it needs an internet connection to draw the background map. Keep in mind its limits: the maps describe climate zones at a regional scale, not the vegetation that stands there today, so they do not replace field work.

**Chocó ecological region** (purple) and its transition zones (blue), as you see them when you open the geoviewer. Shown here with the *Streets* background.

![Chocó ecological region and transition zones](data/images/geoviewer_start.jpg)

**Holdridge life zones**, all switched on with *Show all*. The Chocó region stays on top.

![Map with all the life zones](data/images/geoviewer_life_zones.jpg)

## How the selection works

The panel on the left of the geoviewer is used from top to bottom: first **where**, then **what**, and finally **download**.

### 1. Countries: choose where

<p align="center"><img src="data/images/panel_area.png" alt="Country buttons with Colombia and Ecuador selected" width="340"></p>

Press one or several countries; press one again to remove it. **Whole region** brings everything back.

### 2. Holdridge life zones: choose what

<p align="center"><img src="data/images/panel_life_zones.png" alt="Drop-down list of life zones" width="340"></p>

The list shows the life zones that occur in the chosen countries. Tick the ones you want, or use **Show all** and **Hide all**.

### 3. Departments and provinces: narrow it down

<p align="center"><img src="data/images/panel_departments.png" alt="Departments list with Antioquia and Chocó ticked" width="340"></p>

This list appears after you choose a country. Tick one or more to see the life zones **only there**. A chosen country with nothing ticked is shown whole. **Clear** unticks everything.

### 4. Download (GeoJSON, WGS 84): take the data with you

<p align="center"><img src="data/images/panel_download.png" alt="Download buttons for two countries" width="340"></p>

GeoJSON is a common file format for maps, and WGS 84 is the coordinate system used by GPS.

| Button | What you get |
|---|---|
| **Chocó ecological region** and **Transition zones** | That delimitation layer, for the countries chosen |
| **Holdridge life zones** | The life zones of the countries, departments and zones chosen (everything in those countries if no zone is ticked) |

## Cite

Bocanegra-González, K.T., Cuevas-González, J.P., Dexter, K.G. and Pennington, R.T. (2024). *The genus Inga in the Chocó region* (1st ed.). Sello Editorial Universidad del Tolima. ISBN 978-958-509-002-6 (e-book 978-958-509-003-3). <https://repository.ut.edu.co/handle/001/3862>
