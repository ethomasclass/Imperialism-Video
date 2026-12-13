# SET 3: Colon, the night of Nov 3, 1903 (s03_01, s03_02, s03_03)
Scene `set03_colon.py`, shared base `set23_base.py` + `set23_kit.py`, timings `set03_edit.py`. Run: `sh ep4/tools/set03.sh <cam> still|move 50`;
batches `python ep4/tools/set23_run.py stills|moves|final set03`.

## Decisions
- Body lengths follow the recorded words: 5.75 s / 4.5 s / 3.0 s. s03_03 has NO narration ("Three days later" starts 0.2 s after
  "block them."): the edit opens a hold of about 3 s (main's decision).
- The searchlight is staging, not a documented fact (settled, kept). Light: a spot lamp at the ship's bridge and an additive cone for the
  visible blade. Each man reacts 2-7 frames after the beam reaches him and recovers after it leaves (logged per man).
- The ship is the kit's `nashville` at 1.25x, no name. In s03_02 the lamp is placed further south-west (ship out of frame) so the beam rakes the engine.
- The engine is SET 4's 4-4-0 with new paints: no fire, no smoke, the headlamp is dead glass that only glints in the beam.
- Oil lanterns among the men give the warm accent before the beam comes.
- Soldiers: one set of drawings in four uniform tints, never the same tint side by side; `_v1` (white drill) is patchy, kept off the near row.
- s03_03 whites out by exposure over the last body frames and stays white through the handle.
- The men's drawing measures 6.83 heads with the kepi (under the 7.0-7.8 band).
- Round 2 (main's note): the drawn shield-the-eyes cells (pb1-pb3) looked like a salute to the ship and are no longer used. `tools/set23_flinch.py`
  builds `fa1` (front) and `fb1` (back) from the same drawings: head turned and tipped away, forearm across the eyes. Few men use them, never two
  within 4 m; the others turn their backs or step back half a pace. Delays 1-14 frames.
- Motion round: a raised forearm seen from BEHIND still read as a salute, so men seen from behind turn away. `fa1` stays on a few distant or
  half-hidden men only; `fb1` is retired.
- s03_03 glare beside the middle man: the searchlight's specular on the bay. Its specular is 0 in that shot, the bay is rougher and darker.
- The white-out needs 11.7 stops to be fully white.

## Still open (Dec 12)
- Previews are 50 % only; 1080p frames and full-speed playback not checked.
- s03_03: a hard vertical tone break on the warship's forward hull (not a deck-light shadow: tested). Cause not found.
- s03_01: grey veil while the lens is inside the beam; darkest frames have a range of about 0.53 (target 0.55).
- s03_02 is static after the beam lands. Soldiers 6.83 heads; `_v1` tint patchy.
- Finals: `sh ep4/tools/set03_final.sh`, not run (wait for main's approval).
