# Ep 3 ch 6-7: Faneuil Hall (B1-B2), the Senate (S1-S4), Santa Mesa at night (N1-N6): build log

Spec: `C:\15minhistorystyle\projects\American_Imperialism\ep3\scenes\ch67_SHOTS.md` (+ `ch67_LOG.md`,
`research_v2/FACTS_ch67.md`, plates `flow/in/ch67/`, `TRANSITIONS.md` #3). Nothing committed. Dec 1, 2026.

## Files
- `ep3/blender/ch67.py`: all three sets (CAM picks one: b1 b2 s1 s3 n1 n2 n3 n4 n5), static crowd cards, the leaflet, light, cameras, render.
- `ep3/blender/senate_set.py`: the Ep 1 room **copied** from `ep1/blender/senate.py` (room, gallery, skylight, dais, desks only;
  45-star flags; the Ep 1 file is untouched). Assets copied to `ep3/blender/assets/` (senate_carpet.png, us_flag_45.png).
- `ep3/blender/ch67_edit.py`: VO timing (178 wpm + holds, 1 s handles). Frames: b1 209, b2 144, s1 301, s3 337, n1 246, n2 111,
  n3 112, n4 79, n5 332.
- `ep3/blender/animatic_ch67.py`: `ch67_<cam>.mp4` + `ch67_animatic.mp4` (handles trimmed; 2 s DESK slug after B2, 1 s logo slug
  after S1) to `C:\15minhistory_renders\ep3\previews\ch67\`, ffprobe-checked.
- `tests/ep3_preview/ch67/still.sh <cam> <frame|last>`, `stills.sh` (CAMS, FRS), `run_moves.sh` (all shots, `times.txt`).

## Decisions and staging
- **Crowds are static cards made in ch67.py** (`scard`, `scard_seq`): drawing picked from each set's own signed bearing table
  (`turn`, or `pose_bearings['ps']` for the seated sets) for the shot's camera point, same material recipe as the hook. Life by
  card swaps on cue (heads turning ps3 -> ps1, a man standing up, senators rising for the roll call) and breathing scale on twos.
  The hook (kit people) is used only where a card walks or takes poses: Grayson, the comrades, the four soldiers, a doorkeeper.
- **B1**: ~770 seated cards (nyc_gent_sit / nyc_woman_sit ps), gallery crowd on the risers, speaker = businessman pa1/pa2/pa3, five
  seated on the stage. Healy painting drawn procedurally (tiers of dark figures, lit centre, no lettering). Bunting swags + fan
  rosettes, globe lamps with point lights, upper arched windows, light shafts, dust.
- **B2**: camera behind row 7 (row 6 empty chairs as the soft foreground), the leaflet (a folding two-half prop) passes A -> B -> C on
  cut-out forearms; C (woman) unfolds it on "members". No "passing a paper" pose exists: the forearms are 3D.
- **S1** (January open session): galleries packed (standing cards on all bench rows), senator speaking, doorkeeper walking, leaflet on
  the south rail; drift ends close on it with the rack. The planned "hand resting on the leaflet" was dropped (the 3D glove read as a
  black box; `RESTHAND=1` brings it back).
- **S3/S4** (vote, executive session): galleries empty, doors shut, grey skylight + a low grey-gold sun; the clerk's head turns, senators
  rise and sit (scard_seq). Leaflet lifts on the beat, slips, falls through the chamber (camera pushes over the rail corner and
  follows), swings at the lens in the last 12 frames, darkens, black card from "needed"; 1.6 s black for TWO DAYS EARLIER.
- **Santa Mesa**: moonless; key = the lantern (flare up from black in N1), weak cool starlight sun + warm city rim, Manila glow WNW.
  Grayson grayson99 pa (N1 3/4, N2 back silhouette shaded 0.6), pb3 calling in N3, pc3 aiming in N4/N5 (no back-view aim cell yet).
  Comrades = us_vol99, soft/shaded, never featured (none in N3). Four ph99_sol on the road (front walk); in N3 placed on a dike to the
  WNW so they read beyond him (a per-shot cheat). Flash: 2-frame bloom + point light, white smoke (soft_mat balls); N5 far flashes =
  110 points with glow billboards rippling left to right, thinning under N6. Nobody falls.

## Rounds (stills, 50 %)
0. Paddy dikes ran through the post (cleared); floating sandbags; comrades too featured; lantern flicker API fix.
1. B2 arms were blocky boxes (now thin cylinders), camera raised/back; S1/S3 aimed higher so the galleries read; N2 camera moved so
   Grayson's shoulder is in frame and lowered so his hat is against the sky; nipa window dimmed; starlight raised.
2. (quality bar) painting redrawn as tiers of figures; dentils + plinths on the colonnade; desk tops dressed (papers, journals,
   inkstands); S4 fall camera pushes over the rail corner (it was booming into the parapet); N5 flashes bigger with glow.

## Renders (Dec 1, 50 %, 24 fps, 16 samples)
mp4s (ffprobe-checked) in `C:\15minhistory_renders\ep3\previews\ch67\`: ch67_b1/b2/s1/s3/n1..n5.mp4 (whole clips with handles),
`ch67_animatic.mp4` (1506 f, 62.8 s), `ch67_contact.jpg`. Times incl. build: b1 129 s, b2 87, s1 330, s3 141, n1 120, n2 404
(waited on another Blender), n3 50, n4 109, n5 254 (~27 min total). Frame folders deleted; `bash tests/ep3_preview/ch67/run_moves.sh`
then `python ep3/blender/animatic_ch67.py` re-renders.

## Still weak / next
- grayson99 / ph99_sol are the pre-r2 cuts: swap in the `_r2` sets when they land (costume names in ch67.py). No back-view aim
  cell: N4/N5 use pc3 (70 deg aim) shaded to a silhouette.
- S4: mid-fall (~f240-255) the parapet corner fills much of the frame before the camera clears the rail.
- B2: the forearms are simple 3D cylinders; a seated "passing a paper" pose would read better. Audience is nearly all top hats
  (only the Ep 2 Park Row sets have seated cells): no boaters for June.
- N4 smoke is low-poly balls (soft_mat), a bit lumpy; N5's plain is still very dark; ph99_sol read pale/flat in N2.
- The far gallery spectators in S1 are a dense uniform wall; desks dressed but small from the gallery.

## Round 2 (Dec 2, 2026): spec `scenes/ch67_BUILDSPEC.md` (13 changes, 30-item checklist)
Progress log (resume from the last line).
- `ep3/tools/leaflet_hands.py --write`: drawn hand px (`hand`) and chair px (`chair_x`) written into `c_nyc_gent_sit` /
  `c_nyc_woman_sit` set.json (pr/po/pt leaflet cells + ps knee hands); sheet `tests/ep3_preview/sprite_test/leaflet_hands.png`.
- `ep3/tools/aud_variants.py`: derived sets `c_fh_gent_a..j` (boater a-c, bare d/e/h, bowler f/g, bald j, i = drawn top
  hat + brown coat for B2's C) and `c_fh_woman_a..c` (shirtwaist, pale dress, straw / flowered hat); Ep 2 sets untouched.
  Sheet `tests/ep3_preview/sprite_test/c_fh_variants.jpg`. The repaints work on ps1-3; on the tilted-hat PP cells
  (po/pt/pr) the bare/boater/bowler repaints leave a brim sliver, so the B2 heroes keep drawn top hats (C = variant i).
- `ch67_edit.py`: rewritten from the words.json times (spec section 4); clip lengths b1 161, b2 194, s1 276, s3 305,
  n1 238, n2 104, n3 95, n4 77, n5 295.
- B2 rebuilt with the real leaflet cells (no 3D arms: `hand_mesh`, `arm_track`, `RESTHAND` deleted). A pr1 -> po1 (offer),
  B ps3 -> ps1M -> pt1M (take) -> pr1M (read) -> ps3 (paper hidden behind her) -> pr1 -> po1, C and D the same; the seats
  are solved so the receiver's palm lands 10.7 cm from the giver's pinch (seats A -4.30, B -3.31, C -2.38, D -1.39);
  the holder switches only inside a grip window with both drawn hands on the sheet. Proof still A passed
  (`tests/ep3_preview/ch67/proof/b2_proofA2.jpg`).
- Render scripts now load `ep3/blender/look_v2.py` before the hook with `LOOK_V2=all`; the night SHADE/EMIT card hacks
  are gone. `frames.sh` / `proofs.sh` render chosen frames in one Blender run; `RAILMASK=f,..` prints the rail share.
- B1 (proof b1_pair): June crowd mix (boaters, bowlers, bare heads, grey/tan/navy/brown coats, shirtwaists), 22 staggered
  actions (10 head turns, 3 talking pairs, 6 knee leaflets, the stander at 3.6, speaker gestures, 6 gallery turns, the
  latecomer walking the left aisle on the hook's back walk), A turns to B in the last 12 frames; gallery thinned 20%.
- Senate: galleries empty and doors shut in S1 and S3 (spectator loops and `nearrail` deleted; executive session still
  to VERIFY in the Senate Executive Journal). Cap mouldings (lip, cove, worn edge, hand line, joints every 1.6 m) and
  recessed panels; slatted benches with leather pads, buttons and scrolls; 8 traces of the public; pilasters + cornice;
  brass handles; spittoons; page stools. S1 pane-grid light (the floorpool spot above the iron bars), S3 0.7 stop down,
  teal-grey fill, gas globes 2.0. Seated senators from the derived winter variants (bare, grey, white, bald, 20% top hats).
  S1 speaker + 4 turners + a page (nyc_clerk, 0.85) walking to an east desk; S3 13 risers sweeping left to right, feet
  beside the chair. Rail share (`rail.sh`): S1 f0 19.5%, S1 last 24.7%, S3 hold 16.8-19.6%; S4 from f241 0-3% (only the
  wall corners). S4 rebuilt: draught, slip 85 cm inward over the edge, swing out and back, the sheet flat at the lens
  (print right way round), black at 11.5 s.
- Santa Mesa: night values (road #3c4660 over paddies #161d2e, dikes with pale tops), horizon band ring, 26 small steady
  city lights, ground dressing, fence nodes/lashings/broken poles, Manila glow WNW. N1 pa3 profile, comrade low behind a
  bag pile, the bat; N2 camera x -0.5 (shoulder sliver only), soldiers y 64 -> 60; N3 no far figures; N4 at the spec
  camera with pc3 from frame 0, a 2-frame stretched bloom, 2000 W light falling over 3 frames, recoil, flat disc smoke
  born at the muzzle, comrade flinch; N5 three depths (14/30/40), ripple outward from the road, pools, haze layers.
  `show_between` fixed (it kept a card up one frame past its window: the N1 black card stayed for the whole shot).
- Motion renders started (run_moves.sh, look v2) -> `times_r2.txt`.
- **Round 2 renders done** (50 %, 24 fps, 24 samples, look v2): `C:\15minhistory_renders\ep3\previews\ch67\ch67_<cam>_r2.mp4`
  (b1 161, b2 194, s1 276, s3 305, n1 238, n2 104, n3 95, n4 77, n5 295 frames, ffprobe-checked), `ch67_animatic_r2.mp4`
  (1385 f), `ch67_contact_r2.jpg`. Round 1 files untouched. Times: b1 339 s, b2 374, s1 281, s3 371, n1 342+196 (a GPU
  driver crash at f80, resumed), n2 330, n3 71, n4 77, n5 3357 (the flash objects; budget for it). Frames deleted.
  Frame-by-frame strips kept: `tests/ep3_preview/ch67/w_b2_*.jpg`, `w_s4.jpg`, `w_n4.jpg`, `w_n5.jpg`, `w_s1.jpg`.

### Round 2: checklist items failing or weak, and motion problems left
- B2 #4: the paper moves 15-28 cm at each pose change (pr -> po, pt -> pr, through ps3): it slides over the 2-frame
  crossfade (4 frames), so the old drawn arm ghosts for a frame while the sheet travels. Hidden during the ps3 turns.
- B2 #5: the turns have a 2-frame lean but the reach cells (po/pt) pop in by crossfade; no in-between reach drawing.
- B1 #8: hat shares by weight (boater 35, bare 25, bowler 22, top 18 of men) not counted on the frame; the standing
  gallery still all drawn originals (top hats). Repainted heads on the PP cells fail, so B2's heroes wear top hats.
- S1 end (#13 ok at 24.7 %): the grazing end frame shows the cap and the far wall more than the chamber.
- S4 #17: f242-250 the floor wall and parapet faces of the corner show at the frame edges (10-15 %) as the camera
  tips over the edge; the sheet reaches about half the frame before the hard black (not "all of it").
- S1/S3 #14: about 45-60 senators readable from the corner, small; the risers' timing sweep is left to right by bearing.
- N1: the s090 head lift was skipped (not checked on a still pair). N2: Grayson's back is only a thin sliver at the
  left edge (under 18 %, but it barely reads as a shoulder); the four are pale and alike.
- N4 #20: he aims frame right but toward the lantern side (the spec camera); a camera that puts the lantern on his left
  hides him behind the post. The flash bloom is small; the flash light makes the sandbags under the post flare.
- N5 #24: the flashes are faint and few per frame (2 frames each); the "line" reads weakly; lower-half luma 6.0 %.
- Not done: the pose sheets of section 8 (Flow) beyond the cut PP_r3 cells; spittoons/stools are small at this distance.

## Round 3 (Dec 2): coordinator review of round 2
- **B2 #4:** at every pose change of the holder (outside the back-view turns) the new drawing starts slid so its drawn
  hand is where the paper is and eases home over 0.9 s (`body_shift`; a lean toward the neighbour, vertical part capped at
  5 cm); the paper follows one continuous path. Hero crossfades 4 frames (linear alpha ramp). B2 rendered at 48 samples
  (the hashed half-alpha frames were grainy at 24). Remaining jumps (17-29 cm) are only inside the ps3 back-view turns,
  where the sheet is behind the torso. Peak paper step in a lean about 6-8 cm per pose.
- **B2 hats:** the repaints fail on the tilted PP hats; the heroes keep drawn top hats (period-correct). Left as is.
- **N2:** the four walk y 22.5 -> 18 (about 30% of the frame high), a cool sky rim from the north (sun 0.75 + rim 1.4),
  Blockhouse 7's lit window and glow at depth, stones and rut patches up the road. **No moonlight:** FACTS C2 / spec
  rule 5 (no moon until after midnight), so the "moon" lift is starlight and the sky rim, no moon disc or moon shadows.
- **N5:** the foreground bamboo clump moved before the lens (upper left at the start), plain fill 1.1, the sky rim, flash
  cores 1.6x and glows 1.5x, a point light per middle-line post too, dark palms and bamboo at every near and middle post
  (silhouetted by the pools).
- **N4:** the lantern post stands behind him (moved 2.6 m west, 2 m south in this shot only; the haversack dropped), so
  he aims frame right into the dark; the light is on his left.
- **S4:** the clear point moved west (8.9, -7.45), the aim pushed 0.5 m inward: f242-250 rail share 0-0.6%; the sheet
  fills the frame for the last 2 frames before the black.
- **N1:** the head lift: s090 for 16 frames at 15.4 s (the stand profile; scale matched by the hook).
- `animatic_ch67.py`: `CH67_FALLBACK=_r2` cuts unchanged shots (b1, s1, n3) from their r2 mp4s.
- **Round 3 renders:** `ch67_{b2,s3,n1,n2,n4,n5}_r3.mp4` + `ch67_animatic_r3.mp4` (1385 f; b1, s1, n3 cut from r2), all
  ffprobe-checked; frames deleted. Times: b2 544 s (48 samples), s3 329, n1 375, n2 160, n4 68, n5 689.
- Still weak: in each B2 lean the paper sits beside the fading-in arm for 2 frames of the 4-frame dissolve; the lean
  itself (A slides up to 28 cm toward B and back over 0.9 s) is visible as a lean. N5's flashes are still points at
  this distance (better, not big). N4's flash light flares the breastwork bags.

## Round 4 (Dec 2): FIXES_V2 #15, the Filipino soldiers' march in N2 (Ellis: "look weird when they're marching")
Progress log (resume from the last line).
- Diagnosis (ch67_n2_r3 frame by frame): the four used the square-on ga kit, whose ga4-6 are mirrors of ga1-3, so the
  rifle jumped shoulders every step; all four changed drawing on the same frame (the hook steps kits on the clock,
  5 frames a drawing, no per-walker phase); cadence unrelated to their 1.0 m/s; four clones abreast in a straight line.
- New `ep3/blender/walk_lock.py` (scene-side wrapper, installed last after card_extras / card_poses; shared kit files
  untouched): per named root it sets the drawing from the ground walked (stride-locked), holds the card where each drawing
  began (planted foot), on twos with a per-walker parity, a small rise on the passing cells, sizes by stand_h.
- N2 restaged: a raised earthen footpath (pilapil) from the north-west joins the road's west edge at SJ (-0.3, 19.3); the
  four come down it in a loose file (gaps 1.5/2.9/4.2 m, lateral jitter) at ~42 deg to the lens, left to right, on the
  3/4 front kit wa1-6 (legs alternate by leg_guide, rifle stays on one shoulder). Paces 1.12-1.21 m/s, steps 0.67-0.73 m,
  random cycle phase each, weights 0.26/0.28/0.46 per step (the measured planted-foot drift, softened). Lead ramps down
  onto the road at the end. Focus moved onto them (was 62 m). Camera unchanged (a pan right was tried: it brought the
  lantern post in as a near-lens blur, reverted). N5 untouched (still the old ga walk, ~20 px tall there).
- **Done (Dec 2):** N2 rendered (24 samples, 213 s incl. build, 104 f; a first east-side pass took 177 s and was discarded):
  `C:\15minhistory_renders\ep3\previews\ch67\ch67_n2_r4.mp4` + `ch67_n2_before_after_r4.mp4` (r3 | r4), ffprobe-checked;
  r3 untouched; frames deleted. Animatic not rebuilt. Left: the wa kit has only 3 drawings a step (a big wa3 -> wa4 gap),
  so the walk is stepped rather than fluid; at frame 0 the lead is half behind Grayson's shoulder; N5's distant four still
  walk on the old ga kit in step (tiny, not re-rendered: give them walk_lock + a staggered file if N5 is redone).

## Round 5 (Dec 2): Senate rebuild (Ellis: "the Senate scene also is a little boring in terms of shot and the paper falling is not super effective in terms of drama"; new ending: the tally and the gavel)
Progress log (resume from the last line).
- New `ep3/blender/senate_r5.py`, exec'd from ch67.py's Senate branch (`SEN5=0` brings back the round 2-4 code, kept
  as is under the `else`). The leaflet fall is gone (no leaflet on the cap; the gallery-bench traces stay). Same clip
  lengths, so the edit only swaps files: `ch67_s1_r4.mp4` (276 f) and `ch67_s3_r4.mp4` (305 f = S3 + S4a + S4b).
- `ch67_edit.py`: CAMs `s4a` / `s4b` share the s3 timeline. Segments (clip frames): S3 0-163 (cut before
  "fifty-seven", audio 5.85), S4a 164-226 (cut at 8.46), S4b 227-304. **Gavel strike = clip frame 270 (11.25 s =
  ch07 audio 10.25, the onset of "needed" 10.26)**; black from frame 276 (as round 3's black).
- S1: 40 mm dolly at seated-head height from inside the empty east end of row 4 (its chairs hidden), (5.72,-7.05,1.62)
  -> (6.45,-6.70,1.65), looking WSW across rows 3-0; dressed desk tops with an inkstand as the soft foreground; nearest
  senators 0.6-0.75 of frame height; the speaker (businessman pa1/pa2/pa1 on the old beats) on his feet ~8 m out,
  chosen by an occlusion test so no nearer head covers him across the move; 3 near senators turn toward him.
- S3: 36 mm, low (1.45 -> 1.40 m) in the west side aisle pushing in toward the dais (drape, 45-star flag in the haze);
  8 senators rise in turn 0.6-6.3 s (0.7-0.9 s apart, never within 0.4 s), the last the nearest, centre frame, just
  before the cut; each rise = nyc_gent_sit -> nyc_gent (the only seated set with a matching standing drawing, so the
  risers wear the drawn top hats), 2-frame crossfade, 2-frame dip of anticipation, feet beside the chair on the side
  nearer frame centre. Seats right at the lens edge left empty (a soft hand-and-knee fragment showed at s1 f0).
- Hats: the bare-head repaints read as painted domes close up, so within 4 m of the lens only drawn hats (top hats,
  the bowler repaints), 4-8 m brown/grey/white hair (no bald pink domes), beyond that the full winter mix.
- S4a: `ep3/tools/tally_sheet.py` -> `assets/tally_sheet.png` (ruled sheet, printed YEAS | NAYS, "Feb. 6, 1899" in
  the clerk's hand, 57 and 27 tally marks in fives, two sum rules). On the clerks' desk under a desk lamp (room light
  halved); a dip pen (steel nib, black holder running out of the frame top-right, no hand) writes "57" (frames
  167-185, on "fifty-seven") and "27" (197-214, on "twenty-seven") as 3D ink curves revealed along their length; ink
  pot top-left, a ledger corner. The look's screen-space contact shadows are switched off in this shot (they drew a
  long grey wedge off the pen).
- S4b: a turned gavel and sounding block on the presiding officer's desk, 50 mm at desk height from the east, slow push;
  the gavel held raised (handle out of the top, a hand-held drift), wind-up out of the top at 259-266, the blow 266-270
  (accelerating), lands on 270, rebounds and settles; dust puff, the desk lamp flashes x2.6 for 2 frames, a 3-frame
  camera shake, motion blur; black from 276. (Accuracy note: the Senate's own gavel is the handleless ivory one; a
  handled gavel is staged here because the hand must stay out of frame.)
- Proof stills + contact: `tests/ep3_preview/ch67/r5contact/contact.jpg`. Motion renders started (r5_moves.sh).
- **Round 5 renders done** (50 %, 24 fps, 24 samples, look v2), ffprobe-checked, frames deleted:
  `C:\15minhistory_renders\ep3\previews\ch67\ch67_s1_r4.mp4` (276 f, 11.5 s) and `ch67_s3_r4.mp4` (305 f, 12.71 s:
  S3 0-163, S4a 164-226, S4b 227-304, strike f270 = 11.25 s, black from f276); strips `ch67_s1_r4_strip.jpg`,
  `ch67_s3_r4_strip.jpg`, contact `ch67_contact_r5.jpg`. Old r2/r3 files untouched. Times incl. build: s1 293 s,
  s3 185 s, s4a 65 s, s4b 85 s. Re-render: `bash tests/ep3_preview/ch67/r5_moves.sh` (then concat the s34 folders).
- Still weak: the risers all wear top hats (the only matching seated/standing pair); S1's foreground desk slab is heavy
  (~35% of frame) and the upper wall still shows; S3 senators are mid-size (nearest seated ~0.6 frame h, risers 0.4-0.5)
  and the vote light is grey-flat; the gavel blow is 1 frame between the raised pose and the block (a motion-blur smear,
  no visible downswing arc); the nib reads half-pencil at small sizes; the edit's tally overlay (57 / 27 / 56 NEEDED)
  now doubles the written totals.

## Round 6 (Dec 3): 2D gavel (Ellis: the new Senate shot is good, but the gavel "is hitting wrong")
- Round 5's S4b: the gavel hung off frame right with its handle out of the top, then jumped to frame centre and landed
  upright (handle vertical, head flat on the block, no arc). Replaced by a 2D card strike; S3 and S4a untouched.
- Sprite: Flow sheet `flow/in/sprites/sprite_gavel_r1.jpg` (style repo; green key): forearm in a frock-coat sleeve +
  hand gripping the gavel, the gavel alone (unused), a walnut sounding block (side view).
- Plate: `senate_r5.py` s4b now takes `GAVEL2D=1`: no 3D gavel, block, wear patch, dust, glow, lamp flash, shake or black
  (the desk, the papers, the inkstand, the dais lamp and the blurred chamber stay). Camera lowered to desk height and
  level, a stage framing for a side-on card: `S4BA=S4BB=0.86,5.77,2.19 S4BAA=S4BBA=0.40,5.795,2.19` (0.06 m over the
  desk top, the block spot at x 64 %, its base at 83 % of frame height). One still (frame 250), look v2, 24 samples,
  rendered at 100 % (1920x1080) so the slow push is done in 2D without softening; output 960x540 as round 5.
  Plate: `C:\15minhistory_renders\ep3\work\ch67_r6\plate_b\ch67_s4b_f250.png`. Re-render (one Blender at a time):
  `GAVEL2D=1 S4BA=... LOOK_V2=all CARDS=1 CAM=s4b MODE=still FRAME=250 SAMPLES=24 blender -b --python render/utf8.py
  --python ep3/blender/look_v2.py --python render/cards_hook.py --python ep3/blender/ch67.py -- <out> 100 still`.
- 2D: `ep3/tools/gavel2d.py` (style repo). Keyed at 2x (green dominance), despilled, matte eroded 1 sheet px; card
  treatment as look v2's card people: levels (ink / cream), warm lit tone, a light print curve, a thin rim on the edges
  facing the lamp, a contact shadow under the block, the head's shadow sliding in to meet the block on the desk.
  The sprite block replaces the 3D turned block (a round 3D block next to a side-on card read wrong).
  The arm is a two-piece puppet: the sleeve (extended left by its own column, the elbow pivot off frame left) and the
  hand+gavel (wrist pivot at the cuff's lower edge, under the sleeve end, so no gap opens at the joint).
- Timing (clip frames): held raised 227-258 (handle ~55 deg, hand-held drift in angle and position); lift to 64 deg
  259-264; downswing 265-270, elbow leading, the wrist snapping late: 62 / 56 / 43 / 25 deg on 266-269, a rotational
  smear on 267-269; **contact on frame 270 (11.250 s)**: handle horizontal, the head's flat end on the block's top face
  (4 px overlap at 1920; the sprite's flange is rounded), squash 270-271 (arm and block), rebound 5 / 2.2 / 0.7 / 0.2 deg
  271-274, settled 275; flat dust clouds and ink impact lines 270-274, warm lamp flash 270-272, shake 270-272; slow push
  1.00 -> 1.07 toward the block over 227-276; black from 276 (round 5's black frames, reused).
- Splice: frames 0-226 stream-copied from `ch67_s3_r4.mp4` (227 is an IDR there; decoded 0-226 checked identical),
  227-304 new (libx264 High, crf 18, medium, yuv420p, as r4). Out: `C:\15minhistory_renders\ep3\previews\ch67\ch67_s3_r5.mp4`
  (305 f, 24 fps, 960x540, 12.708 s, ffprobe-checked; frame 270 pts 11.250 s); strip `ch67_s4b_r5_strip.jpg` (255-276);
  phone preview `ch67_s4b_r5_preview.mp4` (frames 161-304, 6.0 s). Run: `python -X utf8 ep3/tools/gavel2d.py` (~35 s);
  `--frames 262,270` for stills.
- Still weak: the long horizontal sleeve crosses most of the frame at contact; the sprite's head flange is rounded, so
  only its middle touches the block (a sliver of the bright paper shows at the corners); the dust is small at phone size;
  the hand-held drift is slight; no audio in the clip (the crack SFX goes on frame 270 in the edit).
- **Round 6b (Dec 3, same day; coordinator review of the strip):** 269 -> 270 still read as a jump (the forearm fell
  almost all its height in one frame and lay flat across the desk); 264-267 looked alike; effects too small for a phone.
  Now: the forearm angle and the wrist angle both run on an ease-in over 264-270 (`DOWN0, EXP_E, EXP_W = 264, 2.2, 2.6`;
  lift 259-263): handle 63 / 60 / 53 / 41 / 24 deg on 265-269, the wrist drops 4 / 16 / 27 / 38 / 51 / 71 px (at 1920)
  per frame, the head end is 220 px (~0.85 head-heights) over the block on 269, smear 0.3 / 0.5 / 0.72 on 267-269.
  At contact the forearm slopes down 12 deg from frame left (`PHI_C`) and the wrist is bent up 12 deg (`W_C`), so the
  handle is still horizontal; the elbow pivot is solved so it sits at x -70 (off frame), y 487. Dust clouds and impact
  lines x1.5, and the effects now pass behind the hand and gavel (they crossed the fingers). Contact still on 270
  (11.250 s); ch67_s3_r5.mp4, the strip and the preview overwritten (305 f, ffprobe-checked, 0-226 identical to r4).
