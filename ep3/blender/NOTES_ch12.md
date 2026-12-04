# Ep 3 ch 12 "He Has, We Have": Allentown 1777 + Samar burned (progress log)

Contract: `C:\15minhistorystyle\projects\American_Imperialism\ep3\scenes\ch12_BUILDSPEC.md` (wins over ch12_SHOTS.md).
Frames: `tests/ep3_preview/ch12/<cam>/` (C:, git-ignored). mp4s: `C:\15minhistory_renders\ep3\previews\ch12\`. Nothing
committed. Never D:.

## Files
- `allentown.py` the driver (kit setup from church_scene.py, `descent()`, `swing()`, `lean()`, the camera bake, the render
  loop). `CAM=door|lower|crackL|samar12`, MODE still|move, FRAMES=, SAMPLES, NOMB, PX.
- `allentown_kit.py` MB mesh builder, `bell_1777()`, `rope()` (POLY spline, keyed per frame, straight spans), `coil()`,
  `card()` (the hook's card material + a horizontal lantern ramp), `horse77()` + `horse_idle()`, `conestoga()`, `soft_mat()`.
- `allentown_interior.py` A2/A3 set, rig, men, ropes, lantern. `allentown_exterior.py` A1. `allentown_samar.py` S1.
- `ch12_edit.py` the edit list on the recorded VO; `animatic_ch12.py` per-shot mp4s + the animatic.
- `ep3/tools/ch12_cells.py` -> `ep3/blender/assets/ch12_cells/` local cell copies: hand_pa3n (drawn rope stub above the
  forward fist erased), elder_pa2 (stray second lantern masked; a 3 px dark bail drawn fist -> lantern ring: the drawing
  left a gap, the lantern read as floating), farmer_pa3n (copy).
- Run (one Blender at a time; the wrapper waits while another Blender runs):
  `LOOK_V2=cardlight,levels,rim,grade[,fgdark] CAM=lower blender -b --python render/utf8.py --python ep3/blender/look_v2.py
   --python render/cards_hook.py --python ep3/blender/allentown.py -- tests/ep3_preview/ch12 50 move`

## Dec 2 log
- Built in the spec's order: bell on its own (ratio 1.19 / 0.91 = 1.31), interior + lantern, cards, ropes, the A3 T = 0
  still against the contract, A2, horse + team + A1, S1, then two still rounds (`tests/ep3_preview/ch12/stills_r1`,
  `stills_r2`: contact_r*_a.jpg = A1/A2/S1, contact_r*_crack.jpg = A3 at T = -1, 0, 2.84, 4.7, 6.7, 9.2).
- **A3 contract (printed every build, full-frame px):** T=0 lip width 322 (317 +/- 8), axis x 636 (634 +/- 8), lip y 54.8 %
  (55); T=5.7 lip 37.5 % (38); T=7.7 35.2 % (36 +/- 1); opening's near edge 38.3 %; H1 body 16.7 % of the visible 960,
  fists 80.4 %, hat 88.7 %. Falls 34.1 and 24.9 deg above horizontal in the world (fall 2 is 25, not 28: the hand's
  measured fist is 1.50 m up, not 1.38). The axis wanders +/- 10 px with the swing (pendulum from the blocks).
- **Fists:** CH12_FIST farmer_pa3n (270, 128), hand_pa3n (254, 130) (set.json has pa3 None for the hand). Rope ends are
  mapped from each card's per-frame matrix (no pre-pass needed: the scene keys the cards itself) and pushed 2 cm behind
  the card along the view ray.
- **Cards are built by the scene, not by the hook** (the leans about the heel, the light parented to the elder, the fist
  mapping need exact control). Same material as cards_hook (`sprite` node), so look_v2's card nodes install on them.
  The cards cast their own (CLIP) shadows: the lantern is within ~5 deg of the lens axis as seen from the men, so the
  cards face it and their shadows are full silhouettes on the wall (the spec's shadow proxies were not needed). The
  elder casts none.
- **Lantern:** point light at the drawn panes (393, 344) + 3 cm toward the lens, 170 W, radius 0.035, flicker 8 Hz noise +
  0.4 Hz sine; a 6.5 cm tin base disc under it (a pierced lantern throws no light straight down: it kills the blown
  floor pool under it); the glow quad on the panes; bloom. Gap bounce = 0.36 x key (spec 0.12: at 0.12 nothing in the
  gap read). World ambient #1a2740 x 1.6; the sky the camera sees set to #0b1120 (a seam at the window reveal showed it).
- **Interior look switches:** `cardlight,levels,rim,grade` (+ `fgdark` in A2). `contact` dropped indoors: its ellipse sat
  as a dark blob on the lantern-lit floor; the cards' real cast shadows ground them.
- **Spec geometry that could not be met (deviations):**
  - A1: with the camera at (-13, -9) and the team on (-0.94, -0.34) from (-1.5, -3), the team lies across the sightline and
    hides the door for the whole truck. A brute-force layout search found no wagon position with the spec camera that
    keeps the leader's head big in the left third AND the door clear. Now: camera rig (-2.02, -14.36, 1.4) facing the
    gable 16 deg off square, door 11 deg right of centre; rear axle (-2.25, -2.25), tongue at 261 deg (toward the lens's
    left); the near side (horse's left) is frame left; the rig slides forward 1.4 m along its aim during the 1.2 m truck
    (starting forward put the head beside the lens). The farmer starts by the near-side rear corner (-0.87, -1.55): 1.6 m
    to the door (not 2.95) straight away from the lens on fa1-fa6 x 4 frames at 1.2 m/s, threshold at 16.55.
  - A1 head toss moved 14.9 -> 13.1 s (TOSS_T): by 14.9 the truck has taken the leader's head out of frame left.
  - A2: the foreground bench + hat at (2.3, -4.6) is outside A2's frame for the whole shot (and below it), so it is never
    seen; moving it into frame put a black slab across A3. Left at the spec position.
  - The elder at A2's start covers ~18 % of the frame (spec <= 12 %): kneeling 2.8 m from the lens with the lantern at
    (-1.3, -3.4), his head lands mid-left. fgdark softens him; not moved (the lantern position fixes the wall shadows).
  - Small bells: the spec's tops (-0.35 / -0.45) at (0.25, 0.45) / (-0.35, 0.55) sit under the sight line past the near edge
    and behind the big bell from both lenses. Raised to tops -0.16 / -0.22 at (0.52, 0.62) / (-0.56, 0.66) on a higher heap.
  - A2 end: the haulers are not cut at the chest by the top of frame (the camera's rise and tilt keep them whole).
  - S1: ch 8's burned kit does not exist; S1 is a stand-alone burned lane (ash rectangles, charred stilts and beams,
    collapsed frames, fence stubs, mounds, scorched palm + banana, roofless church shell with soot fans and a broken
    gable, grey hills, no volcano, no figures). Swap in ch 8's kit when it exists.
- **Rope pay-out poses (not cut yet):** today each man has one rope cell (farmer pa3n, hand pa3n); the pay is a card lean
  (2.5 / 2.0 deg forward over the pay, a 3-frame lean back 0.5 deg past upright at the check, H2 3 frames late, on twos).
  When `pa77_farmer P4` / `pa77_hand P3` (4-frame pay-out cycles at bearing 90) are cut: swap them in in
  `allentown_interior.py` MEN (cell per frame through each pay: frames 1-2-3-4 over the 1.1-1.2 s pay, frame 1 held on the
  check), add each new cell's fist to CH12_FIST, and drop the lean to ~1 deg. P5 (kneeling at the bell) would go at the
  opening's far-left corner, facing +x.

## Motion previews (Dec 2, 50 %, 24 fps, motion blur)
- Render: crackL 245 fr 101 s, lower 176 fr 95 s, door 151 fr 84 s, samar12 228 fr 101 s (~0.4-0.55 s/frame + ~3 s
  build each; ~7 min in all). `python ep3/blender/animatic_ch12.py` -> `C:\15minhistory_renders\ep3\previews\ch12\`
  ch12_door / lower / crackL (528x540) / samar12 .mp4 + ch12_animatic.mp4 (890 frames, 37.08 s: A1 103, A2 129, desk slug
  245, A3 185 with the Balangiga half as a dark panel, parchment slug 24, S1 204; VO 12.30-39.84 under A1-A3). All
  ffprobe'd. Contact sheets copied there (contact_r1_*, contact_r2_*). Frame folders deleted.
- Frame-diff scans: no pops in A1/A2/A3; S1 spikes only at f24-52 (the veil parting, intended).
- Checked by eye: A3 fist strip f24-98 (the fall stays in H1's drawn fist on every frame, no gap, never over the forearm);
  the gap's straw and small bells show from A3 T ~ 1 s and at A2's end; A1 walker reaches the doorway at the cut (f127).

## Still weak / not fixed
- S1 smoke threads are faint against the grey sky (soft puffs, low contrast); S1 overall is sparser than the ch 4-5 bar.
- A1: the driver stands on the near (frame-left) side behind the near leader and is hardly seen; the leader's head
  toss reads small (f41-52); breath steam faint; horses read dark (their near flanks blue by spec), harness hard to read.
- The lantern-lit floor and lifted planks are the brightest area of A3's lower third (physically right for a lantern on
  the floor, but they pull the eye from the bell); the bell's near side sits ~40 % luminance, not 60-65 %.
- The men's pay is a card lean only (no hand-over-hand) until the P4 / P3 pay-out sheets are cut (see above).
- Mirror test (check 28) not run: the Balangiga half does not exist yet.

## Fix round r3 (Dec 2, coordinator review of round 2)
1. Floor streaks: boards now flat (the +/-0.4 deg facets lit at a grazing angle read as hard streaks), straw blades
   cleared within 1.6 m of the lantern, the lifted-plank stack moved to (1.55, -2.2) and laid along y (out of the pool).
   Lantern 170 -> 120 W. The pool is a soft round falloff.
2. Bell: warmer, lighter bronze (#5e4528 / lip #9a7a46, metallic 0.25) + `bronze_rim()`: a shader rim (Layer Weight
   facing x the normal's turn) warm on the lantern side (RIMW 0.38) and cool toward the window (RIMC 0.18). No extra
   light. The bell is now the brightest thing after the flame. (No crack: the spec forbids one in 1777.)
3. Samar: haze clears f20-f33; coral-stone ochre facade, charred black jambs/lintels + bigger soot fans, broken gable,
   shrubs on the ledges and at the foot; warm low sun (3.4, 1.5 deg, from the right) and long shadows; warm ash earth;
   seven more pulsing embers; darker smoke threads; four burnt palms with drooping fronds; foreground toppled stilt frame
   (left) and a tall charred post (right).
4. A1: driver moved to the off wheeler's shoulder (frame right): every near-side spot hid behind the near leader. The
   farmer now starts at (0.55, -1.9), right of the driver's line. Steam brighter (alpha 0.85, emit 0.95).
5. A2: lantern at x -1.5 in A2 only (A3 keeps -1.3: at -1.5 it leaves A3's frame); the elder is ~10 % of the frame. The
   bench + hat at (0.5, -3.1) in A2 (lower right from mid-shot on); A3 keeps the spec spot.
- Stills r3: contact_r3_a.jpg, contact_r3_crack.jpg, contact_r3_door_final.jpg. Re-rendered all four shots (all changed):
  crackL 106 s, lower 97 s, door 85 s, samar12 113 s. `CH12_TAG=_r2 python ep3/blender/animatic_ch12.py` ->
  ch12_<cam>_r2.mp4 + ch12_animatic_r2.mp4 (890 frames, 37.08 s), ffprobe OK. Frames deleted.
- Still weak: Samar's facade is a flat front (little depth), smoke threads still light; the A1 driver now stands on the
  off side, not the near side (deviation); the A2 bench and hat appear only from mid-shot on.
