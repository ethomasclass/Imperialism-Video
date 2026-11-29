# Ep 2 transitions (3.7 wire ride, 6.1 blast to newsprint, 6.2 mine to front page)

## Files
- `transitions.py`: standalone sets: `wire` (Havana key desk + the tunnel inside the wire), `mine` (harbour cutaway).
- `transitions_parkrow.py`: runs parkrow.py up to its render section, then adds: `wire_exit` (cable office interior,
  window opened by deleting the pane faces and a boolean cut in `sun_body`), `press_sheet` (a newsprint sheet on press 2's
  delivery table), `fp_journal` (the newsboy's pa3 card repainted with the Journal page).
- `transitions_cut.py`: `tex` (calmed newsprint), `page` (engraving + pa3_journal.png 8x + picture corners json),
  `run <jobs>` (one Blender at a time, waits on any blender.exe), `cut` (assembly, flashes, dissolves, contact sheets).
- Frames: D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/transitions/<shot>/ and `_cut/<name>/`.
  Previews: tests/ep2_preview/transitions/<name>.mp4 + _contact_<name>.jpg; textures in tests/ep2_preview/transitions/_tex.

## Order
    python ep2/blender/transitions_cut.py tex
    python ep2/blender/transitions_cut.py run mine && python ep2/blender/transitions_cut.py page
    python ep2/blender/transitions_cut.py run wire wire_exit press_sheet fp_journal
    python ep2/blender/transitions_cut.py cut

## The three clips (24 fps, 960x540)
| clip | length | built from | where it joins |
|---|---|---|---|
| wire_ride.mp4 | 8.04 s (193 f) | wire 0-118 (Havana 0-41, white flash 39-44, tunnel 42-118, white out at the end) + wire_exit 0-73 (from white) | starts on "...the Butcher." (ch 3 ~107.2 s), runs through the 3 s music tail into ch 4; cut to `parkrow dome` on "Here's how Americans found out" (ch 4 2.72 s). Ends on the `cable` framing |
| blast_newsprint.mp4 | 5.58 s (134 f) | maine_blast/blast 0-29 (pushed to white 26-29), 0.5 s white, grain 16 f, dissolve (8 f) into press_sheet | ch 6 0.00; replaces blast+burn+sink if used (the flash is still 1.208 s, so the hit sfx lines up). Ends on the press room, joins `row` ("Nobody knew what") |
| mine_frontpage.mp4 | 10.33 s (248 f) | mine 0-43, freeze + roller wipe into the engraving (30 f), dissolve (6 f) into fp_journal 0-179 | in at "destroyed by an enemy" (ch 6 ~20.8 s); engraving on "printed a drawing"; page in his hands by ~25.6; reveals the crowd for "A slogan went around"; out at "There's a word" (31.0) |

## Staging notes
- Tunnel: 12 twisted copper strands (one turn in 40 m) over a gutta-percha shell; brass binder bands every 2.6 m; the
  jute and iron-armour layers show as stripes in the rims of four gaps. Morse pulses spell C U B A (dots/dashes, grow in
  ahead of the lens), 3 travelling lights, 10 filaments, 60 fixed light streaks; motion blur in the tunnel only.
  The run eases from 6 to 23 m/s, slows by half past each window, surges at the end (vel() in transitions.py).
- Glimpses are closed "diorama" boxes round each gap (flat emissive poster colours): poles/royal palms/hills/stars
  (Cuban night), sand/weed/fish/light shafts/bubbles (the Straits), sea/surf/palms/lighthouse (Florida before dawn),
  three ranks of lit buildings + poles + the sun (a city at dawn).
- Hands (Ellis, Nov 28): Flow cards c_hand_key pa1/pa2/pa3 stand on the Havana desk (side view, the drawn plank hidden in
  the desk): Morse C (dash dot dash dot, 2 frames a unit), a letter space, then the long dash that sends the pulse (f 27);
  pa2 while down, pa3 two frames after release, pa1 otherwise, a slow breathing scale between taps; the spark and the
  wire start at the drawn contact and binding post; lamp-lit, hashed soft shadow. c_hand_write pa1-3 (shadow baked onto
  the pad by `tex`) lie on the desk's slope (28 deg) in the office, cycling on twos with word pauses while the sounder clicks.
- Office: invented; the window's pane, glazing bars and the operator silhouette are deleted, `sun_body` gets two
  boolean cuts. Clerk = c_nyc_clerk ta1 pose card (he holds a ledger: that is the drawing); a low-poly writing hand
  (replaced by the c_hand_write cards); the sounder clicks on a Morse rhythm.
- Journal page: right-hand page of pa3 repainted at 8x (nameplate blocks, banner word-blocks, the engraving, caption
  bar, 4 columns of grey bars; no letters). The card is rolled 12.2 deg for the close-up (the drawing tilts the page),
  swinging level by f30. Every later frontpage frame shows this page, so this clip REPLACES parkrow frontpage.mp4.
- Engraving: variable-width hatching (diagonal sky, level lines in the water, cross-hatch in darks) + edge lines, on the
  calmed newsprint; the burst stays bare paper. The mine scene is the Journal's claim drawn as a picture.

## Log
- Nov 28 16:34-17:20: three test passes at 25%, full pass at 50%. Fixes: Havana framing/hand/bloom, pulses toned down
  and grown in, strands thinned in the gaps, camera glance + slowdown at windows, diorama boxes no longer overlap
  (tight cap holes), mine/wire/burst made readable, burst glow scaled about its own centre, sheet table moved into the
  aisle, card roll routed through posecards' frame handler.
- Render cost at 50%: wire 0.6 min, wire_exit 1.5, press_sheet 0.9, mine 0.3, fp_journal ~16 min (rally crowd).
- 17:30-17:50: hand cards in (wire, wire_exit re-rendered); writing card enlarged, tilted, office lamp 70 -> 38 W.

## Ellis's notes, Nov 28 evening (mine_frontpage left as is)
- wire_ride (now 8.75 s, 210 f: Havana 0-41, tunnel 42-113, exit 114-209): no windows at all, closed all round. The
  dioramas are removed; travel shows in the tunnel itself: from the dip to the climb out (the sea cable) the inner shell
  turns tarred green-black and the binders turn to wider iron armour bands (dithered over 3 m each end). Tunnel 3.0 s.
- Exit re-staged (96 f): out of the white straight down onto the telegraph form (Flow tex_telegraph_form, cropped);
  c_hand_write cut off its pad (largest shape, feathered) with a soft shadow plane, its pencil tip kept on the ink head;
  wavy ink strokes (no letters) revealed under the tip by a keyed x threshold, advancing only on the sounder's clicks
  (1.5 lines); the hand lifts a touch in the pauses and breathes. Then up and back over the desk, out of the window, the
  `cable` framing. The clerk card is gone.
- blast_newsprint (now 22.0 s, 528 f): blast + burn + sink as rendered, sink cut at its frame 84 with a 30-frame
  smootherstep dip to white (full white at ch 6 13.92 s), 8 f of white, fibres then tone over 36 f (paper full at 15.75 s),
  a 20 f dissolve into the sheet, which settles with a small drift and turn over 1.5 s, then one smootherstep pull-out
  (f 30-126 of press_sheet) to the aisle view and a slow hold. "Nobody knew what" (14.70) falls in the white-to-paper
  resolve; the press room carries "Two days later, Hearst's Journal..."; trim the tail to ~20.8 s where mine_frontpage starts.
