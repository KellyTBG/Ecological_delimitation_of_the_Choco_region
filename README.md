# Ecological delimitation of the Chocó region

[![Book](https://img.shields.io/badge/Book-The_genus_Inga_in_the_Choc%C3%B3_region-1b7837)](https://repository.ut.edu.co/handle/001/3862)
[![ISBN](https://img.shields.io/badge/ISBN-978--958--509--002--6-blue)](https://repository.ut.edu.co/handle/001/3862)
[![License](https://img.shields.io/badge/License-BSD_3--Clause-lightgrey)](LICENSE)

| ![Figure 5 of chapter 1](data/images/Chap_1_Fig_5.jpeg) | ![Figure 6 of chapter 1](data/images/Chap_1_Fig_6.jpeg) |
|:-----------------------------:|:-----------------------------:|

We present a new ecological delimitation of the Chocó region using Holdridge's life zone approach and an altitudinal threshold. All data were extracted from Google Earth Engine. This newly defined area includes a continuous wet unit spanning southern Panama, the Colombian Pacific, the humid system of the Magdalena River in northern Colombia, and the northern Pacific region of Ecuador. Additionally, we present a delimitation that encompasses the current standing forest and the continuous forest surrounding the wet unit.

This repository includes a **geoviewer**: a web page that runs on your computer, where you can see the layers on a map and download them.

**Contents:** [What the geoviewer looks like](#what-the-geoviewer-looks-like) · [Install it](#install-it) · [Use it](#use-it) · [The layers](#the-layers) · [Problems](#if-something-does-not-work) · [For developers](#for-developers) · [Cite](#cite)

## What the geoviewer looks like

**When you open it** you see the Chocó ecological region (purple) and the transition zones (blue). Shown here with the *Streets* background.

![The geoviewer when it opens](data/images/geoviewer_start.jpg)

**Bioclimatic units** can be switched on; click any coloured area to read its details.

![Bioclimatic units and the information window](data/images/geoviewer_units.jpg)

**Downloads** follow the country you choose.

![Download buttons for Colombia](data/images/geoviewer_download.jpg)

## Install it

You do not need to know how to program. You install one free program, Docker, and type one command.

### Step 1. Install Docker

- **Windows or Mac:** download [Docker Desktop](https://www.docker.com/products/docker-desktop/), install it and **open it**. Wait until it says it is running.
- **Linux:** install [Docker Engine](https://docs.docker.com/engine/install/) (it includes `docker compose`).

### Step 2. Download this project

On this page, press the green **Code** button and then **Download ZIP**. Unzip the file (on Windows: right click → *Extract all*).

If you use Git, you can do this instead:

```bash
git clone https://github.com/KellyTBG/Ecological_delimitation_of_the_Choco_region.git
```

### Step 3. Open a terminal inside the project folder

Open the folder that contains the file `compose.yaml`.

- **Windows:** right click on an empty space of the folder → *Open in Terminal*.
- **Mac:** open the *Terminal* application, type `cd ` (with a space), drag the folder onto the window and press Enter.
- **Linux:** right click on an empty space of the folder → *Open in Terminal*.

### Step 4. Start the geoviewer

Copy this line, paste it in the terminal and press Enter:

```bash
docker compose up -d --build
```

The first time takes several minutes and needs an internet connection. It is ready when the terminal lets you type again and shows no error.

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
| See one country only | Under **Area**, press *Colombia*, *Ecuador*, *Panama* or *Peru*. *Whole region* goes back to everything. |
| See only some departments (provinces in Ecuador and Panama) | Choose a country, then tick them under **Departments** / **Provinces**. **Clear** shows the whole country again. |
| Download only those | Tick the units and departments you want, then press **What is on the map** under **Download**. |
| Hide or show the delimitation | Tick or untick the boxes under **Delimitation**. |
| Change the background map | Press *Satellite* or *Streets*. |
| See the vegetation units | Under **Bioclimatic units and associated vegetation types**, tick the ones you want, or press *Show all*. |
| Make that list smaller | Click its title. Click again to open it. |
| Know what an area is | Click on it in the map. |
| Zoom | Use the mouse wheel or the **+** and **−** buttons. |
| Download data | Go to **Download**. Choose the area first: the files change with it. For a single unit, open *One unit at a time*. |

Peru has no delimitation layers, so pressing *Peru* shows the bioclimatic units.

### Open the downloaded files

The files are **GeoJSON** (coordinates in WGS 84). In [QGIS](https://qgis.org) (free), drag the file onto the window. You can also drop it on <https://geojson.io>.

## The layers

| Layer | What it is | Countries |
|---|---|---|
| Chocó ecological region | Wet forest unit delimited in the book (chapter 1) | Colombia, Ecuador, Panama |
| Transition zones | Transitional forests outside the wet unit | Ecuador, Panama |
| Bioclimatic units | Six classes of climate and elevation, listed below | Colombia, Ecuador, Panama, Peru |

### Delimitation criteria

Mean annual temperature ≥ 24 °C, mean annual precipitation ≥ 2000 mm, potential evapotranspiration ≥ 70 cm per year, elevation ≤ 1000 m, and continuity with the Colombian Chocó.

### Bioclimatic units and associated vegetation types

Each pixel is classified by three of those thresholds (temperature, precipitation, elevation); practically all of them meet the evapotranspiration one. **The vegetation names are an interpretation of each combination, not observed land cover.**

The table shows the range of each variable inside every unit, from the 5th to the 95th percentile of its pixels, so it leaves out the most extreme values.

| Unit | Elevation (m) | Temperature (°C) | Precipitation (mm/yr) | Potential evapotranspiration (mm/yr) |
|---|---|---|---|---|
| Lowland tropical humid forest | 64–440 | 25–28 | 2,101–3,984 | 1,163–1,652 |
| Tropical dry forest and savannas | 10–615 | 24–28 | 373–1,964 | 1,191–2,040 |
| Foothill humid forest | 452–979 | 22–24 | 2,100–5,027 | 1,052–1,560 |
| Montane humid forest and cloud forest | 1,044–3,272 | 9–23 | 2,041–3,851 | 1,027–1,528 |
| Andean forest and high-mountain vegetation | 1,203–4,696 | 2–22 | 78–1,825 | 945–1,796 |
| Desert vegetation and coastal arid scrub | 13–965 | 18–24 | 2–1,827 | 1,190–1,780 |

**Note on tropical dry forest and savannas:** the unit includes transitional areas. About half of it in Panama and Peru receives 1800–2000 mm per year, close to the humid forest threshold. Holdridge-based definitions of tropical dry forest use 700–2000 mm (Espinal 1985); the driest parts fall below that range.

Patches under ~10 km² are merged into their neighbour, and warm areas above 1000 m (about 0.02 %) are left out.

### Data sources

- Climate: WorldClim version 1 (temperature, precipitation) and Global-ET0 version 3 (potential evapotranspiration).
- Elevation: SRTM, 90 m. Pixel size of the bioclimatic units: about 460 m.
- Country boundaries: Natural Earth 1:10m (public domain). Coast falling outside those borders is assigned to the nearest country, so the countries add up to the whole area.
- Departments and provinces: [geoBoundaries](https://www.geoboundaries.org) (gbOpen). Colombia: IGAC, CC BY 4.0. Panama: OpenStreetMap contributors, ODbL. Ecuador: CC0. Peru: public domain. The bioclimatic unit downloads carry them in the `department` property; their elevation and climate ranges are those of the whole unit.
- The two transition zones have no names in the original file; they were identified as Ecuador and Panama by their location.

## If something does not work

| What you see | What to do |
|---|---|
| `docker: command not found`, or `docker` is not recognized | Docker is not installed. Go back to step 1, then close and open the terminal. |
| `Cannot connect to the Docker daemon` or a similar message | Docker is not running. Open Docker Desktop and wait. |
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
| `public/data/downloads/` | Whole area and per country, for download |
| `public/data/map/` | Simplified copies used to draw the map |

To regenerate the data:

```bash
pip install -r scripts/requirements.txt
python scripts/build_bioclimatic_units.py <folder with the Earth Engine rasters>   # only if the rasters change
python scripts/prepare_data.py
```

## Cite

Bocanegra-González, K.T., Cuevas-González, J.P., Dexter, K.G. and Pennington, R.T. (2024). *The genus Inga in the Chocó region* (1st ed.). Sello Editorial Universidad del Tolima. ISBN 978-958-509-002-6 (e-book 978-958-509-003-3). <https://repository.ut.edu.co/handle/001/3862>
