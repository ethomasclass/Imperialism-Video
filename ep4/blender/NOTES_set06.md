# SET 6 log: Miraflores Locks, Aug 15, 1914 (ch 5) and Dec 31, 1999 (ch 12)

Spec: `<P>/ep4/scenes/set06_locks_BUILDSPEC.md`. Status / resume: `<P>/ep4/scenes/set06_STATUS.md`.

## Files
- `set06_locks.py` (one geography, `CAM` picks the shot, `DIR=down|up` the 1914 water direction; execs `set11_kit.py`
  for helpers, `surf`, `Card`, baking), `set06_edit.py` (timings, eras, animatic order), `animatic_set06.py`.
- Textures (Pillow): `ep4/tools/set06_textures.py` -> `assets/set06/` (Ancon hull + house, container hull, rivets,
  flags US 48 / US 50 / Panama).
- Sprites: `ep4/tools/cards_spec_ep4.py` entries `ep4_official1999`, `ep4_sailor1999`, `ep4_panama1999` (one Flow folder,
  three sets); `ep4/tools/set06_anchors.py` writes anchors + halyard `fist` points and sets `stand` = pa2 for the pull sets.
- Runners: `ep4/tools/set06.sh <cam> still|move [scale]` (waits for any blender.exe), `set06_stills.sh`,
  `set06_moves.sh` (encode, ffprobe, delete frames), `set06_contact.py`.
- Load order as SET 11: `render/utf8.py`, `ep3/blender/look_v2.py`, `render/cards_hook.py`, the scene; look_v2
  `cardlight levels rim contact grade key`, mood `day`.

## Build decisions
- Facts first: the Ancon was LOWERED at Miraflores (south-bound): default `DIR=down` (water -8 -> -11 in s06_01, a
  cheat of ~3 m in 6 s so it reads; the wet / algae band on the walls is revealed as it drops). s06_05 (ch 12) rises.
- s06_03 is shot from downstream (the approach wall top): the leaves swing away into their niches and reveal the
  Ancon's bow in the chamber (the spec's draft said "the Pacific reach opening behind"; the reveal is stronger).
- The 1999 flag change is staged at two staffs in front of the control house on the centre wall (spec Q2), at sunset,
  both flags moving at once (US down, Panama up). Camera looks WSW into the sun.
- No rope is drawn on P1 / P2: the 3D halyards (truck -> upper fist, truck -> flag head, flag foot -> lower fist) end at
  the recorded fist points (`Card.cell_px_world`).
- Haze: a camera-distance haze mix on every outdoor material (`hazed`), plus local volume boxes per shot for shafts.
- Water: dark teal, glossy (SSR on), a 4D-noise ripple bump and slow foam lanes keyed by W: distant, moving, never
  splashy.
- Smoke: three stretched volume blobs (noise x quadratic-sphere falloff, W animated) off the funnel top.

## Fact check (coordinator, Dec 4, script draft 2) and the change it made
- The U.S. flag came down on **Dec 30**; Panama's went up at **noon on Dec 31, 1999**. Built change: the 1999 era is
  relit from sunset to a high, clean noon (sun 58 / 182 / 5.2, deep blue zenith, hard shadows); s06_07 shows only
  Panama's flag going up (the U.S. staff bare beside it), backlit by the high sun (translucent cloth + a rim area
  light); s06_06 looks south-west down the chamber at noon. The sailor sprite (P1) is cut but unused.
- Proposal (not built): a Dec 30 sunset shot of the U.S. flag coming down (sailor P1), then the Dec 31 noon raising.
- Blender lock: the runner takes `C:/15minhistory_renders/ep4/BLENDER.lock` atomically (noclobber) and removes it on exit.

## Fact check (coordinator, Dec 4, script draft 2) and the change it made
- The U.S. flag came down on **Dec 30**; Panama's went up at **noon on Dec 31, 1999**. Built change: the 1999 era is
  relit from sunset to a high, clean noon (sun 58 / 182 / 5.2, deep blue zenith, hard shadows); s06_07 shows only
  Panama's flag going up (the U.S. staff bare beside it), backlit by the high sun (translucent cloth + a rim area
  light); s06_06 looks south-west down the chamber at noon. The sailor sprite (P1) is cut but unused.
- Proposal (not built): a Dec 30 sunset shot of the U.S. flag coming down (sailor P1), then the Dec 31 noon raising.
- Blender lock: the runner takes `C:/15minhistory_renders/ep4/BLENDER.lock` atomically (noclobber) and removes it on exit.

## Round 1 (Dec 7): first stills, the test-still fixes, pre-flight
Contacts in `C:\15minhistory_renders\ep4\previews\set06\`: `set06_contact_r0.jpg`, `r0b`, `r0c` (16 samples, working),
**`set06_contact_r1.jpg`** (32 samples, the round's sheet).
- **Test still fixes (the coordinator's three):**
  - *A mule blocks the Ancon:* s06_01 camera off the track to the coping edge (-43.75, -141.5, 1.6), forward mules 8 m
    ahead of the bow (`mule_lead=8`), target moved east: the mule frames the left, the bow fills the right.
  - *The bull-wheel pit fills the foreground:* the wheels sat on the towing tracks (pit x -52.9..-45.1 against the track
    at -45.5). Moved to x -52.5 (west) and 0.0 (centre); the camera is past the strut.
  - *The mule reads as a grey box:* `mule1914` rebuilt (the second definition in the file): a cab at each end with a
    window band and an arched overhanging roof, sloped noses and hoods, a low machinery deck with the windlass drum
    (red flanges, cable), red buffer beams, cream sill line and handrails, brass lamps, slate-blue paint so it cuts
    against the cream concrete. **This differs from the spec's "raised centre cab": the 1914 GE units had end cabs
    and a centre windlass. Built from memory of the opening-day photos; no reference image on disk.**
- `mule1999` rebuilt: tall end cabs with raked windscreens, a low deck with two capstan drums, yellow rails and
  buffers, blue band, beacons.
- Haze boxes: each is now 500 m wider every way and 0.4x the density (the box edge showed as a pale band in the sky).
- Clouds: lit and shaded layers were 1 m apart at 3 km (z-fight stripes); now 60 m.
- Lamp posts within 15 m of the lens are removed per shot.
- Cameras changed from the first code:
  - s06_02: the ship up-chamber (yc -5) so the track is clear of the wheel; 28 mm from east of the track, the bow behind.
  - s06_03: from the centre wall UPSTREAM of the gates (6.2, -130.6, 4.6), looking south-west over the turning bull
    wheel at the east leaf swinging into its recess, the west leaf and the Pacific reach beyond (the spec's row; the
    first code shot it from downstream). The Ancon is not in this shot; forward mules wait beside the bow (lead 2).
  - s06_04: on the centre approach wall edge (-9.9, -252, 1.5): the first camera was inside the bank. Onlookers on the
    wall near the lens.
  - s06_05: over the west wall (-62, -232, 15): the bank hid the chamber.
  - s06_06: from the centre approach wall (3.6, -184, 5.2), the Mitsubishi mule close, the box stack coming out behind.
    The hull sits low (sea level in the lower chamber), so only the stack and house show above the coping.
  - s06_07: the first camera was inside the control-house plinth. Now (3.4, 110.3, 0.85), tilting from the puller up
    to the truck; flag 3.0 x 2.0 m.
- **Colour script lines:** 1914: sun 38 / 115 / 4.2 / (1.0, 0.95, 0.86), sky #efe3c8 to #7fa7c9, haze box 0.0012-0.0014,
  target median 0.6, range 0.6+. pm (s06_05): sun 14 / 250 / 3.6 / (1.0, 0.80, 0.56). 1999: sun 58 / 182 / 5.2 / white,
  zenith #2f62a6.

### Pre-flight r1
- **A6 camera clearance** (m, first / last): 01 5.2 / 4.8; 02 4.1 / 4.1; 03 8.3 / 7.6; 04 6.1 / 4.8; 05 24 / 24;
  06 18.9 / 19.0; 07 6.4 / 11.1. All ok.
- **A orientation** (by eye on r1, no top-down render): mules face along their tracks; the Ancon's bow points south
  (down-canal) and the 1914 water falls; gates mitre upstream and open into the recesses; **Panama's flag reads
  correctly from the camera (hoist left: white with the blue star over blue; fly: red over white with the red star)**;
  only the Panama staff carries a flag, the U.S. staff is bare; 1999 is noon.
- **B silhouette:** judged on the stills, not on a black-on-white sheet. Both mules now read as locomotives; the Ancon
  reads (funnel, two masts, dress flags); the container ship reads by its stack.
- **C sprites:** no walkers in this set (the operator rides the mule). `official1999` head_fix 7.6; the P-only sets
  (`panama1999`) checked by eye on s06_07: normal proportions.
- **D values** (P2 / median / P98 / range, first frame): 01 0.14 / 0.63 / 0.81 / 0.67; 02 0.10 / 0.65 / 0.84 / 0.74;
  03 0.18 / 0.62 / 0.85 / 0.67; 04 0.22 / 0.69 / 0.84 / 0.63; 05 0.18 / 0.41 / 0.80 / 0.62; 06 0.18 / 0.56 / 0.93 /
  0.75; 07 0.18 / 0.46 / 1.00 / 0.82 (P98 clipped: the white of the flag and cloud); 07 last frame 0.45 (sky and flag only).
  Medians of 01-04 are 0.62-0.69, above the brief's 0.35-0.60 for day exteriors (cream concrete fills the frames).
- **E life:** 01 water falling, smoke, dress flags, gulls; 02 the mule rolling, operator; 03 leaves, bull wheel, strut,
  tenders; 04 the ship coming on, onlookers, gulls; 05 water rising, smoke; 06 the ship and mules; 07 the flag, the
  puller's hand-over-hand cells, the stack sliding past.
- **F environment:** varied ground no (plain coping and plain green hills); neighbours yes (control house, gates);
  path yes (tracks); people yes; more than one tree shape yes (palms, clumps) but sparse; three distance layers
  partly; designed sky yes. About 5 of 7.

### Still open after r1
- **Ellis has not answered:** Q1 rise or fall (built: the fact, `DIR=down`); Q2 the flag at the locks or at Balboa
  (built: the locks' centre wall); the two-shot 1999 (built: one shot, Panama's flag up at noon; no Dec 30 lowering).
- No reference image for either mule; the 1914 end-cab form contradicts the spec's wording.
- The hills are plain green shoulders with few trees; the concrete tops are large pale planes (s06_02, s06_03).
- s06_03 no longer shows the Ancon (the reveal from downstream was traded for the bull wheel).
- s06_04: the Ancon is small in frame at the start (130 m off).
- s06_06: the officials are small; the ship's hull is hidden in the chamber.
- s06_07: P98 clips at 1.0; at the end frame the flag is small against empty sky.
- Smoke is still volume blobs (not swapped to soft cards); it reads as a faint grey smudge.
- No top-down orientation render, silhouette sheet or motif crops were made.

### Motion r1 (Dec 7)
Seven clips in `C:\15minhistory_renders\ep4\previews\set06\` (`set06_s06_01..07.mp4`; ffprobe counts 192, 144, 156, 240,
168, 204, 204, all matching) and `set06_animatic_r1.mp4` (47.5 s). Frames deleted. Checked on six-frame strips per
clip, not frame by frame: no pops seen; the water falls in 01, the leaf swings and the wheel turns in 03, the flag
climbs and the stack slides in 07.
- Weak in motion: s06_04 (the 8 s hold) the Ancon advances only 9 m at 130 m, so it barely moves in frame; s06_06 the
  ship and mule move 7 m, the shot is nearly static; s06_02 the mule rolls only 1.2 m.

## Round r2 (Dec 12)

Review answered (verbatim, in priority order):
1. "Bare green hills: jungle masses and clumps, varied trees, cut-bank scars. Concrete is pale and empty: form lines, stains, joints, warmer and darker mid values, people working. Medians run too bright (0.62-0.69)."
2. "Little moves in s06_02, s06_04, s06_06: give each a clear motion (mule tows, water level visibly dropping, the Ancon lowering, the container ship gliding by with its hull visible)."
3. "s06_07: whites clip and it ends on empty sky with a small flag. Reframe so Panama's flag is large and fills the end frame with ship or hills behind it; the flag must rise through the shot."
4. "Check the 1914 towing locomotive against a reference photo from the web (public archives); the form was built from memory. Correct it if wrong."
Coordinator follow-up (mid-round): designed sky with layered cream cumulus (cloud behind the flag in 07); container hull
dressed so it reads as a ship; far ridges as forest-green hills into haze, not pale striped cliffs.

What changed (r2 code lives in set06_r2.py, set06_mules.py, set06_shots2.py, set06_kit.py; set06_locks.py execs
set06_r2.py unless R1=1, so r1 is still reproducible):
- Hills: fine-grid terrain with benches (three west, two east); 1914 cut faces red-ochre by slope, grass only in patches;
  canopy rings of lumps + emergents + palms + bushes (3+ tree shapes), 540-880 per shot after frustum cull; 1999 fully
  overgrown. Far ridges rebuilt as smooth canopy crests, forest green, hazed (pale low cumulus wall removed).
- Concrete: new node material (lift lines 1.83 m, boards 0.305 m, monolith joints 11 m, streaks, rust weeps under the
  bollards, damp band), warmer and darker (#a8977a faces, #b3a07f tops); edge dress (angle iron, chains, coils, boxes,
  timbers), work yard (sheds, lumber, barrels); 1914 workers from the existing sprites only.
- Sky: per-era zenith/horizon re-graded, cumulus cards from the landing kit (copied into set06_kit.py), clip_end 40 km.
- Mules: both rebuilt from photos (see sources). 1914 GE: 9.8 m, end cabs flat-roofed with two windows a side,
  round-topped hoods, dished underside, vertical-axis windlass on top centre, 4 wheels, grey, "U.S. 662". 1999
  Mitsubishi: centre raised cab, louvred hoods, end platforms with white rails, 8 wheels.
- Motion: 02 mule tows 5.6 m across the frame with the bow behind; 04 water falls 5.8 m (gauge board on the wall) with
  the Ancon; 06 ship at 2.5 m/s with the hull above the wall; 07 flag rises 4.3 -> 10.7 m while the camera cranes up.
- Container hull: plate seams and strakes, top-to-waterline falloff, rust weeps, draft-mark ladders (bow, midships,
  stern), ORIENT TRADER / MONROVIA / IMO, bulb.
- s06_07: re-aimed just west of north, ship pushed south out of frame, lens 35 -> 42 mm over the body; ends on a large
  Panama flag (blue star upper hoist, red star lower fly, unmirrored) over jungle with a cumulus behind it.
- Re-timed to words.json (see set06_edit.py BODY and clips3d.md): order 01, 02, 04 (hold, no music), 03.

Colour script: 1914 noon pale-teal sky / ochre cuts / grey-buff concrete -> 1914 hold cool water -> ch12 open warm
amber late light (05) -> 1999 noon deep blue sky, saturated containers, cream cumulus behind the red/white/blue flag.

Pre-flight values r2 stills (50 %, 32 samples; P2 / median / P98 / range, first and last body frame):
- s06_01 0.20/0.45/0.87/0.67, 0.19/0.44/0.87/0.68 pass
- s06_02 0.18/0.43/0.87/0.69, 0.15/0.42/0.87/0.73 pass
- s06_03 0.18/0.51/0.76/0.58, 0.21/0.49/0.76/0.55 pass
- s06_04 0.20/0.41/0.81/0.61, 0.19/0.39/0.81/0.62 pass
- s06_05 0.15/0.33/0.74/0.60, 0.14/0.32/0.74/0.60 median low by 0.02-0.03 (warm late-light shot; kept)
- s06_06 0.14/0.46/0.90/0.76, 0.11/0.43/0.90/0.79 pass
- s06_07 0.15/0.61/0.95/0.80, 0.17/0.56/0.89/0.73 first-frame median 0.61 just over (sky-heavy opening), end pass

Loco sources (viewed, not downloaded):
- commons.wikimedia.org/wiki/File:FMIB_38372_Electric_Towing_Locomotive_in_Action.jpeg (Hallen 1913)
- hmdb.org/m.asp?m=132905 (No. 662 marker: 32 ft 2 in, 86,300 lb, rack-and-pinion, two windlass motors)
- canalmuseum.com/100years/100yearspanamacanal-22.htm (No. 514)
- czbrats.com/Builders/towingloc.htm (No. 686: ~32 x 8 x 10 ft, 4 wheels, cab at either end, winch top centre)
- 1999: commons File:Panama_Canal_mule.jpg (Shebs, Jan 2000), canalmuseum No. 118 photo (centre cab)

Still open:
- s06_05 median 0.32-0.33 (just under 0.35); s06_07 opening frame median 0.61.
- Jungle canopy texture is fairly uniform at mid distance; the 1914 cut benches read better than the forest itself.
- s06_04 ship reflection speckles at preview samples; check at 32+ samples in the final.
- 03 looks down, so little sky in frame.
- Motion r2 (50 %, 24 fps): set06_s06_0{1..7}_r2.mp4, ffprobe 125/134/182/240/190/161/166, all = SHOTS; r1 mp4s kept.
  Strips (one frame a second) checked for 02/04/06/07: the mule tows across, the water falls down the wall with the
  Ancon, the mule and container ship slide past, the flag climbs and fills the end frame. 01/03/05 not stripped.
  Animatic set06_animatic_r2.mp4 43.0 s. Frames deleted.
