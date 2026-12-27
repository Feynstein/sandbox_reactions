// M1-D30: the engine's own physics_hash of the three files named. sweep.py copies this to crates/sr-physics/examples/ of the scratch copy.
fn main() {
    let t: Vec<String> = std::env::args().skip(1).map(|p| std::fs::read_to_string(p).unwrap()).collect();
    println!("{}", sr_physics::calibration::physics_hash_of(&t[0], &t[1], &t[2]).unwrap());
}
