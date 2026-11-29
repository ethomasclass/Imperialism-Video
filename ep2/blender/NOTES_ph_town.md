# Philippine town set (ep2/blender/ph_town.py): progress log

A provincial town in Luzon about 1901, after the Flow concept plate
`C:/15minhistorystyle/projects/American_Imperialism/ep2/flow/in/concept_ph_town_1901.jpg`. Built for Ep 2 #16 (end of ch 11,
replacing the countryside stand-in in `map_ep2_town.py` / `ex_philippines`) and for heavy reuse in Ep 3.

    blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/ph_town.py -- <out_dir> [scale%] [still|move]
    (Blender 4.1; CARDS=1; CAM, LOOK, MODE, WAR, STOCKADE, TOWER, FRAME, FRAMES, STEP, FORCE, PX, SAMPLES in the environment)

## Cameras
| CAM   | use | move |
|-------|-----|------|
| wide  | Ep 2 #16a, "families ... into guarded camps": high from the south-west as in the plate; gate front left, church right, volcano behind, carabao and farmer in the paddy in front, families on the causeway | 8 s slow push (eased, never fully still) |
| gate  | Ep 2 #16b, "the soldiers at the gate were American": eye level on the causeway; two sentries either side of the way in, the family walking in between them, tower, sentry on the platform and the flag above | 7 s push |
| tower | the tower and flag from outside the fence, bell tower behind | still |
| plaza | Ep 3: the church across the plaza at eye level | 8 s drift |
| paddy | low over the water: the hoeing farmer, the carabao, rice rows, the town beyond | still |
| high  | Ep 3: a high three-quarter view of the whole town | still |

Narration timing (ch11 words.json): "Within three years" 53.80 s ... "camps." ends 59.16; "This time" 60.10; "American." ends 62.86.
So the wide is needed for about 6.1 s and the gate for about 3.5 s; the moves are 8 s and 7 s for handles.

## Switches for Ep 3
- `WAR=0`: before the war. No stockade, gate, tower, flag or soldiers; extra huts spread past the fence line; plaza market life.
- `STOCKADE=0` / `TOWER=0` switch the fence (with the gate and lean-tos) or the tower (with the flag) on their own.
- The church plaza stands alone (CAM=plaza): church, bell tower, convento, well, plaza cross, mango tree, cart, huts round it.
- `LOOK=day` (the plate's hazy soft light, default) | `morning` | `evening`.

## People (cards)
- American soldiers: `us_infantry98` -> c_us_inf. Two gate sentries a pace out on the causeway, one on the tower platform, one
  at the church steps, a patrol along the lean-tos, an escort walking behind the families.
- Filipino villagers: `ph_man`, `ph_woman`, `ph_child` -> c_ph_man / c_ph_woman / c_ph_child, added to SPRITE_SETS in
  render/cards_hook.py (Nov 28). Named drawings pinned through card_poses.py: farmers hoeing in the paddies (man pa1, rocking
  3 deg on a 1.6 s beat), women winnowing (woman pa1, 2.4 deg on 1.1 s), a man with a rice sack (pa2) on the causeway, a man
  squatting by the cart (pa3), a mother with her little one (woman pa2), a woman with her hand at her chest (pa3).
- Walkers: 14 family members coming up the causeway into the gate (back walks, phases staggered), two people crossing the
  plaza, two boys running (the c_ph_child walk is a run): one across the plaza, one along the west side (prewar: up the
  causeway). Townspeople and waiting families stand by the lean-tos and in the plaza.
- `villager_costume()` falls back to the Cuban farm cards if a c_ph_* set is ever missing (STANDIN=1, logged; FINAL=1 aborts).
  With the sets present no stand-ins are used.

## Life pass (after santiago.py)
- Cards: every soldier and villager breathes (height +-0.5..1%) and sways in its plane; timed drawing swaps (head turns) on
  about half the townspeople and the soldiers; the right-hand gate sentry glances toward the family going in at 2.2-4.6 s.
- Wind: Displace by drifting Clouds noise, weighted per vertex: coconut fronds (two axes), banana leaves (lift and flap),
  young rice, dike and road grass, weeds, the mango canopy.
- Water: one paddy sheet with a planar reflection probe (the town and sky mirrored) and an animated 4D-noise bump (shimmer).
- Cloud shadows: five sun-only blobs drifting over town and paddies. Dust: five gust puffs on the plaza and causeway.
- Smoke: four cooking fires behind huts. Flag: the 45-star flag on the tower, Wave modifier at 12 fps.
- Animals: two carabao (one standing by the causeway with an egret on its back, one wallowing): head grazing down and up,
  head turns, ear flicks, tail flicks, weight shifting. Egrets standing and pecking; four egrets flying slow circles over the
  paddies; swallows round the bell tower; kites high over the plain; hens pecking about the yards.

## Log
- Nov 28: script written from the santiago/countryside conventions. First still: the camera looked at the west wall and
  the volcano filled the sky; re-aimed from the south-west like the plate (gate front left), volcano narrowed and moved
  behind the town, far trees made clumps (they read as boulders), cloud shadows fewer and smaller, fill raised.
- Gate: thatch cap over the gate made small (it hid the tower); lens 28-29 mm so the flag and the sentries' feet both fit;
  sentries moved 3-5 m out onto the causeway so they read at a quarter of the frame height.
- c_ph_* sprites arrived mid-build; registered in SPRITE_SETS and staged (farmers, winnowing, running boys).
- Renders: a still takes about 4 s at 50% plus about a minute of build. Stills and contact sheet in
  tests/ep2_preview/ph_town/; move frames on D:/15minhistory_renders/projects/American_Imperialism/ep2/ph_town/<cam>/,
  mp4s in tests/ep2_preview/ph_town/.
- Final pass: flag pole lowered 0.8 m (TP + 7.4) so the flag keeps air at the top of the gate frame through the push; the
  gate push is now gentle (9.0,-16.5 -> 8.4,-15.0, 28 -> 29.5 mm). Rendered: all six stills (day) plus prewar wide and plaza,
  `_contact_ph_town.jpg`; moves `ph_town_wide_move_960.mp4` (8 s) and `ph_town_gate_move_960.mp4` (7 s), 24 fps 960x540,
  key frames in `_contact_moves.jpg`. Checked: families walk up the causeway and between the sentries into the gate, the
  flag waves, sentries breathe and glance, carabao graze, egrets peck, rice and palms move, the water mirrors the town.

## Open / for Ellis
- The c_us_inf cards wear the 1898 blue shirt; Philippine garrisons of 1901 wore khaki or blue. Fine for the series' look.
- Gate shot: the sentries are about a fifth of frame height; closer would push the flag out of a 16:9 frame (or split it
  into two shots: sentry close, then flag).
- Upper right of the gate shot: the end of a hut's thatch reads as a flat block; easy to move the hut if it bothers.
- High view: cloud shadows are hard-edged dark patches (EEVEE legacy clip shadows), as in Santiago.
- Not yet wired into map_ep2_town.py / the Ep 2 timeline (#16 still uses the countryside stand-in).
