//! M1-D2: the densest cell's heat, dump by dump. One line a dump: step, t, held (the dump's own mask), sigma, X_n, eps_cold,
//! eps_th / eps_cold (held at <= 0.1, released past 0.2), T in sandbox units and kelvins, the mean T of the disk r <= 2 and
//! r <= 4 (heat-weighted by C = sigma/mu), then what one step of each pass gives the cell per unit mass on the twin:
//! P5 light, P6 burning (and its neutrinos), on a 129 x 129 cut about it. usage: m1-d2-probe <dump.bin>...
use sr_physics::observe::translate::Translations;
use sr_physics::reference::{heat, hydro::State, react};
use sr_physics::registry::Registry;
use sr_physics::{calibration::Calibration, eos::Eos};

fn main() {
    let reg = Registry::load().unwrap();
    let (p, el) = (&reg.physics, &reg.elements);
    let eos = Eos::from_physics(p).unwrap();
    let cal = Calibration::parse(&std::fs::read_to_string("assets/calibration.json").unwrap()).unwrap();
    let k = Translations::new(&cal, p).unwrap();
    let heat = heat::Heat::new(p, el, Default::default()).unwrap();
    let burn = react::React::new(p, el, &reg.reactions, Default::default()).unwrap();
    println!("step t held sigma x_n e_cold ratio T K | T_r2 K_r2 T_r4 K_r4 | de_light de_burn de_nu per step | T_neighbours(x-,x+,y-,y+)");
    for path in std::env::args().skip(1) {
        let b = std::fs::read(&path).unwrap();
        let n = u32::from_le_bytes(b[8..12].try_into().unwrap()) as usize;
        let h: serde_json::Value = serde_json::from_slice(&b[12..12 + n]).unwrap();
        let (w, ht) = (h["width"].as_u64().unwrap() as usize, h["height"].as_u64().unwrap() as usize);
        let f = |i: usize| f32::from_le_bytes(b[12 + n + 4 * i..16 + n + 4 * i].try_into().unwrap()) as f64;
        let c = (0..w * ht).max_by(|&a, &b| f(a).total_cmp(&f(b))).unwrap();
        let (cx, cy) = (c % w, c / w);
        const R: usize = 64;
        let m = 2 * R + 1;
        let mut planes = Vec::with_capacity(14 * m * m);
        for ch in 0..14 {
            for y in cy - R..=cy + R {
                for x in cx - R..=cx + R {
                    planes.push(f(ch * w * ht + y * w + x));
                }
            }
        }
        let st = State::new(m, m, planes);
        // (T, C, eps_th, eps_cold)
        let cell = |st: &State, i: usize| {
            let x: [f64; 10] = std::array::from_fn(|s| st.get(4 + s, i));
            let comp = el.composition(&x);
            let s = st.get(0, i).max(1e-30);
            let t = eos.thermal(st.get(3, i), s, [st.get(1, i), st.get(2, i)], comp.y_e, x[9], 1.0 / comp.inv_mu);
            (Eos::temperature(t.eps_th, 1.0 / comp.inv_mu), s * comp.inv_mu, t.eps_th, eos.eps_cold(s, comp.y_e, x[9]))
        };
        let i = R * m + R;
        let (t, _, eth, ec) = cell(&st, i);
        let mean = |r: f64| {
            let (mut a, mut b) = (0.0, 0.0);
            for j in 0..m * m {
                let (dx, dy) = ((j % m) as f64 - R as f64, (j / m) as f64 - R as f64);
                if dx * dx + dy * dy <= r * r {
                    let q = cell(&st, j);
                    a += q.0 * q.1;
                    b += q.1;
                }
            }
            a / b
        };
        let dt = h["resume"]["dt_next"].as_f64().unwrap();
        let mut s5 = st.clone();
        heat.step(&mut s5, dt);
        let light = (s5.get(3, i) - st.get(3, i)) / st.get(0, i);
        let mut s6 = st.clone();
        let pass = burn.step(&mut s6, dt);
        let de_burn = (s6.get(3, i) - st.get(3, i)) / st.get(0, i);
        let nu = pass.neutrino_lost[i] / st.get(0, i);
        let held = h["resume"]["held"].as_bool().unwrap_or(false);
        let still = st.get(1, i) == 0.0 && st.get(2, i) == 0.0;
        let kk = |t: f64| k.temp.to_kelvin(t);
        let (r2, r4) = (mean(2.0), mean(4.0));
        println!("{} {:.4} {} {:.2} {:.4} {:.1} {:.4} {:.2} {:.3e} | {:.2} {:.3e} {:.2} {:.3e} | {:+.4} {:+.4} {:.4} | {:.1} {:.1} {:.1} {:.1}",
            h["step"], h["sim_time"].as_f64().unwrap(), if held && still { "held" } else { "free" }, st.get(0, i), st.get(13, i), ec, eth / ec, t, kk(t),
            r2, kk(r2), r4, kk(r4), light, de_burn, nu, cell(&st, i - 1).0, cell(&st, i + 1).0, cell(&st, i - m).0, cell(&st, i + m).0);
    }
}
