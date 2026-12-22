# M1-R1a — detail (2026-12-22, linux-pc, model=claude-sonnet-5-6 level=high)

Report: reports/spin_disk.md. Defect filed: M1-D7. Raw lines: logs/M1-R1a.log. Probe sources: tasks/M1-R1a_probe/.

## The scratch copy
`/tmp/claude-1000/s/927219320334/scratchpad/scratch_M1-R1a` (`tools/pb/scratch_copy.sh`), built in release to
`…/scratchpad/target`. A reboot clears it. Its two engine changes are tasks/M1-R1a_probe/scratch_engine.diff plus
friction_probe.wgsl (to go in crates/sr-engine/shaders/):
- the HLLC guard (M1-D7's fix, one term);
- the friction pass, at the end of P4, only when `SR_VISC=const:<ν>` or `alpha:<α>` is set; `SR_SINK=x,y,m` names the hole.
With `SR_VISC` unset, 100 steps from s_8700 are bit for bit the shipped binary's (md5 a223e2d431eb6af2cc5fc0c9376778e2, RTX 5090).

## Scripts
- make.py — the spun state (`spin <in> <out> <R> <f>`) and the lone ring (`ring <in> <out> <world> <r0> <r1> <Σ> <c>`).
- read_run.py `<run> <R>` — one line a dump for the gas within R of the hole. ring_read.py — a ring's spread.
- rings.sh, timing.sh — the ring runs and R25's timing. Both name the scratch folder above.

## A disk for M1-R2's pictures
[ALREADY RUN — PASS (DONE steps=8000, 211 s) on linux-pc, RTX 5090, the scratch build; on the shipped build only once M1-D7 is in]
`young_f10`: make.py `spin build/d276/giant2/dumps/s_8700.bin <out> 64 1.0`, then 8000 steps with `--dump-every 1000`. The disk is
at its densest from about step 14,000 to 16,700.
