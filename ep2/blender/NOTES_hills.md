# hills.py progress log (Ep 2 set: the coast and the hills)

Script: `ep2/blender/hills.py`. Shots served: 7.3 (ridge above the beach), 7.4 (cavalry walking), 7.5 (the climb),
7.8 (fever ward). Run with `CARDS=1`, one Blender process at a time (shared GPU).

## Plan
- One file, a ZONE switch taken from CAM (only that zone is built per run):
  coast (ridge, beach), road (road, trail), hills (climb, crest), ward (ward, cots).
- Animated modes: charge (the climb from behind, 8 s), march (road, 4 s).
- Placeholder cards painted in the script (ph_<costume>_<k>) for rider, buffalo, roosevelt, mambi*, us_inf, orderly,
  with walk drawings from behind or in profile depending on the camera.

## Log
- Nov 27: read santiago.py, countryside.py, kit, look/fx, cards_hook, lessons R5/R6, plates S7-S9, concept sheets.
- Nov 27 (session 2): wrote `hills.py` (all four zones, modes charge/march) and `card_extras.py` (render_pre handler:
  per-figure walk phase so columns are not in lock step; drawn pose cells pa1-pa3 via root['pose_cell'], mirrored
  toward root['pose_at']; cubic filtering on sprite cards). Real sprites replace the placeholder plan; only the
  orderly is a placeholder. Next: first renders per zone, fix by eye.
- Nov 27: card_extras: render_pre was too late (frame already synced); now wraps cards_hook's _update through the
  hook's globals (type(bpy.ops).__getattr__.__globals__). Pose cells and walk phases confirmed in renders.
- coast: 'ridge' (hero) behind six mambises on the brow, pier, boats, fleet, coastal mountains west; 'beach' became
  the view from behind a boat of U.S. infantry (back views) running in at an empty beach, Cubans on a knoll above.
- road: 'road' side-on Rough Riders crossing with Roosevelt (profile walks); 'trail' 10th Cav + RR walking away,
  a Cuban guide ahead. Each column is built only for its camera.
- hills: 'climb' from behind (fa back-climb cells, Roosevelt revolver up, balloon top-left); 'crest' Roosevelt pa2
  waving hat, buffalo pa2 kneeling aiming at the blockhouse, flag, kettle.
- ward: coordinator added c_orderly (pa1-3) and c_cots (da1-3 prop drawings). 'ward' 3D cots + orderly pa1 + da3
  stools; 'cots' foot-on da2 cot cards, orderly pa2 offering a cup, da3 stool.
- Final batch: /tmp/runall.sh renders all 8 stills at 50 %, charge and march at 25 % (480x270).

## Life pass and motion clips, Nov 28
`CARDS=1 CAM=<cam> SEC=<s> blender ... hills.py -- <frames_dir> 50` (mode 'motion', 24 fps, frames in <frames_dir>/<cam>/).
Clips + contact sheets: `tests/ep2_preview/hills/motion/`; frames on D:/15minhistory_renders/.../motion_frames/hills/.
Camera: `motion_state()` (ridge a slow push along the view; beach rides the boat in; road trucks with the column;
climb = the existing charge move; ward a push down the aisle; cots a drift along the row). Helpers in life.py.
- Every card breathes and sways (card_poses, installed after card_extras); walkers keep their kits (column ea profile,
  climbers fa back); one mambi on the ridge turns to look along the crest; the flag bearer sways.
- Wind in palm fronds (pivots recorded in PALM_TOPS), tall grass, tufts, twigs, canopies, scrub.
- coast: beach = the whole flotilla (boats, men, launches, wakes) runs shoreward at 2 m/s with a bob, the camera
  riding the foreground boat; gulls crossing. No cloud shadows here (hard-edged dark ellipses on the water).
- road: cloud shadows, small dust gusts behind the files, a bird crossing.
- hills: cloud shadows on the slope, shell bursts blooming and thinning in turn over the heights, the balloon riding
  its tether.
- ward: the rain falls (two stacked copies of the streak field wrap seamlessly), drops form and fall off the eaves,
  flies over the cots, lanterns swing, net bundles and blankets stir; the orderly crosses the aisle between two cots
  (his only walking drawing is a profile, so across the lens, not down it); in cots he breathes and the two drawn
  sick men breathe (prop-card scale).
- Cells wanted: c_orderly walk toward/away (to walk the aisle).
- Later Nov 28: ridge shoreline flicker was depth-buffer z-fighting (clip 0.1-60000 m; shallows, wet sand, foam cm
  apart): coast clip_start 1.0 (ridge) / 0.3 (beach), wash/foam lifted to 0.11. Surf wash slides in and out. Three
  mambises walk the crest (profile), one turns to look. beach re-staged after Ellis: low at the surf, men coming
  toward the lens on us_inf ga1-6 (splashes at their shins), a boat run up with two men going back to it (fa), tilt up
  and pull back to the fleet. Closest card 4 m at 35 mm = ~1000 px tall at 1920x1080 (1.5x the 670 px drawing): a true
  feet close-up would need larger drawings. ward re-staged: orderly walks away up the aisle (fa), surgeon kneels
  listening (pa1), crosses the aisle (wa) and writes (pa2), nurse lays a cloth (pa3) then kneels with a cup (pa1).
  Pace variety (life.revary / pace: drift, pauses, own cadence) on every walker; card_extras runs each walker's cycle
  on its own clock and plays 3-drawing kits ping-pong. Wanted: drawings for pointing / shading the eyes (ridge).
- Evening Nov 28 (Ellis: ridge "still no movement of people and the weird blue shoreline"; road "many are gliding"):
  - Shoreline flicker, found by test (frames 96-107, 300% crops, DBG=nofix/noshallow/nowash/nossr,noao,nocontact): the
    turquoise sea_shallow ribbon (z 0.03) z-fought the sea_deep box (top z 0.0) where the shore is far off (24-bit
    depth step ~5 cm at 1 km even with clip_start 1.0); on some frames the deep blue broke through in streaks. Hiding the
    shallows killed it; wash/foam, SSR/AO/contact shadows made no difference. Fix (WFIX): deep sea top at -1.5 m, the
    shallow ribbon widened, the wet sand dips under the water (no 1.5 cm overlap), ridge foam/wash at 0.3-0.4 m.
    Turquoise coverage per frame now constant (0.196-0.203 vs 0.08-0.19 before).
  - Walks (card_extras): drawings driven by distance walked, not the clock; the card is held while a drawing is up and
    steps on with the next (planted foot stays put; CE_TRACE=<root> prints it). Flow's kits are one step each (near
    leg leads in every drawing): a pass covers the widest foot spread less a foot, shared 60/40 measured/even. Drawn
    steps are ~0.4-0.5 m, so walkers go ~0.8 m/s for ~2 steps/s. A walker with no kit logs 'no walk kit'.
    c_rider set.json: walk_side = wa1-6 (near profile) so right-of-frame crossers no longer fell to the bob still.
    root['riding'] (hook): men carried in boats are not walkers.
  - ridge: a file of five along the brow (ea), two the other way, two setting off down the slope (fa), a man rising
    from his knee, one sitting down to rest, head turns on four, stronger breath/shift; boats run in at 1.6 m/s; 14
    U.S. infantry walking the sand by the landing pier.
