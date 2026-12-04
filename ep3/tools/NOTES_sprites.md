# Ep 3 sprites: cutting log and the sprite facing tester

Nov 29, 2026. Nothing committed.

## Files
- `ep3/tools/cut_cards_ep3.py` + `cards_spec_ep3.py`: a copy of the Ep 2 cutter (Ep 2's is untouched).
  `python ep3/tools/cut_cards_ep3.py scan|cut|patch [us_c9 officer18]`. Scan sheets go to `ep3/cards_scan/`.
- `ep3/tools/sprite_tester.py` + `sprite_walkaround.py` (the Blender side): see "Tester" below.
- `render/cards_hook.py` SPRITE_SETS: new "Ep 3" block, `us_c9` -> `c_us_c9` and `officer18` -> `c_officer18`.
- Sets: `tests/lookdev/assets/sprites/c_us_c9/` (37 cells) and `c_officer18/` (35 cells), each with `src/` copies of
  the sheets, `cells.json` and `set.json` (`"facing": 2`, walk lists in cycle order, `walk_notes`, `scale_log`).

## What the cutter does differently from Ep 2
1. **Template lines are stripped** (`strip_lines`): Flow drew grey box outlines and ground lines on most officer18
   sheets. It keys out straight runs at least 60 px long that are thin (green 3 px above AND below) and grey. Under a
   shoe the run isn't thin, so the soles stay. A first version tested "above OR below". That ate the edges of every
   wide grey/navy area and left staircase edges on the officer's trousers, so it was fixed.
2. **Thin props survive.** The bell rope is about 3 px wide at alpha 0.6. The clean-up's one-px erosion removed it,
   and so did the figure finder's opening. Now thin structures skip the erosion (with alpha x1.5), and thin raw
   pieces are given back to the figure they touch. A free piece (the rope he lets go) goes to the nearest figure if
   it is 300 px or larger and doesn't touch the sheet edge. `drop_crumbs` no longer sees those pieces.
3. **Heights normalised.** Every cell is scaled so that a standing figure equals the set's own turnaround median
   (us_c9 673 px, officer18 629 px), so the hook's `cell h / stand h` is the true size. The scale comes from each
   standing sheet's median. If a frame is more than 4 % off its sheet's median, it's treated as a Flow slip and
   scaled on its own (officer W2i/E2i/H2i were drawn about 5-7 % small). Pose sheets use their upright figures (`_ref`)
   or the set median. Seated sheets were checked by hat-brim width against the same view on the turnaround: us_c9
   P1/P2 are within about 5-10 %, so they keep the median. Shirt area and torso height were tried and dropped: both
   depend on view and posture (P2 hunches), and they gave 0.89-1.22 scale.
4. **Codes are free text** (W1k/W2i, G1). `_mirror` makes opposite-leg front/back frames. `_notes` -> set.json
   `walk_notes` (shown on the coverage sheet).
5. A leg-tone swap to make the missing opposite contact in the profile walks was tried (quantile colour swap below
   the crotch). It left speckle and didn't change passing frames, so it was dropped. Those walks need Flow.

## Frame classification (leg crops at full size; near leg = the lighter one, us_c9's near legging is laced)
C_n / C_f = contact with the near / far leg forward; P_ns / P_fs = passing on the near / far leg.

| set | kit | Flow frames | cycle used | verdict |
|---|---|---|---|---|
| us_c9 | wa 3/4 front | W1k C_n P_fs C_n; W2i near-toe-off C_n P_ns | W1k1 W2i3 W2i1 W1k2 | support alternates, but no C_f (lopsided stride) |
| us_c9 | ea profile | E1k C_n P_ns C_n; E2i C_n P_ns crouch | E1k1 E1k2 E2i1 E2i2 | **legs don't alternate** (laced leg forward every contact); crouch dropped |
| us_c9 | ha 3/4 back | H1k C_f P_fs C_f; H2i C_f P_ns C_f | H1k1 H1k2 H2i2 (3) | half: no C_n |
| us_c9 | ga front | G1k L-fwd, R-support, L-fwd; G2i L, L, R support | G1k1 G2i1 mirror(G1k1) G1k2 | **alternates** (1 mirrored) |
| us_c9 | fa back | F1 R toe-off, L toe-off, R toe-off | F1 1-3 + mirror(F1-3) | **alternates** |
| officer18 | wa 3/4 front | W1k C_n P_ns C_n; W2i P_ns C_n C_n | W1k1 W1k2 W2i2 W2i1 | **legs don't alternate** |
| officer18 | ea profile | E1k C_n P_ns C_n; E2i P_ns C_n C_n | E1k1 E1k2 E2i2 E2i1 | **legs don't alternate** |
| officer18 | ha 3/4 back | H1k C_f P_fs C_f; H2i P_ns C_f C_f | H1k1 H1k2 H2i1 (3) | half: no C_n |
| officer18 | ga front | G1 R-fwd, R-support, bent-knee frame turned 3/4 (dropped) | pair + mirrored pair | **alternates** (mirrored) |
| officer18 | fa back | F1 L toe-off, L passing, R toe-off turned a little (dropped) | pair + mirrored pair | **alternates** (mirrored) |

Other notes:
- **officer18 turnaround:** Flow swapped the halves. A1 = 3/4 back R, back, 3/4 front LEFT (a true `tb3`). A2 = front,
  a slight 3/4 (dup, dropped), 3/4 front R, profile R.
- **us_c9 A2:** 3/4 back, back, back again (dup, dropped), and a 3/4 front turned RIGHT. `tb3` is recorded as
  `right`, so the turn table mirrors it for +45.
- **Poses:** us_c9 pa1-3 seated (eating, drinking, reading; `poses.seated` = pa1), pb1-3 look-up, pc1-3 standing (cup,
  plate, stretch), pd1-3 rope haul. officer18 pa1-3 / pb1-3 rope pull at 3/4 back / profile (reach, pull, let go),
  pc1-4 (attention front, attention 3/4, applauding 3/4 back, hands behind back).
- officer18 `pb3` keeps a short loose piece of the let-go rope at its right. Erase it by hand if it reads oddly.

## Flow redo list (what would make every walk alternate)
- **us_c9 E** and **officer18 E**: profile contact with the FAR leg forward, plus passing on the far leg (us_c9:
  the laced legging BEHIND).
- **officer18 W**: the same for the 3/4 front walk. **us_c9 W**: a far-leg-forward contact only.
- **both H**: contact with the NEAR leg forward (us_c9: the laced legging in front), so the 3/4 back walk gets 4 frames.
- Prompt hint: number the legs ("frame 1 RIGHT leg forward, frame 4 LEFT leg forward") rather than "keys / in-betweens".

## Tester
```
python ep3/tools/sprite_tester.py <set|costume> [...] [--only cycles,coverage,walkaround] [--secs 14]
```
Outputs go to `tests/ep3_preview/sprite_test/` (git-ignored):
- `<set>_cycles.mp4/.gif`: the walk kits looping in place, side by side, at 12 fps with each drawing held for 2
  frames, sized as the hook sizes them. Each loop is labelled with its kit, bearing, frame number and cell, and has a
  filmstrip that highlights the current frame. It takes a few seconds per set.
- `<set>_walkaround.mp4` + `.txt`: one Blender 4.1 run (about 15 s) through the real hook. The card walks a 2.2 m circle in
  14 s, the camera is fixed, and every frame is labelled and logged (bearing, side, cell, mirror, kit, fallback).
  The log ends with a span summary.
- `<set>_coverage.jpg`: the 8 turn-table bearings, the six turnaround cells, each walk kit with its frames, the
  poses, and the flags (missing cells or kits, kits under 4 frames, bearings with no kit within 50 degrees, and
  `walk_notes`).

## Results (Nov 29)
- **Walk-around:** for c_us_c9, c_officer18 and c_us_inf, every bearing from 0 to 360 gets a walk kit. **No
  fallbacks to a still.** Spans: profile 76-119, 3/4 back 121-165, back 166-180, 3/4 front 15-74 (mirrored on the
  left), toward 0-30 (with the hook's hysteresis). Mirrors fall on the left-heading side only.
- **c_us_inf (Ep 2 sanity check):** a full kit; coverage flags `fa` with only 2 frames and `ha` with 3, as in Ep 2's notes.
- Scale logs are in each set.json.

## Leg swap (Nov 29, later): opposite-leg walk frames without Flow
Flow draws the NEAR leg forward at every profile / 3/4 contact. `ep3/tools/leg_swap.py` repaints a frame so the
other leg is near: same silhouette, the legs' looks exchanged (tone, shoe tone, us_c9's laces). Contact C_n -> C_f,
passing P_ns -> P_fs. How it works, per frame, at full sheet size (then scaled exactly like the existing cell):
1. classify the lower body by the character's palette (`PROFILES`: near/far colour per material, refined per frame);
   skin is excluded (high a* or R-G > 45), shoes are solid blobs only (lace strokes share their brown).
2. split the legs: in **tone mode** (a far leg drawn dark down to the foot) watershed from the far-tone mass and the
   near-tone mass; otherwise from the two feet. A near-tone mass the split cut in two goes wholly to one leg.
3. near leg = the lighter one (or the laced one if the tones are within 4 L). Crotch P = top of the gap between the legs.
   **Hip cut**: above a line from P rising toward the old near leg (22 deg; steep drop on the other side) nothing is
   touched, so the hips stay near-tone and read as the new near thigh's top.
4. recolour per region by a Lab offset onto the frame's own colours (creases keep their contrast); big patches of the
   other tone inside a region go to the target from their own tone; nothing in the lightened region rises above the
   near tone; soft weights (sigma 0.9) on region edges; the outline rim follows its region; a 3x3 median runs only along
   the seams and where laces came off. **That is what fixed the speckle of the first (per-pixel quantile) try.**
5. laces: lifted off the old near legging (flat fill with the legging's colour, stopping below the knee band) and laid
   on the new near shin by an affine from the old shin axis (ankle point + PCA) to the new one. Skipped if both legs are laced.
6. `--cross` (passing frames): if the far foot is the raised one, the old support thigh behind a line hip -> swinging
   knee becomes near-tone, so the swinging leg reads in front.

**Results** (cycles: `tests/ep3_preview/sprite_test/c_*_cycles.mp4/.gif`; per frame segmentation sheets:
`tests/ep3_preview/legswap/<set>_<cell>_<sheet><n>.png` = original | regions | swapped). Old cells, set.json and cells.json
are in each set's `_preswap/`. New cells sit beside the Flow ones (nothing overwritten):
| set | kit | cycle | made |
|---|---|---|---|
| us_c9 | ea profile | ea1 C_n, ea2 P_ns, **ea5** C_f, **ea6** P_fs | swap(E2i #1), swap(E1k #2 = ea2, --cross) |
| us_c9 | ha 3/4 back | ha1 C_f, ha2 P_fs, **ha4** C_n, ha3 P_ns | swap(H1k #3), laces moved |
| us_c9 | wa 3/4 front | unchanged (wa1-4) | **not swappable**: both leggings laced, same tone; tone swap gave murky patches |
| officer18 | ea profile | ea1, ea2, **ea5** C_f, **ea6** P_fs | swap(E2i #2), swap(E2i #1, --cross) |
| officer18 | wa 3/4 front | wa1, wa2, **wa5** C_f, **wa6** P_fs | swap(W2i #2), swap(W2i #1, --cross) |
| officer18 | ha 3/4 back | ha1, ha2, **ha4** C_n, ha3 | swap(H1k #3) |
Checked in the cycle loops at card size and in 2x crops: legs alternate at a glance, no halos, outlines intact. Left
over: faint crease marks inside a darkened us_c9 thigh (Flow's own creases); us_c9 ea6's swinging thigh is a straight-
edged band (fine at card size). The arms are NOT swapped, so in a swapped contact the near arm swings with the near leg
(only noticeable if you look for it). Walk-around (Blender): every walk bearing uses the new kits, no fallbacks.

**Flow redo list now:** us_c9 W only (a far-leg-forward 3/4 front contact). The E/H/officer W entries above are covered.

### How to use for a new character
1. Cut the sheets as usual (`cut_cards_ep3.py cut <id>`), classify the walk frames (C_n/C_f/P_ns/P_fs) as above.
2. `python ep3/tools/leg_swap.py probe tests/lookdev/assets/sprites/c_<id>/ea1.png` prints the lower body's palette;
   add `PROFILES['<id>']`: per material (trousers, shoes if the two shoes differ) `(name, near rgb, far rgb)`, `lace`
   (an rgb, or None) and `tol` (Lab distance; ~16 for dark flat cloth, ~26 for light).
3. Try a frame: `python ep3/tools/leg_swap.py cell <cell.png> <out.png> --profile <id> [--cross] [--hip 22] --debug dbg.png`
   and read the debug sheet (red = old near, blue = old far, green = hip cut, yellow/orange = laces off/on).
4. In `cards_spec_ep3.py` add `'_legswap': {new_cell: (sheet code, figure index, {'cross': True, 'hip': .., 'far': ..,
   'near': 'left'|'right'})}` and `'_walks'` with the full cycles, then `python ep3/tools/leg_swap.py kits <id>`
   (a `cut` runs it too). It backs up to `_preswap/` on the first run, writes the cells, cells.json, set.json walk lists.
5. Re-run `sprite_tester.py <set>` and look at the cycle loop. Use it only where Flow drew the two legs in clearly
   different tones; if they're the same tone (us_c9's 3/4 front) ask Flow for the missing frame instead.

## Arm swap + the new us_c9 3/4 front sheet (Nov 29, later still)
**Arms** (`swap(..., arms=True)`, on by default in `kits`; spec option `'arms': False` keeps a frame leg-only): each
visible arm's skin (forearm + hand; the officer's whole short-sleeved arm) is one region, found below the neck; the
two regions exchange their median skin colour by a Lab offset with soft edges and the rim following its arm. Sleeves
are not touched (over the torso they're the shirt's own colour), so every outline stays as drawn. It runs only when
two arms show AND their tones differ by 4 L or more, because tone is all it can swap.
- **Swapped:** us_c9 **ea5** (back forearm now dark, front hand light: the near arm reads forward as the near leg goes back).
- **Leg-only, and why:** us_c9 ea6: the near forearm lies across the hip, and darkened it reads as a stray dark arm.
  us_c9 ha4, wa4-6 and every officer18 frame: Flow drew both arms in the same skin tone (medians within 1-3 L), so
  there's no near/far arm tone to exchange. The near arm there is told only by overlap, which a repaint can't reverse.
  officer18 ea6 shows one arm only. In those frames the arms neither help nor contradict: same tone, neutral.
- Backups of the leg-only versions: `<set>/_legonly/` (us_c9 ea5 ea6 ha4; officer18 ea5 ea6 wa5 wa6 ha4).

**us_c9 W1pg** (drawn with the PG_q_front_a pose guide; near leg light and laced, far leg clearly darker and plain):
cut as wa1 (contact, near leg forward), wa2 (down), wa3 (passing on the near leg); leg_swap makes wa4 (C_f), wa5 (down
on the far leg), wa6 (P_fs, `--cross`), laces moved. A 6-frame cycle wa1-wa6 that alternates at a glance. W1k/W2i are retired
(spec comment); their cells are in `_preswap/`. The cut ran through the normal pipeline (`cut_cards_ep3.py cut us_c9`,
which now calls `leg_swap.kits`). Fixes made on the way: laces are only treated as "on both legs" when the tones are
also close (a dark far leg's creases and knee band were miscounted as laces); a 3x3 median now also covers the whole
darkened leg (the near leg's thin light contour strokes broke into dots once darkened); the kit's scale comes from the
current cut cell of the same figure.

Tester (cycles, walk-around, coverage) re-run for c_us_c9 and c_officer18: every walk bearing uses the new kits
(us_c9 wa1-wa6 all appear), no fallbacks. **Flow redo list: none for the walks.** The arms in the same-tone frames
would need Flow drawings with a darker far arm.

## ph18_man and ph18_woman (Nov 29, evening): the 2018 bell-return crowd
Both cut with `cut_cards_ep3.py cut ph18_man ph18_woman` (which runs `leg_swap.kits`), wired in `render/cards_hook.py`
(`'ph18_man': 'c_ph18_man', 'ph18_woman': 'c_ph18_woman'`), checked with `sprite_tester.py`: walk-around uses a walk kit
at every bearing, **no fallbacks**; no green-dominant pixels in any cell; heights normalised (man 692 px, woman 631 px).
Outputs: `tests/ep3_preview/sprite_test/c_ph18_{man,woman}_{coverage.jpg,cycles.mp4,cycles.gif,walkaround.mp4,walkaround.txt}`,
swap debug sheets `tests/ep3_preview/legswap/ph18_*`. Flow-only cut in each set's `_preswap/`.

**Cutter fix:** `drop_labels` (new, in `cells_of`): Flow's "H1" corner label on ph18_woman H1 survived the key and joined
figure 1 as crumbs (height 691 instead of 631). Small pieces (< 400 px) in the top/bottom 80 rows, > 12 px from any big piece,
are removed. us_c9 / officer18 were not re-cut.

### ph18_man (40 cells)
- A1 front / 3/4 front R / profile R; A2 3/4 back R, back, 3/4 front LEFT (a true tb3). P1 filming with a phone held up
  (back, 3/4 back R, 3/4 front R); P2 seated with no seat drawn (back), seated applauding 3/4 back R, reaching out 3/4 back R.
- His far leg is ~20 L darker in every walk frame, so leg_swap's split classifies every frame (PROFILE `ph18_man`: jeans only,
  tol 16; flip-flops left alone). Flow again drew the near leg forward/supporting except E1k/H1k contacts (far leg forward).
- Six-frame cycles (C_n, down_n, P_ns, C_f, down_f, P_fs), 3 Flow + 3 swapped:
  `ea` = swap(E1k#3), E2i#3, E2i#2, E1k#3, swap(E2i#3), swap(E2i#2 cross); `wa` = W1k#1, W2i#1, W2i#3, swap x3 (W1k#2 is
  turned nearly to profile, not used); `ha` = swap(H1k#3), swap(H2i#1), H1k#2, H1k#3, H2i#1, swap(H1k#2 cross).
  `fa` = F1 (same foot raised in all 3) + mirrors. `ga` (4 frames) = G1#3, #2, #1, mirror(#2): #1/#3 are turned 3/4 either
  way (and #3 drawn 5 % short, rescaled), so the front walk sways; a square-on front sheet from Flow would be better.
- Legs alternate in every kit. Weakest: `ea1` (swap of a C_f): the rear thigh darkens but the rear shin barely, reads at card size.
  Arms not swapped (same skin tone both arms).

### ph18_woman (45 cells)
- A (3/4 back R, back, 3/4 front turned right = tb3 `right`) and A_2 (front, 3/4 front R, a back-ish profile dup dropped,
  profile R). **All turnaround cells carry her handbag**; walks and poses don't (flagged in walk_notes).
- Poses: pa1-3 filming (front, 3/4 back R, back), pb1-3 applauding (same views), pc1 hand on chest, pc2 seated on the blue
  chair (`poses.seated`; P3 #3 = the spare, not cut), pc3 reaching out 3/4 back R.
- E1pg was drawn small (541 px): scaled 1.166 like any sheet. Classified: E1pg = C_n, down_n, P_ns; W1 = C_n, down_n, P_ns;
  H1 = C_f, down (both legs the SAME tone), P_ns. Walks: `ea` = E1pg 1-3 + swap 1-3 (#3 with cross); `wa` = W1 1-3 + swap;
  `ha` = swap(H1#1), H1#2 swapped with `near: left`, H1#3, H1#1, H1#2 swapped with `near: right`, swap(H1#3); `fa`/`ga` = 3 + mirrors.
- **Skin legs in leg_swap** (profile option `skin_legs=True`; per-frame `'profile'` in a spec job picks a PROFILES entry):
  `ph18_woman` (E1pg), `_w` (W1 #1, far leg dark, tol 32), `_w2` (W1 #2-3, far leg only a little darker), `_h` (H1).
  What it took: (1) skin below the hem counts as leg (the skin exclusion only above the hem); (2) no hip cut (the hips are
  under the skirt); (3) the arm swap ignores skin below the hem (it had grabbed both legs as "arms" and undid the swap);
  (4) tone mode for any far-tone mass over 15 % of the legs (a raised far shin never reaches the foot band), and every far-tone
  mass goes to the far leg (a far thigh seen past the support leg in a passing frame); (5) the skirt's shadow under the hem
  (at most 8 % of the leg) is kept out of the far-tone seed; (6) lightness is SCALED, not shifted, and the darkened leg's colour
  is pulled 60 % to the flat far colour with a floor of 0.8 x its L (a shift turned the hem shadow into a black-red band);
  (7) the "big patch of the other tone" rule is off (it painted the hem shadow as a light stocking band).
- Result: legs alternate in ea, wa and ha at a glance. Left over: wa4 keeps a thin red-brown strip just under the hem; wa5/wa6
  alternate only weakly because Flow drew W1 #2-3's far leg barely darker; ea6 (cross) has a slightly blotchy support thigh.
  Arms are swapped where two arms differ in tone (E1pg, W1 #1).

## Facing v3 (Dec 1, 2026): 16 stand directions, cross-fades

Why: Ellis, "make sure we are developing enough sprite facings to get good looking animated movement". v2 snapped
45 degrees at a time (8 directions) and popped on every change. Kit: `FACINGS_V3.md` in the style repo (ep3/scenes).
Nothing committed.

**Cell names.** Stand cells are named by drawn bearing (0 = faces the lens, 90 = profile facing image-right, 180 = back):
`s000 s022 s045 s067 s090 s112 s135 s157 s180` (T1 = s000 s022 s045, T2 = s067 s090 s112, T3 = s135 s157 s180).
Mirrors fill image-left: 9 drawings = 16 directions. Walks (ga wa ea ha fa) and poses (pa1 ...) keep their names;
leg_swap and `_mirror` are unchanged.

**Cutter / spec** (`cut_cards_ep3.py`, `cards_spec_ep3.py`): T1-T3 sheets (`'T1': None` takes the default names) are
standing sheets for height normalisation. Any s-cell (or `'_facing': 3`) makes set.json `facing: 3`, `bearings` (drawn),
`stand_cells`, `missing`, stand `s000`, a 16-entry signed `turn` table `[a, cell, flip]` (a = -b plain, +b mirrored;
`_faces: left` swaps), and `pose_bearings` per pose group from the spec's `_bearings {cell: bearing}`. `_seated` may name
a group (`'pa'`). `_srcdir` reads sheets from another folder (.jpg or .png).

**Hook** (`render/cards_hook.py`, sections "Facing v3"):
- Stand: `_stand_v3` -> `_pick_v3`: nearest entry of the 16-direction table, hysteresis `V3_HYST` 6 deg (a change
  happens 3 deg past the 11.25-deg boundary; set.json `hyst` overrides). A root with `pose = 'pa'` (or a set whose
  `poses.seated` / `poses.gesture` names a group) picks the nearest drawn bearing of that pose.
- Walks: `_walk_v2` unchanged (5 kits); its no-kit fallback uses the v3 stand table for v3 sets.
- Cross-fade: on by default for v3, opt-in for v2 with set.json `'xfade': true` (`xfade_frames`, default 3). Cards that
  have it get extra nodes in their material: `sprite_prev` (an image node behind a Mapping node `xf_map`, so the old
  drawing keeps its own width, height and mirror on the new quad; CLIP extension), alpha-weighted colour mix and alpha
  mix by the value node `xf_fac`. `_xfade(frame)` runs after `_update` and any scene wrapper (card_poses, card_extras),
  through `_tick` (the frame handler and the pre-render call): when the final drawing or mirror changes it fades the
  old one out over 3 frames (new drawing weight 0.25, 0.5, 0.75, then 1). Stepping through one walk kit never fades;
  a frame jump of more than 2 cuts. v1/v2 cards without `xfade` get no new nodes.

**Backward compatibility.** `ep3/tools/facing_v3_compat.py` execs the pre-v3 hook (saved copy) and the new one side by
side and drives both over 2924 frames (stand turns both ways at 1 deg/frame, a walk circle, 8 straight walks; fixed and
orbiting camera) for us_c9, officer18, garcia, guard (v1), ph18_woman, band98_tuba: **0 differences** in image, mirror,
quad size, place and visibility. Log `tests/ep3_preview/v3test/compat_picks.txt`.

**Test set** `c_v3test` (44 cells): `python ep3/tools/v3test_set.py` execs `pose_guides.py` (not edited; its final render
loop is swapped for ours, MODE forced to the classic mannequin, sheets 1.25x) to render T1-T3, G1/W1/E1/H1/F1 + `b`
sheets (all 6 walk frames rendered, no leg_swap) and seated P1/P2 at 0/45/90/135/180 into `c_v3test/_sheets/`, then
cuts them through the real T-sheet path. Costume `v3test` in SPRITE_SETS (test only).

**Tester.** `sprite_tester.py` coverage for v3 sets: two rows of the 16 directions (cell, M, "(nearest)" when the exact
bearing isn't drawn), the 9 drawn bearings with MISSING in red (also listed under GAPS), and each pose group by bearing.
The walk-around now starts with a stand-turn (8 s full circle at the centre) -> `<set>_standturn.mp4/.txt`; the
tester waits for any other Blender. Results: c_v3test 16 drawings over the turn, 16 changes, 48 faded frames, switches
at ~14 deg (hysteresis works); c_us_c9 (v2) 7 drawings, no fades, as before.
Outputs `tests/ep3_preview/sprite_test/c_v3test_*`, `c_us_c9_*`.

**Blender test** (`ep3/tools/v3test_scene.py`, 960x540, EEVEE 16 samples): `tests/ep3_preview/v3test/orbit/` (camera
orbits 360 in 4 s, 96 frames) and `walk/` (walks a circle, 8 s), `v3test_orbit.mp4`, `v3test_walk.mp4`, logs
`orbit.txt` / `walk.txt`. Frames looked at: 16 stand changes in the orbit and 8 kit changes in the walk, each faded over
exactly 3 frames, clean from the 4th (no longer ghost); no change ever reverses (no flicker).
Caveats: (1) the fade is a hashed-alpha dissolve, so the non-overlapping parts are grainy for those 3 frames at 16
samples (fine in motion; more samples smooth it); (2) the mannequin's dark right limbs swap sides at every mirror
(0 <-> 22.5 M, 157.5 M <-> 180), which makes those fades look busier than a real character's will; (3) during a walk
kit fade the old drawing holds its stride frame; set `xfade_frames: 2` if it reads as a stutter. At the 4 s orbit (3.75
deg/frame) half the frames are mid-fade: a slower orbit fades less often.

Left: real T1-T3 sheets from Flow for the moving characters; the v2 opt-in `xfade` has not been rendered on a real set.

## Scene-agent sets (Dec 1, later): cut, head-fixed, wired (status table: `SPRITES_EP3_STATUS.md`)
Tooling added:
- **Real bearings.** Stand cells are named by the bearing the scene logs measured (`s040` = drawn ~40; `bearing_of` in
  the cutter; spec `_drawn` overrides). set.json `bearings` / `stand_cells` / `turn` use the real angles; `missing` = the
  22.5 slots with nothing drawn within 11.25. The tester's "drawn stand bearings (real)" row shows them with the gaps.
- **Head-scale fix** (`ep3/tools/head_fix.py`, cutter `head_pass`): ratio = height / (top -> narrowest neck run in 7-22 %
  of a standing height). `_headscale` 'auto' (k = (r-1)/(target-1) when under 6.8; `_headtarget` 6.8 for a set measured
  to a hat) or a number; `_headscale_src` per sheet (v1 sheets merged into v2 sets). The head piece (connected to the neck
  run, inside a box 0.75 head-heights either side, so raised hands / flags / baskets stay) is scaled about the neck point
  and cross-faded over 4 rows either side of the neck line, its faint key halo removed. Then every cell is renormalised
  so the stand cells are `_height` px again. Neck check sheets: `ep3/cards_scan/_<id>_neck.png`. leg_swap.kits repeats
  it exactly (set.json `cell_scale` + `headfix`).
- **One adult scale:** `_height` 680 px men / 640 women, set.json `height_m` (1.70 / 1.60) for the person kit.
- `_bodyh` / `_bodyscale`: standing poses holding something over the head are scaled by the body (head-top to sole;
  `head_fix.body_top` finds the gap between the hair and the object). `_flip`, `_recolour`, `_splitx` as named.
- **stand_h** (hook + tester + cutter): a set with no plain standing cell (porter98_m always carries a basket) gives the
  body height in set.json; the hook uses it instead of the stand cell's height.
- leg_swap: `sheet_path` (v1 `_src` sheets), the cutter's `prep`; profile options `waist_min` (a jacket the trousers'
  colour) and `shoe_top` (leggings up to the knee).
- `ep3/tools/seated_addon.py`: c_nyc_gent_sit / c_nyc_woman_sit = the Ep 2 sets copied (untouched originals) + ps1-3
  seated from behind (0.80 x standing height; no head fix, to match the Ep 2 cells).
Done so far: ch 3 (phsol98, bautista98v2, aguinaldo98v2, ph98_manv2, ph98_womanv2), ch 4-5 (stoker98, porter98_m;
porter98_w has NO sheets), ch 6-7 (grayson99, ph99_sol, nyc_gent_sit, nyc_woman_sit).
Then ch 8 (us_vol99, ph_flee_man), ch 9 (marine00, sikh00, brit00, jap00, rus00), ch 10-11 (bal_man, ba_man, ba_woman,
ba_child; us_c9 + P5-P8 as pe / pf / pg), ch 12 (pa77_farmer, pa77_hand, pa77_elder, pa77_driver). All wired in
SPRITE_SETS; `python ep3/tools/sprites_status.py` regenerates `SPRITES_EP3_STATUS.md` from the set.json files.

Findings:
- **Head ratios** (front cell, with the hat where worn): fixes applied to bautista98v2 6.85 -> 7.29 (k 0.944; v1 cells
  0.828), aguinaldo98v2 6.28 (v1 front) -> 7.29 (k 0.932; v1 0.874), ph98_manv2 5.07 (v1 front, wide straw hat) -> 6.58
  (k 0.90; v1 0.80), ph98_womanv2 5.91 -> 7.17 (k 0.84; v1 0.80), phsol98 6.02 -> 6.99 (hat target 6.8, k 0.865),
  bal_man k 0.87 and ba_woman k 0.81 from the concept measures (no front cell). Not needed (>= 6.8 with hats): stoker98
  7.87, grayson99 7.19, ph99_sol 7.22, us_vol99 7.39, marine00 6.88, ba_man, pa77_*; relief four measured 7.1-7.7 on the
  concept; porter98_m 6.75 on the concept (cells unmeasurable: basket). The fix reads cleanly at card size (checked on
  ph98_woman ta1 at 2x: no neck seam).
- **leg_swap** worked for phsol98 (white trousers + bare shins, `waist_min`), ph98_manv2, porter98_m W1, grayson99 H1,
  us_vol99 H1, ba_man E1. It FAILED (rejected after a debug sheet each) where the far leg is barely darker (stoker98,
  pa77_farmer), on legging costumes in profile / 3/4 front (grayson99, us_vol99, marine00: the far legging is never
  segmented, and the rifle gets classified), the Sikh's puttees, and skirts. Those walks are 3 Flow frames (half cycles):
  Flow top-ups with the far leg in shadow tone to the foot.
- **Rope erase** (`officer_rope_cells.erase_thin_rope`, cutter `_rope`): colour rules failed (the straw / tan ropes share
  the sleeves' and breeches' tones: green speckle on the sleeves); the kept rule is shape-only: thin, non-skin parts of
  the figure above the top hand (skin = r - g > 38, the ropes run 20-32). Tails hanging below the hands stay. Fists not
  found (place by hand): pa77_hand pa3 / pa4 / pa6, us_c9 pf2 (rope pixels never touch the skin mask there).
- **Scale fixes:** Flow drew kneeling (marine00, pa77_elder) and ground-seated (bal_man) figures as tall as standing
  ones: marine kneel x0.74, elder / bal_man by `_bodyh` (kneel 0.74, seated knees-up 0.54, sweeping / running 0.93).
  us_vol99 G1/W1 (12-15 % small) normalised by the sheet; G1's down frame keeps the sheet scale (`_ref`).
- **Sheet clean-ups:** ph99_sol T3 hand-split at the profile's rifle muzzle (`_splitx` 862); flips: stoker98 P2 #1,
  marine00 P2 #1, pa77_farmer T3 #1-2, ph98_womanv2 P1 #1 (the wave onto her right hand); ba_child grey limbs recoloured;
  doubles dropped per the logs (two rifles: grayson P3 #2, marine P3 #2 / P3b #1; near-same bearings: one kept).

## Cross-fade fix (main session, Dec 1)
The v3 cross-fade double-exposed the stoker mid-shovel (ch45 SH1 f50): card_poses steps through pose cells (pa1-pa3) without
touching the card's xkey, so every frame of the action read as a "change of drawing". `_xfade` now treats a change within
one cycle group (pose cells p*, walk cells ga/wa/ea/ha/fa, same mirror) as a hard step (`_cyc_group`); stand / turn cell
changes (s000.., ta/tb) and pose <-> stand still fade. Not re-rendered yet: re-render ch45 SH1 to confirm.

## Leg guide (Dec 1, late): every Ep 3 side / 3/4 walk alternates its legs
Why: Ellis, "good looking animated movement". The scene-agent sets had 3-frame half cycles where leg_swap could not find
the two legs (palette classification: leggings, faint far legs, puttees, rifles across the legs). New:
`ep3/tools/leg_guide.py` (+ jobs in `leg_guide_jobs.py`, hand strokes in `leg_seeds.json`). leg_swap.py is untouched,
so the old us_c9 / officer18 / ph18_man / ph18_woman cells are byte-identical (re-ran their `_legswap` jobs in memory
and diffed every cell: max pixel difference 0).

How it works, per walk kit, on the CUT cells (not the sheets):
1. **Segment the legs by watershed on the drawing's own colours**, seeded either by the **pose guide** or by hand.
   Guide: `PG_<view>_a.png` (E = profile, W = q_front, H = q_back) is read back (lead = light grey leg, trail = dark
   grey, crotch = bottom of the grey pelvis), registered onto the drawn figure (scale, x stretch for the stride, x shift
   by correlation, y +-2 %, scored by leg IoU below the crotch), and each guide leg's eroded core is a seed. Flow keeps
   the guide's silhouette but draws its LEAD leg as the near leg, so lead = near. 'Other' seeds: the figure above the
   crotch, skin above mid-thigh (hands), anything far from both legs (a rifle's ends, a skirt): props flood in along their
   own colour and stay out of the legs (marine00's rifle across both thighs is excluded this way). Where the far leg is
   clearly darker, a tone pass moves wrongly split pieces to the leg whose palette they match.
   **The guide alone was too loose for about half the frames** (Flow's passing frames differ from the guide's: the
   swinging foot trails instead of the knee leading; down frames with heavier legs): those cells have hand strokes in
   `leg_seeds.json` (cell px, y down: `near` / `far` polylines, 3-5 points along each leg, `far2` for a foot cut off by
   the support leg, `swing` [[x, y, r], ...] the hidden part of the swinging leg, `single` = only one leg shows). Strokes
   replace the guide's seeds; everything else is the same.
2. **One palette per kit**: the near and far legs' pixels of all its frames pooled, k-means centres per leg, paired by
   hue (hue angle + chroma for colours, ab distance for greys; a clearly darker far leg must match darker colours).
   Lightness moves as a ratio (creases keep their contrast), chroma as an offset; the near leg only darkens, the far leg
   only lightens. **Faint sets** (pooled far/near lightness ratio over 0.82: stoker98, pa77_farmer W/H, ba_man ...): the
   far look is the near colour x 0.74, and the Flow frames 1-3 get the same shadow far leg ("normalised"), so 1-3 and
   4-6 share one palette and the alternation reads. Flow originals are kept in `<set>/_flow/` (the tool always reads
   from there; a fresh cut replaces the backup, detected by md5 in `_flow/written.json`).
3. Recolour as leg_swap does: hip cut above the crotch point (soft 14 px ramp), soft region weights, rim follows its
   leg, 3x3 medians on the seams and the darkened leg; arms swapped where two arms differ in tone (leg_swap.swap_arms).
   Passing frames: `cross` (the support thigh behind hip -> swinging knee keeps its near look) or the hand `swing`
   capsule (marine00 / us_vol99 / grayson99 ea6: the swinging shin hidden behind the support legging reads in front).

Run it: `python ep3/tools/leg_guide.py kits [<set> ...] [--only ea,wa] [--dry]` (debug sheets
`tests/ep3_preview/legswap/g_<set>_<cell>.png`: original | seeds + regions | what was recoloured (red old near, blue old
far, green kept) | result). `cut_cards_ep3.py cut` calls it after leg_swap.kits for every set in leg_guide_jobs.JOBS.
Pre-run copies of the replaced cells, set.json and cells.json: `<set>/_preguide/`.

**New Flow sheets for these sets** (another agent is making some): cut as usual; if the new sheet replaces E1/W1/H1, the
cells keep their names, so `leg_guide.py kits <set>` re-makes the swaps, BUT the hand strokes in leg_seeds.json belong
to the old drawings: delete that set's entries for the re-drawn cells (the guide seeds are used instead), run kits, open
the `g_<set>_*.png` sheets, and add strokes only where the red/blue split is wrong (read cell px off a 50 px grid).
A sheet drawn with a clearly darker far leg to the foot usually needs no strokes. A new kit = a JOBS + WALKS entry.

**Results** (cycle loops `tests/ep3_preview/sprite_test/c_<set>_cycles.mp4/.gif` + coverage sheets; walk-around not
re-run: a set builder's Blender was running, and the hook's kit lookup is unchanged; frames looked at in 6-up sheets
and at card size in the loops):
| set | kits made (6 frames unless noted) | seeds | reads |
|---|---|---|---|
| us_vol99 | ea, wa (wa5 = wa2: only one leg shows) | ea3, wa1-3 | ea clearly; wa faint-normalised, readable |
| marine00 | ea, wa, ha | ea3 (+swing), wa3, ha3 (+rifle as 'other') | ea / wa clearly; ha faint, readable; rifles intact |
| grayson99 | ea (also the 'walk' fallback) | ea3 (+swing) | clearly |
| ph99_sol | ea, 8 frames (4 Flow + 4) | all 4 | readable; k=1 palette (pinstripes); a light patch on the swapped thigh in ea7 / ea8 |
| stoker98 | ea, wa, ha | ea3, wa1-3 | faint: far leg x0.62 on all frames; weakest (navy on navy), wa has blocky seam patches |
| pa77_farmer | ea, wa, ha | ea3, wa1-3, ha2-3 | clearly (wa / ea), ha faint-normalised |
| sikh00 | ea; cycle ea1 ea2 ea6 ea4 ea5 ea3 (Flow's ea3 is P_fs) | ea3 | clearly |
| porter98_m | ea (E1b #4 unused) | ea1-3 (+shirt as 'other') | readable |
| ba_man | wa | wa1-3 | readable |
| ba_child | ea | ea1-3 | clearly |
| ph98_manv2 | ea (replaces the Nov swap), wa 4 frames (W1 #3 was dropped) | all | faint-normalised, readable |
Not done: **ph98_womanv2** (floor-length skirt, only black shoe tips show: nothing to swap) and **ba_woman** (skirt + child /
bundle; a feet-only swap was tried and failed to segment). Both keep their Flow frames: they need Flow walks with the
legs (or feet) visible, or a skirt-sway in the hook. Front / back walks were already mirrored (unchanged).

## Round 2 / 3 top-ups cut (Dec 2)
Sheets: `ep3/flow/in/sprites/*_r2.jpg` / `*_r3.jpg` (logs `ep3/scenes/TOPUPS_R2_LOG.md`, `TOPUPS_R3_LOG.md`). Every one cut
except `sprite_ph98_womanv2_T1_r3.jpg` (REJECTED in the log: see-through sleeves; T1b used). Nothing committed.
Pre-cut copies of the touched sets and leg_seeds.json: session scratchpad only (not kept).

| set | added (drawn bearings) | how |
|---|---|---|
| porter98_w (NEW) | s000 s015 s035 s140 s160 s180; wa1-6 (W1 drawn ~60); ea1-6; pa1-3 basket overhead 0/30/90 | women 640 px / 1.60 m; head k 0.88 every sheet (cloth included); P1 by `_bodyh` (cloth top to sole 509/510/504: the sheet drew her small under the basket). W1 / P1 faces blank (Flow) |
| seaman98 (NEW) | pa1-3 tipping a coal basket at ~80 (full / tipping / emptied, the falling lumps kept) | `_ref` f1 / f2 (upright), no head fix (~7.3); no stands: stand_h 680 |
| porter98_m | s000 s025 s035 s145 s165 s180 (T1 / T3, empty hands); pb1-3 (P2, ~45-70, filed 50) and pc1-3 (P3, ~70-80, filed 80) | T sheets head k 0.9 (`_headscale_src`; ~6.5 -> ~7, as P2 / P3); P2 / P3 cells in cycle order take-from-below > lift > hand up (sheet f3 f2 f1), scaled by f1's body (617 / 610 px, head tilted back: `_bodyh` 630 / 622); no longer a stand_h set |
| ph98_manv2 | v2 stands s000 s020 s035 s145 s160 s180 replace v1 s000 s040 s140 s180 (v1 s090 kept) | v2 k 0.9 (front 6.39 -> 6.89 by the cutter's neck measure) |
| ph98_womanv2 | v2 stands s000 s025 s035 (T1b) s150 s160 s180 (T3) replace v1 s000 s030 s160 s180 (v1 s090 kept; v1C dropped) | v2 k 0.84 (T1b ~6.1-6.4 heads to the chin -> ~7.1-7.4); s150 sleeves: the arm tone showing through recoloured to the sleeve cream (`_recolour`) |
| grayson99 | wa1-6 (W1_r2 ~38, rifle on his right shoulder) | leg_guide (faint: the far leg barely darker, Flow frames normalised; a blocky shadow patch on the wa1 / wa2 thigh) |
| ph99_sol | wa1-6 (W1 ~40), ha1-6 (H1 ~140), fa1-6 (F1 + mirrors) | leg_guide k=1 (pinstripes); ha3 hand strokes (guide registration 0.38, both legs light) |
| nyc_gent_sit | pr1 (130) pr2 (180), po1 (130) po2 (160), pt1 (130) pt2 (165, drawn turned LEFT) | `seated_addon.py` LEAFLET: pr hold / read, po offer, pt take; 0.80 x standing per sheet; PP2 f1's cream sheet keyed out (`paint_paper`) |
| nyc_woman_sit | pr1 (125), po1 (120), pt1 (120) | same |

Tooling:
- **Cutter `'_renorm': 'per_k'`** (head_pass): each head-scale group (cells sharing one k) is renormalised on its own stand
  cells (else its walk cells), so a head-fixed sheet added to a set does not resize the rest. Used by porter98_m (T k 0.9,
  basket cells k 1: unchanged, byte sizes identical), ph98_manv2 / ph98_womanv2 (v1 0.8 vs v2): their v2 walks / poses
  shrank ~2.7 % / ~1 % and now stand exactly as tall as the v2 stands (before they were 2-3 % taller than the v1 stands).
  set.json `headfix.renorm` is then a dict {k: factor}; `leg_swap.kits` reads it. ph98_manv2's hand strokes in
  leg_seeds.json were scaled by 676/695 to match.
- **leg_guide `flat=True`** (`flat_swap`): a far leg drawn in ANOTHER material (porter98_w E1: a black far leg against the
  bare near leg). recolour() found no same-hue colour pairs (kit marked faint, nothing swapped), so each leg's main colour
  moves by a Lab offset to the other's (sandals follow, outlines kept). Also a `pair='rank'` palette option (tried, not used).
- Scale check (cells side by side at cell px): porter98_m stands vs basket walks / P1-P3, the woman porter's stands vs walks
  vs P1, the v2 Kawit stands vs walks, the leaflet cells vs ps1-3: heads and bodies match within a few %.
- Tester: coverage + cycles re-run for the 9 sets (`tests/ep3_preview/sprite_test/c_<set>_coverage.jpg`). The Blender
  walk-around / stand-turn were NOT re-run (a ch 3 render owns Blender; the hook code is unchanged except the two new
  SPRITE_SETS entries `porter98_w`, `seaman98`).

## Round 4 top-ups cut (Dec 2, later)
Sheets: `ep3/flow/in/sprites/*_r4.jpg` (log `ep3/scenes/TOPUPS_R4_LOG.md`). All cut except the two rejected takes
(`grayson99_P5_r4`, `pa77_farmer_P5_r4`: the P5b redos used). Nothing committed. Pre-cut copies of the touched sets: session
scratchpad only.

| set | added (drawn bearings) | how |
|---|---|---|
| pa77_farmer | pb1-4 rope pay-out cycle at 90 (P4); pc1-3 kneeling, palms down at knee height 40 / 75 / 130 (P5b); pd1-3 straw carry walking away ~145 (P3) | p cycle groups (the hook steps pb1-pb4 without a fade); drawn rope tails below the fists kept (no `_rope` pass: nothing above the top fist); kneel at one sheet scale, head at 0.74 of standing |
| pa77_hand | pb1-4 pay-out cycle at ~80 (P3) | as the farmer |
| pa77_elder | stands s030 s090 s150, standing with the lantern low (PL) | now a v3 set with stands: `_stand` pa1 dropped, stand = s030 at 680 px (= the old stand_h 680, so pa1 / pa2 size as before); head k 0.9 on PL only (6.27 -> 6.83 to the tricorne), `per_k` so pa1 / pa2 are byte-identical |
| grayson99 | pd1 120, pd2 150, pd3 160 aiming from behind (P4b; pd3 drawn aiming image-LEFT, `_faces` left); pe1-3 the raise at ~65 (P5b: port > halfway > aimed) | |
| marine00 | pc1 160 / pc2 180 / pc3 10 hat held high (P4); pd1 135 / pd2 180 / pd3 110 kneeling, aiming (P6) | P4 by the body (neck to sole matched to s000 / s150 / s180, x1.108); P6 f1 and f3 (~225 / ~250, aiming image-left) `_flip`ped so all three face one way (the rifle changes hands there) |
| brit00 | ea1-6 marching profile (E1, rifle at the slope) | `_bodyh` helmet top (row ~19) to sole; ea4-6 by leg_guide (new JOBS entry, puttees split cleanly, R 0.67) |
| us_c9 | ph1-3 seated cup at the mouth / chest / knee at 90; pi1-3 the same at 45 (pi1 drawn ~80) | scaled to pa2's hat brim (its reference crop) |
| us_vol99 | pa1 55 / pa2 140 / pa3 180 seated, rifle across the knees; `poses.seated` = pa | **the grey block is his SEAT** (drawn on request as the wall stand-in): kept; set it on / behind a wall. One sheet scale from the hat brim against s135 (x0.90) |
| ph_flee_pair (NEW) | fa1-3 walk-away 180: the mother with the head bundle leading the boy | woman 640 px / 1.60 m by her body (hair under the bundle to sole); walk_away fa1 fa2 fa3 fa2, never mirrored (the boy would swap sides); no head fix (~6.4 under the bundle). Wired: `ph_flee_pair` -> `c_ph_flee_pair` |
| nyc_gent_sit | pc1-3 applauding seated at ~125 (AP) | `seated_addon.py r4`: added IN PLACE (set.json keeps ch67's `hand` / `chair_x`; a full `build` would drop them and the r4 cells: re-run `r4` and `leaflet_hands.py --write` after one) |
| nyc_woman_sit | pr2 reading at 180 (PP2 f1) | PP2 f2 / f3 (offer / take) came out ~125 again: duplicates of po1 / pt1, not cut |
| nyc_boater_sit (NEW) | ps1 120 / ps2 90 / ps3 180, the seated man in a straw boater and cream linen suit (gent BT) | seated-only set laid out like `c_fh_gent_*` (stand ps1, stand_h 596 = the gent's), 0.80 x standing. Wired: `nyc_boater_sit` -> `c_nyc_boater_sit`. No hand points yet |

**Head scale.** The log measured farmer P4 / P3, hand P3, grayson P5b and brit E1 at ~6-6.5 heads with hats. Measured on
each set's OWN scale (standing figure normalised to 680 px, hat-brim width against the same view's existing cell), they
already match their sets: farmer P4 112 px vs s090 117 / ea1 113, P3 110 vs s135 111 / ha1 114; hand P3 113 vs s030 120;
grayson P5b 99 vs s055 103 (P4b 97-108 vs s135 / s155 99-100); brit E1 98 vs s090 102. The low counts are profile / 3/4
reads (the neck reads low there: the existing s090 cells measure 5.5-6.0 by the same rule while their fronts measure
7.29 farmer, 7.19 grayson, 7.46 hand, 6.87 brit). A head fix on these sheets alone would make their heads smaller than
their own stands, so **no head fix was applied** (side-by-side checks at cell scale: `rv_*.png` in the session
scratchpad, not kept). If the whole sets should be slimmer-headed, it is one `_headscale` per set, every cell together.

Other notes:
- Old cells: every Flow / swap cell of the 8 re-cut sets is byte-identical except the leg_guide outputs (farmer ea / wa /
  ha, grayson ea4-6 / wa, marine ha / wa4-6): k-means re-runs, max a few levels per pixel (marine ha4: 330 px over 20).
- The leg_guide pass ran out of memory on us_vol99 wa during the batch cut (MemoryError in scipy erosion); re-ran
  `leg_guide.py kits us_vol99` and `kits brit00` on their own: fine.
- Tester: coverage + cycles re-run for the 12 sets. Blender walk-around / stand-turn NOT run (not needed for poses; the
  hook code is unchanged apart from the two SPRITE_SETS entries).

## Round 5 top-ups cut (Dec 2, late)
Sheets: `ep3/flow/in/sprites/*_r5.jpg` (log `ep3/scenes/TOPUPS_R5_LOG.md`; what they are for: `ch1011_BUILDSPEC.md` section 9).
All accepted takes cut; the rejected takes (`us_c9_PF2_r5`, `us_c9_BELL_r5`, `bal_man_SW45_r5`) are not in the spec. Nothing
committed. Pre-cut copies of the five sets + spec / jobs / seeds: session scratchpad only.

| set | added (drawn bearings) | how |
|---|---|---|
| us_c9 | pj1 20 / pj2 150 / pj3 180 rope pay-out 2nd phase (PF2b), pj*n rope erased above the upper fist, fists in `fist`; pk1 0 / pk2 60 / pk3 110 kneeling, palms forward (BELLb); pl1 160 / pl2 180 hands on hips, pm1 180 arms crossed (WATCH); pn1 paper / pn2 empty at ~80, po1 paper ~40 / po2 empty ~45 (HB) | WATCH / HB `_ref` (standing); PF2b / BELLb the set's default sheet scale (kneel comes out 0.74 of standing); `hand` points |
| ba_man | pb1 90 / pb2 ~20 reach to take (pb2 = HAT f3, `_flip`ped: Flow drew it reaching image-LEFT); pc1 ~30 tucking the pass in the bundle; pd1 0 / pd2 20 hat off at the chest; pe1-6 lead walk 90, pf1-6 lead walk ~50 (LEAD90 / LEAD45; 4-6 by leg_guide); pg1-4 squat at a fire 0 / 55 / 140 / 180, `poses.seated` = pg | PG f2 (~15, image-left reach) dropped: HAT f3 is the same reach, more 3/4. FIRE by the hat (brim 187 / 191 raw vs s000 169 / s180 188: x0.94, `_bodyh` 723). `hand`: pb palm, pe / pf forward (rope) fist at the hip |
| ba_woman | pa1-4 seated at a fire with the child 0 / 40 / 150 / 180 (`poses.seated` = pa); pb1-6 long-skirt walk 90 (W90), pc1-6 3/4 long-skirt walk ~42 (W45), 4-6 by leg_guide; pd1-3 slow walk with the sick child 90 (SICK, 3 frames) | walks are **p groups**: the scenes' ea (child) / wa (bundle) kits stay as they are. W90 `_ref` [0, 2] (f2 is the down frame, 4 % short). FIRE one sheet scale x1.0 by the head width vs W45 / W90 (`_bodyh` 640) |
| ba_child | pa1-4 seated, knees up 0 / 35 / 140 / 180 (`poses.seated` = pa) | by the head (hair width 122-127 raw vs ea1 81 at 440: x0.66, `_bodyh` 667); `_recolour` now names ea1-3 only (it was '*') |
| bal_man | pd1-3 sweep cycle at ~22 (SW45b reach / mid-stroke / follow-through); pe1 reach ~85, pe2 mid-stroke ~60 (SW90) | SW90 f3 **dropped** (both hands hidden behind him); the f2 / f3 broom heads touch but the figure finder split them at the gap (pe2's broom head is whole). One scale per sheet: median height / 0.93 (`_bodyh` 688), as the old pa |

**Head scale (decided: no new fix anywhere).** The log measured WATCH, BELLb, W45 and SW45b at 5.5-6.6 heads with hats.
Checked side by side at cell scale against each set's own cells: us_c9 WATCH hat crowns / brims match tb1 / tb2 / pe4 / pe5,
HB matches ta2 / ta3 / pg2 / pg3, and the set's front measures 7.32, so the set does not read big-headed: no `_headscale`.
ba_man PG / HAT / LEAD hat brims at 680 px match s000-s180 (front 6.81): none. ba_woman and bal_man already carry a
set-wide k (0.81 / 0.87, from the concept), and the cutter applies it to every new cell too, so W45 / SW45b get the same
fix as their sets (W45's head width 81 px at 640 vs W90's 98 with the bun: in line with the views). The low counts are the
wide hats and bent / 3/4 poses, as in round 4.

**Hand-off pair (us_c9 HB, `set.json hand`, cell px y down; card anchored at the cell's bottom centre):**
pn1 paper centre (326, 156), fingers (300, 176); pn2 empty fingertips (309, 178); po1 paper (267, 158), fingers (247, 178);
po2 empty fingertips (245, 180). Relative to the anchor at 1.70 m: pn1 paper (+38.6, 129.7) cm, fingers (+32.1, 124.7);
pn2 tips (+36.3, 124.2); po1 paper (+31.2, 131.0), fingers (+26.1, 126.0); po2 tips (+28.5, 125.7). The open empty hand
reaches ~4 cm (pn) / ~2.5 cm (po) further than the pinching hand: on the swap frame shift the empty card back by that
(x only; heights match within 1 cm) or accept it. ba_man pb1 palm (276, 251), pb2 palm (296, 269).

Tooling:
- Cutter: `_despill` (cell groups or cells; prep) pulls the key's olive green between spread fingers / on broom straw to a
  skin shadow (green >= red - 5 and > blue + 20); applied to the r5 groups only (old cells byte-identical). `_hand`
  {cell: [[x, y], ...]} -> set.json `hand` (as leaflet_hands). `_renorm_cells`: bal_man (no stands) renormalised on ALL
  cells, so new sheets moved the old cells by 0.4 %; now measured on the pre-r5 cells (renorm 1.01914 as before).
- leg_guide: a job's `view` is read only when given (`VIEW[kit]` was evaluated eagerly), so p-group cycles can be kits.
  JOBS: ba_man pe / pf, ba_woman pb / pc (`arms=False` on pc: the arm swap took the skirt-gathering hand and lightened the
  whole skirt). Hand strokes in leg_seeds.json: ba_woman pb1-3 / pc1-3, ba_man pe2-3 (the guide split pe3 into blobs).
  Faint (far leg barely darker): pf, pb, pc Flow frames normalised to the shadow far leg (originals in `_flow/`).
  A MemoryError hit leg_guide in the batch cut again: run `leg_guide.py kits ba_woman` on its own.
- Old cells: byte-identical except leg_guide k-means re-runs (ba_man wa4-6, ba_child ea4-6, max 4 levels). Stands, walk
  lists, turn tables, stand_h and renorm unchanged in all five sets.

Left / weak: ba_man pe5 / pe6 thighs a little blocky (fine at card size); bal_man SW90 has no follow-through and its
mid-stroke is ~60, not profile; ba_woman SICK child in a grey shirt, no hanging arm (log); us_c9 WATCH pl2 / pm1 rifle
hangs with no strap drawn (fine at B3 foreground distance or paint one). Tester: coverage + cycles for the five sets
(`tests/ep3_preview/sprite_test/c_<set>_coverage.jpg`, `_cycles.mp4`); Blender walk-around not run (poses only; the hook
is unchanged and Blender was in use by a builder).

## Round 6 top-ups cut (Dec 2, night)
Sheets: `ep3/flow/in/sprites/*_r6.jpg` (log `ep3/scenes/TOPUPS_R6_LOG.md`). All cut except the rejected first
`bal_man_SIT90_r6` (SIT90b used). Nothing committed. Pre-cut copies of the nine sets + spec / jobs / seeds / hook: session
scratchpad only. Cells named by the bearing Flow actually drew (FACINGS_V3.md).

| set | added (drawn bearings) | how |
|---|---|---|
| bal_man | **stands** s000 s020 s040 s090 s145 s160 s180 (T1 f3 ~30 and T3 f1 ~150 dropped as near-dups); pf1-3 sweep from behind 155 / 155 / 150 (SW135); pg1-3 standing with the twig bilao 30 / 90 / 150 (CARRY); ph1-6 carry walk 90 (CW90, 4-6 by leg_guide); pi1-3 run toward the lens ~0 (RUN0, a cycle group); pj1-3 seated on the ground 90 / 85 / 90 (SIT90b) | stands by their own sheets (680); the rest one scale per sheet matched to the stands by raw head width (`_bodyh`: CARRY 702, CW90 625, RUN0 780 = the run is 0.89 of standing, SIT90b 680 = seated 0.52), SW135 median / 0.93 like the other sweeps. `_stand: 'pa1'` removed: the set's stand is now s000 (no `stand_h`); the old pa-pe cells keep their size (`_renorm_cells`, renorm 1.01914). CARRY's dark key (14, 208, 36) keyed cleanly with the normal key (green - max(r, b) is far over the threshold) |
| ba_woman | stands s000 s020 s030 (T1) + s090 (T2); T2's ~25 and ~150 dropped (dups of s020 / s145) | set-wide k 0.81 applies; `_renorm_cells` s145 / s180 keeps every old cell byte-identical |
| jap00, rus00 | ea1-6 marching profile (E1; 4-6 by leg_guide) | jap00 job `nohip=True` (below) |
| sikh00 | s180 (T3 f3, rifle at the order); fa1-6 walk away (F1 + mirrors: the slung rifle changes shoulder on the mirrored half, as other sets' fa) | T3 f1 / f2 (~150) not used: T2's s150 kept |
| marine00 | pe1 0 / pe2 40 seated on the ground, rifle across the thighs; pf1 120 / pf2 180 standing with the field glass (P7) | one sheet scale by `_bodyh` 678 (the standing pair), so the set's default pose scale is untouched; f1's muzzle / f2's butt split cleanly by the figure finder |
| seaman98 | pb1-3 tipping at ~30 (P1q45: full / at the shoulder / emptied, falling coal kept) | `_ref` f1 / f2 |
| us_c9 | pp1-6 rifle-slung march 90 (E1r, 4-6 by leg_guide); pq1-6 walk away 180 (F1r + mirrors) | p groups so ea / fa stay; read through `_src` under P codes (`PE1r_r6`, `PF1r_r6`) so the E/F sheets don't join the default pose scale; `_bodyh` 623 each |
| pa77_farmer | pe1-6 straw carry walking straight away 180 (P3b180 + mirrors) | `_bodyh` 643; the straw tips split cleanly |

**Head scale (decided: no new fix; every set stays on one scale).** Measured on each set's own scale (raw figures normalised
the way the cutter does, head height / width and hat brims beside the old cells, contact sheet in the session scratchpad):
marine00 P7, jap00 / rus00 E1, seaman98 P1q45, sikh00 T3 / F1, us_c9 E1r / F1r and the farmer's P3b180 all match their sets'
existing cells, so Flow's 5.9-6.2 "with hats" is the hat-top-to-chin count, not big heads (marine00's front measures 6.88
to the crown by the cutter's rule, us_c9 7.32). bal_man and ba_woman already carry a set-wide k (0.87 / 0.81), now applied to
real front stands: bal_man ~6.7 heads to the chin -> ~7.5, ba_woman ~6.2 -> ~7.4 (the cutter's neck rule reads 9.0 for both:
it counts to the neck, and the bun / hair). Kept as they were, so no old cell moved.

Tooling:
- Cutter `_headrot` {cell: degrees}: bal_man pj2's head is bowed onto the knees, so no level neck line separates face from
  shoulders and the head fix cut a vertical seam through the face (the box edge). The cell is turned upright (35 deg),
  fixed, and turned back.
- leg_guide job option `nohip=True`: no hip cut in the recolour (as `skirt`, but the segmentation is unchanged). Used where
  a tunic / shirt hangs to the crotch (jap00 ea, bal_man ph): the hip cut left a hard horizontal band across the thigh.
  bal_man ph also `arms=False` (the near hand is under the bilao) and hand strokes for ph3 in leg_seeds.json (the guide
  seeds put the support leg as far). `skirt=True` was tried on jap00 first: it made the kit "faint" and swapped nothing.
- us_c9 is now in leg_guide JOBS (pp). Its round 1 notes were reworded "leg-swap" so the STALE filter keeps them.
- Old cells: byte-identical in all nine sets. leg_guide k-means re-runs drifted marine00 ha / wa4-6, sikh00 ea4-6 and
  ba_woman pc1-6 (up to 1970 px over 20 levels on marine ha3), so those were restored from the pre-cut copies (a later
  re-cut will re-roll them). ba_woman's leg pass hit the batch MemoryError again: run `leg_guide.py kits ba_woman` alone.

Left / weak: jap00 ea4 / ea5 keep a thin light line under the tunic hem; bal_man ph6 (cross) reads by a whole-leg tone
change, the front thigh a little patchy; us_c9 pp4-6 laces stay on the back legging (leg_guide doesn't move laces) and
pp6 has light flecks at the knee; rus00's far leg is only a little darker (R 0.80), so its swapped half reads weakly;
pq / sikh fa / farmer pe mirrors swap the slung rifle / straw sides every half cycle; marine00 pf2 no rifle strap.
Tester: coverage + cycles for the nine sets (`tests/ep3_preview/sprite_test/c_<set>_coverage.jpg`, `_cycles.mp4`). Blender
walk-around / stand-turn NOT run (the ch8 builder owned Blender; the hook is unchanged, no new SPRITE_SETS entries).

## Round 7 (Dec 2): the Boxers, c_boxer00 + c_boxer00b (log `ep3/scenes/TOPUPS_R7_LOG.md` in the style project)
Cut with `python ep3/tools/cut_cards_ep3.py cut boxer00 boxer00b` (spec in `cards_spec_ep3.py`, `_srcdir`
`ep3/cards_scan/boxer_sheets/`: copies of the r7 sheets plus `sprite_boxer_P1h_r7.png`, the hand-cleaned P1).
- **c_boxer00** (young Boxer, spear), 10 cells: stands `s000 s025 s090` (A1, drawn 0 / ~25 / 90); `ea1-3` profile march,
  spear sloped on the near shoulder (E1 contact / down / passing; one half-cycle, looped: the legs read alike, no
  opposite-leg frames); drill poses in drill order `pa1` horse stance, spear level (P1 f1) > `pa2` lunge, spear thrust
  level (P2 f1) > `pa3` spear raised overhead (P2 f2) > `pa4` knee raised, spear upright (P1 f3). **P1 f2 rejected.**
- **P1 hand cut:** f1's blade ran into f2's sleeve and f2's spear into f3's leg, so the three figures were one blob.
  `P1h` paints f2 out (green) except f1's blade, kept as a triangle to its point (x 590-626, y 375-394 sheet px).
  E1's spears overlap the neighbours' boxes but not their pixels: the cutter's connected components split them fine.
- **c_boxer00b** (older Boxer, broadsword), 3 cells: `s000` front; `ea1 ea2` a 2-frame profile walk, sword on the
  shoulder, legs almost the same in both (not a true cycle; use as a still or far off). ea2's trousers were drawn ~50
  grey against ea1's ~30: recoloured (`_recolour`) so the pair doesn't flicker.
- **One scale per set:** headband widths 91-108 px raw and bodies 652-668 px on every sheet, so each set uses a single
  factor via `_bodyh` (boxer00 663 = the A1 stands' head top to sole, the spear above the head not counted; boxer00b
  659): x1.0256 / x1.0319, stands 680 px. Head measure 7.99 / 7.77 heads: no head fix.
- **Despill:** every group listed in `_despill`; check after the cut: 0-11 px per cell with green > max(r, b) + 12.
- **Feet for the 2D march** (cell px at 680; overlay-checked by aligning drawings on the pins): ea1 heel strike 292,
  ea2 heel 227, ea3 heel 163 (its sole is drawn ~12 px longer: pin split), then ea3 toe 253 = next ea1 rear toe 118.
  Step 264 px; holds 3 / 3 / 6 frames at 24 fps. Drill rear-foot ground centres: pa1 71, pa2 37, pa3 98, pa4 61.
- Coverage: `tests/ep3_preview/sprite_test/c_boxer00_coverage.jpg`, `c_boxer00b_coverage.jpg` (+ `_cycles.mp4/.gif`).
  Used by the style project's `ep3/tools/pv2_boxers.py` (desk_boxers v3). Not in `render/cards_hook.py` SPRITE_SETS yet.

## Round 8 (Dec 3): the porter's basket-handoff hands, c_porter98_m ph1-ph3 (log `ep3/scenes/TOPUPS_R8_LOG.md` in the style project)
Cut with `python ep3/tools/porter_hands_r8.py cut`, hands with `python ep3/tools/porter_hands_r8.py hands` (sheet
`sprite_porter_H1_r8.jpg`, copied to the set's `src/H1_r8.jpg`). Spec entry `H1_r8` in `cards_spec_ep3.py` (`_bodyh` 618,
`_bearings` 80, `_src`, `_despill`) so a future full re-cut gives the same scale.
- **Cells:** `ph1` RECEIVE (leaning forward, hands at hip / knee), `ph2` CARRY (chest), `ph3` PASS UP (overhead); all ~80,
  facing image-right, empty hands curled round a rim. Pose group `ph` in `pose_bearings` (80, mirrored at -80 / +80).
- **Why a separate script, not `cut_cards_ep3.py cut porter98_m`:** a full re-cut rewrites every cell and set.json and
  deletes the leg_guide kits it doesn't make (ea5-7, wa4-6). `porter_hands_r8.py` repeats the cutter's own steps for the one
  sheet (cells_of, despill, one scale) and only ADDS the three cells; old cells byte-identical (28 files checked).
- **Scale:** x1.10, matched to the pc cells (same view and sheet family, k 1): belt, hem, head cloth and head height within
  ~1-2 % of pc2. Proportions match the existing porter cells (~7 heads). Proof `tests/ep3_preview/sprite_test/porter_r8_scale.jpg`.
- **Fringe:** the key left yellow-green anti-aliased fingertips that despill doesn't catch; edge pixels (within 5 px of
  the alpha edge) with hue > 47 deg are turned to the skin's 36 deg. Tips stay a little light.
- **set.json additions** (cell px, x right, y down): `hand` {cell: [near grip, far grip]} (as leaflet_hands.py), `rim`
  {cell: rim centre} (ph1 / ph2 the grips' midpoint; ph3 at the raised hands: 1.58 m over the sole, one 0.85 m stage over
  ph1's 0.73 m), `foot_x` {cell: the two feet's centre} for ph1-3, pb1-3, pc1-3, pa3 (the anchor that keeps a man's cells
  on one spot). Proof `tests/ep3_preview/sprite_test/porter_r8_hands.png`.
- Used by ch45 CS2 round 2 (`ep3/blender/ch45.py` chain2_*; the hook doesn't read these keys).

## Round 8 (Dec 3): the woman's true touch, c_ph18_woman pt1 / pt2 (ch 15 opener; log `ep3/scenes/TOPUPS_R8_LOG.md` in the style project)
Cut with `python ep3/tools/woman_touch_r8.py cut`, palms with `python ep3/tools/woman_touch_r8.py palms` (sheet
`sprite_ph18_woman_T1_r8.jpg`, copied to the set's `src/T1_r8.jpg`). Same steps as `porter_hands_r8.py` (cells_of,
despill, fringe hue fix, one sheet scale, 1 px choke with the edge recoloured from the nearest solid pixel) plus `tipfix`:
the key left pt2's near fingertips yellow-green deep inside the tips (beyond the fringe band); in the top 26 % of the
cell, pixels with hue >= 36 deg take the hand's median skin hue / saturation (88 px pt1, 291 px pt2).
- **Cells:** `pt1` right palm flat out at shoulder height, upright; `pt2` both palms flat at shoulder height, leaning in,
  head bowed toward her hands. Both 3/4 back facing image-right (`faces` 'back'), group `pt`, poses pt1 / pt2.
- **Scale:** x1.031 (`scale_log` T1_r8): pt1 stands upright, scaled so its head-top-to-sole height is the set's standing
  height (bbox 629 px, cell 633 = ta1's 633; pc3 is 629); pt2 takes the same sheet scale (621 bbox, leaning). Proportions
  match the other ph18_woman cells (~7-7.5 heads). Proof `tests/ep3_preview/sprite_test/woman_r8_palms.png` (pt1, pt2,
  pc3 on one baseline, 40 px rules), tips `woman_r8_tips.png`.
- **set.json additions** (cell px, x right, y down): `palm` {pt1: [[262, 82], null], pt2: [[259, 74] near, [195, 68]
  far]} (palm centres above the wrist), `palm_tip` {pt1: 277, pt2: 274} (the palms' rightmost column), `foot_x` {pt1:
  77.2, pt2: 78.2}. The old cells are byte-identical (45 files checked); cells.json / set.json only gained entries.
- No spec entry was added to `cards_spec_ep3.py` (a full re-cut of ph18_woman would not make pt1 / pt2 or run tipfix:
  re-run `woman_touch_r8.py cut` after one).
- Used by ch 15 opener round 3 (`ep3/blender/balangiga_ch15.py`, a locked Fig card; the hook doesn't read these keys).
