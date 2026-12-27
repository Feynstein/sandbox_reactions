# M1-TV1 · UI/UX pass — detail (linux-pc, RTX 5090, private Xvfb, 2026-12-24 and 25)

The lead, at launch: «have an opus agent at high look at the images and have him give you his comments instead of me».
So the review page's remarks are an Opus agent's (effort high), not the lead's: reports/review1.md. That sub-agent is the one
departure from «a task session uses none», on those words.

## How the captures were made
- `M1-TV1_probe/cap.sh <name>`: the capture harness (`--capture`), scripts `life`, `sun`, `late`, `one`, `two`.
- `M1-TV1_probe/pointer.py <stroke|edges|heat> [run]`: the real window driven by xdotool, so a real pointer: the edge strokes,
  the painted stroke and Heat. This closes M1-T1's carried flag for a simulated X pointer; a real mouse and the browser stay unproven.
- `gather.py` copies the kept shots to images/tv1/ and writes captions.json · `post.py` puts the remarks into the report.
- Full-size originals and the other stroke runs: build/m1-tv1/ (git-ignored).

## Limits
- `steps` runs 256 steps a drawn frame, so a stage name lags there: it spoiled the first two-star capture (retaken at 30).
- With no window manager a key never reaches the window: pointer.py clicks the buttons.
- NOT PROVEN (static capture): motion, timing, frame rate, input feel; the moment of the blast was not captured.
- The painted stroke varies from run to run (10 runs, M1-D22), so one still of it proves nothing.

## Every capture and its verdict (60)
| Capture | What it is | Verdict |
|---|---|---|
| `star-alone` | A Sun-like star on the main sequence, paused, selected (about step 5,000) | pass — main sequence, a real surface temperature |
| `star-beside-blob` | The same star with a small blob of hydrogen painted to its right, 60 steps later | pass — a real temperature beside a second object (§1.3) |
| `star-beside-blob-running` | The same, running at x1 | pass — the rate line reads while running |
| `star-beside-star` | A second Sun-like star dropped to the left, 300 steps later; the first star selected | capture artefact (256 steps a drawn frame: two tracker results), retaken as retake-*; selection mark: lead |
| `star-beside-other` | The same moment, the second object right-clicked instead | artefact as above, retaken; «Age: 0.00 milliseconds» on fresh paint: lead |
| `iron-core-paused` | Massive star at its iron core (about step 19,900), paused | M1-D23 (fate) · mass against «% of its cloud», small supergiant: lead |
| `iron-age-1` | The same, running at x0.1: the age line | pass — the rate is not zero, so §1.4's sentence is not due |
| `iron-age-2` | Still running a few seconds later: the age line | pass — as iron-age-1 |
| `supernova-age` | The same star in its supernova (about step 22,000), running at x0.1: the age line | pass — §1.4's sentence, one line · «ringed in the world» wording: lead |
| `stroke-a-t0` | Painted stroke, run A, just painted (0.7 units of game time) | M1-D22 |
| `stroke-a-t5` | Painted stroke, run A, 5 units after | M1-D22 |
| `stroke-a-t12` | Painted stroke, run A, 12 units after | M1-D22 |
| `stroke-a-t20` | Painted stroke, run A, 20 units after | M1-D22 · cross-shaped spread: lead |
| `stroke-b-t5` | The same stroke painted the same way, run B, 5 units of game time after | pass on name and age · paint nearly invisible in Glow: lead |
| `stroke-b-t12` | The same stroke painted the same way, run B, 12 units of game time after | pass on the name (the count had not ended) · surface above core: known (M0 TW3-W5) |
| `stroke-b-t20` | The same stroke painted the same way, run B, 20 units of game time after | M1-D22 |
| `stroke-b-t60` | The same stroke painted the same way, run B, 60 units of game time after | M1-D22 |
| `edge-left` | Paused, Element view. Real mouse strokes at the left edge: begun on the black margin and dragged in (top), dragged out past the edge (middle), one fast flick out (bottom) | pass — §1.1, a real pointer: in, out, flick |
| `edge-right` | Added: the same three strokes at the right edge | pass — §1.1 |
| `edge-top` | Added at the top: a stroke out into the top bar (left), one begun ON the bar and dragged in (between the two, meant to paint nothing), a flick out (right) | pass — §1.1; the stroke begun on the bar painted nothing |
| `edge-bottom` | Added at the bottom: out into the legend (left), begun on the margin under the legend and dragged in (middle), a flick out (right) | pass — §1.1 |
| `edge-across` | Added: one straight flick from the left margin to the right margin; two strokes begun on a side panel (meant to paint nothing) | pass — §1.1; side-panel presses painted nothing |
| `heat-before` | Two fresh blobs of hydrogen, paused; the pointer on the left one (Cell panel reads it) | pass — 725 K fresh paint |
| `heat-one-second` | Heat held 1.0 s on the left blob; pointer on it | pass — 1,730 K (§1.2 says 1,720) · selection mark: lead |
| `heat-tap` | One tap (0.3 s) of Heat on the right blob; pointer on it | pass — 937 K (§1.2 says 949) |
| `heat-both-heatview` | Both blobs in the Heat view | pass — the full range is wide by design; «Fit to view» exists |
| `heat-three-seconds` | The left blob after 3 s of Heat in all, Glow view | pass — 59,300 K (§1.2 says 55,700) · selection mark: lead |
| `ns1-world` | Massive star's remnant, point 1 of 5 (about step 25,000), whole world, paused | «Supernova» still, the neutron core already ringed · pass — the ring finds the star |
| `ns1-zoom8` | Point 1 of 5 at zoom 8; the pointer on its centre cell | «Supernova» still, the neutron core already ringed · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns1-zoom8-later` | Point 1 of 5 at zoom 8, 12 steps later | «Supernova» still, the neutron core already ringed · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns2-world` | Massive star's remnant, point 2 of 5 (about step 25,700), whole world, paused | «Supernova» still, the neutron core already ringed · pass — the ring finds the star |
| `ns2-zoom8` | Point 2 of 5 at zoom 8; the pointer on its centre cell | «Supernova» still, the neutron core already ringed · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns2-zoom8-later` | Point 2 of 5 at zoom 8, 12 steps later | «Supernova» still, the neutron core already ringed · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns3-world` | Massive star's remnant, point 3 of 5 (about step 26,500), whole world, paused | «Supernova» still, the neutron core already ringed · pass — the ring finds the star |
| `ns3-zoom8` | Point 3 of 5 at zoom 8; the pointer on its centre cell | «Supernova» still, the neutron core already ringed · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns3-zoom8-later` | Point 3 of 5 at zoom 8, 12 steps later | «Supernova» still, the neutron core already ringed · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns4-world` | Massive star's remnant, point 4 of 5 (about step 27,600), whole world, paused | Neutron star · pass — the ring finds the star |
| `ns4-zoom8` | Point 4 of 5 at zoom 8; the pointer on its centre cell | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns4-zoom8-later` | Point 4 of 5 at zoom 8, 12 steps later | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns5-world` | Massive star's remnant, point 5 of 5 (about step 29,200), whole world, paused | Neutron star · «Surface: no light» while it shines: flagged to M1-D24 |
| `ns5-zoom8` | Point 5 of 5 at zoom 8; the pointer on its centre cell | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `ns5-zoom8-later` | Point 5 of 5 at zoom 8, 12 steps later | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `retake-alone-300` | Retake, control: the Sun-like star alone, 300 steps after step 5,000, 30 steps a drawn frame | pass — the control: 4,760 K |
| `retake-beside-300` | Retake: the same 300 steps with a second Sun-like dropped to the left at the start | M1-D24 (3,970 K) · ignition banner names no star: lead |
| `retake-other` | Retake: the second star right-clicked at that moment | banner «has become a star» over «Collapsing cloud»: lead · selection mark: lead |
| `late1-world` | Second run of the same massive star, later point 1 of 5 (about step 28,000), whole world, paused | Neutron star · «Surface: no light» while it shines: flagged to M1-D24 · «Core» swing: flagged to M1-TG1 |
| `late1-zoom8` | Second run of the same massive star, later point 1 of 5 (about step 28,000), zoom 8, the pointer on the centre cell | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late1-zoom8-later` | Second run of the same massive star, later point 1 of 5 (about step 28,000), zoom 8, 12 steps later | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late2-world` | Second run of the same massive star, later point 2 of 5 (about step 29,300), whole world, paused | Neutron star · «Core» swing: flagged to M1-TG1 |
| `late2-zoom8` | Second run of the same massive star, later point 2 of 5 (about step 29,300), zoom 8, the pointer on the centre cell | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late2-zoom8-later` | Second run of the same massive star, later point 2 of 5 (about step 29,300), zoom 8, 12 steps later | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late3-world` | Second run of the same massive star, later point 3 of 5 (about step 30,600), whole world, paused | Neutron star · «Core» swing: flagged to M1-TG1 |
| `late3-zoom8` | Second run of the same massive star, later point 3 of 5 (about step 30,600), zoom 8, the pointer on the centre cell | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late3-zoom8-later` | Second run of the same massive star, later point 3 of 5 (about step 30,600), zoom 8, 12 steps later | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late4-world` | Second run of the same massive star, later point 4 of 5 (about step 31,900), whole world, paused | Neutron star · «Core» swing: flagged to M1-TG1 |
| `late4-zoom8` | Second run of the same massive star, later point 4 of 5 (about step 31,900), zoom 8, the pointer on the centre cell | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late4-zoom8-later` | Second run of the same massive star, later point 4 of 5 (about step 31,900), zoom 8, 12 steps later | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late5-world` | Second run of the same massive star, later point 5 of 5 (about step 33,200), whole world, paused | Neutron star · «Core» swing: flagged to M1-TG1 |
| `late5-zoom8` | Second run of the same massive star, later point 5 of 5 (about step 33,200), zoom 8, the pointer on the centre cell | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
| `late5-zoom8-later` | Second run of the same massive star, later point 5 of 5 (about step 33,200), zoom 8, 12 steps later | Neutron star · dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead |
