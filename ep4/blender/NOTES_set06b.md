# SET 6b: the Great White Fleet (Hampton Roads, 16 Dec 1907; the Strait, Feb 1908)

Scene `ep4/blender/set06b_fleet.py`, timings `set06b_edit.py`, runner `ep4/tools/set06b.sh` (lock per shot),
stills `ep4/tools/set06b_stills.sh`, motion `ep4/tools/set06b_moves.sh`, animatic `ep4/blender/animatic_set06b.py`,
finals `ep4/tools/set06b_final.sh` (not run). Resume line: `<P>/ep4/scenes/set06b_STATUS.md`.

## Decisions (where the build differs from the BUILDSPEC, and why)

1. **Shot lengths come from the recorded narration**, not the spec's estimates (ch06 words.json):
   s6b_02 57.12-62.54 (5.42 s), s6b_03 62.54-69.78 (7.25 s), s6b_04 69.78-76.80 (7.0 s). The recorded script has no
   Japan sentence. **s6b_01 has no narration under it**: it is 5.0 s of air the edit has to open before 57.12 (or drop).
2. **Salute**: per the finish brief the battleships fire as they pass the Mayflower (flash, a soft card puff that
   drifts down-wind, no faceted balls). In s6b_01 Connecticut's forward saluting gun fires twice.
3. **s6b_01 is seen from the starboard (south, sunlit) bow**, not the port bow: the sun is in the south, so the port
   side would be the shadowed side and the white hull would read grey. Framing wins.
4. **s6b_02**: the ships slide right to left; the sun is cheated to azimuth 158 for this shot (spec 185) so the
   glitter path lies in frame behind the column; the lens stands about 7.9 m behind Roosevelt on the quarterdeck.
   Roosevelt is the back-view card only (bearing 141-180), top hat raised on the beat. Two officers beside him are
   back views as well. Nobody's face is modelled or shown.
5. **s6b_03** looks west down the column with Connecticut nearest (lower right) and the line running away to the
   left-hand distance; the spec's opposite reading put the flagship smallest. Sixteen hulls are in frame.
6. **Sailors are in winter blues** (recoloured set `c_ep4_sailor1907_blue`, tool `ep4/tools/set06b_blues.py`). No snow.
7. No officers on Connecticut's bridge: only back-view officer cells exist, and the bridge faces the lens in s6b_01.
8. Ships 0-2 full detail, 3-11 the kit's light version, 12-15 the two-funnel variant at 0.82 (the kit cannot be
   edited, so the variant keeps two masts). Funnel smoke is soft cards plus one thin volume band over the column.
9. **s6b_04** uses the strait's calm mode (`set01_strait.py`, read only, not edited): nine ships in line going west,
   the Chilean cruiser leading (kit `nashville`), low sun, mist in the side channels.
10. No lettering anywhere (no hull names, no numbers on boats or flags).

## Pre-flight (numbers filled in below as each check runs)

## Look pass after main's r2 review (r4-r6)

- Sky, clouds and sea are the landings kit's (SETs 7/8/10): `build_sky`, `cloud`, `cloud_mat`, `sea` are taken from
  `landing_kit.py` function by function with `ast` (the kit file is neither run nor edited). Colour scripts `ROADS_L`
  and `MAG_L` at the top of the scene. My first sky (`fleet_sky`) and sea (`roads_sea`) are left in the file, unused.
- Hull reflections: a torn pale ribbon on the water along each hull's lens side (`reflect`).
- Signal hoists of plain colour blocks from the fore yard (`bunting`), the kit ensigns scaled 1.5. Ships under way
  were not dressed overall in 1907; hoists are the plausible form of "bunting". No devices, no lettering.
- s6b_01: 24 mm from 37 m off the starboard bow, 1.1-2.0 m up; the stem passes the lens at local 127. Salutes at
  local 34, 96, 102, 118 (Connecticut) and 64 (second ship). The last second is mostly hull side: the cut can leave
  at body 5.0 s.
- s6b_02: the yacht lies 215 m from the column; the after deckhouse and the boat on davits are struck for this shot;
  lens 5.4 m behind Roosevelt, f/16. Hat up at local 50 (cells pa1 > pa2 for 4 frames > pa3 held), down at 138.
  One aide, forward of him, saluting, back view. Sun az 158; a shadowless cool fill lights the hulls' near side.
- s6b_03: rise 8 > 82 m, pitch -1.5 > -8 deg, 40 mm; sixteen hulls; seven extra small craft near the column; small
  craft wakes shortened (they read as scratches across the water).
- s6b_04: lens over the water 480 m off the south shore behind a rock islet (on the wall it sat inside the forest and
  behind a spur), 60 mm; column closed up to 250 m spacing for the narrows; sun moved from az 55 to az 150 so the
  hulls' lens side is lit (at 55 they were in shade and read grey); kit sea with a warm light path; the strait's own
  storm sea mesh is not used.

## Pre-flight numbers (r6 stills, 50 %)

- D values: s6b_01 P2 0.35 / median 0.63 / P98 1.00 / range 0.65 (f24), range 0.53 (f143, under 0.55: accepted by
  main); s6b_02 0.13 / 0.71-0.73 / 1.00 / 0.87; s6b_03 range 0.53 (f24, accepted) and 0.57 (f197); s6b_04 0.24 /
  0.52-0.69 / 1.00 / 0.76. All day exteriors: P98 >= 0.70 passes; medians of 01-03 sit above the 0.35-0.60 band
  (white ships, bright sky), 02 by the most.
- C sprites: sailor head count 7.45 (measured on the cut cells). Roosevelt bearing 180 in every frame (back cells only).
- Motion: four previews at 50 %, 24 fps; consecutive-frame strips looked at for the hat swap (clean 1-frame cuts),
  the s6b_03 rise and the s6b_04 push. No popping seen in those strips.
- NOT run: A (TOP orientation audit; the arrows code is in the scene), B (SIL silhouette pass), G (side by side with
  the ch 4-5 frame). Sixteen-ship count in s6b_03 was judged by eye on the still, not counted by script.

## Still open

- s6b_02: a brass awning post crosses the passing ship near her stern; only one battleship is in frame at a time.
- s6b_01: the salute banks drift up and aft and do not cover the plain hull side in the last second.
- s6b_04: funnel smoke barely reads; the nine ships are the same model (the 2-funnel variant is not used here).
- Medians above the band (see above). TOP and SIL audits not run.
- Finals not rendered (`ep4/tools/set06b_final.sh` is written, not run).
