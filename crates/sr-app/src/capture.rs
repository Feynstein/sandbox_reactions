//! `--capture <script.json> --out <dir>` (m0_contrat.md §3.3): a scripted desktop session for the TV passes. The script
//! is a list of `{"id", "caption", "actions", "frames"}`; per step the driver applies the actions, lets `frames` frames
//! run, takes one screenshot through eframe's viewport command, writes `<dir>/<id>.png` with `png`, and at the end
//! `<dir>/captions.json` in review_page.py's shape (PLAYBOOK §A.4), then closes the window — exit 0.
//!
//! Only the actions that exist today are built (`pause`, `steps`, `preset`, `rung`, `slowdown`, `edge`, `tool`, `element`, `view`, `paint`, `select`, `hover`, `glow_white`, `range`, `fit`, `display_reset`, `zoom`). Every later block that builds a feature with a §3.3
//! action adds the action to `Action`, `parse_action` and the app's `apply`, and takes it off `NOT_BUILT`. A script that
//! names an action not built yet is refused before the window opens — `SR-ERROR` naming it, exit 4.
//!
//! Determinism: the app does not advance until the script's first step begins, and stands still from the pass that
//! asked for a screenshot until the PNG is written, so a capture shows the state after exactly `frames` passes of its
//! step — never a later one, whatever the machine's speed (a frame the surface could not acquire drops the request, and
//! the request is re-asked each pass until the reply arrives).

use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, PoisonError};

use eframe::egui;
use serde_json::{json, Value};
use sr_engine::scene::EdgeMode;
use sr_physics::registry::Elements;

use crate::ui::left::Tool;

/// A §3.3 action built so far.
#[derive(Clone, Debug, PartialEq)]
pub enum Action {
    /// `{"pause": true|false}`
    Pause(bool),
    /// `{"steps": n}` — n simulation steps through the real frame loop, paused or not.
    Steps(u64),
    /// `{"preset": "sun" | "massive" | "giant"}` or `{"preset": …, "at": [x, y]}` — the panel's path (§4.5): the preset's button arms it
    /// and a click on cell `at` (the world's centre when there is none) drops it (the engine's DropPreset). A drop that does not fit
    /// leaves it armed with `presets.no_room` on screen, as the window does, and the capture goes on.
    Preset { name: String, at: Option<[u32; 2]> },
    /// `{"spin": true|false}` — the panel's box «Make it spin», read at the drop: a star already dropped stays as it is.
    Spin(bool),
    /// `{"rung": k}` — the key k of the bar (§4.10): 1…9 the numbered rungs in order, 0 Max. A key past the ladder (it is cut
    /// at TOP / 1.5, §1.8.2) does nothing, as pressing it does.
    Rung(usize),
    /// `{"slowdown": true|false}` — the bar's checkbox.
    SlowDown(bool),
    /// `{"edge": "leave|bounce"}` — the bar's edge choice.
    Edge(EdgeMode),
    /// `{"tool": "brush|eraser|heat|cool"}` — the panel's tool buttons.
    Tool(Tool),
    /// `{"element": "<key>"}` — a row of the panel's element list; neutron matter is not in it.
    Element(String),
    /// `{"view": "glow|heat|element|density"}` — the panel's view buttons (F1–F4).
    View(sr_engine::render::View),
    /// `{"paint": [[x, y], …]}` — one frame of the held left button per cell, with the tool and element the panel holds.
    Paint(Vec<[u32; 2]>),
    /// `{"select": [x, y]}` — a right click on world cell (x, y): the star under it is the readout's.
    Select([u32; 2]),
    /// `{"hover": [x, y]}` — the pointer rests on world cell (x, y), as the central panel reads it each frame: the inspector
    /// reads that cell until another `hover` moves it. A cell outside the world is the pointer off the world.
    Hover([u32; 2]),
    /// `{"glow_white": K}` — the Glow view's «Full brightness at» setting, in kelvins (typed in place, so snapped and clamped as it is).
    GlowWhite(f64),
    /// `{"range": [from, to]}` — the active view's range, in kelvins (Heat) or sandbox Σ (Density), typed in place.
    Range([f64; 2]),
    /// `{"fit": true}` — the active view's «Fit to view».
    Fit,
    /// `{"display_reset": true}` — the active view's Reset.
    DisplayReset,
    /// `{"zoom": z, "at": [x, y]}` — the view at z (1 to 8) around cell (x, y), as far as the clamp lets it centre there (with
    /// `preset`'s optional `at`, the only actions of two keys).
    Zoom { z: u32, at: [u32; 2] },
}

/// §3.3's actions whose blocks have not built them: refused by name, not as unknown.
const NOT_BUILT: &[&str] = &[];

/// Most frames one step may wait: a typo of a few zeros would hang a run for hours.
const MAX_FRAMES: u64 = 100_000;
/// Passes the driver waits for a screenshot's reply before it gives up (a GPU that never answers).
const MAX_WAIT_PASSES: u32 = 1200;

pub struct Step {
    pub id: String,
    pub caption: String,
    pub actions: Vec<Action>,
    pub frames: u32,
}

/// `[A-Za-z0-9][A-Za-z0-9.-]*` (§3.3).
fn valid_id(id: &str) -> bool {
    let mut chars = id.chars();
    chars.next().is_some_and(|c| c.is_ascii_alphanumeric())
        && chars.all(|c| c.is_ascii_alphanumeric() || c == '.' || c == '-')
}

/// `[x, y]`, two whole numbers.
fn cell(value: &Value) -> Option<[u32; 2]> {
    let pair = value.as_array().filter(|p| p.len() == 2)?;
    Some([u32::try_from(pair[0].as_u64()?).ok()?, u32::try_from(pair[1].as_u64()?).ok()?])
}

fn parse_action(step: &str, value: &Value) -> Result<Action, String> {
    if let Some(zoom) = value.as_object().filter(|o| o.contains_key("zoom")) {
        let z = zoom.get("zoom").and_then(Value::as_u64).filter(|z| (1..=u64::from(crate::ui::zoom::MAX_Z)).contains(z));
        let at = zoom.get("at").and_then(cell);
        return match (z, at) {
            (Some(z), Some(at)) if zoom.len() == 2 => Ok(Action::Zoom { z: z as u32, at }),
            _ => Err(format!("step {step:?}: action \"zoom\" takes {{\"zoom\": z, \"at\": [x, y]}} with z from 1 to 8, got {value}")),
        };
    }
    if let Some(preset) = value.as_object().filter(|o| o.contains_key("preset")) {
        let name = preset.get("preset").and_then(Value::as_str).filter(|n| sr_engine::scene::PRESETS.contains(n));
        let at = preset.get("at").map(cell);
        return match (name, at) {
            (Some(n), None) if preset.len() == 1 => Ok(Action::Preset { name: n.to_string(), at: None }),
            (Some(n), Some(Some(at))) if preset.len() == 2 => Ok(Action::Preset { name: n.to_string(), at: Some(at) }),
            _ => Err(format!(
                "step {step:?}: action \"preset\" takes one of {:?}, alone or with \"at\": [x, y], got {value}",
                sr_engine::scene::PRESETS
            )),
        };
    }
    let obj = value.as_object().filter(|o| o.len() == 1).ok_or_else(|| {
        format!("step {step:?}: an action is an object with exactly one key, got {value}")
    })?;
    let (name, arg) = obj.iter().next().expect("one key");
    match name.as_str() {
        "pause" => arg
            .as_bool()
            .map(Action::Pause)
            .ok_or_else(|| format!("step {step:?}: action \"pause\" takes true or false, got {arg}")),
        "spin" => arg
            .as_bool()
            .map(Action::Spin)
            .ok_or_else(|| format!("step {step:?}: action \"spin\" takes true or false, got {arg}")),
        "steps" => arg
            .as_u64()
            .map(Action::Steps)
            .ok_or_else(|| format!("step {step:?}: action \"steps\" takes a whole number, got {arg}")),
        "rung" => arg
            .as_u64()
            .filter(|k| *k <= 9)
            .map(|k| Action::Rung(k as usize))
            .ok_or_else(|| format!("step {step:?}: action \"rung\" takes a key from 0 to 9, got {arg}")),
        "slowdown" => arg
            .as_bool()
            .map(Action::SlowDown)
            .ok_or_else(|| format!("step {step:?}: action \"slowdown\" takes true or false, got {arg}")),
        "edge" => arg
            .as_str()
            .and_then(|m| EdgeMode::parse(m).ok())
            .map(Action::Edge)
            .ok_or_else(|| format!("step {step:?}: action \"edge\" takes \"leave\" or \"bounce\", got {arg}")),
        "tool" => arg
            .as_str()
            .and_then(Tool::parse)
            .map(Action::Tool)
            .ok_or_else(|| format!("step {step:?}: action \"tool\" takes \"brush\", \"eraser\", \"heat\" or \"cool\", got {arg}")),
        "element" => {
            let elements = Elements::shipped().map_err(|e| e.to_string())?;
            let keys: Vec<&str> = elements.species().iter().filter(|s| s.paintable).map(|s| s.key.as_str()).collect();
            arg.as_str()
                .filter(|k| keys.contains(k))
                .map(|k| Action::Element(k.to_string()))
                .ok_or_else(|| format!("step {step:?}: action \"element\" takes one of {keys:?}, got {arg}"))
        }
        "view" => arg
            .as_str()
            .and_then(crate::ui::left::parse_view)
            .map(Action::View)
            .ok_or_else(|| format!("step {step:?}: action \"view\" takes \"glow\", \"heat\", \"element\" or \"density\", got {arg}")),
        "paint" => arg
            .as_array()
            .and_then(|cells| cells.iter().map(cell).collect::<Option<Vec<[u32; 2]>>>())
            .filter(|cells| !cells.is_empty())
            .map(Action::Paint)
            .ok_or_else(|| format!("step {step:?}: action \"paint\" takes a list of [x, y] cells, got {arg}")),
        "select" => cell(arg)
            .map(Action::Select)
            .ok_or_else(|| format!("step {step:?}: action \"select\" takes an [x, y] cell, got {arg}")),
        "hover" => cell(arg)
            .map(Action::Hover)
            .ok_or_else(|| format!("step {step:?}: action \"hover\" takes an [x, y] cell, got {arg}")),
        "glow_white" => arg
            .as_f64()
            .filter(|k| k.is_finite() && *k > 0.0)
            .map(Action::GlowWhite)
            .ok_or_else(|| format!("step {step:?}: action \"glow_white\" takes a positive number of kelvins, got {arg}")),
        "range" => arg
            .as_array()
            .filter(|p| p.len() == 2)
            .and_then(|p| Some([p[0].as_f64()?, p[1].as_f64()?]))
            .filter(|[from, to]| from.is_finite() && to.is_finite() && *from > 0.0 && from < to)
            .map(Action::Range)
            .ok_or_else(|| format!("step {step:?}: action \"range\" takes [from, to], two positive numbers with from < to, got {arg}")),
        "fit" => match arg.as_bool() {
            Some(true) => Ok(Action::Fit),
            _ => Err(format!("step {step:?}: action \"fit\" takes true, got {arg}")),
        },
        "display_reset" => match arg.as_bool() {
            Some(true) => Ok(Action::DisplayReset),
            _ => Err(format!("step {step:?}: action \"display_reset\" takes true, got {arg}")),
        },
        other if NOT_BUILT.contains(&other) => Err(format!(
            "step {step:?}: action {other:?} is not built yet (the block that builds its feature adds it to capture.rs)"
        )),
        other => Err(format!("step {step:?}: unknown action {other:?}")),
    }
}

/// The script's text → its steps, or the first thing wrong with it.
pub fn parse(text: &str) -> Result<Vec<Step>, String> {
    let value: Value = serde_json::from_str(text).map_err(|e| format!("not JSON ({e})"))?;
    let list = value.as_array().ok_or("not a list of steps")?;
    if list.is_empty() {
        return Err("the script has no step".into());
    }
    let mut steps: Vec<Step> = Vec::new();
    for (i, item) in list.iter().enumerate() {
        let obj = item.as_object().ok_or_else(|| format!("step {i}: not an object"))?;
        if let Some(key) = obj.keys().find(|k| !["id", "caption", "actions", "frames"].contains(&k.as_str())) {
            return Err(format!("step {i}: unknown key {key:?}"));
        }
        let id = obj.get("id").and_then(Value::as_str).ok_or_else(|| format!("step {i}: \"id\" is missing"))?;
        if !valid_id(id) {
            return Err(format!("step {i}: id {id:?} does not match [A-Za-z0-9][A-Za-z0-9.-]*"));
        }
        if steps.iter().any(|s| s.id == id) {
            return Err(format!("step {i}: id {id:?} is used twice"));
        }
        let caption = obj
            .get("caption")
            .and_then(Value::as_str)
            .ok_or_else(|| format!("step {id:?}: \"caption\" is missing"))?;
        let actions = match obj.get("actions") {
            None => Vec::new(),
            Some(v) => v
                .as_array()
                .ok_or_else(|| format!("step {id:?}: \"actions\" is not a list"))?
                .iter()
                .map(|a| parse_action(id, a))
                .collect::<Result<_, _>>()?,
        };
        let frames = match obj.get("frames") {
            None => 1,
            Some(v) => v
                .as_u64()
                .filter(|n| (1..=MAX_FRAMES).contains(n))
                .ok_or_else(|| format!("step {id:?}: \"frames\" is a whole number from 1 to {MAX_FRAMES}, got {v}"))?,
        };
        steps.push(Step { id: id.into(), caption: caption.into(), actions, frames: frames as u32 });
    }
    Ok(steps)
}

/// How a run ended, shared with `run` once the window has closed.
#[derive(Default)]
pub struct Outcome {
    pub done: bool,
    pub error: Option<String>,
}

/// The tag a screenshot request carries, so its reply is told from the presented-frame probe's.
struct Tag(usize);

enum Phase {
    /// The step's actions are not applied yet.
    Pending,
    /// Frames still to run, this pass included.
    Counting(u32),
    /// The screenshot is asked for; the app stands still until it arrives.
    Waiting(u32),
    Finished,
}

pub struct Driver {
    steps: Vec<Step>,
    out: PathBuf,
    script_name: String,
    index: usize,
    phase: Phase,
    captions: Vec<Value>,
    outcome: Arc<Mutex<Outcome>>,
    /// The status bar's text as the step's last frame drew it, printed with the step's PNG.
    status_line: String,
}

/// What the app does at the top of a pass.
pub struct Begin {
    pub actions: Vec<Action>,
    /// The simulation does not advance this pass.
    pub frozen: bool,
}

impl Driver {
    pub fn new(steps: Vec<Step>, script: &Path, out: PathBuf, outcome: Arc<Mutex<Outcome>>) -> Self {
        let script_name = script.file_name().map_or_else(|| "script.json".into(), |n| n.to_string_lossy().into_owned());
        Self { steps, out, script_name, index: 0, phase: Phase::Pending, captions: Vec::new(), outcome, status_line: String::new() }
    }

    /// The app could not do a step's action: the run fails with `message`, exit 3.
    pub fn abort(&mut self, ctx: &egui::Context, message: String) {
        let id = self.steps[self.index].id.clone();
        self.fail(ctx, format!("capture {id:?}: {message}"));
    }

    fn fail(&mut self, ctx: &egui::Context, message: String) {
        self.outcome.lock().unwrap_or_else(PoisonError::into_inner).error = Some(message);
        self.phase = Phase::Finished;
        ctx.send_viewport_cmd(egui::ViewportCommand::Close);
    }

    fn request(&self, ctx: &egui::Context) {
        ctx.send_viewport_cmd(egui::ViewportCommand::Screenshot(egui::UserData::new(Tag(self.index))));
    }

    /// The top of a pass. `presented`: the app's first frame has reached the screen (nothing starts before it).
    pub fn begin(&mut self, ctx: &egui::Context, presented: bool) -> Begin {
        let mut begin = Begin { actions: Vec::new(), frozen: true };
        if !presented {
            return begin;
        }
        if let Phase::Waiting(waited) = self.phase {
            let reply = ctx.input(|i| {
                i.raw.events.iter().find_map(|e| match e {
                    egui::Event::Screenshot { user_data, image, .. }
                        if user_data.data.as_ref().and_then(|d| d.downcast_ref::<Tag>()).is_some_and(|t| t.0 == self.index) =>
                    {
                        Some(image.clone())
                    }
                    _ => None,
                })
            });
            match reply {
                Some(image) => {
                    if let Err(e) = self.save(ctx, &image) {
                        self.fail(ctx, e);
                        return begin;
                    }
                }
                None if waited >= MAX_WAIT_PASSES => {
                    let id = self.steps[self.index].id.clone();
                    self.fail(ctx, format!("capture {id:?}: no screenshot came back in {MAX_WAIT_PASSES} passes"));
                    return begin;
                }
                None => {
                    // Still asking: a frame that could not acquire its texture dropped the request.
                    self.phase = Phase::Waiting(waited + 1);
                    self.request(ctx);
                    return begin;
                }
            }
        }
        match self.phase {
            Phase::Pending => {
                let step = &self.steps[self.index];
                begin.actions = step.actions.clone();
                self.phase = Phase::Counting(step.frames);
                begin.frozen = false;
            }
            Phase::Counting(_) => begin.frozen = false,
            Phase::Waiting(_) | Phase::Finished => {}
        }
        begin
    }

    /// The bottom of a pass: count it, and ask for the screenshot after the step's last frame. `status_line` is the status
    /// bar's text as this pass drew it.
    pub fn end(&mut self, ctx: &egui::Context, status_line: &str) {
        if let Phase::Counting(left) = self.phase {
            if left <= 1 {
                self.status_line = status_line.to_string();
                self.phase = Phase::Waiting(0);
                self.request(ctx);
            } else {
                self.phase = Phase::Counting(left - 1);
            }
        }
    }

    fn save(&mut self, ctx: &egui::Context, image: &egui::ColorImage) -> Result<(), String> {
        let step = &self.steps[self.index];
        let [w, h] = image.size;
        let file = format!("{}.png", step.id);
        let rgb: Vec<u8> = image.pixels.iter().flat_map(|c| [c.r(), c.g(), c.b()]).collect();
        write_png(&self.out.join(&file), w as u32, h as u32, &rgb)
            .map_err(|e| format!("capture {:?}: cannot write {file} ({e})", step.id))?;
        println!("SR-CAPTURE {} {file} {w}x{h}", step.id);
        println!("SR-CAPTURE-STATUS {} {}", step.id, self.status_line);
        self.captions.push(json!({
            "id": step.id,
            "file": file,
            "route": "desktop",
            "path": self.script_name,
            "state": step.id,
            "viewport": format!("{w}x{h}"),
            "overflow": false,
            "caption": step.caption,
            "flag": false,
        }));
        self.index += 1;
        if self.index < self.steps.len() {
            self.phase = Phase::Pending;
            return Ok(());
        }
        let text = serde_json::to_string_pretty(&self.captions).expect("captions serialise") + "\n";
        write_atomic(&self.out.join("captions.json"), text.as_bytes())
            .map_err(|e| format!("cannot write captions.json ({e})"))?;
        println!("SR-CAPTURE DONE {} {}", self.captions.len(), self.out.display());
        self.outcome.lock().unwrap_or_else(PoisonError::into_inner).done = true;
        self.phase = Phase::Finished;
        ctx.send_viewport_cmd(egui::ViewportCommand::Close);
        Ok(())
    }
}

fn write_png(path: &Path, w: u32, h: u32, rgb: &[u8]) -> Result<(), Box<dyn std::error::Error>> {
    let file = std::io::BufWriter::new(std::fs::File::create(path)?);
    let mut encoder = png::Encoder::new(file, w, h);
    encoder.set_color(png::ColorType::Rgb);
    encoder.set_depth(png::BitDepth::Eight);
    encoder.write_header()?.write_image_data(rgb)?;
    Ok(())
}

fn write_atomic(path: &Path, bytes: &[u8]) -> std::io::Result<()> {
    let tmp = path.with_extension("json.tmp");
    std::fs::write(&tmp, bytes)?;
    std::fs::rename(&tmp, path)
}

/// Reads and checks the script, and makes `out` (a probe file proves it can be written) — before any window opens.
pub fn prepare(script: &Path, out: &Path) -> Result<Vec<Step>, String> {
    let text = std::fs::read_to_string(script).map_err(|e| format!("--capture {}: cannot read ({e})", script.display()))?;
    let steps = parse(&text).map_err(|e| format!("--capture {}: {e}", script.display()))?;
    std::fs::create_dir_all(out).map_err(|e| format!("--out {}: cannot create ({e})", out.display()))?;
    let probe = out.join(".capture-probe");
    std::fs::write(&probe, b"").map_err(|e| format!("--out {}: cannot write ({e})", out.display()))?;
    let _ = std::fs::remove_file(probe);
    Ok(steps)
}
