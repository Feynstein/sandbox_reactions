//! Gas flow on the CPU twin (m0_contrat.md §1.7, §2.3.3–§2.3.5, §2.8, R13): P4's f64 reference, written before its
//! shader (M0-T34 ports it, M0-T33a's exact Riemann solution grades it).
//!
//! Finite volume, unsplit, second order — MUSCL-Hancock (SM-E13): each cell's primitives (Σ, u, v, Π, X_i) are
//! reconstructed with the monotonised-central limiter into four face states; the Hancock predictor advances those by
//! half a step with the flux differences of the cell's own faces (both axes at once: unsplit); HLLC fluxes [M0-D285] with
//! Davis speeds S_L = min(u_L − c_L, u_R − c_R), S_R = max(u_L + c_L, u_R + c_R) then join the predicted states across
//! every face. Species travel with the mass flux (side K's X_i, K the side of the contact speed s*), so ΣX_i = 1 is kept exactly: the species slopes of a
//! cell share one limiter factor (the smallest any species needs) and, summing to zero before it, still sum to zero.
//! [M0-D287] Beside a held core — a face between two free cells either of which has a held face-neighbour — a converging
//! face (u_L > u_R, the predicted states' normal velocities) takes HLL's flux instead, its species the mass flux × the
//! upwind side's X_i: cold gas resting on the core slides along it to stagnation faces where HLLC's exact contact
//! dissipates nothing, so the predictor's half kick there claims face work no mass does, step after step (G-REST's M 900
//! disk: 184 of P8's floor against 10, reports/resting_disk_face_work.md); HLL's diffusion turns that standing motion into
//! heat the ring then holds.
//!
//! The thermal bracket (§2.3.4 [M0-D155]): Σ and Π are limited apart, so a dense cell between thin gas and denser gas can
//! put on its thin side a face with the thin cell's Σ and a third of its own Π — Π/Σ, half the face's c², thousands of
//! times any cell's. HLL across that face pours energy and momentum into the thin cell while its mass flows out (M0-D155:
//! the Massive life's step 3,326, |v| 2,135 against neighbours ≤ 40, the twin and the GPU alike). A slope whose either
//! face holds Π/Σ above [`HOT_FACE`] times the largest of its three cells' takes Σ and Π flat on that axis, so its faces
//! hold the cell's own Π/Σ; the velocities and the species keep their slopes.
//!
//! The pressure is the contract's total Π = Π_th + Π_e + Π_n (§2.3.3) with the cold terms of [`Eos`]: a K pair of 0
//! means none (G-SOD's `overrides`), the energy a face state carries is Σ(ε_th + ε_cold) + ½Σ|u|², and the wave speed is
//! the bound c² = 2Π/Σ. Conventions as [`fft`](super::fft): channel-major planes in §2.2's order, row-major cells,
//! `index = y * w + x`, y down.
//!
//! Edges (§2.8): *bounce* — two ghost cells per side mirror the edge cell with the normal velocity negated; the wall
//! face's mass, energy and species fluxes are exactly 0 and its momentum flux is the pressure term alone. *leave* (M0-T35)
//! — both ghosts copy the edge cell with the normal velocity clamped outward, the boundary face's flux is HLL between the
//! edge cell's predicted face and the ghost's, and a face whose mass flux points inward is a wall instead, so inflow is
//! exactly 0; whatever crosses — mass, momentum, energy, each species' mass — is booked into [`State::escaped`] from that
//! face flux, face by face in the GPU booking's layout. [M0-D194] Bounce books its walls' pressure impulse there, the
//! box's recoil (§2.9 [M0-D194]); its mass, energy and species stay 0.
//!
//! [M0-D194] Gravity's net kick on the gas's own field — Σ Δt·Σ_src,mid·g_mid over the free cells plus Σ Δt·Σ_src,mid·
//! g_pull_mid over the held ones, the sinks' part left out, so the held core's and the sinks' pulls (booked `held`, and by
//! P3) cancel out of it: 0 in exact arithmetic, ~4 × 10⁻⁹ of its gross a step through the GPU's f32 FFT — is taken back
//! after the update from the densest free cell's momentum (the largest Σ_src, the lowest index on a tie), E as it is
//! (§1.4.2 [M0-D194]); here, in f64, it is ~10⁻¹⁷ of the gross.
//!
//! Gravity's source (§1.4.2; M0-T36), when a step is given P2's field ([`Hydro::step_with`]): the Hancock predictor kicks
//! each face state by half a step of g — its velocity by ½Δt·g, its energy by the work Σ(u + ¼Δt·g)·g·½Δt, so the kick
//! leaves its thermal energy as it was — beside the flux differences; the update adds Δt·Σ_src,mid·g_mid to the momentum
//! (§1.4.2 [M0-D183]): Σ_src,mid is [M0-D192] the midpoint of the step's own mass update, ½(Σⁿ + Σⁿ⁺¹) from the fluxes
//! (0 below Σ_vac, a held cell's own Σ, as [`grav::source`](super::grav::source) masks) — not the predictor's half-step
//! centre, which is not the midpoint of the mass HLL moves, so φ_mid there missed ΔW (the supernova life up to 9,963 a
//! step at the bounce, tasks/M0-D192.md); with it the faces' work below moves E by exactly what the moved mass moves
//! W = ½Σmφ —, and g_mid, φ_mid the field P2's solve gives on it, the sinks'
//! part of the field the step is given (that field less P2's solve on Σⁿ) added — so the masses that pull are the masses
//! pulled and the pairs' pulls cancel (M0-D181: Σ_mid·g with g from Σⁿ moved the supernova life's momentum 1.04 of
//! Σm|u|). The energy source is the work the step's mass fluxes do across φ_mid (§0.5 [M0-D64], [M0-D68], [M0-D183]): a face whose mass flux q (along +x or +y) joins
//! cell i to its neighbour j does Δt·q·(φ_i − φ_j), cell i keeping ½Δt·p_i·(φ_i − φ_j) of it — p the two cells'
//! half-step momenta on that axis — so each cell keeps the Δt·(Σu)·g its own momentum kick pays for (g by central
//! differences of φ). The rest, D = Δt·(q − ½(p_i + p_j))·(φ_i − φ_j), the work of the mass the face moved beyond the two
//! cells' own momenta (HLL's diffusion), when it is a cost (D < 0) is paid first from the pair's relative motion on the
//! axis — c = min(−D, ½·½Δu²/(1/Σ_i + 1/Σ_j)), Δu = u_i − u_j, taken by the equal and opposite impulse ±δ that lowers
//! their kinetic energy by c, each cell's energy changing by its own kinetic part — and a gain is shared by
//! w_i = Σ_i/(Σ_i + Σ_j), their half-step masses' share: a thin cell beside a dense one is not heated by the dense one's
//! flux, and a cold collapse's lifted mass is paid by its infall, not by its heat (charged to heat it lost 8× its
//! entropy, M0-D68). [M0-D286] What is left of a cost (D + c) is shared by the two cells' heat above their floors at the
//! step's start, A = Σ(ε_th − T_floor/μ) ≥ 0, w_i = A_i/(A_i + A_j) — by Σ when neither has any: by mass, the dense cold
//! cells beside a held core paid 10–40× the heat they held and P8 refilled them (reports/face_work_share.md). [M1-D19] Each A has
//! [`FLOOR_SHARE`]·Σ·T_floor/μ added: at the floor A is E's rounding alone, and it split the cost by noise. [M0-D287] On
//! a face beside a held core (as the flux's) it was shared by Σ whatever the heat; [M0-D296] by Σ still, but no cell pays more than its
//! heat A plus its own claim on the face (½Δt·p·Δφ where > 0), the overflow to the other, and what neither can pay past
//! both by Σ: by Σ alone a cold free cell wedged between two held cells, its momentum stopped by the sticky walls, paid ~0.8
//! of what its infalling neighbours' momenta were credited and took ~96 % of a life's floor while they held 2–3 × 10⁴ of
//! heat (M0-D292); by heat first the ring's claim landed on the thin corner cells, which could not pay it (G-REST's M 900
//! disk 88 against 10, as the heat share's 184, reports/resting_disk_face_work.md). Summed, the energy gained is exactly −Σ_faces Δt·q·Δφ, what the mass moved does to W at
//! the half step's φ, and the impulses cancel (M0-D64 measured φⁿ lagging the half step as a first-order remainder).
//! A ghost cell's g and φ are its edge cell's, so no work is done across the world's edge.
//!
//! The radiation force (§2.4.4; M0-T43), when a step is given the previous step's flux F ([`Hydro::step_forced`]: P5's
//! cell-centred planes, `heat::Flux::cells`): every gas cell (Σ ≥ Σ_vac) gains Δt·f of momentum, f = κΣF/c_sb from the
//! cell as the step found it (κ = κ₀(1 + X_H) plus κ_dust Z_met where T < T_dust, §2.4.2), added in the update after the
//! flux differences and gravity's source; E is left as it is, so the work comes out of the thermal energy. The predictor
//! is not kicked: F already lags a step, so the force is first order in time either way, and the one-step difference a
//! force makes is Δt·f in each cell, nothing else. The work is capped at the heat the cell holds above its floor (§0.5
//! [M0-D58]): with the updated cell's momentum p₀, its thermal energy Σ(ε_th − T_floor/μ) = A and the impulse d = Δt·f,
//! the cell gains s·d, s = min(1, s*) with s* the root of |p₀ + s d|² − |p₀|² = 2ΣA (0 when A ≤ 0) — `push_share`. Where
//! a_r T⁴ is far above the gas's heat (the radiation energy is not in E), the uncapped push took ε_th below the floor and
//! P8's refill fed it back, step after step, to NaN (M0-D58). [M0-D184] The force never moves the grid's momentum: κΣF/c_sb
//! at the cell does not telescope where κΣ jumps, and the cap trims one side of pushes that should cancel (+3.6 a step
//! at the Massive's collapse against a net of 0.04 uncapped, M0-D184), so after the update the net push N = Σ s·d is taken
//! back from each pushed cell in proportion to its own push, |s·d|·N/S with S = Σ|s·d|, E as it is — before the sticky
//! wall, which stops what is left.
//!
//! A cell below Σ_vac is read as the floor state (Σ_floor, at rest, T_floor), as P9's rates do (M0-T20); a cell and its
//! four neighbours all below Σ_vac are left as they are, so empty space is not filled by the floor.
//!
//! Held cells (§2.3.4 [M0-TG2]; P8's hold, floors.rs), when a step is given the hold's mask ([`Hydro::step_held`]): a held
//! cell takes no flux difference in its momentum, no gravity source and no radiation force, and what its momentum's flux
//! differences, Δt·Σg and its faces' impulses would have given it is returned — the momentum booked `held`, its g that of
//! all but the held cells when the step is given that field — at the half step, the same solve on Σ_src,mid with the held
//! cells emptied, the given field's sinks' part added (§1.4.2 [M0-D149], [M0-D183]): the core's own pull cancels over it in
//! exact arithmetic, and in f32 its rounding was the GPU's whole `held`, M0-D149). A face
//! between two held cells, or between a held cell and the world's edge, carries nothing. A face between a held and a free
//! cell is a reflecting wall: HLL between the free side's predicted face and its mirror (the normal velocity negated),
//! the mass, energy and species fluxes exactly 0 — never §2.8's bounce flux, Π alone, under which gravity drove a free
//! cell into the wall without bound (M0-R11) — and no gravitational work is done across it; the free cell keeps its Σg
//! kick. [M0-D279] On a held face-neighbour's axis the free cell's slopes read, in the held cell's place, its hydrostatic
//! ghost ([`Prim::wall_ghost`]): its own mirror one cell down the γ = 2 polytrope through it (Π = KΣ², the scheme's c² =
//! 2Π/Σ) in hydrostatic balance — the enthalpy 2Π/Σ raised by g_n (P2's g at the cell into the wall, ≥ 0, Δx = 1): Σ·q
//! and Π·q², q = 1 + Σg_n/(2Π), Π + Σg_n to first order — so a cold layer at rest on a held core keeps its weight on the
//! wall and stays at rest. The held cell's own state (a dense core's cold pressure) read as the next cell of a smooth
//! profile put the wall face's Π far above its weight; the cell stood moving out until HLL's −S·Σu took the excess off,
//! and its outer face moved E without the mass, its ε_th below the floor, which P8 refilled (12,343 units in 305 steps of
//! the walk's dab, M0-D274/M0-D279). The polytrope's Σ, not the linear Π + Σg_n on an adiabat, keeps a rim whose scale
//! height is far under a cell (G-REST's M 900 disk, Σg/Π ≈ 27) capped by the vacuum beside it: the linear form's thinner
//! ghost let its slope off that cap and the rim leaked up into vacuum (652 of floor against 4.05). M0-R11's mirrored stencil
//! (Π's slope 0, gravity unbalanced) is not this: the ghost carries the weight. Nothing crosses a held cell's faces either way: §2.3.4's one-way inflow (report item 2) is not
//! built — on the twin it took the M 900 SCF disk's floor_added over steps 1,000–10,000 to 392.6 against G-REST's 10
//! (2.26 without), and it moved to M0-D71f's measurement on the GPU lives (§0.5 [M0-D71], the lead at M0-D71).
//! [M0-D172] The wall is sticky: after its update a free gas cell's (Σ ≥ Σ_vac) momentum into a held face-neighbour is set
//! to 0, its kinetic energy left in E — where it becomes heat — and that momentum returned with the spared, booked `held` (a
//! cell left under Σ_vac is P8's to reset, its momentum booked nowhere, §2.7 [M0-T19]). Gas cannot
//! move into a held cell, so its infall there is spent; left standing, the wall's HLL flux held an unresolved rim up on a
//! momentum without mass flux, and gravity's face work (no work at a face no mass crosses) debited that infall's kick from
//! the rim's thinnest cells' heat, which P8's floor put back (M0-D172: 1.26 per step, 13.5 % of the held remnant's light).

use super::grav::{self, Field};
use crate::eos::Eos;
use crate::registry::{Elements, Physics, RegistryError, N_SPECIES};

/// Ghost cells per side (§2.8).
pub const GHOSTS: usize = 2;
/// Conserved components per cell: Σ, Σu, Σv, E, then Σ X_i — §2.2's order, the species as masses per area here.
pub const COMPONENTS: usize = 4 + N_SPECIES;

const NS: usize = N_SPECIES;

/// §2.8's two edge modes (module doc).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Edge {
    Bounce,
    Leave,
}

/// The world's four sides, in the order of the boundary-face slots ([`State::escaped`], the GPU's `booking.escaped`):
/// x = 0 by y, x = width − 1 by y, y = 0 by x, y = height − 1 by x — 2 (width + height) slots.
pub const SIDES: usize = 4;

/// A world's canonical planes (§2.2): `COMPONENTS` planes of `width × height` f64, channel-major, the species as mass
/// fractions and the energy per area — the order of the GPU's state, in f64 — and what has left through each side.
#[derive(Debug, Clone, PartialEq)]
pub struct State {
    pub width: usize,
    pub height: usize,
    pub planes: Vec<f64>,
    /// Booked `escaped` (§2.8, §2.9) since the state was made: [`State::totals`]' components as `COMPONENTS` planes of
    /// the boundary-face slots ([`SIDES`]' order) — what the grid lost through each face (signed; a mass never negative,
    /// inflow being 0).
    pub escaped: Vec<f64>,
}

impl State {
    /// A state from its planes, nothing escaped yet.
    pub fn new(width: usize, height: usize, planes: Vec<f64>) -> State {
        assert_eq!(planes.len(), COMPONENTS * width * height, "{COMPONENTS} planes of {width} x {height}");
        State { width, height, planes, escaped: vec![0.0; COMPONENTS * 2 * (width + height)] }
    }

    /// The boundary-face slots per escaped plane: 2 (width + height).
    pub fn faces(&self) -> usize {
        2 * (self.width + self.height)
    }

    /// The slot of face `i` on `side` (y on the x sides, x on the y sides).
    pub fn face(&self, side: usize, i: usize) -> usize {
        let (w, h) = (self.width, self.height);
        [i, h + i, 2 * h + i, 2 * h + w + i][side]
    }

    /// The escaped components through `side`'s faces.
    pub fn escaped_side(&self, side: usize) -> [f64; COMPONENTS] {
        let (n, len) = (self.faces(), if side < 2 { self.height } else { self.width });
        let first = self.face(side, 0);
        std::array::from_fn(|k| self.escaped[k * n + first..k * n + first + len].iter().sum())
    }

    /// The escaped components summed over every face.
    pub fn escaped_total(&self) -> [f64; COMPONENTS] {
        let n = self.faces();
        std::array::from_fn(|k| self.escaped[k * n..(k + 1) * n].iter().sum())
    }

    pub fn cells(&self) -> usize {
        self.width * self.height
    }

    /// Channel `c` at cell `i`.
    pub fn get(&self, c: usize, i: usize) -> f64 {
        self.planes[c * self.cells() + i]
    }

    /// The plane of channel `c`.
    pub fn plane(&self, c: usize) -> &[f64] {
        let n = self.cells();
        &self.planes[c * n..(c + 1) * n]
    }

    /// The state of the rows `y0..y1` alone (a strip cut from a taller world), nothing escaped.
    pub fn rows(&self, y0: usize, y1: usize) -> State {
        let (w, n) = (self.width, self.cells());
        let mut planes = Vec::with_capacity(COMPONENTS * w * (y1 - y0));
        for c in 0..COMPONENTS {
            planes.extend_from_slice(&self.planes[c * n + y0 * w..c * n + y1 * w]);
        }
        State::new(w, y1 - y0, planes)
    }

    /// The state with x and y exchanged: cell (x, y) becomes (y, x) and the two momenta swap — what a strip laid along y
    /// is when read along x; nothing escaped.
    pub fn transposed(&self) -> State {
        let (w, h, n) = (self.width, self.height, self.cells());
        let mut planes = vec![0.0; self.planes.len()];
        for c in 0..COMPONENTS {
            let from = match c {
                1 => 2,
                2 => 1,
                c => c,
            };
            for y in 0..h {
                for x in 0..w {
                    planes[c * n + x * h + y] = self.planes[from * n + y * w + x];
                }
            }
        }
        State::new(h, w, planes)
    }

    /// The sums of Σ, Σu, Σv, E and each species' mass over the world (the conserved quantities).
    pub fn totals(&self) -> [f64; COMPONENTS] {
        let n = self.cells();
        let mut t = [0.0; COMPONENTS];
        for i in 0..n {
            let sigma = self.get(0, i);
            t[0] += sigma;
            t[1] += self.get(1, i);
            t[2] += self.get(2, i);
            t[3] += self.get(3, i);
            for s in 0..NS {
                t[4 + s] += sigma * self.get(4 + s, i);
            }
        }
        t
    }
}

/// A cell's primitives: Σ, u, v, the total pressure Π and the mass fractions.
#[derive(Debug, Clone, Copy)]
struct Prim {
    sigma: f64,
    u: f64,
    v: f64,
    pi: f64,
    x: [f64; NS],
}

impl Prim {
    /// `self + f · slope`.
    fn offset(&self, slope: &Prim, f: f64) -> Prim {
        let mut x = self.x;
        for (xi, si) in x.iter_mut().zip(&slope.x) {
            *xi += f * si;
        }
        Prim {
            sigma: self.sigma + f * slope.sigma,
            u: self.u + f * slope.u,
            v: self.v + f * slope.v,
            pi: self.pi + f * slope.pi,
            x,
        }
    }

    /// The ghost across a wall: the same gas with its velocity along `dir` negated.
    fn mirrored(&self, dir: usize) -> Prim {
        let mut m = *self;
        if dir == 0 {
            m.u = -m.u;
        } else {
            m.v = -m.v;
        }
        m
    }

    /// [M0-D279] The hydrostatic ghost a free cell's slopes read on the axis `dir` in a held face-neighbour's place: the
    /// cell mirrored (its velocity along `dir` negated) and one cell down the γ = 2 polytrope through it in hydrostatic
    /// balance — Π = KΣ², its enthalpy 2Π/Σ raised by `gn`, P2's g at the cell into the wall (0 when it points away):
    /// Σ·q and Π·q², q = 1 + Σ·gn/(2Π) (the module doc).
    fn wall_ghost(&self, dir: usize, gn: f64) -> Prim {
        let mut m = self.mirrored(dir);
        if self.pi > 0.0 {
            let q = 1.0 + self.sigma * gn.max(0.0) / (2.0 * self.pi);
            m.sigma = self.sigma * q;
            m.pi = self.pi * q * q;
        }
        m
    }

    /// The ghost across a leave edge: the same gas with its velocity along `dir` clamped outward — toward −∞ on the low
    /// side, +∞ on the `high` one.
    fn copied(&self, dir: usize, high: bool) -> Prim {
        let mut m = *self;
        let n = if dir == 0 { &mut m.u } else { &mut m.v };
        *n = if high { n.max(0.0) } else { n.min(0.0) };
        m
    }
}

/// A face state: the conserved vector and the primitives it stands for.
#[derive(Debug, Clone, Copy)]
struct Face {
    u: [f64; COMPONENTS],
    p: Prim,
}

/// The monotonised-central slope of three neighbours: ½(r − l) limited to twice either one-sided difference, 0 at an
/// extremum.
fn mc(l: f64, c: f64, r: f64) -> f64 {
    let (a, b) = (c - l, r - c);
    if a * b <= 0.0 {
        return 0.0;
    }
    (0.5 * (a + b)).abs().min(2.0 * a.abs()).min(2.0 * b.abs()).copysign(a)
}

/// The species' slopes: the central differences, all scaled by the one factor that brings the most limited of them
/// within its MC slope (so the slopes keep summing to zero).
fn species_slopes(l: &[f64; NS], c: &[f64; NS], r: &[f64; NS]) -> [f64; NS] {
    let mut central = [0.0; NS];
    let mut theta = 1.0f64;
    for i in 0..NS {
        central[i] = 0.5 * (r[i] - l[i]);
        if central[i] != 0.0 {
            theta = theta.min(mc(l[i], c[i], r[i]) / central[i]);
        }
    }
    central.map(|d| theta * d)
}

/// The thermal bracket's bound (§2.3.4 [M0-D155], module doc): a face's Π/Σ at most this many times the largest of its
/// slope's three cells'. Measured on the Massive life's s_3326 (a 128 × 128 crop about the core, one twin step): at 1 the
/// bracket flattens 4,263 of 33,792 slopes (the limiters' ordinary overshoot), at 2 and at 4 the same 3.
pub const HOT_FACE: f64 = 2.0;

/// [M1-D19] What a face's cost, away from a held core, is shared by beside a cell's heat above its floor A: this part of
/// the heat its floor holds, Σ·T_floor/μ. In a cell at its floor A is the rounding of E less ½Σ|u|² alone, so by A two such
/// cells shared the cost by noise (f32 2.9e-3 off the twin in E on G-REF's disk, 6.0e-5 with it).
pub const FLOOR_SHARE: f64 = 0.01;

/// The slope of a cell along one axis from its two neighbours on that axis; Σ and Π flat where the thermal bracket
/// (module doc) refuses their faces.
fn slope(l: &Prim, c: &Prim, r: &Prim) -> Prim {
    let mut s = Prim {
        sigma: mc(l.sigma, c.sigma, r.sigma),
        u: mc(l.u, c.u, r.u),
        v: mc(l.v, c.v, r.v),
        pi: mc(l.pi, c.pi, r.pi),
        x: species_slopes(&l.x, &c.x, &r.x),
    };
    let hottest = (l.pi / l.sigma).max(c.pi / c.sigma).max(r.pi / r.sigma);
    // A face is hot when its Π/Σ passes HOT_FACE × the hottest cell's — or when it is not a number.
    let hot = |f: f64| {
        let (pi, bound) = (c.pi + f * s.pi, HOT_FACE * hottest * (c.sigma + f * s.sigma));
        matches!(pi.partial_cmp(&bound), None | Some(std::cmp::Ordering::Greater))
    };
    if hot(-0.5) || hot(0.5) {
        s.sigma = 0.0;
        s.pi = 0.0;
    }
    s
}

/// P4's CPU f64 twin: the constants of a run and the scheme.
#[derive(Debug, Clone)]
pub struct Hydro {
    eos: Eos,
    elements: Elements,
    sigma_vac: f64,
    sigma_floor: f64,
    cfl: f64,
    eta_g: f64,
    edge: Edge,
    /// The radiation force's constants (§2.4.2, §2.4.4).
    kappa0: f64,
    c_sb: f64,
    kappa_dust: f64,
    t_dust: f64,
}

impl Hydro {
    /// The twin of a run's constants (a scene's `overrides` included).
    pub fn new(physics: &Physics, elements: &Elements, edge: Edge) -> Result<Hydro, RegistryError> {
        let get = |k: &str| physics.get(k).expect("physics.json key");
        Ok(Hydro {
            eos: Eos::from_physics(physics)?,
            elements: elements.clone(),
            sigma_vac: get("sigma_vac"),
            sigma_floor: get("sigma_floor"),
            cfl: get("cfl"),
            eta_g: get("eta_g"),
            edge,
            kappa0: get("kappa0"),
            c_sb: get("c_sb"),
            kappa_dust: get("kappa_dust"),
            t_dust: get("t_dust"),
        })
    }

    /// The radiation force per area f = κΣF/c_sb on cell `i` of `st` under the cell-centred flux (`fx`, `fy`): κ from the
    /// cell's mass fractions and temperature (§2.4.2, as P5's); 0 below Σ_vac.
    fn radiation_force(&self, st: &State, i: usize, fx: f64, fy: f64) -> [f64; 2] {
        let sigma = st.get(0, i);
        if sigma < self.sigma_vac {
            return [0.0, 0.0];
        }
        let x: [f64; NS] = std::array::from_fn(|s| st.get(4 + s, i));
        let mut kappa = self.kappa0 * (1.0 + x[0]);
        if self.kappa_dust != 0.0 {
            let comp = self.elements.composition(&x);
            let mu = 1.0 / comp.inv_mu;
            let th = self.eos.thermal(st.get(3, i), sigma, [st.get(1, i), st.get(2, i)], comp.y_e, Self::x_n(&x), mu);
            if Eos::temperature(th.eps_th, mu) < self.t_dust {
                kappa += self.kappa_dust * comp.z_met;
            }
        }
        [kappa * sigma * fx / self.c_sb, kappa * sigma * fy / self.c_sb]
    }

    /// The share s ∈ [0, 1] of the impulse `d` the updated cell `u` can pay for (§0.5 [M0-D58]): the push's work
    /// (|p₀ + s d|² − |p₀|²)/2Σ at most the cell's thermal energy above its floor, A = Σ(ε_th − T_floor/μ); 0 when A is not
    /// positive. The root is taken in the form without cancellation on each sign of p₀·d.
    fn push_share(&self, u: &[f64; COMPONENTS], d: [f64; 2]) -> f64 {
        let d2 = d[0] * d[0] + d[1] * d[1];
        if d2 == 0.0 {
            return 1.0;
        }
        let sigma = u[0];
        let x: [f64; NS] = std::array::from_fn(|s| u[4 + s] / sigma);
        let (inv_mu, y_e) = self.thermo(&x);
        let th = self.eos.thermal(u[3], sigma, [u[1], u[2]], y_e, Self::x_n(&x), 1.0 / inv_mu);
        let raw = th.eps_th - th.floor_added / sigma;
        let a = sigma * (raw - self.eos.t_floor() * inv_mu);
        if a.is_nan() || a <= 0.0 {
            return 0.0;
        }
        let q = u[1] * d[0] + u[2] * d[1];
        let disc = (q * q + 2.0 * sigma * a * d2).sqrt();
        let root = if q >= 0.0 { 2.0 * sigma * a / (q + disc) } else { (disc - q) / d2 };
        root.min(1.0)
    }

    /// 1/μ and Y_e of mass fractions `x`.
    fn thermo(&self, x: &[f64; NS]) -> (f64, f64) {
        let comp = self.elements.composition(x);
        (comp.inv_mu, comp.y_e)
    }

    fn x_n(x: &[f64; NS]) -> f64 {
        x[NS - 1]
    }

    /// Cell `i` of `st` as primitives: the floor state below Σ_vac, else the thermal energy recovered from E and floored
    /// at T_floor/μ (§2.3.3).
    fn read(&self, st: &State, i: usize) -> Prim {
        let mut x = [0.0; NS];
        for (s, xs) in x.iter_mut().enumerate() {
            *xs = st.get(4 + s, i);
        }
        let (inv_mu, y_e) = self.thermo(&x);
        let mu = 1.0 / inv_mu;
        let sigma = st.get(0, i);
        if sigma < self.sigma_vac {
            let sigma = self.sigma_floor;
            let pi = self.eos.pi(sigma, self.eos.t_floor() / mu, y_e, Self::x_n(&x));
            return Prim { sigma, u: 0.0, v: 0.0, pi, x };
        }
        let mom = [st.get(1, i), st.get(2, i)];
        let th = self.eos.thermal(st.get(3, i), sigma, mom, y_e, Self::x_n(&x), mu);
        let pi = self.eos.pi(sigma, th.eps_th, y_e, Self::x_n(&x));
        Prim { sigma, u: mom[0] / sigma, v: mom[1] / sigma, pi, x }
    }

    /// The conserved vector of primitives: E = Σ(ε_th + ε_cold) + ½Σ|u|², ε_th = (Π − Π_e − Π_n)/Σ floored at T_floor/μ.
    fn cons(&self, p: &Prim) -> [f64; COMPONENTS] {
        let (inv_mu, y_e) = self.thermo(&p.x);
        let x_n = Self::x_n(&p.x);
        let thermal = (p.pi - self.eos.pi_e(p.sigma, y_e) - self.eos.pi_n(p.sigma, x_n)) / p.sigma;
        let eps_th = thermal.max(self.eos.t_floor() * inv_mu);
        let energy = p.sigma * (eps_th + self.eos.eps_cold(p.sigma, y_e, x_n)) + 0.5 * p.sigma * (p.u * p.u + p.v * p.v);
        let mut u = [0.0; COMPONENTS];
        u[0] = p.sigma;
        u[1] = p.sigma * p.u;
        u[2] = p.sigma * p.v;
        u[3] = energy;
        for s in 0..NS {
            u[4 + s] = p.sigma * p.x[s];
        }
        u
    }

    /// The primitives of a conserved vector; `None` when it is not a state (Σ ≤ 0, no thermal energy left, not finite).
    fn prim(&self, u: &[f64; COMPONENTS]) -> Option<Prim> {
        let sigma = u[0];
        if sigma.is_nan() || sigma <= 0.0 || u.iter().any(|v| !v.is_finite()) {
            return None;
        }
        let mut x = [0.0; NS];
        for s in 0..NS {
            x[s] = u[4 + s] / sigma;
        }
        let (inv_mu, y_e) = self.thermo(&x);
        let x_n = Self::x_n(&x);
        let raw = u[3] / sigma - 0.5 * (u[1] * u[1] + u[2] * u[2]) / (sigma * sigma) - self.eos.eps_cold(sigma, y_e, x_n);
        if raw.is_nan() || raw <= 0.0 {
            return None;
        }
        let eps_th = raw.max(self.eos.t_floor() * inv_mu);
        Some(Prim { sigma, u: u[1] / sigma, v: u[2] / sigma, pi: self.eos.pi(sigma, eps_th, y_e, x_n), x })
    }

    /// The wave-speed bound c = √(2Π/Σ) (§2.3.3).
    fn sound(p: &Prim) -> f64 {
        Eos::wave_speed_sq(p.sigma, p.pi).max(0.0).sqrt()
    }

    /// The flux through a face normal to `dir` (0: x, 1: y) of a state whose total energy per area is `energy`.
    fn flux(p: &Prim, energy: f64, dir: usize) -> [f64; COMPONENTS] {
        let (un, ut) = if dir == 0 { (p.u, p.v) } else { (p.v, p.u) };
        let mass = p.sigma * un;
        let mut f = [0.0; COMPONENTS];
        f[0] = mass;
        f[1 + dir] = mass * un + p.pi;
        f[2 - dir] = mass * ut;
        f[3] = (energy + p.pi) * un;
        for s in 0..NS {
            f[4 + s] = mass * p.x[s];
        }
        f
    }

    /// A face state from the primitives `base` advanced by the Hancock increment `delta`; the unevolved state when the
    /// advanced one is not a state.
    fn evolved(&self, base: &Prim, delta: &[f64; COMPONENTS]) -> Face {
        let u0 = self.cons(base);
        let mut u = u0;
        for k in 0..COMPONENTS {
            u[k] += delta[k];
        }
        match self.prim(&u) {
            Some(p) => Face { u, p },
            None => Face { u: u0, p: *base },
        }
    }

    /// The face flux across a face normal to `dir` between `l` and `r`: Toro's HLLC (§2.3.4 [M0-D285]; the name kept from
    /// the HLL it replaced). Davis speeds s_L, s_R; the contact speed s* = (Π_R − Π_L + m_L u_L − m_R u_R)/(m_L − m_R),
    /// m_K = Σ_K(s_K − u_K); K = L when s* ≥ 0, else R; F = F_K + s_K(U*_K − U_K), U*_K = m_K/(s_K − s*)·[1, s*, u_t,K,
    /// E_K/Σ_K + (s* − u_K)(s* + Π_K/m_K)]; the species flux F_Σ·X_K. Mass, species and energy cross together, side K's, so
    /// a composition contact at rest stays a step (reports/contact_flux.md). F_Σ has s*'s sign, so X_K is its upwind side.
    /// [M0-D287] `near` (a face beside a held core, module doc) and converging (u_L > u_R): HLL's flux, (S_R F_L − S_L F_R +
    /// S_L S_R (U_R − U_L))/(S_R − S_L), its species F_Σ·X of the upwind side.
    /// [M1-D7] m_K = 0 — side K's c is 0: a cell over 2⁵³ (f32: 2²⁴) times its thin neighbour's Π and at most a quarter of
    /// its other one's has a face Π, c − ½·2(c − n), that rounds to 0, its Σ still > 0 — leaves U*_K empty and Π_K/m_K
    /// undefined: the flux is its limit, Π_K alone ([`Hydro::wall`]).
    fn hll(l: &Face, r: &Face, dir: usize, near: bool) -> [f64; COMPONENTS] {
        let normal = |p: &Prim| if dir == 0 { p.u } else { p.v };
        let (unl, unr) = (normal(&l.p), normal(&r.p));
        let (cl, cr) = (Self::sound(&l.p), Self::sound(&r.p));
        let s_l = (unl - cl).min(unr - cr);
        let s_r = (unl + cl).max(unr + cr);
        let fl = Self::flux(&l.p, l.u[3], dir);
        let fr = Self::flux(&r.p, r.u[3], dir);
        if s_l >= 0.0 {
            return fl;
        }
        if s_r <= 0.0 {
            return fr;
        }
        if near && unl > unr {
            let mut f = [0.0; COMPONENTS];
            for c in 0..4 {
                f[c] = (s_r * fl[c] - s_l * fr[c] + s_l * s_r * (r.u[c] - l.u[c])) / (s_r - s_l);
            }
            let upwind = if f[0] > 0.0 { &l.p } else { &r.p };
            for s in 0..NS {
                f[4 + s] = f[0] * upwind.x[s];
            }
            return f;
        }
        let (ml, mr) = (l.p.sigma * (s_l - unl), r.p.sigma * (s_r - unr));
        let s_star = (r.p.pi - l.p.pi + ml * unl - mr * unr) / (ml - mr);
        let (k, fk, sk, un, mk) = if s_star >= 0.0 { (l, fl, s_l, unl, ml) } else { (r, fr, s_r, unr, mr) };
        if mk == 0.0 {
            return Self::wall(k, dir);
        }
        let fac = mk / (sk - s_star);
        let mut star = [0.0; COMPONENTS];
        star[0] = fac;
        star[1 + dir] = fac * s_star;
        star[2 - dir] = fac * if dir == 0 { k.p.v } else { k.p.u };
        star[3] = fac * (k.u[3] / k.p.sigma + (s_star - un) * (s_star + k.p.pi / mk));
        let mut f = [0.0; COMPONENTS];
        for c in 0..4 {
            f[c] = fk[c] + sk * (star[c] - k.u[c]);
        }
        for s in 0..NS {
            f[4 + s] = f[0] * k.p.x[s];
        }
        f
    }

    /// The flux through a held cell's wall (§2.3.4 [M0-TG2]): the face flux between the free cell's predicted face `face`
    /// and its mirror, the mass, energy and species fluxes set to exactly 0; `low` when the free cell is on the face's low
    /// side. Against the mirror HLLC's s* is 0, so its normal-momentum flux is HLL's Π + Σu_n² + S·Σu_n [M0-D285].
    fn held_wall(face: &Face, dir: usize, low: bool) -> [f64; COMPONENTS] {
        let mut mirror = *face;
        mirror.p = mirror.p.mirrored(dir);
        mirror.u[1 + dir] = -mirror.u[1 + dir];
        let mut f = if low { Self::hll(face, &mirror, dir, false) } else { Self::hll(&mirror, face, dir, false) };
        f[0] = 0.0;
        f[3] = 0.0;
        for fk in f.iter_mut().skip(4) {
            *fk = 0.0;
        }
        f
    }

    /// The flux through a wall (§2.8, bounce): mass, energy and species exactly 0, the normal momentum the pressure
    /// alone.
    fn wall(face: &Face, dir: usize) -> [f64; COMPONENTS] {
        let mut f = [0.0; COMPONENTS];
        f[1 + dir] = face.p.pi;
        f
    }

    /// The flux through the boundary face on `side` ([`SIDES`]' order) of an edge cell whose own predicted face there is
    /// `own` (§2.8). Bounce: the wall. Leave: the face flux between `own` and the facing predicted face of the ghost
    /// beyond it (`ghost` computes its four), clamped to outflow — a face whose mass flux points into the world is a wall,
    /// so inflow is exactly 0 and nothing else enters with it.
    fn boundary(&self, side: usize, own: &Face, ghost: impl FnOnce() -> [Face; 4]) -> [f64; COMPONENTS] {
        let (dir, high) = (side / 2, side % 2 == 1);
        if self.edge == Edge::Bounce {
            return Self::wall(own, dir);
        }
        let g = ghost();
        let f = if high { Self::hll(own, &g[side - 1], dir, false) } else { Self::hll(&g[side + 1], own, dir, false) };
        let inflow = if high { f[0] < 0.0 } else { f[0] > 0.0 };
        if inflow {
            Self::wall(own, dir)
        } else {
            f
        }
    }

    /// The four predicted face states, [x−, x+, y−, y+], of the cell at index `gi` of the ghosted `grid` (rows of `pw`),
    /// and the cell centre's (Σ, Σu, Σv) half a step on: the cell's limited slopes on both axes, then the Hancock half
    /// step with both axes' flux differences and, under the cell's gravity `g`, each face's half kick (module doc).
    /// `walls` marks the free cell's held face-neighbours, [x−, x+, y−, y+]: their slopes read the cell's hydrostatic
    /// ghost there ([M0-D279], [`Prim::wall_ghost`]).
    fn predicted(&self, grid: &[Prim], pw: usize, gi: usize, half: f64, g: Option<[f64; 2]>, walls: [bool; 4]) -> ([Face; 4], [f64; 3]) {
        let c = &grid[gi];
        let [gx, gy] = g.unwrap_or([0.0, 0.0]);
        let side = |k: usize, at: usize, gn: f64| if walls[k] { c.wall_ghost(k / 2, gn) } else { grid[at] };
        let sx = slope(&side(0, gi - 1, -gx), c, &side(1, gi + 1, gx));
        let sy = slope(&side(2, gi - pw, -gy), c, &side(3, gi + pw, gy));
        let w_faces = [c.offset(&sx, -0.5), c.offset(&sx, 0.5), c.offset(&sy, -0.5), c.offset(&sy, 0.5)];
        let u_faces = w_faces.map(|p| self.cons(&p));
        let fx = |k: usize| Self::flux(&w_faces[k], u_faces[k][3], 0);
        let fy = |k: usize| Self::flux(&w_faces[k], u_faces[k][3], 1);
        let (fxl, fxr, fyl, fyr) = (fx(0), fx(1), fy(2), fy(3));
        let mut delta = [0.0; COMPONENTS];
        for k in 0..COMPONENTS {
            delta[k] = half * ((fxl[k] - fxr[k]) + (fyl[k] - fyr[k]));
        }
        let mut mid = [c.sigma + delta[0], c.sigma * c.u + delta[1], c.sigma * c.v + delta[2]];
        let Some([gx, gy]) = g else {
            return (w_faces.map(|p| self.evolved(&p, &delta)), mid);
        };
        mid[1] += half * c.sigma * gx;
        mid[2] += half * c.sigma * gy;
        let kicked = |p: &Prim| {
            let mut d = delta;
            d[1] += half * p.sigma * gx;
            d[2] += half * p.sigma * gy;
            d[3] += half * p.sigma * ((p.u + 0.5 * half * gx) * gx + (p.v + 0.5 * half * gy) * gy);
            self.evolved(p, &d)
        };
        (w_faces.map(|p| kicked(&p)), mid)
    }

    /// Δt = min(C · min_cells [(|u| + c)/Δx + (|v| + c)/Δy]⁻¹, η_g · min_cells √(Δx/|g|)) (§2.3.5); Δx = Δy = 1. `gravity`
    /// is g's two planes when the step runs gravity, else the second term is infinite.
    pub fn dt(&self, st: &State, gravity: Option<(&[f64], &[f64])>) -> f64 {
        let mut rate = 0.0f64;
        let mut g_max = 0.0f64;
        for i in 0..st.cells() {
            let p = self.read(st, i);
            let c = Self::sound(&p);
            rate = rate.max((p.u.abs() + c) + (p.v.abs() + c));
            if let Some((gx, gy)) = gravity {
                g_max = g_max.max(gx[i].hypot(gy[i]));
            }
        }
        let mut dt = self.cfl / rate;
        if g_max > 0.0 {
            dt = dt.min(self.eta_g / g_max.sqrt());
        }
        dt
    }

    /// One step of length `dt`, in place, without gravity.
    pub fn step(&self, st: &mut State, dt: f64) {
        self.step_with(st, dt, None);
    }

    /// One step of length `dt`, in place, with gravity's source when `gravity` holds P2's field (φ and g over the world)
    /// — module doc.
    pub fn step_with(&self, st: &mut State, dt: f64, gravity: Option<&Field>) {
        self.step_forced(st, dt, gravity, None);
    }

    /// As [`Hydro::step_with`], with the radiation force when `radiation` holds the previous step's F (its x plane, then
    /// its y plane, cell-centred, over the world) — module doc.
    pub fn step_forced(&self, st: &mut State, dt: f64, gravity: Option<&Field>, radiation: Option<(&[f64], &[f64])>) {
        self.step_held(st, dt, gravity, None, radiation, &[]);
    }

    /// As [`Hydro::step_forced`], the cells `held` flags left as they are behind reflecting walls (module doc; `held` one
    /// flag per cell, or empty: none held). Returns the momentum the held cells were spared and the free cells' infall the
    /// sticky walls stopped ([M0-D172]), (x, y) — booked `held`. A held
    /// cell's Σg·Δt reads `pull`, the field of everything but the held cells, when given, else `gravity`'s (module doc).
    pub fn step_held(
        &self,
        st: &mut State,
        dt: f64,
        gravity: Option<&Field>,
        pull: Option<&Field>,
        radiation: Option<(&[f64], &[f64])>,
        held: &[bool],
    ) -> [f64; 2] {
        let (w, h) = (st.width, st.height);
        let n = st.cells();
        assert!(held.is_empty() || held.len() == n, "one held flag per cell, or none");
        let is_held = |i: usize| !held.is_empty() && held[i];
        let (pw, ph) = (w + 2 * GHOSTS, h + 2 * GHOSTS);
        let at = |x: usize, y: usize| (y + GHOSTS) * pw + x + GHOSTS;

        // The cells and their ghosts (§2.8): the real cells, then the columns' ghosts, then the rows'.
        let blank = Prim { sigma: 1.0, u: 0.0, v: 0.0, pi: 1.0, x: [0.0; NS] };
        let mut grid = vec![blank; pw * ph];
        for y in 0..h {
            for x in 0..w {
                grid[at(x, y)] = self.read(st, y * w + x);
            }
        }
        match self.edge {
            Edge::Bounce => {
                for y in 0..h {
                    for k in 1..=GHOSTS {
                        grid[(y + GHOSTS) * pw + GHOSTS - k] = grid[at(k - 1, y)].mirrored(0);
                        grid[(y + GHOSTS) * pw + GHOSTS + w - 1 + k] = grid[at(w - k, y)].mirrored(0);
                    }
                }
                for px in 0..pw {
                    for k in 1..=GHOSTS {
                        grid[(GHOSTS - k) * pw + px] = grid[(GHOSTS + k - 1) * pw + px].mirrored(1);
                        grid[(GHOSTS + h - 1 + k) * pw + px] = grid[(GHOSTS + h - k) * pw + px].mirrored(1);
                    }
                }
            }
            Edge::Leave => {
                for y in 0..h {
                    for k in 1..=GHOSTS {
                        grid[(y + GHOSTS) * pw + GHOSTS - k] = grid[at(0, y)].copied(0, false);
                        grid[(y + GHOSTS) * pw + GHOSTS + w - 1 + k] = grid[at(w - 1, y)].copied(0, true);
                    }
                }
                for px in 0..pw {
                    for k in 1..=GHOSTS {
                        grid[(GHOSTS - k) * pw + px] = grid[GHOSTS * pw + px].copied(1, false);
                        grid[(GHOSTS + h - 1 + k) * pw + px] = grid[(GHOSTS + h - 1) * pw + px].copied(1, true);
                    }
                }
            }
        }

        // g on the ghosted grid: a ghost takes its edge cell's.
        let accel = |gi: usize| {
            gravity.map(|f| {
                let x = (gi % pw).clamp(GHOSTS, GHOSTS + w - 1) - GHOSTS;
                let y = (gi / pw).clamp(GHOSTS, GHOSTS + h - 1) - GHOSTS;
                [f.gx[y * w + x], f.gy[y * w + x]]
            })
        };

        // The reconstruction and the Hancock predictor: every cell's four face states, [x−, x+, y−, y+], and its centre
        // half a step on.
        let half = 0.5 * dt;
        let mut faces: Vec<[Face; 4]> = Vec::with_capacity(n);
        let mut mids: Vec<[f64; 3]> = Vec::with_capacity(n);
        for y in 0..h {
            for x in 0..w {
                // [M0-D279] A free cell's held face-neighbours, [x−, x+, y−, y+]: its slopes read its hydrostatic ghost there.
                let i = y * w + x;
                let walls = if is_held(i) {
                    [false; 4]
                } else {
                    [x > 0 && is_held(i - 1), x + 1 < w && is_held(i + 1), y > 0 && is_held(i - w), y + 1 < h && is_held(i + w)]
                };
                let (f, mid) = self.predicted(&grid, pw, at(x, y), half, accel(at(x, y)), walls);
                faces.push(f);
                mids.push(mid);
            }
        }

        // A cell with no gas around it stays empty.
        let vacuum = |x: usize, y: usize| st.get(0, y * w + x) < self.sigma_vac;
        let empty = |x: usize, y: usize| {
            vacuum(x, y)
                && (x == 0 || vacuum(x - 1, y))
                && (x + 1 == w || vacuum(x + 1, y))
                && (y == 0 || vacuum(x, y - 1))
                && (y + 1 == h || vacuum(x, y + 1))
        };

        // The fluxes: face i of a row lies between cells i − 1 and i; row j of the y fluxes between rows j − 1 and j. A
        // boundary face takes its edge cell's own face and, leaving, the ghost's beyond it (`at` ± a step).
        let boundary = |side: usize, own: &Face, cell: usize| {
            let ghost = match side {
                0 => cell - 1,
                1 => cell + 1,
                2 => cell - pw,
                _ => cell + pw,
            };
            self.boundary(side, own, || self.predicted(&grid, pw, ghost, half, accel(ghost), [false; 4]).0)
        };
        // [M0-D287] A free cell with a held face-neighbour: a face either of whose cells is one is beside the held core
        // (module doc) — HLL when it converges, a cost's rest shared by Σ.
        let beside: Vec<bool> = (0..n)
            .map(|i| {
                let (x, y) = (i % w, i / w);
                !is_held(i)
                    && ((x > 0 && is_held(i - 1)) || (x + 1 < w && is_held(i + 1)) || (y > 0 && is_held(i - w)) || (y + 1 < h && is_held(i + w)))
            })
            .collect();
        let mut fx = vec![[0.0; COMPONENTS]; (w + 1) * h];
        for y in 0..h {
            for i in 0..=w {
                fx[y * (w + 1) + i] = if i == 0 {
                    boundary(0, &faces[y * w][0], at(0, y))
                } else if i == w {
                    boundary(1, &faces[y * w + w - 1][1], at(w - 1, y))
                } else {
                    Self::hll(&faces[y * w + i - 1][1], &faces[y * w + i][0], 0, beside[y * w + i - 1] || beside[y * w + i])
                };
            }
        }
        let mut fy = vec![[0.0; COMPONENTS]; w * (h + 1)];
        for j in 0..=h {
            for x in 0..w {
                fy[j * w + x] = if j == 0 {
                    boundary(2, &faces[x][2], at(x, 0))
                } else if j == h {
                    boundary(3, &faces[(h - 1) * w + x][3], at(x, h - 1))
                } else {
                    Self::hll(&faces[(j - 1) * w + x][3], &faces[j * w + x][2], 1, beside[(j - 1) * w + x] || beside[j * w + x])
                };
            }
        }

        // Held cells' faces (§2.3.4 [M0-TG2]): nothing between two held cells or at a held cell's edge, a wall between a
        // held and a free cell. `still` marks them, the faces with a held side: no gravitational work is done across them.
        let mut still_x = vec![false; (w + 1) * h];
        let mut still_y = vec![false; w * (h + 1)];
        if !held.is_empty() {
            // One face between `a` (low side) and `b` (high side), each `None` past the edge: the wall takes the free side's
            // predicted face on it.
            let face = |f: &mut [f64; COMPONENTS], a: Option<usize>, b: Option<usize>, dir: usize| -> bool {
                let (ha, hb) = (a.is_some_and(is_held), b.is_some_and(is_held));
                if !ha && !hb {
                    return false;
                }
                *f = match (a, b) {
                    (Some(a), Some(b)) if ha != hb => {
                        if ha {
                            Self::held_wall(&faces[b][2 * dir], dir, false)
                        } else {
                            Self::held_wall(&faces[a][2 * dir + 1], dir, true)
                        }
                    }
                    _ => [0.0; COMPONENTS],
                };
                true
            };
            for y in 0..h {
                for i in 0..=w {
                    let k = y * (w + 1) + i;
                    still_x[k] = face(&mut fx[k], (i > 0).then(|| y * w + i - 1), (i < w).then(|| y * w + i), 0);
                }
            }
            for j in 0..=h {
                for x in 0..w {
                    let k = j * w + x;
                    still_y[k] = face(&mut fy[k], (j > 0).then(|| (j - 1) * w + x), (j < h).then(|| j * w + x), 1);
                }
            }
        }
        // The half step's field (§1.4.2 [M0-D183], [M0-D192]): Σ_src at the half step — the midpoint of the step's own mass
        // update, ½(Σⁿ + Σⁿ⁺¹) from the fluxes above (a cell below Σ_vac starting from the floor state's Σ, as the update
        // does), a held cell's own Σ, 0 in a cell left empty and below Σ_vac —, its φ_mid and g_mid, and with held cells the
        // same with them emptied — each with the sinks' part of the field the step was given.
        let mid_field = gravity.map(|given| {
            let src: Vec<f64> = (0..n)
                .map(|i| {
                    let (x, y) = (i % w, i / w);
                    let s = if is_held(i) {
                        st.get(0, i)
                    } else if empty(x, y) {
                        0.0
                    } else {
                        let start = if vacuum(x, y) { self.cons(&grid[at(x, y)])[0] } else { st.get(0, i) };
                        let div = (fx[y * (w + 1) + x + 1][0] - fx[y * (w + 1) + x][0]) + (fy[(y + 1) * w + x][0] - fy[y * w + x][0]);
                        0.5 * (st.get(0, i) + (start - dt * div))
                    };
                    if s >= self.sigma_vac { s } else { 0.0 }
                })
                .collect();
            let mut solver = grav::Gravity::new(grav::G);
            // Each solve returns the field the step reads and [M0-D194] the gas's own, without the sinks' part.
            let mut solve = |source: &[f64], given: &Field, base: &[f64]| {
                let own = solver.field(source, self.sigma_vac, w, h).expect("the step's world pads within the FFT");
                let at_n = solver.field(base, self.sigma_vac, w, h).expect("the step's world pads within the FFT");
                let plus = |a: &[f64], g: &[f64], b: &[f64]| (0..n).map(|i| a[i] + (g[i] - b[i])).collect::<Vec<f64>>();
                let total =
                    Field { phi: plus(&own.phi, &given.phi, &at_n.phi), gx: plus(&own.gx, &given.gx, &at_n.gx), gy: plus(&own.gy, &given.gy, &at_n.gy) };
                (total, own)
            };
            let (field, gas) = solve(&src, given, st.plane(0));
            let (pull, gas_pull) = pull
                .filter(|_| !held.is_empty())
                .map(|p| {
                    let free = |v: &[f64]| (0..n).map(|i| if is_held(i) { 0.0 } else { v[i] }).collect::<Vec<f64>>();
                    solve(&free(&src), p, &free(st.plane(0)))
                })
                .unzip();
            (src, field, pull, gas, gas_pull)
        });
        let mut spared = [0.0f64; 2];
        // The radiation force's push each cell took (§2.4.4 [M0-D184]), its net taken back after the update.
        let mut push = vec![[0.0f64; 2]; n];
        // [M0-D194] Gravity's net kick on the gas's own field and the densest free cell (Σ_src, index), the net taken back there.
        let mut kick_net = [0.0f64; 2];
        let mut densest: Option<(f64, usize)> = None;

        // The update, in place; a cell with no gas around it stays empty.
        // [M0-D286] Each cell's heat above its floor at the step's start, A = Σ(ε_th − T_floor/μ) ≥ 0: what a face's cost
        // left after the relative motion is shared by (`face_work`).
        // [M1-D19] Beside it, `FLOOR_SHARE` of the heat the floor itself holds.
        let heat: Vec<[f64; 2]> = (0..n)
            .map(|i| {
                let sigma = st.get(0, i);
                if sigma < self.sigma_vac {
                    return [0.0; 2];
                }
                let x: [f64; NS] = std::array::from_fn(|s| st.get(4 + s, i));
                let (inv_mu, y_e) = self.thermo(&x);
                let th = self.eos.thermal(st.get(3, i), sigma, [st.get(1, i), st.get(2, i)], y_e, Self::x_n(&x), 1.0 / inv_mu);
                let floor = self.eos.t_floor() * inv_mu;
                [(sigma * (th.eps_th - th.floor_added / sigma - floor)).max(0.0), FLOOR_SHARE * sigma * floor]
            })
            .collect();
        let mut next = st.clone();
        for y in 0..h {
            for x in 0..w {
                if empty(x, y) {
                    continue;
                }
                let i = y * w + x;
                // The stored vector where there is gas (bit for bit what the planes hold), the floor state's below Σ_vac.
                let mut u = if vacuum(x, y) {
                    self.cons(&grid[at(x, y)])
                } else {
                    let mut u = [0.0; COMPONENTS];
                    for (k, uk) in u.iter_mut().enumerate().take(4) {
                        *uk = st.get(k, i);
                    }
                    for s in 0..NS {
                        u[4 + s] = u[0] * st.get(4 + s, i);
                    }
                    u
                };
                let held_here = is_held(i);
                // A held cell takes no radiation force (§2.3.4 [M0-TG2]).
                let radiation = radiation.filter(|_| !held_here);
                for k in 0..COMPONENTS {
                    let d = dt * ((fx[y * (w + 1) + x + 1][k] - fx[y * (w + 1) + x][k]) + (fy[(y + 1) * w + x][k] - fy[y * w + x][k]));
                    if held_here && (k == 1 || k == 2) {
                        spared[k - 1] -= d;
                    } else {
                        u[k] -= d;
                    }
                }
                // Gravity's source at the half step, Σ_src,mid·g_mid (§1.4.2 [M0-D183], [M0-D192]), its energy the faces'
                // work across φ_mid and the pairs' impulses (module doc): each face as its low cell and its high cell both
                // read it. A face on the world's edge does none (its φ difference is 0). A held cell's kick and impulses are
                // booked, not taken; no work crosses a still face (§1.4.2 [M0-TG2]).
                if let Some((src, f, pull, gas, gas_pull)) = &mid_field {
                    let m = mids[i];
                    let mut kick = [dt * src[i] * f.gx[i], dt * src[i] * f.gy[i]];
                    // [M0-D194] The net kick on the gas's own field — a free cell's g_mid, a held cell's g_pull_mid (its spared
                    // kick) —, so the held core's and the sinks' pulls, booked elsewhere, cancel out of it; and the densest free
                    // cell (the lowest index on a tie).
                    let own = if held_here { gas_pull.as_ref().unwrap_or(gas) } else { gas };
                    kick_net = [kick_net[0] + dt * src[i] * own.gx[i], kick_net[1] + dt * src[i] * own.gy[i]];
                    if !held_here && src[i] > 0.0 && densest.is_none_or(|(s, _)| src[i] > s) {
                        densest = Some((src[i], i));
                    }
                    let p = f.phi[i];
                    let next = |nx: usize, ny: usize| (f.phi[ny * w + nx], mids[ny * w + nx]);
                    let (pr, mr) = if x + 1 < w { next(x + 1, y) } else { (p, m) };
                    let (pl, ml) = if x > 0 { next(x - 1, y) } else { (p, m) };
                    let (pd, md) = if y + 1 < h { next(x, y + 1) } else { (p, m) };
                    let (pu, mu) = if y > 0 { next(x, y - 1) } else { (p, m) };
                    let work = |still: bool, q: f64, sl: f64, sh: f64, ql: f64, qh: f64, d: f64, lo: usize, hi: usize| {
                        if still {
                            [0.0; 3]
                        } else {
                            // Beside the core a cell's cap is its heat alone [M0-D296].
                            let near = beside[lo] || beside[hi];
                            let share = |i: usize| if near { heat[i][0] } else { heat[i][0] + heat[i][1] };
                            face_work(q, sl, sh, ql, qh, d, dt, share(lo), share(hi), near)
                        }
                    };
                    let (kr, kl, kd, ku) = (y * (w + 1) + x + 1, y * (w + 1) + x, (y + 1) * w + x, y * w + x);
                    // A face on the world's edge does no work (its φ difference is 0): the cell stands in for its ghost.
                    let (ir, il) = (if x + 1 < w { i + 1 } else { i }, if x > 0 { i - 1 } else { i });
                    let (id, iu) = (if y + 1 < h { i + w } else { i }, if y > 0 { i - w } else { i });
                    let r = work(still_x[kr], fx[kr][0], m[0], mr[0], m[1], mr[1], p - pr, i, ir);
                    let l = work(still_x[kl], fx[kl][0], ml[0], m[0], ml[1], m[1], pl - p, il, i);
                    let dn = work(still_y[kd], fy[kd][0], m[0], md[0], m[2], md[2], p - pd, i, id);
                    let up = work(still_y[ku], fy[ku][0], mu[0], m[0], mu[2], m[2], pu - p, iu, i);
                    kick[0] += r[0] - l[0];
                    kick[1] += dn[0] - up[0];
                    if held_here {
                        // The core's own pull cancels over it: Σg·Δt from the field of all but the held cells (§1.4.2
                        // [M0-D149]); a held cell's faces are all still, so its kick is that alone.
                        if let Some(p) = pull {
                            kick = [dt * src[i] * p.gx[i], dt * src[i] * p.gy[i]];
                        }
                        spared[0] += kick[0];
                        spared[1] += kick[1];
                    } else {
                        u[1] += kick[0];
                        u[2] += kick[1];
                    }
                    u[3] += r[1] + l[2] + dn[1] + up[2];
                }
                // The radiation force from the previous step's flux (§2.4.4): momentum only, E as it is.
                if let Some((fx, fy)) = radiation {
                    let [ax, ay] = self.radiation_force(st, i, fx[i], fy[i]);
                    let d = [dt * ax, dt * ay];
                    let s = self.push_share(&u, d);
                    push[i] = [s * d[0], s * d[1]];
                    u[1] += push[i][0];
                    u[2] += push[i][1];
                }
                // Escaped (§2.8): each boundary face of a cell this step moved, its flux as the cell took it — the grid
                // loses dt·f through a high face, −dt·f through a low one; [M0-D194] in bounce, the wall's pressure impulse
                // alone (its mass, energy and species fluxes 0), the box's recoil.
                {
                    let crossing = [
                        (x == 0, -1.0, &fx[y * (w + 1)], st.face(0, y)),
                        (x + 1 == w, 1.0, &fx[y * (w + 1) + w], st.face(1, y)),
                        (y == 0, -1.0, &fy[x], st.face(2, x)),
                        (y + 1 == h, 1.0, &fy[h * w + x], st.face(3, x)),
                    ];
                    let faces = st.faces();
                    // [M0-D182] The crossing mass's potential energy leaves with it (W rises by δm·|φ|): booked into
                    // `escaped` energy at the edge cell's φ_mid, the face work's; none without gravity.
                    let phi_edge = mid_field.as_ref().map_or(0.0, |(_, f, ..)| f.phi[i]);
                    for (edge, sign, f, slot) in crossing {
                        if edge {
                            for (k, fk) in f.iter().enumerate() {
                                next.escaped[k * faces + slot] += sign * dt * fk;
                            }
                            next.escaped[3 * faces + slot] += sign * dt * f[0] * phi_edge;
                        }
                    }
                }
                next.planes[i] = u[0];
                next.planes[n + i] = u[1];
                next.planes[2 * n + i] = u[2];
                next.planes[3 * n + i] = u[3];
                for s in 0..NS {
                    next.planes[(4 + s) * n + i] = u[4 + s] / u[0];
                }
            }
        }
        // [M0-D184] The force's net push N over the grid taken back from each pushed cell in proportion to its push,
        // |s·d|·N/S with S = Σ|s·d| (module doc), E as it is.
        let norm = |p: &[f64; 2]| (p[0] * p[0] + p[1] * p[1]).sqrt();
        let net = push.iter().fold([0.0, 0.0, 0.0], |a, p| [a[0] + p[0], a[1] + p[1], a[2] + norm(p)]);
        if net[2] > 0.0 {
            for (i, p) in push.iter().enumerate() {
                let m = norm(p);
                next.planes[n + i] -= m * net[0] / net[2];
                next.planes[2 * n + i] -= m * net[1] / net[2];
            }
        }
        // [M0-D194] Gravity's net kick taken back from the densest free cell (module doc), E as it is.
        if let Some((_, i)) = densest {
            next.planes[n + i] -= kick_net[0];
            next.planes[2 * n + i] -= kick_net[1];
        }
        // [M0-D172] The sticky wall (module doc): a free gas cell's momentum into a held face-neighbour stops, E as it is,
        // and is booked `held`; a cell left under Σ_vac is P8's to reset, its momentum booked nowhere.
        if !held.is_empty() {
            for i in 0..n {
                if is_held(i) || next.planes[i] < self.sigma_vac {
                    continue;
                }
                let (x, y) = (i % w, i / w);
                let (ux, uy) = (next.planes[n + i], next.planes[2 * n + i]);
                let into = [
                    (x > 0 && is_held(i - 1) && ux < 0.0) || (x + 1 < w && is_held(i + 1) && ux > 0.0),
                    (y > 0 && is_held(i - w) && uy < 0.0) || (y + 1 < h && is_held(i + w) && uy > 0.0),
                ];
                for (k, stop) in into.into_iter().enumerate() {
                    if stop {
                        spared[k] += next.planes[(1 + k) * n + i];
                        next.planes[(1 + k) * n + i] = 0.0;
                    }
                }
            }
        }
        *st = next;
        spared
    }

    /// Steps `st` to sim time `t_end` from `t`, each Δt per §2.3.5 and the last cut to land on `t_end`; returns the
    /// number of steps; panics when Δt collapses (a state no longer finite, or waves without bound).
    pub fn advance(&self, st: &mut State, t: f64, t_end: f64) -> usize {
        let (mut t, mut steps) = (t, 0);
        while t < t_end {
            let dt = self.dt(st, None).min(t_end - t);
            // A broken scheme drives the wave speeds up and Δt down without end: refuse rather than spin.
            assert!(dt.is_finite() && dt > 1e-9, "Δt collapsed to {dt} at t = {t} after {steps} steps");
            self.step(st, dt);
            t += dt;
            steps += 1;
        }
        steps
    }
}

/// Gravity's source at one face over the step (module doc), for the face's low cell (−x or −y) and its high cell alike:
/// `q` the face's mass flux along +x or +y, `sl`, `sh` the two cells' half-step Σ, `pl`, `ph` their half-step momenta on
/// that axis, `d` = φ_low − φ_high. Returns [the impulse δ to the low cell (the high cell takes −δ), the low cell's energy,
/// the high cell's]. The impulse is the smaller root of ½(1/Σ_l + 1/Σ_h)δ² + Δu·δ + c = 0, in the form without
/// cancellation. `al`, `ah` the two cells' heat above their floors at the step's start: a cost's rest is shared by them,
/// by Σ when both are 0 (§0.5 [M0-D286]); a gain by Σ. [M0-D296] On a face `near` a held core a cost's rest is shared by
/// Σ with each cell paying at most its heat plus its own claim ½Δt·p·d > 0 on the face, the overflow to the other, and
/// what neither can pay by Σ (§0.5 [M0-D296]).
#[allow(clippy::too_many_arguments)]
fn face_work(q: f64, sl: f64, sh: f64, pl: f64, ph: f64, d: f64, dt: f64, al: f64, ah: f64, near: bool) -> [f64; 3] {
    let (a, b) = (sl.max(0.0), sh.max(0.0));
    let w = if a + b > 0.0 { a / (a + b) } else { 0.5 };
    let extra = dt * (q - 0.5 * (pl + ph)) * d;
    let (mut c, mut kick, mut el, mut eh) = (0.0, 0.0, 0.0, 0.0);
    if extra < 0.0 && a > 0.0 && b > 0.0 {
        let (ul, uh) = (pl / a, ph / b);
        let du = ul - uh;
        let inv = 1.0 / a + 1.0 / b;
        c = (-extra).min(0.25 * du * du / inv);
        if c > 0.0 {
            let disc = (du * du - 2.0 * inv * c).max(0.0).sqrt();
            kick = -2.0 * c / (du + du.signum() * disc);
            el = ul * kick + 0.5 * kick * kick / a;
            eh = -uh * kick + 0.5 * kick * kick / b;
        }
    }
    let rest = extra + c;
    let (own_l, own_h) = (0.5 * dt * pl * d, 0.5 * dt * ph * d);
    let [rl, rh] = if rest < 0.0 && near {
        // [M0-D296] Beside a held core: by Σ, each cell at most its heat and what its own momentum claimed on this face,
        // the overflow to the other; what neither can pay, past both, by Σ (§0.5 [M0-D296]).
        let (cost, kl, kh) = (-rest, al + own_l.max(0.0), ah + own_h.max(0.0));
        let pay = if cost <= kl + kh { (w * cost).min(kl).max(cost - kh) } else { kl + w * (cost - kl - kh) };
        [-pay, pay - cost]
    } else {
        let w = if rest < 0.0 && al + ah > 0.0 { al / (al + ah) } else { w };
        [w * rest, (1.0 - w) * rest]
    };
    [kick, own_l + rl + el, own_h + rh + eh]
}

#[cfg(test)]
mod tests {
    use super::{face_work, Face, Hydro, Prim, COMPONENTS, NS};

    // A face whose mass flux lifts mass from the low cell (dense, deeper) into the high cell: q > 0, d = φ_low − φ_high
    // < 0, both at rest, so D = Δt·q·d is a cost no relative motion pays (§0.5 [M0-D286]).
    const LIFT: (f64, f64, f64, f64, f64, f64, f64) = (2.0, 500.0, 1.0, 0.0, 0.0, -3.0, 0.01);

    #[test]
    fn a_cost_beside_a_cold_cell_is_paid_by_its_hot_neighbour() {
        let (q, sl, sh, pl, ph, d, dt) = LIFT;
        let [kick, el, eh] = face_work(q, sl, sh, pl, ph, d, dt, 0.0, 40.0, false);
        assert_eq!(kick, 0.0);
        assert_eq!(el, 0.0, "the cold dense cell (no heat above its floor) paid {el}");
        assert!((eh - dt * q * d).abs() <= 1e-15, "the hot cell paid {eh}, the cost is {}", dt * q * d);
    }

    #[test]
    fn a_cost_is_shared_by_heat_and_by_mass_when_neither_has_any() {
        let (q, sl, sh, pl, ph, d, dt) = LIFT;
        let cost = dt * q * d;
        let [_, el, eh] = face_work(q, sl, sh, pl, ph, d, dt, 30.0, 10.0, false);
        assert!((el - 0.75 * cost).abs() <= 1e-15 && (eh - 0.25 * cost).abs() <= 1e-15, "by heat: {el}, {eh}");
        let [_, el, eh] = face_work(q, sl, sh, pl, ph, d, dt, 0.0, 0.0, false);
        let w = sl / (sl + sh);
        assert!((el - w * cost).abs() <= 1e-15 && (eh - (1.0 - w) * cost).abs() <= 1e-15, "by Σ: {el}, {eh}");
    }

    #[test]
    fn a_gain_is_shared_by_mass_whatever_the_heat() {
        let (q, sl, sh, pl, ph, d, dt) = LIFT;
        let [_, el, eh] = face_work(-q, sl, sh, pl, ph, d, dt, 0.0, 40.0, false);
        let (gain, w) = (-dt * q * d, sl / (sl + sh));
        assert!(gain > 0.0);
        assert!((el - w * gain).abs() <= 1e-12 && (eh - (1.0 - w) * gain).abs() <= 1e-12, "a gain by Σ: {el}, {eh}");
    }

    #[test]
    fn the_wedged_cold_cell_beside_a_held_core_keeps_its_heat() {
        // §0.5 [M0-D296], M0-D292's measured face (logs/M0-D292.log, 26,432 + 24, the −x face of the centre's (−1,−1)): the
        // infalling neighbour (Σ 206.7, p +2,091, A 2.956 × 10⁴) beside the cold iron cell the sticky walls hold at rest
        // (Σ 684.2, p 30.6, A 0), φ falling 1,912 across, q 111.2. The relative motion pays what it can; of the rest the
        // wedged cell pays back its own claim ½Δt·p·Δφ and no more — its energy moves by the relative motion's part alone —
        // and its neighbour the remainder (by Σ, [M0-D287], the wedged cell paid 0.77 of the rest and sat at T_floor).
        let (q, sl, sh, pl, ph, d, dt) = (111.2, 206.7, 684.2, 2091.0, 30.59, 1912.0, 0.004593);
        let [kick, el, eh] = face_work(q, sl, sh, pl, ph, d, dt, 2.956e4, 0.0, true);
        let extra = dt * (q - 0.5 * (pl + ph)) * d;
        let (ul, uh) = (pl / sl, ph / sh);
        let (kin_l, kin_h) = (ul * kick + 0.5 * kick * kick / sl, -uh * kick + 0.5 * kick * kick / sh);
        let rest = extra - (kin_l + kin_h);
        assert!(extra < -8000.0 && rest < -1000.0, "the face: extra {extra}, the rest past the relative motion {rest}");
        assert!((eh - kin_h).abs() <= 1e-9 * (0.5 * dt * ph * d), "the wedged cell's energy moved {} past its kinetic part {kin_h}", eh - kin_h);
        let work = dt * q * d;
        assert!((el + eh - work).abs() <= 1e-9 * extra.abs(), "summed {} against the mass flux's work {work}", el + eh);
    }

    #[test]
    fn a_cost_beside_a_held_core_is_shared_by_mass_within_each_cells_heat() {
        // §0.5 [M0-D296], LIFT (at rest: no claims, so a cell's cap is its heat; the cost 0.06, w = 500/501): heats that
        // cover the Σ shares → by Σ; the dense cell's heat under its Σ share → it pays its heat, the thin cell the rest;
        // past both heats → each its heat, the rest by Σ; no heat → by Σ. Summed, exactly the cost.
        let (q, sl, sh, pl, ph, d, dt) = LIFT;
        let (cost, w) = (-(dt * q * d), sl / (sl + sh));
        let cases = [
            ((1.0, 1.0), w * cost),
            ((0.01, 1.0), 0.01),
            ((0.01, 0.005), 0.01 + w * (cost - 0.015)),
            ((0.0, 0.0), w * cost),
        ];
        for ((al, ah), pay) in cases {
            let [_, el, eh] = face_work(q, sl, sh, pl, ph, d, dt, al, ah, true);
            assert!((el + pay).abs() <= 1e-15, "heats ({al}, {ah}): the low cell paid {} against {pay}", -el);
            assert!((el + eh + cost).abs() <= 1e-15, "heats ({al}, {ah}): summed {} against the cost {cost}", -(el + eh));
        }
    }

    /// A predicted face of one species at Σ `sigma`, normal velocity `un` along x, pressure `pi`.
    fn face(sigma: f64, un: f64, pi: f64) -> Face {
        let mut x = [0.0; NS];
        x[0] = 1.0;
        let mut u = [0.0; COMPONENTS];
        u[0] = sigma;
        u[1] = sigma * un;
        u[3] = pi + 0.5 * sigma * un * un;
        u[4] = sigma;
        Face { u, p: Prim { sigma, u: un, v: 0.0, pi, x } }
    }

    #[test]
    fn a_converging_face_beside_a_held_core_takes_hll_and_any_other_hllc() {
        // §2.3.4 [M0-D287]: a density step closing at ±0.1 under one pressure. Beside the core, HLL's flux and its
        // diffusive mass flux; elsewhere, HLLC's; opening, HLLC's beside the core too.
        let (l, r) = (face(2.0, 0.1, 1.0), face(1.0, -0.1, 1.0));
        let (cl, cr) = (Hydro::sound(&l.p), Hydro::sound(&r.p));
        let (s_l, s_r) = ((0.1 - cl).min(-0.1 - cr), (0.1 + cl).max(-0.1 + cr));
        let (fl, fr) = (Hydro::flux(&l.p, l.u[3], 0), Hydro::flux(&r.p, r.u[3], 0));
        let hll = |k: usize| (s_r * fl[k] - s_l * fr[k] + s_l * s_r * (r.u[k] - l.u[k])) / (s_r - s_l);
        let near = Hydro::hll(&l, &r, 0, true);
        for k in 0..4 {
            assert!((near[k] - hll(k)).abs() <= 1e-14, "beside the core, component {k}: {} against HLL's {}", near[k], hll(k));
        }
        assert_eq!(near[4], near[0], "the species flux F_Σ·X of the upwind side");
        let away = Hydro::hll(&l, &r, 0, false);
        assert!((away[0] - near[0]).abs() > 1e-3, "away from the core HLLC's mass flux {} against HLL's {}", away[0], near[0]);
        let (l, r) = (face(2.0, -0.1, 1.0), face(1.0, 0.1, 1.0));
        assert_eq!(Hydro::hll(&l, &r, 0, true), Hydro::hll(&l, &r, 0, false), "an opening face beside the core: HLLC");
    }
}
