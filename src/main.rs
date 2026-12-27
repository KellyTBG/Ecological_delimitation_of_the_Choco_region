mod catalog;

use catalog::{department_key, includes, Layer, LayerFile, MapLayer};
use leptos::{html, prelude::*};
use serde::Serialize;
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
extern "C" {
    #[wasm_bindgen(js_namespace = geoviewer)]
    fn update(element: &JsValue, state: &str);
    #[wasm_bindgen(js_namespace = geoviewer)]
    fn download(selection: &str);
}

#[derive(Serialize)]
struct MapState {
    basemap: &'static str,
    layers: Vec<MapLayer>,
    bounds: String,
    /// "Country/Department"; a country with none ticked is shown whole.
    departments: Vec<String>,
    /// Life zone files and the zones ticked; drawn below everything else.
    zone_urls: Vec<String>,
    zones: Vec<String>,
}

/// A download put together in the browser from several files.
#[derive(Serialize)]
struct Selection {
    urls: Vec<String>,
    departments: Vec<String>,
    /// Life zone codes to keep; empty keeps everything.
    zones: Vec<String>,
    name: String,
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

/// Adds the value to the list, or takes it out if it was there.
fn flip(list: RwSignal<Vec<String>>, value: &str) {
    list.update(|l| match l.iter().position(|x| x == value) {
        Some(i) => {
            l.remove(i);
        }
        None => l.push(value.to_string()),
    })
}

fn send_download(selection: Selection) {
    download(&serde_json::to_string(&selection).unwrap_or_default());
}

#[component]
fn App() -> impl IntoView {
    let catalog = StoredValue::new(catalog::load());
    let countries = RwSignal::new(Vec::<String>::new()); // empty: the whole region
    let hidden = RwSignal::new(Vec::<String>::new()); // delimitation layers switched off
    let zones = RwSignal::new(Vec::<String>::new()); // life zones ticked
    let departments = RwSignal::new(Vec::<String>::new());
    let basemap = RwSignal::new("satellite");
    let canvas = NodeRef::<html::Main>::new();

    // Every time the selection changes, the whole state is sent to the map.
    Effect::new(move |_| {
        let Some(element) = canvas.get() else { return };
        let state = catalog.with_value(|c| {
            let (selected, ticked, codes) = (countries.get(), departments.get(), zones.get());
            let bounds = c.bounds(&selected, &ticked, !codes.is_empty());
            MapState {
                basemap: basemap.get(),
                layers: c.map_layers(&selected, &hidden.get()),
                bounds: serde_json::to_string(&bounds).unwrap_or_default(),
                departments: ticked,
                zone_urls: if codes.is_empty() {
                    Vec::new()
                } else {
                    c.zone_files(&selected).map(|f| f.map.clone()).collect()
                },
                zones: codes,
            }
        });
        update(&element, &serde_json::to_string(&state).unwrap_or_default());
    });

    let all_zones = move || {
        catalog.with_value(|c| {
            zones.set(c.zone_classes(&countries.get_untracked()).map(|z| z.code.clone()).collect())
        })
    };

    // "Show all" keeps meaning all when the countries change.
    let every_zone_ticked = move || {
        let ticked = zones.get_untracked();
        !ticked.is_empty()
            && catalog.with_value(|c| {
                c.zone_classes(&countries.get_untracked()).all(|z| ticked.contains(&z.code))
            })
    };

    // A selection without delimitation layers (Peru) would look empty: show the life zones.
    let after_choosing_countries = move |had_every_zone: bool| {
        let selected = countries.get_untracked();
        catalog.with_value(|c| {
            departments.update(|ticked| {
                ticked.retain(|key| {
                    !selected.is_empty()
                        && c.countries.iter().any(|p| {
                            selected.contains(&p.id) && key.starts_with(&department_key(&p.name, ""))
                        })
                })
            });
            let nothing_to_show = c.map_layers(&selected, &hidden.get_untracked()).is_empty();
            if had_every_zone || (nothing_to_show && zones.get_untracked().is_empty()) {
                all_zones();
            }
        });
    };

    let country_buttons = catalog.with_value(|c| c.countries.clone()).into_iter().map(|p| {
        let (current, chosen) = (p.id.clone(), p.id);
        view! {
            <button
                class:active=move || countries.get().contains(&current)
                aria-pressed={
                    let id = chosen.clone();
                    move || countries.get().contains(&id).to_string()
                }
                on:click={
                    let id = chosen.clone();
                    move |_| {
                        let had_every_zone = every_zone_ticked();
                        flip(countries, &id);
                        after_choosing_countries(had_every_zone);
                    }
                }
            >{p.name}</button>
        }
    }).collect_view();

    let toggle = move |layer: Layer| {
        let (checked_id, changed_id) = (layer.id.clone(), layer.id.clone());
        view! {
            <label class="layer">
                <input
                    type="checkbox"
                    prop:checked=move || !hidden.get().contains(&checked_id)
                    on:change=move |_| flip(hidden, &changed_id)
                />
                <i style=format!("background:{}", layer.color)></i>
                <span>
                    <b>{layer.name.clone()}</b>
                    <small>{layer.description.clone()}</small>
                </span>
            </label>
        }
    };

    let zone_list = move || {
        let selected = countries.get();
        catalog.with_value(|c| {
            c.zone_classes(&selected)
                .map(|z| {
                    let (checked, changed) = (z.code.clone(), z.code.clone());
                    view! {
                        <label title=z.code.clone()>
                            <input
                                type="checkbox"
                                prop:checked=move || zones.get().contains(&checked)
                                on:change=move |_| flip(zones, &changed)
                            />
                            <i style=format!("background:{}", z.color)></i>
                            {z.name.clone()}
                        </label>
                    }
                })
                .collect_view()
        })
    };

    // Ticking a department with no life zone on the map would show nothing: show them all.
    let department_list = move || {
        let selected = countries.get();
        catalog.with_value(|c| {
            c.countries
                .iter()
                .filter(|p| selected.contains(&p.id))
                .map(|p| {
                    let boxes = c
                        .departments_of(&p.id)
                        .iter()
                        .map(|d| {
                            let key = department_key(&p.name, &d.name);
                            let (checked, label) = (key.clone(), d.name.clone());
                            view! {
                                <label>
                                    <input
                                        type="checkbox"
                                        prop:checked=move || departments.get().contains(&checked)
                                        on:change=move |_| {
                                            if zones.get_untracked().is_empty() {
                                                all_zones();
                                            }
                                            flip(departments, &key);
                                        }
                                    />
                                    {label}
                                </label>
                            }
                        })
                        .collect_view();
                    let title = matches!(p.id.as_str(), "ecuador" | "panama")
                        .then_some("provinces")
                        .unwrap_or("departments");
                    view! {
                        <h3>{format!("{}: {title}", p.name)}</h3>
                        <div class="departments">{boxes}</div>
                    }
                })
                .collect_view()
        })
    };

    // One link when a ready-made file exists, otherwise a file put together in the browser.
    let delimitation_downloads = move || {
        let selected = countries.get();
        catalog.with_value(|c| {
            c.layers
                .iter()
                .map(|l| {
                    let files: Vec<&LayerFile> = l.files(&selected).collect();
                    if files.is_empty() {
                        let text = format!("{}: none in this selection.", l.name);
                        view! { <p class="no-data">{text}</p> }.into_any()
                    } else if files.len() == l.parts.len() {
                        download_link(l.name.clone(), &l.full).into_any()
                    } else if files.len() == 1 {
                        download_link(l.name.clone(), files[0]).into_any()
                    } else {
                        let urls: Vec<String> = files.iter().map(|f| f.download.clone()).collect();
                        let area: u32 = files.iter().map(|f| f.area_km2).sum();
                        let names: Vec<&str> = files.iter().map(|f| f.country.as_str()).collect();
                        let name = format!("choco_{}_{}.geojson", l.id, names.join("_"));
                        view! {
                            <button class="download" on:click=move |_| send_download(Selection {
                                urls: urls.clone(),
                                departments: Vec::new(),
                                zones: Vec::new(),
                                name: name.clone(),
                            })>
                                <span>{l.name.clone()}</span>
                                <small>{format!("{} km² · {} countries", thousands(area), files.len())}</small>
                            </button>
                        }.into_any()
                    }
                })
                .collect_view()
        })
    };

    let download_zones = move |_| {
        let selected = countries.get_untracked();
        catalog.with_value(|c| {
            let names: Vec<&str> = c
                .countries
                .iter()
                .filter(|p| includes(&selected, &p.id))
                .map(|p| p.id.as_str())
                .collect();
            send_download(Selection {
                urls: c.zone_files(&selected).map(|f| f.download.clone()).collect(),
                departments: departments.get_untracked(),
                zones: zones.get_untracked(),
                name: format!("choco_life_zones_{}.geojson", names.join("_")),
            })
        })
    };

    view! {
        <aside>
            <header>
                <h1>"Chocó ecological region"</h1>
                <p>"Explore and download the delimitation layers"</p>
            </header>

            <section>
                <h2>"Countries"</h2>
                <div class="buttons">
                    <button
                        class:active=move || countries.get().is_empty()
                        on:click=move |_| {
                            let had_every_zone = every_zone_ticked();
                            countries.set(Vec::new());
                            after_choosing_countries(had_every_zone);
                        }
                    >"Whole region"</button>
                    {country_buttons}
                </div>
                <p class="hint">"Choose one or several."</p>
            </section>

            <section>
                <h2>"Delimitation"</h2>
                {catalog.with_value(|c| c.layers.clone()).into_iter().map(toggle).collect_view()}
                <div class="buttons">
                    <button class:active=move || basemap.get() == "satellite" on:click=move |_| basemap.set("satellite")>"Satellite"</button>
                    <button class:active=move || basemap.get() == "streets" on:click=move |_| basemap.set("streets")>"Streets"</button>
                </div>
            </section>

            <section>
                <h2>"Holdridge life zones"</h2>
                <details class="menu">
                    <summary>{move || match zones.get().len() {
                        0 => "Choose life zones".to_string(),
                        n => format!("{n} life zones on the map"),
                    }}</summary>
                    <div class="buttons spaced">
                        <button on:click=move |_| all_zones()>"Show all"</button>
                        <button on:click=move |_| zones.set(Vec::new())>"Hide all"</button>
                    </div>
                    <div class="zones">{zone_list}</div>
                </details>
                <p class="hint">"The Chocó region stays on top. Click the map to see what is at that point."</p>
            </section>

            <section hidden=move || countries.get().is_empty()>
                <h2>"Departments and provinces"</h2>
                <details class="menu">
                    <summary>{move || match departments.get().len() {
                        0 => "Whole countries".to_string(),
                        n => format!("{n} ticked"),
                    }}</summary>
                    <p class="hint">"Tick some to see the life zones only there."</p>
                    <div class="buttons spaced">
                        <button on:click=move |_| departments.set(Vec::new())>"Clear"</button>
                    </div>
                    {department_list}
                </details>
            </section>

            <section>
                <h2>"Download (GeoJSON, WGS 84)"</h2>
                {delimitation_downloads}
                <button class="download" on:click=download_zones>
                    <span>"Holdridge life zones"</span>
                    <small>"Of the countries, departments and zones chosen"</small>
                </button>
            </section>

            <section class="notes">
                <h2>"Delimitation criteria"</h2>
                <ul>
                    <li>"Mean annual temperature ≥ 24 °C"</li>
                    <li>"Mean annual precipitation ≥ 2000 mm"</li>
                    <li>"Potential evapotranspiration ≥ 700 mm per year"</li>
                    <li>"Elevation ≤ 1000 m"</li>
                </ul>
                <h2>"How to cite"</h2>
                <p>{catalog.with_value(|c| c.citation.clone())}</p>
                <p>"Life zones: IGAC (Colombia), MiAmbiente (Panama), SENAMHI (Peru), WorldClim climate."</p>
                <p>"Country boundaries: Natural Earth. Departments and provinces: geoBoundaries. Areas computed in an equal-area projection."</p>
            </section>
        </aside>
        <main node_ref=canvas></main>
    }
}
