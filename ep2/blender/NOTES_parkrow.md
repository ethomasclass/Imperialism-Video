# Park Row / press room: build notes

## Pass of Nov 27 (evening), resumed after the stopped pass
Run: `CARDS=1 blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/parkrow.py -- tests/ep2_preview/parkrow 50 [mode]`
in four runs (one look and crowd per run): `CAM=wide,dome,bundles,cable,tiltdown,run` (dawn), `CAM=bulletin` (day),
`CAM=rally,frontpage` (day, the rally crowd), `CAM=row,roller,sheet,running` (press). Extra review frames with `STILL_F`:
tiltdown 0 and 179, frontpage 0 and 119, run 0. Contact sheet: `tests/ep2_preview/parkrow/_contact_parkrow.jpg`.

### Done
- The half-finished edit is complete: `frontpage` and `rally` had no camera entries; the rally had dressing but no crowd;
  `CAM_PRE` and `cars_for` were defined but never called. All cameras now run.
- New helper `ep2/blender/posecards.py`: stands a fixed Flow cell (pa2/pa3/pa4) as a camera-facing card, sized like the
  hook sizes cells, with `patch()` to paint over stray lettering. Used for: newsboy pa3 (front page, frontpage),
  newsboy pa4 (handing a paper, outside the cable office), pressman pa2 (lifting bundles on the wagon and in the press
  room), pressman pa3 (lever), pressman pa1 (the sheet, with "NO ... NO" patched out).
- dome: now HERO. From high across the park, dome and Tribune clock tower in the first sun, rose dawn sky, cloud banks.
- tiltdown: camera moved to the pavement in front of the World's north half; rose sky, high clouds, wires across the
  tilt; ends on the World's arch, wagon, newsboy and a cable car down the street. The dome is masked by the cornice at the start.
- cable: the thick cable down the pole swags into the lit office window (operator silhouette); a newsboy handing a paper to a gentleman on the pavement below.
- run: the hero now runs down the middle strip through manhole steam; a cable car wipes across at the start, then
  pedestrians, signs and lit shops behind him. 40 mm, truck at 0.42 of his pace.
- rally (6.3): about 500 cards packed kerb to kerb facing the Tribune board, ~30% with hand flags, four big flags on poles, bunting.
- frontpage (6.2): a 4 s pull-back from the page in the newsboy's hands to the boy at the crowd's edge.
- bundles: the wagon man is the pressman pa2 pose card. Call-newsboy cards are scaled 1.15 (was 1.25 for the placeholder).
- press: a lever man and a bundle lifter at the second press (hidden for roller). sheet is reframed full figure.
- bulletin: the northbound car now starts at x -60 (at x 24 it stood across the lens).

### Open
- 'teamster' still uses this file's own drawn placeholder; it needs a Flow sheet (the 'worker' card is the Hawaiian townsman).
- The kit run is 6 drawings a second (HOLD=5), so the hero's run at 2.5x walk pace may slide; check in motion.
- The rally costs about 20 s a frame at 50% (521 cards); frontpage about 5 s a frame.
- The frontpage page's printed picture comes from the sprite; the Journal drawing has to be comped on in the edit.

## Life pass and motion clips, Nov 28
`CARDS=1 CAM=<cam> SEC=<s> blender ... parkrow.py -- <frames_dir> 50` (24 fps; stills get an eased push/drift,
tiltdown/run/frontpage are re-timed). Clips: `tests/ep2_preview/parkrow/motion/`.
- Street cast switched to the Flow walk sets: gentleman->nyc_gent, clerk->nyc_clerk, missionary->nyc_woman (crowds,
  walkers, strollers); teamster now a real card; businessman added to the board crowd and rally.
- Walkers on real cycles with their own pace (life.trot vary): along the street they walk away from lenses that look
  down the row (back walk), across it in the lenses that look across (profile). Runners revaried.
- Newsboys calling: pa1/pa2 beats with a sway; crowds breathe/sway, board crowd turns now and then; rally bounces with
  the hand flags; pose cards breathe; ground pigeons peck; a flock crosses; clouds drift; a horse van on the park side.
- Press room: presses run; a clerk and a paper handler walk away down the aisle (back walks; pressmen have no walk
  kit); steam off the presses. nb_hand pa4 (hands image-left): the buyer is on his left in frame, flip False is right.
