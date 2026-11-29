# Santiago set (ep2/blender/santiago.py): progress log

Resume notes for the review pass of Nov 27 (second agent; the first stopped at a usage limit).

## State at the start of this pass
- Script built and working; 8 stills, `open` (480 frames, 480x270) and `raise` (144 frames) in tests/ep2_preview/santiago/.
- A still at 50% takes about 18 s (build plus render).
- Open move checked frame by frame in strips: smooth; the Cuban flag drifts in from the top left as the camera backs
  past the bearer (a reveal, not a pop). Raise: the flags show a sliver over the pediment just before they are hidden
  or shown (t = 2.25 s and 3.0 s), a small pop.

## Plan (lead's review)
- high: vary the city (heights, roofs, colours, cross streets, plazas, courtyard trees), cathedral and palace presence,
  bay and hills in frame, depth haze.
- wide: foreground dressing under the ceiba, background life (smoke, birds, distant figures), cloud bands kept low so
  the top of frame stays clean for words.
- flag: hero frame, flag large against a composed sky, palace cornice and cathedral tower in frame.
- evening: quiet empty road, long blue shadows.
- raise: fix the sliver pops; re-render. open: re-render if the set changes what it sees.
- pick one hero shot.

## Log
- 22:00 (third agent) Script ran clean as left at 20:31; the city-variety work for 'high' (cross streets, plazas with parish
  churches, azoteas, end-on gables, yard trees) was already in. Baseline stills with CARDS=1 in santiago/_base.
- 22:20 Cards: new helper ep2/blender/card_poses.py wraps cards_hook's _update (no edit to render/*) so the scene can
  name a drawing per person: Garcia ta3 -> pa1 (profile, hat to chest); sentry0 ta1 -> pa2 (glance); ~30% of the
  column tb2 -> pa1 (three-quarter back, bedroll); bank sitters -> pa2 lifted 0.36 m onto the crest (they were placeholder
  silhouettes: the sets have no 'seated' pose); one straggler -> pa3 (kneeling). With the sprites on, Garcia's 3D hat and
  the planted 3D Cuban flag are dropped (the drawings carry both), and the 'mambi2' costume is only the bearer (every
  mambi2 was drawing a flag).
- 22:25 wide: two men resting in the ceiba's shade (pa2), bedrolls, a hat, a rifle on the trunk; the two clouds that
  sat at the top of frame lowered (z 1500 -> 520, 1700 -> 1250), so the top is clean but for the ceiba.
- 22:30 flag: 220 mm aimed 7 m left of the pole: cathedral tower left third, flag right third, a cloud behind.
  raise: Z_DOWN lowered to ZP + PH + 3.3 so the gathered flag ends inside the pavilion and palace body (no sliver).
- 22:35 open re-rendered with CARDS=1 at 25% (480x270), FORCE=1, into santiago/open (lead's priority).
- 22:20 open done: 480 frames, mp4 + contact sheet rewritten. Garcia is pa1 from his entry (~frame 330) to the end, steady
  size, no cell pops; bearer, sentries and column all sprite cards. raise re-rendered (25%): the Spanish flag sinks into
  the pavilion cleanly, no sliver. evening sun turned to -70 (from the left) for shadows across the road: only faint.
- 22:25 all stills re-rendered with CARDS=1; hero = 'profile' (also at 100%: santiago_HERO_profile_noon_full.png);
  _contact_santiago.jpg.
- Open: the big waving 3D Cuban flag is gone with the bearer's sprite, so 'reverse' and 'wide' lose a strong note (the
  drawn flag is small); us_officer98 is still a placeholder (behind the gate in 'gate'); 'high' unchanged this pass;
  evening shadows weak.
- 23:20 LIFE pass (Ellis: "plenty of movement and life"), for the long cold open (OPEN_SEC=34):
  - card_poses.py: per-person 'beats' (frame windows that swap the drawing), 'breath' (card height +-0.5..1%, feet fixed)
    and 'roll' (sway in the card's plane about the feet), stepped at 12 fps. card_extras.py now installed too (walk
    phases, Cubic filtering).
  - column: ~40% of the men turn tb2 -> tb1 for 2-4 s every 9-16 s, staggered; about half breathe; the bearer sways
    +-1.4 deg (his drawn flag can't wave); officers breathe; Garcia untouched (pa1 throughout). The left sentry's pa2
    glance is now a beat at 30.0-33.5 s ("orders to keep Garcia's men outside"), not held: stills show him square on.
  - wind: Displace by a drifting Clouds noise, weighted per vertex, on the palm fronds (tips 0.55 m), the ceiba canopy
    and the tall grass (ripples travelling downwind).
  - cloud shadows: flat ellipsoids 14 m over the local ground with a CLIP/alpha-0 material and OPAQUE shadow (EEVEE
    legacy: Is Shadow Ray / Is Camera Ray tricks gave nothing, and blobs at 95 m fell outside the shadow cascades);
    one crosses the road and column 6-20 s in, the rest drift over the fields and city. Edges are fairly hard.
  - dust gusts (4 low Plumes keyed with a gust envelope), 4 US soldiers walking inside the line, a mule cart with a
    soldier at its head coming down the road from the city, a dog crossing behind the gate 21-30 s, 3 more vultures
    over the gate for the end framing. (Flags already waved; town and fire smoke already in.) No heat shimmer, no hat
    adjust (no drawing for it).
  - tail: the push now eases the aim 2.5 deg toward Garcia (+0.6 deg up) with the lens 10% longer (was 14%, centre
    zoom cut him at frame 815): at 815 he is whole with air on his left, bearer, left sentry, gate and flag in.
- 00:10 long open rendered: 816 frames at 50% (CARDS=1 OPEN_SEC=34 FORCE=1) in santiago_long/open, mp4
  santiago_long/santiago_open_long_960.mp4 (34.0 s), contact _contact_open_long.jpg. Checked: Garcia pa1 to the end,
  the glance on cue (pa2 at 730 and 790, square on at 700 and 812), the bearer's sway, cloud shadow crossing the road
  and the pink houses, walkers behind the gate. Sprite edges (recut 23:10): no green; edge pixels are an olive-grey
  (R = G > B) that shows as a faint pale rim on Garcia's hat at 100%.
- Nov 28 evening, motion clips (tests/ep2_preview/santiago/motion/<shot>.mp4, rough_cut_v2 line + 1 s handles):
  walkers step by distance (card_extras; ~0.85 m/s for the drawn ~0.42 m step), pace variety via revary.
  gate (SEC + CAM=gate only): 8 soldiers walking inside the line from frame 0 (crossing both ways, one down the road
  toward the gate, one back up it), the mule cart from y 44, the dog at 1.5-9.5 s, sentry1 turns twice; sentry0's
  glance kept at 3.5-6 s. high: no cloud shadows (hard ellipses), shorter move (side 1.4/2.8) and the right palm
  moved out (its trunk crossed the right edge), a file of 16 on the road plus 11 along the line, drawn 1.6x (the
  nearest ground in frame is ~150-200 m out, so they read as a small marching file, not as figures).
- Later (Ellis: "try high noon lower"): the motion 'high' camera (HIGH_LOW) stands 140 m down the hill along the old
  view, eye height, 10 deg down, same move. Foreground: a picket of four 8-11 m off (breath, sway, turns), two going
  down the hill (back walk), one crossing the slope; the road file (1.2x) and two squads along the line behind; the
  city fills the top (the bay is hidden behind it from this low). HPROBE=1 prints the ground along the view.
