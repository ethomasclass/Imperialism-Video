# Ep 3 ch 8 "The War Nobody Named": the trenches (A1-A2), the village before and after (B1-B3), Igbaras (C1-C3): build log

Spec: `C:\15minhistorystyle\projects\American_Imperialism\ep3\scenes\ch8_BUILDSPEC.md` (wins over `ch8_SHOTS.md`). Nothing
committed. Look v2 (`LOOK_V2=all`, look_v2.py loaded before the hook). Progress log below: resume from the last line.

## Progress
- Dec 2: read the spec, brief, plates, kit (ph_town.py, cards_hook.py, look_v2.py, ch67.py scard). Copied
  `ep2/blender/ph_town.py` -> `ep3/blender/ph_town3.py` (Ep 2 file untouched).
- Dec 2: ph_town3.py switches written (CH8V BURNED FLEE VOLCANO LOOK=ash VEIL EMBER, CAM ch8v ch8step samar, F0/F1); the
  ch 8 pieces live in `ep3/blender/ph_town3_ch8.py` (exec'd by ph_town3.py). `ch8_edit.py` (timing, breath, EDL) and
  `ch8_kit.py` (shared start/finish for ch8_trench.py / ch8_igbaras.py) written.
- **A2 geometry problem (spec 4.4):** from the floor of a R=26 m circular trench at z -0.8, a look at bearing 14 from theta -12
  runs into the inner wall within 2 m (the trench bends right; 26 deg off the local tangent). Hat 1 on the OUTER firing step
  at 3.2 m (bearing ~-22) and walkers on the far berm (bearing +6..+18) are ~30-40 deg apart: they cannot share an 85 mm
  frame (24 deg). Fix (framing wins): camera back at theta ~-18, look starts left (hat 1 at x ~0.3), walkers start on the
  outer berm nearer (theta ~18, where the trench still shows its floor), and the camera **pans right ~15 deg** with the
  push while it racks, so the walkers stay in frame as they walk away round the bend. Logged numbers below once tuned.
- A2 camera solved on paper: hug the OUTER wall (theta -18, rho +0.35, z -0.8) so the firing step runs along the left of
  frame; hat 1 at 3.2 m is then only 2 deg left of the tangent. Look bearing -13.8 -> +3 (pan 17 deg, mostly linear),
  walkers from theta 18 (17 m, ~35 % of frame height, shrinking to ~26 %). Env A2_TH/A2_RHO/A2_L0/A2_L1/W_TH0.
- C1: the spec's roadside wall at y -44 and the wheel at 2.5 m sit below the frame (aim z 5.2 = pitch +4.5, bottom edge
  -9 deg). Wall moved to y -38.6, wheel (r 0.62) to 2.9 m in front of the start. Seated sentry: round-4 cup cells ph1-3
  are in (mouth/chest/knee): he lowers/raises the cup once (ph3 > ph2 > ph1 hold 2.7 s > ph2 > ph3), 2-frame crossfades.
  His card is 1.36 m (hat top 1.36): equal brim width with pe1 would need ~1.6 m (the seated cells are drawn big).
- ph_flee_pair (round 4) is in: B1's family = c_ph_flee_man + c_ph_flee_pair (mother leading the boy, one card).
- Runners: `tests/ep3_preview/ch8/still.sh <script> <cam> <frame> [ENV=..]`, `run_moves.sh` (SHOTS=...), then
  `python ep3/blender/animatic_ch8.py`.
- Stills, 3 rounds (Dec 2, 50 %): fixed a 2D/3D vector bug in each file; the still-mode camera now keys every FRAMES entry.
  B1: two kit palms removed in CH8V (they crossed the tower), carabao sunk to its back, fg banana smaller, f/2.8 (f/5.6
  left the 2.5 m banana sharp). B2: mango canopy burned off (bare charred limbs), tower cap and jars sooted (no warm
  accent), burned bananas = stems with hanging rags (drooped umbrellas read as domes). B3: mortar to the right third, ash
  patches toned down, ground greyed 55 %. C1/C2: church cut to a shallow front (its long nave showed a flat grey west
  wall in both), tree masses kept out of the gap so the tank sits on the pale horizon, L2 140 W, stain glossy.
  A2: final camera theta -18, rho 0.2, z -0.8, pitch 4.5, look -12 -> -6, hat 1 at 5.0 m on the step (3.2 m filled 45 %
  of the frame and sat off the left edge), walkers from theta 10 (14 m, ~40 % of frame height at the start).
- **Match test (checklist 19):** edge maps of B1 and B2 at BV 192, best tower alignment at shift (0, 0) px.

## For ch 12 (Samar): the reusable BURNED kit
`ph_town3.py` + `ph_town3_ch8.py` give any view of the town burned. Ch 12's S1 (today a stand-alone build in
`allentown_samar.py`) can switch to it with:
```
WAR=0 CH8V=1 BURNED=1 VOLCANO=0 LOOK=ash EMBER=1 VEIL=1 FLEE=0 CAM=samar SAMAR_POS=x,y,z SAMAR_LOOK=x,y,z SAMAR_LENS=35 \
SAMAR_SECS=8 SAMAR_PUSH=2.0 MOVEDIR=samar  blender -b --python render/utf8.py --python ep3/blender/look_v2.py \
  --python render/cards_hook.py --python ep3/blender/ph_town3.py -- <out> 50 move
```
- The treatment runs over `HUT_INST` (every kit hut + the CH8V hero cluster): ash bed + scorch ring, 4-9 of the hut's own
  posts charred/snapped/leaning, 1-2 fallen beams, charcoal; fence stubs; bananas within 15 m browned to rags; palms within
  20 m singed (5-7 hanging fronds), lower trunks charred; the church sooted, nave roof 2/5 tiled + rafters, convento to
  rafters, door burned out, tower whole. All from their own seeds: B1/B2 match pixel for pixel (tested).
- `CAM=samar` (default pos -19,-3.2,1.5 looking at -12,14,2.4, 35 mm, eased 2 m push) is a placeholder: the ch 12 planner
  sets SAMAR_POS / SAMAR_LOOK. `EMBER=1` lights the ash bed nearest the camera (emissive coals + a flickering point light);
  `VEIL=1` puts a 6 x 4 m smoke sheet 1.5 m in front of the start that fades from alpha 0.9 to 0 over 2 s.
- Not rendered by me (no samar still): run one still first.

## Motion previews (Dec 2, 50 %, 24 fps, 24 samples) - DONE
mp4s (ffprobe-checked) in `C:\15minhistory_renders\ep3\previews\ch8\`: ch8_a1 (262 f), ch8_a2 (300), ch8_bv (541: B1 BV 0-189,
the 4-frame flash at 190-193, B2 to 540), ch8_b3 (144), ch8_c1 (403), ch8_c2 (312), ch8_c3 (144), `ch8_animatic.mp4` (2798 f,
116.6 s, chapter WAV with the 2.5 s breath and the seven voice gaps as silence, DESK/EXPL/open/reply/logo slugs),
`ch8_contact.jpg` (stills). Render times incl. build (final runs): a1 136 s, a2 168, b1 258, b2 344, b3 154, c1 198,
c2 131, c3 57 (~24 min). Frame folders deleted. Re-run: `SHOTS=... bash tests/ep3_preview/ch8/run_moves.sh` then
`python ep3/blender/animatic_ch8.py`.
- Late fixes before the final runs: B1 fence along the lane stops at (-4, 5.5) and the family starts at (-4, 4) (the fence
  hid them); A1 hides A2's bright smoke bank (it hung over the blockhouse); A1 smoke sheets thinner, kept off the
  blockhouse; Igbaras ground runs to the ranges (a pale band of sky showed under them); A2 walkers from theta 13, pitch 5.5.

## Still weak / open
- A2 departs from the spec: hat 1 at 5 m (not 3.2), camera pans -12 -> -6 deg, walkers start at 15 m (~38 % of frame
  height, not 24-27 %) and are not darkened; the inner wall is a large soft dark slab on the right (~25 %); late in the
  clip walker 2 drops behind it. Wattle at left is big.
- B1 family is small (~40 px at 50 %) and pale; still crossed by a few fence posts. B2 foreground (greyed lane/yard) is a
  broad plain area. Tiny smoke threads barely read at 50 %.
- B3: pot and mortar read, but the ash patches look a little like scraps; the step's soot is not visible; no smoke seen.
- C2: the drip is ~2 px at 50 % (honest at 85 mm / 28 m); the stain/puddle barely reads; church front is a flat grey
  plane on the right (~25 %). C1 seated sentry's hat brim ~20 % narrower than the standing man's (hat top 1.36 m).
- Hook kit checks not printed per frame; A2 uses the H kit (walk_away34) per CARD_EXTRAS.
- ch 12 samar camera not rendered.

## Round 2 (Dec 2, coordinator review) - DONE
- A1: volunteers on the near parapet (us_vol99 static cards: 4 standing, 2 seated on the crest; ~1/3 of the frame), a far
  line of men on the firing step with only campaign hats over the crest, rifles resting on the parapet (no firing), a plain
  red/white swallowtail guidon in the wind, a distant fire's smoke column, three more birds, glossy puddles and green tufts
  in the cracked mud. (Spec 4.3 said "nobody in this shot": overruled by the review.)
- A2 restaged: camera on the inner lip (theta -5, rho -1.3, z 1.2), 50 mm f/2.8, look 0 -> 4 deg, pitch -3; the walkers
  go away round the bend toward the blockhouse in 3/4 back (13 -> 23 m), the far wattle and trench are mid-ground, the
  hero hat lies on the parados at the bottom-right edge (5 m), rack 94-118 hat -> walkers. No wall slab; the A2 smoke
  bank/sheets hidden (they read as hard pale sheets); the far fire smoke shows behind.
- B1: lane's first leg re-routed (-28,-16) -> (-17,-5), straight away from K through the fence's gate (gap 3.2 m);
  the family walks it 15 -> 21 m from the lens (~22 -> 17 % of frame height), sunlit, clear of posts; f/4. Carabao moved
  to (-29.5,-9.5). B2 re-rendered with the same lane (match kept).
- B2/B3 smoke: darker grey threads (alpha 0.55, r1 1.7) that read against the ash haze; B3: two small threads and 7
  glowing coals + a flickering warm point light between pot and mortar (B3 smoke still faint).
- C1b (new, 192 f, 70 mm from (-6.4,-15.5)): the two sentries close; C1 wide runs 57.80-64.30, C1b 64.30 to the slot.
  The seated man drinks at the cut and lowers the cup. Seated cells now at the standing man's px scale: brims match
  (117-118 px); hat top 1.61 m; the bench raised to 0.49 m.
- C2/C3: the church front has dark mortar between stronger coral courses, pilasters with base, capital and joints, a
  coursed west flank (shallow front, so C1's gap stays clear), a cool area fill in C2; drop 3 cm, ring to 0.46 m, puddle
  0.7 m with a warm lantern glint. C3 is now dawn: low warm sun from the east (frame right), cool shadows, sky blue to
  peach, lanterns dark.
- Renders (50 %, shared Blender with ch9): a2 487 s, b3 382, c2 140 (rerun), c1b 263, a1 348, b1 277, b2 352, c1 208,
  c3 58. mp4s `*_r2.mp4`, `ch8_animatic_r2.mp4` (2798 f, 116.7 s), `ch8_contact_r2.jpg`; ffprobe-checked; frames deleted.
- Still weak: B3 smoke faint, coals read a little like coins; C2 drip ~3 px at 50 %; a soft dark mass right of the tank
  in C2; A2 walkers' feet occasionally show over the crest late in the shot (not checked frame by frame).

## Round 3 (Dec 2): FIXES_V2 #16, the walking woman in B1 (Ellis: "it looks kind of weird, that whole animation")
Progress log (resume from the last line).
- Diagnosis (ch8_bv_r2 frame by frame, BV 120-143): (1) a scale pop: card_extras sizes a cell by the stand cell's px height
  (744) while the hook uses set.json stand_h (640), so she jumped 16 % taller whenever card_extras' pick matched the hook's;
  (2) cadence: card_extras treats a whole kit as ONE step, but fa1 fa2 fa3 fa2 is two (fa1 / fa3 lift opposite heels):
  her feet shuffled at ~4 steps/s while walking 0.88 m/s; (3) the man's fa4-6 are mirrors: his pole's bags swapped
  sides every step.
- Fix (ph_town3.py loads `walk_lock.py`, installed last; ph_town3_ch8.py fills LOCK): both on fa1 fa2 fa3 fa2, nothing
  mirrored, stride-locked (her 0.50 m steps, his 0.60 m), opposite twos, a 0.6-0.7 % rise on fa2, constant size.
  Motion test BV 110-150: height constant 1.73, drawings hold 6-8 frames. No 3/4-back walk for a woman exists yet
  (ph_flee_pair is still the only F1 walk-away); her three drawings change little, so it reads as a calm walk.
- B1 re-render: run_moves.sh SHOTS=b1 -> tests/ep3_preview/ch8/bv; ch8_bv_r3.mp4 = new B1 0-189 + ch8_bv_r2 from 190
  (the flash and B2 unchanged; B2 has no family).
- **Done (Dec 2):** B1 rendered (24 samples, 376 s incl. build, 217 f); `C:\15minhistory_renders\ep3\previews\ch8\ch8_bv_r3.mp4`
  (541 f, ffprobe-checked; new B1 0-189 + r2 from 190: the flash and B2) and `ch8_bv_before_after_r3.mp4` (r2 | r3).
  r2 untouched; frames deleted. ch8_animatic not rebuilt (cut the bv clip from ch8_bv_r3 in the next edit pass).
