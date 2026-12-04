# Ep 3 ch 10-11: Balangiga Sept 1901 + Batangas Dec 1901 (progress log)

Contract: `C:\15minhistorystyle\projects\American_Imperialism\ep3\scenes\ch1011_BUILDSPEC.md` (+ ch12_BUILDSPEC.md section 5
for the crack). Frames: `tests/ep3_preview/ch1011/` (git-ignored). mp4s: `C:\15minhistory_renders\ep3\previews\ch1011\`.
Nothing committed. Never D:.

## Files
- `balangiga.py` (edited, every change behind `CH10=1`): CAM10 names, frame counts (+48 handles; crackR 245 on ch 12's
  clock), LOOK `hot`, b1895 kept hanging in the east arch for lower10/crackR, breakfast soldiers skipped in the hot look,
  B4 swing pull solved so the first strike lands on local 232, look-up beats 240/260, two men still at 244/250, hut
  birds lift at 236, belfry volume on for lower10/crackR, the exec hook, ch10 output names.
- `balangiga_ch10.py` ch 10 dressing, cameras (per-frame keys on rig + aim), cards, ropes, the crack solve + contract print.
- `ch1011_kit.py` shared kit: Fig cards (one object per drawing, keyed per frame, pixel -> world), walk picker from the
  distance walked, puffs, smoke threads, fires, gulls; `carabao_model` / `carabao_walk` (2-segment IK legs driven by
  distance: planted hooves), `cart3d` / `cart_drive` (wheel angle = distance / R), `sibley`, `leanto`.
- `batangas.py` the Batangas town edge (Z1-Z3), `ch1011_edit.py`, `animatic_ch1011.py`.
- Run (one Blender at a time; the wrapper waits): `$SCRATCH/run10.sh bal|bat <CAM> still|move [FRAMES=..]` =
  `ERA=.. LOOK=.. CH10=1 CARDS=1 LOOK_V2=all CAM=<cam> blender -b --python render/utf8.py --python ep3/blender/look_v2.py
   --python render/cards_hook.py --python ep3/blender/balangiga.py -- tests/ep3_preview/ch1011 50 move`

## Log
- Dec 2: read the spec, BUILD_BRIEF, ch12 NOTES/contract, balangiga NOTES. Built kit, balangiga_ch10, hooks.
- Crack decision: ch 12's section 5 contract governs crackR (pitch 12, 245 frames on ch 12's clock, lip 55 - 17 x
  descent(T), axis at x 422 = mirror of 634, lip 317 px), not ch1011 spec 3 B7x (15 deg, 192 frames, 55 -> 30 %), because
  the two halves must mirror frame for frame. Camera height BF + 1.55 (a compromise: the hauler's hat near the top as in
  crackL needs the lens near head height; the bell's 0.71 m mouth needs the lens 4.2 m from it).
- W (the man at the opening) not built: no purposeful pose, and ch 12 says no one at the opening.
- Stills round 1 (`tests/ep3_preview/ch1011/stills/r1/`, `contact_ch10_r1.jpg`, `contact_ch11_r1.jpg`) + fix round
  (`stills/contact_r2.jpg`, `crackR_r2.jpg`, `mirror_test.jpg`, `match_B4.jpg`). Fixes: the belfry volume washed the
  crack peach-grey (VOLD 0.004, SHAFTD 0.05 for lower10 / crackR); the opening showed the tower's solid stone core
  (black cap at BF - 0.47 + a faint slit, the grey shaft spot re-aimed off it); the swing sign (mirror); the block lowered
  to BF + 2.0 in crackR only (falls 38 / 25 on screen vs crackL 38 / 27; B7 keeps BF + 2.6); forest edge rebuilt (near
  corridor cleared of the belt trees, edge band 118-250 m, runners 46-48 px); sweep street a raised box (the square's
  grass showed through); B3 S2 moved to the left (the credit card's lower right third), the watcher to 2.2 m (pl1:
  hands on hips, rifle slung); B2 pitched up 12.5 deg (flag in frame); after10 post thinner, nearer the edge; Z2 camera x
  0.15 and the cart re-timed so the carabao's flank is behind the paper at local ~63; Z3 nothing within 7-12 m of the
  lens, the woman darker (pd sick-child cells, tint 0.22), rim fire 12 W, 0.9 m/s; beach hulls lighter.
- **Crack contract (crackR, printed every build):** T 0 / 2.84 / 5.7 / 7.7: lip width 317 / 315 / 314 / 315 px (317),
  axis x 422 / 424 / 428 / 418 (mirror of crackL 636 / 632 / 625 / 644: within 6 px), lip y 55.0 / 46.5 / 38.0 / 35.8 %
  (crackL 54.8 / 46.1 / 37.5 / 35.2: within 7 px), falls on screen 38.2 / 25.4 deg (crackL 38.2 / 27.3), A body 19 % of
  960 from the outer edge (17), A fists 79.4 % (80), A hat 85.3 % (89). **Fails:** the opening's near edge sits at
  15.9 % of frame height (crackL 38.3 %) and the lip never sinks below the floor in the crack (it stops ~0.33 m above
  the opening): with a 0.71 m bell the lens must be 4.1 m from it, and at the head height that puts the hat near the
  top as crackL does, the floor falls low in the frame. Mirror overlay `stills/mirror_test.jpg`.
- **B4 match:** frame 250 vs the ch 1 breakfast at its cup-lowered beat (breakfast_r5.mp4 frame 88): flag, hut, tables,
  tower and soldiers coincide within ~1 % (`stills/match_B4.jpg`).
- B2 mid composition: T1 7.7-41.4 %, T2 51.6-78.8 %, flagpole 53.9 %, belfry 64.6 %, G1 20.3 %, G2 46.7 %; 155 seated cards
  (spec 95-110: the oval is denser), 0 front cells within 6 m.
- B5: runners 46-48 px tall at full HD at 150 m (spec 75-95 m would make them ~90 px at 85 mm: distance moved to meet
  the < 60 px check).

## Motion previews (Dec 2, 50 %, 24 fps, motion blur, handles included)
- mp4s (all ffprobe'd) in `C:\15minhistory_renders\ep3\previews\ch1011\`: ch1011_<cam>.mp4 x 12 (crackR 528 x 540),
  `ch10_animatic.mp4` (57.2 s, 1372 fr: B1a-B5, 5 s black, B6, B7 with the ch 10 VO from 15.50 s),
  `ch11_animatic.mp4` (25.3 s, 608 fr: Z1-Z3 with the ch 11 VO from 20.90 s), sheets + mirror/match overlays. Frame
  folders deleted after the check (stills kept in tests/ep3_preview/ch1011/stills).
- Render time per shot (build + frames): crackR 265 s (245 fr), lower10 248 (198), tents10 206 (241, 150 cards),
  pass 147 (251), line 194 (239), dusk 274 (262, 125 cards, 32 fire lights), sweep10 152 (194), beach10 124 (217),
  arrive10 152 (175), forest10 115 (107), after10 94 (156), breakfast10 379 (348). ~0.5-1.1 s/frame; ~40 min a full pass.
- Bug found in motion: allentown_kit MB.build set material indices after me.validate() (which drops degenerate faces), so
  every face after a dropped one took the wrong colour (the B3 street came out banana-green, the Z1 posts brown).
  ch1011_kit overrides KB.build (indices first). Re-rendered sweep10, pass, line, dusk, lower10.
- Frame-diff scans: no pops in crackR, lower10, tents10, beach10, arrive10, forest10, breakfast10; after10 spikes at
  128-137 = the smoke veil (intended). crackR fist strip every 12th frame (`crackR_fists.jpg`): the fall ends in A's
  drawn fist on every frame; the drawn tail between his hands is the drawing's.
- Z1 last frame / Z3 first frame overlay (`match_Z1Z3.jpg`): posts, hut and palms coincide (Z3 uses 35 mm at Z1's end
  position: the spec's 50 mm cannot match a 35 mm frame).

## Motion problems left (not fixed)
- Single-cell bodies: haulers lean only (no hand-over-hand); sweepers S2/S3/S5 rock on one drawing (S1 uses the pd
  3-frame sweep, S4 the pe pair); the coils do not lose a turn.
- Z1: the walking groups and the footpath women stay at/near the left edge (most of the road traffic is out of the 35 mm
  frame); the hero cart is out of frame in Z1 (spec: 18-25 m west).
- Z2: the woman's 3-frame skirt walk (ea 1-2-3-2) is visible mid-distance after the rack; walker feet not overlay-checked
  frame by frame (stride constants are estimates per set).
- Z3: the zone still reads sparse from this lens (shelters pushed 9 m off the lens path so they stop filling the frame);
  the haze layer barely reads; the woman (pd, sick child) is lit by a warm rim and is not fully soft at 50 %.
- B2: at 0.9 m with the flag in frame the held men are a band across the bottom quarter; seated heads ~ belt height OK.
  The pb6 / pb5 foreground cards exit left / enter right (the spec's directions are the reverse of the truck's parallax).
- B5: reads as a tree line across the frame more than "forest left, clearing right"; runners 46-48 px, easy to miss.
- B6: convent roof partly still red; the charred post is a dark bar for ~2 s at the right edge.
- B7: the near hauler B is not soft (focus on the bell at ~3.8 m, B at ~2.9 m, f/2.8 at 50 %); the church nave roof
  through the north arch is a flat dark-red slab; W (the man at the opening) not built.
- B1a: the palm-crown wipe covers ~half the frame for the last ~1 s; gulls tiny.
- crackR vs ch 12: the opening's near edge is at 15.9 % (crackL 38.3 %) and the lip never sinks below the floor (stops
  ~0.33 m above it); B's fall reads 25 deg vs crackL's 27.

## Round 2 (Dec 2, coordinator review of round 1)
1. B5 forest rebuilt: edge just right of centre (`edge_v`), near trees only at the left edge, varied kinds (broadleaf
   clumps in 7 greens, flat-crowned emergents, palms, bamboo), a lower bluer far wall at 270-420 m, the clearing a warm
   sunlit patchwork with stumps, 4 mist sheets (55 / 95 / 140 / 205 m) drifting at different speeds, a dark frond 1.3 m
   from the lens at the right edge.
2. B6: every red tile / brick material sooted by colour (round 1 missed the re-linked ones); soot doubled + dark soot
   fans over the door, windows and rose; smoke darker (#3e3a37, alpha 0.6), lower (5-9 m), leaning and drifting; low smoke
   sheets across the plaza; ash patches, charred sticks and debris over the plaza; flag emission off (it sits in the grey
   light); the charred post removed: the soft foreground is a fallen charred beam and an ash / burned-thatch drift low in
   the lower right corner.
3. Z3: the zone carts have spoked wheels with a felloe and a pale worn tyre that takes the firelight; carts kept >= 12 m
   from the lens path and north of the road (the big disc in round 1 is gone).
4. Z1: lens closer and lower ((0.17, -8.8, 0.75) -> (2.17, -8.6), level +1 deg; the opening post is now (0, -8)); the
   people at the road are ~44 % of frame height (was 26 %). Z3 starts on Z1's new end (same 35 mm).
5. B1b: a banca drawn up on the sand beside the sentry (hull, gunwale, booms and floats), two ragged foam bands at the
   waterline (moving in and out), a line of footprints to where he stands.
6. crackR: lens lowered to BF + 1.15, the block BF + 1.95, A and B placed on bearings from the lens (A 10.5 deg right at
   <= 5.6 m, against the east wall; B 17.5 deg at 4 m); the opening's shaft and cap now unlit black. Contract: lip width
   314-317, axis 416-431 (mirror within 9 px), lip y 55.0 / 46.5 / 38.1 / 35.8 %, near edge 33 % (crackL 38.3), the lip
   sinks below the floor from the third pay (z -0.03 at T 5.7), falls 40.0 / 23.4 deg (crackL 38.2 / 27.3: B 3.9 deg
   off). Cost: A's fists now at 94 % and his hat at the top edge (crackL 80 / 89 %): a lower lens puts the haulers high.
7. B2: lens at 1.75 m, pitch +1 deg: the seated men fill the lower third (the flag is off the top now); the two soft
   foreground cards moved to 2.5 m so they show.
8. B6 convent roof: see 2 (multiply 0.13).
9. Haulers alternate pf3n / pj1n (A) and pf1n / pj2n (B) (round 5 pay-out second phase, rope erased, fists in set.json),
   3-frame cross-fades, every 14 frames through the pays (crack) / 20 frames (B7), B 4 frames late; the fall ends in the
   fist of the drawing that shows. Sweepers: S1 / S3 pd (3 frames), S2 / S5 pe (2), S4 pf (3, from behind), drawings
   through each stroke, tip points per drawing.
- Unchanged shots (arrive10, breakfast10, pass) were decoded from their round 1 mp4s for the r2 animatics.
- Fixes found in the r2 motion check: the hauler cross-fades read as see-through ghosts (hashed, then blended alpha):
  now hard swaps on twos (xf 0), cut-out style. The opening still showed pale stone: the tower's sill slab sits right
  under the planks (BF - 0.5 .. BF - 0.09), not the cap at BF - 0.47; an unlit black cap now sits on the slab at BF -
  0.087 and the grey shaft volume is removed in the belfry shots: the bell sinks into a dark hole. The convent roof stayed
  maroon through the node route: red materials on the church / convent meshes are now swapped by slot for charcoal.
- r2 renders (s): crackR 289, lower10 298, forest10 159, after10 96, beach10 132, tents10 230, line 218, dusk 303,
  sweep10 ~150. mp4s `*_r2.mp4` + `ch10_animatic_r2.mp4` (57.2 s) / `ch11_animatic_r2.mp4` (25.3 s), ffprobe OK; frames
  deleted. arrive10, breakfast10, pass unchanged (decoded from round 1 for the animatics).
- Still weak after r2: crackR A's fists at 94 % and hat at the top edge, B's fall 23 deg (crackL 27), near edge 33 %
  (38); the hauler cell swaps pop (no in-between drawing); B5 still a tree wall across the middle with a clearing
  low right; Z3 zone still reads thin from the lens; B2 has lost the flag (lens lifted).
