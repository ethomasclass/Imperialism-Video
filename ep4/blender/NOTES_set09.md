# SET 9: the Chihuahua desert, 1916 (Pershing's column)

Scene `ep4/blender/set09_desert.py`, timings `set09_edit.py`, runner `ep4/tools/set09.sh` (lock per shot). Stills and
motion use the SET 6b tools with `SET=set09` (`set06b_stills.sh` needs `SHOTS="s09_01 s09_02 s09_03 s09_04"`,
`set06b_moves.sh` picks the shots itself). Animatic `python ep4/blender/animatic_set06b.py set09`. Finals
`ep4/tools/set09_final.sh` (not run). Resume line: `<P>/ep4/scenes/set09_STATUS.md`.

## Decisions (where the build differs from the BUILDSPEC, and why)

1. **Shot lengths from the recorded narration** (ch08 words.json): the three lines run 63.40-72.38 with no pauses, so
   each body is its words plus air the edit has to open: 5.0 / 3.0 / 3.5 / 4.5 s. "They never caught him." has no
   recorded hold after it (the next line starts at 72.38): the 3.5 s of empty basin must be opened in the edit.
2. **Sun** (main's r6 review: "flat noon on a beige floor"): a low late-afternoon sun, 14-15 deg, three-quarter
   behind the column in every shot: az 312 (s09_01), 318 (s09_02), 228 (s09_03, where the lens looks south: the same
   sun cheated round), 304 at 10 deg (s09_04). Spec 245 / 38. Warm horizon, gold emissive dust cards, long shadows
   toward the lens. The first rounds (r1-r6) used az 278 / elev 30.
3. **Sky and clouds are the landings kit's** (`build_sky`, `cloud`, `cloud_mat` taken from `landing_kit.py` by `ast`;
   the kit is not run or edited): flat-bottomed cumulus over the Sierra, thin warm bars in s09_04.
4. **s09_01 is 85 mm from 6 m off the road, 1.3 m up**, not 135 mm from the knoll: at 135 the ranges left no sky
   and the trucks were specks. Eight riders in twos cross the road right to left 40 m out (a quarter of the frame
   high), clear it, and the lead truck shows behind them in back-lit dust. The crane is 0.2 m. Foreground: bunch
   grass, stones, a soaptree yucca at the left edge.
5. **s09_03 flies down the road** 6 m west of it at 52 m (spec: 180 m, crossing): from higher and off the road the
   column was out of frame or a few pixels. The plane's linen takes no glow here: it reads tan against the ground.
6. **10th Cavalry trooper is in** (sheet cleaned: the oversized rider and a stray painted out, two cells kept). He
   rides in the troop in s09_01 and is the middle rider in s09_02.
7. **JN-3**: rudder plain (`star=False`), the kit's serial lettering object deleted, the crew recoloured to dark
   shapes; the flier sprite is not used. Trucks: the kit's number lettering deleted. No lettering anywhere.
8. Horses: three coat colours and a grey for the guidon bearer, recoloured from the one drawn bay
   (`ep4/tools/set09_horses.py`). The guidon is red over white with no number.
9. Riders are profile cards that swap cells (3 cells, every 4 frames; the 10th Cavalry rider 2 cells, every 6) on
   empties that follow the ground; each rider has his own phase and pace. They only ever cross the lens square-on.
10. Dust: soft cards per vehicle and per pair of riders, volume slabs along the road, a thin basin haze. No faceted
    balls. Heat shimmer is a compositor band in s09_01 and s09_04 (`NOSHIM=1` turns it off).
11. Terrain is hand-sculpted value noise at three scales (never elevation data); the three ranges are hand-cut
    crest lines with folds.

## Bugs found and fixed on the way

- Riders were mirrored the wrong way (the "lens's right" vector had its sign flipped): the troop in s09_01 walked
  backward in r1-r5. Fixed before r6; both shots checked on the r6 stills.
- `east` in the two road-side shots is the road's right hand going south, which is west. The names are left; the
  comments say so. Found with the TOP audit of s09_01.

## Pre-flight numbers (r6 stills, 50 %)

- A orientation: TOP audits run for s09_01 and s09_03 (tests/ep4_preview/set09/top/): travel down the road to the
  south, dust drifting north-east with the wind arrow, lens arrows as described above. Not run for s09_02, s09_04.
- D values (r9): s09_01 P2 0.20 / median 0.73 / P98 0.94 / range 0.73; s09_02 0.18-0.30 / 0.65-0.74 / 0.97 /
  0.67-0.79; s09_03 0.45 / 0.60 / 0.93 / range 0.47-0.49 (under 0.55); s09_04 0.30 / 0.78-0.82 / 0.93 / 0.63.
  Medians of 01, 02 and 04 are above the 0.35-0.60 band (glowing sky and dust).
- NOT run: B silhouette pass (the TURN / SIL turntable code is in the scene, never run), C in-frame head-height
  measurement of the riders, G side by side with the ch 4-5 frame, the grey value check for s09_02-04.

## Still open

- s09_03: range under 0.55; the trucks are dots; the Sierra is one peak at the frame edge.
- s09_02: no troopers riding on the truck and no tyre chains (main asked; the kit truck has neither).
- s09_01: only the lead truck reads behind the troop; the rest are in the dust.
- s09_04: the stale dust is a glowing band at the horizon, not separate smears across the basin.
- Not built: jackrabbit, hoof prints / tyre decals. The plane's shadow crossing the trucks in s09_01 is unverified.
- TOP audits were run before the low-sun round only (camera positions changed after for s09_01 and s09_03).
- Finals not rendered.

## Motion, r10 and finals (Dec 13)
- Motion previews (50 %, 24 fps) rendered for all four shots, frame counts 168/120/132/156 match; animatic made. Strips viewed for all four.
- r10 after the previews: s09_02 the blurred creosote 4.4 m out at the left edge (flat green triangles, the "blob") removed, bunch grass kept; s09_04 mesquite dropped from the scatter mix (backlit low dome read as a dark blob on the flat). The scatter layout of s09_04 shifted with it. Contact sheet set09_contact_r10.jpg.
- r10 values: s09_01 range 0.71; s09_02 0.79 / 0.67 (P98 0.97 flagged CLIPPED: the sun glow); s09_03 0.47 / 0.49 FLAT (under 0.55); s09_04 0.64 / 0.65. Medians 0.59-0.82, above the 0.35-0.60 band except s09_03.
- The preview mp4s of s09_02 and s09_04 and the animatic predate r10 (the finals have the fix).
- Finals: `sh ep4/tools/set09_final.sh` (1080p, resumable) -> C:/15minhistory_renders/ep4/finals/set09_s09_0x_1080.mp4.

## Still open (after r10)
- s09_02: the Quad passes in the first second only (f024), not at body 1.3 s as first planned; no troopers riding the truck, no tyre chains.
- s09_03 value range under the bar; the plane is pale on pale ground; the dust slab is one soft smear.
- s09_04 yucca trunk is a dark pillar; s09_02 distant mesquites still flat at the right horizon.
- Not run: SIL silhouette pass, in-frame head-height check, grey check for s09_02-04, side-by-side with Ep 3 ch 4-5, TOP audit after the low-sun restaging.
