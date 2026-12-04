# Ep 3 ch 15 opener: Balangiga, 2018, evening (progress log)

Slot: `C:\15minhistory_renders\ep3\previews\cut\ep3_roughcut_v5_shots.csv` row 171 (15:39.73, 6.38 s, the slate "MISSING ch 15
opener"). VO: "So let's go back to the question. How did the United States end up at war with the people who'd fought
beside it?" Frames: `tests/ep3_preview/ch15/` (C:, git-ignored). Clip: `C:\15minhistory_renders\ep3\previews\ch15\`.
Nothing committed. Never D:.

## Files
- `balangiga_ch15.py` (new): exec'd by `balangiga.py` at the ch 10 point when `CH15=1`. The dressing, people, lamps,
  tricycle, pigeons (`ch15_pigeons`) and the camera keys.
- `balangiga.py` edits, all behind `CH15` (the cold open renders unchanged): the `CH15` flag; `MOVES['ch15'] = 7.0`;
  `LOOKS['evening']` and `CLOUD['evening']`; the 2018 crowd, the officer's rope beats and the crowd poses skipped under
  CH15; the exec of `balangiga_ch15.py`; a `CH15` branch in the 3D pigeon section.
- Run (one Blender at a time):
  `CH15=1 ERA=2018 CAM=ch15 LOOK=evening CARDS=1 LOOK_V2=all blender -b --python render/utf8.py --python ep3/blender/look_v2.py
   --python render/cards_hook.py --python ep3/blender/balangiga.py -- tests/ep3_preview/ch15/r1 50 move`
  (50 %, 24 fps, motion blur, 32 samples, like the cold open previews). Then the mp4 is made with ffmpeg from
  `r1/2018_ch15/%04d.png` (libx264, yuv420p, crf 18).
- Overrides for tuning: `CH15_GAP` (frame spacing, 2.4), `CH15_YAW` (90), `C15_0/C15_1/A15_0/A15_1` (camera/aim start and
  end), `L15_0/L15_1` (30 -> 33 mm), `FSTOP` (4.5), `LW_AT/LW_CELL/LW_FLIP` (the woman), `TUBE_E/TUBE_W` (court lamps),
  `TRI_Y0/TRI_Y1` (tricycle path).

## Dec 3 log
- The shot: the cold open's 2018 covered court, the crowd gone. Low in the aisle between the two blocks of empty monobloc
  chairs, a slow push (x -15 -> -9.7, 5.3 m in 7 s) with a gentle rise (1.35 -> 1.6 m), 30 -> 33 mm, toward the three
  bells hanging still in three matching hardwood frames, the smallest (the one rung, b1895) in the middle in the cold
  open's frame, b1853 left, b1889 right. Beyond, the rebuilt church facade and tower in the last low sun.
- Staging decisions:
  - FACTS B5: in Dec 2018 the bells were shown in the church compound and NOT rehung in the tower (awaiting repair). So
    they hang under the court roof here (the brief's "belfry ... under the roof" read as the court roof); the tower beyond
    stands empty.
  - All three frames are turned 90 deg (beam across the aisle) so the bells are seen face-on between the posts. The cold
    open's frame is the same model, but it was rung from the side; here it is turned for display (from the aisle at 0 deg
    the near post hid the bell). The hero's lever now points away from the lens; its rope hangs slack behind, the tail
    coiled on the concrete.
  - The "after": a few chairs pulled out and askew near the bells, a stack of five by the right frame, dropped paper
    programs, a water bottle on its side. The cold open's parked tricycle is removed (it sat behind the oldest bell's
    lip as a red stripe); a different one (blue and yellow, headlamp on) passes on the road beyond, left to right, 0.6-6.9 s.
  - People: one woman (ph18_woman pc3, mirrored) reaching out to touch the oldest bell (B5: residents tried to touch
    them); one man (ph18_man tb2) far off by the tower, his back to us. Pigeons: two perched on the frames' crossbeams
    (idle), three on the truss chords (out of frame), two flying home high across the sky.
  - Look `evening`: sun from the west-south-west at ~10 deg, orange (it lights the west-facing facade; the arched court
    roof throws a curved shadow across it), sky #6a7d9e -> #eeb27f, lavender fill. Court lamps (cool tubes under the
    lower chords) just on, subtle. `bell_rim` and `court_bounce` turned down and warmed.
- Tests (scratch): t1 (frames along the aisle: the posts hid the bells) -> t2 (turned 90 deg, spacing 2.4) -> t3 (look
  warmer, end wider, woman moved, beam pigeons) -> t4 (woman's hand on the bell, rope moved back) -> r1.
- r1 DONE (50 %, 24 fps, motion blur, 32 samples): 168 frames, ~0.84 s/frame. Frames kept in
  `tests/ep3_preview/ch15/r1/2018_ch15/`. `C:\15minhistory_renders\ep3\previews\ch15\ch15_open_r1.mp4` (960x540, 24 fps,
  7.00 s; ffprobe OK; head 0.3 s = frames 0-6, the slate's 6.38 s starts at frame 7) and the strip
  `ch15_open_r1_strip.jpg` (f0, 7, 42, 84, 126, 160, 167). Frame-diff scan: mean 1.31, max 2.35 (no pops).
- Ambience: `C:\15minhistorystyle\projects\American_Imperialism\ep3\sfx\bal2018_evening_loop.wav` (new LIB entry in
  `tools/sfx_gen3.py`; 26 s loop, -30.4 LUFS; birds settling, swifts, breeze ticking the metal roof, a far tricycle,
  one far dog, faint voices). Not auditioned. Alternatives already in the library: `paddy_frogs_evening_loop` low +
  `tropic_breeze_loop`. Level-match by LUFS and duck under the VO (music-mix rules).

## Still weak
- The chairs are flat saturated red/blue blocks (the cold open's chairs, unchanged); in the first 2 s they fill the lower
  third. A desaturating pass or a lower camera start would calm them.
- The passing tricycle crosses directly behind the bells (behind the right bell ~f84, the left one ~f126): small, but it
  pulls the eye through the bells. Move its path lower on the road or time it to cross during the gaps.
- The woman's pc3 is a generic reach (not drawn as a hand resting on bronze); the man by the tower is ~20 px.
- The court lamps are out of frame (only their light shows); the "evening" is carried by the sun and sky alone.
- The hero bell sits in roof shade against the dark church door: it reads, but less than the sunlit side bells.
- Not a true belfry: the bells hang under the court roof (B5); the empty tower beyond is not called out.

## Round 2 (Dec 3, Ellis via the coordinator: "same sprite and lighting and texture passes as everything else")
Structure kept (push up the aisle, three bells, the woman at the oldest bell, the man). r1 already ran the series kit
(look.py finish: facets, bevels, contact shadows, GTAO; `LOOK_V2=all`: cardlight, levels, rim, contact blobs, grade; the
cards hook + card_extras). r2 adds what the scene itself was missing:
- **Dusk:** `LOOKS['evening']` re-tuned: sun ~8 deg (at 5 deg the western hills hid it and the facade went flat grey),
  deep orange (1.0, 0.5, 0.24), sky #485a82 -> #ee9a5e, fill #5f6690 at 0.55; evening clouds pink-lavender.
- **Court lamps (balangiga_ch15.py `pendant`):** green-enamel dome pendants on cords from the lower chords, warm bulbs
  (emission 40) + a warm spot each (260 W; the middle one x1.45 so the smallest bell reads as strongly as the sunlit
  two). Three hang at 3.95 m over the bells (in frame at the top to the end), four at 6 m over the chairs. The cool tubes
  are gone. Bloom on (0.9 / 0.06 / 5, ch 4-5's values). bell_rim 8 W, court_bounce 14 W warm.
- **Haze:** a local volume box under the roof only (density 0.018, anisotropy 0.45; the belfry's local-volume approach),
  lamps' volume factor 1.6, sun 0.6. `NOVOL=1` skips.
- **Surfaces (per-object material copies, so the cold open's shared materials are untouched):** plaster (blotch tone,
  soft vertical water streaks, the bottom 1.7 m grimed brown) on the 1920s facade, the tower, the old church and the
  convent; concrete blotches and aisle scuffs on the court slab; wood grain on the frames (posts vertical, beam and feet
  along y, split by height) and the headstocks; monobloc plastic on the chairs (saturation 0.72, value 0.92, faded or
  newer chairs, a satin sheen, patchy dust on the seats). `CHAIR_SAT` overrides.
- **Sprites:** the woman moved to (-2.58, 1.8) so the drawn hand of pc3 (mirrored) lands on the lower waist of the
  oldest bell for the whole push (the card sits just in front of the lip, so there is little parallax). No cell in the
  ph18 sets has a hand resting flat on bronze (pc3 / ph18_man pb3 are "reaching out to touch"): a Flow pose is needed for
  a true touch (ph18_woman, 3/4 back, palm flat on a bell at shoulder height). The man moved from the tower (~20 px) to
  the court's east edge at (2.2, -5.4), his back to us, looking at the church: ~80 px at the start, ~110 px at the end,
  always clear of the right frame. ph18 sets are the Ep 3 7-7.5-head cut.
- **Tricycle:** now pulls away off frame left in the first ~2.5 s on the road at y > 12.5 (clear of the left frame for
  the whole push); it never passes behind a bell.
- r2 DONE: 168 frames, ~1.4 s/frame (the volume and lamps). `ch15_open_r2.mp4` (960x540, 24 fps, 7.00 s, head 0.3 s),
  `ch15_open_r2_strip.jpg`, `ch15_open_r2_compare.jpg` (r1 f160 | r2 f160 | crowd2018_r5 | bell2018_r5 | ch45_cs2).
  Frame-diff scan: mean 1.24, max 2.22 (no pops).

## Still weak (r2)
- Detail level is the cold open's 2018 set: plain massing on the facade and houses; ch 4-5's plated hull (rivets,
  streaks, seams) is denser. A next pass could add facade trim details, signage or a tarpaulin, cables on the poles.
- The cards are smaller in frame than in crowd2018 (where the crowd fills the foreground), so the card treatment
  (rim, thickness) shows less. The woman's touch is placement on a reach cell, not a drawn resting hand (Flow pose).
- The pendant domes at the top edge bloom over the rose window at the end; the middle lamp's pool on the floor under the
  hero frame is the brightest patch in the lower frame.
- Palm shadows on the convent and lower facade read as smudgy soft blotches in the low sun.
- The chairs still fill the lower third in the first 2 s (muted now).

## Round 3 (Dec 3): the woman's true touch
Flow sheet `sprite_ph18_woman_T1_r8.jpg` cut into `c_ph18_woman` pt1 (right palm flat out, upright) and pt2 (both palms
flat, leaning in, head bowed) by `ep3/tools/woman_touch_r8.py` (log: `ep3/tools/NOTES_sprites.md` round 8 and the style
project's `ep3/scenes/TOPUPS_R8_LOG.md`). Palm points in set.json `palm`.
- **Card:** the woman is now a LOCKED Fig card (ch1011_kit, exec'd by balangiga_ch15.py: the hook's card material with
  the 'sprite' node, so look_v2's card nodes install), mirrored (she reaches screen-left), a 0.15 % breath only.
  Cells: pt1 from the head, then pt2 from frame 62 (2.6 s, between "go back to the question." and "How did ...") with a
  2-frame cross-fade (`T_LEAN`; `TOUCH_PT1=0` = pt2 throughout).
- **Solve (printed every build):** the contact point is the bronze of the oldest bell (ray cast from the mid-push camera)
  at the height where pt2's palms land with her soles on the slab (z 1.48, the waist). The card's yaw and the point
  across the face are grid-searched so BOTH pt2 palms sit at the same depth off the bronze (side -0.10 m, yaw
  tangent + 3 deg: worst palm error 0.0095 m). Rounds: t7 (card square to the lens axis: the two palms 6 cm apart in
  depth) -> t8 (card facing the lens from the contact: her back hid most of the bell) -> t9 (aisle-side flank, card
  tangent: the far palm 4 cm off the curve) -> t10 (solved: both on, but the card cut through the flared sound bow and
  lip below the palms, so the bronze was drawn over her arms and shoulders) -> t11 (the card moved out along the normal
  until it clears the widest bronze below the palms: radius 0.294 at the palms, 0.395 at the lip, out 0.113 m).
- **Contact, as seen:** in 3D the palms now stand 13-16 cm proud of the waist (they are in front of the lip line), but
  they are drawn on the bronze and from this camera path the palm-vs-bronze screen drift over the whole push is 0.33 px
  (pt1) and 1.21 / 1.35 px (pt2's two palms) at 960 wide: no visible slide, never sunk, never off the bell (276 / 276
  palm-frames over the bronze). A soft dark disc on the bronze just behind and below each palm (`touch_sh_*`, switched
  with the pose) darkens the metal round the hands.
- Hand close-ups: `C:\15minhistory_renders\ep3\previews\ch15\ch15_open_r3_hands.jpg`.
- r3 DONE (50 %, 24 fps, motion blur, r2 look): 168 frames. `C:\15minhistory_renders\ep3\previews\ch15\ch15_open_r3.mp4`
  (960x540, 24 fps, 7.00 s, head 0.3 s), `ch15_open_r3_strip.jpg` (f0, 7, 42, 62, 84, 126, 167), `ch15_open_r3_hands.jpg`
  (f20 pt1, f64 pt2 just after the lean, f160 pt2). Frame-diff scan mean 1.24, max 2.22 (no pops). Frames kept in
  `tests/ep3_preview/ch15/r3/2018_ch15/`.

## Still weak (r3)
- The 2-frame cross-fade (f62-63) shows the hashed-alpha stipple of a half-transparent card for those two frames.
- The locked card is seen ~35 deg off square (tangent to the bronze), so she reads a little narrow; her bowed head and
  the far hand overlap the bell's right shoulder.
- In 3D the palms stand off the waist (the price of clearing the lip); this only matters if a later camera moves round her.
- Everything else as r2 (detail level, pendant bloom, palm shadows on the convent).
