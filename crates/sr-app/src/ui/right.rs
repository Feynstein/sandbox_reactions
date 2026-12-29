//! The right panel's star readout and the selection (m0_contrat.md §1.9.5, §1.9.6, §4.1's `star.*`, `fate.*`, `ending.*` and
//! `stage.*`, §4.2, §4.6, §4.12; M0-T92). `Stars` is the objects of the world as the readout wants them — the Tracker's
//! objects, their stages, the predicted ending, the age clock and the real-equivalent translations (M0-T69, M0-T72,
//! M0-T73) — fed the same frames the slow-down's observers see (ui::banner::Frames); `view` turns the selected one's `Facts`
//! into the panel's lines, byte for byte the string table's. The egui layer (desktop.rs) only draws what `view` gives.
//!
//! The cell inspector (§4.6, M0-T93b) is under it: `Reader` turns the engine's reply for the hovered cell into `Cell`, `inspect_view`
//! into the panel's lines, and `Asker` keeps one request in flight at a time.
//!
//! The selection is the tracker's id, never an index into the list (§1.9.6): the list shifts when an object merges or leaves.
//! Display only: nothing here reaches back into a step (G-WATCH).

use std::collections::{BTreeMap, BTreeSet};

use sr_engine::ledger::At;
use sr_engine::state::InspectReply;
use sr_engine::summary::BlockSummary;
use sr_engine::watch::report;
use sr_physics::calibration::Calibration;
use sr_physics::observe::age::AgeClock;
use sr_physics::observe::ending::{Ending, Prediction, Predictor, Readout, Shown};
use sr_physics::observe::stages::{hold_tau, ObjectStage, ENDING_HOLD_MIN};
use sr_physics::observe::tracker::SUN_MASS_NOMINAL;
use sr_physics::eos::Eos;
use sr_physics::observe::translate::Translations;
use sr_physics::observe::{Object, Stage, StageTracker, Tracker, TrackerConfig};
use sr_physics::reference::sinks::r_acc;
use sr_physics::registry::{Elements, Physics, N_SPECIES};
use sr_physics::units::G;

use crate::format;
use crate::strings;
use crate::ui::remnant::{self, Hole};

/// How near a right click must land to an object's centre to pick it, at least, in cells: a star of a few cells is still
/// a target.
const MIN_PICK_RADIUS: f64 = 3.0;

/// The wall seconds the age rate is read over (sr_physics::observe::age, M0 §1.10.4): with no frame in them there is none.
const RATE_WINDOW: f64 = 1.0;

/// Under 0.01 milliseconds of age a wall second, in years, the age stands (m1_contrat.md §1.4): `star.rate_still`.
const STILL_RATE: f64 = 0.01e-3 / (365.25 * 86_400.0);

/// The share of an object's mass that must be escaping for the select hint to leave it out (m1_contrat.md §1.6): gas a blast
/// threw off reads 0.87 or more once it is an object of its own, a red supergiant heated from within up to 0.48 (M1-D1).
const ESCAPING_SHARE: f64 = 0.75;

/// What the readout says of one star, in the units a reader sees (§4.12): everything `view` prints.
#[derive(Clone, Debug, PartialEq)]
pub struct Facts {
    pub stage: Stage,
    /// M ≥ M_up: the red-giant rows read "Supergiant" (§1.9.3).
    pub supergiant: bool,
    /// M, less the gas escaping once the star has exploded ([`Stars::held_mass`]).
    pub mass_suns: f64,
    /// That mass as a percentage of the most M the object has held since its id was given (`star.mass`'s share, §0.5 [M0-D268]).
    pub cloud_share: f64,
    /// The prediction, or the ending once a remnant has held (§1.9.5); none when the mass is not a number.
    pub readout: Option<Readout>,
    /// Dropped with a spin (m1_contrat.md §1.10): `star.spin` under its `star.fate`.
    pub spun: bool,
    pub age_years: f64,
    /// Years gained per wall second (`star.rate`); none before the clock has two instants of the object, or with no frame
    /// in the last wall second.
    pub rate: Option<f64>,
    /// None where no heat flows out of the object on balance, or R is not above 0: `star.surface_dark` (m1_contrat.md §1.3, §1.8).
    pub surface_kelvin: Option<f64>,
    pub core_kelvin: f64,
}

/// The star readout of the right panel (§4.6): its heading, one line per quantity, and the note under them.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct StarPanel {
    pub heading: String,
    pub lines: Vec<String>,
    /// `star.none` with no object, `star.select_hint` with several; none with one.
    pub note: Option<String>,
}

/// The results in a row that make a reading count here, the display's own hold (M0 §1.9.3).
const READ_HOLD: u32 = 3;

/// What the panel's name reads of an object before it ignites (m1_contrat.md §1.5), from the tracker's result of each frame. The
/// shown stage alone will not do: painted gas passes the rows' tests by chance in its first few results — a frame with no light
/// reads protostar —, and the display never steps back from what it showed (M1-D22).
#[derive(Clone, Copy, Debug, Default)]
struct Young {
    /// The furthest of cloud, collapsing and protostar it has read, a protostar only after a collapse: gas that never fell in is
    /// still the cloud it was painted as.
    early: Option<Stage>,
    /// The sim time since which it has read `failed_star`, cold and still, without another stage holding.
    still_since: Option<f64>,
    /// It was still for [`ENDING_HOLD_MIN`] t.u.: «Failed star» for as long as the tracker shows that.
    failed: bool,
}

impl Young {
    /// A frame's result in, at sim time `now`.
    fn read(&mut self, s: &ObjectStage, now: f64) {
        if s.shown != Some(Stage::FailedStar) {
            self.failed = false;
        }
        if s.streak >= READ_HOLD {
            match (s.raw, self.early) {
                (Stage::Cloud, None) => self.early = Some(Stage::Cloud),
                (Stage::Collapsing, None | Some(Stage::Cloud)) => self.early = Some(Stage::Collapsing),
                (Stage::Protostar, Some(Stage::Collapsing)) => self.early = Some(Stage::Protostar),
                _ => {}
            }
            self.still_since = (s.raw == Stage::FailedStar).then(|| self.still_since.unwrap_or(now));
        }
        if s.raw == Stage::FailedStar && self.still_since.is_some_and(|since| now - since >= ENDING_HOLD_MIN) {
            self.failed = true;
        }
    }

    /// The name in place of the tracker's `shown` stage: `early`, a cloud if none, for cloud, collapsing, protostar and a failed
    /// star not yet named. None at any other stage.
    fn name(&self, shown: Option<Stage>) -> Option<Stage> {
        match shown? {
            Stage::FailedStar if self.failed => None,
            Stage::Cloud | Stage::Collapsing | Stage::Protostar | Stage::FailedStar => Some(self.early.unwrap_or(Stage::Cloud)),
            _ => None,
        }
    }
}

/// The strings table's key of `stage`'s label: the Supergiant rows replace the red-giant ones for a star of M ≥ M_up.
fn stage_key(stage: Stage, supergiant: bool) -> String {
    match (stage, supergiant) {
        (Stage::HShell, true) => "stage.h_shell_super".to_string(),
        (Stage::HeCore, true) => "stage.he_core_super".to_string(),
        _ => format!("stage.{}", stage.id()),
    }
}

/// The template `key` with each `{name}` replaced by its value.
fn fill(key: &str, args: &[(&str, &str)]) -> String {
    let mut text = strings::get(key).to_string();
    for (name, value) in args {
        text = text.replace(&format!("{{{name}}}"), value);
    }
    text
}

fn fate_text(prediction: Prediction) -> String {
    match prediction {
        Prediction::Sure(fate) => strings::get(fate.key()).to_string(),
        Prediction::CloseCall(a, b) => fill("fate.close_call", &[("a", strings::get(a.key())), ("b", strings::get(b.key()))]),
    }
}

/// The readout's panel for the selected star (§4.6): the stage, `star.mass`, `star.fate` — or `star.ending` once a remnant
/// holds —, `star.spin` under the fate of a star dropped with a spin (m1_contrat.md §1.10), `star.remnant` while its remnant is ringed (§0.5 [M0-D138], ui::remnant), `star.age`, `star.rate` (not while
/// `paused`; `star.rate_still` in its place under [`STILL_RATE`]), `star.surface` (`star.surface_dark` with no
/// light), `star.core` — neither for a black hole, which has no surface and no core to read (§0.5
/// [M0-D267]: they were the ring's round it); `objects` is how many the world holds.
pub fn view(star: Option<&Facts>, objects: usize, paused: bool) -> StarPanel {
    let heading = strings::get("star.heading").to_string();
    let Some(star) = star else {
        return StarPanel { heading, lines: Vec::new(), note: Some(strings::get("star.none").to_string()) };
    };
    let mut lines = vec![strings::get(&stage_key(star.stage, star.supergiant)).to_string(), fill("star.mass", &[("mass", &format::mass(star.mass_suns)), ("share", &format::percent(star.cloud_share))])];
    match star.readout {
        Some(Readout::Predicted(prediction)) => {
            lines.push(fill("star.fate", &[("fate", &fate_text(prediction))]));
            if star.spun {
                lines.push(strings::get("star.spin").to_string());
            }
        }
        Some(Readout::Ended(ending)) => lines.push(fill("star.ending", &[("ending", strings::get(ending.key()))])),
        None => {}
    }
    if remnant::ringed(star.stage) {
        lines.push(strings::get("star.remnant").to_string());
    }
    lines.push(fill("star.age", &[("age", &format::age(star.age_years))]));
    if let Some(rate) = star.rate.filter(|_| !paused) {
        lines.push(if rate < STILL_RATE {
            strings::get("star.rate_still").to_string()
        } else {
            fill("star.rate", &[("rate", &format::rate(rate))])
        });
    }
    if star.stage != Stage::BlackHole {
        lines.push(match star.surface_kelvin {
            Some(kelvin) => fill("star.surface", &[("temperature", &format::reading(kelvin))]),
            None => strings::get("star.surface_dark").to_string(),
        });
        lines.push(fill("star.core", &[("temperature", &format::reading(star.core_kelvin))]));
    }
    let note = (objects > 1).then(|| strings::get("star.select_hint").to_string());
    StarPanel { heading, lines, note }
}

/// The objects of a world and the readouts they feed (M0-T69, M0-T72, M0-T73), and which of them is selected.
pub struct Stars {
    physics: Physics,
    cal: Calibration,
    world_width: u32,
    tracker: Tracker,
    stages: StageTracker,
    ages: AgeClock,
    predictor: Predictor,
    translations: Translations,
    /// The sim time of the last frame (the world's start before the first): a frame's sim_dt is the difference.
    last_sim: f64,
    /// The wall time of that frame, and of the first frame the age clock had each object in: two instants make a rate.
    last_wall: f64,
    clocked: BTreeMap<u32, f64>,
    /// Each object's displayed remnant stage and the sim time of the first frame that showed it (§1.9.5).
    remnants: BTreeMap<u32, (Stage, f64)>,
    /// What the name of each object reads before it ignites ([`Young`]).
    young: BTreeMap<u32, Young>,
    /// Each object's mass when it first showed core collapse or a stage after it: the supernova's line names the ending it pointed
    /// to (§0.5 [M0-D253]).
    collapse_mass: BTreeMap<u32, f64>,
    /// The objects that showed a supernova and have been ringed since: `star.mass` leaves out what escapes them (m1_contrat.md §1.6).
    exploded: BTreeSet<u32>,
    /// The most M each object has held since its id was given — `star.mass`'s «of its cloud» (§0.5 [M0-D268]).
    peak_mass: BTreeMap<u32, f64>,
    /// The objects a drop with a spin marked (m1_contrat.md §1.10): the mark goes with the id.
    spun: BTreeSet<u32>,
    /// The drops with a spin that land in the frame about to be read: each cloud's cell and radius.
    landed: Vec<([u32; 2], f64)>,
    /// The last frame's sinks as the inspector names them (§0.5 [M0-D267]).
    holes: Vec<Hole>,
    /// c_sb (§2.7), of a sink's accretion radius (§2.6).
    c_sb: f64,
    /// The tracker's id of the object last right-clicked (§1.9.6); none: the heaviest.
    selected: Option<u32>,
}

impl Stars {
    /// The observers of a new world `world_width` cells wide, its sim time at `start_sim_time`.
    pub fn new(physics: &Physics, cal: &Calibration, world_width: u32, start_sim_time: f64) -> Result<Stars, String> {
        Ok(Stars {
            physics: physics.clone(),
            cal: cal.clone(),
            world_width,
            // The same wisp threshold the slow-down's observers use (sr_engine::watch::Watch::new).
            tracker: Tracker::new(TrackerConfig::from_physics(physics, SUN_MASS_NOMINAL)),
            stages: StageTracker::new(cal.m_ch_sb),
            ages: AgeClock::from_calibration(cal).map_err(|e| e.to_string())?,
            predictor: Predictor::new(cal.m_ign_sb, cal.m_ch_sb, cal.m_up_sb, cal.m_bh_sb).map_err(|e| e.to_string())?,
            translations: Translations::new(cal, physics).map_err(|e| e.to_string())?,
            last_sim: start_sim_time,
            last_wall: f64::NEG_INFINITY,
            clocked: BTreeMap::new(),
            remnants: BTreeMap::new(),
            young: BTreeMap::new(),
            collapse_mass: BTreeMap::new(),
            exploded: BTreeSet::new(),
            peak_mass: BTreeMap::new(),
            spun: BTreeSet::new(),
            landed: Vec::new(),
            holes: Vec::new(),
            c_sb: physics.get("c_sb").ok_or("physics.json holds no c_sb")?,
            selected: None,
        })
    }

    /// A new world's observers: no object, no selection, the sim time running from `start_sim_time`.
    pub fn restart(&mut self, start_sim_time: f64) {
        *self = Stars::new(&self.physics, &self.cal, self.world_width, start_sim_time).expect("the same inputs built the observers once");
    }

    /// A frame of whole steps in ([`Stars::update_ended`]).
    #[cfg(test)]
    pub fn update(&mut self, summary: &BlockSummary, at: At, wall: f64) {
        self.update_ended(summary, at, at.sim_time - self.last_sim, wall);
    }

    /// A frame's block summary in, taken `at` its end, at wall time `wall` (s, any monotonic clock): the objects, their stages
    /// and ages after it. `ended_dt` is the Δt of the steps that ended in the frame, which its light covers
    /// ([`Tracker::update_ended`]).
    pub fn update_ended(&mut self, summary: &BlockSummary, at: At, ended_dt: f64, wall: f64) {
        let sim_dt = at.sim_time - self.last_sim;
        self.last_sim = at.sim_time;
        let objects = self.tracker.update_ended(&report(summary, self.world_width, sim_dt), ended_dt).to_vec();
        self.stages.update(&objects, at.sim_time);
        let shown = |id: u32| self.stages.stage(id).and_then(|s| s.shown);
        self.remnants.retain(|id, _| objects.iter().any(|o| o.id == *id));
        self.young.retain(|id, _| objects.iter().any(|o| o.id == *id));
        self.collapse_mass.retain(|id, _| objects.iter().any(|o| o.id == *id));
        self.exploded.retain(|id| objects.iter().any(|o| o.id == *id));
        for o in &objects {
            if let Some(stage) = self.stages.stage(o.id) {
                self.young.entry(o.id).or_default().read(&stage, at.sim_time);
            }
            if shown(o.id).is_some_and(remnant::ringed) {
                self.collapse_mass.entry(o.id).or_insert(o.mass);
            } else {
                self.collapse_mass.remove(&o.id);
                self.exploded.remove(&o.id);
            }
            if shown(o.id) == Some(Stage::Supernova) {
                self.exploded.insert(o.id);
            }
            match shown(o.id).filter(|s| Ending::of_stage(*s).is_some()) {
                Some(stage) => {
                    let held = self.remnants.entry(o.id).or_insert((stage, at.sim_time));
                    if held.0 != stage {
                        *held = (stage, at.sim_time);
                    }
                }
                None => {
                    self.remnants.remove(&o.id);
                }
            }
        }
        // The clock banks the stage the panel names before ignition (m1_contrat.md §1.5), else the shown stage, or the burning
        // one the ladder holds the display above (§0.5 [M0-D228]).
        let banked = |id: u32| {
            self.young.get(&id).and_then(|y| y.name(shown(id))).or_else(|| self.stages.stage(id).and_then(|s| s.burning()))
        };
        self.ages.update(at.sim_time, wall, &objects, banked);
        self.last_wall = wall;
        self.clocked.retain(|id, _| self.ages.age(*id).is_some());
        for o in objects.iter().filter(|o| self.ages.age(o.id).is_some()) {
            self.clocked.entry(o.id).or_insert(wall);
        }
        self.keep_peaks(&objects);
        self.keep_marks(&objects);
        self.keep_holes(summary);
        if self.selected.is_some_and(|id| !objects.iter().any(|o| o.id == id)) {
            self.selected = None;
        }
    }

    /// A frame with no step in (§0.5 [M0-D261], the paused clock's edit frame): the objects of the edited state —
    /// their mass, centre, radius and centre cell, so the fate the mass points to — each keeping the powers its id had
    /// ([`Tracker::refresh`]). No time passed, so nothing that counts time moves: the stages and their 3-result hold, the
    /// ages, the remnant holds and the sim time stay as the last frame left them; an object new to this frame is the cold
    /// cloud it begins as, at age 0, until a step. What an edit took away goes with its object, as on any frame.
    pub fn refresh(&mut self, summary: &BlockSummary) {
        let objects = self.tracker.refresh(&report(summary, self.world_width, 0.0)).to_vec();
        self.remnants.retain(|id, _| objects.iter().any(|o| o.id == *id));
        self.young.retain(|id, _| objects.iter().any(|o| o.id == *id));
        self.collapse_mass.retain(|id, _| objects.iter().any(|o| o.id == *id));
        self.exploded.retain(|id| objects.iter().any(|o| o.id == *id));
        self.keep_peaks(&objects);
        self.keep_marks(&objects);
        self.keep_holes(summary);
        if self.selected.is_some_and(|id| !objects.iter().any(|o| o.id == id)) {
            self.selected = None;
        }
    }

    /// Each object's peak M, raised by this frame's M (an edit's included): a gone id's peak goes with it, a new id starts
    /// at its own M (§0.5 [M0-D268]).
    fn keep_peaks(&mut self, objects: &[Object]) {
        self.peak_mass.retain(|id, _| objects.iter().any(|o| o.id == *id));
        for o in objects {
            let peak = self.peak_mass.entry(o.id).or_insert(o.mass);
            *peak = peak.max(o.mass);
        }
    }

    /// A drop with a spin lands in the next frame read: `radius` cells round `cell` (ui::banner::Frames).
    pub fn spun_landed(&mut self, cell: [u32; 2], radius: f64) {
        self.landed.push((cell, radius));
    }

    /// A gone id's mark goes with it; in the frame a spun drop lands, every object whose centre lies within the cloud's
    /// radius of the drop's cell is marked (m1_contrat.md §1.10).
    fn keep_marks(&mut self, objects: &[Object]) {
        self.spun.retain(|id| objects.iter().any(|o| o.id == *id));
        for (cell, radius) in self.landed.drain(..) {
            let at = [f64::from(cell[0]) + 0.5, f64::from(cell[1]) + 0.5];
            let inside = objects.iter().filter(|o| (o.centre[0] - at[0]).hypot(o.centre[1] - at[1]) <= radius);
            self.spun.extend(inside.map(|o| o.id));
        }
    }

    /// The frame's sinks, each with its accretion radius (§2.6) and its own mass in Suns (§0.5 [M0-D267]).
    fn keep_holes(&mut self, summary: &BlockSummary) {
        self.holes = summary
            .sinks
            .iter()
            .map(|s| Hole { centre: [s.x, s.y], radius: r_acc(G, s.m, self.c_sb), mass_suns: self.translations.mass.to_suns(s.m) })
            .collect();
    }

    /// The last frame's sinks as the inspector reads them, for the legend's cursor mark (§0.5 [M0-D278]).
    pub fn holes(&self) -> &[Hole] {
        &self.holes
    }

    /// The inspector's panel for the cell under the cursor (§4.6): `inspect.black_hole` inside a sink's radius, whatever the
    /// cell itself holds — its own gas is vacuum, the mass is the sink's (§0.5 [M0-D267]) —, else `reading`, the engine's last
    /// reply, through [`inspect_view`]; `inspect.empty` with no cell hovered.
    pub fn cell_panel(&self, hover: Option<[u32; 2]>, reading: Option<&Cell>) -> CellPanel {
        match hover.and_then(|cell| remnant::hole_at(&self.holes, cell)) {
            Some(hole) => hole_view(hole.mass_suns),
            None => inspect_view(hover.and(reading)),
        }
    }

    /// How many objects the world holds.
    /// Only those that hold together: one whose mass is mostly escaping, the gas a blast threw off, is no star to select
    /// (m1_contrat.md §1.6).
    pub fn count(&self) -> usize {
        self.tracker.objects().iter().filter(|o| o.unbound < ESCAPING_SHARE * o.mass).count()
    }

    /// The mass `star.mass` reads (m1_contrat.md §1.6): M, and once the star has exploded only what it holds, M − M_unb. The
    /// blast's gas is on its way out; counted, it left in one read where it thinned to an object of its own (M1-D1).
    fn held_mass(&self, o: &Object) -> f64 {
        if self.exploded.contains(&o.id) {
            (o.mass - o.unbound).max(0.0)
        } else {
            o.mass
        }
    }

    /// The selected object (§1.9.6): the one last right-clicked while it lasts, else the heaviest.
    fn current(&self) -> Option<&Object> {
        let objects = self.tracker.objects();
        self.selected
            .and_then(|id| objects.iter().find(|o| o.id == id))
            .or_else(|| objects.iter().max_by(|a, b| a.mass.total_cmp(&b.mass)))
    }

    /// The selected object's tracker id.
    #[cfg(test)]
    pub fn selected(&self) -> Option<u32> {
        self.current().map(|o| o.id)
    }

    /// A right click on world cell `cell` (§4.10): selects the object under it — the nearest centre among those whose
    /// radius (at least [`MIN_PICK_RADIUS`]) holds the cell. Over empty space the selection stays.
    pub fn select_at(&mut self, cell: [u32; 2]) {
        let at = [f64::from(cell[0]) + 0.5, f64::from(cell[1]) + 0.5];
        let picked = self
            .tracker
            .objects()
            .iter()
            .map(|o| (o, (o.centre[0] - at[0]).hypot(o.centre[1] - at[1])))
            .filter(|(o, d)| *d <= o.radius.max(MIN_PICK_RADIUS))
            .min_by(|a, b| a.1.total_cmp(&b.1))
            .map(|(o, _)| o.id);
        if picked.is_some() {
            self.selected = picked;
        }
    }

    /// The centres of the objects ringed as remnants (ui::remnant, §0.5 [M0-D138]): each whose shown stage is from core
    /// collapse on, every object and not only the selected one.
    pub fn remnant_centres(&self) -> Vec<[f64; 2]> {
        self.tracker
            .objects()
            .iter()
            .filter(|o| self.stages.stage(o.id).and_then(|s| s.shown).is_some_and(remnant::ringed))
            .map(|o| o.centre)
            .collect()
    }

    /// The age rate of object `id` as read at wall time `wall` (m1_contrat.md §1.4). The clock alone reads 0 from a single
    /// instant and after a stall, which is no rate, not a standing age.
    fn rate(&self, id: u32, wall: f64) -> Option<f64> {
        let two_instants = self.clocked.get(&id).is_some_and(|&first| first < self.last_wall);
        self.ages.rate(id, wall).filter(|_| two_instants && self.last_wall > wall - RATE_WINDOW)
    }

    /// The selected star's readout at wall time `wall` (s): none with no object.
    pub fn facts(&self, wall: f64) -> Option<Facts> {
        let o = self.current()?;
        let shown = self.stages.stage(o.id).and_then(|s| s.shown);
        // The hold reads the degenerate centre's τ, else τ_dyn — as the engine's `ending` does (§0.5 [M0-D161]).
        let held_t = self.remnants.get(&o.id).map_or(0.0, |&(_, since)| self.last_sim - since);
        let display = Shown { stage: shown, held_t, tau_dyn: hold_tau(o), collapse_mass_sb: self.collapse_mass.get(&o.id).copied() };
        Some(Facts {
            // Until a stage has held (§1.9.3) the star is the cold cloud it began as. The fate and the ending read the
            // tracker's stage, whatever name stands in for it (m1_contrat.md §1.5).
            stage: self.young.get(&o.id).and_then(|y| y.name(shown)).or(shown).unwrap_or(Stage::Cloud),
            supergiant: o.mass >= self.cal.m_up_sb,
            mass_suns: self.translations.mass.to_suns(self.held_mass(o)),
            cloud_share: self.peak_mass.get(&o.id).filter(|&&peak| peak > 0.0).map_or(100.0, |&peak| 100.0 * self.held_mass(o) / peak),
            readout: self.predictor.shown_readout(o.mass, display),
            spun: self.spun.contains(&o.id),
            age_years: self.ages.age(o.id).unwrap_or(0.0),
            rate: self.rate(o.id, wall),
            // The light flowing out of the star itself, not its share of the light at the world's border (m1_contrat.md §1.8).
            surface_kelvin: (o.outflow > 0.0 && o.radius > 0.0).then(|| self.translations.surface_kelvin(o.outflow, o.radius)),
            core_kelvin: self.translations.temp.to_kelvin(o.t_c),
        })
    }

    /// The ids of the stage the panel names, §1.5's wait included, and of the ending it shows as `star.ending` (the web
    /// page's `srStage` and `srEnding`, m1_contrat.md §3.1): each empty when the panel has none.
    #[cfg(target_arch = "wasm32")]
    pub fn ids(&self, wall: f64) -> (&'static str, &'static str) {
        let Some(star) = self.facts(wall) else { return ("", "") };
        let ending = match star.readout {
            Some(Readout::Ended(ending)) => ending.key().trim_start_matches("ending."),
            _ => "",
        };
        (star.stage.id(), ending)
    }

    /// The panel of the selected star at wall time `wall`, `paused` hiding the rate.
    pub fn panel(&self, wall: f64, paused: bool) -> StarPanel {
        view(self.facts(wall).as_ref(), self.count(), paused)
    }
}

/// Most species the cell's mix lists (§4.6).
const MIX_ITEMS: usize = 3;

/// The least share of a cell's mass, in percent, that a species must hold to be listed (§4.6).
const MIX_MIN_PERCENT: f64 = 0.5;

/// What the inspector reads of a cell that holds gas, in the units a reader sees (§4.12).
#[derive(Clone, Debug, PartialEq)]
pub struct CellFacts {
    /// (element name, percent of the cell's mass), the largest share first.
    pub mix: Vec<(String, f64)>,
    pub kelvin: f64,
    pub density: f64,
    /// |u| in cells per time unit.
    pub speed: f64,
    /// |u| over the cell's wave speed √(2Π/Σ).
    pub mach: f64,
}

/// The cell under the cursor as the inspector reads it (§4.6): gas, or vacuum below `sigma_vac`.
#[derive(Clone, Debug, PartialEq)]
pub enum Cell {
    Vacuum,
    Gas(CellFacts),
}

/// The inspector of the right panel (§4.6): its heading and one line each.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct CellPanel {
    pub heading: String,
    pub lines: Vec<String>,
}

/// The inspector's panel for `cell` (§4.6): the mix, `inspect.temperature`, `inspect.density`, `inspect.speed`; `inspect.vacuum`
/// for an empty cell; `inspect.empty` when there is none — the cursor is outside the world (D6).
pub fn inspect_view(cell: Option<&Cell>) -> CellPanel {
    let heading = strings::get("inspect.heading").to_string();
    let lines = match cell {
        None => vec![strings::get("inspect.empty").to_string()],
        Some(Cell::Vacuum) => vec![strings::get("inspect.vacuum").to_string()],
        Some(Cell::Gas(c)) => {
            let mix: Vec<(&str, f64)> = c.mix.iter().map(|(name, p)| (name.as_str(), *p)).collect();
            let mut lines = Vec::new();
            if !mix.is_empty() {
                lines.push(format::inspect_mix(&mix));
            }
            lines.push(format::inspect_temperature(c.kelvin));
            lines.push(format::inspect_density(c.density));
            lines.push(format::inspect_speed(c.speed, c.mach));
            lines
        }
    };
    CellPanel { heading, lines }
}

/// The inspector's panel over a black hole of `mass_suns` (§0.5 [M0-D267]): `inspect.black_hole` alone.
fn hole_view(mass_suns: f64) -> CellPanel {
    let line = fill("inspect.black_hole", &[("mass", &format::mass(mass_suns))]);
    CellPanel { heading: strings::get("inspect.heading").to_string(), lines: vec![line] }
}

/// An inspector line as drawn (§4.6 [M0-D264]): every space inside a reading non-breaking (U+00A0, which egui never wraps at),
/// so the panel's edge wraps a line between its readings only — after the mix's `·` and before a parenthesised reading
/// («(Mach …)», «(sandbox units)») — never a label from its number («Carbon» / «0.920%», walk 2's TW2-W27). The view model's
/// `lines` keep the table's plain spaces.
pub fn drawn_line(line: &str) -> String {
    let chars: Vec<char> = line.chars().collect();
    let breaks = |i: usize| (i > 0 && chars[i - 1] == '·') || chars.get(i + 1) == Some(&'(');
    chars.iter().enumerate().map(|(i, &c)| if c == ' ' && !breaks(i) { '\u{a0}' } else { c }).collect()
}

/// Turns the engine's reply for one cell into what the inspector shows: the species names and the composition's μ and Y_e,
/// the pressure law for the Mach number, the temperature's translation to kelvins, `sigma_vac` for the vacuum.
pub struct Reader {
    eos: Eos,
    elements: Elements,
    translations: Translations,
    sigma_vac: f64,
}

impl Reader {
    pub fn new(physics: &Physics, cal: &Calibration, elements: &Elements) -> Result<Reader, String> {
        Ok(Reader {
            eos: Eos::from_physics(physics).map_err(|e| e.to_string())?,
            elements: elements.clone(),
            translations: Translations::new(cal, physics).map_err(|e| e.to_string())?,
            sigma_vac: physics.get("sigma_vac").ok_or("physics.json holds no sigma_vac")?,
        })
    }

    /// The cell `reply` describes. Below `sigma_vac` a cell is vacuum (§2.8); otherwise its mix is the (up to three) species of
    /// at least [`MIX_MIN_PERCENT`] of the mass, largest first, ties by species id.
    pub fn read(&self, reply: &InspectReply) -> Cell {
        let sigma = f64::from(reply.sigma);
        if sigma < self.sigma_vac {
            return Cell::Vacuum;
        }
        let x: [f64; N_SPECIES] = std::array::from_fn(|k| f64::from(reply.x[k]));
        let mut shares: Vec<(usize, f64)> = x.iter().map(|f| f * 100.0).enumerate().collect();
        // A share is read from an f32 fraction: 0.5 % arrives as 0.4999999…, and still counts as 0.5.
        shares.retain(|&(_, p)| p >= MIX_MIN_PERCENT * (1.0 - 1e-6));
        shares.sort_by(|a, b| b.1.total_cmp(&a.1).then(a.0.cmp(&b.0)));
        let mix = shares.iter().take(MIX_ITEMS).map(|&(k, p)| (self.elements.species()[k].name.clone(), p)).collect();

        let comp = self.elements.composition(&x);
        let eps_th = Eos::eps_th_of_t(f64::from(reply.temperature), 1.0 / comp.inv_mu);
        let pi = self.eos.pi(sigma, eps_th, comp.y_e, x[N_SPECIES - 1]);
        let speed = f64::from(reply.u[0]).hypot(f64::from(reply.u[1]));
        let c2 = Eos::wave_speed_sq(sigma, pi);
        Cell::Gas(CellFacts {
            mix,
            kelvin: self.translations.temp.to_kelvin(f64::from(reply.temperature)),
            density: sigma,
            speed,
            mach: if c2 > 0.0 { speed / c2.sqrt() } else { 0.0 },
        })
    }
}

/// One cell request in flight at a time (§3.1's `inspect` is a readback): while one waits for its reply nothing more is asked,
/// and the next request is for the cell hovered then — the latest cell wins, never a queue of old ones.
#[derive(Default)]
pub struct Asker {
    in_flight: bool,
}

impl Asker {
    /// The cell to request this frame, given the cell under the cursor: none while a reply is awaited or nothing is hovered.
    pub fn next(&mut self, hover: Option<[u32; 2]>) -> Option<[u32; 2]> {
        if self.in_flight {
            return None;
        }
        self.in_flight = hover.is_some();
        hover
    }

    /// The request's reply came back, or the request was refused: the next frame may ask again.
    pub fn answered(&mut self) {
        self.in_flight = false;
    }
}

#[cfg(test)]
mod star_tests {
    use super::*;
    use crate::ui::banner::Frames;
    use sr_engine::step::latch::FrameReport;
    use sr_engine::summary::{Block, Frame};
    use sr_physics::time::TimeControl;
    use sr_physics::calibration;
    use sr_physics::observe::ending::Fate;

    fn facts() -> Facts {
        Facts {
            stage: Stage::MainSequence,
            supergiant: false,
            mass_suns: 1.0,
            cloud_share: 97.8,
            readout: Some(Readout::Predicted(Prediction::Sure(Fate::WhiteDwarf))),
            spun: false,
            age_years: 4.57e9,
            rate: Some(12_300.0),
            surface_kelvin: Some(5770.0),
            core_kelvin: 15.7e6,
        }
    }

    fn lines(f: &Facts, paused: bool) -> Vec<String> {
        view(Some(f), 1, paused).lines
    }

    #[test]
    fn each_line_is_byte_exact_in_the_contracts_order() {
        let panel = view(Some(&facts()), 1, false);
        assert_eq!(panel.heading, "Star");
        assert_eq!(
            panel.lines,
            [
                "Main sequence: burning hydrogen",
                "Mass: 1.00 Suns · 97.8% of its cloud",
                "Fate: white dwarf",
                "Age: 4.57 billion years",
                "1 s ≈ 12.3 thousand years",
                "Surface: 5,770 K",
                "Core: 15.7 million K",
            ]
        );
        assert_eq!(panel.note, None, "one star: nothing under the readout");
    }

    #[test]
    fn the_supergiant_rows_switch_at_m_up() {
        let at = |stage, supergiant| lines(&Facts { stage, supergiant, ..facts() }, false)[0].clone();
        assert_eq!(at(Stage::HShell, false), "Red giant: burning a hydrogen shell");
        assert_eq!(at(Stage::HShell, true), "Supergiant: burning a hydrogen shell");
        assert_eq!(at(Stage::HeCore, false), "Red giant: burning helium");
        assert_eq!(at(Stage::HeCore, true), "Supergiant: burning helium");
        // The other rows do not change with the mass: the heavy stages are Supergiant already, the Giant row has no twin.
        assert_eq!(at(Stage::HeShell, true), "Giant: burning a helium shell");
        assert_eq!(at(Stage::CBurn, false), "Supergiant: burning carbon");
        // And the star's own mass crosses at M_up exactly.
        let (physics, cal) = (Physics::shipped().unwrap(), shipped());
        let mut stars = Stars::new(&physics, &cal, 600, 0.0).unwrap();
        // M0-D163: the summary's mass is f32 — the first f32 at or above M_up (4,449.36279400508 rounds down to below it).
        let m_up = cal.m_up_sb as f32;
        let m_up = if f64::from(m_up) < cal.m_up_sb { m_up.next_up() } else { m_up };
        stars.update(&summary(&[(0, 0, m_up)]), At { step: 1, sim_time: 0.1 }, 0.0);
        assert!(stars.facts(0.0).unwrap().supergiant, "M = M_up reads Supergiant");
        stars.restart(0.0);
        stars.update(&summary(&[(0, 0, (cal.m_up_sb * 0.99) as f32)]), At { step: 1, sim_time: 0.1 }, 0.0);
        assert!(!stars.facts(0.0).unwrap().supergiant, "below M_up it does not");
    }

    #[test]
    fn every_stage_has_a_label_row() {
        for stage in sr_physics::observe::stages::stage_order() {
            for supergiant in [false, true] {
                let label = lines(&Facts { stage, supergiant, ..facts() }, false)[0].clone();
                assert!(!label.is_empty(), "{stage:?}");
            }
        }
    }

    #[test]
    fn the_ending_replaces_the_fate() {
        let ended = Facts { stage: Stage::NeutronStar, readout: Some(Readout::Ended(Ending::NeutronStar)), ..facts() };
        let got = lines(&ended, false);
        assert_eq!(got[2], "Ending: neutron star");
        assert!(got.iter().all(|l| !l.starts_with("Fate:")), "no fate beside an ending: {got:?}");
        let supernova = Facts { readout: Some(Readout::Predicted(Prediction::Sure(Fate::Supernova))), ..facts() };
        assert_eq!(lines(&supernova, false)[2], "Fate: supernova, then a neutron star");
        for (ending, text) in [
            (Ending::FailedStar, "failed star"),
            (Ending::WhiteDwarf, "white dwarf"),
            (Ending::NeutronStar, "neutron star"),
            (Ending::BlackHole, "black hole"),
        ] {
            assert_eq!(lines(&Facts { readout: Some(Readout::Ended(ending)), ..facts() }, false)[2], format!("Ending: {text}"));
        }
    }

    #[test]
    fn a_close_call_names_both_fates() {
        let close = Facts { readout: Some(Readout::Predicted(Prediction::CloseCall(Fate::WhiteDwarf, Fate::Supernova))), ..facts() };
        assert_eq!(lines(&close, false)[2], "Fate: white dwarf or supernova, then a neutron star (close call)");
    }

    #[test]
    fn the_rate_is_hidden_while_paused_and_before_it_exists() {
        let running = lines(&facts(), false);
        let paused = lines(&facts(), true);
        assert!(running.iter().any(|l| l.starts_with("1 s ≈")));
        assert!(paused.iter().all(|l| !l.starts_with("1 s ≈")), "paused: {paused:?}");
        assert_eq!(paused.len() + 1, running.len(), "the rate is the only line paused takes away");
        let none = lines(&Facts { rate: None, ..facts() }, false);
        assert_eq!(none, paused, "no rate yet reads as paused");
    }

    /// §1.4's four cases side by side (G-STILL): paused, no line; no rate yet, or no frame in the last wall second, no
    /// line; under 0.01 milliseconds a second, `star.rate_still`; else `star.rate`.
    #[test]
    fn a_standing_age_reads_still_only_while_the_clock_runs() {
        const STILL: &str = "Age stands still until the next stage";
        let rate_line = |lines: Vec<String>| lines.into_iter().find(|l| l == STILL || l.starts_with("1 s ≈"));
        let read = |rate: f64, paused: bool| rate_line(lines(&Facts { rate: Some(rate), ..facts() }, paused));
        // 0.01 milliseconds is 3.169e-13 years.
        for rate in [0.0, 3.16e-13] {
            assert_eq!(read(rate, false).as_deref(), Some(STILL), "running at {rate}");
            assert_eq!(read(rate, true), None, "paused at {rate}");
        }
        assert_eq!(read(3.17e-13, false).as_deref(), Some("1 s ≈ 0.0100 milliseconds"));

        // Through the observers, on cold gas with nothing burning (a timed stage, whose age follows the sim time): one
        // instant of the clock is no rate yet.
        let mut stars = stars();
        let step = |stars: &mut Stars, n: u64, sim_time: f64, wall: f64| {
            let mut cold = summary(&[(0, 0, 3000.0)]);
            for block in &mut cold.blocks {
                (block.max_t, block.nuclear) = (0.0, [0.0; 7]);
            }
            stars.update(&cold, At { step: n, sim_time }, wall);
        };
        let mut n = 0;
        while stars.clocked.is_empty() {
            n += 1;
            assert!(n < 100, "the clock never saw the star");
            step(&mut stars, n, 0.1 * n as f64, n as f64 / 60.0);
        }
        let wall = n as f64 / 60.0;
        assert_eq!(rate_line(stars.panel(wall + 0.01, false).lines), None, "one instant");
        step(&mut stars, n + 1, 0.1 * (n + 1) as f64, wall + 0.1);
        let moving = rate_line(stars.panel(wall + 0.1, false).lines).expect("two instants");
        assert!(moving.starts_with("1 s ≈"), "{moving}");
        // The sim time stops while frames keep coming: the age stands.
        let sim_time = 0.1 * (n + 1) as f64;
        for k in 1..=20 {
            step(&mut stars, n + 1, sim_time, wall + 0.1 + 0.1 * k as f64);
        }
        let last = wall + 2.1;
        assert_eq!(rate_line(stars.panel(last, false).lines).as_deref(), Some(STILL));
        assert_eq!(rate_line(stars.panel(last, true).lines), None, "paused");
        // No frame in the last wall second (a stall, a resume before its first frame): no line, not a standing age.
        assert_eq!(rate_line(stars.panel(last + 1.5, false).lines), None, "stalled");
    }

    #[test]
    fn no_object_reads_star_none_and_several_add_the_hint() {
        let none = view(None, 0, false);
        assert_eq!((none.heading.as_str(), none.lines.len()), ("Star", 0));
        assert_eq!(none.note.as_deref(), Some("No star yet. Paint gas or drop a star."));
        let many = view(Some(&facts()), 2, false);
        assert_eq!(many.note.as_deref(), Some("Right-click a star to select it."));
        assert_eq!(many.lines, view(Some(&facts()), 1, false).lines, "the hint sits under the same readout");
    }

    fn shipped() -> Calibration {
        calibration::resolve(calibration::EMBEDDED, true).unwrap().expect("the shipped calibration")
    }

    /// A summary of an 8-row box 48 cells wide (12 blocks a row, two rows): `stars` are (block column, block row, mass), each
    /// star one block holding gas with its densest cell at the block's (2, 2).
    pub(super) fn summary(stars: &[(u32, u32, f32)]) -> BlockSummary {
        let mut x = [0.0f32; 10];
        (x[0], x[1]) = (0.7, 0.3);
        let empty = Block {
            mass: 0.0,
            mx: 0.0,
            my: 0.0,
            momentum: [0.0; 2],
            kinetic: 0.0,
            thermal: 0.0,
            cold: 0.0,
            pressure: 0.0,
            species: [0.0; 10],
            phi_m: 0.0,
            max_cell: 0,
            max_sigma: 0.0,
            max_t: 0.0,
            max_x: [0.0; 10],
            cold_ratio: 0.0,
            radiated: 0.0,
            nuclear: [0.0; 7],
            neutrino_lost: 0.0,
            neutrino_deposited: 0.0,
            unbound: 0.0,
            sinks: 0,
            outflow: 0.0,
            turning: 0.0,
        };
        let mut blocks = vec![empty.clone(); 24];
        for &(col, row, mass) in stars {
            let (cx, cy) = (col * 4 + 2, row * 4 + 2);
            blocks[(row * 12 + col) as usize] = Block {
                mass,
                mx: mass * (cx as f32 + 0.5),
                my: mass * (cy as f32 + 0.5),
                thermal: 100.0,
                pressure: 50.0,
                species: x.map(|f| mass * f),
                phi_m: -1e4,
                max_cell: cy * 600 + cx,
                max_sigma: 200.0,
                max_t: 30.0,
                max_x: x,
                radiated: 1.0,
                outflow: 10.0,
                nuclear: [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                ..empty.clone()
            };
        }
        BlockSummary { origin: [0, 0], size: [48, 8], columns: 12, blocks, held: false, sinks: Vec::new() }
    }

    fn stars() -> Stars {
        Stars::new(&Physics::shipped().unwrap(), &shipped(), 600, 0.0).unwrap()
    }

    fn frame(stars: &mut Stars, n: u64, held: &[(u32, u32, f32)]) {
        stars.update(&summary(held), At { step: n, sim_time: 0.1 * n as f64 }, n as f64 / 60.0);
    }

    /// One light object's block as the stage rows read it (M0 §1.9.3): `Failed` cold matter at rest that holds itself up and
    /// burns nothing, `Dark` that matter in a frame with no light (it reads protostar), `Cloud` warm gas with little support,
    /// `Collapsing` that gas with a second block falling onto it.
    #[derive(Clone, Copy)]
    enum Gas {
        Cloud,
        Collapsing,
        Failed,
        Dark,
    }

    fn light(gas: Gas) -> BlockSummary {
        let mut s = summary(&[(1, 0, 3000.0)]);
        s.blocks[1].nuclear[0] = 0.0;
        match gas {
            Gas::Cloud => {}
            Gas::Collapsing => {
                let mut falling = s.blocks[1].clone();
                (falling.mx, falling.max_sigma, falling.momentum) = (falling.mass * 10.5, 100.0, [-1e5, 0.0]);
                s.blocks[2] = falling;
            }
            Gas::Failed => (s.blocks[1].cold_ratio, s.blocks[1].pressure) = (1.0, 1e5),
            Gas::Dark => (s.blocks[1].cold_ratio, s.blocks[1].pressure, s.blocks[1].radiated) = (1.0, 1e5, 0.0),
        }
        s
    }

    /// Frames of one t.u. each, the last at sim time `to`.
    fn play(stars: &mut Stars, gas: Gas, to: u32) {
        for n in stars.last_sim as u32 + 1..=to {
            stars.update(&light(gas), At { step: u64::from(n), sim_time: f64::from(n) }, f64::from(n) / 60.0);
        }
    }

    /// The stage the tracker shows, the panel's first line and the age in years.
    fn named(stars: &Stars) -> (Option<Stage>, String, f64) {
        let id = stars.selected().unwrap();
        let shown = stars.stages.stage(id).and_then(|s| s.shown);
        (shown, stars.panel(0.0, true).lines[0].clone(), stars.facts(0.0).unwrap().age_years)
    }

    /// M1-T8 (m1_contrat.md §1.5, G-NAME): gas the tracker reads as a failed star from its first result reads «Gas cloud»
    /// until 10 t.u. of that without a break, its age a cloud's; the fate says «failed star» all along, the ending takes its
    /// own hold from the same first frame, and the 10⁸ years per t.u. start with the name. The hold reads sim time: frames
    /// with no time in them move nothing.
    #[test]
    fn a_light_stroke_reads_gas_cloud_until_ten_time_units_as_a_failed_star() {
        const FAILED: &str = "Failed star: too light to ignite";
        let mut stars = stars();
        // The third result in a row is shown (§1.9.3): the count starts at t = 3.
        play(&mut stars, Gas::Failed, 3);
        assert_eq!(named(&stars).0, Some(Stage::FailedStar));
        play(&mut stars, Gas::Failed, 12);
        let (shown, line, age) = named(&stars);
        assert_eq!((shown, line.as_str()), (Some(Stage::FailedStar), "Gas cloud"), "9 t.u. in");
        assert!(age > 0.0 && age <= 1e6, "a cloud's age: {age}");
        let fate = "Fate: failed star (too light to ignite)".to_string();
        assert!(stars.panel(0.0, true).lines.contains(&fate), "{:?}", stars.panel(0.0, true));
        for n in 13..=40 {
            stars.update(&light(Gas::Failed), At { step: n, sim_time: 12.0 }, n as f64 / 60.0);
        }
        assert_eq!(named(&stars).1, "Gas cloud", "no sim time, no count");
        play(&mut stars, Gas::Failed, 13);
        let (_, line, at_the_name) = named(&stars);
        assert_eq!(line, FAILED, "10 t.u. in: the change");
        assert!(at_the_name < 2e6, "under 2 million years when first called a failed star: {at_the_name}");
        play(&mut stars, Gas::Failed, 14);
        assert_eq!(named(&stars).1, FAILED, "11 t.u. in");
        play(&mut stars, Gas::Failed, 23);
        let (_, line, age) = named(&stars);
        assert_eq!(line, FAILED, "20 t.u. in");
        assert!((age - at_the_name - 1e9).abs() < 1.0, "10⁸ years a t.u. from the name on: {at_the_name} → {age}");
        assert!(stars.panel(0.0, true).lines.iter().any(|l| l.starts_with("Ending: ")), "{:?}", stars.panel(0.0, true));
    }

    /// M1-T8 (m1_contrat.md §1.5): gas that showed a collapse keeps that name through the wait, not «Gas cloud»; a failed
    /// star that shows another stage starts its count over.
    #[test]
    fn a_collapse_seen_first_keeps_its_name_through_the_wait() {
        let mut stars = stars();
        play(&mut stars, Gas::Cloud, 3);
        play(&mut stars, Gas::Collapsing, 6);
        let collapsing = named(&stars);
        assert_eq!(collapsing.0, Some(Stage::Collapsing), "{collapsing:?}");
        play(&mut stars, Gas::Failed, 17);
        let (shown, line, age) = named(&stars);
        assert_eq!((shown, line.as_str()), (Some(Stage::FailedStar), collapsing.1.as_str()), "9 t.u. in");
        assert!(age > collapsing.2 && age < 2e6, "a cloud and a collapse, 1 million years each at most: {age}");
        // A fall seen again before the name: the wait starts over at the next failed star.
        play(&mut stars, Gas::Collapsing, 20);
        assert_eq!(named(&stars).0, Some(Stage::Collapsing));
        play(&mut stars, Gas::Failed, 32);
        assert_eq!(named(&stars).1, collapsing.1, "9 t.u. into the second wait");
        play(&mut stars, Gas::Failed, 34);
        assert_eq!(named(&stars).1, "Failed star: too light to ignite", "11 t.u. into it");
    }

    /// M1-D22 (m1_contrat.md §1.5, G-NAME): what a painted stroke's first results read by chance names nothing. A protostar that
    /// never fell in and a failed star that then spreads read «Gas cloud», a cloud's age, for as long as the gas moves; the
    /// name comes 10 t.u. after it is still. A protostar after a collapse is one.
    #[test]
    fn a_stroke_that_spreads_reads_gas_cloud_whatever_its_first_results() {
        for (first, stage) in [(Gas::Dark, Stage::Protostar), (Gas::Failed, Stage::FailedStar), (Gas::Cloud, Stage::Cloud)] {
            let mut stars = stars();
            play(&mut stars, first, 3);
            for to in 3..=80 {
                play(&mut stars, Gas::Cloud, to);
                let (shown, line, age) = named(&stars);
                assert_eq!((shown, line.as_str()), (Some(stage), "Gas cloud"), "t = {to}: the tracker keeps its first stage");
                assert!(age < 1e6 + 1.0, "t = {to}: a cloud's age, its sum rounded: {age}");
            }
            // Still from t = 81, held at 83.
            play(&mut stars, Gas::Failed, 92);
            assert_eq!(named(&stars).1, "Gas cloud", "{stage:?} first: 9 t.u. still");
            play(&mut stars, Gas::Failed, 93);
            let (_, line, age) = named(&stars);
            assert_eq!(line, "Failed star: too light to ignite", "{stage:?} first: 10 t.u. still");
            assert!(age < 2e6, "{stage:?} first: under 2 million years at the name: {age}");
            // Named, it keeps the name while it settles.
            play(&mut stars, Gas::Cloud, 100);
            assert_eq!(named(&stars).1, "Failed star: too light to ignite", "{stage:?} first: kept");
        }
        let mut stars = stars();
        play(&mut stars, Gas::Collapsing, 3);
        play(&mut stars, Gas::Dark, 6);
        assert_eq!(named(&stars).1, "Protostar: contracting", "it fell in first");
    }

    #[test]
    fn the_default_is_the_heaviest_object() {
        let mut stars = stars();
        assert_eq!(stars.panel(0.0, false).note.as_deref(), Some("No star yet. Paint gas or drop a star."));
        frame(&mut stars, 1, &[(0, 0, 3000.0), (6, 0, 6000.0)]);
        assert_eq!(stars.count(), 2);
        let by_default = stars.facts(0.0).unwrap().mass_suns;
        stars.select_at([2, 2]);
        let lighter = stars.facts(0.0).unwrap().mass_suns;
        assert!(lighter < by_default, "{lighter} < {by_default}: the default was the heavier object");
        stars.select_at([26, 2]);
        assert_eq!(stars.facts(0.0).unwrap().mass_suns, by_default, "a click on the heavier one picks it back");
    }

    #[test]
    fn a_right_click_selects_the_object_under_the_cursor() {
        let mut stars = stars();
        frame(&mut stars, 1, &[(0, 0, 6000.0), (6, 0, 3000.0)]);
        let ids: Vec<u32> = stars.tracker.objects().iter().map(|o| o.id).collect();
        assert_eq!(ids.len(), 2);
        let (first, second) = (ids[0], ids[1]);
        assert_eq!(stars.selected(), Some(first), "the heavier object is the default");
        stars.select_at([26, 2]);
        assert_eq!(stars.selected(), Some(second), "the click at the second object's centre");
        stars.select_at([2, 2]);
        assert_eq!(stars.selected(), Some(first), "and back");
    }

    #[test]
    fn a_click_on_empty_space_keeps_the_selection() {
        let mut stars = stars();
        frame(&mut stars, 1, &[(0, 0, 6000.0), (6, 0, 3000.0)]);
        stars.select_at([26, 2]);
        let chosen = stars.selected();
        stars.select_at([300, 200]);
        assert_eq!(stars.selected(), chosen);
    }

    #[test]
    fn the_selection_holds_the_id_when_the_list_reorders() {
        let mut stars = stars();
        frame(&mut stars, 1, &[(0, 0, 6000.0), (6, 0, 3000.0)]);
        stars.select_at([26, 2]);
        let chosen = stars.selected().unwrap();
        assert_eq!(stars.tracker.objects()[1].id, chosen, "the second of two");
        // The first object leaves: the chosen one is now the only entry, at index 0 — an index kept from before would point
        // past the list.
        frame(&mut stars, 2, &[(6, 0, 3000.0)]);
        assert_eq!(stars.count(), 1);
        assert_eq!(stars.tracker.objects()[0].id, chosen);
        assert_eq!(stars.selected(), Some(chosen), "the same star, at its new place in the list");
        // When the chosen one itself leaves, the default takes over and nothing is kept for an object that is gone.
        frame(&mut stars, 3, &[(0, 0, 6000.0)]);
        assert_ne!(stars.selected(), Some(chosen));
        assert!(stars.selected().is_some());
    }

    #[test]
    fn a_new_world_starts_with_no_object_and_no_selection() {
        let mut stars = stars();
        frame(&mut stars, 1, &[(0, 0, 6000.0), (6, 0, 3000.0)]);
        stars.select_at([26, 2]);
        stars.restart(0.1);
        assert_eq!((stars.count(), stars.selected()), (0, None));
        assert_eq!(stars.panel(0.0, false).lines.len(), 0);
    }

    #[test]
    fn a_remnant_stage_reads_the_fate_that_is_its_own_under_the_stage_label() {
        // M0-D253: «Black hole» over «Fate: supernova, then a neutron star» was the mass of a star whose ejecta had left.
        let black_hole = Facts { stage: Stage::BlackHole, readout: Some(Readout::Predicted(Prediction::Sure(Fate::BlackHole))), ..facts() };
        let lines = view(Some(&black_hole), 1, false).lines;
        assert_eq!(lines[0], "Black hole", "{lines:?}");
        assert!(lines.contains(&"Fate: black hole".to_string()), "{lines:?}");
    }

    /// M1-D23 (the lead, «Name the explosion alone»), on the shipped thresholds and through the observers: the Massive's iron core,
    /// 6,545 sb (8.55 Suns) falling to 6,324, read «Fate: white dwarf or supernova, then a neutron star (close call)». The
    /// Sun-like's still reads its white dwarf, and the same mass before the iron core its close call. A cloud of 1.25 M_up
    /// explodes from an iron core lighter than M_up's close call, and one of M_up / 1.25 is 3,736 there and does not.
    #[test]
    fn an_iron_core_about_to_explode_names_the_supernova_alone() {
        let read = |mass: f32, iron: bool| {
            let mut stars = stars();
            let mut s = summary(&[(0, 0, mass)]);
            if iron {
                (s.blocks[0].max_x, s.blocks[0].nuclear) = ([0.0; 10], [0.0; 7]);
                s.blocks[0].max_x[8] = 1.0;
            }
            for n in 1..=4 {
                stars.update(&s, At { step: n, sim_time: 0.1 * n as f64 }, n as f64 / 60.0);
            }
            let lines = stars.panel(4.0 / 60.0, false).lines;
            (lines[0].clone(), lines[2].clone())
        };
        let iron = "Supergiant: iron core".to_string();
        for mass in [6_545.0, 6_324.0, 5_300.0] {
            assert_eq!(read(mass, true), (iron.clone(), "Fate: supernova, then a neutron star".to_string()), "{mass} sb");
        }
        for mass in [3_736.0, 2_900.0] {
            assert_eq!(read(mass, true), (iron.clone(), "Fate: white dwarf".to_string()), "{mass} sb: a light star's");
        }
        assert_eq!(read(6_545.0, false).1, "Fate: white dwarf or supernova, then a neutron star (close call)", "before the iron core");
    }

    /// §0.5 [M0-D267] — a black hole has no surface and no core: walk 2's Giant read «Surface: 4,830 K · Core: 25,200 K» under
    /// «Black hole», the ring's round it (TW2-W25). Every other stage keeps both lines, the other remnants included.
    #[test]
    fn a_black_hole_reads_no_surface_and_no_core() {
        let heat = |lines: &[String]| lines.iter().filter(|l| l.starts_with("Surface:") || l.starts_with("Core:")).count();
        for readout in [Readout::Predicted(Prediction::Sure(Fate::BlackHole)), Readout::Ended(Ending::BlackHole)] {
            let hole = lines(&Facts { stage: Stage::BlackHole, readout: Some(readout), ..facts() }, true);
            assert_eq!(heat(&hole), 0, "{hole:?}");
            assert!(hole.last().unwrap().starts_with("Age: "), "the rest of the readout stays: {hole:?}");
        }
        for stage in sr_physics::observe::stages::stage_order().into_iter().filter(|s| *s != Stage::BlackHole) {
            assert_eq!(heat(&lines(&Facts { stage, ..facts() }, false)), 2, "{stage:?}");
        }
        // Through the observers: a sink in the summary, its stage held.
        let mut stars = stars();
        let mut held = summary(&[]);
        held.sinks = vec![sr_engine::dump::Sink { x: 26.5, y: 4.5, vx: 0.0, vy: 0.0, m: 20_000.0 }];
        for n in 1..=4 {
            stars.update(&held, At { step: n, sim_time: 0.1 * n as f64 }, n as f64 / 60.0);
        }
        let panel = stars.panel(4.0 / 60.0, false);
        assert_eq!(panel.lines[0], "Black hole", "{panel:?}");
        assert_eq!(heat(&panel.lines), 0, "{panel:?}");
    }

    #[test]
    fn a_star_that_has_held_a_stage_reads_it_and_ages() {
        let mut stars = stars();
        for n in 1..=4 {
            frame(&mut stars, n, &[(0, 0, 3000.0)]);
        }
        let panel = stars.panel(4.0 / 60.0, false);
        assert_eq!(panel.lines[0], "Main sequence: burning hydrogen", "{panel:?}");
        assert!(panel.lines[1].starts_with("Mass: "), "{panel:?}");
        assert!(panel.lines.iter().any(|l| l.starts_with("Age: ")), "{panel:?}");
        assert_eq!(panel.note, None);
        assert_eq!(stars.remnant_centres(), Vec::<[f64; 2]>::new(), "a main-sequence star has no ring (ui::remnant)");
    }

    /// §0.5 [M0-D268] — «Mass» adds the share of its cloud the star still holds: M over the most M its id has held. At its
    /// peak it reads 100 %, after a loss the share kept, after a gain the new peak; a new id starts at its own M, whatever
    /// another object or a gone id held (M0-D266: the Sun-like read 0.044 Suns while it kept 81 % of its drop).
    #[test]
    fn the_share_of_its_cloud_is_m_over_the_most_m_its_id_has_held() {
        let mut stars = stars();
        let share = |stars: &Stars| stars.facts(0.0).unwrap().cloud_share;
        for n in 1..=3 {
            frame(&mut stars, n, &[(0, 0, 3000.0)]);
        }
        let id = stars.selected().unwrap();
        assert_eq!(share(&stars), 100.0, "at its peak");
        assert!(stars.panel(0.0, false).lines[1].ends_with(" Suns · 100% of its cloud"), "{:?}", stars.panel(0.0, false));
        frame(&mut stars, 4, &[(0, 0, 2700.0)]);
        assert_eq!(stars.selected(), Some(id), "the loss keeps the id");
        assert!((share(&stars) - 90.0).abs() < 1e-9, "after a loss: {}", share(&stars));
        assert!(stars.panel(0.0, false).lines[1].ends_with(" Suns · 90.0% of its cloud"), "{:?}", stars.panel(0.0, false));
        frame(&mut stars, 5, &[(0, 0, 3300.0)]);
        assert_eq!(share(&stars), 100.0, "a gain is the new peak");
        frame(&mut stars, 6, &[(0, 0, 2970.0)]);
        assert!((share(&stars) - 90.0).abs() < 1e-9, "a loss read against the new peak: {}", share(&stars));
        // A second object is a fresh id: its own M is its peak.
        frame(&mut stars, 7, &[(0, 0, 2970.0), (6, 1, 1000.0)]);
        stars.select_at([26, 6]);
        assert_ne!(stars.selected(), Some(id));
        assert_eq!(share(&stars), 100.0, "a fresh id");
        // The first object gone, a cloud where it stood is a fresh id too: the gone id's peak went with it.
        frame(&mut stars, 8, &[(6, 1, 1000.0)]);
        frame(&mut stars, 9, &[(0, 0, 2700.0), (6, 1, 1000.0)]);
        stars.select_at([2, 2]);
        assert_ne!(stars.selected(), Some(id), "a new id where the old one stood");
        assert_eq!(share(&stars), 100.0, "a fresh id after a gone one");
    }

    // M0-D261 (§0.5 [M0-D261]) — paused, the edits' frame with no step reaches the star readout through ui::banner::Frames:
    // walk 2 dropped a Sun-like while paused and read «No star yet» beside the cloud until a Step (reports/walk2.md TW2-W3).

    /// A frame read back through `Frames` (ui::banner), as the window routes it: the summary of `held`, `steps` begun by
    /// `sim_time`; `edits` the paused clock's frame with no step (`Step::encode_edit_frame`), else one step's.
    fn through(frames: &mut Frames, time: &mut TimeControl, edits: bool, (steps, sim_time): (u64, f64), held: &[(u32, u32, f32)]) {
        if edits {
            frames.submitted_edits();
        } else {
            frames.submitted(false);
        }
        let (steps_run, advanced) = if edits { (0, 0.0) } else { (1, 0.1) };
        let report = FrameReport { steps_run, advanced, sim_time, dt: 0.1, dt_next: 0.1, steps, latch_fired: None, carried: false, cost: None };
        frames.read_back(time, &Frame { report, summary: summary(held) }, steps as f64 / 60.0);
    }

    fn frames() -> (Frames, TimeControl) {
        (Frames::new(&Physics::shipped().unwrap(), &shipped(), 600).unwrap(), TimeControl::new(None, None).unwrap())
    }

    /// Paused, a dropped cloud reads in its edits' frame — no step, the step count and sim time the last step's — as the
    /// step after it would first read it: the cold cloud, its mass and its fate, at age 0.
    #[test]
    fn a_paused_drop_reads_its_mass_in_the_edits_frame_with_no_step() {
        let (mut frames, mut time) = frames();
        through(&mut frames, &mut time, false, (848, 84.8), &[]);
        assert_eq!(frames.stars().panel(0.0, true).note.as_deref(), Some("No star yet. Paint gas or drop a star."));
        through(&mut frames, &mut time, true, (848, 84.8), &[(0, 0, 3000.0)]);
        let paused = frames.stars().panel(0.0, true);
        assert_eq!(paused.note, None, "the dropped cloud is read before any step: {paused:?}");
        let mut stepped = stars();
        stepped.update(&summary(&[(0, 0, 3000.0)]), At { step: 849, sim_time: 84.9 }, 0.0);
        let want = stepped.panel(0.0, true);
        assert_eq!(paused.lines[..3], want.lines[..3], "the stage, the mass and the fate the step would first read");
        assert!(paused.lines[1].starts_with("Mass: "), "{paused:?}");
        let facts = frames.stars().facts(0.0).unwrap();
        assert_eq!((facts.stage, facts.age_years), (Stage::Cloud, 0.0), "the cold cloud it begins as, at age 0");
        assert_eq!(frames.stars().last_sim, 84.8, "no sim time passed");
    }

    /// Paused, an edit's frame moves nothing that counts time: interleaved with a star's steps, frames of edits that change
    /// nothing leave its stage (the raw result, its streak and the shown stage — the 3-result hold), its age and its powers
    /// as a twin fed the steps alone has them; one that adds mass changes the mass alone.
    #[test]
    fn a_paused_edit_moves_no_stage_hold_age_or_power() {
        let (mut frames, mut time) = frames();
        let mut twin = stars();
        let star = [(0, 0, 3000.0)];
        for n in 1..=5 {
            through(&mut frames, &mut time, false, (n, 0.1 * n as f64), &star);
            frame(&mut twin, n, &star);
            for _ in 0..4 {
                through(&mut frames, &mut time, true, (n, 0.1 * n as f64), &star);
            }
            let id = twin.tracker.objects()[0].id;
            let s = frames.stars();
            assert_eq!(s.stages.stage(id), twin.stages.stage(id), "frame {n}: the stage, its streak and the shown one");
            assert_eq!(s.facts(n as f64 / 60.0), twin.facts(n as f64 / 60.0), "frame {n}: age, rate, surface and the rest");
        }
        let before = frames.stars().facts(1.0).unwrap();
        through(&mut frames, &mut time, true, (5, 0.5), &[(0, 0, 3600.0)]);
        let after = frames.stars().facts(1.0).unwrap();
        assert!(after.mass_suns > before.mass_suns, "the painted mass reads at once: {} → {}", before.mass_suns, after.mass_suns);
        assert_eq!(Facts { mass_suns: before.mass_suns, readout: before.readout, ..after }, before, "the mass alone moved");
    }


    // M1-D1 (m1_contrat.md §1.6, G-HELD): the gas a blast throws off.

    /// The Massive's core, a neutron star of 4,000 in block (1, 0), with 700 of thrown-off gas, 600 of it escaping: beside it as
    /// one object, or `apart` as a second one. Before the blast (`core` not neutron matter) it is one burning star.
    fn blast(core: bool, apart: bool) -> BlockSummary {
        let mut s = summary(&[(1, 0, 4000.0), (if apart { 6 } else { 2 }, 0, 700.0)]);
        let gas = if apart { 6 } else { 2 };
        (s.blocks[gas].unbound, s.blocks[gas].max_sigma) = (if apart { 650.0 } else { 600.0 }, 1.0);
        if core {
            let mut x = [0.0f32; 10];
            x[9] = 1.0;
            (s.blocks[1].species, s.blocks[1].max_x) = (x.map(|f| 4000.0 * f), x);
            (s.blocks[1].cold_ratio, s.blocks[1].nuclear[0]) = (1.0, 0.0);
        }
        s
    }

    /// The selected star's shown stage, its mass in sandbox units as the panel reads it, and its share.
    fn read(stars: &Stars) -> (Option<Stage>, f64, f64) {
        let f = stars.facts(0.0).unwrap();
        (stars.stages.stage(stars.selected().unwrap()).and_then(|s| s.shown), stars.translations.mass.to_sb(f.mass_suns), f.cloud_share)
    }

    #[test]
    fn after_a_blast_the_mass_is_what_the_star_holds_and_the_split_moves_it_little() {
        let mut stars = stars();
        let mut n = 0;
        let mut step = |stars: &mut Stars, s: &BlockSummary, dt: f64| {
            n += 1;
            let sim_time = stars.last_sim + dt;
            stars.update(s, At { step: n, sim_time }, n as f64 / 60.0);
        };
        for _ in 0..4 {
            step(&mut stars, &blast(false, false), 0.1);
        }
        let (stage, mass, share) = read(&stars);
        assert_ne!(stage, Some(Stage::Supernova));
        assert!((mass - 4700.0).abs() < 1e-6 && share == 100.0, "before a blast all of it counts, escaping or not: {mass} {share}");
        // The collapse, then the blast: 600 of 4,700 escapes, past the supernova row's tenth.
        for _ in 0..2 {
            step(&mut stars, &blast(true, false), 0.1);
        }
        let (stage, mass, share) = read(&stars);
        assert_eq!(stage, Some(Stage::Supernova));
        assert!((mass - 4100.0).abs() < 1e-6 && (share - 100.0 * 4100.0 / 4700.0).abs() < 1e-9, "{mass} {share}");
        for _ in 0..4 {
            step(&mut stars, &blast(true, false), 10.0);
        }
        let (stage, before, _) = read(&stars);
        assert_eq!(stage, Some(Stage::NeutronStar));
        assert_eq!((stars.count(), stars.panel(0.0, true).note), (1, None));
        // The gas thins to an object of its own: the mass moves by the 100 that was not escaping, and no hint for that gas.
        let id = stars.selected();
        step(&mut stars, &blast(true, true), 0.1);
        let (stage, after, _) = read(&stars);
        assert_eq!((stage, stars.selected(), stars.tracker.objects().len()), (Some(Stage::NeutronStar), id, 2));
        assert!((after / before - 1.0).abs() < 0.05, "{before} → {after}");
        assert_eq!((stars.count(), stars.panel(0.0, true).note), (1, None), "one star, and its gas on the way out");
        // An edit's frame with no step reads the same.
        stars.refresh(&blast(true, true));
        assert_eq!(read(&stars).1, after);
        // That gas can still be selected, and reads all of its own mass.
        stars.select_at([26, 2]);
        assert!((read(&stars).1 - 700.0).abs() < 1e-6);
    }

    /// Two stars that drift apart are two, each at its whole mass, a supergiant half unbound by its own heat among them.
    #[test]
    fn two_stars_that_drift_apart_still_read_as_two() {
        let mut stars = stars();
        let apart = |gap: u32| {
            let mut s = summary(&[(1, 0, 6000.0), (2 + gap, 0, 3000.0)]);
            s.blocks[1].unbound = 2900.0;
            s
        };
        for (n, gap) in [0, 1, 3, 5].into_iter().enumerate() {
            stars.update(&apart(gap), At { step: n as u64 + 1, sim_time: 0.1 * (n + 1) as f64 }, n as f64 / 60.0);
        }
        assert_eq!(stars.count(), 2);
        assert_eq!(stars.panel(0.0, true).note.as_deref(), Some("Right-click a star to select it."));
        assert!((read(&stars).1 - 6000.0).abs() < 1e-6);
        stars.select_at([30, 2]);
        assert!((read(&stars).1 - 3000.0).abs() < 1e-6);
    }

    // M1-T2 (m1_contrat.md §1.3, G-SURFACE): «Surface: 10.0 K» for one read on a burning star was a step whose P5 was carried over
    // (§0.5 [M0-TJ4] (6)) — its frame holds its Δt and no light, the next one its light and no Δt.

    /// The surface line of the selected star, which must be there.
    fn surface(frames: &Frames) -> String {
        let panel = frames.stars().panel(0.0, true);
        panel.lines.iter().find(|l| l.starts_with("Surface: ")).unwrap_or_else(|| panic!("no surface line: {panel:?}")).clone()
    }

    /// A star in block (1, 0) that shines through its halo alone — blocks under Σ_obj around it, radiating `light` each, its own
    /// outflow 10 whatever steps the frame ended — and a lighter second object that gives none.
    fn halo_star(light: f32) -> BlockSummary {
        let mut s = summary(&[(1, 0, 3000.0), (8, 0, 1000.0)]);
        for i in [1, 8] {
            (s.blocks[i].radiated, s.blocks[i].nuclear[0]) = (0.0, light);
        }
        for i in [0, 2, 12, 13, 14] {
            (s.blocks[i].mass, s.blocks[i].max_sigma, s.blocks[i].radiated) = (1e-3, 5e-4, light);
        }
        s
    }

    /// A burning star with a halo and a second object keeps its temperature through frames a step is held across, each step
    /// 0.125 long and giving the same light: the frame that began one and ended none, the one that only ended it, and frames
    /// of four steps on either side.
    #[test]
    fn a_step_held_across_frames_leaves_the_surface_line_as_it_was() {
        let (mut frames, mut time) = frames();
        let (mut sim_time, mut begun_all) = (0.0, 0);
        let mut play = |frames: &mut Frames, begun: u64, ended: u32, carried: bool| {
            sim_time += 0.125 * begun as f64;
            begun_all += begun;
            frames.submitted(false);
            let mut summary = halo_star(ended as f32);
            if carried {
                // Inside a step the plane holds P4's push, not F (m1_contrat.md §1.8).
                (summary.blocks[1].outflow, summary.held) = (-900.0, true);
            }
            let report = FrameReport { steps_run: ended, advanced: 0.125 * ended as f32, sim_time, dt: 0.125, dt_next: 0.125, steps: begun_all, latch_fired: None, carried, cost: None };
            frames.read_back(&mut time, &Frame { report, summary }, begun_all as f64 / 60.0);
        };
        play(&mut frames, 1, 1, false);
        assert_eq!(frames.stars().count(), 2, "the star and a second object");
        let steady = surface(&frames);
        assert!(!["Surface: 10.0 K", "Surface: no light"].contains(&steady.as_str()), "the star shines: {steady}");
        for (begun, ended, carried, what) in [
            (1, 0, true, "a step begun and held"),
            (0, 0, true, "held once more"),
            (0, 1, false, "the held step ended alone"),
            (4, 3, true, "three steps and a fourth held"),
            (3, 4, false, "the held step and three more"),
            (1, 1, false, "a whole step"),
        ] {
            play(&mut frames, begun, ended, carried);
            assert_eq!(surface(&frames), steady, "{what}");
        }
    }

    /// M1-D25 (m1_contrat.md §1.8, G-OUTFLOW): a second object beside the star, or more light leaving at the world's border, moves the
    /// star's L — [M0-D53]'s share, as M0 — and not its «Surface».
    #[test]
    fn a_second_object_and_light_at_the_border_move_l_and_not_the_surface() {
        let read = |second: bool, border: f32| {
            let mut stars = stars();
            let mut s = summary(if second { &[(1, 0, 3000.0), (8, 0, 1000.0)] } else { &[(1, 0, 3000.0)] });
            for i in [11, 23] {
                (s.blocks[i].mass, s.blocks[i].max_sigma, s.blocks[i].radiated) = (1e-3, 5e-4, border);
            }
            stars.update(&s, At { step: 1, sim_time: 0.1 }, 0.0);
            let line = stars.panel(0.0, true).lines.into_iter().find(|l| l.starts_with("Surface: ")).unwrap();
            (line, stars.current().unwrap().luminosity)
        };
        let (alone, l) = read(false, 5.0);
        assert!(alone.ends_with(" K") && alone != "Surface: 10.0 K", "the star shines: {alone}");
        for (second, border, more) in [(true, 5.0, false), (false, 50.0, true), (true, 50.0, false)] {
            let (line, moved) = read(second, border);
            assert!(if more { moved > 2.0 * l } else { moved < 0.5 * l }, "second {second}, border {border}: L {l} → {moved}");
            assert_eq!(line, alone, "second {second}, border {border}");
        }
    }

    /// No light over an ended step reads the words, whatever the stage but a black hole's; a dim remnant reads its number, down
    /// to M0's floor of 10 K. The light is the star's outflow (m1_contrat.md §1.8): more flowing in than out reads the words, and so
    /// does a star whose L is another's border light.
    #[test]
    fn no_light_reads_the_words_and_a_dim_remnant_its_number() {
        let line = |light: f32| {
            let mut stars = stars();
            let mut s = summary(&[(0, 0, 3000.0)]);
            (s.blocks[0].outflow, s.blocks[0].radiated) = (light, 1.0);
            stars.update(&s, At { step: 1, sim_time: 0.1 }, 0.0);
            stars.panel(0.0, true).lines.into_iter().find(|l| l.starts_with("Surface: ")).unwrap()
        };
        assert_eq!(line(0.0), "Surface: no light");
        assert_eq!(line(-3.0), "Surface: no light", "it takes in more than it gives");
        assert_eq!(line(f32::MIN_POSITIVE), "Surface: 10.0 K", "a light, however faint, reads the floor");
        let dim = line(1e-6);
        assert!(dim.ends_with(" K") && dim != "Surface: 10.0 K", "a dim remnant: {dim}");
        let dark = |stage| lines(&Facts { stage, surface_kelvin: None, ..facts() }, false);
        for stage in [Stage::WhiteDwarf, Stage::NeutronStar, Stage::MainSequence] {
            assert_eq!(dark(stage).iter().filter(|l| *l == "Surface: no light").count(), 1, "{stage:?}");
        }
        assert!(dark(Stage::BlackHole).iter().all(|l| !l.starts_with("Surface")), "a black hole has neither line");
    }

    /// Paused, Clear reads «No star yet» at once and its edits' frame keeps it so — the new world's first frame, with no step,
    /// the sim time unchanged.
    #[test]
    fn a_paused_clear_reads_no_star_yet_with_no_step() {
        let (mut frames, mut time) = frames();
        for n in 1..=4 {
            through(&mut frames, &mut time, false, (n, 0.1 * n as f64), &[(0, 0, 3000.0)]);
        }
        assert_eq!(frames.stars().count(), 1);
        frames.clear();
        let none = Some("No star yet. Paint gas or drop a star.");
        assert_eq!(frames.stars().panel(0.0, true).note.as_deref(), none, "at the Clear");
        through(&mut frames, &mut time, true, (4, 0.4), &[]);
        assert_eq!(frames.stars().panel(0.0, true).note.as_deref(), none, "after its edits' frame");
        assert_eq!((frames.stars().count(), frames.stars().last_sim), (0, 0.4), "no object, no sim time passed");
    }

    // M1-T16 (m1_contrat.md §1.10, G-WARN): the line of a star dropped with a spin.

    const WARNING: &str = "Spinning: the ending may differ";

    /// Whether the star at block column `col` of the top row reads the warning, selected by a right click on its centre.
    fn warns(frames: &mut Frames, col: u32) -> bool {
        frames.stars_mut().select_at([col * 4 + 2, 2]);
        frames.stars().panel(0.0, true).lines.iter().any(|l| l == WARNING)
    }

    #[test]
    fn a_spun_star_reads_the_warning_under_fate_and_not_under_ending() {
        let (mut frames, mut time) = frames();
        let star = [(0, 0, 3000.0)];
        // A frame in flight at the drop does not hold the cloud, and neither does one that begins no step (a carried step's end).
        frames.submitted(false);
        frames.spun_drop([2, 2], 5.0);
        through(&mut frames, &mut time, false, (1, 0.1), &star);
        assert!(!warns(&mut frames, 0), "read from a frame submitted before the drop");
        through(&mut frames, &mut time, false, (1, 0.1), &star);
        assert!(!warns(&mut frames, 0), "read from a frame that began no step");
        through(&mut frames, &mut time, false, (2, 0.2), &star);
        through(&mut frames, &mut time, false, (3, 0.3), &star);
        let lines = frames.stars().panel(0.0, true).lines;
        assert!(lines[2].starts_with("Fate: "), "{lines:?}");
        assert_eq!(lines[3], WARNING, "right under the fate: {lines:?}");
        // The paused clock's drop lands in its edits' frame, with no step.
        let (mut paused, mut time) = self::frames();
        paused.spun_drop([2, 2], 5.0);
        through(&mut paused, &mut time, true, (0, 0.0), &star);
        assert!(warns(&mut paused, 0), "the edits' frame");
        // An ending takes the fate's place, and the warning goes with the fate.
        let ended = Facts { spun: true, readout: Some(Readout::Ended(Ending::WhiteDwarf)), ..facts() };
        let got = self::lines(&ended, false);
        assert_eq!(got[2], "Ending: white dwarf");
        assert!(got.iter().all(|l| l != WARNING), "under «Ending»: {got:?}");
    }

    #[test]
    fn a_still_star_and_a_piece_that_split_off_read_no_warning() {
        let (mut frames, mut time) = frames();
        // A spun cloud round block (0, 0), and a still star six blocks away.
        frames.spun_drop([2, 2], 4.0);
        through(&mut frames, &mut time, false, (1, 0.1), &[(0, 0, 6000.0), (1, 0, 1000.0), (2, 0, 1000.0), (6, 0, 3000.0)]);
        assert!(warns(&mut frames, 0), "the spun star");
        assert!(!warns(&mut frames, 6), "the still one");
        // The middle block empties: the piece that holds the centre keeps the id and the mark, the other is new.
        through(&mut frames, &mut time, false, (2, 0.2), &[(0, 0, 6000.0), (2, 0, 1000.0), (6, 0, 3000.0)]);
        assert!(warns(&mut frames, 0), "the piece that holds the centre");
        assert!(!warns(&mut frames, 2), "the piece that split off");
        // Joined with a still star, the heavier id survives (M0 §0.5 [M0-D97]) and the mark goes, or stays, with it.
        for (still, marked) in [(3000.0, true), (8000.0, false)] {
            let (mut frames, mut time) = self::frames();
            frames.spun_drop([2, 2], 4.0);
            through(&mut frames, &mut time, false, (1, 0.1), &[(0, 0, 6000.0), (2, 0, still)]);
            through(&mut frames, &mut time, false, (2, 0.2), &[(0, 0, 6000.0), (1, 0, 1000.0), (2, 0, still)]);
            assert_eq!(frames.stars().count(), 1, "joined");
            assert_eq!(warns(&mut frames, 0), marked, "a still star of {still} joined to a spun one of 6000");
        }
    }

    #[test]
    fn clear_forgets_the_mark() {
        let (mut frames, mut time) = frames();
        let star = [(0, 0, 3000.0)];
        frames.spun_drop([2, 2], 5.0);
        through(&mut frames, &mut time, false, (1, 0.1), &star);
        assert!(warns(&mut frames, 0), "marked before the Clear");
        // Clear, then a still drop before any empty frame is read: the new world's tracker hands out the same id again.
        frames.clear();
        through(&mut frames, &mut time, true, (1, 0.1), &star);
        assert!(!warns(&mut frames, 0), "a still star dropped after Clear");
        // A spun drop still to land when Clear is asked is wiped with the world.
        frames.spun_drop([2, 2], 5.0);
        frames.clear();
        through(&mut frames, &mut time, true, (1, 0.1), &star);
        assert!(!warns(&mut frames, 0), "a spun drop cleared before it was read");
    }
}

#[cfg(test)]
mod inspect_tests {
    use super::*;
    use eframe::egui;
    use sr_physics::calibration;

    fn shipped() -> Calibration {
        calibration::resolve(calibration::EMBEDDED, true).unwrap().expect("the shipped calibration")
    }

    fn reader() -> Reader {
        Reader::new(&Physics::shipped().unwrap(), &shipped(), &Elements::shipped().unwrap()).unwrap()
    }

    /// A reply for a cell of density `sigma` at sandbox temperature `t`, moving at `u`, with the species shares `x` given as
    /// (species id, percent) pairs.
    fn reply(sigma: f32, u: [f32; 2], t: f32, shares: &[(usize, f32)]) -> InspectReply {
        let mut x = [0.0f32; N_SPECIES];
        for &(k, percent) in shares {
            x[k] = percent / 100.0;
        }
        InspectReply { cell: (3, 4), sigma, u, temperature: t, x }
    }

    fn gas(cell: Cell) -> CellFacts {
        match cell {
            Cell::Gas(c) => c,
            Cell::Vacuum => panic!("read as vacuum"),
        }
    }

    fn mix(shares: &[(usize, f32)]) -> Vec<(String, f64)> {
        gas(reader().read(&reply(1.0, [0.0; 2], 1.0, shares))).mix.into_iter().map(|(n, p)| (n, (p * 1e3).round() / 1e3)).collect()
    }

    #[test]
    fn the_mix_lists_the_largest_shares_first_and_cuts_at_half_a_percent() {
        // H 60 %, He 39.6 %, C 0.4 % (under the cut), Fe 0.5 % (at it: listed).
        let got = mix(&[(0, 60.0), (1, 39.1), (2, 0.4), (8, 0.5)]);
        let names: Vec<&str> = got.iter().map(|(n, _)| n.as_str()).collect();
        assert_eq!(names, ["Hydrogen", "Helium", "Iron"], "{got:?}");
        assert_eq!(got[2].1, 0.5, "0.5 % reads as 0.5, f32's 0.4999999 notwithstanding");
        let order = mix(&[(1, 20.0), (0, 30.0), (3, 50.0)]);
        assert_eq!(order.iter().map(|(n, _)| n.as_str()).collect::<Vec<_>>(), ["Oxygen", "Hydrogen", "Helium"], "by share, not by id");
    }

    #[test]
    fn the_mix_is_never_more_than_three_species() {
        let got = mix(&[(0, 40.0), (1, 30.0), (2, 20.0), (3, 10.0)]);
        assert_eq!(got.len(), 3, "{got:?}");
        assert_eq!(got.last().unwrap().0, "Carbon", "the fourth, Oxygen at 10 %, is cut");
        let ties = mix(&[(4, 25.0), (2, 25.0), (7, 25.0), (0, 25.0)]);
        assert_eq!(ties.iter().map(|(n, _)| n.as_str()).collect::<Vec<_>>(), ["Hydrogen", "Carbon", "Neon"], "equal shares keep species order");
    }

    #[test]
    fn the_mach_number_is_the_speed_over_the_wave_speed() {
        // Pure hydrogen, fully ionized: μ = ½, so ε_th = 2T. At Σ = 10⁻⁵ and T = 1 the degenerate pressures are negligible
        // (0.5 % of Π already at 10⁻³), Π = Σ ε_th = 2·10⁻⁵ and c = √(2Π/Σ) = 2 exactly; u = (3, 4) is a speed of 5: Mach 2.5.
        let c = gas(reader().read(&reply(1e-5, [3.0, 4.0], 1.0, &[(0, 100.0)])));
        assert_eq!(c.speed, 5.0);
        assert!((c.mach - 2.5).abs() < 2.5e-3, "Mach {}", c.mach);
        let still = gas(reader().read(&reply(1e-5, [0.0, 0.0], 1.0, &[(0, 100.0)])));
        assert_eq!((still.speed, still.mach), (0.0, 0.0));
        // The wave speed grows with the pressure: the same speed in hotter gas is a lower Mach number.
        let hot = gas(reader().read(&reply(1e-5, [3.0, 4.0], 4.0, &[(0, 100.0)])));
        assert!((hot.mach - 1.25).abs() < 1.25e-3, "Mach {}", hot.mach);
    }

    #[test]
    fn a_cell_below_sigma_vac_is_empty_space() {
        let physics = Physics::shipped().unwrap();
        let vac = physics.get("sigma_vac").unwrap() as f32;
        let r = reader();
        assert_eq!(r.read(&reply(vac * 0.5, [0.0; 2], 0.05, &[(0, 100.0)])), Cell::Vacuum);
        assert_eq!(r.read(&reply(0.0, [0.0; 2], 0.05, &[(0, 100.0)])), Cell::Vacuum);
        assert!(matches!(r.read(&reply(vac * 2.0, [0.0; 2], 0.05, &[(0, 100.0)])), Cell::Gas(_)), "above the line it is gas");
        assert_eq!(inspect_view(Some(&Cell::Vacuum)).lines, ["Empty space"]);
    }

    /// §0.5 [M0-D267] — over a sink the inspector names the hole and its mass, not the vacuum of the sink's own cell (walk 2's
    /// Giant, TW2-W25): every cell whose centre is within the sink's accretion radius (§2.6, 2 cells here), whatever it
    /// reads; outside it the cell's own reading, and no hole left after a new world.
    #[test]
    fn a_cell_in_a_sinks_radius_names_the_black_hole() {
        assert_eq!(hole_view(15.9), CellPanel { heading: "Cell".into(), lines: vec!["Black hole · 15.9 Suns".into()] });

        let (physics, cal) = (Physics::shipped().unwrap(), shipped());
        let suns = |m: f64| format!("Black hole · {}", format::mass(Translations::new(&cal, &physics).unwrap().mass.to_suns(m)));
        let sink = |x: f64, m: f64| sr_engine::dump::Sink { x, y: 4.5, vx: 0.0, vy: 0.0, m };
        let mut held = super::star_tests::summary(&[(0, 0, 3000.0)]);
        held.sinks = vec![sink(26.5, 20_000.0), sink(29.5, 9_000.0)];
        let mut stars = Stars::new(&physics, &cal, 600, 0.0).unwrap();
        stars.update(&held, At { step: 1, sim_time: 0.1 }, 0.0);

        let gas = reader().read(&reply(1.0, [0.0; 2], 1.0, &[(0, 100.0)]));
        let lines = |stars: &Stars, cell: [u32; 2], reading: Option<&Cell>| stars.cell_panel(Some(cell), reading).lines;
        // The sink's own cell, a cell at exactly 2 cells, one at √2: the hole, over vacuum, over gas, and before any reply.
        for cell in [[26, 4], [24, 4], [26, 6], [25, 3]] {
            for reading in [Some(&Cell::Vacuum), Some(&gas), None] {
                assert_eq!(lines(&stars, cell, reading), [suns(20_000.0)], "{cell:?} over {reading:?}");
            }
        }
        // Past it (3 cells, √5) the cell's own reading.
        for cell in [[23, 4], [24, 3], [26, 7], [300, 200]] {
            assert_eq!(lines(&stars, cell, Some(&Cell::Vacuum)), ["Empty space"], "{cell:?}");
            assert_eq!(lines(&stars, cell, Some(&gas)), inspect_view(Some(&gas)).lines, "{cell:?}");
        }
        // Within both sinks' radii, the nearer one's mass.
        assert_eq!(lines(&stars, [27, 4], None), [suns(20_000.0)]);
        assert_eq!(lines(&stars, [28, 4], None), [suns(9_000.0)]);
        // Off the world nothing is hovered, whatever was read last.
        assert_eq!(stars.cell_panel(None, Some(&Cell::Vacuum)), inspect_view(None));

        // A sink whose 2GM/c_sb² is over the 2-cell floor is as wide as that: 4 cells.
        let c_sb = physics.get("c_sb").unwrap();
        held.sinks = vec![sink(26.5, 2.0 * c_sb * c_sb)];
        stars.update(&held, At { step: 2, sim_time: 0.2 }, 0.0);
        assert!(lines(&stars, [22, 4], Some(&Cell::Vacuum))[0].starts_with("Black hole · "));
        assert_eq!(lines(&stars, [21, 4], Some(&Cell::Vacuum)), ["Empty space"]);

        stars.restart(0.2);
        assert_eq!(lines(&stars, [26, 4], Some(&Cell::Vacuum)), ["Empty space"], "a new world has no hole");
    }

    #[test]
    fn outside_the_world_the_panel_asks_for_a_hover() {
        let panel = inspect_view(None);
        assert_eq!(panel.heading, "Cell");
        assert_eq!(panel.lines, ["Hover over a cell to inspect it."]);
    }

    #[test]
    fn a_gas_cell_reads_each_line_in_the_contracts_numbers() {
        let cell = Cell::Gas(CellFacts {
            mix: vec![("Hydrogen".into(), 73.5), ("Helium".into(), 25.0), ("Carbon".into(), 0.77)],
            kelvin: 15.7e6,
            density: 1.234e-5,
            speed: 123_456.0,
            mach: 2.5,
        });
        let panel = inspect_view(Some(&cell));
        assert_eq!(panel.heading, "Cell");
        assert_eq!(
            panel.lines,
            [
                "Hydrogen 73.5% · Helium 25.0% · Carbon 0.770%",
                "Temperature: 15.7 million K",
                "Density: 1.23e-5 (sandbox units)",
                "Speed: 1.23e5 cells per time unit (Mach 2.50)",
            ]
        );
        let mild = Cell::Gas(CellFacts { mix: vec![("Iron".into(), 100.0)], kelvin: 5770.0, density: 0.5, speed: 12.3456, mach: 0.0123 });
        assert_eq!(
            inspect_view(Some(&mild)).lines,
            ["Iron 100%", "Temperature: 5,770 K", "Density: 0.500 (sandbox units)", "Speed: 12.3 cells per time unit (Mach 0.0123)"]
        );
    }

    #[test]
    fn the_temperature_is_translated_to_kelvins_as_the_star_readout_does() {
        let cal = shipped();
        let physics = Physics::shipped().unwrap();
        let temp = Translations::new(&cal, &physics).unwrap().temp;
        let c = gas(reader().read(&reply(1.0, [0.0; 2], cal.t_eff_sun_sb as f32, &[(0, 100.0)])));
        let want = temp.to_kelvin(f64::from(cal.t_eff_sun_sb as f32));
        assert_eq!(c.kelvin, want);
        assert!((5000.0..6500.0).contains(&c.kelvin), "the Sun's surface anchor reads {} K", c.kelvin);
        assert_eq!(c.density, 1.0);
    }

    /// [M0-D264] Drawn at the panel's widths in the real 14 px font (egui's default, as desktop.rs draws), walk 2's lines wrap
    /// between readings only: each row ends at the mix's `·` or before a «(…)», never inside a reading (TW2-W27's «Carbon» /
    /// «0.920%», «(Mach» / «1.86e-6)», «Neutron matter» / «9.74%»); each line does wrap somewhere in the sweep.
    #[test]
    fn a_line_wraps_between_readings_only() {
        let ctx = egui::Context::default();
        let _ = ctx.run_ui(Default::default(), |_| {});
        let lines = [
            format::inspect_mix(&[("Hydrogen", 73.5), ("Helium", 24.8), ("Carbon", 0.92)]),
            format::inspect_mix(&[("Carbon", 45.1), ("Oxygen", 45.1), ("Neutron matter", 9.74)]),
            format::inspect_speed(1.32e-5, 1.86e-6),
            format::inspect_density(1.234e-5),
            format::inspect_temperature(1.29e12),
        ];
        let font = egui::FontId::proportional(14.0);
        let width_of = |text: &str| ctx.fonts_mut(|f| f.layout_no_wrap(text.to_string(), font.clone(), egui::Color32::WHITE).size().x);
        let mut wrapped = [false; 5];
        for (n, line) in lines.iter().enumerate() {
            // A reading wider than the row is cut where egui must: the sweep starts at the line's widest unbreakable run.
            let widest = drawn_line(line).split(' ').map(|r| width_of(r).ceil() as usize + 8).max().unwrap();
            assert!(widest < 284, "«{line}»: a reading of {widest} px is wider than the panel's 284 px");
            for width in (widest..=300).step_by(2) {
                let galley = ctx.fonts_mut(|f| f.layout(drawn_line(line), font.clone(), egui::Color32::WHITE, width as f32));
                let rows: Vec<String> = galley.rows.iter().map(|r| r.glyphs.iter().map(|g| g.chr).collect()).collect();
                for pair in rows.windows(2) {
                    let (end, next) = (pair[0].trim_end(), pair[1].trim_start());
                    assert!(end.ends_with('·') || next.starts_with('('), "«{line}» at {width} px breaks inside a reading: {rows:?}");
                }
                wrapped[n] |= rows.len() > 1;
            }
        }
        assert_eq!(wrapped, [true, true, true, true, false], "the three long lines and the density wrap in the sweep; the temperature is one reading");
        assert_eq!(drawn_line("Speed: 3.00 cells per time unit (Mach 1.00e-4)").replace('\u{a0}', " "), "Speed: 3.00 cells per time unit (Mach 1.00e-4)");
    }

    #[test]
    fn hovering_every_frame_keeps_one_request_in_flight() {
        let mut asker = Asker::default();
        let started = std::time::Instant::now();
        // No reply ever comes back: 120 frames of hover make one request, not 120.
        let sent = (0..120).filter(|n| asker.next(Some([*n, 7])).is_some()).count();
        assert_eq!(sent, 1, "a queue of unanswered requests floods the readback");
        eprintln!("hover, no reply: 120 frames in {:?} ({:?} a frame)", started.elapsed(), started.elapsed() / 120);

        // Replies arrive two frames after their request: one request every second frame, each for the cell hovered then.
        let mut asker = Asker::default();
        let (mut in_flight, mut asked) = (None::<(u32, u32)>, Vec::new());
        let started = std::time::Instant::now();
        for frame in 0..120u32 {
            if in_flight.is_some_and(|(_, at)| frame >= at + 2) {
                in_flight = None;
                asker.answered();
            }
            if let Some(cell) = asker.next(Some([frame, 0])) {
                assert!(in_flight.is_none(), "a second request while one waits");
                in_flight = Some((cell[0], frame));
                asked.push(cell[0]);
            }
        }
        assert_eq!(asked.len(), 60, "{asked:?}");
        assert!(asked.windows(2).all(|w| w[1] == w[0] + 2), "the latest cell each time: {asked:?}");
        eprintln!("hover, replies after 2 frames: 120 frames, {} requests, {:?} a frame", asked.len(), started.elapsed() / 120);
    }

    #[test]
    fn nothing_is_asked_off_the_world_and_a_refusal_frees_the_slot() {
        let mut asker = Asker::default();
        assert_eq!(asker.next(None), None);
        assert_eq!(asker.next(None), None, "no cell hovered holds nothing in flight");
        assert_eq!(asker.next(Some([5, 6])), Some([5, 6]));
        assert_eq!(asker.next(Some([5, 7])), None, "a request waits");
        asker.answered();
        assert_eq!(asker.next(Some([5, 7])), Some([5, 7]), "after the reply, the cell hovered now");
        asker.answered();
        assert_eq!(asker.next(None), None, "the cursor left the world: no request");
    }
}
