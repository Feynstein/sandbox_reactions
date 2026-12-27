//! M0-D271's probe: M0-D269's per-pass split (the CPU twin's passes called one by one), read on the remnant's dense cells.
//! Modes: `scan dump=a,b,c` (the state only) · `dump=<f> steps=N` (twin steps, per-pass rates of eps_th by Sigma band).
//! `hold=0` none held (the shipped rule holds no iron cell, so the shipped rule = none here when X_Fe >= 1e-3);
//! `hold=shipped` the twin's own rule; `hold=iron` the same rule with the iron gate dropped (a what-if).
use sr_physics::eos::Eos;
use sr_physics::reference::react::React;
use sr_physics::reference::{floors::Floors, grav::{Field, Gravity}, heat::{Heat, TestFlags}, hydro::{Edge, Hydro, State}, react};
use sr_physics::registry::{Elements, Physics, Reactions, N_SPECIES};
use std::collections::HashMap;
mod hyd;
use sr_physics::reference::hydro::COMPONENTS;

const NP: usize = 8;
const NAMES: [&str; NP] = ["p4-euler", "p4-nonad", "(grav)", "(rad)", "p5+", "p5-", "react", "floor"];
const NT: usize = 5;
const TNAMES: [&str; NT] = ["initial", "P4-nonad", "P5", "P6", "P8-floor"];
const TSLOT: [usize; NT] = [2, 3, 4, 5, 6]; // species C, O, Ne, Mg, Si
const BANDS: [(f64, f64); 5] = [(10.0, 1e9), (5.0, 10.0), (2.0, 5.0), (0.5, 2.0), (0.05, 0.5)];

struct Sim { hydro: Hydro, heat: Option<Heat>, react: Option<React>, floors: Floors, grav: Option<Gravity>, eos: Eos, el: Elements,
    sv: f64, tf: f64, st: State, flux: Option<(Vec<f64>, Vec<f64>)>, g: Option<Field>, pull: Option<Field>, dt: f64,
    last: Vec<Vec<f64>>, pre_floor: Vec<f64>, mask: Vec<bool>, hold: String, floor_added: f64, cap: f64, eta: f64, shold: f64,
    /// Lagrangian parts of K = eps_th/Sigma: 0 initial, 1 P4 non-adiabatic, 2 P5, 3 P6, 4 P8 floor
    tk: Vec<Vec<f64>>, acc: Vec<Vec<f64>>, acc_t: f64, watch: Vec<usize>, pre_react: Vec<f64>,
    hy: Option<hyd::Hydro>, fa: Vec<f64>, fdiff: usize, alt: bool }

impl Sim {
    fn raw(&self, st: &State, i: usize) -> (f64, f64, f64) { // eps_th unfloored, mu, eps_cold
        let x: [f64; N_SPECIES] = std::array::from_fn(|s| st.get(4 + s, i));
        let c = self.el.composition(&x);
        let s = st.get(0, i);
        let (a, b) = (st.get(1, i), st.get(2, i));
        let cold = self.eos.eps_cold(s, c.y_e, x[9]);
        (st.get(3, i) / s - 0.5 * (a * a + b * b) / (s * s) - cold, 1.0 / c.inv_mu, cold)
    }
    fn epsu(&self, u: &[f64; COMPONENTS]) -> (f64, f64) { // eps_th, mu of a conserved vector
        let sg = u[0]; let x: [f64; N_SPECIES] = std::array::from_fn(|q| u[4 + q] / sg);
        let c = self.el.composition(&x);
        (u[3] / sg - 0.5 * (u[1] * u[1] + u[2] * u[2]) / (sg * sg) - self.eos.eps_cold(sg, c.y_e, x[9]), 1.0 / c.inv_mu)
    }
    fn consv(st: &State, i: usize) -> [f64; COMPONENTS] { let n = st.cells(); let mut u = [0.0; COMPONENTS]; for k in 0..4 { u[k] = st.planes[k * n + i]; } for q in 0..N_SPECIES { u[4 + q] = u[0] * st.planes[(4 + q) * n + i]; } u }
    fn eps(&self, st: &State) -> Vec<f64> { (0..st.cells()).map(|i| self.raw(st, i).0).collect() }
    fn solve(&mut self) {
        let (w, h) = (self.st.width, self.st.height); let sv = self.sv;
        if let Some(g) = &mut self.grav {
            self.g = Some(g.field(self.st.plane(0), sv, w, h).unwrap());
            self.pull = None;
            if self.mask.contains(&true) {
                let free: Vec<f64> = self.st.plane(0).iter().zip(&self.mask).map(|(&s, &m)| if m { 0.0 } else { s }).collect();
                self.pull = Some(g.field(&free, sv, w, h).unwrap());
            }
        }
    }
    fn reduce(&mut self) { let g = self.g.as_ref().map(|f| (&f.gx[..], &f.gy[..])); self.dt = self.hydro.dt(&self.st, g).min(self.cap); }
    /// the hold after P8: the shipped rule, or the same with the iron gate dropped
    fn do_hold(&mut self) {
        let n = self.st.cells();
        match self.hold.as_str() {
            "shipped" => { let mut m = std::mem::take(&mut self.mask); if m.is_empty() { m = vec![false; n]; } let g = self.g.as_ref().map(|f| (&f.gx[..], &f.gy[..])); self.floors.hold_with(&mut self.st, &mut m, g); self.mask = m; }
            "iron" => {
                if self.mask.is_empty() { self.mask = vec![false; n]; }
                let m_tov = self.floors.m_tov();
                for i in 0..n {
                    let s = self.st.get(0, i);
                    if s < 0.5 * self.shold { self.mask[i] = false; continue; }
                    let (e, _, cold) = self.raw(&self.st, i);
                    let was = self.mask[i];
                    let rest = if was { !(e > 2.0 * self.eta * cold || s < 0.5 * self.shold) } else { s >= self.shold && e <= self.eta * cold };
                    let now = rest && self.floors.disk_mass(&self.st, i) < m_tov;
                    if now && !was { self.st.planes[n + i] = 0.0; self.st.planes[2 * n + i] = 0.0; }
                    self.mask[i] = now;
                }
            }
            _ => {}
        }
    }
    fn step(&mut self) {
        let n = self.st.cells();
        let dt = self.dt;
        self.solve();
        let e0 = self.eps(&self.st);
        let s0: Vec<f64> = self.st.plane(0).to_vec();
        let rad = self.flux.take();
        let r = rad.as_ref().map(|(x, y)| (&x[..], &y[..]));
        let held = self.mask.clone();
        for i in 0..n { self.tk[0][i] = e0[i] / s0[i]; for j in 1..NT { self.tk[j][i] = 0.0; } }
        // the tracer clone: tk[j] + off_j, times delta, added to species slot TSLOT[j] (a perturbation ~1e-9)
        let mut pert = self.st.clone();
        let offs: Vec<f64> = (0..NT).map(|j| (0..n).filter(|&i| self.st.get(0, i) >= 0.05).map(|i| self.tk[j][i]).fold(0.0f64, |a, v| a.max(-v)) + 1e-3).collect();
        // the scale from the gas that matters (Sigma >= 0.05): thin gas's K = eps/Sigma reaches 1e6 and would sink the core's tracer under f64
        let big = (0..NT).map(|j| (0..n).filter(|&i| self.st.get(0, i) >= 0.05).map(|i| (self.tk[j][i] + offs[j]).abs()).fold(0.0f64, f64::max)).fold(1e-30f64, f64::max);
        let delta = 1e-9 / big;
        for j in 0..NT { for i in 0..n { pert.planes[(4 + TSLOT[j]) * n + i] += delta * (self.tk[j][i] + offs[j]); } }
        let (mut a, mut b) = (self.st.clone(), self.st.clone());
        if self.alt { self.hy.as_ref().unwrap().step_held(&mut a, dt, self.g.as_ref(), self.pull.as_ref(), None, &held); } else { self.hydro.step_held(&mut a, dt, self.g.as_ref(), self.pull.as_ref(), None, &held); }
        let _ = &mut b;
        if self.alt { self.hy.as_ref().unwrap().step_held(&mut pert, dt, self.g.as_ref(), self.pull.as_ref(), r, &held); } else { self.hydro.step_held(&mut pert, dt, self.g.as_ref(), self.pull.as_ref(), r, &held); }
        let st0 = if self.hy.is_some() { Some(self.st.clone()) } else { None };
        if self.alt { self.hy.as_ref().unwrap().step_held(&mut self.st, dt, self.g.as_ref(), self.pull.as_ref(), r, &held); } else { self.hydro.step_held(&mut self.st, dt, self.g.as_ref(), self.pull.as_ref(), r, &held); }
        if let (Some(hy), Some(mut c)) = (&self.hy, st0) {
            let u0 = Self::consv(&c, self.watch[0]);
            hy.step_held(&mut c, dt, self.g.as_ref(), self.pull.as_ref(), r, &held);
            self.fdiff += c.planes.iter().zip(&self.st.planes).filter(|(a, b)| a.to_bits() != b.to_bits()).count();
            let mut fa = std::mem::take(&mut self.fa);
            let rec = hyd::REC.lock().unwrap().clone().unwrap();
            let (e0, _) = self.epsu(&u0);
            let sign = [-1.0, 1.0, -1.0, 1.0];
            let mut all = u0;
            let one = |fl: &[f64; COMPONENTS], sg: f64| { let mut v = u0; for k in 0..COMPONENTS { if k == 1 || k == 2 { continue; } v[k] += sg * dt * fl[k]; } self.epsu(&v).0 - e0 };
            for f in 0..4 {
                fa[f * 8] += one(&rec.f[f], sign[f]); fa[f * 8 + 1] += one(&rec.hllc[f], sign[f]); fa[f * 8 + 2] += one(&rec.hll[f], sign[f]);
                fa[f * 8 + 3] += sign[f] * dt * rec.f[f][0]; fa[f * 8 + 4] += rec.work[f] / (u0[0] + 0.0);
                fa[f * 8 + 5] = rec.still[f] as u8 as f64; fa[f * 8 + 6] = rec.near[f] as u8 as f64;
                fa[f * 8 + 7] += sign[f] * dt * rec.f[f][3];
                for k in 0..COMPONENTS { if k == 1 || k == 2 { continue; } all[k] += sign[f] * dt * rec.f[f][k]; }
            }
            let (ea, _) = self.epsu(&all);
            let mut wk = all; wk[3] += rec.work.iter().sum::<f64>();
            let (ew, _) = self.epsu(&wk);
            let uf = Self::consv(&self.st, self.watch[0]);
            let (ef, _) = self.epsu(&uf);
            fa[32] += ef - e0; fa[33] += ea - e0; fa[34] += ew - ea; fa[35] += ef - ew;
            fa[36] += rec.sticky[0].abs() + rec.sticky[1].abs(); fa[37] += dt;
            self.fa = fa;
        }
        let (ea, e4) = (self.eps(&a), self.eps(&self.st));
        let mut last = vec![vec![0.0; n]; NP];
        for i in 0..n {
            let s4 = self.st.get(0, i);
            let mut kad = 0.0;
            for j in 0..NT { let v = (pert.planes[(4 + TSLOT[j]) * n + i] - self.st.planes[(4 + TSLOT[j]) * n + i]) / delta - offs[j]; self.tk[j][i] = v; kad += v; }
            let nonad = e4[i] - s4 * kad; // eps per mass beyond the advected adiabat
            self.tk[1][i] += nonad / s4;
            last[0][i] = (s4 * kad - e0[i]) / dt;
            last[1][i] = nonad / dt;
            last[3][i] = (e4[i] - ea[i]) / dt;
            let _ = s0[i];
        }
        let mut before = e4;
        if let Some(h) = &self.heat {
            let pass = h.step(&mut self.st, dt);
            if !pass.converged { println!("WARN heat unconverged"); }
            self.flux = Some(pass.flux.cells());
            let e5 = self.eps(&self.st);
            for i in 0..n { let d = e5[i] - before[i]; last[if d > 0.0 { 4 } else { 5 }][i] = d / dt; self.tk[2][i] += d / self.st.get(0, i); }
            before = e5;
        }
        self.pre_react = before.clone();
        if let Some(h) = &self.react {
            h.step(&mut self.st, dt);
            let e6 = self.eps(&self.st);
            for i in 0..n { last[6][i] = (e6[i] - before[i]) / dt; self.tk[3][i] += (e6[i] - before[i]) / self.st.get(0, i); }
            before = e6;
        }
        self.pre_floor = before.clone();
        let pre: Vec<f64> = self.st.plane(0).to_vec();
        let bk = self.floors.apply(&mut self.st);
        self.floor_added += bk.floor_added;
        let e8 = self.eps(&self.st);
        for i in 0..n { last[7][i] = (e8[i] - before[i]) / dt;
            if pre[i] < self.sv { for j in 0..NT { self.tk[j][i] = 0.0; } self.tk[0][i] = e8[i] / self.st.get(0, i); } else { self.tk[4][i] += (e8[i] - before[i]) / self.st.get(0, i); } }
        self.do_hold();
        if self.acc.is_empty() { self.acc = vec![vec![0.0; n]; NP]; }
        for p in 0..NP { for i in 0..n { self.acc[p][i] += last[p][i] * dt; } }
        self.acc_t += dt;
        self.last = last;
        self.reduce();
    }
    fn centre(&self) -> usize { (0..self.st.cells()).max_by(|&a, &b| self.st.get(0, a).total_cmp(&self.st.get(0, b))).unwrap() }
    fn report(&self, rmax: f64, rates: bool) {
        let (w, n) = (self.st.width, self.st.cells());
        let c = self.centre();
        let (cx, cy) = ((c % w) as f64, (c / w) as f64);
        let x: [f64; N_SPECIES] = std::array::from_fn(|s| self.st.get(4 + s, c));
        let (e, mu, cold) = self.raw(&self.st, c);
        let u = self.st.get(1, c).hypot(self.st.get(2, c)) / self.st.get(0, c);
        println!("  centre ({},{}) S {:.3} X_Fe {:.3} X_O {:.3} X_Si {:.3} X_n {:.3} mu {:.3} eps_cold {:.4} eps_th {:.5} T {:.4} th/cold {:.2e} |u| {:.3} held {}{}",
            c % w, c / w, self.st.get(0, c), x[8], x[3], x[6], x[9], mu, cold, e, mu * e, e / cold, u, self.mask.get(c).copied().unwrap_or(false),
            if self.pre_floor.is_empty() { String::new() } else { format!(" | pre-P8 eps {:+.5} | window rates: p4-euler {:+.3e} p4-nonad {:+.3e} p5 {:+.3e} react {:+.3e} floor {:+.3e}", self.pre_floor[c],
                self.acc[0][c] / self.acc_t, self.acc[1][c] / self.acc_t, (self.acc[4][c] + self.acc[5][c]) / self.acc_t, self.acc[6][c] / self.acc_t, self.acc[7][c] / self.acc_t,
) });
        for &cc in &self.watch { if cc >= n { continue; }
            let (e, mu, cold) = self.raw(&self.st, cc);
            let x: [f64; N_SPECIES] = std::array::from_fn(|q| self.st.get(4 + q, cc));
            let held = self.mask.get(cc).copied().unwrap_or(false);
            let fr = |p: usize| if rates && self.acc_t > 0.0 { self.acc[p][cc] / self.acc_t } else { 0.0 };
            println!("  cell ({},{}) S {:.2} T {:.4} th/c {:.2e} Xn {:.3} Fe {:.3} |u| {:.3} held {} | p4-eul {:+.3e} p4-nonad {:+.3e} p5 {:+.3e} react {:+.3e} floor {:+.3e} pre-P8 {:+.3}",
                cc % w, cc / w, self.st.get(0, cc), mu * e, e / cold, x[9], x[8], self.st.get(1, cc).hypot(self.st.get(2, cc)) / self.st.get(0, cc), held,
                fr(0), fr(1), fr(4) + fr(5), fr(6), fr(7), self.pre_floor.get(cc).map_or(0.0, |v| v * mu));
        }
        if rates { print!("  band(S)      cells  mass     T_mean  T_min   T_max   @floor  th/cold  X_Fe  |u|   held |"); for p in NAMES { print!(" {p:>9}"); } println!(" | pre-P8 eps<floor"); }
        else { println!("  band(S)      cells  mass     T_mean  T_min   T_max   @floor  th/cold  X_Fe  |u|   held"); }
        for (lo, hi) in BANDS {
            let (mut cn, mut m, mut t, mut tmin, mut tmax, mut fl, mut th, mut co, mut fe, mut uu, mut hd, mut rt, mut neg) =
                (0, 0.0, 0.0, 1e30f64, 0.0f64, 0, 0.0, 0.0, 0.0, 0.0, 0, [0.0; NP], 0);
            for i in 0..n {
                let s = self.st.get(0, i);
                if s < lo || s >= hi || ((i % w) as f64 - cx).hypot((i / w) as f64 - cy) > rmax { continue; }
                let (e, mu, cold) = self.raw(&self.st, i);
                let tt = mu * e;
                cn += 1; m += s; t += s * tt; tmin = tmin.min(tt); tmax = tmax.max(tt);
                if tt <= self.tf * 1.0001 { fl += 1; }
                th += s * e; co += s * cold; fe += s * self.st.get(12, i);
                uu += self.st.get(1, i).hypot(self.st.get(2, i));
                if self.mask.get(i).copied().unwrap_or(false) { hd += 1; }
                if rates { for p in 0..NP { rt[p] += s * self.acc[p][i] / self.acc_t; } if self.pre_floor[i] * mu < self.tf { neg += 1; } }
            }
            if rates && lo >= 10.0 { for i in 0..n { let s = self.st.get(0, i); if s < lo || s >= hi || ((i % w) as f64 - cx).hypot((i / w) as f64 - cy) > rmax { continue; }
                if self.acc[7][i] > 0.0 { let (e, mu, cold) = self.raw(&self.st, i); let fr = |p: usize| self.acc[p][i] / self.acc_t;
                    println!("    floor-cell ({},{}) S {:.1} Xn {:.3} Fe {:.3} th/c {:.2e} held {} | last step: pre-P6 eps {:+.3} pre-P8 eps {:+.3} cold {:.1} | window per mass: p4-eul {:+.3e} p4-nonad {:+.3e} p5 {:+.3e} react {:+.3e} floor {:+.3e}",
                        i % w, i / w, s, self.st.get(13, i), self.st.get(12, i), e / cold, self.mask[i], self.pre_react[i], self.pre_floor[i], cold, fr(0), fr(1), fr(4) + fr(5), fr(6), fr(7)); let _ = mu; } } }
            if cn == 0 { continue; }
            print!("  {lo:>5}-{:<6} {cn:6} {m:8.2} {:7.3} {tmin:7.3} {tmax:7.3} {fl:6} {:8.1e} {:.3} {:5.2} {hd:5}", if hi > 1e8 { "inf".to_string() } else { format!("{hi}") },
                t / m, th / co, fe / m, uu / m);
            if rates { print!(" |"); for v in rt { print!(" {:+9.2e}", v / m); } print!(" | {neg}"); }
            println!();
        }
    }
}

fn load(p: &str) -> (usize, usize, Vec<f64>, Option<(Vec<f64>, Vec<f64>)>, Vec<bool>, serde_json::Value) {
    let b = std::fs::read(p).unwrap();
    let hl = u32::from_le_bytes(b[8..12].try_into().unwrap()) as usize;
    let hd: serde_json::Value = serde_json::from_slice(&b[12..12 + hl]).unwrap();
    let (w, h) = (hd["width"].as_u64().unwrap() as usize, hd["height"].as_u64().unwrap() as usize);
    let v: Vec<f64> = b[12 + hl..].chunks_exact(4).map(|c| f32::from_le_bytes(c.try_into().unwrap()) as f64).collect();
    let n = w * h;
    let mask = if hd["resume"]["held"].as_bool().unwrap_or(false) { v[17 * n..18 * n].iter().map(|&q| q > 0.5).collect() } else { vec![] };
    (w, h, v[..14 * n].to_vec(), Some((v[14 * n..15 * n].to_vec(), v[15 * n..16 * n].to_vec())), mask, hd)
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let scan = args.first().map(|a| a == "scan").unwrap_or(false);
    let o: HashMap<String, String> = args.iter().filter(|a| a.contains('=')).map(|a| { let (k, v) = a.split_once('=').unwrap(); (k.into(), v.into()) }).collect();
    let f = |k: &str, d: f64| o.get(k).map_or(d, |v| v.parse().unwrap());
    let on = |k: &str| f(k, 1.0) != 0.0;
    let el = Elements::shipped().unwrap();
    let ov: Vec<(String, f64)> = o.get("ov").map(|v| v.split(';').map(|kv| { let (k, x) = kv.split_once(':').unwrap(); (k.to_string(), x.parse().unwrap()) }).collect()).unwrap_or_default();
    let ovr: Vec<(&str, f64)> = ov.iter().map(|(k, v)| (k.as_str(), *v)).collect();
    let ph = Physics::shipped().unwrap().with(&ovr).unwrap();
    let eos = Eos::from_physics(&ph).unwrap();
    let rtext = std::fs::read_to_string("/home/ybelanger/private/sandbox_reactions/assets/reactions.json").unwrap();
    let rtext = match o.get("nfeq") { Some(q) => { assert!(rtext.contains("\"q_ratio\": -1.14")); rtext.replace("\"q_ratio\": -1.14", &format!("\"q_ratio\": {q}")) } None => rtext };
    let re = Reactions::parse(&rtext, &el, &ph).unwrap();
    println!("run {:?}", { let mut v: Vec<_> = o.iter().collect(); v.sort(); v });
    let mk = |planes: Vec<f64>, w, h, flux, mask: Vec<bool>, hold: &str| Sim {
        hydro: Hydro::new(&ph, &el, Edge::Leave).unwrap(), heat: on("heat").then(|| Heat::new(&ph, &el, TestFlags::default()).unwrap()),
        react: on("react").then(|| React::new(&ph, &el, &re, react::TestFlags::default()).unwrap().with_neutrinos(true)),
        floors: Floors::new(&ph, &el).unwrap(), grav: on("grav").then(|| Gravity::new(1.0)), eos: Eos::from_physics(&ph).unwrap(),
        el: Elements::shipped().unwrap(), sv: ph.get("sigma_vac").unwrap(), tf: ph.get("t_floor").unwrap(), st: State::new(w, h, planes), flux,
        g: None, pull: None, dt: 0.0, last: vec![], pre_floor: vec![], mask, hold: hold.to_string(), floor_added: 0.0, cap: f("dtcap", 1e9),
        eta: ph.get("eta_hold").unwrap(), shold: ph.get("sigma_hold").unwrap(), tk: vec![], acc: vec![], acc_t: 0.0, watch: vec![], pre_react: vec![], hy: None, fa: vec![0.0; 40], fdiff: 0, alt: false };
    let _ = &eos;
    let rmax = f("rmax", 40.0);
    if args.first().map(|a| a == "top").unwrap_or(false) {
        let k = f("k", 6.0) as usize;
        let mut files: Vec<String> = o.get("dump").map(|d| d.as_str()).unwrap_or("").split(',').map(String::from).collect();
        if let Some(d) = o.get("dir") { let mut v: Vec<(u64, String)> = std::fs::read_dir(d).unwrap().filter_map(|e| { let p = e.ok()?.path(); let n = p.file_name()?.to_str()?.to_string(); if !n.ends_with(".bin") { return None; } Some((n[2..n.len()-4].parse().ok()?, p.to_str()?.to_string())) }).collect(); v.sort(); files = v.into_iter().map(|x| x.1).collect(); }
        for p in files.into_iter().filter(|q| !q.is_empty()) {
            let (w, h, planes, flux, mask, hd) = load(&p);
            let s = mk(planes, w, h, flux, mask, "0");
            let n = w * h;
            let mut idx: Vec<usize> = (0..n).collect();
            idx.sort_by(|&a, &b| s.st.get(0, b).total_cmp(&s.st.get(0, a)));
            let (mut b10, mut fl10, mut hd10, mut mass10, mut th10) = (0, 0, 0, 0.0, 0.0);
            for &i in &idx { let sg = s.st.get(0, i); if sg < 10.0 { break; } let (e, mu, _) = s.raw(&s.st, i); b10 += 1; mass10 += sg; th10 += sg * e; if mu * e <= s.tf * 1.0001 { fl10 += 1; } if s.mask.get(i).copied().unwrap_or(false) { hd10 += 1; } }
            print!("{:>6} t {:7.3} S>=10 {b10:3} m {mass10:7.1} Eth {th10:9.1} @floor {fl10:2} held {hd10:2} |", hd["step"], hd["sim_time"].as_f64().unwrap());
            for &i in idx.iter().take(k) {
                let (e, mu, cold) = s.raw(&s.st, i);
                let x: [f64; N_SPECIES] = std::array::from_fn(|q| s.st.get(4 + q, i));
                print!(" ({},{}) S{:.0} T{:.3} th/c{:.6} Xn{:.2} Fe{:.2}{} disk{:.1}", i % w, i / w, s.st.get(0, i), mu * e, e / cold, x[9], x[8], if s.mask.get(i).copied().unwrap_or(false) { "H" } else { "" }, s.floors.disk_mass(&s.st, i));
            }
            println!();
        }
        return;
    }
    // M0-D292: `track dir=<d> at=dx,dy;…` — the cells at those offsets from the centre, one line per dump
    if args.first().map(|a| a == "track").unwrap_or(false) {
        let offs: Vec<(i64, i64)> = o["at"].split(';').map(|q| { let (a, b) = q.split_once(',').unwrap(); (a.parse().unwrap(), b.parse().unwrap()) }).collect();
        let mut files: Vec<String> = o.get("dump").map(|d| d.as_str()).unwrap_or("").split(',').map(String::from).collect();
        if let Some(d) = o.get("dir") { let mut v: Vec<(u64, String)> = std::fs::read_dir(d).unwrap().filter_map(|e| { let p = e.ok()?.path(); let n = p.file_name()?.to_str()?.to_string(); if !n.ends_with(".bin") { return None; } Some((n[2..n.len()-4].parse().ok()?, p.to_str()?.to_string())) }).collect(); v.sort(); files = v.into_iter().map(|x| x.1).collect(); }
        let cxy = o.get("c").map(|v| { let (a, b) = v.split_once(',').unwrap(); (a.parse::<i64>().unwrap(), b.parse::<i64>().unwrap()) });
        for p in files.into_iter().filter(|q| !q.is_empty()) {
            let (w, h, planes, flux, mask, hd) = load(&p);
            let s = mk(planes, w, h, flux, mask, "0");
            let (cx, cy) = cxy.unwrap_or_else(|| { let c = s.centre(); ((c % w) as i64, (c / w) as i64) });
            let mut line = format!("{:>6} t {:.4} held {} |", hd["step"], hd["sim_time"].as_f64().unwrap(), s.mask.iter().filter(|&&m| m).count());
            for &(dx, dy) in &offs {
                let i = ((cy + dy) as usize) * w + (cx + dx) as usize;
                let (e, mu, cold) = s.raw(&s.st, i);
                let sg = s.st.get(0, i);
                let x: [f64; N_SPECIES] = std::array::from_fn(|q| s.st.get(4 + q, i));
                line += &format!(" ({:+},{:+}) S{:.1} T{:.4} th/c{:.2e} Xn{:.4} Fe{:.4} |u|{:.3} disk{:.1} {}", dx, dy, sg, mu * e, e / cold, x[9], x[8],
                    s.st.get(1, i).hypot(s.st.get(2, i)) / sg, s.floors.disk_mass(&s.st, i), if s.mask.get(i).copied().unwrap_or(false) { "H" } else { "f" });
            }
            println!("{line}");
        }
        return;
    }
    // M0-D292: `fl dir=<d>|dump=a,b` — every cell with S >= smin within rmax of the centre at T_floor, held or free
    if args.first().map(|a| a == "fl").unwrap_or(false) {
        let smin = f("smin", 5.0);
        let mut files: Vec<String> = o.get("dump").map(|d| d.as_str()).unwrap_or("").split(',').map(String::from).collect();
        if let Some(d) = o.get("dir") { let mut v: Vec<(u64, String)> = std::fs::read_dir(d).unwrap().filter_map(|e| { let p = e.ok()?.path(); let n = p.file_name()?.to_str()?.to_string(); if !n.ends_with(".bin") { return None; } Some((n[2..n.len()-4].parse().ok()?, p.to_str()?.to_string())) }).collect(); v.sort(); files = v.into_iter().map(|x| x.1).collect(); }
        for p in files.into_iter().filter(|q| !q.is_empty()) {
            let (w, h, planes, flux, mask, hd) = load(&p);
            let s = mk(planes, w, h, flux, mask, "0");
            let c = s.centre(); let (cx, cy) = ((c % w) as i64, (c / w) as i64);
            let (e, mu, cold) = s.raw(&s.st, c);
            let nh = s.mask.iter().filter(|&&m| m).count();
            let mut line = format!("{:>6} centre ({},{}) S{:.0} T{:.3e} th/c{:.2e} Xn{:.3} H{} held {nh} |", hd["step"], cx, cy, s.st.get(0, c), mu * e, e / cold, s.st.get(13, c), s.mask.get(c).copied().unwrap_or(false) as u8);
            for i in 0..w * h {
                let sg = s.st.get(0, i); if sg < smin { continue; }
                let (dx, dy) = ((i % w) as i64 - cx, (i / w) as i64 - cy);
                if ((dx * dx + dy * dy) as f64).sqrt() > rmax { continue; }
                let (e, mu, cold) = s.raw(&s.st, i);
                if mu * e > s.tf * 1.0001 { continue; }
                let u = s.st.get(1, i).hypot(s.st.get(2, i)) / sg;
                line += &format!(" ({:+},{:+}) S{:.1} Xn{:.3} Fe{:.3} th/c{:.1e} |u|{:.2} {}", dx, dy, sg, s.st.get(13, i), s.st.get(12, i), e / cold, u, if s.mask.get(i).copied().unwrap_or(false) { "H" } else { "f" });
            }
            println!("{line}");
        }
        return;
    }
    // M1-D3: `cold dir=<d>|dump=a,b [k=5000] [rmax=3]` — every cell within rmax of the centre under k kelvins (the Done-when's reading)
    if args.first().map(|a| a == "cold").unwrap_or(false) {
        let cal = sr_physics::calibration::Calibration::parse(&std::fs::read_to_string("/home/ybelanger/private/sandbox_reactions/assets/calibration.json").unwrap()).unwrap();
        let tr = sr_physics::observe::translate::Translations::new(&cal, &ph).unwrap();
        let (kmax, rmax) = (f("k", 5000.0), f("rmax", 3.0));
        let mut files: Vec<String> = o.get("dump").map(|d| d.as_str()).unwrap_or("").split(',').map(String::from).collect();
        if let Some(d) = o.get("dir") { let mut v: Vec<(u64, String)> = std::fs::read_dir(d).unwrap().filter_map(|e| { let p = e.ok()?.path(); let n = p.file_name()?.to_str()?.to_string(); if !n.ends_with(".bin") { return None; } Some((n[2..n.len()-4].parse().ok()?, p.to_str()?.to_string())) }).collect(); v.sort(); files = v.into_iter().map(|x| x.1).collect(); }
        let (mut nd, mut nbad, mut nc) = (0, 0, [0; 2]);
        for p in files.into_iter().filter(|q| !q.is_empty()) {
            let (w, h, planes, flux, mask, hd) = load(&p);
            let s = mk(planes, w, h, flux, mask, "0");
            let c = s.centre(); let (cx, cy) = ((c % w) as i64, (c / w) as i64);
            let (e, mu, _) = s.raw(&s.st, c);
            let mut line = format!("{:>6} centre ({},{}) S{:.0} T{:.2} {:.3e}K {} |", hd["step"], cx, cy, s.st.get(0, c), mu * e, tr.temp.to_kelvin(mu * e), if s.mask.get(c).copied().unwrap_or(false) { "H" } else { "f" });
            let mut any = false;
            for i in 0..w * h {
                let (dx, dy) = ((i % w) as i64 - cx, (i / w) as i64 - cy);
                if ((dx * dx + dy * dy) as f64).sqrt() > rmax { continue; }
                let sg = s.st.get(0, i);
                let (e, mu, cold) = s.raw(&s.st, i);
                let tk = tr.temp.to_kelvin(mu * e);
                if tk >= kmax { continue; }
                any = true;
                let held = s.mask.get(i).copied().unwrap_or(false); nc[held as usize] += 1;
                let nb = [(-1i64, 0i64), (1, 0), (0, -1), (0, 1)].iter().filter(|(a, b)| s.mask.get(((cy + dy + b) as usize) * w + (cx + dx + a) as usize).copied().unwrap_or(false)).count();
                line += &format!(" ({:+},{:+}) S{:.0} T{:.2} {:.0}K Xn{:.2} Fe{:.2} th/c{:.1e} |u|{:.1} hn{} {}", dx, dy, sg, mu * e, tk, s.st.get(13, i), s.st.get(12, i), e / cold, s.st.get(1, i).hypot(s.st.get(2, i)) / sg, nb, if held { "H" } else { "f" });
            }
            nd += 1; nbad += any as i32;
            if any || on("all") { println!("{line}"); }
        }
        println!("COLD {nbad} of {nd} dumps show a cell under {kmax} K within {rmax} of the centre: {} free, {} held readings", nc[0], nc[1]);
        return;
    }
    if scan {
        for p in o["dump"].split(',') {
            let (w, h, planes, flux, mask, hd) = load(p);
            let s = mk(planes, w, h, flux, mask, "0");
            println!("dump step {} t {:.2} held-in-dump {}", hd["step"], hd["sim_time"].as_f64().unwrap(), s.mask.iter().filter(|&&m| m).count());
            s.report(rmax, false);
        }
        return;
    }
    let (w0, h0, planes, flux, mask, hd) = load(&o["dump"]);
    // crop=x0,y0,size: the box only, vacuum outside (the leave edge)
    let (w, h, planes, flux, mask) = match o.get("crop") {
        None => (w0, h0, planes, flux, mask),
        Some(c) => {
            let v: Vec<usize> = c.split(',').map(|q| q.parse().unwrap()).collect();
            let (x0, y0, z) = (v[0], v[1], v[2]);
            let (n0, n) = (w0 * h0, z * z);
            let mut pl = vec![0.0; 14 * n];
            for ch in 0..14 { for y in 0..z { for x in 0..z { pl[ch * n + y * z + x] = planes[ch * n0 + (y0 + y) * w0 + x0 + x]; } } }
            let cut = |q: &Vec<f64>| (0..n).map(|i| q[(y0 + i / z) * w0 + x0 + i % z]).collect::<Vec<f64>>();
            let fl = flux.map(|(a, b)| (cut(&a), cut(&b)));
            let mk = if mask.is_empty() { mask } else { (0..n).map(|i| mask[(y0 + i / z) * w0 + x0 + i % z]).collect() };
            (z, z, pl, fl, mk)
        }
    };
    let hold = o.get("hold").cloned().unwrap_or("shipped".into());
    let mut s = mk(planes, w, h, flux, mask, &hold);
    // M1-D3: `lean=1 share=cap|frac fr=25 steps=N` — the passes alone, and what reads under 5,000 K within 3 cells of the centre, step by step
    if o.contains_key("lean") {
        let cal = sr_physics::calibration::Calibration::parse(&std::fs::read_to_string("/home/ybelanger/private/sandbox_reactions/assets/calibration.json").unwrap()).unwrap();
        let tr = sr_physics::observe::translate::Translations::new(&cal, &ph).unwrap();
        let k: u8 = match o.get("share").map(|v| v.as_str()).unwrap_or("cap") { "sig" => 0, "heat" => 1, "first" => 2, "claim" => 3, "cap" => 4, "frac" => 5, _ => panic!("share") };
        hyd::SHARE_MODE.store(k, std::sync::atomic::Ordering::Relaxed); hyd::FR.store(f("fr", 25.0) as u32, std::sync::atomic::Ordering::Relaxed);
        hyd::TGT.store(f("tgt", 0.0) as u8, std::sync::atomic::Ordering::Relaxed); hyd::EX.store(f("ex", 0.0) as u8, std::sync::atomic::Ordering::Relaxed);
        let hy = hyd::Hydro::new(&ph, &el, sr_physics::reference::hydro::Edge::Leave).unwrap();
        s.solve(); s.reduce(); s.dt = hd["resume"]["dt_next"].as_f64().unwrap();
        let (n, steps) = (w * h, f("steps", 50.0) as usize);
        let mut who: std::collections::BTreeMap<(i64, i64), Vec<(f64, f64, bool)>> = Default::default();
        let mut noise: std::collections::BTreeMap<(i64, i64), (usize, f64, f64, usize, f64, f64)> = Default::default(); let mut cmp = (0usize, 0.0f64);
        let (mut cnt, mut t, mut tmin, mut held_cold) = ([0usize; 3], 0.0, [1e30f64; 2], 0);
        for _ in 0..steps {
            s.solve(); let held = s.mask.clone(); let rad = s.flux.take(); let r = rad.as_ref().map(|(x, y)| (&x[..], &y[..])); let dt = s.dt; t += dt;
            let before_p4 = o.contains_key("noise").then(|| s.st.clone());
            hy.step_held(&mut s.st, dt, s.g.as_ref(), s.pull.as_ref(), r, &held);
            if o.contains_key("noise") {
                let mut c = before_p4.clone().unwrap(); s.hydro.step_held(&mut c, dt, s.g.as_ref(), s.pull.as_ref(), r, &held);
                for q in 0..c.planes.len() { let (a, b) = (c.planes[q], s.st.planes[q]); if a != b { cmp.0 += 1; let ch = q / n; let scale = s.st.planes[ch * n..(ch + 1) * n].iter().fold(0.0f64, |m, v| m.max(v.abs())); cmp.1 = cmp.1.max((a - b).abs() / scale); } }
                let ov = hyd::OVER.lock().unwrap().clone(); let c = s.centre(); let (cx, cy) = ((c % w) as i64, (c / w) as i64);
                for i in 0..n { let (dx, dy) = ((i % w) as i64 - cx, (i / w) as i64 - cy); if dx * dx + dy * dy > 9 || s.st.get(0, i) < 20.0 || held[i] { continue; }
                    let e = ov[i] / s.st.get(0, i) / dt; let q = noise.entry((dx, dy)).or_insert((0, 0.0, 0.0, 0, 0.0f64, 0.0)); q.0 += 1; q.1 += e; q.2 += e.abs(); if q.4 * e < 0.0 { q.3 += 1; } q.4 = e; let (et, mu, _) = s.raw(&s.st, i); q.5 += mu * et; }
            }
            if let Some(hh) = &s.heat { let p = hh.step(&mut s.st, dt); s.flux = Some(p.flux.cells()); }
            if let Some(rr) = &s.react { rr.step(&mut s.st, dt); }
            s.floor_added += s.floors.apply(&mut s.st).floor_added; s.do_hold(); s.reduce();
            let c = s.centre(); let (cx, cy) = ((c % w) as i64, (c / w) as i64);
            for i in 0..n { let (dx, dy) = ((i % w) as i64 - cx, (i / w) as i64 - cy); if dx * dx + dy * dy > 9 { continue; }
                let sg = s.st.get(0, i); let (e, mu, _) = s.raw(&s.st, i); let tt = mu * e; let q = if sg >= 20.0 { 0 } else if sg >= 1.0 { 1 } else { 2 };
                if q < 2 { tmin[q] = tmin[q].min(tt); }
                if o.contains_key("who") && sg >= 20.0 { let v = who.entry((dx, dy)).or_insert(vec![]); v.push((sg, tt, s.mask.get(i).copied().unwrap_or(false))); }
                if tr.temp.to_kelvin(tt) < 5000.0 { cnt[q] += 1; if s.mask.get(i).copied().unwrap_or(false) { held_cold += 1; } } }
        }
        for (k, v) in &who { if v.iter().all(|q| tr.temp.to_kelvin(q.1) >= 5000.0) { continue; } let c = v.iter().filter(|q| tr.temp.to_kelvin(q.1) < 5000.0).count();
            println!("  ({:+},{:+}) cold {c} of {} | S/T every 10: {}", k.0, k.1, v.len(), v.iter().step_by(10).map(|q| format!("{:.0}/{:.1}{}", q.0, q.1, if q.2 { "H" } else { "" })).collect::<Vec<_>>().join(" ")); }
        if o.contains_key("noise") { println!("NOISE from {} steps {steps}: copy against tree {} values differ, worst {:.1e} of the plane's largest | free cells S>=20 within 3: energy over the adiabat per mass per t.u.", hd["step"], cmp.0, cmp.1);
            for (k, q) in &noise { let m = q.0 as f64; println!("  ({:+},{:+}) steps {} mean {:+.0} mean|.| {:.0} sign flips {} mean T {:.1}", k.0, k.1, q.0, q.1 / m, q.2 / m, q.3, q.5 / m); } }
        let q = *hyd::STAT.lock().unwrap(); println!("LEAN {} tgt {} ex {} short {:.2e} repaid {:.0}% from {} steps {steps} t {t:.4} dt_end {:.5} floor {:.3e} | cold cell-steps a step: S>=20 {:.2} (held {:.2}) S1-20 {:.2} S<1 {:.2} | least T S>=20 {:.3} S1-20 {:.3}", o.get("share").map(|v| v.as_str()).unwrap_or("cap"), f("tgt", 0.0), f("ex", 0.0), q[0], 100.0 * q[1] / q[0].max(1e-30), hd["step"], s.dt, s.floor_added,
            cnt[0] as f64 / steps as f64, held_cold as f64 / steps as f64, cnt[1] as f64 / steps as f64, cnt[2] as f64 / steps as f64, tmin[0], tmin[1]);
        return;
    }
    if let Some(c) = o.get("cells") { s.watch = c.split(';').map(|q| { let (a, b) = q.split_once(',').unwrap(); b.parse::<usize>().unwrap() * w + a.parse::<usize>().unwrap() }).collect(); }
    if hold == "0" { s.mask.clear(); }
    if o.contains_key("split") && !s.watch.is_empty() { s.hy = Some(hyd::Hydro::new(&ph, &el, sr_physics::reference::hydro::Edge::Leave).unwrap()); *hyd::WATCH.lock().unwrap() = Some(s.watch[0]); }
    if let Some(m) = o.get("share") { assert!(s.hy.is_some(), "share= needs split=1"); let k: u8 = match m.as_str() { "sig" => 0, "heat" => 1, "first" => 2, "claim" => 3, "cap" => 4, "frac" => 5, _ => panic!("share=sig|heat|first|claim|cap") }; hyd::SHARE_MODE.store(k, std::sync::atomic::Ordering::Relaxed); s.alt = true; println!("WHATIF (M0-D296): face work rest beside the held core by {m}, all hydro steps on the copy"); }
    let n = w * h;
    s.tk = vec![vec![0.0; n]; NT];
    for i in 0..n { s.tk[0][i] = s.raw(&s.st, i).0 / s.st.get(0, i); }
    println!("dump step {} held-in-dump {} hold rule {hold}", hd["step"], s.mask.iter().filter(|&&m| m).count());
    s.solve(); s.reduce();
    if let Some(d) = hd["resume"]["dt_next"].as_f64() { s.dt = d.min(s.dt.max(d)); }
    let steps = f("steps", 1.0) as usize;
    let every = f("every", 1.0) as usize;
    let t0 = std::time::Instant::now();
    for k in 1..=steps {
        s.step();
        if k % every != 0 && k != steps { continue; }
        println!("step +{k} dt {:.5} floor_added {:.4e} held {} ({:.0} s)", s.dt, s.floor_added, s.mask.iter().filter(|&&m| m).count(), t0.elapsed().as_secs_f64());
        s.report(rmax, true);
        if s.hy.is_some() { let t = s.fa[37]; let nm = ["+x", "-x", "+y", "-y"];
            print!("  faces of ({},{}) per t.u. per mass (CHECK {} plane values differ):", s.watch[0] % w, s.watch[0] / w, s.fdiff);
            for f in 0..4 { print!(" | {} {}{} taken {:+.3e} hllc {:+.3e} hll {:+.3e} dS {:+.3e} dE {:+.3e} work {:+.3e}", nm[f], if s.fa[f*8+5] > 0.5 { "still" } else { "free" }, if s.fa[f*8+6] > 0.5 { ",near" } else { "" },
                s.fa[f*8] / t, s.fa[f*8+1] / t, s.fa[f*8+2] / t, s.fa[f*8+3] / t, s.fa[f*8+7] / t, s.fa[f*8+4] / t); }
            if let Some(rec) = hyd::REC.lock().unwrap().clone() { print!("  last step's face work inputs (q, S_own, S_other, p_own, p_other, d, A_own, A_other, extra):"); for f in 0..4 { print!(" | {} [{}]", nm[f], rec.fw[f].iter().map(|v| format!("{v:+.3e}")).collect::<Vec<_>>().join(" ")); } println!(); }
            println!(" | sum-of-faces {:+.3e} work {:+.3e} kinetic+rest {:+.3e} P4 total {:+.3e} | sticky |mom| {:.3e}", s.fa[33] / t, s.fa[34] / t, s.fa[35] / t, s.fa[32] / t, s.fa[36]);
            for v in s.fa.iter_mut() { *v = 0.0; } }
        s.acc.clear(); s.acc_t = 0.0;
    }
}
