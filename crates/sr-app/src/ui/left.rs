//! The left panel's tools (m0_contrat.md §1.12, §4.2, §4.4, §4.10; M0-T89): Brush, Eraser, Heat and Cool, the brush size, and
//! the nine paintable elements, the three presets (§4.5, M0-T90) and the four views (§4.2, M0-T91), as a view model. `Tools` is the state (the selected tool, element and radius); `view` says what
//! the panel shows; `Command` is what a click or a key asks of the state and `Tools::apply` does it, so the window, the keys
//! and the scripted captures all go through the same door. `frame_edit` is the edit one frame of the held button queues — one
//! per frame, never one per mouse event — and `Hold` its strength, the frame's wall-clock share (M0-D262). The egui layer (desktop.rs) draws the `LeftPanel` as given.

use eframe::egui;
use sr_engine::render::View;
use sr_engine::scene::{cloud_shape, SPIN_SHARE};
use sr_engine::state::WorldConfig;
use sr_engine::step::edit::{Edit, RADIUS};
use sr_physics::registry::Elements;

use crate::strings;

/// The brush size a new world starts with (§4.4).
pub const DEFAULT_RADIUS: u32 = 8;
/// What `[` and `]` change the radius by (§4.10).
pub const RADIUS_STEP: u32 = 2;

/// The four tools of §4.2, in the panel's order.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Tool {
    Brush,
    Eraser,
    Heat,
    Cool,
}

impl Tool {
    pub const ALL: [Tool; 4] = [Tool::Brush, Tool::Eraser, Tool::Heat, Tool::Cool];

    /// The §4.1 key of the tool's label.
    fn label_key(self) -> &'static str {
        match self {
            Tool::Brush => "tools.brush",
            Tool::Eraser => "tools.eraser",
            Tool::Heat => "tools.heat",
            Tool::Cool => "tools.cool",
        }
    }

    /// The tool a capture's `{"tool": …}` names (§3.3).
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    pub fn parse(name: &str) -> Option<Tool> {
        Some(match name {
            "brush" => Tool::Brush,
            "eraser" => Tool::Eraser,
            "heat" => Tool::Heat,
            "cool" => Tool::Cool,
            _ => return None,
        })
    }
}

/// What a control of the panel (or a key) asks of the tools.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Command {
    /// A tool button, B, E, H or C.
    SelectTool(Tool),
    /// An element row: the species id (§1.5).
    SelectElement(usize),
    /// The slider: the radius asked for, cut to 1–40.
    SetRadius(u32),
    /// `[`.
    Smaller,
    /// `]`.
    Larger,
}

/// The tools' state: what the left button does and where.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Tools {
    tool: Tool,
    species: usize,
    radius: u32,
    /// The species ids the element list offers, in the registry's order — never neutron matter (§4.2).
    paintable: Vec<usize>,
}

impl Tools {
    /// A new world's tools: the Brush, Hydrogen (B2: «Paint hydrogen gas with the brush») and 8 cells.
    pub fn new(elements: &Elements) -> Tools {
        let paintable: Vec<usize> =
            elements.species().iter().enumerate().filter(|(_, s)| s.paintable).map(|(id, _)| id).collect();
        Tools { tool: Tool::Brush, species: paintable.first().copied().unwrap_or(0), radius: DEFAULT_RADIUS, paintable }
    }

    pub fn tool(&self) -> Tool {
        self.tool
    }

    #[cfg(test)]
    pub fn species(&self) -> usize {
        self.species
    }

    #[cfg(test)]
    pub fn radius(&self) -> u32 {
        self.radius
    }

    /// The species id of the element a capture's `{"element": "<key>"}` names, if it is in the list.
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    pub fn species_of(&self, elements: &Elements, key: &str) -> Option<usize> {
        elements.index_of(key).filter(|id| self.paintable.contains(id))
    }

    /// Does what `command` asks. An element outside the list (neutron matter) is never selected; the radius stays in 1–40.
    pub fn apply(&mut self, command: Command) {
        let (lo, hi) = (*RADIUS.start(), *RADIUS.end());
        match command {
            Command::SelectTool(tool) => self.tool = tool,
            Command::SelectElement(id) if self.paintable.contains(&id) => self.species = id,
            Command::SelectElement(_) => {}
            Command::SetRadius(r) => self.radius = r.clamp(lo, hi),
            Command::Smaller => self.radius = self.radius.saturating_sub(RADIUS_STEP).clamp(lo, hi),
            Command::Larger => self.radius = (self.radius + RADIUS_STEP).clamp(lo, hi),
        }
    }
}

/// The four views in the panel's order; F1–F4 pick them the same way (§4.10).
pub const VIEWS: [View; 4] = [View::Glow, View::Heat, View::Element, View::Density];

/// The §4.1 key of a view's label.
fn view_label_key(view: View) -> &'static str {
    match view {
        View::Glow => "views.glow",
        View::Heat => "views.heat",
        View::Element => "views.element",
        View::Density => "views.density",
    }
}

/// The view a capture's `{"view": …}` names (§3.3).
#[cfg_attr(target_arch = "wasm32", allow(dead_code))]
pub fn parse_view(name: &str) -> Option<View> {
    Some(match name {
        "glow" => View::Glow,
        "heat" => View::Heat,
        "element" => View::Element,
        "density" => View::Density,
        _ => return None,
    })
}

/// What a view button or F1–F4 asks of the views.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ViewCommand {
    Select(View),
}

/// The active view the renderer draws (§1.11): Glow at first. Apart from `Tools` — a switch touches neither the brush nor the element.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Views {
    view: View,
}

impl Default for Views {
    fn default() -> Views {
        Views { view: View::Glow }
    }
}

impl Views {
    pub fn active(&self) -> View {
        self.view
    }

    pub fn apply(&mut self, command: ViewCommand) {
        match command {
            ViewCommand::Select(view) => self.view = view,
        }
    }
}

/// How long `presets.no_room` stays under the world (§4.5).
pub const NO_ROOM_SECONDS: f64 = 3.0;

/// The three presets of §2.10, in the panel's order.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Preset {
    Sun,
    Massive,
    Giant,
}

impl Preset {
    pub const ALL: [Preset; 3] = [Preset::Sun, Preset::Massive, Preset::Giant];

    /// The engine's name for the preset (`scene::PRESETS`).
    pub fn name(self) -> &'static str {
        match self {
            Preset::Sun => "sun",
            Preset::Massive => "massive",
            Preset::Giant => "giant",
        }
    }

    /// The preset a capture's `{"preset": …}` or the engine's name stands for.
    #[cfg_attr(target_arch = "wasm32", allow(dead_code))]
    pub fn parse(name: &str) -> Option<Preset> {
        Preset::ALL.into_iter().find(|p| p.name() == name)
    }

    fn label_key(self) -> &'static str {
        match self {
            Preset::Sun => "presets.sun",
            Preset::Massive => "presets.massive",
            Preset::Giant => "presets.giant",
        }
    }

    fn note_key(self) -> &'static str {
        match self {
            Preset::Sun => "presets.sun_note",
            Preset::Massive => "presets.massive_note",
            Preset::Giant => "presets.giant_note",
        }
    }
}

/// What a preset button or Esc asks of the presets (§4.5, §4.10).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PresetCommand {
    /// A preset button: arms it (a second press on the armed one keeps it armed).
    Arm(Preset),
    /// Esc.
    Disarm,
    /// The box «Make it spin», ticked or not (m1_contrat.md §1.9).
    Spin(bool),
}

/// The presets' state: the armed one, the refusal under the world while it lasts, and the spin box.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Presets {
    armed: Option<Preset>,
    /// The egui time (s) `presets.no_room` stops showing at.
    refused_until: Option<f64>,
    /// The box «Make it spin»: off when the game starts, and only the box changes it (m1_contrat.md §1.9).
    spin: bool,
}

impl Presets {
    pub fn armed(&self) -> Option<Preset> {
        self.armed
    }

    /// β of the next drop (m1_contrat.md §1.9): the game's one strength with the box ticked, none without it. Read at the
    /// click that drops the star, so the box may be ticked after the preset is picked.
    pub fn spin_share(&self) -> f64 {
        if self.spin {
            SPIN_SHARE
        } else {
            0.0
        }
    }

    /// Does what `command` asks. Arming or disarming takes the old refusal off the screen; the box leaves both as they are.
    pub fn apply(&mut self, command: PresetCommand) {
        let armed = match command {
            PresetCommand::Arm(preset) => Some(preset),
            PresetCommand::Disarm => None,
            PresetCommand::Spin(on) => {
                self.spin = on;
                return;
            }
        };
        self.armed = armed;
        self.refused_until = None;
    }

    /// The armed preset was dropped: the click is spent.
    pub fn placed(&mut self) {
        self.armed = None;
        self.refused_until = None;
    }

    /// The engine refused the drop for lack of room, at egui time `now`: the preset stays armed for another click, and
    /// `presets.no_room` shows for [`NO_ROOM_SECONDS`].
    pub fn refused(&mut self, now: f64) {
        self.refused_until = Some(now + NO_ROOM_SECONDS);
    }

    /// The lines under the world at egui time `now` (§4.2, §4.5): `presets.place_hint` while a preset is armed, then
    /// `presets.no_room` for 3 s after a refusal.
    pub fn notices(&self, now: f64) -> Vec<String> {
        let mut lines = Vec::new();
        if self.armed.is_some() {
            lines.push(strings::get("presets.place_hint").to_string());
        }
        if self.refused_until.is_some_and(|until| now < until) {
            lines.push(strings::get("presets.no_room").to_string());
        }
        lines
    }
}

/// The cloud of a preset of `mass` (sandbox units): the radius, in cells, the engine lays it out with (§2.10: 40 cells per
/// √Sun-mass, capped at 150). The outline under the cursor is drawn at this radius and the engine refuses the drop by the
/// same cloud (`Edit::drop_preset` reads `scene::cloud_shape` too), so what the outline shows is what has to fit.
pub fn cloud_radius(mass: f64) -> f64 {
    cloud_shape(mass).a
}

/// The cloud's outline over the world: the centre of `cell` and `radius` cells, in screen points.
pub fn cloud_outline(rect: egui::Rect, world: WorldConfig, cell: [u32; 2], radius: f64) -> (egui::Pos2, f32) {
    let scale = rect.width() / world.width as f32;
    let centre = rect.min + egui::vec2(cell[0] as f32 + 0.5, cell[1] as f32 + 0.5) * scale;
    (centre, radius as f32 * scale)
}

/// A button: the text on it, and what it sends.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ToolButton {
    pub label: String,
    pub command: Command,
    /// The selected tool is drawn in `accent` (§4.2).
    pub selected: bool,
}

/// `tools.brush_size` with its slider.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct SizeSlider {
    pub label: String,
    pub value: u32,
    pub min: u32,
    pub max: u32,
}

/// `tools.heading`, Brush, Eraser, Heat, Cool, and the size slider.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ToolsSection {
    pub heading: String,
    pub buttons: Vec<ToolButton>,
    pub size: SizeSlider,
}

/// One row of the element list: its swatch (§1.5's colour) and name.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ElementRow {
    pub label: String,
    pub swatch: [u8; 3],
    pub command: Command,
    pub selected: bool,
}

/// `tools.element_heading` and the paintable elements.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ElementsSection {
    pub heading: String,
    pub rows: Vec<ElementRow>,
}

/// One preset button: its name and its note (the mass and the ending it reaches, §4.5), the armed one in `accent`.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct PresetButton {
    pub label: String,
    pub note: String,
    pub command: PresetCommand,
    pub armed: bool,
}

/// `presets.spin`, its note under it, and whether it is ticked (m1_contrat.md §1.9).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct SpinBox {
    pub label: String,
    pub note: String,
    pub ticked: bool,
}

/// `presets.heading`, the spin box and the three buttons.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct PresetsSection {
    pub heading: String,
    pub spin: SpinBox,
    pub buttons: Vec<PresetButton>,
}

/// One view button, the active one in `accent` (§4.2).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ViewButton {
    pub label: String,
    pub command: ViewCommand,
    pub selected: bool,
}

/// `views.heading` and the four buttons.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ViewsSection {
    pub heading: String,
    pub buttons: Vec<ViewButton>,
}

/// The panel, top to bottom (§4.2).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct LeftPanel {
    pub tools: ToolsSection,
    pub elements: ElementsSection,
    pub presets: PresetsSection,
    pub views: ViewsSection,
}

/// The panel as the tools, the presets and the views stand.
pub fn view(tools: &Tools, presets: &Presets, views: &Views, elements: &Elements) -> LeftPanel {
    let buttons = Tool::ALL
        .iter()
        .map(|&tool| ToolButton {
            label: strings::get(tool.label_key()).to_string(),
            command: Command::SelectTool(tool),
            selected: tool == tools.tool,
        })
        .collect();
    let rows = tools
        .paintable
        .iter()
        .map(|&id| {
            let species = &elements.species()[id];
            ElementRow {
                label: strings::get(&format!("element.{}", species.key)).to_string(),
                swatch: species.color,
                command: Command::SelectElement(id),
                selected: id == tools.species,
            }
        })
        .collect();
    LeftPanel {
        tools: ToolsSection {
            heading: strings::get("tools.heading").to_string(),
            buttons,
            size: SizeSlider {
                label: strings::get("tools.brush_size").to_string(),
                value: tools.radius,
                min: *RADIUS.start(),
                max: *RADIUS.end(),
            },
        },
        elements: ElementsSection { heading: strings::get("tools.element_heading").to_string(), rows },
        presets: PresetsSection {
            heading: strings::get("presets.heading").to_string(),
            spin: SpinBox {
                label: strings::get("presets.spin").to_string(),
                note: strings::get("presets.spin_note").to_string(),
                ticked: presets.spin,
            },
            buttons: Preset::ALL
                .iter()
                .map(|&preset| PresetButton {
                    label: strings::get(preset.label_key()).to_string(),
                    note: strings::get(preset.note_key()).to_string(),
                    command: PresetCommand::Arm(preset),
                    armed: presets.armed == Some(preset),
                })
                .collect(),
        },
        views: ViewsSection {
            heading: strings::get("views.heading").to_string(),
            buttons: VIEWS
                .iter()
                .map(|&v| ViewButton {
                    label: strings::get(view_label_key(v)).to_string(),
                    command: ViewCommand::Select(v),
                    selected: v == views.view,
                })
                .collect(),
        },
    }
}

/// The command a key sends (§4.10), none for a key the panel does not bind.
pub fn key_command(key: egui::Key) -> Option<Command> {
    use egui::Key;
    Some(match key {
        Key::B => Command::SelectTool(Tool::Brush),
        Key::E => Command::SelectTool(Tool::Eraser),
        Key::H => Command::SelectTool(Tool::Heat),
        Key::C => Command::SelectTool(Tool::Cool),
        Key::OpenBracket => Command::Smaller,
        Key::CloseBracket => Command::Larger,
        _ => return None,
    })
}

/// The command F1–F4 send (§4.10).
pub fn view_key_command(key: egui::Key) -> Option<ViewCommand> {
    use egui::Key;
    Some(ViewCommand::Select(match key {
        Key::F1 => View::Glow,
        Key::F2 => View::Heat,
        Key::F3 => View::Element,
        Key::F4 => View::Density,
        _ => return None,
    }))
}

/// The command Esc sends (§4.10): it disarms a preset, and nothing else is the presets' key.
pub fn preset_key_command(key: egui::Key) -> Option<PresetCommand> {
    (key == egui::Key::Escape).then_some(PresetCommand::Disarm)
}

/// The frames a held tool's strength is counted in per second (§0.5 [M0-D262]: `paint_sigma`, `heat_factor` and `cool_factor`
/// act per 1/60 s held, whatever the frame rate).
pub const HOLD_RATE: f64 = 60.0;
/// The most wall time one drawn frame counts for: a stall (a frame drawn late, the window dragged) counts this and no more.
pub const HOLD_STALL_S: f64 = 0.1;
/// What a held Heat or Cool stands for, of the frame's share (m1_contrat.md §1.2): a quarter of M0's strength.
pub const HEAT_COOL_STRENGTH: f32 = 0.25;

/// The share the app hands the engine for `tool`'s held edit (m1_contrat.md §1.2): Heat's and Cool's cut to
/// [`HEAT_COOL_STRENGTH`], the Brush's and the Eraser's as they are. Applied where the edit is handed over and nowhere
/// else: [`Hold`] counts in M0's units, so a refused share is owed in them and is never cut twice.
pub fn engine_share(tool: Tool, share: f32) -> f32 {
    match tool {
        Tool::Heat | Tool::Cool => share * HEAT_COOL_STRENGTH,
        Tool::Brush | Tool::Eraser => share,
    }
}

/// The held button's clock (§0.5 [M0-D262]): the share, in 1/60-s frames, that each drawn frame's edit stands for — the first
/// frame of a press one (a tap is one 60-Hz frame at any rate), each later frame its wall-clock Δ since the last × 60,
/// clamped at [`HOLD_STALL_S`]. A share the engine refused (its queue full) is owed to the next frame of the same press, so
/// a hold's total follows its wall time on a 30-Hz, a 60-Hz and a 390-Hz screen alike. And the path's (§0.5 [M0-D277]): the
/// cell the press's last landed edit stood on, which this frame's edit sweeps from ([`Hold::stroke_from`]), so a fast stroke
/// leaves no gap between frames — from the cell the press went down on to the one it came up on (§0.5 [M0-D293],
/// [`Hold::stroke`]), the path cut at the world's edge (m1_contrat.md §1.1).
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Hold {
    last: Option<f64>,
    owed: f32,
    /// Where the next frame's path starts when the pointer was on the world: the cell of the last landed edit.
    cell: Option<[u32; 2]>,
    /// Where it starts when the pointer was off the world (§1.1): that point, on screen.
    outside: Option<egui::Pos2>,
    /// Where this frame's pointer stands if off the world, taken as the next start once the frame's edit lands.
    leaving: Option<egui::Pos2>,
    /// A press of the world's or the margin's is down.
    on: bool,
}

/// How this pass drew the window's centre: what says whether a press is the world's, and where its path meets the edge
/// (m1_contrat.md §1.1).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Centre {
    /// The centre between the bars and the side panels.
    pub area: egui::Rect,
    /// The world's place at z = 1, the viewport the zoomed image is clipped to.
    pub viewport: egui::Rect,
    /// The zoomed world's rectangle ([`crate::ui::zoom::Zoom::image`]).
    pub image: egui::Rect,
    pub world: WorldConfig,
    /// Where Glow's colour bar takes its own press; none in another view.
    pub colour_bar: Option<egui::Rect>,
    /// egui gave the button's press to that bar (a press just off it is its own too).
    pub colour_bar_held: bool,
}

impl Centre {
    /// The cell under `pos` as the world is drawn, none off it — [`crate::ui::zoom::Zoom::cell_at`]'s answer.
    pub fn cell(&self, pos: egui::Pos2) -> Option<[u32; 2]> {
        if !self.viewport.contains(pos) || pos.x >= self.viewport.max.x || pos.y >= self.viewport.max.y {
            return None;
        }
        cell_at(pos, self.image, self.world)
    }

    fn at(&self, pos: egui::Pos2) -> At {
        At { pos, cell: self.cell(pos) }
    }

    /// Whether a press that went down at `pos` paints (§1.1): on the world, or on the margin round it — never a bar, a side
    /// panel or Glow's colour bar.
    fn takes(&self, pos: egui::Pos2) -> bool {
        let on_bar = self.colour_bar_held || self.colour_bar.is_some_and(|bar| bar.contains(pos));
        self.cell(pos).is_some() || (self.area.contains(pos) && !on_bar)
    }

    /// The side of a cell on screen.
    fn cell_points(&self) -> f32 {
        self.image.width() / self.world.width as f32
    }

    /// The middle of `cell` on screen.
    fn middle(&self, cell: [u32; 2]) -> egui::Pos2 {
        self.image.min + egui::vec2(cell[0] as f32 + 0.5, cell[1] as f32 + 0.5) * self.cell_points()
    }

    /// The first and last cells of the part of the segment `a` → `b` that lies over the world as drawn, none where it does not
    /// cross it (Liang–Barsky).
    fn crossing(&self, a: egui::Pos2, b: egui::Pos2) -> Option<([u32; 2], [u32; 2])> {
        // The viewport's far edges are off the world: the cut stops just short of them, past `cell_at`'s slip.
        let inset = 2.0 * CELL_EDGE_SLIP * self.cell_points();
        let (min, max) = (self.viewport.min, self.viewport.max - egui::vec2(inset, inset));
        let d = b - a;
        let (mut enter, mut leave) = (0.0_f32, 1.0_f32);
        for (p, q) in [(-d.x, a.x - min.x), (d.x, max.x - a.x), (-d.y, a.y - min.y), (d.y, max.y - a.y)] {
            if p == 0.0 {
                if q < 0.0 {
                    return None;
                }
            } else if p < 0.0 {
                enter = enter.max(q / p);
            } else {
                leave = leave.min(q / p);
            }
        }
        if enter > leave {
            return None;
        }
        // The clamp takes out the rounding of the cut point, never more.
        let cell = |t: f32| {
            let pos = a + d * t;
            self.cell(egui::pos2(pos.x.clamp(min.x, max.x), pos.y.clamp(min.y, max.y)))
        };
        cell(enter).zip(cell(leave))
    }
}

/// Where the pointer stood: the screen point, and the world cell under it, none off the world.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct At {
    pub pos: egui::Pos2,
    pub cell: Option<[u32; 2]>,
}

/// What the left button did in one pass, for a press of the world's or the margin's.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Button {
    /// Where the pass's last press went down.
    pub pressed: Option<At>,
    /// The button is still down at the pass's end.
    pub down: bool,
    /// Where the pointer stands, the button still down; none while egui knows no position.
    pub held: Option<At>,
    /// Where the button came up, no press after it.
    pub released: Option<At>,
}

impl Button {
    /// The pass's left button over the window's `centre`. The press and the release are read from the pass's own events: egui
    /// keeps a press's origin only until its release, calls no drag shorter than a pass anything, and gives a press to one
    /// widget alone, so the margin's is told by where it went down. A press that is not the world's gives nothing, ending
    /// any stroke before it. Nothing but the Clear dialog (the caller's to ask) lies over the world.
    pub fn of(ctx: &egui::Context, centre: &Centre) -> Button {
        let (pressed, released, down, at) = ctx.input(|i| {
            let (mut pressed, mut released) = (None, None);
            for event in &i.events {
                if let egui::Event::PointerButton { pos, button: egui::PointerButton::Primary, pressed: down, .. } = event {
                    (pressed, released) = if *down { (Some(*pos), None) } else { (pressed, Some(*pos)) };
                }
            }
            (pressed, released, i.pointer.primary_down(), i.pointer.interact_pos())
        });
        if pressed.is_some_and(|pos| !centre.takes(pos)) {
            return Button::default();
        }
        let on_centre = |pos| centre.at(pos);
        Button { pressed: pressed.map(on_centre), down, held: at.filter(|_| down).map(on_centre), released: released.map(on_centre) }
    }
}

/// One frame's edit of a press (§0.5 [M0-D277], [M0-D293]): the tool swept from `from` to `to`, a still disk where they are
/// one, standing for `share` 1/60-s frames of the hold.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Stroke {
    pub from: [u32; 2],
    pub to: [u32; 2],
    pub share: f32,
}

impl Hold {
    /// The edit this pass's `button` asks for at egui time `now`, none when the press paints nothing (§0.5 [M0-D293],
    /// m1_contrat.md §1.1): a press's first frame sweeps from where it went down, each later one from the last landed cell —
    /// or from the point off the world the pointer stood at — and the frame it comes up in to the release, with that frame's
    /// share; only the part of that path over the world, none of it giving no edit, no share and nothing owed. Nothing in the
    /// release frame if the pointer has not left the last landed cell, as a still press ends. A press and its release in one
    /// pass sweep press → release, one share. A release ends the press, landed or not.
    pub fn stroke(&mut self, now: f64, button: Button, centre: &Centre) -> Option<Stroke> {
        self.leaving = None;
        if let Some(press) = button.pressed {
            *self = Hold { cell: press.cell, outside: press.cell.is_none().then_some(press.pos), on: true, ..Hold::default() };
        }
        let tail = button.released.filter(|up| button.pressed.is_some() || up.cell.is_none() || up.cell != self.cell);
        let Some(end) = button.held.or(tail).filter(|_| self.on) else {
            if button.down && self.on {
                // No position this pass: the press goes on, and the next point is where it comes back.
                *self = Hold { outside: self.outside, on: true, ..Hold::default() };
            } else {
                *self = Hold::default();
            }
            return None;
        };
        let start = self.outside.or(self.cell.map(|c| centre.middle(c)));
        let path = match (self.cell, end.cell) {
            (Some(_), Some(to)) => Some((self.stroke_from(to), to)),
            _ => centre.crossing(start.unwrap_or(end.pos), end.pos),
        };
        let stroke = match path {
            Some((from, to)) => {
                if self.outside.is_some() {
                    // A frame that lands after the pointer was off the world is a first frame.
                    self.last = None;
                }
                let share = self.frame(now, true)?;
                self.leaving = end.cell.is_none().then_some(end.pos);
                Some(Stroke { from, to, share })
            }
            None => {
                *self = Hold { outside: Some(end.pos), on: true, ..Hold::default() };
                None
            }
        };
        if button.held.is_none() {
            *self = Hold::default();
        }
        stroke
    }

    /// This frame's share at egui time `now` (seconds) with the left button `down` on the world; none when it is not, which
    /// ends the press.
    pub fn frame(&mut self, now: f64, down: bool) -> Option<f32> {
        if !down {
            *self = Hold::default();
            return None;
        }
        let share = match self.last {
            None => 1.0,
            Some(last) => (now - last).clamp(0.0, HOLD_STALL_S) * HOLD_RATE,
        };
        self.last = Some(now);
        Some(share as f32 + std::mem::take(&mut self.owed))
    }

    /// The engine refused the edit of this frame's `share`: it is owed to the next frame of the press, if it has one.
    pub fn refused(&mut self, share: f32) {
        if self.last.is_some() {
            self.owed = share;
        }
    }

    /// Where this frame's edit on `cell` sweeps from (§0.5 [M0-D277]): the cell of the press's last landed edit, before
    /// one the cell the press went down on ([`Hold::stroke`]), or `cell` itself where neither is known (the pointer came back
    /// into the world with the button down) — a still disk, as a tap and a still pointer paint.
    pub fn stroke_from(&self, cell: [u32; 2]) -> [u32; 2] {
        self.cell.unwrap_or(cell)
    }

    /// The engine took this frame's edit on `cell`: the next frame sweeps from it. A refused edit leaves the last cell, so the
    /// next frame's stroke covers the refused frame's path too; a release forgets it ([`Hold::frame`]).
    pub fn landed(&mut self, cell: [u32; 2]) {
        if self.last.is_some() {
            self.outside = self.leaving.take();
            self.cell = self.outside.is_none().then_some(cell);
        }
    }
}

/// The edit one frame asks for (§1.12): `cell` is the world cell under the pointer while the left button is held, none when it
/// is not. The window calls this once per frame, so the held button queues one edit per frame whatever the mouse sends, its
/// strength the frame's [`Hold`] share.
pub fn frame_edit(tools: &Tools, cell: Option<[u32; 2]>) -> Option<Edit> {
    let cell = cell?;
    let radius = tools.radius;
    Some(match tools.tool {
        Tool::Brush => Edit::Paint { cell, radius, species: tools.species },
        Tool::Eraser => Edit::Erase { cell, radius },
        Tool::Heat => Edit::Heat { cell, radius },
        Tool::Cool => Edit::Cool { cell, radius },
    })
}

/// How far short of a cell's edge, in cells, the pointer still reads that cell (M0-D294): a pixel on the edge, its position
/// rounded to f32 in points, lands up to 0.0004 of a cell under it. No whole pixel lies this close without being on the edge.
const CELL_EDGE_SLIP: f32 = 1.0 / 256.0;

/// The world cell under `pos` when the world's image fills `rect` (§1.11), none outside it: every pixel its own cell's, the
/// first of a cell included ([`CELL_EDGE_SLIP`]).
pub fn cell_at(pos: egui::Pos2, rect: egui::Rect, world: WorldConfig) -> Option<[u32; 2]> {
    if !rect.contains(pos) || rect.width() <= 0.0 || rect.height() <= 0.0 {
        return None;
    }
    // The product before the division: exact wherever a pixel's offset is a whole number of points.
    let x = ((pos.x - rect.min.x) * world.width as f32 / rect.width() + CELL_EDGE_SLIP).floor() as u32;
    let y = ((pos.y - rect.min.y) * world.height as f32 / rect.height() + CELL_EDGE_SLIP).floor() as u32;
    (x < world.width && y < world.height).then_some([x, y])
}

/// The brush disk's outline over the world (§1.12, §4.2): the centre of `cell` and the radius, in screen points. The engine's
/// disk holds the cells whose indices lie within `radius` of the cell's, so the outline passes half a cell beyond the
/// outermost of them.
pub fn outline(tools: &Tools, rect: egui::Rect, world: WorldConfig, cell: [u32; 2]) -> (egui::Pos2, f32) {
    let scale = rect.width() / world.width as f32;
    let centre = rect.min + egui::vec2(cell[0] as f32 + 0.5, cell[1] as f32 + 0.5) * scale;
    (centre, (tools.radius as f32 + 0.5) * scale)
}

#[cfg(test)]
mod tools_tests {
    use super::*;

    fn elements() -> Elements {
        Elements::shipped().unwrap()
    }

    fn fresh() -> Tools {
        Tools::new(&elements())
    }

    fn panel(tools: &Tools) -> LeftPanel {
        view(tools, &Presets::default(), &Views::default(), &elements())
    }

    #[test]
    fn the_texts_are_byte_exact() {
        let p = panel(&fresh());
        assert_eq!(p.tools.heading, "Tools");
        let labels: Vec<&str> = p.tools.buttons.iter().map(|b| b.label.as_str()).collect();
        assert_eq!(labels, ["Brush", "Eraser", "Heat", "Cool"]);
        assert_eq!(p.tools.size.label, "Brush size");
        assert_eq!(p.elements.heading, "Element");
    }

    #[test]
    fn one_tool_is_selected_and_it_follows_the_commands() {
        let mut tools = fresh();
        let selected = |tools: &Tools| -> Vec<String> {
            panel(tools).tools.buttons.iter().filter(|b| b.selected).map(|b| b.label.clone()).collect()
        };
        assert_eq!(selected(&tools), ["Brush"]);
        for (tool, name) in [(Tool::Eraser, "Eraser"), (Tool::Heat, "Heat"), (Tool::Cool, "Cool"), (Tool::Brush, "Brush")] {
            let button = panel(&tools).tools.buttons.iter().find(|b| b.label == name).unwrap().command;
            assert_eq!(button, Command::SelectTool(tool));
            tools.apply(button);
            assert_eq!(selected(&tools), [name]);
        }
    }

    #[test]
    fn the_keys_are_mapped_and_nothing_else_is() {
        use egui::Key;
        assert_eq!(key_command(Key::B), Some(Command::SelectTool(Tool::Brush)));
        assert_eq!(key_command(Key::E), Some(Command::SelectTool(Tool::Eraser)));
        assert_eq!(key_command(Key::H), Some(Command::SelectTool(Tool::Heat)));
        assert_eq!(key_command(Key::C), Some(Command::SelectTool(Tool::Cool)));
        assert_eq!(key_command(Key::OpenBracket), Some(Command::Smaller));
        assert_eq!(key_command(Key::CloseBracket), Some(Command::Larger));
        for key in [Key::Space, Key::Period, Key::Num1, Key::Escape, Key::F1, Key::A, Key::Delete] {
            assert_eq!(key_command(key), None, "{key:?}");
        }
    }

    #[test]
    fn the_slider_runs_1_to_40_from_8() {
        let mut tools = fresh();
        let size = panel(&tools).tools.size;
        assert_eq!((size.value, size.min, size.max), (8, 1, 40));
        for (asked, got) in [(0, 1), (1, 1), (17, 17), (40, 40), (41, 40), (u32::MAX, 40)] {
            tools.apply(Command::SetRadius(asked));
            assert_eq!(tools.radius(), got, "asked {asked}");
            assert_eq!(panel(&tools).tools.size.value, got);
        }
    }

    #[test]
    fn the_brackets_step_by_two_and_stop_at_the_ends() {
        let mut tools = fresh();
        tools.apply(Command::Larger);
        assert_eq!(tools.radius(), 10);
        tools.apply(Command::Smaller);
        tools.apply(Command::Smaller);
        assert_eq!(tools.radius(), 6);
        tools.apply(Command::SetRadius(2));
        tools.apply(Command::Smaller);
        assert_eq!(tools.radius(), 1);
        tools.apply(Command::Smaller);
        assert_eq!(tools.radius(), 1);
        tools.apply(Command::SetRadius(39));
        tools.apply(Command::Larger);
        assert_eq!(tools.radius(), 40);
        tools.apply(Command::Larger);
        assert_eq!(tools.radius(), 40);
    }

    #[test]
    fn the_list_is_the_nine_in_order_and_never_neutron_matter() {
        let rows = panel(&fresh()).elements.rows;
        let names: Vec<&str> = rows.iter().map(|r| r.label.as_str()).collect();
        assert_eq!(names, ["Hydrogen", "Helium", "Carbon", "Oxygen", "Neon", "Magnesium", "Silicon", "Sulfur", "Iron"]);
        assert!(rows.iter().all(|r| r.label != "Neutron matter"));
        let ids: Vec<Command> = rows.iter().map(|r| r.command).collect();
        assert_eq!(ids, (0..9).map(Command::SelectElement).collect::<Vec<_>>());
    }

    #[test]
    fn the_swatches_are_the_registry_colours() {
        let rows = panel(&fresh()).elements.rows;
        assert_eq!(rows[0].swatch, [0x7F, 0xB2, 0xFF], "Hydrogen");
        assert_eq!(rows[1].swatch, [0xFF, 0xE3, 0x8A], "Helium");
        assert_eq!(rows[8].swatch, [0xD9, 0x57, 0x2B], "Iron");
        let registry = elements();
        for (row, species) in rows.iter().zip(registry.species()) {
            assert_eq!(row.swatch, species.color, "{}", row.label);
        }
    }

    #[test]
    fn hydrogen_is_selected_at_first_and_neutron_matter_never_is() {
        let mut tools = fresh();
        let selected = |tools: &Tools| -> Vec<String> {
            panel(tools).elements.rows.iter().filter(|r| r.selected).map(|r| r.label.clone()).collect()
        };
        assert_eq!(selected(&tools), ["Hydrogen"]);
        tools.apply(Command::SelectElement(8));
        assert_eq!(selected(&tools), ["Iron"]);
        // Neutron matter is species 9: not in the list, so no command reaches it — a script's included.
        tools.apply(Command::SelectElement(9));
        tools.apply(Command::SelectElement(99));
        assert_eq!((tools.species(), selected(&tools)), (8, vec!["Iron".to_string()]));
        assert_eq!(tools.species_of(&elements(), "Fe"), Some(8));
        assert_eq!(tools.species_of(&elements(), "n"), None);
        assert_eq!(tools.species_of(&elements(), "Xx"), None);
    }

    #[test]
    fn a_change_of_tool_keeps_the_element_and_the_size() {
        let mut tools = fresh();
        tools.apply(Command::SelectElement(3));
        tools.apply(Command::SetRadius(21));
        for tool in Tool::ALL {
            tools.apply(Command::SelectTool(tool));
            assert_eq!((tools.species(), tools.radius()), (3, 21), "{tool:?}");
        }
        tools.apply(Command::SelectElement(0));
        assert_eq!((tools.tool(), tools.radius()), (Tool::Cool, 21));
    }

    #[test]
    fn a_held_button_queues_one_edit_per_frame_with_the_radius_and_species_of_that_frame() {
        let mut tools = fresh();
        tools.apply(Command::SelectElement(1));
        tools.apply(Command::SetRadius(5));
        // Frames, not events: a frame is one call, whatever the mouse did in it. Held on frames 0, 1, 3; released on 2.
        let mut queued = Vec::new();
        for (frame, cell) in [Some([10, 20]), Some([11, 20]), None, Some([30, 40])].into_iter().enumerate() {
            if frame == 1 {
                tools.apply(Command::SetRadius(7));
                tools.apply(Command::SelectElement(2));
            }
            queued.extend(frame_edit(&tools, cell));
        }
        assert_eq!(
            queued,
            [
                Edit::Paint { cell: [10, 20], radius: 5, species: 1 },
                Edit::Paint { cell: [11, 20], radius: 7, species: 2 },
                Edit::Paint { cell: [30, 40], radius: 7, species: 2 },
            ]
        );
    }

    #[test]
    fn each_tool_queues_its_own_edit_at_the_radius() {
        let mut tools = fresh();
        tools.apply(Command::SetRadius(12));
        let c = Some([5, 6]);
        let want = [
            (Tool::Brush, Edit::Paint { cell: [5, 6], radius: 12, species: 0 }),
            (Tool::Eraser, Edit::Erase { cell: [5, 6], radius: 12 }),
            (Tool::Heat, Edit::Heat { cell: [5, 6], radius: 12 }),
            (Tool::Cool, Edit::Cool { cell: [5, 6], radius: 12 }),
        ];
        for (tool, edit) in want {
            tools.apply(Command::SelectTool(tool));
            assert_eq!(frame_edit(&tools, c), Some(edit), "{tool:?}");
        }
        assert_eq!(frame_edit(&tools, None), None);
    }

    /// The shares of a press held `seconds` at `fps` drawn frames a second, frame by frame.
    fn held_shares(fps: f64, seconds: f64) -> Vec<f32> {
        let mut hold = Hold::default();
        let frames = (seconds * fps).round() as usize;
        (0..frames).map(|i| hold.frame(100.0 + i as f64 / fps, true).expect("held")).collect()
    }

    /// M0-D262 (walk 2, TW2-W4): a 1-s hold is 60 shares within one frame's at 30, 60 and 390 fps, whatever the screen — at
    /// 390 fps one share a frame was 1.05³⁹⁰ ≈ 2 × 10⁸. G-HEATCOOL (m1_contrat.md §1.2): of those, Heat and Cool hand the
    /// engine a quarter, so 1 s held multiplies ε_th by 1.05^15.25 or 0.95^15.25; the Brush and the Eraser hand it all.
    #[test]
    fn a_hold_counts_its_wall_time_not_its_frames() {
        for fps in [30.0, 60.0, 144.0, 390.0] {
            let shares = held_shares(fps, 1.0);
            let total: f32 = shares.iter().sum();
            assert!((total - 60.0).abs() <= 1.001, "{fps} fps: a 1-s hold is {total} shares, not 60 within one");
            // The frame at 1 s included: 1 + 60 shares, a quarter of them Heat's or Cool's.
            let shares_to_1s = held_shares(fps, 1.0 + 1.0 / fps);
            for (tool, factor) in [(Tool::Heat, 1.05f64), (Tool::Cool, 0.95)] {
                let handed: f64 = shares_to_1s.iter().map(|&s| f64::from(engine_share(tool, s))).sum();
                assert!((handed - 15.25).abs() < 1e-4, "{fps} fps: {tool:?} held 1 s × {}, not {factor}^15.25", factor.powf(handed));
            }
            for tool in [Tool::Brush, Tool::Eraser] {
                assert!(shares_to_1s.iter().all(|&s| engine_share(tool, s) == s), "{fps} fps: {tool:?} keeps M0's strength");
            }
            assert_eq!(shares[0], 1.0, "{fps} fps: a press's first frame is one 60-Hz frame");
        }
        let (slow, fast) = (held_shares(60.0, 0.25).iter().sum::<f32>(), held_shares(390.0, 0.25).iter().sum::<f32>());
        assert!((slow - fast).abs() <= 1.001, "a 0.25-s tap: {slow} shares at 60 fps, {fast} at 390");
    }

    #[test]
    fn a_stall_counts_its_cap_a_refused_share_is_owed_and_a_release_ends_the_press() {
        let mut hold = Hold::default();
        assert_eq!(hold.frame(10.0, true), Some(1.0));
        let stalled = hold.frame(15.0, true).unwrap();
        assert!((stalled - (HOLD_STALL_S * HOLD_RATE) as f32).abs() < 1e-4, "a 5-s stall counts {stalled}, not 5 s");
        let share = hold.frame(15.05, true).unwrap();
        hold.refused(share);
        let next = hold.frame(15.1, true).unwrap();
        assert!((next - 2.0 * share).abs() < 1e-3, "the refused {share} owed to the next frame: {next}");
        assert_eq!(hold.frame(15.2, false), None, "released");
        assert_eq!(hold, Hold::default(), "a release forgets the press");
        assert_eq!(hold.frame(30.0, true), Some(1.0), "a new press starts at one frame");
        assert_eq!(hold.frame(29.0, true), Some(0.0), "a clock going back counts nothing");
    }

    /// M0-D277 (walk 4, TW4-W5: a fast flick painted beads): each frame of a press sweeps from the cell of its last landed edit
    /// — the first frame from its own cell, a still disk — a refused frame's path joining the next frame's, a release (and a
    /// new press) forgetting it.
    #[test]
    fn a_press_sweeps_each_frame_from_its_last_landed_cell() {
        let mut hold = Hold::default();
        let frame = |hold: &mut Hold, now: f64, cell: [u32; 2], lands: bool| -> [u32; 2] {
            hold.frame(now, true).expect("held");
            let from = hold.stroke_from(cell);
            if lands {
                hold.landed(cell);
            }
            from
        };
        assert_eq!(frame(&mut hold, 1.0, [10, 10], true), [10, 10], "a press's first frame: a still disk");
        assert_eq!(frame(&mut hold, 1.016, [10, 10], true), [10, 10], "a still pointer: a still disk");
        assert_eq!(frame(&mut hold, 1.033, [70, 12], true), [10, 10], "a flick of 60 cells sweeps from the last frame's cell");
        assert_eq!(frame(&mut hold, 1.05, [130, 14], false), [70, 12], "refused");
        assert_eq!(frame(&mut hold, 1.066, [190, 16], true), [70, 12], "the refused frame's path joins the next frame's");
        assert_eq!(hold.frame(1.083, false), None, "released");
        assert_eq!(hold, Hold::default(), "a release forgets the last cell");
        assert_eq!(frame(&mut hold, 2.0, [5, 5], true), [5, 5], "a new press starts still, never from the last press's cell");
    }

    /// The default window's centre as `desktop.rs` draws it at z = 1, in Glow.
    fn centre() -> Centre {
        let (world, rect) = crate::ui::legend::default_view();
        let area = crate::desktop::default_centre();
        let legend = crate::ui::legend::layout(area, (world.width, world.height), 1.0).legend;
        let colour_bar = Some(crate::ui::legend::pick_rect(legend));
        Centre { area, viewport: rect, image: rect, world, colour_bar, colour_bar_held: false }
    }

    /// The strokes a press asks for, pass by pass: egui itself fed each pass's `(time, events)` with no window, the centre drawn
    /// as the default window draws it, read as the window reads it ([`Button::of`], [`Hold::stroke`]), every edit landing.
    fn strokes(passes: &[(f64, Vec<egui::Event>)]) -> Vec<Option<Stroke>> {
        let centre = centre();
        let ctx = egui::Context::default();
        let mut hold = Hold::default();
        let mut pass = |time: f64, events: Vec<egui::Event>| {
            let mut stroke = None;
            let screen_rect = Some(egui::Rect::from_min_max(egui::Pos2::ZERO, centre.area.max + egui::vec2(300.0, 24.0)));
            let _ = ctx.run_ui(egui::RawInput { screen_rect, time: Some(time), events, ..Default::default() }, |ui| {
                stroke = hold.stroke(time, Button::of(ui.ctx(), &centre), &centre);
                if let Some(s) = stroke {
                    hold.landed(s.to);
                }
            });
            stroke
        };
        assert_eq!(pass(0.0, Vec::new()), None);
        passes.iter().map(|(time, events)| pass(*time, events.clone())).collect()
    }

    /// The middle of `cell` on the default window's world.
    fn over(cell: [u32; 2]) -> egui::Pos2 {
        let (world, rect) = crate::ui::legend::default_view();
        rect.min + egui::vec2(cell[0] as f32 + 0.5, cell[1] as f32 + 0.5) * (rect.width() / world.width as f32)
    }

    fn moved(cell: [u32; 2]) -> egui::Event {
        egui::Event::PointerMoved(over(cell))
    }

    fn left_button(cell: [u32; 2], pressed: bool) -> egui::Event {
        egui::Event::PointerButton { pos: over(cell), button: egui::PointerButton::Primary, pressed, modifiers: Default::default() }
    }

    /// `(from, to)` of each pass's stroke.
    fn paths(strokes: &[Option<Stroke>]) -> Vec<Option<([u32; 2], [u32; 2])>> {
        strokes.iter().map(|s| s.map(|s| (s.from, s.to))).collect()
    }

    const A: [u32; 2] = [100, 200];
    const B: [u32; 2] = [160, 203];
    const C: [u32; 2] = [220, 206];

    /// M0-D293 (walk 5, TW5-W2: a flick lost up to 72 px of its head): the pointer is 60 cells past the press point by the end of
    /// the press's first frame, and that frame sweeps them.
    #[test]
    fn a_press_sweeps_from_the_cell_it_went_down_on() {
        let got = strokes(&[(1.0, vec![moved(A), left_button(A, true), moved(B)]), (1.016, vec![moved(C)]), (1.033, vec![left_button(C, false)])]);
        assert_eq!(paths(&got), [Some((A, B)), Some((B, C)), None]);
        assert_eq!(got[0].unwrap().share, 1.0, "a press's first frame is one 60-Hz frame, however far it moved");
    }

    /// M0-D293 (TW5-W2: up to 112 px of its tail): the button comes up 60 cells past the last held frame, and the release frame
    /// sweeps to it — not to where the pointer went after it — with its own wall time, the hold's paint per second unchanged.
    #[test]
    fn a_release_in_motion_sweeps_to_the_cell_it_came_up_on() {
        let got = strokes(&[
            (1.0, vec![moved(A), left_button(A, true)]),
            (1.025, vec![moved(B), left_button(C, false), moved([300, 210])]),
            (1.05, vec![moved([400, 210])]),
            (2.0, vec![left_button([400, 210], true)]),
        ]);
        assert_eq!(paths(&got), [Some((A, A)), Some((A, C)), None, Some(([400, 210], [400, 210]))]);
        assert!((got[1].unwrap().share - 1.5).abs() < 1e-3, "25 ms are 1.5 shares: {got:?}");
        // A press the engine refused all along still sweeps its whole path when it ends; one that ended keeps nothing.
        let mut hold = Hold::default();
        let c = centre();
        let on = |cell| Some(c.at(over(cell)));
        let first = hold.stroke(1.0, Button { pressed: on(A), down: true, held: on(B), released: None }, &c).unwrap();
        hold.refused(first.share);
        let end = hold.stroke(1.025, Button { released: on(C), ..Default::default() }, &c).unwrap();
        assert_eq!((end.from, end.to), (A, C));
        assert!((end.share - 2.5).abs() < 1e-3, "the refused share is owed to the release: {}", end.share);
        hold.refused(end.share);
        hold.landed(C);
        assert_eq!(hold, Hold::default(), "the press is over");
    }

    /// M0-D293 (TW5-W2: a 4-ms flick painted nothing): a press and its release in one frame sweep press → release, and a tap at
    /// one point (M0-D250) stays one still disk.
    #[test]
    fn a_flick_shorter_than_a_frame_sweeps_its_segment() {
        let flick = strokes(&[(1.0, vec![moved(A), left_button(A, true), moved(B), left_button(C, false)]), (1.016, vec![])]);
        assert_eq!(flick, [Some(Stroke { from: A, to: C, share: 1.0 }), None]);
        let tap = strokes(&[(1.0, vec![moved(A), left_button(A, true), left_button(A, false)]), (1.016, vec![])]);
        assert_eq!(tap, [Some(Stroke { from: A, to: A, share: 1.0 }), None]);
        // A press right after a release, in the same frame, starts a stroke of its own.
        let again = strokes(&[(1.0, vec![moved(A), left_button(A, true)]), (1.016, vec![left_button(A, false), moved(B), left_button(B, true), moved(C)])]);
        assert_eq!(paths(&again), [Some((A, A)), Some((B, C))]);
    }

    /// M0-D293: a still press paints what it painted — a still disk a frame, its wall time in shares, nothing in the release
    /// frame — and leaving the world paints up to the edge, coming back from it, each a path of its own (m1_contrat.md §1.1).
    #[test]
    fn a_still_press_is_unchanged_and_the_world_edge_cuts_the_path() {
        let still = strokes(&[(1.0, vec![moved(A), left_button(A, true)]), (1.025, vec![]), (1.05, vec![]), (1.075, vec![left_button(A, false)]), (1.1, vec![])]);
        assert_eq!(paths(&still), [Some((A, A)), Some((A, A)), Some((A, A)), None, None]);
        let shares: Vec<f32> = still.iter().flatten().map(|s| s.share).collect();
        let mut hold = Hold::default();
        let want: Vec<f32> = [1.0, 1.025, 1.05].iter().map(|&t| hold.frame(t, true).unwrap()).collect();
        assert_eq!(shares, want);
        // Straight up out of the world and back down the same column.
        let above = egui::pos2(over(A).x, centre().viewport.min.y - 20.0);
        let out = egui::Event::PointerMoved(above);
        let back = strokes(&[(1.0, vec![moved(A), left_button(A, true)]), (1.025, vec![out]), (1.05, vec![]), (2.0, vec![moved(A)])]);
        assert_eq!(paths(&back), [Some((A, A)), Some((A, [A[0], 0])), None, Some(([A[0], 0], A))]);
        assert!((back[1].unwrap().share - 1.5).abs() < 1e-3, "going out counts its wall time: {back:?}");
        assert_eq!(back[3].unwrap().share, 1.0, "back in is a first frame, the time outside not owed");
    }

    /// The point `beyond` points left of the world, level with `cell`.
    fn left_of(cell: [u32; 2], beyond: f32) -> egui::Pos2 {
        egui::pos2(centre().viewport.min.x - beyond, over(cell).y)
    }

    fn button_at(pos: egui::Pos2, pressed: bool) -> egui::Event {
        egui::Event::PointerButton { pos, button: egui::PointerButton::Primary, pressed, modifiers: Default::default() }
    }

    /// m1_contrat.md §1.1, coming in (M0's walk 6, TW6-W2: a press from the margin painted nothing): it paints from the cell the
    /// path enters at, as a press whose path crosses the whole world does — and a press on a side panel, a bar or Glow's colour
    /// bar dragged over the world still paints nothing.
    #[test]
    fn a_press_from_the_margin_paints_from_where_it_enters() {
        let c = centre();
        let margin = left_of(A, 6.0);
        assert!(c.area.contains(margin) && c.cell(margin).is_none(), "{margin:?} is on the margin");
        let slow = strokes(&[
            (1.0, vec![egui::Event::PointerMoved(margin), button_at(margin, true)]),
            (1.5, vec![egui::Event::PointerMoved(left_of(A, 2.0))]),
            (2.0, vec![moved(A)]),
            (2.025, vec![moved(B)]),
        ]);
        assert_eq!(paths(&slow), [None, None, Some(([0, A[1]], A)), Some((A, B))]);
        assert_eq!(slow[2].unwrap().share, 1.0, "nothing is owed for the time outside");
        assert!((slow[3].unwrap().share - 1.5).abs() < 1e-3, "{slow:?}");
        // In and out again within one frame of the press: the flick's crossing, edge to edge.
        let past = egui::pos2(c.viewport.max.x + 6.0, over(A).y);
        let across = strokes(&[(1.0, vec![egui::Event::PointerMoved(margin), button_at(margin, true), egui::Event::PointerMoved(past)])]);
        assert_eq!(paths(&across), [Some(([0, A[1]], [c.world.width - 1, A[1]]))]);
        // Every other place a press can go down, dragged over the world: the two side panels, the top and status bars, the bar.
        let bar = c.colour_bar.expect("Glow").center();
        let others = [
            egui::pos2(c.area.min.x - 2.0, over(A).y),
            egui::pos2(c.area.max.x + 2.0, over(A).y),
            egui::pos2(over(A).x, c.area.min.y - 2.0),
            egui::pos2(over(A).x, c.area.max.y + 2.0),
            bar,
        ];
        for from in others {
            let got = strokes(&[
                (1.0, vec![egui::Event::PointerMoved(from), button_at(from, true)]),
                (1.025, vec![moved(A)]),
                (1.05, vec![moved(B), left_button(B, false)]),
            ]);
            assert_eq!(paths(&got), [None, None, None], "a press at {from:?}");
        }
        // Nor does such a press, right after a stroke's release in the same frame, carry that stroke on.
        let panel = others[0];
        let after = strokes(&[(1.0, vec![moved(A), left_button(A, true)]), (1.025, vec![left_button(A, false), button_at(panel, true), moved(B)])]);
        assert_eq!(paths(&after), [Some((A, A)), None]);
    }

    /// m1_contrat.md §1.1, going out (TW6-W3: a flick released past the edge stopped 14 px short): held or released outside, the
    /// frame paints up to the cell where its path leaves — at z = 1 and at the edge of a zoomed view.
    #[test]
    fn a_stroke_past_the_edge_paints_up_to_it() {
        let c = centre();
        let past = egui::pos2(c.viewport.max.x + 40.0, over(A).y);
        let edge = [c.world.width - 1, A[1]];
        let released = strokes(&[(1.0, vec![moved(A), left_button(A, true)]), (1.025, vec![egui::Event::PointerMoved(past), button_at(past, false)])]);
        assert_eq!(paths(&released), [Some((A, A)), Some((A, edge))]);
        assert!((released[1].unwrap().share - 1.5).abs() < 1e-3, "{released:?}");
        let held = strokes(&[(1.0, vec![moved(A), left_button(A, true)]), (1.025, vec![egui::Event::PointerMoved(past)]), (1.05, vec![button_at(past, false)])]);
        assert_eq!(paths(&held), [Some((A, A)), Some((A, edge)), None]);
        // A refused edit: the path joins the next frame's, over the edge as anywhere.
        let mut hold = Hold::default();
        let first = hold.stroke(1.0, Button { pressed: Some(c.at(over(A))), down: true, held: Some(c.at(over(A))), released: None }, &c);
        hold.landed(first.unwrap().to);
        let lost = hold.stroke(1.025, Button { down: true, held: Some(c.at(past)), ..Default::default() }, &c).unwrap();
        hold.refused(lost.share);
        let again = hold.stroke(1.05, Button { down: true, held: Some(c.at(past)), ..Default::default() }, &c).unwrap();
        assert_eq!((again.from, again.to), (A, edge));
        assert!((again.share - 3.0).abs() < 1e-3, "the refused share is owed: {}", again.share);
        // Zoomed in, the edge is the view's: the last cell seen, not the world's.
        let mut zoom = crate::ui::zoom::Zoom::home(c.world);
        zoom.centre_on(2, [300, 200], c.world);
        let z = Centre { image: zoom.image(c.viewport, c.world, 1.0), ..c };
        let middle = c.viewport.center();
        let (from, to) = z.crossing(middle, egui::pos2(past.x, middle.y)).expect("crosses");
        let seen = zoom.cell_at(egui::pos2(c.viewport.max.x - 0.5, middle.y), c.viewport, c.world, 1.0).unwrap();
        assert_eq!((Some(from), to[0]), (zoom.cell_at(middle, c.viewport, c.world, 1.0), seen[0]));
        assert!(to[0] < c.world.width - 1);
    }

    #[test]
    fn the_pointer_maps_to_cells_and_the_outline_follows_the_cell() {
        // The default world where the default window draws it, s points a cell (M0-D204).
        let (world, rect) = crate::ui::legend::default_view();
        let s = rect.width() / world.width as f32;
        assert_eq!(cell_at(rect.min, rect, world), Some([0, 0]));
        assert_eq!(cell_at(rect.min + egui::vec2(s - 0.1, s - 0.1), rect, world), Some([0, 0]));
        assert_eq!(cell_at(rect.min + egui::vec2(s, s), rect, world), Some([1, 1]));
        assert_eq!(cell_at(rect.max - egui::vec2(0.1, 0.1), rect, world), Some([world.width - 1, world.height - 1]));
        assert_eq!(cell_at(rect.max, rect, world), None);
        assert_eq!(cell_at(egui::pos2(rect.min.x - 1.0, rect.min.y + 10.0), rect, world), None);
        let mut tools = fresh();
        tools.apply(Command::SetRadius(10));
        let (centre, radius) = outline(&tools, rect, world, [300, 200]);
        assert_eq!((centre, radius), (rect.min + egui::vec2(300.5, 200.5) * s, 10.5 * s));
    }

    /// M0-D294: in the default window (z = 1) each of the world's columns and rows of pixels reads its own cell, none the one before.
    #[test]
    fn every_pixel_reads_its_own_cell() {
        let (world, rect) = crate::ui::legend::default_view();
        let s = (rect.width() / world.width as f32) as u32;
        assert_eq!(rect.size(), egui::vec2((world.width * s) as f32, (world.height * s) as f32), "whole pixels a cell");
        let wrong = |size: u32, read: &dyn Fn(f32) -> Option<u32>| -> Vec<u32> { (0..size * s).filter(|&px| read(px as f32) != Some(px / s)).collect() };
        let columns = wrong(world.width, &|px| cell_at(rect.min + egui::vec2(px, 0.0), rect, world).map(|c| c[0]));
        let rows = wrong(world.height, &|px| cell_at(rect.min + egui::vec2(0.0, px), rect, world).map(|c| c[1]));
        assert_eq!((columns, rows), (vec![], vec![]), "pixel columns and rows that read another cell");
    }

    fn views_of(views: &Views) -> ViewsSection {
        view(&fresh(), &Presets::default(), views, &elements()).views
    }

    #[test]
    fn the_views_texts_are_byte_exact() {
        let section = views_of(&Views::default());
        assert_eq!(section.heading, "View");
        let labels: Vec<&str> = section.buttons.iter().map(|b| b.label.as_str()).collect();
        assert_eq!(labels, ["Glow", "Heat", "Element", "Density"]);
    }

    #[test]
    fn glow_is_active_at_first_and_one_view_is_selected_after_each_command() {
        assert_eq!(Views::default().active(), View::Glow);
        let mut views = Views::default();
        for (i, button) in views_of(&views).buttons.iter().enumerate() {
            assert_eq!(button.selected, i == 0);
        }
        for want in VIEWS {
            views.apply(ViewCommand::Select(want));
            let section = views_of(&views);
            let selected: Vec<View> = section
                .buttons
                .iter()
                .filter(|b| b.selected)
                .map(|b| match b.command {
                    ViewCommand::Select(v) => v,
                })
                .collect();
            assert_eq!((selected, views.active()), (vec![want], want));
        }
    }

    #[test]
    fn each_button_sends_its_own_view() {
        let sent: Vec<View> = views_of(&Views::default()).buttons.iter().map(|b| match b.command {
            ViewCommand::Select(v) => v,
        }).collect();
        assert_eq!(sent, [View::Glow, View::Heat, View::Element, View::Density]);
    }

    #[test]
    fn f1_to_f4_pick_the_views_and_nothing_else_does() {
        use egui::Key;
        let picked: Vec<_> = [Key::F1, Key::F2, Key::F3, Key::F4].map(view_key_command).to_vec();
        let want = [View::Glow, View::Heat, View::Element, View::Density].map(|v| Some(ViewCommand::Select(v)));
        assert_eq!(picked, want);
        for key in [Key::F5, Key::Num1, Key::B, Key::H, Key::E, Key::Escape, Key::Space] {
            assert_eq!(view_key_command(key), None, "{key:?}");
        }
        assert_eq!(parse_view("density"), Some(View::Density));
        assert_eq!(parse_view("Glow"), None);
    }

    #[test]
    fn a_view_switch_leaves_the_brush_the_element_and_the_size_alone() {
        let mut tools = fresh();
        tools.apply(Command::SelectTool(Tool::Heat));
        tools.apply(Command::SetRadius(21));
        let iron = tools.species_of(&elements(), "Fe").unwrap();
        tools.apply(Command::SelectElement(iron));
        let before = tools.clone();
        let mut views = Views::default();
        for v in VIEWS {
            views.apply(ViewCommand::Select(v));
            assert_eq!(tools, before, "{v:?}");
            let panel = view(&tools, &Presets::default(), &views, &elements());
            assert_eq!(panel.tools, view(&before, &Presets::default(), &Views::default(), &elements()).tools);
            assert_eq!(panel.elements, view(&before, &Presets::default(), &Views::default(), &elements()).elements);
        }
        assert_eq!((tools.tool(), tools.species(), tools.radius()), (Tool::Heat, iron, 21));
    }

    #[test]
    fn a_tool_or_element_change_leaves_the_view_alone() {
        let mut views = Views::default();
        views.apply(ViewCommand::Select(View::Density));
        let mut tools = fresh();
        tools.apply(Command::SelectTool(Tool::Cool));
        tools.apply(Command::Larger);
        assert_eq!(views.active(), View::Density);
    }

    /// Every widget egui lays out left of the world, by its id: its role and its rect in window points.
    type Laid = std::collections::HashMap<egui::accesskit::NodeId, (egui::accesskit::Role, egui::Rect)>;

    /// The window's left side as `desktop.rs` lays it out in a window of `size`, in the Density view — the tallest — between
    /// bars of the window's heights, and the world beside it taking the wheel as the window does.
    struct Window {
        ctx: egui::Context,
        size: egui::Vec2,
        time: f64,
        zoom: crate::ui::zoom::Zoom,
        wheel: crate::ui::zoom::Wheel,
    }

    impl Window {
        fn open(size: [f32; 2]) -> Window {
            let ctx = egui::Context::default();
            crate::ui::theme::install(&ctx);
            ctx.enable_accesskit();
            let (world, _) = crate::ui::legend::default_view();
            let zoom = crate::ui::zoom::Zoom::home(world);
            Window { ctx, size: size.into(), time: 0.0, zoom, wheel: Default::default() }
        }

        /// The panel's own area: under the top bar, over the status bar.
        fn panel_area(&self) -> egui::Rect {
            let centre = crate::desktop::default_centre();
            let status = crate::desktop::WINDOW_SIZE[1] - centre.bottom();
            egui::Rect::from_min_max(egui::pos2(0.0, centre.top()), egui::pos2(centre.left(), self.size.y - status))
        }

        /// One frame fed `events`.
        fn pass(&mut self, events: Vec<egui::Event>) -> Laid {
            let area = self.panel_area();
            let (world, _) = crate::ui::legend::default_view();
            let display = sr_engine::render::Display::default();
            let model = view(&fresh(), &Presets::default(), &Views { view: View::Density }, &elements());
            let shown = crate::ui::display::panel(View::Density, &display);
            self.time += 1.0 / 60.0;
            let (zoom, wheel, size) = (&mut self.zoom, &mut self.wheel, self.size);
            let input = egui::RawInput {
                screen_rect: Some(egui::Rect::from_min_size(egui::Pos2::ZERO, size)),
                time: Some(self.time),
                events,
                ..Default::default()
            };
            let output = self.ctx.run_ui(input, |ui| {
                egui::Panel::top("top").exact_size(area.top()).show(ui, |_| {});
                egui::Panel::bottom("status").exact_size(size.y - area.bottom()).show(ui, |_| {});
                crate::desktop::left_panel(ui, &model, View::Density, shown.as_ref());
                egui::CentralPanel::no_frame().show(ui, |ui| {
                    let rect = ui.available_rect_before_wrap();
                    let response = ui.interact(rect, egui::Id::new("world"), egui::Sense::click_and_drag());
                    if let Some(pos) = response.hover_pos() {
                        crate::desktop::wheel_zoom(ui, pos, rect, world, wheel, zoom);
                    }
                });
            });
            let update = output.platform_output.accesskit_update.expect("accesskit is on");
            update
                .nodes
                .iter()
                .filter_map(|(id, node)| {
                    let b = node.bounds()?;
                    let rect = egui::Rect::from_min_max(egui::pos2(b.x0 as f32, b.y0 as f32), egui::pos2(b.x1 as f32, b.y1 as f32));
                    // Widgets alone, not the containers round them, whose height is the window's.
                    use egui::accesskit::Role;
                    let widget = matches!(node.role(), Role::Label | Role::Button | Role::CheckBox | Role::Slider | Role::SpinButton);
                    (widget && rect.left() < area.right()).then_some((*id, (node.role(), rect)))
                })
                .collect()
        }

        /// The pointer put on `pos`, the wheel turned there, and the frames egui's smooth scrolling takes.
        fn turn(&mut self, pos: egui::Pos2, unit: egui::MouseWheelUnit, y: f32) -> Laid {
            let wheel = egui::Event::MouseWheel {
                unit,
                delta: egui::vec2(0.0, y),
                phase: egui::TouchPhase::Move,
                modifiers: Default::default(),
            };
            self.pass(vec![egui::Event::PointerMoved(pos)]);
            self.pass(vec![wheel]);
            (0..90).map(|_| self.pass(Vec::new())).last().unwrap()
        }
    }

    /// The controls among what was laid out: what a click or a drag reaches.
    fn controls(laid: &Laid) -> Laid {
        use egui::accesskit::Role;
        let control = |role| matches!(role, Role::Button | Role::CheckBox | Role::Slider | Role::SpinButton);
        laid.iter().filter(|(_, (role, _))| control(*role)).map(|(id, at)| (*id, *at)).collect()
    }

    /// M1-D35: the panel in the default window and in one 768 px high, both too short for it in the Density view.
    #[test]
    fn a_short_window_scrolls_the_left_panel_to_every_control() {
        let settled = |w: &mut Window| (0..3).map(|_| w.pass(Vec::new())).last().unwrap();
        // A window the panel fits in whole: what every control is, and where.
        let mut tall = Window::open([1760.0, 2000.0]);
        let whole = settled(&mut tall);
        let model = view(&fresh(), &Presets::default(), &Views::default(), &elements());
        let display = crate::ui::display::panel(View::Density, &Default::default()).unwrap();
        // Tools, elements, presets and the spin box, views; the size slider and its value; each display slider and its
        // value; Fit and Reset.
        let count = model.tools.buttons.len() + model.elements.rows.len() + model.presets.buttons.len() + 1
            + model.views.buttons.len() + 2 + 2 * display.controls.len() + usize::from(display.fit.is_some()) + 1;
        assert_eq!(controls(&whole).len(), count);
        assert!(controls(&whole).values().all(|(_, r)| tall.panel_area().contains_rect(*r)), "the tall window holds it whole");
        for size in [crate::desktop::WINDOW_SIZE, [1024.0, 768.0]] {
            let mut window = Window::open(size);
            let area = window.panel_area();
            let top = settled(&mut window);
            // Nothing moves and nothing narrows, the notes included: the scroll bar takes no width.
            assert!(top == whole, "{size:?}: the panel is laid out as in the tall window");
            let inside = |laid: &Laid, id: &egui::accesskit::NodeId| area.contains_rect(laid[id].1);
            assert!(controls(&top).into_keys().any(|id| !inside(&top, &id)), "{size:?}: too short for the panel");
            let bottom = window.turn(area.center(), egui::MouseWheelUnit::Point, -10_000.0);
            for id in controls(&whole).keys() {
                assert!(inside(&top, id) || inside(&bottom, id), "{size:?}: {:?} is out of reach", whole[id]);
            }
            let last = controls(&bottom).values().map(|(_, r)| r.bottom()).fold(0.0, f32::max);
            assert_eq!(last, area.bottom() - 9.0, "{size:?}: scrolled to the end, the margin and the border are under the last control");
            assert_eq!(window.zoom.z(), 1, "{size:?}: the wheel over the panel never zooms");
            // Over the world the wheel zooms as before, and the panel stays where it was left.
            let past = egui::pos2(area.right() + 200.0, area.center().y);
            let after = window.turn(past, egui::MouseWheelUnit::Line, 1.0);
            assert_eq!(window.zoom.z(), 2, "{size:?}: the wheel over the world zooms");
            assert!(after == bottom, "{size:?}: the wheel over the world leaves the panel alone");
        }
    }
}


#[cfg(test)]
mod presets_tests {
    use super::*;
    use sr_engine::step::edit::EditError;
    use sr_physics::calibration;
    use sr_physics::registry::Physics;

    fn elements() -> Elements {
        Elements::shipped().unwrap()
    }

    fn panel(tools: &Tools, presets: &Presets) -> LeftPanel {
        view(tools, presets, &Views::default(), &elements())
    }

    fn armed(presets: &Presets) -> Vec<String> {
        panel(&Tools::new(&elements()), presets).presets.buttons.iter().filter(|b| b.armed).map(|b| b.label.clone()).collect()
    }

    fn masses() -> calibration::PresetMasses {
        calibration::resolve(calibration::EMBEDDED, true).unwrap().expect("the shipped calibration").preset_mass_sb
    }

    fn mass_of(preset: Preset) -> f64 {
        let m = masses();
        match preset {
            Preset::Sun => m.sun,
            Preset::Massive => m.massive,
            Preset::Giant => m.giant,
        }
    }

    #[test]
    fn the_texts_are_byte_exact() {
        let section = panel(&Tools::new(&elements()), &Presets::default()).presets;
        assert_eq!(section.heading, "Drop a star");
        let rows: Vec<(&str, &str)> = section.buttons.iter().map(|b| (b.label.as_str(), b.note.as_str())).collect();
        assert_eq!(
            rows,
            [
                ("Sun-like star", "1 Sun · ends as a white dwarf"),
                ("Massive star", "15 Suns · ends in a supernova"),
                ("Giant star", "40 Suns · ends as a black hole"),
            ]
        );
        let mut presets = Presets::default();
        presets.apply(PresetCommand::Arm(Preset::Sun));
        assert_eq!(presets.notices(0.0), ["Click in the world to drop the star. Esc cancels."]);
        presets.refused(0.0);
        assert_eq!(presets.notices(1.0)[1], "Not enough room here for this star.");
    }

    #[test]
    fn a_button_arms_its_preset_and_only_one_is_armed() {
        let mut presets = Presets::default();
        assert_eq!((presets.armed(), armed(&presets)), (None, Vec::<String>::new()));
        let commands: Vec<PresetCommand> = panel(&Tools::new(&elements()), &presets).presets.buttons.iter().map(|b| b.command).collect();
        assert_eq!(commands, Preset::ALL.map(PresetCommand::Arm));
        for (preset, name) in [(Preset::Massive, "Massive star"), (Preset::Giant, "Giant star"), (Preset::Sun, "Sun-like star")] {
            presets.apply(PresetCommand::Arm(preset));
            assert_eq!((presets.armed(), armed(&presets)), (Some(preset), vec![name.to_string()]));
        }
        // The names are the engine's, so a script's `{"preset": …}` and a button reach the same cloud.
        assert_eq!(Preset::ALL.map(Preset::name), sr_engine::scene::PRESETS);
        assert_eq!(Preset::parse("giant"), Some(Preset::Giant));
        assert_eq!(Preset::parse("Giant"), None);
    }

    #[test]
    fn arming_leaves_the_tools_alone() {
        let tools = Tools::new(&elements());
        let (before, after) = (panel(&tools, &Presets::default()), panel(&tools, &Presets { armed: Some(Preset::Sun), ..Presets::default() }));
        assert_eq!((&before.tools, &before.elements), (&after.tools, &after.elements));
    }

    #[test]
    fn the_hint_shows_while_armed_and_a_drop_spends_the_click() {
        let mut presets = Presets::default();
        assert!(presets.notices(0.0).is_empty());
        presets.apply(PresetCommand::Arm(Preset::Massive));
        assert_eq!(presets.notices(100.0).len(), 1, "the hint has no time limit");
        presets.placed();
        assert_eq!((presets.armed(), presets.notices(100.0)), (None, vec![]));
    }

    #[test]
    fn a_refusal_shows_for_three_seconds_and_the_preset_stays_armed() {
        let mut presets = Presets::default();
        presets.apply(PresetCommand::Arm(Preset::Giant));
        presets.refused(10.0);
        assert_eq!(presets.armed(), Some(Preset::Giant));
        for (now, lines) in [(10.0, 2), (12.9, 2), (13.0, 1), (60.0, 1)] {
            assert_eq!(presets.notices(now).len(), lines, "at {now}");
        }
        // A second refusal starts its own 3 s; arming another preset takes the line away at once.
        presets.refused(20.0);
        assert_eq!(presets.notices(22.9).len(), 2);
        presets.apply(PresetCommand::Arm(Preset::Sun));
        assert_eq!(presets.notices(20.5).len(), 1);
        // Refused with nothing armed (a cleared preset under a late reply): the line still ends at 3 s, without the hint.
        let mut late = Presets::default();
        late.refused(5.0);
        assert_eq!((late.notices(6.0).len(), late.notices(8.0).len()), (1, 0));
    }

    #[test]
    fn esc_disarms_and_no_other_key_is() {
        use egui::Key;
        assert_eq!(preset_key_command(Key::Escape), Some(PresetCommand::Disarm));
        for key in [Key::Space, Key::Period, Key::Num1, Key::F1, Key::B, Key::Delete, Key::Enter] {
            assert_eq!(preset_key_command(key), None, "{key:?}");
        }
        assert_eq!(key_command(Key::Escape), None, "Esc is not a tool's key");
        let mut presets = Presets::default();
        presets.apply(PresetCommand::Arm(Preset::Giant));
        presets.refused(1.0);
        presets.apply(preset_key_command(Key::Escape).unwrap());
        assert_eq!((presets.armed(), armed(&presets), presets.notices(1.5)), (None, vec![], vec![]));
        // Esc with nothing armed changes nothing.
        presets.apply(PresetCommand::Disarm);
        assert_eq!(presets, Presets::default());
    }

    /// The edit the window queues for a Sun-like drop: `Sim::place`'s call, with the box as it stands.
    fn dropped(presets: &Presets) -> Edit {
        let (physics, elements) = (Physics::shipped().unwrap(), elements());
        let world = crate::ui::legend::default_view().0;
        let cell = [world.width / 2, world.height / 2];
        Edit::drop_preset_spinning("sun", mass_of(Preset::Sun), presets.spin_share(), cell, world, &physics, &elements).unwrap()
    }

    /// M0's edit for the same drop, which knows nothing of a spin.
    fn still_drop() -> Edit {
        let (physics, elements) = (Physics::shipped().unwrap(), elements());
        let world = crate::ui::legend::default_view().0;
        Edit::drop_preset("sun", mass_of(Preset::Sun), [world.width / 2, world.height / 2], world, &physics, &elements).unwrap()
    }

    #[test]
    fn the_spin_box_is_off_at_the_start_and_that_drop_is_m0s() {
        let presets = Presets::default();
        let spin = panel(&Tools::new(&elements()), &presets).presets.spin;
        assert_eq!((spin.label.as_str(), spin.note.as_str()), ("Make it spin", "Turns slowly \u{b7} its ending may change"));
        assert!(!spin.ticked);
        assert_eq!(dropped(&presets), still_drop());
    }

    /// The preset is picked first, with the box off, and the box ticked after: the drop reads it at the click.
    #[test]
    fn a_ticked_box_spins_the_drop_and_only_the_box_changes_it() {
        let ticked = |presets: &Presets| panel(&Tools::new(&elements()), presets).presets.spin.ticked;
        let mut presets = Presets::default();
        presets.apply(PresetCommand::Arm(Preset::Sun));
        presets.refused(0.0);
        presets.apply(PresetCommand::Spin(true));
        // The tick leaves the armed preset and the refusal on the screen.
        assert_eq!((presets.armed(), presets.notices(1.0).len(), ticked(&presets)), (Some(Preset::Sun), 2, true));
        assert_eq!(presets.spin_share(), SPIN_SHARE);
        assert_ne!(dropped(&presets), still_drop());
        presets.placed();
        assert_eq!((presets.armed(), ticked(&presets)), (None, true), "a drop leaves the box");
        presets.apply(PresetCommand::Arm(Preset::Giant));
        presets.apply(preset_key_command(egui::Key::Escape).unwrap());
        assert_eq!((presets.armed(), ticked(&presets)), (None, true), "Esc leaves the box");
        // Clear is the bar's command and the engine's edit: no key of it reaches the presets.
        assert_eq!(preset_key_command(egui::Key::Delete), None);
        presets.apply(PresetCommand::Spin(false));
        assert_eq!((ticked(&presets), dropped(&presets)), (false, still_drop()));
    }

    /// The outline and the refusal read one cloud, at the radius the engine lays it out with (§2.10: 40 cells × √(M / M₀),
    /// capped at 150) — so a cloud the outline shows inside the world is accepted, and one it shows sticking out is refused
    /// with `NoRoom`. The shipped masses stay under the cap (39, 56 and 93 cells), so a mass above it joins the grid: an
    /// outline drawn at the uncapped 253 cells would call a cloud that fits «no room».
    #[test]
    fn the_outline_is_the_clouds_radius_and_agrees_with_the_refusal() {
        use sr_engine::scene::{MAX_RADIUS, UNIT_MASS};
        let (physics, elements) = (Physics::shipped().unwrap(), elements());
        // The default world where the default window draws it, s points a cell (M0-D204).
        let (world, rect) = crate::ui::legend::default_view();
        let s = rect.width() / world.width as f32;
        let uncapped = |mass: f64| 40.0 * (mass / UNIT_MASS).sqrt();
        let heavy = 40.0 * UNIT_MASS;
        assert!(uncapped(heavy) > 200.0, "the cap matters for the heavy cloud: {}", uncapped(heavy));
        let clouds: Vec<(Preset, f64)> = Preset::ALL.iter().map(|&p| (p, mass_of(p))).chain([(Preset::Giant, heavy)]).collect();
        for &(preset, mass) in &clouds {
            assert_eq!(cloud_radius(mass), uncapped(mass).min(MAX_RADIUS), "{preset:?} at {mass}");
        }
        assert_eq!(cloud_radius(heavy), 150.0);
        // The middle, cells straddling each cloud's radius from the left, top and bottom edges, and the corners.
        let [w, h] = [world.width, world.height];
        let cells = [[w / 2, h / 2], [140, h / 2], [160, h / 2], [w / 2, 100], [w / 2, h - 140], [20, 20], [w - 1, h - 1], [60, h / 2], [100, h / 2], [200, 120]];
        let mut outcomes = (0, 0);
        for &(preset, mass) in &clouds {
            let radius = cloud_radius(mass);
            for cell in cells {
                let (centre, r) = cloud_outline(rect, world, cell, radius);
                assert_eq!(r, radius as f32 * s, "{preset:?} at {cell:?}: the outline is drawn at the cloud's radius");
                let inside = centre.x - r >= rect.min.x && centre.x + r <= rect.max.x && centre.y - r >= rect.min.y && centre.y + r <= rect.max.y;
                match Edit::drop_preset(preset.name(), mass, cell, world, &physics, &elements) {
                    Ok(_) => {
                        assert!(inside, "{preset:?} ({mass}) at {cell:?} dropped though its outline leaves the world");
                        outcomes.0 += 1;
                    }
                    Err(EditError::NoRoom) => {
                        assert!(!inside, "{preset:?} ({mass}) at {cell:?} refused though its outline is inside the world");
                        outcomes.1 += 1;
                    }
                    Err(e) => panic!("{preset:?} at {cell:?}: {e}"),
                }
            }
        }
        assert!(outcomes.0 >= 8 && outcomes.1 >= 8, "both arms are seen: {outcomes:?}");
    }
}
