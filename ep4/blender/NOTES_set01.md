# SET 1 log: USS *Oregon* in the Strait of Magellan, April 1898

Spec: `<P>/ep4/scenes/set01_magellan_BUILDSPEC.md`. Status / resume: `<P>/ep4/scenes/set01_STATUS.md`.
Brief: `<P>/ep4/scenes/BUILD_BRIEF_EP4_v2.md` (lighting still on a grey set first; pre-flight before anyone sees stills).

**State on Dec 7, 2026, late: r3 quality pass done (stills, four motion previews, animatic, all `_r3`). See "r3" at the end.**
(Dec 7 evening: r2 and the first animatic. Dec 4: code only.)

## Files
| File | State |
|---|---|
| `set01_magellan.py` | **Written Dec 7, runs.** The four shots, the ship's motion, green water, wake, weather, the stokehold |
| `set01_edit.py` | Timings, `T0` (the ship's clock per shot), animatic list |
| `set01_strait.py` | Runs. `strait(SNOW)`, `storm_sky()`, `Sea`, `sea_h()`, `vol_box()`, `softmat` / `softcard` / `card_stream`, `bird()` |
| `vehicles_kit.py` | The ship: `oregon(scheme='white', smoke=0, dodger=...)` |
| `set01_ship.py` | **Not used and never run.** The kit's *Oregon* was tested first and reads well, so it won the swap |
| `animatic_set01.py` | Written Dec 7 (unrendered shots become labelled slugs) |
| `ep4/tools/set01.sh` | Runner. Waits on `C:/15minhistory_renders/ep4/BLENDER.lock` only (the `tasklist` test hung on Dec 7 and was removed) |
| `ep4/tools/set01_stills.sh`, `set01_moves.sh`, `set01_contact.py`, `set01_values.py` | Stills, motion, contact sheet, the value check |

Useful switches: `GREY=1` (grey-set lighting still), `NOVOL=1`, `TOP=700 TOPF=<frame>` (top-down orientation audit, ortho
width in metres), `RANGE=a,b` and `STEP` (move mode), `RISE` (s01_04's final height), `FRAMES=a,b` (stills).

## Sprites (done)
- Cut with `python ep4/tools/cut_cards_ep4.py cut ep4_lookout ep4_stoker_s` from `<P>/ep4/flow/in/sprites/ep4_sailor98/`.
  - `c_ep4_lookout`: s000 s022 s045 s067 s090 s135 s157 s180, pa1-3 (binoculars 0 / 45 / 90). 1.74 m.
  - `c_ep4_stoker_s`: pa1-3 (45 degrees: dig, loaded, throw), pb1-3 (profile). Shovel and coal are drawn. No standing
    cell: the throw figure is the height reference, so use 1.62 m per 960 px (Card height = 1.62 x 857 / 960 = 1.446,
    because the kit scales by the `stand` cell, pa1, 857 px).
- Heads (`head_fix.py`, bare): lookout s000 **7.52**; `c_stoker98` s000 **7.87** (slightly small head, left as drawn).
  The new stoker has no front standing cell to measure (the spec says 7.2-7.5).
- Anchors written by `set11_anchors.py c_ep4_lookout c_ep4_stoker_s` (head-and-torso centroid). **To do:** for the three
  shovelling sets the torso moves between dig and throw while the feet stay planted, so anchor them on the trouser
  centroid instead (a small `ep4/tools/set01_anchors.py`), or the stokers will slide sideways each swap.
- `c_stoker98` pb1-3 (Ep 3) also have the shovel drawn: no 3D shovel is needed for stoker C.
- Barefoot stokers: hide the feet behind a coal ridge on the camera side of each man.
- No back view with binoculars exists (Flow F1 `L_P3`). Plan: s01_03 uses s157 / s180 standing braced, no binocular raise.

## Decisions that differ from the spec (framing and light won)
Ellis had not answered the three open questions by Dec 7, so these are the builder's defaults. **Flag all three.**
- **No binocular raise (open question 1).** No back view with binoculars exists, so the lookout in s01_03 stands braced,
  back to the lens (`s180`), hands at his sides. A binocular cell (`L_P3`, Flow) would let him raise them at the cut.
- **The first shot is three-quarter backlit (open question 2).** s01_01's camera is off the STARBOARD bow (east-south-east
  of the ship, looking west-north-west) and the key comes from a gap in the WEST (azimuth 255, elevation 12). The spec's
  "north cliffs behind" and "key from the east toward the lens" can't both be true. The side we see is in shade; the rim,
  the foam and the snow carry the lights.
- **The final rise is 6,000 m (open question 3; spec 700 m, Dec 4 plan 3,600 m).** At 35 mm, 700 m shows 720 m of water
  and neither wall. `RISE=<m>` changes it. The pull-back is exponential (the first second stays near the ship), turns 90
  degrees so north is up, and the swell's amplitude eases to 38 % above 900-4,100 m so the crests don't read as a barcode.
- **Key azimuth is per shot:** 255 (01), 115 (03), 100 (04). Energies 4.6 / 3.8 / 3.5, colour `(0.90, 0.92, 0.84)`.
- **The glacier valley is at x -1900**, where the s01_01 lens looks. Channel 1.5-2.4 km wide (spec 2.2-3.5).
- **s01_03 is on the starboard wing of the flying bridge, not in the fighting top.** From the top the tub hid the bow and
  the head left frame. Camera in ship space (13.25..13.55, -3.95, bridge + 1.92), 35 mm, f/8, aimed at (50, 1.2, 5.6);
  the lookout at (16.3, -4.3). `oregon(dodger=False)` for this shot only (open rails, no canvas).
- **s01_02:** the room stays level; the camera rolls 40 % of the ship's roll the other way. 33 mm, camera
  (-1.75, -0.6..-0.1, 1.25) aimed at (1.6, 6.6, 1.25). Arched fire mouths with flat cut-paper flames (as Ep 3 SH1).
- **The ship is the kit's** (`vehicles_kit.oregon`, white and buff, `smoke=0`: the set makes its own smoke streams).
- look_v2 has no `overcast` mood: `day` outside, `interior` for 02.
- Sea, green sheet and wake are deformed by Python before each rendered frame (`FRAME_FNS`): no deformation motion blur.

## Colour script (as rendered, 50 %, r2)
| Frame | P2 | median | P98 | range |
|---|---|---|---|---|
| s01_01 f030 / f103 | 0.17 / 0.18 | 0.37 / 0.39 | 0.74 / 0.75 | 0.57 / 0.57 |
| s01_02 f040 / f120 | 0.08 / 0.06 | 0.26 / 0.17 | 0.82 / 0.69 | 0.74 / 0.63 |
| s01_03 f024 / f131 | 0.10 / 0.09 | 0.29 / 0.27 | 0.65 / 0.73 | 0.55 / 0.63 |
| s01_04 f024 / f131 | 0.18 / 0.07 | 0.28 / 0.25 | 0.77 / 0.93 | 0.59 / 0.86 |

- Exteriors sit darker than the day-exterior target (median 0.35-0.60): a storm. s01_03 f024's P98 (0.65) is under 0.70.
- Outside: ambient `(0.30, 0.36, 0.46)` x 0.78; haze 0.00004; sleet slabs 0.0009 (north) and 0.0008 (south), torn noise,
  drifting west. No volumes in s01_04 (soft wisp cards instead). Sea: specular 0 (a Fresnel sheen read as snow), foam
  emission 0.42, trough colour `#0d1b20`.
- Stokehold: per-door area lights keyed to the door's open fraction, a cool vent spot at the far end (900 W), 20 W
  bounces, haze 0.013, cards' emission 0.07.
- The grey-set lighting stills were made in r1 (`GREY=1`); 02 and 04 passed, 01 and 03 were fogged by the first, far too
  dense volumes and were fixed in colour rather than re-shot in grey.

## Rounds
- **r1** (`set01_contact_r1.jpg`): volumes far too dense; the sea pale as snow; every crest foamed in ranks; s01_03's
  head out of frame; s01_04 already 1 km away on its first body frame; stokehold too hazy, a slice bar across the lens.
- **r2** (`set01_contact_r2.jpg`): all of the above fixed; pitch 4.5 -> 3.8 degrees and less bow spray (the fore turret
  was hidden); smoke leaves the funnel lips as a tapering stream (was one detached blob); fine sea area 3300 x 1250 m at
  14 m for s01_04 (the edge of the fine area showed as a rectangle); foam and troughs re-valued to pass the check.

## Pre-flight (r2)
- **A orientation:** `TOP=700` audit: the ship heads +x (east), the wake trails west, the camera is off the starboard
  bow, the smoke blows astern with the wind. s01_04 ends north-up; the outline is logged to
  `set01_s01_04_outline.json` for the map match.
- **B silhouette:** the kit's 120 px silhouette reads (two funnels, one military mast, turrets fore and aft).
- **C sprites:** lookout 7.52 heads, `c_stoker98` 7.87. The lookout is back-view only (bearing 173).
- **D values:** table above.
- **E life:** pitching and rolling ship, green water, wake, smoke, spray, spindrift lanes, a petrel (01), albatrosses and
  wisps (04), three stokers on different periods, thrown coal, door leaves, a tender with a lamp (02).
- **F environment:** hand-sculpted walls, snow line, glacier valley, islets, tide line.
- **G side by side with Ep 3 ch 4-5 / s11_07:** the exteriors hold up; the stokehold is plainer than Ep 3's SH1.

## Still weak / open
- The green-water sheet over the forecastle is hard to read at 50 %: the bow mostly just disappears behind the near swell.
- Sea facets are large and smooth near the lens in s01_01; the foreground swell is one pale slab.
- s01_04 has no grade ease into the map palette, and the swell lines from altitude are still regular.
- The lookout has no collar or coat flutter; the two bridge figures in s01_01 are a few pixels tall.
- Stokers: barefoot feet show on the coal in the foreground; the trouser-centroid anchors are unverified beyond the moves.
- Calm-weather reuse for the Great White Fleet: `strait('summer')`, `storm_sky(calm=True)` and `Sea(state='calm')`
  exist but were **never run**.
- `set01_ship.py` is dead code (the kit's ship won).

## r3 (Dec 7, quality pass)
The lead's notes on r2, in priority order: (1) mountains "jagged random triangle shards, like broken glass"; (2) sea "big smooth
facets and one pale slab of foreground swell"; (3) green water over the bow must read in s01_01; (4) s01_04 "regular,
tiled-looking swell lines, and the walls read as white blobs from above", ease the grade to the map palette; (5) a richer
stokehold, hide the bare feet; (6) lookout coat flutter, spray and wind. Added mid-pass: **Ellis wants the binocular raise
back** (a back-view sheet `sprite_ep4_sailor98_L_P3.jpg` arrived), and a **38 % weekly cap** for the night.

### What changed
- **Walls (`set01_strait.py`): sculpted from hand-placed ridge lines**, no free noise. `CREST_N/S` (a front range 400-700 m
  back), `BACK_N/S` (a higher back range 1.7-3.1 km back), `LINK_N/S` (saddle ridges), one buttress spur per +1 entry of
  `BUTT_*` (toe in the water, a shoulder, the root on the crest), ribs branching off all of them (random side, angle, length).
  `wall_field()` = the max over all ridge "tents" (a flank slope plus a steep arete band), an upland base, cliffs at the
  buttress feet, scree fans in the gullies, the old U valleys (now closed by a headwall). `wall_h()` keeps its signature;
  `shore_d0` / `shore_xy` are unchanged, so the logged outline still holds.
  - Mesh: 14 m rows near the shore, quads split along the **shorter 3D diagonal** (random diagonals made the shards).
  - **Snow is a per-vertex field (`Snow` attribute) cut in the shader**: fields on benches and in basins, tongues in the
    gullies, bare aretes and cliffs. Its edge is a contour, not white triangles. Basins shade bluer.
  - Aerial perspective is baked into the facet colours (pales toward `#8a97a3` from 450 m to 3.3 km inland); gullies darker.
  - Lichen only on gentle facets, water-streak facets off, the surf line by vertex height (it was a zebra of facets).
- **Sea:** 2 m facets between the lens and the ship in s01_01 (2.5 m in 03; 5 m growing to 14 m in 04, `dmax`). The long
  waves come in **groups with bent crests** (`_groups()`: phase and amplitude warp, zero within ~200 m of the ship so the
  plunge timing holds). **Whitecaps are computed per vertex per frame** (`sea_foam()`: a crest breaks in patches that
  travel with it and leaves a 3 s trail on its back; stateless, so any frame renders alone) and torn into wind streaks in
  the shader; thin spume lines down the wind (faded out by 1.1 km against shimmer); backlit green in the crest tops; the
  height ramp no longer goes pale over the whole swell. More spindrift lanes; a thin spume volume (0.0007).
- **Green water:** the opaque sea is now clamped below the forecastle deck too, so the **translucent sheet is the water on
  the deck** (pale glass green where thin over the white deck, dark green where deep, white running edge), piled 0.7 m
  higher at the stem while it is buried; **`cascades()`**: white-green falls from both deck edges to the sea, as heavy as
  the sheet at the edge three frames earlier; a bow burst of spray.
- **s01_04:** flecks instead of floes (`hi=True`), swell flattened 75 % from 600 m up, no crest glow, key 4.6; the grade
  eases 28 % toward a teal / slate / cream ramp over the last 40 frames (compositor node `map_ease`, after look_v2).
- **Stokehold:** a lagged steam main and two more pipe runs with flanges, four downcomers with stop valves and brass
  wheels, a dial and two gauge glasses per boiler, small gauges, two columns, a grating with rail and ladder and a lit door
  at the far end, two caged lamps swinging with the roll, ash buckets, a low torn dust layer and 12 slow dust wisps. The
  coal ridge now lies square across the lens's line to each barefoot stoker's feet (three heaps, 0.42-0.5 m).
- **Lookout:** `c_ep4_lookout` re-cut with `P3` -> `pc1 pc2 pc3` (about 150 / 165 / 180, binoculars drawn at the eyes;
  head 7.52 unchanged, anchors rewritten by `set11_anchors.py`: pc3 232.4 of 463 px). He stands braced (`s180`) and
  **raises the binoculars at local frame 62** (`RAISE`): a 1-frame swap on the head-and-torso anchor, no breathing, on
  ones. The uniforms match (the P3 collar is up and the hem flares). Both cards carry a hem and trouser flutter (a 16 x 16
  grid deformed per frame, 2.4 cm). Sleet streaks whip aft past the lens, spindrift lanes ahead, key 4.5 (was 3.8).

### Pre-flight r3
- **Grey-set lighting stills** (`set01_grey_r3.jpg`, f024): range 0.35 / 0.46 / 0.44 / 0.67 for 01-04. On grey the storm
  shots are flat (overcast, backlit, no local colour); the range comes from snow, foam and the white ship in colour.
- **Values, colour** (frames taken from the motion render, 50 %, 24 samples; P2 / median / P98 / range):
  s01_01 f024 0.14 / 0.33 / 0.73 / 0.59, f167 0.16 / 0.33 / 0.80 / 0.64; s01_02 f024 0.04 / 0.17 / 0.52 / 0.49 **(FLAT, MURKY:
  every door nearly shut on that frame; f040 0.08 / 0.27 / 0.83 / 0.75 and f143 0.13 / 0.28 / 0.85 / 0.73 pass)**;
  s01_03 f024 0.10 / 0.31 / 0.67 / 0.57, f131 0.12 / 0.34 / 0.76 / 0.65; s01_04 f024 0.18 / 0.25 / 0.54 / 0.35 **(FLAT,
  MURKY: the opening frame is dark sea with thin flecks; it passed at 0.65 with the big floes, which looked wrong)**,
  f131 0.15 / 0.26 / 0.95 / 0.80.
- **Motion review** (every frame differenced against its neighbours, plus 8-frame consecutive strips at the worst points):
  s01_01 max / median 1.5, s01_03 1.7, s01_04 1.8, no flicker term above zero worth the name; s01_02 7.6 at f146, f100,
  f78: the fire doors opening and shutting (the room's light jumps by design, as in r2).
- Orientation, silhouette and sprite numbers are unchanged from r2 (the ship and tracks were not touched).

### Still weak after r3 (honest list)
- **s01_04's opening frames fail the value check** (range 0.35, P98 0.54): they need a brighter wake, a lit crest or the
  light gap on the water ahead.
- **s01_04 from mid-altitude still shows the swell as ranks** (dashes on parallel lines), less so at the end. A real fix
  is a different wave field for this shot (short-crested, two or three directions), not more tearing of the same one.
- **The shoreline from above is a row of even scallops** (the `BUTT_*` spacing): the walls now have ridges and gullies in
  plan, but the teeth are regular. Re-spacing `BUTT_*` by hand would change the logged outline.
- **Green water:** reads in s01_03 and as a mint band with falls along the bow in s01_01 (f110-140), but it is small in
  frame at 92 mm and the cascades' lower edge is toothed. At the plunge itself (f100-108) the bow is still mostly spray.
- **s01_01 foreground:** when a breaking crest crosses the bottom of frame it is again a pale slab for ~15 frames.
- The far faces of the near wall in s01_01 are large flat dark planes (tent flanks); they want a second, smaller rib scale.
- Stokehold: the gauge glasses and dials are small in frame; f024 (all doors nearly shut) measures P98 0.52.
- The lookout's two cells differ at the collar and hem, so the swap shows a small costume change besides the arms.
- Not re-checked in r3: the 120 px silhouette, the TOP audit, the calm-weather strait (still never run).
- `sea_foam` and the spume lines were tuned on stills at 50 %; nobody has watched them at 100 %.

## r4 (Dec 12-13, polish to the ch 4-5 bar)
The review, verbatim:
> - s01_01: a huge flat white foam slab fills the bottom of frame late in the shot; remove it. Near cliff faces are big flat planes: add a second rib scale. Green water at the plunge (f100-108) hardly reads.
> - s01_04: foam sits in even parallel ranks, the coastline is a row of regular scallops, and the opening is murky (range 0.35). Short-crested irregular sea, hand-respaced headlands (you may change the logged outline; re-export set01_s01_04_outline and note it so the map handoff can be updated), a brighter opening.

### What changed
- **s01_01 slab:** it was a breaking crest 110-190 m from the lens (the frame's bottom edge meets the water at ~112 m at 92 mm).
  `Sea.fmask` (new, optional) cuts the breaking foam to 4 % inside 150 m of the lens and eases it back by 200 m; the spume
  lines stay. The swell in that corridor is 50 % lower (`SEA.damp`), and the camera is 2.5 m higher (z 12.5), so the stem
  and forecastle are in view when she goes in.
- **Green water:** the sheet piles 1.3 m (was 0.7) from x 26 m forward while the stem is buried, brighter greens
  (`#4fd0a2` / `#1f9a74`), emission 0.85 (0.4); the bow burst is thinner (a0 0.2) and 9 frames late so the green shows first.
- **Near cliffs (`RIBS2`, on for s01_01 and s01_03):** `_flute()`: ridged flutes down the slope, 60-70 m apart and up to
  20 m deep, with a finer set on them, added in `wall_field` within 900-1500 m of the shore; facet colour follows them
  (+-26 %), the beds alternate +-15 % (was 8.5), and snow lies in the flutes' beds above 50-130 m (couloirs); short
  sub-ribs branch off the ribs in `_segs`.
- **s01_04 sea:** `WAVES['storm_hi']`: three long trains on different headings with their own phase warps and group
  envelopes, blended to the storm field within 180-650 m of the ship (her pitch is timed to its primary).
  `sea_foam(..., state='storm_hi')`: the caps are an irregular blob field (two lattices, one turned 37 degrees) riding
  west with the swell and only loosely tied to the height: the crest lines themselves made the ranks. In the shader the
  caps are more solid and the crests glow near the lens (View Distance under 1.5 km), flecks further off.
- **s01_04 shore (`COAST_R4`, on for s01_04 only):** `BUTT_N / BUTT_S` re-spaced by hand (uneven gaps, widths 45-300 m,
  straight stretches) and broad capes and bays `COAST_N / COAST_S` (60-170 m) through a side-aware half width `_hw(x, north)`.
  **The logged outline changed:** `set01_s01_04_outline.json` and `_r4.json` in previews (151 points per shore, was 60);
  r3's is `_outline_r3.json`. The Fleet's calm strait, s01_01 and s01_03 keep the r3 shore.
- Signatures in `set01_strait.py` are unchanged; only keyword arguments and flags read with `globals().get` were added.

### Values r4 (50 %, 32 samples; P2 / median / P98 / range)
s01_01 f060 0.14 / 0.31 / 0.75 / 0.61, f104 0.16 / 0.31 / 0.75 / 0.58 (median under the 0.35 day target: a storm, as r3);
s01_02 f024 0.04 / 0.17 / 0.52 / 0.49 FAIL (doors shut, unchanged), f143 0.13 / 0.28 / 0.85 / 0.73;
s01_03 f024 0.10 / 0.31 / 0.67 / 0.57 (P98 under 0.70, unchanged), f131 0.12 / 0.34 / 0.76 / 0.64;
s01_04 f024 0.18 / 0.27 / 0.84 / 0.65 (was 0.35 range), f060 0.19 / 0.31 / 0.81 / 0.62, f100 0.12 / 0.19 / 0.74 / 0.62,
f131 0.15 / 0.28 / 0.95 / 0.80.

### Still open after r4
- The green water is a small mint wedge at the bow at 92 mm; no closer lens moment was made.
- Cliff relief is modest: the near faces are backlit and in shade, so the flutes read mostly through colour and couloirs.
- s01_04: the caps are fairly dense in the end frame; the first second still shows large patches near the lens.
- s01_02 f024 and s01_03 f024 value misses are unchanged from r3; s01_02 was not touched.
- Not done: grey-set stills, TOP audit and 120 px silhouette for r4; nothing checked at 100 % or final samples.
- `set01_final.sh` is written (sh -n passes), not run.

### s01_04 DROPPED (coordinator, Dec 13)
"Drop s01_04: the f024 caps read as ice floes, the end frame is still scalloped, and the cut doesn't use it (the storm
hands straight to the route map)." All work on it stopped. It is out of `set01_final.sh`'s default list, out of
`clips3d.md` and out of the animatic; the scene still builds it (`CAM=s01_04`), and the r4 code for it (`storm_hi`,
`COAST_R4`, the 151-point outline) stays in the files, unused. No r4 mp4 of it exists and the outline json in previews
is still r3's (nothing was re-exported): the map handoff needs no update.
r4 motion: s01_01 and s01_03 re-rendered as `_r4`; s01_02 is the r3 clip copied to `_r4`.
