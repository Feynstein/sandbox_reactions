# M1-TJ1 — detail (2026-12-22, linux-pc, model=claude-opus-5-6 level=xhigh)

Report: reports/stop_or_go.md. Raw lines: logs/M1-TJ1.log. No product code changed.

## What was measured here, and why
- **R25's Sun-like reading, again.** M1-R1a's report gave the friction pass alone (+0.6 %); its log's whole steps read +19 % on the
  RTX 5090 (3.05 · 3.21 · 3.46 ms against 2.687). Repeated with M1-R1a's own method
  (tasks/M1-R1a_probe/timing.sh), one arm added: its scratch build with `SR_VISC` unset, the law off.
- **What raised it:** not the friction (its strength is 0 there), not the build (off read 2.687 ms like the shipped one). Another
  program held the card near 90 %; the shipped build itself rose to 7.09 ms. The Quadro, idle, repeats within 0.3 % on the shipped build.
- **Friction on the 1 % spin's own disk:** headless `--load-dump build/m1-r1b/s_19544.bin --steps 4000 --dump-every 1000` on the scratch
  build, once plain, once with `SR_VISC=alpha:0.1 SR_SINK=399.473,400.494,8439.86`; read with tasks/M1-R1b_probe/disk.py; the light is
  summary.json's ledger.
- **M0's pace:** the dates in its plan's Flow rows, 543 DONE from 2026-10-08 to 2026-12-21.

## What it depends on
M1-R1a's scratch copy, `/tmp/claude-1000/s/927219320334/scratchpad/` (a reboot clears it; tasks/M1-R1a_probe/scratch_engine.diff
rebuilds it). My runs are in `/tmp/claude-1000/s/601302439822/scratchpad/runs`; nothing later needs them.
