// The side view of a black hole (m1_contrat.md §1.11; M1-T19a): `lens_rays` writes the picture, four samples a pixel;
// `lens_bleed` adds its bleed to it (M1-T19b). The twin of the light's paths is sr_physics::reference::lens (the table, its reading, the meetings,
// the shift). Compiled with eos.wgsl and render.wgsl in front (lens.rs): the cell's reading, its temperature in kelvins
// and Glow's colours, emissivity and dimming are theirs, and so is the bg.space colour.

struct LensHole {
    // The hole's place in cells from the world's corner, y down as the cells run, and its velocity.
    at: vec2<f32>,
    velocity: vec2<f32>,
    // sin and cos of the eye's angle from straight above.
    eye: vec2<f32>,
    // Its mass (sb), M_d and its accretion radius (cells), and the cells a pixel of the picture spans.
    mass: f32,
    m_d: f32,
    r_acc: f32,
    cells_per_pixel: f32,
    pad: vec2<f32>,
}

// u = M_d / r over 1,536 values of b / M_d (rows) and 512 of ψ (lens.rs `Table`).
@group(0) @binding(12) var<storage, read> lens_table: array<f32>;
@group(0) @binding(13) var<uniform> hole: LensHole;
@group(0) @binding(14) var picture: texture_storage_2d<rgba8unorm, write>;

const LENS_RADII: u32 = 1536u;
const LENS_ANGLES: u32 = 512u;
const LENS_B_MIN: f32 = 0.05;
const LENS_B_MAX: f32 = 60.0;
const LENS_B_SPREAD: f32 = 0.05;
const LENS_B_CRITICAL: f32 = 5.19615242271; // 3√3
const LENS_PI: f32 = 3.14159265359;
const LENS_PSI_MAX: f32 = 9.42477796077; // 3π

// asinh without the builtin's cancellation on a large negative x.
fn lens_asinh(x: f32) -> f32 {
    return sign(x) * log(abs(x) + sqrt(x * x + 1.0));
}

// u at b / M_d and ψ: bilinear between the four entries round it, the nearest of them where one has left or is inside.
// Past the table the weak field's own formula. u ≤ 0: the ray has left; u ≥ ½: it is inside.
fn lens_u(b: f32, psi: f32) -> f32 {
    if (b > LENS_B_MAX) {
        let c = 1.0 - cos(psi);
        return sin(psi) / b + c * c / (b * b);
    }
    let s0 = lens_asinh((LENS_B_MIN - LENS_B_CRITICAL) / LENS_B_SPREAD);
    let s1 = lens_asinh((LENS_B_MAX - LENS_B_CRITICAL) / LENS_B_SPREAD);
    let s = lens_asinh((max(b, LENS_B_MIN) - LENS_B_CRITICAL) / LENS_B_SPREAD);
    let i = clamp((s - s0) / (s1 - s0), 0.0, 1.0) * f32(LENS_RADII - 1u);
    let j = clamp(psi / LENS_PSI_MAX, 0.0, 1.0) * f32(LENS_ANGLES - 1u);
    let i0 = min(u32(i), LENS_RADII - 2u);
    let j0 = min(u32(j), LENS_ANGLES - 2u);
    let fi = i - f32(i0);
    let fj = j - f32(j0);
    let a = lens_table[i0 * LENS_ANGLES + j0];
    let b1 = lens_table[i0 * LENS_ANGLES + j0 + 1u];
    let c = lens_table[(i0 + 1u) * LENS_ANGLES + j0];
    let d = lens_table[(i0 + 1u) * LENS_ANGLES + j0 + 1u];
    if (min(min(a, b1), min(c, d)) < 0.0 || max(max(a, b1), max(c, d)) >= 0.5) {
        return lens_table[(i0 + u32(fi + 0.5)) * LENS_ANGLES + j0 + u32(fj + 0.5)];
    }
    return mix(mix(a, b1, fj), mix(c, d, fj), fi);
}

// f: the gas's speed round the hole, anticlockwise on the screen positive, over the circular speed about the hole alone
// at the cell's centre, √(m r² / (r² + r_acc²)^{3/2}) (G = 1), kept within ±1.2.
fn lens_turn(c: Cell, cell: vec2<i32>) -> f32 {
    let d = vec2<f32>(cell) + vec2<f32>(0.5) - hole.at; // y down
    let r = max(length(d), 0.5);
    let v = c.mom / c.sigma - hole.velocity;
    let speed = (d.y * v.x - d.x * v.y) / r;
    let circular = sqrt(hole.mass * r * r / pow(r * r + hole.r_acc * hole.r_acc, 1.5));
    return clamp(speed / circular, -1.2, 1.2);
}

// g, the frequency seen over the frequency sent (lens.rs `shift`): x the picture's across coordinate, r the meeting's.
fn lens_shift(x: f32, r: f32, turn: f32) -> f32 {
    let beta = clamp(turn * sqrt(hole.m_d / max(r - 2.0 * hole.m_d, 1e-3 * hole.m_d)), -0.99, 0.99);
    let s = sqrt(max(1.0 - 2.0 * hole.m_d / r, 0.0));
    let b_z = -x * hole.eye.x;
    return s * sqrt(1.0 - beta * beta) / (1.0 - beta * b_z * s / r);
}

// Glow's brightness b times the emissivity ε, the l of §1.11 (render.wgsl `glow_colour`'s weight).
fn lens_light(c: Cell, t_k: f32) -> f32 {
    return (1.0 - exp(-pow(t_k / display.glow.x, 4.0))) * dimming(t_k) * emissivity(c);
}

// What the picture's point q sees, in linear RGB: q in cells from the hole, x right and y up on the screen. The ray
// meets the gas's sheet at most three times; a meeting off the world or with gas under Σ_vac shows nothing.
fn lens_trace(q: vec2<f32>) -> vec3<f32> {
    let b = max(length(q), 1e-4);
    let st = hole.eye.x;
    let ct = hole.eye.y;
    let first = atan2(ct, -q.y * st / b);
    var colour = vec3<f32>(0.0);
    var through = 1.0;
    var met = false;
    for (var k = 0u; k < 3u; k++) {
        let psi = first + f32(k) * LENS_PI;
        if (psi > LENS_PSI_MAX) {
            break;
        }
        let u = lens_u(b / hole.m_d, psi);
        if (u >= 0.5) {
            if (!met) {
                return vec3<f32>(0.0); // into the hole with nothing met: black
            }
            break;
        }
        if (u <= 0.0) {
            break;
        }
        let r = hole.m_d / u;
        let on_sheet = r * vec2<f32>(sin(psi) * q.x / b, sin(psi) * q.y * ct / b - cos(psi) * st);
        let cell = vec2<i32>(floor(vec2<f32>(hole.at.x + on_sheet.x, hole.at.y - on_sheet.y)));
        if (cell.x < 0 || cell.y < 0 || cell.x >= i32(dims.width) || cell.y >= i32(dims.height)) {
            continue;
        }
        // The current state alone: the state before (slow motion's) is not drawn.
        let c = load(u32(cell.y) * dims.width + u32(cell.x), false);
        if (c.sigma < eos.sigma_vac) {
            continue;
        }
        let g = lens_shift(q.x, r, lens_turn(c, cell));
        let t = max(g * to_kelvin(cell_temperature(c)), 10.0);
        let light = lens_light(c, t);
        let beamed = 0.75 * g * g * g * g;
        if (!met) {
            colour = srgb_to_linear(glow_colour(c, t)) * (1.0 + light * (beamed - 1.0));
            met = true;
        } else {
            colour += through * srgb_to_linear(blackbody(t)) * light * beamed;
        }
        through *= 1.0 - emissivity(c);
    }
    if (!met) {
        return srgb_to_linear(BG_SPACE);
    }
    return colour;
}

// The picture without its bleed: the hole in its middle, the average of 2 × 2 samples in linear RGB.
@compute @workgroup_size(8, 8)
fn lens_rays(@builtin(global_invocation_id) id: vec3<u32>) {
    let size = textureDimensions(picture);
    if (id.x >= size.x || id.y >= size.y) {
        return;
    }
    var sum = vec3<f32>(0.0);
    for (var i = 0u; i < 2u; i++) {
        for (var j = 0u; j < 2u; j++) {
            let at = vec2<f32>(id.xy) + (vec2<f32>(f32(i), f32(j)) + vec2<f32>(0.5)) / 2.0;
            let q = (at - 0.5 * vec2<f32>(size)) * hole.cells_per_pixel;
            sum += lens_trace(vec2<f32>(q.x, -q.y));
        }
    }
    textureStore(picture, vec2<i32>(id.xy), vec4<f32>(linear_to_srgb(sum / 4.0), 1.0));
}

// The bleed (M1-T19b): glow.wgsl's composite, over the picture instead of the cells. `plain` is the picture without its
// bleed; `halo` the bright pass, blurred, of the same frame drawn at one texel a cell, at half that size (glow.wgsl's
// first three passes).
struct LensBleed {
    // The small picture's size, and how many of its texels a pixel of the picture spans.
    size: vec2<f32>,
    step: f32,
    pad: f32,
}

@group(0) @binding(15) var plain: texture_2d<f32>;
@group(0) @binding(16) var halo: texture_2d<f32>;
@group(0) @binding(17) var<uniform> bleed: LensBleed;

const LENS_BLEED: f32 = 0.6; // glow.wgsl INTENSITY

fn lens_halo_texel(q: vec2<i32>) -> vec3<f32> {
    let size = vec2<i32>(textureDimensions(halo));
    return textureLoad(halo, clamp(q, vec2<i32>(0), size - vec2<i32>(1)), 0).rgb;
}

@compute @workgroup_size(8, 8)
fn lens_bleed(@builtin(global_invocation_id) id: vec3<u32>) {
    let size = textureDimensions(picture);
    if (id.x >= size.x || id.y >= size.y) {
        return;
    }
    let p = vec2<i32>(id.xy);
    // The pixel's centre in the small picture, both with the hole in their middle; then in the halo's texels, texel i
    // centred on the small picture's point 2i + 1, bilinear.
    let s = (vec2<f32>(p) + vec2<f32>(0.5) - 0.5 * vec2<f32>(size)) * bleed.step + 0.5 * bleed.size;
    let f = s * 0.5 - vec2<f32>(0.5);
    let f0 = floor(f);
    let t = f - f0;
    let i0 = vec2<i32>(f0);
    let top = mix(lens_halo_texel(i0), lens_halo_texel(i0 + vec2<i32>(1, 0)), t.x);
    let bottom = mix(lens_halo_texel(i0 + vec2<i32>(0, 1)), lens_halo_texel(i0 + vec2<i32>(1, 1)), t.x);
    let rgb = textureLoad(plain, p, 0).rgb + LENS_BLEED * mix(top, bottom, t.y);
    textureStore(picture, p, vec4<f32>(clamp(rgb, vec3<f32>(0.0), vec3<f32>(1.0)), 1.0));
}
