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
  const drawn = new Map();   // url and departments -> Leaflet layer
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

  // departments only narrow the units, which are the layers drawn underneath
  // while filtering, the delimitation is an outline that lets clicks reach the department
  const keyOf = (layer, departments) =>
    `${layer.url}|${layer.underneath ? departments.join("|") : departments.length > 0}`;
  const inside = (departments) => (f) => !departments.length || departments.includes(f.properties.department);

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
    if (p.department) row("Department", p.department);
    const number = (v) => v.toLocaleString("en-US").replace("-", "−");
    row("Area", `${Number(p.area_km2).toLocaleString("en-US", { maximumFractionDigits: 0 })} km²`);
    for (const [key, label, unit] of [["elevation_m", "Elevation", "m"], ["temperature_c", "Temperature", "°C"],
      ["precipitation_mm", "Precipitation", "mm/yr"], ["pet_mm", "Potential evapotranspiration", "mm/yr"]]) {
      if (p[key]) row(label, `${number(p[key][0])} to ${number(p[key][1])} ${unit}`);
    }
    if (p.department) row("Ranges above", "of the whole unit, not only this department");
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
      const wanted = new Set(state.layers.map((l) => keyOf(l, state.departments)));
      for (const [key, layer] of drawn) {
        if (!wanted.has(key)) { layer.remove(); drawn.delete(key); }
      }
      for (const item of state.layers) {
        const { url, color, underneath } = item;
        const key = keyOf(item, state.departments);
        if (drawn.has(key)) continue;
        load(url).then((geojson) => {
          // the state may have changed while downloading
          if (drawn.has(key) || !latest.layers.some((l) => keyOf(l, latest.departments) === key)) return;
          const layer = L.geoJSON(geojson, {
            interactive: underneath || !state.departments.length,
            filter: underneath ? inside(state.departments) : () => true,
            style: { color, weight: underneath ? 0 : 2, fill: underneath || !state.departments.length,
              fillColor: color, fillOpacity: underneath ? 0.7 : 0.25 },
            onEachFeature: (f, l) => l.bindPopup(popup(f.properties)),
          }).addTo(map);
          drawn.set(key, layer);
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

    // Builds one GeoJSON file, at full resolution, with what the selection shows.
    download(json) {
      const { urls, departments, name } = JSON.parse(json);
      Promise.all(urls.map(load)).then((files) => {
        const features = files.flatMap((f) => f.features).filter(inside(departments));
        const blob = new Blob([JSON.stringify({ type: "FeatureCollection", features })], { type: "application/geo+json" });
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.download = name;
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 1000);
      }).catch((e) => console.error("Could not build the download", e));
    },
  };
})();
