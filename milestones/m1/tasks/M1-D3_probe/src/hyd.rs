
#![allow(dead_code, clippy::all, unused_imports)]
// M0-D292: a copy of sr-physics reference/hydro.rs (today's tree, 2026-12-21), instrumented: for the watched cell, each face's
// flux as taken and HLLC's / near HLL's on it, the still flags, each face's work share, the sticky wall's stop.
use sr_physics::reference::grav::{self, Field};
use sr_physics::reference::hydro::{State, Edge, COMPONENTS, GHOSTS};
use sr_physics::eos::Eos;
use sr_physics::registry::{Elements, Physics, RegistryError, N_SPECIES};
const NS: usize = N_SPECIES;
#[derive(Clone, Debug, Default)]
pub struct Rec { pub i: usize, pub f: [[f64; COMPONENTS]; 4], pub hllc: [[f64; COMPONENTS]; 4], pub hll: [[f64; COMPONENTS]; 4], pub pre: [[f64; COMPONENTS]; 4],
    pub still: [bool; 4], pub near: [bool; 4], pub work: [f64; 4], pub kick: [f64; 2], pub sticky: [f64; 2], pub on: bool, pub fw: [[f64; 9]; 4] }
pub static WATCH: std::sync::Mutex<Option<usize>> = std::sync::Mutex::new(None);
pub static SHARE_MODE: std::sync::atomic::AtomicU8 = std::sync::atomic::AtomicU8::new(4);
/// M1-D3: mode 5's fraction of a cell's heat one near face may take before the other cell is asked (percent)
pub static FR: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(25);
/// M1-D3: 0 off, 1 the adiabat repaid everywhere, r + 1 within r cells (face steps) of a held cell
pub static EX: std::sync::atomic::AtomicU8 = std::sync::atomic::AtomicU8::new(0);
/// ex = 100: only read — each cell's energy over (+) or under (−) its adiabat after P4's step
pub static OVER: std::sync::Mutex<Vec<f64>> = std::sync::Mutex::new(Vec::new());
/// the bound: 0 the least K, 1 ln K carried by the mass
pub static TGT: std::sync::atomic::AtomicU8 = std::sync::atomic::AtomicU8::new(0);
/// shortfall met with, shortfall repaid (energy)
pub static STAT: std::sync::Mutex<[f64; 2]> = std::sync::Mutex::new([0.0; 2]);
pub static REC: std::sync::Mutex<Option<Rec>> = std::sync::Mutex::new(None);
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
        if mk == 0.0 { return Self::wall(k, dir); }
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

        let watch = *WATCH.lock().unwrap();
        let mut rec = Rec::default();
        if let Some(i) = watch {
            let (x, y) = (i % w, i / w);
            rec.i = i; rec.on = true;
            let ks = [(true, y * (w + 1) + x + 1), (true, y * (w + 1) + x), (false, (y + 1) * w + x), (false, y * w + x)];
            for (f, &(isx, k)) in ks.iter().enumerate() { rec.pre[f] = if isx { fx[k] } else { fy[k] }; }
            let pairs = [(i, i + 1, 0usize), (i - 1, i, 0), (i, i + w, 1), (i - w, i, 1)];
            for (f, &(a, b, dir)) in pairs.iter().enumerate() {
                rec.hllc[f] = Self::hll(&faces[a][2 * dir + 1], &faces[b][2 * dir], dir, false);
                rec.hll[f] = Self::hll(&faces[a][2 * dir + 1], &faces[b][2 * dir], dir, true);
                rec.near[f] = beside[a] || beside[b];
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
        if rec.on {
            let (i, w1) = (rec.i, w + 1); let (x, y) = (i % w, i / w);
            let ks = [(true, y * w1 + x + 1), (true, y * w1 + x), (false, (y + 1) * w + x), (false, y * w + x)];
            for (f, &(isx, k)) in ks.iter().enumerate() { rec.f[f] = if isx { fx[k] } else { fy[k] }; rec.still[f] = if isx { still_x[k] } else { still_y[k] }; }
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
        let heat: Vec<f64> = (0..n)
            .map(|i| {
                let sigma = st.get(0, i);
                if sigma < self.sigma_vac {
                    return 0.0;
                }
                let x: [f64; NS] = std::array::from_fn(|s| st.get(4 + s, i));
                let (inv_mu, y_e) = self.thermo(&x);
                let th = self.eos.thermal(st.get(3, i), sigma, [st.get(1, i), st.get(2, i)], y_e, Self::x_n(&x), 1.0 / inv_mu);
                (sigma * (th.eps_th - th.floor_added / sigma - self.eos.t_floor() * inv_mu)).max(0.0)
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
                            face_work(q, sl, sh, ql, qh, d, dt, heat[lo], heat[hi], beside[lo] || beside[hi])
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
                    if rec.on && i == rec.i { rec.work = [r[1], l[2], dn[1], up[2]]; rec.kick = kick;
                        // per face: q, own half-step S, other S, own p, other p, d (own phi - other phi, signed so a positive d with inflow is a gain), own heat, other heat, extra
                        let fwi = |q: f64, so: f64, sx: f64, po: f64, px: f64, d: f64, ho: f64, hx: f64| [q, so, sx, po, px, d, ho, hx, dt * (q - 0.5 * (po + px)) * d];
                        rec.fw = [fwi(fx[kr][0], m[0], mr[0], m[1], mr[1], p - pr, heat[i], heat[ir]), fwi(fx[kl][0], m[0], ml[0], m[1], ml[1], pl - p, heat[i], heat[il]),
                                  fwi(fy[kd][0], m[0], md[0], m[2], md[2], p - pd, heat[i], heat[id]), fwi(fy[ku][0], m[0], mu[0], m[2], mu[2], pu - p, heat[i], heat[iu])]; }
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
                        if rec.on && i == rec.i { rec.sticky[k] = next.planes[(1 + k) * n + i]; }
                        spared[k] += next.planes[(1 + k) * n + i];
                        next.planes[(1 + k) * n + i] = 0.0;
                    }
                }
            }
        }
        if rec.on { *REC.lock().unwrap() = Some(rec); }
        let ex = EX.load(std::sync::atomic::Ordering::Relaxed);
        if ex > 0 { self.repay(st, &mut next, dt, &fx, &fy, held, ex); }
        *st = next;
        spared
    }

    /// M1-D3 PROTOTYPE: the adiabat repaid. ε_ad = Σ_new · the least K = ε_th/Σ (γ = 2) of the cell and its inflow. (The first
    /// target, K averaged by the mass fluxes, was wrong: thin hot inflow's K set a bar every cell missed by 10³–10⁴.) A cell under it takes the shortfall from its free face-neighbours over theirs, in
    /// proportion to their excess, none giving more than it: E moves between cells, summed exactly.
    #[allow(clippy::too_many_arguments)]
    fn repay(&self, st: &State, next: &mut State, dt: f64, fx: &[[f64; COMPONENTS]], fy: &[[f64; COMPONENTS]], held: &[bool], ex: u8) {
        let (w, h) = (st.width, st.height); let n = w * h;
        let is_held = |i: usize| !held.is_empty() && held[i];
        let eps = |s: &State, i: usize| -> f64 { let sg = s.get(0, i); let x: [f64; NS] = std::array::from_fn(|q| s.get(4 + q, i)); let (_, ye) = self.thermo(&x);
            s.get(3, i) / sg - 0.5 * (s.get(1, i).powi(2) + s.get(2, i).powi(2)) / (sg * sg) - self.eos.eps_cold(sg, ye, Self::x_n(&x)) };
        let gas = |i: usize| st.get(0, i) >= self.sigma_vac && next.get(0, i) >= self.sigma_vac && !is_held(i);
        let k: Vec<f64> = (0..n).map(|i| if st.get(0, i) >= self.sigma_vac { eps(st, i).max(0.05) / st.get(0, i) } else { 0.05 / self.sigma_floor }).collect();
        // over (+) or under (−) the adiabat, energy per area
        let over: Vec<f64> = (0..n).map(|i| { if !gas(i) { return 0.0; }
            let (x, y) = (i % w, i / w);
            let inflow = [(x > 0).then(|| (fx[y * (w + 1) + x][0], i - 1)), (x + 1 < w).then(|| (-fx[y * (w + 1) + x + 1][0], i + 1)),
                (y > 0).then(|| (fy[y * w + x][0], i - w)), (y + 1 < h).then(|| (-fy[(y + 1) * w + x][0], i + w))];
            let m = if TGT.load(std::sync::atomic::Ordering::Relaxed) == 0 {
                // the minimum entropy principle (Tadmor 1986): at least the least K of the cell and of what flowed in
                inflow.iter().flatten().filter(|q| q.0 > 0.0).fold(k[i], |m, q| m.min(k[q.1]))
            } else {
                // the cell entropy inequality: s = ln K carried by the mass that moved (out with the cell's own, in with the neighbour's)
                let out: f64 = inflow.iter().flatten().filter(|q| q.0 < 0.0).map(|q| dt * q.0).sum();
                let (mut ms, mut mm) = ((st.get(0, i) + out).max(0.0) * k[i].ln(), (st.get(0, i) + out).max(0.0));
                for q in inflow.iter().flatten().filter(|q| q.0 > 0.0) { ms += dt * q.0 * k[q.1].ln(); mm += dt * q.0; }
                if mm > 0.0 { (ms / mm).exp() } else { 0.0 }
            };
            next.get(0, i) * (eps(next, i) - m * next.get(0, i))
        }).collect();
        if ex == 100 { *OVER.lock().unwrap() = over; return; }
        let zone = |i: usize| -> bool { if ex == 1 { return true; } let (x, y) = ((i % w) as i64, (i / w) as i64); let r = (ex - 1) as i64;
            (-r..=r).any(|b| (-r..=r).any(|a| a.abs() + b.abs() <= r && x + a >= 0 && y + b >= 0 && x + a < w as i64 && y + b < h as i64 && is_held(((y + b) * w as i64 + x + a) as usize))) };
        let nb = |i: usize| -> [Option<usize>; 4] { let (x, y) = (i % w, i / w); [(x > 0).then(|| i - 1), (x + 1 < w).then(|| i + 1), (y > 0).then(|| i - w), (y + 1 < h).then(|| i + w)] };
        let near: Vec<usize> = (0..n).filter(|&i| over[i] < 0.0 && zone(i)).collect();
        let mut ask = vec![0.0; n]; let mut rich = vec![0.0; n];
        for &i in &near { rich[i] = nb(i).iter().flatten().map(|&j| over[j].max(0.0)).sum(); if rich[i] > 0.0 { for j in nb(i).into_iter().flatten() { if over[j] > 0.0 { ask[j] += -over[i] * over[j] / rich[i]; } } } }
        let mut st3 = STAT.lock().unwrap();
        for &i in &near { st3[0] += -over[i]; if rich[i] <= 0.0 { continue; } for j in nb(i).into_iter().flatten() { if over[j] > 0.0 {
            let t = -over[i] * over[j] / rich[i] * (over[j] / ask[j]).min(1.0); next.planes[3 * n + i] += t; next.planes[3 * n + j] -= t; st3[1] += t; } } }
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
/// by Σ when both are 0 (§0.5 [M0-D286]) or the face is `near` a held core (§0.5 [M0-D287]); a gain by Σ.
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
    // M0-D296: 0 sig (D287), 1 heat (D286), 2 first (heat first, the rest by Σ), 3 claim (each cell's own claim)
    let mode = SHARE_MODE.load(std::sync::atomic::Ordering::Relaxed);
    let heat = al + ah;
    if near && rest < 0.0 && mode == 4 {
        // the tree's §0.5 [M0-D296] form
        let (own_l, own_h) = (0.5 * dt * pl * d, 0.5 * dt * ph * d);
        let (cost, kl, kh) = (-rest, al + own_l.max(0.0), ah + own_h.max(0.0));
        let pay = if cost <= kl + kh { (w * cost).min(kl).max(cost - kh) } else { kl + w * (cost - kl - kh) };
        return [kick, own_l - pay + el, own_h + pay - cost + eh];
    }
    if near && rest < 0.0 && mode == 5 {
        // M1-D3: by Σ within fr·A + claim each, the overflow to the other; then by what heat is left; then by Σ
        let fr = FR.load(std::sync::atomic::Ordering::Relaxed) as f64 / 100.0;
        let (own_l, own_h) = (0.5 * dt * pl * d, 0.5 * dt * ph * d);
        let (cost, kl, kh) = (-rest, fr * al + own_l.max(0.0), fr * ah + own_h.max(0.0));
        let pay = if cost <= kl + kh { (w * cost).min(kl).max(cost - kh) } else {
            let (more, left) = (cost - kl - kh, (1.0 - fr) * (al + ah));
            if more <= left { kl + more * al / (al + ah) } else { kl + (1.0 - fr) * al + w * (more - left) }
        };
        return [kick, own_l - pay + el, own_h + pay - cost + eh];
    }
    if near && rest < 0.0 && mode == 3 {
        let (cl, ch) = ((0.5 * dt * pl * d).max(0.0), (0.5 * dt * ph * d).max(0.0));
        let w = if cl + ch > 0.0 { cl / (cl + ch) } else { w };
        return [kick, 0.5 * dt * pl * d + w * rest + el, 0.5 * dt * ph * d + (1.0 - w) * rest + eh];
    }
    if near && rest < 0.0 && mode == 2 && heat < -rest {
        let left = rest + heat;
        return [kick, 0.5 * dt * pl * d + w * left - al + el, 0.5 * dt * ph * d + (1.0 - w) * left - ah + eh];
    }
    let near = near && mode == 0;
    let w = if rest < 0.0 && !near && al + ah > 0.0 { al / (al + ah) } else { w };
    [kick, 0.5 * dt * pl * d + w * rest + el, 0.5 * dt * ph * d + (1.0 - w) * rest + eh]
}
