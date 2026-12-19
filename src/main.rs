mod catalog;

use catalog::{Layer, LayerFile, MapLayer, ALL};
use leptos::{html, prelude::*};
use serde::Serialize;
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
extern "C" {
    #[wasm_bindgen(js_namespace = geoviewer)]
    fn update(element: &JsValue, state: &str);
}

#[derive(Serialize)]
struct MapState {
    basemap: &'static str,
    layers: Vec<MapLayer>,
    bounds: String,
}

fn main() {
    console_error_panic_hook::set_once();
    leptos::mount::mount_to_body(App);
}

fn file_size(bytes: u64) -> String {
    if bytes >= 1_000_000 {
        format!("{:.1} MB", bytes as f64 / 1e6)
    } else {
        format!("{} KB", bytes / 1000)
    }
}

fn thousands(n: u32) -> String {
    let s = n.to_string();
    s.chars()
        .enumerate()
        .flat_map(|(i, c)| (i > 0 && (s.len() - i) % 3 == 0).then_some(',').into_iter().chain([c]))
        .collect()
}

fn download_link(title: String, file: &LayerFile) -> impl IntoView {
    let file_name = file.download.rsplit('/').next().unwrap_or_default().to_string();
    view! {
        <a class="download" href=file.download.clone() download=file_name>
            <span>{title}</span>
            <small>{format!("{} km² · {}", thousands(file.area_km2), file_size(file.bytes))}</small>
        </a>
    }
}

#[component]
fn App() -> impl IntoView {
    let catalog = StoredValue::new(catalog::load());
    let country = RwSignal::new(ALL.to_string());
    let hidden = RwSignal::new(Vec::<String>::new());
    let basemap = RwSignal::new("satellite");
    let canvas = NodeRef::<html::Main>::new();

    // Every time the selection changes, the whole state is sent to the map.
    Effect::new(move |_| {
        let Some(element) = canvas.get() else { return };
        let state = catalog.with_value(|c| MapState {
            basemap: basemap.get(),
            layers: c.map_layers(&country.get(), &hidden.get()),
            bounds: serde_json::to_string(&c.bounds(&country.get())).unwrap_or_default(),
        });
        update(&element, &serde_json::to_string(&state).unwrap_or_default());
    });

    let options = catalog.with_value(|c| {
        std::iter::once((ALL.to_string(), "Whole region".to_string()))
            .chain(c.countries.iter().map(|p| (p.id.clone(), p.name.clone())))
            .collect::<Vec<_>>()
    });

    let toggle = move |layer: Layer| {
        let (checked_id, changed_id) = (layer.id.clone(), layer.id.clone());
        view! {
            <label class="layer">
                <input
                    type="checkbox"
                    prop:checked=move || !hidden.get().contains(&checked_id)
                    on:change=move |_| hidden.update(|h| {
                        if let Some(i) = h.iter().position(|x| *x == changed_id) {
                            h.remove(i);
                        } else {
                            h.push(changed_id.clone());
                        }
                    })
                />
                <i style=format!("background:{}", layer.color)></i>
                <span>
                    <b>{layer.name.clone()}</b>
                    <small>{layer.description.clone()}</small>
                </span>
            </label>
        }
    };

    let downloads = move || {
        let selected = country.get();
        catalog.with_value(|c| {
            c.layers
                .iter()
                .map(|l| match l.file(&selected) {
                    Some(f) => download_link(l.name.clone(), f).into_any(),
                    None => view! {
                        <p class="no-data">{format!("{}: none in this country.", l.name)}</p>
                    }
                    .into_any(),
                })
                .collect_view()
        })
    };

    view! {
        <aside>
            <header>
                <h1>"Chocó ecological region"</h1>
                <p>"Explore and download the delimitation layers"</p>
            </header>

            <section>
                <h2>"Area"</h2>
                <div class="buttons">
                    {options.into_iter().map(|(id, name)| {
                        let (current, chosen) = (id.clone(), id);
                        view! {
                            <button
                                class:active=move || country.get() == current
                                on:click=move |_| country.set(chosen.clone())
                            >{name}</button>
                        }
                    }).collect_view()}
                </div>
            </section>

            <section>
                <h2>"Layers"</h2>
                {catalog.with_value(|c| c.layers.clone()).into_iter().map(toggle).collect_view()}
                <div class="buttons">
                    <button class:active=move || basemap.get() == "satellite" on:click=move |_| basemap.set("satellite")>"Satellite"</button>
                    <button class:active=move || basemap.get() == "streets" on:click=move |_| basemap.set("streets")>"Streets"</button>
                </div>
            </section>

            <section>
                <h2>"Download (GeoJSON, WGS 84)"</h2>
                {downloads}
            </section>

            <section class="notes">
                <h2>"Delimitation criteria"</h2>
                <ul>
                    <li>"Mean annual temperature ≥ 24 °C"</li>
                    <li>"Mean annual precipitation ≥ 2000 mm"</li>
                    <li>"Potential evapotranspiration ≥ 70 cm per year"</li>
                    <li>"Elevation ≤ 1000 m"</li>
                    <li>"Continuity with the Colombian Chocó"</li>
                </ul>
                <h2>"How to cite"</h2>
                <p>{catalog.with_value(|c| c.citation.clone())}</p>
                <p>"Country boundaries: Natural Earth. Areas computed in an equal-area projection."</p>
            </section>
        </aside>
        <main node_ref=canvas></main>
    }
}
