# Ep 3 ch 9 "The Siege": the Tartar Wall (W1-W4 = CH9-1..CH9-4): build log

Spec: `C:\15minhistorystyle\projects\American_Imperialism\ep3\scenes\ch9_BUILDSPEC.md` (wins over `ch9_SHOTS.md`), plus
`ch9_LOG.md`, `research_v2/FACTS_ch9.md`, `BUILD_BRIEF.md`. Nothing committed. Dec 2, 2026.

## Files
- `ep3/blender/ch9_wall.py`: the one set (wall, parapets, bastions A/B, ramp, traverse, barricade, Qianmen, archery
  tower, legations, the south berm / road / moat, both roof fields), three lights (`dusk` W1-W2, `gold` W3, `last` W4),
  the cards, cameras, render. Header has the layout.
- `ep3/blender/ch9_edit.py`: clip table from the **words.json times** (C0, length, cut-in/out, beat frames).
- `ep3/blender/animatic_ch9.py`: `ch9_<cam>.mp4` + `ch9_animatic.mp4` (cut-in..cut-out, VO laid under) to
  `C:\15minhistory_renders\ep3\previews\ch9\`, ffprobe-checked.
- `tests/ep3_preview/ch9/run.sh <cam> still <frame|last>` / `run.sh <cam> move` (waits for a free Blender).

```
LOOK_V2=all CARDS=1 CAM=w1|w2|w3|w4 FRAME=0|last blender -b --python render/utf8.py --python ep3/blender/look_v2.py \
  --python render/cards_hook.py --python ep3/blender/ch9_wall.py -- tests/ep3_preview/ch9/stills 50 still
```

## Staging decisions and changes from the spec
- **People are scene-built cards** (ch67 style, `figure()`): one object per drawing, keyed per frame (feet, drawing,
  mirror, breath, turn to the lens). Pose changes cross-fade over 4 frames with the feet pinned. Walk cycles step by
  **distance walked / measured stride** (so step rate = ground speed by construction). The walk kit is picked from the
  heading vs the lens (ga / wa / ea / ha / fa). Card scale: a standing cell = 1.70 m (not the hook's 0.93 x 1.7).
- Strides measured from the cells (widest-minus-narrowest feet span, px/680 x 1.7 x 2): marine00 1.32 m, sikh00 1.21,
  brit00 1.30, jap00 1.19, rus00 1.30 per 6-cell cycle.
- **New cells used** (rounds 4-6): marine00 `pd1`/`pd2` (kneel-aim, CH9-1 M1/M3), `pe1` (seated, M7), `pf2` (field glass,
  M8), `pc1` (hat wave, CH9-3 R2), `pc3` (hat wave, CH9-4 B2); brit00 `ea` march (the British now march behind the Sikhs
  in CH9-3; Japanese and Russians stay halted with look-ups).
- CH9-1: M3/M4 kneel behind the **north** wing (x 0.95), since the wings dog-leg (spec put them at x -0.9, in the open).
- CH9-2: the spec's numbers can't show the street or the wall face (from 4.3 m behind a 0.9 m parapet at 2.4 m the
  parapet hides everything nearer than ~45 m below). Changed: from z 1.75 behind the Marine (now at (-7.31, -5.6), so he
  sits lower-left: the spec's x -8.3 put him image-right) rising to (-7, -4.2, 2.5), tilt -8 -> -32, aimed 18 deg east
  of north so the ramp/traverse come in on the right. The 13 m wall face still can't be seen from the walkway.
- CH9-4 B3 starts walking at f96 (not f60) so he and W1 are still ~4.6 m apart at f240.

## CH9-4 T0 numbers (for the desk / door-card builder)
Camera at T0 (f24): (-38.0, -1.09, 1.44), 35 mm, sensor 36 mm horizontal, 16:9, level, looking +x, **shift_y -0.03375**
(negative: the horizon sits above centre). Printed projections at T0 (x from left, y from top):
- vanishing point (1e6, -1.09, 1.44) -> (0.500, 0.440)
- (-24.2, +6, 0) -> (0.0005, 0.6204) ; (-28.45, -6, 0) -> (0.9999, 0.7006): both within 0.005
- (500, +6, 0) -> (0.487, 0.445): **not** (0.50, 0.44). That point is the parapet foot 538 m off, not at infinity; the
  spec's check point is off by its own geometry. The true vanishing point is exactly (0.50, 0.44).
- barricade x 0.319..0.618 (its south end sits **in** the 0.29-0.33 band, unavoidably: the barricade spans the walkway
  and the walkway's south edge crosses the door edge at x -1.7); Qianmen 0.472..0.523, top y 0.325; archery tower
  0.209..0.259; ramp gap 0.70..0.76; standing group 0.60..0.63; W1 0.605, W2 0.366.
- Camera x: f0 -40.4, f24 -38.0, f48 -35.6, f60 -34.41, f120 -29.71, f192 -28.09, f239 -27.85 (no speed jump at f48:
  0.10 m/f either side, the slow-down eases in).
- Render: 12.6 s a frame at 50 %, 24 samples (build 13 s, 449k tris, 74 cards).

## Rounds (stills, 50 %)
1. W4 T0 first (projections above). Then all shots' first/last frames:
   - W1: bags stood in columns (the running-bond offset cancelled itself): fixed; paving a dark flat block over half the
     frame: paving lighter / more per-brick tone, dusk fill up, the frame lifted by lens shift (+0.05, aim unchanged),
     loose bricks smaller and fewer, broken patches moved into view.
   - W2: end frame a 50 mm close-up of the Western building: end tilt -32 -> -17 (courtyards at 40-60 m fill the frame).
   - W3: the near merlons filled 37 % of the frame and hid the road; R1/R2 were hidden by the bastion's own flank
     parapet from z 2.6. Camera raised to z 3.6, y +4.4 -> +5.2, tilt -14 (spec: z 2.6, tilt -12). Two road-haze
     sheets in front of the column greyed it: one behind it now, one faint low. The moat was under the ground plane:
     the ground is cut round it. The smoke columns were stacks of balls: thinner, more puffs, haze-coloured.
   - W4: pennant staffs stopped on the landing (in the gap, no parapet to hide their feet): they stop on the ramp now;
     two more are planted in the traverse's top bags (the end frame's "colours above the traverse").
2. Motion renders follow (SAMPLES 16).
3. Motion round: W1 sunken patches read as dark slabs (now irregular, subtle); W3 moat darkened; W4 dust motes
   passed the lens on the dolly (now spawned ahead of the dolly's end).

## Renders (Dec 2, 50 %, 24 fps, 16 samples; ~1-1.3 s a frame after the first)
mp4s (ffprobe-checked) in `C:\15minhistory_renders\ep3\previews\ch9\`: ch9_w1 (215 f), ch9_w2 (138), ch9_w3 (187),
ch9_w4 (240), `ch9_animatic.mp4` (660 f: cut-in..cut-out, 1.5 s slugs for EXPL/desk, VO under), `ch9_contact.jpg`,
`w4_T0_door.png` (door rectangle and bands drawn). Times incl. build: w1 180 s, w2 103, w3 246, w4 239.
Frame folders deleted. Re-render: `bash tests/ep3_preview/ch9/run_moves.sh` (CAMS=...), then `python ep3/blender/animatic_ch9.py`.

## Checklist failures / still weak
- #11: (500, 6, 0) projects to 0.487 (the other two and the vanishing point are exact) - see above.
- #12: the barricade's south end (0.319) and the traverse's west end (0.684) sit in the door bands at T0.
- #2: the 13 m wall face is never seen in W2 (geometry); in W3 only its upper part, the flank dropping out of frame.
- #6: W1 paving still ~35 % of frame in a dusk blue-grey; W3 road + moat bands are broad and plain.
- W2 end frame is tight (50 mm) on the Western building; its gate roof and chimney read oddly.
- Smoke columns read as soft sausages, not wisps.
- Motion: walk cells advance by distance, so the average step rate is right, but within a cell hold the planted foot
  slides ~0.2 m (flipbook limit); the Sikh ranks march in step per rank (offset by a cell) and look regimented; the
  halted Japanese / Russians only breathe and the 3 look-ups; B3 pops from s000 into the ga cycle (no fade into walks).

## Round 2 (Dec 2, coordinator review): outputs suffixed `_r2`
1. CH9-1: 35 mm from x -11, z 1.9 (was 24 mm from x -16, z 2.2), crab y +4.0 -> +2.0, lens shift +0.07: the barricade
   group is ~25-30 % of frame height. Paving: worn-stone tone patches, cracks, grass along the 0.24 m joints, dust drifts
   at the parapet feet; a dropped canteen and a campaign hat at the lower edge.
2. CH9-2: 35 mm, looking due north (yaw 0 -> 3 deg), one ease f0-f112 then a creep, tilt -9 -> -11: lands on the
   legation porch with its lit windows in the lower third, the bare flagpole, the roof field leading to a new Imperial
   City wall (red, yellow-tiled cap, y -560) with yellow hall roofs behind, dusk sky on top. Marine moved to (-6.25, -4.92)
   (3.6 m, lower-left). The north roof field now stops at the Imperial wall.
3. CH9-3: every Sikh / British marcher 1-4 frames off his rank's step (random sign), spacing jitter +-0.28 m along,
   +-0.16 m across, lanes slightly converging. Step rate is still distance / measured stride (speed = stride x cycle
   rate). Road: noise-toned dirt, seven wandering ruts, hollows, 220 stones; moat: drifting stretched ripple bands and
   a noise tint (animated); ~2x reeds near the camera.
4. B3 (and any pose -> walk change): the 4-frame cross-fade now applies into walks too.
5. Smoke: the puff plumes are gone; each column is 3 soft ribbons turned to the lens, narrow at the fire and widening /
   fading with height, sheared north-east more the higher they go, with a travelling sway (shape keys, 6-frame steps).
6. CH9-4 unchanged except the smoke.
Round 2 renders (16 samples): w1 168 s, w2 92, w3 230, w4 222. `ch9_w1_r2` ... `ch9_w4_r2.mp4`, `ch9_animatic_r2.mp4`
(660 f), `ch9_contact_r2.jpg` in the previews folder, ffprobe-checked; frames deleted. Not done: the optional CH9-4
pennants reaching the traverse (they would cross the open ramp gap with nothing to hide the staff's foot).
Still weak: in-cell foot slide (~0.2 m, flipbook limit); CH9-2's Western-building roof is a broad plain plane.
