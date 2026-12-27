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
  const zoned = new Map();   // url, zones and departments -> Leaflet layer of life zones
  let map, tiles, currentBasemap, latest, currentBounds;
  let fitted;                // view the map had after the last automatic framing

  const fit = () => {
    const [w, s, e, n] = JSON.parse(currentBounds);
    map.fitBounds([[s, w], [n, e]], { padding: [20, 20], animate: false });
    fitted = { zoom: map.getZoom(), center: map.getCenter() };
  };
  // once the user has zoomed or panned, changing layers must not take them elsewhere
  const moved = () => fitted && (map.getZoom() !== fitted.zoom || map.distance(map.getCenter(), fitted.center) > 100);

  // even-odd rule over every ring, so holes count
  const contains = (geometry, { lng, lat }) => {
    const polygons = geometry.type === "Polygon" ? [geometry.coordinates] : geometry.coordinates;
    let inside = false;
    for (const ring of polygons.flat()) {
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        const [x1, y1] = ring[i], [x2, y2] = ring[j];
        if ((y1 > lat) !== (y2 > lat) && lng < x1 + ((lat - y1) / (y2 - y1)) * (x2 - x1)) inside = !inside;
      }
    }
    return inside;
  };

  // everything on the map under the click: delimitation first, then the life zone
  const identify = (e) => {
    const box = document.createElement("div");
    for (const group of [...drawn.values(), ...zoned.values()]) {
      group.eachLayer((l) => {
        if (!contains(l.feature.geometry, e.latlng)) return;
        if (box.hasChildNodes()) box.append(document.createElement("hr"));
        box.append(popup(l.feature.properties));
      });
    }
    if (box.hasChildNodes()) L.popup().setLatLng(e.latlng).setContent(box).openOn(map);
  };

  const framingButton = () => {
    const control = L.control({ position: "topleft" });
    control.onAdd = () => {
      const bar = L.DomUtil.create("div", "leaflet-bar");
      const button = L.DomUtil.create("a", "", bar);
      button.href = "#";
      button.textContent = "⤢";
      button.title = "Zoom to selection";
      button.setAttribute("aria-label", button.title);
      L.DomEvent.on(button, "click", (e) => { L.DomEvent.stop(e); fit(); });
      return bar;
    };
    return control;
  };

  // one shared canvas, so the order is set by hand: life zones below the delimitation
  const restack = () => { for (const layer of zoned.values()) layer.bringToBack(); };
  // with life zones around it, the Chocó region is painted almost solid to stand out
  const emphasise = () => {
    for (const layer of drawn.values()) layer.setStyle({ fillOpacity: latest.zones.length ? 0.9 : 0.25 });
  };

  const load = (url) => {
    if (!fetched.has(url)) {
      fetched.set(url, fetch(url).then((r) => {
        if (!r.ok) throw new Error(`${r.status} ${url}`);
        return r.json();
      }).catch((e) => { fetched.delete(url); throw e; }));
    }
    return fetched.get(url);
  };

  // while departments are ticked the delimitation is only an outline
  const keyOf = (layer, departments) => `${layer.url}|${departments.length > 0}`;
  const zoneKey = (url, state) => `${url}|${state.zones.join()}|${state.departments.join()}`;
  // a country with no department ticked is shown whole
  const inside = (departments) => (f) => {
    const own = departments.filter((d) => d.startsWith(`${f.properties.country}/`));
    return !own.length || own.includes(`${f.properties.country}/${f.properties.department}`);
  };
  const ofZones = (zones) => (f) => !zones.length || zones.includes(f.properties.code);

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
    row("Area", `${Number(p.area_km2).toLocaleString("en-US", { maximumFractionDigits: 0 })} km²`);
    return box;
  };

  window.geoviewer = {
    update(element, json) {
      const state = JSON.parse(json);
      latest = state;
      if (!map) {
        map = L.map(element, { preferCanvas: true, zoomSnap: 0.25 }).setView([3.5, -77], 6);
        L.control.scale({ imperial: false }).addTo(map);
        framingButton().addTo(map);
        map.on("click", identify);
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
        const { url, color } = item;
        const key = keyOf(item, state.departments);
        if (drawn.has(key)) continue;
        load(url).then((geojson) => {
          // the state may have changed while downloading
          if (drawn.has(key) || !latest.layers.some((l) => keyOf(l, latest.departments) === key)) return;
          const whole = !latest.departments.length;
          drawn.set(key, L.geoJSON(geojson, {
            interactive: false,
            style: { color, weight: 2, fill: whole, fillColor: color, fillOpacity: 0.25 },
          }).addTo(map));
          restack();
          emphasise();
        }).catch((e) => console.error("Could not load the layer", e));
      }
      const keys = new Set(state.zone_urls.map((url) => zoneKey(url, state)));
      for (const [key, layer] of zoned) {
        if (!keys.has(key)) { layer.remove(); zoned.delete(key); }
      }
      for (const url of state.zone_urls) {
        const key = zoneKey(url, state);
        if (zoned.has(key)) continue;
        load(url).then((geojson) => {
          if (zoned.has(key) || !latest.zone_urls.some((u) => zoneKey(u, latest) === key)) return;
          const chosen = ofZones(state.zones), there = inside(state.departments);
          zoned.set(key, L.geoJSON(geojson, {
            interactive: false,
            filter: (f) => chosen(f) && there(f),
            style: (f) => ({ weight: 0, fillColor: f.properties.color, fillOpacity: 0.7 }),
          }).addTo(map));
          restack();
        }).catch((e) => console.error("Could not load the layer", e));
      }
      emphasise();
      if (state.bounds !== currentBounds) {
        const keep = moved();
        currentBounds = state.bounds;
        if (!keep) fit();
      }
    },

    // Builds one GeoJSON file, at full resolution, with what the selection shows.
    download(json) {
      const { urls, departments, zones, name } = JSON.parse(json);
      Promise.all(urls.map(load)).then((files) => {
        const features = files.flatMap((f) => f.features).filter(inside(departments)).filter(ofZones(zones));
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
