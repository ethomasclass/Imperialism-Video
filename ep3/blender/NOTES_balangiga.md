# Ep 3 cold open: Balangiga sets and the hero bell (progress log)

Brief: `BRIEF_coldopen.md`. Renders: `tests/ep3_preview/balangiga/` (git-ignored). Nothing committed.

Blender 4.1 is actually at `C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe`
(one folder deeper than the brief says).

## Files
- `bell.py`  parametric bell module (three specs b1853, b1889, b1895 = hero), bronze material, swing/clapper sim.
  Run on its own for the studio stills:
  `blender -b --python render/utf8.py --python ep3/blender/bell.py -- tests/ep3_preview/balangiga/bell [scale%]`
  (`BELLMODE=turn|trio|detail|all`)
- `balangiga.py` the sets (ERA, CAM switches like ph_town.py)
- `contact.py` contact sheets (plain Python + PIL)

## Log
- Nov 29: read brief, plates co1-co6, kit (ph_town.py, life.py, look.py, cards_hook.py). Kit pattern: exec
  tests/blender_church/people_samples.py for the helpers + people, card_poses.py, ep1/blender/look.py finish().
- Bell (delivery 1) done: `tests/ep3_preview/balangiga/bell/` hero_turn_000..315, trio_front, trio_34, hero_detail_emblem/
  crown/mouth, hero_swing_pose; sheets contact_bell_turn.jpg, contact_bell_detail.jpg. Emblem = cross on stepped base,
  bare forearm (Christ) over a flaring habit sleeve with hem + forearm (Francis), open hands; plain cross on the back;
  illegible lettering band; six canons + central loop; clapper with ball and flight. Bronze: curvature attribute 'curv'
  (R wear, G cavity, computed in Python: EEVEE has no pointiness) + AO node for verdigris; metallic kept low (0.35).
- balangiga.py built (one script; kit pattern of ph_town.py). Run (cards):
  `CARDS=1 ERA=1901 CAM=slip [FRAME=48] blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/balangiga.py -- tests/ep3_preview/balangiga 50`
  Fixed on the way: frame_wall inner faces were bow-tied (black GTAO triangles); cornice box covered the belfry floor;
  scorch planes were placed at 2x BF. Bent-normal GTAO off, gtao distance 0.8.
- Layout decisions: tower at the facade's SW corner, belfry interior 5.1 m, arches 1.6 m; hero b1895 in the S arch, b1889
  E, b1853 N; headstock = the beam itself (rotates in stone gudgeons), lever + rope on the room side (local -y). Slip
  start = close on hero from inside; f48 = co3 framing (camera in the W arch, 15 mm, looking E); exits W over the square.
  2018 slip = same path transformed by (hero headstock 2018) @ (hero headstock 1901)^-1, so the wipe lines up.
- Breakfast: no seated soldier sprites, so standing at the benches; forced back view (POSE cell tb2) in that camera.
- Debug hook: WB=<script.py> is exec'd just before rendering (used for workbench/AO tests). NOSUN, NOBOUNCE env flags.
- Round 1 of set stills done (50%): bal_1901_slip (f0 close), bal_1901_slip_f48 (co3 match), bal_1901_empty_belfry_empty
  (co4), bal_1901_high, bal_1901_breakfast, bal_2018_bell2018, bal_2018_crowd2018, bal_2018_slip (lines up with the
  1901 close). Sheets: contact_sets_1901.jpg, contact_sets_2018.jpg.
- Swing: amp 38 deg, period 1.3 s (24 deg/1.7 s gave one weak strike: clapper moved with the bell). 3 s test at 12 fps:
  bell/swing/0000-0035.png, swing_test_12fps.mp4, contact_swing.jpg; strikes logged in bell/swing_strikes.txt
  (12 fps frames 11, 15, 21, 29). balangiga.py keys the same sim on the hero headstock (SWING=1, SWING_AMP, SWING_T) in
  slip/bell2018 moves and writes <move dir>/strikes.txt.
- Open: belfry interior stone reads pale/flat vs co3 (needs warmer stone, blocks, a dust shaft); ropes too thin to read;
  co4 scorch is blotchy (planes with noise alpha) rather than the plate's soot streaks; 2018 pigeons don't fly yet; no
  dust volumes; 2018 church is the 1901 model with GI roofs; the bell2018 rope reads stiff.

## Round 2 (Nov 29, set agent #2): impact pass, pigeons, rigs, previews
Spec: `C:\15minhistorystyle\projects\American_Imperialism\ep3\COLD_OPEN_SHOTS.md`.
- Pigeon card set DONE: `tests/lookdev/assets/sprites/c_pigeon/` (18 cells: ps1-3 perched side/front/back, fs1-6 side
  flap, fb1-6 from below, to1-3 take-off). Spec entry `pigeon` in cards_spec_ep3.py with `_creature`; cut_cards_ep3.py
  got a creature branch (one pixel scale for all sheets, no walk kit/turn table/human height; set.json has `creature`,
  `flaps`, `m_per_px` per group). Flow drew the four sheets at different bird sizes, so the scene sizes each card from
  real metres (ps1 beak-tail 0.34 m, fs body 0.36 m, fb wingspan 0.64 m, to1 body 0.34 m) instead of rescaling pixels.
  Wired as `'pigeon': 'c_pigeon'` in render/cards_hook.py SPRITE_SETS (never a figure root; scenes place it).
  `python ep3/tools/cut_cards_ep3.py cut pigeon`
- balangiga.py round 2 edits (in order in the file): MOVES = plan durations + 1 s handles (bell2018 8 s, crowd2018 8,
  slip 10, breakfast 8, belfry_empty 12); N is the full move in still mode too (stills of any frame see the real move).
  `stone_blocks()` material (brick texture projected by face normal, per-block tone, wear noise, sunk joints) on the
  tower shaft and belfry walls (inner warm, soffits); 2018 tower plastered cream. 2018 `church_1920s`: taller concrete
  facade in front of the old one (central bay to 17.4 m + cross, pilasters, rose, arched windows) + a second open stage
  on the tower. Heavier levers. Hero bell moved to the EAST arch (key 'S' kept; b1889 to the south arch) so the slip
  pulls straight back west and out the open west arch looking east, into the dawn sun (co3 layout on the way out).
  2018 headstock yaw 0 with a lever toward the officer (OFF18). Forest cleared within 78 m S/E; `town_1901`: ~70
  thatched stilt houses + palms round the church (the view through the arches: roofs, palms, sea).
  People: us_c9 SEATED at the benches (pa1/pa3/pb1 backs, pa2 profile across), 3 standing, `soldier_look` (table 2 seat
  1) beats pb1 > pb2 @96 > pb3 @116 (breakfast shot), `soldier_fg` soft foreground (tb1). 2018: CROWD of ~92 ph18 cards
  (seated men on the forward chair block, standing ring round the frame, lane kept clear down the aisle) + `officer`
  (officer18; rope beats read off the lever: b1 reach / b2 pull / b3 let go; pa cells from behind, pb side-on).
  `soft_rope()` NURBS ropes keyed per frame (belfry ropes lever -> floor hole, hero rope follows the swing; cut frayed
  ropes swaying in the empty belfry; 2018 lever -> officer's hands). Charred beam ends. Volumetric `belfry_volume`
  (local box, Principled Volume + noise, slip/belfry_empty only; NOVOL=1 to skip; VOLD, VOLTILE) + `dust_motes`
  (650 specks, displace drift); grey shaft spot in the empty belfry. 2018 bell rim light. Looks: dawn lower + golder,
  grey flatter, day harder/higher with less fill.
  Cameras: `cam_rig` (Track To -> `target` = aim = DOF focus object), Bezier keys (AUTO_CLAMPED ends, AUTO inner), NOISE
  F-modifiers on the camera's local rotation in crowd2018 only, motion blur on (NOMB=1 off). SHOTS dict holds the keys.
  Pigeon cards: `bird()` tracks + `build_birds()` (perched: z-billboard; flying: screen-parallel, fs mirrored by screen
  direction / fb rolled head-first when going toward or away overhead; flap + take-off flipbooks on twos; positions keyed
  per frame). 2018: 14 on the truss chords burst on the first strike (3 pass near the lens in bell2018). 1901 slip: 12
  roosting (side beams, joists, west sill, west cornice outside) lift at 2.9-3.8 s (inside) / 4.1-5.0 s (outside).
  Foregrounds: bell2018 `fg_phone_b` (woman filming at the left edge); crowd2018 `fg_phone` custom card 0.72 m from the
  lens, the bell composited into her phone screen (tests/ep3_preview/balangiga/fg_phone_pa3.png); slip the lever rope;
  breakfast `soldier_fg`; belfry_empty `rope_cut_fg`.
- Look fixes after test rounds (scratch stills, not kept): headstock `matrix_world` was not evaluated when the ropes
  were placed (all floor ends in one corner: also a round 1 bug) -> explicit matrices. Volume density 0.022 (1901) /
  0.03 (empty) + sun volume_factor 2 (SUNVOL): 0.16 washed the whole frame peach; shafts stay subtle (weak point).
  Motes 320, small, dim. Stone: per-row squash, finer wear noise (big blotches read at distance). bell2018 fg woman
  dropped (a beige blob at 85 mm); the court bounce under the bell 60 -> 22 (lip glowed). Crowd lane to the officer.
  Slip exit re-keyed (6.0 s / 7.8 s) so it never fills with tower wall. Empty belfry: plumes in the east (seen through
  the arch), end aim lowered so smoke columns rise into a sky that fills ~2/3. Breakfast camera (-38,-28,1.5) -> aim
  (10,-4.5,5.2): flag, hut, tables, church, tower in a 50 mm frame; fg soldier tb2 at the left edge; mess plume moved
  off the tower line.
- Stills round 1 (50 %): `tests/ep3_preview/balangiga/r2/stills/`, sheet `tests/ep3_preview/balangiga/r2/contact_r2_round1.jpg`.
  Render cost at 50 %: ~2.5-3.4 s/frame (motion blur + volume on), ~4 s scene build. Volume cost is small at tile 4.
- Previews: `$SCRATCH/co_r2/moves.sh` pattern = MODE=move per shot into D:/15minhistory_renders/ep3/previews/coldopen/frames/
  (2018 slip only frames 0-47, the wipe). Then `python ep3/blender/animatic_coldopen.py [wipe_frame]` -> per-shot mp4s +
  coldopen_animatic.mp4 with a synthetic strike track.
- Main-session notes on round 1 folded in (stills round 2, sheet `tests/ep3_preview/balangiga/r2/contact_r2_round2.jpg`):
  crowd 100 cards, women ~half (standing between the chair rows, 30 % of chairs seated men), sizes 0.9-1.07, more cell
  variety; breakfast smoke = 2 thin wisps (alpha 0.13) by the huts, frame left, leaning downwind, none over the tower;
  square patches low contrast (packed earth); empty belfry push ends low inside on the arch opening onto pale sky
  (bare beam, hanging straps, frayed rope, soot), far plumes only (240,70)/(300,-110), smoke alpha 0.42.
- Motion previews DONE (50 %, 24 fps, motion blur): frames kept in D:/15minhistory_renders/ep3/previews/coldopen/frames/
  (resumable); mp4s bell2018, crowd2018, slip_2018 (f0-47), slip_1901, breakfast, belfry_empty; animatic
  coldopen_animatic.mp4 (40.5 s: black 2 s + bell2018 + crowd2018 + slip 2018 f0-34 / 1901 f35-215 + breakfast + black
  1.5 s + belfry_empty; handles trimmed; synthetic strike tones). Wipe frame 35 (darkest mouth, by luminance).
  Strikes (all swinging shots, same sim): frames 26, 35, 46, 62, 77, 93, 109, 124, 140, 156, 171, 187 (+202, 218, 234 slip).
  Render s/frame at 50 %: bell2018 1.16, crowd2018 1.07, slip 2018 1.21, slip 1901 0.94, breakfast 0.68, empty 0.71.
  Caveat: bell2018 frames 0-78 rendered before the crowd re-mix (the crowd is out of frame / fully soft there).
- Still weak / next: the mouth fills ~60 % of frame at the wipe, not all of it (push the camera in ~0.4 m at 1.2-1.5 s,
  or let the cut carry it); belfry light shafts barely read (volume kept thin to avoid the peach wash; try a spot through
  the S arch with a high volume_factor); a pigeon crosses the slip lens large and sharp ~f130 (move its path off the
  lens line or soften); breakfast smoke wisps read as faint blobs on the hut thatch; bell2018 background is a soft grey
  mush (trusses unreadable at f/2.8); soot streaks a little fine/ruled; ph18_kid / vet18 / ph18_lola / priest18 missing.

## Round 3 (Nov 29, set agent #3): 3D pigeons, rope tension, review weak spots
- `pigeon3d.py` (new, exec'd by balangiga.py): low-poly rock pigeon after the Flow sheet sprite_pigeon_PE.jpg, 259 flat
  faces, 32 cm beak-tail, 65 cm span. Slate body, darker head, green/purple neck facets, two dark wing bars, dark primary
  tips, pale underwings (wing and tail are two back-face-culled sheets: grey on top, pale below), orange eye, dark beak,
  white cere, pink-red feet, dark tail band. Kit colours via the scene's mat() (matte, spec 0.15). One shared mesh +
  armature data; per bird an armature object (bones body, neck, head, tail (fans by x scale), arm/hand R+L (shoulder +
  wrist: flap, sweep, fold), leg R+L (tuck)). Behaviours baked per frame with foreach_set (fast): perched idle (head turns
  held and snapped, bobs, shuffles), take-off (7 frames: crouch, wings up, push), flight along a path (u eased in, carried
  on along its end tangent; banks from lateral acceleration; pitch from climb; glides with a shallow V now and then),
  wheeling (circle + bob, flap/glide alternating). Seeded per bird name. Studio test:
  `blender -b --python ep3/blender/pigeon3d.py -- tests/ep3_preview/balangiga/r3/pigeon`.
- Timing decision: flaps / take-off / flight on ones (24 fps) with motion blur (6.2-7.6 beats/s per bird: on twos that
  is under 2 samples a beat and strobes); perched idle stepped on twos (series life rhythm, and a pigeon's head really
  moves in holds and snaps).
- Uses: 2018 truss burst (14, on the first strike, out from under the roof; in bell2018 two cross behind the bell and
  one in front, fast, 2.1 m from the lens at the closest); 1901 slip roost (12: side headstocks, joists, west sill at the
  jambs, west cornice; they leave sideways through the side arches / along the facade, never across the lens line);
  distant wheeling birds over the square (slip end / high: 8; breakfast: 3 over the church). `near_lens_report` prints
  each bird's closest in-frame distance on every build ("BALANGIGA pigeons3d ... closest in frame") and warns under 1.5 m.
  The c_pigeon card code stays in balangiga.py behind PIGCARDS=1; the card set is untouched on disk.
- Ropes: `soft_rope` rewritten. Length per frame (taut = span; slack added), sag = the parabola of that length
  (s = sqrt(3 d (L - d) / 8), so a pull goes nearly straight and a release drops); interior points follow their targets
  through a damped spring (stiffer at the top, softest mid/bottom; 8 substeps a frame, deterministic) so midpoints lag and
  a release whips; free_end for the cut ropes. Baked to keys on every frame. Look: radius 3.2 cm (ROPE_R), a three-lobe
  hemp profile as the bevel object wound by the points' tilt (one turn per 0.21 m): the strands spiral and catch the
  light. Hero 1901 rope: taut while the lever comes down (the ringer's pull), slack 0.26 m paid out while it rises.
  2018: taut on the officer's pull (b2), slack 0.16 on the reach (b1), 0.3 on the let-go (b3); `slack_series` snaps taut
  fast and pays out slower.
- bell2018: the swing now starts at 1.3 s (SWING_PULL; other shots 0.3) so the rope jerk is in the cut (strikes 50, 59,
  70, ...); the camera opens on the headstock, lever and rope (upper right; the officer's hands bottom right), tilts down
  and pushes onto the waist by 3.2 s; camera 0.8 m (was 0.38) so the crowd's heads sit soft along the bottom; f/5 (was
  2.8); a knot of 8 people (6 women) just behind the bell.
- Wipe: SLIP_K gets a clamped key at frame SLIP_W = 31 (the swing's peak toward the lens, -37.4 deg): the camera on the
  mouth's axis 0.95 m out with a 98 mm lens (WIPE_D, WIPE_L); inner lip (r 0.219) outside all four corners at f31 (1.08 x
  the half diagonal) and f32 (1.04), identical in both eras (scratch probe). Cut 2018 f0-31 / 1901 from f32.
- Slip exit: one move: 4.4 s in the west arch -> 5.4 s just outside looking back in through it (50 mm) -> 7.0 s risen to
  the south-west (11, -19, 22) looking down north-west over the square (34 mm) -> 10 s co2 (-20, -27, 30) 28 mm.
- Shafts: room haze down to 0.007 (1901) / 0.009 (empty); `shaft_volume()` local boxes along the light through the
  arches (east 0.16, south x0.6; empty: along the grey spot through the south arch 0.12, SHAFTD), density fading to zero at
  the box sides and ends (no edges), anisotropy 0.45; the arch's shadow cuts the shaft.
- Crowd: no bare-headed ph18_man cell exists (all have the cap), so inside 3.6 m in front of the crowd camera standing men
  become women and seated men's chairs go empty.
- Empty belfry: an emissive overcast backdrop 700 m east (noise clouds #a9aaa8-#cfcfcb, SKYE) so the arch never blows
  out to a white box; two thin far smoke threads (150, -14) / (175, 14) in the arch's view.
- Soot: `streak_mat` rewritten: two streak widths, sideways wobble, taper away from the source, per-streak opacity.
- Test rounds (scratch stills in tests/ep3_preview/balangiga/r3/<ERA>_<CAM>/): the near bell2018 pigeon at 2.1 m read big and
  sharp at 85 mm -> all three cross behind the bell (closest 3.7 m); the camera at the wipe sat inside the east shaft and
  went peach -> shaft_E density keyed 0.12x until f64, full by f100, and the pull-back path moved ~0.5 m south of the
  beam (it drifts north crossing the room), so from f100 the shaft reads from the side (diagonal beams off the east arch);
  west-sill roost birds were 0.5 m from the lens line -> removed; the west cornice birds now lift 5-6 s and fly out over
  the square ahead of the lens; 3 dawn birds cross the sky outside the east arch. Closest in-frame pigeon per shot:
  bell2018 3.7 m, slip 1901 5.0 m, slip 2018 9.9 m, crowd 17.7 m, breakfast 59 m.
- Previews r3 DONE (50 %, 24 fps, motion blur) in D:/15minhistory_renders/ep3/previews/coldopen/ (round 2: *_r2.mp4,
  frames_r2/). s/frame: bell2018 0.97, crowd2018 0.95, slip 2018 1.11, slip 1901 0.92, breakfast 0.69, empty 0.68 (~17 min
  in all). Animatic `python ep3/blender/animatic_coldopen.py 32` (40.5 s; 2018 slip f0-31, 1901 from f32).
  Sheet: tests/ep3_preview/balangiga/r3/contact_r3.jpg.
- Strikes: slip / crowd2018 unchanged (26, 35, 46, 62, 77, 93, 109, 124, 140, 156, 171, 187, 202, 218, 234);
  bell2018 now 50, 59, 70, 86, 101, 117, 133, 148, 164, 180 (swing starts 1.3 s).
- Still weak: empty belfry sky through the arch is still very pale (clouds barely there, far smoke not visible): try
  SKYE ~0.25 or check the look's exposure; slip 6-6.7 s transition frame is plain earth before the square fills in;
  1901 slip f50-90 still a light peach veil on the bell; no bare-headed ph18_man cell (needs a Flow sheet); the inside
  roost birds lift out of frame (side arches).

## Round 4 (Nov 30, set agent #4): one bell clock, cuts on motion, birds seen, rope in the fist
D: (USB SSD) is damaged: nothing read from or written to D:. Frames + previews: `tests/ep3_preview/balangiga/r4/` (C:,
git-ignored; frames kept in r4/frames/<ERA>_<CAM>/). Final mp4s copied to `C:\15minhistory_renders\ep3\previews\coldopen\`
(the new default COLDOPEN_OUT of animatic_coldopen.py).
- `coldopen_edit.py` (new): the edit list + the bell's master clock (T_PULL 1.25 s, T 1.3 s, 38 deg, ramp 1 s). G = global
  frame, G 0 = bell2018's first frame (2 s of black before it in the animatic, one sting strike there, off the clock).
  bell2018 G 0-137 | crowd2018 138-262 | slip 2018 263-334 (wipe frame 334 = the peak toward the lens, a strike) | slip 1901
  335-512 | breakfast 513-661 | black from 662 (a strike) 1.5 s | belfry_empty (off the clock, its own frames 24-263).
  Every cut lands at swing phase ~0.43-0.48 (just before bottom dead centre, the bell moving toward local -y: toward the
  officer / the bell2018 and slip lenses, screen right in the crowd shot), never at rest.
- balangiga.py: a render on the clock runs local frames 0..N-1 = G_START.. (both slips share one move, local 0 = G 263,
  wipe local 71); the swing sim runs once over global 0..G_START+N and is sampled at G_START+f (phase, amplitude, clapper,
  rope, officer beats continue across cuts); strikes.txt has the local list and a 'global' line; MODE=move renders only
  the frames the edit uses. NOCLOCK=1 = the old per-shot sim.
- Cameras: bell2018 5.75 s (pull 1.25 s, tilt down to the waist by 3 s); crowd 5.2 s; 2018 close 3 s: 72 mm 2.8 m back so
  the whole bell swings away / toward / away, then the push into the mouth (98 mm, 0.95 m on the mouth axis at the wipe);
  1901: straight back on the axis (lever + rope 24 deg off the lens line), west arch, outside looking in, then one
  rising, retreating move SW with the aim held on the belfry (the tower never leaves frame, no bare earth) to the co2
  composition (-38,-44,24) -> (0,-2,4) 35 mm: tribunal + flag + huts left/mid, church + tower right, sea beyond; seated
  soldiers ~27 px, standing ~36 px at 50 %. Focus distance keyed per frame on the swinging bell's waist (bell2018, slip;
  slip hands over to the aim outside), slip f/3.2. Shaft_E thinner and later (0.1 until wipe+70, 0.55 by wipe+105).
- Pigeons (pigeon3d.py: Pigeon(track=fn(t)) for camera-relative flight). bell2018: 12 off the truss chords on the first
  strike, 10 into the sky band beside / above the bell 11-17 m out and away under the eave, 2 toward the lens peeling at
  ~3-4 m. crowd: 4 crossing in front of the facade. slip 1901: 3 off the east arch sill as the pull back starts, out east
  along the lens axis; 4 off the west cornice as the camera clears the arch, flying out ahead of it toward the square
  (held in the lower frame 6-10 m out, then peeling down over the square); dawn crossers; wheelers over the square.
  breakfast: 2 on the parapet, 2 crossing the square 14-18 m out, a flock of 9 off the parapet on a ring ~2.5 s before
  the cut, in over the square to 15-21 m. 'readable' = in frame and wingspan >= 24 px at 50 % (occlusion not tested),
  logged per build ("BALANGIGA readable birds").
- Rope/officer: the officer18 rope cells carried a drawn rope (that, plus the 3D rope, was the "weird" arm):
  `ep3/tools/officer_rope_cells.py` writes pa1n..pb3n (drawn rope erased) and measures the fist anchors (topmost rope
  pixel touching skin): OFF_FIST pa1 (202,43), pa2 (225,162), pb1 (226,53), pb2 (222,158). The officer's POSE uses the
  n cells (patched into his card's cell table in memory; set.json/cells.json untouched). The 2018 rope is built after the
  cards are installed: a pre-pass steps every frame, reads the officer card's matrix, vertices and drawing, maps the fist
  pixel to the world and pushes the end 7 cm further along the view ray (same screen point, behind the card plane), so
  the drawn fist covers the rope's end: the rope reads as going into the hand, never over the arm. Let-go (b3): the end
  hangs between him and the lever, slack 0.34. Rope radius 2.2 cm (ROPE18_R). Before the first pull he holds it up (b1).
- Empty belfry: the sky backdrop moved from 700 m to 130 m (the look's haze, start 30 m depth 500, washed it white),
  stronger cloud ramp; the far smoke threads nearer (75/92 m past the tower).
- Test stills (r4/test/), then the full render (50 %, motion blur, 902 frames, 13.4 min incl. builds; s/frame ~0.7-1.1;
  the officer fist pre-pass adds 9-18 s per 2018 build). One fix round: the exit lens 42 -> 30 mm at the arch (the tower
  wall filled the frame) and the strike on the cut to black added to the animatic track; 1901 slip re-rendered (2.8 min).
- Readable birds (frames with >= 1 / >= 2, of the shot's frames): bell2018 49/35 of 138 (2.0 s; max span 342 px = the
  peel-off birds), crowd2018 47/36 of 125 (2.0 s, ~35-44 px), slip 1901 149/143 of 178 (6.2 s), breakfast 68/39 of 149
  (2.8 s, max 64 px). 2018 slip: none (the burst is over by then).
- Cuts (cuts_r4.jpg): bell2018|crowd G137|138 phase 0.43|0.46; crowd|slip G262|263 0.44|0.47; wipe G334|335 0.74|0.78
  (334 = peak toward the lens + a strike; clapper and lip continue); slip 1901|breakfast G512|513 0.45|0.48 (deliberate
  hard cut). Animatic strikes: steady every ~15.6 frames from the first ring (G 49) to the cut to black (G 662).
- Outputs: r4/contact_r4.jpg, r4/cuts_r4.jpg, r4/coldopen_animatic_r4.mp4 (41.08 s, ffprobe OK) + per-shot *_r4.mp4,
  all copied to C:\15minhistory_renders\ep3\previews\coldopen\. Animatic: `COLDOPEN_OUT=<dir> COLDOPEN_TAG=_r4 python
  ep3/blender/animatic_coldopen.py cuts` (frames from COLDOPEN_FRAMES, default r4/frames).
- Still weak: the 2018 push into the mouth is fast (2.6 m -> 0.95 m in ~1 s, low under the waist); the crowd shot's bell is
  small and soft behind the phone at the cut in, so the matched direction barely reads there; ~0.5 s of tower wall at
  the arch exit (f160-170); breakfast birds still small (the flock reaches ~15-20 m only at the cut); co2 end: the huts
  are cut at the bottom-left edge and the soldiers are grey blobs ~25-35 px; bell2018 hand near the lens is a soft
  upscaled card (only the fist and forearm in frame); empty-belfry clouds are faint but no longer white.

## Round 5 (Nov 30, set agent #5): polish pass on Ellis's round 4 notes
Frames + previews: `tests/ep3_preview/balangiga/r5/` (C:, git-ignored; frames in r5/frames/<ERA>_<CAM>/). Master clock and
the edit list unchanged (all cuts and the wipe frame G 334 / strike stay where they were).
- Arch exit (SLIP_K): the camera leaves the west arch on the bell's axis with the arch centred (bell + dawn through both
  arches, 50 mm at _W+3.25), then retreats/rises 11 m in 0.33 s (_W+3.58, 32 mm, aim held on the arch line) so the
  tower is ~half the frame with roofs, palms and sea round it; then (-6,-28,21) and co2. r4 had ~12 frames of plain
  wall (the aim slid onto the tower centre from 4 m out); r5 has ~3 wall-heavy frames (arch + sunlit belfry in them).
- Push into the 2018 mouth: from PUSH_T 1.1 s to the wipe the camera is keyed every frame (LINEAR): log distance to the
  mouth and log lens follow g(u) = 0.4u + 0.6u^2 (eases in, accelerates gently, 1.6x mean rate at the wipe); direction
  turns onto the mouth axis. The wipe key (clamped) is unchanged.
- Crowd cut-in: 50 mm, aim CR_A0 (bell right of centre, sharp at the cut, the swing reads); her raised phone (CR_PH,
  1.4 m) soft at frame left. Focus keyed per frame: bell -> phone at 1.1-1.8 s (a slight pan left onto her) -> bell by
  4.0 s while the lens eases to 35 mm and the crowd opens. f/2.
- bell2018 officer: `ep3/tools/officer_hires_cells.py` writes c_officer18/hi3/ (3x crisp upscales of pa1n..pb3n:
  colour bled over the soft edge, Lanczos, unsharp, alpha edge tightened; other cells copied). In bell2018 the
  officer's set dir is swapped to hi3 after the hook installs the cards (NOHI=1 to skip); the fist pre-pass scales
  OFF_FIST by image width / cells.json w. Camera opens 0.65 m further back on 80 mm (fist ~0.68x the r4 size; his
  cap/shoulder now at the right edge), pushes to the waist by 3.0 s as before.
- Breakfast birds: three pigeons on the near nipa hut's upper thatch skirt (frame left, ~19 m, ~45 px span), perched
  from the start, lifting on the last ring >= 62 frames before the cut and flying off right over the square; the tower
  flock (9) now ends 9-13 m out at 0.9-1.8 m above the lens (in frame), dur 2.1-2.5 s: big (to ~110 px) at the cut.
- co2 end: CO2 (-46,-52,28) -> (-4,-4,2) 35 mm (projection check in scratch proj.py): both huts with tables lower
  left/centre, tribunal mid-left, flag centre, church + tower right, sea beyond. Soldiers a little smaller.
- Empty belfry sky: the far plume threads (round blobs at the arch) removed; the sky backdrop shader now paints soft
  cloud shapes (noise 0.03, stretched 2.4x sideways, sky #737a7e -> cloud #d9d9d3, lighter toward the horizon) and three
  thin smoke columns (gaussian across y, widening + leaning with height, noise wobble, fading above 60 m; #4a4743).
- Process: stills (r5/contact_r5.jpg, r5/cuts_r5.jpg) + one fix round (exit faster, phone kept in frame during the
  rack, flock end points lowered into frame, sky contrast up), then the full render: 50 %, motion blur, 902 frames,
  12.8 min incl. builds. Animatic: `COLDOPEN_FRAMES=r5/frames COLDOPEN_OUT=r5 COLDOPEN_TAG=_r5 python
  ep3/blender/animatic_coldopen.py cuts` (41.08 s, 986 frames, aac strikes; ffprobe OK). mp4s copied to
  C:\15minhistory_renders\ep3\previews\coldopen\. r4/frames deleted after the check (r4 mp4s/sheets kept).
- Own pass (frame-diff scan of every shot: no pops/flicker spikes; the r4 'spike' at 1901 f78 is the swing revealing the
  sky). Still weak: ~3 wall-heavy frames at the arch exit (f152-154, the arch + belfry in them); the crowd's cut-in has
  her blurred head large at centre-left (the bell reads sharp at centre-right); the smoke columns in the empty belfry
  are straight-ish dark streaks (could use more wobble/taper); the officer's hi3 cells are upscales (crisper edges,
  not new detail: a true fix is a close-up fist drawing from Flow); breakfast hut birds are ~25-45 px (perched on the
  far side of the roof skirt from the camera at times); co2 soldiers ~22-30 px.

## Dec 2 warning (main session)
The round 6 cut gave `c_bal_man` real stands (s000-s180) and removed `stand_h`. Any shot that used pa1 as bal_man's
default stand will pick up the new stand. Check the cold-open bal_man cards on the next render.
