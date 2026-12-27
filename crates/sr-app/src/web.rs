//! The web entry (m0_contrat.md §3.5, §4.8, §4.9): runs `desktop::SandboxApp` — the one app type of both targets — in
//! web/index.html's `<canvas id="sr-canvas">` through eframe's web runner. The page tells the world where the app
//! stands through `document.body.dataset`: `srState` is "loading" while the device comes up, "ready" after the first
//! presented frame, "error" on a fatal one (with §4.8's message on the page and in `srError`, the line that says why in
//! `srErrorDetail` — a calibration the engine refuses is `error.calibration`, never `error.no_adapter`, [M0-D207]);
//! `srAdapter` is the adapter's description. index.html has already checked WebGPU — without it this code never loads (Q4).
//! Once "ready", [`Report`] adds what the app is doing (m1_contrat.md §3.1).

use std::cell::RefCell;
use std::rc::Rc;

use eframe::{egui, egui_wgpu};
use sr_engine::gpu::AdapterDesc;
use wasm_bindgen::closure::Closure;
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_futures::js_sys::{Array, Function, Object, Promise, Reflect};
use wasm_bindgen_futures::JsFuture;

use sr_engine::render::View;

use sr_physics::calibration;

use crate::desktop::{wgpu_setup, SandboxApp, StartError};
use crate::strings;
use crate::ui::left::{self, Preset};
use crate::ui::theme::{self, BG_SPACE};

const CANVAS_ID: &str = "sr-canvas";
const LOADING_ID: &str = "sr-loading";

/// The page's URL parameters (§3.5): `preset=<sun|massive|giant>` dropped at the world's centre, `steps=<n>` run and then
/// paused, `view=<glow|heat|element|density>`, `rung=<k>` (the bar's key, 0 for Max), `slowdown=off` (m1_contrat.md §3.2:
/// «Slow down for big events» cleared), and the test hook `calibration=stale` (§3.5 [M0-D207]): the app starts on a
/// calibration the engine refuses. None is the default page.
#[derive(Default)]
pub struct Query {
    pub preset: Option<Preset>,
    pub steps: Option<u64>,
    pub view: Option<View>,
    pub rung: Option<usize>,
    pub slowdown_off: bool,
    pub stale_calibration: bool,
}

impl Query {
    /// `search` is `location.search` ("?a=b&c=d"). A key the page does not know is ignored (`no-webgpu` is index.html's);
    /// a known key with a value that is none of its own is an error naming it.
    pub fn parse(search: &str) -> Result<Self, String> {
        let mut query = Self::default();
        for pair in search.trim_start_matches('?').split('&').filter(|p| !p.is_empty()) {
            let (key, value) = pair.split_once('=').unwrap_or((pair, ""));
            let bad = |what: &str| format!("URL parameter {key}={value}: {what}");
            match key {
                "preset" => query.preset = Some(Preset::parse(value).ok_or_else(|| bad("not sun, massive or giant"))?),
                "steps" => query.steps = Some(value.parse().map_err(|_| bad("not a whole number"))?),
                "view" => query.view = Some(left::parse_view(value).ok_or_else(|| bad("not glow, heat, element or density"))?),
                "rung" => query.rung = Some(value.parse().ok().filter(|k| *k <= 9).ok_or_else(|| bad("not a key from 0 to 9"))?),
                "slowdown" if value == "off" => query.slowdown_off = true,
                "slowdown" => return Err(bad("not off")),
                "calibration" if value == "stale" => query.stale_calibration = true,
                "calibration" => return Err(bad("not stale")),
                _ => {}
            }
        }
        Ok(query)
    }
}

fn body() -> Option<web_sys::HtmlElement> {
    web_sys::window()?.document()?.body()
}

fn set_data(key: &str, value: &str) {
    if let Some(body) = body() {
        let _ = body.dataset().set(key, value);
    }
}

/// `srState` "ready": raised by the app's first presented frame (desktop.rs's flag), never by the page loading.
pub fn signal_ready() {
    // A fatal error already on the page stays the last word.
    if body().is_some_and(|b| b.dataset().get("srState").as_deref() == Some("error")) {
        return;
    }
    set_data("srState", "ready");
    if let Some(line) = web_sys::window().and_then(|w| w.document()).and_then(|d| d.get_element_by_id(LOADING_ID)) {
        let _ = line.set_attribute("hidden", "");
    }
}

/// `srWorld`: the world's place on the canvas at z = 1 (§3.5 [M0-D144]), "x y w h" in the page's CSS px — where the web
/// smoke reads the canvas's own image for the dropped star (G-WEB). Written only when it moves.
pub fn report_world(rect: egui::Rect) {
    report_rect("srWorld", rect);
}

/// A place on the canvas, "x y w h" in the page's CSS px, under `key` (m1_contrat.md §3.1): `srWorld`, and the buttons the
/// web smoke clicks — `srHome`, and `srLeave` and `srStay` while the leave dialog is open. Written only when it moves.
pub fn report_rect(key: &str, rect: egui::Rect) {
    let place = format!("{} {} {} {}", rect.min.x, rect.min.y, rect.width(), rect.height());
    if let Some(body) = body().filter(|b| b.dataset().get(key).as_deref() != Some(place.as_str())) {
        let _ = body.dataset().set(key, &place);
    }
}

/// The leave dialog is not on screen: its buttons have no place.
pub fn forget_leave_buttons() {
    if let Some(body) = body().filter(|b| b.dataset().get("srLeave").is_some()) {
        body.dataset().delete("srLeave");
        body.dataset().delete("srStay");
    }
}

/// The Tykun Games page (m1_contrat.md §4.3): `/` of the address that serves the game, never a path relative to its folder.
const HOME: &str = "/";

/// Leaves the game for [`HOME`] in the same tab; the world goes with the page. In another site's frame only the frame moves.
pub fn leave() {
    if let Some(window) = web_sys::window() {
        if let Err(e) = window.location().assign(HOME) {
            log::error!("leaving for {HOME}: {e:?}");
        }
    }
}

/// What the app is doing, on the page's dataset once it is "ready" (m1_contrat.md §3.1): `srStage` and `srEnding` written
/// on the frame they change, `srStep`, `srTime` and `srFps` once a wall second. They only report: nothing reads them back.
#[derive(Default)]
pub struct Report {
    /// egui's time (s) of the last write of the three counters.
    counted: Option<f64>,
    stage: Option<&'static str>,
    ending: Option<&'static str>,
}

impl Report {
    /// This frame's figures at egui time `now`; `stage` and `ending` are the Star panel's ids, empty when it shows none.
    pub fn frame(&mut self, now: f64, step: u64, sim_time: f64, fps: f64, stage: &'static str, ending: &'static str) {
        if body().and_then(|b| b.dataset().get("srState")).as_deref() != Some("ready") {
            return;
        }
        if self.stage != Some(stage) {
            set_data("srStage", stage);
            self.stage = Some(stage);
        }
        if self.ending != Some(ending) {
            set_data("srEnding", ending);
            self.ending = Some(ending);
        }
        if self.counted.is_none_or(|at| now - at >= 1.0) {
            set_data("srStep", &step.to_string());
            set_data("srTime", &format!("{sim_time:.3}"));
            set_data("srFps", &format!("{fps:.0}"));
            self.counted = Some(now);
        }
    }
}

/// A fatal error: `srState` "error", the message in `srError` and on the page where the loading line stood.
fn fail(message: &str, detail: &str) {
    log::error!("{message} ({detail})");
    set_data("srState", "error");
    set_data("srError", message);
    set_data("srErrorDetail", detail);
    if let Some(line) = web_sys::window().and_then(|w| w.document()).and_then(|d| d.get_element_by_id(LOADING_ID)) {
        line.set_text_content(Some(message));
        let _ = line.remove_attribute("hidden");
    }
}

/// The wasm binary's `main`: sets the state and starts the runner on the page's canvas; returns at once, the
/// browser's event loop carries on.
pub fn start() {
    console_error_panic_hook::set_once();
    set_data("srState", "loading");
    wasm_bindgen_futures::spawn_local(async {
        if let Err(detail) = run().await {
            fail(strings::get("error.no_adapter"), &detail);
        }
    });
}

async fn run() -> Result<(), String> {
    let canvas = web_sys::window()
        .and_then(|w| w.document())
        .and_then(|d| d.get_element_by_id(CANVAS_ID))
        .and_then(|e| e.dyn_into::<web_sys::HtmlCanvasElement>().ok())
        .ok_or_else(|| format!("no <canvas id=\"{CANVAS_ID}\"> on the page"))?;

    let options = eframe::WebOptions {
        wgpu_options: egui_wgpu::WgpuConfiguration {
            wgpu_setup: egui_wgpu::WgpuSetup::CreateNew(wgpu_setup()),
            ..Default::default()
        },
        ..Default::default()
    };

    eframe::WebRunner::new()
        .start(
            canvas,
            options,
            Box::new(|cc| {
                let render = cc.wgpu_render_state.as_ref().ok_or("eframe gave no wgpu render state")?;
                let info: AdapterDesc = (&render.adapter.get_info()).into();
                set_data("srAdapter", &info.to_string());
                theme::install(&cc.egui_ctx);
                // The callback runs on a lost device and on a destroyed one (the page closing): only the first is fatal.
                render.device.set_device_lost_callback(|reason, detail| {
                    if reason != wgpu::DeviceLostReason::Destroyed {
                        fail(strings::get("error.device_lost"), &detail);
                    }
                });
                Ok(Box::new(Warming::start(cc.egui_ctx.clone(), render.clone())))
            }),
        )
        .await
        .map_err(|e| e.as_string().unwrap_or_else(|| format!("{e:?}")))
}

/// The app while its pipelines compile: it draws `bg.space` until `warm` has run and `SandboxApp::new` built the world,
/// then is that app — "ready" stays the app's own first presented frame.
struct Warming {
    built: Rc<RefCell<Option<Result<SandboxApp, StartError>>>>,
    app: Option<SandboxApp>,
    /// The page's URL parameters, read when the app is built and applied before its first pass.
    query: Result<Query, String>,
}

impl Warming {
    fn start(ctx: egui::Context, render: egui_wgpu::RenderState) -> Self {
        let search = web_sys::window().and_then(|w| w.location().search().ok()).unwrap_or_default();
        let query = Query::parse(&search);
        let text = match &query {
            Ok(q) if q.stale_calibration => stale(calibration::EMBEDDED),
            _ => calibration::EMBEDDED.map(str::to_string),
        };
        let built = Rc::new(RefCell::new(None));
        let slot = built.clone();
        let warmed = warm(&render.device, &render.queue, text.as_deref());
        wasm_bindgen_futures::spawn_local(async move {
            // A rejected compile is the real build's to report: allSettled never rejects.
            let _ = JsFuture::from(warmed).await;
            *slot.borrow_mut() = Some(SandboxApp::new(&render, text.as_deref()));
            ctx.request_repaint();
        });
        Self { built, app: None, query }
    }
}

impl eframe::App for Warming {
    fn ui(&mut self, ui: &mut egui::Ui, frame: &mut eframe::Frame) {
        if self.app.is_none() {
            match self.built.borrow_mut().take() {
                Some(Ok(mut app)) => {
                    let now = ui.input(|i| i.time);
                    match std::mem::replace(&mut self.query, Ok(Query::default())).and_then(|q| app.open_with(&q, now)) {
                        Ok(()) => self.app = Some(app),
                        Err(detail) => fail(&detail, &detail),
                    }
                }
                // §4.8 [M0-D207]: a refused calibration says so; only the rest reads as a missing graphics card.
                Some(Err(StartError::Calibration(detail))) => fail(strings::get("error.calibration"), &detail),
                Some(Err(StartError::Other(detail))) => fail(strings::get("error.no_adapter"), &detail),
                None => {}
            }
        }
        if let Some(app) = &mut self.app {
            app.ui(ui, frame);
        }
    }

    fn clear_color(&self, _visuals: &egui::Visuals) -> [f32; 4] {
        BG_SPACE.to_normalized_gamma_f32()
    }
}

/// The `calibration=stale` test hook's file (§3.5 [M0-D207]): the embedded calibration with `measured.world` set to 1x1, a
/// world no build's default is, so the engine's own check (G-CAL) refuses it — on a stale shipped calibration and on a fresh
/// one alike. A file that is not JSON goes through as it is (the engine refuses it too).
fn stale(text: Option<&str>) -> Option<String> {
    let text = text?;
    let Ok(mut value) = serde_json::from_str::<serde_json::Value>(text) else {
        return Some(text.to_string());
    };
    if let Some(measured) = value.get_mut("measured").and_then(|m| m.as_object_mut()) {
        measured.insert("world".to_string(), "1x1".into());
    }
    Some(value.to_string())
}

/// Chrome's D3D12 backend compiles each sync `createComputePipeline` on the spot, one after another: the app's 73 compute
/// pipelines held its first frame 11–31 s on win-laptop (M0-D118). The warm-up builds the app's device work once
/// (`SandboxApp::dry_run`) with `createComputePipeline` shadowed on the device: each descriptor goes to
/// `createComputePipelineAsync` — compiled in parallel, the result cached by content, so the real build's identical sync
/// creations find it done (≈ 5 s for all 73, then 0.1 s) — and the dry build gets an invalid pipeline back (an entry point
/// no module has: nothing compiles twice). Its errors, and those of the bind groups made from those pipelines, stay in a
/// validation error scope. Resolves once every compile has settled.
fn warm(device: &wgpu::Device, queue: &wgpu::Queue, calibration: Option<&str>) -> Promise {
    let done = Promise::resolve(&JsValue::UNDEFINED);
    let Some(raw) = device.as_webgpu() else {
        return done;
    };
    let raw = JsValue::from(raw.clone());
    let key = JsValue::from_str("createComputePipeline");
    let (Ok(create), Ok(create_async)) = (Reflect::get(&raw, &key), Reflect::get(&raw, &"createComputePipelineAsync".into()))
    else {
        return done;
    };
    let (create, create_async) = (create.unchecked_into::<Function>(), create_async.unchecked_into::<Function>());
    let pending = Array::new();
    let shadow = {
        let (raw, pending) = (raw.clone(), pending.clone());
        Closure::<dyn FnMut(JsValue) -> JsValue>::new(move |desc: JsValue| {
            if let Ok(compiling) = create_async.call1(&raw, &desc) {
                pending.push(&compiling);
            }
            let module = Reflect::get(&desc, &"compute".into())
                .and_then(|c| Reflect::get(&c, &"module".into()))
                .unwrap_or(JsValue::UNDEFINED);
            let (invalid, compute) = (Object::new(), Object::new());
            let _ = Reflect::set(&compute, &"module".into(), &module);
            let _ = Reflect::set(&compute, &"entryPoint".into(), &"sr_warm_no_entry".into());
            let _ = Reflect::set(&invalid, &"layout".into(), &"auto".into());
            let _ = Reflect::set(&invalid, &"compute".into(), &compute);
            create.call1(&raw, &JsValue::from(invalid)).unwrap_or(JsValue::UNDEFINED)
        })
    };
    let scope = device.push_error_scope(wgpu::ErrorFilter::Validation);
    let _ = Reflect::set(&raw, &key, shadow.as_ref());
    let dry = SandboxApp::dry_run(device, queue, calibration);
    let _ = Reflect::delete_property(raw.unchecked_ref::<Object>(), &key);
    drop(scope);
    if let Err(detail) = dry {
        // The real build meets the same error and reports it.
        log::warn!("warm-up: {detail}");
    }
    Promise::all_settled(&pending)
}
