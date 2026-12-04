# Pose guides for Flow: build log

Nov 29, 2026. Nothing committed.

## What and where
- Script: `ep3/tools/pose_guides.py`.
  - Render: `blender -b --factory-startup -P ep3/tools/pose_guides.py` (about 4 s).
  - Contact sheet and overlay check: `python ep3/tools/pose_guides.py --sheet`. Set `POSE_CHECK_DIR=<dir>` to put
    the `_check/*_overlay.png` files outside the output folder.
- Output: `C:\15minhistorystyle\projects\American_Imperialism\flow_templates\pose_guides\`. It holds `PG_<view>_<a|b>.png`
  (front, q_front, profile, q_back, back), `PG_TURN_a/b.png`, `PG_SIT_a.png`, `_contact.jpg` and `README.md` (the
  colour code, frame order and the paste-ready Flow prompt).

## How it is built
- **Mannequin:** primitives (capsule limbs, separate thigh/shin/foot and upper arm/forearm/hand, pelvis, waist,
  chest, neck, egg head). The face cue is a nose bump plus two small eyes. It is 1.77 m tall, about 7.1 heads.
  - The FK rig is made of empties. Joint angles come from `WALK`, a table of 3 frames; frames 4-6 mirror it by
    swapping sides.
  - The trailing ankle (push-off) is solved by a scan so the toe touches the ground. The foot's lowest point isn't
    monotonic in the ankle angle, so bisection failed.
  - The head bob comes from grounding (lowest vertex at z = 0). Head top is about 1.73 m at contact, 1.71 at down
    and 1.77 at passing.
- **Colours:** body 140 grey. Right limbs 70, left limbs 210, toe cap 25, outline 45. Workbench render: FLAT light,
  object colour, object outline, 32x AA, Standard view transform.
- **Exact green:** Workbench never writes an exact #00FF00 background. It comes out as (8,255,8), or (2,255,2) at
  low AA. Alpha also comes out at about 1/255 in the background and 254/255 on solid areas. So the script renders
  RGBA, snaps alpha below 3 or above 252 (out of 255), composites over pure green with numpy, and writes the PNG
  with zlib. Checked: the background is exactly (0,255,0).
- **Layout:** the template is 1920x1080, scaled to 1376x768. That gives box centres x 231.5 / 687.6 / 1144.2 and a
  ground line at y 689.8. A standing figure is 80 % of the box height (552 px, 314.5 px/m). The camera is ortho and
  world z = 0 lands on the ground line. The overlays confirm everything is inside the boxes and on the line.
- **Camera tilt:** front, q_front, q_back and back look down 10 degrees, still ortho. In a level ortho front view
  both feet sit on the same image line, and you can't tell which leg is forward. The profile stays level.
  - In the tilted views, each figure is slid in depth so the floor point under the pelvis is on the ground line.
    The near foot ends up up to about 23 px below the line.
  - Grounding the lowest foot on the line was tried first. It broke the bob in the back views, where the near foot
    is the trailing one.
- **Seated (SIT_a):** camera tilted 8 degrees, the mid-point of the feet on the line, hands resting near the knees.

## Checks done (by eye and from the log)
- The log prints "R-ankle ahead of L" for every walk frame: frames 1-3 are negative (left leg ahead) and frames 4-6
  positive in all 5 views. By eye: the dark leg is back in frame 1 and forward in frame 4 in every view.
- Profile: the far (left, light) limbs read behind the near dark ones. The passing frames show the far foot and
  knee clear of the near leg. There was no need to offset the far limb sideways.
- Nothing is clipped. All figures sit inside their boxes, with at least 12 px of margin under the lowest foot.

## Fixed on the way
- The foot `scale` was applied on the wrong local axis. That shortened the foot and left the right toe cap sticking
  out 3 cm, so the two contact frames weren't symmetric.
- Equal-radius spheres at the knee and elbow z-fought and drew hatched outline marks. The shin and forearm top
  radii are now slightly smaller.
- At first the nose was too dark and read as an open mouth in the front view. It is lighter now.

## Open / uncertain
- Front and back walks are still subtle by nature: with the stride along the lens, only foot height, the toe cap
  and foreshortening show which leg leads. Flow may still slip on those. Profile and 3/4 read clearly.
- No guide has been tried in Flow yet.

---

## v3 guide library (Dec 1, 2026)

For facing v3 (`ep3/scenes/FACINGS_V3.md`). Nothing committed.

- **Run:** `blender -b --factory-startup -P ep3/tools/pose_guides.py -- v3 [PG_P_point PG_T1 ...]` (v3 is the
  default; name prefixes filter the jobs). `-- v2` re-renders the Nov 29 files; v3 never writes them (checked: their
  timestamps are still Nov 29). Contact sheet + box check: `python ep3/tools/pose_guides.py --sheet` (v3 names,
  writes `_contact_v3.jpg`, prints `**OUTSIDE boxN**` for any figure that leaves its template box).
  `POSE_OUT_DIR` overrides the output folder. Full v3 render about 1 min.
- **Outputs (45):** `PG_T1/T2/T3` (0/22.5/45, 67.5/90/112.5, 135/157.5/180), `PG_P_<pose>_a` (0, 45, 90) and `_b`
  (135, 180, 22.5) for 19 poses, `PG_W22_a/W67_a/W112_a/W157_a` (walk frames 1-3). Bearing = yaw + 180 in the
  rig (bearing 0 faces the camera, 90 = profile facing image-right).
- **Proportions:** v3 rigs use a 0.9x head (`HEAD_V3`): 1.747 m tall, head 0.225 m crown-to-chin = **7.76 heads**
  (7.1 to the narrowest point of the neck). v2 was 7.1 / 6.6. Figures are drawn at 73 % of the box (v2: 80 %) so
  raised arms, the hat and the sign fit under the box top.
- **New rig pieces:** `pose_rig` takes optional `pelvis_z`, `head_pitch`, `neck_pitch`, `head_yaw` (defaults keep
  v2 identical). `arm_ik` = analytic two-bone IK that puts the HAND CENTRE at a target in the figure's frame with
  an elbow pole, iterated for the hand offset; it logs a miss over 1.5 cm. Props (`add_props`): box, ellipsoid,
  cylinder, hat, rifle (stick + stock, optional butt on floor), shovel (handle, grip, blade), box seat (top under the
  pelvis, bottom on the floor). Props are slate blue-grey (105,120,150) with the same outline.
- **Per-slot render:** each slot renders alone (render border) on its own camera: tilted 10 degrees, level only at
  bearing 90. The three RGBA renders are merged by max alpha, then composited on exact #00FF00 as before.
  Standing/pose figures are slid in depth so the middle of whatever touches the floor is on the ground line; walks
  still use the pelvis (same as v2).
- **Checks:** every figure inside its box (script check, 0 failures); background exact (0,255,0) (only the usual
  anti-aliased edge pixels differ, as in v2). Contact sheet looked at in full.

### Fixed on the way
- `point` at bearing 45 pointed straight down the lens and vanished: raised the arm a little above shoulder height
  so it still reads foreshortened.
- `rope_pull` first read as a javelin/sword swing and its rope ran out of the box top at 135/180 (the tilt lifts far
  points). Now the hands are in front of the face, the rope runs forward-up and a tail hangs down in front.
- `shoulder_load` sack first read as a flat plate over the head; now smaller and lower, resting on the shoulder.
- `shovel` overflowed the box in profile and the top arm flapped up: lowered the pelvis (knees bent), shortened the
  shaft, elbow pole back.
- `read` raised to chest height, head bowed more; `look_up` head tilted more (it barely showed at 10 degrees tilt).

### Still weak
- `rifle_shoulder` front/back views show the rifle nearly vertical beside the head; profile and 3/4 read best.
- `applaud` and `hands_behind` hide the hands at some bearings (back / front respectively): inherent.
- `sit_chair` at 180: the seat hides the legs (correct, but nothing for Flow to copy there).

### Process note
- One render was started while another agent's Blender was running (my `tasklist` check was chained with `||`
  and did not block). All later runs went through a wait loop (`scratchpad/runblender.sh`: sleep 30 until no
  blender.exe).

### Flow upload
- Uploaded all 45 PNGs (3 calls) into the new collection **`EP3 · Pose guides v3`** in project EP3 · Cold Open.
  The asset-search names are the file names with `.png` (e.g. `PG_P_point_a.png`); all 45 confirmed in the
  "Search assets" list. Listed in `flow_templates/pose_guides/GUIDES_READY.md`.
