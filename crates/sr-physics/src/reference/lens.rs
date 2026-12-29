//! The path of light past a black hole, for the side view (m1_contrat.md §1.11): the table of paths, the reading
//! between its entries, where a point of the picture meets the gas's sheet, and the shift of the light met there. The
//! twin of `lens.wgsl` (R13); G-LENS's lines on the paths are graded here, against formulas from outside.
//!
//! Schwarzschild, in units of M_d (GM/c², the drawn hole's length): u = M_d / r, ψ the angle swept from the eye's
//! direction, b the ray's distance from the hole in the picture: u″ + u = 3u², u(0) = 0, u′(0) = M_d / b. A ray with
//! u ≥ ½ is inside the hole; one with u ≤ 0 has left for good.
//!
//! Lengths on the picture and the sheet are in cells from the hole, x to the right and y up on the screen.

use std::f64::consts::PI;

/// The eye, this far from straight above, over the world's bottom edge (§1.11).
pub const EYE: f64 = 75.0 * PI / 180.0;
/// The values of b / M_d the table holds, [`b_of`]'s.
pub const RADII: usize = 1536;
/// The values of ψ the table holds, 0 to [`PSI_MAX`], evenly spaced.
pub const ANGLES: usize = 512;
pub const PSI_MAX: f64 = 3.0 * PI;
/// The first and last b / M_d of the table.
pub const B_MIN: f64 = 0.05;
pub const B_MAX: f64 = 60.0;
/// How tightly the entries crowd round b = 3√3 M_d, where the paths change fastest.
const B_SPREAD: f64 = 0.05;
/// The entry of a ray that has left.
pub const LEFT: f32 = -1.0;
/// The entry of a ray that is inside the hole.
pub const FELL: f32 = 1.0;
/// The most often a ray meets the sheet.
pub const MEETINGS: usize = 3;

/// 3√3: a ray under this b / M_d falls in.
fn b_critical() -> f64 {
    3.0 * 3.0_f64.sqrt()
}

/// The ends of the table in the variable its rows are evenly spaced in.
fn s_range() -> (f64, f64) {
    let s = |b: f64| ((b - b_critical()) / B_SPREAD).asinh();
    (s(B_MIN), s(B_MAX))
}

/// b / M_d of row `i` (tasks/M1-R2_probe/build_tables.py).
pub fn b_of(i: usize) -> f64 {
    let (s0, s1) = s_range();
    b_critical() + B_SPREAD * (s0 + (s1 - s0) * i as f64 / (RADII - 1) as f64).sinh()
}

/// One path, as the table holds it.
pub struct Path {
    /// u at each of the [`ANGLES`] values of ψ; [`LEFT`] or [`FELL`] from there on once the ray has ended.
    pub u: Vec<f32>,
    /// The ψ at which the ray left, if it did within [`PSI_MAX`].
    pub left_at: Option<f64>,
}

/// The path of the ray at `b` = b / M_d, by one RK4 step an entry.
pub fn path(b: f64) -> Path {
    let h = PSI_MAX / (ANGLES - 1) as f64;
    let acc = |u: f64| 3.0 * u * u - u;
    let (mut u, mut w) = (0.0_f64, 1.0 / b);
    let mut out = Path { u: Vec::with_capacity(ANGLES), left_at: None };
    out.u.push(0.0);
    for j in 1..ANGLES {
        let (k1u, k1w) = (w, acc(u));
        let (k2u, k2w) = (w + h / 2.0 * k1w, acc(u + h / 2.0 * k1u));
        let (k3u, k3w) = (w + h / 2.0 * k2w, acc(u + h / 2.0 * k2u));
        let (k4u, k4w) = (w + h * k3w, acc(u + h * k3u));
        let next = u + h / 6.0 * (k1u + 2.0 * k2u + 2.0 * k3u + k4u);
        w += h / 6.0 * (k1w + 2.0 * k2w + 2.0 * k3w + k4w);
        let end = if next < 0.0 {
            out.left_at = Some((j - 1) as f64 * h + h * u / (u - next));
            Some(LEFT)
        } else if next >= 0.5 {
            Some(FELL)
        } else {
            None
        };
        if let Some(end) = end {
            out.u.resize(ANGLES, end);
            break;
        }
        u = next;
        out.u.push(u as f32);
    }
    out
}

/// The table: one for every mass, made once.
pub struct Table {
    /// [`RADII`] rows of [`ANGLES`] entries, row `i` being [`path`] of [`b_of`]`(i)`.
    pub u: Vec<f32>,
}

impl Table {
    pub fn new() -> Table {
        Table { u: (0..RADII).flat_map(|i| path(b_of(i)).u).collect() }
    }

    /// u at b / M_d = `b` and `psi`: bilinear between the four entries round it, the nearest of them where one has left
    /// or is inside. Past [`B_MAX`] the weak field's own formula. u ≤ 0: the ray has left; u ≥ ½: it is inside.
    pub fn read(&self, b: f64, psi: f64) -> f64 {
        if b > B_MAX {
            let c = 1.0 - psi.cos();
            return psi.sin() / b + c * c / (b * b);
        }
        let (s0, s1) = s_range();
        let s = ((b.max(B_MIN) - b_critical()) / B_SPREAD).asinh();
        let i = ((s - s0) / (s1 - s0)).clamp(0.0, 1.0) * (RADII - 1) as f64;
        let j = (psi / PSI_MAX).clamp(0.0, 1.0) * (ANGLES - 1) as f64;
        let (i0, j0) = ((i as usize).min(RADII - 2), (j as usize).min(ANGLES - 2));
        let (fi, fj) = (i - i0 as f64, j - j0 as f64);
        let at = |i: usize, j: usize| f64::from(self.u[i * ANGLES + j]);
        let four = [at(i0, j0), at(i0, j0 + 1), at(i0 + 1, j0), at(i0 + 1, j0 + 1)];
        if four.iter().any(|&u| !(0.0..0.5).contains(&u)) {
            return at(i0 + fi.round() as usize, j0 + fj.round() as usize);
        }
        let low = four[0] + (four[1] - four[0]) * fj;
        let high = four[2] + (four[3] - four[2]) * fj;
        low + (high - low) * fi
    }
}

impl Default for Table {
    fn default() -> Table {
        Table::new()
    }
}

/// One meeting of a ray with the sheet's plane.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Meeting {
    /// The angle swept from the eye's direction.
    pub psi: f64,
    /// The distance from the hole, in cells.
    pub r: f64,
    /// Where on the sheet, in cells from the hole.
    pub at: [f64; 2],
}

/// What a point of the picture sees.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Ray {
    /// The meetings in the order the ray reaches them, `None` from where it has ended. Whether there is gas to show at
    /// one (on the world, Σ_vac or more) is the drawing's to say.
    pub met: [Option<Meeting>; MEETINGS],
    /// The ray read as inside the hole before its last meeting: with nothing shown, the point is black.
    pub fell: bool,
}

/// The ray of the picture's point (`x`, `y`), the eye `theta` from straight above (under 90°), past a hole whose M_d is
/// `m_d` cells; 0 for no hole.
pub fn meetings(table: &Table, x: f64, y: f64, theta: f64, m_d: f64) -> Ray {
    let b = x.hypot(y).max(1e-4);
    let (st, ct) = theta.sin_cos();
    let first = ct.atan2(-y * st / b);
    let mut ray = Ray { met: [None; MEETINGS], fell: false };
    for k in 0..MEETINGS {
        let psi = first + k as f64 * PI;
        if psi > PSI_MAX {
            break;
        }
        let (sin, cos) = psi.sin_cos();
        let r = if m_d > 0.0 {
            let u = table.read(b / m_d, psi);
            if u >= 0.5 {
                ray.fell = true;
                break;
            }
            if u <= 0.0 {
                break;
            }
            m_d / u
        } else if sin > 0.0 {
            b / sin
        } else {
            break;
        };
        // r (cos ψ o + sin ψ n), o = (0, −sin θ, cos θ), n = (x, y cos θ, y sin θ) / b; its height over the sheet is 0.
        let at = [r * sin * x / b, r * (sin * y * ct / b - cos * st)];
        ray.met[k] = Some(Meeting { psi, r, at });
    }
    ray
}

/// g, the frequency seen over the frequency sent, for gas at `r` cells met by the ray of the picture's point whose
/// across coordinate is `x`. `turn` is the gas's speed round the hole over the circular speed about it, anticlockwise
/// on the screen positive.
pub fn shift(x: f64, r: f64, theta: f64, m_d: f64, turn: f64) -> f64 {
    if m_d <= 0.0 {
        return 1.0;
    }
    let beta = (turn.clamp(-1.2, 1.2) * (m_d / (r - 2.0 * m_d).max(1e-3 * m_d)).sqrt()).clamp(-0.99, 0.99);
    let s = (1.0 - 2.0 * m_d / r).max(0.0).sqrt();
    let b_z = -x * theta.sin();
    s * (1.0 - beta * beta).sqrt() / (1.0 - beta * b_z * s / r)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Whether the reading of the ray at `b` ever says it is inside, and whether it ever says it has left.
    fn fate(table: &Table, b: f64) -> (bool, bool) {
        let all = (1..=20_000).map(|j| table.read(b, PSI_MAX * j as f64 / 20_000.0));
        all.fold((false, false), |(fell, left), u| (fell || u >= 0.5, left || u <= 0.0))
    }

    #[test]
    fn a_ray_falls_in_under_three_root_three_and_not_over_it() {
        let table = Table::new();
        let edge = 3.0 * 3.0_f64.sqrt();
        assert_eq!(fate(&table, edge - 0.01), (true, false), "under 3√3 M_d");
        assert_eq!(fate(&table, edge + 0.01), (false, true), "over 3√3 M_d");
    }

    #[test]
    fn at_100_m_d_it_bends_by_the_weak_fields_two_terms() {
        let b = 100.0;
        let bend = path(b).left_at.expect("a ray at 100 M_d leaves") - PI;
        let weak = 4.0 / b + 15.0 * PI / (4.0 * b * b);
        assert!((bend / weak - 1.0).abs() < 5e-3, "bend {bend} rad, the formula {weak}");
    }

    #[test]
    fn a_ring_seen_from_above_shows_at_its_radius_plus_m_d() {
        let table = Table::new();
        let m_d = 1.5;
        for radius in [6.0, 10.0, 20.0] {
            // The point of the picture whose first meeting is at `radius` M_d: further out, further met.
            let (mut near, mut far) = (5.5 * m_d, 30.0 * m_d);
            for _ in 0..50 {
                let y = 0.5 * (near + far);
                let met = meetings(&table, 0.0, y, 0.0, m_d).met[0].expect("seen from above, the sheet is met");
                if met.r < radius * m_d {
                    near = y;
                } else {
                    far = y;
                }
            }
            let shows = near / m_d;
            assert!((shows - (radius + 1.0)).abs() < 0.1, "the ring at {radius} M_d shows at {shows} M_d");
        }
    }

    #[test]
    fn with_no_hole_the_ray_is_straight() {
        let table = Table::new();
        for (x, y) in [(3.0, 4.0), (-7.0, 2.0), (5.0, -9.0), (0.0, 1.0)] {
            let ray = meetings(&table, x, y, EYE, 0.0);
            let met = ray.met[0].expect("a straight ray meets the sheet once");
            assert!(ray.met[1].is_none() && !ray.fell, "and only once: {ray:?}");
            assert!((met.r - f64::hypot(x, y) / met.psi.sin()).abs() < 1e-9, "r = b / sin ψ: {met:?}");
            // A straight line from the eye's side meets the plane at the point's own x, its y stretched by the tilt.
            let straight = [x, y / EYE.cos()];
            assert!((met.at[0] - straight[0]).abs() < 1e-9 && (met.at[1] - straight[1]).abs() < 1e-9, "{met:?} vs {straight:?}");
        }
    }

    #[test]
    fn gas_on_a_circular_orbit_shifts_by_root_one_minus_three_m_over_r() {
        let table = Table::new();
        let m_d = 1.5;
        for y in [10.0, 16.0, 30.0] {
            let met = meetings(&table, 0.0, y, 0.0, m_d).met[0].expect("seen from above, the sheet is met");
            let g = shift(0.0, met.r, 0.0, m_d, 1.0);
            let formula = (1.0 - 3.0 * m_d / met.r).sqrt();
            assert!((g - formula).abs() < 1e-12, "at r = {}: g {g}, the formula {formula}", met.r);
        }
        // Seen from the side, gas turning anticlockwise comes toward the eye on the left and leaves it on the right.
        let (left, right) = (shift(-12.0, 15.0, EYE, m_d, 1.0), shift(12.0, 15.0, EYE, m_d, 1.0));
        assert!(left > right, "left {left}, right {right}");
    }

    #[test]
    fn a_path_read_between_its_entries_comes_as_close_as_the_first_integral_allows() {
        // (du/dψ)² = M_d²/b² − u² + 2u³, so a ray that leaves turns back where u² − 2u³ = (M_d/b)². No b here is a row's.
        let table = Table::new();
        for b in [6.0, 8.0, 15.0, 40.0, 100.0] {
            let (mut low, mut high) = (0.0_f64, 1.0 / 3.0);
            for _ in 0..60 {
                let u = 0.5 * (low + high);
                if u * u - 2.0 * u * u * u < 1.0 / (b * b) {
                    low = u;
                } else {
                    high = u;
                }
            }
            let closest = (0..=20_000).map(|j| table.read(b, PI * 2.0 * j as f64 / 20_000.0)).fold(0.0, f64::max);
            assert!((closest / low - 1.0).abs() < 1e-3, "b = {b} M_d: u reaches {closest}, the integral says {low}");
        }
    }
}
