# SET 11 log: Haiti's legislative chamber, June 19, 1917

Spec: `<P>/ep4/scenes/set11_haiti_BUILDSPEC.md` (section 14 overrides). Status / resume: `<P>/ep4/scenes/set11_STATUS.md`.

## Files
- `set11_haiti.py` (all four spaces; `CAM` picks the shot), `set11_kit.py` (helpers, texture-pass shader `surf`, the
  `Card` system, fcurve baking, the hinged decree), `set11_edit.py` (timings, trimmed), `animatic_set11.py`.
- Textures drawn with Pillow (Blender's Python has none): `ep4/tools/set11_textures.py` -> `assets/set11/`.
- Runners: `ep4/tools/set11.sh <cam> still|move [scale]` (waits for any blender.exe first), `set11_stills.sh`,
  `set11_moves.sh` (encode, ffprobe, delete frames), `set11_contact.py`.
- Load order: `render/utf8.py`, `ep3/blender/look_v2.py`, `render/cards_hook.py`, the scene. The scene enables look_v2
  itself (`cardlight levels rim contact grade key`, + `fgdark` on 03 / 04 / 07; mood `interior`, exterior `day`).

## Trim (section 14)
Rendered: 01 02 03 04 05 06 07 08 10 11 12 13 16. 09 merged into 08; 14 = 10's last 2.5 s (10 renders 5.0 s body);
05 opens on him stopped (2.2 s); 11 is 1.0 s. Ch 1 body total 50.2 s.

## Decisions that differ from the spec (framing / staging won)
- **s11_01:** the gendarmes' doorway moved from y 19.0 to y 20.4 (so the officer passes it at local ~80, as the spec's
  local-70 cue intends), and gendarme B steps out of the arcade bay opposite (east), not the same doorway: two men
  leaving one doorway would cross in front of the officer or the lens. Both then flank him, 0.7-1 m behind.
- **s11_02:** the hand card is life size at 1.05 m (not 0.75 m): at 85 mm a 0.34 m hand at 0.75 m is taller than the
  frame. The cuff runs off the top edge; the pinch sits at frame centre. The folded decree hangs from the pinch with its
  seal toward the lens (the seal reads on "one sheet of paper"); with the seal turned away the folded packet showed only
  its back and the seal never read (round 2).
- **s11_03:** camera at (1.75, 10.3, 2.75), 30 mm (spec: 5.4, 9.6, 24 mm). From the spec's corner the officer is seen at
  98-140 degrees while he crosses the frame. He uses the straight-back walk (F1g), never the 3/4-back cells: at that size
  the H1g drawing reads an ear and cheek line. Logged geometric bearing in frame: 116-156 (the drawing is the back view
  throughout). The speaker stands at the aisle end of row 2, west arm (frame x ~0.6), lit by a soft spot (the edge of a
  shaft) so he reads.
- **s11_04:** aimed 6 degrees right so the speaker stays readable at frame right until he stops at local 70.
- **s11_05:** the officer's P1 / P2 / P3 cells with the paper as DRAWN (no paint-out, no 3D unfold): the trim opens
  the shot on him stopped, so there is no hand-off from the walking 3D decree inside the shot. Never the 135 cell.
- **s11_06:** the pen card keeps its drawn page (h_inserts2 panel B); the alpha-wipe ink line is not built. The ink
  blot grows from local 50.
- **s11_08:** the merged 09 beat (man B stopping at the door) can't be in this frame: the camera faces away from the
  doors. Open item.
- **s11_10:** the corridor is built behind the doors; the gendarmes are true silhouettes (no `sprite` node, so look_v2
  leaves them dark).
- **s11_11:** 50 mm at 0.6 m, f/8 (spec 85 mm, 0.45 m, f/2.8 read as an unreadable blur at 50 %).
- **Flag:** Flow-plate flag texture (blue over red, arms panel, toned) as a draped banner; the first box flag read as a
  Russian tricolour against the bright side-door arch.
- **Haze:** the spec densities x2 (`HAZEK`, default 2.0): 0.012 read as no shafts at all in EEVEE.
- **EEVEE legacy:** glow panels / glass / motes need `shadow_method = 'NONE'` (the round 1 sky panels outside the
  windows blocked the sun completely; `visible_shadow` does nothing in legacy EEVEE).

## Sprites
See `<P>/ep4/scenes/set11_STATUS.md` step 1.

## Motion round 1 (Dec 4) and fixes
- All 13 shots rendered at 50 %, 24 fps, 24 samples (48 on swap frames), mp4s ffprobe-checked (frame counts match),
  frames deleted. Animatic 69.2 s (ch 1 3D on screen 51.7 s incl. the 14 tail).
- Fixed and re-rendered: s11_03 (the door light was aimed away from the room, so the wedge never came: now the warm
  wedge floods the aisle and near benches from local ~36, the visible sign of the door); s11_01 (gendarmes on wider lanes
  x -0.75 / +0.95, so they flank him at the frame edges instead of blocking him); s11_10 (door light 1100, less glare).

## Open problems (not fixed)
- **s11_03: the door leaf itself is never in frame** (from any camera that also sees the dais it is behind the lens;
  the spec's own camera has the same geometry). The interruption reads through the light wedge, the heads turning and
  the speaker, not the swing. The speaker is readable but small (~1/6 frame height). Consider a 2 s insert of the leaf
  opening from inside, or let the edit open on the wedge.
- **s11_04: the speaker passes close to the lens around local 96-112** as the camera advances (big card near frame right).
- **s11_05: the side-door gendarmes barely enter the frame**; the decree is drawn (P cells), no 3D unfold.
- **s11_08: man B's stop at the door (the merged 09 beat) is not in the shot** (the doors are behind the camera); a big
  flat-lit public bench sits at frame right.
- **s11_02: the seal faces the lens** (it does not "show through"); light bars do pass over the paper.
- **s11_06: no alpha-wipe ink line**; the pen card keeps its drawn page.
- **Crowd tint**: look_v2 cardlight reads the sprite texture directly, so the man-B blue tint on A's seated cells barely
  shows: the seated house is one face mirrored. Lawmaker B has no seated / rising cells; man C was never drawn.
- **Life pass is partial**: motes (static particle clouds drifting), shutters breathing, birds, palm fronds, the flag
  wave. Not built: paper corner lifts, the shutter tick and bird shadow in 12, the decree panel lift in 16, the pigeons
  and heat shimmer in 13, people weight-shift cells (breathing scale only).
- **s11_13**: the 12-degree three-quarter reads almost frontal at 62 m; mountains are regular faceted cones; no haze ramp.
- **Heads**: lawmakers measure 7.5-8.0 heads (slightly small heads), left as drawn.
- Feet: walkers step by distance on twos (no slide by construction); not checked frame by frame on every walker.

## Polish round r3 (Dec 4): Ellis's notes + coordinator's
1. **Walk flicker, causes found:** (a) cards were anchored at their bounding-box centre, which shifts as the legs swing,
   so every drawing jumped sideways ~4 % of frame width; (b) the officer's F1g frame 1 has plain unlaced boots (a Flow
   edit) against laced boots in 2 / 3, so the cycle flashed boot styles; (c) roots on twos against a camera moving on
   ones; (d) HASHED alpha re-sampling its noise every frame on card edges and shadows; (e) breathing scale on walkers.
   Fixes: `ep4/tools/set11_anchors.py` writes set.json `anchor` (head-and-torso centroid) and the kit anchors every
   card on it; the officer cycle is fa3 / fa2 / fa3m / fa2m (legs-mirrored copies, laced boots, upper body and grip hand
   kept); walks along the lens step their root on ones (`walk_states(ones=True)`); cards and insert cards use alpha
   CLIP (cross-fades become clean swaps); no breathing on walkers. Checked on a 12-frame strip before rendering.
2. **Hand insert:** the new firm-grip hand with the drawn folded decree (`hand_decree.png`, cut by
   `ep4/tools/cut_inserts_r3.py`), on a pivot above frame (the elbow) swinging with the walk. The empty-grip cell is cut
   (`hand_empty.png`, wider key for its off-green) but not used.
3. **Five men:** C (frock coat, grey beard), D (linen suit, glasses), E (brown three-piece) cut as `c_ep4_lawmaker_c/d/e`;
   B gained seated / rising / seated-back cells (B's look-back cells renamed pg). C/D/E T1 filed at their drawn 20 / 35
   / 40. Heads: head_fix measures them 7.4-7.8 (A 7.85, B 8.0); by eye they were slightly bigger than A, so their heads
   are scaled 0.94-0.97 to match A. `assign_men()` gives every seat a man so no two neighbours in a row (and no seat and
   the seat behind it) are the same man; a group a man lacks falls back to his own nearest drawing, never another man.
4. **Seats:** every chair faced away from the dais (a sign error in the chair yaw). Now the seat front faces the dais
   centre along each arc; public benches already faced the dais.
5. **Pen insert:** new Flow art split into page / hand / ink layers (`ep4/tools/pen_layers_r3.py`): page upright for the
   writer, the writer at the bottom of frame (camera on his side), the hand moves 3 cm in 4 strokes, the line grows behind
   the nib (UV reveal driven by the object colour), he stops mid-word, the blot spreads.
6. **Fanlights:** rays ran hub-to-hub through the full circle; now hub to rim in the upper half disc only.
7. **Exterior:** rebuilt (street with ruts, side street, railings on a plinth with gate piers and urns, galleried
   two-storey neighbours with hip roofs, garden walls, palms + mango trees, three hand-sculpted ridgelines with haze in
   their colour, banded sky, a mule cart, ten people crossing, gendarmes at the steps and the gate, pigeons (two take off),
   heat shimmer, lamp post and hitching rail); camera from the street corner ~28 degrees off the facade, 35 mm.
8. **s11_03:** tightened (32 mm from the east public benches, framed on the speaker); new **s11_03b** (2 s): the door
   leaf swings open toward the lens from inside, light floods in, the officer and two gendarmes in silhouette.
9. **Latch:** raking low angle (40 mm, f/5.6), its own finer-grained door material, iron straps with rivets, nail heads,
   a forged U-staple keeper on a plate, a curled bar end and a pin cap, scuffs; the sun bar dimmed.
10. **Decree on the bench:** at the front edge, its lower panel turned up toward the room, a warm narrow kick light: a
    small cream sheet that reads from the back of the room (12, 16).
11. **Ink line** grows (see 5).
12. Bench in 08 no longer lit by the door light; 04's camera eases to 6.5 m behind him (the speaker leaves frame right
    instead of passing the lens); 05 at 40 mm with the gendarmes stopping in frame; life: bird shadow across the middle
    shaft (12), the shutter tick (12), paper corners lifting by the east windows, weight shifts on standing gendarmes,
    pigeons and heat shimmer outside.
- After the r3 contact: 03 now opens with the door already open (03b shows the swing) and the officer entering, so he
  walks into frame and away down the aisle by the end (logged bearing in frame 146-157); the page in 06 gets a little
  glow (it read grey in shade).

## Still open after r3
- The bench decree is a small cream sheet: its lower panel is turned UP toward the room (the hinge sign drapes it up, not
  over the edge). It reads as a sheet on the bench, physically a little odd at close range (16's end is still ~12 m).
- 04: the speaker ends large at frame right in the last ~1 s (he no longer passes the lens).
- 05: the side-door gendarmes are at the frame edges, not centre.
- 08: man B's stop at the door (merged 09) still not in the shot.
- The officer's back walk is a 4-drawing cycle (fa3 / fa2 / fa3m / fa2m) held ~6 frames each: steady now, but it is not
  a true 6-drawing walk; a back walk with the grip drawn on both contacts would make it smoother.
- Crowd men C / D / E have no head-turned front cell (P2) and no standing-with-papers cell (P4): they fall back to their
  own seated / standing drawings. B has no back head-turned cell (P7).
- C / D / E T1 are 20 / 35 / 40 (no true front stand).
- The empty-grip hand cell is cut but unused.
