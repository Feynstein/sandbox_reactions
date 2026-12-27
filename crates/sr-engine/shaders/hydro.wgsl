// P4 hydro (m0_contrat.md §1.3.2, §2.3.3–§2.3.5, §2.8): M0-T33b's twin (sr_physics::reference::hydro) in f32, three
// dispatches — `hydro_update` over the active box's 8 × 8 tiles, `hydro_edges` over the world's boundary faces, then
// `hydro_commit` over the box's tiles — after, when the step runs P2, `hydro_mid` and P2's half-step chains (gravity's
// source, below). Compiled with eos.wgsl prepended (group 1).
//
// `hydro_update`, one cell per invocation: finite volume, unsplit, second order — MUSCL-Hancock with the monotonised-
// central limiter on the primitives (Σ, u, v, Π, X_i), the species slopes sharing one limiter factor so ΣX_i = 1 holds;
// the Hancock predictor advances a cell's four face states by half a step with both axes' flux differences; HLLC fluxes
// [M0-D285] with Davis speeds (c² = 2Π/Σ) join the predicted states across each face, mass, energy and species side K's
// (K the side of the contact speed s*); [M0-D287] beside a held core (a face between two free cells either of which has a
// held face-neighbour, `beside_held`) a converging face takes HLL's flux instead (the twin's module doc). The thermal bracket (§2.3.4 [M0-D155]): a slope whose either face would hold Π/Σ above HOT_FACE times the largest
// of its three cells' — a dense cell's face beside thin gas, Σ the thin cell's and Π a third of its own — takes Σ and Π
// flat on that axis (the twin's module doc). One workgroup per 8 × 8 tile (M0-D30): the tile's 12 × 12 primitives are read once into workgroup memory, each
// predictor runs once — the tile's 64 and the 32 of the ring around it whose faces the tile's faces need — and the
// predicted faces cross between invocations through the same memory, one axis at a time; no face state is stored in a
// buffer, so the dispatch needs no scratch beyond the next state. The update writes the next state, never the state it
// reads — a neighbour's predictor must see the cells as the step found them — and `hydro_commit` copies it back.
//
// Edges (§2.8), the mode a uniform `set_edge_mode` writes between submissions (M0-T35). *bounce*: a cell outside the
// world reads as its mirror inside, its normal velocity negated; the wall face's mass, energy and species fluxes are
// exactly 0 and its normal-momentum flux is the predicted face state's Π. *leave*: a cell outside the world reads as the
// edge cell, its normal velocity clamped outward; the boundary face's flux is HLL between the edge cell's predicted face
// and the ghost's, and a face whose mass flux points inward is a wall instead (inflow exactly 0). `hydro_edges` books
// what crosses each boundary face into `escaped` — the same `boundary` flux on the same state, so the grid's loss is
// the booking; [M0-D194] bounce books its walls' pressure impulse there too, the box's recoil (its mass and energy 0).
//
// Gravity's source (§1.4.2; M0-T36), when the step runs P2 (`edges.gravity`): `face_state`'s Hancock predictor kicks each
// face state by half a step of the cell's g — velocity by ½Δt·g, energy by the work Σ(u + ¼Δt·g)·g·½Δt, leaving its
// thermal energy as it was — beside the flux differences; `hydro_update` adds Δt·Σ_src,mid·g_mid to the momentum
// (§1.4.2 [M0-D183]): Σ_src,mid is [M0-D192] the midpoint of the step's own mass update, ½(Σⁿ + Σⁿ⁺¹) — P4's first
// dispatch is `hydro_update` itself under the mid pass's uniform (`edges.mid` 1, `edges.radiation` 0): the same faces and
// fluxes, bit for bit, the update's Σ only, ½(Σⁿ + Σⁿ⁺¹) written into the next state's Σ plane, nothing else taken
// (the gravity source, the radiation force and its push skipped) —, then `hydro_mid` writes it, 0 below Σ_vac, into P2's
// field (`mid_out`, its plane 10) — a held cell's own Σ, a cell left empty 0 —, P2's chains solve φ_mid and g_mid on it
// (step/grav.rs `Gravity::mid`), and the update multiplies g_mid by that same plane — so the masses that pull are the
// masses pulled, and the pairs' pulls cancel (M0-D181: Σ_mid·g with g from Σⁿ did not). φ_mid is then ½(φⁿ + φⁿ⁺¹), and
// the faces' work below moves E by exactly what the moved mass moves W = ½Σmφ (K symmetric); the predictor's half-step
// Σ, which it was until M0-D192, is not the midpoint of the mass HLL moves (its own face extrapolations, not HLL's
// fluxes: 3.8 sb short of it over the Massive's star at step 15,500), and the supernova life lost energy by it — up to
// 9,963 in one step at the bounce (tasks/M0-D192.md). The energy source is the work the step's mass fluxes do across φ (§0.5
// [M0-D64], [M0-D68]): a face whose mass flux q joins the cell i to its neighbour j does Δt·q·(φ_i − φ_j), i keeping
// ½Δt·p_i·(φ_i − φ_j) of it — p the two cells' half-step momenta on that axis — so each cell keeps the Δt·(Σu)·g its own
// momentum pays for; the rest, the work of the mass HLL's diffusion moves, D = Δt·(q − ½(p_i + p_j))·(φ_i − φ_j), when it
// is a cost (D < 0) is paid first from the pair's relative motion on the axis — at most half its kinetic energy, by an
// equal and opposite impulse — and what is left of it is shared by the two cells' heat above their floors at the step's
// start, each with 1 % of the heat its floor holds beside it [M1-D19] (by mass when neither has any, §0.5 [M0-D286]; on a face beside a held core by mass, each cell at most its heat
// plus its own claim, the overflow to the other, §0.5 [M0-D296]), a gain by
// w_i = Σ_i/(Σ_i + Σ_j), their half-step masses' share (`face_work`, `heat_at`); the neighbours' half-step centres cross through `mids`. Summed, the energy gained is what
// the moved mass does to W at the half step's φ_mid (§1.4.2 [M0-D183]), and the impulses cancel in the momentum. A ghost's g and φ are its edge cell's, so
// no work is done across the world's edge. `hydro_edges` recomputes the same predictor, so it binds g too. The twin's
// `Hydro::step_with` is the reference.
// [M0-D194] The kick's net taken back: P2's f32 FFT is not exactly circulant, so Σ Δt·Σ_src,mid·g_mid over the free
// cells keeps ~4 × 10⁻⁹ of its gross a step, one-signed while a star is one blob ((−0.037, −0.010) over the Sun-like's
// first 15,000 steps, 107 % of the grid's drift — tasks/M0-D194.md). `hydro_push_sum` sums the kicks `hydro_update`
// added, each f32 product as it was added, exactly in fixed point (2⁻²⁸) — on the gas's own field, the free cells' g_mid
// and the held cells' g_pull_mid (their spared kick, booked `held`), so the held core's pull and the sinks', real
// exchanges booked elsewhere, cancel out of it — and finds the densest free cell; `hydro_commit`
// takes the net K back from that one cell's momentum, E as it is — spread over every cell (a = K/M) it was under one ulp
// of g and lost (M0-D186), in one cell it is well above one ulp of its momentum.
// [M0-D212] K is not all f32 leaves: each cell's sum Σu − Δt·ΔF + kick + work + push rounds to its own f32, and over the
// Massive's collapse on 800 × 800 those roundings moved the invariant +0.24 in y in 2,000 steps, one-signed (the faces, the
// work and the kick against K each ≤ 4 × 10⁻³ — tasks/M0-D212.md). So the take-back carries T, the update's whole net on the
// momentum invariant: `hydro_net`, over the box tiles, sums exactly each free cell's Σⁿ⁺¹u − Σⁿu as the next state holds it
// and each held cell's spared, less the sinks' pull (the update's product on the whole field less the one on the gas's
// own), one partial a tile; `hydro_push_sum` adds the tiles and the faces' booked momentum (`hydro_edges`' f32 products)
// and finds the densest free cell among the tiles'; `hydro_commit` takes T back less the push its shares give. In exact
// arithmetic T is K + N.
// [M0-D195] The mass update's rounding given back: the faces' mass fluxes cancel exactly (M0-D199), but each cell's
// Σ − Δt·ΔF rounds to its own f32, so Σ over the grid walks off (−4.7 × 10⁻³ sb over the Sun-like bounce life's last 35,000
// steps, nothing else moving its mass — tasks/M0-D195.md). `hydro_push_sum` sums, exactly in fixed point (2⁻⁸, 2⁻²⁸,
// 2⁻⁴⁸), each free box cell's Σⁿ⁺¹ − Σⁿ and the mass each boundary face let out (`hydro_edges`' f32 product, as booked
// `escaped`; 0 at a bounce wall), adds the carry the last step left, and sums the free box cells' mass M = ΣΣⁿ⁺¹;
// `hydro_commit` gives the total G back to every free cell in proportion to its Σ, Σ += G·Σ/M — a uniform rescale, so
// equal cells stay equal (one cell taking it all left `sod`'s identical rows 2 × 10⁻⁵ apart) — its fractions, momentum
// and E as they are; `hydro_settle` sums exactly what f32 kept of the shares (most are under half an ulp and wait) and
// carries G less that to the next step (`push_net`'s MASS_CARRY, a dump's `resume.mass_carry`).
//
// The radiation force (§2.4.4; M0-T43), when the step runs P5 (`edges.radiation`): `hydro_update` adds Δt·f to a gas
// cell's momentum, f = κΣF/c_sb from the cell as the step found it and F as P5 left it in `side.flux` at the end of the
// last step — the previous step's flux, since P5 runs after P4 —, after the flux differences and gravity's source; E is
// left as it is (the work comes out of the thermal energy), capped at the heat the cell holds above its floor (§0.5
// [M0-D58], `push_share`). The predictor is not kicked and the boundary fluxes do not see it, so `hydro_edges` binds no F.
// [M0-D184] The force never moves the grid's momentum: the cell-centred κΣF/c_sb does not telescope where κΣ jumps, and
// the cap trims one side of pushes that should cancel (M0-D184 measured +3.6 a step at the Massive's collapse against a
// net of 0.04 uncapped). So `hydro_update` writes the push it applied, s·d, over its own cell's F (consumed; P5 rewrites
// F over the whole box after P4), 0 in every other box cell; `hydro_push_sum`, one workgroup, sums it over the box — the
// net N and the gross S = Σ|s·d| in compensated f32, a fixed order —; `hydro_commit` takes |s·d|·N/S back from each
// pushed cell, E as it is, before the sticky wall. The twin's `Hydro::step_forced` is the reference.
// [M0-D199] Most of those shares are under half an ulp of their cell's momentum, so f32 rounds them away (on the Sun-like
// bounce life, steps 22,000–45,000, the commit gave back (4.2 × 10⁻³, 2.3 × 10⁻³) less than N — tasks/M0-D199.md):
// `hydro_push_sum` forms each free cell's subtraction as `hydro_commit` will, fl(m − t), t = |s·d|·N/S, sums what it keeps,
// fl(m − t) − m, exactly in fixed point (to 2⁻⁴⁸), and the densest free cell gives the rest, −N − Σ kept, back with K —
// the share each cell gives stays [M0-D184]'s, what f32 drops is settled in one place. The twin, in f64, drops nothing.
//
// Held cells (§2.3.4 [M0-TG2], §1.4.2 [M0-TG2]; M0-D71c), the mask the last P8 wrote (state.rs `State::held`, read here
// as a sampled texture: the update's 8 storage slots are full): a face between two held cells, or between a held cell and
// the world's edge, carries nothing, and a face between a held and a free cell is a reflecting wall — HLL between the
// free side's predicted face and its mirror, mass, energy and species exactly 0 (`held_wall`), never §2.8's Π alone. No
// work is done across a face with a held side, so neither cell takes `face_work` there; the free cell keeps its Σg kick,
// and on a held face-neighbour's axis its slopes read its hydrostatic ghost in the held cell's place ([M0-D279],
// `wall_ghost`). A held cell takes no flux difference, no gravity source and no radiation force: `hydro_update` writes
// its Σ, E and species as they were and, in its momentum planes, the momentum it was spared — its momentum flux
// differences and Δt·Σg, Σ its plane-10 source and g there the half step's g_pull_mid, the pull of all but the held cells
// (§1.4.2 [M0-D149], [M0-D183], `pull_at`) —, which `hydro_commit` books into `held` (`booking.held`) and never writes, so the held cell
// keeps its momentum, 0 since P8 held it. `hydro_edges` books nothing at a held edge cell. One-way inflow is not built
// (§0.5 [M0-D71]; M0-D71f). [M0-D172] The wall is sticky: `hydro_commit` sets a free gas cell's (Σ ≥ Σ_vac) momentum into
// a held face-neighbour to 0, E as it is — the infall's kinetic energy becomes heat — and books it into `held` with the spared:
// a standing infall (momentum, no mass flux) held an unresolved rim up, and gravity's face work debited its kick from the
// rim's heat into P8's floor (M0-D172). The twin's `Hydro::step_held` is the reference.
//
// A cell below Σ_vac reads as the floor state (Σ_floor, at rest, T_floor), as P9's rates do (M0-T20) — the box's ghost
// ring included, where an uploaded vacuum cell may hold Σ = 0; a cell and its four neighbours all below Σ_vac are left
// as they are. A face state's Σ is held between its cell's and the neighbour's on that side, as MC keeps it in exact
// arithmetic — in f32 it rounds to 0 beside such a cell (`bracketed`, M0-D44). Δt is the Δt record's first word (P1). No atomic, no cross-invocation order: the same state gives the
// same next state, bit for bit (§1.3.4).

struct Dims {
    width: u32,
    height: u32,
    cells: u32,
    _pad: u32,
}

// The active box (reduce.wgsl `ActiveBox`, boxfit.rs).
struct ActiveBox {
    x0: u32,
    y0: u32,
    w: u32,
    h: u32,
    fft_w: u32,
    fft_h: u32,
    from_step: u32,
    fits: u32,
}

@group(0) @binding(0) var<uniform> dims: Dims;
// The state as the step found it: the hydro planes (sigma, mom_x, mom_y, energy), then the species planes (x_H … x_Ne,
// x_Mg … x_n), row-major.
@group(0) @binding(1) var<storage, read> hydro: array<f32>;
@group(0) @binding(2) var<storage, read> species_a: array<f32>;
@group(0) @binding(3) var<storage, read> species_b: array<f32>;
// The next state: the state's 14 planes in §2.2's order, the first 7 in `next_lo`, the last 7 in `next_hi` (step/hydro.rs)
// — two buffers, so the update keeps a storage slot for g within WebGPU's 8.
@group(0) @binding(4) var<storage, read_write> next_lo: array<f32>;
@group(0) @binding(5) var<storage, read_write> next_hi: array<f32>;
// P5's flux F (state.rs `side.flux`): the x plane, then the y plane, cell-centred, row-major — read only when
// `edges.radiation` is 1 (else a placeholder is bound). The update's eighth storage buffer. [M0-D184] The update
// overwrites each box cell's with the push it applied (the header comment), which `hydro_push_sum` and `hydro_commit` read.
@group(0) @binding(6) var<storage, read_write> rad_flux: array<f32>;
@group(0) @binding(7) var<uniform> abox: ActiveBox;
// The Δt record (reduce.wgsl `DtState`), its first four words as a uniform — so the update keeps a storage slot for F
// (M0-T43): word 0 is Δt_n.
@group(0) @binding(8) var<uniform> dt_rec: vec4<f32>;
// `hydro_commit`'s writable view of the state.
@group(0) @binding(9) var<storage, read_write> out_hydro: array<f32>;
@group(0) @binding(10) var<storage, read_write> out_a: array<f32>;
@group(0) @binding(11) var<storage, read_write> out_b: array<f32>;
// The booking's `escaped` buffer (state.rs `booking.escaped`): 14 planes — mass, mom_x, mom_y, energy, each species'
// mass — of 2 (width + height) boundary-face slots each: x = 0 by y, x = width − 1 by y, y = 0 by x, y = height − 1 by x.
@group(0) @binding(12) var<storage, read_write> escaped: array<f32>;

// The edge mode: `leave` 1, bounce 0; `gravity` 1 when the step runs P2 (`grav` is then its g); `radiation` 1 when it
// runs P5 (`rad_flux` is then its F); `mid` 1 in the mid pass's own uniform only ([M0-D192], the header comment); then
// the radiation force's constants (physics.json, §2.4.2).
struct Edges {
    leave: u32,
    gravity: u32,
    radiation: u32,
    mid: u32,
    kappa0: f32,
    c_sb: f32,
    kappa_dust: f32,
    t_dust: f32,
}
@group(0) @binding(13) var<uniform> edges: Edges;
// P2's g = −∇φ (step/grav.rs `field`): the x plane, the y plane, then φ's, then g_pull's x and y planes, row-major over
// the world — read only when `edges.gravity` is 1 (else a placeholder is bound).
@group(0) @binding(14) var<storage, read> grav: array<f32>;
// The hold's mask (state.rs `State::held`): 1 where a cell is held, as the last P8 left it.
@group(0) @binding(15) var held: texture_2d<u32>;
// The booking's `held` buffer (state.rs `booking.held`): held.spared.mom_x's plane, then held.spared.mom_y's, one slot per
// cell — `hydro_commit`'s.
@group(0) @binding(16) var<storage, read_write> held_book: array<f32>;
// P2's field as `hydro_mid` writes it (the same buffer as `grav`, never bound both ways in one dispatch): Σ_src at the
// half step into plane MID_SRC (§1.4.2 [M0-D183], [M0-D192]).
@group(0) @binding(17) var<storage, read_write> mid_out: array<f32>;
// [M0-D184] The radiation force's sums over the box (`hydro_push_sum`): the net push N (x, y), the gross S = Σ|s·d|;
// [M0-D194] words 4–7: gravity's net kick K (x, y) — [M0-D212] the update's whole net momentum T less N, [M0-D199] less the
// push's remainder — and the densest free cell's
// index (−1: none), taken back from it; [M0-D214] word 7 the take-back's |net| summed over the steps. [M0-D195] Words 8–11: the mass given back G, the free box cells' mass M = ΣΣⁿ⁺¹
// its shares divide by, the carry (`hydro_settle`'s), a pad; from word 12 (FACE_MASS) one per boundary-face slot, the mass
// `hydro_edges` let out of it this step, then [M0-D212] two per slot, the momentum it booked (`face_mom`).
@group(0) @binding(18) var<storage, read_write> push_net: array<f32>;
const MASS_G: u32 = 8u;
const MASS_TOTAL: u32 = 9u;
const MASS_CARRY: u32 = 10u;
const FACE_MASS: u32 = 12u;
// [M0-D212] After the faces' mass words, two per boundary-face slot: the momentum `hydro_edges` booked from it this step.
fn face_mom() -> u32 {
    return FACE_MASS + 2u * (dims.width + dims.height);
}
// [M0-D194] P2's field of the gas alone (step/grav.rs `Gravity::gas_field`; `grav` itself when the step runs no P3): its
// half-step planes are g_mid and g_pull_mid without the sinks' pull, which `hydro_push_sum` sums K on — `hydro_push_sum`'s.
@group(0) @binding(19) var<storage, read> grav_gas: array<f32>;
// [M0-D212] `hydro_net`'s partials, NET_WORDS a box tile: T's words (a, b, c; x then y) and the tile's densest free cell
// (Σ_src, its index; f32 bits) — `hydro_net`'s, `hydro_push_sum`'s.
@group(0) @binding(20) var<storage, read_write> net_tiles: array<i32>;
const NET_WORDS: u32 = 8u;

// The field's half-step planes (step/grav.rs `FIELD_PLANES`): g_mid's x (y the next), φ_mid, g_pull_mid's x (y the next),
// Σ_src at the half step.
const MID_G: u32 = 5u;
const MID_PHI: u32 = 7u;
const MID_PULL: u32 = 8u;
const MID_SRC: u32 = 10u;

const PLANES_A: u32 = 5u;
const PLANES_B: u32 = 5u;
// The planes `next_lo` holds.
const NEXT_LO: u32 = 7u;
// Conserved components per cell: Σ, Σu, Σv, E, then Σ X_i.
const COMPONENTS: u32 = 14u;

// A cell's primitives: Σ, u, v, the total pressure Π and the mass fractions.
struct Prim {
    sigma: f32,
    u: f32,
    v: f32,
    pi: f32,
    x: array<f32, 10>,
}

// A predicted face state: its primitives and its conserved (Σ, Σu, Σv, E).
struct Face {
    p: Prim,
    q: vec4<f32>,
}

// A cell's predictor: its four face states, [x−, x+, y−, y+], and its centre's (Σ, Σu, Σv) half a step on.
struct Predicted {
    faces: array<Face, 4>,
    mid: vec3<f32>,
}

// An Inf or a NaN, told by its exponent bits (floors.wgsl) — never a float comparison, which WGSL may fold away.
fn non_finite(v: f32) -> bool {
    return (bitcast<u32>(v) & 0x7f800000u) == 0x7f800000u;
}

// Cell `cell` as primitives: the floor state below Σ_vac, else ε_th from E floored at T_floor/μ (§2.3.3).
fn read_cell(cell: u32) -> Prim {
    let n = dims.cells;
    var x: array<f32, 10>;
    for (var i = 0u; i < PLANES_A; i++) {
        x[i] = species_a[i * n + cell];
    }
    for (var i = 0u; i < PLANES_B; i++) {
        x[PLANES_A + i] = species_b[i * n + cell];
    }
    let comp = composition(x);
    let x_n = x[ID_N];
    let eps_floor = eps_th_floor(comp.inv_mu);
    let sigma = hydro[cell];
    if (sigma < eos.sigma_vac) {
        let s = eos.sigma_floor;
        return Prim(s, 0.0, 0.0, pressure(s, eps_floor, comp.y_e, x_n), x);
    }
    let mom = vec2<f32>(hydro[n + cell], hydro[2u * n + cell]);
    let eps_th = max(eps_th_raw(sigma, mom, hydro[3u * n + cell], comp.y_e, x_n), eps_floor);
    return Prim(sigma, mom.x / sigma, mom.y / sigma, pressure(sigma, eps_th, comp.y_e, x_n), x);
}

// The cell at (x, y), or a ghost beyond the edge (§2.8): bounce, its mirror inside with the normal velocity negated;
// leave, the edge cell with the normal velocity clamped outward.
// One `read_cell` for both edges: DXC inlines every call (M0-D118).
fn read_at(x: i32, y: i32) -> Prim {
    let w = i32(dims.width);
    let h = i32(dims.height);
    let leave = edges.leave != 0u;
    var mx = x;
    var my = y;
    if (leave) {
        mx = clamp(x, 0, w - 1);
        my = clamp(y, 0, h - 1);
    } else {
        if (x < 0) {
            mx = -1 - x;
        } else if (x >= w) {
            mx = 2 * w - 1 - x;
        }
        if (y < 0) {
            my = -1 - y;
        } else if (y >= h) {
            my = 2 * h - 1 - y;
        }
    }
    var p = read_cell(u32(my) * dims.width + u32(mx));
    if (leave) {
        if (x < 0) {
            p.u = min(p.u, 0.0);
        } else if (x >= w) {
            p.u = max(p.u, 0.0);
        }
        if (y < 0) {
            p.v = min(p.v, 0.0);
        } else if (y >= h) {
            p.v = max(p.v, 0.0);
        }
        return p;
    }
    if (mx != x) {
        p.u = -p.u;
    }
    if (my != y) {
        p.v = -p.v;
    }
    return p;
}

// Whether the cell at (x, y) is held; a cell outside the world is not.
fn held_at(x: i32, y: i32) -> bool {
    if (x < 0 || y < 0 || x >= i32(dims.width) || y >= i32(dims.height)) {
        return false;
    }
    return textureLoad(held, vec2<i32>(x, y), 0).x != 0u;
}

// [M0-D287] Whether the cell at (x, y) is free with a held face-neighbour: a face either of whose free cells is one is
// beside the held core (the header comment).
fn beside_held(x: i32, y: i32) -> bool {
    return !held_at(x, y) && (held_at(x - 1, y) || held_at(x + 1, y) || held_at(x, y - 1) || held_at(x, y + 1));
}

// Whether the cell at (x, y) holds less than Σ_vac; a cell outside the world counts as vacuum.
fn vacuum_at(x: i32, y: i32) -> bool {
    if (x < 0 || y < 0 || x >= i32(dims.width) || y >= i32(dims.height)) {
        return true;
    }
    return hydro[u32(y) * dims.width + u32(x)] < eos.sigma_vac;
}

// The radiation force per area f = κΣF/c_sb on gas cell `cell` (§2.4.4), κ = κ₀(1 + X_H) plus κ_dust Z_met where
// T < T_dust (§2.4.2, as heat.wgsl's `heat_cells`), from the state as the step found it.
fn radiation_force(cell: u32) -> vec2<f32> {
    let n = dims.cells;
    let sigma = hydro[cell];
    var kappa = edges.kappa0 * (1.0 + species_a[ID_H * n + cell]);
    if (edges.kappa_dust != 0.0) {
        var x: array<f32, 10>;
        for (var i = 0u; i < PLANES_A; i++) {
            x[i] = species_a[i * n + cell];
            x[PLANES_A + i] = species_b[i * n + cell];
        }
        let comp = composition(x);
        let mom = vec2<f32>(hydro[n + cell], hydro[2u * n + cell]);
        let eps = max(eps_th_raw(sigma, mom, hydro[3u * n + cell], comp.y_e, x[ID_N]), eps_th_floor(comp.inv_mu));
        if (temperature(eps, comp.inv_mu) < edges.t_dust) {
            kappa += edges.kappa_dust * comp.z_met;
        }
    }
    return kappa * sigma * vec2<f32>(rad_flux[cell], rad_flux[n + cell]) / edges.c_sb;
}

// The share s ∈ [0, 1] of the impulse `d` the updated cell `u` can pay for (§0.5 [M0-D58]): the push's work
// (|p₀ + s d|² − |p₀|²)/2Σ at most the thermal energy above the floor, A = Σ(ε_th − T_floor/μ); 0 when A is not
// positive. The root is taken in the form without cancellation on each sign of p₀·d (the twin's `push_share`).
fn push_share(u: array<f32, 14>, d: vec2<f32>) -> f32 {
    let d2 = dot(d, d);
    if (d2 == 0.0) {
        return 1.0;
    }
    let sigma = u[0];
    var x: array<f32, 10>;
    for (var i = 0u; i < 10u; i++) {
        x[i] = u[4u + i] / sigma;
    }
    let comp = composition(x);
    let p0 = vec2<f32>(u[1], u[2]);
    let a = sigma * (eps_th_raw(sigma, p0, u[3], comp.y_e, x[ID_N]) - eps_th_floor(comp.inv_mu));
    if (!(a > 0.0)) {
        return 0.0;
    }
    let q = dot(p0, d);
    let disc = sqrt(q * q + 2.0 * sigma * a * d2);
    var root = (disc - q) / d2;
    if (q >= 0.0) {
        root = 2.0 * sigma * a / (q + disc);
    }
    return min(root, 1.0);
}

// g at (x, y), a ghost's its edge cell's; 0 when the step runs no P2.
fn accel_at(x: i32, y: i32) -> vec2<f32> {
    if (edges.gravity == 0u) {
        return vec2<f32>(0.0, 0.0);
    }
    let cell = u32(clamp(y, 0, i32(dims.height) - 1)) * dims.width + u32(clamp(x, 0, i32(dims.width) - 1));
    return vec2<f32>(grav[cell], grav[dims.cells + cell]);
}

// φ_mid at (x, y), the half step's (§1.4.2 [M0-D183]), a ghost's its edge cell's (so no work is done across the world's
// edge); read only when the step runs P2.
fn phi_at(x: i32, y: i32) -> f32 {
    let cell = u32(clamp(y, 0, i32(dims.height) - 1)) * dims.width + u32(clamp(x, 0, i32(dims.width) - 1));
    return grav[MID_PHI * dims.cells + cell];
}

// g_pull_mid at the cell (x, y) inside the world — the half step's pull of all but the held cells, what a held cell's
// spared Σg·Δt reads (§1.4.2 [M0-D149], [M0-D183]); read only when the step runs P2.
fn pull_at(x: i32, y: i32) -> vec2<f32> {
    let cell = u32(y) * dims.width + u32(x);
    return vec2<f32>(grav[MID_PULL * dims.cells + cell], grav[(MID_PULL + 1u) * dims.cells + cell]);
}

// g_mid at the cell (x, y) inside the world, and Σ_src at the half step there — the pull and the mass it multiplies
// (§1.4.2 [M0-D183]); read only when the step runs P2.
fn mid_kick_at(x: i32, y: i32) -> vec3<f32> {
    let cell = u32(y) * dims.width + u32(x);
    let n = dims.cells;
    return vec3<f32>(grav[MID_G * n + cell], grav[(MID_G + 1u) * n + cell], grav[MID_SRC * n + cell]);
}

// [M0-D286] The heat above the floor at the step's start of the cell (x, y), A = Σ(ε_th − T_floor/μ) ≥ 0 — what a face's
// cost left after the relative motion is shared by (`face_work`) —, and [M1-D19] FLOOR_SHARE·Σ·T_floor/μ beside it; 0 in
// vacuum and past the world's edge (no work there).
fn heat_at(x: i32, y: i32) -> vec2<f32> {
    if (x < 0 || y < 0 || x >= i32(dims.width) || y >= i32(dims.height) || vacuum_at(x, y)) {
        return vec2<f32>(0.0);
    }
    let n = dims.cells;
    let cell = u32(y) * dims.width + u32(x);
    let sigma = hydro[cell];
    var xs: array<f32, 10>;
    for (var i = 0u; i < PLANES_A; i++) {
        xs[i] = species_a[i * n + cell];
    }
    for (var i = 0u; i < PLANES_B; i++) {
        xs[PLANES_A + i] = species_b[i * n + cell];
    }
    let comp = composition(xs);
    let p0 = vec2<f32>(hydro[n + cell], hydro[2u * n + cell]);
    let eps_floor = eps_th_floor(comp.inv_mu);
    let a = max(sigma * (eps_th_raw(sigma, p0, hydro[3u * n + cell], comp.y_e, xs[ID_N]) - eps_floor), 0.0);
    return vec2<f32>(a, FLOOR_SHARE * sigma * eps_floor);
}

// [M1-D19] The part of the heat its floor holds that a cell shares a cost by beside A (the twin's `FLOOR_SHARE`): at the
// floor A is rounding alone, and by A two such cells shared the cost by noise.
const FLOOR_SHARE: f32 = 0.01;

// Gravity's source at one face over the step (the header comment), for the face's low cell (−x or −y) and its high cell
// alike, so the two read the same numbers: `q` the face's mass flux along +x or +y, `sl`, `sh` the two cells' half-step Σ,
// `pl`, `ph` their half-step momenta on that axis, `d` = φ_low − φ_high. Returns (the impulse to the low cell — the high
// cell takes its negative —, the low cell's energy, the high cell's). Each keeps ½Δt·p·d of its own; the work of the
// diffusive flux beyond the two momenta, when it is a cost, is paid first from the pair's relative motion on the axis, at
// most half its kinetic energy ½Δu²/(1/Σ_l + 1/Σ_h), by the equal and opposite impulse that takes it (the smaller root,
// in the form without cancellation); the rest of a cost is shared by the two cells' heat above their floors at the step's
// start, `hl.x`, `hh.x`, each with its floor's part `.y` (by mass when all are 0, §0.5 [M0-D286], [M1-D19]), a gain by mass. [M0-D296] On a face `near` a held core a
// cost's rest is shared by mass, each cell at most its heat plus its own claim ½Δt·p·d > 0, the overflow to the other,
// what neither can pay by mass (§0.5 [M0-D296]).
fn face_work(q: f32, sl: f32, sh: f32, pl: f32, ph: f32, d: f32, dt: f32, hl: vec2<f32>, hh: vec2<f32>, near: bool) -> vec3<f32> {
    let al = hl.x;
    let ah = hh.x;
    let a = max(sl, 0.0);
    let b = max(sh, 0.0);
    var w = 0.5;
    if (a + b > 0.0) {
        w = a / (a + b);
    }
    let extra = dt * (q - 0.5 * (pl + ph)) * d;
    var c = 0.0;
    var kick = 0.0;
    var el = 0.0;
    var eh = 0.0;
    if (extra < 0.0 && a > 0.0 && b > 0.0) {
        let ul = pl / a;
        let uh = ph / b;
        let du = ul - uh;
        let inv = 1.0 / a + 1.0 / b;
        c = min(-extra, 0.25 * du * du / inv);
        if (c > 0.0) {
            let disc = sqrt(max(du * du - 2.0 * inv * c, 0.0));
            kick = -2.0 * c / (du + sign(du) * disc);
            el = ul * kick + 0.5 * kick * kick / a;
            eh = -uh * kick + 0.5 * kick * kick / b;
        }
    }
    let rest = extra + c;
    let own_l = 0.5 * dt * pl * d;
    let own_h = 0.5 * dt * ph * d;
    var rl = 0.0;
    var rh = 0.0;
    if (rest < 0.0 && near) {
        // [M0-D296] Beside a held core: by mass, each cell at most its heat and what its own momentum claimed on this
        // face, the overflow to the other; what neither can pay, past both, by mass (§0.5 [M0-D296]).
        let cost = -rest;
        let kl = al + max(own_l, 0.0);
        let kh = ah + max(own_h, 0.0);
        var pay = kl + w * (cost - kl - kh);
        if (cost <= kl + kh) {
            pay = max(min(w * cost, kl), cost - kh);
        }
        rl = -pay;
        rh = pay - cost;
    } else {
        let bl = al + hl.y;
        let bh = ah + hh.y;
        if (rest < 0.0 && bl + bh > 0.0) {
            w = bl / (bl + bh);
        }
        rl = w * rest;
        rh = (1.0 - w) * rest;
    }
    return vec3<f32>(kick, own_l + rl + el, own_h + rh + eh);
}

// The monotonised-central slope: ½(r − l) limited to twice either one-sided difference, 0 at an extremum.
fn mc(l: f32, c: f32, r: f32) -> f32 {
    let a = c - l;
    let b = r - c;
    if (a * b <= 0.0) {
        return 0.0;
    }
    let m = min(min(abs(0.5 * (a + b)), 2.0 * abs(a)), 2.0 * abs(b));
    return select(-m, m, a > 0.0);
}

// The thermal bracket's bound (§2.3.4 [M0-D155]; the twin's `HOT_FACE`): a face's Π/Σ at most this many times the largest
// of its slope's three cells'.
const HOT_FACE: f32 = 2.0;

// The slope of a cell along one axis from its two neighbours on it; the species' central differences all scaled by the
// one factor that brings the most limited within its MC slope (so they keep summing to zero); Σ and Π flat where the
// thermal bracket refuses their faces.
fn slope(l: Prim, c: Prim, r: Prim) -> Prim {
    var central: array<f32, 10>;
    var theta = 1.0;
    for (var i = 0u; i < N_SPECIES; i++) {
        central[i] = 0.5 * (r.x[i] - l.x[i]);
        if (central[i] != 0.0) {
            theta = min(theta, mc(l.x[i], c.x[i], r.x[i]) / central[i]);
        }
    }
    for (var i = 0u; i < N_SPECIES; i++) {
        central[i] = theta * central[i];
    }
    var s = Prim(mc(l.sigma, c.sigma, r.sigma), mc(l.u, c.u, r.u), mc(l.v, c.v, r.v), mc(l.pi, c.pi, r.pi), central);
    // The thermal bracket (§2.3.4 [M0-D155]): Σ and Π flat when either face's Π/Σ passes HOT_FACE × the hottest of the
    // three cells' (or is not a number) — the twin's `slope`.
    let hottest = max(max(l.pi / l.sigma, c.pi / c.sigma), r.pi / r.sigma);
    let lo_ok = c.pi - 0.5 * s.pi <= HOT_FACE * hottest * (c.sigma - 0.5 * s.sigma);
    let hi_ok = c.pi + 0.5 * s.pi <= HOT_FACE * hottest * (c.sigma + 0.5 * s.sigma);
    if (!(lo_ok && hi_ok)) {
        s.sigma = 0.0;
        s.pi = 0.0;
    }
    return s;
}

// `c + f · s`.
fn offset(c: Prim, s: Prim, f: f32) -> Prim {
    var x: array<f32, 10>;
    for (var i = 0u; i < N_SPECIES; i++) {
        x[i] = c.x[i] + f * s.x[i];
    }
    return Prim(c.sigma + f * s.sigma, c.u + f * s.u, c.v + f * s.v, c.pi + f * s.pi, x);
}

// Face state `w` of cell `c` with its Σ held between `c`'s and the neighbour `n`'s on that side (M0-D44). The MC slope keeps
// it there in exact arithmetic; in f32, c − ½·2(c − n) is exactly 0 when n is below half of c's ulp (a dense cell facing a
// floor cell, its far neighbour ≥ 4 × denser), and `cons` would divide by it — the twin's f64 face is n.
fn bracketed(w: Prim, c: Prim, n: Prim) -> Prim {
    var b = w;
    b.sigma = clamp(w.sigma, min(c.sigma, n.sigma), max(c.sigma, n.sigma));
    return b;
}

// The conserved vector of primitives: E = Σ(ε_th + ε_cold) + ½Σ|u|², ε_th = (Π − Π_e − Π_n)/Σ floored at T_floor/μ.
fn cons(p: Prim) -> array<f32, 14> {
    let comp = composition(p.x);
    let x_n = p.x[ID_N];
    let thermal = (p.pi - pi_e(p.sigma, comp.y_e) - pi_n(p.sigma, x_n)) / p.sigma;
    let eps_th = max(thermal, eps_th_floor(comp.inv_mu));
    var u: array<f32, 14>;
    u[0] = p.sigma;
    u[1] = p.sigma * p.u;
    u[2] = p.sigma * p.v;
    u[3] = p.sigma * (eps_th + eps_cold(p.sigma, comp.y_e, x_n)) + 0.5 * p.sigma * (p.u * p.u + p.v * p.v);
    for (var i = 0u; i < N_SPECIES; i++) {
        u[4u + i] = p.sigma * p.x[i];
    }
    return u;
}

// The flux through a face normal to `dir` (0: x, 1: y) of a state whose total energy per area is `energy`.
fn flux(p: Prim, energy: f32, dir: u32) -> array<f32, 14> {
    let un = select(p.v, p.u, dir == 0u);
    let ut = select(p.u, p.v, dir == 0u);
    let mass = p.sigma * un;
    var f: array<f32, 14>;
    f[0] = mass;
    // Constant indices: an index from `dir` would keep the array out of registers.
    if (dir == 0u) {
        f[1] = mass * un + p.pi;
        f[2] = mass * ut;
    } else {
        f[1] = mass * ut;
        f[2] = mass * un + p.pi;
    }
    f[3] = (energy + p.pi) * un;
    for (var i = 0u; i < N_SPECIES; i++) {
        f[4u + i] = mass * p.x[i];
    }
    return f;
}

// A face state from primitives `base` (conserved `u0`) advanced by the Hancock increment `delta`; the unevolved state
// when the advanced one is not a state (Σ ≤ 0, no thermal energy left, not finite).
fn evolved(base: Prim, u0: array<f32, 14>, delta: array<f32, 14>) -> Face {
    let unevolved = Face(base, vec4<f32>(u0[0], u0[1], u0[2], u0[3]));
    var u: array<f32, 14>;
    var bad = false;
    for (var k = 0u; k < COMPONENTS; k++) {
        u[k] = u0[k] + delta[k];
        bad = bad || non_finite(u[k]);
    }
    let sigma = u[0];
    if (bad || sigma <= 0.0) {
        return unevolved;
    }
    var x: array<f32, 10>;
    for (var i = 0u; i < N_SPECIES; i++) {
        x[i] = u[4u + i] / sigma;
    }
    let comp = composition(x);
    let x_n = x[ID_N];
    let raw = u[3] / sigma - 0.5 * (u[1] * u[1] + u[2] * u[2]) / (sigma * sigma) - eps_cold(sigma, comp.y_e, x_n);
    if (non_finite(raw) || raw <= 0.0) {
        return unevolved;
    }
    let eps_th = max(raw, eps_th_floor(comp.inv_mu));
    let p = Prim(sigma, u[1] / sigma, u[2] / sigma, pressure(sigma, eps_th, comp.y_e, x_n), x);
    return Face(p, vec4<f32>(u[0], u[1], u[2], u[3]));
}

// The Hancock delta `delta` of a face state `p` with its half kick under g added (the header comment).
fn kicked(delta: array<f32, 14>, p: Prim, g: vec2<f32>, half: f32) -> array<f32, 14> {
    var d = delta;
    d[1] += half * p.sigma * g.x;
    d[2] += half * p.sigma * g.y;
    d[3] += half * p.sigma * ((p.u + 0.5 * half * g.x) * g.x + (p.v + 0.5 * half * g.y) * g.y);
    return d;
}

// A cell's Hancock step: its four unevolved face states, [x−, x+, y−, y+], their conserved vectors, the flux delta,
// its centre's (Σ, Σu, Σv) half a step on and its g.
struct Hancock {
    w: array<Prim, 4>,
    u: array<array<f32, 14>, 4>,
    delta: array<f32, 14>,
    mid: vec3<f32>,
    g: vec2<f32>,
}

// [M0-D279] The hydrostatic ghost a free cell's slopes read on axis `dir` in a held face-neighbour's place (the twin's
// `Prim::wall_ghost`): the cell mirrored and one cell down the γ = 2 polytrope through it in hydrostatic balance, its
// enthalpy 2Π/Σ raised by `gn`, P2's g at the cell into the wall (0 when it points away) — Σ·q and Π·q², q = 1 +
// Σ·gn/(2Π). The held core's own Π read as the next cell put the wall face far above the cell's weight, which stood it
// moving out and P8's floor refilling it (M0-D274).
fn wall_ghost(c: Prim, dir: u32, gn: f32) -> Prim {
    var m = c;
    if (dir == 0u) {
        m.u = -c.u;
    } else {
        m.v = -c.v;
    }
    if (c.pi > 0.0) {
        let q = 1.0 + c.sigma * max(gn, 0.0) / (2.0 * c.pi);
        m.sigma = c.sigma * q;
        m.pi = c.pi * q * q;
    }
    return m;
}

// The Hancock step of the cell at (x, y) from its primitives `c` and its neighbours' on x (`xl`, `xr`) and y (`yl`, `yr`);
// a free cell inside the world reads its hydrostatic ghost in a held face-neighbour's place ([M0-D279], `wall_ghost`).
fn hancock(c: Prim, xl0: Prim, xr0: Prim, yl0: Prim, yr0: Prim, x: i32, y: i32, half: f32) -> Hancock {
    var xl = xl0;
    var xr = xr0;
    var yl = yl0;
    var yr = yr0;
    let in_world = x >= 0 && y >= 0 && x < i32(dims.width) && y < i32(dims.height);
    if (in_world && !held_at(x, y)) {
        let ga = accel_at(x, y);
        if (held_at(x - 1, y)) {
            xl = wall_ghost(c, 0u, -ga.x);
        }
        if (held_at(x + 1, y)) {
            xr = wall_ghost(c, 0u, ga.x);
        }
        if (held_at(x, y - 1)) {
            yl = wall_ghost(c, 1u, -ga.y);
        }
        if (held_at(x, y + 1)) {
            yr = wall_ghost(c, 1u, ga.y);
        }
    }
    let sx = slope(xl, c, xr);
    let sy = slope(yl, c, yr);
    let w = array<Prim, 4>(bracketed(offset(c, sx, -0.5), c, xl), bracketed(offset(c, sx, 0.5), c, xr),
        bracketed(offset(c, sy, -0.5), c, yl), bracketed(offset(c, sy, 0.5), c, yr));
    let u = array<array<f32, 14>, 4>(cons(w[0]), cons(w[1]), cons(w[2]), cons(w[3]));
    let fxl = flux(w[0], u[0][3], 0u);
    let fxr = flux(w[1], u[1][3], 0u);
    let fyl = flux(w[2], u[2][3], 1u);
    let fyr = flux(w[3], u[3][3], 1u);
    var delta: array<f32, 14>;
    for (var k = 0u; k < COMPONENTS; k++) {
        delta[k] = half * ((fxl[k] - fxr[k]) + (fyl[k] - fyr[k]));
    }
    var mid = vec3<f32>(c.sigma + delta[0], c.sigma * c.u + delta[1], c.sigma * c.v + delta[2]);
    var g = vec2<f32>(0.0, 0.0);
    if (edges.gravity != 0u) {
        g = accel_at(x, y);
        mid.y += half * c.sigma * g.x;
        mid.z += half * c.sigma * g.y;
    }
    return Hancock(w, u, delta, mid, g);
}

// The predicted face state from face `w` (conserved `u0`) of a Hancock step: advanced by its `delta`, kicked by its g
// when the step runs P2.
fn face_state(w: Prim, u0: array<f32, 14>, delta: array<f32, 14>, g: vec2<f32>, half: f32) -> Face {
    var d = delta;
    if (edges.gravity != 0u) {
        d = kicked(delta, w, g, half);
    }
    return evolved(w, u0, d);
}

// Face `k` ([x−, x+, y−, y+]) of a Hancock step, predicted alone: the face is chosen before it is evolved, so a caller
// that needs one face runs one `evolved` (DXC inlines every call, M0-D118).
fn hancock_face(h: Hancock, k: u32, half: f32) -> Face {
    var w = h.w[0];
    var u0 = h.u[0];
    if (k == 1u) {
        w = h.w[1];
        u0 = h.u[1];
    } else if (k == 2u) {
        w = h.w[2];
        u0 = h.u[2];
    } else if (k == 3u) {
        w = h.w[3];
        u0 = h.u[3];
    }
    return face_state(w, u0, h.delta, h.g, half);
}

// A Hancock step's four predicted face states and its centre half a step on.
fn predict(h: Hancock, half: f32) -> Predicted {
    let faces = array<Face, 4>(face_state(h.w[0], h.u[0], h.delta, h.g, half),
        face_state(h.w[1], h.u[1], h.delta, h.g, half), face_state(h.w[2], h.u[2], h.delta, h.g, half),
        face_state(h.w[3], h.u[3], h.delta, h.g, half));
    return Predicted(faces, h.mid);
}

// Predicted face `k` ([x−, x+, y−, y+]) of the cell at (x, y), read from the state (`hydro_edges`; `hydro_update` reads
// its tile's primitives instead).
fn cell_face(x: i32, y: i32, k: u32, half: f32) -> Face {
    let c = read_at(x, y);
    return hancock_face(hancock(c, read_at(x - 1, y), read_at(x + 1, y), read_at(x, y - 1), read_at(x, y + 1), x, y, half), k,
        half);
}

// The face flux across a face normal to `dir` between `l` and `r`: Toro's HLLC (§2.3.4 [M0-D285]; the name kept from the
// HLL it replaced), the twin's `Hydro::hll` — Davis speeds; the contact speed s*; K = L when s* ≥ 0, else R;
// F = F_K + s_K(U*_K − U_K); the species flux F_Σ·X_K (F_Σ has s*'s sign). [M0-D287] `near` (a face beside a held
// core) and converging (u_L > u_R): HLL's flux, its species F_Σ·X of the upwind side. [M1-D7] m_K = 0 (side K's c is 0:
// its Π, c − ½·2(c − n), rounds to 0 beside a neighbour n under 2⁻²⁴ of c, its Σ still > 0): U*_K is empty and Π_K/m_K
// undefined, the flux its limit, Π_K alone (`wall`).
fn hll(l: Face, r: Face, dir: u32, near: bool) -> array<f32, 14> {
    let unl = select(l.p.v, l.p.u, dir == 0u);
    let unr = select(r.p.v, r.p.u, dir == 0u);
    let cl = sqrt(max(wave_speed_sq(l.p.sigma, l.p.pi), 0.0));
    let cr = sqrt(max(wave_speed_sq(r.p.sigma, r.p.pi), 0.0));
    let s_l = min(unl - cl, unr - cr);
    let s_r = max(unl + cl, unr + cr);
    let fl = flux(l.p, l.q.w, dir);
    let fr = flux(r.p, r.q.w, dir);
    if (s_l >= 0.0) {
        return fl;
    }
    if (s_r <= 0.0) {
        return fr;
    }
    if (near && unl > unr) {
        var g: array<f32, 14>;
        for (var k = 0u; k < 4u; k++) {
            g[k] = (s_r * fl[k] - s_l * fr[k] + s_l * s_r * (r.q[k] - l.q[k])) / (s_r - s_l);
        }
        var up = r.p;
        if (g[0] > 0.0) {
            up = l.p;
        }
        for (var i = 0u; i < N_SPECIES; i++) {
            g[4u + i] = g[0] * up.x[i];
        }
        return g;
    }
    let ml = l.p.sigma * (s_l - unl);
    let mr = r.p.sigma * (s_r - unr);
    let s_star = (r.p.pi - l.p.pi + ml * unl - mr * unr) / (ml - mr);
    var k = r;
    var fk = fr;
    var sk = s_r;
    var un = unr;
    var mk = mr;
    if (s_star >= 0.0) {
        k = l;
        fk = fl;
        sk = s_l;
        un = unl;
        mk = ml;
    }
    if (mk == 0.0) {
        return wall(k, dir);
    }
    let fac = mk / (sk - s_star);
    let ut = select(k.p.u, k.p.v, dir == 0u);
    var f: array<f32, 14>;
    f[0] = fk[0] + sk * (fac - k.q.x);
    if (dir == 0u) {
        f[1] = fk[1] + sk * (fac * s_star - k.q.y);
        f[2] = fk[2] + sk * (fac * ut - k.q.z);
    } else {
        f[1] = fk[1] + sk * (fac * ut - k.q.y);
        f[2] = fk[2] + sk * (fac * s_star - k.q.z);
    }
    f[3] = fk[3] + sk * (fac * (k.q.w / k.p.sigma + (s_star - un) * (s_star + k.p.pi / mk)) - k.q.w);
    for (var i = 0u; i < N_SPECIES; i++) {
        f[4u + i] = f[0] * k.p.x[i];
    }
    return f;
}

// The flux through a wall (§2.8, bounce): mass, energy and species exactly 0, the normal momentum the pressure alone.
fn wall(face: Face, dir: u32) -> array<f32, 14> {
    var f: array<f32, 14>;
    if (dir == 0u) {
        f[1] = face.p.pi;
    } else {
        f[2] = face.p.pi;
    }
    return f;
}

// A held cell's wall (§2.3.4 [M0-TG2]) is the face flux between the free cell's predicted face and its mirror — the normal
// velocity and momentum negated — with mass, energy and species set to exactly 0 (`held_flux`): `hydro_update` gives the
// face's one `hll` the mirror in the held side's place (DXC inlines every call, M0-D118). Against the mirror HLLC's s* is
// 0, so the normal-momentum flux is HLL's Π + Σu_n² + S·Σu_n [M0-D285].
fn mirrored(face: Face, dir: u32) -> Face {
    var m = face;
    if (dir == 0u) {
        m.p.u = -face.p.u;
        m.q.y = -face.q.y;
    } else {
        m.p.v = -face.p.v;
        m.q.z = -face.q.z;
    }
    return m;
}

// A face's flux `f` once the hold is read: as it is when neither side is held; nothing when both are, or when the held
// side faces the world's edge (`edge`); else the held wall's — `f` the HLL against the mirror, its momentum alone kept.
fn held_flux(f: array<f32, 14>, held_lo: bool, held_hi: bool, edge: bool) -> array<f32, 14> {
    if (!held_lo && !held_hi) {
        return f;
    }
    var w: array<f32, 14>;
    if (!(held_lo && held_hi) && !edge) {
        w[1] = f[1];
        w[2] = f[2];
    }
    return w;
}

// The flux through the boundary face on `side` (0: x = 0, 1: x = width − 1, 2: y = 0, 3: y = height − 1) of the edge
// cell (x, y), from its own predicted face there (§2.8). Bounce: the wall. Leave: the face flux between that face and the
// facing predicted face of the ghost beyond it, clamped to outflow — a face whose mass flux points into the world is a
// wall, so inflow is exactly 0 and nothing else enters with it.
fn boundary(x: i32, y: i32, side: u32, half: f32) -> array<f32, 14> {
    // The cell's face (j = 0) and the ghost's facing it (x− ↔ x+, y− ↔ y+: side ^ 1) from one predictor in a loop: DXC
    // inlines every call and unrolls a constant count, so the count is read from `edges` — five inlined predictors here
    // took Chrome's D3D12 backend ~10 s to compile, two ~1.7 s, this one ~0.9 s (M0-D118).
    let high = (side & 1u) == 1u;
    let step = select(-1, 1, high);
    let gx = select(x, x + step, side < 2u);
    let gy = select(y + step, y, side < 2u);
    var faces: array<Face, 2>;
    let count = select(1u, 2u, edges.leave != 0u);
    for (var j = 0u; j < count; j++) {
        faces[j] = cell_face(select(gx, x, j == 0u), select(gy, y, j == 0u), side ^ j, half);
    }
    let own = faces[0];
    if (edges.leave == 0u) {
        return wall(own, side / 2u);
    }
    var l = faces[1];
    var r = own;
    if (high) {
        l = own;
        r = faces[1];
    }
    return edge_flux(side, own, hll(l, r, side / 2u, false));
}

// `boundary`'s flux from `f`, the face flux between the face's lower cell and its upper one, the ghost on the outside —
// the same flux an inner face takes, so `hydro_update` runs one per face and clamps it here at the world's edge.
fn edge_flux(side: u32, own: Face, f: array<f32, 14>) -> array<f32, 14> {
    let dir = side / 2u;
    if (edges.leave == 0u) {
        return wall(own, dir);
    }
    let high = (side & 1u) == 1u;
    if ((high && f[0] < 0.0) || (!high && f[0] > 0.0)) {
        return wall(own, dir);
    }
    return f;
}

// Whether `hydro_update` leaves the cell at (x, y) as it is: it and its four neighbours all below Σ_vac.
fn left_empty(x: i32, y: i32) -> bool {
    return vacuum_at(x, y) && vacuum_at(x - 1, y) && vacuum_at(x + 1, y) && vacuum_at(x, y - 1) && vacuum_at(x, y + 1);
}

// Plane `k` (§2.2's order) of the next state at cell `cell`: set, and read.
fn put_next(k: u32, cell: u32, v: f32) {
    let n = dims.cells;
    if (k < NEXT_LO) {
        next_lo[k * n + cell] = v;
    } else {
        next_hi[(k - NEXT_LO) * n + cell] = v;
    }
}

fn get_next(k: u32, cell: u32) -> f32 {
    let n = dims.cells;
    if (k < NEXT_LO) {
        return next_lo[k * n + cell];
    }
    return next_hi[(k - NEXT_LO) * n + cell];
}

// Writes conserved `u` as cell `cell` of the next state: Σ, the momenta, E and the mass fractions ΣX_i/Σ.
fn write_next(cell: u32, u: array<f32, 14>) {
    for (var k = 0u; k < 4u; k++) {
        put_next(k, cell, u[k]);
    }
    for (var i = 0u; i < N_SPECIES; i++) {
        put_next(4u + i, cell, u[4u + i] / u[0]);
    }
}

// [M0-D184] The push cell `cell` took from the radiation force this step, written over its F (the header comment); only
// when the step runs P5 — else `rad_flux` is a placeholder.
fn put_push(cell: u32, p: vec2<f32>) {
    if (edges.radiation != 0u) {
        rad_flux[cell] = p.x;
        rad_flux[dims.cells + cell] = p.y;
    }
}

// Copies cell `cell` into the next state unchanged — a held cell with no momentum spared, its momentum planes 0.
fn keep(cell: u32) {
    let n = dims.cells;
    for (var k = 0u; k < 4u; k++) {
        put_next(k, cell, hydro[k * n + cell]);
    }
    if (held_at(i32(cell % dims.width), i32(cell / dims.width))) {
        put_next(1u, cell, 0.0);
        put_next(2u, cell, 0.0);
    }
    for (var i = 0u; i < PLANES_A; i++) {
        put_next(4u + i, cell, species_a[i * n + cell]);
    }
    for (var i = 0u; i < PLANES_B; i++) {
        put_next(4u + PLANES_A + i, cell, species_b[i * n + cell]);
    }
}

// `hydro_update`'s tile (M0-D30): its 8 × 8 cells, the ring of 32 around them whose predicted faces the tile's faces
// need (the ring's corners left out), and the ring beyond, which those predictors read — 12 × 12 primitives, slot
// (b + 2) · SPAN + a + 2 for the tile's own coordinates (a, b) in −2 … 9.
const TILE: u32 = 8u;
const SPAN: u32 = 12u;
const PRIM_SLOTS: u32 = 144u;
// One axis's faces: the + face of the cells at −1 … 6 along it (slot (a + 1) · 8 + b), then the − face of those at 1 … 8
// (slot 64 + (a − 1) · 8 + b), b the coordinate across.
const FACE_SLOTS: u32 = 128u;
// Workgroup memory, component-major: the primitives (144 slots × 14 words), then the same words reused for one axis's
// faces at a time (128 slots × 18 words: the primitives' 14, then Σ, Σu, Σv, E) — 9,216 B of §6.2.2's 16,384.
var<workgroup> tile: array<f32, 2304>;
// Whether any cell of the tile moves (`hydro_update`): the invocations' votes, then the one value all of them read.
var<workgroup> votes: atomic<u32>;
// The half-step centres (Σ, Σu, Σv) of the tile's cells (slot b · 8 + a), then of its ring's (64 + the ring invocation's
// index): gravity's energy source reads each cell's four neighbours'.
var<workgroup> mids: array<vec3<f32>, 96>;
var<workgroup> moving: u32;

fn put_prim(s: u32, p: Prim) {
    tile[s] = p.sigma;
    tile[PRIM_SLOTS + s] = p.u;
    tile[2u * PRIM_SLOTS + s] = p.v;
    tile[3u * PRIM_SLOTS + s] = p.pi;
    for (var i = 0u; i < N_SPECIES; i++) {
        tile[(4u + i) * PRIM_SLOTS + s] = p.x[i];
    }
}

fn get_prim(s: u32) -> Prim {
    var x: array<f32, 10>;
    for (var i = 0u; i < N_SPECIES; i++) {
        x[i] = tile[(4u + i) * PRIM_SLOTS + s];
    }
    return Prim(tile[s], tile[PRIM_SLOTS + s], tile[2u * PRIM_SLOTS + s], tile[3u * PRIM_SLOTS + s], x);
}

fn put_face(s: u32, f: Face) {
    tile[s] = f.p.sigma;
    tile[FACE_SLOTS + s] = f.p.u;
    tile[2u * FACE_SLOTS + s] = f.p.v;
    tile[3u * FACE_SLOTS + s] = f.p.pi;
    for (var i = 0u; i < N_SPECIES; i++) {
        tile[(4u + i) * FACE_SLOTS + s] = f.p.x[i];
    }
    for (var k = 0u; k < 4u; k++) {
        tile[(14u + k) * FACE_SLOTS + s] = f.q[k];
    }
}

fn get_face(s: u32) -> Face {
    var x: array<f32, 10>;
    for (var i = 0u; i < N_SPECIES; i++) {
        x[i] = tile[(4u + i) * FACE_SLOTS + s];
    }
    let p = Prim(tile[s], tile[FACE_SLOTS + s], tile[2u * FACE_SLOTS + s], tile[3u * FACE_SLOTS + s], x);
    let q = vec4<f32>(tile[14u * FACE_SLOTS + s], tile[15u * FACE_SLOTS + s], tile[16u * FACE_SLOTS + s],
        tile[17u * FACE_SLOTS + s]);
    return Face(p, q);
}

// The Hancock step of the tile's cell (a, b), from the tile's primitives; (x0, y0) is the tile's first cell.
fn tile_hancock(a: i32, b: i32, x0: i32, y0: i32, half: f32) -> Hancock {
    let s = u32((b + 2) * i32(SPAN) + a + 2);
    return hancock(get_prim(s), get_prim(s - 1u), get_prim(s + 1u), get_prim(s - SPAN), get_prim(s + SPAN), x0 + a, y0 + b,
        half);
}

// One workgroup per 8 × 8 tile of the box; every barrier is reached by all 64 invocations, those past the box's edge
// included — their cells' predictors are their neighbours' faces.
@compute @workgroup_size(8, 8)
fn hydro_update(@builtin(local_invocation_id) lid: vec3<u32>, @builtin(local_invocation_index) li: u32,
    @builtin(workgroup_id) wid: vec3<u32>) {
    let x0 = i32(abox.x0 + TILE * wid.x);
    let y0 = i32(abox.y0 + TILE * wid.y);
    let a = i32(lid.x);
    let b = i32(lid.y);
    let x = x0 + a;
    let y = y0 + b;
    let inside = TILE * wid.x + lid.x < abox.w && TILE * wid.y + lid.y < abox.h;
    let cell = u32(y) * dims.width + u32(x);
    let n = dims.cells;
    // A cell outside the box is not written; one left empty is copied; a tile none of whose cells moves stops here.
    let moves = inside && !left_empty(x, y);
    if (moves) {
        atomicOr(&votes, 1u);
    }
    workgroupBarrier();
    if (li == 0u) {
        moving = atomicLoad(&votes);
    }
    if (workgroupUniformLoad(&moving) == 0u) {
        if (inside) {
            keep(cell);
            put_push(cell, vec2<f32>(0.0, 0.0));
        }
        return;
    }

    // The primitives, each read once (`read_at`: ghosts beyond the world); the four 2 × 2 corners but their inner
    // cells are read by no predictor.
    for (var s = li; s < PRIM_SLOTS; s += TILE * TILE) {
        let sa = s % SPAN;
        let sb = s / SPAN;
        let corner = (sa < 2u || sa >= SPAN - 2u) && (sb < 2u || sb >= SPAN - 2u);
        let inner = (sa == 1u || sa == SPAN - 2u) && (sb == 1u || sb == SPAN - 2u);
        if (!corner || inner) {
            put_prim(s, read_at(x0 - 2 + i32(sa), y0 - 2 + i32(sb)));
        }
    }
    workgroupBarrier();

    let dt = dt_rec.x;
    let half = 0.5 * dt;
    // The ring's predictors, invocations 0 … 31, each keeping the one face the tile needs: column −1's x+ (0 … 7),
    // column 8's x− (8 … 15), row −1's y+ (16 … 23), row 8's y− (24 … 31). The face is chosen before it is evolved, so
    // the four groups run one `evolved`.
    var ring: Face;
    if (li < 32u) {
        let k = i32(li % TILE);
        let side = li / TILE;
        var ra = k;
        var rb = k;
        if (side == 0u) {
            ra = -1;
        } else if (side == 1u) {
            ra = i32(TILE);
        } else if (side == 2u) {
            rb = -1;
        } else {
            rb = i32(TILE);
        }
        let h = tile_hancock(ra, rb, x0, y0, half);
        ring = hancock_face(h, side ^ 1u, half);
        mids[64u + li] = h.mid;
    }
    let pred = predict(tile_hancock(a, b, x0, y0, half), half);
    let own = pred.faces;
    mids[lid.y * TILE + lid.x] = pred.mid;
    workgroupBarrier();

    let last_x = i32(dims.width) - 1;
    let last_y = i32(dims.height) - 1;
    // Face fluxes, each between the cell before it on its axis and the cell after: x−, x+, y−, y+ — the x faces through
    // the tile's memory, then the y faces.
    var fxl: array<f32, 14>;
    var fxr: array<f32, 14>;
    var fyl: array<f32, 14>;
    var fyr: array<f32, 14>;
    if (a < i32(TILE) - 1) {
        put_face(u32(a + 1) * TILE + lid.y, own[1]);
    }
    if (a > 0) {
        put_face(64u + u32(a - 1) * TILE + lid.y, own[0]);
    }
    if (li < TILE) {
        put_face(li, ring);
    } else if (li < 2u * TILE) {
        put_face(64u + (TILE - 1u) * TILE + li - TILE, ring);
    }
    workgroupBarrier();
    // The hold (the header comment): a held side's face is the free side's mirror, then `held_flux`.
    let here = held_at(x, y);
    let held_l = held_at(x - 1, y);
    let held_r = held_at(x + 1, y);
    // [M0-D287] A face between two free cells either of which is beside the held core.
    let beside_here = beside_held(x, y);
    let near_l = !here && !held_l && (beside_here || beside_held(x - 1, y));
    let near_r = !here && !held_r && (beside_here || beside_held(x + 1, y));
    if (moves) {
        var before = get_face(lid.x * TILE + lid.y);
        var after = get_face(64u + lid.x * TILE + lid.y);
        var mine = own;
        if (held_l && !here) {
            before = mirrored(mine[0], 0u);
        } else if (here && !held_l) {
            mine[0] = mirrored(before, 0u);
        }
        if (held_r && !here) {
            after = mirrored(mine[1], 0u);
        } else if (here && !held_r) {
            mine[1] = mirrored(after, 0u);
        }
        fxl = hll(before, mine[0], 0u, near_l);
        if (x == 0) {
            fxl = edge_flux(0u, own[0], fxl);
        }
        fxl = held_flux(fxl, held_l, here, x == 0);
        fxr = hll(mine[1], after, 0u, near_r);
        if (x == last_x) {
            fxr = edge_flux(1u, own[1], fxr);
        }
        fxr = held_flux(fxr, here, held_r, x == last_x);
    }
    workgroupBarrier();
    if (b < i32(TILE) - 1) {
        put_face(u32(b + 1) * TILE + lid.x, own[3]);
    }
    if (b > 0) {
        put_face(64u + u32(b - 1) * TILE + lid.x, own[2]);
    }
    if (li >= 2u * TILE && li < 3u * TILE) {
        put_face(li - 2u * TILE, ring);
    } else if (li >= 3u * TILE && li < 4u * TILE) {
        put_face(64u + (TILE - 1u) * TILE + li - 3u * TILE, ring);
    }
    workgroupBarrier();
    if (!moves) {
        if (inside) {
            keep(cell);
            put_push(cell, vec2<f32>(0.0, 0.0));
        }
        return;
    }
    var below = get_face(lid.y * TILE + lid.x);
    var above = get_face(64u + lid.y * TILE + lid.x);
    var mine = own;
    let held_u = held_at(x, y - 1);
    let held_d = held_at(x, y + 1);
    let near_u = !here && !held_u && (beside_here || beside_held(x, y - 1));
    let near_d = !here && !held_d && (beside_here || beside_held(x, y + 1));
    if (held_u && !here) {
        below = mirrored(mine[2], 1u);
    } else if (here && !held_u) {
        mine[2] = mirrored(below, 1u);
    }
    if (held_d && !here) {
        above = mirrored(mine[3], 1u);
    } else if (here && !held_d) {
        mine[3] = mirrored(above, 1u);
    }
    fyl = hll(below, mine[2], 1u, near_u);
    if (y == 0) {
        fyl = edge_flux(2u, own[2], fyl);
    }
    fyl = held_flux(fyl, held_u, here, y == 0);
    fyr = hll(mine[3], above, 1u, near_d);
    if (y == last_y) {
        fyr = edge_flux(3u, own[3], fyr);
    }
    fyr = held_flux(fyr, here, held_d, y == last_y);
    let empty_here = vacuum_at(x, y);

    // The stored vector where there is gas (bit for bit what the planes hold), the floor state's below Σ_vac.
    var u: array<f32, 14>;
    if (empty_here) {
        u = cons(read_cell(cell));
    } else {
        for (var k = 0u; k < 4u; k++) {
            u[k] = hydro[k * n + cell];
        }
        for (var i = 0u; i < PLANES_A; i++) {
            u[4u + i] = u[0] * species_a[i * n + cell];
        }
        for (var i = 0u; i < PLANES_B; i++) {
            u[4u + PLANES_A + i] = u[0] * species_b[i * n + cell];
        }
    }
    // A held cell: its Σ, E and species as they were (its faces carry none, and no work is done across them), the
    // momentum it is spared — its momentum flux differences and Δt·Σg_pull — in its momentum planes, for `hydro_commit`.
    if (here) {
        var spared = -dt * vec2<f32>((fxr[1] - fxl[1]) + (fyr[1] - fyl[1]), (fxr[2] - fxl[2]) + (fyr[2] - fyl[2]));
        if (edges.gravity != 0u) {
            spared += dt * mid_kick_at(x, y).z * pull_at(x, y);
        }
        keep(cell);
        put_next(1u, cell, spared.x);
        put_next(2u, cell, spared.y);
        put_push(cell, vec2<f32>(0.0, 0.0));
        return;
    }
    for (var k = 0u; k < COMPONENTS; k++) {
        u[k] -= dt * ((fxr[k] - fxl[k]) + (fyr[k] - fyl[k]));
    }
    // [M0-D192] The mid pass: the midpoint of the cell's mass update, ½(Σⁿ + Σⁿ⁺¹), into the next state's Σ plane for
    // `hydro_mid`; nothing else is taken (the update proper runs after P2's half-step chains).
    if (edges.mid != 0u) {
        put_next(0u, cell, 0.5 * (hydro[cell] + u[0]));
        return;
    }
    // Gravity's source at the half step (§1.4.2 [M0-D183]): Σ_src,mid·g_mid; no work across a face to a held
    // cell.
    if (edges.gravity != 0u) {
        let k = mid_kick_at(x, y);
        u[1] += dt * k.z * k.x;
        u[2] += dt * k.z * k.y;
        let p = phi_at(x, y);
        let m = pred.mid;
        let ml = mids[select(64u + lid.y, lid.y * TILE + lid.x - 1u, lid.x > 0u)];
        let mr = mids[select(72u + lid.y, lid.y * TILE + lid.x + 1u, lid.x + 1u < TILE)];
        let mu = mids[select(80u + lid.x, (lid.y - 1u) * TILE + lid.x, lid.y > 0u)];
        let md = mids[select(88u + lid.x, (lid.y + 1u) * TILE + lid.x, lid.y + 1u < TILE)];
        // A face to a held cell does no work: its φ difference taken as 0, so `face_work` returns exactly 0.
        let a0 = heat_at(x, y);
        let r = face_work(fxr[0], m.x, mr.x, m.y, mr.y, select(p - phi_at(x + 1, y), 0.0, held_r), dt, a0, heat_at(x + 1, y), near_r);
        let l = face_work(fxl[0], ml.x, m.x, ml.y, m.y, select(phi_at(x - 1, y) - p, 0.0, held_l), dt, heat_at(x - 1, y), a0, near_l);
        let dn = face_work(fyr[0], m.x, md.x, m.z, md.z, select(p - phi_at(x, y + 1), 0.0, held_d), dt, a0, heat_at(x, y + 1), near_d);
        let up = face_work(fyl[0], mu.x, m.x, mu.z, m.z, select(phi_at(x, y - 1) - p, 0.0, held_u), dt, heat_at(x, y - 1), a0, near_u);
        u[1] += r.x - l.x;
        u[2] += dn.x - up.x;
        u[3] += r.y + l.z + dn.y + up.z;
    }
    // The radiation force from the previous step's flux (§2.4.4): momentum only, E as it is; the push taken written over
    // the cell's F for `hydro_push_sum` (§2.4.4 [M0-D184]).
    var push = vec2<f32>(0.0, 0.0);
    if (edges.radiation != 0u && !empty_here) {
        let f = radiation_force(cell);
        let d = dt * f;
        let s = push_share(u, d);
        push = s * d;
        u[1] += push.x;
        u[2] += push.y;
    }
    put_push(cell, push);
    write_next(cell, u);
}

// P4's second dispatch when the step runs P2, after the mid pass (§1.4.2 [M0-D183], [M0-D192]): Σ_src at the half step
// over the box into `mid_out`'s plane MID_SRC — the mid pass's ½(Σⁿ + Σⁿ⁺¹) where it is at least Σ_vac, else 0 (a held
// cell's is its own Σ, the mid pass keeping it; a cell left empty is below Σ_vac) — the source P2's half-step chains solve
// and the mass `hydro_update`'s kick multiplies.
@compute @workgroup_size(8, 8)
fn hydro_mid(@builtin(global_invocation_id) id: vec3<u32>) {
    if (id.x >= abox.w || id.y >= abox.h) {
        return;
    }
    let cell = (abox.y0 + id.y) * dims.width + abox.x0 + id.x;
    let s = next_lo[cell];
    mid_out[MID_SRC * dims.cells + cell] = select(0.0, s, s >= eos.sigma_vac);
}

// One invocation per boundary-face slot: the face's `boundary` flux, as `hydro_update` applied it to its edge cell, added
// to the slot's escaped terms — the grid loses dt·f through a high face, −dt·f through a low one. Leaving, what crossed;
// [M0-D194] bouncing, the wall's flux — mass, energy and species exactly 0, so only the wall's pressure impulse, the
// box's recoil, is booked (§2.8, §2.9 [M0-D194]). A face whose cell `hydro_update` did not move (outside the box, left
// empty, or held) books nothing. Runs before `hydro_commit`, on the state as the step found it.
@compute @workgroup_size(64)
fn hydro_edges(@builtin(global_invocation_id) id: vec3<u32>) {
    let w = dims.width;
    let h = dims.height;
    let slots = 2u * (w + h);
    let slot = id.x;
    if (slot >= slots) {
        return;
    }
    // [M0-D195] The mass this face let out this step, for `hydro_push_sum`: 0 unless booked below.
    push_net[FACE_MASS + slot] = 0.0;
    // [M0-D212] And its momentum, the two words from `face_mom()`.
    push_net[face_mom() + 2u * slot] = 0.0;
    push_net[face_mom() + 2u * slot + 1u] = 0.0;
    var cx = 0u;
    var cy = 0u;
    var side = 0u;
    if (slot < h) {
        cy = slot;
    } else if (slot < 2u * h) {
        cx = w - 1u;
        cy = slot - h;
        side = 1u;
    } else if (slot < 2u * h + w) {
        cx = slot - 2u * h;
        side = 2u;
    } else {
        cx = slot - 2u * h - w;
        cy = h - 1u;
        side = 3u;
    }
    if (cx < abox.x0 || cx >= abox.x0 + abox.w || cy < abox.y0 || cy >= abox.y0 + abox.h) {
        return;
    }
    let x = i32(cx);
    let y = i32(cy);
    // A held edge cell's boundary face carries nothing (§2.3.4 [M0-TG2]).
    if (left_empty(x, y) || held_at(x, y)) {
        return;
    }
    let dt = dt_rec.x;
    let half = 0.5 * dt;
    let f = boundary(x, y, side, half);
    let s = select(-dt, dt, (side & 1u) == 1u);
    for (var k = 0u; k < COMPONENTS; k++) {
        escaped[k * slots + slot] += s * f[k];
    }
    push_net[FACE_MASS + slot] = s * f[0];
    push_net[face_mom() + 2u * slot] = s * f[1];
    push_net[face_mom() + 2u * slot + 1u] = s * f[2];
    // [M0-D182] The mass that crosses takes its potential energy with it: W = ½Σmφ rises by δm·|φ| when δm leaves the edge
    // cell, so the energy booked `escaped` is the gas's plus δm·φ_mid there — the same φ_mid the face work reads, a ghost's
    // its edge cell's (§2.8, §2.9 [M0-D182]). With P2 off there is no φ and nothing more to book.
    if (edges.gravity != 0u) {
        escaped[3u * slots + slot] += s * f[0] * phi_at(x, y);
    }
}

// [M0-D212] T's three words over a run of cells (`settle_fixed`'s units: 2⁻⁸, 2⁻²⁸, 2⁻⁴⁸) and the densest free cell,
// (Σ_src, its index), −1 for none.
struct NetSum {
    a: vec2<i32>,
    b: vec2<i32>,
    c: vec2<i32>,
    best: vec2<f32>,
}

// `s` with `c` carried into `b` and `b` into `a`, each kept in [0, 2²⁰).
fn net_carry(s: NetSum) -> NetSum {
    let cc = s.c >> vec2<u32>(20u);
    let b = s.b + cc;
    let cb = b >> vec2<u32>(20u);
    return NetSum(s.a + cb, b - (cb << vec2<u32>(20u)), s.c - (cc << vec2<u32>(20u)), s.best);
}

var<workgroup> net_part: array<NetSum, 64>;

// [M0-D212] After `hydro_update`, over the box's 8 × 8 tiles, when the step runs P2: each tile's share of T (the header
// comment of `hydro_push_sum`'s take-back) — a free cell's Σⁿ⁺¹u − Σⁿu as the next state holds it, a held cell's spared,
// each less the sinks' pull (the update's product on the whole field less the one on the gas's own) — exactly in three
// words, and the tile's densest free cell, into `net_tiles` (NET_WORDS a tile, row-major over the box's tiles);
// `hydro_push_sum` adds them and the faces. A fixed tree in each tile, a fixed order over the tiles: the same state, the
// same words. One workgroup per tile, as the update: summed in `hydro_push_sum`'s one workgroup alone this was 2.2 × the
// Massive's step at its collapse on 800 × 800 (tasks/M0-D212.md).
@compute @workgroup_size(8, 8)
fn hydro_net(@builtin(local_invocation_id) lid: vec3<u32>, @builtin(local_invocation_index) li: u32,
    @builtin(workgroup_id) wid: vec3<u32>) {
    var mine = NetSum(vec2<i32>(0), vec2<i32>(0), vec2<i32>(0), vec2<f32>(-1.0, -1.0));
    let inside = TILE * wid.x + lid.x < abox.w && TILE * wid.y + lid.y < abox.h;
    if (inside && edges.gravity != 0u) {
        let x = i32(abox.x0 + TILE * wid.x + lid.x);
        let y = i32(abox.y0 + TILE * wid.y + lid.y);
        let cell = u32(y) * dims.width + u32(x);
        let n = dims.cells;
        let dt = dt_rec.x;
        let free = !held_at(x, y);
        let s = mid_kick_at(x, y).z;
        // A free cell's momentum change; a held cell keeps its momentum and carries what it was spared.
        let after = vec2<f32>(next_lo[n + cell], next_lo[2u * n + cell]);
        let before = select(vec2<f32>(0.0, 0.0), vec2<f32>(hydro[n + cell], hydro[2u * n + cell]), free);
        // Each side in the words while its first stays well inside i32; past that, the f32 difference.
        let big = max(abs(after), abs(before)) >= vec2<f32>(4194304.0);
        let fa = settle_fixed(select(after, after - before, big));
        var fb = settle_fixed(select(before, vec2<f32>(0.0, 0.0), big));
        // The sinks' pull: a free cell's Δt·Σ_src·g_mid, a held cell's Δt·Σ_src·g_pull_mid, on the whole field less on
        // the gas's own (the same buffer, and nothing, when the step runs no P3).
        let plane = select(MID_PULL, MID_G, free);
        let g = vec2<f32>(grav[plane * n + cell], grav[(plane + 1u) * n + cell]);
        let gg = vec2<f32>(grav_gas[plane * n + cell], grav_gas[(plane + 1u) * n + cell]);
        if (any(g != gg)) {
            let ft = settle_fixed(dt * s * g);
            let fg = settle_fixed(dt * s * gg);
            fb = array<vec2<i32>, 3>(fb[0] + ft[0] - fg[0], fb[1] + ft[1] - fg[1], fb[2] + ft[2] - fg[2]);
        }
        mine = net_carry(NetSum(fa[0] - fb[0], fa[1] - fb[1], fa[2] - fb[2], mine.best));
        if (free && s > 0.0) {
            mine.best = vec2<f32>(s, f32(cell));
        }
    }
    net_part[li] = mine;
    workgroupBarrier();
    for (var half = 32u; half > 0u; half = half / 2u) {
        if (li < half) {
            let p = net_part[li];
            let q = net_part[li + half];
            net_part[li] = net_carry(NetSum(p.a + q.a, p.b + q.b, p.c + q.c, denser(p.best, q.best)));
        }
        workgroupBarrier();
    }
    if (li == 0u) {
        let t = (wid.y * ((abox.w + TILE - 1u) / TILE) + wid.x) * NET_WORDS;
        let r = net_part[0];
        net_tiles[t] = r.a.x;
        net_tiles[t + 1u] = r.a.y;
        net_tiles[t + 2u] = r.b.x;
        net_tiles[t + 3u] = r.b.y;
        net_tiles[t + 4u] = r.c.x;
        net_tiles[t + 5u] = r.c.y;
        net_tiles[t + 6u] = bitcast<i32>(r.best.x);
        net_tiles[t + 7u] = bitcast<i32>(r.best.y);
    }
}

// [M0-D184] A compensated sum: `hi` the running f32 sums of (push x, push y, |push|), `lo` what their roundings lost.
struct PushSum {
    hi: vec3<f32>,
    lo: vec3<f32>,
}

// `a` + `b` with the rounding error of the f32 sum (Knuth's TwoSum, branch-free), `lo` carried.
fn push_add(a: PushSum, b: vec3<f32>, lo: vec3<f32>) -> PushSum {
    let s = a.hi + b;
    let bb = s - a.hi;
    let e = (a.hi - (s - bb)) + (b - bb);
    return PushSum(s, a.lo + lo + e);
}

const PUSH_GROUP: u32 = 256u;
var<workgroup> push_part: array<PushSum, 256>;

// [M0-D194] The kick's net in fixed point, exact whatever the order: `a` in units of 2⁻⁸, `b` the rest in units of 2⁻²⁸,
// kept in [0, 2²⁰) by carrying into `a` — and the densest free cell, (Σ_src, its index), −1 for none.
struct KickSum {
    a: vec2<i32>,
    b: vec2<i32>,
    best: vec2<f32>,
}
var<workgroup> kick_part: array<KickSum, 256>;
// [M0-D199] (N_x, N_y, S) as `hydro_push_sum` writes them, for every invocation.
var<workgroup> push_ns: vec3<f32>;

// `s` with `b` carried into `a`: b's floor of 2²⁰ moved over (`>>` on i32 is arithmetic, so a negative `b` borrows).
fn kick_carry(s: KickSum) -> KickSum {
    let c = s.b >> vec2<u32>(20u);
    return KickSum(s.a + c, s.b - (c << vec2<u32>(20u)), s.best);
}

// `v` in the sum's two words: a = v·2⁸ rounded, then what is left, |r| ≤ 2⁻⁹ and exact in f32, at 2⁻²⁸.
fn kick_fixed(v: vec2<f32>) -> array<vec2<i32>, 2> {
    let a = round(v * 256.0);
    let r = v - a / 256.0;
    return array<vec2<i32>, 2>(vec2<i32>(a), vec2<i32>(round(r * 268435456.0)));
}

// [M0-D199] `v` in three words, `kick_fixed`'s two and a third at 2⁻⁴⁸ for what is left of the second (|r₂| ≤ 2⁻²⁹, exact
// in f32): the push's give-back is summed over cells whose momentum can sit far under 2⁻²⁸.
fn settle_fixed(v: vec2<f32>) -> array<vec2<i32>, 3> {
    let a = round(v * 256.0);
    let r = v - a / 256.0;
    let b = round(r * 268435456.0);
    let r2 = r - b / 268435456.0;
    return array<vec2<i32>, 3>(vec2<i32>(a), vec2<i32>(b), vec2<i32>(round(r2 * 281474976710656.0)));
}

// The denser of two (Σ_src, index) candidates, the lower index on a tie.
fn denser(p: vec2<f32>, q: vec2<f32>) -> vec2<f32> {
    return select(p, q, q.x > p.x || (q.x == p.x && q.y < p.y));
}

// [M0-D184] The radiation force's net push N and its gross S = Σ|s·d| over the box (the header comment), one workgroup:
// each invocation sums the box cells k ≡ its index (mod 256) in order, then a fixed tree joins the 256 — the same push,
// the same sums, bit for bit. Writes (N_x, N_y, S, 0) to `push_net`, zeros when the step runs no P5.
// [M0-D194] Then, when the step runs P2, [M0-D212] the update's whole net momentum T (gravity's net kick K until M0-D212) — the box
// tiles' partials (`hydro_net`) and the boundary faces' booked momentum, exactly in three words — and the densest free cell
// (the largest Σ_src, the lowest index on a tie, among the tiles'): (T_x − N_x, T_y − N_y, its index, [M0-D214] word 7 plus
// |that net|) into `push_net`'s words 4–7, the index −1 when there is none or the step runs no P2 — `hydro_commit` takes it back from that cell (the
// header comment).
// [M0-D199] Between the two, when the step runs P5 and S > 0, what f32 keeps of each free cell's give-back, t = |s·d|·N/S
// off the momentum m `hydro_update` left in the next state — fl(m − t) − m, summed exactly to 2⁻⁴⁸ —, and the rest,
// −N − Σ kept, taken out of K's words, so the densest free cell gives it back with K (a step that runs P5 without P2 finds
// that cell by its Σⁿ⁺¹ instead of Σ_src, and K is 0) — the header comment.
@compute @workgroup_size(256)
fn hydro_push_sum(@builtin(local_invocation_index) li: u32) {
    var acc = PushSum(vec3<f32>(0.0), vec3<f32>(0.0));
    if (edges.radiation != 0u) {
        let cells = abox.w * abox.h;
        for (var k = li; k < cells; k += PUSH_GROUP) {
            let cell = (abox.y0 + k / abox.w) * dims.width + abox.x0 + k % abox.w;
            let p = vec2<f32>(rad_flux[cell], rad_flux[dims.cells + cell]);
            acc = push_add(acc, vec3<f32>(p, length(p)), vec3<f32>(0.0));
        }
    }
    push_part[li] = acc;
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            let other = push_part[li + half];
            push_part[li] = push_add(push_part[li], other.hi, other.lo);
        }
        workgroupBarrier();
    }
    if (li == 0u) {
        let total = push_part[0].hi + push_part[0].lo;
        push_net[0] = total.x;
        push_net[1] = total.y;
        push_net[2] = total.z;
        push_net[3] = 0.0;
        push_ns = total;
    }
    workgroupBarrier();

    // [M0-D199] What f32 keeps of the push's give-back, cell by cell as `hydro_commit` subtracts it (a held cell gives
    // none): fl(m − |s·d|·N/S) − m, each side in fixed point to 2⁻⁴⁸ (`settle_fixed`) — an f32 form of what it drops,
    // (fl(m − t) − m) + t, is folded to 0 by the driver (M0-D199) — summed exactly; the third word reduced on its own.
    let ns = push_ns;
    let settle = edges.radiation != 0u && ns.z > 0.0;
    var kept_ab = KickSum(vec2<i32>(0), vec2<i32>(0), vec2<f32>(-1.0, -1.0));
    var kept_c = vec2<i32>(0);
    if (settle) {
        let cells = abox.w * abox.h;
        for (var k = li; k < cells; k += PUSH_GROUP) {
            let x = i32(abox.x0 + k % abox.w);
            let y = i32(abox.y0 + k / abox.w);
            let cell = u32(y) * dims.width + u32(x);
            if (!held_at(x, y)) {
                let p = vec2<f32>(rad_flux[cell], rad_flux[dims.cells + cell]);
                let m = vec2<f32>(next_lo[dims.cells + cell], next_lo[2u * dims.cells + cell]);
                let fa = settle_fixed(m - length(p) * vec2<f32>(ns.x, ns.y) / ns.z);
                let fm = settle_fixed(m);
                let c = kept_c + fa[2] - fm[2];
                let carry = c >> vec2<u32>(20u);
                kept_c = c - (carry << vec2<u32>(20u));
                kept_ab = kick_carry(KickSum(kept_ab.a + fa[0] - fm[0], kept_ab.b + fa[1] - fm[1] + carry, kept_ab.best));
            }
        }
    }
    kick_part[li] = kept_ab;
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            let p = kick_part[li];
            let q = kick_part[li + half];
            kick_part[li] = kick_carry(KickSum(p.a + q.a, p.b + q.b, p.best));
        }
        workgroupBarrier();
    }
    let ab = kick_part[0];
    workgroupBarrier();
    kick_part[li] = KickSum(kept_c, vec2<i32>(0), vec2<f32>(-1.0, -1.0));
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            kick_part[li].a += kick_part[li + half].a;
        }
        workgroupBarrier();
    }
    var rest = vec2<f32>(0.0, 0.0);
    if (settle) {
        let kept = vec2<f32>(ab.a) / 256.0 + vec2<f32>(ab.b) / 268435456.0 + vec2<f32>(kick_part[0].a) / 281474976710656.0;
        rest = -vec2<f32>(ns.x, ns.y) - kept;
    }
    workgroupBarrier();

    // [M0-D194] The densest free cell, and [M0-D212] the update's whole net momentum T: what the update moved the
    // momentum invariant by (§2.9) — `hydro_net`'s tiles (the free cells' Σⁿ⁺¹u − Σⁿu, the held cells' spared, less the
    // sinks' pull) and the boundary faces' momentum (`hydro_edges`' f32 products, as booked `escaped`), exactly in three
    // words. In exact arithmetic T is gravity's net kick on the gas K [M0-D194] plus the push N, the faces cancelling; in
    // f32 it also holds what each cell's sum rounded away (the header comment).
    var kick = KickSum(vec2<i32>(0), vec2<i32>(0), vec2<f32>(-1.0, -1.0));
    var kick_c = vec2<i32>(0);
    if (edges.gravity == 0u && settle) {
        let cells = abox.w * abox.h;
        for (var k = li; k < cells; k += PUSH_GROUP) {
            let x = i32(abox.x0 + k % abox.w);
            let y = i32(abox.y0 + k / abox.w);
            let cell = u32(y) * dims.width + u32(x);
            if (!held_at(x, y)) {
                kick.best = denser(kick.best, vec2<f32>(next_lo[cell], f32(cell)));
            }
        }
    }
    if (edges.gravity != 0u) {
        // The box tiles' partials (`hydro_net`), then the faces.
        let tiles = ((abox.w + TILE - 1u) / TILE) * ((abox.h + TILE - 1u) / TILE);
        for (var k = li; k < tiles; k += PUSH_GROUP) {
            let w = k * NET_WORDS;
            let c = kick_c + vec2<i32>(net_tiles[w + 4u], net_tiles[w + 5u]);
            let carry = c >> vec2<u32>(20u);
            kick_c = c - (carry << vec2<u32>(20u));
            let best = vec2<f32>(bitcast<f32>(net_tiles[w + 6u]), bitcast<f32>(net_tiles[w + 7u]));
            kick = kick_carry(KickSum(kick.a + vec2<i32>(net_tiles[w], net_tiles[w + 1u]),
                kick.b + vec2<i32>(net_tiles[w + 2u], net_tiles[w + 3u]) + carry, denser(kick.best, best)));
        }
        let faces = 2u * (dims.width + dims.height);
        for (var k = li; k < faces; k += PUSH_GROUP) {
            let fo = settle_fixed(vec2<f32>(push_net[face_mom() + 2u * k], push_net[face_mom() + 2u * k + 1u]));
            let c = kick_c + fo[2];
            let carry = c >> vec2<u32>(20u);
            kick_c = c - (carry << vec2<u32>(20u));
            kick = kick_carry(KickSum(kick.a + fo[0], kick.b + fo[1] + carry, kick.best));
        }
    }
    kick_part[li] = kick;
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            let p = kick_part[li];
            let q = kick_part[li + half];
            kick_part[li] = kick_carry(KickSum(p.a + q.a, p.b + q.b, denser(p.best, q.best)));
        }
        workgroupBarrier();
    }
    let t_ab = kick_part[0];
    workgroupBarrier();
    kick_part[li] = KickSum(kick_c, vec2<i32>(0), vec2<f32>(-1.0, -1.0));
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            kick_part[li].a += kick_part[li + half].a;
        }
        workgroupBarrier();
    }
    if (li == 0u) {
        // [M0-D212] The densest free cell gives T back less the push the shares give (N), [M0-D199] with what f32 drops
        // of those: T + Σ kept, the commit's whole take-back then T. Without P2, as before: the push's rest alone.
        var net = -rest;
        if (edges.gravity != 0u) {
            let t = vec2<f32>(t_ab.a) / 256.0 + vec2<f32>(t_ab.b) / 268435456.0 + vec2<f32>(kick_part[0].a) / 281474976710656.0;
            net = t - vec2<f32>(ns.x, ns.y) - rest;
        }
        push_net[4] = net.x;
        push_net[5] = net.y;
        push_net[6] = t_ab.best.y;
        // [M0-D214] Word 7: the take-back's |net| summed over the steps since the buffer was made (summary.json's
        // `ledger.taken_back`) — what the momentum invariant, held by the take-back, cannot show.
        push_net[7] = push_net[7] + length(net);
    }
    workgroupBarrier();

    // [M0-D195] The mass update's rounding (the header comment): Σⁿ⁺¹ − Σⁿ over the box's free cells and the mass the
    // boundary faces let out, exactly in three words, and the densest free cell by Σⁿ⁺¹ (a held cell keeps its Σ).
    var mass_ab = KickSum(vec2<i32>(0), vec2<i32>(0), vec2<f32>(-1.0, -1.0));
    var mass_c = vec2<i32>(0);
    var free_mass = 0.0;
    let box_cells = abox.w * abox.h;
    for (var k = li; k < box_cells; k += PUSH_GROUP) {
        let x = i32(abox.x0 + k % abox.w);
        let y = i32(abox.y0 + k / abox.w);
        let cell = u32(y) * dims.width + u32(x);
        if (!held_at(x, y)) {
            let after = next_lo[cell];
            let before = hydro[cell];
            // Each side in the words while its first stays well inside i32 (Σ < 2²²); past that, the f32 difference —
            // exact there, the two within a factor 2 under the CFL step, every bit of it at or above 2⁻¹.
            let dense = max(after, before) >= 4194304.0;
            let fa = settle_fixed(vec2<f32>(select(after, after - before, dense), 0.0));
            let fm = settle_fixed(vec2<f32>(select(before, 0.0, dense), 0.0));
            let c = mass_c + fa[2] - fm[2];
            let carry = c >> vec2<u32>(20u);
            mass_c = c - (carry << vec2<u32>(20u));
            mass_ab = kick_carry(KickSum(mass_ab.a + fa[0] - fm[0], mass_ab.b + fa[1] - fm[1] + carry, mass_ab.best));
            free_mass += after;
        }
    }
    let face_slots = 2u * (dims.width + dims.height);
    for (var k = li; k < face_slots; k += PUSH_GROUP) {
        let fo = settle_fixed(vec2<f32>(push_net[FACE_MASS + k], 0.0));
        let c = mass_c + fo[2];
        let carry = c >> vec2<u32>(20u);
        mass_c = c - (carry << vec2<u32>(20u));
        mass_ab = kick_carry(KickSum(mass_ab.a + fo[0], mass_ab.b + fo[1] + carry, mass_ab.best));
    }
    kick_part[li] = KickSum(mass_ab.a, mass_ab.b, vec2<f32>(free_mass, 0.0));
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            let p = kick_part[li];
            let q = kick_part[li + half];
            kick_part[li] = kick_carry(KickSum(p.a + q.a, p.b + q.b, p.best + q.best));
        }
        workgroupBarrier();
    }
    let lost = kick_part[0];
    workgroupBarrier();
    kick_part[li] = KickSum(mass_c, vec2<i32>(0), vec2<f32>(-1.0, -1.0));
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            kick_part[li].a += kick_part[li + half].a;
        }
        workgroupBarrier();
    }
    if (li == 0u) {
        // G = the carry less what the cells gained and the faces let out: three words, the third's sum carried into
        // the second, each converted alone.
        let fc = settle_fixed(vec2<f32>(push_net[MASS_CARRY], 0.0));
        let c3 = fc[2] - kick_part[0].a;
        let carry3 = c3 >> vec2<u32>(20u);
        let t = kick_carry(KickSum(fc[0] - lost.a, fc[1] - lost.b + carry3, lost.best));
        let g = f32(t.a.x) / 256.0 + f32(t.b.x) / 268435456.0 + f32(c3.x - (carry3.x << 20u)) / 281474976710656.0;
        push_net[MASS_G] = g;
        push_net[MASS_TOTAL] = lost.best.x;
        push_net[11] = 0.0;
    }
}

@compute @workgroup_size(8, 8)
fn hydro_commit(@builtin(global_invocation_id) id: vec3<u32>) {
    if (id.x >= abox.w || id.y >= abox.h) {
        return;
    }
    let cell = (abox.y0 + id.y) * dims.width + abox.x0 + id.x;
    let n = dims.cells;
    // A held cell is left as it is; the momentum `hydro_update` carried in its next state is what it was spared.
    let x = i32(abox.x0 + id.x);
    let y = i32(abox.y0 + id.y);
    if (held_at(x, y)) {
        held_book[cell] += get_next(1u, cell);
        held_book[n + cell] += get_next(2u, cell);
        return;
    }
    // [M0-D172] The sticky wall (the header comment): a free gas cell's momentum into a held face-neighbour stops, E as it
    // is, booked into `held` — its own slots, which no other invocation writes; a cell left under Σ_vac is P8's to reset.
    var mom = vec2<f32>(get_next(1u, cell), get_next(2u, cell));
    // [M0-D184] The net push taken back from each pushed cell in proportion to its push, E as it is (the header comment).
    if (edges.radiation != 0u && push_net[2] > 0.0) {
        let p = vec2<f32>(rad_flux[cell], rad_flux[n + cell]);
        mom -= length(p) * vec2<f32>(push_net[0], push_net[1]) / push_net[2];
    }
    // [M0-D194] Gravity's net kick taken back from the densest free cell, E as it is, [M0-D199] with what f32 dropped of
    // the push's give-back (the header comment).
    if (push_net[6] >= 0.0 && cell == u32(push_net[6])) {
        mom -= vec2<f32>(push_net[4], push_net[5]);
    }
    var stopped = vec2<f32>(0.0, 0.0);
    let gas = get_next(0u, cell) >= eos.sigma_vac;
    if (gas && ((held_at(x - 1, y) && mom.x < 0.0) || (held_at(x + 1, y) && mom.x > 0.0))) {
        stopped.x = mom.x;
        mom.x = 0.0;
    }
    if (gas && ((held_at(x, y - 1) && mom.y < 0.0) || (held_at(x, y + 1) && mom.y > 0.0))) {
        stopped.y = mom.y;
        mom.y = 0.0;
    }
    if (stopped.x != 0.0 || stopped.y != 0.0) {
        held_book[cell] += stopped.x;
        held_book[n + cell] += stopped.y;
    }
    // [M0-D195] The mass update's rounding given back to every free cell in proportion to its Σ (the header comment):
    // what f32 does not keep of the shares, `hydro_settle` carries to the next step.
    var sigma = get_next(0u, cell);
    let total = push_net[MASS_TOTAL];
    let g = push_net[MASS_G];
    if (total > 0.0 && abs(g) < 0.5 * total) {
        sigma += g * (sigma / total);
    }
    out_hydro[cell] = sigma;
    out_hydro[n + cell] = mom.x;
    out_hydro[2u * n + cell] = mom.y;
    out_hydro[3u * n + cell] = get_next(3u, cell);
    for (var i = 0u; i < PLANES_A; i++) {
        out_a[i * n + cell] = get_next(4u + i, cell);
    }
    for (var i = 0u; i < PLANES_B; i++) {
        out_b[i * n + cell] = get_next(4u + PLANES_A + i, cell);
    }
}

// [M0-D195] After `hydro_commit`, one workgroup: what f32 kept of the give-back's shares, Σ over the box's free cells of
// the committed Σ less the next state's, exactly in the words (an f32 form of it is folded by the driver, M0-D199), and
// the carry G − kept into `push_net`'s MASS_CARRY for the next step's `hydro_push_sum` (the header comment).
@compute @workgroup_size(256)
fn hydro_settle(@builtin(local_invocation_index) li: u32) {
    var kept_ab = KickSum(vec2<i32>(0), vec2<i32>(0), vec2<f32>(0.0, 0.0));
    var kept_c = vec2<i32>(0);
    let cells = abox.w * abox.h;
    for (var k = li; k < cells; k += PUSH_GROUP) {
        let x = i32(abox.x0 + k % abox.w);
        let y = i32(abox.y0 + k / abox.w);
        let cell = u32(y) * dims.width + u32(x);
        if (!held_at(x, y)) {
            let after = out_hydro[cell];
            let before = next_lo[cell];
            let dense = max(after, before) >= 4194304.0;
            let fa = settle_fixed(vec2<f32>(select(after, after - before, dense), 0.0));
            let fm = settle_fixed(vec2<f32>(select(before, 0.0, dense), 0.0));
            let c = kept_c + fa[2] - fm[2];
            let carry = c >> vec2<u32>(20u);
            kept_c = c - (carry << vec2<u32>(20u));
            kept_ab = kick_carry(KickSum(kept_ab.a + fa[0] - fm[0], kept_ab.b + fa[1] - fm[1] + carry, kept_ab.best));
        }
    }
    kick_part[li] = kept_ab;
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            let p = kick_part[li];
            let q = kick_part[li + half];
            kick_part[li] = kick_carry(KickSum(p.a + q.a, p.b + q.b, p.best));
        }
        workgroupBarrier();
    }
    let kept = kick_part[0];
    workgroupBarrier();
    kick_part[li] = KickSum(kept_c, vec2<i32>(0), vec2<f32>(0.0, 0.0));
    workgroupBarrier();
    for (var half = PUSH_GROUP / 2u; half > 0u; half = half / 2u) {
        if (li < half) {
            kick_part[li].a += kick_part[li + half].a;
        }
        workgroupBarrier();
    }
    if (li == 0u) {
        let fg = settle_fixed(vec2<f32>(push_net[MASS_G], 0.0));
        let c3 = fg[2] - kick_part[0].a;
        let carry3 = c3 >> vec2<u32>(20u);
        let r = kick_carry(KickSum(fg[0] - kept.a, fg[1] - kept.b + carry3, kept.best));
        push_net[MASS_CARRY] = f32(r.a.x) / 256.0 + f32(r.b.x) / 268435456.0 + f32(c3.x - (carry3.x << 20u)) / 281474976710656.0;
    }
}
