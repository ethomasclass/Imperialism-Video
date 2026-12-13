# SET 2: Havana, May 20, 1902 (s02_01, s02_02, s02_03)
Scene `set02_havana.py`, shared base `set23_base.py` + `set23_kit.py`, timings `set02_edit.py`, textures `tools/set02_textures.py`,
sprite anchors `tools/set23_anchors.py`. Run: `sh ep4/tools/set02.sh <cam> still|move 50`; batches `python ep4/tools/set23_run.py stills|moves|final set02`.

## Decisions
- Body lengths follow the recorded words: 4.875 s (opens 1.0 s before "On May 20th", cut in the gap before "and the Cuban flag") / 6.0 s
  (flag breaks out on "up", local frame 55) / 4.0 s. s02_03 has NO narration under it: the edit opens a hold of about 4 s after
  "up" (main's decision; the next word, "Puerto", comes 0.3 s later in the recording). The warship is fully in frame from about local frame 70.
- The staff stands at the palace FRONT on a low timber platform (as in the stereo view), not at the rear of the roof: from the plaza the
  spec's position hides the whole flag party behind the parapet.
- Flags: 45 stars in rows 8 7 8 7 8 7; Cuba 3 blue / 2 white stripes, red triangle at the hoist, one white star. Both flags are giant
  (9.2 x 4.85 m and 9.4 x 4.7 m). The wind is set so the fly runs to the camera's right: hoist left, neither flag is mirrored (logged per shot).
- The halyard: 3D rope, its ends on the two fists of each haul drawing; the flag moves only in the pulling half of the 24-frame cycle.
- Sun per shot (az 128 / 146 / 158): a cheat so each facade has cast shadows.
- s02_03: the Ep 1 harbour (`havana.py`) is executed, shifted to the plaza, recoloured, its old-town blocks replaced; the Morro is moved
  nearer and the Fuerza rebuilt. The warship is the kit's `connecticut` with three funnels, scaled, unnamed.
- Ep 1's kit brings a mist compositor: switched off (it put a flat veil over everything, range 0.29).
- Crowd: 12 drawn people in four colourings, arm-down twins for the still moments; no two of the same person within 4 m.
- Round 2 (main's notes): thrown hats keep the crown toward the lens and a duller straw; nobody stands nearer than 8 m to the s02_02 lens;
  the bare green point north of the town is built over; s02_03 shortened, the warship's berth moved to a bearing of 50 degrees so the pan is shorter.

## Still open (Dec 12)
- Previews are 50 % only; 1080p frames and full-speed playback not checked. Crowd head size not measured.
- s02_03 median is 0.60 in the last frame (.58 / .59 earlier); a small bare green corner remains at the left edge, body 2.3 s on.
- The flag party is tiny in s02_01. s02_02 needs a hold past body 1.66 s, s02_03 all of it.
- Finals: `sh ep4/tools/set02_final.sh`, not run (wait for main's approval).
