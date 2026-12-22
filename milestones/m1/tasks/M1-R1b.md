# M1-R1b — detail (2026-12-22, linux-pc, model=claude-sonnet-5-6 level=high)

Report: reports/spin_disk.md § Spun from the start. Raw lines: logs/M1-R1b.log. Probe sources: tasks/M1-R1b_probe/.

## Runs
Scratch copy `/tmp/claude-1000/s/332335697205/scratchpad/scratch_R1b` (`tools/pb/scratch_copy.sh`, unchanged tree, release).
The dumps (5 GB) sit beside it in `…/scratchpad/runs`; a reboot clears them.
- Birth: `headless --scene preset:giant --steps 1`; spin.py `<s_1> <out> <β>` writes the three spins and the β 0 copy.
- run.sh `<β>`: `--load-dump … --max-steps 60000 --until ending --dump-every 1000`; cont.sh `<β>` resumes a cut run with
  `--continue`. Both name the scratch folder above.
- β 0 and 0.01 were first run side by side and both were cut at 10 min (exit 124), then resumed one at a time. Other
  programs' headless Chrome had the RTX 5090 open. Alone, a life takes about 12 min: two segments.
- disk.py `<run> [<run>]`: the table of gas round the hole. width.py `<dump>…`: where the turning gas sits.

## Kept for M1-R2's pictures (git-ignored, build/m1-r1b/, each with its observers' snapshot)
- s_19544: β 0.01 at its ending, t 117; 81 sb turning, half within 6 cells.
- s_37000: the same life at t 206; 106 sb turning, half within 10 cells.
