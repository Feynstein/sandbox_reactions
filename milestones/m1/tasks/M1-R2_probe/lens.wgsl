// M1-R2 prototype (scratch only): the sheet seen past a Schwarzschild hole. One ray a sample, at most three crossings of
// the sheet's plane, the path read from a table built once (u = M/r over b/M and the angle swept).
struct P {
    m: f32, theta: f32, cpp: f32, cx: f32,
    cy: f32, hx: f32, hy: f32, exposure: f32,
    out_w: u32, out_h: u32, ww: u32, wh: u32,
    ss: u32, kappa: f32, s_glow: f32, pad: u32,
}
@group(0) @binding(0) var<uniform> p: P;
@group(0) @binding(1) var<storage, read> cells: array<vec4<f32>>;   // T_K, sigma, x_H, signed fraction of circular speed
@group(0) @binding(2) var<storage, read> table: array<f32>;
@group(0) @binding(3) var<storage, read> bb: array<vec4<f32>>;
@group(0) @binding(4) var<storage, read> dim: array<f32>;
@group(0) @binding(5) var<storage, read_write> image: array<u32>;

const PI: f32 = 3.14159265359;
const BC: f32 = 5.19615242271;
const DELTA: f32 = 0.05;
const BMIN: f32 = 0.05;
const BMAX: f32 = 60.0;
const NB: u32 = 1536u;
const NPSI: u32 = 512u;

fn s2l(c: vec3<f32>) -> vec3<f32> { return select(pow((c + 0.055) / 1.055, vec3<f32>(2.4)), c / 12.92, c <= vec3<f32>(0.04045)); }
fn l2s(c: vec3<f32>) -> vec3<f32> {
    let k = clamp(c, vec3<f32>(0.0), vec3<f32>(1.0));
    return select(1.055 * pow(k, vec3<f32>(1.0 / 2.4)) - 0.055, 12.92 * k, k <= vec3<f32>(0.0031308));
}

// u = M / r at (b / M, psi); < 0 escaped, >= 0.5 inside r = 2M.
fn path(b: f32, psi: f32) -> f32 {
    if (b > BMAX) {
        let c = 1.0 - cos(psi);
        return sin(psi) / b + c * c / (b * b);
    }
    let s0 = asinh((BMIN - BC) / DELTA);
    let s1 = asinh((BMAX - BC) / DELTA);
    let i = clamp((asinh((max(b, BMIN) - BC) / DELTA) - s0) / (s1 - s0), 0.0, 1.0) * f32(NB - 1u);
    let j = clamp(psi / (3.0 * PI), 0.0, 1.0) * f32(NPSI - 1u);
    let i0 = min(u32(i), NB - 2u);
    let j0 = min(u32(j), NPSI - 2u);
    let fi = i - f32(i0);
    let fj = j - f32(j0);
    let a = table[i0 * NPSI + j0];
    let bb1 = table[i0 * NPSI + j0 + 1u];
    let c = table[(i0 + 1u) * NPSI + j0];
    let d = table[(i0 + 1u) * NPSI + j0 + 1u];
    let lo = min(min(a, bb1), min(c, d));
    let hi = max(max(a, bb1), max(c, d));
    if (lo < 0.0 || hi >= 0.5) {
        return table[(i0 + u32(fi + 0.5)) * NPSI + j0 + u32(fj + 0.5)];
    }
    return mix(mix(a, bb1, fj), mix(c, d, fj), fi);
}

fn blackbody(t: f32) -> vec3<f32> {
    let u = clamp(log(t / 1000.0) / 3.688879454, 0.0, 1.0) * 511.0;
    let i = min(u32(u), 510u);
    return mix(bb[i].xyz, bb[i + 1u].xyz, u - f32(i));
}
fn dimming(t: f32) -> f32 {
    let u = clamp((log2(t) * 0.30102999566 - 3.4771213) / 7.5228787, 0.0, 1.0) * 1023.0;
    let i = min(u32(u), 1022u);
    return mix(dim[i], dim[i + 1u], u - f32(i));
}

fn trace(q: vec2<f32>) -> vec3<f32> {
    let sky = s2l(vec3<f32>(0.019608, 0.027451, 0.050980));
    let b = max(length(q), 1e-4);
    let st = sin(p.theta);
    let ct = cos(p.theta);
    let o = vec3<f32>(0.0, -st, ct);
    let n = vec3<f32>(q.x / b, q.y / b * ct, q.y / b * st);
    let psi1 = atan2(ct, -n.z);
    let bz = -q.x * st;
    var col = vec3<f32>(0.0);
    var through = 1.0;
    var met = false;
    for (var k = 0u; k < 3u; k++) {
        let psi = psi1 + f32(k) * PI;
        if (psi > 3.0 * PI) { break; }
        var r: f32;
        if (p.m > 0.0) {
            let u = path(b / p.m, psi);
            if (u >= 0.5) { if (!met) { return col; } break; }
            if (u <= 0.0) { break; }
            r = p.m / u;
        } else {
            let sn = sin(psi);
            if (sn <= 0.0) { break; }
            r = b / sn;
        }
        let pos = r * (cos(psi) * o + sin(psi) * n);
        let cx = i32(floor(p.hx + pos.x));
        let cy = i32(floor(p.hy - pos.y));
        if (cx < 0 || cy < 0 || cx >= i32(p.ww) || cy >= i32(p.wh)) { continue; }
        let c = cells[u32(cy) * p.ww + u32(cx)];
        if (c.y < 1e-6) { continue; }
        var g = 1.0;
        if (p.m > 0.0) {
            let beta = clamp(c.w * sqrt(p.m / max(r - 2.0 * p.m, 1e-3)), -0.99, 0.99);
            let s = sqrt(max(1.0 - 2.0 * p.m / r, 0.0));
            g = s * sqrt(1.0 - beta * beta) / (1.0 - beta * bz * s / r);
        }
        let t = max(g * c.x, 10.0);
        let bright = (1.0 - exp(-pow(t / min(p.s_glow, 3000.0), 4.0))) * dimming(t);
        let eps = 1.0 - exp(-p.kappa * (1.0 + c.z) * c.y);
        let haze = vec3<f32>(0.164706, 0.207843, 0.313725) * clamp((log2(c.y) * 0.30102999566 + 8.0) / 8.0, 0.0, 1.0) * 0.6;
        let gain = p.exposure * g * g * g * g;   // bolometric intensity goes as g^4; the exposure is drawing
        let lit = bright * eps;
        if (!met) {
            // the nearest matter wears the game's own Glow colour, mixed as render.wgsl mixes it
            col = s2l(blackbody(t) * lit + haze * (1.0 - lit)) * mix(1.0, gain, lit);
            met = true;
        } else {
            col += through * s2l(blackbody(t)) * lit * gain;
        }
        through *= 1.0 - eps;
        if (through < 0.004) { break; }
    }
    if (!met) { return sky; }
    return col;
}

@compute @workgroup_size(8, 8)
fn main(@builtin(global_invocation_id) id: vec3<u32>) {
    if (id.x >= p.out_w || id.y >= p.out_h) { return; }
    var acc = vec3<f32>(0.0);
    for (var a = 0u; a < p.ss; a++) {
        for (var bq = 0u; bq < p.ss; bq++) {
            let px = f32(id.x) + (f32(a) + 0.5) / f32(p.ss);
            let py = f32(id.y) + (f32(bq) + 0.5) / f32(p.ss);
            let q = vec2<f32>((px - 0.5 * f32(p.out_w)) * p.cpp + p.cx, -(py - 0.5 * f32(p.out_h)) * p.cpp + p.cy);
            acc += trace(q);
        }
    }
    let rgb = l2s(acc / f32(p.ss * p.ss));
    image[id.y * p.out_w + id.x] = pack4x8unorm(vec4<f32>(rgb, 1.0));
}
