//! The one GPU test binary (R11): every GPU scope adds a module here and runs `--test gpu <module>::`.
//! Every test that touches a GPU prints the adapter it ran on as `SR-ADAPTER …` (R13); read it with `--nocapture`.

use sr_engine::gpu::Gpu;

/// The device helper every GPU module uses: the adapter named by SR_TEST_ADAPTER (a name substring, as
/// `--adapter`), else wgpu's high-performance pick — which on a three-GPU box may be the 5090 or the Quadro
/// (Hazards), so a test that needs a particular adapter names it. Prints `SR-ADAPTER …`.
#[allow(dead_code)]
pub fn device() -> Gpu {
    let query = std::env::var("SR_TEST_ADAPTER").ok().filter(|s| !s.trim().is_empty());
    let gpu = pollster::block_on(Gpu::new_headless(query.as_deref()))
        .unwrap_or_else(|e| panic!("no test device (SR_TEST_ADAPTER={query:?}): {e}"));
    println!("{}", gpu.info.sr_adapter_line());
    gpu
}

/// M0-T3 — the cell state and the step loop (contract §2.2, §2.8, §1.3.2, §1.3.4).
mod state;

/// M0-T18 — the side fields and the booking layout (contract §2.2, §1.9.1, §2.9, §1.3.4).
mod booking;

/// M0-T19 — P8 complete and the equation of state on the GPU (contract §1.3.2, §2.3.2–§2.3.3, §2.7, §2.9).
mod floors;

/// M0-T20 — P1 Δt, P9's reduction and the non-finite guard (contract §1.3.2, §1.3.4, §2.3.5, §3.3).
mod dt;

/// M0-T21 — the active box (contract §1.3.3, §1.3.2, §1.3.4); `box` is a reserved word, hence the raw name.
mod r#box;

/// M0-T22 — a frame of steps and the collapse latch (contract §1.8.3, §1.8.5, §1.8.7, §3.1).
mod latch;

/// M0-T23 — GPU timestamps, the cost per step and `headless --timing` (contract §1.8.3, §2.12.2, §3.1, §3.3, §6.2.2).
mod timing;

/// M0-T25 — scene files and `headless --scene --world --edge` (contract §2.12.1, §2.12.4, §2.10, §2.8, §3.3).
mod scene;

/// M0-T26 — state dumps (contract §2.12.3, §0.5 [M0-T26], §3.1, §3.3, §1.3.4).
mod dump;

/// M0-T29 — gravity on the CPU twin (contract §1.4, §5.1's G-GRAV1 and G-GRAV2); M0-T31 — P2 on the GPU, the same oracles.
mod grav;

/// M0-T30 — the GPU FFT and the convolution over the box (contract §1.3.3, §1.4.2, §6.2.2).
mod fft;

/// M0-T33b — gas flow on the CPU twin (contract §2.3.4, §2.8, §5.1's G-SOD); M0-T34 — P4 on the GPU, the same oracle.
mod sod;

/// M0-T35 — the leave and bounce edges and escaped mass, on the twin and on P4 (contract §2.8, §2.9, §5.1's G-EDGE).
mod edges;

/// M0-T36 — gravity's source in the flow, graded by the cold collapse (contract §1.4.2, §5.1's G-COLL).
mod collapse;

/// M0-T37 — the twin's step driver and `headless --cpu-reference` (contract §1.3.2, §1.7, §3.3).
mod twin;

/// M0-T38 — the GPU against the CPU twin, 64 × 64 scenes, 200 steps (contract §5.1's G-REF, §6.7).
mod cpu_gpu;

/// M0-T41 — heat and light on the CPU twin (contract §2.4, §5.1's G-HEAT1, G-HEAT2, G-FLD); M0-T42 — P5 on the GPU, the same oracles.
mod heat;

/// M0-T43 — the radiation force in the flow, on the twin and on P4 (contract §2.4.4, §1.3.2).
mod radforce;

/// M0-T44b — burning on the CPU twin (contract §1.6, §2.5.2, §5.1's G-BURN and G-ORDER).
mod burn;

/// M0-T45 — neutrino cooling and the iron gate on the CPU twin (contract §2.5.3, §1.6.2's N_Fe, §1.8.5's latch trigger).
mod neutrino;

/// M0-T50 — sinks on the CPU twin (contract §1.4.3, §2.6, §5.1's G-SINK); M0-T51 — P3 on the GPU, the same cases.
mod sink;

/// M0-T80 — the cell image and the four views (contract §1.11, §1.10.2, §1.8.3, §4.11).
mod views;

/// M0-T127a — «Fit to view»'s histogram: the matter's extent in log T and log Σ (contract §1.11 [M0-R12]).
mod extents;

/// M0-T81 — the glow of the Glow view (contract §1.11, §4.11).
mod glow;

/// M0-T82 — frames from headless runs (contract §3.3, §6.3, §1.11).
mod frames;

/// M1-T19a — the side view of a black hole, its picture without the bleed (m1_contrat.md §1.11, G-LENS).
mod lens;

/// M0-T2 — the adapter choice (contract §6.1–§6.3, §6.2.2).
mod adapter {
    use super::device;
    use sr_engine::gpu::{match_adapter, AdapterDesc, Gpu, GpuError};

    fn desc(name: &str, backend: wgpu::Backend) -> AdapterDesc {
        AdapterDesc {
            name: name.to_string(),
            backend,
            driver: "test-driver".to_string(),
            device_type: wgpu::DeviceType::DiscreteGpu,
        }
    }

    /// linux-pc's three GPUs as wgpu lists them, the RTX 5090 on two backends (DX12 first, as a Windows box may).
    fn fixed_list() -> Vec<AdapterDesc> {
        vec![
            desc("NVIDIA GeForce RTX 5090", wgpu::Backend::Dx12),
            desc("NVIDIA GeForce RTX 5090", wgpu::Backend::Vulkan),
            desc("Quadro RTX 4000", wgpu::Backend::Vulkan),
            desc("llvmpipe (LLVM 19.1.1, 256 bits)", wgpu::Backend::Vulkan),
        ]
    }

    #[test]
    fn match_is_case_insensitive() {
        let list = fixed_list();
        assert_eq!(match_adapter(&list, "quadro rtx 4000").unwrap(), 2);
        assert_eq!(match_adapter(&list, "QUADRO").unwrap(), 2);
        assert_eq!(match_adapter(&list, "LLVMPIPE").unwrap(), 3);
    }

    #[test]
    fn match_is_a_substring_of_the_name() {
        let list = fixed_list();
        assert_eq!(match_adapter(&list, "4000").unwrap(), 2);
        assert_eq!(match_adapter(&list, "pipe (llvm").unwrap(), 3);
        assert!(match_adapter(&list, "RTX 4000 Quadro").is_err(), "a substring, not a bag of words");
    }

    #[test]
    fn match_prefers_vulkan_when_a_name_matches_on_two_backends() {
        let list = fixed_list();
        assert_eq!(match_adapter(&list, "RTX 5090").unwrap(), 1, "the Vulkan entry, not the DX12 one listed first");
        let only_dx12 = vec![desc("Intel(R) Arc(TM) Graphics", wgpu::Backend::Dx12)];
        assert_eq!(match_adapter(&only_dx12, "arc").unwrap(), 0, "no Vulkan twin: the other backend still matches");
    }

    #[test]
    fn match_on_several_names_takes_vulkan_then_list_order() {
        let list = fixed_list();
        // "RTX" is in the 5090 (two backends) and the Quadro: Vulkan first, then the order wgpu listed them.
        assert_eq!(match_adapter(&list, "rtx").unwrap(), 1);
    }

    #[test]
    fn no_match_is_an_error_naming_every_adapter_seen() {
        let list = fixed_list();
        match match_adapter(&list, "Radeon") {
            Err(GpuError::NoMatch { query, seen }) => {
                assert_eq!(query, "Radeon");
                assert_eq!(seen, list);
                let text = GpuError::NoMatch { query, seen }.to_string();
                for a in &list {
                    assert!(text.contains(&a.name), "the message must name {:?}: {text}", a.name);
                }
                assert!(text.contains("Radeon"), "the message must echo the query: {text}");
            }
            other => panic!("expected NoMatch, got {other:?}"),
        }
    }

    /// Every adapter wgpu lists on this box, once per name (a name on two backends is reached by name through
    /// Vulkan; the rule's own test covers the other twin).
    fn live_adapters() -> Vec<AdapterDesc> {
        let instance = sr_engine::gpu::headless_instance();
        let mut list: Vec<AdapterDesc> = pollster::block_on(sr_engine::gpu::list_adapters(&instance))
            .iter()
            .map(|a| (&a.get_info()).into())
            .collect();
        for a in &list {
            println!("listed: {a}");
        }
        let mut names = std::collections::HashSet::new();
        list.retain(|a| names.insert(a.name.clone()));
        list
    }

    /// The box's name as the harness reads it (verify.py's `this_box`): $PB_BOX, else the host name, lower case.
    fn this_box() -> String {
        std::env::var("PB_BOX")
            .ok()
            .filter(|b| !b.trim().is_empty())
            .or_else(|| std::fs::read_to_string("/proc/sys/kernel/hostname").ok())
            .unwrap_or_default()
            .trim()
            .to_lowercase()
    }

    #[test]
    fn live_this_boxs_adapters_are_listed() {
        // One check, one route per box (R15): linux-pc and laserax-ai-server are both Linux, so the host name picks.
        let expected: &[&str] = if cfg!(windows) {
            &["RTX 4080 Laptop", "Intel(R) Arc"]
        } else {
            match this_box().as_str() {
                "laserax-ai" => &["Quadro RTX 4000", "RTX 5090", "llvmpipe"],
                "laserax-ai-server" => &["RTX 4090", "RTX 3060", "llvmpipe"], // R18's GPU box (M0-D80's probe)
                other => panic!("no adapter list for box {other:?}: name its adapters here (R15)"),
            }
        };
        let list = live_adapters();
        let missing: Vec<&&str> = expected
            .iter()
            .filter(|e| !list.iter().any(|a| a.name.to_lowercase().contains(&e.to_lowercase())))
            .collect();
        assert!(missing.is_empty(), "adapters missing on this box: {missing:?}; wgpu lists: {list:?}");
    }

    #[test]
    fn live_one_device_per_adapter_found_by_a_differently_cased_name() {
        let list = live_adapters();
        assert!(!list.is_empty(), "no adapter listed at all");
        for a in &list {
            // The query is the name in lower case: the device must still be this adapter's (§6.1).
            let query = a.name.to_lowercase();
            let gpu = pollster::block_on(Gpu::new_headless(Some(&query)))
                .unwrap_or_else(|e| panic!("no device for {:?}: {e}", a.name));
            println!("{}", gpu.info.sr_adapter_line());
            assert_eq!(gpu.info.name, a.name, "asked for {query:?}");
            let on_vulkan = gpu.seen.iter().any(|s| s.name == a.name && s.backend == wgpu::Backend::Vulkan);
            if on_vulkan {
                assert_eq!(gpu.info.backend, wgpu::Backend::Vulkan, "{}: Vulkan wins when listed (§6.1)", a.name);
            }
            assert!(gpu.seen.iter().any(|s| s.name == a.name), "the chosen adapter is in the list seen");
        }
    }

    #[test]
    fn live_device_limits_equal_webgpu_defaults_never_the_adapters_own() {
        for a in live_adapters() {
            let gpu = pollster::block_on(Gpu::new_headless(Some(&a.name))).unwrap();
            println!("{}", gpu.info.sr_adapter_line());
            let adapter_limits = gpu.adapter.limits();
            assert_eq!(gpu.device.limits(), wgpu::Limits::default(), "{}: the device's limits", a.name);
            // No native-only feature (§6.2.2): WebGPU's timestamp-query alone, and only where the adapter offers it.
            let offered = gpu.adapter.features() & wgpu::Features::TIMESTAMP_QUERY;
            assert_eq!(gpu.device.features(), offered, "{}: no feature but timestamp-query where offered", a.name);
            // The point of the case: this adapter could have given more, and the device must not have taken it.
            println!(
                "{}: adapter allows {} B workgroup storage, device has {} B",
                a.name,
                adapter_limits.max_compute_workgroup_storage_size,
                gpu.device.limits().max_compute_workgroup_storage_size
            );
            assert_eq!(gpu.device.limits().max_compute_workgroup_storage_size, 16_384);
            assert_eq!(gpu.device.limits().max_compute_invocations_per_workgroup, 256);
            assert_eq!(gpu.device.limits().max_storage_buffers_per_shader_stage, 8);
        }
    }

    #[test]
    fn live_default_pick_prints_which_adapter_it_is() {
        // SR_TEST_ADAPTER unset: wgpu's high-performance pick. No later test may rely on it being the 5090.
        let gpu = pollster::block_on(Gpu::new_headless(None)).expect("a high-performance adapter");
        println!("{}", gpu.info.sr_adapter_line());
        assert!(gpu.seen.iter().any(|s| s == &gpu.info), "the pick is one of the adapters listed");
        // And the helper every later GPU module uses reaches a device too (SR_TEST_ADAPTER, else this pick).
        let _ = device();
    }

    #[test]
    fn live_no_match_names_every_adapter_the_box_has() {
        let listed = live_adapters();
        let err = pollster::block_on(Gpu::new_headless(Some("no-such-gpu-xyz"))).err().expect("must not match");
        let text = err.to_string();
        println!("{text}");
        assert!(matches!(err, GpuError::NoMatch { .. }), "{err:?}");
        for a in &listed {
            assert!(text.contains(&a.name), "the error must name {:?}: {text}", a.name);
        }
    }
}

/// M0-T53 — neutrino heating on the CPU twin (contract §2.5.4, §1.6.4); M0-T54 — P7 on the GPU, the same cases.
mod nuheat;

/// M0-T56 — the block summary (contract §1.9.1, §1.3.4, §3.1).
mod summary;

/// M0-T57 — the ledger (contract §2.9, §2.12.2, §5.3's G-CONS): the terms, the invariants and summary.json's `ledger`.
mod ledger;

/// M0-T60 — the observers in headless runs (contract §1.9, §2.12.2, §3.3): `--until`, events.jsonl, summary.json's events and objects.
mod observe;

/// M0-T61 — the preset cloud at a given mass (contract §2.1, §2.10): its mass, radius and cap, U_th / |W| by mass ([M0-D163]), composition.
mod preset;

/// M0-T62 — no artificial fragmentation: the rippled disk cloud collapsing to 100 × its central Σ (contract §2.3.5, §1.9.2, §5.1's G-JEANS).
mod jeans;

/// M0-D50 — the Sun-like preset's main sequence on the shipped constants (contract §0.5 [M0-D50], §2.5.1, §2.7, §2.10).
mod sunburn;

/// M0-T65 — the calibration file, its physics hash and the refusal (contract §2.11, §3.3, §5.4's G-CAL); no GPU.
mod calibration;

/// M0-T66b — `calibrate`, items 1–2: the cold ceilings from the sheet, the `--out` merge, K9 and sigma_bh (contract §2.11, §2.6, §3.3); no GPU.
mod calibrate_cold;

/// M0-T67 — the cold ceiling holds: the sheet's sequence and limit, the ceiling's two sides, the pure Σ² radius, and one resolved grid disk held on the GPU and the twin (contract §5.1's G-CORE [M0-R4]).
mod cold_core;

/// M0-T68 — `calibrate`, items 3–4: the bisection driver on stubbed outcomes, each item's sides, the new arguments (contract §2.11, §3.3); no GPU.
mod calibrate_bisect;

/// M0-T69 — the real-equivalent translations: mass and temperature, their anchors, inverse and extensions (contract §1.10, §5.4's G-READ); no GPU.
mod readouts;

/// M0-T70 — `calibrate`, items 5–6: the order (K9), the presets' masses, the Sun's life, the top rung, the stage durations and the gas speed, on stubbed lives (contract §2.11, §1.8.2, §1.10.1); no GPU.
mod calibrate_order;

/// M0-T74 — the three presets at calibration's masses and several clouds (contract §2.10, §5.2's G-MULTI).
mod multi;

/// M0-T76 — player edits on the GPU, P0 (contract §1.3.2 P0, §1.12, §2.9, §3.1).
mod edit;

/// M0-T77 — the edits file and `headless --edits` (contract §2.12.5, §3.3).
mod edits_file;

/// M0-D134 — the stage a live preset life shows, frame by frame (contract §1.9.3, §1.9.4, §4.6).
mod stage_order;

/// M0-D71 — the held core on the CPU twin (contract §2.7, §2.3.4, §1.4.2 [M0-TG2], §5.1's G-REST).
mod held_core;

/// M0-T103 — the visible life: each preset's displayed stages against §5.2's G-STAGES rows (contract §1.9.3, §5.2, §0.5 [M0-T103]).
mod stages;

/// M0-T104 — each ending as predicted (contract §5.2's G-END; §1.9.5, §2.12.2).
mod endings;

/// M0-T105 — touch any time (contract §5.2's G-TOUCH).
mod touch;

/// M1-TR1b — `touch`'s plant on a short window (a plant's own `cmd`); `touch::` does not match it.
mod touch_window;

/// M0-T106 — conservation over whole lives (contract §5.1's G-CONS).
mod conservation;

/// M1-TR1a — `conservation`'s plants on short windows (a plant's own `cmd`); `conservation::` does not match it.
mod conservation_window;

/// M0-T107 — the age clock over a touched life (contract §5.4's G-AGE).
mod age;

/// M1-TR1a — `age`'s plants on short windows (a plant's own `cmd`); `age::` does not match it.
mod age_window;

/// M0-T98b — the clocks' order (contract §5.2's G-SQUEEZE; K1–K3).
mod squeeze;

/// M0-T99b — every life fits the world (contract §5.2's G-FIT, §0.5 [M0-T99a]).
mod fit;

/// M0-T100 — virial equilibrium: the Sun-like preset 20 τ_dyn after ignition (contract §5.1's G-VIR).
mod virial;

/// M0-T101 — the thermostat: the Sun-like at X_H,c = 0.5 takes a +10 % kick to its centre (contract §5.1's G-THERMO).
mod thermostat;

/// M0-T109 — the bench: §1.8's frame loop drawn offscreen, bench.json, `life_wall_s` and `off_cap` (contract §3.3, §5.3's G-FPS and G-TOP).
mod bench;

/// M0-T110 — G-WARP: 2,000 steps of the Sun-like at ×0.1, ×1 and Max, the slow-down on and off, bit-identical dumps (contract §5.3).
mod warp;

/// M0-T112 — G-FPS: the Sun-like preset's frames on the Quadro RTX 4000, 600 at each numbered rung and the whole life at Max
/// (contract §5.3).
mod fps;

/// M0-T113 — G-TOP: the Sun-like life at Max on the Quadro RTX 4000, every frame exactly its N_max; `life_wall_s` and the mean speed
/// reported (contract §5.3).
mod top;
