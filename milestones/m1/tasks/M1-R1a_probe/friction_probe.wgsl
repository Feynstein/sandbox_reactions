// M1-R1a PROBE (scratch copy only): explicit viscous friction for the thin sheet, finite-volume, after P4.
// tau_xx = S nu (du/dx - dv/dy), tau_xy = S nu (du/dy + dv/dx) (2D, no bulk viscosity); momentum gets the face
// fluxes, E the work tau.u, so the dissipated kinetic energy stays in the cell as heat. nu: constant (mode 0) or
// alpha c^2 / Omega_K about the first sink (mode 1); capped at 0.2/dt (explicit limit).
struct Dims { width: u32, height: u32, cells: u32, _pad: u32 }
struct ActiveBox { x0: u32, y0: u32, w: u32, h: u32, fft_w: u32, fft_h: u32, from_step: u32, fits: u32 }
struct Visc { mode: u32, k: f32, sx: f32, sy: f32, m: f32, r_acc: f32, _a: f32, _b: f32 }
@group(0) @binding(0) var<uniform> dims: Dims;
@group(0) @binding(1) var<storage, read_write> hydro: array<f32>;
@group(0) @binding(2) var<storage, read> species_a: array<f32>;
@group(0) @binding(3) var<storage, read> species_b: array<f32>;
@group(0) @binding(4) var<storage, read_write> delta: array<f32>;
@group(0) @binding(7) var<uniform> abox: ActiveBox;
@group(0) @binding(8) var<uniform> dt_rec: vec4<f32>;
@group(0) @binding(9) var<uniform> visc: Visc;
@group(0) @binding(15) var held: texture_2d<u32>;

struct C { s: f32, u: f32, v: f32, nu: f32, ok: bool }

fn nu_of(x: i32, y: i32, c: u32, s: f32, u: f32, v: f32) -> f32 {
    if (visc.mode == 0u) { return visc.k; }
    var xs: array<f32, 10>;
    for (var i = 0u; i < 5u; i++) { xs[i] = species_a[i * dims.cells + c]; xs[5u + i] = species_b[i * dims.cells + c]; }
    let comp = composition(xs);
    let e = hydro[3u * dims.cells + c];
    let eth = max(eps_th_raw(s, vec2<f32>(u * s, v * s), e, comp.y_e, xs[9]), eps_th_floor(comp.inv_mu));
    let c2 = wave_speed_sq(s, pressure(s, eth, comp.y_e, xs[9]));
    if (visc.m <= 0.0) { return 0.0; }
    let dx = f32(x) + 0.5 - visc.sx;
    let dy = f32(y) + 0.5 - visc.sy;
    let r2 = dx * dx + dy * dy + visc.r_acc * visc.r_acc;
    let omega = sqrt(visc.m / (r2 * sqrt(r2)));
    return visc.k * c2 / omega;
}

fn cell_at(x: i32, y: i32) -> C {
    var r: C;
    r.ok = false;
    if (x < 0 || y < 0 || x >= i32(dims.width) || y >= i32(dims.height)) { return r; }
    let c = u32(y) * dims.width + u32(x);
    let s = hydro[c];
    if (s < eos.sigma_vac || (textureLoad(held, vec2<i32>(x, y), 0).x & 1u) != 0u) { return r; }
    r.s = s;
    r.u = hydro[dims.cells + c] / s;
    r.v = hydro[2u * dims.cells + c] / s;
    r.nu = min(nu_of(x, y, c, s, r.u, r.v), 0.2 / dt_rec.x);
    r.ok = true;
    return r;
}

// cross derivative: the mean of the two face cells' central differences along the other axis; 0 beside vacuum
fn cross_d(ax: i32, ay: i32, bx: i32, by: i32, ox: i32, oy: i32) -> vec2<f32> {
    let p = cell_at(ax + ox, ay + oy); let q = cell_at(bx + ox, by + oy);
    let m = cell_at(ax - ox, ay - oy); let n = cell_at(bx - ox, by - oy);
    if (!(p.ok && q.ok && m.ok && n.ok)) { return vec2<f32>(0.0); }
    return 0.25 * vec2<f32>(p.u + q.u - m.u - n.u, p.v + q.v - m.v - n.v);
}

// the face between (x, y) and (x + 1, y): (tau_xx, tau_xy, work) crossing into the left cell
fn face_x(x: i32, y: i32) -> vec3<f32> {
    let l = cell_at(x, y); let r = cell_at(x + 1, y);
    if (!(l.ok && r.ok)) { return vec3<f32>(0.0); }
    let k = 2.0 * l.s * r.s / (l.s + r.s) * 0.5 * (l.nu + r.nu);
    let d = cross_d(x, y, x + 1, y, 0, 1);
    let txx = k * ((r.u - l.u) - d.y);
    let txy = k * (d.x + (r.v - l.v));
    return vec3<f32>(txx, txy, 0.5 * (txx * (l.u + r.u) + txy * (l.v + r.v)));
}

// the face between (x, y) and (x, y + 1): (tau_xy, tau_yy, work) crossing into the upper cell
fn face_y(x: i32, y: i32) -> vec3<f32> {
    let l = cell_at(x, y); let r = cell_at(x, y + 1);
    if (!(l.ok && r.ok)) { return vec3<f32>(0.0); }
    let k = 2.0 * l.s * r.s / (l.s + r.s) * 0.5 * (l.nu + r.nu);
    let d = cross_d(x, y, x, y + 1, 1, 0);
    let tyy = k * ((r.v - l.v) - d.x);
    let txy = k * (d.y + (r.u - l.u));
    return vec3<f32>(txy, tyy, 0.5 * (txy * (l.u + r.u) + tyy * (l.v + r.v)));
}

@compute @workgroup_size(8, 8)
fn visc_flux(@builtin(global_invocation_id) id: vec3<u32>) {
    if (id.x >= abox.w || id.y >= abox.h) { return; }
    let x = i32(abox.x0 + id.x); let y = i32(abox.y0 + id.y);
    let c = u32(y) * dims.width + u32(x);
    var d = vec3<f32>(0.0);
    if (cell_at(x, y).ok) { d = dt_rec.x * (face_x(x, y) - face_x(x - 1, y) + face_y(x, y) - face_y(x, y - 1)); }
    delta[c] = d.x; delta[dims.cells + c] = d.y; delta[2u * dims.cells + c] = d.z;
}

@compute @workgroup_size(8, 8)
fn visc_commit(@builtin(global_invocation_id) id: vec3<u32>) {
    if (id.x >= abox.w || id.y >= abox.h) { return; }
    let c = u32(i32(abox.y0 + id.y)) * dims.width + abox.x0 + id.x;
    let n = dims.cells;
    hydro[n + c] += delta[c];
    hydro[2u * n + c] += delta[n + c];
    hydro[3u * n + c] += delta[2u * n + c];
}
