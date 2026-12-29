//! M0-T61 — the preset cloud at a given mass (contract §2.1, §2.10): the mass the cells hold against M, the radius and
//! central Σ per formula including the 150-cell cap, the uniform temperature that makes U_th = min(0.5, 0.1 · max(1, M/M₀)²)
//! |W| ([M0-D163]; 0.1 |W| before it) with W from one gravity solve of the cloud's own cells, and the Sun's composition at rest. No GPU: the planes are the scene's own
//! (what a drop uploads), so no `SR-ADAPTER` line.
//!
//! M1-T13 — the same cloud given a spin (m1_contrat.md §1.9, G-SPIN): its turning, its balance at β 1, and M0's bits without one.

use sr_engine::scene::{cloud_shape, preset_cloud, Object, Scene, MAX_RADIUS, SPIN_SHARE, SUN_MIX, UNIT_MASS};
use sr_engine::state::{WorldConfig, SPECIES};
use sr_physics::calibration::{self, Calibration};
use sr_physics::eos::Eos;
use sr_physics::reference::grav::Gravity;
use sr_physics::registry::{Elements, Physics};

/// In units of M₀: below the cap (a < 150 up to 14.06 M₀), at it, and well past it; 1.5 and 2 on the thermal ratio's rise
/// ([M0-D163]: 0.225 and 0.4, its cap 0.5 from √5 M₀).
const MASSES: [f64; 8] = [0.3, 1.0, 1.5, 2.0, 3.0, 9.0, 20.0, 60.0];

fn world() -> WorldConfig {
    WorldConfig::new(600, 400).unwrap()
}

fn planes(mass: f64) -> Vec<f32> {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let scene = Scene::preset_mass("sun", mass, world()).unwrap();
    let (planes, warnings) = scene.planes(world(), &physics, &elements).unwrap();
    assert!(warnings.is_empty(), "{warnings:?}");
    planes
}

/// Σ of the cloud's cells, 0 where the scene leaves the floor state (no object there, M0-D101).
fn sigma(planes: &[f32]) -> Vec<f64> {
    let floor = Physics::shipped().unwrap().get("sigma_floor").unwrap() as f32;
    planes[..world().cells()].iter().map(|&s| if s == floor { 0.0 } else { f64::from(s) }).collect()
}

#[test]
fn the_cells_hold_the_mass_asked_for() {
    for m in MASSES {
        let mass = m * UNIT_MASS;
        let held: f64 = sigma(&planes(mass)).iter().sum();
        let err = (held - mass).abs() / mass;
        println!("M = {m} M0 = {mass:.3}: cells hold {held:.3}, relative error {err:.2e}");
        assert!(err <= 1e-6, "M = {m} M0: the cells hold {held}, not {mass}");
    }
}

#[test]
fn the_radius_and_central_sigma_follow_the_formula_and_the_cap() {
    let w = world().width as usize;
    for m in MASSES {
        let mass = m * UNIT_MASS;
        let shape = cloud_shape(mass);
        let want_a = (40.0 * m.sqrt()).min(MAX_RADIUS);
        let want_sigma_c = 3.0 * mass / (2.0 * std::f64::consts::PI * want_a * want_a);
        assert_eq!(shape.a, want_a, "a at {m} M0");
        assert!((shape.sigma_c - want_sigma_c).abs() <= 1e-12 * want_sigma_c, "Σc at {m} M0");
        // The planes agree: the cloud spans 2a cells and its centre cell holds Σc (sampling moves both by at most the
        // edge bound 2√2 a^-3/2 of the mass, which scales Σ).
        let s = sigma(&planes(mass));
        let (mut lo, mut hi) = (usize::MAX, 0);
        for (i, &v) in s.iter().enumerate() {
            if v > 0.0 {
                lo = lo.min(i % w);
                hi = hi.max(i % w);
            }
        }
        let span = (hi - lo + 1) as f64;
        let centre = s[199 * w + 299];
        let bound = 2.0 * 2f64.sqrt() * want_a.powf(-1.5) + 1e-3;
        println!("M = {m} M0: a = {:.2} (spans {span} cells), Σc = {:.5} (centre cell {centre:.5})", shape.a, shape.sigma_c);
        assert!((span - 2.0 * want_a).abs() <= 2.0, "the cloud spans {span} cells, 2a = {}", 2.0 * want_a);
        assert!((centre / want_sigma_c - 1.0).abs() <= bound, "centre Σ {centre} against Σc {want_sigma_c}");
    }
    // The nominal cloud: Σc = 1 at a = 40 (§2.1); past the cap the radius holds and Σc grows.
    let nominal = cloud_shape(UNIT_MASS);
    assert!((nominal.a - 40.0).abs() < 1e-9 && (nominal.sigma_c - 1.0).abs() < 1e-9, "{nominal:?}");
    let (capped, heavier) = (cloud_shape(20.0 * UNIT_MASS), cloud_shape(60.0 * UNIT_MASS));
    assert!(capped.a == MAX_RADIUS && heavier.a == MAX_RADIUS && heavier.sigma_c > capped.sigma_c && capped.sigma_c > 1.0);
}

/// §2.10 [M0-D163]'s ratio, written here from the contract's formula, not read from the scene module.
fn thermal_ratio(m: f64) -> f64 {
    (0.1 * m.max(1.0).powi(2)).min(0.5)
}

#[test]
fn the_thermal_energy_follows_the_mass_rule_of_the_grids_own_binding_energy() {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let eos = Eos::from_physics(&physics).unwrap();
    let comp = elements.composition(&SUN_MIX);
    let sigma_vac = physics.get("sigma_vac").unwrap();
    let (w, h) = (world().width as usize, world().height as usize);
    let mut gravity = Gravity::new(1.0);
    for m in MASSES {
        let p = planes(m * UNIT_MASS);
        let cells = world().cells();
        let s = sigma(&p);
        // W = ½ Σ m φ from one solve of the planes as stored (f32 Σ), as P2 solves them.
        let phi = gravity.potential(&gravity_source(&s, sigma_vac), w, h).unwrap();
        let big_w = 0.5 * s.iter().zip(&phi).map(|(m, p)| m * p).sum::<f64>();
        // E = Σ(ε_th + ε_cold) + ½|u|² (§2.2) at rest: the thermal part is what is left of E.
        let u_th: f64 = (0..cells)
            .filter(|&i| s[i] > 0.0)
            .map(|i| f64::from(p[3 * cells + i]) - s[i] * eos.eps_cold(s[i], comp.y_e, 0.0))
            .sum();
        let ratio = u_th / big_w.abs();
        let want = thermal_ratio(m);
        println!("M = {m} M0: W = {big_w:.2}, U_th = {u_th:.3}, U_th/|W| = {ratio:.6} (rule {want})");
        assert!((ratio / want - 1.0).abs() <= 1e-4, "U_th/|W| = {ratio} at {m} M0, not {want}");
    }
}

fn gravity_source(sigma: &[f64], sigma_vac: f64) -> Vec<f64> {
    sigma.iter().map(|&s| if s >= sigma_vac { s } else { 0.0 }).collect()
}

#[test]
fn the_composition_is_the_suns_at_rest_and_the_temperature_uniform() {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let eos = Eos::from_physics(&physics).unwrap();
    let comp = elements.composition(&SUN_MIX);
    let mu = 1.0 / comp.inv_mu;
    let cells = world().cells();
    for m in [1.0, 20.0] {
        let p = planes(m * UNIT_MASS);
        let s = sigma(&p);
        let (mut temps, mut covered) = (Vec::new(), 0);
        for i in 0..cells {
            let species: Vec<f64> = SPECIES.map(|c| f64::from(p[c * cells + i])).collect();
            if s[i] == 0.0 {
                assert_eq!(species[0], 1.0, "a vacuum cell is x_H = 1 (the floor state, P8's)");
                continue;
            }
            covered += 1;
            let sum: f64 = species.iter().sum();
            assert!((sum - 1.0).abs() <= 1e-6, "cell {i}: the fractions sum to {sum}");
            for (got, want) in species.iter().zip(SUN_MIX) {
                assert!((got - want).abs() <= 1e-6, "cell {i}: {species:?} against {SUN_MIX:?}");
            }
            assert!(p[cells + i] == 0.0 && p[2 * cells + i] == 0.0, "cell {i} is not at rest");
            // T = μ ε_th with ε_th = E/Σ − ε_cold (§2.3.1), the same everywhere.
            temps.push(mu * (f64::from(p[3 * cells + i]) / s[i] - eos.eps_cold(s[i], comp.y_e, 0.0)));
        }
        let (lo, hi) = temps.iter().fold((f64::MAX, f64::MIN), |(lo, hi), &t| (lo.min(t), hi.max(t)));
        println!("M = {m} M0: {covered} cells, T from {lo:.6} to {hi:.6}, X = {SUN_MIX:?}");
        assert!(covered > 1000, "{covered} cells");
        // E is stored in f32 and the thinnest edge cells carry the largest cold part, so the spread is read where it
        // is not rounding: the cells holding most of the mass.
        let mean = temps.iter().sum::<f64>() / temps.len() as f64;
        let peak = s.iter().cloned().fold(0.0, f64::max);
        let core: Vec<f64> = (0..cells)
            .filter(|&i| s[i] > 0.5 * peak)
            .map(|i| mu * (f64::from(p[3 * cells + i]) / s[i] - eos.eps_cold(s[i], comp.y_e, 0.0)))
            .collect();
        assert!(!core.is_empty() && core.iter().all(|t| (t / mean - 1.0).abs() <= 1e-3), "T is not uniform: {lo}..{hi}");
    }
}

#[test]
fn a_scene_file_preset_is_the_nominal_mass_and_a_bad_mass_is_refused() {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    for name in ["sun", "massive", "giant"] {
        let scene = Scene::preset(name, world()).unwrap();
        let held: f64 = sigma(&scene.planes(world(), &physics, &elements).unwrap().0).iter().sum();
        assert!((held - UNIT_MASS).abs() <= 1e-6 * UNIT_MASS, "preset:{name} holds {held}");
    }
    for bad in [0.0, -1.0, f64::NAN, f64::INFINITY] {
        assert!(Scene::preset_mass("sun", bad, world()).is_err(), "mass {bad} must be refused");
    }
    assert!(Scene::preset_mass("moon", 1.0, world()).is_err());
}

/// FNV-1a over the values' bits.
fn fingerprint(values: impl IntoIterator<Item = f32>) -> u64 {
    values.into_iter().flat_map(|v| v.to_bits().to_le_bytes()).fold(0xcbf2_9ce4_8422_2325, |h, b| (h ^ u64::from(b)).wrapping_mul(0x0100_0000_01b3))
}

fn scenes_dir() -> std::path::PathBuf {
    std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../scenes")
}

/// The rate Ω of m1_contrat.md §1.9, written here from the contract, not read from the scene module; G = 1 (§2.1).
fn rate(mass: f64, beta: f64) -> f64 {
    let a = (40.0 * (mass / UNIT_MASS).sqrt()).min(MAX_RADIUS);
    let sigma_c = 3.0 * mass / (2.0 * std::f64::consts::PI * a * a);
    (beta * std::f64::consts::PI.powi(2) * sigma_c / (2.0 * a)).sqrt()
}

/// The presets' masses, calibration's.
fn preset_masses() -> [(&'static str, f64); 3] {
    let cal = Calibration::parse(calibration::EMBEDDED.expect("an embedded calibration")).expect("it parses");
    [("sun", cal.preset_mass_sb.sun), ("massive", cal.preset_mass_sb.massive), ("giant", cal.preset_mass_sb.giant)]
}

fn spun(mass: f64, beta: f64) -> Vec<f32> {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let scene = Scene::preset_mass("sun", mass, world()).unwrap().with_spin(beta).unwrap();
    scene.planes(world(), &physics, &elements).unwrap().0
}

/// m1_contrat.md §1.9 (G-SPIN): the turning given is (2/5) M a² Ω within 0.5 %, clockwise on the screen; each cell gains the
/// momentum Σ Ω × r and the energy ½ Σ Ω² r² about the cloud's own centre, and nothing else of it moves.
#[test]
fn a_spin_gives_the_turning_of_a_disk_that_turns_as_one_piece() {
    let (w, cells) = (world().width as usize, world().cells());
    for (name, mass) in preset_masses() {
        let (still, p) = (planes(mass), spun(mass, SPIN_SHARE));
        let (omega, a) = (rate(mass, 0.01), cloud_shape(mass).a);
        let (mut turning, mut energy) = (0.0, 0.0);
        for i in 0..cells {
            let (dx, dy) = ((i % w) as f64 + 0.5 - 300.0, (i / w) as f64 + 0.5 - 200.0);
            let (px, py) = (f64::from(p[cells + i]), f64::from(p[2 * cells + i]));
            turning += dx * py - dy * px;
            energy += f64::from(p[3 * cells + i]) - f64::from(still[3 * cells + i]);
        }
        let want = 0.4 * mass * a * a * omega;
        println!("{name}: a = {a:.2}, Ω = {omega:.5}, edge speed {:.3}, turning {turning:.5e} against (2/5) M a² Ω = {want:.5e}, off {:.2e}", omega * a, turning / want - 1.0);
        assert!((turning / want - 1.0).abs() <= 5e-3, "{name}: turning {turning}, not {want}");
        assert!((energy / (0.5 * want * omega) - 1.0).abs() <= 5e-3, "{name}: energy gained {energy}, not {}", 0.5 * want * omega);
        assert!(p[..cells] == still[..cells] && p[4 * cells..] == still[4 * cells..], "{name}: the mass and the composition are the still cloud's");
    }
    // Off the world's centre and in a world made larger, cell by cell: r is from the cloud's own centre. x to the right, y down:
    // above the centre the gas goes right, so the disk turns clockwise on the screen.
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let object = |spin: f64| Object::Preset { preset: "sun".into(), x: 180.25, y: 230.5, mass: UNIT_MASS, spin };
    let mut scene = Scene::preset("sun", world()).unwrap();
    let larger = WorldConfig::new(640, 416).unwrap();
    let load = |scene: &Scene| scene.planes(larger, &physics, &elements).unwrap().0;
    scene.objects = vec![object(0.0)];
    let still = load(&scene);
    scene.objects = vec![object(0.25)];
    let p = load(&scene);
    let (w, cells, omega) = (640, larger.cells(), rate(UNIT_MASS, 0.25));
    let floor = physics.get("sigma_floor").unwrap() as f32;
    let mut covered = 0;
    for i in 0..cells {
        let (dx, dy) = ((i % w) as f64 + 0.5 - 200.25, (i / w) as f64 + 0.5 - 238.5);
        let sigma = f64::from(still[i]);
        let on = still[i] != floor;
        covered += usize::from(on);
        let v = if on { [-omega * dy, omega * dx] } else { [0.0, 0.0] };
        for (c, v) in [(1, v[0]), (2, v[1])] {
            let got = f64::from(p[c * cells + i]);
            assert!((got - sigma * v).abs() <= 2e-7 * (sigma * v).abs(), "cell {i}, channel {c}: {got} against {}", sigma * v);
        }
        let (e, e0) = (f64::from(p[3 * cells + i]), f64::from(still[3 * cells + i]));
        let gain = 0.5 * sigma * (v[0] * v[0] + v[1] * v[1]);
        assert!((e - e0 - gain).abs() <= 3e-7 * e, "cell {i}: E gains {}, not {gain}", e - e0);
    }
    assert!(covered > 4900, "{covered} cells");
    let above = (238 - 20) * w + 200;
    assert!(p[cells + above] > 0.0, "above its centre the cloud goes right");
}

/// m1_contrat.md §1.9 (G-SPIN): at β 1 the turning alone holds the cloud up — Ω² r is the grid's own pull within G-GRAV1's 2 %
/// from r = 5 cells to a − 5. The pull is one solve of the stored planes, never the disk's closed form.
#[test]
fn at_beta_one_the_turning_balances_the_grids_own_gravity() {
    let sigma_vac = Physics::shipped().unwrap().get("sigma_vac").unwrap();
    let (w, h, cells) = (world().width as usize, world().height as usize, world().cells());
    for (name, mass) in preset_masses() {
        let p = spun(mass, 1.0);
        let field = Gravity::new(1.0).field(&sigma(&p), sigma_vac, w, h).unwrap();
        let a = cloud_shape(mass).a;
        let (mut worst, mut at, mut count) = (0.0, 0.0, 0);
        for i in 0..cells {
            let (dx, dy) = ((i % w) as f64 + 0.5 - 300.0, (i / w) as f64 + 0.5 - 200.0);
            let r = dx.hypot(dy);
            if !(5.0..=a - 5.0).contains(&r) {
                continue;
            }
            let u = f64::from(p[cells + i]).hypot(f64::from(p[2 * cells + i])) / f64::from(p[i]);
            let pull = -(field.gx[i] * dx + field.gy[i] * dy) / r;
            let off = (u * u / r / pull - 1.0).abs();
            count += 1;
            if off > worst {
                (worst, at) = (off, r);
            }
        }
        println!("{name}: a = {a:.2}, {count} cells, u²/r against the grid's pull: worst {:.3} % at r = {at:.1}", worst * 100.0);
        assert!(count > 3000, "{count} cells");
        assert!(worst <= 0.02, "{name}: u²/r is {:.3} % off the grid's pull at r = {at:.1}", worst * 100.0);
    }
}

/// m1_contrat.md §1.9 (G-SPIN): without a spin the clouds are M0's bit for bit — the loaded one, the dropped one and every
/// preset in scenes/ — and `calibrate`, `bench` and scenes/ ask for none. The fingerprints were taken on the tree before the
/// spin (M1-T13, linux-pc); they move with assets/physics.json, assets/elements.json and §2.10's profile, never with a spin.
#[test]
fn without_a_spin_the_clouds_are_m0s_bit_for_bit() {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let pinned = [
        (1.0, 0x0720_04d4_1a6f_b035, 0xf7e8_74fe_e4be_e4e3),
        (3.0, 0xb270_8bd6_97fa_cd0d, 0xa453_28e7_9d85_a746),
        (5.7, 0x02c5_5860_2e18_f4ad, 0x1878_7cc8_34a2_8f1a),
    ];
    for (m, loaded, dropped) in pinned {
        let mass = m * UNIT_MASS;
        let drop = preset_cloud("sun", mass, [250.5, 190.5], world(), &physics, &elements).unwrap();
        assert_eq!(fingerprint(planes(mass)), loaded, "the loaded cloud of {m} M0");
        assert_eq!(fingerprint(spun(mass, 0.0)), loaded, "a spin of 0 at {m} M0");
        assert_eq!(fingerprint(drop.sigma.iter().copied().chain([drop.t])), dropped, "the dropped cloud of {m} M0");
    }
    // `bench` and `calibrate` make their clouds by these two calls, and never by the one that spins.
    for name in ["sun", "massive", "giant"] {
        assert_eq!(Scene::preset(name, world()).unwrap().spin(), 0.0, "preset:{name}");
        assert_eq!(Scene::preset_mass(name, 5.0 * UNIT_MASS, world()).unwrap().spin(), 0.0, "{name} at a mass");
    }
    for (file, source) in [("bench.rs", include_str!("../../src/bench.rs")), ("calibrate.rs", include_str!("../../src/calibrate.rs"))] {
        assert!(source.contains("Scene::preset"), "{file} makes its cloud elsewhere: read it again");
        assert!(!source.contains("with_spin") && !source.contains("SPIN_SHARE"), "{file} asks for a spin");
    }
    let mut presets = Vec::new();
    for entry in std::fs::read_dir(scenes_dir()).unwrap() {
        let path = entry.unwrap().path();
        let text = path.extension().is_some_and(|e| e == "json").then(|| std::fs::read_to_string(&path).unwrap());
        // An edits file (§2.12.5) is a list, not a scene.
        let Some(text) = text.filter(|t| !t.trim_start().starts_with('[')) else { continue };
        let scene = Scene::parse(&text, &elements).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
        assert_eq!(scene.spin(), 0.0, "{} spins", path.display());
        if scene.objects.iter().any(|o| matches!(o, Object::Preset { .. })) {
            presets.push((path.file_name().unwrap().to_string_lossy().into_owned(), fingerprint(scene.planes(scene.world, &physics, &elements).unwrap().0)));
        }
    }
    presets.sort();
    assert_eq!(presets, [("sun_disk.json".to_string(), 0x0720_04d4_1a6f_b035), ("two_suns.json".to_string(), 0xee1f_7599_59f2_e245)]);
}
