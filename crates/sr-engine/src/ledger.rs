//! The ledger (m0_contrat.md §2.9, §2.12.2; M0-T57): mass, energy and momentum in f64, from the block summary's
//! fixed-order partials and the booked terms, cumulative since the ledger (re)started.
//!
//! What the state holds comes from a [`BlockSummary`] — the blocks' f32 sums added in f64 in the blocks' order, the box's
//! blocks row-major, so the same summary gives the same bits (§1.3.4) — and the sinks it carries. What left the grid by a
//! route (escaped, erased, vacuum_reset, painted, …) comes from the booking: the caller reads its totals
//! ([`take_booked`]: [`book_totals`](crate::state::book_totals)' fixed-order f64 sums, each booking buffer cleared after) and hands them over; the
//! ledger keeps the f64 cumulative, the slots hold one interval. The frame accumulators (radiated, nuclear, neutrino) are
//! the summary's own: each [`Step::summarise`](crate::step::Step::summarise) sums them and clears them, so every summary
//! holds what accrued since the one before.
//!
//! Readings the contract leaves open, declared here:
//! - The summary covers the active box; outside it every cell is the floor state (§1.3.3: vacuum, static), whose mass is
//!   `sigma_floor` a cell, so the grid mass adds `sigma_floor × (cells outside the box)` — a box that grows over floor gas
//!   would otherwise move the grid mass by that much. The floor gas's energy outside the box is not added (≈ 10⁻⁹ of a
//!   star's).
//! - The sinks' kinetic energy ½ M v² is part of `kinetic` (§2.9 names no sinks' kinetic term; M0-V7 observation 2). The
//!   potential W is ½ Σ m φ over the cells, which is what the summary holds: the sinks' own m φ is not in it.
//! - `cleared` is booked but not in the mass invariant: a clear restarts the ledger (§2.9), so it never reaches it.
//! - The ledger starts at a summary, not before step 0: the box and φ exist only after the first step, so a run's ledger
//!   starts after its first step and `start.step` says which.
//! - The momentum `held` (§2.9 [M0-TG2]) is P8's and P4's booking summed: the momentum a newly held cell had when P8 zeroed
//!   it (`held.mom_*`) and what P4 spared the held cells or stopped at their walls (`held.spared.mom_*`, §2.3.4 [M0-D172]).
//!   What the initial state's hold zeroed before step 0 is booked before the ledger starts and dropped with the first
//!   interval, as every term booked then is.
//! - The momentum `escaped` (§2.9 [M0-D199]) is P4's and P8's booking summed: what crossed the world's edge, or bounce's
//!   walls pushed ([M0-D194]), (`escaped.mom_*`) and what P8's vacuum reset removed with the gas it set to the floor state
//!   (`vacuum_reset.mom_*`, §2.7 [M0-D199]).
//! - `edit_potential` (§2.9 [M0-D109]) is the potential energy P0's mass changes brought: ½ ΔΣ (φ_before + φ_after) a cell,
//!   booked by P2 on the edit's step (step/grav.rs) — what W = ½ Σ m φ, sinks included, moves by under an instantaneous
//!   edit. W itself is ½ m φ with φ at the step's end (§2.9 [M0-D193]) when the step runs P2 and P4's half step: the summary
//!   reads φⁿ⁺¹ = 2φ_mid − φⁿ, φ_mid = K ∗ ½(Σⁿ + Σⁿ⁺¹) being the midpoint's since M0-D192. Before M0-D193 it read P2's φⁿ and
//!   lagged each step's own motion by half (a hot paint expanding in its first step: 1 % of its ΔW, M0-D101; at the bounce
//!   up to 5,300 at a record). A step without the half step (P2 alone, a test's synthetic φ) still reads φⁿ, and that lag
//!   is the step's: no term books it.
//!
//! The turning motion (m1_contrat.md §2.1, M1-T11b), L = Σ m (x·v_y − y·v_x) from the world's centre, positive clockwise on
//! the screen, sits beside the momentum in each record as `angular`. The floor gas outside the box is static and adds none.
//! `escaped` and `held` need each slot's position, so [`take_booked`] sums them beside the totals ([`Booked`]); they are
//! kept here and in the snapshot, not in [`TERMS`]. What a hole swallows has no term yet (M1-T12b): the invariant holds in
//! a world without a hole.

use serde_json::{json, Value};
use sr_physics::observe::tracker::{exact, read_exact, read_list, read_whole};
use sr_physics::registry::Physics;

use crate::state::{Booking, Domain, WorldConfig, BOOK_GROUPS, N_TERMS, TERMS};
use crate::step::Pass;
use crate::summary::{BlockSummary, BLOCK};

/// Where a record was taken: the step count and the sim time at the summary.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct At {
    pub step: u64,
    pub sim_time: f64,
}

/// The ledger at one summary: every §2.9 term, cumulative since the ledger started, in f64.
#[derive(Clone, Debug, PartialEq)]
pub struct Record {
    pub at: At,
    pub mass: Mass,
    pub energy: Energy,
    pub momentum: Momentum,
    pub angular: Angular,
}

#[derive(Clone, Debug, PartialEq, Default)]
pub struct Mass {
    pub grid: f64,
    pub sinks: f64,
    pub escaped: f64,
    pub painted: f64,
    pub erased: f64,
    pub preset_dropped: f64,
    pub vacuum_reset: f64,
    pub cleared: f64,
}

#[derive(Clone, Debug, PartialEq, Default)]
pub struct Energy {
    /// The cells' and the sinks' ½ M v².
    pub kinetic: f64,
    pub thermal: f64,
    pub cold: f64,
    /// ½ Σ m φ.
    pub potential: f64,
    pub radiated: f64,
    pub neutrino_lost: f64,
    pub neutrino_deposited: f64,
    pub escaped: f64,
    pub swallowed: f64,
    /// Σ q ω Δm, signed: the seven nuclear groups.
    pub nuclear_released: f64,
    pub floor_added: f64,
    /// The tools' net energy: painted, erased, heated, cooled, preset, cleared.
    pub tools: f64,
    /// The potential energy the tools' mass changes brought (§2.9 [M0-D109]), signed.
    pub edit_potential: f64,
}

#[derive(Clone, Debug, PartialEq, Default)]
pub struct Momentum {
    pub grid: [f64; 2],
    pub sinks: [f64; 2],
    pub escaped: [f64; 2],
    /// The momentum the hold took from the grid (§2.9 [M0-TG2]), signed.
    pub held: [f64; 2],
}

/// The turning motion about the world's centre (m1_contrat.md §2.1).
#[derive(Clone, Debug, PartialEq, Default)]
pub struct Angular {
    pub grid: f64,
    /// The holes on their paths, Σ r × M v.
    pub sinks: f64,
    /// `escaped.mom_*` at its face's centre and `vacuum_reset.mom_*` at its cell's, as the momentum's `escaped` sums them.
    pub escaped: f64,
    /// `held.mom_*` and `held.spared.mom_*` at their cell's centre.
    pub held: f64,
}

impl Mass {
    /// §2.9: grid + sinks + escaped + erased + vacuum_reset − painted − preset_dropped.
    pub fn invariant(&self) -> f64 {
        self.grid + self.sinks + self.escaped + self.erased + self.vacuum_reset - self.painted - self.preset_dropped
    }
}

impl Energy {
    /// §2.9: kinetic + thermal + cold + W + radiated + neutrino_lost − neutrino_deposited + escaped + swallowed −
    /// nuclear_released − floor_added − tools − edit_potential [M0-D109].
    pub fn invariant(&self) -> f64 {
        self.kinetic + self.thermal + self.cold + self.potential + self.radiated + self.neutrino_lost - self.neutrino_deposited
            + self.escaped
            + self.swallowed
            - self.nuclear_released
            - self.floor_added
            - self.tools
            - self.edit_potential
    }
}

impl Momentum {
    /// §2.9: grid + sinks + escaped + held, each axis.
    pub fn invariant(&self) -> [f64; 2] {
        std::array::from_fn(|k| self.grid[k] + self.sinks[k] + self.escaped[k] + self.held[k])
    }
}

impl Angular {
    /// m1_contrat.md §2.1: grid + sinks + escaped + held (`swallowed` joins at M1-T12b).
    pub fn invariant(&self) -> f64 {
        self.grid + self.sinks + self.escaped + self.held
    }
}

impl Record {
    /// The record as summary.json's `ledger.start` / `ledger.end` (§2.12.2): every term and the invariants.
    pub fn json(&self) -> Value {
        self.json_with(|x| json!(x))
    }

    /// [`Record::json`]'s layout with every f64 written by `num` — the observers' snapshot writes [`exact`] (§0.5 [M0-D76]).
    fn json_with(&self, num: impl Fn(f64) -> Value) -> Value {
        let (m, e, p, l) = (&self.mass, &self.energy, &self.momentum, &self.angular);
        let pair = |v: [f64; 2]| json!([num(v[0]), num(v[1])]);
        json!({
            "step": self.at.step,
            "sim_time": num(self.at.sim_time),
            "mass": {
                "grid": num(m.grid), "sinks": num(m.sinks), "escaped": num(m.escaped), "painted": num(m.painted),
                "erased": num(m.erased), "preset_dropped": num(m.preset_dropped), "vacuum_reset": num(m.vacuum_reset),
                "cleared": num(m.cleared), "invariant": num(m.invariant()),
            },
            "energy": {
                "kinetic": num(e.kinetic), "thermal": num(e.thermal), "cold": num(e.cold), "potential": num(e.potential),
                "radiated": num(e.radiated), "neutrino_lost": num(e.neutrino_lost),
                "neutrino_deposited": num(e.neutrino_deposited), "escaped": num(e.escaped), "swallowed": num(e.swallowed),
                "nuclear_released": num(e.nuclear_released), "floor_added": num(e.floor_added), "tools": num(e.tools),
                "edit_potential": num(e.edit_potential), "invariant": num(e.invariant()),
            },
            "momentum": {
                "grid": pair(p.grid), "sinks": pair(p.sinks), "escaped": pair(p.escaped), "held": pair(p.held),
                "invariant": pair(p.invariant()),
            },
            "angular": {
                "grid": num(l.grid), "sinks": num(l.sinks), "escaped": num(l.escaped), "held": num(l.held),
                "invariant": num(l.invariant()),
            },
        })
    }

    /// The record the snapshot wrote with [`exact`] numbers (the invariants are recomputed, not read). A record written
    /// before [M0-TG2] has no `momentum.held`, one written before [M0-D109] no `energy.edit_potential`; each reads 0 (§2.9);
    /// one written before M1-T11b has no `angular`, whose terms read 0 (m1_contrat.md §2.1).
    fn restore(v: &Value) -> Result<Record, String> {
        let n = |group: &str, k: &str| read_exact(&v[group][k], &format!("ledger.{group}.{k}"));
        let turning = |k: &str| if v["angular"][k].is_null() { Ok(0.0) } else { n("angular", k) };
        let pair = |k: &str| -> Result<[f64; 2], String> {
            let at = format!("ledger.momentum.{k}");
            Ok([read_exact(&v["momentum"][k][0], &at)?, read_exact(&v["momentum"][k][1], &at)?])
        };
        Ok(Record {
            at: At { step: read_whole(v, "step")?, sim_time: read_exact(&v["sim_time"], "ledger.sim_time")? },
            mass: Mass {
                grid: n("mass", "grid")?,
                sinks: n("mass", "sinks")?,
                escaped: n("mass", "escaped")?,
                painted: n("mass", "painted")?,
                erased: n("mass", "erased")?,
                preset_dropped: n("mass", "preset_dropped")?,
                vacuum_reset: n("mass", "vacuum_reset")?,
                cleared: n("mass", "cleared")?,
            },
            energy: Energy {
                kinetic: n("energy", "kinetic")?,
                thermal: n("energy", "thermal")?,
                cold: n("energy", "cold")?,
                potential: n("energy", "potential")?,
                radiated: n("energy", "radiated")?,
                neutrino_lost: n("energy", "neutrino_lost")?,
                neutrino_deposited: n("energy", "neutrino_deposited")?,
                escaped: n("energy", "escaped")?,
                swallowed: n("energy", "swallowed")?,
                nuclear_released: n("energy", "nuclear_released")?,
                floor_added: n("energy", "floor_added")?,
                tools: n("energy", "tools")?,
                edit_potential: if v["energy"]["edit_potential"].is_null() { 0.0 } else { n("energy", "edit_potential")? },
            },
            momentum: Momentum {
                grid: pair("grid")?,
                sinks: pair("sinks")?,
                escaped: pair("escaped")?,
                held: if v["momentum"]["held"].is_null() { [0.0; 2] } else { pair("held")? },
            },
            angular: Angular { grid: turning("grid")?, sinks: turning("sinks")?, escaped: turning("escaped")?, held: turning("held")? },
        })
    }
}

/// The ledger of a run: the booked terms' f64 cumulative, and the records at its start and at the latest summary.
pub struct Ledger {
    world: WorldConfig,
    sigma_floor: f64,
    /// The booked terms' cumulative totals since the start ([`TERMS`]' order; the accumulators' entries stay 0 — they
    /// come from the summaries).
    booked: [f64; N_TERMS],
    /// The booked turning's cumulative: `angular.escaped`, `angular.held`.
    turning_escaped: f64,
    turning_held: f64,
    /// The frame accumulators' cumulative: radiated, nuclear (the seven groups), neutrino lost, neutrino deposited.
    radiated: f64,
    nuclear: f64,
    neutrino_lost: f64,
    neutrino_deposited: f64,
    start: Option<Record>,
    last: Option<Record>,
}

impl Ledger {
    pub fn new(world: WorldConfig, physics: &Physics) -> Ledger {
        let sigma_floor = physics.get("sigma_floor").expect("physics.json holds sigma_floor");
        Ledger {
            world,
            sigma_floor,
            booked: [0.0; N_TERMS],
            turning_escaped: 0.0,
            turning_held: 0.0,
            radiated: 0.0,
            nuclear: 0.0,
            neutrino_lost: 0.0,
            neutrino_deposited: 0.0,
            start: None,
            last: None,
        }
    }

    /// (Re)starts the ledger at `summary`: every booked term and accumulator back to 0, the state as it stands the start.
    /// The summary's accumulators are what accrued before the start, and are dropped with the booked terms the caller
    /// read to clear the booking.
    pub fn restart(&mut self, summary: &BlockSummary, at: At) -> &Record {
        self.booked = [0.0; N_TERMS];
        (self.turning_escaped, self.turning_held) = (0.0, 0.0);
        (self.radiated, self.nuclear, self.neutrino_lost, self.neutrino_deposited) = (0.0, 0.0, 0.0, 0.0);
        let record = self.record(summary, at);
        self.start = Some(record.clone());
        self.last.insert(record)
    }

    /// Adds one interval: `booked` the booked terms' totals since the last call ([`take_booked`]), `summary` the state and
    /// the accumulators at its end. Returns the record there.
    pub fn update(&mut self, summary: &BlockSummary, booked: &Booked, at: At) -> &Record {
        assert!(self.start.is_some(), "the ledger is updated after it started");
        for (total, (add, term)) in self.booked.iter_mut().zip(booked.totals.iter().zip(&TERMS)) {
            if !term.accumulator {
                *total += add;
            }
        }
        self.turning_escaped += booked.turning_escaped;
        self.turning_held += booked.turning_held;
        self.accumulate(summary);
        let record = self.record(summary, at);
        self.last.insert(record)
    }

    pub fn start(&self) -> Option<&Record> {
        self.start.as_ref()
    }

    pub fn last(&self) -> Option<&Record> {
        self.last.as_ref()
    }

    /// The ledger for the observers' snapshot beside a dump (§0.5 [M0-D76]): the booked terms' and the accumulators'
    /// cumulative, the start and the latest record, every f64 [`exact`].
    pub fn snapshot(&self) -> Value {
        let record = |r: &Option<Record>| r.as_ref().map_or(Value::Null, |r| r.json_with(exact));
        json!({
            "booked": self.booked.iter().map(|&x| exact(x)).collect::<Vec<_>>(),
            "turning": {"escaped": exact(self.turning_escaped), "held": exact(self.turning_held)},
            "radiated": exact(self.radiated),
            "nuclear": exact(self.nuclear),
            "neutrino_lost": exact(self.neutrino_lost),
            "neutrino_deposited": exact(self.neutrino_deposited),
            "start": record(&self.start),
            "last": record(&self.last),
        })
    }

    /// The ledger [`Ledger::snapshot`] wrote, in `world` under `physics` (the run's own). A snapshot written before
    /// [M0-TG2] books no hold: its list ends before the `held.*` terms, which read 0 (§2.9); one written before [M0-D109]
    /// ends before `energy.edit_potential`, which reads 0; one written before [M0-D199] before `vacuum_reset.mom_*`, 0;
    /// one written before M1-T11b has no `turning`, read 0.
    pub fn restore(world: WorldConfig, physics: &Physics, v: &Value) -> Result<Ledger, String> {
        let mut ledger = Ledger::new(world, physics);
        let booked = read_list(v, "booked")?;
        let before = |name: &str| TERMS.iter().position(|t| t.name.starts_with(name)).expect("a booked term of that name");
        let (before_held, before_edit) = (before("held."), before("energy.edit_potential"));
        let before_reset = before("vacuum_reset.mom_");
        if ![N_TERMS, before_reset, before_edit, before_held].contains(&booked.len()) {
            return Err(format!(
                "ledger.booked: {} terms, expected {N_TERMS} (or {before_reset}, before [M0-D199]; {before_edit}, before [M0-D109]; \
                 {before_held}, before [M0-TG2])",
                booked.len()
            ));
        }
        for (slot, x) in ledger.booked.iter_mut().zip(booked) {
            *slot = read_exact(x, "ledger.booked")?;
        }
        for (total, k) in [(&mut ledger.turning_escaped, "escaped"), (&mut ledger.turning_held, "held")] {
            if !v["turning"][k].is_null() {
                *total = read_exact(&v["turning"][k], &format!("ledger.turning.{k}"))?;
            }
        }
        ledger.radiated = read_exact(&v["radiated"], "ledger.radiated")?;
        ledger.nuclear = read_exact(&v["nuclear"], "ledger.nuclear")?;
        ledger.neutrino_lost = read_exact(&v["neutrino_lost"], "ledger.neutrino_lost")?;
        ledger.neutrino_deposited = read_exact(&v["neutrino_deposited"], "ledger.neutrino_deposited")?;
        let record = |k: &str| if v[k].is_null() { Ok(None) } else { Record::restore(&v[k]).map(Some) };
        (ledger.start, ledger.last) = (record("start")?, record("last")?);
        Ok(ledger)
    }

    /// summary.json's `ledger` (§2.12.2): `{start, end}`, both empty before the ledger started.
    pub fn json(&self) -> Value {
        match (&self.start, &self.last) {
            (Some(s), Some(l)) => json!({"start": s.json(), "end": l.json()}),
            _ => json!({"start": {}, "end": {}}),
        }
    }

    /// The summary's frame accumulators added to the cumulative: block by block, in the blocks' order, in f64.
    fn accumulate(&mut self, summary: &BlockSummary) {
        for b in &summary.blocks {
            self.radiated += f64::from(b.radiated);
            self.nuclear += b.nuclear.iter().map(|&v| f64::from(v)).sum::<f64>();
            self.neutrino_lost += f64::from(b.neutrino_lost);
            self.neutrino_deposited += f64::from(b.neutrino_deposited);
        }
    }

    /// The record at `summary`: the state from its blocks and sinks, the booked terms from the cumulative.
    fn record(&self, summary: &BlockSummary, at: At) -> Record {
        let t = |name: &str| self.booked[TERMS.iter().position(|t| t.name == name).expect("a booked term of that name")];
        let (mut grid, mut px, mut py, mut kinetic, mut thermal, mut cold, mut phi_m) = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0);
        // The turning about the world's centre: each block's own, then its centre × its momentum.
        let centre = [0.5 * f64::from(self.world.width), 0.5 * f64::from(self.world.height)];
        let mut turning = 0.0;
        for (i, b) in summary.blocks.iter().enumerate() {
            let at = |k: usize, block: usize| f64::from(summary.origin[k]) + (block as f64 + 0.5) * f64::from(BLOCK) - centre[k];
            let (x, y) = (at(0, i % summary.columns as usize), at(1, i / summary.columns as usize));
            turning += f64::from(b.turning) + x * f64::from(b.momentum[1]) - y * f64::from(b.momentum[0]);
            grid += f64::from(b.mass);
            px += f64::from(b.momentum[0]);
            py += f64::from(b.momentum[1]);
            kinetic += f64::from(b.kinetic);
            thermal += f64::from(b.thermal);
            cold += f64::from(b.cold);
            phi_m += f64::from(b.phi_m);
        }
        let cells = f64::from(self.world.width) * f64::from(self.world.height);
        let inside = f64::from(summary.size[0]) * f64::from(summary.size[1]);
        grid += self.sigma_floor * (cells - inside);
        let (mut sink_mass, mut sink_px, mut sink_py, mut sink_kinetic, mut sink_turning) = (0.0, 0.0, 0.0, 0.0, 0.0);
        for s in &summary.sinks {
            sink_mass += s.m;
            sink_px += s.m * s.vx;
            sink_py += s.m * s.vy;
            sink_turning += s.m * ((s.x - centre[0]) * s.vy - (s.y - centre[1]) * s.vx);
            sink_kinetic += 0.5 * s.m * (s.vx * s.vx + s.vy * s.vy);
        }
        let tools = ["painted", "erased", "heated", "cooled", "preset", "cleared"].iter().map(|n| t(&format!("energy.tools.{n}"))).sum();
        Record {
            at,
            mass: Mass {
                grid,
                sinks: sink_mass,
                escaped: t("escaped.mass"),
                painted: t("mass.painted"),
                erased: t("mass.erased"),
                preset_dropped: t("mass.preset_dropped"),
                vacuum_reset: t("mass.vacuum_reset"),
                cleared: t("mass.cleared"),
            },
            energy: Energy {
                kinetic: kinetic + sink_kinetic,
                thermal,
                cold,
                potential: 0.5 * phi_m,
                radiated: self.radiated,
                neutrino_lost: self.neutrino_lost,
                neutrino_deposited: self.neutrino_deposited,
                escaped: t("escaped.energy"),
                swallowed: t("energy.swallowed"),
                nuclear_released: self.nuclear,
                floor_added: t("energy.floor_added"),
                tools,
                edit_potential: t("energy.edit_potential"),
            },
            momentum: Momentum {
                grid: [px, py],
                sinks: [sink_px, sink_py],
                escaped: [t("escaped.mom_x") + t("vacuum_reset.mom_x"), t("escaped.mom_y") + t("vacuum_reset.mom_y")],
                held: [t("held.mom_x") + t("held.spared.mom_x"), t("held.mom_y") + t("held.spared.mom_y")],
            },
            angular: Angular { grid: turning, sinks: sink_turning, escaped: self.turning_escaped, held: self.turning_held },
        }
    }
}

/// What [`take_booked`] reads of the booking, and the staging buffer it reads it into, kept from one call to the next.
///
/// A group is read when a pass of the run can write it; each group has one writer pass (`TERMS`' `writer`):
/// - always: `booking.sinks` (P3 sinks), `booking.escaped` (P4 hydro), `booking.floors` (P8 floors), `booking.held`
///   (P4 hydro's commit), `booking.vacuum_reset_mom` (P8 floors);
/// - only in a run with P0's edits ([`Step::with_edits`](crate::step::Step::with_edits)): `booking.tools_mass` and
///   `booking.tools_energy` (P0 edits), `booking.edit_potential` (P2 gravity's edit chain, which only `with_edits` adds);
/// - never: `booking.heat` (P5), `booking.reactions` (P6) and `booking.neutrino_heating` (P7), the frame accumulators,
///   which the summary sums.
///
/// A group added to [`BOOK_GROUPS`] is read in every run unless it is an accumulator's or P0's.
pub struct BookedReader {
    /// The indices into [`BOOK_GROUPS`] that are read, in order.
    groups: Vec<usize>,
    staging: wgpu::Buffer,
}

impl BookedReader {
    /// The reader of `booking` for a run whose step has P0's edits (`edits`) or not.
    pub fn new(device: &wgpu::Device, booking: &Booking, edits: bool) -> BookedReader {
        let groups: Vec<usize> = (0..BOOK_GROUPS.len())
            .filter(|&g| {
                let (group, first) = (&BOOK_GROUPS[g], &TERMS[BOOK_GROUPS[g].terms.start]);
                !first.accumulator && (edits || !(first.writer == Pass::Edits || group.name == "booking.edit_potential"))
            })
            .collect();
        let staging = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("ledger.booked"),
            size: groups.iter().map(|&g| booking.group(g).size()).sum(),
            usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        BookedReader { groups, staging }
    }
}

/// What [`take_booked`] read: each booked term's total, and the turning about the world's centre of the booked momenta,
/// each slot's at its own place (m1_contrat.md §2.1).
#[derive(Clone, Debug, PartialEq)]
pub struct Booked {
    /// In [`TERMS`]' order.
    pub totals: [f64; N_TERMS],
    /// Of `escaped.mom_*` and `vacuum_reset.mom_*`.
    pub turning_escaped: f64,
    /// Of `held.mom_*` and `held.spared.mom_*`.
    pub turning_held: f64,
}

/// The summation rows of `domain` ([`Domain::rows`]' order) as lines: a row's first slot from the world's centre — a cell's
/// centre, a boundary face's — and the axis its slots run along, one cell apart.
fn lines(domain: Domain, world: WorldConfig) -> Vec<([f64; 2], usize)> {
    let (hx, hy) = (0.5 * f64::from(world.width), 0.5 * f64::from(world.height));
    match domain {
        Domain::Cells => (0..world.height).map(|y| ([0.5 - hx, f64::from(y) + 0.5 - hy], 0)).collect(),
        Domain::EdgeFaces => vec![([-hx, 0.5 - hy], 1), ([hx, 0.5 - hy], 1), ([0.5 - hx, -hy], 0), ([0.5 - hx, hy], 0)],
    }
}

/// Σ i · v_i over a row's f32s, in eight lanes (the headless loop takes it after every chunk), always in the same order.
fn index_moment(row: &[[u8; 4]]) -> f64 {
    let v = |b: &[u8; 4]| f64::from(f32::from_le_bytes(*b));
    let (chunks, rest) = row.as_chunks::<8>();
    let (mut lanes, mut first) = ([0f64; 8], 0.0);
    for chunk in chunks {
        for (k, lane) in lanes.iter_mut().enumerate() {
            *lane += (first + k as f64) * v(&chunk[k]);
        }
        first += 8.0;
    }
    lanes.iter().sum::<f64>() + rest.iter().enumerate().map(|(k, b)| (first + k as f64) * v(b)).sum::<f64>()
}

/// Reads every booked term's total since the booking was last cleared and clears the booking buffers that hold booked
/// terms; the frame accumulators' buffers are left to the summary, which clears them
/// ([`Step::summarise`](crate::step::Step::summarise)). Only `reader`'s groups are copied: the totals are
/// [`book_totals`](crate::state::book_totals)' of the whole booking, bit for bit (f64, term by term, row by row, slot by
/// slot), with 0 for the accumulators and for the groups no pass of the run writes. The turning of the booked momenta is
/// summed in the same walk. Blocks on the device (native and headless only, §6.3).
pub fn take_booked(device: &wgpu::Device, queue: &wgpu::Queue, booking: &Booking, reader: &BookedReader) -> Booked {
    let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("ledger.booked") });
    let mut offset = 0;
    for &g in &reader.groups {
        let buffer = booking.group(g);
        encoder.copy_buffer_to_buffer(buffer, 0, &reader.staging, offset, buffer.size());
        offset += buffer.size();
    }
    for (g, group) in BOOK_GROUPS.iter().enumerate() {
        if !TERMS[group.terms.start].accumulator {
            encoder.clear_buffer(booking.group(g), 0, None);
        }
    }
    queue.submit([encoder.finish()]);
    let (tx, rx) = std::sync::mpsc::channel();
    reader.staging.map_async(wgpu::MapMode::Read, .., move |r| {
        let _ = tx.send(r);
    });
    device.poll(wgpu::PollType::wait_indefinitely()).unwrap_or_else(|e| panic!("ledger.booked: device lost: {e}"));
    rx.recv().expect("map callback dropped").unwrap_or_else(|e| panic!("ledger.booked: map failed: {e}"));
    let mut booked = Booked { totals: [0f64; N_TERMS], turning_escaped: 0.0, turning_held: 0.0 };
    {
        let view = reader.staging.get_mapped_range(..).expect("mapped for reading");
        let (values, mut base) = (view.as_chunks::<4>().0, 0);
        for &g in &reader.groups {
            let group = &BOOK_GROUPS[g];
            let (slots, rows) = (group.domain.slots(booking.world()), group.domain.rows(booking.world()));
            let lines = lines(group.domain, booking.world());
            for t in group.terms.clone() {
                let plane = &values[base..base + slots];
                // A momentum's component `k` turns by its arm along the other axis: L = x·p_y − y·p_x.
                let (route, k) = match TERMS[t].name {
                    "escaped.mom_x" | "vacuum_reset.mom_x" => (Some(&mut booked.turning_escaped), 0),
                    "escaped.mom_y" | "vacuum_reset.mom_y" => (Some(&mut booked.turning_escaped), 1),
                    "held.mom_x" | "held.spared.mom_x" => (Some(&mut booked.turning_held), 0),
                    "held.mom_y" | "held.spared.mom_y" => (Some(&mut booked.turning_held), 1),
                    _ => (None, 0),
                };
                let mut moment = 0.0;
                for (row, (from, along)) in rows.iter().zip(&lines) {
                    let sum = plane[row.clone()].iter().map(|&b| f64::from(f32::from_le_bytes(b))).sum::<f64>();
                    booked.totals[t] += sum;
                    if route.is_some() {
                        moment += from[1 - k] * sum + if *along == 1 - k { index_moment(&plane[row.clone()]) } else { 0.0 };
                    }
                }
                if let Some(turning) = route {
                    *turning += if k == 1 { moment } else { -moment };
                }
                base += slots;
            }
        }
    }
    reader.staging.unmap();
    booked
}
