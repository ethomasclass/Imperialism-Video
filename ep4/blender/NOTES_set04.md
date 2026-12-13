# SET 4/5 log: the Culebra Cut (about 1912), the pay car and the two towns

Spec: `<P>/ep4/scenes/set04_culebra_BUILDSPEC.md`. Status / resume: `<P>/ep4/scenes/set04_STATUS.md`.

## Files
- `set04_culebra.py` (both spaces, `CAM` picks the shot; execs `set11_kit.py` for helpers, `surf`, `Card`,
  `walk_states`, baking), `set04_edit.py` (timings), `animatic_set04.py`.
- Runners: `ep4/tools/set04.sh <cam> still|move [scale]` (waits for any blender.exe), `set04_stills.sh`,
  `set04_moves.sh` (encode, ffprobe, delete frames), `set04_contact.py`.
- Load order as SET 11: `render/utf8.py`, `ep3/blender/look_v2.py`, `render/cards_hook.py`, the scene; look_v2
  `cardlight levels rim contact grade key` (+ `fgdark` on s04_03), mood `day`.

## Sprites (Dec 4)
- `ep4_canal_worker`: T1 0/22/45/90 (the 5th, a back view, dropped), T3, E1 + leg_guide ea4-6 (6-frame side walk),
  P1 dig (pa), P2 pick swing (pb, no pick drawn), P3 hat in hands (pc), P4 open hand (pd). head_fix measured 6.73 heads
  at s000 and scaled heads to 7.3.
- `ep4_goldroll_k` (clerk, boater) T1-T3 + P1 counting coins; `ep4_goldroll_f` (foreman, pith helmet) T1-T3 + P2
  pointing (head_fix 6.69 -> 7.31). Gold-roll T2 sheets are drawn at ~40 / 90 / ~135: filed s067 / s090 / s135.
- Anchors (head-and-torso centroid) written by `ep4/tools/set11_anchors.py c_ep4_canal_worker c_ep4_goldroll_k
  c_ep4_goldroll_f`. Walk strip checked: legs alternate, anchors steady on the torso.

## Build decisions
- The Cut: centreline `xc(y) = 30 sin(y/140)` (it curves away like the plate); six steps each side (3 m riser with two
  jittered facet rows, 7 m berm, 9 m high), riser colours by depth (violet / grey low, ochre, reds high) with blocks
  swapped for patchiness; jungle (faceted blobs + palms) beyond the rim; two hazed far ridges; banded warm sky.
- Tracks on the floor (x -4.6, the shovel's loading track), floor2, berms W1 / E0 / E2 / W3; trains are a 4-4-0 style
  dirt-train engine + Lidgerwood flats (one high side) with a growable load.
- Steam shovel: base on rail trucks with jacks and blocking, turntable (house, coal bunker, stack), twin boom at 45
  degrees, A-frame, hoist line (re-solved per frame), stick on the shipper shaft, dipper with a drop door and an earth
  lump. s04_02 cycle: dig (stick -10 -> 60), swing 90 left over car 2, door drops, earth falls, the car's load grows,
  dust, swing back.
- Blast: 3-frame flash (emissive ball + point light), dust plume (faceted puffs leaning downwind), debris arcs, a local
  haze box. Slide: a lumpy scar following a smoothed terrace stack + a tongue that slumps 12 m down-slope, rocks
  tumbling, dust.
- Pay car: south wall built around two real window openings (shelf, bars, jambs), sign boards with GOLD / SILVER in
  gold / silver letters (Georgia bold), counters, tills, a warm lamp inside, clerk cards (K P1) behind each window.
- Towns: ground sculpted from hand-placed bumps (`HILLS`); ten silver-roll barracks packed on the north-west hill
  (two storeys, galleries, stilts, tin roofs, laundry lines, sheds, cook smoke); four gold-roll bungalows spaced on the
  north-east knoll (posts, screened porches with railings, hip roofs, walks, hedges, palms).

## Rounds
- **Stills r1** (`set04_contact_r1.jpg`): everything builds and renders. Faults: s04_01 low and along the axis (the Cut
  read as a ribbon of stripes); s04_02 saw the shovel from behind (dipper hidden), camera first placed inside the west
  wall; dust as opaque balloon clusters; s04_05 too close (giant flat riser facets fill the frame, walkers hidden behind
  the train); pay windows above the men's heads (sill 2.15 m) so nobody could reach the shelf.
- **Fix round -> r2** (`set04_contact_r2.jpg`): Cut curve 30 m (xc = 30 sin(y/140)), two jittered facet rows per riser,
  three berm tones in patches (no stripes), slide surface follows a smoothed terrace stack; s04_01 higher over the
  west berms at 24 mm looking down the curve; s04_02 side-on from the south-west (boom, dipper and car in one frame);
  translucent puff materials (`pmat`, alpha 0.55-0.8); s04_05 pulled back and up (30 m off, 15 m up) with the walkers
  on the camera side of the train; pay windows 1.7-2.8 m, signs 3.4 m, clerks lowered; s05_02 framed on both windows.
  After r2: s04_01 / s04_05 re-shot once more (24 mm, lower over the west berms; s04_05 looking down on the berm), the
  foreman in s04_02 moved off the loading track.
- Compared with SET 11 r3: the chamber is denser in surface detail and people. The Cut is coarser (big low-poly
  facets, no texture pass on the earth beyond `surf` blotches) and its people are tiny in the wides; the pay car and
  towns are closer to the bar but plain (no window glass glints, few props).

- **Motion round 1** (all 8 rendered from r2, 24 samples): stopped on the coordinator's note after s05_02 and replaced
  by the polish round below (those mp4s were deleted).
- **Polish r3** (coordinator's review of r2, `set04_contact_r3.jpg`):
  - Worker variants: `ep4/tools/worker_variants.py` recolours the one worker drawing into seven sets
    (`c_ep4_canal_worker_v1..v7`: white, pale blue, denim, blue-white stripes, faded green, khaki, faded red; straw hats
    on four; the bare-headed P3 cells keep their hair). `wv(seed)` gives consecutive seeds different sets, so no two
    neighbours match; line men turn to talk / look round at their own frame (`stander(alt=...)`).
  - Cut: risers get strata joints and drill streaks, treads lighter, sun lowered to 42 degrees (shadowed risers, lit
    treads); a dense tree edge at the rim (blobs + palms); 260 scree rocks at riser toes; shovels on the E0 and W1
    benches, a fifth train on W3; a drifting low dust / smoke layer (translucent puffs) and birds.
  - s04_01: lower, down the Cut from 33-38 m over the west floor at 26 mm (benches, trains, shovels at scale).
  - s04_04: camera on the floor south-west of the slide; a work train on floor2 under the east wall; the smoothed
    (subsurf) tongue slumps 15 m and buries cars 1-2 (they tilt and sink); runners cross the frame west.
  - s04_05: loco bell, sand dome, cab windows, boiler bands, rods, rivet rows, hand rails; plank sides; heaped loads;
    more people (walker, foreman pointing, two crews); camera higher over the berm.
  - s04_02: dipper teeth, boiler top, whistle, builder's plate, rivets; a pitman on the car and a fireman by the coal.
  - Pay yard: plank platform, water tower, three sheds, puddles, ruts, red spoil and a red bank from the Cut, the car's
    ISTHMIAN CANAL COMMISSION letterboard and rivet row, birds.
  - Towns: mud yards, three cook fires (embers, pot, warm light), people on the barracks galleries, lawns and a white
    picket edge at each bungalow, a gardener, a nearer hill layer.
  - After r3: drift puffs made fainter (alpha 0.22-0.25, smaller), s04_05 lifted further (the wall still read as flat).

## Still weak after r3
- Puffs (blast, dump, slide dust) still read partly as clusters of faceted balls.
- s04_05's riser wall is large lit facets; the strata lines are too fine to read at that distance.
- s05_03 towns: buildings regular, gallery people tiny; the hills plain green faceted grid.
- No pay envelopes (no drawing of a man holding one); no "leaning" pose; P2 pick swing has no pick drawn.
- The Cut's earth has no painted texture beyond `surf`; people are small in the wides.

## Round 4 (Ellis on r3: "more dramatic, better lighting, better shapes of trains")
All in `ep4/blender/set04_r4.py`, exec'd by `set04_culebra.py` just before the run (its definitions replace the
earlier ones of the same name). Contact: `set04_contact_r4.jpg`; r3 mp4s moved to `previews/set04/r3/`.
- **Light:** sun 19 degrees from the west-north-west (288), hot orange, energy 6.5: the west wall's shadow lies across
  the floor, the east risers blaze, the west risers go violet; the sky is a warm horizon to a violet zenith (cool
  fill); haze aniso 0.55 with volumetric shadows on (shafts). Pay car: sun 11 degrees, gold; warm area lights spill
  from both windows, the lamp at 420 W. Towns: dusk (sun 3 degrees, deep orange), dusk sky, lamp-lit barracks windows,
  porch lights and bulbs on the bungalows, cook fires.
- **Dust / smoke:** soft cards (`smat` / `softpuff`): camera-facing quads with a radial, noise-edged alpha in three
  steps; every puff stream and burst uses them (debris stays as solid chunks on ballistic arcs).
- **Machines:** the engine rebuilt as a 4-4-0: boiler with bands, smokebox and door, balloon stack, steam and sand
  domes, bell on a yoke, headlamp, pilot of slats, drivers with hubs, side and main rods, cylinders, running boards,
  rivets, hand rails, cab with windows and an overhanging double roof, and a coal tender. Flats get the low side board,
  end boards and stakes. Shovels get a crew platform with railing and doubled guy lines.
- **Cameras:** s04_01 cranes from beside a shovel on the floor (6 m) up over the Cut (30 m), a tiny man under the
  shovel; s04_02 low (1 m) looking up at the shovel, slow push; s04_03 longer push; s04_04 low on the floor, early big
  slump (the tongue 14 m out / 9 m down by 2.8 s), two cars tilting and sinking, 30 boulders, a dust wall that rolls
  toward the lens (cards + a moving haze box), seven men running, camera shake; s04_05 moved to the sunlit east bench,
  low ahead of the engine as it comes on, engineer and fireman in the cab, brakemen on the cars; s05_01 tighter, crates,
  a hand cart, a big puddle reflecting the sky (SSR on), stacked ties and rail.
- **Towns:** barracks irregular (one or two storeys, length 0.6-1.05, a lean-to, a rough fence); more people in the
  lanes and the road; camera nearer.
- Fix after r4: s04_02's camera sat inside the third flat (the tender lengthened the train): camera moved out, 3 cars.
- Look audit on r4 (median ~0.25, highlights 0.42-0.58 on s04_01/03/04: subjects inside the west wall's shadow):
  `setup_cut(az=195, el=30)` + `fill_rim()` (cool no-shadow sun fill from the opposite side, warm rim from behind);
  s04_05 keeps 288/19 (the reference frame, range 0.55-0.60); dusk towns lifted. Value checker
  `ep4/tools/set04_values.py`. Not rendered yet (hard stop).
- Canal round 2 art cut (B, C, pick cells P5 -> pe1-3); crowds mix ten looks (`CROWD`), B holds an envelope, C leans on
  his shovel or counts coins; the pick loop uses pe cells. Not rendered yet.

## Round 4b-4d (Dec 7). Ellis: "more dramatic, better lighting, better shapes of trains and things like that"
(and, on SET 11: walk flicker, wrong-facing seats, plain exteriors.)
- **r4b** (`set04_contact_r4b.jpg`): the audit relight and workers B / C rendered for the first time. Values: Cut shots
  0.37-0.47 range with the shade at 0.30 (hazy, no darks); s04_02 0.55-0.58; s04_05 0.53-0.57; pay car 0.67-0.74. The
  shovel still read as a red box against red rock; the diggers in s04_03 were small over a flat orange tread.
- **Fix round** (end of `set04_r4.py`, "r4c fix round"; contacts `set04_contact_r4c.jpg`, `set04_contact_r4d.jpg`):
  - Light: Cut haze 0.0055 -> 0.0022, floor dust 0.008 -> 0.0045, cool fill 0.9 -> 0.22, sun 5.8 -> 7.4, rim 1.6 -> 1.8,
    sky strength 0.75 -> 0.52 (s04_05 shares the sky, keeps its 288 / 19 sun).
  - Shovel (all six): dark green / dark grey boarded house with battens, cream fascia and window frames, arched
    overhanging roof, a taller stack with a flared cap, a fish-belly truss under the boom. No reference photo on disk;
    built from the Bucyrus 95-ton shape (see Still open).
  - s04_03: camera 5 m closer, 38 mm; the near digger is over half the frame height.
  - `ep4/blender/preflight_cam.py` (new, exec'd before the render): camera clearance at the first and last body frame.
  - Runners: `tasklist` took minutes under load; `set04.sh` / `set06.sh` now ask PowerShell `Get-Process blender`.
- **Colour script line (Cut):** sun 30 / 195 / 7.4 / (1.0, 0.76, 0.50); fill sun 40 / 15 / 0.22 (0.62, 0.70, 1.0), no
  shadow; rim 12 / 5 / 1.8; sky #f6c88e to #7f7aa0 at 0.52; haze 0.0022 aniso 0.55 + floor dust 0.0045; target median
  0.45-0.55, range 0.55; subjects on the sunlit floor and treads. s04_05: sun 19 / 288 / 6.5.

### Pre-flight r4d
- **A6 camera clearance** (m, first / last frame): s04_01 16.0 / 37.0; s04_02 5.9 / 10.4; s04_03 5.6 / 5.7; s04_04 8.2 /
  7.9; s04_05 4.3 / 5.9; s05_01 6.4 / 7.5; s05_02 7.2 / 6.0; s05_03 7.5 / 5.3. All ok (limit 0.3).
- **A orientation** (by eye on the stills, no top-down render made): trains head-first along their tracks (s04_04,
  s04_05); GOLD / SILVER / ISTHMIAN CANAL COMMISSION lettering upright and unmirrored; pay line faces the windows.
- **D values r4d** (P2 / median / P98 / range, first and last frame):
  s04_01 0.27 / 0.48 / 0.74 / 0.47 and 0.28 / 0.48 / 0.82 / 0.54 (under 0.55);
  s04_02 0.19 / 0.45 / 0.82 / 0.63 and 0.66; s04_03 0.29 / 0.53 / 0.75 / 0.46 and 0.51 (under);
  s04_04 0.58 and 0.64; s04_05 0.13 / 0.45 / 0.70 / 0.57 and 0.60; s05_01 0.67 / 0.68; s05_02 0.74 (median 0.21, the
  dark car fills the frame); s05_03 0.43 at the first frame (dusk barracks), 0.57 at the last.
- **B silhouette, C walk strip, G side by side:** not run as separate renders this round (see Still open).
- **E life:** s04_01 shovels cycling, trains, blast; 02 the dig-swing-dump cycle; 03 diggers and pick men, the blast;
  04 the slide, runners; 05 the engine, walker; s05_01/02 the line shuffles, clerks; s05_03 walkers, cook smoke.
- **F environment:** Cut 6 of 7 (no neighbours question does not apply); pay yard 6 of 7; towns 6 of 7.

### Still open after r4d
- s04_01 and s04_03 stay under the 0.55 range (0.46-0.54): the shade will not go under 0.27. Four relight passes moved
  it from 0.30 to 0.27; the rest is the haze and the look_v2 levels. Not chased further.
- The shovel was rebuilt without a side-view reference (none on disk). It needs an `sv_shovel` plate or a photo and a
  proper silhouette test before final.
- s04_04: the slide tongue is still a low-poly red lump. s04_05: the riser wall is large flat lit facets.
- s05_03 first frame (barracks at dusk) is dark and narrow (0.43).
- Silhouette sheet, walk strip and the top-down orientation render were not made for this round.
- The vehicle kit was NOT used (per the brief).

### Motion r4 (Dec 7)
Eight clips in `C:\15minhistory_renders\ep4\previews\set04\` (`set04_s04_01..05.mp4`, `set04_s05_01..03.mp4`; ffprobe
counts 264, 192, 192, 192, 168, 240, 192, 288, all matching) and `set04_animatic_r4.mp4` (67 s). Frames deleted.
Checked on six-frame strips per clip plus a 12-consecutive-frame crop of the s04_05 walker (torso steady, no costume
change). Not watched frame by frame. Seen: the shovel swing-and-dump in 02, the slide and dust wall in 04, the engine
coming on in 05, the pan from barracks to bungalows in s05_03.

## Round 5 (Dec 12, 2026)
The review, verbatim:
> - s04_04: the slide is a red low-poly lump and dust swallows the last third. Make a real slide: many sliding slabs and scree on a slope, dust behind the machines.
> - s04_05: break up the huge flat rock wall behind the engine.
> - s05_01: puddles read as mirrors; dull them.
> - s04_01 and s04_03 a bit more contrast.
> - s05_03's first frame is too dark.

All in `ep4/blender/set04_r5.py`, exec'd by `set04_culebra.py` after `set04_r4.py`. Contact `set04_contact_r5.jpg`.
- **The slide (s04_04):** the east bank is carved into a hollow (`slide_carve`, `SZ`) with a fine raw scar, and the e0 / e2 rails
  are taken out of it. `slide_run` lets go 80 bed slabs, 100 blocks and 170 rolling stones, coloured by the bed they start in,
  toe first; each one accelerates, turns, and comes to rest on a pile built slab by slab. Three cars are tipped (9-19 degrees)
  at 1.85-2.2 s. Dust starts on the upper scar and past the engine, behind the slabs. Camera closer to the track; the near
  train (TA) and shovel 1's bank, which stood in front of the slide, are out of this shot.
- **Rock (`rock_face`):** risers near a camera are built from broken blocks in courses, with scree at the toe (01, 02, 03, 04, 05).
  The far risers are coloured by bed (`beds_not_facets`), not by facet.
- **Dust:** darker, with a shaded underside, clear before the card's edge and no depth prepass (r4 showed square corners in 02).
- **Contrast:** `crunch()` sets a black level in the view transform (0.030-0.036 in 01, 03, 04; 0.022 in s05_03; s04_05 0.006 with
  white 0.80).
- **Floor and treads:** levelled (stones and feet had hung up to 0.5 m over the jittered mesh), greyer, with damp patches; the red
  `heap` lumps and the shovels' red balls are broken rock now.
- **s05_01:** puddles are irregular, matt brown in a damp ring; SSR off.
- **s05_03:** sun 13 / 222 / 6.6 on the faces we see, lantern light on the galleries, trodden yards and lanes; the road, lawns and
  walks follow the ground (they were loose plates on the slope); `H5` is the real ground mesh, so feet touch it.
- **Cards:** a card with states for part of a shot stayed on screen for the whole shot (the men who turn and run were there twice);
  `_realise_r5` hides it outside its frames.
- **Repeatable and faster:** `hash` is a CRC now (Python salts `hash(str)` per process, so a resumed render would have built other
  rocks). `merge_static` joins ~7,700 objects: about 10 s a frame to about 2 s at 50 %. Rim palms in the Cut do not sway.

**Re-timed to the ch 5 narration** (`set04_edit.py`, `CH5`): 01 9.0 -> 5.5 s, 03 6.0 -> 5.8 (blast on "blasted"), 04 6.0 -> 5.0, 05 5.0 -> 4.0,
s05_01 8.0 -> 4.7, s05_03 10.0 -> 7.0; 02 and s05_02 unchanged. New order 01, 03, 02, 04, 05. SET 4 has 8.2 s of words, so 02, 04 and 05
are wordless. Rows in `<P>/ep4/build/clips3d.md`.

**Found in motion, changed:** 03's blast lamp lit the whole haze (three white frames): now a small flash and a dark plume, and the fog box
that hid it is gone. 05's side-view walker slid coming up the lens: he shovels ballast instead.


**Coordinator's fix (Dec 12):** s05_03 must end on the gold-roll bungalows, at least a third of the frame. The barracks hold to body
1.2 s, the camera swings and walks 20 m over by 4.6 s, then holds porch, stairs, lawn, hedge and fence to 7.0 s (bungalow plus lawn about
60 % of the frame at f120 and f191). The porch steps were a blank box in the air; they are a real flight from a screen door to the walk
now, with stilts to the ground and a gate gap in the fence, and the man stands at the foot of them. The gold-town whites are toned down
(#c9bda6 / #d6ccb8) so they don't burn at 20 m. The foreground palm (fgpalm1) is gone; pm0 and pm1 frame the house.

**Pre-flight, r5 (P2 / median / P98 / range; first f024, last frame), stills from the final code, 24 samples, 50 %:**

| shot | first | last | |
|---|---|---|---|
| s04_01 | .17/.46/.72/.55 | .13/.43/.77/.64 | pass |
| s04_02 | .19/.44/.76/.57 | .18/.44/.75/.57 | pass |
| s04_03 | .18/.54/.75/.56 | .17/.52/.74/.58 | pass |
| s04_04 | .13/.47/.72/.59 | .15/.49/.72/.57 | pass |
| s04_05 | .10/.48/.73/.64 | .07/.44/.70/.62 | pass (P98 on the line) |
| s05_01 | .11/.48/.78/.67 | .11/.53/.78/.67 | pass |
| s05_02 | .11/.22/.85/.74 | .11/.21/.85/.74 | range pass; median low (dark car fills the frame, r4 clip) |
| s05_03 | .12/.40/.71/.59 | .16/.43/.86/.70 | pass |

Camera clearance: nearest 5.25 m (s04_03), all ok. Motion r5: 01 180, 02 192, 03 187, 04 168, 05 144, s05_01 161, s05_03 216 frames
= set04_edit. s05_02 keeps r4. Animatic r5: 1,407 frames, 58.6 s, ch 5 voice (mean -20.1 dB).

**Looked at (consecutive-frame strips):** 04 (slide), 03 (blast flash and plume), 05 (digger planted, engine), s05_01 (puddles, queue),
s05_03 (swing and hold), 02 (dig, swing, dump; no square hole in the dust), 01 (fly-down).

**Still open:**
- s05_03 needs a pause after "towns." (34.16): 4.3 s for the whole body, 2.6 s at least; at body 2.6 s the camera is mid-swing. Editor decides.
- 02, 04, 05 are wordless (about 18 s with the 3.2 s desk insert). Kept as built.
- Dottin (34.18-40.6) has no 3D shot: a 2D / testimony slot.
- 02: the dipper's load is one big red lump that hides the bucket.
- 01: the far upper rock faces are still big flat facets; s05_02's median is low (r4).
- The steam shovel has no reference plate. Nothing checked at 1080p or final samples; finals not run.
