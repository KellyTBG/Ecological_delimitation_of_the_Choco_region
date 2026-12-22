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
  <a href="https://kellytbg.github.io/Ecological_delimitation_of_the_Choco_region/">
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
| Bioclimatic units | Six classes of climate and elevation, listed below | Colombia, Ecuador, Panama, Peru |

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

**Bioclimatic units, split by department and province**

```text
https://raw.githubusercontent.com/KellyTBG/Ecological_delimitation_of_the_Choco_region/main/public/data/downloads/choco_units_full.geojson
```

In the attribute table of the last layer, the `zone` column holds the name of each bioclimatic unit and the `department` column the department or province.

### Delimitation criteria

![Delimitation criteria, all four required: mean annual temperature ≥ 24 °C, mean annual precipitation ≥ 2000 mm, potential evapotranspiration ≥ 700 mm per year, and elevation ≤ 1000 m.](data/images/delimitation_criteria.svg)

### Bioclimatic units and associated vegetation types

Each pixel is classified by three of those thresholds (temperature, precipitation, elevation); all of them meet the evapotranspiration one. **The vegetation names are an interpretation of each combination, not observed land cover.**

The table shows the range of each variable inside every unit, from the minimum to the maximum value among its pixels. The extremes can come from very few pixels. Elevations below sea level are shown as 0.

| Unit | Elevation (m) | Temperature (°C) | Precipitation (mm/yr) | Potential evapotranspiration (mm/yr) |
|---|---|---|---|---|
| Lowland tropical humid forest | 0 to 1,000 | 24 to 29 | 2,000 to 11,314 | 1,015 to 2,090 |
| Tropical dry forest and savannas | 0 to 1,000 | 24 to 29 | 37 to 1,999 | 1,062 to 2,584 |
| Foothill humid forest | 124 to 1,000 | 11 to 24 | 2,000 to 7,752 | 982 to 1,885 |
| Montane humid forest and cloud forest | 1,001 to 5,566 | −5 to 24 | 2,000 to 7,752 | 823 to 1,798 |
| Andean forest and high-mountain vegetation | 1,001 to 6,662 | −8 to 24 | 0 to 1,999 | 706 to 2,187 |
| Desert vegetation and coastal arid scrub | 0 to 1,000 | 16 to 24 | 0 to 1,999 | 883 to 2,126 |

**Note on tropical dry forest and savannas:** the unit includes transitional areas. About half of it in Panama and Peru receives 1800–2000 mm per year, close to the humid forest threshold. Holdridge-based definitions of tropical dry forest use 700–2000 mm (Espinal 1985); the driest parts fall below that range.

Patches under ~10 km² are merged into their neighbour, and warm areas above 1000 m (about 0.02 %) are left out.

### Data sources

- Climate: WorldClim version 1 (temperature, precipitation) and Global-ET0 version 3 (potential evapotranspiration).
- Elevation: SRTM, 90 m. Pixel size of the bioclimatic units: about 460 m.
- Country boundaries: Natural Earth 1:10m (public domain). Coast falling outside those borders is assigned to the nearest country, so the countries add up to the whole area.
- Departments and provinces: [geoBoundaries](https://www.geoboundaries.org) (gbOpen). Colombia: IGAC, CC BY 4.0. Panama: OpenStreetMap contributors, ODbL. Ecuador: CC0. Peru: public domain. The bioclimatic unit downloads carry them in the `department` property; their elevation and climate ranges are those of the whole unit.
- The two transition zones have no names in the original file; they were identified as Ecuador and Panama by their location.

## Install it

**You only need this to run the geoviewer on your own computer.** To just use it, [open it online](https://kellytbg.github.io/Ecological_delimitation_of_the_Choco_region/).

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
| See one country only | Under **Area**, press *Colombia*, *Ecuador*, *Panama* or *Peru*. *Whole region* goes back to everything. |
| See only some departments (provinces in Ecuador and Panama) | Choose a country, then tick them under **Departments** / **Provinces**. **Clear** shows the whole country again. |
| Download only those | Tick the units and departments you want, then press **What is on the map** under **Download**. |
| Hide or show the delimitation | Tick or untick the boxes under **Delimitation**. |
| Change the background map | Press *Satellite* or *Streets*. |
| See the bioclimatic units | Under **Bioclimatic units and associated vegetation types**, tick the ones you want, or press *Show all*. |
| Make that list smaller | Click its title. Click again to open it. |
| Know what an area is | Click on it in the map. |
| Zoom | Use the mouse wheel or the **+** and **−** buttons. |
| Download data | Go to **Download**. Choose the area first: the files change with it. For a single unit, open *One unit at a time*. |

Peru has no delimitation layers, so pressing *Peru* shows the bioclimatic units.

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
| `public/data/downloads/` | Whole area and per country, for download |
| `public/data/map/` | Simplified copies used to draw the map |

To regenerate the data:

```bash
pip install -r scripts/requirements.txt
python scripts/build_bioclimatic_units.py <folder with the Earth Engine rasters>   # only if the rasters change
python scripts/prepare_data.py
```

## What the geoviewer looks like

This repository includes a **geoviewer**, an interactive map that opens in your web browser, just like any web page. You do not need to know anything about maps or programming to explore it. Each *layer* is a coloured shape drawn on top of the map, like a transparent sheet that you can switch on or off. You can zoom in from the whole region down to a particular place, and choose a satellite image or a street map as the background. Click on a coloured area to read what it is, its size and, for bioclimatic units, its elevation, temperature, rainfall and evapotranspiration. You can focus on one country (Colombia, Ecuador, Panama or Peru) and, within it, see the bioclimatic units of the departments or provinces you pick. Everything you see can be downloaded as GeoJSON files, ready for mapping programs such as QGIS. It helps students, researchers, teachers and planners see where each environment is, without learning specialised mapping software or processing any data. You can [open it online](https://kellytbg.github.io/Ecological_delimitation_of_the_Choco_region/) or run it on your own computer with Docker (the steps are above); either way it needs an internet connection to draw the background map. Keep in mind its limits: the maps show climate and elevation at a regional scale, not the vegetation that stands there today, so they do not replace field work.

**Chocó ecological region** (purple) and its transition zones (blue), as you see them when you open the geoviewer. Shown here with the *Streets* background.

![Chocó ecological region and transition zones](data/images/geoviewer_start.jpg)

**Bioclimatic units**, all six switched on with *Show all*.

![Map with all the bioclimatic units](data/images/geoviewer_units.jpg)

## How the selection works

The panel on the left of the geoviewer is used from top to bottom: first **where**, then **what**, and finally **download**.

### 1. Area: choose where

<p align="center"><img src="data/images/panel_area.png" alt="Area buttons with Colombia selected" width="340"></p>

Press one button: **Whole region**, **Colombia**, **Ecuador**, **Panama** or **Peru**. The map moves to that area and shows only what is inside it, and the download buttons change with it. **Whole region** brings everything back.

Peru is outside the Chocó ecological region, so it only has bioclimatic units; the geoviewer switches them on for you.

### 2. Departments: narrow it down

<p align="center"><img src="data/images/panel_departments.png" alt="Departments list with Antioquia and Chocó ticked" width="340"></p>

This list appears after you choose a country. It is called **Departments** in Colombia and Peru, and **Provinces** in Ecuador and Panama.

- Tick one or more to see the bioclimatic units **only there**. If all units were hidden, they are switched on. The delimitation layers stay whole, drawn as outlines.
- With nothing ticked, you see the whole country.
- **Clear** unticks everything. Choosing another area also does it.
- Click the list title to fold or open it.

### 3. Bioclimatic units and associated vegetation types: choose what

<p align="center"><img src="data/images/panel_units.png" alt="List of bioclimatic units with Show all and Hide all" width="340"></p>

Each line is one unit, with its colour on the map and the range of each variable.

- Tick a box to show that unit, and untick it to hide it.
- **Show all** and **Hide all** switch the six units at once.
- Click a coloured area on the map to read its details.

### 4. Download (GeoJSON, WGS 84): take the data with you

<p align="center"><img src="data/images/panel_download.png" alt="Download buttons for Colombia" width="340"></p>

GeoJSON is a common file format for maps, and WGS 84 is the coordinate system used by GPS. Each button shows the area covered and the size of the file.

| Button | What you get | When you see it |
|---|---|---|
| **What is on the map** | The units you have ticked, only in the departments or provinces you have ticked | When at least one department or province is ticked |
| **Chocó ecological region** and **Transition zones** | That delimitation layer, for the area chosen | When the area has that layer |
| **All bioclimatic units** | The six units in one file, for the area chosen | Always |
| **One unit at a time** | A list to download a single unit | Click it to open the list |

Only **What is on the map** follows your ticks. The other buttons give the complete layer for the area chosen, whatever is ticked.

**Example:** to get the lowland forest of one Colombian department, press **Colombia**, tick the department, press **Hide all**, tick **Lowland tropical humid forest** and press **What is on the map**.

## Cite

Bocanegra-González, K.T., Cuevas-González, J.P., Dexter, K.G. and Pennington, R.T. (2024). *The genus Inga in the Chocó region* (1st ed.). Sello Editorial Universidad del Tolima. ISBN 978-958-509-002-6 (e-book 978-958-509-003-3). <https://repository.ut.edu.co/handle/001/3862>
