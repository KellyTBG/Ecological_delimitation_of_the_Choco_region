// Bridge between Leptos and Leaflet. Rust sends the whole map state as JSON
// and this file only draws the difference.
(() => {
  const BASEMAPS = {
    satellite: ["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
      "Imagery © Esri, Maxar, Earthstar Geographics"],
    streets: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png",
      '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'],
  };
  const fetched = new Map(); // url -> GeoJSON promise
  const drawn = new Map();   // url -> Leaflet layer
  let map, tiles, currentBasemap, latest, currentBounds;

  const load = (url) => {
    if (!fetched.has(url)) {
      fetched.set(url, fetch(url).then((r) => {
        if (!r.ok) throw new Error(`${r.status} ${url}`);
        return r.json();
      }).catch((e) => { fetched.delete(url); throw e; }));
    }
    return fetched.get(url);
  };

  const popup = (p) => {
    const box = document.createElement("div");
    const row = (label, text) => {
      const line = document.createElement("p");
      const strong = document.createElement("strong");
      strong.textContent = `${label}: `;
      line.append(strong, text);
      box.append(line);
    };
    row("Layer", p.zone);
    row("Country", p.country);
    const number = (v) => Math.max(0, v).toLocaleString("en-US");
    row("Area", `${Number(p.area_km2).toLocaleString("en-US", { maximumFractionDigits: 0 })} km²`);
    for (const [key, label, unit] of [["elevation_m", "Elevation", "m"], ["temperature_c", "Temperature", "°C"],
      ["precipitation_mm", "Precipitation", "mm/yr"], ["pet_mm", "Potential evapotranspiration", "mm/yr"]]) {
      if (p[key]) row(label, `${number(p[key][0])}–${number(p[key][1])} ${unit}`);
    }
    if (p.note) row("Note", p.note);
    return box;
  };

  window.geoviewer = {
    update(element, json) {
      const state = JSON.parse(json);
      latest = state;
      if (!map) {
        map = L.map(element, { preferCanvas: true, zoomSnap: 0.25 }).setView([3.5, -77], 6);
        L.control.scale({ imperial: false }).addTo(map);
      }
      if (state.basemap !== currentBasemap) {
        if (tiles) tiles.remove();
        const [url, attribution] = BASEMAPS[state.basemap];
        tiles = L.tileLayer(url, { attribution, maxZoom: 18 }).addTo(map);
        currentBasemap = state.basemap;
      }
      const wanted = new Set(state.layers.map((l) => l.url));
      for (const [url, layer] of drawn) {
        if (!wanted.has(url)) { layer.remove(); drawn.delete(url); }
      }
      for (const { url, color, underneath } of state.layers) {
        if (drawn.has(url)) continue;
        load(url).then((geojson) => {
          // the state may have changed while downloading
          if (drawn.has(url) || !latest.layers.some((l) => l.url === url)) return;
          const layer = L.geoJSON(geojson, {
            style: { color, weight: underneath ? 0 : 2, fillColor: color, fillOpacity: underneath ? 0.7 : 0.25 },
            onEachFeature: (f, l) => l.bindPopup(popup(f.properties)),
          }).addTo(map);
          drawn.set(url, layer);
          // one shared canvas: keep the units below the delimitation, whatever loads first
          if (underneath) layer.bringToBack();
        }).catch((e) => console.error("Could not load the layer", e));
      }
      if (state.bounds !== currentBounds) {
        const [w, s, e, n] = JSON.parse(state.bounds);
        map.fitBounds([[s, w], [n, e]], { padding: [20, 20] });
        currentBounds = state.bounds;
      }
    },
  };
})();
