#!/usr/bin/env python3
"""M1-D30: run `sun_burn` in a scratch copy at a list of a_h_burn values, each with its own physics_hash (the engine's, by hash.rs).
  sweep.py <scratch copy> <a_h_burn>...   refuses a tree that holds .git; puts the copy's two assets back at the end"""
import pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SHIPPED = '"a_h_burn": 5e-4,'

def sh(tree, line):
    return subprocess.run(["bash", "-c", line], cwd=tree, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

def physics_hash(tree):
    r = sh(tree, "source tests/cargo.sh && cargo run -q --release --locked -p sr-physics --example d30_hash -- "
                 "$PWD/assets/elements.json $PWD/assets/reactions.json $PWD/assets/physics.json")
    h = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    assert r.returncode == 0 and re.fullmatch(r"[0-9a-f]{64}", h), r.stdout
    return h

def main(args):
    tree = pathlib.Path(args[0]).resolve()
    assert not (tree / ".git").exists(), "a scratch copy only"
    example = tree / "crates/sr-physics/examples/d30_hash.rs"
    example.parent.mkdir(exist_ok=True)
    shutil.copy(HERE / "hash.rs", example)
    phys, cal = tree / "assets/physics.json", tree / "assets/calibration.json"
    p0, c0 = phys.read_text(), cal.read_text()
    assert p0.count(SHIPPED) == 1
    shipped = physics_hash(tree)
    assert f'"physics_hash": "{shipped}"' in c0, f"{shipped} is not the calibration's"
    try:
        for a in args[1:]:
            phys.write_text(p0.replace(SHIPPED, f'"a_h_burn": {a},'))
            h = physics_hash(tree)
            cal.write_text(c0.replace(shipped, h))
            r = sh(tree, "bash tests/gpu.sh sunburn physics")
            print(f"==== a_h_burn {a} · physics_hash {h} · exit {r.returncode}")
            for line in r.stdout.splitlines():
                if re.search(r"SR-(SUNBURN|ERROR|WARN|HEADLESS)|panicked|^X_H|^T_max|^L_nuc|^the bound|^a sink|test result|^error", line):
                    print(line)
            sys.stdout.flush()
    finally:
        phys.write_text(p0)
        cal.write_text(c0)

main(sys.argv[1:])
