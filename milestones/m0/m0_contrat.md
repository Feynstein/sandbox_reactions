# M0 Contract — Sandbox Reactions: the engine and a star's life   [sections marked FROZEN are immutable]

Authored by M0-TC on 2026-10-08, on linux-pc. The single source for every M0 build block: the
layout, registries, formulas, constants, interfaces, exact English strings, design tokens and the
guarantees that check them (PLAYBOOK §9, §14.4). The lead's rulings Q1–Q5 and M0-TC's declared
defaults D1–D12 are recorded verbatim in reports/contract_rulings.md. Research is cited by report:
SP-E<n> (star_physics.md), SM-E<n> / SM-O<n> / SM-C<n> (sim_models.md evidence, oracles, local
checks), TW-E<n> / TW-M<n> / TW-R<n> (time_warp.md evidence, measurements, recommendations), ES-E<n>
(engine_stack.md); K1–K9 are star_physics.md's squeeze invariants; B<n> and I<n> are
sandbox_interview.md's behaviours and inferences. A claim this contract adds carries its own URL and
access date; "my arithmetic" and "opinion" keep the research reports' meaning.

## §0 Conventions & precedence
- **0.1 Scope.** The first contract of the project: purely additive, nothing to override. Inside M0
  a FROZEN clause prevails over §5, and §5 over the rest; where a research report disagrees with
  this contract, this contract wins and the report is history.
- **0.2 FROZEN at authoring** — the lead's rulings, each beside the lead's words: Q1 gravity (§1.4.1),
  Q2 the top rung's frame rate (§1.8.6; the top speed itself ruled at M0-TJ2, §0.5), Q3 stand-in laws (§1.6.4), Q4 browsers without WebGPU
  (§6.2.4), Q5 the dependency gate (§1.2). They change only by a new question to the lead.
- **0.3 Amendments** happen in place, by a PLAN task, tagged `[M0-<id>]`. A §5 clause counts as
  frozen once its scope has a GO `verify.py --redarm` record; the next PLAN task marks it
  `FROZEN [<id>]` (PLAYBOOK §9: a clause that names its enforcement is frozen only once proven red).
- **0.4 Measured numbers never live here.** Everything the physics must measure — the ending
  thresholds, the sandbox side of each readout anchor, the top rung, stage durations, the render
  reserve — lives in `assets/calibration.json` (§2.11), written by `sandbox-reactions calibrate`.
  This contract fixes how each is measured and the bounds it must meet, stated now, before any
  code: no tolerance here may be chosen after seeing a result. A tolerance a measured run proves
  unsatisfiable is re-set only by a PLAN amendment that asks the lead ("Changes by asking" covers
  formulas, never a bypass that makes a failing check pass) — never loosened inside a build block.
- **0.5 Declared overrides** (PLAYBOOK §9 — passage · what replaces it · why):
  - [M0-T5] §1.2's "Features: eframe `wgpu`" · eframe `wgpu_no_default_features` (with `wayland`, `x11`,
    `default_fonts`) · in eframe 0.36.2 `wgpu` also turns on egui-wgpu's defaults, i.e. wgpu's `webgl` and `gles`
    (measured, `cargo tree -e features -i wgpu`), against §1.2's own "no `webgl`" (Q4); the same renderer, no package
    added — the lead's answer at M0-T5, 2026-10-09: «wgpu_no_default_features (Recommended)».
  - [M0-T14] §5.4 G-LIC's list ("a missing licence or any other … is NO-GO") · the same, plus one named exception: package 
    `epaint_default_fonts` with exactly the expression `(MIT OR Apache-2.0) AND OFL-1.1 AND Ubuntu-font-1.0`; any other
    package or a changed expression stays NO-GO and an ask · eframe's approved `default_fonts` (§1.2) pulls that crate, which
    bundles font files (data, not GPL-family code), measured by `cargo metadata` on 2026-10-10 (164 packages native, 143
    wasm32; no other refusal) — the lead's answer at M0-T14, 2026-10-10: «Named exception (Recommended)».
  - [M0-V2] §5's scope names written with a hyphen — `grav-force`, `grav-selfforce`, `heat-rkl2`, `heat-limiter`,
    `burn-cell`, `burn-order`, `top-speed`, `watch-only` · the same names with `_` for `-` (`grav_force` … `watch_only`),
    and every scope name so (the plan's R17); the checks, their cases and their plants unchanged · verify.py takes scope
    names of letters, digits and `_` only — measured at M0-T16 (G-WATCH's scope shipped as `watch_only`) and at M0-V2
    (`verify.py watch-only` → « unknown scope(s): watch-only ») — the lead's answer at M0-V2, 2026-10-10: «Yes, rename
    once (Recommended)».
  - [M0-T26] §2.12.3's header `{"version": 1, "width", "height", "step", "sim_time", "channels", "sinks"}` · the same
    plus one key, `"resume": {"dt", "dt_next", "latch_since", "box": [x0, y0, w, h, fft_w, fft_h, from_step, fits],
    "box_args": [6 words]}` — Δt_n and Δt_{n+1}, the latch's sim time since its last set (§1.8.5) and the active box's
    record and indirect sizes (§1.3.3) at the dump's step boundary; version stays 1, the planes unchanged, a header
    without it (or with any other key) refused · a resumed run is bit-identical to the straight one (§1.3.4) only with
    these records, and none can be rebuilt from the cells: a latch set within 1.0 t.u. before the dump would fire again
    on a resume that starts armed (measured, `dump` scope's control case) — the lead's answer at M0-T26, 2026-10-11:
    «Add one header key (Recommended)».
  - [M0-V4] §2.8's "any width and height that are multiples of 8 within [64, 2048]" · the same with gravity off; with
    gravity on (§2.12.1's `gravity` switch, on by default), each axis at most 1024 cells — a wider or taller world is
    refused when its step is built (`headless` exit 4, « SR-ERROR bad arguments: gravity over a 1032x400 world: box axis
    of 1032 cells pads outside 32..=2048 »); 4096-point FFTs wait for the milestone that picks the world's size by
    graphics card (B21) · §1.3.3 pads a box axis to the smallest power of two ≥ 2 × its cells, so a box over 1024 cells
    needs 4096 points, past the GPU FFT's 2048 (one row in WebGPU's default 16,384 B of workgroup memory, M0-T30) and the
    twin's; no M0 surface makes such a world (§2.8: the UI never changes it) — measured on win-laptop, 2026-10-12:
    `--world 1024x400` exit 0, `1032x400` and `2048x2048` exit 4 — the lead's answer at M0-V4, 2026-10-12: «Cap at 1024
    (Recommended)».
  - [M0-D28] §3.6's launchers — start.sh « wait for Enter, `launch.py stop` », start.bat « `py -3.12 tools\pb\launch.py
    stop` » · `launch.py stop <the service it started> --task launcher` (start.sh `"$service"`, start.bat `%SERVICE%`,
    start.ps1 `$Service`), and
    every test script's cleanup names its service too · launch.py's records are the box's, not the task's (`--task` names
    only the log): a bare stop takes every service, a parallel scope's included — measured on linux-pc, 2026-10-13: the
    desktop scope's launcher case stopped the web scope's server mid-smoke in M0-T34's claim run (ERR_CONNECTION_REFUSED),
    and a decoy web server forced beside the launcher was stopped 2 of 2, untouched 3 of 3 after — the lead's answer at
    M0-D28, 2026-10-13: «Launchers stop their own (Recommended)».
  - [M0-T39] §5.3 G-BOX's "The Sun-like preset, 2,000 steps, box against whole world: mass, momentum, energy and each
    species' mass equal within 10⁻⁶ relative (f64 sums); a blob … loses no mass in bounce mode (10⁻⁶)" · every sum (mass,
    momentum, energy, each species' mass) within 10⁻⁶ of its scale at step 200, the box then still inside the world
    (asserted); mass and each species' mass within 10⁻⁶ at 2,000; the blob graded on its masses (momentum leaves its wake
    unbooked, §2.7 [M0-T19]) · "FFT sizes differ in round-off only" holds per step, not over 2,000: on the RTX 5090
    (2026-10-13) momentum differs by 1.7 × 10⁻⁸ of its scale at step 1, 1.4 × 10⁻⁷ at 200 and 3.1 × 10⁻⁶ at 2,000, energy
    4.4 × 10⁻⁶ at 2,000 — the collapse grows gravity's round-off; with gravity off the two runs are bit-identical at 2,000,
    and by 2,000 the box has grown to the whole world, so the late steps test none of it — the lead's answer at M0-T39,
    2026-10-13: «1e-6 at step 200 (Recommended)».
  - [M0-V5] §5.1 G-REF's "≤ 10⁻⁴ absolute in each X" · the same where both runs hold Σ ≥ 100 × Σ_vac (= Σ_floor / 10⁻⁴,
    the cell set M0-T38 graded); the bands, scenes and steps unchanged · a vacuum cell holds P8's floor gas, its fractions
    whatever the cell last held or pure hydrogen as uploaded, and which cells P8 resets turns on f32 against f64 at Σ_vac:
    measured on linux-pc, 2026-10-13, RTX 5090, scenes/ref_disk.json, 200 steps — over every cell |ΔX| 2.2 × 10⁻³ (x_He, at
    a cell holding Σ_floor in both runs), on the cell set 3.9 × 10⁻⁶; the same disk over a Σ_floor background carrying its
    own composition (H 0.75, He 0.25), 4.8 × 10⁻⁷ over every cell — the lead's answer at M0-V5, 2026-10-13: «Amend G-REF
    (Recommended)».
  - [M0-V5] §5.1 G-SOD's "on a 400 × 4 strip (bounce edges)" · on a 400 × 64 world of identical rows (bounce edges), the
    CPU twin graded on its first four rows (the 400 × 4 strip), the GPU on all 64, which must stay identical; the states,
    γ, read time, oracle and tolerances unchanged · §2.8 keeps a world side at 64 cells or more (WorldConfig refuses less,
    and every scene file is parsed through it), so the scene cannot be 400 × 4 (M0-T33b) — the lead's answer at M0-V5,
    2026-10-13: «Amend G-SOD (Recommended)».
  - [M0-T42] §2.4.3's "If s > 32 in any step the run prints `SR-WARN heat stages <s>` … an implicit solver is a PLAN decision,
    never a silent switch" · the same warning, with s the stages Δt needed; the GPU's P5 records 32 stage dispatches, and a cell
    whose own Σ_f K_f / C would alone need more than 32 stages over Δt has each face it touches capped at
    K ≤ 0.999 · (32² + 32 − 2)/(4Δt) · C/4 (C the smaller gas side's), so every cell fits 32 stages over the full Δt and only the
    stiff cells' heat lags (energy kept, F the capped flux); a step with no such cell is §2.4.3's scheme untouched; the real
    fallback stays a PLAN decision · measured on linux-pc, 2026-10-14, RTX 5090 and Quadro RTX 4000, scenes/sun_disk.json:
    the flow spreads thin hot gas into the vacuum rim (Σ ≈ 2 × 10⁻⁶, T ≈ 5) — 54 stages needed at step 1, up to 3,803 within
    200 steps, 31 of the 200 over 32 (all in the first ~80) — and the GPU cannot record a step's s without reading it back —
    the lead's answer at M0-T42, 2026-10-14: «Throttle stiff faces (Recommended)».
  - [M0-D33] §2.12.3's "then each channel as a little-endian f32 plane in §2.2's order, row-major" with [M0-T26]'s `resume`
    keys · the same, then — when the run runs P5 — F's two little-endian f32 planes (`side.flux`: F_x, then F_y, row-major)
    after the 14 channels, flagged by one more `resume` key, `"flux": true|false` (always written; missing or not a boolean
    refused); a body the flag disagrees with is refused naming the flag; `load_dump` writes F into `side.flux`, and refuses F
    into a step without P5 or a step with P5 from a dump without F; version stays 1 · §2.4.4's push in step n + 1 reads the F
    step n's P5 took from the temperatures after P4, which no dumped cell can rebuild, so a heat run resumed without it pushes
    with F = 0 on its first step — measured on linux-pc, 2026-10-14, RTX 5090, M0-T43's claim: `dump`'s headless resume
    (preset:sun, 256 × 256) s_150.bin differs from the straight run's — the lead's answer at M0-T43, 2026-10-14: «Dump
    carries F (Recommended)».
  - [M0-D34] §1.6.1's "f(T) = Σ_k w_k (T / T_k)^{ν_k} for T ≥ T_thr, else 0" · each term Gamow-shaped, the non-resonant
    fusion rate's form: f(T) = Σ_k w_k (T/T_k)^{−2/3} exp(τ_k (1 − (T_k/T)^{1/3})), τ_k = 3ν_k + 2, for T ≥ T_thr, else 0 —
    equal to the power law at T_k in value and slope, its exponent then falling as real charged-particle rates' do
    (ν(T) = −2/3 + (τ_k/3)(T_k/T)^{1/3}: He 40 at T_He, ≈ 20 at 8 T_He) and bounded (ln f ≤ τ_k − 2 ln(τ_k/2) − 2, ≈ 112 for
    ν = 40); ν_k, T_k, w_k and §1.6.2's table unchanged; both sides, the twin and the GPU, read this law, and the GPU holds
    rates past f32's e^88 by a rate scale, never by clipping one record's f · measured on linux-pc, 2026-10-14, RTX 5090,
    scenes/ref_burn.json (64 × 64, Σ 30, T 100, H | He) with heat off: the power law reaches e^194 (T ≈ 18,000) in the
    runaway, the GPU clipped ln f at 60 per record and the twin did not, E relative L1 8.5 × 10⁻³ after 200 steps (He group
    booked 0.44 % apart, every other group within 10⁻⁷); with the same clip on both, 6.3 × 10⁻⁸ — the lead's answer at
    M0-D34, 2026-10-14: «Gamow-shaped terms (Recommended)», after "whats the most physically realistic way to solve this, I
    want that"; built by M0-D35.
  - [M0-D34] §2.4.3's "an implicit solver is a PLAN decision" and [M0-T42]'s face cap · P5 runs unthrottled: an implicit
    (backward-Euler) diffusion solve on the GPU, iterative over the box, specified by M0-TJ4 (method, tolerance, oracles, the
    per-step cost on the Quadro) and built after it; until then [M0-T42]'s cap stands · it must hold the 60 fps target on
    the player's mid-range hardware (the lead, 2026-10-14: "make sure itll be able to run on the players hardware however
    haha") · measured on linux-pc, 2026-10-14, RTX 5090, ref_burn.json: after the runaway, steps 45–54 need 35–549 stages,
    the GPU capped at 32 and the twin did not, so E relative L1 stays 2.8 × 10⁻² with P6 matched; from step 55 (≤ 32
    stages) the two agree to ~10⁻⁵ — the lead's answer at M0-D34, 2026-10-14: «Implicit solver (Recommended)», after "I
    want the most physically realistic outcome for that".
  - [M0-TJ4] §2.4.3's stepping (RKL2: Δt_p, the stage count s, "coefficients frozen at the start of P5", `SR-WARN heat
    stages <s>`), [M0-T42]'s face cap, [M0-D34]'s "specified by M0-TJ4", §1.3.2's P5 row ("stepped by RKL2 with s stages")
    and §1.7's heat row ("+ RKL2", "s from Δt") · P5 is one implicit step, the same on the GPU and the twin:
    (1) **the law** — each gas cell's heat potential u = a_r T⁴ (u = T under the scene's `test.constant_diffusivity`); a face
    carries F = −D_f (u_b − u_a), positive toward +x, +y, D_f = c_sb λ(R_f)/(κΣ)_f + k_cond/(a_r (T_a + T_b)(T_a² + T_b²)) —
    §2.4.1's law as the twin wrote it (its K_f = D_f a_r (T_a + T_b)(T_a² + T_b²)), R_f and (κΣ)_f as there, the vacuum
    state beyond a gas cell's vacuum or edge face (Σ_floor, T_floor, the gas side's κ and μ; u_vac = a_r T_floor⁴), vacuum
    cells not updated; under `constant_diffusivity` χ, D_f = χ C_f (C_f the two heat capacities' mean); `flux_limiter`
    false, λ ≡ 1/3; `pin_temperature`, F from the start state and nothing booked;
    (2) **the step** — backward Euler over the pass's Δt, the light law frozen and the heat exact: D_f taken once from the
    pass's start state (as RKL2's coefficients were), then for every gas cell C_i (T(u_i) − T_i⁰) + Δt Σ_f F_f(u) = 0
    (outflow positive), T(u) = (u/a_r)^{1/4} (= u under `constant_diffusivity`), C_i = Σ_i/μ_i;
    (3) **Newton passes** k = 1, 2, … — T(u) linearised at the latest iterate, T ≈ T^{k−1} + (u − u^{k−1})/(4 a_r
    (T^{k−1})³), so each pass is one symmetric positive-definite system: diagonal c_i + Σ_f D_f, c_i = C_i/(4 a_r
    (T_i^{k−1})³ Δt) (C_i/Δt under `constant_diffusivity`), −D_f between gas cells; the first iterate is the pass's start
    state (nothing kept from the previous step: a dump resumes bit-identical on [M0-T26]'s keys); a pass moves no cell's T
    by more than a factor 2 and keeps u ≥ u_vac; the passes end after the first one with Σ_i C_i |T_i^k − T_i^{k−1}| ≤ 10⁻⁶
    Σ_i C_i T_i⁰ and every |T_i^k − T_i^{k−1}| ≤ 10⁻³ T_i^{k−1} (the twin: 10⁻¹² and 10⁻¹⁰);
    (4) **the solve** of each pass — on the GPU, Jacobi-preconditioned conjugate gradients over the box's gas cells in f32,
    every reduction a fixed-order tree (§1.3.4), ending at the first round with both (r, D⁻¹r) ≤ (10⁻⁵)² Σ_i c_i
    (u_i^{k−1})² and Σ_i (C_i/Δt) ê_i² ≤ (10⁻⁵)² Σ_i (C_i/Δt) (T_i^{k−1})², ê_i = r_i/(4 a_r (T_i^{k−1})³ D_ii) (r_i/D_ii under
    `constant_diffusivity`) — D the system's diagonal; the error in u, and each cell's heat error by its Jacobi estimate,
    both held to 10⁻⁵ of the heat's own scale (the first alone weighs a cell by ~C T⁵ and lets a cold front's heat go: 11 %
    of the heat heat_spot's first pass moved, in the scratch model); on the twin, the same in f64 to 10⁻¹² — so G-REF
    compares one discretisation;
    (5) **the commit** — F_f = −D_f (u_b − u_a) at the solved u, the flux the step moved, kept for step n + 1's P4 push
    (§2.4.4), in `side.flux` and in the dump's F ([M0-D33]); R = Δt Σ of F through the gas cells' vacuum and edge faces,
    booked `radiated` and per emitting cell into §1.9.1's accumulator; E_i += C_i ((1 + δ) T(u_i) − T_i⁰) in gas cells,
    δ = −(Σ_i C_i (T(u_i) − T_i⁰) + R)/Σ_i C_i T(u_i) — the step's heat balance closed to f32's sums, δ of the order of (4)'s
    tolerance when the step converged;
    (6) **no throttle: speed gives first** — a step's P5 runs until (3)'s passes end; how many rounds a submission records
    for a step is the engine's choice, and a step whose P5 has not ended when they run out continues in the next
    submission: every later dispatch of that submission zeroed (as §1.8.5's latch zeroes them), the next one starting with
    that step's remaining rounds, its commit and its P6–P9; nothing a step computes depends on where a submission ends
    (G-WARP holds across it), and the time control counts a carried step's cost and sim time as any step's (§1.8.3–§1.8.4:
    N_max falls, the readout shows `running ×`); the only ceiling, 16 passes or 4,096 rounds in one step, commits the last
    iterate with (5)'s closure and prints `SR-WARN heat unconverged step <n> passes <k> rounds <r>` — never silent;
    (7) **the cost** — P5's mean ≤ 0.5 ms per step on the Quadro RTX 4000 (R12) for scenes/sun_disk.json (the Sun-like
    preset in the 600 × 400 world), 200 steps, `headless --timing`'s `P5 heat`, the median of 3 runs with the box's load
    named; a red goes back to the lead (§0.4)
    · M0-D34 ruled an implicit P5; measured on scratch models of the twin's law (NOT PROVEN — synthetic; tasks/M0-TJ4.md),
    linux-pc, 2026-10-14: a ref_burn-like burnt field (Σ 30, T 18,800, 32 × 32, Δt 6.3 × 10⁻³) keeps 0.5 % of its heat
    after one pass with every coefficient frozen (RKL2's way), 30 % under (2)–(3), 16 % in 256 sub-steps — the frozen T³
    cools a runaway ~30× too fast; iterating the light law too (Picard on λ) moves ≤ 3 × 10⁻⁵ of the heat but took 86–987
    rounds instead of 9 around a thin star edge, converging erratically; f32 Jacobi-PCG to (4)'s 10⁻⁵ lands within
    3 × 10⁻⁷–2.5 × 10⁻⁵ of the f64 answer's heat in 9–361 rounds a step (35 in a mild one); the Quadro is dispatch-bound (2.65 µs a
    dispatch, M0-R3; P5's 39 dispatches 0.19–0.26 ms, M0-T42), so one dispatch a round outweighs a stronger, costlier
    round — the lead's answers at M0-TJ4, 2026-10-14: «Re-solve heat, light law fixed (Recommended)», «≤ 0.5 ms per step
    (Recommended)», «Speed gives first (Recommended)»; built by M0-T117 (the twin), M0-T118 and M0-T119 (the GPU), M0-T120
    (G-STIFF), M0-T121 (the carry-over) and M0-T122 (the cost).
  - [M0-TJ4] §5.1 G-HEAT2's "RKL2 matches explicit. The same pulse by RKL2 against explicit sub-steps: σ² within 1 % … Scope
    `heat-rkl2`. Plant `rkl2-s-minus-one`: one stage too few." · G-HEAT2 · the implicit step, on G-HEAT1's pulse
    (scenes/heat_pulse.json, χ = 0.5, σ₀ = 4): (a) one pass of Δt = 24 (48 Δt_p) is its own system's solution — the twin
    within 10⁻¹⁰ of the pulse's peak of an independent tight solve written in the test, the GPU within 10⁻⁴ of the peak of
    the twin from the same f32 start — with σ² within 1 % of σ₀² + 2χt; (b) backward Euler's order, on the twin: the pulse
    to t = 24 in 6, 12 and 24 passes against explicit sub-steps of Δt = 1/64 (1,536): the largest |ΔT| e(6) ≤ 0.03 of the
    peak, e(6)/e(12) and e(12)/e(24) each within [1.8, 2.2] (computed 0.0236, 1.96 and 1.97 on a scratch copy of the
    pulse; the test's present explicit run, Δt = 0.25, is itself 1.4 × 10⁻³ of the peak off). *Standard* (backward Euler is
    first order; its σ² exact by the moment property). Scope `heat_implicit` (`heat_rkl2` renamed). Plant
    `solve-two-rounds`: each pass's solve ends after two rounds · RKL2 is retired by the line above; its stage count and
    the 32-stage warning have nothing left to grade — same pulse, same σ² band, a check that bites on the solve instead.
  - [M0-TJ4] §5.1 G-FLD's "|F| ≤ c_sb a_r T⁴ (1 + 10⁻⁶) at every face (SM-E19). *By construction*." · on heat_spot.json, over
    20 passes, the law each pass freezes holds the bound at every face — D_f |u_b − u_a| on the pass's start state ≤ c_sb
    max(u_a, u_b) (1 + 10⁻⁶), the limiter binding (above 0.3 of it at some face) — *by construction* (λR < 1); thick gas
    carries (4/3) a_r c_sb T³/(κΣ) within 1 % in the solved F; the solved F itself is not bounded where cold thin gas heats
    within a pass; scope `heat_limiter` and plant `limiter-off` unchanged · F is now the flux the step moved (the line
    above, (5)), and with the light law frozen at the pass's start a face whose two cells started equal carries λ = 1/3:
    measured on a scratch model of heat_spot.json (NOT PROVEN — synthetic), 2026-10-14, the first pass of Δt = 0.002 moves
    up to 850 × c_sb a_r T⁴ across the cold front's faces (T 0.05 → 0.056), 3 × 10⁻⁸ of the spot's heat; RKL2 moved the
    same energy and reported its start flux, which is what G-FLD has always bounded — the lead's first answer at M0-TJ4,
    2026-10-14: «Re-solve heat, light law fixed (Recommended)».
  - [M0-T122] §0.5 [M0-TJ4] (7)'s "P5's mean ≤ 0.5 ms per step on the Quadro RTX 4000" · P5's cost is accepted as measured: 0.6189 ms a step (median of 3 `headless --timing` runs of scenes/sun_disk.json, 200 steps, on the idle Quadro RTX 4000, laserax-ai, load 0.33–0.38, SHA 34e41ca; reports/p5_cost.md), 0.6148 ms at load ~14; no ceiling stands for P5's cost, and no cost block is filed — the lead's answer at M0-T122, 2026-10-14: "I accept the timing as it is … no need to write a D task for that. Just make sure it is known". The whole sun_disk step is 1.1833 ms: 11 steps in a 60-fps frame's 13 ms (M0-R3).
  - [M0-D37] §0.5 [M0-TJ4] (6)'s "the only ceiling, 16 passes or 4,096 rounds in one step" · the ceiling is ~~64~~ 128 [M0-D159] passes or 4,096 rounds in one step, on the GPU and the twin; every tolerance of (3) and (4) unchanged · measured 2026-10-14 on win-laptop (Laser2025-20, RTX 4080 Laptop) from sun_disk's dumps, P5's own frozen system read off the GPU (tasks/M0-D37.md): at steps 340–347 a heating front crosses cold gas within one step (cells from T ≈ 0.08 to 13) and each Newton pass moves it about one cell, so an f64 model of the twin needs 20–41 passes at its 10⁻¹² / 10⁻¹⁰ tests on the same systems (the factor-2 clamp and the update's variable are not the cause: no clamp still needs 31); step 4 is f32 drift of the disk's thin corner cells, ~0.15 % a pass (the f64 model: 6 passes). With 64 the GPU converges every one in 17–37 passes with 0–15 more rounds (348–1,940), δ ≤ 1.1 × 10⁻⁶ (up to 5.5 × 10⁻⁵ at 16), and sun_disk's 1,000 steps print no `SR-WARN heat unconverged` — the lead's answer at M0-D37, 2026-10-14: «Raise to 64 (Recommended)».
  - [M0-V6] §5.1 G-ORDER's "A cell of equal parts H, He, C, O, Ne and Si heated at a steady rate: each group's specific power
    first passes ε* = 10⁻³ Q_H per t.u. in the order H, He, C, {Ne, O}, Si" · the cell's composition held at equal parts while
    its T rises at a steady rate, each group's instantaneous specific power read at each temperature of the ramp (a pass short
    enough to spend no fuel) — first ≥ ε* in that order, exact; the scope `burn_order` and plant `swap-he-c` unchanged · a cell
    left to burn as it heats defines no order: C_alpha spends the carbon C_burn would use, so the carbon group never passes ε*
    at any ramp rate from 100 to 1 per t.u., and at 0.1 no group passes (measured on the twin by M0-T44b, 2026-10-14, a scratch
    run under the power law), while "*By construction* (§2.5.1's order bound)" is the temperature ladder's at a held
    composition — measured on linux-pc, 2026-10-15 (M0-V6's Verify 1, the twin and the RTX 5090): first ≥ ε* at T = H 147,
    He 164, C 244.5, Ne 335.5, O 351, Si 504 on both — the lead's answer at M0-V6, 2026-10-15: «Amend G-ORDER (Recommended)».
  - [M0-V6] §5.1 G-BURN's "X within 10⁻⁴ absolute down to X₀/10" (no burn_dx named) · the same band with burn_dx = 10⁻⁴ (a
    scene override of physics.json's key, as heat_pulse.json sets `test.constant_diffusivity`); the heat (10⁻⁵ relative), ΣX
    (10⁻⁶), the oracles, the plant `q-double` and the shipped burn_dx 0.1 and burn_dt 0.05 — whose own sub-cycle limits the
    scope checks at those values — unchanged · backward Euler is first order: at the shipped 0.1, H_burn's decay to X₀/10 reads
    X_H 0.12761 against 0.1 (2.76 × 10⁻²), at 10⁻⁴ within 5 × 10⁻⁵ (H, He and Ne, the twin and the GPU) — measured on
    linux-pc, 2026-10-15 (M0-V6's Verify 1, `burn_cell`, the RTX 5090; M0-T44b first, 2026-10-14) — the lead's answer at
    M0-V6, 2026-10-15: «Amend G-BURN (Recommended)».
  - [M0-V7] §2.6's Motion, "kick-drift-kick with the grid's g at the sink (bilinear) plus the other sinks' pull softened by
    r_acc" · kick-drift-kick with, at each sink, the exact reaction of its own softened pull (§1.4.3) on every gas cell —
    a_s = Σ_cells G m d / (|d|² + r_acc,s²)^{3/2}, m a cell's mass (Σ; a cell is one unit of area), d from the sink to the cell's
    centre, over every cell with Σ ≥ Σ_vac (the cells P2's Σ_src holds; on the GPU the box holds them all), a fixed-order sum
    (§1.3.4) — plus each other sink's pull softened by the pair's larger r_acc, so every pull between a sink and a cell or
    another sink is equal and opposite; graded as G-GRAV2 is, twin and GPU, in scope `sink`: |Σ_s M_s a_s + Σ_cells m g_s| ≤
    10⁻⁵ (Σ_s M_s |a_s| + Σ_cells m |g_s|), g_s the sinks' pull at a cell; §1.4.3's potential and the gas's own g unchanged ·
    the grid's g is the gas's unsoftened field (§1.4.2's K, central differences) while a sink pulls the gas softened:
    measured on linux-pc, 2026-10-15 (M0-V7, the CPU twin; reports/v7.md § The sinks' pull) — a sink of 100 and one gas cell
    at 2, 4 and 8 cells, the net force 73.5 %, 32.9 % and 10.1 % of the pull on the sink; two sinks of r_acc 2 and 5 at 8
    cells, 33.2 %; scenes/sink_cloud.json through P2 + P3 + P4, 40 steps, grid + sink momentum off by 15.4 % (the sink at the
    centre) and 67.7 % (off it) of its start, 0.39 % with no sink; and a sink outside the box read a g P2 never wrote
    (velocity 0 on the RTX 5090 against the twin's −3.78 × 10⁻⁴), which a sum over the gas cells also reaches — the lead's
    answer at M0-V7, 2026-10-15: «Equal and opposite (Recommended)».
  - [M0-T62] §5.1 G-JEANS's "A disk cloud (U_th = 0.1|W|, a = 40) with a deterministic 1 % ripple (cos 3θ + cos 5θ), collapsing
    with J ≤ 1/4 everywhere until its central Σ is 100 × the start" · the same with U_th = 0.05|W| (a = 40, Σc = 1, the Sun's mix,
    at rest, a uniform T — scenes/jeans_ripple.json, T 2.3666 on the grid's own W) and the cold pressure off through `overrides`
    (the four K's and nothing else, as G-COLL); the ripple, J's 1/4, 100 ×, one object and the 10 % bar unchanged; §2.10's preset
    keeps 0.1|W| · a γ = 2 gas heats as Σ while |W| grows as Σ^½, so U_th/|W| = 0.1 (Σ/Σ₀)^½ and the cloud turns round near
    25–60 × — measured on linux-pc, 2026-10-16, RTX 5090 (M0-T62): the 0.1|W| cloud peaks at Σ_max 62.7 with the cold pressure
    off (60.7 with P5 on; 12.7 with the shipped K's) and never meets 100 ×; at 0.05|W| it reaches 110 × at t = 3.19 (159 steps)
    with J ≤ 0.129, one object and no secondary peak; at 0.02|W| it fragments (J = 3.97, a second peak at 100 % of the central Σ)
    — the lead's answer at M0-T62, 2026-10-16: «U_th = 0.05|W|, keep 100× (Recommended)».
  - [M0-D53] §1.9.2's "L (radiated ÷ the frame's sim time)" summed over the object's own blocks, §1.9.4's "*Ignition*: the
    object's `ignited` flag first turns on, at L_H ≥ 0.5 L" and §1.9.3's main_sequence row "L_H ≥ 0.5 L and X_H,c ≥ 10⁻³" ·
    **the nearest star**: L is the light leaving the object's own blocks plus the light of every block outside every listed
    object (a halo under Σ_obj, a wisp's blocks), each such block's credited whole to the listed object whose member block is
    nearest (block centres, Euclidean; a tie to the heavier object, then the lower id), ÷ the frame's sim time — a box with no
    listed object credits none; **burning matches light**: ignition and main_sequence's hydrogen test read 0.5 L ≤ L_H ≤ 2 L
    (L > 0), X_H,c ≥ 10⁻³ kept on the row; every other row's comparison with L unchanged · §2.4.4 books the light at the
    emitting cell, the last gas before vacuum, which on a real star sits in a halo between Σ_vac and Σ_obj: measured on
    win-laptop (Laser2025-20, RTX 4080 Laptop), 2026-10-16, `preset:sun --until stage:h_shell --max-steps 1200` (M0-D53,
    logs/M0-D53.probe.log; M0-V8 first on the RTX 5090) — the object's own blocks radiate 4.4 % of the box's light over the
    run (99.5 % to step 337, 4.4 % after the bounce, none from step 385), so L read 0 and the stage `cloud` while the box
    shone 3.0 × 10⁴; and before the bounce L ≈ 2.7 × 10⁻⁷, so a flash of L_H 277 at step 225 that burned 0.04 % of the
    centre's hydrogen turned `ignited` on — the lead's answers at M0-V18, 2026-10-16: «Nearest star (Recommended)»,
    «Burning matches light (Recommended)».
  - [M0-D50] §2.5.1's initial ladder "T_H 100" and "T_He, T_C, T_Ne, T_O, T_Si 140, 196, 274, 300, 420" with T_H's role "the
    settled Sun-like core runs near μc²/2 ≈ 114 for SM's c ≈ 19.5", §2.5.3's "T_ν initial 166" and §2.7's "A_ν, T_ν, m 1 × 10⁻³,
    166, 8" and "a_r, c_sb, κ₀, k_cond 4 × 10⁻⁷, 200, 1, 0" · physics.json's ladder × 0.56, all of it together — T_H 56, T_He
    78.4, T_C 109.8, T_Ne 153.4, T_O 168, T_Si 235.2 (K6's order, T_Si/T_H 4.2) and T_ν 93 (still between T_He and T_C) — and
    a_r 4 × 10⁻⁵; every bound unchanged, and K₁ₑ, K₂ₑ, Q_H, every A (H_burn 5 × 10⁻⁴), every ν, Σ_N, c_sb, κ₀, k_cond, A_ν and m;
    the settled Sun-like core runs near T_c 36, not 114 · on M0-TC's values the Sun-like preset never lives a main sequence:
    the electrons' cold pressure holds its centre at T_c ≈ 29 after a bounce to 59, against H_burn's threshold 0.5 T_H = 50,
    and a_r 4 × 10⁻⁷ lets the cloud shine 2–4 × 10⁻⁷, so it can neither burn nor cool and contract (M0-V8, RTX 5090; M0-T63,
    Quadro RTX 4000); K₁ₑ ÷ 4 burns all its hydrogen at once and blows it apart. Measured on win-laptop (Laser2025-20, RTX
    4080 Laptop), 2026-10-16 and 2026-10-18 (M0-D50, reports/ignition.md): §2.10's cloud as a disk at M₀ on these values,
    8,000 steps — a mild flash at the bounce (T_c 57, X_H,c 0.7346 → 0.7315), then X_H,c 0.7276 → 0.7067 from step 2,000 to
    8,000 at T_c 33.3–36.5, L_nuc/L 0.62–0.81, M_unb/M ≤ 0.004, `main_sequence` from step 3,000; the ladder × 0.5 or × 0.56 at
    a_r 4 × 10⁻⁷ runs away, a_r × 100 damps the bounce's flash (× 30 still runs away) and sets L ≈ 2,300 for the burn to
    match, A_H 1 × 10⁻³ runs away and 7 × 10⁻⁴ holds — the lead's answer at M0-V18, 2026-10-16: «Keep white dwarfs, D50
    writes (Recommended)» (as put: D50 prefers sets that leave the cold pressure alone, mainly by lowering the burning
    temperatures, the whole ladder moving together; D50 writes the working set and tells the lead after).
  - [M0-TJ2] §1.8.2's "then TOP itself" and "a Sun-like life in ~10 s at the top rung (B9)", §1.8.6's "At TOP only, f_target
    becomes 30 when N_max at 60 binds in ≥ 30 of the last 60 frames, and returns to 60 after 120 consecutive frames …" and "If
    TOP cannot hold at 30 either (G-TOP red on the Quadro), the build stops and the lead is asked again …; shortcut jumps and a
    slower top speed stay unruled", and §5.3 G-TOP's "life_wall_s ≤ 12 … Red at 30 frames, the build stops for the lead
    (§1.8.6)" · the top rung is **Max**, as fast as the card goes: each frame N_max steps at f_target 30, no sim time owed, the
    readout always the running speed; TOP only caps the numbered rungs; no performance number stops the build or holds a
    lot; G-TOP grades Max's plan and reports life_wall_s — amended in place (§1.8.2–§1.8.4, §1.8.6, §3.2, §3.3, §4.2–§4.3,
    §4.10, §4.12, §5.3) · measured (reports/top_speed.md): a Sun-like life on [M0-D50]'s constants ≈ 2 × 10⁵ steps (8,000
    run, the rest extrapolated — UNVERIFIED), the burning star's box the whole world from step 3,000, its step 17.4 ms on the
    RTX 4080 Laptop (GPU timestamps, 2026-10-18) and the whole world's 10.7 ms on the Quadro (M0-T63): a ~10 s life needs
    ≈ 670 steps a frame at 30 frames, each ≈ 240× cheaper; the Quadro runs the burning star at ≈ ×0.7 — the lead's answer at
    M0-TJ2, 2026-10-18: «we go as fast as the card goes. We dont compromise physics over performance for now, maybe later in
    another milestone will we optimize further but not now, we do not block anything on performance».
  - [M0-TJ2] §5.3 G-FPS's "p95 frame ≤ 16.7 ms … p95 ≤ 16.7 ms, or ≤ 33.3 ms once §1.8.6's switch engaged; the slowest frame
    ≤ 50 ms at any rung" · the frame times measured and reported beside those targets, never a NO-GO; graded: no frame plans
    more than its N_max (§1.8.3, bench.json's `off_cap` = 0; plant `no-clamp` unchanged) · the same answer: «we do not block
    anything on performance».
  - [M0-TJ2] §1.4.4's cadence ("a lever, built only if M0-TG's budget needs it"), §5.3 G-CAD and its plant `cadence-16` · not
    built in M0: gravity re-solved at every step (k = 1), no scope `cadence` — routed past M0 (reports/top_speed.md § Routed)
    · the cadence trades gravity's accuracy for speed (G-CAD's drift ≤ 10⁻³ |W| per τ_dyn) — the same answer: «We dont
    compromise physics over performance for now, maybe later in another milestone will we optimize further but not now».
  - [M0-R4] §2.11 items 1–2 ("a cold disk (T_floor; C 0.5 + O 0.5, so Y_e = 0.5; a = 12 cells) run 10 τ_dyn: it holds when R₉₀
    changes by < 3 %; bisection on M to 0.5 %", "ns_sigma_max_sb = the largest Σ_c among holding runs", "the CPU twin may stand in for
    items 1–2"), §2.3.2's "M_ch ≈ 1.77 K₂'²/G² for a uniform disk … calibration measures the real value (§2.11)", §2.7's K₁ₑ/K₂ₑ,
    K₁ₙ/K₂ₙ and sigma_bh rows (sigma_bh 4,000), §2.6's "Σ_BH: initial 4,000 (opinion); bound ≥ 4 × calibration's `ns_sigma_max_sb`",
    §3.3's Calibrate line and §5.1's G-CORE · items 1–2 computed on the CPU in f64 from this EoS in the continuum (an axisymmetric
    thin-disk SCF sequence M(Σ_c), its limit extrapolated), M_ch = c_sheet K₂′²/G² with c_sheet = 1.4331, ns_sigma_max_sb = m_tov_sb per
    cell area, Σ_BH 6,000 with the bound Σ_BH ≥ ns_sigma_max_sb checked by `calibrate`, G-CORE graded on the sequence and on one resolved
    grid hold — amended in place (§2.3.2, §2.6, §2.7, §2.11, §3.3, §5.1, §5.5) · on the shipped grid a cold disk's R₉₀ is under one cell
    from 0.51 M_ch (R ≈ R₀(1 − √(M/M_ch)), R₀ = 3K₁′/4G ≈ 4 cells) and nothing collapses or forms a sink at any mass to 12,000, so §2.11's
    runs have no bracket; the grid's cold disks swell by the scheme's numerical heating (MUSCL-Hancock with gravity as a source is not
    well-balanced: a fixed-g atmosphere's spurious speed is first order in Δx/H), converging to a 3 % hold over 10 τ_dyn only at R₉₀ ≳ 15
    cells; the sheet's own equilibrium profile has its ceiling at 1.4331 K₂′²/G² (3,216.5 C/O, 4,854 neutron matter, ratio 1.509), the
    uniform disk's 9π/16 ≈ 1.767 being no equilibrium; a stable neutron star cannot put more than m_tov_sb into one cell, which the
    shipped 4,000 is below — measured on linux-pc, 2026-10-19, CPU f64 twin, stdlib solvers and RTX 5090 (reports/cold_ceiling.md
    M1–M10) — the lead's answers at M0-R4, 2026-10-19: «Continuum SCF (Recommended)», «Raise to 6,000 (Recommended)».
  - [M0-D58] §2.4.4's "E is unchanged by it (the work comes out of thermal energy)" read with no bound · the work is capped at the
    heat the cell holds above its floor: with the cell's momentum p₀ after P4's flux differences and gravity's source, its thermal
    energy above the floor A = Σ(ε_th − T_floor/μ) and the impulse d = Δt·f, the cell gains s·d, s = min(1, s*), s* the positive
    root of |p₀ + s d|² − |p₀|² = 2ΣA (s = 0 when A ≤ 0), on the GPU and the twin; E still unchanged — amended in place (§2.4.4) ·
    the radiation energy a_r T⁴ is not in E, and where it is far above the gas's heat (7,400× on the rim of a 2 × 2 C/O block of
    Σ 1,250 after its first step, T ≈ 2,300) the uncapped push gave a cell more kinetic energy than E held, P8's floor refilled the
    deficit (6.4 × 10⁶ at step 2, 6.7 × 10¹⁰ at step 9) and E ran to NaN by step 12, the world emptied unbooked — the f64 twin
    alike, so not f32; push off or capped, every P5 converges and the block cools; in radiation-dominated gas the capped push is
    weaker than nature's (the photons' own energy would pay) — measured on linux-pc, 2026-10-19, RTX 5090 and the CPU f64 twin
    (tasks/M0-D58.md) — the lead's answer at M0-D58, 2026-10-19: «Cap the work (Recommended)».
  - [M0-D59] §1.3.2 P9's "non-finite guard every 64 steps" and §3.3's exit 5 read as the only scan · `headless` (GPU and
    `--cpu-reference`) and `bench` also scan the state after a run's last step, read back anyway for the final dump, and a
    non-finite world exits 5 with the same `SR-ERROR` line (step = the last step, cell, channel) — amended in place (§3.3) ·
    the guard scans only step indices ≡ 0 (mod 64), so a run ending between two scans exited 0 and printed `SR-HEADLESS DONE`
    on a world with NaN in E (M0-D58's repro: NaN from step 12, `until=met` at step 17) — measured on linux-pc, 2026-10-19, RTX
    5090 (tasks/M0-D59.md) — the lead's answer at M0-D58, 2026-10-19: «Scan the last step (Recommended)».
  - [M0-D64] §1.4.2's "P4 adds the momentum source Σg and the energy source Σu·g, time-centred on the predictor's half-step velocity"
    · the momentum source unchanged; the energy source is the work the step's mass fluxes do across φ: a face whose mass flux q
    (along +x or +y) joins cell i to j does Δt·q·(φ_i − φ_j), cell i taking (½p_i + w_i(q − ½(p_i + p_j)))(φ_i − φ_j)Δt — p the two
    cells' half-step momenta on that axis, w_i = Σ_i/(Σ_i + Σ_j) of their half-step Σ — and j the rest; a ghost's φ is its edge
    cell's (no work across the world's edge); GPU (P2 copies φ into a third plane of its g buffer) and twin alike · Σu·g left
    HLL's diffusive mass flux lifting mass up φ with nothing paid from E: the Sun-like life's invariant +137 |W|₀ over 510,496
    steps (M0-V9 M9); with the face work, steps 5,000–6,000 of preset:sun unbooked +4,968 → +16 (2 × 10⁻⁶ |W| per t.u.), a hot
    compact disk (Σc 8.8, a 9, T 50, 128 × 128, 1,000 steps) 0.171 → 6 × 10⁻⁴ |W| per t.u.; the ½/½ split of the textbook form
    overheated thin gas beside a dense cell (4.7 × 10⁹ radiated and floor-refilled in 2,000 steps); the remainder is first
    order in Δt, φ lagging the half step (a collapsing cold disk −3.9 × 10⁻³ |W| per t.u., −1.8 × 10⁻³ at cfl 0.2), recorded,
    not built — measured on win-laptop, 2026-10-19, RTX 4080 Laptop (tasks/M0-D64.md) — the lead's answers at M0-D64,
    2026-10-19: «Face work, mass-shared (Recommended)», «Record it, no build (Recommended)».
  - [M0-D66] §0.5 [M0-T62]'s "the same with U_th = 0.05|W| … T 2.3666 on the grid's own W" (§5.1 G-JEANS) and §0.5 [M0-T39]'s
    "every sum (mass, momentum, energy, each species' mass) within 10⁻⁶ of its scale at step 200" (§5.3 G-BOX) · G-JEANS's cloud
    at U_th = 0.07|W| (T 3.3132), J's 1/4, 100 ×, one object and the 10 % bar unchanged; G-BOX's every sum within 10⁻⁶ at step
    100, the box inside the world (asserted), the masses at 2,000 unchanged · on [M0-D64]'s face work the diffusive mass flux's
    work comes out of the cells' thermal energy and the cold collapse loses entropy: at 0.05|W| J rises 0.129 → 1.04 on the
    ripple's +x spoke (0.99 at CFL 0.2 — not φ's lag; on Σu·g J never passed 0.129), at 0.07|W| 102 × at step 193, J ≤ 0.159,
    one object (0.1|W| still turns round at 61.1 ×); the defect is M0-D66's D, not the scene's; sun_disk's core heats fast
    by step 200 (a core cell's E 171 → 1,188 over steps 150–200) while the two runs' clocks drift apart by Δt's f32 round-off
    (1.7 × 10⁻⁶ of sim time at 200), so equal steps are no longer equal states: energy 5.4 × 10⁻⁶ at 200, 1.6 × 10⁻⁷ at 100
    (momentum 4.0 × 10⁻⁸, mass 5.5 × 10⁻⁹) — measured on linux-pc, 2026-10-20, RTX 5090 (tasks/M0-D66.md) — the lead's answers
    at M0-D66, 2026-10-20: «0.07|W| + file a D (Recommended)», «Grade at step 100 (Recommended)».
  - [M0-D72] §3.3's Calibrate line `calibrate --adapter S --out FILE [--only <item>]` · gains `[--resume <dir>]`, an earlier
    invocation's `build/calibrate_runs/<stamp>/` whose finished lives are read back instead of run; nothing else in §2.11 or §3.3
    changes (the file, its keys, the exit codes) · an item's lives run in one process and a stop part-way (Ctrl+C, a logout, a
    shutdown) threw away every life it had finished — a Sun-like life is ~37 min on the RTX 5090 and m_up_sb and m_bh_sb are
    ~8–10 whole lives each, so an item runs for hours — the lead, 2026-10-20, at M0-V9, the calibration's first long item
    running on linux-pc: «is there anything possible to do so that the long runs can be resumable? I started the first long run
    and I probably will need to leave», and «Tell me if I have to exit it for you to modify the code to make it resumable for me».
  - [M0-D74] §0.5 [M0-TJ4] (6)'s "prints `SR-WARN heat unconverged step <n> passes <k> rounds <r>` — never silent" · for a `calibrate`
    life only, those lines are counted, not printed or kept: the count is `heat_unconverged=<n>` on the life's `SR-CALIBRATE
    progress` line (before `stage=`), in the life's `progress.json` and on its `run` line when it is non-zero; `headless` and
    the tests still print every one · a long life reaches P5's ceiling thousands of times and the lines buried `calibrate`'s
    own — the lead, 2026-10-20, at M0-D74: «try to silence those warnings in the command line»; with it §3.3's progress line
    gains that field and a running life writes `<life>/progress.json` (`{item, mass, step, sim_time, stage, stages, heat_unconverged,
    started}`, a temp file renamed into place, removed when the life finishes) for `tools/calibrate_status.py`.
  - [M0-D75] §2.11 item 4's "preset clouds run to their ending" · m_up_sb's clouds run until the `core_collapse` event fires, a neutron
    star or a black hole shows, or their ending (`until.condition` `collapse|ending`); m_bh_sb's clouds, and item 6's presets, run to
    their ending as before. `side_up` is heavy when `core_collapse` fired or the star showed or ended `neutron_star` or `black_hole`,
    light on a `white_dwarf` ending, else unplaced; the masses `bisect` asks and a record of the earlier rule (run to its ending)
    side as before. Cost: item 6's `max_gas_speed` («over every run») no longer sees an m_up life's gas after its collapse (m_bh_sb's
    lives and the massive and giant presets still run their supernovae through) · a life whose side the core collapse already
    decided ran on for hours (life 02, 14 M₀, showed `supernova` at t 50.38 and ran past 36 min more) — the lead, 2026-10-20, at
    M0-V9: «Stop at core collapse (Recommended)» and «change the calibration script so it stops at core collapse, neutron star or
    black hole, and stop the current run if we can already know the outcome». With it §3.3's Calibrate line gains
    `[--progress-every N]` (steps between a life's progress lines and `progress.json` writes, an integer ≥ 1, default 10,000; 0, a
    negative or a non-number is exit 4; items 1–2 ignore it; nothing a life computes changes) and `progress.json` gains
    `progress_every` · a progress mark every 10,000 steps came 16 minutes apart for a 14 M₀ star — the lead: «make the number of
    steps an arg to the program, id like to try 1000 steps for larger stars and higher values for smaller stars».
  - [M0-D76] §2.12.3's dump (with [M0-T26]'s `resume` and [M0-D33]'s F) and §3.3's headless line · beside every dump a GPU run
    writes, the observers' snapshot `dumps/s_<step>.observers.json`: `{"version": 1, "step", "sim_time", "scene", "world": [w, h],
    "done", "wall_s", "dt_next", "heat_unconverged", "watch", "ledger"[, "taken_back" — M0-D214, §0.5 [M0-D214]]}` — the steps run since the run's own start, its wall time,
    the next Δt its chunks were sized by, the steps that reached P5's ceiling ([M0-D74]), the observers (the tracker's next id, the
    last frame's block weights and objects; each object's `ignited`, last core collapse, last result, streak, shown stage[, the
    furthest early stage shown `early` — M0-D248, §0.5 [M0-D248]] and events fired; the last frame's sim time, the events, the stage trails, the remnant holds, the objects ended, the at_x_h marks,
    max_gas_speed) and the ledger (the booked terms' and accumulators' cumulative, its start and last records); every f64 a JSON
    string of its shortest round-trip form (serde_json reads a number best-effort, §1.2's features unchanged), the file written
    after its dump and renamed into place; the dump's own bytes unchanged; `--cpu-reference` writes none. §3.3's headless gains
    `--continue` (with `--load-dump`): the snapshot beside the dump is restored and the run goes on as the cut one would have — the
    same chunks and frames, `--steps` and `--max-steps` counted from the life's start, summary.json's `steps` and `wall_s` the
    whole life's; a snapshot missing, unreadable, or of another step (index or sim time, bit for bit), scene label or world is
    exit 4; without `--continue` `--load-dump` is as before (the observers start over) · `--load-dump` restored the cells bit for
    bit and started the observers over — new object ids, `ignited` lost (the white_dwarf row needs it), the 10 t.u. remnant hold
    restarted, the ledger booking from the loaded step — so a life cut part-way ran again from step 0 (m_up_sb's 14 M₀ life
    started three times, cut 24 min in the third) — measured on linux-pc, 2026-10-20, RTX 5090: the Sun-like preset cut at step
    768 (ignition at 672) and continued writes the unbroken life's summary.json but `wall_s`, its events.jsonl and its final dump
    byte for byte (scope `observe_run`) — the lead, 2026-10-20, at M0-V9: «can you add another task so that it can really resume
    at the current step or something? Or like at the step interval thats being used to display progress? You can write another
    block for that after D75».
  - [M0-D77] §3.3's Calibrate line, [M0-D72]'s `--resume` and [M0-D76]'s snapshot · gains `[--checkpoint-every M]` (steps between a
    life's checkpoints, an integer ≥ 1, default 10,000, a flag of its own beside `--progress-every N`; 0, a negative or a non-number
    is exit 4; items 1–2 ignore it; neither interval moves anything a life computes). A running life saves its checkpoint — [M0-D76]'s
    dump and observers' snapshot — into `<life>/checkpoint/` at the first frame boundary at or past each multiple of M, the older
    pair removed once the new one is whole (a reader finds a whole pair or the previous one), the folder removed when the life
    finishes and kept when it fails or is cut. `--resume <dir>`: the first life with no finished record continues from its
    checkpoint when one is there and matches (the run's scene label and mass, the adapter `--adapter` names, the physics_hash, the
    world, the snapshot's step the dump's and the file name's, the dump whole), its run line saying `continued from step <k>`; a
    checkpoint that does not match is not used, the life runs from step 0 and `SR-WARN checkpoint not used (<why>)` says why; a
    life whose restored state already meets its `until` ends at once. A continued life's record is the unbroken life's
    ([M0-D76]), its `wall_s` the segments' sum. The observers' snapshot gains `adapter`, `driver` and `physics_hash` (unknown keys
    were never refused: `--continue` reads the keys it names), and `progress.json` gains `continued_from_step` and
    `checkpoint_step` (the last saved, null before the first) · the first `--resume` of a cut life ran it again from step 0 (m_up_sb's
    14 M₀ life started three times, each from nothing; a stop lost the whole life so far) — the lead, 2026-10-20, at M0-V9: «can you
    add another task so that it can really resume at the current step or something? Or like at the step interval thats being used
    to display progress?», and «make sure that the number of display step and the number of save steps can both be arguments that
    can be set seeparately … just make sure its logical».
  - [M0-D78] §1.9.4's ignition as [M0-D53] reads it ("0.5 L ≤ L_H ≤ 2 L"), §1.9.5's "Once a remnant stage … has held for 10 t.u.",
    §3.3's `ending` gloss "(any object holds a remnant stage for 10 t.u.)", §2.11 item 3's failure ("d_c ≥ 0.5 and L_H < 0.01 L held for
    20 τ_dyn"), §2.12.2's event `detail` and [M0-D76]'s observers' snapshot · **burnt fuel also counts**: the `ignited` flag turns on at
    the first frame where 0.5 L ≤ L_H ≤ 2 L (L > 0), as [M0-D53], **or** where the object's centre has burned a tenth of its hydrogen —
    X_H,c ≤ 0.9 × the most X_H,c its centre has shown at this or any earlier frame of its id (that most ≥ 10⁻³), with L_H > 0 at that
    frame (a centre that moved onto painted helium burned nothing); §1.9.3's rows unchanged, failed_star's «never ignited» now fuel that
    never burned · **every remnant settles for max(10 t.u., 20 τ_dyn)**: the `ending` event — `--until ending`, m_ign_sb's
    `ignition|ending`, m_up_sb's `collapse|ending` and the game's ending readout (§1.9.5) — fires at the first frame where the displayed
    remnant stage has been shown for at least max(10 t.u., 20 τ_dyn), τ_dyn the object's at that frame (§1.9.2), the hold restarting on a
    change of stage; §2.11 item 3's failure is the failed_star ending at that hold · §2.12.2's `detail` gains `by` (`light` or `fuel`) on
    `ignition` and `hold_t` (the hold met) on `ending` · the observers' snapshot is version 2, each object's history gaining `x_h_max`
    (an exact string); a snapshot without it (version 1, M0-D77's binary) is refused by `--continue` (exit 4) and not used as
    `calibrate`'s checkpoint (`SR-WARN checkpoint not used (…)`, step 0) · measured on linux-pc (laserax-ai), 2026-10-20, RTX 5090
    (tasks/M0-V9.md § Session 3, continued, P1–P2): m_up_sb's life 03 (12,538.414, 3.74 M₀) burned its central hydrogen in a flash —
    L_H 18,681 against L 1.55 at t 4.10, X_H,c 0.7346 → 0.0000 by t 5.05, never inside the light window — so it never ignited, its
    cold degenerate core read failed_star («too light to ignite») and the item exited 6; life 02 (14 M₀) showed white_dwarf 8.53 t.u.
    while still a cloud before its core collapse; failed_star held max(10 t.u., 20 τ_dyn) left m_ign_sb at 2515.741 (the same 10
    lives, 126 s against ~25 s) — the lead's answers at M0-V9, 2026-10-21: «Burnt fuel also counts (Recommended)» and «max(10 t.u.,
    20 τ_dyn) (Recommended)» («the game's ending readout follows the same rule»).
  - [M0-D79] §2.5.1's "A per record … others 1 × 10⁻³" for N_Fe and §1.9.3's neutron_star row ("X_n,c ≥ 0.5, |v_r| ≤ 0.05 √(GM/R), no
    sink", listed before supernova) · **a_n_fe = 100**: a collapsing iron core reaches its gate's Y_e = Σ_N/Σ within about one τ_dyn
    (1/(a_n_fe g) = 0.064 t.u. at Σ 403, τ_dyn 0.056), as electron capture finishes within a free fall · **neutron_star: Y_e,c ≤ 0.35
    (Y_e,c = Σ_k X_k,c Z_k/A_k at c), d_c ≥ 0.5, no sink, listed after supernova** — the gate caps an iron centre at X_n = 1 − Σ_N/(0.464 Σ)
    (0.41–0.46 measured, the row asked 0.5) and a 2-cell remnant's grid flow holds |v_r| at 0.05–0.49 √(GM/R) (M0-D71); the |v_r| term
    returns with M0-D71's well-balanced P4 · measured on linux-pc, 2026-10-21, RTX 5090: m_bh_sb's low end (4,572.394) held core_collapse
    from step 2,001 to 60,001 at 10⁻³ (X_n,c +2.5 × 10⁻⁵ per t.u., ~20,000 t.u. to 0.5); continued from that step at 100 the new row holds
    at every snapshot from 0.5 t.u. on (reports/neutronization.md M1) — the lead, 2026-10-21, at M0-R5: «Rate + NS row (Recommended)».
  - [M0-D80] §3.3's Calibrate `--progress-every N` («a line every N steps»; [M0-D75]: «the tick of every life's progress line and
    `progress.json`», «nothing a life computes changes») and [M0-D77]'s «no chunk is shortened: nothing the life computes moves», read for a
    `calibrate` life · **a calibrate life's frames adapt to the physics:** its next frame is one step while the frame just run had a step at
    P5's ceiling ([M0-TJ4] (6)) or the heaviest object's raw stage (§1.9.3, before the hold) is core_collapse — the state alone, never wall
    time, so a life frames the same under any load — and each one-step frame is a progress line and a `progress.json` write besides the
    N-step tick; otherwise its frames are as before. Plain `headless` (no progress hook) and the game frame as before. The observers'
    snapshot ([M0-D76]) gains `one_step` (a snapshot without it reads false), so a continued life frames as the unbroken one ([M0-D77]'s
    «a continued life's record is the unbroken life's» holds). **The progress line** gains ` | raw=<the heaviest object's stage before
    the hold>` after `stage=<shown>` and is followed by six indented rows, each a label and four `name value` cells in a fixed grid of
    80 columns — `frame` (steps, dt — its mean Δt —, s/step — wall, display only —, P5_ceil — its steps at P5's ceiling), `star` (M, R,
    tau_dyn, M_unb), `core` (sigma_c, T_c, d_c, Ye_c = Σ X_c Z/A), `centre` (X_Fe, X_n, v_r, vr/vdyn = v_r/√(GM/R)), `light` (L, L_nuc,
    L_N, L_nu), `world` (escaped — the ledger's —, objects, sinks, sink_M); the heaviest object's, §1.9.2, sandbox units; on a terminal
    (and not under NO_COLOR) coloured, the hard physics (P5_ceil > 0, L_N < 0, raw core_collapse) in red, a one-step frame in yellow, a
    log or a pipe plain; `progress.json` the same keys (frame, dt, s_per_step, p5_ceiling, escaped, objects, M, R, tau_dyn, sigma_c, T_c,
    d_c, Ye_c, X_Fe_c, X_n_c, v_r, v_r_dyn, M_unb, L, L_nuc, L_N, L_nu, sinks, sink_M, raw); `tools/calibrate_status.py` reads the stage
    before ` | ` (the lead, 2026-10-22, watching it: «can you make it so the metrics are clearer? It all appears to be one cluster of text
    and its not easy to read in a small terminal», «add some color too if you can») · cost: frame length moves what a life's observers sample, so a calibrated life whose stretch differs
    (a step at P5's ceiling, a core collapse) can move its events and ending step — items 3, 4 and 6 are re-measured on this binary · a
    life at core collapse ran a step in seconds (5,257 steps at P5's ceiling in the 20 M₀ life) and `--progress-every 100` left the
    terminal silent for minutes; one collapse step of a 16 × 16 iron block costs 0.6–3 s on the RTX 4090, ~all of it in P6 (laserax-ai-server,
    2026-10-22) — the lead, 2026-10-22, at M0-R6: «If the simulation goes well it moves to 100 when it gets slow I want to see each
    step», «lets make that change in the main calibration script too», «The physics (Recommended)», «I want to see the relevant metrics
    to see how it goes».
  - [M0-D82] §0.5 [M0-TJ4] (4)'s «Jacobi-preconditioned conjugate gradients» · the PCG's preconditioner is Jacobi's D⁻¹ or a geometric
    multigrid V-cycle: Galerkin 2 × 2 piecewise-constant aggregation of each Newton pass's system (a coarse cell's own term the sum of its
    cells' c_i and vacuum faces, a coarse face the sum of the fine faces between two aggregates, an aggregate with no gas cell inactive),
    the levels halving until both sides are ≤ 4; one symmetric V(1,1) from z = 0 — a 16 × 16 tile smoother in workgroup memory (4
    red-black sweep pairs, the halo frozen at the dispatch's start, red first going down, black first going up), the levels of ≤ 256 cells
    in one workgroup, the coarsest by 50 symmetric sweep pairs; the stopping test, every tolerance and the ceiling (64 passes or 4,096
    rounds, [M0-D37]) unchanged; the twin unchanged (it solves to 10⁻¹², where the preconditioner moves no answer). The V-cycle is P5's
    default since M0-D84 (Jacobi until then), Jacobi kept for tests (`set_default_precond`, `Step::set_heat_precond`); M0-D83 runs the
    round machine on either · M0-D84's cost, RTX 4090 (laserax-ai-server, idle: no other process on the card, load 0.66–0.95,
    2026-10-22), the median of 3 `headless --load-dump <the 20 M₀ life's dump> --steps 20 --timing` runs (600 × 400, leave, every
    switch on): on M0-R7's capped stretch (steps 1,400–1,420) P5 31.51 ms a step, every step converged in 59–275 rounds over 6–14
    passes (Jacobi 118.48 ms, every step at 4,096 rounds, δ up to 8.3 × 10⁻³); on its easy stretch (600–620) 5.08 ms (Jacobi 4.87);
    on the tree's own life 11.00 ms at 1,400 (Jacobi 37.16) and 3.68 ms at 600 (Jacobi 3.06); P5 ≈ 1.26 ms + 281 µs a V-cycle round
    (Jacobi's round 28.6 µs); one step's T from the same state against Jacobi's run to convergence (a scratch cap of 32,768 rounds:
    5,000–9,600 rounds on the capped stretch) within 5.6 × 10⁻⁵ C-weighted relative L1 over 80 steps, where the capped Jacobi step
    sits 0.8–1.2 × 10⁻² from its own converged answer (milestones/m0/tasks/M0-D84.md); sun_disk on the Quadro not measured
    (`preset_mass_sb` missing, M0-V9) · on heat_hot's and heat_rim's first pass (RTX
    4090, laserax-ai-server, 2026-10-22) the V-cycle is symmetric to 4.8 × 10⁻⁹ ‖Mx‖ ‖y‖ (graded ≤ 10⁻⁷, normwise: the lead at M0-D82,
    «Normwise ≤ 1e-7 (Recommended)») and positive, and the pass's CG converges in 15 rounds on each (Jacobi 112 and 131) — the lead,
    2026-10-22, at M0-R7: «(b) Multigrid V-cycle (Recommended)» (reports/heat_multigrid.md: from step ~1,314 of the 20 M₀ life every
    step stops at 4,096 Jacobi rounds, δ 6–8 × 10⁻³).
  - [M0-D83] M0-D38's ruled bound on heat_gauss's GPU pulse («the edges' sum is held to 1e-7 of the pulse's heat», the lead,
    2026-10-14, M0-D38), read on the V-cycle · on the multigrid preconditioner ([M0-D82]) the edges' sum is held to 10⁻⁵ of the
    pulse, (4)'s own tolerance; on Jacobi 10⁻⁷ as ruled; every other bound of the five heat scopes unchanged on both · measured on the
    RTX 4090 (laserax-ai-server, 2026-10-22): 5.9 × 10⁻⁷ — from the 15th pass the V-cycle's solves meet (4)'s two measures in 2 rounds
    with the closure δ ≈ 4 × 10⁻⁷ (Jacobi's ≈ 10⁻⁹), and (5)'s δ lifts every cell, the floor's at the edges too, ≈ 2 × 10⁻⁸ a pass,
    which they radiate; σ², the heat and T against the twin hold (T 2.7 × 10⁻⁵ of the peak, Jacobi 5.1 × 10⁻⁵) — the lead, 2026-10-22,
    at M0-D83: «V-cycle at 1e-5 (Recommended)».
  - [M0-D85] §0.5 [M0-TJ4] (3)'s «the first iterate is the pass's start state (nothing kept from the previous step: a dump resumes
    bit-identical on [M0-T26]'s keys)», and §2.12.3's dump with [M0-T26]'s `resume` and [M0-D33]'s F · on the multigrid V-cycle
    ([M0-D82]) a step's first Newton iterate is T_i⁰ + r_i Δt_n, r_i = (T_i − T_i⁰)/Δt_{n−1} the cell's P5 rate in the last step (0 off
    the gas, after a step P5 did not run, and at the first step after a state upload), T_i⁰ where that falls outside [T_i⁰/2, 2 T_i⁰] or
    is not finite, then floored at T_floor; on Jacobi the first iterate stays T⁰; every tolerance, the factor-2 update and the ceiling
    unchanged; when the run runs P5 the dump carries r as one more little-endian f32 plane after F's two (the 17th), row-major, flagged
    `resume.rate` (a header without the key reads false, and loading such a dump zeroes r), restored by `--load-dump` and so by calibrate's
    checkpoint ([M0-D77]) — a dump resumes bit-identical on [M0-T26]'s keys and r · measured on the RTX 4090 (laserax-ai-server, idle: no
    other process on the card, load 0.16–0.65, 2026-10-22), the 20 M₀ life to step 1,400 (`calibrate --only m_bh_sb --bracket
    67020.643,67087.664 --max-steps 1400 --checkpoint-every 1400`), median of 3: 14.320 s against 19.106 s from T⁰ (−25.0 %; M0-R8's probe
    19.02 → 14.20 s); the hard steps' passes are the factor-2 clamp's and barely move (M0-R8 M5: P5 −1.5 %); one step's T moves within the
    solve's 10⁻⁵ of the tight answer, neither closer nor farther (M0-R8 M8), so a life measured from one start is not the life from the
    other (this one's sim time at step 1,400: 9.250446 against 9.042702); on Jacobi the warm start would leave the sharp pulse's heat at
    3.7 × 10⁻⁵ against heat_implicit's 10⁻⁵ (M0-R8 M9); a dump is one plane (+6 %) larger (reports/heat_warm_start.md, tasks/M0-D85.md) —
    the lead, 2026-10-22, at M0-R8: «(c) Rate extrapolation (Recommended)».
  - [M0-R10] §2.5.2's sub-cycling and §1.7's reactions row read for N_Fe · N_Fe (f ≡ 1, a = 0, one input of order 1 into n, the gate
    p = 1) is stepped in closed form over the pass's Δt before the other records sub-cycle: Y_e − b = d E/(1 + d (1 − E)/(b − a_Y)), b =
    Σ_N/Σ, a_Y the Y_e of the species other than iron, d = Y_e − b, E = e^{−k(b − a_Y)Δt}, k = A Σ^a Σ/Σ_N ((1 − E)/(b − a_Y) → kΔt as b →
    a_Y); X_Fe falls by ΔY_e/y_Fe, X_n gains it, the heat q·ΔX_Fe enters ε and nuclear.N at once; a gap under f32's resolution lands the
    cell at Y_eΣ ≤ Σ_N (on the twin, f64's — and where the iron runs out first, at X_Fe = 0 [M0-D86]); the collapse latch reads N_Fe's
    rate at the pass's start; twin and GPU; burn_dt and burn_dx unchanged for the other records — measured on the RTX 4090 (M0-R10):
    the shipped sub-cycles spent MAX_ATTEMPTS at T_floor, 8.4 % of Δt burned, P6 2,951.9 ms a collapse step. The twin since M0-D86
    (2026-10-22), the GPU with M0-D87 — the lead, 2026-10-22, at M0-R10: «(b) Exact N_Fe (Recommended)».
  - [M0-D81] §1.9.3's white_dwarf row («ignited, d_c ≥ 0.5, L_nuc < 0.01 L, M_unb < 0.05 M, X_n,c < 0.5») and planetary_nebula row
    («ignited, d_c ≥ 0.5, L_nuc < 0.1 L, M_unb ≥ 0.05 M») · **each also needs M ≤ m_ch_sb**, m_ch_sb as §2.11 item 1 computes it for
    the run's own physics (the sheet's C/O ceiling, 0.04 s, no adapter — never read from assets/calibration.json; a scene with the
    electrons' cold pressure off has no ceiling, and its rows refuse no mass): a heavier star's quiet, degenerate centre falls to the
    rows below — iron_core for an iron centre — until it collapses, so no white_dwarf hold races the collapse; the other rows, the
    order and §1.9.5's hold unchanged · measured on the RTX 4090 (laserax-ai-server, idle, 2026-10-23, this tree; M0-D81's probe: each
    frame's heaviest object traced, the rows replayed): the 4,572.394 life showed white_dwarf from t 4.33 holding the whole 4,570 star,
    its centre burnt to iron in one flash (X_Fe 1.0, Y_e 0.464, d_c 0.59–0.75, L_nuc ≤ 10⁻⁵ L, v_r ±0.5 √(GM/R)), planetary_nebula from
    t 10.10, core collapse at t 11.40, ending neutron_star at t 29.11; the 6,702.064 life the same (ending neutron_star at t 21.55);
    on 40bdeac the same 4,572 life on the same card had not collapsed by t 15.54 and ended white_dwarf (`side=none`, exit 6) where the
    RTX 5090 (D79's tree) collapsed at t 11.28 — the race moved by the physics, never by the rows; with the bound both lives read
    iron_core from t 4.3 and keep their endings; m_up_sb's light-side lives ended white_dwarf at 2,235.8 and 1,978.8 (RTX 5090,
    f39c6db), far under 3,216.42, and the Sun-like preset (≈ 3,118 by §1.10.1) is under it by construction (1 Sun < 1.44) — the lead,
    2026-10-23, at M0-D81: «Refuse above m_ch_sb (Recommended)».
  - [M0-D88] §1.9.3's neutron_star row as [M0-D79] reads it («Y_e,c ≤ 0.35, d_c ≥ 0.5, no sink, listed after supernova») · **it also
    needs the object to have passed core collapse** (a frame of its id whose result was core_collapse — the history's last core
    collapse, already in the observers' snapshot): a centre that neutronizes inside one frame reads core_collapse first (L_N < 0), its
    event fires, supernova can follow, calibrate's one-step frames ([M0-D80]) start; once collapsed the order is [M0-D79]'s, so the
    gate re-opening under a neutron star still reads neutron_star · measured on the RTX 4090 (laserax-ai-server, idle, 2026-10-23,
    this tree; M0-D81's trace probe on a scratch build): the 6,702.064 life's Y_e,c went 0.464 → 0.342 between steps 1,537 and 1,553
    (one 16-step frame; L_N −5.2 × 10⁷), neutron_star won that frame and no core_collapse or supernova ever fired (ending neutron_star
    t 21.55); with the term: core_collapse step 1,553 (t 11.379), supernova 1,554, neutron_star from t 21.03, ending neutron_star step
    6,658 (t 31.06); the 4,572.394 life unchanged (core_collapse 1,521, ending step 5,970, t 29.110) — the lead, 2026-10-23, at
    M0-D88: «NS needs a collapse (Recommended)».
  - [M0-D89] §0.5 [M0-TJ4] (6)'s «the only ceiling … commits the last iterate with (5)'s closure» · **past the ceiling the step commits
    by limited fluxes**, on the GPU and the twin: F_f = −D_f (u_b − u_a) at the last iterate; each gas cell's outflow Δt Σ_f max(F_f, 0)
    over its four faces (outflow positive) is scaled by s_i = min(1, C_i (T_i⁰ − T_floor)/outflow), every face's F taken at the scale of
    the cell it leaves (1 from vacuum); E_i −= Δt Σ_f F_f; R is that F through the gas cells' vacuum and edge faces, booked `radiated` and
    per emitting cell; δ = 0 (the two sides of a face book the same F); F and side.flux the limited F's; the rate (§0.5 [M0-D85]) the
    cell's change over C_i Δt; the warning printed as before; a converged step's commit unchanged · measured on the RTX 4090
    (laserax-ai-server, idle, 2026-10-23, the tree at 8332496 + its working changes): in the 40 M₀ life (`calibrate --only m_bh_sb` at
    134,041.287) step 2,517 stops at 1 pass, 4,096 rounds on either preconditioner (still at 32,768 in a scratch build: in f32 a thin
    cell's residual never meets (4)'s u-measure) with a cell at Σ 2.1 × 10⁻⁵, T 3.4 × 10⁵ beside vacuum holding 5.4 of heat above its
    floor; the last iterate leaves it within a factor 2 of T⁰, so it emits 4.19 × 10¹⁶, δ −7.4 × 10⁹ took that from every cell and P8
    floored them all (thermal 5.67 × 10⁶ → 4,174, the invariant +1.71 × 10⁹); the twin from the same P5 start converges in 16 passes,
    14,334 rounds (R 1,250; the cell left at E 2.808) and stops at its own ceiling at 3 passes (R 1.02 × 10¹³, δ −1.8 × 10⁶); limited,
    the twin's ceiling step books R 713 and leaves the cell at 2.807, no cell below its floor, the balance exact to 9 × 10⁻¹¹; on the GPU
    the step books R 777.7 and moves the invariant by 4,994 (G-CONS's 10⁻³ |W| is 1.6 × 10⁵), and the life from s_2510 to step 3,100
    (ceiling steps 2,517, 2,520 and 2,523) books no 10-step floor over 1.03 × 10⁶ (logs/M0-D89.*, tasks/M0-D89.md) — the lead,
    2026-10-23, at M0-D89: «Limited fluxes (Recommended)».
  - [M0-R6] §2.6's Formation ("all four at one cell … Σ ≥ Σ_BH") · **a sink also forms at a cell that is a local Σ maximum whose disk r ≤
    r_core = 4 cells holds M_core ≥ m_tov_sb (§2.11 item 2's value) with the disk's mass-weighted Y_e over r ≤ 3 at most ~~0.35~~ 0.40 [M0-D208] (§0.5
    [M0-D79]'s bound), the cell passing §2.6's other three tests (∇·u < 0, φ no greater than its 8 neighbours, bound); that sink takes the
    disk's mass above the floor and its momentum, its thermal and cold energy booked `swallowed`; Σ ≥ Σ_BH alone still forms one** — a
    one-cell grid holds a neutron star's mass in a block of a few cells and never drives Σ past Σ_BH (densest cell 1,554 over every probe,
    reports/black_hole.md M7; M0-R4 M10), while the black hole is decided by the remnant's mass against the maximum neutron-star mass
    (Fryer et al. 2012; O'Connor & Ott 2011) · measured on laserax-ai-server, 2026-10-23, RTX 4090: within 4 cells the 4,572.394 life's
    neutronized core peaks at 3,167 (0.65 m_tov_sb), 15,000's at 4,318, the 20 M₀ life passes at step 3,900 and 40 M₀ at 2,000
    (reports/black_hole.md M8) — the lead, 2026-10-23, at M0-R6: «Mass sink, r=4 (Recommended)».
  - [M0-D90] §5's G-WATCH («names … a calibration value other than the physics hash») · **the step may also name `m_tov_sb`, which P3's
    mass test ([M0-R6]) computes in-process from the neutron sheet for the run's physics (§2.11 item 2's procedure), never read; the
    step names no `calibration` (any case), so it cannot read the measured file** — [M0-R6] makes m_tov_sb physics in the step, and
    `watch_only` read NO-GO on its 7 mentions in sinks.wgsl and step/sinks.rs (laserax-ai-server, 2026-10-23, M0-D90's claim); scan
    tests/watch/check.py's EXEMPT, plant `calibration-in-step` — the lead, 2026-10-23, at M0-D90: «Named exemption (Recommended)».
  - [M0-D92] §1.9.3's core_collapse row («N_Fe is converting matter (L_N < 0)») · **it also needs M > m_ch_sb**, m_ch_sb as [M0-D81]
    reads it (a scene without the electrons' cold pressure has no ceiling, and the row refuses none): a remnant at or under it whose
    cold centre overshoots into N_Fe's gate reads the rows below — white_dwarf or planetary_nebula — and bounces back, the mirror of
    [M0-D81]; the other rows, the order, the events' rule and §1.8.5's latch unchanged (the game's slow-down still fires on any N_Fe rate)
    · measured on the RTX 4090 (laserax-ai-server, idle, 2026-10-25, 255ec37; tasks/M0-D92.md): the M₀ life (3,351.032, m_up_sb's light
    end) flashes its helium core to iron inside one 16-step frame at t 1504.18 (L_nuc 1.3 × 10⁸ against L ≈ 10⁴), the iron centre goes
    cold and falls in while the envelope leaves, and at t 1512.08 (step 133,534) it touches the gate by 0.2 % (Y_e Σ = 0.4617 × 347.2 =
    160.3; the object 2,922, 474.7 unbound) — core_collapse, side Heavy, m_up_sb's bracket refused; the same physics run on bounces
    (Σ_c 347 → 129 → ~44, X_n,c 0.14) and ends white_dwarf at t 1577.42 (step 140,942, 2,364 left); on 6409791's binary (the tree the
    RTX 5090 ran) the same card's flash came at t 1600.26 holding 2,724 and its centre peaked 7 % under the gate (Σ_c 321.4), ending
    white_dwarf at t 1621.56; with the bound m_up_sb's bisection read 3,351.032 Light and 3,951.951 … 46,914.450 Heavy (core collapse at
    t 10.9–13.0); the Sun-like preset (≈ 3,118) is under m_ch_sb by construction — the lead, 2026-10-25, at M0-D92: «No collapse ≤
    m_ch_sb (Recommended)».
  - [M0-D93] §0.5 [M0-TJ4] (3)–(4)'s ends («the passes end after the first one with …», «ending at the first round with both … ≤ …»)
    and (6)'s «the only ceiling» · **a step whose sums leave the float's range ends there, unconverged, as at the ceiling** — a
    pass's two bounds ((4)'s Σ c_i (u_i^{k−1})² and Σ (C_i/Δt) (T_i^{k−1})²), or a round's sums (γ = (r, z), η = (z, A z) or
    pᵀAp, either measure), not finite end the step at once, the cells left at the last iterate; it commits by limited fluxes
    (§0.5 [M0-D89]) and prints `SR-WARN heat unconverged step <n> passes <k> rounds <r>`; on the GPU (f32) and the twin (f64) alike;
    every tolerance, the ceiling and a finite step unchanged · measured on the RTX 4090 (laserax-ai-server, idle, 2026-10-25, 255ec37
    + its working changes; tasks/M0-D93.md): in the 20 M₀ life (`calibrate --only m_bh_sb` at 67,020.643) P4 leaves cell (294, 205) at
    Σ 1.73 × 10⁻⁶ holding 49.8 (T⁰ 3.7 × 10⁷, u ≈ 7.9 × 10²⁵) beside vacuum; in step 16,127 Σ c u² reads inf, every pass's first
    round γ and η NaN, so the method stopped as solved at round 0 seventeen times and the Newton test read the unmoved iterate as
    converged; (5) then booked R 3.3843 × 10²⁵, δ −1.31 × 10²⁰ and P8 floored every cell — the life's floor_added and radiated
    3.38 × 10²⁵ to its end (the lead's record, M0-V20); ended there, the step books R 236.5 and floor_added 2,049, the cell emits
    24.4156 of its 48.4 (the f64 twin from the same start reaches its own ceiling, 2 passes and 4,096 rounds, and emits 24.4156) — the
    lead, 2026-10-25, at M0-D93: «End it unconverged (Recommended)».
  - [M0-D94] §2.7's "a_r, c_sb, κ₀, k_cond 4 × 10⁻⁷, 200, 1, 0" as [M0-D50] left it (a_r 4 × 10⁻⁵, c_sb 200) · **c_sb 400 and
    a_r 2 × 10⁻⁵** — a_r c_sb held at 8 × 10⁻³, so F_rad (§2.4.1: D = c_sb λ(R)/(κΣ) on a_r T⁴, R scale-free), the thin-gas
    ceiling c_sb a_r T⁴, σ = a_r c_sb/4 (§1.10.3) and K1's gaps are unchanged; c_sb alone moves the push f = κΣF/c_sb (§2.4.4,
    halved), r_acc's 2GM_s/c_sb² (§2.6: the 2-cell floor up to M_s 160,000, from 40,000) and §2.11 item 6's bound (max_gas_speed
    under 200); the bound itself, every tolerance and every other constant unchanged; the physics hash moves, so every calibration
    item is measured again (§2.11, G-CAL) · measured on the RTX 4090 (laserax-ai-server, M0-D93's frame record of the largest 4 × 4
    block rms speed, its centre and the nearest sink, every 16 steps, on the tree after M0-D93's fix; tasks/M0-D94.md): the 20 M₀
    life (67,020.643) passes c_sb/2 = 100 twice by under 1 % — 100.10 at step 2,650 in the supernova's ejecta (block mass 0.030, x
    570, no sink; 95–100 from step 2,362 to 3,178 as they stream to the edge) and 100.97 at step 20,816 of the lead's trajectory, 1.63
    cells from a 20,682 sink, inside its 2-cell r_acc (free fall √(2M_s/r) 159; 3 frames over 100, all under 2 cells) — no speed cap,
    no kick; max_gas_speed read outside the hole's reach, or a wider r_acc, leaves the ejecta's 100.10 — the lead, 2026-10-25, at
    M0-D94: «c_sb 400, a_r 2e-5 (Recommended)».
  - [M0-D70] §1.9.2's "8-connected blocks that hold a cell with Σ ≥ Σ_obj … Identity: an object inherits the id of the previous
    frame's object with which it shares the most block mass (≥ 25 %)" (with M0-T58's declared choice, a sink's block a member, and
    §0.7's "*object* — a connected body of gas") · **a sink that no block of the summary holds** (outside the box, which follows the
    gas alone, §1.3.3) **is an object of its own**: M its mass, c the sink, R half a block, stage by §1.9.3 (black_hole), a wisp under
    1 % of the Sun-like mass as gas is; **identity shares, per common block, the lesser of the two frames' gas masses, and per sink both
    hold the lesser of its two masses** — a previous sink, carried on by its velocity over the frame's sim time, is the sink nearest that
    point within the larger of the two accretion radii, max(2 cells, 2GM_s/c_sb²) (§2.6; two live sinks are never closer), a merge
    gathering several; 25 %, the heavier id on a merge and the larger part on a split unchanged; the observers' snapshot (§0.5
    [M0-D76]) carries each object's sinks, one without them refused · measured on the RTX 4090 (laserax-ai-server; tasks/M0-D70.md):
    M0-V9's F1 — the 20 M₀ life's black-hole object, 28,907 of 30,787 in its sink, took a fresh id each time its sink crossed a 4-cell
    block (59 ids in 54 t.u.: by block, a sink one block over shares only the gas, 1,880, under 25 %); M0-D66's T 3 cloud — the sink
    alone was an object while the box held it (steps 41–1,280), then the box emptied (the Δt that followed is M0-D96's) — the lead,
    2026-10-26, at M0-D70: «Its own object (Recommended)», «Share by sink (Recommended)».
  - [M0-D96] §2.3.5's "Δt = min(C · min_cells …, η_g · min_cells …)" over the active box (§1.3.3), which has no cell once no
    cell is at or above Σ_vac (M0-T21's reduction then gave the largest finite f32) · **an empty box steps on the floor gas**: every
    cell of the world is then in P8's floor state (Σ_floor, u = 0, T = T_floor), so the min over the world is the fastest floor
    gas's — hydrogen's fractions (1/μ = 2, Y_e = 1, the largest of the ten species) — Δt = C / [2 c_floor], no gravity term (P2
    runs over the box alone); a box with a cell holds its margin's floor cells already, so the floor's rate is taken only when the box
    is empty and every run with gas keeps its bits (the physics hash unchanged); a world with no gas from step 0 runs its clock too ·
    measured on the RTX 4090 (laserax-ai-server; tasks/M0-D96.md): M0-D66's T 3 cloud — its sink eats the cloud, the box empties at
    step 1,521, Δt was 3.4028 × 10³⁸: the clock froze at t 11.0 and P3 drifted the sink to infinity, so `--until ending` never met;
    with the floor's 0.447 the ending meets at step 1,529 (t 14.13), the sink finite — the lead, 2026-10-26, at M0-D96: «Floor gas's
    step (Recommended)».
  - [M0-D95] §3.3's `ending` gloss "(any object holds a remnant stage for 10 t.u.)" as [M0-D78] reads it ("the `ending` event —
    `--until ending`, m_ign_sb's `ignition|ending`, m_up_sb's `collapse|ending` … — fires at the first frame where the displayed
    remnant stage has been shown …"), §2.11 items 3–4 and 6 ("until it ignites or fails", "run to their ending") and §2.12.2's
    `"until": {"condition", "met"}` · **a life's ending is its heaviest object's**: every object still fires its own `ending` event
    (logged in `events`, never stopping the run); `--until ending` — and the ending half of `ignition|ending` and `collapse|ending` —
    is met at the first frame whose heaviest object (M = gas + sinks, §1.9.2; §1.9.6's default selected star, as §2.12.5's
    `object_until` already reads it) has fired its `ending`, at that frame or an earlier one; §2.11 items 3–4 and 6 read that
    object's ending, a lighter object's never (a record stopped on one is on no side, exit 6); the `ignition`, `core_collapse` and
    shown neutron_star / black_hole early stops stay any object's; §2.12.2's `until` gains `object`, the id of the object whose
    ending is the life's, present only when there is one; §1.9.5's readout unchanged (it reads the selected star's own ending) ·
    measured on the RTX 4090 (laserax-ai-server, 255ec37; M0-V9's F1, M0-V20's verdict): m_bh_sb's 20 M₀ life (67,020.643) stopped
    on object 68's failed_star (1,700.585, held 10.015 of hold_t 10.0, step 23,987) while object 72 (30,618.4) had shown black_hole
    from t 76.09, its hold max(10, 20 τ_dyn) ≈ 169 t.u. — side_bh «on neither side» (exit 6); a fragment's neutron_star there
    would have read Light with no error (M0-R6 M1: the 20 M₀ cloud breaks into 8–16 clumps near M_ch) — the lead, 2026-10-26, at
    M0-D95: «Heaviest object's (Recommended)».
  - [M0-D97] §1.9.2's "Identity: an object inherits the id of the previous frame's object with which it shares the most block mass (≥
    25 %) … on a merge the heavier id survives" as [M0-D70] reads it ("25 %, the heavier id on a merge and the larger part on a split
    unchanged") · **the id follows the centre**: a new object that holds a previous object's centre c (§1.9.2: the block of its max-Σ
    cell, or its heaviest sink's successor as [M0-D70] matches sinks) keeps that object's id, and with it the per-id history ([M0-D78]'s
    `ignited` and `x_h_max`, [M0-D88]'s passed core collapse), whatever its share, when that previous object is the one it shares the
    most with; those pairs are taken first, then the ≥ 25 % shares as before — on a split the part holding the centre keeps the id (a
    blast's core, a planetary nebula's white dwarf), the other parts are new with no history; a merge keeps the heavier id; §1.9.3's
    rows unchanged · measured on the RTX 4090 (laserax-ai-server, 2026-10-26, the lead's chain; build/calibrate_runs/
    2026-10-26T16-49-42Z/m_bh_sb-07): the 11,200.210 life's star (object 1) collapsed at step 1,025 and went supernova at 1,192; at
    1,928 its neutron-matter core (X_n,c 0.735, Y_e,c 0.123) split off as a fresh object 2 while the ejecta kept id 1, so the core
    read failed_star (never ignited, no passed collapse) and the life ended on it «on neither side of the threshold» (exit 6) — the
    lead, 2026-10-26, at M0-D97: «Id follows the centre (Recommended)».
  - [M0-TJ5] §6.2.5's "Hosting: none in M0 (reports/web_hosting.md feeds a later milestone)" · hosting is none in this project,
    in M0 or after it: the site `https://tykungames.com` (its pages, game picker, look and ads), the box `games-box`, the CDN, the
    consent rules and every live deploy are `../tykun_games`'s, which deploys a web build this project marks ready in its tracker
    (R20); reports/web_hosting.md stays as the record `../tykun_games` reads; the smoke still serves web/dist locally · the lead's
    direction of 2026-10-27 (M0-TJ5's Ask: «I want them to know we're taking over the live push of their games and the website
    itself.»), confirmed at M0-TJ5: «Confirm, as listed (Recommended)».
  - [M0-D99] §3.4's Desktop "`--status-port <port>` serves `GET /status` on 127.0.0.1" · **its port taken, the server binds the
    first free port of 47811–47830 (the asked one tried first), prints one stdout line `SR-STATUS-PORT <n>` and serves /status
    there; none free, `SR-ERROR --status-port <p>: cannot listen on 127.0.0.1, nor on 47811–47830 (<os error>)` and the args exit
    as before**; §3.6, launch.json and launch.py unchanged — launch.py still refuses a held 47811 before the game starts, so the
    fallback serves runs started without it; the `desktop` scope's `port-taken` case and `port-no-fallback` plant hold it · the
    lead's ask, 2026-10-28, as the plan records it («the app finds an open port when its own is taken»), and the lead's ruling at
    M0-D99: «(b) App side only».
  - [M0-T74] §5.2's G-MULTI "Two Sun-like presets 240 cells apart, 20 τ_dyn: two objects with stable ids" · **the run is to
    `sim_time:40` (about 11 of the cloud's τ_dyn, ≈ 3.6); the 240 cells, the two objects, the stable ids, no non-finite value and both
    readouts filled stand** — measured on the RTX 5090 at the calibrated Sun-like mass (3,137, a = 38.7): two objects at t = 10, 20, 30
    and 40 (both on the main sequence at 40), one object (5,749, iron_core) at t = 72 = 20 τ_dyn, the clouds having fallen together
    under their own gravity (a gap of 162.6 cells between the edges at the drop); §2.10's presets, in scene files and `preset:<name>`,
    are at calibration's `preset_mass_sb` when a calibration is embedded (a tree with none keeps the nominal disk and its `SR-WARN`) ·
    the lead at M0-T74, 2026-10-28: «Shorten to 40 t.u. (Recommended)».
  - [M0-D68] §0.5 [M0-D64]'s "cell i taking (½p_i + w_i(q − ½(p_i + p_j)))(φ_i − φ_j)Δt … and j the rest", §0.5 [M0-D66]'s
    "G-JEANS's cloud at U_th = 0.07|W| (T 3.3132)" and the ledger case's leave momentum band 5e-3 · **each cell of a face keeps
    ½Δt·p·(φ_i − φ_j) of its own; the rest, D = Δt(q − ½(p_i + p_j))(φ_i − φ_j), when a cost (D < 0) is paid first from the
    pair's relative motion on the face's axis — c = min(−D, ½ · ½Δu²/(1/Σ_i + 1/Σ_j)), Δu = u_i − u_j of the half-step state —
    by the impulse δ to i and −δ to j that lowers their kinetic energy by c (the smaller root of ½(1/Σ_i + 1/Σ_j)δ² + Δu·δ + c
    = 0, in the form without cancellation), each cell's energy changing by its own kinetic part (u·δ + δ²/2Σ); D + c, or a
    gain, is shared by w_i = Σ_i/(Σ_i + Σ_j)**; GPU (`face_work`, both cells of a face reading it in one orientation) and
    twin alike; G-JEANS back at U_th = 0.05|W| (T 2.3666), with J ≤ (1 + 10⁻²) × its start in every summary beside J ≤ ¼ (heat
    off and γ = 2: J = G/(2K) is constant along an adiabat), plant `face-work-heat-pays` (the payment off); the ledger's leave
    momentum band 1e-2 until M0-D69 · on [M0-D64]'s split the diffusive flux's work came out of heat, and the cold cloud lost
    8× its entropy (J 0.129 → 1.04 at (81, 64), step 165; the CPU twin alike); every other share of that cost between the two
    cells' heat (½/½, donor, receiver, by heat, the hotter pays, inverse mass) left J at 4.5–83× its start; capping the cost at
    each cell's adiabat held J but left 9.0 × 10⁴ unpaid on [M0-D64]'s hot compact disk (unbooked, D64's defect back); paid
    from relative motion J stays at its start, 100 × in 161 steps, one object, and on the hot compact disk no heat step
    unconverged (309 on the old split, twin) with the energy invariant at 6.8 × 10⁻⁵ |W| per τ_dyn (bound 1e-3); the share ½
    is tuned (0.4–0.6 hold, ¼ gives 1.08×, ¾ 1.03×, all of it 1.56×); the impulses net −1.2 × 10⁻⁸ (twin), but the collapse
    runs as on Σu·g (Σ|p| 6.82 × 10³ against Σu·g's 6.88 × 10³ at step 100, the old split's 8.10 × 10³), so the ledger's disk
    beside a leave edge drifts 8.05 × 10⁻³ of Σm|u| through the box's one-sided outer ring (M0-D69; 7 × 10⁻³ on Σu·g, 8.4 ×
    10⁻⁴ on the old split) — measured on linux-pc, CPU f64 twin, and laserax-ai-server, RTX 4090, 2026-10-28 (tasks/M0-D68.md)
    — the lead's answers at M0-D68, 2026-10-28: «Relative motion first (Recommended)», «(1 + 10⁻²) × start (Recommended)»,
    «Back to 0.05|W| (Recommended)», «1e-2 until D69 (Recommended)».
  - [M0-D69] §0.5 [M0-D68]'s "the ledger's leave momentum band 1e-2 until M0-D69" and the twin's and the shader's one-sided
    difference on the box's outermost ring (§1.4.2's "g = −∇φ by central differences", as M0-T29 and M0-T31 built it) · **central
    differences in every cell of the box, the outermost ring reading φ one cell past the box from the zero-padded convolution,
    which holds it exactly (padded size ≥ 2 × the box, K even: the offset n/2 aliasing −n/2 is K's own value); the ledger's leave
    momentum band 7e-3 of Σm|u|** · §1.4.2 unchanged — its central differences now hold on the ring too; GPU (`grav_columns` and
    `grav_rows_inverse` keep φ at y = h, y = −1, x = w and x = −1 in the work buffer, `grav_gradient` reads them) and twin
    (`Convolver::convolve_ringed`) alike · with matter on the ring the net self-force read 3.4 × 10⁻² of Σ m|g| one-sided and
    1.5 × 10⁻¹⁶ now (twin; the GPU 1.06 × 10⁻⁸ on a 128 × 128 world with matter on all four edges); the ledger's leave case 8.05
    × 10⁻³ → 5.54 × 10⁻³; the rest is source-term gravity on [M0-D68]'s source, not the edge — the same disk with no edge near
    drifts 1.15 × 10⁻² (1.04 × 10⁻² at T 0.05), and a disk whose rim touches the edge drifts as in a wider world (39.8 against
    39.3) under either ring rule (M0-V7 observation 1, carried to M0-T106) — measured on linux-pc, CPU f64 twin, and
    laserax-ai-server, RTX 4090, 2026-10-28 (tasks/M0-D69.md) — the lead's answer at M0-D69, 2026-10-28: «7e-3 (Recommended)». The band
    no longer sees the ring since [M0-D212]'s take-back; the ledger reds it through `ledger.taken_back` (§0.5 [M0-D214]).
  - [M0-D110] §1.3.2's P1 row "Δt_n is the reduction P9 made at the end of step n−1 (step 0 reduces the initial state first)" ·
    **on a step whose P0 paints or drops a preset, P0 re-makes the CFL term after its edits: C / the largest (|u|+c)/Δx +
    (|v|+c)/Δy over the box P0 left (§1.3.3, re-fit when the edit landed outside it; an empty box's the floor gas's, §0.5
    [M0-D96]), by the same fixed-order tree, and Δt_n is the lesser of it and P9's Δt_{n+1} of step n−1, whose gravity term
    stands (P2 has not run on the edited state, and g outside the old box is what P2 left there)**; step 0 likewise, after the
    initial reduction; a step whose queue holds no paint or drop records none of it and keeps its bits (G-WARP), under the
    latch's frame too (§1.8.5: its dispatches take the latch's sizes); erase, heat, cool and Clear keep P9's Δt · measured on
    the RTX 4090 (laserax-ai-server, 2026-10-29; tasks/M0-D110.md): the first stroke into an empty world (H, radius 8, T 2)
    stepped on the floor gas's 0.4472 against its own bound 0.0673 (Δt · max r_h ≈ 2.7 against C = 0.4; c Δt ≈ 1.3 cells on
    one axis, the block's figure) and its vacuum resets put back 4.7 % of the
    paint (M0-D101's run); now 0.0673 and none put back; a paint into a cold H disk (T_floor, Σ_c 0.005) 0.2920 → 0.0726 —
    the lead's answer at M0-D110, 2026-10-29: «Gas-speed term only (Recommended)».
  - [M0-D112] §1.11 (Glow)'s "bright pass on luminance > 0.8 at half resolution" · **the bright pass keeps a cell when its brightest
    channel — max(R, G, B) of the Glow view's cell image, the sRGB-encoded values it reads — is above 0.8, and zeroes it otherwise;
    the half resolution, the 9-tap Gaussian (σ 3), the upsample and the intensity 0.6 (§4.11) unchanged** · §1.11 normalises the
    blackbody table to its largest channel, so a hot cell's luminance falls as its blue rises (0.721 at the table's 40,000 K end
    colour (158, 184, 255)): measured on laserax-ai-server, RTX 4090, 2026-10-29 (M0-V11) the luminance test passed 0.8 only from
    3,907 K to 13,478 K, and the Massive preset's disk (steps 512–896) and the Sun-like main sequence's core never bloomed; now every
    cell hotter than ~3,400 K blooms, matter past the table too; the haze (at most 0.6 × #2A3550, largest channel 0.314) stays under
    the threshold — the lead's answer at M0-V11, 2026-10-29: «Brightest channel > 0.8 (Recommended)».
  - [M0-D113] §1.11's Heat view ("the sequential map of §4.11 over log₁₀ T_K from 1 to 10"), Element view ("vacuum black") and Density
    view ("over log₁₀ Σ from −6 to 4"), and Glow's haze that fades to 0 at Σ_floor, read with §4.11's bg.space ("the world's background and
    vacuum") · **a cell whose blended Σ is below Σ_vac (`assets/physics.json`, 10⁻⁶) draws bg.space #05070D in every view, ahead of the view's
    formula; Σ_vac and above is the view's formula as written; in the Glow view the glow still adds over it (bg.space's largest channel,
    0.051, stays under the bright pass's 0.8)** · measured on laserax-ai-server, RTX 4090, 2026-10-29 (M0-V11, images/M0-V11.sun_ms_s2721_*.png):
    the Sun-like preset's empty corners read #000000 in Glow and Element, #000004 in Heat and #440154 in Density — the Density view's empty
    world a dark-purple rectangle on the window's bg.space; M0-T80 built §1.11 as written and declared the gap — the lead's answer at M0-V11,
    2026-10-29: «bg.space in every view (Recommended)».
  - [M0-D107] §3.4's Web "`python3 -m http.server 47812 --bind 127.0.0.1 --directory web/dist`" and §3.6's `web` row "the static server on
    47812" · **the static server is the same `http.server` command on port 47840, the service declaring `port_range` [47840, 47859]: a
    port held by a process launch.py did not start, `start` takes the first free port of the range and prints `ready on port <n>` (the
    word «on port <n>» in `status` and in the record too); every refusal of a held port stays for a service with no `port_range`, and a
    range with no free port is refused naming it; the range is clear of the game's 47811–47830 (M0-D99); `tests/web/check.sh` and
    `tests/smoke.sh` read the printed port, the `web` scope's `ready-held` case and its plants `web-no-port-range` and `web-port-ignored`
    hold it** · measured on win-laptop (Laser2025-20), 2026-10-28: VS Code's helper (pid 25920) held 47812 all evening, so `web` and
    `desktop[launcher]` read NO-GO on the held port (logs/M0-D65.web.log, M0-V11-win.web.log) · the lead's answer at M0-D107, 2026-10-30:
    «I want the launchers to automatically find the next free port, lets not be stopped by that» (the web service takes the next free
    port of a declared range, the lead's pick over «read a held port as NOT RUN»); the game's own launch.json entries, whose 47811 launch.py
    still refuses when held, are unchanged (M0-D99).
  - [M0-V12] §4.2's "Selected tool, rung and view use `accent`" and its top bar, which sizes no item · **while the clock is paused the
    speed readout (`time.paused`) is `accent` too; the Pause/Play button is as wide as the wider of `time.pause` and `time.play`, and the
    readout sits in a slot as wide as its longest usual text (a capped ×1000, Max's speed at six digits), so nothing in the bar moves when
    the clock changes** · measured at M0-V12, 2026-10-30, on the lead's own web run (Chrome on the lead's PC): in an empty world the
    bar's only sign of a pause was the button's label, and pausing, a rung or the cap resized the button or the readout and moved
    everything after them — the lead's words at M0-V12: «Its not clear when the game is played or paused... the button changes but since
    theres nothing to see I dont know which is which, maybe change that so its clearer and also so that the width of the button doesnt
    change. I dont like when an interaction in a bar moves the whole bar».
  - [M0-V12] §4.12's heading ("English: "," groups thousands") read against its Speeds line ("ladder rungs as written (×0.1 … ×1000);
    `{actual}` at 2 significant digits") · **`{actual}` is never grouped in thousands, as the rungs are written: «Speed max (running
    ×4200)», «Speed ×1000 (running ×1200)»** · M0-T24 wrote it ungrouped (`sig2`) and format.rs's `actual_number`, which no caller
    reads, grouped it; M0-T85 and M0-T88 left the point to the lead — the lead's answer at M0-V12, 2026-10-30: «Ungrouped, ×4200
    (Recommended)».
  - [M0-V12] §1.8.5's "supernova (§1.9.4) → ×0.1 — only ever slower … and the banner (§4.3) shows until then" and §4.2's banner "after
    an automatic slow-down" · **a supernova that comes while the core-collapse banner still shows — the clock where the collapse put it
    — takes the banner over: `banner.supernova`, the rung unchanged** · measured at M0-V12, 2026-10-30: at ×0.1 the supernova slows
    nothing, so the core-collapse banner stayed through it and `banner.supernova` showed only if the player had sped up in between
    (`TimeControl::on_event`, a probe of `sr_physics::time` on linux-pc), while on the RTX 4090 the massive preset's supernova comes 16
    steps (0.068 t.u., about 0.7 s at ×0.1) after its collapse — the lead's answer at M0-V12: «Supernova takes over (Recommended)».
  - [M0-R12] §1.11's Glow b "1 − exp(−(T_K / 3000 K)⁴)", its Heat map "over log₁₀ T_K from 1 to 10" and Density map "over log₁₀ Σ
    from −6 to 4", §1.12's Clear "settings (rung, view, edge mode, slow-down)", §4.2's Centre "`presets.place_hint` shows under the
    world" and its integer scale s · **b at the player's setting S (today's at the default 3,000 K, byte for byte), each map over
    the player's range (today's the default, «Fit to view» once on a click), a legend under the world with the hint below it, a zoom
    z · s, and Clear keeping the four settings — amended in place, each passage tagged [M0-R12]** · measured on real dumps
    (reports/display_range.md: the Massive supergiant 100 % one white disk in Glow, the Sun-like envelope in 0.16 of a Heat stop) —
    the lead's answers at M0-R12, 2026-11-01: «G3 luminance dimming (Recommended)», «Keep today's white bloom (Recommended)», «Range +
    Fit to view (Recommended)», «Under the world (Recommended)», and for the zoom «File a zoom block after R12's (Recommended)».
  - [M0-D134] §1.9.3's failed_star row («never ignited, d_c ≥ 0.5, L_H < 0.01 L») and its display hold («a stage … is displayed after
    3 consecutive identical results») · **failed_star also needs the protostar row's settled test, |v_r| ≤ 0.05 √(GM/R) and 2P/|W| ≥
    0.8; and the displayed stage never steps back — an ignited object never shows cloud, collapsing or protostar again (a raw cloud
    keeps the stage shown), before ignition those three show forward only, cloud → collapsing → protostar, and no cloud after a
    failed star — the raw stage still reads every row as written** · measured on linux-pc's lavapipe (LLVM 20.1.2), 2026-11-02,
    the presets at calibration's masses, 16-step frames (logs/M0-D134.measure.log): the cold cloud's centre is held mostly by the
    cold pressure, d_c 0.55–0.65 at the drop, so the Sun-like preset read failed_star from step 17 to 161 and the 15-Sun from 17 to
    193 while falling in at up to −0.6 √(GM/R); the Sun-like, ignited at step 273 with L_H then mostly outside [0.5 L, 2 L], fell
    through to cloud — the lead's answers at M0-D134: «Must be settled (Recommended)», «Display holds (Recommended)».
  - [M0-D140] §1.9.3's white_dwarf row (as [M0-D81] reads it) and planetary_nebula row · **each also needs the protostar row's
    settled test, |v_r| ≤ 0.05 √(GM/R) and 2P/|W| ≥ 0.8, as failed_star does since [M0-D134]** — the other terms, the order,
    [M0-D134]'s display hold and §1.9.5's ending hold unchanged · measured on linux-pc's lavapipe (LLVM 20.1.2) and the RTX 4090
    (laserax-ai-server) alike, 2026-11-02, the Sun-like preset at calibration's mass, 16-step frames (logs/M0-D140.measure.log):
    ignited at step 273, it re-expands after its flash with its centre still held mostly by the cold pressure (d_c 0.59–0.61) and
    burns nothing (L_nuc 0), its hydrogen unburnt (X_H,c 0.7318) — raw white_dwarf from step 401 to 657 at v_r up to +0.20
    √(GM/R), shown from 433, and with [M0-D134]'s hold shown through step 1,000; settled, it reads none on its first 2,000 steps
    (near rest at steps 529–577 its 2P/|W| is 0.787–0.798) — the lead's answer at M0-D140: «(a) Settled test (Recommended)».
  - [M0-D141] §1.9.3's main_sequence row («L_H ≥ 0.5 L and X_H,c ≥ 10⁻³», as [M0-D53] reads it: 0.5 L ≤ L_H ≤ 2 L) · **main_sequence
    reads an ignited object whose largest burning group is hydrogen — L_H > 0, the largest L_g, ≥ 0.1 L_nuc, X_H,c ≥ 10⁻³ — as the
    other burning rows read theirs; the [0.5 L, 2 L] window holds the ignition event alone (§1.9.4 as [M0-D53] and [M0-D78] read
    it)** — the other rows, the order, [M0-D134]'s display hold and §1.9.5 unchanged · measured on the RTX 4090
    (laserax-ai-server), 2026-11-02, the Sun-like preset at calibration's mass, 16-step frames (logs/M0-D140.iterate.log):
    ignited at step 273, then raw cloud on every frame from 289 to 2,000, L_nuc/L from 0 (steps 417–657) to 86 (step 769), never
    inside [0.5, 2], X_H,c 0.7326 → 0.7292 — with [M0-D134]'s hold the readout showed «Collapsing» from step 65 to 2,000; after
    it, main_sequence from step 305 to 2,000, the 16 frames burning nothing raw cloud under the hold (logs/M0-D141.stage_order.log)
    — the lead's answer at M0-D141: «(a) Largest group (Recommended)».
  - [M0-D138] §4.2's Centre and §4.6's star readout (nothing over the world but the tool's outline, the banner and the armed
    preset; the readout's lines as listed) · **from core collapse on — each object whose shown stage is core_collapse, supernova,
    neutron_star or black_hole — a ring is drawn over the world in every view around the tracker's centre c (§1.9.2: its heaviest
    sink, else its densest cell), 14 px radius on screen at every zoom, a 2 px `accent` stroke over a 4 px `bg.space` halo, under
    the banner, none for a centre the zoomed view does not show; and the selected star's readout adds `star.remnant` = "Remnant:
    ringed in the world" under its `star.fate` or `star.ending` line while it is ringed** — no view's colours change, Glow's S
    and every map unchanged · measured by M0-TV3 on linux-pc's lavapipe, 2026-11-02, the 15-Sun preset (images/tv3/massive/):
    from core collapse the ejecta cover the whole world, every cell white in Glow, the core a crosshair-sized dot or nothing at
    scale 2 — the lead's answers at M0-D138: «Mark the remnant (Recommended)», «From core collapse on (Recommended)»,
    ««Remnant: ringed in the world» (Recommended)».
  - [M0-D139] §1.8.5's «with the setting off, steps run through events» and §4.2's banner (shown only «after an automatic
    slow-down») · **an ignition (§1.9.4) the slow-down's banner does not name — the setting off, or the rung already at ×1 or
    slower — shows `banner.ignition_notice` = "Hydrogen ignition — the cloud has become a star" in the banner's slot and tokens for
    5 s of wall time, a Clear ending it; it never changes the rung, and the slow-down's banner, when there is one, takes the slot
    over it** — the slow-down, its rungs, its banners and their end unchanged · measured by M0-TV3, 2026-11-02: with the box
    cleared a 15-Sun cloud lights with no sign on screen (ui/banner.rs's «the_setting_off_means_no_slow_down_and_no_banner») —
    the lead: «for large stars it goes so quick that I dont know when the gas cloud actually becomes a star», and at M0-D139:
    «(a) Notice in banner spot».
  - [M0-D144] §5.4 G-WEB's «the canvas's central 100 × 100 px are not all black» · **read from the canvas's own image
    (`toDataURL`), the 100 × 100 px at the world's centre (`srWorld`, a §3.5 dataset value the app now writes) hold opaque pixels
    more than 2 levels off `bg.space` on a channel while the world's two corners read `bg.space` within 1; plant
    `web-preset-not-dropped`** · «not all black» holds for an empty page (bg.space is not black), and a Chrome screenshot under
    §6.2.3's flags reads the WebGPU canvas all transparent (measured by M0-D144 on linux-pc, Chrome 156, 2026-11-02; the canvas's
    `toDataURL` reads the frame, panels and star; an empty world moves ≤ 1 level by egui-wgpu's dither) — the lead at M0-V13:
    «File a D for a stricter case (Recommended)».
  - [M0-D146] §1.11 [M0-R12]'s «the middle button drags the view (clamped so the world covers the centre area whenever it is larger)» and §4.2's «With the zoom (M0-T129) the world's scale is z · s, clipped to the centre area» · **the zoomed world is clipped to the world's place at z = 1 (`legend::layout`'s world rect), and the drag is clamped so the zoomed world covers that rect; the legend and the hint stay in view** · the build clips and clamps to that rect (crates/sr-app/src/ui/zoom.rs), declared by M0-T129 and left without its contract amendment; clipping to the whole centre area would paint the magnified world over the legend and the hint — the lead at M0-V13: «Keep the build (Recommended)».
  - [M0-TG2] §2.3.4's scheme (P4 updates every cell), §1.4.2's sources as §0.5 [M0-D64] and [M0-D68] read them (work at
    every face), §2.7 [M0-T19]'s P8 rules, §2.9's momentum («grid · sinks · escaped») with §5.1 G-CONS's sum, §1.3.2's P4
    and P8 rows and §2.12.3's dump · **the held core: P8 holds a cell with Σ ≥ σ_hold 10, ε_th ≤ η_hold 0.1 · ε_cold and no
    N_Fe rate, releases it past 2η_hold, under ½σ_hold or at N_Fe's gate, and zeroes a newly held cell's momentum (its
    kinetic energy left as heat); P4 leaves a held cell as it is, its faces to free cells reflecting walls (HLL against
    the mirror; mass, energy and species 0) with no gravitational work across them, inflow passing one way; a momentum
    term `held`; the mask in dumps; σ_hold and η_hold code constants until M0-D71g moves them into physics.json; a new
    §5.1 row, G-REST, on M0-R11's measured bounds — amended in place, each passage tagged [M0-TG2]; items 1–2 (collapse,
    accretion) the forms the build starts from, ruled final on the GPU lives' measurement at M0-D71f** · measured by
    M0-R11 on the CPU twin (linux-pc, 2026-10-28; reports/unresolved_remnant.md): P4 cannot hold a sub-cell remnant still,
    so P8's floor paid 71.2 % of the late Sun-like remnant's light over 10,000 steps of M0-D67's crop (96.3 % over the
    second half); held, 3.8 %, both SCF cold disks at rest (floor_added 2.1 and 0 over steps 1,000–10,000, against 7.2 ×
    10⁴ and 2.9 × 10³) and the energy invariant at today's drift (4.0 × 10⁻⁴); dual energy and neighbour borrowing moved
    the floor's cost instead of cutting it, and a pressure-only wall and a mirrored stencil ran away; physics.json keys
    would stale the shipped calibration's hash, so the game and every preset run would exit 6 (G-CAL) until a
    recalibration (≈ 2 h 17 min on the RTX 4090, M0-V9's O7) — the lead's answers at M0-R11, 2026-10-28: «H, held core
    (Recommended)», «η 0.1 (Recommended)», «Measured bounds (Recommended)»; at M0-TG2, 2026-11-02: «In code
    (Recommended)», then «but would it be more proper to put them in the physics json?» and «Code now, move later
    (Recommended)».
  - [M0-D71] §2.3.4 [M0-TG2]'s one-way inflow (report item 2, «the form the build starts from») and §1.4.2 [M0-TG2]'s
    inflow face, and §5.1 G-REST's «each holding its momentum (grid + held) to 10⁻⁶ of Σm|u|» on the disks · **no inflow:
    every face between a held and a free cell is the reflecting wall, nothing crosses it either way — item 2 moves to
    M0-D71f, measured on the GPU lives (accretion past m_tov_sb) and its form designed there; the disks' grid + held
    momentum printed, not graded, the `held` booking graded where it holds by construction — a held wall, gas driven
    against it and a uniform g on a strip, grid + held to 10⁻¹² (Δt g M for the last)** · measured by M0-D71 on the twin
    (linux-pc, 2026-11-02): with inflow the M 900 SCF disk's floor_added over steps 1,000–10,000 read 392.6 against
    G-REST's 10 (2.26 without, M0-R11's 2.1; M 1,800 3.3 × 10⁻⁴ either way), every inflow face the envelope falling onto
    the core; source-term gravity does not conserve momentum (tests/gpu/ledger.rs, M0-V7 observation 1) — today's tree
    with no hold drifts 1.4 × 10⁻² and 2.2 × 10⁻⁵ of Σm|u| on the two disks, the hold 1.2 × 10⁻² (M 900), and at M 1,800
    every gas cell is held or vacuum (Σm|u| = 0, drift 1.5 × 10⁻⁸) — the lead at M0-D71, 2026-11-02: «Walls only, inflow
    later (Recommended)», «Booking exact, disks reported (Recommended)».
  - [M0-D149] §1.4.2 [M0-TG2]'s and §2.3.4 [M0-TG2]'s «its Σg·Δt booked `held`» and §1.3.2's P2 row · **a held cell's
    spared Σg·Δt reads the pull of everything but the held cells — φ_pull = K ∗ Σ_src with the held cells emptied, plus
    the sinks' §1.4.3, g_pull = −∇φ_pull as §1.4.2's g — which P2 solves beside φ on every step whose mask holds a cell;
    the core's own pull, which cancels over it, is never booked; the free cells' g, the held walls and every other
    `held` term as they were** — amended in place, each passage tagged [M0-D149] · measured by M0-D149 on
    laserax-ai-server's RTX 4090 (2026-11-03; tasks/M0-D149.md): the GPU's `held` on G-REST's M 900 disk, 2.0 × 10⁻³ of
    Σm|u| over 1,000 steps against the twin's 10⁻¹¹, was neither the f32 slots nor their cadence (read every step it grew
    to 2.8 × 10⁻³) but P2's f32 field: a step's Σ Δt·Σ·g over the grid nets ≈ 1.5 × 10⁻⁴ (5 × 10⁻⁸ of its Σ|·|, the
    twin's g 10⁻¹³ on the same state), and the held core carries it all, its spared impulse being its Σg·Δt (2.0 × 10³ a
    step, its walls' 21); from the field of the free gas the core's pull reads (6.4, 2.8) × 10⁻⁶ a step against the
    twin's (5.9, 2.3) × 10⁻⁶ — ≈ 10⁻⁵ of Σm|u| over 1,000 steps, under the grid's own 2 × 10⁻⁵ — and 0 at M 1,800,
    where every gas cell is held; P2's cost is ≈ 1.1 of 10.7 ms a step on the whole world (reports/step_cost.md, Quadro
    RTX 4000) — the lead at M0-D149, 2026-11-03: «Free-gas field (Recommended)».
  - [M0-D151] §0.5 [M0-D71]'s «the disks' grid + held momentum printed, not graded», for G-REST's M 900 SCF disk through
    `headless` (tests/gpu/ledger.rs) · **its `held` over 1,000 steps graded at or under the momentum invariant's drift
    without `held` (the grid's own source-term error), both relative to Σm|u|; the invariant's drifts and the GPU disks'
    grid + held stay printed** · measured by M0-D151 on laserax-ai-server's RTX 4090 (2026-11-03) with g_pull built:
    held 6.6 × 10⁻⁶ against 2.0 × 10⁻⁵ (P2's whole field: 2.0 × 10⁻³) — the lead at M0-D151, 2026-11-03: «Grade it
    (Recommended)». Its grade superseded by [M0-D174] (the invariant with `held` within 10⁻³ of Σm|u|).
  - [M0-D71f] §0.5 [M0-TG2]'s items 1–2 («the forms the build starts from, ruled final on the GPU lives' measurement at
    M0-D71f»), §2.7 [M0-TG2]'s hold test («its N_Fe rate is 0: X_Fe = 0 or Y_eΣ ≤ Σ_N … the form measured next») and release
    («or its N_Fe rate is > 0»), §2.3.4 [M0-TG2]'s one-way inflow and §1.4.2 [M0-TG2]'s inflow face · **item 1: a cell holding
    any iron is never held — the test reads X_Fe = 0 and a held cell is released once X_Fe > 0; item 2: walls only, final —
    every face between a held and a free cell is §2.3.4's reflecting wall, nothing crossing it either way (§0.5 [M0-D71]'s
    build), the one-way inflow retired** — amended in place, each passage tagged [M0-D71f], and G-REST struck from §5.5 (its
    GPU disks measured by M0-D71c, its window and crop here); item 1 built by M0-D152 ·
    measured by M0-D71f on laserax-ai-server's RTX 4090 (2026-11-03; reports/held_core.md): the gate form holds iron up to
    Y_eΣ = Σ_N and a held cell never compresses — the 4,572 life's core is 19 held iron cells (3,617, X_Fe 0.84) frozen at the
    gate from step ≈ 863, its ending neutron_star kept; the 20 M₀ life holds a dozen iron clumps of 2,979–3,731 (277 cells,
    42,818 of 67,020 by step 3,159) and forms no sink by step 8,807, where from the same step-1,362 state the tree before
    M0-D71's build forms one at step 2,600 (5,165.7, 1.06 m_tov_sb, a free ring clump) and shows black_hole; with the hold no
    core reaches m_tov_sb, and before it the sink needs no fallback onto a held core; the window's floor 4.56 % of radiated
    (1.39 % and 51.6 % by halves), the crop's 3.85 % — the lead at M0-D71f, 2026-11-03: «Hold no iron (Recommended)», «Walls
    only, final (Recommended)».
  - [M0-R13] §2.7 [M0-D71f]'s hold test («it holds no iron, X_Fe = 0») and release («or X_Fe > 0»), §2.3.4 [M0-D71f]'s «since no
    iron is held … a collapsing core is free», and §2.5.1's N_Fe row, q_ratio −1.14 · **the hold also takes a neutron-rich cell:
    X_Fe = 0, or X_n ≥ 0.5 while the cell's object (§1.9.2) is under m_tov_sb; released once X_Fe > 0 with X_n < 0.5, or once its
    object reaches m_tov_sb (G, the form M0-T130 builds and measures on three lives, ruled final there); N_Fe's q_ratio re-set so
    the collapse keeps nature's share — over the Massive life's collapse window (its core_collapse step + 120, the twin crop's R13
    tally) the core's P4 heat over the heat N_Fe absorbs inside [7.5, 30] (nature's ≈ 15, ×/÷ 2), the value M0-T131 measures and
    writes, K8's «not tuned» lifted for this one row** — amended in place, each passage tagged [M0-R13] · measured by M0-R13 on
    laserax-ai-server's RTX 4090 (2026-11-03; reports/cold_remnant.md): today's Massive core is never held (X_Fe 0.36, X_n 0.64),
    reads T_floor 10 K from step 920 to the ending (step 29,208) and spreads (Σ_c 1,020 → 45), N_Fe taking ≈ 12× the collapse's P4
    heat (nature: the binding ≈ 15× the iron's cost) and P4's pump the rest, the floor paying 3.93× the light after the supernova;
    held once X_n ≥ 0.5 (F), the core stays at Σ 783.1, degenerate (ε_th/ε_cold 0.05–0.11) at 2 × 10⁶ – 3 × 10⁷ K, floor 1.67×,
    ending neutron_star at step 14,394 — but M0-D152's 20 M₀ Repro forms no sink (today's at step 2,600, 1.06 m_tov_sb); q ÷ 10 (D)
    reads 1.3 × 10⁹ K at step 1,000 and 10 K by 2,000 without a hold — the lead's answers at M0-R13, 2026-11-03: «G: gated hold
    (Recommended)», «File it with the fix».
  - [M0-T130] §0.5 [M0-R13]'s and §2.7's «while the cell's object (§1.9.2) is under m_tov_sb» / «once its object reaches
    m_tov_sb», and §2.3.4's «none whose object reaches m_tov_sb» · **the gate reads the step's own mass, never §1.9.2's object
    (an observer: G-WATCH, I2) — the mass within r ≤ 24 cells of the cell, centre to centre (P3's disk form, §0.5 [M0-R6], at a
    wider radius), against m_tov_sb; built and measured by M0-D153, ruled final on its three lives; until then the step holds
    [M0-D71f]'s test alone (no neutron-rich cell is held)** · measured by M0-T130 on laserax-ai-server's RTX 4090 (2026-11-03;
    tasks/M0-T130.md): the Massive object stays over m_tov_sb until step 3,500–3,750 (4,860.0 → 4,474.3), its core spread by then
    (Σ_c 154.1, R₉₀ 15.6, against 1,022 and 1.4 at step 940), so the object gate holds nothing in time; the gate on P3's own disk
    r ≤ 4, built, holds the Massive core from step 940 (4 cells at Σ 783.1, 0 releases; ending neutron_star at step 14,394,
    3,919.3; T_c 2.1 × 10⁶ K, ε_th/ε_cold 0.067; floor ÷ radiated 1.67 from s_1000, today's 3.93) but holds the 20 M₀ Repro's
    neutron clumps at birth (disks 3,700–3,990, 7 → 19 cells frozen at Σ 788.9) and forms no sink by step 3,062 (the tree's
    sink at 2,600) — the held walls stop the infall, the disks fall to 1,000–3,900; offline on the same dumps, the mass within
    r ≤ 24 reads 4,600 at the Massive hold (step 1,000) and 5,349–5,701 about each Repro clump at its birth (step 1,700), m_tov_sb
    4,853.17 between them (margins −5 % and +10 %; NOT PROVEN on a life) — the lead's answers at M0-T130, 2026-11-03: «P3's disk
    mass (Recommended)», «Build it here (Recommended)», then «Revert to M0-D152's rule (Recommended)», «Same gate, r ≤ 24
    (Recommended)».
  - [M0-D154] §0.5 [M0-D93]'s «a pass's two bounds …, or a round's sums …, not finite end the step at once» · **a pass's
    bound Σ c u² that is in f32's range never ends a step: the GPU's c u², formed u² first past √f32::MAX of u, is re-formed
    without u² where it is not finite (bit-identical wherever it was); a round's term out of f32's range — r²/D, (C/Δt) ê², as
    the GPU forms them, b² first — ends the step as its sum would (§0.5 [M0-D93]), unchanged** · measured on laserax-ai-server's
    RTX 4090 (2026-11-04; tasks/M0-D154.md): in the Massive life from M0-D153's s_2000 to its ending (step 4,990), 13 steps
    print the warning at passes 0 or 1, rounds 0 — 4 at passes 0 with Σ c u² 1.5 × 10²³–2.3 × 10³¹ (step 3,328: u 4.1 × 10¹⁹
    beside the held core, the bound read inf), 6 with γ, η inf (step 4,520: Σ r²/D 3.4 × 10⁴²), step 4,048 at T⁰ 6.3 × 10⁷
    (u 3.1 × 10²⁶), and 6 with γ ≤ 2.2 × 10³⁸ and the sums in range but a term inf (step 4,443: Σ r²/D 2.05 × 10³⁸, 5 terms
    r * r past f32::MAX; step 4,739: the largest (C/Δt) ê² 1.54 × 10³⁸, its ê² 2.9 × 10⁴⁰ — inf if formed first, inferred);
    with the bound re-formed all 13 read passes 1, rounds 0 and the life is byte-identical to its ending; with the
    measures re-formed too, step 4,443 runs to 4,096 rounds, 22 steps warn and the state goes non-finite at step 4,736 (energy,
    cell (298, 195)) — the lead's answers at M0-D154, 2026-11-04: «Amend Verify 2, DONE (Recommended)», «Keep them as exits
    (Recommended)».
  - [M0-D155] §2.3.4's «MUSCL-Hancock with the monotonised-central slope limiter on primitive variables (Σ, u, v, Π, X_i)»
    · **the thermal bracket: a cell's slope along an axis whose either face would hold Π/Σ above 2 × the largest Π/Σ of its
    three cells (HOT_FACE, a constant of sr_physics::reference::hydro and hydro.wgsl) takes Σ and Π flat on that axis, its
    faces the cell's own Π/Σ; u, v and the species keep their slopes; the twin and the GPU alike** — amended in place, tagged
    [M0-D155] · measured on laserax-ai-server's RTX 4090 (2026-11-04; tasks/M0-D155.md): in the Massive life's step 3,326 (M0-D154's
    Repro) P1–P3 leave the state as it was and P4 alone gives the thin cell (298, 197) its |v| 2,135, 54.6 × its neighbours'
    largest: MC limits Σ and Π apart, so the dense cell (298, 198) (Σ 7.25, Π 612) faces it with Σ 8.38 × 10⁻⁴, the thin
    cell's own, and Π 200 — c 691 against 8–13 in every cell about — and HLL across that face gives the thin cell 100.7 of
    y-momentum flux and 6.8 × 10⁴ of energy while its mass flows out (Σ 8.4 × 10⁻⁴ → 2.3 × 10⁻⁴, E 0.33 → 338, ε_th −8 × 10⁵,
    P8's floor refilling it); the f64 twin from the same state, the GPU's P2 field and F reads the same to three digits, with or
    without gravity and the radiation force, so the refusal arm's «honest expansion» it is not (the dense gas's escape speed
    is ≈ u + 2c ≈ 30); at 2 × the bracket flattens 3 of 33,792 slopes of a 128 × 128 crop about the core (4,263 at 1 ×, 3 at
    4 ×) and leaves the thin cell at |v| 10.4; the Massive life from M0-D153's s_2000 reads 6 steps with a free cell past 10 ×
    its neighbours' largest |v| beside the held core (11.1–54.6 ×) and 13 `SR-WARN heat unconverged` lines without it, none
    and none with it (the life's largest 1.76 ×), ending neutron_star at step 4,878 (4,435.9; 4,990 before) — the lead's
    answers at M0-D155, 2026-11-04: «Thermal bracket, K 2 (Recommended)», «sod, the scheme's (Recommended)».
  - [M0-D103] §0.5 [M0-D76]'s observers' snapshot as [M0-D78] left it («the observers' snapshot is version 2») · **the
    observers' snapshot is version 3: its `watch` gains `ages`, the age clock of summary.json's `age_years` (§1.10.4, §2.12.2) —
    per object its age, its last frame's sim time and shown stage, and each stage's φ and fuel start, every f64 an exact string;
    null from a binary with no calibration embedded, which `--continue` reads as an empty clock — so a `--continue`d life
    writes the unbroken life's `age_years`; a version-2 snapshot is refused by `--continue` (exit 4) and not used as
    `calibrate`'s checkpoint; scenes/sun_13593.observers (heat_stiff's M0-D156 case) is upgraded in place, version 3 with an
    empty clock, its star's age restarting at step 13,593** · measured on laserax-ai-server's RTX 4090 (2026-11-04;
    tasks/M0-D103.md): the Sun-like preset cut at step 768 and continued writes the unbroken life's `age_years`, 3,279,122.408
    years (1,106,833 at the cut); with the snapshot's clock written null the continued life's age differs (the plant
    age-not-carried) — the lead at M0-D103, 2026-11-04: «Upgrade it in place (Recommended)».
  - [M0-D109] §2.9's energy terms and invariant ("… floor_added · tools (painted, erased, heated, cooled, preset, cleared)";
    "… − floor_added − tools is constant"), under which an edit's step moved the invariant by the W its mass brought · **a
    term `edit_potential`, the invariant less it: on a step whose P0 paints, erases, drops or clears, P2 solves φ_δ = K ∗ ΔΣ
    of P0's stored ΔΣ (a second solve before φ's, zero dispatches' work on any other step) and books ½ ΔΣ (φ_before +
    φ_after) a cell — φ_after P2's φ with the sinks', φ_before the gas's φ less φ_δ — what W = ½ Σ m φ moves by under the
    edit, sinks included; P2's φ before the edit would not do, being stale outside the box where a paint beside a star's box
    lands. The whole-step edit cases grade the invariant across the edit's step less the same step of the same scene with
    nothing queued within 2 × 10⁻² of |edit_potential|: the ledger's W is ½ m φ with φ from the step's start, so it lags a
    step's own motion by half (a hot paint's first step, 1.0 % of its ΔW, M0-D101), which no term books** · measured on
    laserax-ai-server's RTX 4090 (2026-11-05; tasks/M0-D109.md): before it the edit's step moved the invariant by its ΔW (the
    Sun drop −2.661 × 10⁵); with it 8.3 × 10⁻⁴ (paint beside a star), 5.0 × 10⁻³ (empty world), 2.4 × 10⁻³ (cold box), 5.6 ×
    10⁻⁶ (Sun drop) of edit_potential — the lead's answers at M0-D109, 2026-11-05: «Second solve in P2 (Recommended)»,
    «edit_potential (Recommended)», «Twin-differenced, 2e-2 (Recommended)».
  - [M0-D157] §1.11's Glow b "(1 − exp(−(T_K / min(S, 3000 K))⁴)) · D", a function of T alone, under which the near-empty
    envelope a star throws off drew at the star's own white · **b is multiplied by the cell's emissivity ε = 1 − exp(−τ), τ =
    10 κ₀(1 + X_H) Σ — §2.4.2's κ without the dust term (κ_dust 0, S1 disabled), across the plane, × 10 (render.rs
    `EMISSIVITY_SCALE`); the haze, the colour, the glow passes and S unchanged** · measured on laserax-ai-server's RTX 4090
    (2026-11-05; tasks/M0-D157.md; images/M0-D157/): the drawn Glow's axis/diagonal ratio at ½ of its peak, Sun-like step 300,
    0.891 → 0.980 (3,000: 0.997 → 0.996; Massive 300: 0.931 → 0.993); at ⅛ the Sun-like 300 reads 0.963, the haze's log Σ of
    P4's envelope (§1.11's Heat and Density views keep that square); × 1, 3, 30 and 100 measured too (0.971, 0.982, 0.967,
    0.956); a painted stroke at Σ 0.02 heated to ≈ 6,700 K draws its brightest channel at 109/255 (255 before) — the lead at
    M0-D157, 2026-11-05: «ε, τ ×10 (Recommended)», and on the faint square «the fix works... the faint square is not visible
    enough for it to be an issue».
  - [M0-T131] §0.5 [M0-R13]'s «N_Fe's q_ratio re-set so the collapse keeps nature's share — … the core's P4 heat over the heat N_Fe
    absorbs inside [7.5, 30] (nature's ≈ 15, ×/÷ 2), the value M0-T131 measures and writes, K8's «not tuned» lifted for this one row»
    and §2.5.1's N_Fe row «−1.14 until M0-T131 writes the value» · **the bound is withdrawn for M0: N_Fe's q_ratio stays −1.14 (K8, not
    tuned); nature's share of the collapse waits for a mechanism that deepens the collapse without N_Fe's heat** · measured by M0-T131
    on laserax-ai-server's RTX 4090 (2026-11-05; reports/nfe_cost.md): the bound is reachable on the twin crop (q −0.0092 reads 14.93;
    the window ≈ −0.0187 … −0.0045) but lies wholly in a shallow collapse (Σ_c ≈ 405 against ≈ 965 at −1.14 at core_collapse + 120; the
    deep collapse needs |q| ≥ ~0.2, ratio ≲ 0.5), and at −0.0092 life 01 (m_bh_sb 4,572.394) loses its neutron star to `cloud` (the
    control at −1.14 on the same tree holds it compact), the Repro's sink moves 2,700 → 3,000, the Massive's ending is not reached
    in 570 s — the lead at M0-T131, 2026-11-05: «Keep −1.14, BLOCKED (Recommended)», then «well do your recommendation».
  - [M0-T99a] §5.2 G-FIT's «no bound gas (½|u|² + ε_th + φ < 0) comes within 16 cells of an edge» · **no bound gas denser than
    Σ = 10⁻² (1 % of the Sun-like cloud's central Σc) comes within 16 cells of an edge; a fainter bound halo may** · the bound gas
    an explosion leaves is a continuous tail of its energy spread, thin and below escape speed, that reaches the edge whatever the
    physics.json levers (f_dep 0.02–0.1 left it at 0.5 cell from t ≈ 29) — measured by M0-T99a on laserax-ai-server's RTX 4090
    (2026-11-06; reports/lives.md § Tuning — the mass ladder): the Massive's bound halo within 16 cells peaks at Σ 7.6 × 10⁻³
    (≤ 0.46 % of the mass, T97's life to its ending on 255ec37) and 8 × 10⁻⁴ (today's tree to t 60), its bound gas at Σ ≥ 10⁻²
    ≥ 30 cells from an edge; the Sun-like's ≥ 152 cells at every Σ to t 800 — the lead at M0-T99a, 2026-11-06: «Reword G-FIT
    (Recommended)», «Density floor 10⁻² (Recommended)».
  - [M0-D159] §0.5 [M0-D37]'s «the ceiling is 64 passes or 4,096 rounds in one step, on the GPU and the twin» · **the ceiling is
    128 passes or 4,096 rounds in one step, on the GPU and the twin**; every tolerance of (3) and (4), the factor-2 update and
    [M0-D89]'s commit past the ceiling unchanged · measured by M0-D159 on laserax-ai-server's RTX 4090 (2026-11-06;
    tasks/M0-D159.md): the Massive disk (scenes/tune_fit_massive.json) printed `SR-WARN heat unconverged` at steps 930–933 (64
    passes; 820, 669, 589, 488 rounds), 17 steps after its supernova — an iron shell 18–30 cells from the core (X_Fe 1, its E
    nearly all kinetic, T⁰ at T_floor) inside hot gas, heated about a cell a pass ([M0-D37]'s front); from step 930's own P5
    start the f64 twin converges in 97 passes, 88,933 rounds (δ 2.3 × 10⁻¹²; at its 4,096-round ceiling it stopped in pass 2)
    and the GPU's V-cycle in 94 passes, 952 rounds (δ 6.7 × 10⁻⁸); at 128 the life runs to its ending with no warning
    (neutron_star at step 6,840, t 38.87, 4,310.5; 7,096, t 40.30 at 64) — the warnings came with M0-D156's shift set, which
    moved the life before step 929 (its plant on today's s_929 stalls the same steps) — the lead at M0-D159, 2026-11-06: «128
    passes (Recommended)», «Full dump, 17 MB (Recommended)».
  - [M0-D160] §1.9.3's protostar row's settled test («|v_r| ≤ 0.05 √(GM/R) and 2P/|W| ≥ 0.8 (pressure-supported, near virial)»),
    as failed_star ([M0-D134]), white_dwarf and planetary_nebula ([M0-D140]) read it · **the support counts the ordered rotation
    about c: 2(P + K_t)/|W| ≥ 0.8, K_t = Σ (p · t̂)²/2m over the object's member blocks — a block's momentum at its centroid, t̂
    square to the line from c (§1.9.2 gains K_t; none for a lone sink); one test for the four rows; the observers' snapshot
    ([M0-D76], version 3 as [M0-D103] left it) carries each object's `kinetic_t`, and one written before it restores with K_t 0**
    — |v_r|, the 0.8, the other terms, the order, [M0-D134]'s display hold and §1.9.5 unchanged · measured on laserax-ai-server's
    RTX 4090 (2026-11-07, tasks/M0-D160.md): m_up_sb's light end (the 3,351.032 life, M0-V14's calibrate item 4) leaves a cold
    iron core inside a Keplerian disk — at step 600,000 (t 13,942) 309.1 sb, d_c 0.996, X_Fe,c 0.996, |v_r| ≤ 0.03 √(GM/R),
    2P/|W| 0.350–0.357, K 0.30–0.32 |W|, K_t 0.29–0.30 |W|, 2(P + K_t)/|W| 0.932–0.951 over 30 frames — so it showed iron_core
    for 467,455 steps and calibrate exited 6; the Sun-like's false white dwarf after its flash ([M0-D140]) near rest at steps
    529–577 has K 0.004–0.006 |W| (all motion counted, step 577 read 0.807 and white_dwarf again) but K_t ≈ 10⁻⁵ |W|, 2(P +
    K_t)/|W| 0.787–0.798 as before — the lead at M0-D160, 2026-11-07: «(b) Rotation counted (Recommended)», «All four rows
    (Recommended)», «Read missing as 0 (Recommended)».
  - [M0-D161] §1.9.5's hold as [M0-D78] reads it («every remnant settles for max(10 t.u., 20 τ_dyn)», τ_dyn the object's at that
    frame) · **τ in the hold is the degenerate centre's when the object has one: τ_deg = √(r_deg³ / G M_in), r_deg the radius about c
    holding 90 % of the mass of the member blocks whose densest cell has Π_cold / Π ≥ 0.5 (floored at half a block, as R), M_in the
    object's mass — gas blocks and sinks — within r_deg, c's own block always in; with no degenerate block (and for a lone sink) τ_dyn
    as before; one τ for the engine's `ending` event, summary.json's ending and the game's readout; the observers' snapshot
    ([M0-D76], version 3) carries each object's `tau_deg`, and one written before it restores with none (τ_dyn for that frame)** — the
    10 t.u. and the 20, the rows, the settled test ([M0-D160]), the display hold and §1.9.2's R and τ_dyn unchanged · measured on
    laserax-ai-server's RTX 4090 (2026-11-08, tasks/M0-D161.md): m_up_sb's life 08 (3,492.101, M0-V14's calibrate item 4) leaves a
    cold core mostly of 4–5 cells (τ_deg 0.28–0.76; to 50 cells and τ_deg 12 while its inner disk reads degenerate) inside a Keplerian disk of R₉₀ 76–148 cells (τ_dyn 20–50, a hold of 420–990
    t.u.); the disk's |v_r| crosses 0.05 √(GM/R) every few hundred steps (to 0.19), so the white dwarf, raw on 88 % of 3,750 frames
    from step 200,000, never held — under τ_deg it ends at step 201,248 (10.3 t.u.); |v_r| about the core or a wider bound would admit
    the Sun-like's post-flash step 497 (2(P + K_t)/|W| 0.8003, refused today by |v_r| 0.094 alone) and still left no ending at 0.075 —
    the lead at M0-D161, 2026-11-08: «(a) Core's τ (Recommended)», «R₉₀ as today (Recommended)».
  - [M0-D163] §1.6.2's H_burn terms «(T_H, 4, 1) + (1.15 T_H, 18, 1)» and physics.json's T_He 78.4 ([M0-D50]'s ladder) · **the
    second term's T_k 1.6 T_H (= 89.6) and T_He 100** — the term's ν 18 and weight, every other T_k, A and ν, K6's order and every
    bound unchanged; T_ν 93 now sits below T_He ([M0-D50]'s «still between T_He and T_C» and §2.5.3's description no longer hold;
    no bound is at stake, and every life below was measured at 93) · measured on laserax-ai-server's RTX 4090 (2026-11-09,
    tasks/M0-D163.md): the cold Massive's centre went from H at T 82 to Fe at T 731 in one P6 pass at the bounce, the 1.15 term
    ~16 × the first there (e-folding 0.004 t.u. against a 0.0087 step); on warmer clouds (§2.10 [M0-D163]) the Giant still flashed
    to iron mid-main-sequence with it (t 20.5 at 0.4 |W|, 34.5 at 0.5, T_c creeping 66 → 82 while the core expanded); at 1.6 T_H
    the term stays under 0.1 of the first to T 85 and the Giant's main sequence holds; 1.6 alone broke §5.1 G-ORDER (H passed ε*
    at T 114, He at 92 — burn_order red), so T_He 100 restores it (H 114 < He 117 < C 137); the alternative 1.25 T_H with T_He
    78.4 kept G-ORDER (H 89.5 < He 92) but its Giant went main_sequence → iron_core with no he_core. Lives to first iron on the
    chosen pair: the Massive main_sequence 407 t.u. → he_core 101 → iron_core; the Giant protostar → main_sequence 192 → he_core
    24 → iron_core; the Sun-like ignited by light at t 4.27, main_sequence to t 1,835, he_core, white_dwarf ending at t 2,111 —
    the lead at M0-D163, 2026-11-09: «Crossing 1.6·T_H (Recommended)», then «A: 1.6 + T_He 100 (Recommended)».
  - [M0-D163] §2.10's «a uniform temperature set so U_th = 0.1|W| (a cold cloud that collapses — opinion)» · **U_th = min(0.5,
    0.1 · max(1, M/M₀)²) |W|, M₀ §2.1's unit mass, M the preset's own mass (calibration's `preset_mass_sb`, or M₀ before
    calibration), whatever its cells sum to** — the shape, composition and rest unchanged, the Sun-like and every lighter cloud at
    0.1 exactly · measured on the same box: with no burning the cold Massive bounces at T_c 91 and the Giant at 153 (the Sun-like
    49), past both H's runaway and the primordial helium's (with the H law's steep term off, the bounce lit the helium, X_Fe 0.265
    everywhere, and both blew apart); warmer, the Massive holds a main sequence at 0.2–0.5 and the Giant at 0.3–0.5 with the H law
    above, while the Sun-like takes only 0.1 (at 0.2–0.5 it lit late or never, showed white_dwarf after lighting, and an ending
    fired at 0.4 and 0.5) — the lead at M0-D163, 2026-11-09: «0.1·max(1,M/M₀)², cap 0.5 (Recommended)».
  - [M0-D163] §2.7's «a_r, c_sb, κ₀, k_cond 4 × 10⁻⁷, 200, 1, 0» as [M0-D94] left it (a_r 2 × 10⁻⁵, c_sb 400) · **c_sb 800 and a_r
    1 × 10⁻⁵ — a_r c_sb held at 8 × 10⁻³ [M0-D50]'s, so the light, the heat and T_eff (σ = a_r c_sb / 4) stand, and c_sb alone
    halves the radiation push f = κΣF/c_sb (§2.4.4)**; the bound c_sb > 2 × calibration's `max_gas_speed` unchanged (now 800 against
    a gas of 400) · measured on laserax-ai-server's RTX 4090 (2026-11-09, tasks/M0-D163.md § The recalibration stopped…, § c_sb): on
    the H law and cloud rule above, the long main sequences let the Massive and Giant swell on helium burning and lose most of
    their mass through the edge — at c_sb 400 the Massive 5,902 → 2,960 sb at first iron (−50 %), the Giant 13,279 → 5,787 (−56 %),
    so the calibration's thresholds moved (m_up_sb 3,510 → 6,449; item 5's first life at 1.25 m_up core-collapsed at 3,260 sb and
    ended a white dwarf, on neither side of §2.11 item 5, exit 6); c_sb × 2 (a_r ÷ 2): Massive main_sequence 306 t.u. → he_core →
    iron_core at 4,790 sb, Giant main_sequence 125 t.u. → he_core → iron_core at 9,564, the Sun-like igniting by light at t 32.4
    and holding a main sequence to t 500 (mass 3,099); × 3 loses the Giant's he_core (main_sequence → iron_core, t 104), × 4 loses
    it too (t 90), × 16 flashes it again (iron at t 7) — the lead at M0-D163, 2026-11-09: «Curb the mass loss first
    (Recommended)», then «Adopt c_sb 800 (Recommended)».
  - [M0-D165] §2.5.2's sub-cycling, whose heating had no bound but the sub-step limits · **plus the burn clock: where a cell's
    specific nuclear heating q̇ = Σ_r q_r ω_r passes q_max = ε_th c_s / K_burn (c_s = √(2ε_th), the sheet's thermal sound speed,
    cold pressure left out; the cell one wide), each sub-step runs on a clock q̇/q_max times slower than the pass's — its reactions
    and heat those of its burn time h, its share of Δt h q̇/q_max, its neutrino loss that real time's; K_burn = physics.json's
    `burn_k`, 10, bound ≥ 0 (0 turns it off); T pinned is exempt** — the records, every q, the sub-step limits and the energy
    booking unchanged; a cell under q_max (every measured main sequence, the Sun-like's included) passes bit for bit as before.
    The form is Kushnir et al.'s burning limiter (2013, ApJL 778 L37 — from memory, UNVERIFIED: the energy release held to the
    hydro's sound-crossing time, so burning cannot outrun the flow), taken per cell. Measured on laserax-ai-server's RTX 4090 (2026-11-10, tasks/M0-D165.md):
    the Giant's centre at T 107 with X_H,c 0.72 (Σ_c 2.4, d_c 0.15) heated isochorically to T 128.5 in 16 steps and then went
    H → Fe inside one P6 pass (2 × 10⁻⁵ t.u. of a 0.009 step; 273 attempts, none unfinished), the Massive's at T 115 with X_H,c
    0.17 likewise, He-led; the burn's e-fold (0.076 and 0.033 t.u.) under the core's sound crossing (0.22) — at cfl 0.4, 0.1 and
    0.04 iron came at t 10.616, 10.603, 10.597, so the step was not the cause. No physics.json value within its bound removed the
    flash (the ladder raised, H's steep term moved up through T_H with A_H, a_r ÷ 4); cutting H's steep ν to 8 and He's to 20 with
    the ladder raised moved the Giant's to t 41 and left it (a pulsation peak from X_H,c 0.6); the clock at K_burn 10 and 40 left
    no iron flash in either life to the 570 s cap (the Giant to t 275, the Massive to t 317) and the Sun-like's ignition (by light,
    t 8.85) and main sequence (from 9.24) as before. What it does not give, measured and carried by their own D blocks: the
    long-lived heavy stars swell past the world's half-height and lose 50–90 % of their mass through the edge, and the C/O centre
    left goes cold and degenerate before carbon lights — the lead at M0-D165, 2026-11-10: «Burn limiter (Recommended)», «Rescope +
    file 2 Ds (Recommended)».
  - [M0-D168] §1.9.3's white_dwarf row as [M0-D140] and [M0-D160] read it (the settled test, |v_r| ≤ 0.05 √(GM/R) and
    2(P + K_t)/|W| ≥ 0.8) · **the white dwarf is settled by that test, or at rest on a wholly degenerate centre: |v_r| ≤ 0.05 √(GM/R)
    and d_c ≥ 0.9** — the row's other terms, the order, planetary_nebula, failed_star and protostar (settled test alone), the display
    hold and §1.9.5 unchanged · measured on laserax-ai-server's RTX 4090 (2026-11-10, tasks/M0-D168.md): m_up_sb's 3,351.032 life on
    the burn clock ([M0-D165]) leaves a 2,489 sb C/O remnant of 7 × 7 cells (R₉₀ 2, d_c 1.000, |v_r| 0.043 √(GM/R), L_nuc 3 × 10⁻⁵ L)
    whose 2(P + K_t)/|W| reads 0.779 — every R₉₀ 2 remnant reads 0.70–0.79 on the grid, M0-D163's extended white dwarfs (R₉₀ 7–20)
    0.83–0.88 — so it showed main_sequence on a hydrogen trace (L_H 3.85, the largest group) from t 1,484 to the 600,000-step cap's
    t 3,464 and calibrate's item 4 could not end; the rows replayed over 5,901 stored frames of 173 lives relabel only R₉₀ 2 remnants
    at d_c 1.000, and M0-D140's false white dwarf (the Sun-like re-expanding after its flash) has d_c 0.59–0.61 — the lead at M0-D168,
    2026-11-10: «Degenerate at rest (Recommended)». Its light (L 1.79 × 10⁵, the floor's — P4 takes the centre under T_floor, P8
    puts it back, the hot rim radiates it; §2.7's hold, which would stop it, refused by a trace of iron) is not this entry's: «File a
    D near D167 (Recommended)».
  - [M0-D169] §1.9.3's si/o/ne/c_burn rows («that group is the largest L_g and ≥ 0.1 L_nuc, its fuel at c ≥ 10⁻³») and iron_core
    row («X_Fe,c ≥ 0.5 and L_nuc < 0.1 L»), [M0-D50]'s «T_Ne 153.4, T_O 168, T_Si 235.2» and §5.2 G-STAGES' massive row («he_core,
    c_burn, ne_burn and o_burn in either order, si_burn») · **the burning rows read what c itself burns: q̇_c,g, each group's
    specific power at c, Σ_r q_r ω_r(Σ_c, X_c, T_c, Y_e,c) over its enabled records by §1.6.1's law, 0 while T_c is under the
    group's ladder temperature (§1.9.2; the burn clock slows a cell's reactions alike, so their ratio holds) — si/o/ne/c_burn when
    that group is the largest q̇_c,g and > 0, its fuel at c ≥ 10⁻³; iron_core when X_Fe,c ≥ 0.5 and no fuel still burns at c (no
    group with q̇_c,g > 0 and one of its fuels at c ≥ 10⁻³: O_burn and Mg_burn book into O, Si_burn and S_burn into Si);
    physics.json's T_Ne 118, T_O 122, T_Si 135 (K6's order and §1.6.3's T_Si/T_H ≤ 10 hold — 2.4; G-ORDER's cell crosses H 114 ·
    He 117 · C 137 · Ne 144.5 · O 151 · Si 162); G-STAGES' massive row with c_burn and ne_burn parenthesised** — main_sequence,
    he_core, he_shell and h_shell (the star's L_g), the table's order, the display hold and every other row unchanged; the physics
    hash moves and the one recalibration waits on the endings (the lead at M0-R15), so the presets refuse until M0-D167's ·
    measured on laserax-ai-server's RTX 4090 (2026-11-10, reports/heavy_end.md § 1.2, § 2.3; tasks/M0-D169.md): the Massive's
    centre burns He → O → Si/S (L_O to 5.5 × 10⁴) and, with this ladder, on to X_Fe,c 0.999 from t 250, all of it shown he_core /
    main_sequence / he_shell because the hydrogen shell (L_H 0.6–1.8 × 10⁵) is always the star's largest L_g; carbon has no phase
    of its own (C_alpha turns it to oxygen as it forms, X_C,c ≤ 0.13) — the lead at M0-R15, 2026-11-10: «Ladder down + core labels
    (Recommended)». The ruled block's «largest power inside 2 R_core» reads the shell too (R_core is the largest group's own 90 %
    radius, so ≥ 0.9 L_H lies inside it) — the lead at M0-D169: «Centre block (Recommended)»; but c's own 4 × 4 block burns the H
    and He shells as well (L_H 1–2.4 × 10⁴, L_He 7–12 × 10³ against its O ≤ 7.3 × 10³ and Si ≤ 4.6 × 10³ on the same
    continuation), so it still showed he_core / main_sequence / he_shell to X_Fe,c 0.97 — the lead at M0-D169, 2026-11-10: «Centre
    cell's rates (Recommended)». On it the continuation of `massive_rows/dumps/s_14000.bin` (bounce, the shipped physics.json)
    shows he_core → o_burn (t 205.7) → si_burn (233.9) → he_shell (251.9, a hydrogen trace at c) → iron_core (258.6, X_Fe,c 0.999).
  - [M0-D166] §2.7's «a_r, c_sb … 1 × 10⁻⁵, 800» as [M0-D163] set them and §2.5.1's K_burn 10 ([M0-D165]) · **a_r 6.25 × 10⁻⁷,
    c_sb 12,800 (a_r c_sb held at 8 × 10⁻³, so the transport's conductivity and T_eff's σ = a_r c_sb / 4 stand, and the push
    f = κΣF/c_sb per unit flux ÷ 16) and K_burn 40** — every law, bound and the c_sb > 2 max_gas_speed test unchanged; r_acc =
    max(2, 2GM/c_sb²) is 2 cells for any sink under ~8 × 10⁴ sb; the physics hash moves, the one recalibration rides M0-D167's
    (the lead at M0-R15) · measured on laserax-ai-server's RTX 4090 (2026-11-10, tasks/M0-D166.md): the Massive's main-sequence
    loss is a steady ~7 sb/t.u. outflow of a halo held near the radiation's own temperature (∝ r^−¼), the same with the push ÷ 16
    or the halo cooled by √2 (κ₀ 4, c_sb 3,200); after its main sequence the envelope swells to R₉₀ 0.8–1.0 of the half-height and
    loses ~45 sb/t.u. in every variant, a 600 × 640 world included, so only a shorter late life keeps the mass — the push ÷ 16 holds
    ~9 % less of the inner envelope, the star sits more compact and 2–3 × brighter; the Giant's «helium event» is 1.1 × 10⁷ of burning
    (0.8 |W|) inside ~1 t.u. at τ_KH/τ_dyn 0.2, the clock at K_burn 10 letting a cell's heat e-fold every K_burn/c_s ≈ 0.4 t.u., under
    the burning region's expansion time, and K_burn 20–40 turns it into pulses the star survives; on both together, from M0-D163's
    dumps (600 × 400, leave): the Massive reaches X_Fe,c 0.61 at t 194.4 with 7,168 sb (3,252 on the shipped values), the Giant
    keeps 41,836 through its he_core and becomes a black hole at t 56.4 with 27,444 (18,098 at t 80 before), and the Sun-like disk's
    collapse and main sequence to t 60 match the shipped values' (τ_KH 160 against 173); the light × 2 or × 4 alone (c_sb 1,600,
    3,200) also kept the Massive but left the Sun-like a failed star — the lead at M0-D166, 2026-11-10: «Push ÷16 + burn_k 40
    (Recommended)». The Sun-like's planetary nebula, pushed by its light (G-STAGES' plant `no-push`), is not measured here (its whole
    life is over 10 minutes; M0-D167's recalibration lives it).
  - [M0-D170] §2.7 [M0-D71f]'s hold test («it holds no iron, X_Fe = 0») and release («X_Fe > 0 [M0-D71f] with X_n < 0.5»), as
    [M0-R13] and [M0-T130] kept them · **iron under a trace is none: a cell is held when X_Fe < 10⁻³ (the stage rows' SPENT trace;
    the twin's and floors.wgsl's `IRON_TRACE`, a code constant beside `NEUTRON_RICH`), or X_n ≥ 0.5 under m_tov_sb, and released once
    X_Fe ≥ 10⁻³ with X_n < 0.5** — [M0-D71f]'s reason kept (a cell of real iron is never held below N_Fe's gate), σ_hold, η_hold,
    r_hold, the neutron gate, the walls and the booking unchanged; physics.json and the assets' physics hash unchanged, the physics
    itself changed (the one recalibration rides M0-D167's) · measured on laserax-ai-server's RTX 4090 (2026-11-12, tasks/M0-D170.md):
    the iron Si burning makes mixes through the grid (X_Fe 2.35 × 10⁻⁹ in every cell of m_up_sb's 3,351 sb life), so at X_Fe = 0 the
    hold engaged on no remnant and P4 took the degenerate centre under T_floor every step, P8 put it back and the hot rim radiated it
    (floor 1,141 per step = the light, L 1.79 × 10⁵); with the trace the remnant's inner 21 cells are held and the floor falls to 3.2
    per step (the rest is its thin outflowing rim at the floor, M0-D172), the held core then burning its hydrogen trace (L_nuc/L
    0.07–0.22); the Massive from M0-D163's s_14000, pumped cold at X_Fe = 0 (floor 1–8 × its light, shown main_sequence to t 420, no
    ending in 570 s), holds three cells of X_Fe 4.9 × 10⁻⁴ for ~250 steps at t 299, the pump stops (floor 0) and it ends neutron_star
    at t 372.0 with 5,235 sb; the Giant from s_1200 ends black_hole at t 78.0 bit for bit as before; X_Fe < 0.5 read bit for bit the
    trace's on all three — the lead at M0-D170, 2026-11-12: «Trace: X_Fe < 1e-3 (Recommended)».
  - [M0-D172] §2.3.4 [M0-TG2]'s held wall, reflecting alone (HLL against the free face's mirror, no work across it) · **the wall
    is sticky: after P4's update a free gas cell's (Σ ≥ Σ_vac) momentum into a held face-neighbour is set to 0, E as it is (its
    kinetic energy becomes heat), and booked `held`** (the twin's `Hydro::step_held`, hydro.wgsl's `hydro_commit` into `booking.held`'s
    `held.spared` slots) — the wall's flux, the walls' no-work rule, the hold and its booking otherwise unchanged; physics.json and
    the assets' physics hash unchanged, the physics changed (the one recalibration rides M0-D167's) · measured on
    laserax-ai-server's RTX 4090 and the CPU twin (2026-11-12, tasks/M0-D172.md): round m_up_sb's held C/O remnant (21 cells) the
    24 free cells stood falling into the wall at |u| 4.4–6.2 with no mass flux, the wall's HLL flux holding an unresolved rim up;
    gravity's face work (no work at a face no mass crosses, §1.4.2) debited each step's kick from the rim's heat and, shared by
    mass, took the five thinnest cells (Σ 0.5) under T_floor — P8's floor 1.26 per step, 13.5 % of the light, over the last 1,000
    of 2,000 steps; sticky, the floor reads −7 × 10⁻⁸ per step against 7.46 radiated, 29 cells held (the edge comes to rest and
    cools into the hold), and the Massive from s_14000 runs bit for bit until a cell is held and ends neutron_star at t 369.4
    (5,306 sb; 372.0 and 5,235 before); P8's floor paid from a cell's motion first also stopped the rim's floor but braked the
    Massive's collapse into a black hole at t 235.1 — the lead at M0-D172, 2026-11-12: «Sticky held wall (Recommended)».
  - [M0-D174] §0.5 [M0-D151]'s grade of G-REST's M 900 SCF disk, «its `held` over 1,000 steps graded at or under the momentum
    invariant's drift without `held`» · **the momentum invariant with `held` (grid + sinks + escaped + held) graded: its drift
    over 1,000 steps at most 10⁻³ of Σm|u| (read from the final dump); `held` and the drift without it stay printed** · measured
    on laserax-ai-server's RTX 4090 (2026-11-12, tasks/M0-D174.md): under [M0-D172]'s sticky wall the rim comes to rest on the
    held core (Σm|u| 63.4 → 31.2) and `held`, mostly the core's spared wall flux and pull from that gas (the sticky wall's own
    stops ≈ (−0.008, −0.070) of (−0.256, −0.244)), swings in sign every ~50 steps on either wall, so «held at or under the drift
    without held» compared |held| with |held + the residual| — red at 1,000 steps sticky (1.13 × 10⁻² over 1.08 × 10⁻²), green
    elastic by the same chance; the invariant with `held` drifts 6.3 × 10⁻⁴ sticky (1.7 × 10⁻⁵ elastic), and a held core
    reading P2's whole g (plant `held-core-gpu-whole-g`) 2.6 × 10⁻³, the sticky wall booking nothing (plant
    `held-wall-gpu-unbooked`) 1.6 × 10⁻³ (its own guard the gravity-off wall case, 1.7 × 10⁻² against 2.5 × 10⁻⁴) — the lead at
    M0-D174, 2026-11-12: «Band 1e-3 (Recommended)».
  - [M0-D167] §2.5.1's K_burn 40 ([M0-D166]) · **K_burn 15** — the clock's law, its bound and every other value unchanged; the
    physics hash moves, the one recalibration rides it · measured on laserax-ai-server's RTX 4090 (2026-11-12, tasks/M0-D167.md): at
    40 the clock slows the Massive's hydrogen shell 10²–10⁶× (a capped cell's heat shared by the raw rates, the steep He/O/Si records
    taking it), so the envelope's hydrogen falls into the core unburnt (50–130 t.u. to burn it against 0.6–15 t.u. to fall in), sits at
    c through O and Si burning (X_H,c 0.1–0.2, iron_core never shown), and the unpowered envelope follows it in: N_Fe collapses the
    whole star inside r ≤ 4, the bounce unbinds 1.7–4.8 % (no supernova), and the cold remnant waits ~150 t.u. on P8's floor for the
    hold; at 15–20 the Massive (from M0-D163's t 138.7 dump and as a preset-equal disk from t 0) shows o_burn, si_burn, iron_core,
    core_collapse, supernova and ends neutron_star (4,272–5,209 sb), at 30 it fails as at 40; the Giant ends black_hole from 10 to 40,
    keeping its mass through the helium event from 15 up (36,795 at t 30 against 30,952 at 10); hydrogen on a faster clock of its own
    (K_H 1, 3, 0) runs away — the clock is needed on hydrogen too — the lead at M0-D167, 2026-11-12: «burn_k 15 (Recommended)».
  - [M0-D175] §5.2 G-END's Sun-like «white dwarf», read as nature's Sun's (a C/O white dwarf after a planetary nebula) · **the
    Sun-like's ending white_dwarf, its centre's composition not graded (an iron-rich centre counts); G-STAGES' sun row's he_shell
    and planetary_nebula are M0-T103's to grade, measured out of reach here** — the physics unchanged ([M0-D167]'s hash) · measured
    on laserax-ai-server's RTX 4090 (2026-11-12, tasks/M0-D175.md): from M0-V14's s_140000 the Sun-like (0.95 M_ch, never a giant,
    R₉₀ 14–16 to he_core) contracts whole onto a ~2-cell cold radius, its centre heating with no peak (T_c 86 → 224, d_c ≤ 0.73)
    through O → Si → Fe, and ends white_dwarf at t 2,026.4 (2,622 sb, X_Fe,c 0.64, no planetary nebula); the pre-[M0-D169] ladder,
    R15's 125/130/150, a midway 135/145/175 and the pre-[M0-D166] light climb the same (white_dwarf at X_Fe,c 0.35–0.43, or no
    ending in 570 s), and M0-V14's own old-physics life ended an iron white dwarf too — the lead at M0-D175, 2026-11-13: «Keep
    shipped, amend (Recommended)».
  - [M0-D175] M0-D165's Verify 1 Fail arm, carried in M0-D167's Carried flags: «a centre from X_H,c > 0.1 to X_Fe,c > 0.5 within
    1 t.u.» · **the flash it targets: within 1 t.u. the centre's X_H,c falls by more than 0.1 and its X_Fe,c rises past 0.5** — no
    physics change · measured on laserax-ai-server's RTX 4090 (2026-11-13, the recalibrated file 8096991d…, tasks/M0-D175.md §
    Session 3): the Giant preset to core_collapse (observers every 50 steps) trips the letter in 62 pairs (t 57.30, X_H,c 0.197 →
    t 58.25, X_Fe,c 0.562) on a centre that keeps X_H,c 0.19–0.27 from t 50 (largest fall 0.031 per t.u.) while C/O → Si/S → Fe burns
    over ~8 t.u. (largest X_Fe,c rise 0.36 per t.u.) — not M0-D165's H → Fe in one pass; the Massive 0 pairs — the lead at M0-D175,
    2026-11-13: «Amend to the flash (Recommended)».
  - [M0-T132] §4.2 Centre's legend (M0-T128: a bar read, never touched) · **in the Glow view a click on the legend's bar, or a
    drag along it with the primary button, sets the Glow setting S to the temperature under the cursor — the bar's own
    logarithmic scale over 10 K – 10 billion K, clamped to its ends — exactly as the slider does: the slider, its typed value,
    the mark and the world follow; the pointer over the Glow bar is a pointing hand; Heat, Density and Element take no click** ·
    additive: nothing in §1.11 or the render moves; two defaults the lead may overturn (a drag works as well as a click; Heat's
    and Density's bars take none, the lead named the glow scale only) — the lead at M0-D175's session, 2026-11-13: «Id like for
    the glow scale to be able to be changed in the main window by clicking on the color legend at the bottom, instead of always
    having to use the slider».
  - [M0-T103] §5.2 G-STAGES' rows (the sun's cloud, protostar, h_shell and planetary_nebula; the massive's and the giant's cloud) ·
    **the sun's row reads (cloud), (collapsing), (protostar), main_sequence, (h_shell), he_core, he_shell, (planetary_nebula),
    white_dwarf; the massive's and the giant's cloud is parenthesised, every other stage of their rows as written** — the
    physics unchanged · measured on laserax-ai-server's RTX 4090 (2026-11-13, the recalibrated file 8096991d…, the calibration's
    own lives `preset_sun-01`, `preset_massive-02`, `preset_giant-03`, 16-step frames, the displayed stages in summary.json): the
    Sun-like shows collapsing, main_sequence (t 9.3), he_core, o_burn, si_burn, he_shell, iron_core, white_dwarf (t 1,962.4) — never
    cloud, protostar, h_shell or planetary_nebula (its first displayed stage is collapsing, from step 65; it contracts whole with
    no nebula, [M0-D175]); the
    Massive and the Giant start at protostar from the drop (§1.9.3's cloud row, [M0-D163]) and show every other stage of their rows,
    down to neutron_star and black_hole — the lead at M0-T103, 2026-11-13: «Amend the rows (Recommended)». The stages the sun does
    not reach are reported by the scope, never graded. Plant `no-push` (the radiation force zeroed) is replaced by `stage-hold-one`
    (§1.9.3's display hold 3 → 1) and `stage-hold-long` (3 → 40): measured on the RTX 4090, `no-push` leaves the Giant's and the
    Massive's displayed stages as they are and the stage it removed, the sun's planetary_nebula, is parenthesised; the two hold
    plants turn the Giant red. The Massive's «Supergiant» h_shell and he_core are read at their first display (M ≥ m_up_sb there,
    9,071 against 6,515): its two later he_core flickers (t 164.6 and 166.5) show at 5,497 and 5,342, under it — printed, not graded.
  - [M0-T104] §2.12.2's summary.json keys (`events`, `objects`, `until`, `timing`) with §5.2 G-END's «summary.json records whether S1 or S2 was
    enabled», which no key carried · **summary.json gains `standins`: `{"s1": bool, "s2": bool}`, the stand-in laws (§1.6.4) the run's
    physics was built with — both false in every shipped run (`Physics::shipped`, `Standins::SHIPPED`); the CPU twin's summary writes it
    too** — the physics unchanged · G-END's cases read it beside `objects[].predicted_ending` and `ending` (§5.2) · measured on
    laserax-ai-server's RTX 4090 (2026-11-15, tasks/M0-T104.md): every life of the `endings` scope writes {s1: false, s2: false} — the
    lead's «do task T104», 2026-11-15, the block's own Deliver (`crates/sr-engine/src/headless.rs`: summary.json recording whether S1 or S2 was enabled).
  - [M0-D180] §5.2 G-TOUCH's paint row, «it then ends as a neutron star or black hole, as its new prediction says», run in the
    default world (edge `leave`) · **the paint case runs with edges that bounce (`--edge bounce`; summary.json's `world.edge`
    graded), its edits file unchanged, and is graded on a `supernova` event of the ending's object, then a neutron_star or
    black_hole ending; the erase row unchanged** — the physics unchanged · measured on linux-pc's RTX 5090 (2026-11-15,
    tasks/M0-D180.md): the painted Sun-like (8,219 sb — 3,093 sb half-burnt under 5,125 sb of pure hydrogen) outgrows the 600 ×
    400 world: under `leave` its envelope reaches R 200–212 and 5,100–5,500 sb flow out, ending a white dwarf (three seeds, and a
    paint paced one frame per 64 steps: white dwarf 3,020 sb) where G-END's 8,144 sb cloud keeps R ≈ 56; the paint landing in ≤ 7
    steps (τ_dyn 1.03) also drops the virial share 0.98 → 0.51, the core overshoots to T_c ≈ 210 and the burn unbinds ≈ 1,840 sb
    (reactions off: none). Under `bounce` every gram stays and both paces go supernova (step ≈ 109,200) then black hole — the
    ejecta fall back in the closed box — the lead at M0-D180, 2026-11-15: «Bounce + SN, NS or BH (Recommended)».
  - [M0-D183] §1.4.2's «P4 adds the momentum source Σg and the energy source Σu·g, time-centred on the predictor's half-step
    velocity» (with §0.5 [M0-D64]/[M0-D68]'s face work across P2's φ and [M0-D149]'s held Σg_pull) · **the momentum source is
    Σ_src,mid·g_mid, the face work runs across φ_mid and a held cell's spared Σg·Δt is Σ_src,mid·g_pull,mid: Σ_src,mid is Σ_src at
    the predictor's half step (its Σ where ≥ Σ_vac, else 0; a held cell's own Σ), φ_mid = K ∗ Σ_src,mid plus the sinks' §1.4.3 as
    P2 added them, g_pull,mid the same with the held cells emptied — solved in P4 after the predictor; P2's g still drives the
    predictor's half kick and P9's Δt** — amended in place, each passage tagged [M0-D183]; GPU (`hydro_mid`, `Gravity::mid`'s
    chains, the field's planes 5–10) and twin (`Hydro::step_held`) alike; physics.json unchanged, the physics changed · measured
    on linux-pc's RTX 5090 (2026-11-15, tasks/M0-D183.md): the extra chain costs ≈ P2's 0.134 ms a step (4 % of a 3.3 ms step,
    1.4 % of 9.5 ms); the Massive life in a leave world with §2.4.4's radiation force off drifts 6.0 × 10⁻⁶ of the running peak
    Σm|u| (M0-D181's E3 floor 8.5 × 10⁻⁶; the shipped kick 1.04 with the force on) and ends supernova → neutron_star at t 182.2;
    G-JEANS J ×1.0000 (the Σⁿ kick ×89.3, M0-D181); G-REF's disk E 1.19 × 10⁻³ over its 10⁻³ band — a thin wind cell at step 146
    lands 4.3 × 10⁻¹² above Σ_vac in the twin's f64 and under it in the GPU's f32, sets Δt, and the clocks part (→ M0-D185) — the
    lead at M0-D183, 2026-11-15: «Half-step φ (Recommended)», «φ_mid too (Recommended)», «File a D, close DONE (Recommended)».
  - [M0-D185] §5.1 G-REF's «200 steps: relative L1 difference ≤ 10⁻³ in Σ and E, ≤ 10⁻⁴ absolute in each X», read at equal step
    count · **the GPU runs 200 steps to t_GPU and the twin steps on its own Δt to t_GPU, its last step capped to land there
    (`Twin::cap_dt_next`); the states are read there on the same bands (X on [M0-V5]'s cell set); and the clocks on their own
    line: each run's sim time after 200 uncapped steps, |t_GPU / t_twin − 1| ≤ 5 × 10⁻⁴** — amended in place, tagged [M0-D185];
    scenes, steps, bands and plant unchanged · at equal steps a thin cell that lands above Σ_vac in f64 and under it in f32
    sets a different Δt and the comparison reads the clocks' offset as state: measured on linux-pc's RTX 5090, 2026-11-15, the
    disk's wind at step 146 (M0-D183) parts the clocks by 6.6 × 10⁻⁵ and reads E 1.19 × 10⁻³; at equal time the disk reads
    Σ 8.1 × 10⁻⁵, E 1.4 × 10⁻⁴, Sod 2.0 × 10⁻⁷, burn 1.1 × 10⁻⁵ · the plant `cfl-gpu` red in all three: the clock on Sod
    (−2.45 %) and burn (−1.84 %), the disk by Σ 3.2 × 10⁻³ at equal time (its clock −0.047 %, inside the band: the disk's Δt
    is mostly gravity's) — the lead at M0-D185, 2026-11-15: «Equal sim time (Recommended)», «5e-4 relative (Recommended)».
  - [M0-D184] §2.4.4's push «the cell gains s·Δt·f» as each cell's alone · **each cell gains d_i − |d_i|·N/S, d_i = s_i Δt f_i,
    N = Σ d_i and S = Σ |d_i| over the grid, E unchanged, before the sticky wall: the force moves no momentum of the grid, the
    light's recoil not kept** — amended in place, tagged [M0-D184]; f, the cap and physics.json unchanged; GPU (`hydro_update`
    writes s·d over its cell's consumed F, `hydro_push_sum` sums N and S in compensated f32 in one workgroup, `hydro_commit`
    takes |d|·N/S back) and twin (`Hydro::step_held`, the sticky wall moved after it) alike · the cell-centred κΣF/c_sb does
    not telescope where κΣ jumps, and [M0-D58]'s cap, cell by cell, trims one side of pushes that should cancel: measured on
    linux-pc's RTX 5090, 2026-11-16 (tasks/M0-D184.md), the Massive at steps 19,000–20,000 with M0-D183's kick — gross ±48 a
    step each way, the uncapped net 0.04 a step (Δt·Σ κΣF/c_sb from the dumps' F, the cap-off probe the same to 3 digits;
    the light's own recoil a quarter of it), capped +3.6 a step, 10 × E_rad/c_sb over 10 steps; with the change the invariant
    moves ≤ 4.3 × 10⁻³ per 50 steps, as with the force off (≤ 4.2 × 10⁻³), and conservation's supernova momentum case reads
    5.0 × 10⁻⁶ of the running peak (1.04 shipped; M0-D183's force-off floor 6.0 × 10⁻⁶; G-CONS's 10⁻⁶ is the floor's, filed
    apart); P4 0.38 → 0.57 ms a step at step 19,000 (a 9.35 ms step) — the lead at M0-D184, 2026-11-16: «Net push removed
    (Recommended)», «Split into a D (Recommended)».
  - [M0-D186] §5.1 G-CONS's «momentum (grid + sinks + escaped + held [M0-TG2]) to 10⁻⁶ of Σm|u|» · **to 10⁻⁵ of the running
    peak Σm|u|** (the largest the life has had so far, as `conservation` reads it; mass stays 10⁻⁶ relative) · f32's floor with
    every route booked is ~5 × 10⁻⁶: measured on linux-pc's RTX 5090, 2026-11-16 (tasks/M0-D186.md), the Massive's supernova
    life (leave, 23,772 steps) drifts 4.4 × 10⁻⁶ of the peak 2.54 × 10⁴ (the test's in-process life 5.0 × 10⁻⁶) — gravity's
    kick Σ Δt·Σ_src,mid·g_mid 4.9 × 10⁻⁶ by step 14,500, linear and one-signed: P2's f32 FFT (its f32 twiddles) is not exactly
    circulant, so the self-force keeps a net ~10⁻⁸ of its gross a step (10⁻¹⁷ in f64); a take-back of that net is under one
    ulp of a cell's g and drifted 3.3 × 10⁻³; beside it a remainder up to 4.8 × 10⁻⁶ in the outflow (steps 15,000–20,000),
    not localised at f32; the vacuum reset 3.7 × 10⁻⁸, the face work, the push's residual, P4's flux against `escaped` each
    ≤ 2.5 × 10⁻⁷ before step 18,000 — the lead at M0-D186, 2026-11-16: «Bound 1e-5 (Recommended)».
  - [M0-D189] §1.9.3's white_dwarf row «X_n,c < 0.5» (the densest cell's X_n) · **X̄_n < 0.5: the free neutrons' mass fraction
    over the object's member blocks' gas, Σ_b (Σ·X_n)_b / Σ_b m_b (the tracker's `x_n_mean`)** — amended in place, tagged
    [M0-D189]; the neutron_star row (Y_e,c, d_c, a passed core collapse) and every other row's X_c unchanged · one held cell at c
    (§2.3.4 [M0-TG2]) can collapse alone, neutronise and freeze, and its X_n alone kept a cold, settled, sub-m_ch remnant from
    every ending row: measured on linux-pc's RTX 5090, 2026-11-17 (tasks/M0-D189.md), the Sun-like bounce life on HEAD from step
    167,500 — c one held cell at σ 644.18, X_n 0.535, its neighbours σ ≤ 29 at X_n 0.11, the remnant 2,940.8 sb, d_c 1.000,
    |v_r| 0.011 √(GM/R), L_nuc 5 × 10⁻⁴ L, X̄_n 0.190 — main_sequence to the 400,000 cap (M0-D186's run); the centre 4 × 4 block's
    mean 0.469 → 0.477 (170,000 → 175,000) and r ≤ 8 cells' 0.283 → 0.373 climbing toward the cell's 0.535; with the change the
    same state ends white_dwarf at step 169,708 (M 2,936.8). M0-D184's take-back is not the cause: from one state either binary
    ends a white dwarf, from HEAD's step-155,000 state only HEAD's does not · the erased Massive's remnant (touch) is neutron-rich
    throughout (X̄_n 0.476 at step 44,000, 0.3 % under m_ch) and is filed apart (M0-D190) — the lead at M0-D189, 2026-11-17: «Core's
    mean X_n (Recommended)», then on the measured block mean «Whole object (Recommended)», «File a D for it (Recommended)».
  - [M0-D190] §1.9.3's core_collapse row («N_Fe is converting matter (L_N < 0)», with [M0-D92]'s M > m_ch_sb) · **it also matches,
    once — while the object has passed no core collapse — an object whose X̄_n (§0.5 [M0-D189]) is ≥ 0.5, whatever its mass against
    m_ch_sb: neutron matter is a collapsed core, and the neutron_star row (Y_e,c ≤ 0.35, d_c ≥ 0.5, no sink, a passed collapse) then
    names it** — amended in place, tagged [M0-D190]; the mass arm, the order, the events' rule, the supernova window and every
    other row unchanged · the erased Massive (touch, `--edge leave`) builds an iron core of 3,239 sb (step 32,000, X_Fe,c 1.000) —
    over its own matter's ceiling, m_ch_sb × ((Ȳ_e/0.5)^{3/2} + √(m_tov_sb/m_ch_sb) X̄_n^{3/2})² (the cold pressure's
    ultra-relativistic limit, K₂ₑ (Y_eΣ)^{3/2} + K₂ₙ (X_nΣ)^{3/2}; 2,571 sb for iron; my arithmetic, matching m_tov_sb/m_ch_sb
    = 1.509 = (K₂ₙ/(K₂ₑ 0.5^{3/2}))²) — which falls to two cells (R 2.0 from step 36,000) and neutronises: from step 44,000 a
    3,174–3,204 sb remnant at Ȳ_e 0.233 and X̄_n 0.48–0.50 (its own ceiling ≈ 1,817 sb), held by the grid at 2(P + K_t)/|W|
    0.42–0.50, 0.3–1.6 % under m_ch_sb so the mass arm never fires; white_dwarf held only on [M0-D168]'s d_c ≥ 0.9, which the
    held centre cell lost within ~3,000 steps each time (1.0 → 0.83), then X̄_n 0.5018 from step 64,000; he_shell to the
    600,000 cap (M0-D185's and M0-D186's touch runs) — measured on linux-pc's RTX 5090, 2026-11-17 (tasks/M0-D190.md). The
    own-matter ceiling as the bound (the block's first reading) was not ruled: on M0-D189's HEAD trajectory the Sun-like's own
    ceiling falls to 2,126 sb under its 2,944 sb while its centre neutronises — the lead at M0-D190, 2026-11-17: «Neutron-rich =
    collapsed (Recommended)», «File a D for the case (Recommended)».
  - [M0-D191] §5.2 G-TOUCH's erase row, «the Massive preset at X_H,c = 0.5 erased from outside in down to m_up_sb ÷ 1.25 — it then
    ends as a white dwarf» · **erased down to m_up_sb ÷ 2 (≈ 3,258 sb: four rings of sixteen radius-40 disks, 100, 80, 62 and 54
    cells from the centre, the outer first), the trigger, the band (6 %), the sure white-dwarf prediction and the white_dwarf
    ending graded unchanged** — amended in place, tagged [M0-D191]; the paint row unchanged · measured on linux-pc's RTX 5090
    (2026-11-17, tasks/M0-D191.md): erased to m_up_sb ÷ 1.25 the star keeps a ~3,200 sb iron remnant, just over m_ch_sb, that
    goes neutron-rich and ends a neutron star (§0.5 [M0-D190]); erased earlier (X_H,c < 0.70) to the same target it ends
    white_dwarf only through a disruption that leaves one held neutron-rich cell in a 968 sb halo at X̄_n 0.476; erased to
    m_up_sb ÷ 2 the edit lands at step 6,384 (9,270.0 → 3,186.0 sb, −2.2 %) and the life ends white_dwarf at step 99,976
    (2,585.8 sb, X̄_n 0.035, no collapse) — the lead at M0-D191, 2026-11-17: «Erase deeper (Recommended)».
  - [M0-D182] §2.8's leave edge «whatever crosses — mass, momentum, energy, each species — is booked `escaped`» and §2.9's
    energy `escaped` (the gas energy E the boundary flux carries) · **the energy booked `escaped` is the gas energy that crosses
    plus the potential energy its mass takes with it, Δt·f_Σ·φ_mid at the edge cell (the same φ_mid §0.5 [M0-D64]'s face work
    reads, a ghost's its edge cell's), signed as the flux; nothing more when the step runs no P2; it can read negative** — GPU
    (`hydro_edges`) and twin alike; no key added, summary.json's `energy.escaped` carries it · W = ½Σmφ rises by δm·|φ_e| when
    δm leaves the edge cell, and nothing booked it: measured on linux-pc's RTX 5090, 2026-11-17 (tasks/M0-D182.md), the
    Massive's supernova life (leave, 23,832 steps, a dump each 100) — Δinvariant / Δm_escaped 30–42 over steps 1,000–19,000
    against the flux-weighted φ at the edge from the dumps (−37.5 at step 3,000, −37.4 at 10,000, −31.1 at 15,000, −22.7 at
    18,000), falling with the grid's mass (|φ_e| ≈ M/200–M/300 in the 600 × 400 world, G = 1); booked, the life is bit-identical,
    the windows over G-CONS's 10⁻³ |W| per τ_dyn 30 → 13 of 47, each before step 15,500 under it (the worst 6.3 × 10⁻⁴, the dumps' windows graded as the test grades), the
    whole life's Δinvariant +1.33 × 10⁵ → −2.44 × 10⁴; what is left — a steady −200 per 500 steps over 15,500–18,500 and the
    collapse's and explosion's ±10³–1.5 × 10⁴ — is filed apart (M0-D192) — the lead at M0-D182, 2026-11-17: «Into escaped
    (Recommended)», «File as new D (Recommended)».
  - [M0-D192] §1.4.2 [M0-D183]'s «Σ_src,mid is Σ_src at the predictor's half step» · **Σ_src,mid is ½(Σⁿ + Σⁿ⁺¹), the midpoint
    of the step's own mass update by its HLL fluxes (a cell below Σ_vac from the floor state's Σ, as the update starts it), 0
    below Σ_vac, a held cell's own Σ** — GPU (P4's first dispatch is `hydro_update` itself under a mid-pass uniform writing the
    midpoint into the next state's Σ plane, then `hydro_mid` into the field's plane 10: one more flux pass a step) and twin alike;
    the predictor's half-step centres still split each face's work · with K symmetric, φ_mid is then ½(φⁿ + φⁿ⁺¹) and the faces'
    work moves E by exactly ΔW; the predictor's own centre (its face extrapolations, not HLL's fluxes) is not that midpoint — 3.8
    sb short over the Massive's star at step 15,500 — and its φ_mid reproduced the energy each step lost to 0.15 (numpy, from
    every-step dumps: gravity and hydro alone −0.39 to −0.69 a step, steps 15,501–15,504; every module on, −14 to −61 a step at
    20,002–20,020, −6,199 at step 21,764 and −9,963 at 21,836, single steps at the bounce): measured on linux-pc's RTX 5090,
    2026-11-17 (tasks/M0-D192.md); with the midpoint the same steps read ±0.12, and the life (leave, 23,080 steps) graded with W at
    each step's end has no window over G-CONS's 10⁻³ |W| per τ_dyn (worst 1.1 × 10⁻⁵, the whole life +16) — the windows the test
    still fails (5 of 46, worst 5.7 × 10⁻³) are the ledger's W read on the step's start φ, filed apart (M0-D193) — the lead at
    M0-D192, 2026-11-17: «Midpoint, recomputed (Recommended)», «End of step, 2φ_mid − φⁿ (Recommended)», «Work here, W as new D
    (Recommended)».
  - [M0-D193] §2.9's «potential W = ½Σmφ» read on P2's φ from the step's start · **W = ½Σmφ with φ at the step's end,
    φⁿ⁺¹ = 2φ_mid − φⁿ, when the step runs P2 and P4's half step** (the block summary's Σm·φ, GPU; no key, no format changed; a
    step with P2 alone or a test's synthetic φ reads φⁿ as before; `unbound` keeps P2's φ) · with φ_mid = K ∗ ½(Σⁿ + Σⁿ⁺¹)
    since [M0-D192] and K symmetric, 2φ_mid − φⁿ is K ∗ Σⁿ⁺¹ exactly, less P8's vacuum reset after P4 and the Σ_vac mask; the
    ledger's W on φⁿ lagged each step's own ΔW by half, up to 5,300 at a record at the bounce, 5 of 46 windows over G-CONS's
    10⁻³ |W| per τ_dyn on the supernova life (worst 5.72 × 10⁻³) with the work exact: measured on linux-pc's RTX 5090,
    2026-11-17 (tasks/M0-D193.md); with W at the step's end 0 of 46 (worst 1.2 × 10⁻⁵), and the ledger's W matches the f64
    ½Σmφ of the dumps (63 at every 370 steps) to 1.7 × 10⁻⁷ of |W| — the lead at M0-D192, 2026-11-17: «End of step, 2φ_mid −
    φⁿ (Recommended)», «Work here, W as new D (Recommended)».
  - [M0-D194] §1.4.2's «so the masses that pull are the masses pulled and the pairs' pulls cancel» as exact, and §2.8's bounce
    wall / §2.9's «escaped stays 0 in bounce mode» read for momentum too · **(a) what f32 leaves of the pulls' net — K = Σ
    Δt·Σ_src,mid·g_mid over the free cells, each term the f32 product P4 added, summed exactly in fixed point (2⁻²⁸) — is taken
    back each step from the densest free cell's momentum (the largest Σ_src,mid, the lowest index on a tie), E as it is; (b) in
    bounce, the walls' pressure impulse, Δt·Π at each wall face as P4 applied it, is booked `escaped` momentum — the box's
    recoil; bounce's escaped mass, energy and species stay exactly 0** — GPU (`hydro_push_sum` sums K and finds the cell,
    `hydro_commit` takes K back; `hydro_edges` books the walls in both modes) and twin alike; no key added, summary.json's
    `momentum.escaped` carries the walls · measured on linux-pc's RTX 5090, 2026-11-19 (tasks/M0-D194.md), the Sun-like preset
    in bounce, steps 1–15,000 (the life the `conservation` case runs, bit for bit): the grid drifted (−0.0348, −0.0044) —
    gravity's kick net (−0.0371, −0.0097), ~4 × 10⁻⁹ of its gross a step and one-signed (P2's f32 FFT, as M0-D186 found on
    the Massive), the walls (+0.0032, +0.0035), the push's take-back residual (+0.0001, +0.0019), the vacuum reset (−0.0005,
    +0.0008), the interior fluxes and face work (+0.0002, −0.0004), (−0.0007, −0.0004) unexplained; bounce and leave drift
    alike (−0.0375, −0.0087) vs (−0.0379, −0.0088) with the walls booked; M0-D186's take-back spread over g (a = K/M) was
    under one ulp and lost, one cell's momentum holds it — summed over the free cells' total field it took back the held core's
    real pull (`ledger`'s held disk 3.98 of Σm|u|; with the held cells' g_pull and the gas's own field, 2.96 × 10⁻⁵); with (a)
    and (b) the window's invariant moves (−1.6 × 10⁻⁵, +1.24 × 10⁻³), 1.04 × 10⁻⁶ of the running peak Σm|u| 1,197 (2.9 × 10⁻⁵
    before), the walls' impulse (−0.0017, −0.0073) booked, flat after step 3,000; no cost seen — the
    lead at M0-D194, 2026-11-19: «Take-back, densest cell (Recommended)», «Book as escaped (Recommended)», «Measure first
    (Recommended)» (the push residual and the vacuum reset's momentum left for the whole life's reading).
  - [M0-D199] §2.7 [M0-T19]'s «the momentum a vacuum reset removes is booked nowhere», and §2.4.4 [M0-D184]'s give-back
    read as f32 performs it · **(a) the momentum a vacuum reset removes — the cell's as P8 found it — is booked
    `vacuum_reset.mom_*` (two booked planes appended, P8's), which the ledger carries in `momentum.escaped`: the gas left the
    grid by that route, as its mass did into `mass.vacuum_reset`; summary.json's keys unchanged, an observers' snapshot written
    before [M0-D199] (42 booked terms) restores them 0; (b) what f32 drops of [M0-D184]'s give-backs — each free cell's
    fl(p − t) − p, t = |d|·N/S, summed exactly in fixed point to 2⁻⁴⁸, against −N — is given back at the densest free cell
    with K (a step that runs P5 without P2 finds that cell by Σⁿ⁺¹), each cell's share unchanged** — GPU (`floor_cells`
    books (a); `hydro_push_sum` sums (b) off the next state's momentum, `hydro_commit` gives it back with K); the twin, in f64,
    drops nothing and books no momentum term (no twin ledger reads one) · measured on linux-pc's RTX 5090, 2026-11-19
    (tasks/M0-D199.md), the Sun-like preset in bounce, steps 1–45,000 (the `conservation` case's life, bit for bit): until
    step ~21,000 every cell holds Σ ≥ Σ_vac; then the thin gas resets, the box shrinks to 120 × 128 and the grid drifts
    (−6.3 × 10⁻², +6.5 × 10⁻²) by 45,000, unbooked — 7.88 × 10⁻⁵ of the running peak Σm|u| (1,197); by term on steps
    22,000–45,000: the vacuum reset (+6.7 × 10⁻², −6.8 × 10⁻²), every face's flux and face work cancelling exactly (0), the
    update's own rounding ~10⁻⁴, the push's TwoSum N against its exact sum (−9 × 10⁻⁵, +6 × 10⁻⁵), `hydro_commit`'s give-back
    short of N by (4.2 × 10⁻³, 2.3 × 10⁻³) — most shares under half an ulp of their cell's momentum; with the reset and P4's
    net booked the window's invariant held to 1.1 × 10⁻⁵ absolute; an f32 form of what f32 drops, (fl(p − t) − p) + t, is
    folded to 0 by the driver (the life the base's bit for bit), and a 2⁻²⁸ fixed point quantised the small momenta of
    `radiation_force`'s slab (4.6 × 10⁻⁴ off its oracle) — with (a) and (b) 3.40 × 10⁻⁶ of the running peak at worst over the
    45,000 steps (step 44,000), the invariant flat from step 22,000 (|Δp| 3.9–4.1 × 10⁻³) while the reset books (−1.4 × 10⁻²,
    +5.5 × 10⁻²) — the lead at M0-D199, 2026-11-19: «Into escaped (Recommended)», «Keep D184, settle rest (Recommended)».
  - [M0-D195] G-CONS's «Mass … *by construction*» (§5.1) as P4's f32 update performs it, each cell's Σ − Δt·ΔF rounded to its
    own f32 · **P4's mass rounding given back: each step `hydro_push_sum` sums, exactly in fixed point (2⁻⁸, 2⁻²⁸, 2⁻⁴⁸),
    Σⁿ⁺¹ − Σⁿ over the box's free cells plus the mass each boundary face let out (the f32 product booked `escaped`; 0 at a
    bounce wall), adds the last step's carry, and `hydro_commit` gives the total G back to every free cell in proportion to
    its Σ (Σ += G·Σ/M, M = the free cells' ΣΣⁿ⁺¹; fractions, momentum and E as they are); `hydro_settle` sums exactly what
    f32 kept of the shares and carries the rest to the next step — a dump's `resume.mass_carry` (§2.12.3), so a resume goes
    on bit for bit; the carry, under ~M·2⁻²⁴, is outside the ledger's grid** — GPU only; the twin, in f64, rounds nothing
    to give back · measured on linux-pc's RTX 5090, 2026-11-19 (tasks/M0-D195.md), the Sun-like preset in bounce from the
    cloud to its white dwarf, in resumed runs (each bit-identical to the straight life): the invariant moved ±2 × 10⁻⁷
    to step 136,000 with the vacuum reset booking; from there the envelope fills the world, nothing resets, no sink, edit or
    hold, the walls' mass flux exactly 0 — and the grid lost 4.7 × 10⁻³ sb by the ending (the dumps' f64 sums), 1.27 × 10⁻⁶
    of the life's 3,136.720 stitched (bound 10⁻⁶; an unbiased f32 walk of the dense cells' rounding alone is ~1–3 × 10⁻³ sb
    there); with the give-back the ledger's mass invariant peaks at 6.7 × 10⁻⁸ over the whole life, grid + carry constant
    to f64's last digit at 100-step checkpoints, no cost seen. A single-cell give-back (the densest free cell, first ruled)
    held the life too but put a whole step's rounding in one cell: `sod`'s identical rows read 2.15 × 10⁻⁵ apart (bound
    10⁻⁵; 1.79 × 10⁻⁶ before) — the lead at M0-D195, 2026-11-19: «Take-back + carry (Recommended)», then «Proportional
    (Recommended)».
  - [M0-D201] §1.9.3's display hold as [M0-D134] reads it («the displayed stage never steps back — an ignited object never
    shows cloud, collapsing or protostar again …») · **and once iron_core, core_collapse, supernova, neutron_star or
    black_hole is shown, no burning stage — main_sequence, h_shell, he_core, he_shell, c_burn, ne_burn, o_burn, si_burn —
    shows again (white_dwarf, planetary_nebula and the burning stages themselves leave the ladder free); the raw stage still
    reads every row, and the age clock, which banks the shown stage (§1.10.4), earns none of their years there** · measured
    by M0-T107 on linux-pc's RTX 5090, 2026-11-19 (tasks/M0-T107.md), the Massive preset under scenes/age_touch.json (hydrogen
    painted onto its core at X_H,c 0.5, ≈ 32 % of its mass erased at 0.3): shown iron_core → main_sequence → iron_core at steps
    22,235–24,155, X_H,c 0.05–0.11 mixed back into the collapsing centre, its age 1.8 × 10⁷ → 8.9 × 10⁷ yr between steps 22,413
    and 24,908, a rate 100 × the main sequence's — the lead at M0-D201, 2026-11-19: «Tracker, narrow (Recommended)».
  - [M0-D203] §2.8's default «600 × 400 cells — the size the lead was shown (B13)» · **800 × 800 cells** — so §5.2's «the
    default world» (G-FIT, and every life scope that runs a preset on it) is 800 × 800, and the words that name the default
    (§0.7's *cell*, the plan's goal paragraph) say so; amended in place with it, by the fork's ruling: §2.11's `measured`
    gains `world` («<width>x<height>», the default world the lives ran on) and G-CAL (§2.11, §5.4) refuses a calibration
    measured on another world, or on none named — a file written before [M0-D203] — exit 6, the line naming the worlds,
    until `calibrate` measures it again on the default · measured by M0-R16 on linux-pc's RTX 5090, 2026-11-20
    (reports/world_size.md § 2.2): the Giant preset's bound gas at Σ ≥ 10⁻² sits on the 600 × 400 world's edge at 76 of 167
    checkpoints (M0-D202) and comes no nearer than 114.5 cells to an 800 × 800 world's (0 of 189 checkpoints in G-FIT's band),
    the Massive's margin 1.5 → 201.5 cells; the step costs 2.3 × whenever the gas fills the world (Quadro RTX 4000: 20.8 → 47.2
    ms), and 800 is inside gravity's 1,024-cell ceiling (§0.5 [M0-V4]) — the lead at M0-R16, 2026-11-20: «800 × 800
    (Recommended)»; at M0-D203, 2026-11-20: «World in `measured` (Recommended)».
  - [M0-D207] §4.8's errors as the page's only fatal texts (no adapter, a lost device), every failure to start the app on
    the page shown as `error.no_adapter` · **§4.1 gains `error.calibration`, the page's text for a calibration the engine
    refuses (§4.8), kept apart from `error.no_adapter`; §3.5 gains the test hook `calibration=stale`, and G-WEB its case**
    — measured by M0-D203's claim on linux-pc, 2026-11-20 (logs/M0-D203.web.log): web[ready] read «No compatible graphics
    card found …» on the RTX 5090 box whose desktop app, same tree, printed `SR-ERROR calibration out of date` — the lead
    at M0-D207, 2026-11-23: «(a) New key (Recommended)», its words as proposed, and «URL test hook (Recommended)».
  - [M0-D208] [M0-R6]'s sink from mass, «the disk's mass-weighted Y_e over r ≤ 3 at most 0.35 ([M0-D79]'s bound)» · **at
    most 0.40** — the neutron_star row (§1.9.3, [M0-D79], [M0-D88]) keeps Y_e,c ≤ 0.35 · measured by M0-D208 on linux-pc's
    RTX 5090, 2026-11-23 (tasks/M0-D208.md): a collapsing core's r ≤ 3 mean falls 0.578 → 0.448 → 0.372 in 50 steps, then
    crawls 0.364, 0.358 … 0.351 while its r ≤ 4 disk already holds 1.2–1.9 m_tov_sb; the sink forms the step it crosses 0.35
    (22,304 sb: 7,880; 27,414 sb: 9,260), where the RTX 4090 of 2026-11-20 never crossed it and read a neutron star for the
    same clouds — the ending followed the plateau's last digits, GPU by GPU, not the mass (M0-D203's m_bh ladder, the Massive
    preset's exit 6) — the lead at M0-D208, 2026-11-23: «Y_e gate 0.35→0.40 (Recommended)».
  - [M0-D204] §1.11's «s = 2 in the default window (§4.2)», §4.2's Centre «at the default size s = 2, so the world is
    1200 × 800 px» and §3.3's Bench «the default window's world size (1200 × 800» · **s = 1 in the default window: the whole
    800 × 800 world at one pixel a cell, 800 × 800 px, the legend as wide (800 px); the wheel zooms in (z up to 8, [M0-R12])
    and Home returns to the whole world, as before** — §1.11's rule is unchanged and gives it on the default world of §0.5
    [M0-D203]: the default window's centre is 1,240 × 872 px (1,760 − 220 − 300; 940 − 44 − 24), less the 72 px under the world
    (the 8 px gap, the 44 px legend, the 20 px hint line — `legend::layout`) leaves 1,240 × 800, and ⌊min(1,240 / 800,
    800 / 800)⌋ = 1; on a 2,560 × 1,440 screen s = 1, at 3,840 × 2,160 s = 2 (reports/world_size.md § 2.1). It gives up B13's
    «each drawn as a 2–3 pixel square» in the default window (2-pixel cells come back at z = 2) and keeps «a whole star's life …
    squeezed to fit one screen» — the lead at M0-D204, 2026-11-23: «Whole world, 1 px (Recommended)».
  - [M0-D210] §2.12.5's edit cell, `"x", "y"` only · **`"x", "y"` or `"dx", "dy"` from the world's centre (W / 2, H / 2), the
    preset's drop; both at once, a half pair, a fraction or a cell off the world refused (exit 4)** — amended in place;
    scenes/touch_paint.json, touch_erase.json and age_touch.json written as offsets (they named the 600 × 400 world's cells and
    missed the 800 × 800 world's drop, §0.5 [M0-D203]), touch_paint.json's frames 51 → 43 on today's calibration (0.02 Σ × 5,025
    cells = 100.5 sb a frame onto 3,121.3 sb → 7,442.8 against 1.25 × m_up_sb = 7,422.8), touch_erase.json's fourth ring's four
    diagonal disks at 53 cells (was 54: 3,186.8 sb against m_up_sb ÷ 2 = 2,969.1; now 2,978.7) · measured on linux-pc's RTX
    5090, 2026-11-25 (tasks/M0-D210.md) — the lead at M0-D210, 2026-11-25: «Offsets from centre (Recommended)».
  - [M0-D212] §1.4.2 [M0-D194]'s take-back of K alone, and G-CONS's «Mass and momentum *by construction*» (§5.1) as P4's f32
    update performs momentum · **when the step runs P2, the densest free cell takes back T, P4's whole update on the momentum
    invariant (§2.9): the free box cells' Σⁿ⁺¹u − Σⁿu as the next state holds it, plus the held cells' spared (booked `held`)
    and the boundary faces' momentum (the f32 products booked `escaped`), less the sinks' pull (the update's product on the
    whole field less the one on the gas's own; P3 books the sinks' side) — each term exactly in fixed point (2⁻⁸, 2⁻²⁸, 2⁻⁴⁸),
    one partial per box tile (`hydro_net`), the tiles and the faces added in `hydro_push_sum`; less the push N its shares give
    back, with [M0-D199]'s rest, so the commit's whole take-back is T. In exact arithmetic T is K + N, the faces cancelling —
    it also holds what each cell's f32 sum Σu − Δt·ΔF + kick + work + push rounded away. Without P2, as before** — GPU only;
    the twin, in f64, takes back K, which T is in exact arithmetic · measured on linux-pc's RTX 5090, 2026-11-25
    (tasks/M0-D212.md), the Massive preset in leave on 800 × 800 from the cloud: 1.44 × 10⁻⁵ of the running peak Σm|u| at step
    23,000 (the RTX 4090's 1.078 × 10⁻⁵ at 22,514); over steps 19,500–21,500 (a resume bit-identical to the straight life)
    the invariant moved (−1.2 × 10⁻³, +0.242), every term summed exactly: the update's own rounding (−1.1 × 10⁻³, +0.242) —
    the cells' f32 sums (+3 × 10⁻⁴, +0.241), the flux differences against the walls' booking ≤ 4 × 10⁻³, the face work ≤ 10⁻⁴,
    the kick against K ≤ 3.4 × 10⁻⁴ — the commit's ≤ 4 × 10⁻⁵, the other passes ≤ 3 × 10⁻⁴; with T taken back the window moves
    (−1.9 × 10⁻⁴, −2.3 × 10⁻⁴) and the life to step 24,500 (past the collapse) reads 2.81 × 10⁻⁷ of the running peak at worst;
    summed in `hydro_push_sum`'s one workgroup alone the step cost 2.2 × at the collapse, in `hydro_net`'s tiles the window ran
    37.7 s against the base's 41.3 s — declared by M0-D212 (§9): the take-back the lead ruled at M0-D194
    («Take-back, densest cell (Recommended)») carrying the update's whole net instead of K; [M0-D226] the lead at M0-V15,
    2026-11-26: «Keep, and bound it (Recommended)» — the whole net's take-back stays, and what it gave back (`taken_back`,
    [M0-D214]) is printed over G-CONS's two lives and bounded from their measured numbers (M0-D226).
  - [M0-D214] §0.5 [M0-D69]'s leave momentum band as what reds plant `grav-ring-one-sided` in the ledger (tasks/M0-D69.md:
    «the ledger stays red under that plant»), and §2.12.2's
    `"ledger": {"start", "end"}` · **summary.json's `ledger` also carries `taken_back`: the momentum P4's commit gave back from
    the densest free cell (§0.5 [M0-D212]'s net, `push_net`'s words 4–5), |·| summed in f32 over the steps the run's process
    ran (hydro.wgsl's `push_net` word 7) — a diagnostic, not a booked term: no invariant holds it; the observers' snapshot
    ([M0-D76]) carries it as `"taken_back"` (a JSON string, exact; a snapshot without the key reads 0), restored into word 7 by
    `--continue`, so a continued life's summary.json is the unbroken life's (observe_run); the state dump is unchanged, and a
    `--load-dump` without `--continue` counts from 0; the CPU reference writes none. The ledger scope's leave run grades it
    within 10⁻⁴ of Σm|u|** — the take-back holds the momentum invariant by construction, so a force that is not P4's own no longer moves
    it: the one-sided ring (plant `grav-ring-one-sided`) drifts the leave run 1.7 × 10⁻⁸ against 7.8 × 10⁻⁹ clean (band
    7 × 10⁻³, [M0-D69]'s, kept) while the take-back reads 16.0 = 4.7 × 10⁻³ of Σm|u| against 6.05 × 10⁻³ = 1.8 × 10⁻⁶ clean ·
    measured on linux-pc's RTX 5090, 2026-11-25 (tasks/M0-D214.md) — the lead at M0-D214, 2026-11-25: «Expose take-back
    (Recommended)», then, the continued life's summary read apart, «Carry it in the dump (Rec.)» — carried in the dump's
    observers' snapshot, beside it, which the dump's own `Resume` would have changed in another scope's test. [M0-D246] **G-CONS's
    two lives (§5.1) grade it too: ≤ 5 × 10⁻³ of the running peak Σm|u| at every checkpoint (each 1,000 steps on the Sun-like
    life, each 500 on the supernova; the observers' snapshot's `taken_back`) and at the life's end (summary.json's), the worst
    share and its step printed, a missing number red; plant `grav-net-self-force` (every box cell's g pulled 10⁻³ along +x, a
    net self-force the take-back gives back and the invariant never sees)** — measured worst 2.51 × 10⁻³ | 2.55 × 10⁻³ of the
    running peak on the Sun-like life (step 141,009), 1.24 × 10⁻⁴ | 1.15 × 10⁻⁴ on the supernova (step 26,514), on the |Δp|
    trail's checkpoints (linux-pc's RTX 5090, 2026-11-27, logs/M0-T99b-lpc.conservation.log | laserax-ai-server's RTX 4090,
    2026-12-07, logs/M0-V16-4090.conservation.log): margin × 2.0 and × 36; the plant on `ledger`'s leave disk takes back 3.76
    = 1.1 × 10⁻³ of Σm|u| against 6.05 × 10⁻³ clean, the invariant 3.7 × 10⁻⁹ (linux-pc's RTX 5090, 2026-12-08,
    logs/M0-D246.probe.log) — the lead at M0-V16, 2026-12-08: «5e-3 at every checkpoint (Recommended)» over «1e-3 at the life's
    end only» · declared by M0-D246 (§9).
  - [M0-D225] §5.2 G-FIT's «Plant `preset-wide`: preset radii × 3» · **Plant `preset-wide`: the preset dropped at the 600 × 400
    world's centre (300, 200) — `Scene::preset_mass` (scene.rs) — 200 cells from the 800 × 800 world's top edge** — the same class
    of bug (a preset that does not fit the world: where it is dropped, not its size); radii × 3 keeps the mass, so Σc falls 9× and the
    cloud collapses before it reaches out: green three times on the RTX 4090 (Giant 88.5 cells, clean 109.5; M0-V15 F5). The
    clean Giant's Σ ≥ 10⁻² bound gas reaches 213 cells from its centre by step 3,713 and 295 by 12,706, past the 184 the drop
    leaves; planted, its fit case cuts on its own sentence at step 3,601 (t 20.4): 14.5 cells from the edge, cell (302, 15), 65 s,
    the bar (16 cells, Σ ≥ 10⁻²) and fit.rs untouched · measured on linux-pc's RTX 5090, 2026-11-27 (logs/M0-D225.probe.log) —
    declared by M0-D225 (§9).
  - [M0-D226] §5.1 G-CONS's «a supernova (leave; the Massive preset from its iron core)» · **the Massive preset at calibration's
    mass in a leave world from the cloud, through its burning stages and its supernova to its neutron star (crates/sr-engine/tests/
    gpu/conservation.rs `supernova()`, a checkpoint each 500 steps)** — a superset: the ledger reads the iron core's steps and the
    ones before them; M0-V14's iron-core dump (made on the physics before M0-D163) no longer gives a supernova on the tree — loaded
    in leave it collapses at step 817 and ends neutron_star at step 2,951 with no `supernova` event (tasks/M0-T106.md, linux-pc's
    RTX 5090, 2026-11-23); re-made on today's physics it would restore the shorter life. Since [M0-D226] both lives' momentum cases
    also print `taken_back` ([M0-D214]) at the life's end and along the |Δp| trail, over the running peak Σm|u|, with what its
    f32 sum resolves — a missing number red; ~~not graded until the lead's bound (M0-D226's split)~~ [M0-D246] graded at 5 × 10⁻³ of the
    running peak at every checkpoint and at the end (§0.5 [M0-D214]) · declared by M0-D226 (§9).
  - [M0-D227] §1.9.3's display hold as [M0-D134] and [M0-D201] read it (the burning stages free to show in any order before
    iron_core) · **below iron_core the burning stages are a ladder in nature's order — main_sequence, h_shell, he_core,
    he_shell, c_burn, ne_burn, o_burn, si_burn — and one is not shown once a later one is shown; he_shell, a centre that burns
    nothing, may follow any of them and holds those below it; white_dwarf, planetary_nebula and the early three leave the
    ladder free as before; read off the shown stage (the snapshot unchanged); the raw stage still reads every row, and the age
    clock and `stage_durations_sb`, which read the shown stage (§1.10.4, §2.11), follow it** — amended in place in §1.9.3 ·
    measured by M0-V15 on laserax-ai-server's RTX 4090, 2026-11-26 (reports/v15.md § The lives, F7): every heavy life showed
    main_sequence again after si_burn (the Giant at 7,601, the Massive at 16,625, bh_under at 14,481) and flipped main_sequence ↔
    he_core 4–6 times (ign_over on 2026-11-23: 16), under a green G-STAGES; replayed on those lists (M0-D227, synthetic), the
    Giant shows he_core from step 1,169 at X_H,c 0.717 — its main sequence 41.2 → 2.0 t.u. — the Massive's 107.0 → 94.4, its
    si_burn 3.6 → 10.5 t.u. against o_burn's 12.3, and the Sun-like's he_shell after si_burn stays — the lead at M0-V15,
    2026-11-26: «File a D (Recommended)»; at M0-D227, 2026-11-27: «Whole ladder (Recommended)», «Beside the cores
    (Recommended)».
  - [M0-D228] §1.10.4's «φ is the current stage's progress» as [M0-D227] reads it (the shown stage) · **the age clock banks
    the shown stage, save where the ladder alone holds the display above a burning stage whose row the raw result has read
    for the display hold's 3 frames — then that stage, the one the centre burns (`ObjectStage::burning`); never past
    iron_core ([M0-D201]), nothing before a stage shows; the display, the summary's stage list and `stage_durations_sb` keep
    the shown stage** — amended in place in §1.10.4 · measured by M0-D228 on linux-pc's RTX 5090, 2026-11-29 (tasks/M0-D228.md,
    logs/M0-D228.probe.log): the touched Massive's paint (step 7,032) sets off a 1.4 t.u. helium flash at the centre (X_He
    0.396 → 0.008, X_C → 0.11, raw he_core 7,106 to ≈ 7,302), then burns hydrogen again under the held he_core until o_burn
    (18,897); on the shown label the clock earned nothing for the hydrogen burned (age 5.5437 × 10⁶ → 5.5446 × 10⁶ yr from step
    7,314 to 12,800, X_H,c 0.586 → 0.363) and G-AGE's he_core visit read the flash 19.5 × its median — the lead at M0-D228,
    2026-11-29: «Clock follows the burn (Recommended)», «Filed as its own D (Recommended)» (G-AGE's visits read off the
    clock's stage: M0-D229).
  - [M0-D231] §5.4's G-AGE «no summary adds more than 10 × its stage's median increment» · **a summary whose interval starts
    with the centre on the burn clock (§2.5.2 [M0-D165]: k = q̇/q_max > 1 at c, the tick's `burn_clock`) is not graded for a
    jump — the 10 × and the visit's median stand for every other; «never decreases» still reads every summary** — amended in
    place in §5.4 · measured by M0-D231 on linux-pc's RTX 5090, 2026-11-30 (tasks/M0-D231.md, logs/M0-D231.probe.log): after
    the touched Massive's helium flash the clock banks main_sequence from step 7,303, and the centre (one cell throughout,
    T_c 158 against 92 before the flash) burns hydrogen at the burn clock's pace — observed against law ÷ k 0.94–1.08, k
    5,807 → 1 over steps 7,286–7,406 — 0.586 → 0.568 in 0.75 t.u., 2.6 × 10⁵ yr at 3.5–5.5 × 10⁵ yr per t.u.; the core then
    cools and spreads (T_c 30, Σ_c 1.6 at 7,600), the rate falls to 2 × 10³ and sets the visit's median (1.75 × 10⁴), so the
    burst read 22.7 × — burning, not mixing (the composition budget at c closes on H → He and C_alpha) — the lead at M0-D231,
    2026-11-30: «Skip burn-clock ticks (Recommended)» (the grader reads `burn_clock`: M0-D232).
  - [M0-D236] [M0-D107]'s manifest key `port_range` [47840, 47859] and launch.py's whole-argv-word swap · **the `web` service
    declares v13's `port_next: 19` (PLAYBOOK v13 annex §A.3's own key: a held 47840 stepped over to the first free port of
    47841–47859) and its argv carries `{port}` where it read 47840; launch.py prints the same «ready on port <n>», check.sh and
    smoke.sh read it unchanged; the plants `web-no-port-range` (re-cut: `port_next` dropped) and `web-port-literal` (`{port}`
    back to 47840) hold it on `ready-held`** — amended in place in §3.4 and §3.6 · measured by M0-D236 on linux-pc, 2026-11-30
    (logs/M0-D233.web.log, logs/M0-D236.web.log): the v13 swap (M0-TH-adopt-b) dropped M0-D107's `port_range` code, a held
    47840 refused; the v13 annex already steps a held port with `port_next`, so no annex change and no ledger row — the lead's
    2026-10-30 word at M0-D107 standing, «I want the launchers to automatically find the next free port».
  - [M0-T101] §5.1's G-THERMO «returns T_c within 2 % of its prior value inside 3 τ_KH, and T_c never exceeds 1.5 × that value» ·
    **the prior value is the unkicked life's: the test runs the Sun-like twice (kicked, then a control with the same chunk cuts and
    no kick, to the kicked window's end) and grades T_c(kicked) / T_c(control) at the same sim time — back within 2 % of its value at
    the kick and staying there to 3 τ_KH, its peak under 1.5 ×; the tolerances, τ_KH = |W| / 2L and the window are unchanged** ·
    measured by M0-T101 on linux-pc's RTX 5090, 2026-11-30 (logs/M0-T101.thermostat.log): the kick is erased in 2 t.u. (T_c at 0.9994
    of its prior at t = 2) but the star's own burning (X_H,c 0.50 → ~0.38 over the window) leaves T_c +9.1 % of its value at the kick
    by 3 τ_KH = 347 t.u., so the literal reading grades the star's evolution, not the kick — the lead at M0-T101, 2026-11-30:
    «Against an unkicked control (Recommended)». [M0-D245] The case this reading grades is not graded since 2026-12-08 (R22).
  - [M0-T108] §5.4's G-AGE «paint +50 % hydrogen onto the core at X_H,c = 0.5; erase 30 % of the envelope later» · **the edits
    the test asks: hydrogen painted onto the core at X_H,c = 0.5, raising X_H,c by ≥ 0.02; later, ≥ 20 % of the mass erased from
    the envelope; the edits file, the test and every tolerance unchanged, nothing re-run** — amended in place in §5.4 · measured
    by M0-V15 on laserax-ai-server's RTX 4090, 2026-11-26 (logs/M0-V15.age.log; again on linux-pc's RTX 5090, 2026-11-30,
    logs/M0-T99b-r4.age.log): scenes/age_touch.json raises X_H,c by 0.093 and erases 34.2 % of the mass, and age.rs asks a rise
    ≥ 0.02 and an erase ≥ 20 % — the lead at M0-V15, 2026-11-26: «Reword the contract (Recommended)» (reports/v15.md § Questions,
    Q2).
  - [M0-D240] §5.3 G-FPS's «`bench` on linux-pc, adapter "Quadro RTX 4000" (the mid-range card: an RTX 2070 by its chip,
    ES-E21–E23)», «the clamp on the Quadro's real loop» and «Box: linux-pc», G-TOP's «a whole life at Max on the Quadro» and
    «Box: linux-pc, Quadro», §6.1's «G-FPS and G-TOP name "Quadro RTX 4000"», §6.4's «can pass 10 minutes on the Quadro» and
    «Physics-only scopes may run on the RTX 5090 (`--adapter "RTX 5090"`) to stay short; timing scopes never do», §6.6's
    «Physics … that names the RTX 5090 runs here on the RTX 4080 Laptop» and «Timing, never here: … are the Quadro's (§6.1, §5.3;
    `box: laserax-ai`) and read `owed on laserax-ai` here (R15)», §5.0's «over 10 minutes on the Quadro (§6.4)» · **any GPU of
    the project's boxes — linux-pc's RTX 5090 and Quadro RTX 4000, laserax-ai-server's RTX 4090 and RTX 3060, win-laptop's RTX
    4080 Laptop — runs any scope, the timing ones included: G-FPS and G-TOP bench on the adapter the run opens, named in the
    report; their graded clauses (bench.json's `off_cap` = 0; plants `no-clamp`, `max-half`) unchanged, the frame figures still
    reported beside the targets and never red [M0-TJ2]; the Quadro's earlier figures kept as a reported reference
    (reports/top_speed.md; M0-T112, M0-T113, M0-T124), another card's read beside them, never against them; every number names
    its adapter, a software rasteriser (llvmpipe, lavapipe, SwiftShader, WARP) never a physics or timing run's card (`game-xvfb`'s
    window checks as §3.6 gives them), a run over 10 minutes still the
    lead's; a ⏱ timeout sized to the slowest card that runs it — raised, never a re-run on another card** — amended in place in
    §5.0, §5.3, §6.1, §6.4, §6.6, with m0_rules.md's R12, R15 and R21; the tests follow in M0-D241 · measured by M0-V16 on
    laserax-ai-server, 2026-12-07 (tasks/M0-V16.md § The server run; `headless --timing` from the dump
    m0-t112_sun_mid_ms_s68417, 600 steps): 3.355 ms a step on the RTX 3060, 2.497 on the RTX 4090, against 5.065 on the Quadro
    (M0-T124) — the lead at M0-V16, 2026-12-07: «what if instead of timing the quadro we time the 3060 on the server», «we run all
    this in a tmux session on the rtx 3060 on the server … I want it all to run.», «restart it on the 4090, and make sure we dont
    have so strict policies about which gpu can run what, the game needs to work, well optimize later.», and on the timeouts
    «no we dont re-run anything, just upgrade the time if its longer on the 4090» (the eleven ⏱ scopes' `timeout_s` 21,600 →
    54,000 s in tools/pb/verify.json by M0-V16 that day).
  - [M0-D240] §5.2 G-END's «preset-shaped clouds at each calibrated threshold ÷ 1.25 and × 1.25 in sandbox mass … end on their
    side as predicted» at m_ign × 1.25 (`endings`' case `ign_over`, predicted white dwarf) · **that cloud is not graded — R22's
    first instance; the three presets and the five other threshold clouds graded as before, exact** — amended in place in §5.2;
    tools/pb/verify.json's `endings` 9 → 8 cases (`ign_over` dropped, `expected` 8) by M0-V16 the same day,
    crates/sr-engine/tests/gpu/endings.rs unchanged · measured: white_dwarf at step 143,040 on linux-pc's RTX 5090 (M0-D222's
    probe), still `iron_core` at step 192,001 when 21,600 s ran out on laserax-ai-server's RTX 4090 (M0-T99b-r2, 2026-11-27) —
    the lead at M0-V16, 2026-12-07: «ok well we know that rounding errors can give different outcomes and this is not a bug. Can
    we just skip this test? I dont like that were chasing something we know can happen» (m0_rules.md § R22).
  - [M0-D242] §1.9.3's white_dwarf row (as [M0-D81], [M0-D140], [M0-D160], [M0-D168] and [M0-D189] read it) · **it also needs the
    centre's hydrogen burnt: X_H,c < 10⁻³, or X_H,c ≤ 0.9 × the most X_H,c the object's centre has shown (its history's `x_h_max`,
    [M0-D78]'s fuel bar)** — amended in place in §1.9.3's table; the other rows, the order, the holds and §1.9.5 unchanged ·
    measured on linux-pc's RTX 5090, 2026-12-07 (logs/M0-D242.*.log, tasks/M0-D242.md): the Sun-like at Max under load (fps and
    top_speed's lives beside their other cases) met `stage:white_dwarf` at t 7.6 in 6 s; the physics is the same step for step,
    the frames differ — the flash crosses [0.5 L, 2 L] inside one step and L, L_H are frame averages, so a 2-step frame ending at
    step 274 read L_H/L 0.754 and ignited (`by` light) where the life alone, a 5-step frame ending at 277, read 0.332 and ignited at
    step 669; ignited, the star at rest after its flash (L_nuc 0, d_c 0.603, X_H,c 0.7318 of 0.7346) reads 2P/|W| 0.800–0.804 on
    this card, past [M0-D140]'s 0.8 (0.787–0.798 on lavapipe and the RTX 4090), and the 3-frame hold showed white_dwarf at step
    577; m_up_sb's spinning iron core ([M0-D160], X_H,c 1.9 × 10⁻³) stays a white dwarf, hence the relative bar — the lead's
    answers at M0-D242: «Row needs H burnt (Recommended)», then «Burnt a tenth (Recommended)». The ignition event's frame still
    follows the frame plan (t 4.26 or 8.79 on this card; the age clock starts there) — not acted on.
  - [M0-D245] §5.1's G-THERMO «The Sun-like preset at X_H,c = 0.5: a +10 % kick to the central 5 × 5 cells' ε_th returns T_c
    within 2 % of its prior value inside 3 τ_KH … and T_c never exceeds 1.5 × that value» ([M0-T101]'s unkicked control standing)
    and its «Plant `burn-heat-to-ledger`» · **the real-star case (`thermostat`'s
    `the_sun_like_at_half_its_hydrogen_takes_a_kick_and_comes_back`) is not graded — R22's second instance; the row grades its
    graders alone, on hand-made series (`the_graders_are_graded_on_hand_made_series`), its tolerances unchanged, G-THERMO still
    *UNVERIFIED* (§5.5); `burn-heat-to-ledger` no longer armed — red only on the dropped case (M0-T101-r2: the X_H,c guard, the
    graders green under it), its patch kept on disk; the row's plant (§5.0) `thermo-tol-wide`, the graders' return band 0.02 →
    0.03 (the lead at M0-D245, 2026-12-08: «New grader plant (Recommended)» — §8's harness refuses an unarmed scope)** — amended
    in place in §5.1; tools/pb/verify.json's `thermostat` 2 → 1 case (cmd `bash tests/gpu.sh thermostat physics the_graders`,
    `expected` 1) by M0-V16 on 2026-12-08, its plant swapped by M0-D245, crates/sr-engine/tests/gpu/thermostat.rs unchanged · measured: on
    linux-pc's RTX 5090 (M0-T101-r2, 2026-11-30, logs/M0-T101-r2.thermostat.log) kicked +0.10096, back in the band at 240.96 of a
    347.36 t.u. window, +0.00544 at its end — GO; on laserax-ai-server's RTX 4090 (M0-V16-4090's forced loop, 2026-12-07,
    logs/M0-V16-4090.thermostat.log) kicked +0.10086, +0.03226 at the window's end against 0.02, T_c steady ≈ 1.033 × the
    unkicked life's (step 50,600, X_H,c 0.4998) — NO-GO; test code unchanged between the two (baa2682) — the lead at M0-V16,
    2026-12-08, asked «… Is this R22 (card rounding) or a defect?»: «R22: drop the case (Recommended)» (m0_rules.md § R22).
  - [M0-D248] §1.9.3's display hold as [M0-D134] reads it («before ignition those three show forward only, cloud → collapsing →
    protostar, and no cloud after a failed star»), [M0-D134]'s text unchanged · **«forward» is read against the furthest of
    cloud, collapsing, protostar already shown, a failed star shown between them or not — the tracker keeps it per object
    (`early`, stages.rs `steps_back`), and [M0-D76]'s snapshot carries it: each stage entry gains the optional key `"early"`
    (that stage's id, or null), `version` still 1; a snapshot without it (written before M0-D248) reads it from its shown stage —
    cloud, collapsing or protostar that stage, else null, the rule as before; one naming any other stage is refused** · measured
    on linux-pc's RTX 5090 and laserax-ai-server's RTX 4090 alike, 2026-12-08 (logs/M0-V16-r2.touch.log, logs/M0-V16-4090.touch.log):
    the Sun-like at 1-step frames showed `protostar@280, failed_star@571, collapsing@630, main_sequence@665` — `steps_back` read
    the stage shown now alone, after a failed star any early label but cloud — and at Max the player read «collapsing» after
    «protostar»; after the fix `protostar@280, failed_star@571, main_sequence@665` (logs/M0-D248.stage_order.log) — the lead's
    answers at M0-D248: «Fix the step-back (Recommended)» (the brief failed_star stays, §1.9.3's row), «Optional key
    (Recommended)».
  - [M0-D251] §4.2's «Centre» (the world's rectangle drawn over bg.space, «nothing over the world but …» as [M0-D138] reads it) ·
    **Centre: the world is framed by a 1-px `border.panel` (#232A3A) line, drawn outside its cells (none covered) at every zoom,
    clipped as the world is [M0-D146]: at z = 1 the whole ring round the 800 × 800 world, zoomed in only the edges the view has
    reached** — at z = 1 the world and the centre round it were both bg.space #05070D, so where matter «leaves for good» showed only
    by the inspector flipping to «Empty space» (reports/walk1.md TW-W1); the lead at M0-D251, 2026-12-11 (M0-TW's walk 1):
    «1-px border (Recommended)», shown as «A thin border.panel (#232A3A) line round the world, at every zoom» (crates/sr-app/src/ui/zoom.rs
    `Zoom::border`, desktop.rs).
  - [M0-D252] §1.8.5's «core collapse (the latch) → ×0.1» and §4.3's «core collapse → `banner.core_collapse`» (the latch's cut
    naming a core collapse, as [M0-D92] and [M0-D190] leave it) · **the latch's cut still sets ×0.1 (§1.8.5's arming and re-arming
    unchanged) but its banner is the new key `banner.iron_breakup` = «Slowed down: iron is breaking up in the core — press + to
    speed up again» (§4.1's block and strings.rs, in that order); `banner.core_collapse` shows only once the core collapse itself
    comes — the Tracker's `core_collapse` event, the stage's, replacing the iron-breakup banner while it still shows, the rung where
    the cut put it (a banner change, never a faster clock), as a supernova replaces either [M0-V12]; the Tracker's collapse is no
    longer swallowed after a cut (`Feed`'s «latched» flag is gone): it is its own event and slows to ×0.1, never faster** · measured
    at M0-TW's walk 1 (reports/walk1.md TW-W31, images/tw/sun/sun3_ev2a–ev4a): the clean 1-Sun star's latch fired three times at
    «Supergiant: iron core» (steps 169,521, 169,924, 170,255), each showing «Slowed down: core collapse», and the star then became
    a white dwarf — no collapse; the lead at M0-D252, 2026-12-11: «Name it truly (Recommended)», shown as «The latch still slows
    the clock, but its banner says what it saw (e.g. «Slowed down: iron is breaking up in the core»). «Core collapse» shows only
    once the stage is Core collapse.» (`Event::IronBreakup`, sr-physics time.rs; ui/banner.rs `Feed`; bench.rs's `Feed`.)
  - [M0-D253] §1.9.5's «Once a remnant stage (white_dwarf, neutron_star, black_hole, failed_star) has held for 10 t.u., the readout
    shows the ending instead of the prediction» (the panel's «Fate:» line read from the object's mass until then, as [M0-D78] and
    [M0-D161] leave it) · **the panel's line stops predicting from the mass once a remnant stage or the supernova shows
    (`Predictor::shown_readout`; the engine's `ending` event and summary.json's ending, `Predictor::readout`, unchanged): a remnant
    stage names that remnant — `fate.<its ending>` (a neutron star: `fate.supernova`) while it settles, `star.ending` once it has
    held max(10 t.u., 20 τ_dyn) as before; the supernova stage names the ending the supernova leaves, the prediction for the
    object's mass when it first showed core collapse (or the stage after it), kept — a white dwarf or a failed star in it read as
    the supernova; and a star past the protostar (every stage but cloud, collapsing, protostar and failed_star) never reads «failed
    star», a failed star in its prediction read as a white dwarf (the scribe's reading, the lead to strike it if wrong)** · measured
    at M0-TW's walk 1 (reports/walk1.md TW-W18, TW-W25, TW-W32): the Giant's «Black hole» over «Fate: supernova, then a neutron star»
    as its mass fell 33.6 → 16.3 Suns, the Massive's «Fate: white dwarf» under «Supernova» (5.52 Suns) and «Neutron star» (4.02), the
    Sun-like's «Fate: Failed star … or white dwarf (close call)» under «Supergiant: iron core» (0.132); the lead at M0-D253,
    2026-12-11: «Remnant names it (Recommended)», shown as «Once a remnant stage (or the supernova) shows, the line names that
    remnant's ending and stops predicting from mass.» (sr-physics observe/ending.rs; sr-app ui/right.rs.)
  - [M0-D254] §1.9.3's display hold as [M0-D134], [M0-D201] and [M0-D227] read it (iron_core free to show after any stage but the
    early labels' rule, a remnant's ending withdrawn while it does) · **once a stage after iron_core is shown — black_hole,
    neutron_star, supernova, core_collapse, white_dwarf, failed_star, planetary_nebula, the rows above iron_core's — iron_core never
    shows again (stages.rs `steps_back`, `after_iron`); the rows, [M0-D201]'s burning stages after a white dwarf or a planetary
    nebula and §1.9.5's hold unchanged** — declared by M0-D254 under §5.2 G-STAGE («a stage never steps back») and R22's «Not this
    rule», not asked · measured on linux-pc's RTX 5090 (logs/M0-D254.log): the clean Sun-like's white dwarf (object 1 from step
    169,448, X_Fe,c 0.688) heated at its centre from the step-215,000 dump showed iron_core at step 216,000 and white_dwarf at
    216,768, the same id — off the settled test its iron-rich centre reads iron_core's row; at M0-TW's walk 1 (reports/walk1.md
    TW-W33) its two-clump spiral stayed on «Supergiant: iron core», the ending withdrawn, the age 53.6 billion years the same
    object's clock stopped at iron_core's; after the fix the heated white dwarf stays shown.
  - [M0-D255] §1.12's heading «applied in P0» and §1.8.5's «Pause stops stepping» as edits read them (an edit lands only in a
    step's P0, so a paused clock applies none; the preset drop's one step while paused, M0-T84's flag) and §2.9 [M0-D109]'s
    «booked by P2 on the edit's step» · **while paused, every frame runs the edits queued since the last — P0 alone, no step
    (`Step::apply_edits`): P0's own dispatches, the box's re-fit, Δt_{n+1} re-made over a paint or a drop ([M0-D110]) and P2's
    list with its edit chain, so `edit_potential` is booked on that edit pass, on φ of the edited state; then the queue
    empties, so a held tool lands every frame it is held and none is refused for a full queue. Sim time, the step count, the
    Δt record's count and every other pass are untouched; the next step runs as the edits' own step would have. The drop's
    one step is retired. Never inside a step: while a frame is unread the edits wait; behind a step whose P5 carried over
    ([M0-TJ4] (6)) — begun before the pause, its Δt and count already taken by P1 — the paused frame first ends that step
    (`Step::end_carried_step`: a frame holding its continuation alone, no new step, sim time and the step count unchanged),
    then the edits land (M0-D255's first `capture` run: after the Massive's 768 forced steps the last frame left a step
    carried and the paused drop never landed). The observers still watch steps (§1.9): the star
    readout catches up at the next step, the cells and the inspector show the edit at once. Running, edits still land in the
    next step's P0** · measured at M0-TW's walk 1 (reports/walk1.md TW-W6, TW-W14): paused, Brush held 1 s left the cell
    unchanged and one Step applied one frame's paint; Heat held 1 s, one Step, ×1.57 once (8 frames, `MAX_EDITS`); a Clear
    kept the star drawn until a step; after the fix on linux-pc's RTX 5090 (logs/M0-D255.window.log): Brush held 1 s paused →
    Σ 7.48 = 374 frames × paint_sigma, step 38 unchanged; a Sun-like drop and a Clear shown at once, the step count
    unchanged (Σ 7.68 and steps 38 | 37 on the final build); the lead at M0-D255, 2026-12-11: «Apply at once (Recommended)», shown as «While paused, run only the edit stage
    (P0), so what you paint shows immediately and time stays frozen.»
  - [M0-D256] §1.10.4's fuel-stage progress «φ = (X_f,c,start − X_f,c) / (X_f,c,start − 10⁻³)» (any fall of the centre's fuel
    share read as burned) and §5.4's G-AGE (no case with a pollutant at the centre) · **a fuel stage's clock counts the fuel the
    reactions burned: each frame Δφ = b / (X_f,c,start − 10⁻³), b the fall of X_f,c since the stage's last frame (each end
    floored at 10⁻³, a rise counting 0) bounded by what the reactions at c spent of the fuel over the frame — the larger of the
    two frames' spending × Δt, the spending being Σ_r share_f ω_r over the enabled records the fuel feeds, at (Σ_c, X_c, T_c,
    Y_e,c) with no ladder gate and ÷ the burn clock k ([M0-D165]), as P6 burns c (the tracker's `spend_c`); X_f,c,start the most
    X_f,c the stage has shown, as before; a pollutant that dilutes the centre (iron sinking in, helium painted on) adds only what
    burned meanwhile, fuel painted on adds nothing until it burns; the clock's dump carries each fuel stage's last X_f,c and
    spending (one written before reads them off φ, no spending). G-AGE gains a case: the Sun-like preset with iron painted onto
    its main-sequence centre (scenes/age_iron.json, at X_H,c first under 0.72) for 7,000 steps — the iron lowers X_H,c ≥ 0.05,
    and from its first main-sequence tick no summary adds over 10 × its visit's median; plant `age-burn-unbounded` (the fall
    unbounded: the abundance clock)** — amended in place in §1.10.4 and §5.4 · measured at M0-TW's walk 1 (reports/walk1.md
    TW-W13): a Sun-like at 467 million years with iron painted beside it read 6.38 billion years ≈ 2 min later; by M0-D256 on
    laserax-ai's RTX 5090, 2026-12-11 (logs/M0-D256.age_iron.log, M0-D256.age_iron.redarm.log): the iron lowers X_H,c 0.204 at
    step ≈ 4,976 and the age goes 2.88 → 3.57 × 10⁸ years over the 64 ticks after it, worst 5.4 × its visit's median; the
    abundance clock (the plant) jumps 1,340 × there, 3.0 × 10⁸ → 1.40 × 10⁹ years — the lead at M0-TW, 2026-12-11: «Count
    burned fuel (Recommended)», shown as «The clock advances by what the reactions actually burned, so pollution doesn't age
    the star. G-AGE gains an iron-into-the-core case.» (what «burned» is measured from — the fall bounded by the reactions'
    spending at c — declared by M0-D256).
  - [M0-D257] §1.10.2's «T_H ↔ 1.571 × 10⁷ K (SP-E9, the Sun's centre)» and «above T_Si the O–Si segment extended» as the
    readouts show it, §2.11's schema and item 6, §4.12's temperature format and §5.4's G-READ · **«the Sun's centre»
    1.571 × 10⁷ K is anchored at the Sun-like preset's central temperature at X_H,c = 0.35 — a calibration key `t_core_sun_sb`
    beside `t_eff_sun_sb`, measured at the same frame of the same life (summary.json's `at_x_h` gains `t_c`); T_H stays the
    rates' constant and is no longer an anchor (the eight: T_floor, t_eff_sun_sb, t_core_sun_sb, T_He … T_Si, strictly
    increasing or calibration exits 6); `calibrate --only t_core_sun_sb` runs the Sun-like life at the file's
    `preset_mass_sb.sun` only to that frame and writes that key alone. The readouts and the inspector cap a translated
    temperature above T_Si's 3.3 × 10⁹ K as `units.kelvin_over` with the cap as a legend tick reads it — «over 3.3 billion K»;
    the map stays extended above T_Si for its inverse and the colours, and a setting (Glow's S, the Heat range) is never
    capped. G-READ gains two cases (the core anchor; the cap at T_Si), `formats` one (the cap's text); plants
    `core-anchor-t-h` (the anchor back on T_H) and `reading-uncapped` (the cap removed)** — amended in place in §1.10.2, §2.11,
    §4.1's strings block, §4.12 and §5.4 · measured at M0-TW's walk 1 (reports/walk1.md TW-W8, TW-W20, TW-W30): the Sun-like's
    core read 1.4–1.5 million K early in its main sequence and 21.3 million K at 6.79 billion years; the Giant's «burning
    silicon» core 252 and 1,290 billion K — the lead at M0-TW, 2026-12-11: «Re-anchor at 0.35 + cap (Recommended)», shown as
    «… with the anchor taken at central hydrogen 0.35, and the scale capped above T_Si» (after «Re-anchor and cap
    (Recommended)», shown as «Calibrate the Sun-like's main-sequence core to 15.7 million K, and stop the scale growing above
    T_Si (shown as «over 3.3 billion K»)»); the wording «over 3.3 billion K» the lead's example, the template M0-D257's.
  - [M0-D261] §0.5 [M0-D255]'s «The observers still watch steps (§1.9): the star readout catches up at the next step» and
    §1.9.1's «after each frame's last step» · **while paused, a frame whose edits land (`Step::apply_edits`) also records a
    frame with no step (`Step::encode_edit_frame`): the block summary of the edited state, read back as a report that runs
    no step — `steps_run` 0, nothing advanced, no latch cut, the sim time and the steps begun unchanged — and never waited
    for by the edits after it (it ends no step). The star readout alone takes it (ui::banner `Frames`, `Stars::refresh`):
    the objects of the edited state, ids by §1.9.2's rule, each keeping the powers its id had (L, L_g, L_nuc, L_ν and the
    dominant group's core and envelope — a frame of no sim time has none) — so a drop reads «Gas cloud», its mass and fate,
    and a Clear «No star yet», in that frame. Nothing that counts time moves: §1.9.3's stages and their 3-result hold, §1.10's
    ages, §1.9.5's remnant holds, the sim time and the clock; the slow-down's observers (`Watch`, §1.9.4's events) still watch
    steps alone. `ui_star` gains three cases, `edits` one; plants `star-paused-edit-unread` (the frame read by no observer)
    and `edit-frame-waited` (the frame with no step waited for)** · measured at M0-TW's walk 2 (reports/walk2.md TW2-W3):
    paused at step 848, a Sun-like drop read «No star yet. Paint gas or drop a star.» beside the cloud until one Step; after
    the fix on linux-pc's RTX 5090 (logs/M0-D261.window.log): paused at step 231, the drop read «Gas cloud · Mass: 1.00 Suns ·
    Fate: white dwarf · Age: 0.00 milliseconds» at once and 2 s later, a Clear «No star yet», the step 231 and the sim time
    unchanged throughout — the lead at M0-TW, 2026-12-13: «Show it at once (Recommended)», shown as «The paused edit also
    refreshes the Star panel, so a drop reads «Gas cloud · 1.00 Suns» and a Clear reads «No star yet» right away, with time
    still frozen.»
  - [M0-D262] §1.12's «each frame the button is held adds ΔΣ = `paint_sigma`» and «multiplies ε_th by `heat_factor` /
    `cool_factor` per frame held», and §2.7's «per frame held» for the three · **per 1/60 s held: a held tool's edit stands
    for a share of the hold, in 1/60-s frames — the Brush adds `paint_sigma` × share, Heat and Cool multiply ε_th by
    `heat_factor` / `cool_factor` raised to share (a share of 1 keeps the old bits: §2.12.5's `frames` and every script's
    `paint` stay one 1/60-s frame each, never the wall clock). The window gives each drawn frame its share (`left::Hold`): a
    press's first frame 1 (a tap is one 60-Hz frame at any rate), each later frame its wall-clock Δ since the last × 60, at
    most 0.1 s (`HOLD_STALL_S`, a stall), a share the engine's full queue refused owed to the next frame; a release ends the
    press. The engine: `Step::queue_held(queue, edit, share)` (record word 5, edit.wgsl `W_SHARE`); `queue_edit` is share 1.
    The Eraser, a drop and Clear ignore it. `ui_tools` gains two cases, `edits` one; plants `tools-hold-per-frame` (one share
    per frame drawn) and `edit-share-ignored` (the factor once per record)** · measured at M0-TW's walk 2 (reports/walk2.md
    TW2-W4): paused at ≈ 390 fps, Heat held 0.25 s read «over 3.3 billion K»; after the fix on linux-pc's RTX 5090 (private
    Xvfb, logs/M0-D262.verify3.log), a Hydrogen cell at 725 K (sandbox T 2.00) held 1 s under Heat read 3.57–3.69 million K
    (sandbox ×19.6–19.8 = 1.05^61, the 1.01-s hold and the press's first frame) at 174–345 fps alike — the readout's kelvins
    are §1.10.2's log-linear map, never ×18.7 of 725 K — the lead at M0-TW, 2026-12-13: «Per second held (Recommended)»,
    shown as «Strength scales with how long you hold (×1.05 per 1/60 s), so a tap does the same on a 60 Hz and a 240 Hz
    screen.»
  - [M0-D263] §4.2's Centre «Under the world, 8 px below it … the **legend**» and its marks' places as M0-D250 built them (the
    title stepping right of a triangle in its row, a label right of its triangle, else left, else right of the title), §4.11's
    legend row «44 px strip, 8 px under the world» and §0.5 [M0-D204]'s «the 8 px gap, the 44 px legend» · **fixed places: the
    strip's text row (14 px, the 12 px font's line) holds the title at the strip's left edge always, `legend.white`'s label
    16 px after the title, `legend.cursor`'s in a slot at the row's right end sized for the widest the view reads (8.88 × 10^k
    over its decades), its left edge fixed; the triangles hang in a mark row of their own under the text row and only they
    move — no triangle meets a glyph anywhere on the bar, no text moves with the pointer or S. The strip is 50 px from 2 px
    under the world: 72 px under it in all, as before, so the world's place and §1.11's scale are unchanged (`legend::GAP`,
    `STRIP_HEIGHT`, `TEXT_ROW`, `text_places`, `top_row`). `ui_legend` 27 → 28 cases; plants `legend-title-under-triangle`
    re-cut (the mark row back in the text row), `legend-label-follows-mark` (the cursor's label right of its triangle) and
    `legend-label-over-title` re-cut** · measured at M0-TW's walk 2 (reports/walk2.md TW2-W7): hovering any cell moved the
    title 226 px (x 440 → ≈ 666), «Full brightness at 3,000 K» stood 212 px from its ▼ with the title between them — the
    lead at M0-TW, 2026-12-13: «Fixed places (Recommended)», shown as «The title stays put on the left, each label has a
    fixed slot (for example the cursor's at the right end), and only the triangles move.»; the builder's slot for S's label
    is after the title, not the scribe's «just left of» the cursor's (both fixed; S's text then reads with the title it sets).
  - [M0-D264] §4.1's strings block (`status.line` alone, no `units.hours` or `units.minutes`), §4.12's «days (1 year =
    365.25 days), seconds, milliseconds» and «**fps** and **steps per frame:** integers», §4.2's `legend.cursor` «with the
    inspector's temperature» as format.rs built it (on `temperature`, not M0-D257's `reading`) and §4.6's cell lines with no
    wrap rule · **`status.line_one_step` = "{adapter} · {fps} fps · {steps} step per frame · {width} × {height} cells" when the
    steps per frame read 1 («1 step per frame»; 0 and 2 stay plural); the age ladder gains hours and minutes between days and
    seconds, `units.hours` = "{value} hours", `units.minutes` = "{value} minutes", picked after rounding as the others («7.20
    hours»); the legend's cursor label is the inspector's capped reading («Cursor: over 3.3 billion K»); an inspector line
    wraps between its readings only — after the mix's `·`, before a parenthesised reading — every other space drawn U+00A0
    (`right::drawn_line`), the view model's texts unchanged. `formats` 18 → 21 cases, `ui_inspect` 9 → 10; plants
    `format-legend-uncapped`, `format-steps-plural`, `format-age-no-hours` and `inspect-reading-split`** — amended in place in
    §4.1's strings block, §4.2, §4.6 and §4.12 · measured at M0-TW's walk 2 (reports/walk2.md TW2-W8, W10, W11, W27):
    «1 steps per frame» at ×1; «Cursor: 81.3 billion K» beside «Temperature: over 3.3 billion K» over the Giant's silicon core
    (step 7,510); «1 s ≈ 26,000 seconds» on the Giant's late stages; «… · Carbon» / «0.920%» and «(Mach» / «1.86e-6)» at the
    panel's edge — the lead at M0-TW, 2026-12-13: «All four in one D (Recommended)», shown as «One text block: the legend
    cursor capped like the inspector, «1 step per frame», minutes and hours in the rate line, and a label never split from
    its number.»
  - [M0-D265] §1.8.5's «core collapse (the latch) → ×0.1» as [M0-D252] reads it (every cut sets ×0.1 and shows
    `banner.iron_breakup`) and §0.5 [M0-D92]'s «the game's slow-down still fires on any N_Fe rate» · **the latch's iron
    slow-down comes once per star: a cut belongs to the objects the Tracker reads absorbing power into N_Fe over the cut
    frame (L_N < 0, §1.9.2 — P6 books N_Fe's heat where it sets the flag), else, for the sink P3 formed, to the objects
    holding a sink, else to no object, booked once as one more star's; it sets ×0.1 and shows `banner.iron_breakup` only
    when it belongs to an object no earlier cut of the world did (`sr_physics::time::IronCuts`, ui/banner.rs `Feed::cut`,
    bench.rs's `Feed` alike); a later cut on the same star neither slows nor shows; a new object gets its own once; a Clear
    starts the book again; the latch itself unchanged — its flag, arming, re-arming and the frame it stops (the stopped
    steps never owed, §1.8.3) — and the Tracker's core collapse and supernova still slow as §1.8.5 and [M0-D252] give
    them. `ui_banner` 19 → 22 cases, `time_control` 24 → 26; plant `banner-iron-every-cut`** · measured at M0-TW's walk
    2 (reports/walk2.md TW2-W28, W19): the clean Sun-like at Max cut nine times at its 10-K iron core (steps 173,817 …
    177,033, sim 1,858.9 → 1,878.1) and became a white dwarf with no collapse; the Massive cut under «Supernova» (23,992)
    and «Neutron star» (26,820) — the lead at M0-TW, 2026-12-13: «Once per star (Recommended)», shown as «The iron
    slow-down hits a star once; later iron cuts on the same star pass silently. Core collapse and supernova still slow the
    game.»
  - [M0-D268] §1.10.2's «Every displayed temperature uses it (readouts, inspector, colours)», §1.10.3's «then translated»
    and §4.6's `star.mass` = "Mass: {mass}" · **«Mass» adds the share of its cloud the star still holds: `star.mass` =
    "Mass: {mass} · {share}% of its cloud", {share} = 100 × M ÷ the most M the selected object has held since its id was
    given (§1.9.2's M, kept per id from the first frame that read it, an edit's frame included; a gone id's peak goes
    with it; a new id starts at its own M), at §4.12's mix-percentage digits («97.8% of its cloud»); §1.10.1's ladder, the
    fate and the presets unchanged. The surface reads on its own scale: `star.surface` = 5,772 K × T_eff ÷
    `t_eff_sun_sb`, Stefan-proportional through the Sun anchor, not §1.10.2's T_eff–core segment, under 10 K 10 K
    (`Translations::surface_kelvin`); the inspector, the colours and `star.core` keep §1.10.2. `readouts` 11 → 12 cases,
    `ui_star` 17 → 18; plant `star-share-first-mass`, `star-paused-edit-unread` re-cut on banner.rs as it reads** ·
    measured by M0-D266 (linux-pc, RTX 5090; tasks/M0-D266.md § Verdict): the clean Sun-like's «Mass» 0.950 → 0.693 Suns
    over its main sequence while it kept 97.8 % of its mass (§1.10.1's M_ign–M_Ch slope 14.5 in log-log), 0.050 Suns as a
    white dwarf at 81.3 %; «Surface» 4,600 → 38,500 K at a flat R as L rose ×9.2 (the T_eff–core segment's slope 5.38),
    46,000 → 329,000 K as a «Red giant» — the lead at M0-D266, 2026-12-14: «Add «% of its cloud» (Recommended)», shown as
    «Keep §1.10.1's ladder (the fate and the 15/40-Sun presets unchanged) and add the share of the drop the star still
    holds, e.g. «Mass: 0.69 Suns · 98 % of its cloud». Display only, cheap to reverse.»; «T_eff on its own scale
    (Recommended)», shown as «Translate T_eff as K = 5,772 × (T_eff_sb / t_eff_sun_sb), Stefan-proportional through the
    Sun anchor, not through the core's segment. […] Display only.» — the share written «97.8%» as the inspector's mix
    writes its percentages (§4.1's `inspect.mix_item`), and the main sequence's T_eff_sb 9.82 reads 4,750 K by that
    formula (the ruling's «4,450» is T_eff_sb 9.20's).
  - [M0-D267] §4.6's «Vacuum: `inspect.vacuum`» and its Star lines `star.surface` · `star.core` at every stage · **a cell
    whose centre is within a sink's accretion radius (§2.6: max(2 cells, 2GM_s/c_sb²)) reads `inspect.black_hole` =
    "Black hole · {mass}" alone, whatever the cell holds, {mass} the sink's own M_s through §1.10.1's ladder — the nearest
    sink where two hold the cell, the sinks those of the last frame read back —, and every other cell reads as before; at
    the stage Black hole the Star panel has no `star.surface` and no `star.core` line, every other stage keeps both.
    `ui_inspect` 10 → 11 cases, `ui_star` 18 → 19; plants `inspect-hole-unnamed`, `star-hole-surface`** · measured in
    M0-TW's walk 2 (linux-pc, RTX 5090; reports/walk2.md TW2-W25): over the Giant's hole the inspector read «Empty space»
    beside «Black hole · Mass: 15.9 Suns · Surface: 4,830 K · Core: 25,200 K» — the sink holds the mass, its cell is vacuum —
    the lead at M0-TW, 2026-12-13: «Name the hole (Recommended)», shown as «The inspector over the hole reads «Black hole ·
    15.9 Suns», and the Star panel shows no Surface or Core for a black hole.» — while gas still rings the hole the Star
    panel's «Mass» is the object's, gas and sink (§1.9.2), and may read above the inspector's.
  - [M0-D270] §1.12's Brush «each frame the button is held adds ΔΣ = `paint_sigma` (§2.7) of the selected element» in every
    cell of the disk alike · **the paint fades out over the brush's last cells: ΔΣ = `paint_sigma` × share ([M0-D262]) × e,
    e = clamp((r + ½ − d) / w, 0, 1), d the cell's distance from the brush's centre and r the radius, in cells,
    w = min(3, (r + 1)/2) — inside the same disk d ≤ r, at T = `paint_t`, at rest, mixed by mass as before. The Eraser, Heat,
    Cool and the preset drop act on the whole disk or cloud as they did. The 3 is edit.wgsl's `PAINT_FADE`, not a
    physics.json key (`physics_hash` and the calibration stand). One dab keeps 60 % of the hard disk's mass at r 1, 67.9 % at
    r 4, 77.7 % at r 8, 90.0 % at r 20, 94.9 % at r 40; overlapping dabs lose less. scenes/touch_paint.json's frames 43 → 45
    (its painted mass −0.7 %). `edits` 24 → 25 cases; plant `edit-hard-edge`** · measured: walk 2's radius-8 hydrogen stroke,
    painted at 725 K, read 1,380–1,410 K at its rim seven steps later (reports/walk2.md TW2-W14) — where dense gas ends in
    vacuum within one cell, P4's fluxes turn its cold energy into heat (tasks/M0-D269.md § The stroke); on the GPU (linux-pc,
    RTX 5090, five dabs at Σ 0.36, 10 cells apart) the hottest cell 4.73 → 2.07 sb at step 1 and 3.26 → 2.22 at step 7, the
    paint landing at 2.00 — the lead at M0-D269, 2026-12-15: «Soften the brush's edge (Recommended)», shown as «The paint
    fades out over the brush's last 3 cells. Measured on the CPU reference: the peak drops from about 1,340 K to 760 K. A
    radius-8 stroke lays down about 15 % less gas. Small change to the brush only; star lives without painting do not
    change.» — a radius-2 brush has no room to fade and still warms (the twin: 3.58 → 2.87 sb).
  - [M0-D273] §2.7's hold test «it holds no iron, ~~X_Fe = 0~~ [M0-D170] X_Fe < 10⁻³ … or, [M0-R13], it is neutron-rich» and
    its release «X_Fe ≥ 10⁻³ [M0-D71f] with X_n < 0.5», as [M0-D71f], [M0-D170] and [M0-T130] kept them · **a cell holding iron,
    X_Fe ≥ 10⁻³ with X_n < 0.5, is held on the same Σ and ε_th test while its r ≤ 24 mass is under m_ch_sb (§2.11 item 1,
    3,216.42 on the shipped physics; the twin's `floors::m_ch_sb`, floors.wgsl's `Hold.m_ch`, the uniform 16 → 32 bytes), and
    released once that mass reaches m_ch_sb; every other cell gated by m_tov_sb as before; σ_hold, η_hold, r_hold, the trace,
    the walls and the booking unchanged; physics.json and the assets' physics hash unchanged, the physics itself changed.
    `held_core` 27 → 29 cases (item 1 now held on both sides; six iron probes on the twin and the GPU); plants
    `hold-iron-refused`, `hold-iron-ungated`; `hold-iron-gate`, `hold-iron-exact` and `hold-iron-half` re-anchored to the
    new rule** · measured by M0-D271 (linux-pc, RTX 5090 dumps and the twin, tasks/M0-D271.md): the clean Sun-like's remnant is
    61–69 % iron, never held (0 cells in every dump), so P4 beyond the adiabat drains its coldest dense cells (−30 to −640 per
    t.u.), the floor refills them from step ~161,000, the centre reaches T_floor at 165,000 and the white dwarf reads «Core:
    10.0 K» (walk 3, TW3-W15); the twin with the iron gate dropped held the centre at T 135–176 with no cell at the floor —
    the lead at M0-D271, 2026-12-15: «Hold iron under M_ch (Recommended)», shown as «§2.7's hold also takes iron cells while
    the cell's r ≤ 24 mass is under m_ch_sb (3,216), the way neutron cells are gated by m_tov_sb. The white dwarf is held warm
    and cools through P5. A core over M_ch stays free for N_Fe and collapse, so M0-D71f's frozen cores are not reopened.
    Contract §2.7 changes, on twin and GPU P8, plus a test.» — the Massive's and the Giant's collapse on the new hold is
    `stages`' to read (M0-D273's Verify 4, the lead's run).
  - [M0-D272] §4.12's «**Mass:** 3 significant digits, `units.suns`» with no floor and no notation, and §4.1's strings block
    (`units.suns` alone) · **a mass under 0.001 Suns, judged after rounding as the temperature's units are, reads
    `units.suns_under` = "under {value} Suns" with the floor as a tick reads it — «under 0.001 Suns» — wherever `format::mass`
    is read (the Star panel's «Mass», its share unchanged; the inspector's «Black hole · {mass}»); 0.0009996 Suns rounds to
    «0.00100 Suns», 0.001 Suns and up as before. `formats` 21 → 23 cases; plant `format-mass-no-floor`** — amended in place in
    §4.1's strings block and §4.12 · measured at M0-TW's walk 3 (reports/walk3.md TW3-W3, linux-pc, RTX 5090): paused, a 1-s
    iron dab read «Mass: 0.00000000000000000161 Suns · 100% of its cloud», wrapping its share onto a second row (x02); a quick
    hydrogen stroke «0.000000000000000000132 Suns» (x25), a slow one «0.0000000235 Suns» (x27) — the lead at M0-TW,
    2026-12-15: ««under 0.001 Suns» (Recommended)», shown as «Below 0.001 Suns the line reads «under 0.001 Suns», in words,
    like the kelvins' «over 3.3 billion K» cap.»
  - [M0-D279] §2.3.4 [M0-TG2]'s «The free cell keeps its own slopes» at a held wall · **on a held face-neighbour's axis a free
    cell's slopes read its hydrostatic ghost in the held cell's place: its mirror one cell down the γ = 2 polytrope through
    it in hydrostatic balance, Σ_ghost = Σq, Π_ghost = Πq², q = 1 + Σ·max(g_n, 0)/(2Π) (g_n P2's g at the cell into the
    wall); the twin's `Prim::wall_ghost` in `Hydro::predicted`, hydro.wgsl's
    `wall_ghost` in `hancock` (a free cell inside the world); the wall's flux, the sticky rule, no work across the wall and
    the hold unchanged. `held_core` 29 → 31 cases (walk 4's dab on the twin and the GPU); plant `held-wall-unbalanced`** ·
    measured by M0-D279 (linux-pc, the twin and the RTX 5090, tasks/M0-D279.md): in walk 4's dab (M0-D274's repro) the free
    d = 6 cell's MC slope read the held core's Π 1,979 as its neighbour, so its wall face held Π 587 against its own 375 and
    its weight's 291. It stood at u ≈ +1.2 (wall +5.52, outer face −2.31, Σg −3.21 a step) until HLL's −S·Σu took the excess
    off, and its outer face, its Σ inverted across it (2.46 | 3.15), moved E without the mass (−2.68 a step): raw ε_th below
    0 in 28 of the 36 wall cells, P8's floor refilling them, 12,343 units in steps 50–305, the rim d 7–9 at 17–19 sb. With the
    ghost: floor_added over steps 50–305 1.57 on the twin and 1.58 on the GPU (12,343 and 12,339), the energy created 1.53 →
    2.39 (12,340), the rim 3.11 / 1.70 / 2.43 sb, its heat the outer gas's infall, paid; G-REST's M 900 disk 4.05 and 3.82
    as before. The linear form first built (Π + Σg_n, Σ on the adiabat, Σ·√(Π_ghost/Π)) fixed the dab but let the M 900
    disk's rim (Σg/Π ≈ 27, its scale height far under a cell) off the vacuum's cap on its slope: 652 of floor on the twin,
    645 on the GPU, against G-REST's 10; Σ·(Π_ghost/Π)^⅔ kept the disk and left the dab 582. The lead at
    M0-D274, 2026-12-17: «Balance the held wall (Recommended)»; at M0-D279, 2026-12-17: the rim ≤ 4 sb, «≤ 4 sb, print ring
    (Recommended)» ([M0-D288] the ring's hottest ≤ 10 sb in its place, §0.5 [M0-D288]), and the energy created ≤ 123, «≤ 123
    created (Recommended)», for the pick's «rim ≤ 2 sandbox units» and
    «within 1 % of radiated». The iron dab's wall cell (Σ 12 Fe; floor beside held 4,131 → 2,568) is a second mechanism,
    filed (M0-D280).
  - [M0-D280] §2.7 [M0-TG2]'s «A cell is held when Σ ≥ σ_hold and ε_th ≤ η_hold · ε_cold» for a free cell on a held
    core · **a free cell with a held face-neighbour (the mask as it stood), Σ ≥ ½σ_hold, whose pressure scale height
    Π/(Σ·g_n) is at most one cell (g_n the largest of P2's g into its held neighbours; Π of ε_th as the floor leaves it) is
    tested by the release's band, as if held — the cliff's foot joins the core; none without P2's g; the twin's
    `Floors::at_foot` in `hold_with` (the twin's step passes P2's field), floors.wgsl's `floor_cells` marking bit 1 of the
    cell's mask word, the hold reading it (P2's g bound to P8; no new dispatch). `held_core` 31 → 33 cases (the iron dab
    on the twin and the GPU); plant `hold-foot-off`** · measured by M0-D280 (linux-pc, the twin and the RTX 5090,
    tasks/M0-D280.md): in walk 4's dab painted in iron (M0-D274's repro, Fe) the wall cell d 7 (Σ 8.08, at rest, Π/(Σg)
    0.47 cell) stood under-held, −2.30 a step into the wall, which the sticky rule stopped; gravity's face work charged it
    −1.28 a step at its outer face for the mass HLL lifted up the cliff into d 8 (q +0.45 while d 8 fell at −0.72: HLL's
    diffusion across the inverted Σ jump, 4.41 | 3.77, and the Hancock step's thin outer face predicted moving out), its raw
    ε_th below 0 in 20 of the 40 wall cells, P8's floor refilling them — 2,297 over steps 50–305, the ring at 9.36 sb. No
    form beside the wall stood it at rest: the wall cell's face kick from its own Σ (3,383 over 0–305 against 2,568), its
    faces on its own polytrope with the cell-source kick (2,330: the wall balanced, the lift +0.59 left), HLLC at the
    wall cells' faces (4,725: d 7's face Π 46.5 over d 8's 18.8, the contact itself moving out), the face work's share
    passed to the other cell (86 beside held, 3,355 dense, the ring 14.4 sb). Held at the foot (q ≥ 1.5): floor_added over
    steps 50–305 11.14 on the twin, 11.17 on the GPU (0.88 beside held), energy created 11.13, the ring's hottest 2.976
    sb on both, 137 → 177 held; the H dab and the M 900 disk bit for bit as before (their wall cells' q ≤ 1.42, iron's cold
    wall cells 1.67–2.56). The held band alone (no scale-height test) held the H dab's d = 6 ring, painted cold at Σ
    9.9999, at step 1 and put its rim at 6.2 sb, past [M0-D279]'s 4. The lead at M0-D280, 2026-12-17: «Hold thin cold
    layers (Recommended)»; the iron case's bound «≤ 4 sb, as the H dab (Recommended)» on the ring's hottest, and the
    block's floor ≤ 1 % of today's (≤ 23).
  - [M0-D281] §1.6.2's N_Fe row (q −1.14 Q_H per unit mass converted, its heat taken whole) · **N_Fe draws its heat from ε_th
    only down to the hold's band, ε_th = η_hold · ε_cold of the fractions after the conversion: the heat taken is
    max(q ΔX_Fe, −max(ε_th' − η_hold ε_cold', 0)), ε_th' = E/Σ − ½|u|² − ε_cold'; the rest of the cost is neither taken nor
    booked (`nuclear.N` books what was drawn, so §2.9's invariant holds); the mass converted is the closed form's as before, a
    cell at or under the band draws nothing; with T pinned the heat is booked whole as before; the stop is the band itself (a
    stop 10⁻³ under it moved nothing: the burning after N_Fe in the same pass leaves the cell ≈ 0.4 % over); the twin's
    `React::burn`, react.wgsl's EXACT record (η_hold in ReactParams' last header word). `burn_cell` 20 → 22 cases (one iron
    cell past the gate at T_floor and at twice the band, twin and GPU), the closed-form cases' heat oracle max(q ΔX_n Σ, −E);
    plant `nfe-draws-past-band`** · measured by M0-D281 (linux-pc, the RTX 5090 and the twin, tasks/M0-D281.md): on M0-D275's
    Repro (the Massive from build/m0-d237's s_21000) the centre no longer touches P8's floor — it sits at the band (ε_th/ε_cold
    0.100, T 80–120) while it neutronizes; floor_added over 21,400–26,000 2.23 × 10⁷ → 6.70 × 10⁶ (30 %; 36 % on a second run,
    R22), what is left P4's pump below the adiabat on the free iron cells beside the centre (their disk over m_ch_sb, not
    held; react ≥ 0 on every floored dense cell, the twin's split), filed; `nuclear` over the window −1.52 × 10⁷ → −5.4 × 10⁵.
    The collapse is shallower first: Σ_c at core_collapse + 120 378 against 665 — the core squeezes to Σ 492 (21,490), bounces
    warm to Σ ≈ 380 for ~350 steps and collapses again to Σ 737 at 21,900 (X_n 0.66), held from 22,130 at T 85 (ε_th the band),
    3–8 cells held to 26,000. The lead at M0-D275, 2026-12-20: «Stop N_Fe at hold band»; at M0-D281, 2026-12-20: «Accept,
    stages decides», the floor bound read as N_Fe's share, «N_Fe's share, file a D», and burn_cell's closed-form oracle
    amended, «I amend the oracle».
  - [M0-D285] §2.3.4's «HLL fluxes with Davis wave speeds» and «species advected with the mass flux» · **Toro's HLLC: the
    same Davis speeds S_L, S_R; the contact speed s* = (Π_R − Π_L + m_L u_L − m_R u_R)/(m_L − m_R), m_K = Σ_K(S_K − u_K); K = L
    when s* ≥ 0, else R; F = F_K + S_K(U*_K − U_K), U*_K = m_K/(S_K − s*)·[1, s*, u_t,K, E_K/Σ_K + (s* − u_K)(s* + Π_K/m_K)]
    (supersonic faces F_L or F_R as before); a species flux is F_Σ · X_K (F_Σ has s*'s sign, so X_K is its upwind side):
    mass, species and energy cross a face together, side K's; on every face — free, the leave edge's (its clamp to outflow
    as before) and the held wall's, where against the mirror s* = 0 and the normal-momentum flux is HLL's Π + Σu_n² + S·Σu_n
    exactly (the wall's words stand); the twin's `Hydro::hll` and hydro.wgsl's `hll` (the name kept). `sod` 17 → 19 cases (a
    composition contact at rest, twin and GPU), plant `hll-for-hllc`** · measured by M0-D284 (reports/contact_flux.md) and
    M0-D285 (linux-pc, the RTX 5090 and the twin, tasks/M0-D285.md): under one Π, shell's contact (Σ 414, X_Fe 0.75, X_n 0.25 |
    Σ 264, X_Fe 0.32, X_Si 0.68) stays a step — the twin's X, Π and u unchanged to the bit after 1000 steps, the GPU's within
    1.7 × 10⁻⁵, 3.9 × 10⁻⁶, 4.7 × 10⁻⁷ c; HLL moved mass and energy across it while the species stayed and floored it alone
    (0.6–2.7 % of Π, 1 % c; M0-D282's mechanism); the Massive's life reaches iron_core (19,784) and collapses at 20,640; on
    M0-D275's Repro floor_added 21,100–21,600 2.75 × 10⁶ → 1.0 × 10⁵, 22,400–26,000 1.38 × 10⁶ → 5.47 × 10⁶ (M0-D286). held_core
    reads 29/4 on the build — disk_m900's floor 4.05 → 942 (bound 10), the walk's dab rim at d 9 2.43 → 6.86 sb (bound 4), twin
    and GPU alike, the held wall on HLL alone leaving 928: the free faces beside the held core, handed to M0-D286. The lead at
    M0-D284, 2026-12-20: «HLLC, filed as a D (Recommended)»; at M0-D285: «Close, hand to D286 (Recommended)».
  - [M0-D286] §0.5 [M0-D68]'s «D + c, or a gain, is shared by w_i = Σ_i/(Σ_i + Σ_j)» · **a gain is shared by Σ as before; what
    is left of a cost after the relative motion (D + c < 0) is shared by the two cells' heat above their floors at the step's
    start, A = Σ(ε_th − T_floor/μ) ≥ 0, w_i = A_i/(A_i + A_j), by Σ when both are 0; the twin's `face_work` (its cells' A
    computed once a step) and hydro.wgsl's `face_work` with `heat_at`; scope `face_work` (3 twin cases), plant
    `face-work-mass-share`** · measured by M0-D286 (linux-pc, the RTX 5090 and the twin, reports/face_work_share.md): on HLLC's
    trajectory the dense cold free cells beside the held core paid a D share 10–40× the heat they held, and the cost alone made
    the in-tree disk_m900's floor (942; dropped, −0.95); by heat the Repro's floor_added 21,100–26,000 7.52 × 10⁶ → 4.43 × 10⁶,
    the life's from s_20000 20,100–25,600 1.12 × 10⁷ → 1.80 × 10⁶, disk_m900 942 → 184, the energy invariant within 4 × 10⁻⁶
    |W| as before, jeans GO (J × 1.0000 — the relative motion paying first, §0.5 [M0-D68]'s objection to heat shares does not
    return); cap (¼ of A per face) 66 % and 49 %, the relative motion's whole kinetic energy 40 % and 54 % (its collapse 1,300
    steps later), one-sided shares 2–5× the floor, Σu·g (no D) +24.7 |W| over 5,000 steps. held_core stays 29/4: disk_m900 184
    (bound 10) and the dab's rim at d 9 6.62 sb (bound 4, not this term — 5.7–6.9 under every form), handed to M0-D287 and
    M0-D288. The lead at M0-D286, 2026-12-21: «Heat share + 2 Ds (Recommended)».
  - [M0-D287] §2.3.4's «HLLC fluxes» [M0-D285] and §0.5 [M0-D286]'s heat share, on the faces beside a held core · **a face is
    «near» when it is between two free cells and either has a held face-neighbour (four-neighbour: x ± 1, y ± 1); a near face
    whose normal velocities converge (u_n,L > u_n,R, the predicted face states, no threshold) takes HLL — mass, momentum and
    energy (S_R F_L − S_L F_R + S_L S_R (U_R − U_L))/(S_R − S_L), the species F_Σ · X of the upwind side — and any other face
    HLLC as before; a near face's cost rest (D + c < 0) is shared by Σ, w_i = Σ_i/(Σ_i + Σ_j), every other face's by heat as
    §0.5 [M0-D286]; the held wall's flux and the leave edge's unchanged; the twin's `beside` / `hll(…, near)` /
    `face_work(…, near)` and hydro.wgsl's `beside_held` / `hll(…, near)` / `face_work(…, near)`; scope `face_work` 3 → 5 twin
    cases, plants `near-hll-off`, `near-share-heat` (in `face_work` and `held_core`)** · measured by M0-D287 (linux-pc, the RTX
    5090 and the twin, reports/resting_disk_face_work.md): on disk_m900 the ring of free cells beside the held core stood at
    HLLC's stagnation (q ≈ 0) while the predictor's half kick claimed ½Δt(p_l + p_h)Δφ — Σ Δt q Δφ −72 against +8.90 × 10⁴ over
    the run, a cost on the worst faces in 9,000 of 9,000 steps, the heat share landing it on the thin corner cells P8 refilled;
    shares alone fixed it only by dropping §0.5 [M0-D68]'s relative motion (jeans J 0.865). On the build disk_m900 4.07 (twin)
    / 4.05 (GPU, which went non-finite at step 1,920 before), disk_m1800 −6.2 × 10⁻⁴; the Repro's floor_added 21,100–26,000
    4.43 × 10⁶ → 2.99 × 10⁶, the life's from s_20000 20,100–25,600 1.80 × 10⁶ → 3.10 × 10⁶ (the sum 98 %), the energy
    invariant within 2.3 × 10⁻⁶ |W|; jeans and sod bit for bit (no held core); HLL everywhere brought M0-D282's contact floor
    back (Repro 138–175 %). held_core 31/2: the dab's rim at d 9 6.41 sb (bound 4), M0-D288's. The lead at M0-D287,
    2026-12-21: «Near-core HLL + Σ (Recommended)».
  - [M0-D288] §0.5 [M0-D279]'s dab bound «the rim ≤ 4 sb» (the rim d 7–9 on the +x axis at step 305) · **held_core's two
    walk's-dab cases (twin and GPU) grade the ring's hottest gas cell, 6.5 ≤ d < 9.5 and Σ ≥ Σ_vac, at step 305 ≤ 10 sb; the
    rim d 7–9 is printed; the energy bounds (floor_added and created ≤ 123) and the iron dab's ring ≤ 4 sb unchanged; no
    physics changed** · measured by M0-D288 (linux-pc, the twin and the RTX 5090, reports/dab_rim_envelope.md): d 9 is the
    base of the fallback's shock-heated envelope — the gas the painted edge threw out (u +10 at step 25) falls back and stops
    at d 10 (u −5.45 → +0.35 over steps 121–195), P4 heating it +22.7 over steps 50–305 (HLL +0.08) and P5 carrying 8.8 of
    it into d 9 (HLL 0.7); P6 and P8 nothing, floor_added −1.72, created −1.02. HLL's diffusion had conducted that heat into
    the layer below and kept the envelope's base at d 10; HLLC keeps the contact at d 8½. The ring holds less heat under the
    tree than under HLL (U_th 1,297 against 1,476, ⟨T⟩_m 4.06 against 4.47, hottest 7.70 against 7.87); the axis's three
    cells read where the base lands (HLL on every converging face passes at k 0, fails at k 0.01). HLL on every converging
    face passes the dab and brings M0-D282's contact floor back at the collapse (the Repro's first 300 steps 2.30 × 10⁶
    against 4.4 × 10³, 149 % over 21,100–26,000). Ring's hottest: 7.696 (twin and GPU), HLL 7.874, 19.7 before M0-D279,
    19.2 / 19.3 with plant `held-wall-unbalanced`. The lead at M0-D288, 2026-12-21: «Ring's hottest ≤ 10 sb (Recommended)».
  - [M0-D290] §1.11's Glow bullet, «hot matter glows and a supernova flashes» on the bloom alone · **a supernova's light ring:
    the Glow view's composite adds white light peak · exp(−(d − r)² / 2w²) to each channel, d the cell centre's distance from
    the ring's centre, clamped to 1, after the bloom; started by each object's first `supernova` event (the slow-down's
    booking, `banner::Frames`, whatever the slow-down setting) at that object's centre c (the Tracker's), on the wall clock
    from the first frame drawn after the event is read back; with u = age / 1.2 s: r = 160 cells · (1 − (1 − u)²), w = 3 + 3u
    cells, peak = min(1, 2(1 − u)) — none before and from u = 1 on. Drawn in the world's image, so through the zoom; the Glow
    view only (the other views, the Glow cell image and headless frames byte for byte as before; none set, the glow byte for
    byte). Wall time, not sim time: a pause, the rung and the ×0.1 slow-down neither stop nor slow it; a second supernova
    replaces it, started anew at its own centre; a Clear removes it. render.rs `Ring`, `ring_at`, `RING_*`,
    `Renderer::set_ring`; glow.wgsl `ring`; scopes `glow` (3 cases), `blackbody` (1), `ui_banner` (2); plants
    `glow-ring-off`, `banner-ring-restamped`** · measured by M0-D276 (linux-pc, RTX 5090, tasks/M0-D276.md): every star cell
    is at 10⁵–10¹² K, so the Glow image follows Σ alone and a supernova, which raises T, changes neither brightness nor colour;
    the world's light flat across the event (Massive 8,954.5 → 8,956.0). By M0-D290 (linux-pc, RTX 5090, the window under a
    private Xvfb): the ring seen beyond both stars, the Massive r 12–40 → 40–80 → 80–120 → 120–170 at +0.0 / 0.19 / 0.41 /
    0.61 s, fading by +1.0 s, gone at +1.18 s; the Giant's past its disc (tasks/M0-D290.md). A start read at the read-back's
    time trailed by the frame before it — seconds while a capture's forced 256-step chunks ran — and ended the ring undrawn:
    the start is the drawing frame's. The lead at M0-D276, 2026-12-21: «Light ring (Recommended)» — «A ring of light drawn over
    the Glow image, expanding from the collapsed core for about 1 s of wall time, keyed to the supernova event.»
  - [M0-D277] §1.12's «inside the brush disk …, each frame the button is held adds» — the Brush, and the Eraser, Heat and
    Cool, which share the disk — read as one disk a frame at the pointer · **while the button is held, each frame's tool
    covers its path: the cells within the radius r of the segment from the press's last landed cell to this frame's (a
    capsule; the distance d of [M0-D270]'s fade read from that segment); a press's first frame, a tap ([M0-D250]) and a still
    pointer a disk as before, bit for bit; a refused frame's path joins the next frame's; a release, or the pointer leaving
    the world, ends the press. The frame's share ([M0-D262]) is spread over the swept cells, never multiplied: a Paint, a Heat
    or a Cool stands for share × s, s = Σ_disk w / Σ_capsule w over the unclipped shapes, w the cell's fade e for a Paint and 1
    for Heat and Cool — so a Paint stroke's total ΔΣ is the still press's and the paint per real second held is unchanged;
    the Eraser takes the whole capsule. A script's `paint` stays one still disk a cell. `Step::queue_stroke(queue, edit,
    from, share)` (record words 6, 7: the stroke's start, its own cell for `queue_held`), `edit::stroke_spread`, edit.wgsl
    `swept_d2`; `left::Hold::stroke_from` / `landed`, desktop.rs `Sim::stroke`. `edits` 25 → 28 cases, `ui_tools` 20 → 21;
    plants `edit-stroke-disk-only`, `tools-stroke-from-pointer`** · measured at M0-TW's walk 4 (reports/walk4.md TW4-W5;
    linux-pc, RTX 5090, paused at 120 fps, hydrogen, size 8, xdotool): 365 px/s a continuous band, 1,806 px/s 22 discs in 16
    runs with 3–15 px gaps, 3,302 px/s 12 isolated discs — at 60 fps a radius-8 stroke broke above ≈ 1,000 px/s. By M0-D277
    (linux-pc, RTX 5090): a two-frame radius-8 stroke 60 cells apart swept 1,160 cells, none unpainted, s = 0.154, its swept
    frame's paint 3.062567 against the still press's 3.062567; a still press's planes and booking the same bits before and
    after the change (fingerprint 1c9411bece61162a). The lead at M0-TW, 2026-12-16: «Join the discs in M0 (Recommended)» —
    «A small D: each frame paints along the segment from last frame's cell to this one (a contract line for §1.12's «each
    frame»). Walk 5 checks a fast flick.»
  - [M0-D278] §4.2's `legend.cursor` «with the inspector's temperature … or density; none over vacuum, outside the world or in
    the Element view», read on the cell's own reply inside a sink's accretion radius · **no cursor mark and no label where the
    inspector reads `inspect.black_hole` (§0.5 [M0-D267]: a cell whose centre is within a sink's accretion radius, the sinks
    of the last frame read back), whatever the cell's gas reads; every other cell as before. One test for both: legend.rs
    `cursor_reading` on ui::remnant `hole_at` over right.rs `Stars::holes`, desktop.rs `cursor_cell`. `ui_legend` 28 → 29
    cases; plant `legend-cursor-in-hole`** · measured at M0-TW's walk 4 (reports/walk4.md TW4-W18; linux-pc, RTX 5090, the
    Giant's black hole at z = 8): over its 8 gas cells the legend read «Cursor: 12,400–22,100 K» beside the inspector's
    «Black hole · 13.8 Suns»; probe_1 the same at 13.2 million K beside «Black hole · 8.94 Suns». The lead at M0-TW,
    2026-12-16: «No reading inside the hole (Recommended)» — «A small D: the legend shows no cursor mark where the inspector
    shows the black hole, as it already does over vacuum.»
  - [M0-D295] §0.5 [M0-D265]'s «else to no object, booked once as one more star's» (an unclaimed cut slowing the first time,
    whenever it comes) · **a cut no object claims (no L_N < 0, no sink) is booked to no object as before, but sets ×0.1 and
    shows `banner.iron_breakup` only when no earlier cut of the world was booked at all — after any star's own cut an
    unclaimed one never slows; claimed cuts unchanged (an object no earlier cut booked still slows); a Clear starts the book
    again; the latch, the core collapse and the supernova unchanged. Edge case, accepted: a second star whose first cut is
    clamped by [M0-D281]'s band gets no iron slow-down. `IronCuts::book` (host only; `Feed::cut` and bench.rs's `Feed`
    unchanged). `time_control` 26 → 27 cases (`an_unclaimed_cut_slows_only_as_the_worlds_first`; the sink-holder case's
    unclaimed tail now asserts no slow); plant `slowdown-unclaimed-after-star`** · measured by M0-D291 (linux-pc, RTX 5090,
    tasks/M0-D291.md): the Massive replayed from build/d285's s_19000 cut at 19,831 (L_N −1.05 × 10⁴ on id 1, fresh), 20,557,
    23,168, 25,129 and 26,144; at 23,168 and 26,144 the flag came only from cells where N_Fe moved mass at [M0-D281]'s band and
    drew no heat, so every L_N read 0, no sink stood, the cut was booked to no object and 23,168 slowed (walk 5: «iron is
    breaking up in the core» on the neutron star at ×0.1, reports/walk5.md TW5-W13). By M0-D295 (the same replay, the fix
    ported): both `fresh = false`, the cut steps unchanged. The lead at M0-D291, 2026-12-21: «Unclaimed slows first only
    (Recommended)», shown as «In time.rs, IronCuts::book: a cut no object claims slows only when no earlier cut was booked at
    all, so after a star's own cut an unclaimed one never slows. Host only: one case and a plant, plus a §0.5 line. Edge case:
    a second star whose first cut is band-clamped gets no iron slow-down.»
  - [M0-D296] §0.5 [M0-D287]'s «a near face's cost rest (D + c < 0) is shared by Σ, w_i = Σ_i/(Σ_i + Σ_j)» · **on a near face
    a cost's rest R = −(D + c) is shared by Σ with each cell paying at most its cap k_i = A_i + max(½Δt·p_i·Δφ, 0) — its heat
    above its floor at the step's start (§0.5 [M0-D286]'s A) plus what its own half-step momentum was credited on the face
    — the overflow to the other: the low cell pays clamp(w·R, R − k_h, k_l) while R ≤ k_l + k_h, else k_l + w(R − k_l −
    k_h), the high cell the rest of R; a gain and every face away from the core as before; the twin's `face_work(…, near)`
    and hydro.wgsl's `face_work(…, near)`; scope `face_work` 5 → 6 twin cases (`the_wedged_cold_cell_beside_a_held_core_
    keeps_its_heat` on M0-D292's measured face, `a_cost_beside_a_held_core_is_shared_by_mass_within_each_cells_heat`),
    plant `near-share-mass` (new), `near-share-heat` and `face-work-mass-share` re-cut** · measured by M0-D292 (linux-pc,
    the RTX 5090 and the twin, tasks/M0-D292.md): on [M0-D287]'s life a cold iron cell wedged between two held cells, its
    momentum zeroed by the sticky walls, paid w ≈ 0.77 of what its infalling neighbours' half-step momenta were credited
    (A 0 against their 2–3 × 10⁴), sat at T_floor in 19 of 26 dumps and took ~96 % of the world's floor rate. By M0-D296
    (linux-pc, the RTX 5090 and the twin, tasks/M0-D296.md): the lead's pick at M0-D292, «Heat first, then mass», brought
    the resting disk's thin ring cells back to the floor — disk_m900 87.9 twin / 89.3 GPU (bound 10; ¼ of A per face 88.2)
    — so the lead took the capped Σ share at M0-D296: disk_m900 4.05 twin and GPU, held_core 33/0, sod 19/0, jeans 6/0; the
    Repro crop's floor over 100 steps 1.96 × 10⁵ → 2.96 × 10³; the life from 23,700 to 28,400 1.46 × 10⁶ of floor against
    4.55 × 10⁶, the wedged cell held warm (T 100–160), no cell beside the core at T_floor. The lead at M0-D292, 2026-12-21:
    «Heat first, then mass (Recommended)»; at M0-D296, 2026-12-21: «Capped Σ share (Recommended)».
  - [M0-D293] §0.5 [M0-D277]'s «from the press's last landed cell to this frame's», «a press's first frame, a tap ([M0-D250])
    … a disk as before» and «a release … ends the press» · **a press covers its whole path, press point to release point: its
    first frame sweeps from the cell the button went down on, the frame it comes up in from the last landed cell to the cell
    it came up on, with that frame's share ([M0-D262]) — nothing when that is the last landed cell —, a press and its release
    in one frame from the one to the other, share 1. A still press and a tap at one point as before, bit for bit; the Brush,
    the Eraser, Heat and Cool alike; the pointer leaving the world still ends the press, and a press begun outside the world,
    or come back into it, starts at its own cell. `left::Button::of` (the press and the release read from the pass's own
    events), `left::Hold::stroke`, `left::Stroke`. `ui_tools` 21 → 25 cases; plants `tools-stroke-head-lost`,
    `tools-stroke-tail-lost`, `tools-stroke-from-pointer` re-cut** · measured at M0-TW's walk 5 (reports/walk5.md TW5-W2;
    linux-pc, RTX 5090, paused, hydrogen, size 8, xdotool): 720-px strokes with no pause at either end lost 20 px of their
    head at 1,830 px/s and 72 px of it, 112 px of their tail, at 8,596 px/s, a 4-ms flick painted nothing; the same strokes
    with a 50-ms pause at both ends painted whole. The lead at M0-TW, 2026-12-21: «Fix in M0 (Recommended)» — «A small D: the
    first frame sweeps from the press point and the release frame sweeps to the release point, so the whole path is painted.»
  - [M0-D297] §5.2 G-STAGES' sun row as [M0-T103] reads it, its he_shell required · **the sun's row reads (cloud), (collapsing),
    (protostar), main_sequence, (h_shell), he_core, (he_shell), (planetary_nebula), white_dwarf** — no other row, no stage of
    §1.9.3 and no physics touched; he_shell shown stays accepted · measured on linux-pc's RTX 5090: the Sun-like on M0-D296's tree
    (2026-12-21, logs/M0-D296.stages.log) shows collapsing 65, main_sequence 705, he_core 144,049, o_burn 151,249, si_burn
    153,585, iron_core 157,649, white_dwarf 169,457 and never he_shell, where M0-D281's (2026-12-20) showed it from 152,865; the
    centre's three largest shares, read every ~12 s in M0-TW's walks (logs/M0-TW.walk2.log … walk6.log): before M0-D285, on every
    read showing he_shell, iron 99.6–99.9 % and no second species; after M0-D285 … M0-D287, si_burn still shown up to iron_core,
    iron 97.4–98.0 % with oxygen 1.04–1.44 % (walk 5), iron 96.3–97.3 % with oxygen 1.45–1.95 % and silicon 0.6–0.8 % (walk 6),
    then iron 100 % at iron_core. Read, not measured: the centre burns that trace, so §1.9.3's si_burn row, above he_shell's, keeps
    matching; M0-D285 as the cause is read from the order of the lives, not bisected. A check loosened on the lead's word, at
    M0-TW, 2026-12-21: «Make it optional (Recommended)»; offered and not picked: «Measure the cause first», «Bring the stage back».
- **0.6 Arithmetic corrections:** none.
- **0.7 Words.** *cell* — one square of the ~~600 × 400~~ [M0-D203] 800 × 800 world (§2.8); *step* — one pass sequence P0–P9
  (§1.3.2); *rung* — a speed setting (§1.8); *object* — a connected body of gas (§1.9.2); *star* —
  the object a readout shows; *sandbox units* — §2.1; *real-equivalent* — a readout's translation
  to real astronomy (§1.10); *the box* — the active box (§1.3.3); *plant* — a red-arm patch (§5.0);
  *preset* — a ready-made cloud (§2.10); *t.u.* — one sandbox time unit.

## §1 Architecture & registries

### 1.1 Source layout — Rust workspace (the stack ruled at M0-R1: Rust + wgpu + winit + egui)
```
Cargo.toml             [workspace] members = ["crates/*"]; [workspace.dependencies] = the §1.2 table
Cargo.lock             committed
rust-toolchain.toml    channel "1.99.0"; components clippy, rustfmt;
                       targets x86_64-unknown-linux-gnu, wasm32-unknown-unknown
assets/                data embedded at compile time (include_str!), loaded and validated at start
  elements.json        §1.5 element registry
  reactions.json       §1.6 reaction registry
  physics.json         §2.1–§2.7 tunable constants
  calibration.json     §2.11 measured constants (written by `sandbox-reactions calibrate`)
crates/sr-physics/     no GPU: units, registries (load + validate), EOS, rate laws, time control (§1.8),
                       `reference` — the CPU f64 twin of every pass (§5's oracle), `observe` — the
                       tracker, stage classifier, readout translation and age clock (§1.9, §1.10)
crates/sr-engine/      wgpu: GPU state and passes (shaders in crates/sr-engine/shaders/*.wgsl), the box,
                       the latch, block summaries, rendering (views, glow), headless / bench / calibrate
crates/sr-app/         the game: eframe UI, tools, readouts, inspector, the status endpoint, the string
                       table (src/strings.rs, §4.1); bin `sandbox-reactions`; the wasm entry
web/                   index.html (the trunk entry), Trunk.toml, smoke.mjs (§6.2.3), package.json
                       (playwright-core); web/dist/ and node_modules/ git-ignored
scenes/                the test scenes of §5 (schema §2.12)
tests/plants/          one unified-diff patch per plant id (§5.0)
docs/agent/            §7
```
Dependencies point one way: sr-app → sr-engine → sr-physics. The step code (`sr_engine::step` and
every shader) never imports `sr_physics::observe`: labels watch, they never drive (I2; G-WATCH).

### 1.2 Approved dependencies — the dependency gate (Q5) — FROZEN
The lead, 2026-10-08 11:28 EDT: **"Approve the whole list (Recommended)"**; the full table with
licences, sources, costs and exit paths is reports/contract_rulings.md §2. Rust 1.99.0 (+ target
wasm32-unknown-unknown, clippy, rustfmt) · wgpu 30.0.1 · eframe 0.36.2 (egui, egui-wgpu,
egui-winit; winit 0.30.13) · bytemuck 1.25.2 · pollster 1.0.1 · serde 1.0.229 + serde_json 1.0.151 ·
png 0.18.1 · log 0.4.34 + env_logger 0.11.11 · wasm-bindgen 0.2.129 + wasm-bindgen-futures 0.4.79 +
web-sys 0.3.106 (+ js-sys) · console_error_panic_hook 0.1.7 · tools: trunk 0.21.14 (fetches
wasm-bindgen-cli 0.2.129 and wasm-opt) · playwright-core 1.64.0 (npm). Cargo.toml asks for the
approved minor (`wgpu = "30.0"`, `eframe = "0.36"`); a patch release within it needs no ask; any
other version or package is a new ask (PLAYBOOK §4 Rule 2). Transitive crates are held by G-LIC.
Features: eframe `wgpu`, `wayland`, `x11`, `default_fonts` (no `glow`, no `persistence`); wgpu's
native backends and `webgpu` only — no `webgl`, so a browser without WebGPU reaches the §4.9 page,
never a half-working WebGL2 path (Q4).

### 1.3 Modules and one simulation step
**1.3.1 Modules.** sr-engine: `state` (§2.2) · `grav` (§1.4) · `hydro` (§2.3) · `heat` (§2.4) ·
`react` (§1.6, §2.5) · `sinks` (§2.6) · `edges` (§2.8) · `boxfit` (§1.3.3) · `latch` (§1.8.5) ·
`summary` (§1.9.1) · `render` (§1.11) · `edit` (§1.12) · `ledger` (§2.9) · `headless`, `bench`,
`calibrate` (§3). sr-physics: `units`, `registry`, `eos`, `rates`, `time` (§1.8), `reference`,
`observe`.

**1.3.2 One step, in this order.** Each pass is a fixed dispatch sequence; no pass reads the wall
clock, the rung, the frame or a label.
| Pass | What it does |
|---|---|
| P0 edits | queued player edits (§1.12) applied at the step boundary; the box re-fit if an edit lands outside it; ledger entries |
| P1 Δt | Δt_n is the reduction P9 made at the end of step n−1 (step 0 reduces the initial state first) |
| P2 gravity | φ = K ∗ Σ_src over the box (§1.4.2), re-solved on the cadence of §1.4.4; sinks' potentials added (§1.4.3); g = −∇φ; [M0-D149] while the mask holds a cell, φ_pull and g_pull of all but the held cells beside them (§1.4.2) |
| P3 sinks | formation (at most one per step) and accretion, then the sinks' kick-drift (§2.6) |
| P4 hydro | [M0-D183] the half step's Σ_src, then P2's chains on it (φ_mid, g_mid, g_pull,mid; §1.4.2), then MUSCL-Hancock + HLL (§2.3) with the gravity source, the radiation force from the previous step's flux (§2.4.4), the edge ghosts (§2.8); escaped counters; [M0-TG2] a held cell (the mask the last P8 wrote, §2.7) left as it is behind reflecting walls, the momentum it is spared booked `held` (§2.3.4) |
| P5 heat | flux-limited diffusion stepped by RKL2 with s stages (§2.4); radiated energy counted; the flux field F kept for step n+1's P4 |
| P6 reactions | every enabled registry record and neutrino cooling, sub-cycled per cell (§2.5); the neutrino source field S_ν kept; the latch flag (§1.8.5) |
| P7 neutrino heating | the S_ν share deposited through a convolution kernel (§2.5.4); zero dispatches when ΣS_ν = 0 |
| P8 floors | vacuum reset, temperature floor, species renormalised; ledger floor terms (§2.7); [M0-TG2] then the hold's mask, which the next step's P4 reads — a newly held cell's momentum zeroed and booked `held` (§2.7) |
| P9 reductions | Δt_{n+1} (§2.3.3); the non-finite guard every 64 steps (§3.3, exit 5); the per-cell frame accumulators (§1.9.1) fed by P5–P7 |
After P9, at step indices ≡ 0 (mod 16): the box re-fit (§1.3.3) and the gravity cadence decision
(§1.4.4), both from the state alone.

**1.3.3 The active box (TW-R1 A2).** The bounding box of non-vacuum cells (Σ ≥ Σ_vac), grown by a
margin of 8 cells, rounded out to multiples of 8, clamped to the world. Every pass runs inside it
(plus its ghost cells); outside, cells are vacuum and static. The margin holds: 16 steps × the CFL
bound of 0.4 cells per step (§2.3.3) = 6.4 < 8, so matter cannot outrun the box between re-fits (my
arithmetic). Gravity's FFT size per axis: the smallest power of two ≥ 2 × the box size, at least 32;
the kernel's transform is cached per size.

**1.3.4 Determinism.** No floating-point atomics in a pass that writes the state or a value the
state depends on; reductions that feed the state (Δt, sink accretion, the box) use a fixed-order
tree; flags use u32 atomicOr / atomicMax (order-independent). Same adapter, driver, binary, scene and
step count ⇒ a bit-identical state (G-WARP). Block summaries and the ledger feed only observers.

### 1.4 Gravity
**1.4.1 The law (Q1) — FROZEN.** The lead, 2026-10-08 11:23 EDT: **"Real 3D pull, thin sheet
(Recommended)"**. The world is a razor-thin sheet in 3D space (SM M2 option B): every cell pulls
every other with the 3D law — potential −Gm/r, r measured in the plane — while gas pressure, heat
and light act in the plane only. Contraction heats (K5: T ∝ M/R in the sheet) and a cold core has a
ceiling mass (K9: the in-plane ultra-relativistic Fermi gas, Π ∝ Σ^{3/2}, is exactly critical) —
SM M2-B, my arithmetic there, checked by G-CORE. Free space in both edge modes: no image masses
(SM-E8). G = 1 (§2.1).

**1.4.2 Kernel.** φ(x) = Σ_y K(x − y) Σ_src(y), with Σ_src = Σ in non-vacuum cells and 0 in vacuum.
K(i, j) = −G / √(i² + j²) for (i, j) ≠ (0, 0); K(0, 0) = −G · 4 ln(1 + √2) = −3.525494 G — the
exact potential at a unit square's centre from its own uniform mass, ∫∫_{[−½,½]²} dA / r =
4 ln(1 + √2) (my arithmetic), not Plummer softening (SM-C1: softening ε = 0.5 doubled the force
error). Computed by a zero-padded FFT convolution over the box (Hockney–Eastwood, SM-E8), radix-2
sizes (§1.3.3). g = −∇φ by central differences. P4 adds the momentum source Σg and the energy source
Σu·g, time-centred on the predictor's half-step velocity. [M0-D183] The momentum source is Σ_src,mid·g_mid and the energy source
§0.5 [M0-D64]/[M0-D68]'s face work [M0-D286] (a cost's rest shared by heat, §0.5 [M0-D286]; [M0-D287] by Σ on a face with a free cell beside a held core on either side, §0.5 [M0-D287]; [M0-D296] there each cell at most its heat plus its own claim, the overflow to the other, §0.5 [M0-D296]) across φ_mid: Σ_src,mid is ~~Σ_src at the predictor's half step~~ [M0-D192] ½(Σⁿ + Σⁿ⁺¹), the
midpoint of the step's own mass update by its HLL fluxes (§0.5 [M0-D192]) (its Σ where ≥ Σ_vac, else 0; a
held cell's own Σ), φ_mid = K ∗ Σ_src,mid plus the sinks' §1.4.3 as P2 added them, g_mid = −∇φ_mid — solved in P4 after the
predictor, so the masses that pull are the masses pulled and the pairs' pulls cancel — [M0-D194] what f32 leaves of their net,
~~Σ Δt·Σ_src,mid·g_mid over the free cells summed exactly,~~ [M0-D212] with all P4's update leaves of the momentum invariant —
T, the free cells' Σⁿ⁺¹u − Σⁿu, the held cells' spared and the faces' booked momentum, less the sinks' pull, summed exactly —
taken back each step from the densest free cell's momentum (§0.5 [M0-D194], [M0-D212]); P2's g still drives the predictor's half
kick and P9's Δt. [M0-TG2] A held cell (§2.3.4, §2.7) takes neither source,
its Σg·Δt booked `held` — [M0-D149] g there being g_pull = −∇φ_pull, φ_pull = K ∗ Σ_src with the held cells emptied plus
the sinks' §1.4.3, which P2 solves beside φ while the mask holds a cell ([M0-D183] at the half step: Σ_src,mid·g_pull,mid, the
same solve on Σ_src,mid in P4), so the core's own pull, which cancels over it,
is never booked —, and no gravitational work is done across a face between a held and a free cell: neither cell
takes §0.5 [M0-D64]'s ½Δt·p·Δφ share nor [M0-D68]'s D there, and the free cell keeps its Σg kick. [M0-D71f] No face
passes mass into a held cell (§2.3.4's walls, final), so no held face does work.

**1.4.3 Sinks** add −G M_s / √(r² + r_acc²) to φ (r from the sink's position, §2.6).

**1.4.4 Cadence (TW-R1 A3) — a lever, built only if M0-TG's budget needs it.** k ∈ {1, 4}: k = 4
only when, over the last 16 steps, no non-vacuum cell's Σ changed by more than 0.1 % and the latch
saw no neutronization or sink formation in the last 1.0 t.u.; decided at step ≡ 0 (mod 16) from the
state; otherwise k = 1. Guarded by G-CAD. [M0-TJ2] Not built in M0: k = 1 at every step — the cadence trades gravity's
accuracy for speed, which the lead's ruling leaves to a later milestone (§1.8.6, §0.5).

### 1.5 Element registry — `assets/elements.json`
Schema: `{"version": 1, "species": [{"key", "name", "symbol", "a", "z", "paintable", "color"}]}`;
the list order is the species id (0-based) and the element menu's order. M0's ten species — the
nine of SP §Elements (nickel left out, optional there; nitrogen left out: a temperature law stands
in for the CNO catalyst, SP) and neutron matter:

| id | key | name (§4.4) | A | Z | paintable | colour (§4.11) |
|---|---|---|---|---|---|---|
| 0 | H | Hydrogen | 1 | 1 | yes | #7FB2FF |
| 1 | He | Helium | 4 | 2 | yes | #FFE38A |
| 2 | C | Carbon | 12 | 6 | yes | #9E9E9E |
| 3 | O | Oxygen | 16 | 8 | yes | #6BE3C9 |
| 4 | Ne | Neon | 20 | 10 | yes | #FF6FAE |
| 5 | Mg | Magnesium | 24 | 12 | yes | #B58CFF |
| 6 | Si | Silicon | 28 | 14 | yes | #D8B27A |
| 7 | S | Sulfur | 32 | 16 | yes | #F2E14C |
| 8 | Fe | Iron | 56 | 26 | yes | #D9572B |
| 9 | n | Neutron matter | 1 | 0 | no | #FFFFFF |

Neutron matter is a species, not a state flag (D10): the neutronization record converts matter
into it, so mass is conserved per record and it advects like any species. Derived per cell, gas
fully ionized at every temperature (a declared simplification): 1/μ = Σ_i X_i (Z_i + 1)/A_i;
electrons per nucleon Y_e = Σ_i X_i Z_i/A_i; metals Z_met = 1 − X_H − X_He − X_n. A later element
is a new row, not new code (B22).

### 1.6 Reaction registry — `assets/reactions.json`: the one mechanism (B19)
**1.6.1 A record.** `{"id", "group", "inputs": [[key, share], …], "outputs": [[key, share], …],
"q_ratio", "rate": {"a", "orders": […], "terms": [[t_key, t_factor, nu, w], …], "t_thr_factor",
"gate": null | {"sigma_key", "p"}, "a_coef"}, "enabled", "standin"}`. Input shares sum to 1 and
output shares sum to 1 (mass conserved per record; checked at load). The specific conversion rate:

  ω = A · Σ^a · Π_i X_i^{n_i} · f(T) · g(Σ)
  f(T) = Σ_k w_k (T / T_k)^{ν_k} for T ≥ T_thr, else 0   (T_k = t_factor · the physics.json temperature named by t_key)
  g(Σ) = 1, or for a gated record ((Y_e Σ)/Σ_g − 1)^p when Y_e Σ > Σ_g, else 0

Each input i loses share_i · ω and each output gains share_o · ω (mass fraction per unit time); the
cell's thermal energy gains q · ω per unit mass, q = q_ratio · Q_H (q < 0 absorbs). The GPU may
tabulate f on 256 log-spaced temperatures if the interpolation error stays ≤ 10⁻⁴ relative (G-REF
holds it). Chemistry later adds records, never code (B23).

**1.6.2 M0's records** (q ratios fixed to nature's — K8, not tuned; A, T_k and ν are tuning within
§2.5's bounds):

| id | group | inputs → outputs | a; orders | f(T) terms (T_k, ν, w) | q_ratio | source |
|---|---|---|---|---|---|---|
| H_burn | H | H → He | 1; [2] | (T_H, 4, 1) + (~~1.15~~ [M0-D163] 1.6 T_H, 18, 1) | 1 | SP-E4: pp ν ≈ 4, CNO ν 13–23; SP-E10: pp and CNO equal at 18 MK against the Sun's 15.7 MK centre, ratio 1.15 (my arithmetic) |
| He_burn | He | He → C | 2; [3] | (T_He, 40, 1) | 1/10.8 | SP-E4, SP-E17 (ν ≈ 40, ∝ ρ²); SP-E1: "smaller by a factor 10 or more"; the ratio is my arithmetic from 3α's 7.275 MeV per 12 u (from memory — UNVERIFIED) against H's 6.29 × 10¹⁸ erg/g (SP-E1's φ = 0.007 × c²) |
| C_alpha | He | C 0.75 + He 0.25 → O | 1; [1, 1] | (T_He, 40, 1) | 1/14.6 | SM M5 (C + He → O); the ratio is my arithmetic from ¹²C(α,γ)¹⁶O's 7.16 MeV per 16 u (from memory — UNVERIFIED) |
| C_burn | C | C → Ne 0.8 + Mg 0.2 | 1; [2] | (T_C, 30, 1) | 1/15.7 | SP-E3 (4.0 × 10¹⁷ erg/g), K8 |
| Ne_burn | Ne | Ne → O 0.4 + Mg 0.6 | 1; [1] | (T_Ne, 30, 1) | 1/57 | SP-E3 (1.1 × 10¹⁷ erg/g) |
| O_burn | O | O → Si 0.7 + S 0.3 | 1; [2] | (T_O, 30, 1) | 1/12.6 | SP-E3 (5.0 × 10¹⁷ erg/g) |
| Mg_burn | O | Mg → Si | 1; [1] | (T_O, 30, 1) | 1/12.6 | SP-E3, Table 12.1's "O, Mg" fuel |
| Si_burn | Si | Si → Fe | 1; [1] | (T_Si, 30, 1) | 1/33 | SP-E3 (1.9 × 10¹⁷ erg/g), SP-E21 |
| S_burn | Si | S → Fe | 1; [1] | (T_Si, 30, 1) | 1/33 | SP-E3, the "Si, S" fuel |
| N_Fe | N | Fe → n | 0; [1] | f ≡ 1; gate Σ_g = Σ_N, p = 1 | −1.14 (K8, not tuned) [M0-T131]: §0.5 [M0-R13]'s ratio bound (the collapse's P4 heat ÷ N_Fe's in [7.5, 30]) is withdrawn for M0 — the ratio reads 0.08 here; the bound's window breaks the lives (§0.5 [M0-T131]); [M0-D281] its heat is drawn from ε_th only down to the hold's band, ε_th = η_hold · ε_cold (§2.7; ε_cold of the fractions after the conversion), the rest of the cost neither taken nor booked — the mass converted is the law's, a cell at or under the band draws nothing (§0.5 [M0-D281]) | SM-E24: an iron core's photodisintegration absorbs ~2 × 10⁵² erg ≈ 7.2 × 10¹⁸ erg/g for a ~1.4-Sun core, against H's 6.3 × 10¹⁸ (my arithmetic) |

Split-product shares (Ne 0.8 / Mg 0.2, O 0.4 / Mg 0.6, Si 0.7 / S 0.3) are opinion: they keep the
ladder's products (SP-E3) with mass conserved, and are not tuned. ν = 30 for C, Ne, O and Si is a
tuning default (K7: steep, values are tuning; ν ≥ 4 is the bound). T_thr_factor = 0.5 for every
burning record (no burning below half the reference temperature). A non-iron core heavier than the
cold ceiling heats by contraction (K5) until it burns onward to iron, so N_Fe is the only
neutronization record M0 needs; a measured run that shows a non-iron core collapsing without burning
is a D block, not a silent new record.

**1.6.3 Ignition order.** T_H < T_He < T_C < T_Ne ≤ T_O < T_Si (K6; Ne and O may tie). The real
15-Sun ratios (Si/H ≈ 94, SP-E3) cannot be kept: under the sheet's T ∝ M/R a core would have to
shrink 94-fold in radius between hydrogen and silicon burning, below one cell for any star that fits
the screen (my arithmetic) — so the sandbox squeezes the ratios (§2.5.1) and keeps the order
(G-ORDER).

**1.6.4 Stand-in laws (Q3) — FROZEN.** The lead, 2026-10-08 11:23 EDT: **"Yes, as a backup
(Recommended)"**. The sandbox's own mechanism runs first; each stand-in ships disabled — S1 as
`kappa_dust = 0`, S2 as f_dep's bound of 0.1 (§2.7) — and is enabled only by a PLAN amendment that
cites a measured failure of the primary mechanism at its bound (a later stand-in that is a registry
record carries `"standin": true` and ships `"enabled": false`):
- **S1 · dust-driven wind (the white-dwarf ending, B4).** Primary: the radiation force κΣF/c_sb on
  every cell (§2.4.4), gas opacity only. Stand-in: a dust opacity κ_dust · Z_met added to κ where
  T < T_dust — dust grains forming in cool giant envelopes "scattering and absorbing stellar photons
  and transferring their outward-directed momentum to the surrounding gas through collisions"
  (Höfner & Olofsson 2018, Astronomy and Astrophysics Review —
  https://research.chalmers.se/en/publication/500120, accessed 2026-10-08). Failure that enables it:
  the Sun-like preset, 20 τ_dyn after entering the helium-shell stage, has unbound less than 30 %
  of its envelope (the mass outside 2 R_core).
- **S2 · thermal bomb (the supernova ending, B5).** Primary: neutrino heating with share
  f_dep ≤ 0.1 (§2.5.4). Stand-in: f_dep raised up to 1.0 — all of the newborn neutron star's
  neutrino losses returned to the gas around it, a thermal bomb: "Thermal bombs are a widely used
  method to artificially trigger explosions of core-collapse supernovae" (Imasheva, Janka & Weiss,
  MNRAS, arXiv:2209.10989, 2022 — https://arxiv.org/abs/2209.10989, accessed 2026-10-08).
  Failure that enables it: the Massive preset forms neutron matter and, within 20 t.u., unbinds less
  than 50 % of its envelope at f_dep = 0.1.
- Both act only through the state (temperature, metals, neutron matter), never on a timer or a
  stage label (G-WATCH). Energy stays conserved: deposition never exceeds what the core emitted.

### 1.7 Solver registry
| Solver | Pass | Scheme | Stability limit | Oracles (§5) |
|---|---|---|---|---|
| gravity | P2 | FFT convolution (§1.4) | — (a source term) | G-GRAV1, G-GRAV2, G-COLL |
| hydro | P4 | MUSCL-Hancock, HLL fluxes, unsplit 2D (SM-E13) | CFL 0.4 and the gravity limit (§2.3.3) | G-SOD, G-VIR, G-JEANS |
| heat | P5 | flux-limited diffusion + RKL2 (SM-E18, SM-E19) | s from Δt (§2.4.3) | G-HEAT1, G-HEAT2, G-FLD |
| reactions | P6 | per-cell linearised implicit sub-cycles (SM M5) | ≤ 10 % ΔX and ≤ 5 % ΔT per sub-cycle | G-BURN, G-ORDER, G-THERMO |
| neutrino heating | P7 | FFT convolution with an energy cap (§2.5.4) | — | G-CONS |
| sinks | P3 | Federrath-style criteria, bound-gas accretion (SM-E28) | — | G-SINK |
| edges | P4, P5 | ghost cells, two modes (§2.8) | — | G-EDGE |
Every solver has a CPU f64 twin of the same scheme in `sr_physics::reference` (G-REF), and a scene
switch (§2.12) that turns it off for unit scenes.

### 1.8 Time control — `sr_physics::time`, pure logic (TW-R2 to TW-R4)
**1.8.1 ×1** = one sandbox time unit per wall second — about one dynamical time √(R³/GM) of the
settled Sun-like star (≈ 1.0 for M = 3351, R = 15, SM's worked example; my arithmetic) (D8).

**1.8.2 Rungs** [M0-TJ2]. The ladder ×0.1 · ×0.3 · ×1 · ×3 · ×10 · ×30 · ×100 · ×300 · ×1000, keeping the
rungs below TOP / 1.5 (all nine until a calibration exists), then **Max**, the top rung: as fast as the card
goes (§1.8.3, §1.8.6). TOP = `life_sun_sb` (calibration: sim time from dropping the Sun-like preset to its
white-dwarf stage) ÷ 10 s, rounded to two significant digits — the speed of a Sun-like life in ~10 s (B9),
which caps the numbered rungs and is never a rung itself. Keys 1…9 select the numbered rungs in order and
0 selects Max; + faster, − slower (§4.10). The game starts at ×1, running.

**1.8.3 A frame.** owed += rung / f_target (sandbox time owed this frame); N = min(N_max,
⌈owed / Δt_est⌉) steps, Δt_est the last Δt read back (≤ 2 frames late); owed −= the sim time
actually advanced (read back), owed ≥ −Δt_est. N_max = max(1, ⌊(1000 / f_target − R_reserve) / c_step⌋)
with c_step the 16-frame moving average of the GPU-timestamped cost per step and R_reserve the
calibration's `render_reserve_ms` (3.0 until the first drawing lot measures it — TW §3's
reservation, opinion there). When less than one step per frame is owed (slow motion), the renderer
draws the interpolation between the last two states with α = owed / Δt_est (TW-E4). [M0-TJ2] At Max
no sim time is owed: N = N_max in every frame, whatever sim time those steps advance.

**1.8.4 The cap is never silent** (TW-R2): when N_max binds in ≥ 30 of the last 60 frames, the
speed readout reads "Speed ×{rung} (running ×{actual})" (§4.3), actual = the sim time advanced over
the last 60 frames ÷ their wall time. [M0-TJ2] At Max the readout always shows it: `time.speed_max`,
"Speed max (running ×{actual})" (§4.3).

**1.8.5 Pause, step, the slow-down and its latch.** Pause stops stepping. Step: while paused, exactly
one step; while running, it pauses. The automatic slow-down (B11), setting "Slow down for big
events", on by default: ignition (§1.9.4) → ×1; core collapse (the latch) → ×0.1 [M0-D252: its banner names the iron breaking up; «core collapse» is the stage's] [M0-D265: once per star] [M0-D295: an unclaimed cut only as the world's first]; supernova
(§1.9.4) → ×0.1 — only ever slower, never faster; the rung stays where the slow-down put it until
the player changes it (no auto-return, D8), and the banner (§4.3) shows until then. The latch (a
u32 flag): set in P6 when any cell's N_Fe rate is > 0, and in P3 when a sink forms; armed when
neither happened in the last 1.0 t.u.; when an armed latch is set and the slow-down is on, a
controller dispatch zeroes every later indirect dispatch of that frame (TW-E16), so no further step
runs; the CPU then sets ×0.1 and the latch re-arms by the rule. With the setting off, steps run
through events at the chosen rung and the "running ×" readout shows any shortfall.

**1.8.6 The top rung at 30 frames a second (Q2) — FROZEN; the top speed as fast as the card goes —
FROZEN [M0-TJ2].** The lead, 2026-10-08 11:23 EDT: **"30 pictures/s at top speed (Recommended)"**; the lead,
2026-10-18, at M0-TJ2: **"we go as fast as the card goes. We dont compromise physics over performance for
now, maybe later in another milestone will we optimize further but not now, we do not block anything on
performance"**. f_target = 60 at every numbered rung and 30 at Max, the top speed; at Max the sim time per
wall second is what the card advances, shown by the readout (§1.8.4). No performance number stops the
build or holds a lot: G-FPS's frame times and G-TOP's life wall time are measured and reported, never
graded (§5.3). Shortcut jumps (TW R6), a fixed slower top speed and every lever that trades physics for
speed (the gravity cadence, §1.4.4) wait for a later milestone (reports/top_speed.md § Routed) — none is
ever a silent fallback.

**1.8.7 Time never touches the physics** (TW-R2): Δt is the CFL step computed from the state;
rungs, the latch, the frame rate and the 30-frames switch change only how many steps a frame runs
(G-WARP).

### 1.9 Observers — `sr_physics::observe`: they watch, never drive (I2)
**1.9.1 Block summary** (GPU, after each frame's last step, over the box): blocks of 4 × 4 cells;
per block: mass; Σx·m, Σy·m; momentum (x, y); kinetic, thermal and cold energy; the pressure
integral ∫Π dA; the ten species masses; Σm·φ; the max-Σ cell's index, Σ, T, X (ten) and
Π_cold / Π; and the per-cell frame
accumulators summed — radiated energy, nuclear energy by group (H, He, C, Ne, O, Si, N), neutrino
energy lost and deposited; unbound mass (cells with ½|u|² + ε_th + φ > 0); the sinks inside. Read
back asynchronously (≤ 2 frames late); the accumulators reset after each summary.

**1.9.2 Objects.** 8-connected blocks that hold a cell with Σ ≥ Σ_obj (§2.7); an object lighter than
1 % of the Sun-like preset is a wisp, not listed. Identity: an object inherits the id of the
previous frame's object with which it shares the most block mass (≥ 25 %), else it gets a new id;
on a merge the heavier id survives. Per object: M (gas + sinks); centre c (the max-Σ cell, or the
heaviest sink inside); R (the radius about c holding 90 % of M, from block masses); τ_dyn =
√(R³/GM); L (radiated ÷ the frame's sim time); L_g per group (L_N, neutronization, is an absorbed
power ≤ 0); L_nuc = the sum of the positive L_g; [M0-D169] q̇_c,g, each group's specific nuclear power at c itself,
Σ_r q_r ω_r(Σ_c, X_c, T_c, Y_e,c) over its enabled records (§1.6.1), 0 while T_c is under the group's ladder temperature (§2.5.1;
N_Fe as its law gives it; none for a lone sink); L_ν; Σ_c, T_c, X_c at c; degeneracy
d_c = Π_cold / Π at c; v_r (the mass-weighted radial velocity about c); U (thermal), K (kinetic),
P = ∫Π dA, W = ½Σmφ; M_unb; the
envelope mass (outside 2 R_core, R_core the radius where the group of the dominant burning stage
produces 90 % of its power); sink mass.

**1.9.3 Stages** — evaluated per object each summary; the first matching row wins; a stage other
than core collapse and supernova is displayed after 3 consecutive identical results. [M0-D227] Below iron_core the burning
stages are a ladder — main_sequence, h_shell, he_core, he_shell, c_burn, ne_burn, o_burn, si_burn — and one is not displayed
once a later one is: he_shell (a centre that burns nothing) may follow any of them and holds those below it; the raw stage
still reads every row (§0.5 [M0-D227], with [M0-D134]'s and [M0-D201]'s holds). Labels (§4.6)
follow the stage; "Supergiant" replaces "Red giant" for objects with M ≥ M_up (calibration).

| Stage id | Matches when | Fuel of φ (§1.10.4) |
|---|---|---|
| black_hole | a sink lies inside the object | remnant |
| neutron_star | X_n,c ≥ 0.5, \|v_r\| ≤ 0.05 √(GM/R), no sink | remnant |
| supernova | the object passed core_collapse within the last 20 t.u. and M_unb ≥ 0.1 M | — |
| core_collapse | N_Fe is converting matter (L_N < 0) [M0-D190] — or, once (no collapse passed), the object's X̄_n ≥ 0.5 whatever its mass (the [M0-D92] bound reads the first arm only) | — |
| white_dwarf | ignited, d_c ≥ 0.5, L_nuc < 0.01 L, M_unb < 0.05 M, ~~X_n,c < 0.5~~ [M0-D189] X̄_n < 0.5 (the free neutrons' mass fraction over the object's member blocks' gas, §1.9.2), [M0-D242] the centre's hydrogen burnt (X_H,c < 10⁻³, or ≤ 0.9 × the most X_H,c its centre has shown) | remnant |
| failed_star | never ignited, d_c ≥ 0.5, L_H < 0.01 L | remnant |
| planetary_nebula | ignited, d_c ≥ 0.5, L_nuc < 0.1 L, M_unb ≥ 0.05 M | — |
| iron_core | X_Fe,c ≥ 0.5 and ~~L_nuc < 0.1 L~~ [M0-D169] no fuel still burns at c (no group with q̇_c,g > 0 and one of its fuels at c ≥ 10⁻³) | — |
| si_burn · o_burn · ne_burn · c_burn | ~~that group is the largest L_g and ≥ 0.1 L_nuc~~ [M0-D169] that group is the largest q̇_c,g (what c itself burns, §1.9.2) and > 0, its fuel at c ≥ 10⁻³ | Si · O · Ne · C |
| he_core | L_He ≥ 0.1 L and Y_c ≥ 10⁻³ | He |
| he_shell | ignited, Y_c < 10⁻³, X_H,c < 10⁻³, no carbon burning | — |
| h_shell | ignited, X_H,c < 10⁻³, L_He < 0.1 L | — |
| main_sequence | L_H ≥ 0.5 L and X_H,c ≥ 10⁻³ | H |
| collapsing | never ignited and v_r ≤ −0.1 √(GM/R) | — |
| protostar | never ignited, \|v_r\| ≤ 0.05 √(GM/R) and 2P/\|W\| ≥ 0.8 (pressure-supported, near virial) | — |
| cloud | otherwise (a cold cloud at rest has 2P/\|W\| ≈ 0.2, §2.10 — [M0-D163] a preset up to M₀; a heavier one starts warmer, 2U_th/\|W\| up to 1 from √5 M₀, where it reads protostar from the drop) | — |
Collapsing precedes protostar on purpose: a cloud in free fall passes 2(U + K)/|W| = 1 halfway
down, so only the pressure integral and a small v_r mark a protostar (my arithmetic).

**1.9.4 Events.** *Ignition*: the object's `ignited` flag first turns on, at L_H ≥ 0.5 L (after
MIST's ZAMS criterion, TW-E7, relaxed from 99.9 % for a coarse sandbox star — opinion). *Core
collapse*: the latch (§1.8.5). *Supernova*: the stage supernova is entered. *Sink formed*: logged
only (the collapse latch covers its slow-down). Each fires once per object.

**1.9.5 Predicted ending** (B2 — RT17): from M in Suns (§1.10.1): below 0.08 failed star; below 8
white dwarf; below 25 supernova then neutron star; otherwise black hole. Within ±10 % in sandbox
mass of a calibrated threshold the readout names both, "(close call)". Once a remnant stage
(white_dwarf, neutron_star, black_hole, failed_star) has held for 10 t.u., the readout shows the
ending instead of the prediction.

**1.9.6 The selected star** is the object last right-clicked; by default, the heaviest object.

### 1.10 Real-equivalent readouts (B10, B31; D5)
Display functions only — the physics never reads them (G-WATCH).

**1.10.1 Mass → Suns.** Piecewise log-linear through four anchors, the sandbox side measured by
calibration: M_ign ↔ 0.08 Suns (SP-E10, SP-E11) · M_Ch ↔ 1.44 (SP-E12) · M_up ↔ 8 (SP-E3's
M_up ≈ 8; SP-E7) · M_BH ↔ 25 (SP-E5's "≳ 25 M⊙"; the "about 25+ Suns" the lead saw at M0-TI); the
end segments extended beyond. Monotonic, not additive (D5): the sandbox squeezes the mass ladder so
the heaviest preset fits the screen — under the sheet's virial T ∝ M/R, a star 40 times heavier
burning at a similar core temperature would be some 20 times wider (my arithmetic), which no
600 × 400 world holds beside a 15-cell Sun. Preset masses are the inverse translation of 1, 15 and
40 Suns (§2.10).

**1.10.2 Temperature → kelvins.** Piecewise log-linear through anchors: T_floor ↔ 10 K (molecular
clouds, 10–20 K — https://en.wikipedia.org/wiki/Interstellar_medium Table 1, accessed 2026-10-08) ·
the Sun-like preset's T_eff at X_H,c = 0.35 (calibration `t_eff_sun_sb`) ↔ 5,772 K (SP-E9) · ~~T_H ↔
1.571 × 10⁷ K~~ [M0-D257] the Sun-like preset's central temperature at X_H,c = 0.35 (calibration `t_core_sun_sb`) ↔
1.571 × 10⁷ K (SP-E9, the Sun's centre; T_H is the rates' constant, no anchor) · T_He ↔ 1.8 × 10⁸ K · T_C ↔ 8.3 × 10⁸ K · T_Ne ↔
1.6 × 10⁹ K · T_O ↔ 1.9 × 10⁹ K · T_Si ↔ 3.3 × 10⁹ K (SP-E3 Table 12.1, 15 Suns); above T_Si the
O–Si segment extended ([M0-D257] the readouts and the inspector cap the text there: «over 3.3 billion K», §4.12); below
T_floor, 10 K. Every displayed temperature uses it (readouts, inspector, colours) [M0-D268] but `star.surface`, on its own scale (§1.10.3). The sandbox side must increase strictly (calibration fails otherwise).

**1.10.3 Surface temperature** (D7): T_eff from L = 2πR σ T_eff⁴ with σ = a_r c_sb / 4 (SM M4),
then ~~translated~~ [M0-D268] read on its own scale: 5,772 K × T_eff ÷ `t_eff_sun_sb` (Stefan-proportional through the Sun
anchor), under 10 K 10 K.

**1.10.4 Age → years: a stage clock** (TW-R7; D8). Each summary: age += max(Δφ, 0) · τ_s(M_suns),
where φ is the current stage's progress ([M0-D228]: the shown stage's, save the burning stage the ladder holds the
display above, §0.5): for a stage with a fuel (§1.9.3), ~~φ = (X_f,c,start −
X_f,c) / (X_f,c,start − 10⁻³)~~ [M0-D256] Δφ = b / (X_f,c,start − 10⁻³) each frame, b the fall of X_f,c since the last frame
(each end floored at 10⁻³) bounded by the reactions' spending of the fuel at c × Δt (the larger of the frame's two ends; a
pollutant diluting the centre adds nothing, §0.5) (SP-E2's end of the main sequence at 10⁻³); for other stages,
φ = sandbox time in the stage ÷ that stage's calibrated sandbox duration at this mass
(`stage_durations_sb`, log-log in mass; 10 t.u. where unmeasured); remnant stages add
1 × 10⁸ years per t.u. (opinion). The age never decreases and never jumps (G-AGE): a mass change
alters the rate going forward, never the accumulated age (SSE's fractional age, TW-E5, TW-E6). The
rate "1 s ≈ …" is the age gained over the last wall second. τ_s(M) in years, log-log in mass
between the listed masses, held constant beyond them:

| Stage | 1 Sun | 5 Suns | 15 Suns | 25 Suns | Source |
|---|---|---|---|---|---|
| cloud, collapsing | 1 × 10⁶ | 1 × 10⁶ | 1 × 10⁶ | 1 × 10⁶ | SP-E2 ("millions of years") |
| protostar | 1 × 10⁷ | 1.8 × 10⁵ | 1.1 × 10⁴ | 3.2 × 10³ | SP-E2: 10⁷ (M/M☉)^−2.5 yr |
| main_sequence | 1 × 10¹⁰ | 1.8 × 10⁸ | 1.1 × 10⁷ | 1 × 10⁷ | SP-E10 (10¹⁰ (M/M☉)^−2.5); SP-E3 (15 Suns); SP-E7 (25 Suns) |
| h_shell | 2 × 10⁹ | 3.6 × 10⁷ | 2.3 × 10⁶ | 6.4 × 10⁵ | SP-E2, SP-E16 (2 Gyr at 1 Sun), scaled as (M/M☉)^−2.5 — opinion |
| he_core | 1.2 × 10⁸ | 2.2 × 10⁷ | 2.0 × 10⁶ | 1 × 10⁶ | SP-E2, SP-E3, SP-E7 |
| he_shell | 1.5 × 10⁶ | 1.5 × 10⁶ | 1.5 × 10⁶ | 1.5 × 10⁶ | SP-E2 (TP-AGB 1–2 × 10⁶ yr) |
| planetary_nebula | 1 × 10⁴ | 1 × 10⁴ | 1 × 10⁴ | 1 × 10⁴ | SP-E15 |
| c_burn | 2.0 × 10³ | 2.0 × 10³ | 2.0 × 10³ | 1 × 10³ | SP-E3, SP-E7 |
| ne_burn | 0.7 | 0.7 | 0.7 | 3 | SP-E3, SP-E7 |
| o_burn | 2.6 | 2.6 | 2.6 | 0.3 | SP-E3, SP-E7 |
| si_burn | 0.049 (18 d) | 0.049 | 0.049 | 0.0137 (5 d) | SP-E3, SP-E7 |
| iron_core | 0.0027 (1 d) | 0.0027 | 0.0027 | 0.0027 | opinion — no source |
| core_collapse | 9.5 × 10⁻¹¹ (3 ms) | same | same | same | SP-E3 ("a few milliseconds") |
| supernova | 3.2 × 10⁻⁷ (10 s) | same | same | same | SP-E3 (neutronization 3–10 s) |

### 1.11 Rendering — `sr_engine::render` (B12, B17)
- **The cell image.** A compute pass writes a W × H RGBA8 texture from the state (blended with the
  previous state by α in slow motion, §1.8.3) for the active view; drawn as a quad with nearest
  filtering at an integer scale s = max(1, ⌊min(available width / W, available height / H)⌋) —
  visible square cells (B12); s = ~~2~~ [M0-D204] 1 in the default window (§4.2, §0.5 [M0-D204]).
- **Glow view** (the default): colour = blackbody(T_K) · b + haze · (1 − b), with T_K the translated
  temperature (§1.10.2), b = 1 − exp(−(T_K / 3000 K)⁴), haze = #2A3550 ·
  clamp((log₁₀ Σ + 8) / 8, 0, 1) · 0.6. blackbody(T): Planck's B_λ(λ, T) = (2hc²/λ⁵) / (e^{c₂/(λT)} − 1)
  (https://en.wikipedia.org/wiki/Planck%27s_law, accessed 2026-10-08), c₂ = hc/k_B =
  1.438777 × 10⁷ nm·K (my arithmetic from the exact SI h, c, k_B), integrated over 380–780 nm in
  5 nm steps against the CIE 1931 colour-matching functions in Wyman, Sloan & Shirley's multi-lobe
  fit (Journal of Computer Graphics Techniques 2(2), 2013, Eq. 4 and Table 1 —
  https://jcgt.org/published/0002/02/01/, accessed 2026-10-08), converted by the IEC 61966-2-1 XYZ →
  linear-sRGB matrix [3.2406 −1.5372 −0.4986; −0.9689 1.8758 0.0415; 0.0557 −0.2040 1.0570]
  (https://en.wikipedia.org/wiki/SRGB, accessed 2026-10-08), clamped ≥ 0, normalised so the largest
  channel is 1, then sRGB-encoded; a 512-entry table over log T from 1,000 K to 40,000 K, built once
  on the CPU; outside it, the end colours. Wyman's Table 1 (α, β, γ, δ per lobe): x̄ (0.362, 442.0,
  0.0624, 0.0374), (1.056, 599.8, 0.0264, 0.0323), (−0.065, 501.1, 0.0490, 0.0382); ȳ (0.821, 568.8,
  0.0213, 0.0247), (0.286, 530.9, 0.0613, 0.0322); z̄ (1.217, 437.0, 0.0845, 0.0278), (0.681, 459.0,
  0.0385, 0.0725); each lobe α · exp(−½[(λ − β) · (λ < β ? γ : δ)]²).
  [M0-D157] **The emissivity.** b is multiplied by ε = 1 − exp(−τ), τ = 10 κ₀(1 + X_H) Σ — the cell's optical depth across the
  plane by §2.4.2's κ (its dust term 0 while S1 is disabled), × 10 (render.rs `EMISSIVITY_SCALE`, the lead's pick): thin gas
  glows as faintly as it emits; κ₀ is the run's (a scene's overrides included). Both terms of the colour read the product
  (blackbody(T_K) · bε + haze · (1 − bε)), with b as the S bullet below gives it.
  [M0-R12] **The Glow setting S** («Full brightness at», §4.2), a temperature from 10 K to 10¹⁰ K, default 3,000 K: b =
  (1 − exp(−(T_K / min(S, 3000 K))⁴)) · D, with D = clamp(asinh(x / β) / asinh(1 / β), 0, 1), x = Y(max(T_K, 3000 K)) / Y(S),
  β = 10⁻⁴, Y(T) = Σ over 380–780 nm in 5 nm steps of B_λ(λ, T) · ȳ(λ) — the table's own Planck and ȳ, unnormalised (a constant
  factor cancels). At S ≤ 3,000 K, D = 1 for every T: at the default the Glow view is the formula above with 3,000 K, byte for byte.
  The shader evaluates the exponential factor as today and reads D from a 1,024-entry table over log₁₀ T_K from log₁₀ 3,000 to 11,
  linear in log T, clamped to its ends, built on the CPU when S changes (every entry 1 at S ≤ 3,000 K). The colour, the haze and
  the glow are unchanged — the hottest matter that blooms still clamps white per channel (the lead, M0-R12: «Keep today's white
  bloom (Recommended)»). Guarantee (the `views` scope, on the drawn values): no drawn Glow colour whose brightest channel is ≥ 16/255
  has a CIE 1931 x above max(x of the table's colour at its T, 0.3127) + 0.005 — a hotter body is never drawn redder than its own
  blackbody colour or white (reports/display_range.md § Evidence).
- **Glow** (the Glow view only): bright pass on luminance > 0.8 at half resolution, a separable
  9-tap Gaussian (σ = 3 px at half resolution), upsampled and added at intensity 0.6 (§4.11) — hot
  matter glows ~~and a supernova flashes~~ (B12). [M0-D290] A supernova flashes as a ring of white light expanding from its
  object's centre over the glow, for 1.2 s of wall time (§0.5 [M0-D290]: the radius to 160 cells, the width, the peak and its
  fade; pause, slow-down, a second supernova and Clear).
- **Heat view**: the sequential map of §4.11 over log₁₀ T_K from 1 to 10. **Element view**: the
  mass-fraction-weighted blend of the species colours (§1.5) in linear RGB, times a visibility
  clamp((log₁₀ Σ + 6) / 8, 0.15, 1); vacuum black. **Density view**: the sequential map of §4.11 over
  log₁₀ Σ from −6 to 4 (sandbox units).
- [M0-R12] **The Heat and Density ranges.** The Heat map runs over log₁₀ T_K from L to H, the Density map over log₁₀ Σ from L
  to H — the view's range (§4.2's From and To), each end within the span above (Heat 1–10, Density −6–4), H − L ≥ 0.1, the
  default and the Reset the span itself (today's maps). **Fit to view** sets the active view's range once, on its click, from a
  1,024-bin histogram of the quantity over the span, counting the cells with Σ ≥ Σ_vac: L the lower edge of the bin holding
  the 0.5th percentile, H the upper edge of the highest non-empty bin, widened about their middle to 0.1 if narrower and
  clamped to the span; no matter in the world leaves the range unchanged. The range never follows the matter by itself. The
  Element view has no range (reports/display_range.md § Problem).
- [M0-R12] **The zoom** (the lead at M0-R12: «File a zoom block after R12's (Recommended)», built by M0-T129): the world drawn
  at an integer scale z · s, z from 1 (the default, the whole world) to 8, around a view centre; the mouse wheel steps z by one
  keeping the cell under the cursor under it, the middle button drags the view (clamped so the zoomed world covers the world's
  place at z = 1 [M0-D146]), Home returns to z = 1. The cell image is unchanged (nearest filtering); every tool, the preset drop,
  the selection and the inspector read the cell under the cursor through the zoom.

### 1.12 Edits — the player's tools (B7, B16), applied in P0 and booked in the ledger
- **Brush**: inside the brush disk (radius 1–40 cells, §4.4), each frame the button is held adds
  ΔΣ = `paint_sigma` (§2.7) of the selected element at T = `paint_t`, at rest (momentum unchanged);
  composition mixes by mass. **Eraser**: sets every cell in the disk to the floor state. **Heat** /
  **Cool**: multiplies ε_th by `heat_factor` / `cool_factor` per frame held (floored at T_floor).
  **Preset drop**: writes the preset's cloud (§2.10) centred on the click; refused with the §4.5
  message if any of its cells would fall outside the world. Painting, erasing, heating and cooling
  work on a shining star exactly as on gas (B7: "it reacts through the same physics").
- **Clear world**: after the §4.7 confirmation, every cell returns to the floor state, sinks are
  removed, the ledger restarts; settings (rung, view, edge mode, slow-down) are kept — [M0-R12] the Glow setting, the Heat and
  Density ranges and the zoom too (none is saved across launches, §2.13).

## §2 Data model

### 2.1 Units and scales
- **Sandbox units** (SM §Models): length — one cell (Δx = Δy = 1); G = 1; the mass unit is chosen so
  the Sun-like preset's cloud has central surface density Σc = 1 at radius a = 40 cells, i.e. a mass
  M = 2πΣc a²/3 ≈ 3,351 (my arithmetic) — the calibrated `preset_mass_sb.sun` sets the exact figure
  (§2.10); one time unit (t.u.) = √(cell³ / (G · mass unit)); temperature T in specific-energy units
  (cell² / t.u.², Boltzmann's constant over the atomic mass unit absorbed), so Π_th = ΣT/μ.
- Real values never enter the physics ("Tests check each law's exact answers, not the real Sun's
  numbers", answer 1); they appear only in §1.10's display translation.

### 2.2 Cell state — the canonical channels
| # | Name | Meaning |
|---|---|---|
| 0 | sigma | Σ, surface density (mass per cell area) |
| 1, 2 | mom_x, mom_y | Σu, Σv |
| 3 | energy | E = Σ(ε_th + ε_cold) + ½Σ\|u\|² per cell area |
| 4–13 | x_H, x_He, x_C, x_O, x_Ne, x_Mg, x_Si, x_S, x_Fe, x_n | mass fractions in §1.5's order, Σ_i X_i = 1 |
f32 on the GPU, f64 in the CPU twin. This order is canonical for dumps (§2.12.3) and for every
CPU/GPU comparison; the GPU may pack channels as it likes within the WebGPU default of 8 storage
buffers per shader stage (TW-E15), which binds native builds too (§6.2.2). Not state, per cell:
φ, the heat flux F, the neutrino source S_ν, the frame accumulators (§1.9.1). ~14 × 4 B per cell ≈
13.4 MB at 240,000 cells (SM M1's arithmetic).

### 2.3 Equation of state and gas flow
- **2.3.1 Ideal gas in the plane:** γ = 2 — a monatomic gas whose pressure acts in two dimensions
  (opinion; it sits above the sheet's critical γ = 3/2, SM M2-B, as 5/3 sits above 4/3 in 3D).
  Π_th = (γ − 1) Σ ε_th = Σ ε_th; T = μ ε_th.
- **2.3.2 Cold pressure** (degeneracy, SM M6): P(x; K₁, K₂) = 1 / (1/(K₁x²) + 1/(K₂x^{3/2})) — the
  2D Fermi gas's non-relativistic (x²) and ultra-relativistic (x^{3/2}) limits (SM-E4, SM-E5),
  blended (opinion, SM M6). Electrons: Π_e = P(Y_eΣ; K₁ₑ, K₂ₑ); neutron matter: Π_n = P(X_nΣ; K₁ₙ,
  K₂ₙ). Their energy per area, u(x) = x ∫₀^x P(s)/s² ds, is tabulated once on the CPU (512 points
  log-spaced over x ∈ [10⁻⁸, 10⁸]) and interpolated log-log on CPU and GPU alike; ε_cold =
  (u_e + u_n)/Σ. [M0-R4] In the ultra-relativistic limit the sheet has a ceiling, M_ch = c_sheet
  K₂′²/G², K₂′ = K₂Y_e^{3/2}, c_sheet = 1.4331, the critical sheet's mass for its own equilibrium
  profile (reports/cold_ceiling.md M3; a uniform disk, which is no equilibrium, gives 9π/16 ≈ 1.767).
  The disk's radius falls to zero at it, R ≈ R₀(1 − √(M/M_ch)), R₀ = 3K₁′/4G, so no grid run can show
  it: calibration computes it from this EoS in the continuum (§2.11).
- **2.3.3** Π = Π_th + Π_e + Π_n. Wave-speed bound for fluxes and Δt: c² = 2Π/Σ (every term's
  log-slope in Σ is ≤ 2). ε_th = E/Σ − ½|u|² − ε_cold, floored at T_floor/μ; the floor's energy is
  booked (§2.9).
- **2.3.4 Scheme** (SM M3): finite volume, MUSCL-Hancock with the monotonised-central slope limiter
  on primitive variables (Σ, u, v, Π, X_i) — [M0-D155] save the thermal bracket: a slope whose either face would hold Π/Σ
  above 2 × the largest of its three cells' (HOT_FACE) takes Σ and Π flat on that axis, since Σ and Π limited apart put a
  dense cell's face beside thin gas at the thin cell's Σ and a third of its own Π (M0-D155) —; ~~HLL~~ [M0-D285] HLLC fluxes ([M0-D287] HLL on a converging free face, u_n,L > u_n,R, with a free cell beside a held core on either side, §0.5 [M0-D287]) with Davis wave speeds S_L = min(u_L − c_L,
  u_R − c_R), S_R = max(u_L + c_L, u_R + c_R); unsplit (both directions' fluxes from the half-step
  states); species advected with the mass flux [M0-D285] at the contact speed s*'s side K's X_i (§0.5 [M0-D285]); the gravity source of §1.4.2 and the radiation force
  of §2.4.4. [M0-D195] The f32 rounding of each cell's Σ update, summed exactly over the box with what the edges let out,
  is given back each step to every free cell in proportion to its Σ, what f32 does not keep carried to the next step
  (§0.5 [M0-D195]).
  [M0-TG2] **Held cells** (§2.7's hold; M0-R11's H, reports/unresolved_remnant.md): P4 leaves a held cell as it is —
  no flux difference, no gravity source, no radiation force — and books `held` (§2.9) the momentum its flux
  differences and Σg·Δt would have given it ([M0-D149] g the pull of all but the held cells, §1.4.2 [M0-D149]). A face between two held cells, or between a held cell and the world's
  edge, carries nothing (nothing escapes from a held cell). A face between a held and a free cell is a reflecting
  wall: HLL [M0-D285] (the face flux, HLLC, whose s* is 0 against the mirror, so the same flux) between the free side's predicted face state and its mirror (the normal velocity negated), the mass,
  energy and species fluxes set to exactly 0, so the normal-momentum flux is HLL's Π + Σu_n² + S·Σu_n — never §2.8's
  bounce flux, Π alone, under which gravity drove a free cell into the wall without bound (M0-R11). The free cell
  keeps ~~its own slopes~~ [M0-D279] its Σg kick, and on a held face-neighbour's axis its slopes read its hydrostatic ghost in
  the held cell's place — the cell's mirror (its normal velocity negated) one cell down the γ = 2 polytrope through it
  (Π = KΣ²) in hydrostatic balance, its enthalpy 2Π/Σ raised by g_n, P2's g at the cell into the wall where it points there,
  else 0 (Δx = 1): Σ_ghost = Σq, Π_ghost = Πq², q = 1 + Σg_n/(2Π) (§0.5 [M0-D279]) — never the held cell's own state, nor
  its plain mirror (a mirrored stencil zeroed its pressure slope and unbalanced gravity,
  M0-R11) ~~and its Σg kick~~; [M0-D280] a cold free cell whose own scale height Π/(Σg_n) is at most one cell, the foot
  of a cliff on the core, joins the hold (§2.7 [M0-D280]), the ghost unable to stand it at rest;
  no work is done across the wall (§1.4.2). [M0-D172] The wall is sticky: after P4's update a free gas cell's (Σ ≥ Σ_vac; under
  it P8 resets the cell, its momentum booked nowhere, §2.7 [M0-T19]) momentum into a held face-neighbour is set to 0 — its kinetic energy left in E, where it becomes heat — and that momentum booked `held` (§2.9), as
  a newly held cell's is (§2.7): gas cannot move into a held cell, so its infall there is spent, never a standing momentum. [M0-D71f] Walls only, final (report item 2): nothing crosses a held wall
  either way — no inflow; a held core's ∇·u is 0, and since no iron is held (§2.7 [M0-D71f]) — none under X_n 0.5, and none
  whose object reaches m_tov_sb [M0-R13], its mass within r ≤ 24 [M0-T130] — a collapsing core is free,
  so §2.6's sinks form from free gas (the 20 M₀ life's from a free ring clump at 1.06 m_tov_sb, M0-D71f).
  The hold's limits (report items 3–5): a held cell never moves, so a kicked or orbiting remnant stays put while
  held, the forces on it booked `held`; a resolved cold core at Σ ≥ σ_hold is held too (G-CORE (d)'s resolved disk
  peaks at Σ 0.150, scenes/cold_co_disk.json, so it holds none); held cells still set Δt (§2.3.5) by their cold
  sound speed.
- **2.3.5 The step:** Δt = min(C · min_cells [ (|u|+c)/Δx + (|v|+c)/Δy ]⁻¹, η_g · min_cells
  √(Δx/|g|)), C = 0.4 (SM M3; SM-E12's C_max = 1 is the 1D limit), η_g = 0.3 (free fall resolved by
  about 20 steps — opinion, SM M2). Burning and heat never limit Δt (sub-cycles, RKL2 stages).
  Resolution: every collapsing preset keeps the Jeans number Δx/λ_J ≤ 1/4 (SM-E16), λ_J ≈ c²/(GΣ)
  in the sheet (UNVERIFIED, SM — from memory).

### 2.4 Heat and light
- **2.4.1 One-temperature transport** (SM M4): ∂(Σε_th)/∂t = −∇·F, F = F_rad + F_cond, with
  F_rad = −(c_sb λ(R)/(κΣ)) ∇(a_r T⁴), Levermore–Pomraning λ(R) = (2 + R)/(6 + 3R + R²),
  R = |∇(a_r T⁴)| / (κΣ a_r T⁴) (SM-E19). Thick gas: λ → 1/3, the radiative conductivity
  (4/3) a_r c_sb T³/(κΣ) (SM-E20). Thin gas: |F_rad| ≤ c_sb a_r T⁴. F_cond = −k_cond ∇T (a small
  conductivity; 0 allowed).
- **2.4.2 Opacity:** κ = κ₀(1 + X_H) — electron-scattering-like, constant per mass (opinion); plus
  κ_dust · Z_met where T < T_dust when S1 is enabled (§1.6.4; κ_dust = 0 until then).
- **2.4.3 Stepping** — RKL2 super-time-stepping (SM-E18): Δt_p = 0.5 / max_cells(χ/Δx² + χ/Δy²),
  χ the cell's diffusivity (conductivity over Σc_v, c_v = 1/μ); s = the smallest integer ≥ 2 with
  Δt_p (s² + s − 2)/4 ≥ Δt; coefficients frozen at the start of P5. If s > 32 in any step the run
  prints `SR-WARN heat stages <s>` (SM M4's ~30-stage fallback point); an implicit solver is a PLAN
  decision, never a silent switch.
- **2.4.4 Light leaving, and its push.** The flux into a vacuum cell, or through the world edge in
  either edge mode (D1), is radiated: booked `radiated`, and added to the emitting cell's frame
  accumulator (§1.9.1). The radiation force per area f = κΣF/c_sb (SM-E22) is P4's momentum source
  in the next step; E is unchanged by it (the work comes out of thermal energy). [M0-D58] The work is capped at the heat
  the cell holds above its floor: the cell gains s·Δt·f, s = min(1, s*), s* the positive root of
  |p₀ + s Δt f|² − |p₀|² = 2ΣA, with p₀ and A = Σ(ε_th − T_floor/μ) the cell's momentum and heat above its floor after
  P4's other terms (s = 0 when A ≤ 0). [M0-D184] The force never moves the grid's momentum: with d_i = s_i Δt f_i the
  push each cell took, N = Σ_i d_i over the grid and S = Σ_i |d_i|, each cell gives back |d_i|·N/S (nothing when S = 0),
  E unchanged, before the sticky wall (§2.3.4 [M0-D172]) — the light's own recoil is not kept. [M0-D199] What f32 drops of
  those give-backs, Σ_i r_i with r_i = (fl(p_i − t_i) − p_i) + t_i, t_i = |d_i|·N/S, p_i the cell's momentum, is given back
  at the densest free cell with gravity's K (§0.5 [M0-D194], [M0-D199]); the twin, in f64, drops nothing.
- **2.4.5** No photon particles: luminosity is the heat flux leaving the gas (SM M4), and the glow is
  drawn from T (§1.11).

### 2.5 Reactions and neutrinos
- **2.5.1 Burning constants** (physics.json; initial values from SM's worked example — opinion;
  bounds fixed now):

| Constant | Initial | Bound | Role |
|---|---|---|---|
| T_H | 100 | > 0 | hydrogen's reference temperature: the settled Sun-like core runs near μc²/2 ≈ 114 for SM's c ≈ 19.5 (my arithmetic) |
| T_He, T_C, T_Ne, T_O, T_Si | 140, 196, 274, 300, 420 | T_H < T_He < T_C < T_Ne ≤ T_O < T_Si (K6); T_Si/T_H ≤ 10 (§1.6.3) | the ladder |
| Q_H | 8,700 | the Sun-like main sequence keeps τ_nuc ≥ 10 τ_KH (K1; G-SQUEEZE) | hydrogen's energy per unit mass; every q = q_ratio · Q_H (K8, not tuned) |
| A per record | H_burn 5 × 10⁻⁴, others 1 × 10⁻³ | > 0 | rate normalisation |
| ν of C_burn, Ne_burn, O_burn, Mg_burn, Si_burn, S_burn | 30 | ≥ 4 (K7) | steepness |
| Σ_N (the N_Fe gate, on Y_eΣ) | 160 | ≥ 2 (K₂ₑ/K₁ₑ)², the relativistic regime | iron neutronizes only once its electrons are relativistic |
| burn_dx, burn_dt | 0.1, 0.05 | — | a sub-cycle changes no X by more than 0.1 (absolute) and T by no more than 5 % |
| K_burn (`burn_k`) [M0-D165] | ~~10~~ ~~[M0-D166] 40~~ [M0-D167] 15 | ≥ 0 (0: off) | the burn clock (§2.5.2): a cell's nuclear heating at most ε_th c_s / K_burn per t.u. |

- **2.5.2 Sub-cycling** (SM M5): per cell, after the flow step, linearised backward-Euler
  sub-steps under burn_dx and burn_dt; fractions clamped ≥ 0 and renormalised; q·ω into ε_th at each
  sub-step; the nuclear energy booked per group in the frame accumulator. [M0-D165] **The burn clock:** where a sub-step's
  specific heating q̇ = Σ_r q_r ω_r passes q_max = ε_th c_s / K_burn (c_s = √(2ε_th), cold pressure left out, Δx = 1), the
  sub-step's h is burn time and it takes h q̇/q_max of the pass's Δt — the same reactions and heat per unit mass, at most q_max
  per unit time, the neutrino loss over that real time; elsewhere, with T pinned and at K_burn = 0 the scheme is as above, bit for
  bit (§0.5 [M0-D165]).
- **2.5.3 Neutrino cooling** (SM M4 flag (c), SM-E24): ε_ν = A_ν (T/T_ν)^m per unit mass for
  T ≥ T_ν, else 0; m = 8 (photo-neutrinos, SM-E20: "roughly ε_ν ∝ T⁸"); bound m < ν of every late
  record, so burning stays stable where ε_nuc = ε_ν and the late stages race (SM-E24); T_ν initial
  166, between T_He and T_C (the real onset, ~5 × 10⁸ K, sits below carbon burning — SM-E24).
  Booked `neutrino_lost`. S_ν = ε_νΣ in cells with X_n ≥ 0.5 (the newborn neutron star) feeds P7.
- **2.5.4 Neutrino heating** (P7): D(x) = Σ(x) · (S_ν ∗ K_ν)(x) with K_ν(r) = 1/(r² + 1) (r in
  cells), computed over the box by the FFT machinery of §1.4.2, and D = 0 where X_n ≥ 0.5; the
  deposited power is q(x) = f_dep · (Σ_y S_ν(y)) · D(x) / Σ_x D(x) — exactly f_dep of the emitted
  power, shared by mass and nearness; booked `neutrino_deposited`. f_dep: initial 0.05, bound
  0 ≤ f_dep ≤ 0.1 (opinion: no source fixes the share; the bound keeps the primary mechanism an
  order of magnitude inside S2's f_dep = 1). Energy is conserved by construction (deposited ≤
  emitted).

### 2.6 Sinks — black holes (SM M6, SM-E28)
- **State:** position and velocity (cells, cells per t.u.), mass M_s; up to 16 sinks; at most one
  forms per step.
- **Formation** (P3) — all four at one cell (SM-E28: "a sole density threshold … is insufficient"):
  Σ ≥ Σ_BH; ∇·u < 0; φ no greater than at any of its 8 neighbours; bound, ½|u|² + ε_th + φ < 0. The
  densest candidate forms (ties: the lowest y, then the lowest x); the sink takes the cell's mass
  above the floor and its momentum, and the cell's thermal and cold energy is booked `swallowed`.
- **Accretion** (P3, every step): r_acc = max(2 cells, 2GM_s/c_sb²) (SM-E29's form, SP-E20's
  r_s = 2GM/c² with the sandbox's light speed); a cell whose centre lies within r_acc and whose gas
  is bound to the sink (½|u − v_s|² + ε_th − GM_s/max(r, 0.5) < 0) gives the sink its mass above the
  floor and that mass's momentum; its energy is booked `swallowed`. One fixed-order reduction per
  sink.
- **Motion:** kick-drift-kick with the grid's g at the sink (bilinear) plus the other sinks' pull
  softened by r_acc; two sinks closer than the larger r_acc merge (mass and momentum summed).
- Σ_BH: 6,000 (§2.7) [M0-R4]; bound ≥ calibration's `ns_sigma_max_sb` = m_tov_sb per cell area: a
  holding neutron star (M < m_tov) cannot put more than its mass into one cell, so none can trip it;
  checked by `calibrate` (§2.11 item 5).

### 2.7 Floors, objects, tools and the remaining constants — physics.json
| Constant | Initial | Bound / role |
|---|---|---|
| sigma_floor | 1 × 10⁻⁸ | the vacuum state's Σ |
| sigma_vac | 1 × 10⁻⁶ | below it a cell is vacuum: P8 resets it to the floor state (Σ_floor, u = 0, T = T_floor), booking the difference `vacuum_reset` |
| t_floor | 0.05 | the lowest gas temperature (↔ 10 K, §1.10.2) |
| sigma_obj | 1 × 10⁻³ | a block joins an object when one of its cells is at least this dense (§1.9.2) |
| paint_sigma | 0.02 per frame held | the brush's deposit, ≈ 1.2 Σ per second |
| paint_t | 2.0 | painted gas temperature, cloud-like |
| heat_factor, cool_factor | 1.05, 0.95 per frame held | the heat and cool tools |
| K₁ₑ, K₂ₑ | 21.3, 134 | [M0-R4] electrons: with Y_e = 0.5, M_ch = 1.4331 × (134 × 0.5^{3/2})² ≈ 3,217 ≈ 0.96 × the Sun-like mass (§2.3.2); a cold disk's radius 3K₁Y_e²/(4G) ≈ 4.0 cells at low mass, its R₉₀ under one cell from M ≈ 0.5 M_ch (reports/cold_ceiling.md M2) |
| K₁ₙ, K₂ₙ | 2.67, 58.2 | [M0-R4] neutron matter: M_tov = 1.4331 × 58.2² ≈ 4,854 ≈ 1.51 M_ch, radius ≈ 2.0 cells at low mass; bound m_tov/m_ch ∈ [1.4, 2.0] (K9's real 1.4–2: SP-E12, SP-E13) |
| a_r, c_sb, κ₀, k_cond | 4 × 10⁻⁷, 200, 1, 0 — [M0-D166] a_r 6.25 × 10⁻⁷, c_sb 12,800 (§0.5) | heat and light; tuned for K1's gaps (G-SQUEEZE); c_sb > 2 × calibration's `max_gas_speed` |
| A_ν, T_ν, m | 1 × 10⁻³, 166, 8 | neutrino cooling (§2.5.3) |
| f_dep | 0.05 | ≤ 0.1 (§2.5.4); ≤ 1.0 under S2 |
| sigma_bh | 6,000 [M0-R4] | ≥ calibration's ns_sigma_max_sb (§2.6, §2.11 item 5) |
| cfl, eta_g | 0.4, 0.3 | §2.3.5 |
| kappa_dust, t_dust | 0, 0 | S1, disabled (§1.6.4) |
| block | 4 | summary block edge in cells (§1.9.1) |
| sigma_hold | 10 | [M0-D71g] σ_hold: the least Σ a held cell has; released under ½σ_hold (the hold, [M0-TG2] below) |
| eta_hold | 0.1 | [M0-D71g] η_hold: held at ε_th ≤ η_hold · ε_cold, released past 2η_hold (M0-R11's measured pick, [M0-TG2] below) |
| r_hold | 24 | [M0-D71g] the hold's gate radius in cells: a cell is held only while its disk r ≤ r_hold is under m_tov_sb (§0.5 [M0-T130]) |

[M0-T19] P8's rules where the table is silent (the lead's answer at M0-T19, 2026-10-10: «Yes, add to §2.7
(Recommended)»): the dispatch order is the vacuum reset and the temperature floor, then the species renormalised; the
floors read μ, Y_e and X_n of the fractions as the renormalisation will leave them (clamped ≥ 0, divided by their sum);
a cell whose fractions are all ≤ 0 becomes pure hydrogen (M0-T3's default); the vacuum reset keeps the cell's
fractions; every energy P8 changes — the vacuum reset's E_floor − E as well as the temperature floor's — is booked
`floor_added` (signed; §2.9 has no other energy term for it); ~~the momentum a vacuum reset removes is booked nowhere
(§2.9's momentum lists no such term; G-CONS grades mass and energy only)~~ [M0-D199] the momentum a vacuum reset removes,
the cell's as P8 found it, is booked `vacuum_reset.mom_*`, which the ledger carries in `momentum.escaped` (§2.9, §0.5
[M0-D199]).

[M0-TG2] **The hold** — P8's last act, after the floors and the renormalisation, writes the mask the next step's P4
reads (§2.3.4). A cell is held when Σ ≥ σ_hold and ε_th ≤ η_hold · ε_cold — ε_th as the temperature floor leaves it,
ε_cold = (u_e + u_n)/Σ of the renormalised fractions (§2.3.2) — and it holds no iron, ~~X_Fe = 0~~ [M0-D170] X_Fe < 10⁻³, a trace
read as none ([M0-D71f], report item
1, final: a held iron cell below N_Fe's gate never compressed to it, so cores froze unneutronized and no sink formed) —
or, [M0-R13], it is neutron-rich, X_n ≥ 0.5, while its object (§1.9.2) is under m_tov_sb (§2.11) — [M0-T130] the object read
as the mass within r ≤ 24 cells of the cell, never the observer's (G-WATCH); not built until M0-D153: past N_Fe's gate, so the
remnant's core is held degenerate and warm instead of P4 pumping it to T_floor, and a core heading past m_tov_sb stays free
for §2.6's sink (the form M0-T130 builds, ruled final on its lives). [M0-D273] A cell holding iron, X_Fe ≥ 10⁻³ with
X_n < 0.5, is held too, on the same Σ and ε_th test, while its r ≤ 24 mass (the same disk) is under m_ch_sb (§2.11 item 1,
the sheet's C/O ceiling, calibration.json's 3,216.42 on the shipped physics) — the iron refusal above narrowed to the mass
that can collapse: the white dwarf's iron core is held warm and cools through P5, and an iron core heading past m_ch_sb
stays free for N_Fe's gate and its collapse; every other cell is gated by m_tov_sb as before. A held cell is released when ε_th > 2η_hold · ε_cold,
Σ < ½σ_hold or ~~X_Fe > 0~~ [M0-D170] ~~X_Fe ≥ 10⁻³ [M0-D71f] with X_n < 0.5~~ [M0-D273] its r ≤ 24 mass reaches m_ch_sb while it holds iron (X_Fe ≥ 10⁻³ with X_n < 0.5), or its object reaches m_tov_sb [M0-R13] (its r ≤ 24 mass, [M0-T130]). A newly held cell's
momentum is set to 0 — the test reads it before — its kinetic energy left in E, where it becomes heat, and that
momentum is booked `held` (§2.9). [M0-D280] **The cliff's foot:** a free cell with a held face-neighbour in the mask as it
stood, Σ ≥ ½σ_hold, whose pressure scale height Π/(Σ·g_n) is at most one cell (Δx = 1) — g_n the largest of P2's g into
its held face-neighbours, Π of ε_th as the floor leaves it; the γ = 2 polytrope through it, §2.3.4 [M0-D279]'s ghost's, q =
1 + Σg_n/(2Π) ≥ 1.5 — is tested as a held one, by the release's band (ε_th ≤ 2η_hold · ε_cold, Σ ≥ ½σ_hold, its gate): a
cold layer under a cell thick on a held core joins it, since no reconstruction beside the wall stands it at rest (§0.5
[M0-D280]). Without P2's g (a run without gravity, the initial state's hold) no cell is at the foot. The twin's
`Floors::at_foot` in `hold_with`; on the GPU `floor_cells` tests it after its own floor, from its neighbours' mask words,
and marks the cell's word with bit 1, which the hold reads. Before step 0 the mask is the rule's on the initial state, held where the test
passes, its zeroed momenta booked; a dump's mask is read back (§2.12.3); Clear world empties it, and P0's other edits
leave it to the step's P8. σ_hold = 10 and η_hold = 0.1 — M0-R11's measured pick: at 0.1 a remnant's core is held while
still warm and cools on the grid, at 10⁻³ the floor pumped until it was cold, both tuned on one dump (report item 7) —
~~are code constants of sr_physics::reference::floors, as §0.5 [M0-R6]'s r_core is one of reference::sinks, until
M0-D71g moves them into this table, physics.json~~ [M0-D71g] are this table's `sigma_hold` and `eta_hold`, with the gate's
radius `r_hold` 24 (§0.5 [M0-T130], M0-D153's flag), read through the run's physics — a scene's `overrides` included — by
the twin's P8 and the GPU's alike (the lead at M0-TG2: «Code now, move later (Recommended)»); [M0-D273] m_ch_sb is the
twin's own for the run's physics (`floors::m_ch_sb`, §2.11 item 1's sheet as `calibrate --only m_ch_sb` writes it; infinite
with the electrons' cold pressure off), uploaded to the GPU's P8 in f32 beside m_tov_sb.

### 2.8 World and edges (B20, I8, I9; D1, D9)
- **WorldConfig {width, height}** is a setting, never built in (I9; D9): default ~~600 × 400 cells —
  the size the lead was shown (B13)~~ [M0-D203] 800 × 800 cells (§0.5 [M0-D203]); any width and height that are multiples
  of 8 within [64, 2048].
  M0's UI never changes it (choosing it by graphics card is a later milestone, B21); headless runs
  and tests may.
- **Edge mode {leave, bounce}.** A new world starts in *leave* — "It leaves for good (Recommended)",
  the option shown with answer 18 (D1); the player may switch at any time, even while a star lives
  (answer 4's "any time"; D1). Two ghost cells per side.
  - *leave:* ghosts copy the edge cell with the outward velocity component clamped outward; the
    boundary face's mass flux is clamped to outflow, so inflow is exactly 0 (SM-O16); whatever
    crosses — mass, momentum, energy, each species — is booked `escaped`.
  - *bounce:* ghosts mirror the edge cell with the normal velocity negated; the wall face's mass and
    energy fluxes are set to exactly 0, its momentum flux to the pressure term alone — [M0-D194] that impulse, the box's
    recoil, booked `escaped` momentum (§0.5 [M0-D194]).
  - Gravity is free space in both (§1.4.1). Heat and light leave through the edge in both (D1;
    else a walled box fills with heat and nothing cools into a white dwarf — SM M7).

### 2.9 The ledger (SM-O10) — f64 on the CPU, from fixed-order block partials
- **Mass:** grid · sinks · escaped · painted · erased · preset_dropped · vacuum_reset · cleared.
- **Energy:** kinetic · thermal · cold · potential W = ½Σmφ (sinks included) · radiated ·
  neutrino_lost · neutrino_deposited · escaped · swallowed · nuclear_released (Σ q·ω·Δm, signed) ·
  floor_added · tools (painted, erased, heated, cooled, preset, cleared) · [M0-D109] edit_potential — the potential energy
  P0's mass changes brought, ½ Σ ΔΣ (φ_before + φ_after) over the cells, booked by P2 on the edit's step (§0.5 [M0-D109]);
  summary.json's ledger records carry it as `energy.edit_potential`, a record or snapshot written before [M0-D109] reads it 0.
- **Momentum:** grid · sinks · escaped ([M0-D194] bounce's walls; [M0-D199] and the vacuum reset's, P8's booked
  `vacuum_reset.mom_*` summed in — §2.7) · held [M0-TG2] — the momentum the hold took from the grid (§2.7, §2.3.4): a
  newly held cell's, the impulse P4 spares a held cell and what one-way inflow carries into it; signed. summary.json's
  ledger records carry it as `momentum.held`; a ledger record or an observers' snapshot (§0.5 [M0-D76]) written
  before [M0-TG2] reads it, and the booking terms it lacks, as 0.
- [M0-D214] **Taken back** (not a term): the momentum P4's commit gave back, |·| summed over the process's steps —
  summary.json's `ledger.taken_back`, beside the records, carried across `--continue` by the observers' snapshot; outside
  every invariant, the one place a force that is not P4's own shows once the take-back holds momentum (§0.5 [M0-D214]).
- Each booked term is cumulative since the ledger (re)started: escaped, erased and vacuum_reset
  count mass that left the grid by that route; painted and preset_dropped mass that entered;
  floor_added, tools and edit_potential [M0-D109] are net energies added (signed).
- **Invariants (G-CONS):** mass — grid + sinks + escaped + erased + vacuum_reset − painted −
  preset_dropped is constant (escaped stays 0 in bounce mode — [M0-D194] its mass, energy and species; its momentum is the
  walls' pressure impulse, §2.8, [M0-D199] and the vacuum reset's in either mode, §2.7). Energy — kinetic + thermal + cold + W
  + radiated + neutrino_lost − neutrino_deposited + escaped + swallowed − nuclear_released −
  floor_added − tools − edit_potential [M0-D109] is constant, within G-CONS's tolerance. Clear world restarts the ledger.

### 2.10 Presets (B3, I3; D2, D3)
- **Three presets:** `sun` — 1 Sun, ends as a white dwarf · `massive` — 15 Suns, a supernova and a
  neutron star · `giant` — 40 Suns, a black hole. Each mass is the inverse translation (§1.10.1) of
  its Suns, stored as calibration `preset_mass_sb`. 15 Suns sits 0.55 of the way from 8 to 25 in log
  mass; 40 lies 0.41 of that band's width above 25 (my arithmetic) — each well inside its ending.
- **The cloud:** a Maclaurin disk Σ(r) = Σc√(1 − r²/a²) (SM-E6) with a = 40√(M / M_sun) cells
  (Σc = 1 at the Sun-like mass), capped at 150 cells (Σc then grows); the Sun's composition by mass —
  H 0.7346, He 0.2485, O 0.0077 (SP-E22) and the remaining 0.0092 as C (opinion: the traces lumped);
  a uniform temperature set so U_th = ~~0.1|W|~~ [M0-D163] min(0.5, 0.1 · max(1, M/M₀)²) |W|, M₀ §2.1's unit mass — 0.1 |W|
  up to M₀ (a cold cloud that collapses — opinion), warmer above it, ½|W| (the sheet's virial ratio) from √5 M₀, so a heavier
  cloud's bounce no longer overshoots into a flash (§0.5 [M0-D163]); at rest.
- **No preset below ignition** (D3): a failed star comes only from painting too little; the physics
  shows it and the readout names it (§1.9.3).

### 2.11 Calibration — `assets/calibration.json`, written by `sandbox-reactions calibrate` (§3.3)
- **Schema:** `{"version": 1, "physics_hash": "<sha256 of the canonical JSON of elements.json +
  reactions.json + physics.json>", "measured": {"date", "git", "adapter", "box", "world"}, "m_ch_sb",
  "m_tov_sb", "ns_sigma_max_sb", "m_ign_sb", "m_up_sb", "m_bh_sb", "preset_mass_sb": {"sun",
  "massive", "giant"}, "t_eff_sun_sb", "t_core_sun_sb" [M0-D257], "life_sun_sb", "top_rung", "stage_durations_sb":
  {"<stage id>": [[mass_sb, t.u.], …]}, "render_reserve_ms", "max_gas_speed"}`.
- **Procedure** (headless runs on any adapter; items 1–2 run on the CPU [M0-R4]):
  1. [M0-R4] m_ch_sb — the sheet's cold ceiling for this EoS, computed on the CPU in f64 (no adapter,
     no grid; `sr_physics::reference::sheet`): a cold axisymmetric thin disk (T_floor; C 0.5 + O 0.5,
     so Y_e = 0.5) in hydrostatic equilibrium, h(Σ) + φ = const, h(Σ) = ∫ Π′(s)/s ds of §2.3.3's Π
     through `sr_physics::eos`, φ(r) = −G ∫ Σ(r′) 4r′/(r + r′) K(k) dr′, k² = 4rr′/(r + r′)² (§1.4.1's
     law, axisymmetric); Hachisu's self-consistent field with the central Σ_c fixed — 200 equal annuli
     out to the edge, the disk's radius solved for, each annulus's integral split at the field point,
     rounds until no Σ moves by 10⁻¹¹ Σ_c; the sequence M_k = M(Σ_c = 10^k), k = 0 … 8, and m_ch_sb =
     M₈ + (M₈ − M₇)/(√10 − 1) (the deficit falls as Σ_c^{−1/2}). Exit 6 unless M_k rises at every k,
     every equilibrium's |2∫Π dA/W + 1| ≤ 10⁻³, and the same limit from k = 6, 7 lies within 0.5 %
     (SM-O9).
  2. [M0-R4] m_tov_sb — the same with X_n = 1. ns_sigma_max_sb = m_tov_sb per cell area: the densest
     a holding neutron star can make one cell.
  3. m_ign_sb — the preset cloud at mass M (solar mix, §2.10) until it ignites or fails (fails: d_c ≥
     0.5 and L_H < 0.01 L held for 20 τ_dyn); bisection to 2 %.
  4. m_up_sb (white dwarf against core collapse) and m_bh_sb (neutron star against black hole) —
     preset clouds run to their ending; bisection to 2 %.
  5. The order (K9): m_ign < m_ch < m_up < m_bh, m_ch < m_tov and m_tov/m_ch ∈ [1.4, 2.0], and
     sigma_bh ≥ ns_sigma_max_sb (§2.6) [M0-R4] — else exit 6, and a K9 failure is reported, never
     re-tuned inside the run.
  6. Then preset_mass_sb (§1.10.1); t_eff_sun_sb at the Sun-like preset's X_H,c = 0.35 ([M0-D257] and t_core_sun_sb, its
     central temperature at the same frame; `--only t_core_sun_sb` runs that life only to there); life_sun_sb
     (drop → white_dwarf) and top_rung (§1.8.2); stage_durations_sb from the three preset lives;
     max_gas_speed over every run (c_sb must exceed twice it — else exit 6).
  7. render_reserve_ms is written by the drawing lot's `--measure-ui` run (§3.3); calibrate keeps it.
- The engine refuses a calibration whose physics_hash differs from its embedded assets (G-CAL):
  change a constant, calibrate again. [M0-D203] `measured.world` is the world the lives ran on, `"<width>x<height>"` —
  `calibrate` runs them on the default world (§2.8) and writes it; the engine refuses, as out of date, a calibration
  measured on another world than the default or naming none (a file written before [M0-D203], where the key is absent):
  change the default, calibrate again. A run over 10 minutes is the lead's (§6.4).

### 2.12 File formats — tests and headless runs only (none is a save format)
- **2.12.1 Scene** (`scenes/*.json`):
```json
{"version": 1,
 "world": {"width": 600, "height": 400, "edge": "leave"},
 "slowdown": true,
 "switches": {"gravity": true, "hydro": true, "heat": true, "reactions": true, "neutrinos": true, "sinks": true},
 "test": {"pin_temperature": false, "constant_diffusivity": null, "flux_limiter": true},
 "objects": [
   {"kind": "preset", "preset": "sun", "x": 300, "y": 200},
   {"kind": "disk", "x": 100, "y": 100, "a": 20, "sigma_c": 0.5, "t": 2.0,
    "composition": {"H": 0.7346, "He": 0.2485, "O": 0.0077, "C": 0.0092}, "v": [0, 0]},
   {"kind": "rect", "x0": 0, "y0": 0, "w": 400, "h": 4, "sigma": 1.0, "pressure": 1.0,
    "composition": {"H": 1.0}, "v": [0, 0]}
 ],
 "overrides": {"<physics.json key>": 0.0}}
```
  Unknown keys are refused (exit 4). A `disk` or `rect` takes `t` or `pressure`, not both.
  `overrides` are for tests only; a run with overrides never writes calibration.
- **2.12.2 Run summary** (`summary.json`): `{"version": 1, "tool": "sandbox-reactions <semver>",
  "git", "adapter": {"name", "backend", "driver"}, "scene", "world", "steps", "sim_time", "wall_s",
  "ledger": {"start": {…}, "end": {…}[, "taken_back" — M0-D214: GPU runs, §2.9, §0.5 [M0-D214]]}, "events": [{"step", "sim_time", "kind":
  "ignition|core_collapse|supernova|sink_formed|ending", "object", "detail"}], "objects": [{"id",
  "stage", "mass_sb", "mass_suns", "predicted_ending", "ending", "age_years", "stages": [{"stage",
  "from_step", "sim_time"}]}], "standins": {"s1", "s2"} [M0-T104], "until": {"condition", "met"[, "object" — M0-D95: the life's ending's object, §0.5 [M0-D95]]}, "timing": {"per_pass_ms": {…},
  "step_ms_mean"}}` (timing only with `--timing`).
- **2.12.3 State dump** (`dumps/s_<step>.bin`): the eight bytes `SRDUMP01`, a little-endian u32
  header length, a UTF-8 JSON header `{"version": 1, "width", "height", "step", "sim_time",
  "channels": [§2.2's names], "sinks": [{"x", "y", "vx", "vy", "m"}]}`, then each channel as a
  little-endian f32 plane in §2.2's order, row-major. [M0-D76] Beside it, a GPU run writes the observers' snapshot
  `dumps/s_<step>.observers.json`, which `--continue` reads (§0.5 [M0-D76]). [M0-TG2] When any cell is held (§2.7),
  the header's `resume` carries `"held": true` and the hold's mask follows as one more little-endian f32 plane, 1
  held and 0 free, row-major, after F's two planes and P5's rate plane (§0.5 [M0-D33], [M0-D85]); with no cell held
  the key is not written, and a header without it — every dump written before [M0-TG2] — reads as none held, so such
  a dump keeps its bytes; `--load-dump` restores the mask, which carries the hold's hysteresis (a resume without it
  differs from the straight run), and the twin's dumps (`--cpu-reference`) write it as the GPU's do. [M0-D195] The
  header's `resume` carries `"mass_carry": <f32>`, P4's mass carry (§0.5 [M0-D195]), when it is not 0; a header without
  it reads 0, and `--load-dump` restores it (a resume without it differs from the straight run).
- **2.12.4 Coordinates:** x to the right, y down, cell (0, 0) at the top-left, in every file, API
  and readout.
- **2.12.5 Edits file** (`--edits`, for G-TOUCH and G-AGE): a list of `{"at": <trigger>, "edit":
  {"kind": "paint|erase|heat|cool", "x", "y", "radius", "species", "frames"}}` — [M0-D210] or the cell as `"dx", "dy"`, whole
  cells from the world's centre (W / 2, H / 2), where `--scene preset:<name>` drops its cloud, never both forms in one edit —
  applied in P0 at the
  first step its trigger holds — `{"step": n}`, or `{"object_until": {"x_h_c_below": 0.5}}` (the
  heaviest object's central hydrogen first falls below the value), or `{"mass_until":
  {"at_least": m}}` / `{"at_most": m}` (the edit repeats each step until that object's mass in
  sandbox units passes m); `frames` = how many frames of holding the tool it stands for (§1.12).
  Deterministic: triggers read the state at step boundaries, never the wall clock.

### 2.13 Saving
No save format in M0 — saving is a later milestone (B24, answer 16).

## §3 The engine's interfaces

### 3.1 The engine API (sr-engine) — names and meanings fixed; exact Rust types are the builder's
- `Engine::new(gpu, world, assets, calibration)` → an engine, or an error naming the cause (registry
  or calibration invalid, physics_hash mismatch, adapter limits below WebGPU's defaults).
- `load_scene(scene)` clears the world and writes a scene (§2.12.1); `load_dump(dump)` restores one.
- `queue_edit(edit)` — Paint {cell, radius, species} · Erase {cell, radius} · Heat {cell, radius} ·
  Cool {cell, radius} · DropPreset {preset, cell} · Clear; applied at the next P0 (§1.12).
- `set_edge_mode(mode)`, `set_switches(switches)` — applied at the next step boundary.
- `encode_frame(plan, encoder)` — the plan's steps as indirect dispatches under the latch (§1.8.5),
  then the block summary.
- `render(view, alpha, target, encoder)` — the cell image, and for Glow the glow passes (§1.11).
- `poll()` — never blocks; returns frame reports from the asynchronous readbacks: Δt, sim time,
  steps run, latch fired, cost per step (GPU timestamps), the block summary, the ledger partials,
  inspect replies.
- `inspect(cell)` — an asynchronous request; the reply (Σ, u, T, X) arrives in a later `poll()`.
- `step_blocking(n)`, `dump_state()` — tests and headless runs only.
- Observers (`sr_physics::observe`) take frame reports: `Tracker::update(report)` → objects with
  stage, readouts and events (§1.9, §1.10).

### 3.2 The time-control API (`sr_physics::time`, no GPU)
`TimeControl` holds the rungs (the numbered rungs capped by calibration's top_rung, then Max [M0-TJ2]), the
selected rung, paused, the slow-down setting, f_target and owed sim time; `select(k)`, `faster()`, `slower()`,
`toggle_pause()`, `step_once()`, `plan_frame(estimates) → {steps, f_target}`, `on_report(report)`,
`on_event(event)`, and `speed_text() → (rung label, running speed or none — always at Max, paused)`.
Unit-tested without a GPU against §1.8.

### 3.3 The binary `sandbox-reactions`
- **Desktop** (no subcommand): `sandbox-reactions [--adapter <name substring>] [--world <W>x<H>]
  [--status-port <port>] [--capture <script.json> --out <dir>] [--measure-ui <frames>]
  [--offscreen-window]`.
  - `--offscreen-window` [M0-TJ3]: the window placed outside every monitor's area, never activated and
    kept out of the taskbar, the app otherwise unchanged — the route of the window, capture and UI-cost
    checks on a box with no private display (win-laptop, §6.6; R4 as amended). Never in the web build.
- **Headless:** `sandbox-reactions headless --scene <file | preset:sun | preset:massive |
  preset:giant> [--world WxH] [--edge leave|bounce] (--steps N | --until <condition>)
  [--max-steps N] [--out DIR] [--frames-every N] [--view glow|heat|element|density]
  [--dump-every N] [--load-dump FILE [--continue]] [--edits FILE] [--adapter S] [--cpu-reference] [--timing]`
  - `--until`: `sim_time:<t>` · `event:<ignition|core_collapse|supernova|sink_formed>` ·
    `stage:<stage id>` · `ending` (any object holds a remnant stage for 10 t.u.) [M0-D95: the heaviest object's ending —
    §0.5 [M0-D95]].
  - [M0-D76] `--continue`: the observers' snapshot beside the `--load-dump` dump restored, the run goes on as the cut one would
    have, `--steps` and `--max-steps` counted from the life's start (§0.5 [M0-D76]).
  - `--cpu-reference` runs the CPU f64 twin instead of the GPU (worlds up to 128 × 128).
  - Writes DIR/summary.json (§2.12.2), DIR/events.jsonl (one event per line), DIR/frames/f_<step>.png
    (with --frames-every), DIR/dumps/s_<step>.bin (with --dump-every, and always at the end).
  - stdout: first `SR-ADAPTER name=<…> backend=<…> driver=<…>`; last, whenever the run ends without
    an error (exit 0 or 2), `SR-HEADLESS DONE steps=<n> sim_time=<t> until=<met|unmet|none>`; every
    error line begins
    `SR-ERROR`, every warning `SR-WARN`.
  - Exit codes: 0 done · 2 condition not met within --max-steps (default 2,000,000) · 3 no adapter
    or a GPU error · 4 bad arguments or scene · 5 a non-finite value in the state, found by P9's guard or [M0-D59] by
    the scan of the run's last step (the message names the step, cell and channel) · 6 calibration failed (§2.11) · 101 a panic.
- **Bench:** `sandbox-reactions bench --scene … --rung <label|max> (--frames N | --until <condition>)
  --adapter S [--slowdown on|off] [--load-dump FILE] --out DIR` [M0-TJ2: `max`, was `top`] — §1.8's frame loop
  with every frame rendered offscreen at the default window's world size (~~1200 × 800~~ [M0-D204] 800 × 800, Glow view with glow;
  the UI panels' cost is R_reserve), no vsync. Writes DIR/bench.json: `{"adapter", "rung", "frames",
  "f_target_switches", "frame_ms": {"p50", "p95", "max"}, "steps_per_frame": {"p50", "max"}, "off_cap",
  "sim_time", "life_wall_s", "until": {…}}`, life_wall_s = Σ_frames max(frame_ms, 1000/f_target) /
  1000 — the wall time the run would take on screen; `off_cap` [M0-TJ2] — the frames whose planned steps
  exceeded that frame's N_max, or at Max differed from it.
- **Calibrate:** `sandbox-reactions calibrate --adapter S --out assets/calibration.json
  [--only <item>] [--resume <dir>] [--progress-every N] [--checkpoint-every M]` — §2.11; `--only` re-measures one item and keeps the rest.
  [M0-D205] The rest is the `--out` file's when its physics_hash is the assets' and its `measured.world` the default's (§2.8); a
  file of another hash, or of another world or none named (§0.5 [M0-D203]), is dropped whole with an `SR-WARN` naming why —
  `render_reserve_ms` with it, until the drawing lot's `--measure-ui` writes it again (§2.11 item 7).
  [M0-D77] `--checkpoint-every M` is the save interval of a running life's checkpoint (default 10,000 steps), apart from `--progress-every`;
  `--resume` continues a cut life from it, `continued from step <k>` on its run line.
  [M0-D75] `--progress-every N` is the tick of every life's progress line and `progress.json` (default 10,000 steps). [M0-D80] A life's
  frame is one step, and a progress line, while P5's ceiling or a core collapse holds; each line names the raw stage and is followed by
  six rows of the frame's, the heaviest object's and the world's numbers. [M0-D72] `--resume <dir>`,
  an earlier invocation's `build/calibrate_runs/<stamp>/`, reads that invocation's finished lives back instead of running
  them (run NN ← `<dir>/<label>-<NN>/summary.json`, when it parses, its `until.met` is true and its `scene` is this run's
  `calibrate:<label>:<mass to 3 decimals>`; its run line says `replayed`), runs the first life with no such record and every
  one after it fresh in `<dir>`; a record of another label or mass, [M0-D205] of another world than the default or naming none
  (its `world`, as §0.5 [M0-D203] reads a calibration of another world), an adapter `--adapter` does not match, a `<dir>` with no
  first life of the run's label or one that is not a folder is exit 4 before any life runs; items 1–2 ignore it. [M0-R4] Items 1–2 run on
  the CPU in f64 and open no adapter; `--adapter` is needed only when an item that runs the GPU is
  measured (`measured.adapter` names it, or `cpu` when none did).
- **Capture** (TV passes, PLAYBOOK §8 — "game engines feed their own captures"): `--capture
  <script.json> --out <dir>` runs a scripted desktop session, writes one PNG per step and
  captions.json in review_page.py's shape (PLAYBOOK §A.4), then exits 0. Script: a list of
  `{"id", "caption", "actions": [ … ], "frames": n}`, ids matching `[A-Za-z0-9][A-Za-z0-9.-]*`;
  actions: `{"preset": "sun", "at": [x, y]}` · `{"tool": "brush|eraser|heat|cool"}` ·
  `{"element": "<key>"}` · `{"paint": [[x, y], …]}` · `{"view": "glow|heat|element|density"}` ·
  `{"rung": k}` · `{"pause": true|false}` · `{"steps": n}` · `{"hover": [x, y]}` ·
  `{"select": [x, y]}` · `{"edge": "leave|bounce"}` · `{"slowdown": true|false}`; the screenshot is
  taken after `frames` frames. [M0-R12] `{"glow_white": <kelvins>}` · `{"range": [from, to]}` (the active view's: kelvins for
  Heat, sandbox Σ for Density) · `{"fit": true}` · `{"display_reset": true}` (the active view's Reset) — M0-T127c · `{"zoom": z,
  "at": [x, y]}` (z around cell x, y) — M0-T129.
- **Measure UI:** `--measure-ui <frames>` runs the desktop app with the Sun-like preset at ×1 and
  prints `SR-UI p95_ms=<x>` — the panels' and presentation's cost per frame — then writes
  render_reserve_ms = p95 + 0.5 into calibration.json. A visible window: asked of the lead each
  time (R4). [M0-T95] `--calibration <file>` names the file the key goes into (an addition, not a change; none named is
  assets/calibration.json, refused on a software adapter — its cost is not the GPU's); the check writes only a copy.

### 3.4 Ready signals — what `tools/pb/launch.py` polls (its three kinds, PLAYBOOK §A.3)
- **Headless boot:** kind `exit` — exits 0 within the deadline; `ready_forbid`: `["SR-ERROR",
  "panicked at"]`.
- **Desktop:** kind `url` — `--status-port <port>` serves `GET /status` on 127.0.0.1 only (plain
  HTTP/1.0 on std::net, no new dependency) with JSON `{"status": "booting" | "ready" | "error",
  "frame", "step", "sim_time", "adapter", "fps"}`; "ready" once the first frame is presented;
  ready_key `status`, ready_values `["ready"]`. Off unless the flag is given; never in the web
  build.
- **Web:** the static server (`python3 -m http.server 47840 --bind 127.0.0.1 --directory
  web/dist` — standard library; on the next free port of 47841–47859 when 47840 is held, launch.json's ~~`port_range`~~ [M0-D236] `port_next: 19` and `{port}` in its argv, [M0-D107]) is kind `port`; the page signals through
  `document.body.dataset.srState` (§3.5).

### 3.5 The web entry
- trunk builds sr-app for wasm32 from web/index.html into web/dist/ (`trunk build --release`).
- web/index.html holds a full-window `<canvas id="sr-canvas">`, the loading line (§4.9) and an inline
  script that, before loading the wasm, checks `navigator.gpu` and awaits
  `navigator.gpu.requestAdapter({powerPreference: "high-performance"})`; when either is missing —
  or the URL carries `?no-webgpu=1`, the test hook — it shows the §4.9 page, sets
  `document.body.dataset.srState = "no-webgpu"` and never loads the wasm (Q4).
- The app sets `srState` to `"loading"`, then `"ready"` after its first presented frame, and
  `document.body.dataset.srAdapter` to the adapter's description; on a fatal error `"error"` with
  §4.8's message (`srError`; `srErrorDetail` the line that says why — [M0-D207] a calibration the engine refuses shows
  `error.calibration`, never `error.no_adapter`). [M0-D144] `document.body.dataset.srWorld` is the world's place on the canvas at z = 1 (§4.2), "x y w h" in
  the page's CSS px, written when it moves — where G-WEB reads the dropped star.
- URL parameters (smoke and captures): `preset=<sun|massive|giant>` drops it at the world's centre ·
  `steps=<n>` runs n steps then pauses · `view=<glow|heat|element|density>` · `rung=<k>` · [M0-D207] `calibration=stale`,
  the test hook: the app starts on the embedded calibration with `measured.world` set to 1x1, which G-CAL refuses (§4.8).

### 3.6 Launch manifest entries (`launch.json`, written by the build blocks that boot each service [M0-TG])
| Service | Command | Ready | Ask |
|---|---|---|---|
| `game` | `build/target/release/sandbox-reactions --status-port 47811` [M0-TG: cargo's target is build/target/, §6.5] | url http://127.0.0.1:47811/status | yes — a visible window (R4) |
| `game-xvfb` | the same plus `--adapter llvmpipe`, under launch.py's private Xvfb (`xvfb: true`) — Mesa's software Vulkan (lavapipe; `lvp_icd.json` present on linux-pc, probed 2026-10-08) | url, as above | no — a private display, never the lead's desktop (R4) |
| `game-offscreen` [M0-TJ3] | the same as `game` plus `--offscreen-window` — win-laptop's route for the window checks (§6.6) | url, as above | no — off-screen, never on the lead's screen (R4 as amended) |
| `headless-boot` | `build/target/release/sandbox-reactions headless --scene preset:sun --steps 200 --out <tmp>` [M0-TG] | exit; ready_forbid SR-ERROR, panicked at | no |
| `web` | the static server on 47840, else the next free port of 47841–47859 [M0-D107] (`port_next: 19`, `{port}` in its argv [M0-D236]) | port | no |
The double-click launchers PLAYBOOK §8 requires (start.sh: `launch.py start game --task <id>`, wait
for Enter, `launch.py stop`) come with the first build block that runs a window. [M0-TJ3] start.bat sits
beside start.sh for win-laptop: `py -3.12 tools\pb\launch.py start game --task <id>`, wait for Enter,
`py -3.12 tools\pb\launch.py stop` (the lead's Q2, reports/win_laptop.md § Ruling).

## §4 UI — exact English strings and design tokens (B12, B16, B17; answer 7, answer 13)

### 4.1 The string table
Every user-visible string of the desktop and web app is one row of the block below. sr-app holds
them in crates/sr-app/src/strings.rs as `pub const STRINGS: &[(&str, &str)]` — exactly these keys
and texts — and web/index.html carries the `web.*` texts verbatim (G-STR reads this block).
`{name}` is a placeholder filled at run time (§4.12). Characters: × U+00D7, — U+2014, ≈ U+2248,
· U+00B7, … U+2026.
```strings
app.title = "Sandbox Reactions"
time.pause = "Pause"
time.play = "Play"
time.step = "Step"
time.rung = "×{rung}"
time.speed = "Speed ×{rung}"
time.speed_capped = "Speed ×{rung} (running ×{actual})"
time.rung_max = "Max"
time.speed_max = "Speed max (running ×{actual})"
time.paused = "Paused"
time.slowdown = "Slow down for big events"
banner.ignition = "Slowed down: hydrogen ignition — press + to speed up again"
banner.iron_breakup = "Slowed down: iron is breaking up in the core — press + to speed up again"
banner.core_collapse = "Slowed down: core collapse — press + to speed up again"
banner.supernova = "Slowed down: supernova — press + to speed up again"
banner.ignition_notice = "Hydrogen ignition — the cloud has become a star"
edge.label = "World edge:"
edge.leave = "Leave for good"
edge.bounce = "Bounce back"
world.clear = "Clear world"
world.clear_confirm = "Clear the world? Everything in it will be lost."
world.clear_yes = "Clear"
world.clear_no = "Cancel"
tools.heading = "Tools"
tools.brush = "Brush"
tools.eraser = "Eraser"
tools.heat = "Heat"
tools.cool = "Cool"
tools.brush_size = "Brush size"
tools.element_heading = "Element"
element.H = "Hydrogen"
element.He = "Helium"
element.C = "Carbon"
element.O = "Oxygen"
element.Ne = "Neon"
element.Mg = "Magnesium"
element.Si = "Silicon"
element.S = "Sulfur"
element.Fe = "Iron"
element.n = "Neutron matter"
presets.heading = "Drop a star"
presets.sun = "Sun-like star"
presets.sun_note = "1 Sun · ends as a white dwarf"
presets.massive = "Massive star"
presets.massive_note = "15 Suns · ends in a supernova"
presets.giant = "Giant star"
presets.giant_note = "40 Suns · ends as a black hole"
presets.place_hint = "Click in the world to drop the star. Esc cancels."
presets.no_room = "Not enough room here for this star."
views.heading = "View"
views.glow = "Glow"
views.heat = "Heat"
views.element = "Element"
views.density = "Density"
views.glow_white = "Full brightness at"
views.range_from = "From"
views.range_to = "To"
views.fit = "Fit to view"
views.reset = "Reset"
legend.glow = "Temperature — colour and brightness"
legend.heat = "Temperature"
legend.density = "Density (sandbox units)"
legend.element = "Elements"
legend.white = "Full brightness at {temperature}"
legend.cursor = "Cursor: {value}"
star.heading = "Star"
star.none = "No star yet. Paint gas or drop a star."
star.select_hint = "Right-click a star to select it."
star.mass = "Mass: {mass} · {share}% of its cloud"
star.fate = "Fate: {fate}"
star.ending = "Ending: {ending}"
star.remnant = "Remnant: ringed in the world"
star.age = "Age: {age}"
star.rate = "1 s ≈ {rate}"
star.surface = "Surface: {temperature}"
star.core = "Core: {temperature}"
fate.failed_star = "failed star (too light to ignite)"
fate.white_dwarf = "white dwarf"
fate.supernova = "supernova, then a neutron star"
fate.black_hole = "black hole"
fate.close_call = "{a} or {b} (close call)"
ending.failed_star = "failed star"
ending.white_dwarf = "white dwarf"
ending.neutron_star = "neutron star"
ending.black_hole = "black hole"
stage.cloud = "Gas cloud"
stage.collapsing = "Collapsing cloud"
stage.protostar = "Protostar: contracting"
stage.failed_star = "Failed star: too light to ignite"
stage.main_sequence = "Main sequence: burning hydrogen"
stage.h_shell = "Red giant: burning a hydrogen shell"
stage.h_shell_super = "Supergiant: burning a hydrogen shell"
stage.he_core = "Red giant: burning helium"
stage.he_core_super = "Supergiant: burning helium"
stage.he_shell = "Giant: burning a helium shell"
stage.c_burn = "Supergiant: burning carbon"
stage.ne_burn = "Supergiant: burning neon"
stage.o_burn = "Supergiant: burning oxygen"
stage.si_burn = "Supergiant: burning silicon"
stage.iron_core = "Supergiant: iron core"
stage.core_collapse = "Core collapse"
stage.supernova = "Supernova"
stage.planetary_nebula = "Planetary nebula: shedding its shell"
stage.white_dwarf = "White dwarf: cooling"
stage.neutron_star = "Neutron star"
stage.black_hole = "Black hole"
inspect.heading = "Cell"
inspect.empty = "Hover over a cell to inspect it."
inspect.vacuum = "Empty space"
inspect.black_hole = "Black hole · {mass}"
inspect.mix_item = "{element} {percent}%"
inspect.mix_sep = " · "
inspect.temperature = "Temperature: {temperature}"
inspect.density = "Density: {density} (sandbox units)"
inspect.speed = "Speed: {speed} cells per time unit (Mach {mach})"
units.suns = "{value} Suns"
units.suns_under = "under {value} Suns"
units.kelvin = "{value} K"
units.kelvin_million = "{value} million K"
units.kelvin_billion = "{value} billion K"
units.kelvin_over = "over {temperature}"
units.milliseconds = "{value} milliseconds"
units.seconds = "{value} seconds"
units.minutes = "{value} minutes"
units.hours = "{value} hours"
units.days = "{value} days"
units.years = "{value} years"
units.years_thousand = "{value} thousand years"
units.years_million = "{value} million years"
units.years_billion = "{value} billion years"
units.years_trillion = "{value} trillion years"
status.line = "{adapter} · {fps} fps · {steps} steps per frame · {width} × {height} cells"
status.line_one_step = "{adapter} · {fps} fps · {steps} step per frame · {width} × {height} cells"
error.no_adapter = "No compatible graphics card found. Sandbox Reactions needs a graphics card with Vulkan, Metal or DirectX 12 support."
error.device_lost = "The graphics card stopped responding. Please restart Sandbox Reactions."
error.calibration = "This build's star calibration is out of date, so Sandbox Reactions cannot start. The build needs recalibrating (sandbox-reactions calibrate)."
web.loading = "Loading Sandbox Reactions…"
web.no_webgpu_title = "Sandbox Reactions needs WebGPU"
web.no_webgpu_body = "Your browser does not support WebGPU yet. Sandbox Reactions uses it to run its physics on your graphics card."
web.no_webgpu_browsers = "It runs in Google Chrome on Windows, macOS and ChromeOS (and on Linux with recent Intel or NVIDIA graphics), in Safari 26, and in Firefox on Windows and macOS."
```
The browser list restates ES-E3 (Chrome on Windows, macOS and ChromeOS since 113, on Linux for Intel
Gen12+ since 144 and NVIDIA on Wayland since 147; Safari 26; Firefox on Windows since 141 and macOS
since 147); a later amendment updates it when that page changes.
[M0-R12] The display controls' and the legend's keys join §4.1's block and strings.rs together in the block that first shows
them (G-STR reads the block at run time), exactly — M0-T127b: `views.glow_white = "Full brightness at"`, `views.range_from =
"From"`, `views.range_to = "To"`, `views.fit = "Fit to view"`, `views.reset = "Reset"`; M0-T128: `legend.glow = "Temperature —
colour and brightness"`, `legend.heat = "Temperature"`, `legend.density = "Density (sandbox units)"`, `legend.element =
"Elements"`, `legend.white = "Full brightness at {temperature}"`, `legend.cursor = "Cursor: {value}"`.

### 4.2 Layout (desktop; the web build draws the same into its canvas)
- Default window 1760 × 940 logical px (fits a 1920 × 1080 screen), title `app.title`.
- **Top bar** (44 px), left to right: Pause/Play · Step · the rung buttons (`time.rung`, rungs at or
  above TOP / 1.5 never shown; then Max's, `time.rung_max` [M0-TJ2]) · the speed readout (`time.speed`, `time.speed_capped`,
  `time.speed_max` at Max [M0-TJ2] or `time.paused`) · the `time.slowdown` checkbox · `edge.label` with its two
  choices · `world.clear`.
- **Left panel** (220 px): `tools.heading` — Brush, Eraser, Heat, Cool (one selected), the
  `tools.brush_size` slider (1–40 cells); `tools.element_heading` — the nine paintable elements with
  colour swatches (§1.5; neutron matter is never listed); `presets.heading` — three buttons, each
  with its note; `views.heading` — Glow, Heat, Element, Density.
  [M0-R12] Under the four views, the active view's display controls (M0-T127b; «Fit to view»'s histogram M0-T127a): Glow — `views.glow_white`, a slider logarithmic in
  T from 10 K to 10 billion K with its value in §4.12's temperature format, typed in place (a number of kelvins: digits with
  optional "," groups, a "." and e-notation, an optional "K"; out of range clamped; anything else restores the shown value), then
  `views.reset` (S back to 3,000 K); Heat — `views.range_from` and `views.range_to`, two such sliders over 10 K – 10 billion K
  (From kept ≥ 0.1 decade under To), `views.fit`, `views.reset` (10 K – 10 billion K); Density — the same over Σ 10⁻⁶ – 10⁴ in
  §4.12's inspector numbers; Element — none.
- **Centre:** the world at integer scale s (§1.11), centred on `bg.space`; at the default size
  s = ~~2, so the world is 1200 × 800 px~~ [M0-D204] 1, so the whole world is 800 × 800 px (§0.5 [M0-D204]). While a preset is armed, `presets.place_hint` shows under
  the world and its outline follows the cursor. [M0-R12] Under the world, ~~8~~ [M0-D263] 2 px below it and as wide as it, the **legend** (M0-T128,
  the lead at M0-R12: «Under the world (Recommended)»): its title (`legend.glow`, `legend.heat`, `legend.density` or
  `legend.element`, small, `text.secondary`), a 12 px bar and its ticks — Glow: the colour of each temperature over 10 K – 10
  billion K, logarithmic, as the cell image draws a Σ = 1 cell at the current S (the glow not added); Heat and Density: the map
  over the view's range; Element: the ten species' swatches with their `element.*` names — then the marks: the Glow setting (a
  `accent` triangle and line, `legend.white`) and the hovered cell's value (`text.primary`, `legend.cursor` with the inspector's
  temperature — [M0-D264] a reading, capped as the inspector caps it (§4.12) — or density; none over vacuum, [M0-D278] where the inspector names a black hole (§4.6), outside the world or in the Element view). [M0-D263] Fixed places: the title and
  the two labels on the strip's text row, the title at its left edge, `legend.white`'s label 16 px after the title,
  `legend.cursor`'s in a slot at the row's right end sized for the widest the view reads; the triangles in a mark row of their
  own under the text, the only thing that moves. [M0-T132] In the Glow view the bar
  (with the mark row above it) takes the pointer: a click on it, or a drag along it with the primary button, sets S to the
  temperature under the cursor — the bar's own logarithmic scale over 10 K – 10 billion K, clamped to its ends — exactly as the
  slider does (the slider, its typed value, the mark and the world follow; one S, no second store), and the pointer over it is a
  pointing hand; Heat, Density and Element take no click, and the world's own clicks are unchanged. `presets.place_hint` shows under the
  legend. With the zoom (M0-T129) the world's scale is z · s, clipped to the world's place at z = 1 (`legend::layout`'s world rect), so the legend and the hint stay in view [M0-D146].
- **Right panel** (300 px): `star.heading` and the star readout (§4.6); `inspect.heading` and the
  cell inspector (§4.6).
- **Banner:** over the top centre of the world, after an automatic slow-down (§1.8.5), until the
  player changes the rung.
- **Status bar** (24 px): `status.line`; [M0-D264] `status.line_one_step` when the steps per frame read 1.
- Selected tool, rung and view use `accent`; disabled items `text.secondary`.

### 4.3 Time controls
Rung buttons in ladder order; keys 1…n (§4.10). The banner key matches the event: ignition →
`banner.ignition`, the latch's cut → `banner.iron_breakup` [M0-D252], core collapse → `banner.core_collapse`, supernova → `banner.supernova`.
`time.speed_capped` replaces `time.speed` under §1.8.4's rule; `{actual}` takes two significant
digits. [M0-TJ2] Max's button reads `time.rung_max` and, at Max, the readout is always `time.speed_max`. The two
keys join §4.1's block and strings.rs together, in M0-T125 (before any build shows them), exactly: `time.rung_max = "Max"` and
`time.speed_max = "Speed max (running ×{actual})"`.

### 4.4 Tools, brush and elements
Brush, Eraser, Heat and Cool act on the cells under a disk of `tools.brush_size` cells radius (1–40,
default 8) while the left button is held (§1.12). The element list paints the selected element
(default Hydrogen — B2: "Paint hydrogen gas with the brush").

### 4.5 Presets
A preset button arms it; the next left click in the world drops it there (§1.12) or shows
`presets.no_room` for 3 s if it does not fit; Esc disarms. The notes state the mass and the ending
each preset reaches (B3, RT17 — guaranteed by G-END).

### 4.6 The star readout and the inspector
- **Star** (the selected object, §1.9.6), one line each: the stage label (`stage.*`; "Supergiant"
  rows when M ≥ M_up) · `star.mass` ([M0-D268] with the share of its cloud: M ÷ the most M the object has held since its
  id was given) · `star.fate` with `fate.*`, or `star.ending` with `ending.*`
  once a remnant holds (§1.9.5) · `star.age` · `star.rate` (hidden while paused) · `star.surface` ·
  `star.core` ([M0-D267] neither at the stage Black hole). No object: `star.none`; several objects: `star.select_hint` under the readout.
- **Cell** (the cell under the cursor): the mix — up to three species of ≥ 0.5 % by mass, joined by
  `inspect.mix_sep` — then `inspect.temperature`, `inspect.density`, `inspect.speed` (Mach =
  |u| / √(2Π/Σ)). Vacuum: `inspect.vacuum`. [M0-D267] Within a sink's accretion radius (§2.6), whatever the cell holds:
  `inspect.black_hole` alone, with the sink's mass. Cursor outside the world: `inspect.empty` (D6). [M0-D264] A line wider
  than the panel wraps between its readings only — after the mix's `·`, before a parenthesised reading («(Mach …)»,
  «(sandbox units)») — never inside one: every other space is drawn non-breaking (U+00A0); the texts stay the table's.

### 4.7 World actions
`world.clear` opens a dialog with `world.clear_confirm`, `world.clear_yes` and `world.clear_no`.

### 4.8 Errors
No adapter: the desktop app prints `SR-ERROR` + `error.no_adapter` and exits 3 (§3.3); a lost
device shows `error.device_lost` in a dialog and stops stepping. [M0-D207] A calibration the engine refuses (§2.11, G-CAL —
out of date, of another world, invalid or missing): the desktop app prints its `SR-ERROR calibration …` line and exits 6;
the web page shows `error.calibration` (srState "error", the `SR-ERROR` line in `srErrorDetail`); `error.no_adapter` there
is every other failure to start.

### 4.9 Web pages
Loading: `web.loading` centred on `bg.space`. Without WebGPU (Q4): `web.no_webgpu_title` as a
heading, then `web.no_webgpu_body` and `web.no_webgpu_browsers` as paragraphs, in `text.primary` on
`bg.space` — no canvas, no wasm.

### 4.10 Keyboard and mouse
| Input | Action |
|---|---|
| Space | Pause / Play |
| . (period) | Step |
| 1 … 9 · 0 | select numbered rung n · Max (§1.8.2) [M0-TJ2] |
| + or = / − | faster / slower |
| B · E · H · C | Brush · Eraser · Heat · Cool |
| [ / ] | brush size −2 / +2 |
| F1 · F2 · F3 · F4 | Glow · Heat · Element · Density view |
| Esc | disarm a preset |
| Delete | Clear world (opens the dialog) |
| left button | apply the tool, or drop the armed preset |
| right click | select the star under the cursor |
| hover | the cell inspector |
| mouse wheel · middle-button drag · Home | zoom in or out around the cursor · pan · back to the whole world [M0-R12, M0-T129] |

### 4.11 Design tokens
| Token | Value |
|---|---|
| bg.space | #05070D — the world's background and vacuum |
| bg.panel | #10141E |
| border.panel | #232A3A |
| text.primary | #E6EAF2 |
| text.secondary | #9AA4B8 |
| accent | #F2B33D |
| banner.bg / banner.text | #3A2A0B / #FFD27A |
| error.text | #FF6B6B |
| haze | #2A3550 (cold gas, §1.11) |
| font sizes | body 14 px · heading 18 px · banner 20 px · small 12 px (status line, preset notes); egui's default fonts |
| spacing | 8 px unit; panels 220 px (left) and 300 px (right); top bar 44 px; status bar 24 px |
| glow | threshold 0.8 · σ 3 px at half resolution · intensity 0.6 |
| heat map | stops at log₁₀ T_K = 1, 2.8, 4.6, 6.4, 8.2, 10: #000004, #3B0F70, #8C2981, #DE4968, #FE9F6D, #FCFDBF |
| density map | stops at log₁₀ Σ = −6, −3.5, −1, 1.5, 4: #440154, #3B528B, #21918C, #5EC962, #FDE725 |
| element colours | §1.5 |
| legend [M0-R12] | ~~44 px strip, 8 px under the world~~ [M0-D263] 50 px strip, 2 px under the world (text row 14 px, mark row 10 px, then the bar); title small (12 px); bar 12 px; tick marks 3 px, labels small; marks: a 10 px triangle over a 2 px line |
Maps interpolate linearly in linear RGB between stops and clamp outside.

### 4.12 Number formats (English: "," groups thousands, "." is the decimal point)
- **Mass:** 3 significant digits, `units.suns` ("1.00 Suns", "15.0 Suns", "0.0800 Suns"). [M0-D272] Under 0.001 Suns, judged
  after rounding, `units.suns_under` with the floor as a tick reads it ("under 0.001 Suns"); 0.0009996 Suns is "0.00100 Suns".
- **Temperature** (translated, §1.10.2): below 10⁶ K, 3 significant digits with grouping,
  `units.kelvin` ("5,770 K", "150,000 K"); 10⁶ to 10⁹ K, `units.kelvin_million` ("15.7 million K");
  above, `units.kelvin_billion`. [M0-D257] A reading — the star's surface and core, the inspector — above T_Si's 3.3 × 10⁹ K
  is `units.kelvin_over` with the cap as a legend tick reads it ("over 3.3 billion K"); a setting is never capped.
- **Age and rate:** the largest unit whose value is ≥ 1 — trillion, billion, million, thousand
  years, years, days (1 year = 365.25 days), [M0-D264] hours, minutes, seconds, milliseconds — at 3 significant digits
  ("4.57 billion years", "18.0 days", "7.20 hours", "3.00 milliseconds").
- **Speeds:** ladder rungs as written (×0.1 … ×1000); `{actual}` at 2 significant digits ("×42",
  "×0.83"); Max as `time.rung_max` [M0-TJ2 — TOP is no longer a rung, so never shown].
- **Inspector numbers:** 3 significant digits; scientific notation (1.23e-5) below 0.001 or at
  100,000 and above. **Mix percentages:** 3 significant digits ("73.5", "0.770").
- **fps** and **steps per frame:** integers; [M0-D264] steps per frame that read 1 take `status.line_one_step` ("1 step per frame").
- [M0-R12] **Legend ticks:** at every power of ten inside the shown range (both ends when fewer than two fall inside), with no
  trailing zeros — temperatures in the units above ("10 K", "100,000 K", "1 million K", "10 billion K"), densities by the
  inspector's rule ("1e-6", "0.001", "1", "1,000"); a label that would overlap its left neighbour is left out.

## §5 Non-regression guarantees (R8; PLAYBOOK §8)

### 5.0 How to read a row
Each guarantee states: the claim · its oracle and source · the tolerance, fixed now · whether it is
satisfiable at authoring (*by construction*, *measured*, *standard* — opinion from common practice —
or *UNVERIFIED*, then listed in §5.5) · its verify.json scope · its plant — the bug that must turn
it red, kept as `tests/plants/<plant>.patch` and applied only in a scratch copy by
`verify.py --redarm` (PLAYBOOK §A.2). A physics row passes only against its oracle within its
tolerance; a capture that looks right proves looks only (R8). Any adapter unless a row names one;
elsewhere a box-bound row reads `owed on <box>`. ⏱ marks a row that runs whole lives — it may take
over 10 minutes on ~~the Quadro~~ [M0-D240] the card that runs it (§6.4). A row's scripted edits come from an edits file (§2.12.5).

### 5.1 The laws
- **G-GRAV1 · the force law.** Maclaurin disk Σc√(1 − r²/a²): in-plane g(r) = −(π²GΣc/2a)·r (SM-E6,
  SM-O1). |Δg|/|g| ≤ 2 % at every cell with r ≤ 0.75a for a = 40; the largest error at a = 20 over
  the largest at a = 40 within [1.6, 2.4] (first order, SM-C1). *Measured* for the direct-sum force
  (SM-C1: 1.0–1.6 %); the central-difference force of §1.4.2 is unmeasured — if the first lot finds
  it over 2 %, the build convolves force kernels directly (two more inverse FFTs), the tolerance
  stays. Scope `grav-force` (GPU and CPU twin). Plant `grav-kernel-exponent`: K = −G/r^1.15.
- **G-GRAV2 · no net self-force.** An asymmetric blob (scenes/asym_blob.json: a disk and an
  off-centre rectangle): |Σ m·g| ≤ 10⁻⁵ Σ m|g| (SM-O4, Newton's third law). *By construction* (a
  symmetric kernel). Scope `grav-selfforce`. Plant `grav-kernel-shift`: the kernel offset one cell
  in x.
- **G-COLL · homologous collapse.** A cold Maclaurin disk (T_floor, Σc = 1, a = 40; heat and
  reactions off): r₅₀(t)/r₅₀(0) = cos²η with t/t_ff = (2/π)(η + ½ sin 2η), t_ff = ½√(a/GΣc) = 3.162
  — so 0.8368 at t = 0.5 t_ff and 0.5279 at 0.8 t_ff (SM-O2, SM-C2; my arithmetic), each within
  3 %. *Standard* (pressure is negligible at T_floor; the grid's force error is ≤ 2 %). Scope
  `collapse`. Plant `grav-half`: g × 0.5.
- **G-VIR · virial equilibrium.** The Sun-like preset 20 τ_dyn after ignition: |(2K + 2∫Π dA)/W + 1|
  ≤ 3 % (SM-O3; the sheet's 2K + 2∫Π dA + W = 0, SM-E2 with n = −1). *UNVERIFIED*. Scope `virial` ⏱.
  Plant `pressure-scale`: the pressure in the momentum flux × 1.2.
- **G-SOD · gas dynamics.** Sod's tube (SM-E14: ρ 1 | 0.125, P 1 | 0.1, at rest) on a 400 × 4 strip
  (bounce edges), γ = 2, at t = 80 t.u. (Sod's 0.2 on a unit domain, scaled to 400 cells), against
  the exact Riemann solution for γ = 2 computed in the test: the shock within 1 cell; L1 density
  error ≤ 2 % (SM-O5). *Standard* for second-order MUSCL at 400 cells. Scope `sod`. Plant
  `hll-swap`: the face flux takes the left state on both sides.
- **G-JEANS · no artificial fragmentation.** A disk cloud (U_th = 0.1|W|, a = 40) with a
  deterministic 1 % ripple (cos 3θ + cos 5θ), collapsing with J ≤ 1/4 everywhere until its central Σ
  is 100 × the start: exactly one object (§1.9.2) and no secondary density peak above 10 % of the
  central one (SM-O6, SM-E16). *UNVERIFIED*. Scope `jeans`. Plant `no-pressure-flux`: the pressure
  term dropped from the momentum flux.
- **G-HEAT1 · the diffusion law.** A Gaussian heat pulse in a uniform medium with a constant
  diffusivity χ (scene `test.constant_diffusivity`), heat only, bounce edges: σ²(t) = σ₀² + 2χt per
  axis within 1 %; total heat constant to 10⁻⁵ relative (SM-O7, SM-E21). *Standard*. Scope
  `heat-gauss`. Plant `chi-scale`: χ × 0.9.
- **G-HEAT2 · RKL2 matches explicit.** The same pulse by RKL2 against explicit sub-steps: σ² within
  1 % (SM-O8, SM-E18). *Standard*. Scope `heat-rkl2`. Plant `rkl2-s-minus-one`: one stage too few.
- **G-FLD · the flux limiter.** Thin gas (Σ = 10⁻⁴) around a hot spot: |F| ≤ c_sb a_r T⁴ (1 + 10⁻⁶)
  at every face (SM-E19). *By construction*. Scope `heat-limiter`. Plant `limiter-off`: λ ≡ 1/3.
- **G-STIFF · stiff heat** [M0-TJ4]. P5 alone (heat only), one pass of §0.5 [M0-TJ4]'s implicit step, on two scenes whose
  cells would need ≥ 500 RKL2 stages by §2.4.3's count on the start state (computed in the test):
  scenes/heat_hot.json — 64 × 64 helium, Σ 30, T 18,800, leave edges, the cold pressure off; Δt = 0.02, ~580 stages — and
  scenes/heat_rim.json — 64 × 64, a hydrogen disk (Σ 1, T 100, a = 20) ringed by 12 cells of Σ 2 × 10⁻⁶ at T 5, vacuum
  beyond, the cold pressure off; Δt = 0.01, ~11,500 stages. (a) T_floor ≤ T ≤ (1 + 10⁻⁵) max T⁰ in every gas cell (backward
  Euler's maximum principle); (b) the heat the grid lost equals the booked `radiated` within 10⁻⁶ on the twin, 10⁻⁵ on the
  GPU; (c) the twin's T solves the step: every gas cell's |C_i (T_i − T_i⁰) + Δt Σ_f F_f| ≤ 10⁻⁸ (C_i T_i⁰ + Δt Σ_f |F_f|);
  (d) the GPU's T against the twin's from the same f32 start — C-weighted relative L1 ≤ 10⁻⁴, every cell with Σ ≥ 10⁻⁴
  within 10⁻³ — and bit for bit the same when the step is carried over submissions of 8 rounds; (e) heat_hot's heat left
  (Σ C T over gas cells, after over before) within [1.0, 2.2] × the twin's after 64 passes of Δt/64 — backward Euler cools
  no faster than its refinement (computed 1.69 on a scratch model of the scene, 1.95 on a 32 × 32 copy; ≥ 2.46 with one
  damped Newton pass, 0.03 with the T³ frozen). *Standard* (backward Euler's L-stability and maximum principle), (e)'s
  band from the scratch model (milestones/m0/tasks/M0-TJ4.md). Scope `heat_stiff`. Plant `newton-one-pass`: P5 ends after
  its first Newton pass.
- **G-CORE · the cold ceiling** [M0-R4]. (a) The sequence: on the CPU in f64, §2.11 item 1's cold
  C/O disk has M(Σ_c) rising at every decade Σ_c = 10⁰ … 10⁸, each equilibrium's |2∫Π dA/W + 1| ≤
  10⁻³, and calibration's m_ch_sb within 0.5 % of c_sheet (K₂ₑ Y_e^{3/2})²/G², c_sheet the pure
  Π = KΣ^{3/2} sheet's eigen-mass computed in the test by an independent solver (Hachisu with Σ_max
  and the edge fixed) and within 10⁻³ of 1.4331; the same for neutron matter (m_tov_sb, K₂ₙ); the
  ring kernel gives the Maclaurin disk's potential within 10⁻⁴ (r ≤ 0.95a). (b) The ceiling: an
  equilibrium exists at 0.95 m_ch_sb, and none at 1.1 m_ch_sb (above every M_k). (c) With the
  relativistic branch removed (pure Σ²), R₉₀(M) flat within 3 % over M ∈ {0.25, 0.5, 1} × m_ch_sb
  (SM-O9; SM-E4: "For D=2, the radius is independent on mass" — the sheet's analogue, SM M2-B). (d) The
  grid holds a resolved cold disk: scenes/cold_co_disk.json — the grid's own SCF equilibrium (§1.4.2's
  kernel) of M = 100 C/O at T_floor with k1e × 6 by `overrides` (R₉₀ 18.8 cells), 64 × 64, bounce,
  gravity and hydro only: R₉₀ within 3 % of its start over 10 τ_dyn on the GPU and the twin, the GPU's
  final R₉₀ within 1 % of the twin's. The ceiling is a continuum limit (R → 0), so no grid run grades
  it (reports/cold_ceiling.md). (a)–(c) *Standard* (the SCF method; M3's values), (d) *measured*
  (1.62 % GPU, 1.65 % twin, RTX 5090, 2026-10-19). Scope `cold_core`. Plants `cold-exponent`: the
  relativistic exponent 3/2 → 1.6 in the EoS (no ceiling: M past 10⁵ at Σ_c 10⁸); `cold-gpu-pressure`:
  the GPU's cold pressure × 0.9 (d).
- **G-REST · a remnant at rest** [M0-TG2]. An unresolved cold remnant sits still and shines on its own heat (§2.7's
  hold, §2.3.4's walls; M0-R11, reports/unresolved_remnant.md) — the bounds the lead ruled at M0-R11, 2026-10-28
  («Measured bounds (Recommended)»), verbatim from the report's § Ruling: «the SCF disks at M 900 and 1,800, 10,000
  steps, held u = 0, floor_added over steps 1,000–10,000 ≤ 10, KE(10,000) ≤ 2 × KE(1,000); the step-450,000 window
  over 10,000 steps, floor_added ≤ 15 % of radiated». The disks: `calibrate`'s grid SCF cold C/O disk
  (`cold_disk_scene`: the shipped K's, T_floor, 64 × 64, bounce, gravity and hydro only) at M 900 and 1,800, on the
  twin and the GPU, each holding its momentum (grid + held) to 10⁻⁶ of Σm|u|. The window: M0-D67's crop of the
  Sun-like life's step 450,000 — the box (248, 144, 104, 104) of build/v9-sun-life/dumps/s_450000.bin in a 128 × 128
  leave world, every pass — as scenes/remnant_window.bin, on the GPU; the whole 600 × 400 window is read once, by
  M0-D71f. *Measured* on the twin by M0-R11 (a scratch build, 2026-10-28: held u = 0, floor_added 2.1 and 0, KE
  155 → 154 and 0 → 0; the crop 3.8 % — today's tree 7.2 × 10⁴, 2.9 × 10³ and 71.2 %); on the GPU [M0-D71f] (RTX 4090,
  2026-11-03): the disks as M0-D71c read them, the crop 3.85 % (1.24 % and 45.95 % by halves), the whole window 4.56 %
  (1.39 % and 51.6 %; reports/held_core.md). Scope
  `held_core`. Plant `held-wall-pressure-only`: a held wall's flux is §2.8's bounce flux, Π alone (the M 900 disk ran
  to KE 5 × 10⁶ on it, M0-R11).
- **G-CONS · conservation.** A whole Sun-like life (bounce) and a supernova (leave; the Massive
  preset ~~from its iron core~~ [M0-D226] from the cloud, through its iron core — §0.5 [M0-D226]): the mass invariant of §2.9 constant to 10⁻⁶ relative; momentum (grid
  + sinks + escaped + held [M0-TG2]) to ~~10⁻⁶ of Σm|u|~~ [M0-D186] 10⁻⁵ of the running peak Σm|u| (§0.5 [M0-D186]); [M0-D246] what the
  take-back gave back (`taken_back`, §2.9) ≤ 5 × 10⁻³ of the running peak Σm|u| at every checkpoint and at the life's end (§0.5 [M0-D214]);
  the energy invariant drifting ≤ 10⁻³ |W| per τ_dyn (SM-O10).
  Mass and momentum *by construction* ([M0-D195] mass with P4's f32 rounding given back, §0.5 [M0-D195]; [M0-D212] momentum
  with P4's whole update taken back, §0.5 [M0-D212]); energy *UNVERIFIED* — source-term gravity conserves it only
  approximately (SM, from memory): more drift calls for a conservative gravity formulation, never a
  looser bound (§0.4). Scope `conservation` ⏱. Plant `no-grav-work`: the energy source Σu·g dropped. [M0-D246] Plant
  `grav-net-self-force`: every box cell's g pulled 10⁻³ along +x — the take-back's bound reds it, the momentum invariant does not.
- **G-BURN · the rate law.** One cell, T pinned, flow off, k = AΣ^a f(T): H_burn (order 2)
  X = X₀/(1 + kX₀t); He_burn (order 3) X = X₀/√(1 + 2kX₀²t); Ne_burn (order 1) X = X₀e^{−kt} —
  X within 10⁻⁴ absolute down to X₀/10; heat gained = q·Δm within 10⁻⁵ relative; ΣX = 1 within
  10⁻⁶; every record's shares conserve mass at load (SM-O11). *By construction*. Scope `burn-cell`.
  Plant `q-double`: H_burn's heat applied twice.
- **G-ORDER · the ignition order.** A cell of equal parts H, He, C, O, Ne and Si heated at a steady
  rate: each group's specific power first passes ε* = 10⁻³ Q_H per t.u. in the order H, He, C,
  {Ne, O}, Si (SM-O12, K6). Exact. *By construction* (§2.5.1's order bound). Scope `burn-order`.
  Plant `swap-he-c`: T_He and T_C exchanged.
- **G-THERMO · the thermostat.** The Sun-like preset at X_H,c = 0.5: a +10 % kick to the central
  5 × 5 cells' ε_th returns T_c within 2 % of its prior value inside 3 τ_KH (τ_KH = |W|/2L, measured),
  and T_c never exceeds 1.5 × that value (SM-O13; SM-E24; SP-E1) — [M0-T101] read against the unkicked life's T_c at the same sim
  time (§0.5) — [M0-D245] that real-star case not graded (R22): kicked +0.10096 and +0.00544 at the window's end on linux-pc's
  RTX 5090, +0.03226 on laserax-ai-server's RTX 4090; the row grades its graders alone, on hand-made series. *UNVERIFIED*. Scope `thermostat`
  ⏱. ~~Plant `burn-heat-to-ledger`: H_burn's q booked but never added to ε_th.~~ [M0-D245] Plant `thermo-tol-wide`: the
  graders' return band 2 % → 3 % (`burn-heat-to-ledger`, H_burn's q booked but never added to ε_th, red only on the real-star
  case; its patch kept).
- **G-SINK · accretion.** A sink in a uniform bound cloud: grid + sink mass and momentum constant
  to 10⁻⁶ relative; no mass flows outward across r_acc (SM-O15, SM-E28). *By construction*. Scope
  `sink`. Plant `sink-momentum`: accreted momentum not given to the sink.
- **G-EDGE · both edges.** Bounce: the wall mass flux is exactly 0 and a pulse sent at a wall returns
  with its mass-weighted normal velocity within 2 % of −v₀; leave: mass lost from the grid equals
  `escaped` to 10⁻⁶ and inflow is exactly 0 (SM-O16). *By construction* (§2.8). Scope `edges`. Plant
  `wall-copy`: bounce ghosts copy instead of mirror.
- **G-REF · the CPU twin.** GPU f32 against the CPU f64 twin on three 64 × 64 scenes (a collapsing
  disk, a Sod strip, a burning field), 200 steps: relative L1 difference ≤ 10⁻³ in Σ and E, ≤ 10⁻⁴
  absolute in each X (SM §Oracles; ES-E20: floats differ between GPUs) — [M0-D185] read at the GPU's sim
  time after 200 steps (the twin's last step capped to land there), and the two sim times after 200 steps
  within 5 × 10⁻⁴ relative. *UNVERIFIED*. Scope
  `cpu-gpu`. Plant `cfl-gpu`: the GPU's CFL 0.4 → 0.39.

### 5.2 The squeeze, the endings, the stages, touch
- **G-SQUEEZE · the clocks' order** (K1–K3, K9; SM-O14). Sun-like main sequence: τ_KH/τ_dyn ≥ 10 and
  τ_nuc/τ_KH ≥ 10 (τ_dyn = √(R³/GM), τ_KH = |W|/2L, τ_nuc = X_H,c·M_core·Q_H/L, measured); the
  Massive preset's stage durations H > He > C > {Ne, O} > Si; main-sequence durations Sun-like >
  Massive > Giant. Orders exact; the gap of 10 is precedent, not proof (TW-E10–E12) — *UNVERIFIED*.
  Scope `squeeze` ⏱. Plant `q-h-tiny`: Q_H ÷ 100.
- **G-END · each ending as predicted** (RT17; B2, B3). The three presets end as their readouts
  predicted at the drop (white dwarf — [M0-D175] its centre's composition not graded; supernova then neutron star; black hole); and preset-shaped
  clouds at each calibrated threshold ÷ 1.25 and × 1.25 in sandbox mass (outside the ±10 % close-call
  band; [M0-D240] m_ign × 1.25 excepted — not graded, R22) end on their side as predicted — failed star / white dwarf, white dwarf / neutron star,
  neutron star / black hole. Exact. summary.json records whether S1 or S2 was enabled. *UNVERIFIED*
  (shell ejection, the explosion — SM). Scope `endings` ⏱. Plant `fate-swap`: the prediction uses
  M_up where M_BH belongs.
- **G-STAGES · the visible life** (B4–B6). The displayed stage ids contain these as a subsequence,
  in this order (parenthesised ones may be missing; other stages may appear between): sun — ~~cloud,
  (collapsing), protostar, main_sequence, h_shell, he_core, he_shell, planetary_nebula, white_dwarf~~ [M0-T103] (cloud),
  (collapsing), (protostar), main_sequence, (h_shell), he_core, ~~he_shell~~ [M0-D297] (he_shell), (planetary_nebula), white_dwarf;
  massive — ~~cloud~~ [M0-T103] (cloud), (collapsing), protostar, main_sequence, (h_shell), he_core, ~~c_burn, ne_burn and
  o_burn in either order~~ [M0-D169] (c_burn), (ne_burn) and o_burn in either order, si_burn, iron_core, core_collapse, supernova, neutron_star — its h_shell
  and he_core labels the "Supergiant" ones (§1.9.3); giant — ~~cloud~~ [M0-T103] (cloud), (collapsing), protostar,
  main_sequence, he_core, core_collapse, (supernova), black_hole. *UNVERIFIED*. Scope `stages` ⏱.
  Plant `no-push`: the radiation force zeroed (no planetary nebula while S1 is off).
- **G-TOUCH · touch any time** (B7: "Add gas to a shining star (it gets heavier and its fate
  changes), erase a chunk, heat or cool it"). Edits files: hydrogen painted onto the Sun-like preset
  at X_H,c = 0.5 until it weighs 1.25 × m_up_sb — ~~it then ends as a neutron star or black hole, as
  its new prediction says~~ [M0-D180] in a world whose edges bounce, it then goes supernova, as its new prediction says, and
  ends a neutron star or a black hole; the Massive preset at X_H,c = 0.5 erased from outside in down to
  ~~m_up_sb ÷ 1.25~~ [M0-D191] m_up_sb ÷ 2 — it then ends as a white dwarf. Exact. *UNVERIFIED*. Scope `touch` ⏱. Plant
  `edit-ignored`: P0 drops edits on non-vacuum cells.
- **G-FIT · every life fits the world.** Through each preset's life no bound gas
  (½|u|² + ε_th + φ < 0) denser than Σ = 10⁻² comes within 16 cells of an edge of the default world
  ([M0-D203] 800 × 800, §2.8) (D5's squeezed ladder); a fainter bound halo may [M0-T99a]. *UNVERIFIED* (a tuning target). Scope `fit` ⏱. Plant `preset-wide`: ~~preset radii × 3~~ [M0-D225] the preset dropped at the 600 × 400 world's centre (300, 200).
- **G-MULTI · several clouds allowed** (B15: "Allowed, one promised"). Two Sun-like presets
  240 cells apart, 20 τ_dyn: two objects with stable ids, no non-finite value, both readouts filled.
  *By construction*. Scope `multi`. Plant `one-object`: the tracker joins blocks across empty
  blocks.

### 5.3 Time, performance, determinism
- **G-WARP · warps never touch the physics** (TW-R2 T1). 2,000 steps of the Sun-like preset at ×0.1,
  ×1 and Max [M0-TJ2, was TOP], slow-down on and off: bit-identical dumps on one adapter. *By construction* (§1.3.4,
  §1.8.7). Scope `warp`. Plant `dt-from-frame`: Δt taken from the frame's owed time.
- **G-BOX · the box equals the world** (TW-R5 T2). The Sun-like preset, 2,000 steps, box against
  whole world: mass, momentum, energy and each species' mass equal within 10⁻⁶ relative (f64 sums);
  a blob at 0.35 cells per step aimed at the box's edge loses no mass in bounce mode (10⁻⁶). *By
  construction* (vacuum is static; FFT sizes differ in round-off only). Scope `box`. Plant
  `margin-zero`: the margin 8 → 0.
- **G-CAD · the gravity cadence** (TW-R5 T3) — only if §1.4.4 is built; [M0-TJ2] not built in M0 (§1.4.4): no
  scope `cadence`, no plant `cadence-16`. k = 4 against k = 1 on the
  settled Sun-like star: energy-ledger drift ≤ 10⁻³ |W| per τ_dyn; k = 1 whenever §1.4.4's conditions
  fail. *UNVERIFIED*. Scope `cadence`. Plant `cadence-16`: k = 16 with the quiet test off.
- **G-LATCH · the collapse caught within one step** (TW-R4). The Massive preset from an iron-core
  dump at Max [M0-TJ2, was TOP], slow-down on: no step runs after the first step whose N_Fe rate is > 0 within that
  frame; the next frame runs at ×0.1 with `banner.core_collapse`. Exact. *By construction*. Scope
  `latch`. Plant `latch-off`: the controller never zeroes the dispatches.
- **G-FPS · the frame rate** (RT16; B14, I4) [M0-TJ2]. `bench` ~~on linux-pc, adapter "Quadro RTX 4000" (the
  mid-range card: an RTX 2070 by its chip, ES-E21–E23)~~ [M0-D240] on the adapter the run opens, named in the report — any GPU
  of the project's boxes (§6.4; the Quadro RTX 4000's earlier figures, the mid-range card's — an RTX 2070 by its chip,
  ES-E21–E23 — kept as a reported reference: reports/top_speed.md, M0-T112, M0-T113, M0-T124), the Sun-like preset: from a mid-main-sequence dump,
  600 frames at each numbered rung, and the whole life at Max: no frame plans more steps than its N_max
  (§1.8.3; bench.json's `off_cap` = 0) — exact; p50, p95 and the slowest frame at each rung measured and
  reported beside the targets — p95 ≤ 16.7 ms at a numbered rung, ≤ 33.3 ms at Max, the slowest ≤ 50 ms —
  never a NO-GO and never a D (§1.8.6: "we do not block anything on performance"). *UNVERIFIED* (the clamp on
  ~~the Quadro's~~ [M0-D240] the card's real loop). ~~Box: linux-pc.~~ [M0-D240] Any box. Scope `fps` ⏱. Plant `no-clamp`: N_max ignored.
- **G-TOP · the top speed, as fast as the card goes** (B9; Q2) [M0-TJ2]. The same bench at Max, the
  slow-down off, from the drop until `stage:white_dwarf`: every frame plans exactly N_max steps at f_target
  30 (bench.json's `off_cap` = 0) — exact; life_wall_s and the mean speed (sim_time ÷ life_wall_s) printed and
  reported, never bounded (§1.8.6). *UNVERIFIED* (a whole life at Max on ~~the Quadro~~ [M0-D240] the card that runs it, named in
  the report — the lead's run when over 10 minutes, §6.4). ~~Box: linux-pc, Quadro.~~ [M0-D240] Any box, any GPU (§6.4). Scope `top_speed` ⏱. Plant `max-half`: Max plans ⌊N_max / 2⌋
  steps.

### 5.4 The product surface
- **G-WATCH · labels watch, never drive** (I2; B7's "every stage must come out of the physics, not a
  script"). A static scan: no file under crates/sr-engine/src/step/ or crates/sr-engine/shaders/
  names `observe`, `Stage`, `Tracker` or a calibration value other than the physics hash; the
  stand-ins read only state. *By construction*. Scope `watch-only`. Plant `stage-in-step`: `use
  sr_physics::observe::Stage;` added to the step module.
- **G-READ · the translations** (§1.10). Mass and temperature translations strictly increase over
  their whole range; each anchor maps exactly (10⁻⁹ relative); the presets read 1.00, 15.0 and
  40.0 Suns; the Sun-like preset's mid-main-sequence surface reads 5,772 K within 1 %; [M0-D257] its core at X_H,c = 0.35
  (`t_core_sun_sb`) reads 1.571 × 10⁷ K and T_H does not; T_Si reads the readouts' cap, 3.3 × 10⁹ K, every hotter temperature
  above it ("over 3.3 billion K": scope `formats`). *By construction*. Scope `readouts`. Plant `anchor-reverse`: two mass
  anchors swapped; [M0-D257] plant `core-anchor-t-h`: the anchor back on T_H; plant `reading-uncapped` (scope `formats`).
- **G-AGE · the age clock** (TW-R7). Over the Massive preset's life with G-TOUCH-style edits (~~paint
  +50 % hydrogen onto the core at X_H,c = 0.5; erase 30 % of the envelope later~~ [M0-T108] hydrogen painted onto the core
  at X_H,c = 0.5, raising X_H,c by ≥ 0.02; later, ≥ 20 % of the mass erased from the envelope — an edits file, §2.12.5) the age never
  decreases and no summary adds more than 10 × its stage's median increment ([M0-D231]: save one whose interval starts
  with the centre on the burn clock, k > 1 at c, §2.5.2 [M0-D165]); the Sun-like preset
  reaches its white-dwarf stage reading within a factor 1.5 of 1.21 × 10¹⁰ years (the τ_s sum at
  1 Sun, §1.10.4; SP's ~11 Gyr arithmetic); [M0-D256] the Sun-like preset with iron painted onto its main-sequence centre
  (scenes/age_iron.json) lowers X_H,c ≥ 0.05 and reads no summary over 10 × its visit's median from its first main-sequence
  tick. *By construction* and by calibration. Scope `age` ⏱.
  Plant `phi-unclamped`: Δφ < 0 not clamped. Plant `age-burn-unbounded` [M0-D256]: the fall not bounded by the reactions.
- **G-CAL · calibration matches the physics** (§2.11). calibration.json's physics_hash equals the
  embedded assets' hash [M0-D203] and its `measured.world` the default world's (§2.8); on a mismatch — a world named
  otherwise or none — the engine refuses (`SR-ERROR calibration out of date`, exit
  6; [M0-D203] the world's line names the file's world and the default). *By construction*. Scope `calibration`. Plant `const-drift`: one physics.json constant changed
  without recalibrating. [M0-D203] Plant `calibration-world-ignored`: the world check passes any world.
- **G-STR · the string table** (§4.1). crates/sr-app/src/strings.rs equals §4.1's block both ways —
  the same keys, byte-identical texts; web/index.html carries each `web.*` text verbatim. *By
  construction*. Scope `strings`. Plant `string-typo`: one character changed in `stage.supernova`.
- **G-LIC · no copyleft** (R7). `cargo metadata` over the workspace (native and wasm32 targets) and
  `npm ls --all --json` in web/: every package's licence expression has an alternative made only of
  MIT, Apache-2.0, Apache-2.0 WITH LLVM-exception, BSD-2-Clause, BSD-3-Clause, ISC, Zlib,
  Unicode-3.0, Unicode-DFS-2016, BSL-1.0, CC0-1.0, MIT-0, 0BSD or Unlicense; a missing licence or any
  other (GPL, LGPL, AGPL and MPL among them) is NO-GO and an ask (PLAYBOOK §4 Rule 2). *Measured* for the
  approved table (Q5); the transitive tree is measured by the first build. Scope `licences`. Plant
  `gpl-dep`: a path crate with `license = "GPL-3.0-only"` added to the workspace.
- **G-BOOT · the headless boot.** `launch.py smoke` of `headless-boot` (§3.6) is GO within 60 s and
  its summary.json parses against §2.12.2. *By construction*. Scope `boot`. Plant `scene-refuse`:
  the loader rejects `preset:sun`.
- **G-DESK · the desktop boot on a private display** (R4). `launch.py smoke` of `game-xvfb` — on
  win-laptop of `game-offscreen` (§6.6) [M0-TJ3]: /status reads "ready" within 90 s. *UNVERIFIED*
  (lavapipe presenting on Xvfb; an off-screen window presenting on Windows). Scope `desktop`.
  Plant `status-never-ready`: the status stays "booting".
- **G-WEB · the web build** (Q4; the web kept alive). `trunk build --release`, the `web` service,
  web/smoke.mjs (§6.2.3) loading `/?preset=sun&steps=200` in headless Chrome: srState reaches
  "ready" within 30 s and the dropped star is drawn — read from the canvas's own image (`toDataURL`), the 100 × 100 px at
  the world's centre (`srWorld`, §3.5) hold opaque pixels more than 2 levels off `bg.space` on a channel while the world's two
  corners read `bg.space` within 1 (egui-wgpu's dither) [M0-D144 — was "the canvas's central 100 × 100 px are not all black",
  which an empty canvas meets; a Chrome screenshot reads none of the WebGPU canvas]; `/?no-webgpu=1` shows
  srState "no-webgpu" and the three `web.no_webgpu_*` texts exactly; [M0-D207] `/?calibration=stale` (§3.5) reaches srState
  "error" with srError `error.calibration` exactly and the `SR-ERROR calibration` line in srErrorDetail. *UNVERIFIED* (WebGPU in
  headless Chrome on linux-pc — ES — and on win-laptop, §6.2.3). Box: linux-pc or win-laptop, each
  with §6.2.3's Chrome [M0-TJ3 — was "Box: linux-pc"]. Scope `web`. Plant `never-ready`: srState never
  set to "ready"; plant `web-preset-not-dropped` [M0-D144]: the URL's preset armed, never dropped, srState still "ready";
  plant `web-calibration-as-adapter` [M0-D207]: a refused calibration shown as `error.no_adapter`.

### 5.5 UNVERIFIED — the satisfiability register
G-VIR, G-JEANS, G-CONS (energy), G-THERMO, G-REF, G-SQUEEZE, G-END, G-STAGES, G-TOUCH,
G-FIT, G-FPS, G-TOP (their controller checks; the frame times and the life's wall time are reported,
never graded, and G-CAD is not built in M0 — [M0-TJ2]), G-DESK, G-WEB rest on runs not yet made, and on the model risks behind
them: a red giant forming at all in the sheet; shell ejection (S1's trigger); the explosion (S2's
trigger); the onion of burning shells in a ~60-cell star; K1's gap of 10; the post-main-sequence
cost per unit time; the sheet's Jeans length (SM, TW UNVERIFIED lists). Each is first measured by
the lot whose `Deliver:` builds its pass; a red row there becomes a D block — or, when the
tolerance or a FROZEN clause itself is at stake, a question to the lead; never a looser number
(§0.4).

## §6 Modes and environments (R5)

### 6.1 linux-pc, the desktop
Vulkan through wgpu (ES-E1). The adapter: `--adapter <substring>` (case-insensitive, against the
adapter's name; no match → exit 3 naming the adapters seen), else wgpu's high-performance preference
among adapters that can present to the window; printed as `SR-ADAPTER …` and shown in the status
line. linux-pc has three GPUs and drives its display from the Quadro (Hazards): every performance
number names its adapter~~, and G-FPS and G-TOP name "Quadro RTX 4000"~~ [M0-D240], G-FPS's and G-TOP's the card the
run opens (§6.4). Windows through winit on
Wayland or X11 (eframe `wayland` and `x11`); the lead's session is Wayland with XWayland (Hazards).

### 6.2 The web build
- **6.2.1** trunk 0.21.14 builds web/dist from web/index.html (wasm32-unknown-unknown, wasm-bindgen
  0.2.129, wasm-opt in release builds).
- **6.2.2 One set of shaders.** The native device is created with WebGPU's default limits (wgpu's
  `Limits::default()`), so whatever runs natively runs in the browser (TW-E15: 16,384 B of workgroup
  storage, 256 invocations, 8 storage buffers per stage); M0 uses no native-only feature.
- **6.2.3 The web smoke.** web/smoke.mjs (project code) launches the installed Chrome
  (/usr/bin/google-chrome, 155 — probed 2026-10-08) through playwright-core, headless, with
  `--headless=new --use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface
  --enable-unsafe-webgpu` — Chrome's guidance for WebGPU in headless Chrome on Linux with NVIDIA
  (https://developer.chrome.com/blog/supercharge-web-ai-testing, 2024-01-16, accessed 2026-10-08),
  its `--no-sandbox` left out — records srAdapter, and runs G-WEB's checks.
  tools/pb/capture_web.mjs launches Chromium with no flags (PLAYBOOK §A.5's source), so WebGPU
  captures go through smoke.mjs; the no-WebGPU page captures through capture_web.mjs as is.
  UNVERIFIED until the first web smoke runs (ES).
  **On win-laptop** [M0-TJ3, the lead's Q2]: the installed Chrome at `C:\Program
  Files\Google\Chrome\Application\chrome.exe` (154 — probed by M0-TE-win, 2026-10-08), headless, with
  `--headless=new --enable-unsafe-webgpu` — Chrome's own GPU backend on Windows (D3D12), the Vulkan flags
  above being Linux's (opinion) — its `--no-sandbox` left out; smoke.mjs picks the box's Chrome and
  flags. UNVERIFIED until the first web smoke runs there; the block that runs it names what it used.
- **6.2.4 Browsers without WebGPU (Q4) — FROZEN.** The lead, 2026-10-08 11:23 EDT: **"A 'needs
  WebGPU' page (Recommended)"**. They get §4.9's page. The game ships no CPU physics (the CPU f64
  twin is a test oracle, never shipped) and no browser threads (no SharedArrayBuffer, no COOP/COEP
  — ES).
- **6.2.5 Hosting:** none in this project [M0-TJ5]: the site, its box and every live deploy are `../tykun_games`'s, which
  deploys a build this project marks ready (R20; §0.5; reports/web_hosting.md is the record it reads); the smoke serves
  web/dist locally.

### 6.3 Headless (R4)
wgpu with no surface (ES-E19): frames go to an offscreen RGBA8 texture and are read back; no window
and no display needed. The CPU twin needs no GPU at all.

### 6.4 Long runs
calibrate, the ⏱ scopes and benches at low rungs can pass 10 minutes on ~~the Quadro~~ [M0-D240] any card; a run over 10
minutes is the lead's, in one visible terminal (PLAYBOOK §4 Rule 4; R2's exclusion). M0-TG places
them in V windows and splits what splits (`calibrate --only <item>`, one life per scope case).
~~Physics-only scopes may run on the RTX 5090 (`--adapter "RTX 5090"`) to stay short; timing scopes
never do.~~ [M0-D240] Any GPU of the project's boxes runs any scope, the timing ones included — linux-pc's RTX 5090
and Quadro RTX 4000, laserax-ai-server's RTX 4090 and RTX 3060, win-laptop's RTX 4080 Laptop (`--adapter <name>`,
`SR_TEST_ADAPTER`) — every number naming its adapter, a software rasteriser never a physics or timing run's card (§3.6's
`game-xvfb` window checks aside); a ⏱ scope's timeout is
sized to the slowest card that runs it, raised, never a re-run on another card (the plan's R21). [M0-TJ3] On win-laptop they run on the RTX 4080 Laptop (`--adapter "RTX 4080"`, §6.6) — the
same oracles and tolerances, longer runs; one over 10 minutes is the lead's.

### 6.5 Builds and caches
The disk is 82 % full (Hazards): cargo's target directory is `build/target/`, set by
`.cargo/config.toml` (`[build] target-dir = "build/target"`), because verify.py's scratch copies leave
`build` out by name and copy a repo-root `target/` or `.cache/` into every red-arm arm (M0-TH, measured)
[M0-TG — replaces "cargo's target/" and the shared `.cache/redarm-target/`]. Red-arm scratch copies may
share one CARGO_TARGET_DIR outside the tree, `~/.cache/sandbox-reactions/redarm-target/` (a cache, safe
to delete), so a plant rebuilds only the workspace's crates — for the dependencies' artifacts, never
for a binary a scope launches (two arms would race on one uplifted binary); the mechanism is M0-T1's,
written in docs/agent/testing.md [M0-TG]. web/dist/, node_modules/ and trunk's cache are git-ignored.
`~/.cargo/bin` is off the PATH (Hazards): commands call `~/.cargo/bin/cargo` or source `~/.cargo/env`
first.

### 6.6 win-laptop [M0-TJ3 — replaces "Later (R5): …", mirrored in the plan's Superseded section]
In play for every M0 block, the lot V's included (the lead, 2026-10-08, at M0-TJ3: reports/win_laptop.md
§ Ruling; R5, R15). Hostname Laser2025-20; the agent's shell Git Bash (the plan's Repo facts). DX12 or Vulkan
through wgpu under §6.1's adapter rule (Vulkan preferred where a name matches on two backends); the
adapters, probed by M0-TE-win: NVIDIA GeForce RTX 4080 Laptop GPU and Intel Arc Graphics — WARP (Microsoft
Basic Render Driver) too where wgpu lists it (UNVERIFIED). Windows through winit's Win32 backend: no Xvfb,
Wayland or X11 here.
- **The window's checks run off-screen** (the lead's Q3): `--offscreen-window` (§3.3) on the box's
  high-performance adapter; the service `game-offscreen` (§3.6) is the window, capture and UI-cost checks'
  route here where linux-pc's is `game-xvfb` or `xvfb-run` — the same /status ready signal (§3.4). UNVERIFIED
  until M0-T5 runs it; if it cannot reach "ready", the window tasks run on linux-pc (Q3's consequence).
- **Physics** (the lead's Q2; §6.4): a scope, a `calibrate` run or a probe ~~that names the RTX 5090~~ [M0-D240] runs here
  on the RTX 4080 Laptop — results agree across adapters within G-REF's tolerances (§6.7), never bit for
  bit; every number names its adapter (R13).
- ~~**Timing, never here:** G-FPS, G-TOP, the per-pass costs, step_cost.md and `--measure-ui`'s
  render_reserve_ms are the Quadro's (§6.1, §5.3; `box: laserax-ai`) and read `owed on laserax-ai` here (R15).~~
  [M0-D240] **Timing here too:** G-FPS, G-TOP, the per-pass costs, step_cost.md and `--measure-ui`'s render_reserve_ms run
  on the RTX 4080 Laptop like any scope (§6.4), every figure naming it; the Quadro's stay a reported reference (§5.3).
- **The web smoke:** §6.2.3's win-laptop line. **Launchers:** start.bat beside start.sh (§3.6).
- **Builds and caches:** §6.5 holds; `~/.cargo/bin` is on the PATH here; the disk is 97 % full (the plan's
  Hazards) — read the free space before a lot's first big build. The binary is `sandbox-reactions.exe`; a
  script never assumes the suffix away.

### 6.7 How far determinism reaches
Bit-identical on one adapter, driver and binary (§1.3.4); across adapters, results agree within
G-REF's tolerances (ES-E20).

## §7 Documentation — docs/agent/
Each lot's V checks the code against this contract and the page its lot owns.
| Page | Holds | From | First written by |
|---|---|---|---|
| architecture.md | the crates, modules, the pass order, data flow, the observer boundary | §1.1–§1.3, §1.9 | the first build lot |
| physics.md | the laws, the registries, the constants and their bounds, the stand-ins and their triggers | §1.4–§1.7, §2.1–§2.7 | each physics lot, for its pass |
| time_control.md | rungs, the frame loop, the cap, the latch, the 30-frames switch | §1.8 | the time-control lot |
| readouts.md | objects, stages, events, the translations, the age clock | §1.9, §1.10 | the observer lot |
| testing.md | §5's scopes and plants, the CPU twin, running headless, bench and calibrate | §3.3, §5 | M0-TH, then every lot that adds a scope |
| running.md | the launchers, adapters, the web build and its smoke, long runs | §3.4–§3.6, §6 | the first runnable lot |
Pages are English and dense; they cite this contract by section and never restate a number that this
contract or calibration.json holds — they point to it.
