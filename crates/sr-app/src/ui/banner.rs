//! The banner (m0_contrat.md §1.8.5, §4.2, §4.3, §4.11): over the world's top centre after an automatic slow-down, until the
//! player changes the rung. `view` says what it shows, read from the clock (`TimeControl` sets and clears it); `Feed` is the
//! door the slow-down's two sources go through — the latch's report and the Tracker's events — so that an event is booked
//! once however late its second source arrives (§1.9.4: each event fires once per object). `Frames` routes the frames read
//! back to the clock, the observers and the `Feed`, and keeps a frame submitted before a Clear away from the new world's
//! observers (M0-D122) — the star readout's (ui::right) among them.
//!
//! The ignition notice (§0.5 [M0-D139]) takes the banner's slot when a star lights and the slow-down's banner does not say so
//! — the setting off, or the rung already at ×1 or slower — for [`NOTICE_SECONDS`]; it never changes the speed.
//!
//! The egui layer (desktop.rs) reads only the `Banner` and draws it in the banner tokens.

use std::collections::VecDeque;

use sr_engine::ledger::At;
use sr_engine::summary::Frame;
use sr_engine::watch::Watch;
use sr_physics::calibration::Calibration;
use sr_physics::registry::Physics;
use sr_physics::observe::Object;
use sr_physics::time::{Event, IronCuts, Report, TimeControl};

use crate::strings;
use crate::ui::right::Stars;
use crate::ui::topbar::{self, TopBar, WorldBar};

/// What the banner says.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Banner {
    pub text: String,
}

/// The banner as the clock stands: the text of the event that slowed it, none after the player changes the rung (or when
/// nothing slowed it).
pub fn view(time: &TimeControl) -> Option<Banner> {
    time.banner().map(|event| Banner { text: strings::get(event.banner_key()).to_string() })
}

/// The events the slow-down answers, by the id the observers write (`sr_engine::watch::RunEvent::kind`). `sink_formed` is
/// logged only and `ending` is not an event of the slow-down (§1.9.4).
fn slow_down_event(kind: &str) -> Option<Event> {
    match kind {
        "ignition" => Some(Event::Ignition),
        "core_collapse" => Some(Event::CoreCollapse),
        "supernova" => Some(Event::Supernova),
        _ => None,
    }
}

/// How long the ignition notice stays over the world (§0.5 [M0-D139]), in wall seconds.
pub const NOTICE_SECONDS: f64 = 5.0;

/// `views` at egui time `now`, the line over the world the one the window draws: the slow-down's banner, else the ignition
/// notice (§0.5 [M0-D139]).
pub fn views_at(app: &mut impl Pass, now: f64) -> (TopBar, Option<Banner>) {
    let (bar, banner) = views(app);
    (bar, banner.or_else(|| app.notice(now)))
}

/// What a pass reads of the app to draw the top bar and the banner: the frames read back since the last pass (which book the
/// slow-down's events into the clock), and the clock and the world's actions as they stand after.
pub trait Pass {
    /// Reads the frames back and books their events (`Sim::poll`).
    fn poll(&mut self);
    fn time(&self) -> &TimeControl;
    fn world_bar(&self) -> &WorldBar;
    /// The ignition notice at egui time `now` (`Feed::notice`).
    fn notice(&self, now: f64) -> Option<Banner>;
}

/// The bar and the banner of one pass, both built from the clock as the pass's read-back leaves it: an event booked by this
/// pass's frames shows its banner beside the rung it slowed to, never beside the one it replaced (M0-D120).
pub fn views(app: &mut impl Pass) -> (TopBar, Option<Banner>) {
    app.poll();
    (topbar::view(app.time(), app.world_bar()), view(app.time()))
}

/// Feeds the clock's `on_event` from both sources and books each event once.
///
/// The latch stops a frame at the first N_Fe conversion and its report reaches the app first: ×0.1 and the iron-breakup
/// banner, which names what the latch saw — a star can break up iron without ever collapsing (§0.5 [M0-D252]). A core
/// collapse is the Tracker's alone: its event takes the banner over from the iron breakup's while that still shows, the rung
/// where the cut put it, and slows the clock to ×0.1 if the player has sped up since. Ignition and supernova come from the
/// Tracker alone.
#[derive(Debug, Default)]
pub struct Feed {
    /// Events already booked, by object (§1.9.4).
    fired: Vec<(u32, Event)>,
    /// The egui time (s) the ignition notice stops showing at.
    notice_until: Option<f64>,
    /// The latch's cuts, by the star each belongs to: the iron slow-down comes once per star (§0.5 [M0-D265]).
    cuts: IronCuts,
}

impl Feed {
    pub fn new() -> Feed {
        Feed::default()
    }

    /// A frame the latch cut (`Report::latch_fired`): iron breakup, ×0.1. The clock ignores it with the setting off.
    pub fn latch(&mut self, time: &mut TimeControl) {
        time.on_event(Event::IronBreakup);
    }

    /// An event of the Tracker, as the observers' `kind` writes it, for `object`, read back at egui time `wall`. An ignition
    /// the slow-down's banner does not name starts the notice, whatever the setting. True when this call booked it — its first
    /// sight for the object.
    pub fn event(&mut self, time: &mut TimeControl, object: u32, kind: &str, wall: f64) -> bool {
        let Some(event) = slow_down_event(kind) else { return false };
        if self.fired.contains(&(object, event)) {
            return false;
        }
        self.fired.push((object, event));
        time.on_event(event);
        if event == Event::Ignition && time.banner() != Some(Event::Ignition) {
            self.notice_until = Some(wall + NOTICE_SECONDS);
        }
        true
    }

    /// A frame the latch cut, after which the Tracker reads `objects`: the iron slow-down (`latch`) when the cut belongs to a
    /// star no earlier cut did, else nothing — the frame's stopped steps are the clock's alone (§0.5 [M0-D265]).
    pub fn cut(&mut self, time: &mut TimeControl, objects: &[Object]) {
        if self.cuts.book(objects) {
            self.latch(time);
        }
    }

    /// `banner.ignition_notice` until [`NOTICE_SECONDS`] after the ignition that started it, at egui time `now`.
    pub fn notice(&self, now: f64) -> Option<Banner> {
        self.notice_until
            .filter(|&until| now < until)
            .map(|_| Banner { text: strings::get("banner.ignition_notice").to_string() })
    }
}

/// What sent a frame: the clock's plan, a capture (its report is not the plan's to book), or the paused clock's edits
/// with no step (§0.5 [M0-D261]).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Sent {
    Planned,
    Forced,
    Edits,
}

/// The frames between the engine and the slow-down: each one read back goes to `on_report` (the clock's Δt and sim time
/// are the engine's, whatever world the frame ran in), then its latch cut and its block summary's events to the observers
/// and the `Feed` — unless it was submitted before the last Clear (§1.12). Frames are read back ≤ 2 frames late (§1.9.1),
/// so a Clear finds the old world's frames still in flight; the observers would take their objects for new ones and fire
/// their events again (a main-sequence star's first sight is an ignition, §1.9.4).
pub struct Frames {
    physics: Physics,
    world_width: u32,
    /// Per submitted frame not yet read back: the world it ran in (`world` when it was submitted), and what sent it.
    in_flight: VecDeque<(u64, Sent)>,
    /// The drops with a spin still to land (m1_contrat.md §1.10): the frames unread when each was queued, none of which
    /// holds it, its cell and its cloud's radius.
    spun: Vec<(usize, [u32; 2], f64)>,
    /// Steps begun, as the last frame read back counts them.
    begun: u64,
    /// The world the frames submitted now run in: each Clear starts the next.
    world: u64,
    /// The world `watch` and `events` observe.
    watched: u64,
    /// The sim time after the last frame read back: a new world's observers start there.
    sim_time: f64,
    /// The last frame read back left a step's P5 carried over (its report's `carried`): the step's light comes in a later one.
    held: bool,
    /// The world holds matter, as its last frame read back says ([`holds_matter`](Frames::holds_matter)).
    matter: bool,
    /// Σ_vac (§2.8): a cell under it is vacuum.
    sigma_vac: f32,
    /// The observers of the world, fed each frame's block summary (§1.9): their events slow the clock.
    watch: Watch,
    /// The slow-down's two sources, booked once per event.
    events: Feed,
    /// The objects of the world as the right panel reads them, and the selection (ui::right).
    stars: Stars,
    /// The last supernova's light ring (§1.11 [M0-D290]): its object's centre (cells), and the egui time of the first frame that
    /// asked for it (`ring`) — none until then.
    ring: Option<([f64; 2], Option<f64>)>,
}

impl Frames {
    /// The frames of a new world `world_width` cells wide, its sim time at 0.
    pub fn new(physics: &Physics, cal: &Calibration, world_width: u32) -> Result<Frames, String> {
        Ok(Frames {
            physics: physics.clone(),
            world_width,
            in_flight: VecDeque::new(),
            spun: Vec::new(),
            begun: 0,
            world: 0,
            watched: 0,
            sim_time: 0.0,
            held: false,
            matter: false,
            sigma_vac: physics.get("sigma_vac").ok_or("physics.json holds no sigma_vac")? as f32,
            watch: Watch::new(physics, world_width, 0.0),
            events: Feed::new(),
            stars: Stars::new(physics, cal, world_width, 0.0)?,
            ring: None,
        })
    }

    /// The light ring of the last supernova booked (§1.11 [M0-D290]) for a frame drawn at egui time `now` (s): its object's
    /// centre in cells, and its start on the wall clock — the `now` of the first frame that asks after the booking, never the
    /// read-back's time, which trails by the frame before it (seconds, where a frame near a core collapse takes that long, so a
    /// ring started there would end before it was drawn). A later supernova replaces it; a Clear removes it.
    pub fn ring(&mut self, now: f64) -> Option<([f64; 2], f64)> {
        let (centre, start) = self.ring.as_mut()?;
        Some((*centre, *start.get_or_insert(now)))
    }

    /// Books a supernova's light ring at `centre`, its start left to the next frame (`ring`).
    fn book_ring(&mut self, centre: [f64; 2]) {
        self.ring = Some((centre, None));
    }

    /// The objects of the world and the selection.
    pub fn stars(&self) -> &Stars {
        &self.stars
    }

    pub fn stars_mut(&mut self) -> &mut Stars {
        &mut self.stars
    }

    /// A frame submitted to the engine; `forced` when a capture forced it.
    pub fn submitted(&mut self, forced: bool) {
        self.in_flight.push_back((self.world, if forced { Sent::Forced } else { Sent::Planned }));
    }

    /// A frame with no step submitted (`Step::encode_edit_frame`): the paused clock's edits, the state they left summarised
    /// for the star readout alone (§0.5 [M0-D261]).
    pub fn submitted_edits(&mut self) {
        self.in_flight.push_back((self.world, Sent::Edits));
    }

    /// A drop with a spin queued for a coming P0: its cloud, `radius` cells round `cell`, is marked in the first frame
    /// read back that holds it.
    pub fn spun_drop(&mut self, cell: [u32; 2], radius: f64) {
        self.spun.push((self.in_flight.len(), cell, radius));
    }

    /// A Clear queued for the next frame's P0: the frames submitted from now run in a new world, which new observers watch
    /// from its first frame on. The star readout empties at once, and the old world's ignition notice with it.
    pub fn clear(&mut self) {
        self.world += 1;
        self.matter = false;
        self.spun.clear();
        self.stars.restart(self.sim_time);
        self.events = Feed::new();
        self.ring = None;
    }

    /// Whether the world holds matter — a cell that is not vacuum, or a sink — as the last frame read back says; false from a
    /// Clear on. What leaving the page would lose (m1_contrat.md §4.3).
    pub fn holds_matter(&self) -> bool {
        self.matter
    }

    /// The ignition notice at egui time `now` (`Feed::notice`).
    pub fn notice(&self, now: f64) -> Option<Banner> {
        self.events.notice(now)
    }

    /// A frame read back, in submission order: its report to the clock, then its latch cut and the events its block summary
    /// names to the slow-down (§1.8.5) and its objects to the star readout, at wall time `wall` (s) — a frame of a world
    /// cleared since books none. A frame of edits with no step goes to the star readout alone, which moves no clock and no
    /// hold for it (§0.5 [M0-D261]): the slow-down's observers watch steps.
    pub fn read_back(&mut self, time: &mut TimeControl, frame: &Frame, wall: f64) {
        let r = &frame.report;
        let (world, sent) = self.in_flight.pop_front().unwrap_or((self.world, Sent::Planned));
        let forced = sent == Sent::Forced;
        // A forced frame was never planned, so it owes nothing: its report carries the next Δt and no steps; nor does a
        // frame of edits, which ran none.
        time.on_report(&Report {
            steps_run: if sent == Sent::Planned { r.steps_run } else { 0 },
            advanced: f64::from(r.advanced),
            dt_next: f64::from(r.dt_next),
            step_ms: r.cost.map(|c| c.step_ms),
            latch_fired: r.latch_fired.is_some(),
        });
        let start = std::mem::replace(&mut self.sim_time, r.sim_time);
        // The Δt of the steps that ended in this frame, which its light and burning cover (M1-T2): its whole sim time, but where a
        // step is held across one of its edges — begun in one frame, its P5 to P9 in the next — the latch's own sum.
        let held = std::mem::replace(&mut self.held, r.carried);
        let ended_dt = if held || r.carried { f64::from(r.advanced) } else { r.sim_time - start };
        // A queued edit lands in a frame of edits, or with the first step begun after it: a frame that only ends a carried
        // step begins none.
        let lands = sent == Sent::Edits || r.steps > self.begun;
        self.begun = r.steps;
        let mut landed = Vec::new();
        self.spun.retain_mut(|(unread, cell, radius)| {
            if *unread > 0 {
                *unread -= 1;
            } else if lands {
                landed.push((*cell, *radius));
                return false;
            }
            true
        });
        if world != self.world {
            return;
        }
        if world != self.watched {
            // The new world's first frame: its observers' first frame time runs from the old world's last.
            self.watch = Watch::new(&self.physics, self.world_width, start);
            self.events = Feed::new();
            self.stars.restart(start);
            self.watched = world;
        }
        for (cell, radius) in landed {
            self.stars.spun_landed(cell, radius);
        }
        let summary = &frame.summary;
        self.matter = !summary.sinks.is_empty() || summary.blocks.iter().any(|b| b.max_sigma >= self.sigma_vac);
        if sent == Sent::Edits {
            self.stars.refresh(&frame.summary);
            return;
        }
        let at = At { step: r.steps, sim_time: r.sim_time };
        let fresh = self.watch.update_ended(&frame.summary, at, ended_dt);
        // A forced frame runs with the slow-down off (`frame`), so the latch never cut it. The cut goes to the clock before
        // the frame's events, as it reached the app first; the objects it belongs to are the frame's (§0.5 [M0-D265]).
        if !forced && r.latch_fired.is_some() {
            self.events.cut(time, self.watch.objects());
        }
        for event in fresh {
            let booked = self.events.event(time, event.object, event.kind, wall);
            // The supernova's light ring starts at its object's centre, once per object as its banner is (§1.11 [M0-D290]).
            if booked && event.kind == "supernova" {
                if let Some(centre) = self.watch.objects().iter().find(|o| o.id == event.object).map(|o| o.centre) {
                    self.book_ring(centre);
                }
            }
        }
        self.stars.update_ended(&frame.summary, at, ended_dt, wall);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::ui::topbar::{self, Command};

    /// The default ladder is ×0.1 ×0.3 ×1 ×3 ×10 …, the game starting at ×1; `rung` is the one selected.
    fn clock(rung: usize) -> TimeControl {
        let mut time = TimeControl::new(None, None).unwrap();
        time.select(rung);
        time
    }

    fn value(time: &TimeControl) -> f64 {
        time.rungs()[time.rung()].value
    }

    fn text(time: &TimeControl) -> Option<String> {
        view(time).map(|b| b.text)
    }

    /// An app whose read-back books `events` (object, kind) into the clock when the pass polls, at egui time `wall`.
    struct App {
        time: TimeControl,
        feed: Feed,
        world_bar: WorldBar,
        events: Vec<(u32, &'static str)>,
        wall: f64,
    }

    impl Pass for App {
        fn poll(&mut self) {
            for (object, kind) in self.events.drain(..) {
                self.feed.event(&mut self.time, object, kind, self.wall);
            }
        }
        fn time(&self) -> &TimeControl {
            &self.time
        }
        fn world_bar(&self) -> &WorldBar {
            &self.world_bar
        }
        fn notice(&self, now: f64) -> Option<Banner> {
            self.feed.notice(now)
        }
    }

    const NOTICE: &str = "Hydrogen ignition — the cloud has become a star";

    #[test]
    fn nothing_slowed_nothing_shown() {
        assert_eq!(view(&clock(2)), None);
        assert_eq!(view(&clock(8)), None);
    }

    #[test]
    fn ignition_slows_to_one_and_says_so() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.event(&mut time, 1, "ignition", 0.0);
        assert_eq!(value(&time), 1.0);
        assert_eq!(text(&time).as_deref(), Some("Slowed down: hydrogen ignition — press + to speed up again"));
    }

    #[test]
    fn the_latch_slows_to_a_tenth_and_names_the_iron_breaking_up_not_a_collapse() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.latch(&mut time);
        assert_eq!(value(&time), 0.1);
        assert_eq!(text(&time).as_deref(), Some("Slowed down: iron is breaking up in the core — press + to speed up again"));
        // A 1-Sun star's latch fires and never collapses: every iron slow-down says the same, none says collapse (M0-D252).
        topbar::apply(&mut time, Command::Select(5));
        feed.latch(&mut time);
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.iron_breakup"))));
        assert!(!text(&time).unwrap().contains("core collapse"));
    }

    #[test]
    fn supernova_slows_to_a_tenth_with_its_text() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.event(&mut time, 1, "supernova", 0.0);
        assert_eq!(value(&time), 0.1);
        assert_eq!(text(&time).as_deref(), Some("Slowed down: supernova — press + to speed up again"));
    }

    #[test]
    fn a_supernova_is_booked_once_per_object_whatever_the_setting() {
        // What starts the light ring (§1.11 [M0-D290]): the first sight of each object's supernova, the slow-down on or off.
        let (mut time, mut feed) = (clock(5), Feed::new());
        time.set_slow_down(false);
        assert!(feed.event(&mut time, 1, "supernova", 0.0), "the first sight books it");
        assert!(!feed.event(&mut time, 1, "supernova", 0.5), "the same object's again does not");
        assert!(feed.event(&mut time, 2, "supernova", 1.0), "another object's does");
        assert!(!feed.event(&mut time, 3, "sink_formed", 1.0) && !feed.event(&mut time, 3, "ending", 1.0), "not a slow-down event");
    }

    #[test]
    fn the_ring_starts_at_the_first_frame_that_draws_it_and_a_clear_ends_it() {
        // §1.11 [M0-D290]: the read-back's time trails by a frame, seconds near a core collapse (M0-D290's window run).
        let mut frames = Frames::new(&physics(), &calibration(), 600).unwrap();
        assert_eq!(frames.ring(1.0), None, "none before a supernova");
        frames.book_ring([400.5, 400.5]);
        assert_eq!(frames.ring(10.0), Some(([400.5, 400.5], 10.0)), "the first frame after the booking starts it");
        assert_eq!(frames.ring(10.5), Some(([400.5, 400.5], 10.0)), "later frames keep its start: it ages on the wall clock");
        frames.book_ring([100.5, 200.5]);
        assert_eq!(frames.ring(30.0), Some(([100.5, 200.5], 30.0)), "a second supernova replaces it, started anew");
        frames.clear();
        assert_eq!(frames.ring(31.0), None, "a Clear removes it");
    }

    #[test]
    fn the_banner_stays_until_the_player_changes_the_rung() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.event(&mut time, 1, "supernova", 0.0);
        // Frames pass, a pause and a step change nothing about the rung: the banner stays (no auto-return, D8).
        topbar::apply(&mut time, Command::TogglePause);
        topbar::apply(&mut time, Command::Step);
        topbar::apply(&mut time, Command::TogglePause);
        assert!(view(&time).is_some());
        topbar::apply(&mut time, Command::Faster);
        assert_eq!((view(&time), value(&time)), (None, 0.3));
        feed.event(&mut time, 2, "supernova", 0.0);
        topbar::apply(&mut time, Command::Select(2));
        assert_eq!(view(&time), None, "a click on a rung ends it too");
    }

    #[test]
    fn the_setting_off_means_no_slow_down_and_no_banner() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        topbar::apply(&mut time, Command::SetSlowDown(false));
        feed.event(&mut time, 1, "ignition", 0.0);
        feed.latch(&mut time);
        feed.event(&mut time, 1, "core_collapse", 0.0);
        feed.event(&mut time, 1, "supernova", 0.0);
        assert_eq!((value(&time), view(&time)), (30.0, None));
    }

    #[test]
    fn only_ever_slower() {
        let (mut time, mut feed) = (clock(0), Feed::new());
        feed.event(&mut time, 1, "ignition", 0.0);
        assert_eq!((value(&time), view(&time)), (0.1, None), "×0.1 is already slower than ×1");
        let mut time = clock(1);
        feed.event(&mut time, 2, "ignition", 0.0);
        assert_eq!((value(&time), view(&time)), (0.3, None));
    }

    #[test]
    fn events_that_are_not_the_slow_downs_do_nothing() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.event(&mut time, 1, "sink_formed", 0.0);
        feed.event(&mut time, 1, "ending", 0.0);
        feed.event(&mut time, 1, "something_else", 0.0);
        assert_eq!((value(&time), view(&time)), (30.0, None));
    }

    #[test]
    fn each_event_fires_once_per_object() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.event(&mut time, 1, "ignition", 0.0);
        topbar::apply(&mut time, Command::Select(5));
        feed.event(&mut time, 1, "ignition", 0.0);
        assert_eq!((value(&time), view(&time)), (30.0, None), "the same object's ignition does not slow it again");
        feed.event(&mut time, 2, "ignition", 0.0);
        assert_eq!((value(&time), text(&time).is_some()), (1.0, true), "another object's does");
    }

    #[test]
    fn a_core_collapse_named_after_the_latch_takes_the_banner_over_at_the_same_rung() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.latch(&mut time);
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.iron_breakup"))));
        // The Tracker names the collapse the latch cut for: the banner changes, the clock does not.
        feed.event(&mut time, 1, "core_collapse", 0.0);
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some("Slowed down: core collapse — press + to speed up again")));
        // The supernova that follows takes the slot over in its turn.
        feed.event(&mut time, 1, "supernova", 0.0);
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some("Slowed down: supernova — press + to speed up again")));
    }

    #[test]
    fn a_core_collapse_after_the_player_sped_up_is_its_own_slow_down_never_a_faster_clock() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.latch(&mut time);
        topbar::apply(&mut time, Command::Faster);
        assert_eq!((value(&time), view(&time)), (0.3, None));
        feed.event(&mut time, 1, "core_collapse", 0.0);
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.core_collapse"))));
        // Already slower than ×0.1 the collapse changes nothing.
        let mut time = clock(0);
        feed.event(&mut time, 2, "core_collapse", 0.0);
        assert_eq!((value(&time), view(&time)), (0.1, None));
    }

    #[test]
    fn a_collapse_the_latch_did_not_cut_still_slows_the_clock() {
        // The latch's frame was never read back as cut (it is a Tracker event alone): the event is the slow-down.
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.event(&mut time, 1, "core_collapse", 0.0);
        assert_eq!(value(&time), 0.1);
        assert_eq!(text(&time).as_deref(), Some("Slowed down: core collapse — press + to speed up again"));
    }

    /// The objects after a cut frame: `absorbing` take power into N_Fe (L_N < 0), `quiet` do not.
    fn cut_objects(absorbing: &[u32], quiet: &[u32]) -> Vec<Object> {
        let mut objects = Vec::new();
        for (&id, l_n) in absorbing.iter().map(|id| (id, -1.0e-3)).chain(quiet.iter().map(|id| (id, 0.0))) {
            let mut o = Object { id, ..Object::default() };
            o.l_group[sr_physics::observe::GROUP_N] = l_n;
            objects.push(o);
        }
        objects
    }

    #[test]
    fn a_run_of_cuts_on_one_star_slows_and_shows_once() {
        // The clean Sun-like's nine cuts at its 10-K iron core (M0-D265): the latch re-arms by its own rule (§1.8.5), the
        // first cut slows and shows the banner, the eight after it on the same star neither slow nor show.
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.cut(&mut time, &cut_objects(&[1], &[]));
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.iron_breakup"))));
        topbar::apply(&mut time, Command::Select(8));
        for _ in 0..8 {
            feed.cut(&mut time, &cut_objects(&[1], &[]));
            assert_eq!((time.rung(), view(&time)), (8, None), "a later cut on the same star passes silently");
        }
    }

    #[test]
    fn a_second_star_gets_its_own_iron_slow_down() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.cut(&mut time, &cut_objects(&[1], &[2]));
        topbar::apply(&mut time, Command::Select(5));
        feed.cut(&mut time, &cut_objects(&[1], &[2]));
        assert_eq!((value(&time), view(&time)), (30.0, None));
        feed.cut(&mut time, &cut_objects(&[2], &[1]));
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.iron_breakup"))), "the second star's first cut");
        topbar::apply(&mut time, Command::Select(5));
        feed.cut(&mut time, &cut_objects(&[1, 2], &[]));
        assert_eq!((value(&time), view(&time)), (30.0, None), "both stars cut before: silent");
    }

    #[test]
    fn a_core_collapse_and_a_supernova_after_the_iron_cut_still_slow() {
        let (mut time, mut feed) = (clock(5), Feed::new());
        feed.cut(&mut time, &cut_objects(&[1], &[]));
        topbar::apply(&mut time, Command::Select(5));
        feed.cut(&mut time, &cut_objects(&[1], &[]));
        assert_eq!((value(&time), view(&time)), (30.0, None));
        feed.event(&mut time, 1, "core_collapse", 0.0);
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.core_collapse"))));
        topbar::apply(&mut time, Command::Select(8));
        feed.cut(&mut time, &cut_objects(&[1], &[]));
        assert_eq!((time.rung(), view(&time)), (8, None), "the iron cut under the supernova and the neutron star passes");
        feed.event(&mut time, 1, "supernova", 0.0);
        assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.supernova"))));
    }

    /// A frame read back as `poll_frames` gives it: one main-sequence star in one block, its hydrogen burning all its light
    /// (0.5 L ≤ L_H ≤ 2 L, §1.9.4) — a fresh observer's first sight of it is an ignition — `latch_fired` as given.
    fn star_frame(steps: u64, sim_time: f64, latch_fired: Option<u32>) -> Frame {
        use sr_engine::step::latch::FrameReport;
        use sr_engine::summary::{Block, BlockSummary};
        let mut x = [0.0; 10];
        (x[0], x[1]) = (0.7, 0.3);
        let block = Block {
            mass: 3000.0,
            mx: 7500.0,
            my: 7500.0,
            momentum: [0.0; 2],
            kinetic: 0.0,
            thermal: 100.0,
            cold: 0.0,
            pressure: 50.0,
            species: x.map(|f| 3000.0 * f),
            phi_m: -1e4,
            max_cell: 2 * 600 + 2,
            max_sigma: 200.0,
            max_t: 30.0,
            max_x: x,
            cold_ratio: 0.0,
            radiated: 1.0,
            nuclear: [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            neutrino_lost: 0.0,
            neutrino_deposited: 0.0,
            unbound: 0.0,
            sinks: 0,
            outflow: 1.0,
            turning: 0.0,
        };
        // The box's other three blocks are empty: the floor's mass is nothing beside the star's.
        let empty = Block { mass: 0.0, mx: 0.0, my: 0.0, species: [0.0; 10], phi_m: 0.0, max_sigma: 0.0, radiated: 0.0, nuclear: [0.0; 7], outflow: 0.0, ..block.clone() };
        let blocks = vec![block, empty.clone(), empty.clone(), empty];
        let summary = BlockSummary { origin: [0, 0], size: [8, 8], columns: 2, blocks, held: false, sinks: Vec::new() };
        let report = FrameReport {
            steps_run: 4,
            advanced: 0.1,
            sim_time,
            dt: 0.025,
            dt_next: 0.025,
            steps,
            latch_fired,
            carried: false,
            cost: None,
        };
        Frame { report, summary }
    }

    fn physics() -> Physics {
        Physics::shipped().unwrap()
    }

    fn calibration() -> Calibration {
        sr_physics::calibration::resolve(sr_physics::calibration::EMBEDDED, true).unwrap().expect("the shipped calibration")
    }

    #[test]
    fn a_main_sequence_frame_of_the_current_world_ignites() {
        // The control: the frame the next test reads after a Clear is an ignition for observers that are new to it.
        let (mut time, mut frames) = (clock(5), Frames::new(&physics(), &calibration(), 600).unwrap());
        frames.submitted(false);
        frames.read_back(&mut time, &star_frame(4, 0.1, None), 0.0);
        assert_eq!(value(&time), 1.0, "ignition → ×1");
        assert_eq!(text(&time).as_deref(), Some("Slowed down: hydrogen ignition — press + to speed up again"));
    }

    #[test]
    fn a_frame_submitted_before_a_clear_books_nothing_after_it() {
        // Two frames of a main-sequence star in flight when the player confirms Clear (§1.9.1: read back ≤ 2 frames late),
        // the old world's observers never having seen the star.
        let (mut time, mut frames) = (clock(5), Frames::new(&physics(), &calibration(), 600).unwrap());
        frames.submitted(false);
        frames.submitted(false);
        frames.clear();
        frames.read_back(&mut time, &star_frame(4, 0.1, None), 0.0);
        frames.read_back(&mut time, &star_frame(8, 0.2, Some(2)), 0.0);
        assert_eq!((value(&time), view(&time)), (30.0, None), "no ignition, no latch: the rung and the banner untouched");
        // The new world's first frame is empty: no object, no event, and its observers start from it.
        frames.submitted(false);
        let mut empty = star_frame(12, 0.3, None);
        empty.summary = sr_engine::summary::BlockSummary { origin: [0, 0], size: [0, 0], columns: 0, blocks: Vec::new(), held: false, sinks: Vec::new() };
        frames.read_back(&mut time, &empty, 0.0);
        assert_eq!((value(&time), view(&time)), (30.0, None));
        // A star painted into the new world is the new observers' to see.
        frames.submitted(false);
        frames.read_back(&mut time, &star_frame(16, 0.4, None), 0.0);
        assert_eq!((value(&time), text(&time).is_some()), (1.0, true), "the new world's own ignition slows the clock");
    }

    #[test]
    fn the_frames_read_back_book_the_iron_slow_down_once_for_the_star_whose_cut_it_is() {
        // The latch's cut frames of one star, its block absorbing into N_Fe (L_N < 0): the first slows, the later ones pass.
        let (mut time, mut frames) = (clock(5), Frames::new(&physics(), &calibration(), 600).unwrap());
        frames.submitted(false);
        frames.read_back(&mut time, &star_frame(4, 0.1, None), 0.0);
        assert_eq!(value(&time), 1.0, "ignition → ×1");
        for (k, frame) in (1..=9u64).map(|k| (k, star_frame(4 + 4 * k, 0.1 + 0.1 * k as f64, Some(2)))).collect::<Vec<_>>() {
            let mut frame = frame;
            frame.summary.blocks[0].nuclear[6] = -0.01;
            topbar::apply(&mut time, Command::Select(5));
            frames.submitted(false);
            frames.read_back(&mut time, &frame, 0.0);
            if k == 1 {
                assert_eq!((value(&time), text(&time).as_deref()), (0.1, Some(strings::get("banner.iron_breakup"))), "the first cut");
            } else {
                assert_eq!((value(&time), view(&time)), (30.0, None), "cut {k} on the same star");
            }
        }
    }

    #[test]
    fn the_pass_that_reads_an_event_draws_the_bar_and_the_banner_from_the_slowed_clock() {
        for (kind, rung_value, speed, banner) in [
            ("ignition", 1.0, "Speed ×1", "Slowed down: hydrogen ignition — press + to speed up again"),
            ("core_collapse", 0.1, "Speed ×0.1", "Slowed down: core collapse — press + to speed up again"),
            ("supernova", 0.1, "Speed ×0.1", "Slowed down: supernova — press + to speed up again"),
        ] {
            let mut app = App { time: clock(5), feed: Feed::new(), world_bar: WorldBar::default(), events: vec![(1, kind)], wall: 0.0 };
            let (bar, shown) = views(&mut app);
            let selected: Vec<usize> = bar.rungs.iter().enumerate().filter(|(_, r)| r.selected).map(|(i, _)| i).collect();
            assert_eq!(selected.len(), 1, "{kind}: one rung selected");
            assert_eq!(app.time.rungs()[selected[0]].value, rung_value, "{kind}: the bar's selected rung is the slowed one");
            assert_eq!(bar.speed, speed, "{kind}: the readout");
            assert_eq!(shown.map(|b| b.text).as_deref(), Some(banner), "{kind}: the banner");
        }
    }

    #[test]
    fn with_the_setting_off_an_ignition_shows_the_notice_and_keeps_the_speed() {
        // A large star lights at ×30 with «Slow down for big events» cleared (M0-D139): the rung stays, the notice says so.
        let mut app = App { time: clock(5), feed: Feed::new(), world_bar: WorldBar::default(), events: vec![(1, "ignition")], wall: 0.0 };
        topbar::apply(&mut app.time, Command::SetSlowDown(false));
        let (bar, shown) = views_at(&mut app, 0.0);
        assert_eq!((value(&app.time), bar.speed.as_str(), app.time.banner()), (30.0, "Speed ×30", None), "the speed unchanged");
        assert_eq!(shown.map(|b| b.text).as_deref(), Some(NOTICE));
        assert_eq!(views_at(&mut app, NOTICE_SECONDS - 0.1).1.map(|b| b.text).as_deref(), Some(NOTICE), "it stays its time");
        assert_eq!(views_at(&mut app, NOTICE_SECONDS).1, None, "then goes");
        // Another star's ignition shows it again; the latch's collapse and a supernova with the setting off show nothing.
        (app.events, app.wall) = (vec![(2, "ignition")], 10.0);
        assert_eq!(views_at(&mut app, 10.0).1.map(|b| b.text).as_deref(), Some(NOTICE));
        (app.events, app.wall) = (vec![(2, "core_collapse"), (2, "supernova")], 20.0);
        assert_eq!((views_at(&mut app, 20.0).1, value(&app.time)), (None, 30.0));
    }

    #[test]
    fn with_the_setting_on_the_slow_down_banner_is_unchanged_and_the_notice_fills_only_its_silence() {
        // Ticked: the slow-down's own banner names the ignition, the notice never shows over or after it.
        let mut app = App { time: clock(5), feed: Feed::new(), world_bar: WorldBar::default(), events: vec![(1, "ignition")], wall: 0.0 };
        let (bar, shown) = views_at(&mut app, 0.0);
        assert_eq!((value(&app.time), bar.speed.as_str()), (1.0, "Speed ×1"));
        assert_eq!(shown.map(|b| b.text).as_deref(), Some("Slowed down: hydrogen ignition — press + to speed up again"));
        topbar::apply(&mut app.time, Command::Faster);
        assert_eq!(views_at(&mut app, 1.0).1, None, "the player's + ends the banner, and no notice follows it");
        // Ticked at ×0.3 the slow-down does nothing (only ever slower): the notice tells it, the rung untouched.
        let mut app = App { time: clock(1), feed: Feed::new(), world_bar: WorldBar::default(), events: vec![(1, "ignition")], wall: 0.0 };
        let shown = views_at(&mut app, 0.0).1;
        assert_eq!((value(&app.time), app.time.banner(), shown.map(|b| b.text)), (0.3, None, Some(NOTICE.to_string())));
        // The core collapse's banner takes the slot over the notice still showing.
        app.events = vec![(1, "core_collapse")];
        let shown = views_at(&mut app, 1.0).1;
        assert_eq!(shown.map(|b| b.text).as_deref(), Some("Slowed down: core collapse — press + to speed up again"));
    }

    #[test]
    fn a_clear_ends_the_notice() {
        let (mut time, mut frames) = (clock(5), Frames::new(&physics(), &calibration(), 600).unwrap());
        time.set_slow_down(false);
        frames.submitted(false);
        frames.read_back(&mut time, &star_frame(4, 0.1, None), 2.0);
        assert_eq!((value(&time), frames.notice(6.9).map(|b| b.text).as_deref()), (30.0, Some(NOTICE)), "from the read-back's time");
        assert_eq!(frames.notice(7.0), None);
        frames.clear();
        assert_eq!(frames.notice(3.0), None, "the old world's star is gone, its notice with it");
    }
}
