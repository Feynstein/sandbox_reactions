//! P8 on the CPU twin (m0_contrat.md §1.3.2, §2.3.3, §2.7 [M0-T19], §2.9, R13): the floors in f64, written to match
//! shaders/floors.wgsl and moved here from the inline twin of tests/gpu/floors.rs (M0-T37).
//!
//! The dispatch order is the vacuum reset and the temperature floor, then the species renormalised. A cell's fractions
//! are clamped ≥ 0 and divided by their sum, pure hydrogen when none is positive; μ, Y_e and X_n are those of the
//! renormalised fractions (the gas the step ends with). A cell below Σ_vac is reset to the floor state — Σ_floor, u = 0,
//! T = T_floor, its fractions kept — and the mass it loses is booked `vacuum_reset` (signed: Σ − Σ_floor); any other cell
//! whose ε_th = E/Σ − ½|u|² − ε_cold is below T_floor/μ is raised to it. Every energy P8 changes, the reset's E_floor − E
//! and the floor's alike, is booked `floor_added` (§2.7 [M0-T19]); the momentum a reset removes is booked nowhere.
//!
//! Σ_vac and Σ_floor are compared and written as the f32 the GPU holds (the planes are f32 there); T_floor stays f64, as
//! the GPU's EOS table reads it. A cell holding an Inf or a NaN fraction is left as read, nothing booked, for P9's
//! guard (M0-D18).
//!
//! The hold (§2.7 [M0-TG2]; M0-R11's H), P8's last act ([`Floors::hold`]): a cell with Σ ≥ σ_hold whose ε_th — as the
//! floor leaves it — is at most η_hold · ε_cold, and whose disk r ≤ r_hold (24) holds less than its gate (§0.5 [M0-T130]: P3's
//! mass test's disk form, sinks.rs [`disk`], at r_hold, read on Σ as the floors leave it; M0-D153), is held, and the next
//! step's P4 leaves it as it is (hydro.rs's held walls). The gate is m_tov_sb (sinks.rs [`m_tov_sb`]) for a cell holding
//! no iron past a trace (X_Fe < 10⁻³, §2.7 [M0-D170]) or neutron-rich (X_n ≥ 0.5, [M0-R13]), and m_ch_sb ([`m_ch_sb`],
//! §2.7 [M0-D273]) for an iron one (X_Fe ≥ 10⁻³ with X_n < 0.5) — M0-D71f's iron refusal narrowed to the mass that can
//! collapse. A held cell is released past 2η_hold · ε_cold, under ½σ_hold, or once its disk holds its gate: a white
//! dwarf's iron core is held warm, an iron core heading past m_ch_sb stays free for N_Fe and its collapse, a remnant's
//! neutron core is held degenerate, and a core heading past m_tov_sb is free for P3's sink. [M0-D280] A free cell with a held
//! face-neighbour (the mask as it stood) whose pressure scale height Π/(Σ·g_n) is at most one cell — the foot of a cliff on
//! the core, g_n P2's g into it — is tested by the release's band, as if held: a cold layer under a cell thick (iron's,
//! 0.47 cell in walk 4's iron dab) joins the core, since no reconstruction beside the wall can stand it at rest (gravity's
//! face work on the mass HLL lifted up the cliff drew P8's floor, tasks/M0-D280.md). A newly held cell's momentum is set to 0 — its kinetic energy
//! left in E, where it becomes heat — and booked `held`. ε_th and ε_cold are read in f64 of the renormalised fractions.
//! σ_hold, η_hold and r_hold are physics.json's `sigma_hold`, `eta_hold` and `r_hold` (§2.7 [M0-D71g]), read in f64 as
//! the run's physics holds them, a scene's `overrides` included — the GPU's P8 uploads the same keys in f32, with both gates.

use super::hydro::State;
use super::sheet::{self, ColdMatter};
use super::sinks::{disk, m_tov_sb};
use crate::eos::Eos;
use crate::registry::{Elements, Physics, RegistryError, N_SPECIES};

const NS: usize = N_SPECIES;
/// The neutron fraction's slot in §1.5's order (the registry's `ID_N`).
const ID_N: usize = 9;
/// Iron's slot in §1.5's order: a cell holding more than a trace, not neutron-rich, is gated by m_ch_sb (§2.7 [M0-D273]).
const ID_FE: usize = 8;
/// The trace of iron under which a cell is gated as one with none, by m_tov_sb (§2.7 [M0-D170], [M0-D273]; the stage rows'
/// SPENT): the iron Si burning mixes through the grid (2.35 × 10⁻⁹ in M0-D168's remnant) kept the hold off every remnant at X_Fe = 0.
const IRON_TRACE: f64 = 1e-3;
/// X_n from which a cell holding iron is neutron-rich, past N_Fe's gate (§2.7 [M0-R13]).
const NEUTRON_RICH: f64 = 0.5;
/// The state's species planes (§2.2: channels 4–13).
const FIRST_SPECIES: usize = 4;

/// m_ch_sb for the run's physics (§2.11 item 1: the sheet's C/O ceiling through [`Eos`]'s own Π at T_floor — calibrate's
/// `m_ch_sb`, calibration.json's 3,216.42 on the shipped physics), the iron hold's gate (§2.7 [M0-D273]), as [`m_tov_sb`]
/// is the neutron hold's. A run with the electrons' cold pressure off has no Chandrasekhar mass: infinite, no disk reaches it.
pub fn m_ch_sb(physics: &Physics, elements: &Elements) -> f64 {
    let eos = Eos::from_physics(physics).expect("the run's physics");
    let (Some(c), Some(o), true) = (elements.index_of("C"), elements.index_of("O"), eos.electron_table().is_some()) else {
        return f64::INFINITY;
    };
    let mut x = [0.0; NS];
    x[c] = 0.5;
    x[o] = 0.5;
    let comp = elements.composition(&x);
    let matter = ColdMatter { y_e: comp.y_e, x_n: 0.0, inv_mu: comp.inv_mu };
    let vac = physics.get("sigma_vac").expect("physics.json key");
    sheet::ceiling(&eos, matter, vac).map(|c| c.limit).unwrap_or_else(|e| panic!("the run's physics has the electrons' cold pressure and no C/O ceiling: {e}"))
}

/// The fractions as P8 leaves them: clamped ≥ 0 and divided by their sum, pure hydrogen when none is positive.
pub fn renormalised(x: &[f64; NS]) -> [f64; NS] {
    let clamped = x.map(|v| v.max(0.0));
    let sum: f64 = clamped.iter().sum();
    let mut out = [0.0; NS];
    if sum > 0.0 {
        for (o, v) in out.iter_mut().zip(&clamped) {
            *o = v / sum;
        }
    } else {
        out[0] = 1.0;
    }
    out
}

/// One cell after P8 and what P8 books for it.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Cell {
    pub sigma: f64,
    pub mom: [f64; 2],
    pub energy: f64,
    /// The renormalised fractions.
    pub x: [f64; NS],
    /// `vacuum_reset`: Σ before − Σ after, 0 outside a reset.
    pub mass_out: f64,
    /// `floor_added`: E after − E before.
    pub energy_added: f64,
    pub reset: bool,
    pub floored: bool,
}

/// What P8 booked, summed over cells (§2.9's `vacuum_reset` and `floor_added`).
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub struct Booked {
    pub vacuum_reset: f64,
    pub floor_added: f64,
}

impl std::ops::AddAssign for Booked {
    fn add_assign(&mut self, other: Booked) {
        self.vacuum_reset += other.vacuum_reset;
        self.floor_added += other.floor_added;
    }
}

/// P8's constants for a run (a scene's `overrides` included).
#[derive(Debug, Clone)]
pub struct Floors {
    eos: Eos,
    elements: Elements,
    sigma_vac: f64,
    sigma_floor: f64,
    /// m_tov_sb for the run's physics (§2.11 item 2, sinks.rs [`m_tov_sb`]): a cell whose disk r ≤ r_hold holds it is free.
    m_tov: f64,
    /// m_ch_sb for the run's physics ([`m_ch_sb`]): an iron cell (X_Fe ≥ 10⁻³, X_n < 0.5) whose disk holds it is free.
    m_ch: f64,
    /// σ_hold: the least Σ a held cell has (§2.7 [M0-TG2]; physics.json's `sigma_hold` since [M0-D71g]).
    sigma_hold: f64,
    /// η_hold: a cell is held at ε_th ≤ η_hold · ε_cold and released past twice that (§2.7 [M0-TG2]; `eta_hold`).
    eta_hold: f64,
    /// r_hold: the hold's gate radius (§0.5 [M0-T130], M0-D153): a cell is held only while the mass within r_hold cells of
    /// it, centre to centre, is under m_tov_sb — P3's disk form (§0.5 [M0-R6]) at a radius wide enough to take a collapsing
    /// clump's infall (r ≤ 4 froze the 20 M₀ life's clumps at birth, M0-T130); `r_hold`.
    r_hold: f64,
}

impl Floors {
    pub fn new(physics: &Physics, elements: &Elements) -> Result<Floors, RegistryError> {
        let get = |k: &str| f64::from(physics.get(k).expect("physics.json key") as f32);
        Ok(Floors {
            eos: Eos::from_physics(physics)?,
            elements: elements.clone(),
            sigma_vac: get("sigma_vac"),
            sigma_floor: get("sigma_floor"),
            m_tov: m_tov_sb(physics, elements),
            m_ch: m_ch_sb(physics, elements),
            sigma_hold: physics.get("sigma_hold").expect("physics.json key sigma_hold"),
            eta_hold: physics.get("eta_hold").expect("physics.json key eta_hold"),
            r_hold: physics.get("r_hold").expect("physics.json key r_hold"),
        })
    }

    /// P8 on one cell: `raw` are the fractions as read (not yet renormalised).
    pub fn cell(&self, sigma: f64, mom: [f64; 2], energy: f64, raw: [f64; NS]) -> Cell {
        let x = renormalised(&raw);
        let comp = self.elements.composition(&x);
        let mu = 1.0 / comp.inv_mu;
        if sigma < self.sigma_vac {
            let s = self.sigma_floor;
            let e = s * (Eos::eps_th_of_t(self.eos.t_floor(), mu) + self.eos.eps_cold(s, comp.y_e, x[ID_N]));
            return Cell {
                sigma: s,
                mom: [0.0, 0.0],
                energy: e,
                x,
                mass_out: sigma - s,
                energy_added: e - energy,
                reset: true,
                floored: false,
            };
        }
        let t = self.eos.thermal(energy, sigma, mom, comp.y_e, x[ID_N], mu);
        Cell {
            sigma,
            mom,
            energy: energy + t.floor_added,
            x,
            mass_out: 0.0,
            energy_added: t.floor_added,
            reset: false,
            floored: t.floor_added > 0.0,
        }
    }

    /// P8 over the whole world, in place; returns what it booked.
    pub fn apply(&self, st: &mut State) -> Booked {
        let n = st.cells();
        let mut booked = Booked::default();
        for i in 0..n {
            let raw: [f64; NS] = std::array::from_fn(|k| st.planes[(FIRST_SPECIES + k) * n + i]);
            if raw.iter().any(|v| !v.is_finite()) {
                continue;
            }
            let c = self.cell(st.planes[i], [st.planes[n + i], st.planes[2 * n + i]], st.planes[3 * n + i], raw);
            st.planes[i] = c.sigma;
            st.planes[n + i] = c.mom[0];
            st.planes[2 * n + i] = c.mom[1];
            st.planes[3 * n + i] = c.energy;
            for (k, v) in c.x.iter().enumerate() {
                st.planes[(FIRST_SPECIES + k) * n + i] = *v;
            }
            booked += Booked { vacuum_reset: c.mass_out, floor_added: c.energy_added };
        }
        booked
    }

    /// m_tov_sb as the hold reads it.
    pub fn m_tov(&self) -> f64 {
        self.m_tov
    }

    /// m_ch_sb as the hold reads it.
    pub fn m_ch(&self) -> f64 {
        self.m_ch
    }

    /// σ_hold as this run reads it (physics.json's `sigma_hold`, §2.7 [M0-D71g]).
    pub fn sigma_hold(&self) -> f64 {
        self.sigma_hold
    }

    /// η_hold as this run reads it (`eta_hold`).
    pub fn eta_hold(&self) -> f64 {
        self.eta_hold
    }

    /// r_hold as this run reads it (`r_hold`).
    pub fn r_hold(&self) -> f64 {
        self.r_hold
    }

    /// The mass of cell `i`'s disk r ≤ r_hold (sinks.rs [`disk`], row-major, P3's mass test's form), the hold's gate.
    pub fn disk_mass(&self, st: &State, i: usize) -> f64 {
        disk(i % st.width, i / st.width, self.r_hold, st.width, st.height).map(|c| st.planes[c]).sum()
    }

    /// Whether a cell of Σ `sigma`, momentum `mom`, energy `energy` and fractions `x`, whose disk r ≤ r_hold holds `m_disk()`,
    /// is held after P8, given whether it was held before (§2.7 [M0-TG2], [M0-R13], [M0-D273]; §0.5 [M0-T130]): the
    /// hold's test, or its release with the hysteresis. The disk gate is m_ch_sb for an iron cell (X_Fe ≥ 10⁻³ with
    /// X_n < 0.5), m_tov_sb for any other, read on held and free cells alike, so no cell flickers at it;
    /// `m_disk` is called only where the rest of the test holds or keeps the cell (so only at Σ ≥ ½σ_hold) — the answer
    /// is the same, the 1,809-cell sum spared everywhere else.
    pub fn holds(&self, sigma: f64, mom: [f64; 2], energy: f64, x: &[f64; NS], m_disk: impl FnOnce() -> f64, was_held: bool) -> bool {
        let x = renormalised(x);
        let comp = self.elements.composition(&x);
        let cold = self.eos.eps_cold(sigma, comp.y_e, x[ID_N]);
        let eps_th = energy / sigma - 0.5 * (mom[0] * mom[0] + mom[1] * mom[1]) / (sigma * sigma) - cold;
        let iron = x[ID_FE] >= IRON_TRACE && x[ID_N] < NEUTRON_RICH;
        let gate = if iron { self.m_ch } else { self.m_tov };
        let rest = if was_held {
            !(eps_th > 2.0 * self.eta_hold * cold || sigma < 0.5 * self.sigma_hold)
        } else {
            sigma >= self.sigma_hold && eps_th <= self.eta_hold * cold
        };
        rest && m_disk() < gate
    }

    /// [M0-D280] Whether a free cell of Σ `sigma`, energy `energy`, momentum `mom` and fractions `x` sits at the foot of a
    /// cliff on a held core: its pressure scale height Π/(Σ·g_n) at most one cell (Δx = 1), g_n the largest of P2's `g`
    /// into its held face-neighbours (≥ 0) — the γ = 2 polytrope through it, [M0-D279]'s ghost's, q = 1 + Σg_n/(2Π) ≥ 1.5.
    /// Π of ε_th floored at T_floor/μ, as P4 reads it.
    pub fn at_foot(&self, sigma: f64, mom: [f64; 2], energy: f64, x: &[f64; NS], gn: f64) -> bool {
        let x = renormalised(x);
        let comp = self.elements.composition(&x);
        let cold = self.eos.eps_cold(sigma, comp.y_e, x[ID_N]);
        let eps_th = energy / sigma - 0.5 * (mom[0] * mom[0] + mom[1] * mom[1]) / (sigma * sigma) - cold;
        let eps_th = eps_th.max(Eos::eps_th_of_t(self.eos.t_floor(), 1.0 / comp.inv_mu));
        gn > 0.0 && self.eos.pi(sigma, eps_th, comp.y_e, x[ID_N]) <= sigma * gn
    }

    /// The hold over the whole world, in place, after [`Floors::apply`]: `held` (one flag per cell) becomes the mask the
    /// next step's P4 reads; a newly held cell's momentum is zeroed and returned summed — the momentum booked `held`. With
    /// no gravity field: [`Floors::hold_with`]'s foot never applies (the initial state's hold, a run without P2).
    pub fn hold(&self, st: &mut State, held: &mut [bool]) -> [f64; 2] {
        self.hold_with(st, held, None)
    }

    /// [`Floors::hold`] under the step's P2 field `g` (x plane, y plane): [M0-D280] a free cell with a held face-neighbour
    /// in the mask as it stood, Σ ≥ ½σ_hold and at the foot of a cliff ([`Floors::at_foot`]), is tested as a held one (the
    /// release's band) — a cold layer under a cell thick on a held core joins it.
    pub fn hold_with(&self, st: &mut State, held: &mut [bool], g: Option<(&[f64], &[f64])>) -> [f64; 2] {
        let n = st.cells();
        assert_eq!(held.len(), n, "one held flag per cell");
        let (w, h) = (st.width, st.height);
        let before: Vec<bool> = held.to_vec();
        let mut taken = [0.0; 2];
        for (i, h_i) in held.iter_mut().enumerate() {
            let raw: [f64; NS] = std::array::from_fn(|k| st.planes[(FIRST_SPECIES + k) * n + i]);
            if raw.iter().any(|v| !v.is_finite()) {
                continue;
            }
            let mom = [st.planes[n + i], st.planes[2 * n + i]];
            // [M0-D280] g into the held face-neighbours, [x−, x+, y−, y+], the largest (0 with none, or no g).
            let gn = match g {
                Some((gx, gy)) if !before[i] => {
                    let (x, y) = (i % w, i / w);
                    [(x > 0 && before[i - 1], -gx[i]), (x + 1 < w && before[i + 1], gx[i]), (y > 0 && before[i - w], -gy[i]), (y + 1 < h && before[i + w], gy[i])]
                        .iter()
                        .filter(|(b, _)| *b)
                        .fold(0.0f64, |m, &(_, v)| m.max(v))
                }
                _ => 0.0,
            };
            let foot = gn > 0.0 && st.planes[i] >= 0.5 * self.sigma_hold && self.at_foot(st.planes[i], mom, st.planes[3 * n + i], &raw, gn);
            let now = self.holds(st.planes[i], mom, st.planes[3 * n + i], &raw, || self.disk_mass(st, i), *h_i || foot);
            if now && !*h_i {
                taken[0] += mom[0];
                taken[1] += mom[1];
                st.planes[n + i] = 0.0;
                st.planes[2 * n + i] = 0.0;
            }
            *h_i = now;
        }
        taken
    }
}
