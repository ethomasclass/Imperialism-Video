# Ep 3 Kawit, June 12, 1898: build log (resume from here)

Spec: `C:\15minhistorystyle\projects\American_Imperialism\ep3\KAWIT_SHOTS.md`. Nothing committed.

## 1. Sprites (done Nov 30)
`python ep3/tools/cut_cards_ep3.py cut bautista98 aguinaldo98 band98_cornet band98_tuba band98_clarinet band98_drum ph98_man ph98_woman`
Specs in `ep3/tools/cards_spec_ep3.py` (mapping read by eye off `ep3/cards_scan/_<id>.png`), wired in `render/cards_hook.py`.
Coverage sheets: `tests/ep3_preview/sprite_test/c_<set>_coverage.jpg` (walk GAPs expected: no walk kits by design).

| set | cells | notes |
|---|---|---|
| bautista98 | 16 | ta1-3, tb1-3; pa1-4 reading (pa4 3/4 back LEFT); **pb1 > pb2 > pb3 the flag raise in 3 steps**; pc1-3 flag held (near-front, 3/4 back R, back) |
| aguinaldo98 | 10 | turnaround; pa1 hands on the sill, pa2/pa3 applauding, pa4 from behind |
| band98_cornet / _tuba / _clarinet / _drum | 5 each | **one set per musician** (the costume picks the player): ta1 / pa1 = front playing A / B (the 2-frame loop), ta2 3/4 front R, tb1 3/4 back (drawn LEFT, `faces`), tb2 back (from band98_B5) |
| ph98_man | 12 | ta1, ta3, tb2 from A1; **ta2 / tb1 = P2's looking-up 3/4 front / 3/4 back** (A1 has no 3/4 views); pa1-4 hat raised cheering; pb1 applauding; pc1/pc2 concept variants |
| ph98_woman | 13 | ta2, ta3, tb1 from A1; ta1 / tb2 from the concept sheet ph98_C; pa1-4 waving a handkerchief; pb1 applauding, pb2 hand on heart, pb3 back looking up, pb4 hands clasped |

Cutter additions (ep3 copy only): `_src` (a sheet shared between sets: band98_B5, ph98_C), `_stand_sheets` (height target
when there is no A sheet), `_cellscale` (Bautista's flag-high bodies are drawn 8-12 % small: pb3 1.08, pc1 1.11, pc2 1.12,
pc3 1.09, measured head-top to sole against ta1), `_splitx` (band98_B2 #3/#4 tuba bells touch: cut at x 1037;
split_by_legs had cut between one man's legs). B3 box lines and B1/B4 corner labels: removed by strip_lines / drop_labels.
Heights (metres) are set in the scene (kawit.py PH): band / man 1.65-1.66, Bautista 1.65, Aguinaldo 1.60, woman 1.57.

**The flag (K2-K3 push, K6):** `python ep3/tools/kawit_flag.py` (run after any re-cut of bautista98: the cutter deletes
pb3f) draws `ep3/blender/assets/ph_flag_1898.png` (2400x1200, 2:1, 8-ray sun, 3 stars, no lettering) and keys the sprite
flag out of pb3 -> **pb3f** (the man only; set.json `flag_rect`, `flag_sun_uv`). kawit.py hangs the hi-res cloth 5 cm
behind his card, keyed per frame to the card, so the sun can fill the frame at full resolution. The cloth reaches 45 px
past his image-left fist and the sun is drawn compact (R 0.075 H, rays 2.0 R) so it sits clear of his raised arm in the
final framing (round 1 had the arm across the sun).

## 2. Blender set: `ep3/blender/kawit.py` + `kawit_edit.py`
Run (one Blender at a time):
```
CARDS=1 CAM=k2 FRAME=0|last blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/kawit.py -- tests/ep3_preview/kawit 50 still
CARDS=1 CAM=k2 MODE=move [FRAMES=a,b] ... -- tests/ep3_preview/kawit 50 move     (frames -> <out>/k2/0000.png, resumable)
```
`python ep3/blender/kawit_edit.py` prints the timing table (178 wpm + holds, 1 s handles): k0 120 f, k1 163, k2(-k3) 196,
k4(-k5) 195, k6 338. Build ~60 s (the flag pre-pass steps every frame through the hook), a 50 % frame ~1.4-2.8 s.

Layout and the director's choices are in kawit.py's header. Bay to the W / NW (shore 37 m west of the house), sun WSW low.
- K1: crane from (-46,-46,27) down through the hero palm's crown (K1_PALM) to eye-ish level on the window, 28 mm; villagers
  walk in on the lane, the yard 40 % full, the band forming up scattered.
- K2-K3: 35 mm at 1.12 m in the crowd, 0.6 m push; pb1 -> pb2 on "declared" (1.92 s) -> pb3f (+0.25 s), hats up 2.37-3.0 s,
  band loop starts with the flag; focus 2.6 m -> window over the raise; then the crane up and in to 1.05 m from the sun, 37 -> 52 -> 85 mm.
- K4-K5: inside over Bautista's shoulder (pc3), drift 1.3 m right, aim crowd -> band -> bay (WNW, horizon 3.2 deg above centre),
  35 -> 50 mm, rack band -> 3000 m across "It didn't come", hold.
- K6: K2's line of sight from 2.5 m, 6.3 m out, 50 mm, f/9, crane back 2.2 m and up 1.05 m over 14 s; golden look.

## 3. Renders (log)
Stills (50 %) in `tests/ep3_preview/kawit/stills/<cam>/`. Self-fix rounds (Nov 30):
1. Bautista/Aguinaldo stood on the ground (z not passed) -> on the hall floor. Roof eaves hung over the window heads -> eaves
   raised (thatch from ZE+0.55, over 0.85). A raised-fist card filled K2's left third -> no cards within 1.5 m of a
   camera, no raised arms within 2.8 m and 17 deg of the lens axis.
2. K3 end: his raised arm crossed the sun and the cloth's hoist edge showed -> cloth extended 95 px past his fist (free
   hoist droops a little), compact sun, end distance 0.72 m. **FLAG-SUN frame 172** (t 7.18 s, end of "...from the American
   one"): sun centred (0.02 deg), filling the frame height at 85 mm; his sleeve soft in the top-right corner.
3. K4: Bezier on a far aim swung the view into the floor; a hut and palms stood in front of the bay. Now kw3's composition
   (coordinator note): camera 3.2 m back in the hall at eye height, horizontal drift 1.3 m right, yaw/pitch eased by a
   monotone cubic (no overshoot), crowd (-6 deg) -> horizon (+2.5 deg above centre) due west; Bautista's back + flag soft
   at right, leaving at the left edge; the band moved to x -11.5..-13.7, y 0.6..4.4 (front row tuba, drum); a wedge
   bearing -26..46 deg from the window is kept clear of huts, palms, trees. f/2.0.
4. K6: no hats in frame -> camera 10.4 m back at 2.2 m, aim lower (z 2.95): raised hats along the bottom.
   (Flow drew the raised hats only ~3 % above a hat on the head, so they never rise high in frame.)
5. K0: the lane fence filled the frame -> camera 1.4 m behind the yard's own south fence, looking through a gap at the
   house (bigger); f/2.8 so the fence is soft. The bay is NOT in K0's frame (it lies behind-left); a weakness.
6. K3 motion: the card turns to face the closing camera, so the cloth's sun swung and the push whipped past his face;
   the cloth also showed before the raise. Now the aim eases onto the sun's true position per frame from K3's start,
   focus follows it, the end is 0.8 m square on (an iterated end point ran away), the cloth is hidden before frame 52.

**Motion previews (Nov 30, 50 %, 24 fps, 32 samples)**, frames in `tests/ep3_preview/kawit/<cam>/` (kept), mp4s checked
with ffprobe in `C:\15minhistory_renders\ep3\previews\kawit\`: kawit_k0/k1/k2/k4/k6.mp4 (whole clips with handles),
`kawit_animatic_ch3.mp4` (K1 + K2-K3 to the flag-sun frame + K4-K5, handles trimmed, 411 f = 17.1 s),
`kawit_k6_ch15.mp4` (290 f), `kawit_contact.jpg` (first/last of every shot + K3 sun frame; also in tests/ep3_preview/kawit/).
`python ep3/blender/animatic_kawit.py` re-encodes. Render times: k2 378 s (196 f, incl. ~60 s build), k4 312 s, k1 198 s,
k6 679 s (338 f; its flag pre-pass ~105 s), k0 56 s. About 1.3-1.5 s a frame.

**K3 FLAG-SUN frame: 172** (7.18 s into the k2 clip; animatic ch3 frame 115+57 = local end of part 2). Sun centred, ~0.7
of the frame height at 85 mm. The clip carries 1 s more (to 195), a slow creep in.

## Still weak / next
- K3 end: the cloth's hoist edge (dark hall beyond) shows as a soft band at frame left, and his sleeve in the top-right
  corner; the sun fills ~70 % of the height, not all of it. A bigger cloth (or a dedicated close flag insert) would fix it.
- Raised hats barely rise (Flow drew them low), so "hats go up" reads as arms and kerchiefs more than hats in the air.
- K6 reads flat: a broad dark band of the open ground floor across the lower frame; the crowd is a thin strip of heads.
- K0: the bay is not in frame (behind-left of the view); the house reads well through the fence gap.
- The band is small and partly under the sill in K5; the "tuba and drummer soft, close" is weak. Gulls too small to read.
- The 3D thatch reads as coarse shingles from below in K2/K6. No sound.
