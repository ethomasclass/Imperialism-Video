# Ep 2 sprite facings and walks (audit, Nov 28)

## FOR THE AGENT RE-RENDERING THE MOTION CLIPS: what changed, what to do

Changed files (nothing committed):
- `render/cards_hook.py`: new walk choice for Ep 2 sets ("facing v2", `_walk_v2`). It runs only for sets whose
  `set.json` has `"facing": 2` (every Ep 2 set now has it); Ep 1 sets keep the old code path untouched.
  1. The walk bearing is measured in the card's own frame (perpendicular to the line to the lens), not against the
     camera's right vector. Off-axis walkers in wide shots got the wrong kit and the wrong mirror before.
  2. Each walk kit stands for one bearing: `walk_toward` 0, `walk` (3/4 front) 45, `walk_side` (profile) 90,
     `walk_away34` (3/4 back, new) 135, `walk_away` (back) 180. The nearest kit within 50 degrees is used.
     A one-drawing "walk" (`['ta2']`) and a `walk` that is just the profile kit don't count as kits.
  3. No kit near enough: the walker shows the turn-table drawing for the way he is going (the profile `ta3` for a man
     crossing, the 3/4 back `tb1`/back `tb2` going away), with a 1.2 % step bob, instead of a cycle drawn at the wrong
     angle. Before: a farm woman crossing the frame showed `ta2` (or the scene's `fa2` swap, a back view) sliding
     sideways; a 3/4 front walk was used for men going away at a slant.
  4. A mirror dead band: a man walking straight down the lens no longer flips each time he crosses the frame's centre.
  5. The `gesture` pose and card_poses' `flip='face'` and card_extras' `pose_at` honour set.json `faces` (a pose Flow
     drew looking image-LEFT is mirrored the other way). No current scene line used `'face'`/`pose_at` with a
     left-drawn pose, so no existing shot changes from this.
- `ep2/blender/card_extras.py`: `walk_phase` also steps the new `walk_away34` kit; `pose_at` honours `faces`.
- `ep2/blender/card_poses.py`: `flip='face'` honours `faces`.
- Sprite sets re-cut (`python ep2/tools/cut_cards_ep2.py cut mambi2 buffalo us_inf rider newsboy`):
  - **c_mambi2**: the walk lost its 3/4-FRONT frame (old `ea3`, flag at his side, facing us). Now `ea1-ea4`, all
    profile. Neighbours' flag scraps at the cell edges are gone.
  - **c_buffalo**: back climb `fa` lost the frame that turned head and body to image-left (old `fa2`). New `fa2` is
    the head-down frame. Now fa1-fa4 lean the same way.
  - **c_us_inf**, **c_rider**: `tb3` was drawn turned image-RIGHT (same way as `ta2`); the turn table now mirrors it
    for +45 (`[45, 'tb3', true]`). A sentry or rider facing 3/4 left no longer looks 3/4 right.
  - **c_rider**, **c_newsboy**: stray rifle-muzzle / crumb bits from the neighbouring figure removed.
- Every other Ep 2 set got only set.json facing data (`python ep2/tools/cut_cards_ep2.py patch ...`): `facing`,
  `faces`, and a turn table whose mirrors follow the drawing. **c_farm_w**: her `ta2` looks image-LEFT, so the table
  now mirrors it for -45 and not for +45 (it was the wrong way round). Hand-made extras (marti, orderly,
  newsboy_call, pressman_sheet, port_off) kept their own turn tables.

To do in the scenes (I did not touch the set scripts):
- **countryside.py ~l.2121** (`arrive{i}`): drop `POSE[r_.name] = dict(swap={'ta2': 'fa2'}, flip=False)`. With facing
  v2 the crossing farm people (and the two Spanish escorts) show the profile/3/4 drawing for their direction with a
  step bob; the swap would turn any `ta2` pick into a BACK view again. Proper walks need Flow (list below).
- **parkrow.py ~l.1811** `nb_hand` (newsboy `pa4`, flip=False): `pa4` hands the paper to image-LEFT. Check that the
  buyer is on his left in frame, else flip=True.
- **hills.py l.1707** orderly `pa2` flip=True is right (pa2 offers to image-left).
- Sets with no profile walk (us_inf, buffalo, ph_man, ph_child: their `wa` is 3/4-to-near-profile): crossing walkers
  use that `wa` kit (within 45 degrees). Fine for now; true-profile walks are on the Flow list.
- Re-render any clip with walkers who cross at a slant or walk away at a slant, and the farm-people clips.

Facing test: `ep2/blender/facing_test.py`, sheets in `tests/ep2_preview/facing_test/<costume>.png`.

## Conventions (what the hook expects)
- Turn table bearing `a` (hook `_update`): 0 = faces the lens, -90 = faces image-right, +90 = image-left, 180 = away.
  `ta2` 3/4 front turned right (-45), `ta3` profile right (-90), `tb1` 3/4 back turned right (-135), `tb2` back,
  `tb3` 3/4 front turned LEFT (+45). Mirrors fill the other side.
- Every walk (`ea` profile, `wa` 3/4 front, new `ha` 3/4 back) heads image-right; `fa` (back) and `ga` (toward) are
  square on and never mirrored. Poses are meant to face image-right; `faces` in set.json lists the exceptions.
- The spec's `'_faces'` (ep2/tools/cards_spec_ep2.py) is where a cell drawn the other way is recorded; the cutter
  writes the turn mirrors and `faces` from it.

## Per-character audit (cells read one by one; "OK" = angle and direction match the code)

| set | cells | mislabelled / bad (fixed?) | missing facings the sets need |
|---|---|---|---|
| c_garcia | ta1-3 tb1-3 ea1-5 fa1-5 pa1-3 | all OK. fa4-5 turn the head a little (beard shows) - fine. pa2 looks LEFT (recorded) | toward walk (not used) |
| c_mambi | ta1-3 tb1-3 ea1-4 fa1-5 pa1-3 | tb1 is a near-square back WITHOUT the bedroll (kit differs from tb2); only shows at ~113 deg, hook prefers tb2. OK otherwise | 3/4 front walk for men coming at a slant (santiago column, hills) - minor |
| c_mambi2 | ta1-3 tb1-3 ea1-4 pa1-3 | **ea3 was a 3/4 front frame - dropped**; flag scraps - removed; tb1 is mid-stride (OK as a stand); pa1 and pa3 look LEFT (recorded) | back walk (F1) if the bearer ever walks away |
| c_us_inf | ta1-3 tb1-3 wa1-5 pa1-3 | **tb3 turned RIGHT - mirrored in the table**; wa is a consistent 3/4 (not profile), wa3 hides the rifle (slight) | **true profile walk (E1)** for santiago us_walk0-2 and ph_town patrol; **back walk (F1)** for ph_town escort/patrol going away |
| c_spanish | ta1-3 tb1-3 pa1-3 | all OK; pa3 looks LEFT (recorded) | **profile walk (E1)** and **back walk (F1)**: countryside arrivals escort crosses; ring soldiers only pose |
| c_roosevelt | ta1-3 tb1-3 ea1-5 fa1-5 pa1-3 | OK (ea1-2 slightly open torso, reads as profile) | none for current shots |
| c_rider | ta1-3 tb1-3 ea1-3 fa1-5 | **tb3 turned RIGHT - mirrored**; crumbs removed. ea has only 3 frames | none for current shots (more ea frames would smooth it) |
| c_buffalo | ta1-3 tb1-3 wa1-5 fa1-4 pa1-3 | **fa frame turned LEFT - dropped**; wa is near-profile 3/4, consistent | profile walk optional |
| c_farm_w | ta2 ta3 tb1 tb2 fa1-5 | **ta2 looks LEFT - table mirrors fixed** | **3/4 front walk (W1) and profile walk (E1)**: countryside arrivals cross at 40-140 deg; front stand ta1 missing |
| c_farm_m | ta2 ta3 tb1 tb2 fa1-5 | OK (ta2 nearly square on) | **W1 and E1** as farm_w; ta1 missing |
| c_child | tb1 tb2 fa1-3 | OK (extras set: back views only, by design) | **E1 / W1** for the arrivals line (farm_child crosses); ta3 profile stand |
| c_garcia1874 | ta3 tb1 tb2 | OK | none (stands only) |
| c_newsboy (+_call) | ta1-3 tb1-2 ea1-5 pa1-4 | OK; pa1 shouting and pa4 handing look LEFT (recorded) | none |
| c_pressman (+_sheet) | ta1-3 tb1-2 pa1-4 | OK (pa3/pa4 reach image-right from behind) | none |
| c_proctor | ta1-3 tb1-2 pa1-5 | OK | none |
| c_port_off | pa1-3 | OK (no turn table, poses only) | none |
| c_marti | pa1-2 | OK | none |
| c_orderly | pa1-3 | pa2 offers to image-LEFT (recorded; hills.py already mirrors) | none |
| c_cots | da1-3 | props | - |
| c_ph_man | ta1-3 tb1-2 wa1-4 fa1-5 pa1-3 | OK (wa 3/4-to-profile, consistent) | profile walk optional; 3/4 front walk for market1 coming at us is the wa |
| c_ph_woman | ta1-3 tb1-2 ea1-3 fa1-5 pa1-3 | OK; ta3 is mid-stride; fa2-3 twist the hips (fine). ea only 3 frames | more ea frames (smoother) |
| c_ph_child | ta1-3 tb1-2 wa1-5 fa1-5 | OK (run) | none |

No set has `tb3` except the A2-sheet characters; sets without it mirror `ta2` for +45 (correct now that the flip
follows the drawing).

## Facing test results (Nov 28, 10:21; Blender 4.1.1, 200x300 tiles, ~45 s for all 18)
`tests/ep2_preview/facing_test/<costume>.png` + `picks.txt` (432 picks). Every sheet looked at. With the fixes, every
stand and every walk faces its arrow, using the drawings that exist: no mirror is on the wrong side (the only "right"
picks that are mirrored are farm_w's left-drawn `ta2`, which is correct), no 3/4 frame turns up inside a profile walk,
and directions with no walk kit show a correct still with a step bob. What the sheets still show as weak (all of it
needs new drawings, below):
- us_inf: crossing uses the 3/4 `wa` (reads as walking a little toward us); going away is a bobbing still `tb2`.
- spanish, farm_w, farm_m: no walk except farm's back walk, so crossing and coming toward us are bobbing stills.
- child: back views only, so a crossing girl is a bobbing `tb1` back view.
- garcia, mambi2, roosevelt, rider: walking toward the lens is a bobbing `ta1` (no 3/4 front or front walk).
- the 3/4-away bearings (around 135) fall between the profile walk and the back walk for everyone.

## Flow shopping list (template method: concept sheet + green template + the character's A1/A2, one image per message)
Codes: E1 -> ea1-5 profile walk, F1 -> fa1-5 back walk, G1 -> ga1-5 walk straight at the camera, W1 -> wa1-5 3/4
front walk, H1 -> ha1-5 3/4 back walk (new code; the cutter reads it as `walk_away34`). After download: add the sheet
to `cards_spec_ep2.py` and run `python ep2/tools/cut_cards_ep2.py cut <id>`; the hook picks the kit up by itself.
Every walk: 5 frames of one cycle, the same angle in all 5, left to right, heading image-RIGHT, full figure, feet on
one baseline, no ground line, flat #00FF00.

Needed by current shots (priority order):
1. **us_inf E1**: true side profile walk, facing right, rifle at right shoulder arms (as in wa), bedroll and haversack;
   strictly 90 degrees, no 3/4 torso. (santiago us_walk0-2 crossing the line; ph_town patrol.)
2. **farm_w W1**: three-quarter front walk heading image-right (body turned 45 degrees toward the viewer), bundle on head
   steadied by the right hand, pail in the left. (countryside arrivals cross at 40-140 degrees to the lens.)
3. **farm_m W1**: same angle, bedroll and sack on his back, hand at hat brim or at his side.
4. **farm_w E1** and **farm_m E1**: strict profile walks facing right, same props.
5. **child E1**: the farm girl in strict profile walking right, bundle in her left hand, braid down her back; plus an
   **A1** (front, 3/4 front right, profile right) so she has a face when she turns.
6. **spanish E1**: strict profile walk facing right, rifle at the slope on the right shoulder, rayadillo, bedroll.
   **spanish F1**: back walk, straight away, same kit. (countryside arrivals escort; any Spanish column.)
7. **us_inf F1**: back walk straight away, rifle shouldered, bedroll roll and canteen visible. (ph_town escort and
   patrol walking away; santiago us_walk3 if re-staged going away.)
8. **farm_w A1 / farm_m A1**: square front stand (ta1). Their sets start at 3/4.

Would help (any shot that walks at a slant or toward the lens):
9. **H1 3/4 back walks** for mambi, us_inf, rider, buffalo, farm_w, farm_m: walking away and to the right at 45
   degrees, back and right shoulder toward us, head NOT turned back to the viewer (Flow's 3/4 backs tend to show the
   profile; ask for the back of the head and the ear only).
10. **G1 toward-camera walks** for us_inf, garcia, mambi: walking straight at the viewer, square on, small stride.
11. **mambi W1**: 3/4 front walk heading right (the santiago column coming at a slant).
12. **ph_woman E1 redo** and **rider E1 redo**: only 3 usable profile frames each (Flow turned frames 1-2 toward us);
    ask for 5 strict-profile frames.
13. **mambi2 F1**: back walk with the flag (only if the bearer walks away in a shot).
