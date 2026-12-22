# M0 superseded / retired — full text (the plan's `## Superseded / retired (§2.6)` points here)

Binding as if it sat in the plan (PLAYBOOK §2.6 P3, §11; R19). Moved byte for byte from the plan's Superseded section by M0-TC8,
2026-10-23 (the lead: «Superseded to an annex (Recommended)»); a later mirror (§2.6 P3) is appended at the end, the same shape.

## Superseded / retired (§2.6)
- R5's text, "linux-pc is the box for every M0 gate; win-laptop joins when the lead first runs a task there" (index:
  "Boxes: linux-pc for every M0 gate, win-laptop later") — superseded by M0-TJ3's ruling (the lead, 2026-10-08, Q1
  «Build and close lots anywhere»; reports/win_laptop.md § Ruling).
- Contract §6.6's text, "Later (R5): DX12 or Vulkan through wgpu; a scope that names linux-pc reads `owed on win-laptop`
  there until a task runs it." — superseded by §6.6 [M0-TJ3] (the same ruling, Q1–Q3).
- The goal paragraph's "the Windows laptop" among the items routed past M0 (reports/bootstrap.md §3: "The Windows laptop
  as a build box — later — when the lead first runs a task there") — superseded by the same ruling (Q1); Steam and a
  Windows release stay past M0.
- M0-D7's owed 20-of-20 whole-scope loop on win-laptop — N/A, retired by the lead (2026-10-08, M0-TJ3 Q4 «Skip it»); a
  later 0xC0000005 is a D with its faulthandler stack (Hazards).
- Contract §1.2's text "Features: eframe `wgpu`" (FROZEN, Q5) — superseded by contract §0.5 [M0-T5]: eframe
  `wgpu_no_default_features`, because `wgpu` re-enables wgpu's webgl and gles through egui-wgpu's defaults (the lead,
  2026-10-09, M0-T5: «wgpu_no_default_features (Recommended)»).
- Contract §5.4's G-LIC list ("a missing licence or any other … is NO-GO") — superseded by contract §0.5 [M0-T14]: one named
  exception, `epaint_default_fonts` with exactly `(MIT OR Apache-2.0) AND OFL-1.1 AND Ubuntu-font-1.0` (bundled fonts; the lead,
  2026-10-10, M0-T14: «Named exception (Recommended)»).
- Contract §5's scope names written with a hyphen (`grav-force`, `grav-selfforce`, `heat-rkl2`, `heat-limiter`, `burn-cell`,
  `burn-order`, `top-speed`, `watch-only`) and every block's scope name written so — superseded by contract §0.5 [M0-V2] and
  R17: the same names with `_` (the lead, 2026-10-10, M0-V2: «Yes, rename once (Recommended)»).
- Contract §2.12.3's dump header "`{"version": 1, "width", "height", "step", "sim_time", "channels": [§2.2's names],
  "sinks": [...]}`" — superseded by contract §0.5 [M0-T26]: the same plus `"resume": {"dt", "dt_next", "latch_since",
  "box", "box_args"}`, the step's records a bit-identical resume needs (the lead, 2026-10-11, M0-T26: «Add one header key
  (Recommended)»).
- R16, the commit line — every block's last message hands the lead `git add -A`, a commit `M0-<ID> <status>` and a push
  (the lead, 2026-10-10, after M0-T15) — N/A, superseded by PLAYBOOK v12.3 (2026-10-11, M0-TE-V12.3), ratified for every
  project at the bump: the lead, 2026-10-10, *"In V12.3 if we dont need git well have to remove that rule"*; a block's
  handoff ends without the line, a phase's commit gate (§10) stays the lead's, R16's text kept where it stands (Rules,
  m0_rules.md).
- Contract §2.8's "any width and height that are multiples of 8 within [64, 2048]" read with gravity on — superseded by
  contract §0.5 [M0-V4]: with gravity on, each axis at most 1024 cells (refused when the step is built, `headless` exit 4);
  [64, 2048] stays with gravity off (the lead, 2026-10-12, M0-V4: «Cap at 1024 (Recommended)»).
- R9's « (3) red-arm it while you iterate » and « (5) run `verify.py --changed --base <named commit> --task <ID>` » (index:
  « own scope until green → `verify.py --redarm <scope>` → plan edits → `verify.py --changed` once, last »), R10's
  « `python3 tools/pb/verify.py --changed --base <the last commit gate's SHA> --task <its ID>` … the base a named commit,
  never `HEAD` », R15's « The claim run's base stays the last commit gate's SHA (R10). » and the budget line's « over it,
  a TR fires » read raw — superseded by PLAYBOOK v12.3 §4 Rule 4 (the task's own start, the two tiers and the sweep, the
  TR trigger at an idle box — ratified for every project, the lead, 2026-10-10: "Per check, sweep at phase end
  (Recommended)"), applied by M0-TE-V12.3, 2026-10-11, where each stands [M0-TE-V12.3].
- Contract §3.6's launcher text « wait for Enter, `launch.py stop` » (start.sh) and « `py -3.12 tools\pb\launch.py stop` »
  (start.bat) — superseded by contract §0.5 [M0-D28]: `launch.py stop <the service it started> --task launcher`, because
  launch.py's records are the box's and a bare stop took a parallel scope's server (the lead, 2026-10-13, M0-D28:
  «Launchers stop their own (Recommended)»).
- Contract §5.3 G-BOX's "2,000 steps … mass, momentum, energy and each species' mass equal within 10⁻⁶ relative" —
  superseded by contract §0.5 [M0-T39]: every sum at 10⁻⁶ at step 200 (the box inside the world), the masses at 10⁻⁶ at
  2,000, the blob on its masses; gravity's FFT round-off grows to 3.1 × 10⁻⁶ of momentum by 2,000 (the lead, 2026-10-13,
  M0-T39: «1e-6 at step 200 (Recommended)»).
- Contract §5.1 G-REF's "≤ 10⁻⁴ absolute in each X" — superseded by contract §0.5 [M0-V5]: each X where both runs hold
  Σ ≥ 100 × Σ_vac, the band unchanged; over every cell the vacuum's floor gas reads 2.2 × 10⁻³, 4.8 × 10⁻⁷ once the vacuum
  carries the gas's own composition (the lead, 2026-10-13, M0-V5: «Amend G-REF (Recommended)»).
- Contract §5.1 G-SOD's "on a 400 × 4 strip (bounce edges)" — superseded by contract §0.5 [M0-V5]: a 400 × 64 world of
  identical rows, the twin graded on its first four, the GPU on all 64; §2.8 refuses a side under 64 cells (the lead,
  2026-10-13, M0-V5: «Amend G-SOD (Recommended)»).
- Contract §2.4.3's "If s > 32 in any step the run prints `SR-WARN heat stages <s>`" read as running s stages — superseded by
  contract §0.5 [M0-T42]: the GPU's P5 runs at most 32, capping the faces of each cell that alone would need more (sun_disk's
  rim needs up to 3,803; the lead, 2026-10-14, M0-T42: «Throttle stiff faces (Recommended)»).
- Contract §2.12.3's "then each channel as a little-endian f32 plane in §2.2's order, row-major" (with [M0-T26]'s `resume`) —
  superseded by contract §0.5 [M0-D33]: when the run runs P5, F's two f32 planes follow the 14 channels, flagged by
  `resume.flux`, and `--load-dump` restores them (the lead, 2026-10-14, M0-T43: «Dump carries F (Recommended)»).
- Contract §1.6.1's "f(T) = Σ_k w_k (T / T_k)^{ν_k} for T ≥ T_thr, else 0" — superseded by contract §0.5 [M0-D34]: each term
  Gamow-shaped, w_k (T/T_k)^{−2/3} exp(τ_k (1 − (T_k/T)^{1/3})), τ_k = 3ν_k + 2, on the twin and the GPU (the lead, 2026-10-14,
  M0-D34: «Gamow-shaped terms (Recommended)»); built by M0-D35.
- Contract §2.4.3's "an implicit solver is a PLAN decision" and §0.5 [M0-T42]'s 32-stage face cap — superseded by contract §0.5
  [M0-D34]: P5 runs unthrottled, an implicit solve on the GPU within the player's frame budget (the lead, 2026-10-14, M0-D34:
  «Implicit solver (Recommended)»; "make sure itll be able to run on the players hardware however haha"); specified by M0-TJ4,
  the cap standing until its build lands.
- Contract §2.4.3's stepping — RKL2, its stage count s, "coefficients frozen at the start of P5", `SR-WARN heat stages <s>` —
  with §0.5 [M0-T42]'s face cap, §1.3.2's P5 row and §1.7's heat row — superseded by contract §0.5 [M0-TJ4]: one implicit
  step in u = a_r T⁴, the light law frozen at the pass's start and the heat exact by Newton passes, Jacobi-PCG on the GPU, the
  heat balance closed, a hard step carried into the next submission, P5 ≤ 0.5 ms a step on the Quadro (the lead, 2026-10-14,
  M0-TJ4: «Re-solve heat, light law fixed (Recommended)», «≤ 0.5 ms per step (Recommended)», «Speed gives first
  (Recommended)»); built by M0-T117–M0-T122, the cap standing until M0-T119 lands.
- Contract §0.5 [M0-TJ4] (7)'s "P5's mean ≤ 0.5 ms per step on the Quadro RTX 4000" (and the line above's "P5 ≤ 0.5 ms a step on the Quadro") — superseded by contract §0.5 [M0-T122]: the cost is accepted as measured, 0.6189 ms a step (idle Quadro, median of 3), no ceiling and no cost block (the lead, 2026-10-14, M0-T122: "I accept the timing as it is … no need to write a D task for that. Just make sure it is known").
- Contract §5.1 G-HEAT2's "RKL2 matches explicit … Scope `heat-rkl2`. Plant `rkl2-s-minus-one`" — superseded by contract §0.5
  [M0-TJ4]: the implicit step against its own system's solve, backward Euler's first order, scope `heat_implicit`, plant
  `solve-two-rounds` (the same answers).
- Contract §0.5 [M0-TJ4] (6)'s "the only ceiling, 16 passes or 4,096 rounds in one step" — superseded by contract §0.5 [M0-D37]:
  64 passes or 4,096 rounds, GPU and twin, no tolerance changed — a heating front through cold gas moves about a cell a pass
  (sun_disk's steps 340–347: 17–37 passes on the GPU) (the lead, 2026-10-14, M0-D37: «Raise to 64 (Recommended)»).
- Contract §5.1 G-FLD's "|F| ≤ c_sb a_r T⁴ (1 + 10⁻⁶) at every face" read on F — superseded by contract §0.5 [M0-TJ4]: the bound
  on the law each pass freezes (its start-state flux); F, now the flux the step moved, is not bounded where cold thin gas heats
  within a pass (the same answers).
- Contract §5.1 G-ORDER's "A cell of equal parts H, He, C, O, Ne and Si heated at a steady rate" read as a cell left to burn —
  superseded by contract §0.5 [M0-V6]: the composition held at equal parts, each group's instantaneous power read along the ramp
  (a burning cell's carbon never passes ε*: C_alpha spends it, M0-T44b) (the lead, 2026-10-15, M0-V6: «Amend G-ORDER
  (Recommended)»).
- Contract §5.1 G-BURN's "X within 10⁻⁴ absolute down to X₀/10" with no burn_dx named — superseded by contract §0.5 [M0-V6]: the
  band graded with burn_dx = 10⁻⁴; the shipped 0.1 reads 2.76 × 10⁻² (the lead, 2026-10-15, M0-V6: «Amend G-BURN (Recommended)»).
- Contract §2.6's Motion, "kick-drift-kick with the grid's g at the sink (bilinear) plus the other sinks' pull softened by r_acc" —
  superseded by contract §0.5 [M0-V7]: a sink feels the exact reaction of its own softened pull on every gas cell (a fixed-order
  sum), two sinks pull softened by the pair's larger r_acc, graded like G-GRAV2 at 10⁻⁵ (the lead, 2026-10-15, M0-V7: «Equal and
  opposite (Recommended)»).
- Contract §5.1 G-JEANS's "A disk cloud (U_th = 0.1|W|, a = 40) … collapsing … until its central Σ is 100 × the start" —
  superseded by contract §0.5 [M0-T62]: U_th = 0.05|W| and the cold pressure off through `overrides`, the 100 ×, J ≤ 1/4, one
  object and 10 % bars unchanged; the 0.1|W| cloud turns round at Σ_max 62.7 and never meets 100 × (the lead, 2026-10-16,
  M0-T62: «U_th = 0.05|W|, keep 100× (Recommended)»).
- Contract §1.9.2's "L (radiated ÷ the frame's sim time)" over the object's own blocks, §1.9.4's ignition "at L_H ≥ 0.5 L" and
  §1.9.3's main_sequence row "L_H ≥ 0.5 L" — superseded by contract §0.5 [M0-D53]: L adds the light of every block outside the
  listed objects to the object whose member block is nearest; ignition and main_sequence at 0.5 L ≤ L_H ≤ 2 L (the lead,
  2026-10-16, M0-V18: «Nearest star (Recommended)», «Burning matches light (Recommended)»).
- Contract §2.5.1's initial ladder "T_H 100", "T_He, T_C, T_Ne, T_O, T_Si 140, 196, 274, 300, 420" and T_H's role "the settled
  Sun-like core runs near μc²/2 ≈ 114", §2.5.3's and §2.7's T_ν "166" and §2.7's a_r "4 × 10⁻⁷" — superseded by contract §0.5
  [M0-D50]: the ladder × 0.56 together (T_H 56 … T_Si 235.2, T_ν 93) and a_r 4 × 10⁻⁵, every bound unchanged; the core settles
  near T_c 36 (the lead, 2026-10-16, M0-V18: «Keep white dwarfs, D50 writes (Recommended)»).
- Contract §1.8.2's "then TOP itself … a Sun-like life in ~10 s at the top rung (B9)", §1.8.6's "At TOP only, f_target becomes
  30 when N_max at 60 binds in ≥ 30 of the last 60 frames, and returns to 60 after 120 consecutive frames …" and "If TOP cannot
  hold at 30 either (G-TOP red on the Quadro), the build stops and the lead is asked again …; shortcut jumps and a slower top
  speed stay unruled", §5.3 G-TOP's "life_wall_s ≤ 12 … Red at 30 frames, the build stops for the lead (§1.8.6)", and the goal
  paragraph's "normal to a Sun-like life in about ten seconds" and "— M0-R3 checks that the top speed can hold it, and a
  shortfall comes back to the lead at M0-TC" — superseded by contract §0.5 [M0-TJ2]: the top rung Max, as fast as the card goes,
  nothing in M0 blocked on performance (the lead, 2026-10-18, M0-TJ2: «we go as fast as the card goes. We dont compromise physics
  over performance for now, maybe later in another milestone will we optimize further but not now, we do not block anything on
  performance»; reports/top_speed.md).
- Contract §2.11 items 1–2 (a = 12 disk, bisection), §2.3.2's "1.77 K₂'²/G²", §2.7's K rows and sigma_bh 4,000, §2.6's "≥ 4 × ns_sigma_max_sb"
  and §5.1 G-CORE — superseded by contract §0.5 [M0-R4]: the continuum ceiling 1.4331 K₂′²/G² from the EoS on the CPU, ns_sigma_max_sb = m_tov_sb,
  Σ_BH 6,000 (the lead, 2026-10-19, M0-R4: «Continuum SCF (Recommended)», «Raise to 6,000 (Recommended)»; reports/cold_ceiling.md).
- Contract §5.3 G-FPS's "p95 frame ≤ 16.7 ms … ≤ 33.3 ms once §1.8.6's switch engaged; the slowest frame ≤ 50 ms at any rung"
  read as bounds — superseded by contract §0.5 [M0-TJ2]: measured and reported, the clamp graded (the same answer).
- Contract §1.4.4's cadence "built only if M0-TG's budget needs it", §5.3 G-CAD and M0-T114 — N/A in M0, superseded by contract
  §0.5 [M0-TJ2] (the same answer: «We dont compromise physics over performance for now, maybe later in another milestone will
  we optimize further but not now»); routed past M0 (reports/top_speed.md § Routed).
- Contract §2.4.4's "E is unchanged by it (the work comes out of thermal energy)" read with no bound — superseded by contract §0.5
  [M0-D58]: the push's work capped at the heat the cell holds above its floor, s·Δt·f with s ≤ 1, GPU and twin (the lead,
  2026-10-19, M0-D58: «Cap the work (Recommended)»).
- Contract §1.3.2 P9's "non-finite guard every 64 steps" and §3.3's exit 5 read as the only scan — superseded by contract §0.5
  [M0-D59]: `headless` (GPU and `--cpu-reference`) and `bench` also scan the state after a run's last step (the lead, 2026-10-19,
  M0-D58: «Scan the last step (Recommended)»).
- Contract §1.4.2's "the energy source Σu·g, time-centred on the predictor's half-step velocity" — superseded by contract §0.5
  [M0-D64]: the work each face's mass flux does across φ, each cell keeping its own Σu·g share and the rest shared by mass
  (the lead, 2026-10-19, M0-D64: «Face work, mass-shared (Recommended)», «Record it, no build (Recommended)»).
- Contract §0.5 [M0-T62]'s "U_th = 0.05|W| … T 2.3666" (G-JEANS) and §0.5 [M0-T39]'s "every sum … within 10⁻⁶ of its scale at step
  200" (G-BOX) — superseded by contract §0.5 [M0-D66]: G-JEANS's cloud at 0.07|W|, G-BOX's every sum at step 100 (the lead,
  2026-10-20, M0-D66: «0.07|W| + file a D (Recommended)», «Grade at step 100 (Recommended)»).
- Contract §3.3's Calibrate line (`calibrate --adapter S --out FILE [--only <item>]`) — extended by contract §0.5 [M0-D72]:
  `[--resume <dir>]` reads an earlier invocation's finished lives back (the lead, 2026-10-20, M0-V9: «is there anything possible
  to do so that the long runs can be resumable? I started the first long run and I probably will need to leave»).
- Contract §0.5 [M0-TJ4] (6)'s "prints `SR-WARN heat unconverged …` — never silent" — narrowed for a `calibrate` life by contract §0.5
  [M0-D74]: counted into `heat_unconverged=<n>` (the progress line, progress.json, the run line), not printed; headless still prints
  (the lead, 2026-10-20, M0-D74: «try to silence those warnings in the command line»).
- Contract §2.11 item 4's "preset clouds run to their ending" — narrowed for m_up_sb by contract §0.5 [M0-D75]: its clouds run until
  `core_collapse` fires, a neutron star or a black hole shows, or their ending; m_bh_sb's and the presets' run to their ending (the
  lead, 2026-10-20, M0-V9: «Stop at core collapse (Recommended)»); its cost: `max_gas_speed` no longer sees an m_up life's gas after
  its collapse. Contract §3.3's Calibrate line gains `[--progress-every N]` (the lead: «make the number of steps an arg to the
  program, id like to try 1000 steps for larger stars and higher values for smaller stars»).
- Contract §2.12.3's dump and §3.3's headless line — extended by contract §0.5 [M0-D76]: beside each dump of a GPU run its observers'
  snapshot `dumps/s_<step>.observers.json`, and `--load-dump FILE --continue` goes on as the cut run would have (`--steps` and
  `--max-steps` from the life's start); without `--continue`, `--load-dump` as before (the lead, 2026-10-20, M0-V9: «can you add another
  task so that it can really resume at the current step or something?»).
- Contract §3.3's Calibrate line and [M0-D72]'s `--resume` — extended by contract §0.5 [M0-D77]: `[--checkpoint-every M]` (the save
  interval, apart from `--progress-every`) and a cut life continued from its last checkpoint instead of from step 0 (the lead,
  2026-10-20, M0-V9: «make sure that the number of display step and the number of save steps can both be arguments that can be set
  seeparately»); [M0-D76]'s snapshot gains `adapter`, `driver` and `physics_hash`.
- Contract §1.9.4's ignition as §0.5 [M0-D53] reads it, §1.9.5's "has held for 10 t.u.", §3.3's `ending` gloss "(… for 10 t.u.)" and §2.11
  item 3's failure "held for 20 τ_dyn" — superseded by contract §0.5 [M0-D78]: ignition on the light window or once the centre has burned a
  tenth of its hydrogen (`by` light|fuel), every remnant's ending at max(10 t.u., 20 τ_dyn) (`hold_t`), the observers' snapshot version 2
  with `x_h_max` (the lead, 2026-10-21, M0-V9: «Burnt fuel also counts (Recommended)», «max(10 t.u., 20 τ_dyn) (Recommended)»).
- Contract §2.5.1's "A per record … others 1 × 10⁻³" for N_Fe and §1.9.3's neutron_star row "X_n,c ≥ 0.5, |v_r| ≤ 0.05 √(GM/R), no sink",
  listed before supernova — superseded by contract §0.5 [M0-D79]: a_n_fe 100; neutron_star on Y_e,c ≤ 0.35, d_c ≥ 0.5, no sink, listed after
  supernova, the |v_r| term back with M0-D71 (the lead, 2026-10-21, M0-R5: «Rate + NS row (Recommended)»; reports/neutronization.md).
- Contract §3.3's `--progress-every N` («a line every N steps», [M0-D75]'s «nothing a life computes changes») and [M0-D77]'s «no chunk is
  shortened: nothing the life computes moves», read for a `calibrate` life — superseded by contract §0.5 [M0-D80]: one-step frames, each a
  progress line, while P5's ceiling or a core collapse holds (the state, never wall time), the snapshot's `one_step`, the line's numbers
  after `stage=` (the lead, 2026-10-22, M0-R6: «The physics (Recommended)», «File a D, build next (Recommended)»).
- Contract §0.5 [M0-TJ4] (4)'s «Jacobi-preconditioned conjugate gradients» — superseded by contract §0.5 [M0-D82]: Jacobi or a geometric
  multigrid V-cycle (Galerkin 2 × 2 levels, a 16 × 16 tile smoother, one coarse workgroup), the stopping test, tolerances and ceiling unchanged,
  Jacobi the default until M0-D84 (the lead, 2026-10-22, M0-R7: «(b) Multigrid V-cycle (Recommended)»); and M0-D82's `Deliver:` «|⟨Mx, y⟩ −
  ⟨x, My⟩| ≤ 10⁻⁴ |⟨Mx, y⟩|» — graded normwise, ≤ 10⁻⁷ ‖Mx‖ ‖y‖ (the lead, 2026-10-22, M0-D82: «Normwise ≤ 1e-7 (Recommended)»).
- M0-D38's ruled bound on heat_gauss's GPU pulse, «the edges' sum is held to 1e-7 of the pulse's heat», and M0-D83's `Deliver:` «every bound
  unchanged» read for it on the V-cycle — superseded by contract §0.5 [M0-D83]: on the V-cycle ≤ 10⁻⁵ of the pulse, (4)'s tolerance, Jacobi's
  10⁻⁷ kept (measured 5.9 × 10⁻⁷: the closure δ ≈ 4 × 10⁻⁷ lifts the floor's edge cells) (the lead, 2026-10-22, M0-D83: «V-cycle at 1e-5
  (Recommended)»).
- Contract §0.5 [M0-TJ4] (3)'s «the first iterate is the pass's start state (nothing kept from the previous step …)» and §2.12.3's dump
  layout — superseded by contract §0.5 [M0-D85]: on the V-cycle T⁰ + the last step's P5 rate × Δt, the rate the dump's 17th plane
  (`resume.rate`), zeroed on upload (the lead, 2026-10-22, M0-R8: «(c) Rate extrapolation (Recommended)»).
- Repo facts' «the claim run stays on linux-pc» (M0-D80) — superseded by R18: every GPU run, the tests and the claim, on laserax-ai-server
  (the lead, 2026-10-22, M0-D85: «run everything thats on the gpu, even the tests on laserax-ai-server, when executing tasks on laserax-ai»).
- Contract §2.5.2's sub-cycling and §1.7's reactions row, read for N_Fe (linearised backward-Euler sub-steps under burn_dx and burn_dt, the
  latch from any sub-step's rate) — superseded by contract §0.5 [M0-R10]: N_Fe in closed form over the pass's Δt before the other records
  sub-cycle, the latch at the pass's start; the twin since M0-D86, the GPU with M0-D87 (the lead, 2026-10-22, M0-R10: «(b) Exact N_Fe
  (Recommended)»).
- Contract §1.9.3's white_dwarf and planetary_nebula rows, read for any object mass — superseded by contract §0.5 [M0-D81]: each also needs
  M ≤ m_ch_sb (the run's own sheet ceiling), a heavier star's quiet degenerate centre reading iron_core until it collapses (the lead,
  2026-10-23, M0-D81: «Refuse above m_ch_sb (Recommended)»).
- Contract §1.9.3's neutron_star row as §0.5 [M0-D79] reads it, matching a centre that never passed core collapse — superseded by
  contract §0.5 [M0-D88]: it also needs the object's passed core collapse, so a centre neutronized inside one frame shows core_collapse
  and its event first (the lead, 2026-10-23, M0-D88: «NS needs a collapse (Recommended)»).
- Contract §0.5 [M0-TJ4] (6)'s «the only ceiling … commits the last iterate with (5)'s closure» — superseded by contract §0.5 [M0-D89]:
  past the ceiling the step commits by limited fluxes (each gas cell's outflow scaled to its heat above the floor, δ = 0), after the 40
  M₀ life's step 2,517 emitted 4.19 × 10¹⁶ from a cell holding 5.4 and its closure wiped the grid's heat (the lead, 2026-10-23, M0-D89:
  «Limited fluxes (Recommended)»).
- Contract §2.6's Formation («all four at one cell … Σ ≥ Σ_BH», a sink only from one cell's density) — superseded by contract §0.5
  [M0-R6]: a sink also forms at a local Σ maximum whose disk r ≤ 4 holds m_tov_sb or more, neutronized (Y_e ≤ 0.35 over r ≤ 3), with
  §2.6's other three tests, and takes the disk; Σ ≥ Σ_BH alone still forms one (the lead, 2026-10-23, M0-R6: «Mass sink, r=4
  (Recommended)»; built by M0-D90).
- Contract §5's G-WATCH («names … a calibration value other than the physics hash», a ban on every §2.11 key in the step code) —
  superseded by contract §0.5 [M0-D90]: the step may name `m_tov_sb`, computed in-process from the run's neutron sheet for [M0-R6]'s mass
  test, and names no `calibration` at all (the lead, 2026-10-23, M0-D90: «Named exemption (Recommended)»).
- M0-D90's Done-when «`--bracket 15000,15015`'s life 01 forms none (the massive preset's range)» — N/A, superseded by the lead's
  «Keep the rule (Recommended)» (2026-10-23, at M0-D90): measured on the RTX 4090, the 15,000 life's central fallback core holds 1.03 ×
  m_tov_sb within 4 cells from step 2,998 and forms its sink at step 3,044 as its collapse brings Y_e over r ≤ 3 to 0.35 (a fallback
  black hole); m_bh_sb's bisection lands between 4,572.394 and 15,000 and preset_mass_sb places the massive preset under it
  (tasks/M0-D90.md § The probe).
- Contract §1.9.3's core_collapse row, read for any object mass — superseded by contract §0.5 [M0-D92]: it also needs M > m_ch_sb (none
  refused without a ceiling), a lighter remnant's cold centre overshooting into N_Fe's gate reading white_dwarf or planetary_nebula as it
  bounces back (the lead, 2026-10-25, M0-D92: «No collapse ≤ m_ch_sb (Recommended)»).
- Contract §0.5 [M0-TJ4] (3)–(4)'s ends and (6)'s «the only ceiling», read with sums that may leave the float's range — superseded by
  contract §0.5 [M0-D93]: a pass's bounds or a round's sums not finite end the step there, unconverged, committed by limited fluxes
  with the warning, after the 20 M₀ life's step 16,127 read 17 NaN-stopped passes as converged and booked 3.4 × 10²⁵ radiated (the
  lead, 2026-10-25, M0-D93: «End it unconverged (Recommended)»).
- Contract §2.7's a_r and c_sb (4 × 10⁻⁵ after [M0-D50], 200) — superseded by contract §0.5 [M0-D94]: c_sb 400 and a_r 2 × 10⁻⁵, a_r
  c_sb held (the light, σ and K1 unchanged; the push halved, the bound 200), after the 20 M₀ life's gas passed c_sb/2 at 100.10 in the
  supernova's ejecta and 100.97 beside its black hole on the RTX 4090; the calibration measured again from item 1 (the lead,
  2026-10-25, M0-D94: «c_sb 400, a_r 2e-5 (Recommended)»).
- Contract §1.9.2's objects of blocks alone and identity by block mass (M0-T58's tracker: a sink's mass counted in its block) —
  superseded by contract §0.5 [M0-D70]: a sink no block of the summary holds is an object of its own, and a pair shares the common
  blocks' lesser gas plus each sink's lesser mass, the sink matched where its velocity carries it, after the 20 M₀ life's black-hole
  object took 59 ids as its sink crossed blocks (RTX 4090) (the lead, 2026-10-26, M0-D70: «Its own object (Recommended)», «Share by
  sink (Recommended)»).
- Contract §2.3.5's Δt reduced over the active box alone, an empty box giving the largest finite f32 (M0-T21) — superseded by
  contract §0.5 [M0-D96]: an empty box steps on the floor gas of hydrogen, C / [2 c_floor], after M0-D66's T 3 cloud froze its clock
  at t 11.0 and threw its sink to infinity once the sink had eaten the gas (RTX 4090) (the lead, 2026-10-26, M0-D96: «Floor gas's step
  (Recommended)»).
- Contract §3.3's `ending` "(any object holds a remnant stage for 10 t.u.)" as [M0-D78] read it, the life stopped and §2.11 items
  3–4 and 6 placed by the first object to hold its remnant — superseded by contract §0.5 [M0-D95]: a life's ending is its heaviest
  object's (a lighter object's `ending` logged, never stopping the run or placing it; `until.object` names the ending's object),
  after m_bh_sb's 20 M₀ life stopped on a 1,700 fragment's failed_star while its 30,618 black hole held (RTX 4090) (the lead,
  2026-10-26, M0-D95: «Heaviest object's (Recommended)»).
- Contract §1.9.2's identity on a split as [M0-D70] kept it, «the larger part on a split» keeping the id — superseded by contract §0.5
  [M0-D97]: the part holding the previous object's centre (its max-Σ cell's block, or its heaviest sink) keeps the id and its history
  whatever its share, the others new, after m_bh_sb's 11,200.210 life's ejecta kept the star's id and its neutron-matter core, a fresh
  id with no passed collapse, ended the life failed_star (RTX 4090) (the lead, 2026-10-26, M0-D97: «Id follows the centre
  (Recommended)»).
- M0-TZ's carried asks [M0-R1] ("Place the web release — hosting, CDN, ads, consent — in a milestone with the lead. Consent rules
  and revenue are the lead's to rule.") and [M0-R2b] ("place the site's game picker with the web release"), and [M3-TB1] whole —
  `../space_tykun`'s note for this project (its `milestones/m3/m3_contrat.md` §2.5, never pasted here): this project uploading its
  own build over SSH to `ubuntu@games-box` into `/srv/site/sandbox-reactions/`, the box's serving facts for that path, the shared
  origin's storage keys, the « Ready to go up » tracker line and "Place this game's web release — with M0-R1's hosting, CDN, ads
  and consent — in a milestone with the lead" — N/A — superseded by the lead's direction of 2026-10-27 (M0-TJ5's Ask: «I want
  them to know we're taking over the live push of their games and the website itself.»): the site, its picker, look and ads, the
  CDN, the consent rules, `games-box` and every live deploy are `../tykun_games`'s, and what the site needs from a build arrives
  from it as a flag through the lead (R20; M0-TZ's flag [M0-TJ5]) (the lead, 2026-10-27, M0-TJ5: «Confirm, as listed
  (Recommended)»).
- milestones.md's worklist item 4 ("Before the web release — an AWS account for a small Lightsail box with a Lightsail CDN in
  front, and the AdSense H5 Games Ads application; the consent rules for ads to rule") and reports/web_hosting.md § Routed to
  (M0-TZ places the web release; the worklist's AWS account and AdSense application) — N/A — superseded by the lead's direction
  of 2026-10-27 (M0-TJ5's Ask): the box exists (`games-box`, the $5 Lightsail bundle in Canada (Central), up since 2026-10-16),
  and the CDN, the AdSense application and the consent rules are the site's; the report stays, unedited, as the record
  `../tykun_games` reads (the same answer).
- Contract §6.2.5's "Hosting: none in M0 (reports/web_hosting.md feeds a later milestone)" — superseded by contract §0.5
  [M0-TJ5]: no hosting in this project, in M0 or after it; and reports/bootstrap.md §3's row « "run on a website" — a full web
  release | later, beyond M0's web smoke | after M0 » narrowed by the same: what M0-TZ places from it is this game's static web
  build, marked ready in the tracker (R20), its going live `../tykun_games`'s (the lead's direction of 2026-10-27, M0-TJ5's Ask;
  the same answer).
- Not retired, explicitly (M0-TJ5's negative scope): the web build — `web/` (Trunk, the wasm bundle, `web/smoke.mjs`), G-WEB and
  « a tiny web build kept alive from the first build lot »; contract §6.2.4's no browser threads and no COOP/COEP, which R20 now
  also holds for the site's ads; Steam; reports/web_hosting.md, kept as the record (`../tykun_games` reads it); the folder
  `/srv/site/sandbox-reactions/` on the box, `../tykun_games`'s to fill; an in-game ad break (H5 Games Ads at game breaks, as
  web_hosting.md records) — if `../tykun_games` rules one, its hook arrives as a flag and is built here; M0-TZ placing this
  game's own web build in a milestone with the lead.
- Contract §3.4's Desktop "`--status-port <port>` serves `GET /status` on 127.0.0.1", the bind failing with `SR-ERROR` when the port
  is taken — superseded by contract §0.5 [M0-D99]: a taken port moves to the first free one of 47811–47830, printed as
  `SR-STATUS-PORT <n>`; `SR-ERROR` only when none is free; §3.6 and launch.py unchanged (the lead, 2026-10-28, M0-D99: «(b) App
  side only»).
- Contract §0.5 [M0-D64]'s split of the face work ("cell i taking (½p_i + w_i(q − ½(p_i + p_j)))(φ_i − φ_j)Δt … and j the rest"),
  §0.5 [M0-D66]'s "G-JEANS's cloud at U_th = 0.07|W| (T 3.3132)" and the ledger's leave momentum band 5e-3 — superseded by contract
  §0.5 [M0-D68]: the diffusive flux's work, when a cost, paid first from the pair's relative motion (at most half its kinetic
  energy, by equal and opposite impulses), the rest shared by mass; G-JEANS back at 0.05|W| with J ≤ (1 + 10⁻²) × its start; the
  leave band 1e-2 until M0-D69 (the lead, 2026-10-28, M0-D68: «Relative motion first (Recommended)», «(1 + 10⁻²) × start
  (Recommended)», «Back to 0.05|W| (Recommended)», «1e-2 until D69 (Recommended)»).
- Contract §0.5 [M0-D68]'s "the ledger's leave momentum band 1e-2 until M0-D69" and the one-sided difference on the box's
  outermost ring (M0-T29's twin, M0-T31's shader) — superseded by contract §0.5 [M0-D69]: central differences in every cell of the
  box, the ring reading the zero-padded convolution's exact φ one cell past the box; the leave band 7e-3 (the lead, 2026-10-28,
  M0-D69: «7e-3 (Recommended)»).
- Contract §5.2's G-MULTI "20 τ_dyn" — superseded by contract §0.5 [M0-T74]: the run is to `sim_time:40` (about 11 τ_dyn), the two
  Sun-like clouds 240 cells apart falling into one object by 20 τ_dyn (the lead, 2026-10-28, M0-T74: «Shorten to 40 t.u. (Recommended)»).
- Contract §1.3.2's P1 row "Δt_n is the reduction P9 made at the end of step n−1" for a step whose P0 paints or drops (M0-T76: the
  first stroke into an empty world stepped on the floor gas's 0.4472 against its own 0.0673) — superseded by contract §0.5 [M0-D110]:
  P0 re-makes the CFL term over the box it left after a paint or drop, Δt_n the lesser of it and P9's (whose gravity term stands);
  every other step keeps its bits (RTX 4090) (the lead, 2026-10-29, M0-D110: «Gas-speed term only (Recommended)»).
- Contract §1.11's Glow bullet "bright pass on luminance > 0.8 at half resolution" (M0-T81 built it as written; M0-V11 measured that it
  blooms only 3,907–13,478 K matter, so star cores and a massive star's whole disk never glow) — superseded by contract §0.5
  [M0-D112]: the bright pass keeps a cell whose brightest channel (max R, G, B of the Glow view's cell image) is above 0.8; the rest of
  §1.11 and §4.11's glow unchanged (the lead, 2026-10-29, M0-V11: «Brightest channel > 0.8 (Recommended)»).
- Contract §1.11's Heat, Element ("vacuum black") and Density views and Glow's haze, which give vacuum no colour of its own (M0-T80 built
  §1.11 as written; M0-V11 measured the empty corners #000000 / #000004 / #440154 against §4.11's bg.space) — superseded by contract §0.5
  [M0-D113]: a cell whose blended Σ is below Σ_vac draws bg.space #05070D in every view, ahead of the view's formula (the lead, 2026-10-29,
  M0-V11: «bg.space in every view (Recommended)»).
- Contract §3.4's Web "`python3 -m http.server 47812 --bind 127.0.0.1 --directory web/dist`" and §3.6's `web` row "the static server on
  47812" (one fixed port, refused when held: VS Code's helper held it all evening on win-laptop and `web` and `desktop[launcher]` read
  NO-GO, M0-D65, M0-V11-win) — superseded by contract §0.5 [M0-D107]: the same command on 47840 with launch.json's `port_range`
  [47840, 47859], the next free port taken and printed when 47840 is held (the lead, 2026-10-30, M0-D107: «I want the launchers to
  automatically find the next free port, lets not be stopped by that»).
- Contract §4.2's "Selected tool, rung and view use `accent`" and its top bar with no widths (in an empty world only the Pause/Play
  label told a pause from a run, and pausing, a rung or the cap resized the button or the readout and moved the rest of the bar,
  M0-V12) — superseded by contract §0.5 [M0-V12]: the paused readout in `accent`, the Pause/Play button and the readout of one width
  each (the lead, 2026-10-30, M0-V12: «I dont like when an interaction in a bar moves the whole bar»).
- Contract §4.12's heading ("," groups thousands) as read for the speed readout's `{actual}` (unsettled since M0-T85: `sig2` wrote it
  ungrouped, format.rs's `actual_number` grouped) — superseded by contract §0.5 [M0-V12]: `{actual}` is never grouped, as the rungs
  ×1000 are written (the lead, 2026-10-30, M0-V12: «Ungrouped, ×4200 (Recommended)»).
- Contract §1.8.5's banner that "shows until then" and §4.2's "after an automatic slow-down", for a supernova at ×0.1 (it slowed
  nothing, so the core-collapse banner stayed and `banner.supernova` never showed in a life the player left alone, M0-V12) —
  superseded by contract §0.5 [M0-V12]: the supernova takes over a showing core-collapse banner, the rung unchanged (the lead,
  2026-10-30, M0-V12: «Supernova takes over (Recommended)»).

- Contract §1.11's fixed Glow brightness at 3,000 K and fixed Heat (log₁₀ T_K 1–10) and Density (log₁₀ Σ −6–4) maps, §1.12's
  settings kept by Clear and §4.2's hint under the world at scale s — superseded by contract §0.5 [M0-R12]: a Glow setting S (G3,
  today's at 3,000 K), each map's range with «Fit to view», the legend under the world, the zoom, all kept by Clear (the lead,
  2026-11-01, M0-R12: «G3 luminance dimming (Recommended)», «Range + Fit to view (Recommended)», «Under the world
  (Recommended)», «File a zoom block after R12's (Recommended)»).
- Contract §1.9.3's failed_star row on d_c alone («never ignited, d_c ≥ 0.5, L_H < 0.01 L») and its display hold showing any
  stage held 3 frames — superseded by contract §0.5 [M0-D134]: failed_star also needs the protostar's settled test, and the shown
  stage never steps back (no cloud, collapsing or protostar once ignited; before it, those three forward only; no cloud after a
  failed star) (the lead, 2026-11-02, M0-D134: «Must be settled (Recommended)», «Display holds (Recommended)»).
- Contract §1.9.3's white_dwarf and planetary_nebula rows without a motion test («ignited, d_c ≥ 0.5, L_nuc < 0.01 L …»,
  «… L_nuc < 0.1 L, M_unb ≥ 0.05 M», each M ≤ m_ch_sb by [M0-D81]) — superseded by contract §0.5 [M0-D140]: each also needs the
  settled test, |v_r| ≤ 0.05 √(GM/R) and 2P/|W| ≥ 0.8 (the lead, 2026-11-02, M0-D140: «(a) Settled test (Recommended)»).
- Contract §1.9.3's main_sequence row on the light window («L_H ≥ 0.5 L and X_H,c ≥ 10⁻³», 0.5 L ≤ L_H ≤ 2 L by [M0-D53]) —
  superseded by contract §0.5 [M0-D141]: an ignited object whose largest burning group is hydrogen (≥ 0.1 L_nuc, X_H,c ≥ 10⁻³);
  the window holds the ignition event alone (the lead, 2026-11-02, M0-D141: «(a) Largest group (Recommended)»).
- Contract §4.2's Centre and §4.6's star readout as listed (nothing marks a remnant) — superseded by contract §0.5 [M0-D138]: from
  core collapse on, a ring around each such object's centre in every view and zoom, and `star.remnant` under the fate or ending
  line (the lead, 2026-11-02, M0-D138: «Mark the remnant (Recommended)», «From core collapse on (Recommended)»).
- Contract §1.8.5's «with the setting off, steps run through events» and §4.2's banner «after an automatic slow-down» as the only
  ignition sign — superseded by contract §0.5 [M0-D139]: an ignition the slow-down's banner does not name shows
  `banner.ignition_notice` in the banner's slot for 5 s, the rung unchanged (the lead, 2026-11-02, M0-D139: «(a) Notice in banner spot»).
- Contract §5.4 G-WEB's «the canvas's central 100 × 100 px are not all black» (a Chrome screenshot clip) — superseded by
  contract §0.5 [M0-D144]: the canvas's own image (`toDataURL`) at the world's centre (`srWorld`, §3.5) holds opaque pixels more
  than 2 levels off `bg.space`, the world's corners `bg.space` within 1; plant `web-preset-not-dropped` (M0-D144, 2026-11-02, the
  lead at M0-V13: «File a D for a stricter case (Recommended)»).
- Contract §1.11 [M0-R12]'s «clamped so the world covers the centre area whenever it is larger» and §4.2's «clipped to the centre
  area» — superseded by contract §0.5 [M0-D146]: the zoomed world is clipped to the world's place at z = 1 (`legend::layout`'s world
  rect), the drag clamped so it covers that rect, the legend and the hint kept in view (M0-D146, 2026-11-02, the lead at M0-V13:
  «Keep the build (Recommended)»).
- Contract §2.3.4's scheme updating every cell, §1.4.2's sources with work at every face ([M0-D64], [M0-D68]), §2.7
  [M0-T19]'s P8 rules, §2.9's momentum «grid · sinks · escaped» with G-CONS's sum, §1.3.2's P4 and P8 rows and §2.12.3's
  dump — superseded by contract §0.5 [M0-TG2]: the held core — P8 holds a cold dense cell (σ_hold 10, η_hold 0.1, code
  constants until M0-D71g moves them into physics.json), P4 leaves it still behind reflecting walls with no work across
  them and one-way inflow, a momentum term `held`, the mask in dumps, a new row G-REST (the lead at M0-R11, 2026-10-28:
  «H, held core (Recommended)», «η 0.1 (Recommended)», «Measured bounds (Recommended)»; at M0-TG2, 2026-11-02: «Code
  now, move later (Recommended)»).
- Contract §2.3.4 [M0-TG2]'s and §1.4.2 [M0-TG2]'s one-way inflow into a held cell, and §5.1 G-REST's disk momentum to
  10⁻⁶ of Σm|u| — superseded by contract §0.5 [M0-D71]: no inflow (item 2 to M0-D71f, measured on the GPU lives), the
  disks' momentum printed and the `held` booking graded to 10⁻¹² on strip cases (measured by M0-D71: inflow took the M 900
  disk's floor to 392.6 against 10; source-term gravity drifts 1.4 × 10⁻² of Σm|u| with no hold; the lead at M0-D71,
  2026-11-02: «Walls only, inflow later (Recommended)», «Booking exact, disks reported (Recommended)»).
- Contract §1.4.2 [M0-TG2]'s and §2.3.4 [M0-TG2]'s held cell «its Σg·Δt booked `held`» with P2's whole field —
  superseded by contract §0.5 [M0-D149]: a held cell's spared Σg·Δt reads the pull of all but the held cells (φ_pull of Σ
  with the held cells emptied, plus the sinks), solved by P2 beside φ while a cell is held; the core's own pull is never
  booked (measured by M0-D149 on the RTX 4090: P2's f32 field nets ≈ 1.5 × 10⁻⁴ of Δt·Σ·g a step, 5 × 10⁻⁸ of its Σ|·|,
  and the held core carried it all — 2.0 × 10⁻³ of Σm|u| on the M 900 disk over 1,000 steps, the twin's 10⁻¹¹; the lead
  at M0-D149, 2026-11-03: «Free-gas field (Recommended)»).
- Contract §0.5 [M0-D71]'s «the disks' grid + held momentum printed, not graded», for the ledger's M 900 disk — superseded by
  contract §0.5 [M0-D151]: its `held` over 1,000 steps graded at or under the invariant's drift without `held` (measured by
  M0-D151 on the RTX 4090 with g_pull: 6.6 × 10⁻⁶ against 2.0 × 10⁻⁵; the lead at M0-D151, 2026-11-03: «Grade it
  (Recommended)»).
- Contract §0.5 [M0-TG2]'s items 1–2 as «the forms the build starts from», §2.7 [M0-TG2]'s hold test «its N_Fe rate is 0: X_Fe = 0
  or Y_eΣ ≤ Σ_N» with its release «or its N_Fe rate is > 0» and the ceiling-release fallback, §2.3.4 [M0-TG2]'s one-way inflow and
  §1.4.2 [M0-TG2]'s inflow face — superseded by contract §0.5 [M0-D71f]: no iron is ever held (X_Fe = 0, released once X_Fe > 0;
  built by M0-D152) and a held wall passes nothing either way, final (measured by M0-D71f on the RTX 4090: the gate form froze
  the 4,572 life's iron core at the gate and a dozen iron clumps of the 20 M₀ life, which formed no sink by step 8,807 where the
  tree before M0-D71's build forms one at step 2,600; the lead at M0-D71f, 2026-11-03: «Hold no iron (Recommended)», «Walls only,
  final (Recommended)»).
- Contract §0.5 [M0-R13]'s and §2.7's neutron hold gated by «the cell's object (§1.9.2)» against m_tov_sb, and §2.3.4's «none
  whose object reaches m_tov_sb» — superseded by contract §0.5 [M0-T130]: the gate reads the mass within r ≤ 24 cells of the
  cell, never the observer's object (G-WATCH), built and measured by M0-D153; until then no neutron-rich cell is held (measured
  by M0-T130 on the RTX 4090: the Massive object stays over m_tov_sb until step ≈ 3,600, its core already spread; P3's r ≤ 4
  disk held the Massive core but froze the 20 M₀ Repro's clumps, no sink by step 3,062, and was reverted; the lead at M0-T130,
  2026-11-03: «P3's disk mass (Recommended)», «Build it here (Recommended)», «Revert to M0-D152's rule (Recommended)», «Same
  gate, r ≤ 24 (Recommended)»).
- Contract §2.3.4's «MUSCL-Hancock with the monotonised-central slope limiter on primitive variables (Σ, u, v, Π, X_i)», Σ and Π
  limited apart everywhere — superseded by contract §0.5 [M0-D155]: the thermal bracket, a slope whose either face would hold
  Π/Σ above 2 × the largest of its three cells' takes Σ and Π flat on that axis, the twin and the GPU alike (measured by M0-D155
  on the RTX 4090: in the Massive life's step 3,326 a dense cell faced a thin one with its Σ and a third of its Π, c 691 against
  8–13, and P4 alone sent the thin cell to |v| 2,135, the twin alike; the life read 6 such leaps and 13 heat warnings without
  the bracket, none with it, ending neutron_star; the lead at M0-D155, 2026-11-04: «Thermal bracket, K 2 (Recommended)»).
- Contract §0.5 [M0-D76]'s observers' snapshot as [M0-D78] left it, «the observers' snapshot is version 2» — superseded by
  contract §0.5 [M0-D103]: version 3, its `watch` gaining `ages` (the age clock of summary.json's `age_years`), a version-2
  snapshot refused by `--continue` and not used as a checkpoint, scenes/sun_13593.observers upgraded in place with an empty
  clock (measured by M0-D103 on the RTX 4090: the Sun-like preset cut at step 768 and continued writes the unbroken life's
  `age_years`, 3,279,122.408 years; the lead at M0-D103, 2026-11-04: «Upgrade it in place (Recommended)»).
- Contract §0.5 [M0-R13]'s «N_Fe's q_ratio re-set so the collapse keeps nature's share — … the core's P4 heat over the heat N_Fe
  absorbs inside [7.5, 30] … the value M0-T131 measures and writes, K8's «not tuned» lifted for this one row» and §2.5.1's N_Fe row
  «−1.14 until M0-T131 writes the value» — superseded by contract §0.5 [M0-T131]: the bound is withdrawn for M0 and q_ratio stays
  −1.14 (K8, not tuned) (measured by M0-T131 on the RTX 4090, reports/nfe_cost.md: the bound is reachable, q −0.0092 reads 14.93,
  but lies in a shallow collapse and breaks life 01's neutron star; the lead at M0-T131, 2026-11-05: «Keep −1.14, BLOCKED
  (Recommended)», then «well do your recommendation»).
- Contract §5.2 G-FIT's «no bound gas (½|u|² + ε_th + φ < 0) comes within 16 cells of an edge of the default world» — superseded by
  contract §0.5 [M0-T99a]: no bound gas denser than Σ = 10⁻² within 16 cells of an edge, a fainter bound halo allowed (measured by
  M0-T99a on the RTX 4090, reports/lives.md § Tuning — the mass ladder: the Massive's bound edge halo peaks at Σ 7.6 × 10⁻³, its
  bound gas at Σ ≥ 10⁻² ≥ 30 cells from an edge, and no physics.json lever in its bounds empties the halo; the lead at M0-T99a,
  2026-11-06: «Reword G-FIT (Recommended)», «Density floor 10⁻² (Recommended)»).
- Contract §0.5 [M0-D37]'s «the ceiling is 64 passes or 4,096 rounds in one step, on the GPU and the twin» — superseded by contract §0.5
  [M0-D159]: 128 passes or 4,096 rounds, every tolerance unchanged (measured by M0-D159 on the RTX 4090, tasks/M0-D159.md: the Massive
  disk's step 930 needs 97 passes on the f64 twin and 94 on the GPU from the same P5 start; at 128 the life ends with no warning; the
  lead at M0-D159, 2026-11-06: «128 passes (Recommended)»).
- Contract §1.9.3's settled test on pressure alone («2P/|W| ≥ 0.8», the protostar's, failed_star's by [M0-D134], white_dwarf's and
  planetary_nebula's by [M0-D140]) — superseded by contract §0.5 [M0-D160]: the support counts the ordered rotation about c,
  2(P + K_t)/|W| ≥ 0.8, one test for the four rows, the observers' snapshot carrying K_t (an older one restores with K_t 0) (measured
  by M0-D160 on the RTX 4090: m_up_sb's light end, a cold iron core in a Keplerian disk, 2P/|W| 0.356 and 2(P + K_t)/|W| 0.93–0.95;
  the lead at M0-D160, 2026-11-07: «(b) Rotation counted (Recommended)», «All four rows (Recommended)», «Read missing as 0
  (Recommended)»).
- Contract §0.5 [M0-D78]'s ending hold «max(10 t.u., 20 τ_dyn), τ_dyn the object's at that frame» — superseded by contract §0.5
  [M0-D161]: τ is the degenerate centre's, √(r_deg³ / G M_in) over the blocks whose densest cell has Π_cold / Π ≥ 0.5, else τ_dyn;
  the snapshot carries `tau_deg` (an older one restores with none) (measured by M0-D161 on the RTX 4090: m_up_sb's life 08, a cold
  core mostly of 4–5 cells in a Keplerian disk of R₉₀ 76–148, τ_deg 0.28–12 against τ_dyn 20–50 — it ends at step 201,248 of its
  s_200000 resume, never before; the lead at M0-D161, 2026-11-08: «(a) Core's τ (Recommended)», «R₉₀ as today (Recommended)»).
- Contract §1.6.2's H_burn terms «(T_H, 4, 1) + (1.15 T_H, 18, 1)» and physics.json's T_He 78.4 (§0.5 [M0-D50]) — superseded by
  contract §0.5 [M0-D163]: the second term at 1.6 T_H and T_He 100 (measured by M0-D163 on the RTX 4090: the 1.15 term ran the
  Massive's centre to iron in one pass and flashed the Giant mid-main-sequence; 1.6 alone broke G-ORDER, T_He 100 restores it; the
  lead at M0-D163, 2026-11-09: «Crossing 1.6·T_H (Recommended)», «A: 1.6 + T_He 100 (Recommended)»).
- Contract §2.10's «a uniform temperature set so U_th = 0.1|W|» — superseded by contract §0.5 [M0-D163]: U_th = min(0.5, 0.1 ·
  max(1, M/M₀)²) |W| (measured by M0-D163 on the RTX 4090: the cold Massive and Giant overshoot at the bounce to T_c 91 and 153
  and flash; warmer they hold a main sequence, the Sun-like only cold; the lead at M0-D163, 2026-11-09: «0.1·max(1,M/M₀)², cap
  0.5 (Recommended)»).
- Contract §2.7's «a_r, c_sb, κ₀, k_cond 4 × 10⁻⁷, 200, 1, 0» as §0.5 [M0-D94] left it (a_r 2 × 10⁻⁵, c_sb 400) — superseded by
  contract §0.5 [M0-D163]: c_sb 800 and a_r 1 × 10⁻⁵, a_r c_sb held (measured by M0-D163 on the RTX 4090: at c_sb 400 the long
  main sequences lost 50–56 % of the Massive's and Giant's mass through the edge and moved every calibrated threshold; at ×2 each
  keeps main_sequence → he_core → iron_core with 4,790 and 9,564 sb left; the lead at M0-D163, 2026-11-09: «Curb the mass loss
  first (Recommended)», «Adopt c_sb 800 (Recommended)»).
- Contract §2.5.2's sub-cycling with no bound on a cell's heating but the sub-step limits (burn_dx, burn_dt) — superseded by
  contract §0.5 [M0-D165]: the burn clock, a cell's specific nuclear heating held to q_max = ε_th c_s / K_burn per unit time
  (K_burn = physics.json's `burn_k`, 10; 0 turns it off), the reactions and heat per unit mass unchanged (measured by M0-D165 on
  the RTX 4090: the Giant's centre went H → Fe inside one P6 pass at T 128.5 with X_H,c 0.72, the Massive's at T 115 with X_H,c
  0.17, whatever the step; with the clock neither life made iron to the cap and the Sun-like's ignition and main sequence were
  unchanged; the lead at M0-D165, 2026-11-10: «Burn limiter (Recommended)», «Rescope + file 2 Ds (Recommended)»).
- Contract §1.9.3's white_dwarf row settled by the settled test alone (as §0.5 [M0-D140] and [M0-D160] read it) — superseded by
  contract §0.5 [M0-D168]: settled, or at rest (|v_r| ≤ 0.05 √(GM/R)) on a wholly degenerate centre (d_c ≥ 0.9); the other three
  rows keep the test alone (measured by M0-D168 on the RTX 4090: m_up_sb's 3,351 sb life on the burn clock leaves a 7 × 7-cell C/O
  remnant at d_c 1.000 and rest whose 2(P + K_t)/|W| reads 0.779, shown main_sequence to the cap; the lead at M0-D168, 2026-11-10:
  «Degenerate at rest (Recommended)»).
- Contract §1.9.3's si/o/ne/c_burn rows on the star's L_g («the largest L_g and ≥ 0.1 L_nuc») and iron_core on its L_nuc, [M0-D50]'s
  T_Ne 153.4, T_O 168, T_Si 235.2 and §5.2 G-STAGES' massive c_burn and ne_burn — superseded by contract §0.5 [M0-D169]: the rows
  read what c itself burns, q̇_c,g by the rate laws (the largest, its fuel at c ≥ 10⁻³; iron_core once no fuel burns at c), the
  ladder T_Ne 118, T_O 122, T_Si 135, c_burn and ne_burn parenthesised (measured by M0-R15 and M0-D169 on the RTX 4090: the
  Massive's centre burns O, Si and to X_Fe,c 0.999 under a hydrogen shell that always leads — and that also burns in c's own
  4 × 4 block —, shown he_core / main_sequence / he_shell; on the new rows he_core → o_burn → si_burn → iron_core; the lead at
  M0-R15, 2026-11-10: «Ladder down + core labels (Recommended)»; at M0-D169: «Centre block (Recommended)», then «Centre cell's
  rates (Recommended)»).
- Contract §2.7's a_r 1 × 10⁻⁵ and c_sb 800 (§0.5 [M0-D163]) and §2.5.1's K_burn 10 ([M0-D165]) — superseded by contract §0.5
  [M0-D166]: a_r 6.25 × 10⁻⁷, c_sb 12,800 (a_r c_sb held, the push per unit flux ÷ 16) and K_burn 40 (measured by M0-D166 on the
  RTX 4090: the Massive reaches X_Fe,c 0.61 with 7,168 sb against 3,252, the Giant keeps 41,836 through its he_core against an
  eruption to 18,098, the Sun-like's collapse and main sequence to t 60 unchanged; the lead at M0-D166, 2026-11-10: «Push ÷16 +
  burn_k 40 (Recommended)»).
- Contract §2.7's hold test «it holds no iron, X_Fe = 0» and its release «X_Fe > 0 with X_n < 0.5» ([M0-D71f], as [M0-R13] and
  [M0-T130] kept them) — superseded by contract §0.5 [M0-D170]: held at X_Fe < 10⁻³ (a trace read as none), released once X_Fe ≥ 10⁻³
  with X_n < 0.5 (measured by M0-D170 on the RTX 4090: a trace of 2.35 × 10⁻⁹ kept the hold off m_up_sb's remnant, the floor pumping
  1,141 per step into its light; with the trace the floor falls to 3.2, the Massive from s_14000 ends neutron_star at t 372 instead of
  sitting pumped cold, the Giant unchanged; the lead at M0-D170, 2026-11-12: «Trace: X_Fe < 1e-3 (Recommended)»).
- Contract §2.3.4 [M0-TG2]'s held wall as a reflecting wall alone — the free cell keeping whatever momentum into the wall its
  update left it — superseded by contract §0.5 [M0-D172]: the wall is sticky, a free cell's momentum into a held face-neighbour set
  to 0 after P4's update, E as it is, booked `held` (measured by M0-D172 on the RTX 4090 and the twin: the standing infall round
  m_up_sb's held remnant fed P8's floor 1.26 per step, 13.5 % of its light; sticky, ~10⁻⁸ of it, the Massive's ending kept; the lead
  at M0-D172, 2026-11-12: «Sticky held wall (Recommended)»).
- Contract §0.5 [M0-D151]'s grade of the ledger's M 900 disk, «its `held` over 1,000 steps graded at or under the invariant's drift
  without `held`» — superseded by contract §0.5 [M0-D174]: the momentum invariant with `held` graded, its drift over 1,000 steps at
  most 10⁻³ of Σm|u| (measured by M0-D174 on the RTX 4090: under the sticky wall `held` swings in sign every ~50 steps, the old grade
  a coin flip, red at 1.13 × 10⁻² over 1.08 × 10⁻²; the invariant with `held` 6.3 × 10⁻⁴, a held core on P2's whole g 2.6 × 10⁻³;
  the lead at M0-D174, 2026-11-12: «Band 1e-3 (Recommended)»).
- Contract §2.5.1's K_burn 40 ([M0-D166], the Giant's helium event survived as pulses) — superseded by contract §0.5 [M0-D167]: K_burn
  15 (measured by M0-D167 on the RTX 4090: at 40 and 30 the Massive's hydrogen shell cannot burn its infall, the whole star collapses
  inside r ≤ 4 and no supernova follows; at 15–20 the Massive ends supernova then neutron_star and the Giant keeps its mass and ends a
  black hole; the lead at M0-D167, 2026-11-12: «burn_k 15 (Recommended)»).
- Plan M0-D175's Verify 1 «… he_core, he_shell, planetary_nebula, white_dwarf, ending white_dwarf, X_Fe,c < 0.5 · Fail: an iron core
  at c or no ending» and contract §5.2 G-END's Sun-like «white dwarf» read as nature's Sun's (C/O, after a planetary nebula) — superseded
  by contract §0.5 [M0-D175]: the Sun-like's ending white_dwarf, its centre's composition not graded; G-STAGES' sun he_shell and
  planetary_nebula M0-T103's to grade (measured by M0-D175 on the RTX 4090: the Sun-like contracts whole onto ~2 cells and ends
  white_dwarf at X_Fe,c 0.64 with no nebula, every in-bound ladder and the pre-[M0-D166] light alike; M0-V14's old physics ended iron
  too; the lead at M0-D175, 2026-11-13: «Keep shipped, amend (Recommended)»).
- M0-D165's Verify 1 Fail arm «a centre from X_H,c > 0.1 to X_Fe,c > 0.5 within 1 t.u.» (carried in M0-D167's Carried flags) —
  superseded by contract §0.5 [M0-D175] (the second entry): the flash it targets, X_H,c falling by more than 0.1 and X_Fe,c rising
  past 0.5 within 1 t.u. (measured by M0-D175 on the RTX 4090: the recalibrated Giant trips the letter on a centre holding X_H,c
  ~0.2 while its O/Si burns to Fe over ~8 t.u.; the lead at M0-D175, 2026-11-13: «Amend to the flash (Recommended)»).
- Contract §5.2 G-STAGES' sun row «cloud, (collapsing), protostar, main_sequence, h_shell, he_core, he_shell, planetary_nebula,
  white_dwarf» and the massive's and giant's «cloud» — superseded by contract §0.5 [M0-T103]: the sun's cloud, protostar, h_shell and
  planetary_nebula and the heavy presets' cloud parenthesised (measured by M0-T103 on the RTX 4090: the shipped lives never show them —
  the Sun-like's first displayed stage is collapsing and it ends with no nebula, the Massive and the Giant are born protostar;
  the lead at M0-T103, 2026-11-13: «Amend the rows (Recommended)»).
- Contract §5.2 G-STAGES' plant `no-push` (the radiation force zeroed) — superseded by contract §0.5 [M0-T103]: plants `stage-hold-one` and
  `stage-hold-long` (measured by M0-T103 on the RTX 4090: `no-push` leaves the Giant's and the Massive's displayed stages unchanged; the sun's
  nebula it removed is parenthesised; the hold plants turn the Giant red; the lead at M0-T103, 2026-11-13: «Amend the rows (Recommended)» — the
  plant swap is the same task's reading, declared).
- Contract §2.12.2's summary.json keys (`events`, `objects`, `until`, `timing`), which carried nothing of §5.2 G-END's «summary.json records whether S1 or S2 was enabled» — superseded by contract §0.5 [M0-T104]: the key `standins`, `{"s1": bool, "s2": bool}`, both false in every shipped run (measured by M0-T104 on the RTX 4090: every life of the `endings` scope writes it; the lead's «do task T104», 2026-11-15, the block's own Deliver — an addition, no value changed).
- Contract §5.2 G-TOUCH's paint row, «it then ends as a neutron star or black hole, as its new prediction says», in the default world (edge `leave`) — superseded by contract §0.5 [M0-D180]: the paint case runs with edges that bounce, its edits file unchanged, graded on a `supernova` event of the ending's object then a neutron_star or black_hole ending (measured by M0-D180 on linux-pc's RTX 5090: under `leave` the painted star outgrows the world and ends a white dwarf, 5,100–5,500 sb lost through the edges; under `bounce` it goes supernova then black hole; the lead at M0-D180, 2026-11-15: «Bounce + SN, NS or BH (Recommended)»).
- R18 (m0_rules.md § R18, the lead 2026-10-22 at M0-D85: every GPU run of a block executed on laserax-ai, the tests and the claim included, on laserax-ai-server's RTX 4090) — superseded by R21: every GPU run on linux-pc's RTX 5090 (the lead at M0-D181, 2026-11-15: «You can write in the plans standing rules that we can move back the tests to this PCs 5090 from now on. The tests and calibration, etc etc»; after the one-task exception «Use linux-pc's RTX 5090 this time», the R18 rsync refused by auto mode as the Hazard foresaw).
- Contract §1.4.2's «P4 adds the momentum source Σg and the energy source Σu·g, time-centred on the predictor's half-step velocity» as built (Σ_mid·g with g from P2's φ on Σⁿ, the face work across that φ, a held cell's Σ_mid·g_pull) — superseded by contract §0.5 [M0-D183]: Σ_src,mid·g_mid, the face work across φ_mid, Σ_src,mid·g_pull,mid, solved in P4 on the predictor's half-step Σ (the lead at M0-D183, 2026-11-15: «Half-step φ (Recommended)», «φ_mid too (Recommended)»; tasks/M0-D183.md).
- Contract §5.1 G-REF's «200 steps: relative L1 difference ≤ 10⁻³ in Σ and E, ≤ 10⁻⁴ absolute in each X» read at equal step count — superseded by contract §0.5 [M0-D185]: the states read at the GPU's sim time after 200 steps (the twin's last step capped to land there), the same bands, and the two runs' sim times after 200 steps within 5 × 10⁻⁴ relative (measured by M0-D185 on linux-pc's RTX 5090: a thin wind cell's Σ_vac flip parts the disk's clocks by 6.6 × 10⁻⁵ and read E 1.19 × 10⁻³ at equal steps, 1.4 × 10⁻⁴ at equal time; the lead at M0-D185, 2026-11-15: «Equal sim time (Recommended)», «5e-4 relative (Recommended)»).
- Contract §2.4.4's push «the cell gains s·Δt·f», each cell's alone (§0.5 [M0-D58]) — superseded by contract §0.5 [M0-D184]: each cell gains d_i − |d_i|·N/S (d_i = s_i Δt f_i, N and S the grid's net and gross push), E unchanged, before the sticky wall — the force moves no momentum of the grid, the light's recoil not kept (measured by M0-D184 on linux-pc's RTX 5090, 2026-11-16: the per-cell cap left +3.6 a step of a ±48 push at the Massive's collapse; the lead's «Net push removed (Recommended)»).
- Contract §5.1 G-CONS's «momentum (grid + sinks + escaped + held) to 10⁻⁶ of Σm|u|» — superseded by contract §0.5 [M0-D186]: to 10⁻⁵ of the running peak Σm|u|, mass still 10⁻⁶ relative (measured by M0-D186 on linux-pc's RTX 5090, 2026-11-16: with every route booked the supernova life drifts 4.4–5.0 × 10⁻⁶ of the peak — gravity's kick from P2's f32 FFT 4.9 × 10⁻⁶, a remainder in the outflow up to 4.8 × 10⁻⁶, the vacuum reset 3.7 × 10⁻⁸; a take-back of the kick's net is under one ulp; the lead at M0-D186: «Bound 1e-5 (Recommended)»; tasks/M0-D186.md).
- Contract §1.9.3's white_dwarf row «X_n,c < 0.5», the densest cell's X_n — superseded by contract §0.5 [M0-D189]: X̄_n < 0.5, the free neutrons' mass fraction over the object's member blocks' gas (measured by M0-D189 on linux-pc's RTX 5090, 2026-11-17: one held cell at c, σ 644.18 and X_n 0.535, kept the Sun-like bounce life's 2,940.8 sb remnant at X̄_n 0.190 from every ending row to the 400,000 cap; the lead's «Whole object (Recommended)»).
- Contract §1.9.3's core_collapse row «N_Fe is converting matter (L_N < 0)» with [M0-D92]'s «M > m_ch_sb» as its only arm — superseded by contract §0.5 [M0-D190]: it also matches, once (no collapse passed), an object of X̄_n ≥ 0.5 whatever its mass (measured by M0-D190 on linux-pc's RTX 5090, 2026-11-17: the erased Massive's 3,174–3,204 sb remnant, two cells wide at Ȳ_e 0.233 and X̄_n 0.48–0.50, 0.3–1.6 % under m_ch_sb, never ended — he_shell to the 600,000 cap; the lead's «Neutron-rich = collapsed (Recommended)»).
- Contract §5.2 G-TOUCH's erase row «the Massive preset at X_H,c = 0.5 erased from outside in down to m_up_sb ÷ 1.25 — it then ends as a white dwarf» — superseded by contract §0.5 [M0-D191]: erased down to m_up_sb ÷ 2 (four rings, the inner at 54 cells), the rest of the row unchanged (measured by M0-D191 on linux-pc's RTX 5090, 2026-11-17: at ÷ 1.25 the ~3,200 sb iron remnant goes neutron-rich and ends a neutron star; at ÷ 2 the life ends white_dwarf at step 99,976, 2,585.8 sb, X̄_n 0.035; the lead: «Erase deeper (Recommended)»).
- Contract §2.8/§2.9's energy `escaped`, the gas energy E the leave edge's boundary flux carries — superseded by contract §0.5 [M0-D182]: the gas energy plus the potential energy its mass takes with it, Δt·f_Σ·φ_mid at the edge cell (GPU and twin; no key added) (measured by M0-D182 on linux-pc's RTX 5090, 2026-11-17: the Massive's leave life moved the invariant by δm·|φ_e|, Δinvariant/Δm_escaped 30–42 against the edge's flux-weighted φ −37.5 → −22.7; booked, the windows over G-CONS 30 → 13 of 47, none before step 15,500; the lead's «Into escaped (Recommended)»).
- Contract §1.4.2 [M0-D183]'s «Σ_src,mid is Σ_src at the predictor's half step» — superseded by contract §0.5 [M0-D192]: Σ_src,mid is ½(Σⁿ + Σⁿ⁺¹), the midpoint of the step's own mass update by its HLL fluxes (GPU: a mid pass of `hydro_update`, then `hydro_mid`; twin alike) (measured by M0-D192 on linux-pc's RTX 5090, 2026-11-17: the predictor's centre, 3.8 sb short of the midpoint at step 15,500, made the faces' work miss ΔW — −0.4 to −0.7 a step at steps 15,501–15,504 (gravity and hydro alone), −6,199 and −9,963 in single steps at the bounce, reproduced to 0.15 from every-step dumps; with the midpoint ±0.12 a step, and the life graded with W at each step's end under 1.1 × 10⁻⁵ |W| per τ_dyn; the lead's «Midpoint, recomputed (Recommended)»).
- Contract §2.9's potential W = ½Σmφ read on P2's φ from the step's start (the block summary's Σm·φ, M0-T57's declared reading) — superseded by contract §0.5 [M0-D193]: φ at the step's end, 2φ_mid − φⁿ, when the step runs P2 and P4's half step (measured by M0-D193 on linux-pc's RTX 5090, 2026-11-17: the ledger's W lagged each step's own ΔW by half, up to 5,300 at a record, so the supernova life's energy case read 5 of 46 windows over (worst 5.72 × 10⁻³ |W| per τ_dyn) with the work exact; with W at the step's end 0 of 46, worst 1.2 × 10⁻⁵, and W matches the dumps' f64 ½Σmφ to 1.7 × 10⁻⁷ |W|; the lead's «End of step, 2φ_mid − φⁿ (Recommended)»).
- Contract §1.4.2's «so the masses that pull are the masses pulled and the pairs' pulls cancel» as exact, and §2.8/§2.9's bounce books nothing («escaped stays 0 in bounce mode») — superseded by contract §0.5 [M0-D194]: (a) the f32 net of the gas's pull on itself, Σ Δt·Σ_src,mid·g_mid over the free cells plus Σ Δt·Σ_src,mid·g_pull_mid over the held, on the gas's own field, summed exactly in fixed point, is taken back each step from the densest free cell's momentum; (b) bounce's walls' pressure impulse is booked `escaped` momentum (its mass, energy and species stay 0) (GPU and twin; no key added) (measured by M0-D194 on linux-pc's RTX 5090, 2026-11-19: the Sun-like bounce life's steps 1–15,000 drifted (−0.0348, −0.0044) — the kick net (−0.0371, −0.0097), the walls (+0.0032, +0.0035), the rest ≤ 2e-3 a term; with (a) and (b) 1.04 × 10⁻⁶ of the running peak, against 2.9 × 10⁻⁵; the lead's «Take-back, densest cell (Recommended)», «Book as escaped (Recommended)»).
- Contract §2.7 [M0-T19]'s «the momentum a vacuum reset removes is booked nowhere», and §2.4.4 [M0-D184]'s per-cell give-back |d_i|·N/S as f32 performs it — superseded by contract §0.5 [M0-D199]: (a) the reset's momentum is booked `vacuum_reset.mom_*` (P8's, two booked planes appended) and carried in the ledger's `momentum.escaped` (no key added; a 42-term snapshot restores them 0); (b) what f32 drops of the give-backs, summed exactly against −N, is given back at the densest free cell with K, each cell's share unchanged (GPU; the twin in f64 drops nothing) (measured by M0-D199 on linux-pc's RTX 5090, 2026-11-19: the Sun-like bounce life's steps 22,000–45,000 drifted (−6.3 × 10⁻², +6.5 × 10⁻²) — the vacuum reset (+6.7 × 10⁻², −6.8 × 10⁻²), the commit's give-back short of N by (4.2 × 10⁻³, 2.3 × 10⁻³); with (a) and (b) the 45,000-step life reads 3.40 × 10⁻⁶ of the running peak, against 7.88 × 10⁻⁵; the lead's «Into escaped (Recommended)», «Keep D184, settle rest (Recommended)»).
- Contract §5.1 G-CONS's «Mass … *by construction*» as P4's f32 update performs it, each cell's Σ − Δt·ΔF rounded to its own f32 and nothing given back — superseded by contract §0.5 [M0-D195]: P4's net Σ change over the box plus what the edges let out, summed exactly in fixed point, is given back each step to every free cell in proportion to its Σ, what f32 does not keep carried to the next step and dumped as `resume.mass_carry` (§2.12.3) (GPU; the twin in f64 rounds nothing) (measured by M0-D195 on linux-pc's RTX 5090, 2026-11-19: the Sun-like bounce life lost 4.7 × 10⁻³ sb from step 136,000 to its white dwarf with nothing else moving its mass, 1.27 × 10⁻⁶ of 3,136.720 (bound 10⁻⁶); with the give-back 6.7 × 10⁻⁸ at worst; the lead at M0-D195, 2026-11-19: «Take-back + carry (Recommended)», «Proportional (Recommended)»).
- Contract §1.9.3's display hold as §0.5 [M0-D134] reads it, the burning stages free to show after iron_core — superseded by contract §0.5 [M0-D201]: once iron_core, core_collapse, supernova, neutron_star or black_hole is shown, no burning stage (main_sequence, h_shell, he_core, he_shell, c/ne/o/si_burn) shows again, so the age clock earns none of their years there (measured by M0-T107 on linux-pc's RTX 5090, 2026-11-19: the touched Massive life showed main_sequence after iron_core at steps 22,235–24,155, X_H,c 0.05–0.11, its age 1.8 × 10⁷ → 8.9 × 10⁷ yr between steps 22,413 and 24,908; the lead at M0-D201, «Tracker, narrow (Recommended)»).
- Contract §2.8's default world «600 × 400 cells — the size the lead was shown (B13)», with the words that name it (§0.7's *cell*, the plan's goal paragraph «about 600 × 400 cells»), and G-CAL's refusal by physics_hash alone (§2.11, §5.4) — superseded by contract §0.5 [M0-D203]: the default world is 800 × 800 cells (§5.2's «the default world» with it); calibration.json's `measured` gains `world` and G-CAL refuses a calibration measured on another world or naming none, exit 6, until `calibrate` measures it again on the default (measured by M0-R16 on linux-pc's RTX 5090, 2026-11-20, reports/world_size.md § 2.2: the Giant's bound gas at Σ ≥ 10⁻² on the 600 × 400 edge at 76 of 167 checkpoints, no nearer than 114.5 cells to the 800 × 800 world's edge; the lead at M0-R16, 2026-11-20: «800 × 800 (Recommended)»; at M0-D203: «World in `measured` (Recommended)»).
- Contract §4.8's errors as the web page's only fatal texts, every failure to start the app on the page shown as `error.no_adapter` (crates/sr-app/src/web.rs, a stale calibration included) — superseded by contract §0.5 [M0-D207]: §4.1's `error.calibration` for a calibration the engine refuses, `error.no_adapter` for the rest; §3.5's test hook `calibration=stale` and G-WEB's `calibration` case (the lead at M0-D207, 2026-11-23: «(a) New key (Recommended)», «URL test hook (Recommended)»).
- Contract §0.5 [M0-R6]'s sink from mass with «the disk's mass-weighted Y_e over r ≤ 3 at most 0.35 ([M0-D79]'s bound)» (crates/sr-engine/shaders/sinks.wgsl and crates/sr-physics/src/reference/sinks.rs `CORE_Y_E` 0.35) — superseded by contract §0.5 [M0-D208]: at most 0.40, the neutron_star row keeping Y_e,c ≤ 0.35 (measured by M0-D208 on linux-pc's RTX 5090, 2026-11-23: the collapse's r ≤ 3 mean crawls 0.364 … 0.351 on a plateau over the 0.35 bound, so the RTX 5090 formed the sink and the RTX 4090 did not for the same clouds; the lead at M0-D208, 2026-11-23: «Y_e gate 0.35→0.40 (Recommended)»).
- Contract §1.11's «s = 2 in the default window (§4.2)», §4.2's Centre «at the default size s = 2, so the world is 1200 × 800 px» and §3.3's Bench «the default window's world size (1200 × 800», with the UI tests' 600 × 400 world drawn 1200 × 800 (crates/sr-app/src/ui/zoom.rs, remnant.rs, left.rs, legend.rs) — superseded by contract §0.5 [M0-D204]: s = 1 in the default window, the whole 800 × 800 world at one pixel a cell (800 × 800 px, the legend as wide), the wheel zooming in to z = 8 and Home back as before; the tests read the default view from `desktop::default_centre` and the default world (arithmetic from §1.11's unchanged rule on the 800 × 800 default of §0.5 [M0-D203]: 1,240 × 872 of centre less 72 px under the world leaves 1,240 × 800, ⌊min(1.55, 1.0)⌋ = 1; the lead at M0-D204, 2026-11-23: «Whole world, 1 px (Recommended)»).
- Contract §2.12.5's edit cell as `"x", "y"` alone, and scenes/touch_paint.json, touch_erase.json and age_touch.json written in the 600 × 400 world's cells (the paint at (300, 200), 51 frames; the erase's fourth ring at 54 cells) — superseded by contract §0.5 [M0-D210]: `"dx", "dy"` from the world's centre as well, the three files written as offsets, the paint 43 frames and the fourth ring's diagonals at 53 cells on the 800 × 800 calibration (the lead at M0-D210, 2026-11-25: «Offsets from centre (Recommended)»; tasks/M0-D210.md).
- Contract §1.4.2 [M0-D194]'s take-back of gravity's net kick K alone, Σ Δt·Σ_src,mid·g_mid summed exactly (crates/sr-engine/shaders/hydro.wgsl `hydro_push_sum`) — superseded by contract §0.5 [M0-D212]: with P2 the densest free cell takes back T, P4's whole update on the momentum invariant (the free cells' Σⁿ⁺¹u − Σⁿu, the held cells' spared and the faces' booked momentum, less the sinks' pull), summed exactly per box tile (`hydro_net`) — measured by M0-D212 on linux-pc's RTX 5090, 2026-11-25: the cells' f32 sums carried +0.241 of the Massive's +0.242 over steps 19,500–21,500 (tasks/M0-D212.md); declared (§9), the lead's word owed.
- Contract §0.5 [M0-D69]'s leave momentum band as the ledger's grade of `grav-ring-one-sided` (tasks/M0-D69.md: «the ledger stays red under that plant») — graded by the ledger's leave momentum band (crates/sr-engine/tests/gpu/ledger.rs `LEAVE_MOMENTUM`, 7e-3), blind since §0.5 [M0-D194]/[M0-D212]'s take-back held the invariant by construction (1.7e-8 planted) — and §2.12.2's `"ledger": {"start", "end"}` — superseded by contract §0.5 [M0-D214]: summary.json's `ledger.taken_back`, the momentum the commit gave back, |·| summed over the run's steps, graded on the leave run within 1e-4 of Σm|u| (4.7e-3 planted, 1.8e-6 clean, linux-pc's RTX 5090, 2026-11-25); the lead at M0-D214, 2026-11-25: «Expose take-back (Recommended)».
- Contract §5.2 G-FIT's «Plant `preset-wide`: preset radii × 3» (tests/plants/preset-wide.patch: scene.rs `cloud_shape`'s a × 3) — superseded by contract §0.5 [M0-D225]: the preset dropped at the 600 × 400 world's centre (300, 200) in `Scene::preset_mass`; radii × 3 read green three times on the 800 × 800 world (RTX 4090, Giant 88.5 cells against the bar's 16; M0-V15 F5), the new plant cuts the Giant case at step 3,601, 14.5 cells (linux-pc's RTX 5090, 2026-11-27, logs/M0-D225.probe.log) — declared by M0-D225 (§9).
- Contract §5.1 G-CONS's «a supernova (leave; the Massive preset from its iron core)» and crates/sr-engine/tests/gpu/conservation.rs's module text «the Massive preset from its iron-core dump» — superseded by contract §0.5 [M0-D226]: the Massive preset from the cloud through its supernova (a superset; M0-V14's iron-core dump gives no supernova on the tree since M0-D163's physics, tasks/M0-T106.md); and §0.5 [M0-D212]'s «the lead's word owed» — answered at M0-V15, 2026-11-26: «Keep, and bound it (Recommended)» (M0-D226, 2026-11-27).
- Contract §1.9.3's display hold as §0.5 [M0-D134] and [M0-D201] read it, the burning stages free to show in any order before iron_core — superseded by contract §0.5 [M0-D227]: below iron_core the burning stages are a ladder (main_sequence, h_shell, he_core, he_shell, c_burn, ne_burn, o_burn, si_burn) and one is not shown once a later one is, he_shell free to follow any of them (measured by M0-V15 on laserax-ai-server's RTX 4090, 2026-11-26: every heavy life showed main_sequence again after si_burn and flipped main_sequence ↔ he_core 4–6 times under a green G-STAGES; the lead at M0-D227, 2026-11-27: «Whole ladder (Recommended)», «Beside the cores (Recommended)»).
- Contract §1.10.4's «φ is the current stage's progress» as §0.5 [M0-D227] read it — the age clock on the shown stage, a held he_core over hydrogen burning earning nothing — superseded by contract §0.5 [M0-D228]: the clock banks the burning stage the ladder alone holds the display above once its row has read 3 frames, the shown stage otherwise, never past iron_core (measured by M0-D228 on linux-pc's RTX 5090, 2026-11-29: the touched Massive's age flat 5.5437 → 5.5446 × 10⁶ yr over steps 7,314–12,800 while X_H,c burned 0.586 → 0.363, and G-AGE red at 19.5 ×; the lead at M0-D228, 2026-11-29: «Clock follows the burn (Recommended)»).
- Contract §5.4's G-AGE «no summary adds more than 10 × its stage's median increment», read over every summary of a visit — superseded by contract §0.5 [M0-D231]: a summary whose interval starts with the centre on the burn clock (k = q̇/q_max > 1 at c, §2.5.2 [M0-D165]) is not graded for a jump, «never decreases» still reads it (measured by M0-D231 on linux-pc's RTX 5090, 2026-11-30: after the touched Massive's helium flash the centre burned hydrogen at the burn clock's pace, k 5,807 → 1 over steps 7,286–7,406, 2.6 × 10⁵ yr in 0.75 t.u., 22.7 × the visit's median set by the cooled core after it; the lead at M0-D231, 2026-11-30: «Skip burn-clock ticks (Recommended)»).
- R9's « (5) run `verify.py --changed --task <ID>` **once, last** — the claim about the tree you hand over … a block whose `show` recorded no start names `--base <a commit's SHA>`, never `HEAD` (R10) », its « The complete loop (`--all`), then the sweep (`verify.py --redarm --moved`: every scope with plants that no proof on today's bytes vouches for, red-armed once) » and « Now PLAYBOOK §4 Rule 4's two tiers (v12.3) », R10's « `python3 tools/pb/verify.py --changed --task <its ID>` … a block whose `show` recorded no start — one that started before M0-TH-adopt-a's swap — names `--base <a commit's SHA>`, never `HEAD` », R12's « so `--changed` runs them only when those change » and R21's « the claim run (`verify.py --changed`) » read as the task's claim, the Rules paragraph's « PLAYBOOK.md v12.3 » and its « Rating refresh: 5 flags » read as a trigger, and the budget's « normalised to an idle box » read as a wait for a quiet box — superseded by PLAYBOOK v13 §4 Rule 4, §2.3, §0 and §11 (a task's claim is its own check and its bug proof, `verify.py <scope>… --claim`, never `--changed`; the complete loop forced at the phase-closing V; a plant re-armed only when a file it reaches moved; the budget in plain seconds; a rating pass on the lead's word or at a gate — ratified for every project at the bump, the lead, 2026-11-25: *"we do only short smoke tests on regular tasks and the v tasks get the more complete testing"*, *"tests shouldnt run twice, never"*, 2026-11-30: "Forced run at V (Recommended)"), applied by M0-TE-V13, 2026-11-30, where each stands [M0-TE-V13]; `--claim` and `--force --phase` arrive with M0-TH-adopt-b's swap.
- The plan's commit-gate trailers as three command lines, « from the repo root, one at a time: `git add -A` · `git commit -m "…"` · `git push` » (Phase 18's and Phase 19's, open on 2026-11-30) — superseded by PLAYBOOK v13 §10: one command line in the lead's shell, `git add -A && git commit -m "…" && git push`, the `git status --short` list above it and any single file over 10 MB flagged before it (ratified for every project at the bump, the lead, 2026-11-25: *"when theres a commit gate to run, the agent gives me one command line to git add -A (always -A), commit and push. So I can copy paste it and run it once."*), applied by M0-TE-V13, 2026-11-30; a closed phase's trailer keeps its three lines.
- M0-TZ's next plan written whole, every phase's blocks up front (PLAYBOOK v12.3 §2.4, as M0-TG wrote this plan) — superseded by PLAYBOOK v13 §2.2 and §2.4 (a v13 trial): M1's first phase only, to its next open gate, one TODO `TG<n>` at the head of each later phase (the lead, 2026-11-30, at M0-TE-V13: «Yes, to the first gate (Recommended)»).
- M0-D111's `box` list in verify.json (`"box": ["laserax-ai", "Laser2025-20"]` on `toolchain`, `desktop`, `web`, `capture`, `measure_ui`; the lead, 2026-10-29: «Let `box` take a list (Recommended)») — superseded by PLAYBOOK v13 annex §A.2 (`box` one name) and the lead's pick at M0-D233, 2026-11-30, «Drop `box` (Recommended)»: the five declare no `box`, laserax-ai-server's owed reading kept as R15's text (m0_rules.md § R15, "Both PCs, not the server"); beside it `"adapter_vars": ["SR_TEST_ADAPTER"]` restores M0-D178's adapter in a pass's key («Add the line (Recommended)»).
- Contract §0.5 [M0-D107]'s `port_range` [47840, 47859] on launch.json's `web` service and launch.py's own swap of the port as a whole argv word (M0-D107's local fix, 2026-10-30) — superseded by contract §0.5 [M0-D236]: v13 annex §A.3's `port_next: 19` and `{port}` in the service's argv (measured by M0-D236 on linux-pc, 2026-11-30: the v13 swap refused a held 47840; the lead's 2026-10-30 word «I want the launchers to automatically find the next free port» standing).
- Contract §5.1's G-THERMO reading «T_c returns within 2 % of its prior value inside 3 τ_KH» as the kicked life's T_c against its own value at the kick (M0-T101's first run, 2026-11-30: +9.1 % at the window's end from the star's burning) — superseded by contract §0.5 [M0-T101]: against the unkicked control's T_c at the same sim time (the lead at M0-T101, 2026-11-30: «Against an unkicked control (Recommended)»); the tolerances unchanged.
- Contract §5.4's G-AGE edits «paint +50 % hydrogen onto the core at X_H,c = 0.5; erase 30 % of the envelope later» (the row as written at M0-TC; scenes/age_touch.json raises X_H,c by 0.093 and erases 34.2 % of the mass, age.rs asks a rise ≥ 0.02 and an erase ≥ 20 % — M0-V15, RTX 4090, 2026-11-26) — superseded by contract §0.5 [M0-T108]: the row reworded to what the test asks (the lead at M0-V15, 2026-11-26: «Reword the contract (Recommended)»); nothing re-run.
- Contract §5.3 G-FPS's «`bench` on linux-pc, adapter "Quadro RTX 4000" (the mid-range card: an RTX 2070 by its chip, ES-E21–E23)», «the clamp on the Quadro's real loop», «Box: linux-pc», G-TOP's «a whole life at Max on the Quadro» and «Box: linux-pc, Quadro», §6.1's «G-FPS and G-TOP name "Quadro RTX 4000"», §6.4's «can pass 10 minutes on the Quadro» and «Physics-only scopes may run on the RTX 5090 (`--adapter "RTX 5090"`) to stay short; timing scopes never do», §6.6's «a scope, a `calibrate` run or a probe that names the RTX 5090 runs here on the RTX 4080 Laptop» and «**Timing, never here:** G-FPS, G-TOP, the per-pass costs, step_cost.md and `--measure-ui`'s render_reserve_ms are the Quadro's (§6.1, §5.3; `box: laserax-ai`) and read `owed on laserax-ai` here (R15)», §5.0's «it may take over 10 minutes on the Quadro (§6.4)» — superseded by contract §0.5 [M0-D240]: any GPU of the project's boxes runs any scope, the timing ones included; G-FPS and G-TOP bench on the adapter the run opens, named in the report, their graded clauses (`off_cap` = 0) unchanged and the frame figures reported, never red; the Quadro's earlier figures a reported reference; a ⏱ timeout sized to the slowest card that runs it (measured by M0-V16 on laserax-ai-server, 2026-12-07: 3.355 ms a step on the RTX 3060, 2.497 on the RTX 4090, 5.065 on the Quadro — M0-T124; the lead at M0-V16, 2026-12-07: «restart it on the 4090, and make sure we dont have so strict policies about which gpu can run what, the game needs to work, well optimize later.»).
- Contract §5.2 G-END's threshold cloud at m_ign × 1.25 («preset-shaped clouds at each calibrated threshold ÷ 1.25 and × 1.25 in sandbox mass … end on their side as predicted», `endings`' case `ign_over`, white dwarf predicted) — superseded by contract §0.5 [M0-D240]: not graded, R22's first instance (white_dwarf at step 143,040 on linux-pc's RTX 5090, M0-D222; still `iron_core` at step 192,001 on laserax-ai-server's RTX 4090, M0-T99b-r2, 2026-11-27; verify.json's `endings` 9 → 8 cases by M0-V16, 2026-12-07, endings.rs unchanged; the lead at M0-V16, 2026-12-07: «Can we just skip this test? I dont like that were chasing something we know can happen»).
- R21's text of 2026-11-15 (the lead at M0-D181), the heading «R21 · GPU runs on linux-pc's RTX 5090 (the lead, 2026-11-15, at M0-D181)» and its body, verbatim: «- The lead, 2026-11-15, at M0-D181, after its one-task exception («Use linux-pc's RTX 5090 this time»): «You can write in the plans standing rules that we can move back the tests to this PCs 5090 from now on. The tests and calibration, etc etc». It supersedes R18. - **What runs here.** A block executed on linux-pc (laserax-ai) runs every GPU run on its own NVIDIA GeForce RTX 5090: the GPU scopes while iterating, `--redarm`, the claim run (`verify.py --changed`; since v13 `verify.py <scope>… --claim`, R10 [M0-TE-V13]), `calibrate`, `headless`, `bench` and every probe — `tests/gpu.sh`'s default adapter (`SR_TEST_ADAPTER` unset, or `"RTX 5090"`), `--adapter "RTX 5090"` on the binary. Every number names the RTX 5090 and linux-pc (R13). No tree is rsync'd to laserax-ai-server for a run, and no log comes back from it. - **Unchanged.** The Quadro RTX 4000's own checks (G-FPS, G-TOP, per-pass costs, a window, Xvfb, a display capture) stay on the Quadro as their blocks name it; win-laptop's runs stay R15's; a run over ten minutes stays the lead's, in one visible terminal (R9, R12). - **My reading (M0-D181 — the lead corrects it if wrong):** a run the register still owes on laserax-ai-server's RTX 4090 (Awaiting lead) runs here on the RTX 5090 instead, its bound unchanged and its number named by the adapter; a measurement whose `Deliver:` is the RTX 4090's own stays the 4090's and is asked. Evidence kept on laserax-ai-server (Awaiting lead's keep lists) stays there.»; R12's «physics ⏱ scopes run on the RTX 5090 [M0-TJ3: on win-laptop, the RTX 4080 Laptop — R15; the lead's Q2, "Laptop versions (Recommended)"]» and «the timing scopes (fps, top-speed) run on the Quadro RTX 4000 only»; R15's table rows «the RTX 5090 — physics scopes, `calibrate`, probes (R12, contract §6.4) → the RTX 4080 Laptop (`--adapter "RTX 4080"`); every number names its adapter (R13), cross-adapter agreement within G-REF's tolerances (contract §6.7)» and «the Quadro RTX 4000 — timing: G-FPS, G-TOP, per-pass costs, step_cost.md, `--measure-ui`'s render_reserve_ms → nothing: linux-pc only, `box: laserax-ai`, read `owed on laserax-ai` here», its «no tree runs there since R21» and «a block whose `Deliver:` is a Quadro measurement (M0-T63, M0-T112, M0-T113) runs on linux-pc» — superseded by R21 as M0-D240 rewrote it, 2026-12-07: any GPU of the project's boxes runs any scope, the timing ones included, every number naming its adapter, a ⏱ timeout raised to the slowest card, never a re-run (the lead at M0-V16, 2026-12-07: «make sure we dont have so strict policies about which gpu can run what», «no we dont re-run anything, just upgrade the time if its longer on the 4090»).
- Contract §1.9.3's white_dwarf row without a hydrogen term (as [M0-D81], [M0-D140], [M0-D160], [M0-D168] and [M0-D189] read it: «ignited, d_c ≥ 0.5, L_nuc < 0.01 L, M_unb < 0.05 M, X̄_n < 0.5», M ≤ m_ch_sb, settled or degenerate at rest) — superseded by contract §0.5 [M0-D242], 2026-12-07: the row also needs the centre's hydrogen burnt, X_H,c < 10⁻³ or ≤ 0.9 × the most its centre has shown (the Sun-like ignited at its flash by a frame under load read white_dwarf at t 7.6 on the RTX 5090; the lead at M0-D242: «Row needs H burnt (Recommended)», «Burnt a tenth (Recommended)»).
- Contract §5.1 G-THERMO's real-star case («The Sun-like preset at X_H,c = 0.5: a +10 % kick to the central 5 × 5 cells' ε_th returns T_c within 2 % of its prior value inside 3 τ_KH … and T_c never exceeds 1.5 × that value», as [M0-T101] reads it against the unkicked control; `thermostat`'s case `the_sun_like_at_half_its_hydrogen_takes_a_kick_and_comes_back`) and its plant («Plant `burn-heat-to-ledger`: H_burn's q booked but never added to ε_th») — superseded by contract §0.5 [M0-D245]: not graded, R22's second instance; the row grades its graders alone, its plant `thermo-tol-wide` (the graders' band 0.02 → 0.03; the lead at M0-D245: «New grader plant (Recommended)»), `burn-heat-to-ledger` no longer armed, its patch kept (kicked +0.10096, +0.00544 at the window's end on linux-pc's RTX 5090, M0-T101-r2, 2026-11-30 — GO; kicked +0.10086, +0.03226 against 0.02 on laserax-ai-server's RTX 4090, M0-V16-4090, 2026-12-07 — NO-GO; test code unchanged, baa2682; verify.json's `thermostat` 2 → 1 case by M0-V16, 2026-12-08, its plant swapped by M0-D245; the lead at M0-V16, 2026-12-08: «R22: drop the case (Recommended)»).
- Contract §0.5 [M0-D214]'s take-back graded on `ledger`'s leave run alone («The ledger scope's leave run grades it within 10⁻⁴ of Σm|u|») and §0.5 [M0-D226]'s «not graded until the lead's bound (M0-D226's split)», with crates/sr-engine/tests/gpu/conservation.rs's «printed, not graded, until then» — superseded by contract §0.5 [M0-D214] as M0-D246 amended it, and §5.1 G-CONS, 2026-12-08: G-CONS's two lives grade `taken_back` ≤ 5 × 10⁻³ of the running peak Σm|u| at every checkpoint and at the life's end, plant `grav-net-self-force` (the lead at M0-V16, 2026-12-08: «5e-3 at every checkpoint (Recommended)» over «1e-3 at the life's end only»; measured worst 2.51 × 10⁻³ | 2.55 × 10⁻³ on the Sun-like life, 1.24 × 10⁻⁴ | 1.15 × 10⁻⁴ on the supernova, RTX 5090 | RTX 4090).
- Contract §4.2's «Centre» as it drew the world (the 800 × 800 world and the centre round it both bg.space #05070D, nothing marking the world's edge, as [M0-D138] and [M0-D146] read it) — superseded by contract §0.5 [M0-D251], 2026-12-11: a 1-px `border.panel` (#232A3A) line round the world, outside its cells, at every zoom, clipped as the world is (the lead at M0-D251, M0-TW's walk 1: «1-px border (Recommended)»).
- Contract §1.8.5's «core collapse (the latch) → ×0.1» and §4.3's «core collapse → `banner.core_collapse`» as the latch's banner (the latch's cut shown as «Slowed down: core collapse — press + to speed up again», its Tracker collapse swallowed after a cut, as [M0-D92], [M0-D190] and M0-D120's `Feed` read it) — superseded by contract §0.5 [M0-D252], 2026-12-11: the cut slows to ×0.1 as before but shows `banner.iron_breakup` «Slowed down: iron is breaking up in the core — press + to speed up again»; `banner.core_collapse` shows only once the Tracker's core collapse comes (the lead at M0-D252, M0-TW's walk 1: «Name it truly (Recommended)»).
- Contract §1.9.5's «Once a remnant stage (white_dwarf, neutron_star, black_hole, failed_star) has held for 10 t.u., the readout shows the ending instead of the prediction» as the panel's «Fate:» line read from the object's mass until the hold (as [M0-D78] and [M0-D161] read it) — superseded by contract §0.5 [M0-D253], 2026-12-11: a remnant stage or the supernova on show stops the line predicting from the falling mass — a remnant names its own fate while it settles and its ending after the hold, the supernova names the ending the mass at core collapse pointed to, a star past the protostar never reads a failed star (the lead at M0-D253, M0-TW's walk 1: «Remnant names it (Recommended)»).
- Contract §1.9.3's display hold as [M0-D134], [M0-D201] and [M0-D227] read it, iron_core free to show after a stage that follows it (a white dwarf stirred off its settled test stepped back to «Supergiant: iron core», its ending withdrawn) — superseded by contract §0.5 [M0-D254], 2026-12-11: once black_hole, neutron_star, supernova, core_collapse, white_dwarf, failed_star or planetary_nebula is shown, iron_core never shows again (declared by M0-D254 under §5.2 G-STAGE and R22, M0-TW's walk 1 TW-W33).
- Contract §1.12's «applied in P0» and §1.8.5's «Pause stops stepping» as edits read them (an edit lands only in a step's P0, a paused clock applying none; the preset drop's one step while paused, M0-T84's flag) and §2.9 [M0-D109]'s «booked by P2 on the edit's step» — superseded by contract §0.5 [M0-D255], 2026-12-11: while paused every frame runs the queued edits' P0 alone with no step (`Step::apply_edits`, P2's edit chain booking `edit_potential` on that pass), the queue emptied each frame, a step carried over before the pause ended first with no new step (`Step::end_carried_step`), the drop's one step retired; sim time and the step count unchanged (the lead at M0-D255, M0-TW's walk 1: «Apply at once (Recommended)»).
- Contract §1.10.4's fuel-stage progress «φ = (X_f,c,start − X_f,c) / (X_f,c,start − 10⁻³)» (any fall of the centre's fuel share read as burned, so iron sinking into a Sun-like's centre banked main-sequence age: 467 million → 6.38 billion years, M0-TW's walk 1 TW-W13) — superseded by contract §0.5 [M0-D256], 2026-12-11: each frame's fall of X_f,c is counted only up to what the reactions at c spent of the fuel over the frame (the larger of its two ends' spending × Δt); G-AGE gains the iron-into-the-core case and plant `age-burn-unbounded` (the lead at M0-TW: «Count burned fuel (Recommended)»).
- R9's « (3) red-arm it **only when the task added it or changed its check** — its manifest entry, its plants, or a test file its `Deliver:` names », its « (5) … the plants of a scope the block added or changed (a proof already on the same bytes stands) and the flags », its « The complete loop, forced (`verify.py --all --force --phase <the phase's first task>`: every scope truly runs once a phase), then the sweep (`verify.py --redarm --moved`: a plant re-armed only when a file it reaches moved, a test it runs changed, or it has no proof) [M0-TE-V13] », its « Now PLAYBOOK §4 Rule 4's two tiers (v13); the old text in the plan's Superseded section », R10's « where it added the scope or changed its check, its red-arm » and « the plants of a scope it added or changed », the Rules paragraph's « PLAYBOOK.md v13 », and the budget read « in plain seconds » — superseded by PLAYBOOK v13.1 §4 Rule 4, §8 and §16 items 3, 5 and 10 (a check a task adds is shown red in that task; a plant whose check it changes is landed by its claim and left `arm owed` to the phase-closing V, which runs the sweep first, its forced loop after, and hands its commit gate only on a GO sweep and ` · 0 arms owed`; every duration a person reads in hours and minutes, an estimate one number with its basis — ratified for every project at the bump, the lead, 2026-12-09: *"minimize red-arming inside a milestone by deferring it to the end of the milestone"*, « v13.1, after M1-T78 », « Still red in its task (Recommended) », « Each phase-closing V (Recommended) », « Charge the block (Recommended) », « Item 3 everywhere (Recommended) », « Always a number (Recommended) »), applied by M0-TE-V13.1, 2026-12-13, where each stands [M0-TE-V13.1]; the arm owed arrives with M0-TH-adopt-c's swap.
- The plan's Repo facts line « Git: agents never write git (§10); each phase ends with the lead's commit gate. » — superseded by PLAYBOOK v13.1 §6, §10 (item 1): an agent writes git for a plan-marked `∥ set`'s parallel scratch copy alone — its worktree's branch, its commits and their merge into the main checkout, never a push (the lead, 2026-12-09: « Agent merges, never pushes (Recommended) », « The agent resolves it »), applied by M0-TE-V13.1, 2026-12-13; this plan marks no `∥ set` [M0-TE-V13.1].
- The register's « Awaiting lead: … (3) a word on M0-D125's toolkit change (tasks/toolkit_local_diff.md item 11) — M0-TZ's ledger » — superseded by PLAYBOOK v13.1 §15 (item 6): a project's copy of an annex tool stays identical, a change to it is a proposal approved once at the phase-closing V, and v13's ledger row for a tool fix is not applied (the lead, 2026-12-09: « Copies stay identical (Recommended) »); M0-D125's fix is in v13's annex (`sigint_default`, tasks/toolkit_local_diff.md § Per tool) and the nine copies equal v13's markers — no proposal open, nothing for M0-TZ's ledger (M0-TE-V13.1, 2026-12-13) [M0-TE-V13.1].
- The `Models:` line's « Fable 5.2, high (gate) » (the lead's word of 2026-11-29, « Fable 5.2, high (Recommended) ») — superseded by PLAYBOOK v13.1 §0 (item 9, the gate rung a per-project pick): « Opus 5.5, xhigh (gate) », `LEAD go` on Fable 5.2, high, the lead at M0-TE-V13.1, 2026-12-13: « Flip, applied here (Recommended) », after the lead's word of 2026-12-10 (bd1416a0) put M0-TW and M0-TZ on Opus 5.5, xhigh [M0-TE-V13.1].
- Contract §1.10.2's «T_H ↔ 1.571 × 10⁷ K (SP-E9, the Sun's centre)» and its readouts above T_Si on the extended O–Si segment (a Sun-like core at 1.4–1.5 million K early in its main sequence, a Giant's silicon core at 1,290 billion K — M0-TW's walk 1 TW-W8, TW-W20, TW-W30) — superseded by contract §0.5 [M0-D257], 2026-12-13: «the Sun's centre» is anchored at the Sun-like preset's central temperature at X_H,c = 0.35 (calibration `t_core_sun_sb`), and a reading above T_Si shows «over 3.3 billion K» (the lead at M0-TW, 2026-12-11: «Re-anchor at 0.35 + cap (Recommended)»).
- Contract §0.5 [M0-D255]'s «The observers still watch steps (§1.9): the star readout catches up at the next step» (walk 2's paused Sun-like drop read «No star yet» beside the cloud until a Step, reports/walk2.md TW2-W3) and §1.9.1's «after each frame's last step» — superseded by contract §0.5 [M0-D261], 2026-12-13: while paused, the frame whose edits land also records a frame with no step (`Step::encode_edit_frame`), the edited state's block summary read back with no step run, which the star readout alone takes (`Stars::refresh`: mass, fate and the cold cloud at once, the powers kept by id), no stage hold, age, remnant hold, sim time or clock moved, the slow-down's observers still on steps (the lead at M0-TW, 2026-12-13: «Show it at once (Recommended)»).
- Contract §1.12's «each frame the button is held adds ΔΣ = `paint_sigma`» and «multiplies ε_th by `heat_factor` / `cool_factor` per frame held», and §2.7's «per frame held» for `paint_sigma`, `heat_factor` and `cool_factor` (walk 2's paused Heat held 0.25 s at ≈ 390 fps read «over 3.3 billion K», reports/walk2.md TW2-W4) — superseded by contract §0.5 [M0-D262], 2026-12-14: per 1/60 s held — each drawn frame's edit stands for its wall-clock share of the hold in 1/60-s frames (`left::Hold`: a press's first frame 1, later frames Δ × 60 capped at 0.1 s), the Brush adding `paint_sigma` × share and Heat and Cool multiplying ε_th by the factor raised to share (`Step::queue_held`); a share of 1 keeps the old bits for §2.12.5's `frames` and the scripts (the lead at M0-TW, 2026-12-13: «Per second held (Recommended)»).
- Contract §4.2's Centre «Under the world, 8 px below it» with the legend's text row as M0-D250 built it (the title stepping right of a mark's triangle, a label right of its triangle, else left, else right of the title — hovering a cell moved the title 226 px, a label stood 212 px from its ▼, reports/walk2.md TW2-W7), §4.11's «44 px strip, 8 px under the world» and §0.5 [M0-D204]'s «the 8 px gap, the 44 px legend» — superseded by contract §0.5 [M0-D263], 2026-12-14: fixed places on a 14-px text row (the title at the left edge, S's label after it, the cursor's in a slot at the right end), the triangles in a mark row of their own under it, the strip 50 px from 2 px under the world (72 px under it as before); the lead at M0-TW, 2026-12-13: «Fixed places (Recommended)».
- Contract §4.1's strings block with `status.line` alone and no `units.hours` or `units.minutes`, §4.12's age ladder «days (1 year = 365.25 days), seconds, milliseconds» and «**fps** and **steps per frame:** integers», §4.2's `legend.cursor` as built on the uncapped temperature, and §4.6's cell lines with no wrap rule (walk 2's «1 steps per frame», «1 s ≈ 26,000 seconds», «Cursor: 81.3 billion K» beside «over 3.3 billion K», «Carbon» / «0.920%», reports/walk2.md TW2-W8, W10, W11, W27) — superseded by contract §0.5 [M0-D264], 2026-12-14: `status.line_one_step` («1 step per frame») when the steps read 1; hours and minutes between days and seconds (`units.hours`, `units.minutes`, «7.20 hours»); the legend's cursor the inspector's capped reading; an inspector line wrapping between its readings only, every other space drawn U+00A0 (the lead at M0-TW, 2026-12-13: «All four in one D (Recommended)»).
- Contract §1.8.5's «core collapse (the latch) → ×0.1» as §0.5 [M0-D252] reads it (every cut ×0.1 with `banner.iron_breakup`) and §0.5 [M0-D92]'s «the game's slow-down still fires on any N_Fe rate» (walk 2's clean Sun-like cut nine times at its 10-K iron core and became a white dwarf, the Massive cut under «Supernova» and «Neutron star», reports/walk2.md TW2-W28, W19) — superseded by contract §0.5 [M0-D265], 2026-12-14: the iron slow-down once per star — a cut belongs to the objects absorbing into N_Fe over the cut frame (L_N < 0), else the sink holders, else once to no object, and slows and shows only for an object no earlier cut did (`IronCuts`, `Feed::cut`); the latch itself, the core collapse and the supernova unchanged (the lead at M0-TW, 2026-12-13: «Once per star (Recommended)»).
- Contract §1.10.2's «Every displayed temperature uses it (readouts, inspector, colours)» for `star.surface`, §1.10.3's «then translated» and §4.6's `star.mass` = "Mass: {mass}" (the clean Sun-like read 0.950 → 0.693 Suns over its main sequence keeping 97.8 % of its mass, 0.050 Suns as a white dwarf at 81.3 %, and a «Surface» of 4,600 → 38,500 K at a flat radius, tasks/M0-D266.md § Verdict) — superseded by contract §0.5 [M0-D268], 2026-12-14: «Mass: {mass} · {share}% of its cloud», the share M over the most M the id has held; the surface 5,772 K × T_eff ÷ `t_eff_sun_sb`, the inspector, the colours and «Core» keeping §1.10.2 (the lead at M0-D266, 2026-12-14: «Add «% of its cloud» (Recommended)», «T_eff on its own scale (Recommended)»).
- Contract §4.6's «Vacuum: `inspect.vacuum`» over a sink's own cell and its `star.surface` · `star.core` lines at the stage Black hole (walk 2's Giant: «Cell · Empty space» over the hole, beside «Black hole · Mass: 15.9 Suns · Surface: 4,830 K · Core: 25,200 K», reports/walk2.md TW2-W25) — superseded by contract §0.5 [M0-D267], 2026-12-15: a cell within a sink's accretion radius (§2.6) reads `inspect.black_hole` = "Black hole · {mass}" with the sink's mass, and a black hole's Star panel has no Surface and no Core line (the lead at M0-TW, 2026-12-13: «Name the hole (Recommended)»).
- Contract §1.12's Brush «each frame the button is held adds ΔΣ = `paint_sigma` (§2.7) of the selected element» laid down whole in every cell of the disk (walk 2's radius-8 hydrogen stroke, painted at 725 K, read 1,380–1,410 K at its rim seven steps later, reports/walk2.md TW2-W14) — superseded by contract §0.5 [M0-D270], 2026-12-15: ΔΣ = `paint_sigma` × share × e, e = clamp((r + ½ − d) / min(3, (r + 1)/2), 0, 1) inside the same disk; the Eraser, Heat, Cool and the preset drop unchanged; scenes/touch_paint.json's frames 43 → 45 (the lead at M0-D269, 2026-12-15: «Soften the brush's edge (Recommended)»).
- Contract §2.7's hold test «it holds no iron, X_Fe < 10⁻³ … or it is neutron-rich» and release «X_Fe ≥ 10⁻³ [M0-D71f] with X_n < 0.5» (the clean Sun-like's remnant, 61–69 % iron, never held, P4 pumping its centre to T_floor from step 165,000, «Core: 10.0 K», tasks/M0-D271.md, reports/walk3.md TW3-W15) — superseded by contract §0.5 [M0-D273], 2026-12-16: a cell holding iron (X_Fe ≥ 10⁻³, X_n < 0.5) is held while its r ≤ 24 mass is under m_ch_sb and released once it reaches it; every other cell gated by m_tov_sb as before (the lead at M0-D271, 2026-12-15: «Hold iron under M_ch (Recommended)»).
- Contract §4.12's «**Mass:** 3 significant digits, `units.suns`» with no floor and no notation (walk 3's paused 1-s iron dab read «Mass: 0.00000000000000000161 Suns · 100% of its cloud», its share wrapped onto a second row, reports/walk3.md TW3-W3) — superseded by contract §0.5 [M0-D272], 2026-12-16: a mass under 0.001 Suns, judged after rounding, reads `units.suns_under` = "under {value} Suns", «under 0.001 Suns»; 0.001 Suns and up as before (the lead at M0-TW, 2026-12-15: ««under 0.001 Suns» (Recommended)»).
- Contract §2.3.4 [M0-TG2]'s «The free cell keeps its own slopes» at a held wall (walk 4's H dab: the free d = 6 cell's slope read the held core's Π, its wall face pushed 587 against its weight's 291, the cell stood moving out at u ≈ 1.2 and P8's floor refilled it, 12,343 units in steps 50–305, the rim at 17–19 sb, tasks/M0-D274.md, tasks/M0-D279.md) — superseded by contract §0.5 [M0-D279], 2026-12-17: on a held face-neighbour's axis the free cell's slopes read its hydrostatic ghost, its mirror one cell down the γ = 2 polytrope in hydrostatic balance, Σq and Πq², q = 1 + Σ·max(g_n, 0)/(2Π) (the lead at M0-D274, 2026-12-17: «Balance the held wall (Recommended)»; at M0-D279: «≤ 4 sb, print ring (Recommended)», «≤ 123 created (Recommended)»).
- Contract §2.7 [M0-TG2]'s «A cell is held when Σ ≥ σ_hold and ε_th ≤ η_hold · ε_cold» for a free cell on a held core (walk 4's dab painted in iron: the cold wall cell d 7, Σ 8.08, its scale height 0.47 cell, under-held at the foot of the cliff, gravity's face work charging its heat for the mass HLL lifted up the cliff, P8's floor 2,297 over steps 50–305, the ring at 9.36 sb, tasks/M0-D279.md § Iron, tasks/M0-D280.md) — superseded by contract §0.5 [M0-D280], 2026-12-17: a free cell with a held face-neighbour, Σ ≥ ½σ_hold, whose pressure scale height Π/(Σ·g_n) is at most one cell is tested by the release's band, as if held (the lead at M0-D280, 2026-12-17: «Hold thin cold layers (Recommended)», «≤ 4 sb, as the H dab (Recommended)»).
- Contract §1.6.2's N_Fe row, its heat q ΔX_Fe (q = −1.14 Q_H) taken whole from ε_th (M0-D275's Massive: the free collapsing centre drawn past zero, P8's floor refilling 85 % of N_Fe's cost over the collapse's first 154 steps, the hold taking the centre at T_floor, tasks/M0-D275.md) — superseded by contract §0.5 [M0-D281], 2026-12-20: N_Fe draws its heat only down to the hold's band, ε_th = η_hold · ε_cold of the converted fractions, the rest neither taken nor booked (the lead at M0-D275, 2026-12-20: «Stop N_Fe at hold band»; at M0-D281: «Accept, stages decides»).
- Contract §2.3.4's «HLL fluxes with Davis wave speeds» and «species advected with the mass flux» (HLL moving mass and energy across a resting composition contact while the species stayed, flooring it alone: shell's contact 0.6–2.7 % of Π, 1 % c, a cell at T_floor, reports/contact_flux.md § 1; M0-D282's mechanism behind the Massive's collapse floor) — superseded by contract §0.5 [M0-D285], 2026-12-20: Toro's HLLC with the same Davis speeds, mass, species and energy side K's by the contact speed s*, the species flux F_Σ · X_K, on every face (the held wall's flux unchanged: s* = 0 against the mirror) (the lead at M0-D284, 2026-12-20: «HLLC, filed as a D (Recommended)»; at M0-D285: «Close, hand to D286 (Recommended)»).
- Contract §0.5 [M0-D68]'s «D + c, or a gain, is shared by w_i = Σ_i/(Σ_i + Σ_j)» (by mass, the dense cold free cells beside a held core paid a D share 10–40× the heat they held under HLLC and P8 refilled them: the Repro's floor 7.52 × 10⁶, disk_m900 942, reports/face_work_share.md) — superseded by contract §0.5 [M0-D286], 2026-12-21: a gain by Σ as before, a cost's rest by the two cells' heat above their floors at the step's start, by Σ when both have none (the lead at M0-D286, 2026-12-21: «Heat share + 2 Ds (Recommended)»).
- Contract §2.3.4's «HLLC fluxes» [M0-D285] and §0.5 [M0-D286]'s heat share on the free faces beside a held core (a cold disk resting on its held core stood at HLLC's stagnation while the predictor's half kick claimed its face work, the heat share landing the cost on thin corner cells P8 refilled: disk_m900's floor 184 on the twin, the GPU non-finite at step 1,920, reports/resting_disk_face_work.md) — superseded by contract §0.5 [M0-D287], 2026-12-21: a converging face between two free cells, either beside a held core, takes HLL, and such a face's cost rest is shared by Σ (the lead at M0-D287, 2026-12-21: «Near-core HLL + Σ (Recommended)»).
- Contract §0.5 [M0-D279]'s dab bound «the rim ≤ 4 sb», the rim d 7–9 on the +x axis at step 305 (under HLLC the fallback's shock-heated envelope keeps its base at d 9, one cell in from HLL's, and the axis's three cells read 6.41 sb while the ring held less heat than under HLL, reports/dab_rim_envelope.md) — superseded by contract §0.5 [M0-D288], 2026-12-21: the two walk's-dab cases grade the ring's hottest gas cell (6.5 ≤ d < 9.5) ≤ 10 sb, the rim printed (the lead at M0-D288, 2026-12-21: «Ring's hottest ≤ 10 sb (Recommended)»).
- Contract §1.11's Glow bullet «hot matter glows and a supernova flashes» on the bloom alone (every star cell at 10⁵–10¹² K, the Glow image follows Σ alone and a supernova raises T: the world's light flat across the event, tasks/M0-D276.md) — superseded by contract §0.5 [M0-D290], 2026-12-21: a ring of white light over the glow, expanding from the supernova's object for 1.2 s of wall time (the lead at M0-D276, 2026-12-21: «Light ring (Recommended)»).
- Contract §1.12's «inside the brush disk …, each frame the button is held adds» read as one disk a frame at the pointer — the Brush, the Eraser, Heat and Cool (walk 4's radius-8 hydrogen stroke at 120 fps: 1,806 px/s 22 discs with 3–15 px gaps, 3,302 px/s 12 isolated discs, reports/walk4.md TW4-W5) — superseded by contract §0.5 [M0-D277], 2026-12-21: each frame of a held press covers the cells within the radius of the segment from its last landed cell to this one, its share spread over them (a Paint stroke's total ΔΣ the still press's); a still pointer, a tap and a press's first frame a disk as before, bit for bit (the lead at M0-TW, 2026-12-16: «Join the discs in M0 (Recommended)»).
- Contract §4.2's `legend.cursor` «none over vacuum, outside the world or in the Element view» read on the cell's own reply inside a sink's accretion radius (walk 4's Giant: «Cursor: 12,400–22,100 K» beside the inspector's «Black hole · 13.8 Suns», reports/walk4.md TW4-W18) — superseded by contract §0.5 [M0-D278], 2026-12-21: no cursor mark and no label where the inspector reads `inspect.black_hole` (§0.5 [M0-D267]), every other cell as before (the lead at M0-TW, 2026-12-16: «No reading inside the hole (Recommended)»).
- Contract §0.5 [M0-D265]'s «else to no object, booked once as one more star's» (an unclaimed cut slowing the first time it comes, whenever — the Massive's band-clamped cut at 23,168 after its own at 19,831 slowed on the neutron star, tasks/M0-D291.md, reports/walk5.md TW5-W13) — superseded by contract §0.5 [M0-D295], 2026-12-21: an unclaimed cut is booked to no object as before but slows and shows only as the world's first cut; claimed cuts unchanged (`IronCuts::book`) (the lead at M0-D291, 2026-12-21: «Unclaimed slows first only (Recommended)»).
- Contract §0.5 [M0-D287]'s «a near face's cost rest (D + c < 0) is shared by Σ» (a cold free cell wedged between two held cells beside the neutron star, its momentum stopped by the sticky walls, paid ~0.77 of its infalling neighbours' claimed face work while they held 2–3 × 10⁴ of heat and it none: T_floor in 19 of 26 dumps, ~96 % of the world's floor rate, tasks/M0-D292.md) — superseded by contract §0.5 [M0-D296], 2026-12-21: on a near face by Σ still, each cell paying at most its heat above its floor plus its own claim ½Δt·p·Δφ > 0 on the face, the overflow to the other, what neither can pay by Σ (the lead at M0-D292, 2026-12-21: «Heat first, then mass (Recommended)», which measured disk_m900 87.9 against 10; the lead at M0-D296, 2026-12-21: «Capped Σ share (Recommended)»).
- Contract §0.5 [M0-D277]'s «from the press's last landed cell to this frame's» with a press's first frame a still disk and the release frame painting nothing (walk 5's 720-px strokes with no pause at either end: up to 72 px lost at the head, 112 at the tail, a 4-ms flick nothing at all, reports/walk5.md TW5-W2) — superseded by contract §0.5 [M0-D293], 2026-12-21: the first frame sweeps from the cell the press went down on, the release frame to the cell it came up on with that frame's share, a press and its release in one frame from the one to the other; a still press and a tap at one point as before, bit for bit (the lead at M0-TW, 2026-12-21: «Fix in M0 (Recommended)»).
- Contract §0.5 [M0-T103]'s sun row of §5.2 G-STAGES with he_shell required (the Sun-like never shows it since M0-D285 … M0-D287: a trace of oxygen and silicon stays in the centre and si_burn shows up to iron_core, logs/M0-D296.stages.log, reports/walk6.md) — superseded by contract §0.5 [M0-D297], 2026-12-21: the row reads (cloud), (collapsing), (protostar), main_sequence, (h_shell), he_core, (he_shell), (planetary_nebula), white_dwarf, no other row and no physics touched (the lead at M0-TW, 2026-12-21: «Make it optional (Recommended)»).
